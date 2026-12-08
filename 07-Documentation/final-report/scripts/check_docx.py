#!/usr/bin/env python3
"""Check a UIB report DOCX for page geometry, body typography, and footer."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH

CM_TOLERANCE = 0.05
FONT_TOLERANCE = 0.1
EXPECTED_PAGE = (21.0, 29.7)
EXPECTED_MARGINS = {
    "left": 4.0,
    "top": 4.0,
    "right": 3.0,
    "bottom": 3.0,
}
EXPECTED_COVER_MARGINS = {
    "left": 4.0,
    "right": 3.0,
    "top": 3.0,
    "bottom": 3.0,
}
EXPECTED_FOOTER = "Universitas Internasional Batam"
EXPECTED_FOOTER_SIZE = 10.0
EXPECTED_FOOTER_DISTANCE = 2.0
EXPECTED_FONT = "Times New Roman"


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


def _has_footer(section) -> bool:
    return EXPECTED_FOOTER in _footer_text(section)


def _select_body_section(document: Document):
    # The merged report has a cover section, a no-footer forms section, and a
    # body/front-matter section. The body section is the one with body margins
    # (4 cm top) and the UIB footer.
    for section in document.sections:
        if _cm(section.top_margin) == 4.0 and _has_footer(section):
            return section
    for section in document.sections:
        if _cm(section.top_margin) == 4.0:
            return section
    return document.sections[-1]


def _paragraph_alignment(paragraph):
    if paragraph.alignment is not None:
        return paragraph.alignment
    return paragraph.style.paragraph_format.alignment


def _run_value(run, paragraph, attribute):
    value = getattr(run.font, attribute)
    if value is not None:
        return value
    return getattr(paragraph.style.font, attribute)


def _check_footer(section) -> list[str]:
    footer = _footer_text(section)
    if EXPECTED_FOOTER not in footer:
        raise CheckFailure(f"footer: {EXPECTED_FOOTER!r} not found in {footer!r}")

    checked_runs = 0
    for paragraph in section.footer.paragraphs:
        if not paragraph.text.strip():
            continue
        if _paragraph_alignment(paragraph) != WD_ALIGN_PARAGRAPH.RIGHT:
            raise CheckFailure("footer paragraph is not right-aligned")
        for run in paragraph.runs:
            if not run.text.strip():
                continue
            font_name = _run_value(run, paragraph, "name")
            font_size = _run_value(run, paragraph, "size")
            bold = _run_value(run, paragraph, "bold")
            if font_name != EXPECTED_FONT:
                raise CheckFailure(
                    f"footer font: got {font_name!r}, expected {EXPECTED_FONT!r}"
                )
            if (
                font_size is None
                or abs(font_size.pt - EXPECTED_FOOTER_SIZE) > FONT_TOLERANCE
            ):
                measured = None if font_size is None else round(font_size.pt, 2)
                raise CheckFailure(
                    f"footer font size: got {measured} pt, expected "
                    f"{EXPECTED_FOOTER_SIZE:.0f} pt"
                )
            if not bold:
                raise CheckFailure("footer run is not bold")
            checked_runs += 1

    if checked_runs == 0:
        raise CheckFailure("footer contains no formatted text run")

    results = [
        f"OK   footer text: {EXPECTED_FOOTER}",
        "OK   footer style: Times New Roman 10 pt bold, right-aligned",
    ]
    return results


def check(path: Path) -> list[str]:
    if not path.is_file():
        raise CheckFailure(f"file not found: {path}")

    document = Document(str(path))
    if not document.sections:
        raise CheckFailure("document has no sections")

    results: list[str] = []

    for index, section in enumerate(document.sections, start=1):
        width = _cm(section.page_width)
        height = _cm(section.page_height)
        if width is None or height is None:
            raise CheckFailure(f"section {index} has no page size")
        if abs(width - EXPECTED_PAGE[0]) > CM_TOLERANCE:
            raise CheckFailure(
                f"section {index} page width: got {width} cm, expected "
                f"{EXPECTED_PAGE[0]} cm"
            )
        if abs(height - EXPECTED_PAGE[1]) > CM_TOLERANCE:
            raise CheckFailure(
                f"section {index} page height: got {height} cm, expected "
                f"{EXPECTED_PAGE[1]} cm"
            )
        results.append(f"OK   section {index} page: {width:.2f} x {height:.2f} cm")

    # In the report merge order the first section is the cover, whose margins
    # are a deliberate exception to the body margins.
    if len(document.sections) > 1:
        cover = document.sections[0]
        for side, expected in EXPECTED_COVER_MARGINS.items():
            results.append(
                _check_cm(
                    f"cover section {side} margin",
                    getattr(cover, f"{side}_margin"),
                    expected,
                )
            )

    main = _select_body_section(document)
    for side, expected in EXPECTED_MARGINS.items():
        results.append(
            _check_cm(
                f"main section {side} margin",
                getattr(main, f"{side}_margin"),
                expected,
            )
        )
    results.append(
        _check_cm(
            "main section footer distance",
            main.footer_distance,
            EXPECTED_FOOTER_DISTANCE,
        )
    )

    normal = document.styles["Normal"]
    font_name = normal.font.name
    if font_name != EXPECTED_FONT:
        raise CheckFailure(
            f"Normal font: got {font_name!r}, expected {EXPECTED_FONT!r}"
        )
    results.append(f"OK   Normal font: {EXPECTED_FONT}")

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

    results.extend(_check_footer(main))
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
