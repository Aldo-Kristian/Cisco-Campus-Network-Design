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
LOGICAL="02-Architecture/logical-topology.pdf"
PHYSICAL="02-Architecture/physical-topology.pdf"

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
for f in logical-topology physical-floor inter-campus rack-mdf rack-idf-shared rack-faculty; do
  for ext in svg pdf png; do
    test -s "$OUT/$f.$ext" || fail "missing rendered asset: $OUT/$f.$ext"
  done
done
for png in "$OUT/logical-topology.png" "$OUT/physical-floor.png" "$OUT/inter-campus.png"; do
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
    for target in ("a4", "a3"):
        scene = load_scene(name)
        issues = check_layout(scene, target=target)
        if issues:
            for issue in issues:
                print(issue)
            raise SystemExit(1)
        second = load_scene(name)
        if scene_hash(scene) != scene_hash(second):
            raise SystemExit(f"{name}: non-deterministic scene layout at {target}")
print("PASS: solver labels, conduit routes, and scene hashes are deterministic at a4 and a3")
PY
) || fail "scene layout checks failed"
pass "scene renderer tests and scene checks pass"

# 4. PDFs.
for pdf in "$LOGICAL" "$PHYSICAL"; do
  test -s "$pdf" || fail "missing PDF: $pdf"
  pdfinfo "$pdf" >/dev/null || fail "pdfinfo failed: $pdf"
  pages="$(pdfinfo "$pdf" | awk '/^Pages:/ {print $2}')"
  test "${pages:-0}" -gt 0 || fail "no pages in $pdf"
  pdfinfo "$pdf" | grep -Eq 'Page size:[[:space:]]+(595\.276 x 841\.89|841\.89 x 595\.276)' \
    || fail "unexpected page size in $pdf"
  if pdffonts "$pdf" | awk 'NR>2 && NF>0 && $(NF-4) != "yes" {found=1} END {exit !found}'; then
    fail "unembedded font in $pdf"
  fi
  if pdftotext "$pdf" - | grep -qE '\?\?|TODO|TBD'; then
    fail "placeholder/unresolved text in $pdf"
  fi
  log="${pdf%.pdf}.log"
  test -f "$log" || fail "missing $log; run make docs before make check"
  overfull="$( { grep -oE '\([0-9.]+pt too wide' "$log" 2>/dev/null || true; } | sed 's/[^0-9.]//g' | awk '$1 > 2' | wc -l)"
  test "$overfull" -eq 0 || fail "$overfull overfull hbox(es) wider than 2pt in $log"
done
pass "PDFs are A4, fonts embedded, no placeholders, no material overfull boxes"

for a3 in 02-Architecture/logical-topology-a3.pdf 02-Architecture/physical-floor-a3.pdf 02-Architecture/inter-campus-a3.pdf; do
  test -s "$a3" || fail "missing A3 print master: $a3"
  test "$(pdfinfo "$a3" | awk '/^Pages:/ {print $2}')" -eq 1 || fail "$a3 should have one page"
  pdfinfo "$a3" | grep -Eq 'Page size:[[:space:]]+1190\.55 x 841\.89' || fail "$a3 is not landscape A3"
done
pass "A3 landscape print masters exist"

grep -qF '../02-Architecture/diagrams/rendered/inter-campus.pdf' 04-Implementation/inter-campus.tex \
  || fail "inter-campus appendix does not embed the rendered overview"

for fig in logical-topology physical-floor; do
  pdftotext "$OUT/$fig.pdf" "$TMP/$fig-figure.txt"
  if grep -qE '3TIMA|KampusB|CampusB' "$TMP/$fig-figure.txt"; then
    fail "$fig figure carries a retired label"
  fi
  if grep -qF 'Document Edition 1.4' "$TMP/$fig-figure.txt"; then
    fail "$fig figure carries the retired Document Edition 1.4 label"
  fi
done
for needle in "A-CORE-SW1" "A-ACC-F1" "A-EDGE-R1" "A-WLC" "A-AP-1" "B-mirror"; do
  grep -qF "$needle" "$TMP/logical-topology-figure.txt" \
    || fail "logical figure missing: $needle"
done
for needle in \
  "A-CORE-SW1" "A-ACC-F1" "A-EDGE-R1" "A-IDF-A" "A-IDF-SHARED" "B-mirror"; do
  grep -qF "$needle" "$TMP/physical-floor-figure.txt" \
    || fail "physical figure missing: $needle"
done
pass "shared figures carry A- labels and the B-mirror note, with no retired labels"

pdftotext 02-Architecture/inter-campus-a3.pdf "$TMP/inter-campus-a3.txt"
for needle in \
  "Campus A — Batam" "Campus B — Tanjung Pinang" "203.0.113.8/30" \
  "A-ISP-R1" "B-ISP-R1"; do
  grep -qF "$needle" "$TMP/inter-campus-a3.txt" \
    || fail "inter-campus A3 missing: $needle"
done
if grep -qF '3TIMA' "$TMP/inter-campus-a3.txt"; then
  fail "inter-campus A3 carries a 3TIMA label"
fi
if grep -qE 'Class [A-Z]|Cohort' "$TMP/inter-campus-a3.txt"; then
  fail "inter-campus A3 carries a cohort label"
fi
pass "inter-campus A3 carries the overview labels and a neutral title block"

# 5. Text sentinels.
pdftotext "$LOGICAL" "$TMP/logical.txt"
pdftotext "$PHYSICAL" "$TMP/physical.txt"
if grep -qiF 'Design baseline v1.2' "$TMP/logical.txt" "$TMP/physical.txt"; then
  fail "stale Design baseline v1.2 on a title page"
fi
if grep -qiF 'Design baseline v1.3' "$TMP/logical.txt" "$TMP/physical.txt"; then
  fail "stale Design Baseline v1.3 on a title page"
fi
if grep -qF 'Dashed boxes' 02-Architecture/physical-topology.tex; then
  fail "reading guide still claims dashed boxes"
fi
for needle in \
  "A-CORE-SW1" "A-CORE-SW2" "A-ACC-F1" "A-ACC-F4" "A-ACC-SHARED" \
  "VLAN 100" "10.30.100.8/30" "HSRP" "10,30,50,70,90" "20,40,60,80,99" \
  "203.0.113.0/30" "198.51.100.0/24" "Campus-Corporate" "Campus-Guest" \
  "campus.test" \
  "WLC 3504" "3702i" "Po1" "LACP" "native 999" "PAT" "10.30.70.10" \
  "VLAN 30–60" "RA sender per VLAN" "planned"; do
  grep -qF "$needle" "$TMP/logical.txt" || fail "logical PDF missing: $needle"
done
grep -qE '10.?99,100' "$TMP/logical.txt" || fail "logical PDF missing Po1 allowed-VLAN range"
for needle in \
  "SLAAC" "VLAN 20" "DHCPv6" "V5" "dual-ipv4-and-ipv6" \
  "no IPv6 failover"; do
  grep -qF "$needle" "$TMP/logical.txt" || fail "logical PDF missing v1.4 sentinel: $needle"
done
if grep -qF 'DHCPv6 (stateful' "$TMP/logical.txt"; then
  fail "logical PDF still claims stateful DHCPv6"
fi

for needle in \
  "A-MDF" "A-IDF-A" "A-IDF-B" "A-IDF-C" "A-IDF-D" "A-IDF-SHARED" \
  "SHARED SERVICES" "B-mirror note" \
  "A-CORE-SW1" "A-ACC-SHARED" "WLC" "WLC 3504" "AP-1" "AP-2" "3702i" \
  "10.30.100.8/30" "198.51.100.10" "Cat6 UTP" "production recommendation" \
  "2× backbone to every IDF" "U24" "U21" "U14" \
  "DHCP-DNS-SRV" "WEB-SRV" "PC-MGMT"; do
  grep -qF "$needle" "$TMP/physical.txt" || fail "physical PDF missing: $needle"
done
pass "logical and physical PDF sentinels present"

if grep -rq 'physical-campus' --exclude-dir=.git --exclude-dir=.superpowers --exclude=check.sh 02-Architecture Makefile; then
  fail "stale physical-campus reference remains"
fi
pass "no stale physical-campus references"

# 6. Stale references and stubs.
if grep -rqE 'logical-topology\.md[^\n]*(§|section)|physical-topology\.md[^\n]*(§|section)' \
  --exclude-dir=.git --exclude-dir=.superpowers 02-Architecture 03-Addressing 04-Implementation; then
  fail "stale .md section citation remains"
fi
stale_drawio="$(grep -rInE '\.drawio|draw\.io' \
  --exclude-dir=.git --exclude-dir=.superpowers \
  --exclude-dir=__pycache__ --exclude-dir=.venv --exclude=check.sh . \
  | grep -vE '^\./tools/check_project\.py:[0-9]+:[[:space:]]*"draw\.io",?$' \
  || true)"
if [ -n "$stale_drawio" ]; then
  printf '%s\n' "$stale_drawio" >&2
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
