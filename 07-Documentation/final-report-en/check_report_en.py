#!/usr/bin/env python3
"""Gate the English final report sources and the built PDF.

The checker verifies that every required section is present, that legacy
names and internal codes are absent, that the five fault-scenario evidence
files exist, that no unnegated positive verification claim appears, that the
report has exactly three figures, and that the PDF is 10--17 pages. Errors
exit non-zero; manual-review notes do not.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MAIN_TEX = ROOT / "final-report.tex"
SECTION_DIR = ROOT / "sections"
PDF = ROOT / "final-report.pdf"

REQUIRED_SECTIONS = (
    "Executive Summary",
    "Business and End-User Requirements",
    "Hardware and Topology",
    "VLAN and IPv4 Addressing",
    "Implementation Summary",
    "Verification Status",
    "Limitations and Recommendations",
    "Conclusion",
    "Appendix A",
)

# After \appendix renumbers sections, the appendix heading may be the table
# title alone. Both forms satisfy the "Appendix A" requirement.
APPENDIX_HEADING_ALIASES = (
    "Appendix A",
    "Master IPv4 VLSM Table",
    "Master VLSM Table",
)

FORBIDDEN_STRINGS = (
    "CORE-SW",
    "ACC-",
    "EDGE-R1",
    "WLC-A",
    "WLC-B",
    "3TIMA-Corporate",
    "3TIMA-Guest",
    "Batam-Mahasiswa",
    "Tanjungpinang-Mahasiswa",
    "Batam-Staf",
    "Tanjungpinang-Staf",
    "Batam-Tamu",
    "Tanjungpinang-Tamu",
    "Batam-Asrama",
    "Tanjungpinang-Asrama",
    "Blok",
    "Fase",
)

# The old campus letters must match as whole tokens: "Kampus Batam" and
# "Kampus Asrama" are current text, not "Kampus A" or "Kampus B".
CAMPUS_NAME_RE = re.compile(r"\b(?:Kampus|Campus) [AB]\b")

FORBIDDEN_CODE_RE = re.compile(
    r"\b(?:V6-\d+|V-?\d+|FR-\d+|FLT-\d+|ARC-\d+|IP-\d+|EXP-\d+|WL-\d+"
    r"|RED-\d+|MGT-\d+)\b"
)
# F0/1 is interface shorthand, not the old faculty label.
OLD_FACULTY_RE = re.compile(r"(?<!Kampus-Mahasiswa-)\bF[1-4]\b(?!/)")

POSITIVE_CLAIM_RE = re.compile(
    r"\b(?:verified|passed|proven|successfully|working)\b",
    re.IGNORECASE,
)
ALLOWED_CLAIM_PHRASES = (
    "not yet verified",
    "not verified",
    "observed working",
)
NEGATION_RE = re.compile(r"\b(?:not|never|no|none|without)\b", re.IGNORECASE)
CLAUSE_SPLIT_RE = re.compile(r"(?:[.;:!?]\s|\\\\|\\par\b)")

MIN_PAGES = 10
MAX_PAGES = 17

FAULT_ROOT = ROOT.parents[1] / "08-Packet-Tracer" / "faults"
FAULT_PACKETS = tuple(f"FLT-{i:02d}-fault.pkt" for i in range(1, 6))
FAULT_SCREENSHOTS = tuple(
    f"FLT-{i:02d}-{j:02d}-{stage}.png"
    for i in range(1, 6)
    for j, stage in ((1, "symptom"), (2, "diagnosis"), (3, "fix-after"))
)

HEADING_RE = re.compile(r"\\section\*?(?:\[[^\]]*\])?\{([^{}]*)\}")
FIGURE_ENV_RE = re.compile(r"\\begin\{figure\*?\}")
FIGURE_MACRO_RE = re.compile(r"\\topology(?:wide|portrait|rack|sideways)?figure\b")


def display_path(path: Path) -> str:
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        return str(path)


def strip_comment(line: str) -> str:
    kept: list[str] = []
    index = 0
    while index < len(line):
        char = line[index]
        if char == "\\" and index + 1 < len(line):
            kept.append(line[index : index + 2])
            index += 2
            continue
        if char == "%":
            break
        kept.append(char)
        index += 1
    return "".join(kept)


def source_files() -> list[Path]:
    files: list[Path] = []
    if MAIN_TEX.is_file():
        files.append(MAIN_TEX)
    if SECTION_DIR.is_dir():
        files.extend(sorted(SECTION_DIR.glob("*.tex")))
    return files


def read_records(files: list[Path]) -> list[tuple[Path, int, str]]:
    records: list[tuple[Path, int, str]] = []
    for path in files:
        text = path.read_text(encoding="utf-8")
        for number, raw in enumerate(text.splitlines(), start=1):
            records.append((path, number, strip_comment(raw)))
    return records


def check_required_sections(
    records: list[tuple[Path, int, str]],
    errors: list[str],
) -> None:
    headings: list[tuple[str, Path, int]] = []
    for path, number, text in records:
        for match in HEADING_RE.finditer(text):
            heading = re.sub(r"\s+", " ", match.group(1)).strip().lower()
            headings.append((heading, path, number))

    for required in REQUIRED_SECTIONS:
        variants = APPENDIX_HEADING_ALIASES if required == "Appendix A" else (required,)
        wanted = [variant.lower() for variant in variants]
        if not any(
            heading.startswith(prefix)
            for heading, _, _ in headings
            for prefix in wanted
        ):
            errors.append(f"missing required section: {required}")


def check_forbidden_strings(
    records: list[tuple[Path, int, str]],
    errors: list[str],
) -> None:
    for path, number, text in records:
        location = f"{display_path(path)}:{number}"
        for forbidden in FORBIDDEN_STRINGS:
            if forbidden in text:
                errors.append(f"{location}: forbidden string {forbidden!r}")
        for match in CAMPUS_NAME_RE.finditer(text):
            errors.append(f"{location}: forbidden campus name {match.group(0)!r}")


def check_forbidden_codes(
    records: list[tuple[Path, int, str]],
    errors: list[str],
) -> None:
    for path, number, text in records:
        location = f"{display_path(path)}:{number}"
        for match in FORBIDDEN_CODE_RE.finditer(text):
            errors.append(f"{location}: forbidden code {match.group(0)!r}")
        for match in OLD_FACULTY_RE.finditer(text):
            errors.append(f"{location}: old faculty label {match.group(0)!r}")


def allowed_claim_phrase(match: re.Match[str], text: str) -> str | None:
    for phrase in sorted(ALLOWED_CLAIM_PHRASES, key=len, reverse=True):
        for phrase_match in re.finditer(re.escape(phrase), text, re.IGNORECASE):
            if (
                phrase_match.start() <= match.start()
                and match.end() <= phrase_match.end()
            ):
                return phrase
    return None


def is_negated(text: str, start: int) -> bool:
    window = text[max(0, start - 120) : start]
    clause = CLAUSE_SPLIT_RE.split(window)[-1]
    return bool(NEGATION_RE.search(clause))


def is_table_header_line(text: str) -> bool:
    stripped = text.rstrip()
    return "&" in text and stripped.endswith("\\\\") and "\\textbf{" in text


def check_positive_claims(
    records: list[tuple[Path, int, str]],
    errors: list[str],
    notes: list[str],
) -> None:
    for path, number, text in records:
        location = f"{display_path(path)}:{number}"
        for match in POSITIVE_CLAIM_RE.finditer(text):
            word = match.group(0)
            phrase = allowed_claim_phrase(match, text)

            if phrase:
                notes.append(f"{location}: allowed phrase {phrase!r} contains {word!r}")
            elif is_negated(text, match.start()):
                notes.append(f"{location}: negated claim {word!r}; review the sentence")
            elif is_table_header_line(text):
                notes.append(f"{location}: claim {word!r} in a table header; review")
            else:
                errors.append(f"{location}: unnegated positive claim {word!r}")


def check_figure_count(
    records: list[tuple[Path, int, str]],
    errors: list[str],
) -> None:
    count = 0
    for _, _, text in records:
        count += len(FIGURE_ENV_RE.findall(text))
        count += len(FIGURE_MACRO_RE.findall(text))

    if count != 3:
        errors.append(f"expected exactly 3 figures, found {count}")


def missing_fault_evidence(root: Path = FAULT_ROOT) -> list[Path]:
    missing = [root / name for name in FAULT_PACKETS if not (root / name).is_file()]
    missing.extend(
        root / "screenshots" / name
        for name in FAULT_SCREENSHOTS
        if not (root / "screenshots" / name).is_file()
    )
    return missing


def page_count_error(pages: int) -> str | None:
    if not MIN_PAGES <= pages <= MAX_PAGES:
        return f"page count {pages} is outside {MIN_PAGES}--{MAX_PAGES}"
    return None


def check_page_count(
    errors: list[str],
    notes: list[str],
) -> None:
    if not PDF.is_file():
        notes.append("final-report.pdf is absent; page count not checked")
        return

    try:
        result = subprocess.run(
            ["pdfinfo", str(PDF)],
            capture_output=True,
            text=True,
            check=False,
        )
    except FileNotFoundError:
        errors.append("pdfinfo is not installed; cannot check the page count")
        return

    if result.returncode != 0:
        detail = result.stderr.strip() or result.stdout.strip()
        errors.append(f"pdfinfo failed: {detail}")
        return

    match = re.search(r"^Pages:\s+(\d+)", result.stdout, re.MULTILINE)
    if not match:
        errors.append("pdfinfo output did not report a page count")
        return

    pages = int(match.group(1))
    error = page_count_error(pages)
    if error:
        errors.append(error)
    else:
        notes.append(f"page count {pages} is within {MIN_PAGES}--{MAX_PAGES}")


def main() -> int:
    errors: list[str] = []
    notes: list[str] = []

    if not MAIN_TEX.is_file():
        errors.append(f"missing {display_path(MAIN_TEX)}")
    if not SECTION_DIR.is_dir():
        errors.append(f"missing {display_path(SECTION_DIR)}/")

    files = source_files()
    records = read_records(files)

    check_required_sections(records, errors)
    check_forbidden_strings(records, errors)
    check_forbidden_codes(records, errors)
    check_positive_claims(records, errors, notes)
    for path in missing_fault_evidence():
        errors.append(f"missing fault evidence: {display_path(path)}")
    check_figure_count(records, errors)
    check_page_count(errors, notes)

    print("English final report checker")
    print(f"Sources: {len(files)} file(s)")
    for error in errors:
        print(f"  FAIL  {error}")
    for note in notes:
        print(f"  NOTE  {note}")

    if errors:
        print(f"Result: FAIL ({len(errors)} error(s))")
        return 1

    print("Result: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
