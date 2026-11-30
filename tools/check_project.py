#!/usr/bin/env python3
"""Project structure, naming, version, and submission checks."""

from __future__ import annotations

import argparse
import csv
import ipaddress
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

TEST_MATRIX_FILE = "05-Verification/test-matrix.xlsx"
TEST_SHEET = "Test Matrix"
TEST_COLUMNS = [
    "Test ID",
    "Campus",
    "Area",
    "Requirement",
    "Test Description",
    "Command / Action",
    "Expected Result",
    "Actual Result",
    "Status",
    "Evidence File",
    "Tester",
    "Test Date",
    "Notes",
]
TEST_IDS = [
    *(f"L2-{number:03d}" for number in range(1, 8)),
    *(f"L3-{number:03d}" for number in range(1, 14)),
    *(f"DHCP-{number:03d}" for number in range(1, 6)),
    *(f"V6-{number:03d}" for number in range(1, 15)),
    *(f"FHRP-{number:03d}" for number in range(1, 6)),
    *(f"SEC-{number:03d}" for number in range(1, 8)),
    *(f"WLAN-{number:03d}" for number in range(1, 8)),
    *(f"MGMT-{number:03d}" for number in range(1, 4)),
    *(f"XC-{number:03d}" for number in range(1, 9)),
]
TEST_AREAS = {"L2", "L3", "DHCP", "V6", "FHRP", "SEC", "WLAN", "MGMT", "XC"}
TEST_CAMPUS_VALUES = {"A", "B", "Both"}
TEST_STATUSES = {"Not Run", "Verified", "Limitation"}
TEST_XC_CAMPUS = {
    "XC-001": "Both",
    "XC-002": "A",
    "XC-003": "B",
    "XC-004": "B",
    "XC-005": "B",
    "XC-006": "Both",
    "XC-007": "Both",
    "XC-008": "A",
}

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
REGISTER_VLAN_NAMES = (10, 20, 30, 40, 50, 60, 70, 80, 90, 99)
REGISTER_IPV6_VLANS = (10, 20, 30, 40, 50, 60)
REGISTER_ASSIGNMENTS = {"static", "dhcp", "reserved", "virtual", "transit"}
REGISTER_SLOT_DEVICES = {"DNS-SRV", "OPS-SRV"}
REGISTER_EXTERNAL_DEVICES = {
    "A-EDGE-R1",
    "A-ISP-R1",
    "A-INET-SRV",
    "B-EDGE-R1",
    "B-ISP-R1",
}
REGISTER_RANGE_LIMIT = 1024
REGISTER_V4_NETS = {
    "A": ipaddress.ip_network("10.30.0.0/16"),
    "B": ipaddress.ip_network("10.31.0.0/16"),
}
REGISTER_V6_NETS = {
    "A": ipaddress.ip_network("2001:DB8:3000::/48"),
    "B": ipaddress.ip_network("2001:DB8:3001::/48"),
}
REGISTER_EXTERNAL_PREFIX = {
    ipaddress.ip_network("203.0.113.0/24"): "/30",
    ipaddress.ip_network("198.51.100.0/24"): "/24",
}
REGISTER_EXTERNAL_NETS = tuple(REGISTER_EXTERNAL_PREFIX)
REGISTER_SENTINELS = [
    {
        "site": "A",
        "device": "A-CORE-SW1",
        "vlan": "100",
        "address": "10.30.100.9",
        "prefix": "/30",
    },
    {
        "site": "B",
        "device": "B-CORE-SW2",
        "vlan": "100",
        "address": "10.31.100.10",
        "prefix": "/30",
    },
    {
        "site": "A",
        "device": "A-EDGE-R1",
        "interface": "G0/2",
        "address": "203.0.113.2",
        "prefix": "/30",
    },
    {
        "site": "B",
        "device": "B-EDGE-R1",
        "interface": "G0/2",
        "address": "203.0.113.6",
        "prefix": "/30",
    },
    {
        "site": "A",
        "device": "A-ISP-R1",
        "interface": "G0/2",
        "address": "203.0.113.9",
        "prefix": "/30",
    },
    {
        "site": "B",
        "device": "B-ISP-R1",
        "interface": "G0/1",
        "address": "203.0.113.10",
        "prefix": "/30",
    },
    {"site": "A", "device": "A-INET-SRV", "address": "198.51.100.10", "prefix": "/24"},
    {
        "site": "A",
        "device": "A-CORE-SW1",
        "interface": "F0/24",
        "address": "10.30.100.1",
        "prefix": "/30",
    },
    {
        "site": "A",
        "device": "A-EDGE-R1",
        "interface": "G0/0",
        "address": "10.30.100.2",
        "prefix": "/30",
    },
    {
        "site": "A",
        "device": "A-CORE-SW2",
        "interface": "F0/24",
        "address": "10.30.100.5",
        "prefix": "/30",
    },
    {
        "site": "A",
        "device": "A-EDGE-R1",
        "interface": "G0/1",
        "address": "10.30.100.6",
        "prefix": "/30",
    },
    {
        "site": "B",
        "device": "B-CORE-SW1",
        "interface": "F0/24",
        "address": "10.31.100.1",
        "prefix": "/30",
    },
    {
        "site": "B",
        "device": "B-EDGE-R1",
        "interface": "G0/0",
        "address": "10.31.100.2",
        "prefix": "/30",
    },
    {
        "site": "B",
        "device": "B-CORE-SW2",
        "interface": "F0/24",
        "address": "10.31.100.5",
        "prefix": "/30",
    },
    {
        "site": "B",
        "device": "B-EDGE-R1",
        "interface": "G0/1",
        "address": "10.31.100.6",
        "prefix": "/30",
    },
    {
        "site": "A",
        "device": "A-DHCP-DNS-SRV",
        "address": "10.30.70.10",
        "prefix": "/24",
    },
    {"site": "A", "device": "A-WEB-SRV", "address": "10.30.70.12", "prefix": "/24"},
    {
        "site": "B",
        "device": "B-DHCP-DNS-SRV",
        "address": "10.31.70.10",
        "prefix": "/24",
    },
    {"site": "B", "device": "B-WEB-SRV", "address": "10.31.70.12", "prefix": "/24"},
    {"site": "A", "device": "A-PC-MGMT", "address": "10.30.99.30", "prefix": "/24"},
    {"site": "B", "device": "B-PC-MGMT", "address": "10.31.99.30", "prefix": "/24"},
    {
        "site": "A",
        "device": "A-WLC",
        "interface": "management",
        "address": "10.30.99.20",
        "prefix": "/24",
    },
    {
        "site": "B",
        "device": "B-WLC",
        "interface": "management",
        "address": "10.31.99.20",
        "prefix": "/24",
    },
    {
        "site": "A",
        "device": "A-ACC-F1",
        "interface": "SVI99",
        "address": "10.30.99.10",
        "prefix": "/24",
    },
    {
        "site": "B",
        "device": "B-ACC-F1",
        "interface": "SVI99",
        "address": "10.31.99.10",
        "prefix": "/24",
    },
    {
        "site": "A",
        "device": "A-ACC-SHARED",
        "interface": "SVI99",
        "address": "10.30.99.14",
        "prefix": "/24",
    },
    {
        "site": "B",
        "device": "B-ACC-SHARED",
        "interface": "SVI99",
        "address": "10.31.99.14",
        "prefix": "/24",
    },
    {
        "site": "A",
        "device": "A-CORE-SW1",
        "vlan": "10",
        "address": "2001:DB8:3000:10::1",
        "prefix": "/64",
    },
    {
        "site": "A",
        "device": "A-CORE-SW2",
        "vlan": "10",
        "address": "2001:DB8:3000:10::2",
        "prefix": "/64",
    },
    {
        "site": "A",
        "device": "A-CORE-SW1",
        "vlan": "60",
        "address": "2001:DB8:3000:60::1",
        "prefix": "/64",
    },
    {
        "site": "A",
        "device": "A-CORE-SW2",
        "vlan": "60",
        "address": "2001:DB8:3000:60::2",
        "prefix": "/64",
    },
    {
        "site": "B",
        "device": "B-CORE-SW1",
        "vlan": "10",
        "address": "2001:DB8:3001:10::1",
        "prefix": "/64",
    },
    {
        "site": "B",
        "device": "B-CORE-SW2",
        "vlan": "10",
        "address": "2001:DB8:3001:10::2",
        "prefix": "/64",
    },
    {
        "site": "B",
        "device": "B-CORE-SW1",
        "vlan": "60",
        "address": "2001:DB8:3001:60::1",
        "prefix": "/64",
    },
    {
        "site": "B",
        "device": "B-CORE-SW2",
        "vlan": "60",
        "address": "2001:DB8:3001:60::2",
        "prefix": "/64",
    },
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
EVIDENCE_RE = re.compile(
    r"^EV-(?P<test>.+?)-(?P<seq>\d{2})"
    r"(?:__(?P<suffix>[A-Za-z0-9._-]+))?"
    r"\.(?P<ext>png|txt|pdf|log)$"
)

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


def check_tests(strict: bool = False) -> list[str]:
    path = ROOT / TEST_MATRIX_FILE
    name = relative(path)
    if not path.is_file():
        return [f"missing matrix: {name}"]
    try:
        from openpyxl import load_workbook
    except ImportError:
        return [
            (
                "openpyxl is required for matrix checks; run with "
                "'uv run --with openpyxl==3.1.5 python tools/check_project.py --tests'"
            )
        ]
    try:
        workbook = load_workbook(path, read_only=True, data_only=True)
    except Exception as exc:
        return [f"{name}: cannot read workbook: {exc}"]

    if TEST_SHEET not in workbook.sheetnames:
        return [f"{name}: missing sheet {TEST_SHEET!r}"]

    rows = list(workbook[TEST_SHEET].iter_rows(values_only=True))
    if not rows:
        return [f"{name}: sheet {TEST_SHEET!r} is empty"]

    errors: list[str] = []
    header = [str(value).strip() if value is not None else "" for value in rows[0]]
    for column in TEST_COLUMNS:
        if column not in header:
            errors.append(f"{name}: missing column {column!r}")
    if errors:
        return errors

    columns = {column: header.index(column) for column in TEST_COLUMNS}

    def cell(row: tuple, column: str) -> str:
        index = columns[column]
        if index >= len(row) or row[index] is None:
            return ""
        return str(row[index]).strip()

    evidence_dir = ROOT / "05-Verification/evidence"
    seen: dict[str, int] = {}
    xc_seen: set[str] = set()

    for row_number, row in enumerate(rows[1:], start=2):
        test_id = cell(row, "Test ID")
        campus = cell(row, "Campus")
        area = cell(row, "Area")
        status = cell(row, "Status")
        evidence = cell(row, "Evidence File")
        notes = cell(row, "Notes")
        if not any(cell(row, column) for column in TEST_COLUMNS):
            continue
        if not test_id:
            errors.append(f"{name}:{row_number}: missing Test ID")
            continue
        if test_id in seen:
            errors.append(
                f"{name}:{row_number}: duplicate Test ID {test_id!r} "
                f"also at row {seen[test_id]}"
            )
        seen[test_id] = row_number

        if test_id not in TEST_IDS:
            errors.append(f"{name}:{row_number}: unknown Test ID {test_id!r}")
        if area not in TEST_AREAS:
            errors.append(
                f"{name}:{row_number}: area {area or 'missing'!r} is not allowed"
            )
        elif "-" in test_id and area != test_id.split("-", 1)[0]:
            errors.append(
                f"{name}:{row_number}: area {area!r} does not match Test ID {test_id!r}"
            )
        if campus not in TEST_CAMPUS_VALUES:
            errors.append(
                f"{name}:{row_number}: campus {campus or 'missing'!r} is not A, B, or Both"
            )
        if status not in TEST_STATUSES:
            errors.append(
                f"{name}:{row_number}: status {status or 'missing'!r} is not allowed"
            )

        if test_id in TEST_XC_CAMPUS:
            xc_seen.add(test_id)
            expected_campus = TEST_XC_CAMPUS[test_id]
            if campus != expected_campus:
                errors.append(
                    f"{name}:{row_number}: {test_id} campus {campus or 'missing'!r} "
                    f"must be {expected_campus!r}"
                )
        elif campus == "Both":
            command = cell(row, "Command / Action")
            expected = cell(row, "Expected Result")
            if "At Campus B" not in command or "At Campus B" not in expected:
                errors.append(
                    f"{name}:{row_number}: {test_id}: Both scope requires explicit "
                    "Campus B command and expected result"
                )

        for column in TEST_COLUMNS:
            value = cell(row, column)
            if value:
                errors.extend(scan_forbidden(name, value, allow_naming=False))

        if not strict:
            continue
        if status == "Verified":
            tokens = [
                token.strip() for token in re.split(r"[;,]", evidence) if token.strip()
            ]
            matches = [match for token in tokens if (match := EVIDENCE_RE.match(token))]
            if not matches:
                errors.append(
                    f"{name}:{row_number}: {test_id}: Verified requires an evidence "
                    "file named EV-<test>-<nn>.<ext> or "
                    "EV-<test>-<nn>__<suffix>.<ext>"
                )
            for match in matches:
                token = match.group(0)
                if match.group("test") != test_id:
                    errors.append(
                        f"{name}:{row_number}: {test_id}: evidence {token!r} "
                        "does not belong to this test"
                    )
                elif not (evidence_dir / token).is_file():
                    errors.append(
                        f"{name}:{row_number}: {test_id}: evidence file "
                        f"{token!r} does not exist"
                    )
        elif status == "Limitation":
            if not notes:
                errors.append(
                    f"{name}:{row_number}: {test_id}: Limitation requires a "
                    "reason in Notes"
                )
        elif status == "Not Run":
            errors.append(
                f"{name}:{row_number}: {test_id}: Not Run is not a final "
                "submission status"
            )

    for test_id in TEST_IDS:
        if test_id not in seen:
            errors.append(f"{name}: missing test {test_id}")

    for test_id in TEST_XC_CAMPUS:
        if test_id not in xc_seen:
            errors.append(f"{name}: missing inter-campus test {test_id}")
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


def expand_register_address(text: str) -> tuple[list[str], str | None]:
    """Return the addresses covered by one value, expanding an IPv4 a-b range."""
    text = text.strip()
    if "-" not in text:
        return [text], None
    start_text, _, end_text = text.partition("-")
    try:
        start = ipaddress.IPv4Address(start_text.strip())
        end = ipaddress.IPv4Address(end_text.strip())
    except ValueError:
        return [text], None
    if end < start:
        return [], f"range {text!r} ends before it starts"
    span = int(end) - int(start) + 1
    if span > REGISTER_RANGE_LIMIT:
        return [], f"range {text!r} spans {span} addresses (max {REGISTER_RANGE_LIMIT})"
    return [
        str(ipaddress.IPv4Address(int(start) + offset)) for offset in range(span)
    ], None


def register_prefix(address: str, vlan: str) -> str | None:
    try:
        value = ipaddress.ip_address(address)
    except ValueError:
        return None
    if value.version == 6:
        return "/64"
    if value in REGISTER_V4_NETS["A"] or value in REGISTER_V4_NETS["B"]:
        if vlan == "100":
            return "/30"
        return "/24" if vlan else "/30"
    for network, prefix in REGISTER_EXTERNAL_PREFIX.items():
        if value in network:
            return prefix
    return None


def register_site(address: str) -> str | None:
    try:
        value = ipaddress.ip_address(address)
    except ValueError:
        return None
    for site, network in REGISTER_V4_NETS.items():
        if value in network:
            return site
    for site, network in REGISTER_V6_NETS.items():
        if value in network:
            return site
    return None


def check_register() -> list[str]:
    path = ROOT / REGISTER_FILE
    rel = relative(path)
    if not path.is_file():
        return [f"missing address register: {rel}"]
    try:
        with path.open(encoding="utf-8-sig", newline="") as handle:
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

    def has_binding(
        site: str,
        vlan: str,
        address: str,
        *,
        device: str | None = None,
        prefix: str | None = None,
        assignment: str | None = None,
    ) -> bool:
        for _, candidate in rows:
            if register_cell(candidate, "site") != site:
                continue
            if register_cell(candidate, "vlan") != vlan:
                continue
            if register_cell(candidate, "address") != address:
                continue
            if device is not None and register_cell(candidate, "device") != device:
                continue
            if (
                prefix is not None
                and register_cell(candidate, "prefix_or_mask") != prefix
            ):
                continue
            if (
                assignment is not None
                and register_cell(candidate, "assignment") != assignment
            ):
                continue
            return True
        return False

    seen_addresses: dict[tuple[str, str, str], int] = {}
    seen_bindings: dict[tuple[str, str, str, str, str], int] = {}

    for number, row in rows:
        if None in row:
            errors.append(f"{rel}:{number}: row has more fields than the header")
        site = register_cell(row, "site")
        device = register_cell(row, "device")
        interface = register_cell(row, "interface")
        vlan = register_cell(row, "vlan")
        address = register_cell(row, "address")
        prefix = register_cell(row, "prefix_or_mask")
        assignment = register_cell(row, "assignment")
        if not any(register_cell(row, column) for column in REGISTER_HEADER):
            continue

        vlan_key = str(int(vlan)) if vlan.isdigit() else vlan
        addresses, range_error = (
            expand_register_address(address) if address else ([], None)
        )
        if range_error:
            errors.append(f"{rel}:{number}: {range_error}")

        if site not in REGISTER_SITES:
            errors.append(f"{rel}:{number}: site {site or 'missing'!r} is not A or B")
        if not device:
            errors.append(f"{rel}:{number}: missing device")
        elif device in REGISTER_SLOT_DEVICES:
            if assignment != "reserved":
                errors.append(
                    f"{rel}:{number}: slot device {device!r} requires assignment "
                    "'reserved'"
                )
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
        if vlan and not vlan.isdigit():
            errors.append(f"{rel}:{number}: vlan {vlan!r} is not numeric")

        for candidate in addresses:
            try:
                ipaddress.ip_address(candidate)
            except ValueError:
                errors.append(f"{rel}:{number}: invalid address {candidate!r}")
                break
            key = (site, vlan_key, candidate.lower())
            if key in seen_addresses:
                errors.append(
                    f"{rel}:{number}: duplicate (site, vlan, address) "
                    f"{site}/{vlan_key or '-'}/{candidate} also at row "
                    f"{seen_addresses[key]}"
                )
                break
            seen_addresses[key] = number

        for candidate in addresses:
            try:
                value = ipaddress.ip_address(candidate)
            except ValueError:
                continue
            expected_prefix = register_prefix(candidate, vlan_key)
            if expected_prefix is not None and prefix != expected_prefix:
                errors.append(
                    f"{rel}:{number}: address {candidate} expects prefix "
                    f"{expected_prefix}, found {prefix or 'missing'!r}"
                )
                break
            if any(value in network for network in REGISTER_EXTERNAL_NETS):
                if device not in REGISTER_EXTERNAL_DEVICES:
                    errors.append(
                        f"{rel}:{number}: external address {candidate} on "
                        f"unexpected device {device or 'missing'!r}"
                    )
                    break
                continue
            expected_site = register_site(candidate)
            if expected_site is None:
                errors.append(
                    f"{rel}:{number}: address {candidate} is outside the documented "
                    "ranges"
                )
                break
            if expected_site != site:
                errors.append(
                    f"{rel}:{number}: address {candidate} belongs to site "
                    f"{expected_site}, not {site or 'missing'}"
                )
                break

        if addresses and assignment not in {"virtual", "dhcp", "reserved"}:
            candidate = addresses[0]
            family = "ipv6" if ":" in candidate else "ipv4"
            binding_key = (site, device, interface, vlan_key, family)
            if binding_key in seen_bindings:
                errors.append(
                    f"{rel}:{number}: duplicate (device, interface, vlan) binding "
                    f"{device}/{interface}/{vlan_key or '-'} also at row "
                    f"{seen_bindings[binding_key]}"
                )
            else:
                seen_bindings[binding_key] = number

    for site in REGISTER_SITES:
        prefix_base = "10.30" if site == "A" else "10.31"
        v6_base = "3000" if site == "A" else "3001"
        core1 = f"{site}-CORE-SW1"
        core2 = f"{site}-CORE-SW2"
        for vlan in REGISTER_VLAN_NAMES:
            vip = f"{prefix_base}.{vlan}.1"
            if not has_binding(
                site, str(vlan), vip, prefix="/24", assignment="virtual"
            ):
                errors.append(f"{rel}: site {site} VLAN {vlan}: missing HSRP VIP {vip}")
            for device, offset in ((core1, "2"), (core2, "3")):
                address = f"{prefix_base}.{vlan}.{offset}"
                if not has_binding(
                    site,
                    str(vlan),
                    address,
                    device=device,
                    prefix="/24",
                    assignment="static",
                ):
                    errors.append(
                        f"{rel}: site {site} VLAN {vlan}: missing core binding "
                        f"{device} {address}"
                    )
        for device, address in (
            (core1, f"{prefix_base}.100.9"),
            (core2, f"{prefix_base}.100.10"),
        ):
            if not has_binding(site, "100", address, device=device, prefix="/30"):
                errors.append(
                    f"{rel}: site {site} VLAN 100: missing core binding "
                    f"{device} {address}"
                )
        for vlan in REGISTER_IPV6_VLANS:
            for device, suffix in ((core1, "1"), (core2, "2")):
                address = f"2001:DB8:{v6_base}:{vlan}::{suffix}"
                if not has_binding(
                    site,
                    str(vlan),
                    address,
                    device=device,
                    prefix="/64",
                    assignment="static",
                ):
                    errors.append(
                        f"{rel}: site {site} VLAN {vlan}: missing IPv6 core binding "
                        f"{device} {address}"
                    )

    for sentinel in REGISTER_SENTINELS:
        found = False
        for _, row in rows:
            if register_cell(row, "site") != sentinel["site"]:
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
            if (
                "prefix" in sentinel
                and register_cell(row, "prefix_or_mask") != sentinel["prefix"]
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
            if "prefix" in sentinel:
                parts.append(f"prefix {sentinel['prefix']}")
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
        "--tests",
        action="store_true",
        help="check the verification test matrix",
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
    elif args.tests:
        errors.extend(check_tests(strict=False))
        label = "tests"
    elif args.register:
        errors.extend(check_register())
        label = "register"
    else:
        strict = args.submission
        errors.extend(check_required(strict))
        errors.extend(check_forbidden(strict))
        errors.extend(check_stubs(strict))
        errors.extend(check_versions(strict))
        errors.extend(check_tests(strict=strict))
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
