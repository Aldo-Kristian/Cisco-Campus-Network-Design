#!/usr/bin/env bash
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

fail() { echo "FAIL: $*" >&2; exit 1; }
pass() { echo "PASS: $*"; }

SRC="02-Architecture/diagrams/src"
OUT="02-Architecture/diagrams/rendered"
GEN="02-Architecture/generated/rack-tables.tex"
LOGICAL="02-Architecture/diagrams/rendered/logical-topology.pdf"
PHYSICAL="02-Architecture/diagrams/rendered/physical-floor.pdf"
INTERCAMPUS="02-Architecture/diagrams/rendered/inter-campus.pdf"

# 1. Format and generated-file drift. Compare file hashes before and after
# regeneration so an intentionally dirty worktree does not fail the check.
snapshot() {
  find "$SRC" -type f -name '*.d2' -print0 | sort -z | xargs -0 sha256sum
  sha256sum "$GEN"
}
before="$(snapshot)"
d2 fmt "$SRC"/*.d2 "$SRC/lib"/*.d2
python3 02-Architecture/diagrams/scripts/gen-rack-d2.py >/dev/null
python3 02-Architecture/diagrams/scripts/gen-rack-tables.py >/dev/null
d2 fmt "$SRC"/rack-*.d2
after="$(snapshot)"
if [ "$before" != "$after" ]; then
  fail "D2 sources or generated rack tables changed after regeneration; commit the formatted output"
fi
pass "D2 sources and generated rack tables are current"

# 2. D2 validation.
for f in "$SRC"/*.d2 "$SRC/lib"/*.d2; do
  d2 validate "$f" >/dev/null || fail "D2 validation failed: $f"
done
pass "all D2 sources validate"

# 3. Required rendered files.
for f in inter-campus logical-topology physical-floor rack-mdf rack-idf-shared rack-faculty; do
  for ext in svg pdf png; do
    test -s "$OUT/$f.$ext" || fail "missing rendered asset: $OUT/$f.$ext"
  done
done
for png in "$OUT/inter-campus.png" "$OUT/logical-topology.png" "$OUT/physical-floor.png"; do
  test "$(identify -format '%w' "$png")" -ge 4961 || fail "$png is below 300 DPI at A3 width"
done
pass "all rendered SVG/PDF/PNG assets exist at print resolution"

(cd 02-Architecture/diagrams && uv run pytest -q >/dev/null) || fail "scene renderer tests failed"

for scene in physical-floor logical inter-campus; do
  if grep -qE '"(label_side|label_pos|label_plan|screen_via|via|label_box)"' \
    "02-Architecture/diagrams/scene/$scene.json"; then
    fail "$scene.json still contains manual placement fields"
  fi
done

(cd 02-Architecture/diagrams && uv run python - <<'PY'
from topology_scene.checks import check_layout, scene_hash
from topology_scene.cli import load_scene

for name in ("physical-floor", "logical", "inter-campus"):
    scene = load_scene(name)
    issues = check_layout(scene, target="a4")
    if issues:
        for issue in issues:
            print(issue)
        raise SystemExit(1)
    second = load_scene(name)
    if scene_hash(scene) != scene_hash(second):
        raise SystemExit(f"{name}: non-deterministic scene layout")
print("PASS: solver labels, conduit routes, and scene hashes are deterministic")
PY
) || fail "scene layout checks failed"
pass "scene renderer tests and scene checks pass"

# 4. PDFs.
for pdf in "$INTERCAMPUS" "$LOGICAL" "$PHYSICAL"; do
  test -s "$pdf" || fail "missing PDF: $pdf"
  pdfinfo "$pdf" >/dev/null || fail "pdfinfo failed: $pdf"
  pages="$(pdfinfo "$pdf" | awk '/^Pages:/ {print $2}')"
  test "${pages:-0}" -gt 0 || fail "no pages in $pdf"
  width="$(pdfinfo "$pdf" | awk '/^Page size:/ {print $3}')"
  height="$(pdfinfo "$pdf" | awk '/^Page size:/ {print $5}')"
  awk -v w="$width" -v h="$height" 'BEGIN { exit !(w > h) }' \
    || fail "$pdf is not a landscape drawing"
  if pdffonts "$pdf" | awk 'NR>2 && NF>0 && $(NF-4) != "yes" {found=1} END {exit !found}'; then
    fail "unembedded font in $pdf"
  fi
  if pdftotext "$pdf" - | grep -qE '\?\?|TODO|TBD'; then
    fail "placeholder/unresolved text in $pdf"
  fi
done
pass "figure PDFs are landscape, fonts embedded, no placeholders"

for a3 in 02-Architecture/logical-topology-a3.pdf 02-Architecture/physical-floor-a3.pdf; do
  test -s "$a3" || fail "missing A3 print master: $a3"
  test "$(pdfinfo "$a3" | awk '/^Pages:/ {print $2}')" -eq 1 || fail "$a3 should have one page"
  pdfinfo "$a3" | grep -Eq 'Page size:[[:space:]]+1190\.55 x 841\.89' || fail "$a3 is not landscape A3"
done
pass "A3 landscape print masters exist"

REPORT="07-Documentation/final-report-en/final-report.pdf"
test -s "$REPORT" || fail "missing final report: $REPORT"
pdfinfo "$REPORT" | grep -Eq 'Page size:[[:space:]]+595\.276 x 841\.89' \
  || fail "$REPORT is not A4 portrait"
REPORT_LOG="${REPORT%.pdf}.log"
if test -f "$REPORT_LOG"; then
  overfull="$( { grep -oE '\([0-9.]+pt too wide' "$REPORT_LOG" 2>/dev/null || true; } \
    | sed 's/[^0-9.]//g' | awk '$1 > 20' | wc -l)"
  test "$overfull" -eq 0 || fail "$overfull overfull hbox(es) wider than 20pt in $REPORT_LOG"
fi
pass "final report is A4 with no overfull boxes above 20pt"

# 5. Text sentinels.
pdftotext "$LOGICAL" "$TMP/logical.txt"
pdftotext "$PHYSICAL" "$TMP/physical.txt"
pdftotext "$INTERCAMPUS" "$TMP/inter-campus.txt"
if grep -qiF 'Design baseline v1.2' "$TMP/logical.txt" "$TMP/physical.txt" "$TMP/inter-campus.txt"; then
  fail "stale Design baseline v1.2 on a title page"
fi
if grep -qiF 'Design baseline v1.3' "$TMP/logical.txt" "$TMP/physical.txt" "$TMP/inter-campus.txt"; then
  fail "stale Design Baseline v1.3 on a title page"
fi
if grep -qF 'Dashed boxes' 02-Architecture/physical-topology.tex; then
  fail "reading guide still claims dashed boxes"
fi
if grep -qiF 'IPv6' "$TMP/logical.txt" "$TMP/physical.txt" "$TMP/inter-campus.txt"; then
  fail "figure PDF still carries IPv6 text"
fi
for needle in \
  "Batam-Edge" "Batam-ISP" "Batam-Core-1" "Batam-Core-2" "3560-24PS" \
  "2960-24TT" "FTIM" "FTDS" "FMPL" "FBPI" "Perpustakaan" "Asrama" \
  "Rektorat/IT" "VLAN 10" "10.30.10.0/24" "VLAN 150" "10.30.100.8/30" \
  "Po1" "HSRP" "WLC 3504" "native 999" "PAT" "IPv4-only"; do
  grep -qF "$needle" "$TMP/logical.txt" || fail "logical PDF missing: $needle"
done
for needle in \
  "MDF / SERVER ROOM" "Rektorat/IT — IDF" "FTIM — IDF" "FTDS — IDF" \
  "FMPL — IDF" "FBPI — IDF" "Perpustakaan — IDF" "Asrama — IDF" \
  "Core-1" "Core-2" "Po1" "Batam-Edge" "Batam-ISP" "Internet-Simulasi" \
  "DHCP/DNS" "WLC" "AP1" "AP2" "AP3" "Cat6" "IPv4-only" \
  "Tanjungpinang mirrors" "10.31.0.0/16" "Not to scale"; do
  grep -qF "$needle" "$TMP/physical.txt" || fail "physical PDF missing: $needle"
done
for needle in \
  "Kampus Batam" "Kampus Tanjungpinang" "Batam-Edge" "Tanjungpinang-Edge" \
  "Batam-ISP" "Tanjungpinang-ISP" "203.0.113.0/30" "203.0.113.4/30" \
  "203.0.113.8/30" "198.51.100.0/24" "Internet-Simulasi" "198.51.100.10" \
  "PAT"; do
  grep -qF "$needle" "$TMP/inter-campus.txt" || fail "inter-campus PDF missing: $needle"
done
pass "inter-campus, logical, and physical PDF sentinels present"

if grep -rq 'physical-campus' --exclude-dir=.git --exclude-dir=.superpowers --exclude=check.sh 02-Architecture Makefile; then
  fail "stale physical-campus reference remains"
fi
pass "no stale physical-campus references"

# 6. Stale references and stubs.
if grep -rqE 'logical-topology\.md[^\n]*(§|section)|physical-topology\.md[^\n]*(§|section)' \
  --exclude-dir=.git --exclude-dir=.superpowers 02-Architecture 03-Addressing 04-Implementation; then
  fail "stale .md section citation remains"
fi
if grep -rqE '\.drawio|draw\.io' --exclude-dir=.git --exclude-dir=.superpowers --exclude=check.sh .; then
  fail "stale draw.io reference remains"
fi
for pair in \
  "02-Architecture/logical-topology.tex:02-Architecture/logical-topology.pdf" \
  "02-Architecture/physical-topology.tex:02-Architecture/physical-topology.pdf"; do
  tex="${pair%%:*}"; pdf="${pair##*:}"
  test -s "$tex" || fail "missing $tex"
  test -s "$pdf" || fail "missing $pdf"
done
grep -q 'logical-topology.tex' 02-Architecture/logical-topology.md || fail "logical stub missing link"
grep -q 'physical-topology.tex' 02-Architecture/physical-topology.md || fail "physical stub missing link"
pass "no stale references; Markdown stubs point at the LaTeX sources"

echo "ALL CHECKS PASSED"
