#!/usr/bin/env python3
"""Inventory table and figure captions and verify prose cross-references."""

from __future__ import annotations

import re
import sys
from pathlib import Path

REPORT_DIR = Path(__file__).resolve().parent.parent
SOURCE_DIRS = [REPORT_DIR / "chapters", REPORT_DIR / "appendices"]

TABLE_CAPTION_RE = re.compile(r"^: Tabel (L?\d+\.\d+)\b", re.MULTILINE)
FIGURE_RE = re.compile(r"^!\[Gambar (\d+\.\d+)\b", re.MULTILINE)
TABLE_ROW_RE = re.compile(r"^\|")
CAPTION_LINE_RE = re.compile(r"^(?::\s*Tabel|!\[Gambar)")
PROSE_SKIP_RE = re.compile(r"^(?::\s*Tabel|!\[Gambar|\|)")


def sources() -> list[Path]:
    paths: list[Path] = []
    for directory in SOURCE_DIRS:
        if directory.is_dir():
            paths.extend(sorted(directory.glob("*.qmd")))
    return paths


def prose_lines(text: str) -> str:
    return "\n".join(
        line for line in text.splitlines() if not PROSE_SKIP_RE.match(line)
    )


def check_file(path: Path) -> tuple[list[str], list[str]]:
    text = path.read_text(encoding="utf-8")
    failures: list[str] = []
    inventory: list[str] = []

    tables = TABLE_CAPTION_RE.findall(text)
    figures = FIGURE_RE.findall(text)
    prose = prose_lines(text)

    for label in tables:
        if not re.search(rf"Tabel {re.escape(label)}\b", prose):
            failures.append(f"{path.name}: Tabel {label} is not referenced in prose")
        inventory.append(f"{path.name}: Tabel {label}")

    for label in figures:
        if not re.search(rf"Gambar {re.escape(label)}\b", prose):
            failures.append(f"{path.name}: Gambar {label} is not referenced in prose")
        inventory.append(f"{path.name}: Gambar {label}")

    caption_lines = [
        index
        for index, line in enumerate(text.splitlines())
        if CAPTION_LINE_RE.match(line)
    ]
    lines = text.splitlines()
    table_rows = [index for index, line in enumerate(lines) if TABLE_ROW_RE.match(line)]
    for index in caption_lines:
        if lines[index].startswith(":") and not any(
            row in (index + 1, index + 2) for row in table_rows
        ):
            failures.append(f"{path.name}:{index + 1}: table caption has no table")

    duplicates = {label for label in tables if tables.count(label) > 1}
    for label in sorted(duplicates):
        failures.append(f"{path.name}: duplicate table label Tabel {label}")

    return failures, inventory


def main() -> int:
    failures: list[str] = []
    inventory: list[str] = []
    for path in sources():
        file_failures, file_inventory = check_file(path)
        failures.extend(file_failures)
        inventory.extend(file_inventory)

    for item in inventory:
        print(f"INFO {item}")

    if failures:
        for failure in failures:
            print(f"FAIL {failure}")
        print(f"Ringkasan: {len(failures)} gagal")
        return 1

    print(f"Ringkasan: {len(inventory)} caption, semua tertaut dan lengkap")
    return 0


if __name__ == "__main__":
    sys.exit(main())
