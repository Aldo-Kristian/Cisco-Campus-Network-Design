#!/usr/bin/env python3
"""Check a UIB report DOCX for page geometry, body typography, and footer."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from docx import Document

CM_TOLERANCE = 0.05
FONT_TOLERANCE = 0.1
EXPECTED_PAGE = (21.0, 29.7)
EXPECTED_MARGINS = {
    "left": 4.0,
    "top": 4.0,
    "right": 3.0,
    "bottom": 3.0,
}
EXPECTED_FOOTER = "Universitas Internasional Batam"


class CheckFailure(Exception):
    pass


def _cm(value):
    if value is None:
        return None
    return round(value.cm, 2)


def _check_cm(label: str, actual, expected: float) -> str:
    measured = _cm(actual)
    if measured is None or abs(measured - expected) > CM_TOLERANCE:
        raise CheckFailure(f"{label}: got {measured} cm, expected {expected:.1f} cm")
    return f"OK   {label}: {measured:.2f} cm"


def _footer_text(section) -> str:
    lines = []
    for paragraph in section.footer.paragraphs:
        lines.append(paragraph.text)
    return "\n".join(lines).strip()


def check(path: Path) -> list[str]:
    if not path.is_file():
        raise CheckFailure(f"file not found: {path}")

    document = Document(str(path))
    if not document.sections:
        raise CheckFailure("document has no sections")

    # The first section is the cover, whose margins are a deliberate exception.
    main = document.sections[1] if len(document.sections) > 1 else document.sections[0]
    results: list[str] = []

    width = _cm(main.page_width)
    height = _cm(main.page_height)
    if width is None or height is None:
        raise CheckFailure("main section has no page size")
    if abs(width - EXPECTED_PAGE[0]) > CM_TOLERANCE:
        raise CheckFailure(
            f"main section page width: got {width} cm, expected {EXPECTED_PAGE[0]} cm"
        )
    if abs(height - EXPECTED_PAGE[1]) > CM_TOLERANCE:
        raise CheckFailure(
            f"main section page height: got {height} cm, expected {EXPECTED_PAGE[1]} cm"
        )
    results.append(f"OK   main section page: {width:.2f} x {height:.2f} cm")

    for side, expected in EXPECTED_MARGINS.items():
        results.append(
            _check_cm(
                f"main section {side} margin",
                getattr(main, f"{side}_margin"),
                expected,
            )
        )

    normal = document.styles["Normal"]
    font_name = normal.font.name
    if font_name != "Times New Roman":
        raise CheckFailure(
            f"Normal font: got {font_name!r}, expected 'Times New Roman'"
        )
    results.append("OK   Normal font: Times New Roman")

    font_size = normal.font.size
    if font_size is None or abs(font_size.pt - 12.0) > FONT_TOLERANCE:
        measured = None if font_size is None else round(font_size.pt, 2)
        raise CheckFailure(f"Normal font size: got {measured} pt, expected 12 pt")
    results.append(f"OK   Normal font size: {font_size.pt:.1f} pt")

    spacing = normal.paragraph_format.line_spacing
    if spacing is None or abs(float(spacing) - 2.0) > 0.01:
        raise CheckFailure(
            f"Normal line spacing: got {spacing!r}, expected 2.0 (double)"
        )
    results.append("OK   Normal line spacing: 2.0")

    footer = _footer_text(main)
    if EXPECTED_FOOTER not in footer:
        raise CheckFailure(f"footer: {EXPECTED_FOOTER!r} not found in {footer!r}")
    results.append(f"OK   footer contains: {EXPECTED_FOOTER}")

    return results


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("docx", type=Path, help="DOCX file to inspect")
    args = parser.parse_args(argv)

    try:
        results = check(args.docx)
    except CheckFailure as error:
        print(f"FAIL: {args.docx}")
        print(f"  - {error}")
        return 1

    for line in results:
        print(line)
    print(f"PASS: {args.docx}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
