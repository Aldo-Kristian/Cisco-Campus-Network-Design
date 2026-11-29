#!/usr/bin/env python3
"""Project structure, naming, version, and submission checks."""

from __future__ import annotations

import argparse
import csv
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SENTINEL_PATH = ROOT / "tools" / "doc_sentinels.json"

REQUIRED = [
    "README.md",
    "00-Project/scope.tex",
    "00-Project/naming-conventions.tex",
    "01-Requirements/project-requirements.tex",
    "01-Requirements/traceability-matrix.xlsx",
    "02-Architecture/network-architecture.tex",
    "02-Architecture/logical-topology.tex",
    "02-Architecture/physical-topology.tex",
    "02-Architecture/topology-common.sty",
    "03-Addressing/addressing.tex",
    "03-Addressing/address-register.csv",
    "04-Implementation/playbook.tex",
    "04-Implementation/inter-campus.tex",
    "05-Verification/test-matrix.xlsx",
    "05-Verification/evidence",
    "05-Verification/evidence/README.md",
    "06-Troubleshooting/faults.tex",
    "07-Documentation/final-report.tex",
]

SUBMISSION_REQUIRED = [
    "08-Packet-Tracer/class-a-intercampus-final.pkt",
    "08-Packet-Tracer/README.md",
]

FORBIDDEN = [
    "3TIMA",
    "3TIMB",
    "KampusB",
    "CampusB",
    "Kampus A",
    "final-v2",
    "latest",
    "copy",
]

STUB_MAX_LINES = 25
NAVIGATION_MAX_LINES = 160

TRACEABILITY_SHEET = "Traceability Matrix"
TRACEABILITY_COLUMNS = [
    "Requirement ID",
    "Source",
    "Requirement",
    "Design Mapping",
    "Implementation",
    "Verification Method",
    "Expected Result",
    "Evidence Reference",
    "Status",
]
TRACEABILITY_IDS = [
    *(f"FR-{number:02d}" for number in range(1, 25)),
    *(f"SRWE-{number:02d}" for number in range(1, 17)),
]
TRACEABILITY_STATUSES = {"Not Run", "Verified", "Limitation"}
TRACEABILITY_STALE = [
    "option 43",
    "draw.io",
    "v1.3",
    "3TIMA",
    "3TIMB",
    "KampusB",
    "CampusB",
    "Kampus A",
]
TRACEABILITY_STALE_RE = re.compile(
    "|".join(re.escape(token) for token in TRACEABILITY_STALE), re.IGNORECASE
)

NAMING_DOC = "00-Project/naming-conventions.tex"
NAMING_STRINGS = {"3tima", "3timb", "kampusb", "campusb", "kampus a"}

REGISTER_FILE = "03-Addressing/address-register.csv"
REGISTER_HEADER = [
    "site",
    "device",
    "interface",
    "vlan",
    "address",
    "prefix_or_mask",
    "gateway",
    "purpose",
    "assignment",
    "notes",
]
REGISTER_SITES = ("A", "B")
REGISTER_ROUTED_VLANS = (10, 20, 30, 40, 50, 60, 70, 80, 90, 99, 100)
REGISTER_ASSIGNMENTS = {"static", "dhcp", "reserved", "virtual", "transit"}
REGISTER_SENTINELS = [
    {"site": "A", "device": "A-CORE-SW1", "vlan": "100", "address": "10.30.100.9"},
    {"site": "B", "device": "B-CORE-SW2", "vlan": "100", "address": "10.31.100.10"},
    {"site": "A", "device": "A-EDGE-R1", "interface": "G0/2", "address": "203.0.113.2"},
    {"site": "B", "device": "B-EDGE-R1", "interface": "G0/2", "address": "203.0.113.6"},
    {"site": "A", "device": "A-ISP-R1", "interface": "G0/2", "address": "203.0.113.9"},
    {"site": "B", "device": "B-ISP-R1", "interface": "G0/1", "address": "203.0.113.10"},
    {"site": "A", "device": "A-INET-SRV", "address": "198.51.100.10"},
]

TEXT_TOKENS = [token for token in FORBIDDEN if token not in {"latest", "copy"}]
FILE_TOKENS = FORBIDDEN

EXCLUDED_PARTS = {
    ".git",
    ".superpowers",
    ".venv",
    ".pytest_cache",
    "__pycache__",
    "node_modules",
    "rendered",
}

EXCLUDED_PREFIXES = ("tools/",)

TEXT_SUFFIXES = {
    ".tex",
    ".md",
    ".csv",
    ".json",
    ".sty",
    ".py",
    ".sh",
    ".txt",
    ".yml",
    ".yaml",
    ".toml",
    ".ini",
    ".cfg",
    ".d2",
    ".html",
    ".css",
    ".js",
}

BINARY_SUFFIXES = {
    ".pdf",
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".webp",
    ".ico",
    ".xlsx",
    ".xls",
    ".pkt",
    ".zip",
    ".gz",
    ".svg",
    ".aux",
    ".log",
    ".out",
    ".toc",
    ".lof",
    ".lot",
    ".fls",
    ".fdb_latexmk",
    ".synctex",
    ".nav",
    ".snm",
    ".vrb",
    ".bcf",
    ".xml",
}

STALE_VERSION_RE = re.compile(r"baseline\s+v1\.[0-3]", re.IGNORECASE)
EVIDENCE_RE = re.compile(r"^EV-(?P<test>.+)-(?P<seq>\d{2})\.(?P<ext>[A-Za-z0-9]+)$")

TOKEN_RE = re.compile(
    "|".join(re.escape(token) for token in TEXT_TOKENS), re.IGNORECASE
)


def load_sentinels() -> tuple[dict[str, list[str]], list[str]]:
    if not SENTINEL_PATH.is_file():
        return {}, [f"{SENTINEL_PATH.relative_to(ROOT)}: missing sentinel file"]
    try:
        data = json.loads(SENTINEL_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return {}, [f"tools/doc_sentinels.json: {exc}"]
    if not isinstance(data, dict):
        return {}, ["tools/doc_sentinels.json: expected an object"]
    sentinels: dict[str, list[str]] = {}
    for key, value in data.items():
        if isinstance(value, list) and all(isinstance(item, str) for item in value):
            sentinels[str(key)] = value
        else:
            return {}, [f"tools/doc_sentinels.json: {key} must be a list of strings"]
    return sentinels, []


DOC_SENTINELS, SENTINEL_ERRORS = load_sentinels()


def relative(path: Path) -> str:
    try:
        return path.resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return path.as_posix()


def tracked_files() -> list[Path]:
    try:
        result = subprocess.run(
            ["git", "-C", str(ROOT), "ls-files", "-z"],
            check=True,
            capture_output=True,
        )
    except (OSError, subprocess.CalledProcessError):
        return [path.relative_to(ROOT) for path in ROOT.rglob("*") if path.is_file()]
    return [Path(item) for item in result.stdout.decode("utf-8").split("\0") if item]


def scannable(rel: Path) -> bool:
    text = rel.as_posix()
    if any(part in EXCLUDED_PARTS for part in rel.parts):
        return False
    if any(text.startswith(prefix) for prefix in EXCLUDED_PREFIXES):
        return False
    suffix = rel.suffix.lower()
    if suffix in BINARY_SUFFIXES:
        return False
    return suffix in TEXT_SUFFIXES


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        return f"<unreadable: {exc}>"


def naming_allowed_lines(text: str) -> set[int]:
    allowed: set[int] = set()
    in_marker = False
    start = 0

    for number, line in enumerate(text.splitlines(), start=1):
        stripped = line.strip()
        if stripped.startswith("% BEGIN FORBIDDEN-NAMES"):
            in_marker = True
            start = number
            continue
        if in_marker and stripped.startswith("% END FORBIDDEN-NAMES"):
            allowed.update(range(start, number + 1))
            in_marker = False
    return allowed


def scan_forbidden(
    rel: str, text: str, allow_naming: bool, whole_document: bool = False
) -> list[str]:
    errors: list[str] = []
    if whole_document:
        allowed = set(range(1, len(text.splitlines()) + 1))
    elif allow_naming:
        allowed = naming_allowed_lines(text)
    else:
        allowed = set()
    naming_scope = allow_naming or whole_document
    for number, line in enumerate(text.splitlines(), start=1):
        for match in TOKEN_RE.finditer(line):
            token = match.group(0)
            if naming_scope and number in allowed and token.lower() in NAMING_STRINGS:
                continue
            errors.append(f"{rel}:{number}: forbidden string {token!r}")
    return errors


def check_required(submission: bool) -> list[str]:
    errors: list[str] = []
    paths = list(REQUIRED)
    if submission:
        paths.extend(SUBMISSION_REQUIRED)
    for entry in paths:
        path = ROOT / entry
        if entry.endswith("/"):
            exists = path.is_dir()
        elif path.suffix:
            exists = path.is_file()
        else:
            exists = path.is_dir()
        if not exists:
            errors.append(f"missing required path: {entry}")
    return errors


def check_forbidden(strict: bool) -> list[str]:
    errors: list[str] = []
    files = tracked_files()
    navigation = {"README.md", "05-Verification/evidence/README.md"}

    for rel in files:
        if not scannable(rel):
            continue
        name = rel.as_posix()
        if not strict and name not in navigation and name not in DOC_SENTINELS:
            continue
        text = read_text(ROOT / rel)
        errors.extend(scan_forbidden(name, text, allow_naming=name == NAMING_DOC))

    if not strict:
        return errors

    for rel in files:
        name = rel.as_posix().lower()
        for token in FILE_TOKENS:
            if token.lower() in name:
                errors.append(
                    f"{rel.as_posix()}: forbidden file-name fragment {token!r}"
                )
    return errors


def check_stubs(strict: bool) -> list[str]:
    errors: list[str] = []
    navigation = [
        "README.md",
        "05-Verification/evidence/README.md",
        "02-Architecture/README.md",
    ]
    for entry in navigation:
        path = ROOT / entry
        if not path.is_file():
            if entry == "README.md":
                errors.append(f"missing navigation file: {entry}")
            continue
        lines = len(read_text(path).splitlines())
        if lines > NAVIGATION_MAX_LINES:
            errors.append(
                f"{entry}: navigation file has {lines} lines (max {NAVIGATION_MAX_LINES})"
            )

    if not strict:
        return errors

    for rel in tracked_files():
        if rel.suffix.lower() != ".md" or rel.name.lower() == "readme.md":
            continue
        text = read_text(ROOT / rel)
        lines = len(text.splitlines())
        if lines > STUB_MAX_LINES:
            errors.append(
                f"{rel.as_posix()}: Markdown stub has {lines} lines (max {STUB_MAX_LINES})"
            )
        if text.strip() and ".tex" not in text.lower():
            errors.append(
                f"{rel.as_posix()}: Markdown stub does not point to a .tex source"
            )
        if not text.strip():
            errors.append(f"{rel.as_posix()}: empty Markdown file")
    return errors


def canonical_tex_docs(strict: bool) -> list[str]:
    docs = [entry for entry in REQUIRED if entry.endswith(".tex")]
    if strict:
        docs.extend(
            [
                "02-Architecture/logical-topology-a3.tex",
                "02-Architecture/physical-floor-a3.tex",
                "02-Architecture/inter-campus-a3.tex",
            ]
        )
    return docs


def version_line_errors(entry: str, text: str) -> list[str]:
    errors: list[str] = []
    for number, line in enumerate(text.splitlines(), start=1):
        if not STALE_VERSION_RE.search(line):
            continue
        lowered = line.lower()
        if "revision" in lowered or "historical" in lowered:
            continue
        errors.append(f"{entry}:{number}: stale version label")
    return errors


def check_versions(strict: bool) -> list[str]:
    errors: list[str] = []
    candidates = canonical_tex_docs(strict) if strict else list(DOC_SENTINELS)
    for entry in candidates:
        path = ROOT / entry
        if not path.is_file():
            continue
        text = read_text(path)
        low = text.lower()
        errors.extend(version_line_errors(entry, text))
        if "design baseline" in low and "design baseline v1.4" not in low:
            errors.append(f"{entry}: expected 'Design Baseline v1.4'")
        if "implementation revision" in low and not re.search(
            r"implementation revision\s+r8", low
        ):
            errors.append(f"{entry}: expected 'Implementation Revision r8'")
        if path.name == "final-report.tex" and "report edition 1.0" not in low:
            errors.append(f"{entry}: expected 'Report Edition 1.0'")
    return errors


def pdftotext(pdf: Path) -> tuple[str, list[str]]:
    try:
        result = subprocess.run(
            ["pdftotext", str(pdf), "-"],
            check=True,
            capture_output=True,
            text=True,
        )
    except FileNotFoundError:
        return "", [f"{relative(pdf)}: pdftotext not found"]
    except subprocess.CalledProcessError as exc:
        return "", [f"{relative(pdf)}: pdftotext failed: {exc.stderr.strip()}"]
    return result.stdout, []


def check_doc(path: Path, strict: bool = False) -> list[str]:
    errors: list[str] = []
    if not path.is_absolute():
        path = ROOT / path
    if not path.is_file():
        return [f"{relative(path)}: missing document"]
    if path.suffix.lower() != ".tex":
        return [f"{relative(path)}: --doc expects a .tex source"]

    rel = relative(path)
    text = read_text(path)
    pdf = path.with_suffix(".pdf")
    pdf_text = ""
    if pdf.is_file():
        pdf_text, pdf_errors = pdftotext(pdf)
        errors.extend(pdf_errors)

    haystack = text
    if pdf_text:
        haystack += "\n" + pdf_text

    for sentinel in DOC_SENTINELS.get(rel, []):
        if sentinel not in haystack:
            errors.append(f"{rel}: missing sentinel {sentinel!r}")

    errors.extend(scan_forbidden(rel, text, allow_naming=rel == NAMING_DOC))
    if pdf_text:
        # pdftotext cannot scope a table, so the one document that renders the
        # forbidden-names table allows the naming strings anywhere in its PDF.
        # The .tex source stays scoped by the marker block.
        errors.extend(
            scan_forbidden(
                f"{rel} (PDF)",
                pdf_text,
                allow_naming=rel == NAMING_DOC,
                whole_document=rel == NAMING_DOC,
            )
        )

    if strict and pdf_text:
        for marker in ("Pending", "TODO", "TBD", "??"):
            if marker in pdf_text:
                errors.append(f"{rel} (PDF): placeholder marker {marker!r}")
    return errors


def matrix_header(rows: list[tuple]) -> tuple[int, dict[str, int]] | None:
    for index, row in enumerate(rows[:15]):
        headers: dict[str, int] = {}
        for column, value in enumerate(row):
            if value is None:
                continue
            label = str(value).strip().lower()
            if label:
                headers[label] = column
        joined = " ".join(headers)
        if "campus" in joined and ("status" in joined or "id" in joined):
            return index, headers
    return None


def load_workbook_rows(path: Path) -> tuple[list[list[tuple]], list[str]]:
    try:
        from openpyxl import load_workbook
    except ImportError:
        return [], [
            "openpyxl is required for matrix checks; run with "
            "'uv run --with openpyxl==3.1.5 python tools/check_project.py --submission'"
        ]
    try:
        workbook = load_workbook(path, read_only=True, data_only=True)
    except Exception as exc:
        return [], [f"{relative(path)}: cannot read workbook: {exc}"]
    return [
        list(sheet.iter_rows(values_only=True)) for sheet in workbook.worksheets
    ], []


def check_traceability() -> list[str]:
    path = ROOT / "01-Requirements" / "traceability-matrix.xlsx"
    if not path.is_file():
        return [f"missing matrix: {relative(path)}"]
    try:
        from openpyxl import load_workbook
    except ImportError:
        return [
            (
                "openpyxl is required for matrix checks; run with "
                "'uv run --with openpyxl==3.1.5 python tools/check_project.py --traceability'"
            )
        ]
    try:
        workbook = load_workbook(path, read_only=True, data_only=True)
    except Exception as exc:
        return [f"{relative(path)}: cannot read workbook: {exc}"]

    name = relative(path)
    if TRACEABILITY_SHEET not in workbook.sheetnames:
        return [f"{name}: missing sheet {TRACEABILITY_SHEET!r}"]

    rows = list(workbook[TRACEABILITY_SHEET].iter_rows(values_only=True))
    if not rows:
        return [f"{name}: sheet {TRACEABILITY_SHEET!r} is empty"]

    errors: list[str] = []
    header = [str(value).strip() if value is not None else "" for value in rows[0]]
    for column in TRACEABILITY_COLUMNS:
        if column not in header:
            errors.append(f"{name}: missing column {column!r}")

    id_column = header.index("Requirement ID") if "Requirement ID" in header else None
    status_column = header.index("Status") if "Status" in header else None

    seen: set[str] = set()
    for row_number, row in enumerate(rows[1:], start=2):
        row_id = ""
        if (
            id_column is not None
            and id_column < len(row)
            and row[id_column] is not None
        ):
            row_id = str(row[id_column]).strip()
        status = ""
        if (
            status_column is not None
            and status_column < len(row)
            and row[status_column] is not None
        ):
            status = str(row[status_column]).strip()
        if not row_id and not status:
            continue
        if row_id:
            seen.add(row_id)
        if status not in TRACEABILITY_STATUSES:
            label = row_id or f"row {row_number}"
            errors.append(
                f"{name}: {label}: status {status or 'missing'!r} is not allowed"
            )

    for requirement in TRACEABILITY_IDS:
        if requirement not in seen:
            errors.append(f"{name}: missing requirement {requirement}")

    for row_number, row in enumerate(rows, start=1):
        for value in row:
            if not isinstance(value, str):
                continue
            for match in TRACEABILITY_STALE_RE.finditer(value):
                errors.append(f"{name}:{row_number}: stale string {match.group(0)!r}")
    return errors


def check_matrices(strict: bool) -> list[str]:
    if not strict:
        return []
    errors: list[str] = check_traceability()
    test_matrix = ROOT / "05-Verification/test-matrix.xlsx"
    traceability = ROOT / "01-Requirements/traceability-matrix.xlsx"
    for path in (test_matrix, traceability):
        if not path.is_file():
            errors.append(f"missing matrix: {relative(path)}")
    if errors:
        return errors

    sheets, workbook_errors = load_workbook_rows(test_matrix)
    errors.extend(workbook_errors)
    if sheets:
        found_header = False
        found_xc = False
        for rows in sheets:
            for row in rows:
                for value in row:
                    if isinstance(value, str) and re.fullmatch(
                        r"\s*XC-\d{3}\s*", value
                    ):
                        found_xc = True
            header = matrix_header(rows)
            if header is None:
                continue
            found_header = True
            header_index, headers = header
            status_column = next(
                (column for name, column in headers.items() if "status" in name), None
            )
            id_column = next(
                (
                    column
                    for name, column in headers.items()
                    if name in {"id", "test id", "test"}
                ),
                None,
            )
            if status_column is None:
                errors.append(f"{relative(test_matrix)}: missing Status column")
                continue
            for row in rows[header_index + 1 :]:
                status = row[status_column] if status_column < len(row) else None
                if status is None or str(status).strip() == "":
                    continue
                value = str(status).strip().lower()
                if value not in {"verified", "limitation"}:
                    row_id = ""
                    if id_column is not None and id_column < len(row):
                        row_id = str(row[id_column] or "").strip()
                    errors.append(
                        f"{relative(test_matrix)}: {row_id or 'row'}: status "
                        f"{str(status).strip()!r} is not final"
                    )
        if not found_header:
            errors.append(
                f"{relative(test_matrix)}: no header row with Campus and Status"
            )
        if not found_xc:
            errors.append(f"{relative(test_matrix)}: no XC-* test row")

    for path in (test_matrix, traceability):
        sheets, workbook_errors = load_workbook_rows(path)
        errors.extend(workbook_errors)
        for rows in sheets:
            for row in rows:
                for value in row:
                    if isinstance(value, str):
                        errors.extend(
                            scan_forbidden(relative(path), value, allow_naming=False)
                        )
    return errors


def register_cell(row: dict[str, str], column: str) -> str:
    value = row.get(column)
    return value.strip() if isinstance(value, str) else ""


def check_register() -> list[str]:
    path = ROOT / REGISTER_FILE
    rel = relative(path)
    if not path.is_file():
        return [f"missing address register: {rel}"]
    try:
        with path.open(encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            fieldnames = list(reader.fieldnames or [])
            rows = list(enumerate(reader, start=2))
    except (OSError, csv.Error, UnicodeDecodeError) as exc:
        return [f"{rel}: {exc}"]

    errors: list[str] = []
    expected = ",".join(REGISTER_HEADER)
    if fieldnames != REGISTER_HEADER:
        return [f"{rel}: header must be {expected!r}"]
    if not rows:
        return [f"{rel}: register is empty"]

    seen: dict[tuple[str, str, str], int] = {}
    vlan_coverage: set[tuple[str, int]] = set()

    for number, row in rows:
        if None in row:
            errors.append(f"{rel}:{number}: row has more fields than the header")
        site = register_cell(row, "site").upper()
        device = register_cell(row, "device")
        vlan = register_cell(row, "vlan")
        address = register_cell(row, "address")
        assignment = register_cell(row, "assignment")
        if not any(register_cell(row, column) for column in REGISTER_HEADER):
            continue

        if site not in REGISTER_SITES:
            errors.append(f"{rel}:{number}: site {site or 'missing'!r} is not A or B")
        if not device:
            errors.append(f"{rel}:{number}: missing device")
        elif site in REGISTER_SITES and not device.startswith(f"{site}-"):
            errors.append(
                f"{rel}:{number}: device {device!r} does not start with {site}-"
            )
        if not address:
            errors.append(f"{rel}:{number}: missing address")
        if assignment not in REGISTER_ASSIGNMENTS:
            errors.append(
                f"{rel}:{number}: assignment {assignment or 'missing'!r} is not "
                f"one of {', '.join(sorted(REGISTER_ASSIGNMENTS))}"
            )
        if vlan:
            if not vlan.isdigit():
                errors.append(f"{rel}:{number}: vlan {vlan!r} is not numeric")
            else:
                vlan_coverage.add((site, int(vlan)))
        if address:
            key = (site, vlan, address.lower())
            if key in seen:
                errors.append(
                    f"{rel}:{number}: duplicate (site, vlan, address) "
                    f"{site}/{vlan or '-'}/{address} also at row {seen[key]}"
                )
            else:
                seen[key] = number

    for site in REGISTER_SITES:
        for vlan in REGISTER_ROUTED_VLANS:
            if (site, vlan) not in vlan_coverage:
                errors.append(f"{rel}: site {site} has no row for routed VLAN {vlan}")

    for sentinel in REGISTER_SENTINELS:
        found = False
        for _, row in rows:
            if register_cell(row, "site").upper() != sentinel["site"]:
                continue
            if register_cell(row, "device") != sentinel["device"]:
                continue
            if register_cell(row, "address") != sentinel["address"]:
                continue
            if "vlan" in sentinel and register_cell(row, "vlan") != sentinel["vlan"]:
                continue
            if (
                "interface" in sentinel
                and register_cell(row, "interface") != sentinel["interface"]
            ):
                continue
            found = True
            break
        if not found:
            parts = [f"site {sentinel['site']}", f"device {sentinel['device']}"]
            if "interface" in sentinel:
                parts.append(f"interface {sentinel['interface']}")
            if "vlan" in sentinel:
                parts.append(f"VLAN {sentinel['vlan']}")
            parts.append(f"address {sentinel['address']}")
            errors.append(f"{rel}: missing sentinel row ({', '.join(parts)})")

    for number, row in rows:
        for column, raw in row.items():
            values = raw if isinstance(raw, list) else [raw]
            label = column if column is not None else "extra fields"
            for value in values:
                if not isinstance(value, str):
                    continue
                for match in TOKEN_RE.finditer(value):
                    errors.append(
                        f"{rel}:{number}: column {label}: forbidden string "
                        f"{match.group(0)!r}"
                    )
    return errors


def check_evidence(strict: bool) -> list[str]:
    if not strict:
        return []
    errors: list[str] = []
    evidence_dir = ROOT / "05-Verification/evidence"
    if not evidence_dir.is_dir():
        return [f"missing evidence directory: {relative(evidence_dir)}"]
    readme = evidence_dir / "README.md"
    if not readme.is_file():
        errors.append("missing 05-Verification/evidence/README.md")

    matrix = ROOT / "05-Verification/test-matrix.xlsx"
    if not matrix.is_file():
        return errors + ["missing 05-Verification/test-matrix.xlsx"]

    sheets, workbook_errors = load_workbook_rows(matrix)
    errors.extend(workbook_errors)
    test_ids: set[str] = set()
    verified: set[str] = set()
    for rows in sheets:
        header = matrix_header(rows)
        if header is None:
            continue
        header_index, headers = header
        id_column = next(
            (
                column
                for name, column in headers.items()
                if name in {"id", "test id", "test"}
            ),
            None,
        )
        status_column = next(
            (column for name, column in headers.items() if "status" in name), None
        )
        if id_column is None:
            continue
        for row in rows[header_index + 1 :]:
            if id_column >= len(row):
                continue
            test_id = str(row[id_column] or "").strip()
            if not test_id:
                continue
            test_ids.add(test_id)
            status = ""
            if status_column is not None and status_column < len(row):
                status = str(row[status_column] or "").strip().lower()
            if status == "verified":
                verified.add(test_id)

    files = sorted(
        (
            path
            for path in evidence_dir.iterdir()
            if path.is_file()
            and path.name not in {"README.md", ".gitkeep"}
            and not path.name.startswith(".")
        ),
        key=lambda path: path.name,
    )
    evidence_by_test: dict[str, list[Path]] = {}
    for path in files:
        match = EVIDENCE_RE.match(path.name)
        if not match:
            errors.append(
                f"05-Verification/evidence/{path.name}: invalid evidence name"
            )
            continue
        test_id = match.group("test")
        evidence_by_test.setdefault(test_id, []).append(path)
        if test_ids and test_id not in test_ids:
            errors.append(
                f"05-Verification/evidence/{path.name}: test id {test_id!r} is not in the matrix"
            )

    for test_id in sorted(verified):
        if not evidence_by_test.get(test_id):
            errors.append(f"test {test_id}: status Verified but no evidence file")
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument(
        "--all", action="store_true", help="check the canonical scaffold"
    )
    group.add_argument("--doc", type=Path, help="check one .tex document")
    group.add_argument(
        "--traceability",
        action="store_true",
        help="check the requirements traceability matrix",
    )
    group.add_argument(
        "--register",
        action="store_true",
        help="check the address register",
    )
    group.add_argument(
        "--submission", action="store_true", help="run strict submission checks"
    )
    args = parser.parse_args(argv)

    errors: list[str] = list(SENTINEL_ERRORS)
    if args.doc is not None:
        errors.extend(check_doc(args.doc))
        label = relative(args.doc if args.doc.is_absolute() else ROOT / args.doc)
    elif args.traceability:
        errors.extend(check_traceability())
        label = "traceability"
    elif args.register:
        errors.extend(check_register())
        label = "register"
    else:
        strict = args.submission
        errors.extend(check_required(strict))
        errors.extend(check_forbidden(strict))
        errors.extend(check_stubs(strict))
        errors.extend(check_versions(strict))
        errors.extend(check_matrices(strict))
        errors.extend(check_register())
        errors.extend(check_evidence(strict))
        if strict:
            for entry in canonical_tex_docs(strict):
                path = ROOT / entry
                if path.is_file():
                    errors.extend(check_doc(path, strict=True))
        else:
            for entry in DOC_SENTINELS:
                path = ROOT / entry
                if path.is_file():
                    errors.extend(check_doc(path))
        label = "submission" if strict else "scaffold"

    if errors:
        errors = list(dict.fromkeys(errors))
        for error in errors:
            print(f"FAIL: {error}")
        print(f"FAIL: {label} check found {len(errors)} problem(s)")
        return 1
    print(f"PASS: {label} check")
    return 0


if __name__ == "__main__":
    sys.exit(main())
