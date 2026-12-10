#!/usr/bin/env python3
"""Check a UIB report DOCX for page geometry, body typography, and footer."""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.table import Table
from docx.text.paragraph import Paragraph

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
EXPECTED_TABLE_CAPTIONS = 34
EXPECTED_FIGURE_CAPTIONS = 3
EXPECTED_CAPTION_SIZE = 12.0
EXPECTED_TABLE_COUNT = 34
FULL_REPORT_TABLE_THRESHOLD = 10
WIDE_TABLE_COLUMNS = 10
WIDE_TABLE_MARGIN_TWIPS = 28
NORMAL_TABLE_MARGIN_TWIPS = 72
FIGURE_PREFIX_RE = re.compile(r"^Gambar\s+\d+\.\d+\s*$")
FORM_CELL_STYLES = {"Signature", "Signature Small", "Field"}
EXPECTED_FIGURE_WIDTH = 13.5
EXPECTED_LIST_COUNTS = {
    "DAFTAR ISI": 70,
    "DAFTAR TABEL": 34,
    "DAFTAR GAMBAR": 3,
    "DAFTAR LAMPIRAN": 6,
}
FRONT_MATTER_LABELS = {
    "ABSTRAK",
    "ABSTRACT",
    "KATA PENGANTAR",
    "UCAPAN TERIMA KASIH",
    "DAFTAR ISI",
    "DAFTAR TABEL",
    "DAFTAR GAMBAR",
    "DAFTAR LAMPIRAN",
}
EXPECTED_APPENDIX_MARGINS = {
    "left": 4.0,
    "right": 2.0,
    "top": 2.0,
    "bottom": 2.0,
}

TBLPR_ORDER = [
    "tblStyle",
    "tblpPr",
    "tblOverlap",
    "bidiVisual",
    "tblStyleRowBandSize",
    "tblStyleColBandSize",
    "tblW",
    "jc",
    "tblCellSpacing",
    "tblInd",
    "tblBorders",
    "shd",
    "tblLayout",
    "tblCellMar",
    "tblLook",
    "tblCaption",
    "tblDescription",
    "tblPrChange",
]
TRPR_ORDER = [
    "cnfStyle",
    "divId",
    "gridBefore",
    "gridAfter",
    "wBefore",
    "wAfter",
    "cantSplit",
    "trHeight",
    "tblHeader",
    "tblCellSpacing",
    "jc",
    "hidden",
    "ins",
    "del",
    "trPrChange",
]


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
    # In the merged report the front matter also carries the UIB footer, so the
    # body section is identified by its decimal page numbering. Single-section
    # files fall back to the body margins and footer.
    for section in document.sections:
        numbering = section._sectPr.find(qn("w:pgNumType"))
        if numbering is not None and numbering.get(qn("w:fmt")) == "decimal":
            return section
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


def _effective_italic(run, paragraph):
    if run.font.italic is not None:
        return run.font.italic
    return paragraph.style.font.italic


def _check_child_order(label: str, element, order: list[str]) -> None:
    rank = {qn(f"w:{name}"): index for index, name in enumerate(order)}
    last_rank = -1
    for child in element:
        child_rank = rank.get(child.tag)
        if child_rank is None:
            continue
        if child_rank < last_rank:
            name = child.tag.split("}")[-1]
            raise CheckFailure(f"{label}: {name} is out of schema order")
        last_rank = child_rank


def _check_captions(document: Document) -> list[str]:
    try:
        style = document.styles["Table Caption"]
    except KeyError:
        raise CheckFailure("Table Caption style is missing") from None
    if style.font.italic is not True:
        raise CheckFailure("Table Caption style is not italic")
    if (
        style.font.size is None
        or abs(style.font.size.pt - EXPECTED_CAPTION_SIZE) > FONT_TOLERANCE
    ):
        measured = None if style.font.size is None else round(style.font.size.pt, 2)
        raise CheckFailure(
            f"Table Caption size: got {measured} pt, expected "
            f"{EXPECTED_CAPTION_SIZE:.0f} pt"
        )
    if style.paragraph_format.alignment != WD_ALIGN_PARAGRAPH.LEFT:
        raise CheckFailure("Table Caption is not left-aligned")
    if abs(float(style.paragraph_format.line_spacing) - 1.0) > 0.01:
        raise CheckFailure("Table Caption line spacing is not single")

    image_style = document.styles["Image Caption"]
    if image_style.font.italic not in (None, False):
        raise CheckFailure("Image Caption style must be normal, not italic")

    table_captions = [
        paragraph
        for paragraph in document.paragraphs
        if paragraph.style.name == "Table Caption"
    ]
    if len(table_captions) != EXPECTED_TABLE_CAPTIONS:
        raise CheckFailure(
            f"table captions: got {len(table_captions)}, expected "
            f"{EXPECTED_TABLE_CAPTIONS}"
        )
    for paragraph in table_captions:
        text = paragraph.text.strip()
        if not text.startswith("Tabel ") or len(text) <= len("Tabel "):
            raise CheckFailure(f"table caption is empty or unlabelled: {text!r}")

    figure_captions = [
        paragraph
        for paragraph in document.paragraphs
        if paragraph.style.name == "Image Caption"
    ]
    if len(figure_captions) != EXPECTED_FIGURE_CAPTIONS:
        raise CheckFailure(
            f"figure captions: got {len(figure_captions)}, expected "
            f"{EXPECTED_FIGURE_CAPTIONS}"
        )
    for paragraph in figure_captions:
        if not paragraph.runs:
            raise CheckFailure("figure caption has no runs")
        prefix = paragraph.runs[0]
        if FIGURE_PREFIX_RE.match(prefix.text) is None:
            raise CheckFailure(
                f"figure caption prefix: got {prefix.text!r}, expected 'Gambar x.y'"
            )
        if not prefix.font.bold or not prefix.font.italic:
            raise CheckFailure(
                f"figure caption prefix {prefix.text!r} is not bold italic"
            )
        title = "".join(run.text for run in paragraph.runs[1:]).strip()
        if not title:
            raise CheckFailure(f"figure caption has no title: {paragraph.text!r}")
        for run in paragraph.runs[1:]:
            if _effective_italic(run, paragraph):
                raise CheckFailure(f"figure caption title run is italic: {run.text!r}")

    results = [
        f"OK   table captions: {EXPECTED_TABLE_CAPTIONS}, italic 12 pt left",
        f"OK   figure captions: {EXPECTED_FIGURE_CAPTIONS}, bold-italic prefix",
    ]
    return results


def _is_form_table(table) -> bool:
    for row in table.rows:
        for cell in row.cells:
            for paragraph in cell.paragraphs:
                if paragraph.style.name in FORM_CELL_STYLES:
                    return True
    return False


def _report_tables(document: Document):
    return [table for table in document.tables if not _is_form_table(table)]


def _table_captions(document: Document) -> list[str | None]:
    captions: list[str | None] = []
    current = None
    for child in document.element.body.iterchildren():
        if child.tag == qn("w:p"):
            paragraph = Paragraph(child, document)
            if paragraph.style.name == "Table Caption":
                current = paragraph.text.strip()
        elif child.tag == qn("w:tbl"):
            table = Table(child, document)
            if not _is_form_table(table):
                captions.append(current)
            current = None
    return captions


def _check_figures(document: Document) -> list[str]:
    style = document.styles["Captioned Figure"]
    indent = style.paragraph_format.first_line_indent
    if indent is not None and abs(indent.cm) > 0.01:
        raise CheckFailure(
            f"Captioned Figure first-line indent: got {indent.cm:.2f} cm, expected 0 cm"
        )
    if style.paragraph_format.alignment != WD_ALIGN_PARAGRAPH.CENTER:
        raise CheckFailure("Captioned Figure is not centred")

    for index, shape in enumerate(document.inline_shapes, start=1):
        width = round(shape.width.cm, 2)
        if width > EXPECTED_FIGURE_WIDTH + 0.01:
            raise CheckFailure(
                f"inline image {index} width: got {width} cm, expected at most "
                f"{EXPECTED_FIGURE_WIDTH} cm"
            )

    return [
        f"OK   figure width: at most {EXPECTED_FIGURE_WIDTH} cm, centred, no indent",
    ]


def _section_page_numbering(section):
    numbering = section._sectPr.find(qn("w:pgNumType"))
    if numbering is None:
        return None, None
    return numbering.get(qn("w:fmt")), numbering.get(qn("w:start"))


def _contains_page_field(part) -> bool:
    return " PAGE " in part._element.xml


def _body_page_count(pdf_path: Path) -> int | None:
    if not pdf_path.is_file():
        return None
    try:
        info = subprocess.run(
            ["pdfinfo", str(pdf_path)], check=True, capture_output=True, text=True
        ).stdout
        total = int(re.search(r"^Pages:\s+(\d+)$", info, re.MULTILINE).group(1))
        for page in range(1, min(total, 40) + 1):
            text = subprocess.run(
                [
                    "pdftotext",
                    "-layout",
                    "-f",
                    str(page),
                    "-l",
                    str(page),
                    str(pdf_path),
                    "-",
                ],
                check=True,
                capture_output=True,
                text=True,
            ).stdout
            normalised = re.sub(r"\s+", " ", text).strip()
            normalised = re.sub(r"^\d+\s+", "", normalised)
            if normalised.lower().startswith("bab i pendahuluan"):
                return total - page + 1
    except (OSError, subprocess.CalledProcessError, AttributeError, ValueError):
        return None
    return None


def _check_lists(document: Document, pdf_path: Path) -> list[str]:
    counts: dict[str, int] = {}
    entries: list[tuple[str, str, str]] = []
    current = None
    for paragraph in document.paragraphs:
        text = paragraph.text.strip()
        if paragraph.style.name == "Front Matter Heading":
            current = text if text in EXPECTED_LIST_COUNTS else None
            if current is not None:
                counts[current] = 0
            continue
        if current is None or paragraph.style.name != "List Entry":
            continue
        counts[current] += 1
        if "\t" not in text:
            raise CheckFailure(f"list entry has no page number: {text!r}")
        entry_text, page = text.rsplit("\t", 1)
        entries.append((current, entry_text.strip(), page.strip()))

    if counts != EXPECTED_LIST_COUNTS:
        raise CheckFailure(
            f"list entry counts: got {counts}, expected {EXPECTED_LIST_COUNTS}"
        )

    body_pages = _body_page_count(pdf_path)
    for list_name, entry_text, page in entries:
        if list_name == "DAFTAR ISI" and entry_text in FRONT_MATTER_LABELS:
            if re.fullmatch(r"[ivxlcdm]+", page) is None:
                raise CheckFailure(
                    f"front matter list page is not Roman: {entry_text!r} -> {page!r}"
                )
            continue
        if not page.isdigit():
            raise CheckFailure(f"list page is not numeric: {entry_text!r} -> {page!r}")
        number = int(page)
        if body_pages is not None and not 1 <= number <= body_pages:
            raise CheckFailure(
                f"list page out of range: {entry_text!r} -> {number}, "
                f"body pages 1-{body_pages}"
            )

    bound = (
        f"pages 1-{body_pages}"
        if body_pages is not None
        else "page bound skipped, no final PDF"
    )
    return [
        f"OK   list entries: TOC {counts['DAFTAR ISI']}, "
        f"tables {counts['DAFTAR TABEL']}, figures {counts['DAFTAR GAMBAR']}, "
        f"appendices {counts['DAFTAR LAMPIRAN']}",
        f"OK   list page numbers: Roman front matter, Arabic body ({bound})",
    ]


def _check_page_numbering(document: Document) -> list[str]:
    sections = document.sections
    if len(sections) != 9:
        raise CheckFailure(f"merged report sections: got {len(sections)}, expected 9")

    expected = [
        (None, None),
        ("lowerRoman", "2"),
        ("lowerRoman", None),
        ("decimal", "1"),
        ("decimal", None),
        ("decimal", None),
        ("decimal", None),
        ("decimal", None),
        ("decimal", None),
    ]
    for index, (section, (fmt, start)) in enumerate(zip(sections, expected), start=1):
        got_fmt, got_start = _section_page_numbering(section)
        if (got_fmt, got_start) != (fmt, start):
            raise CheckFailure(
                f"section {index} page numbering: got {got_fmt!r}/{got_start!r}, "
                f"expected {fmt!r}/{start!r}"
            )

    if _contains_page_field(sections[0].footer):
        raise CheckFailure("cover footer contains a page number")
    if _contains_page_field(sections[0].header):
        raise CheckFailure("cover header contains a page number")
    if not _contains_page_field(sections[1].footer):
        raise CheckFailure("front matter forms footer has no page number")
    if not _contains_page_field(sections[2].footer):
        raise CheckFailure("front matter list footer has no page number")

    for index, section in enumerate(sections[3:8], start=4):
        if not section.different_first_page_header_footer:
            raise CheckFailure(f"section {index} has no first-page variant")
        if _contains_page_field(section.first_page_header):
            raise CheckFailure(f"section {index} first-page header has a page number")
        if not _contains_page_field(section.first_page_footer):
            raise CheckFailure(f"section {index} first-page footer has no page number")
        if EXPECTED_FOOTER not in _footer_text(section):
            raise CheckFailure(f"section {index} footer has no UIB text")
        if not _contains_page_field(section.header):
            raise CheckFailure(f"section {index} header has no page number")
        if EXPECTED_FOOTER not in "\n".join(
            paragraph.text for paragraph in section.first_page_footer.paragraphs
        ):
            raise CheckFailure(f"section {index} first-page footer has no UIB text")

    appendix = sections[8]
    if appendix.different_first_page_header_footer:
        raise CheckFailure("appendix has a first-page variant")
    if _contains_page_field(appendix.header):
        raise CheckFailure("appendix header contains a page number")
    if _contains_page_field(appendix.footer):
        raise CheckFailure("appendix footer contains a page number")
    if EXPECTED_FOOTER in _footer_text(appendix):
        raise CheckFailure("appendix footer contains the UIB footer")

    for side, expected_value in EXPECTED_APPENDIX_MARGINS.items():
        _check_cm(
            f"appendix {side} margin",
            getattr(appendix, f"{side}_margin"),
            expected_value,
        )

    return [
        "OK   page numbering: 9 sections, chapter first pages bottom centre, "
        "later body pages top right, appendix unnumbered",
        "OK   appendix layout: 4/2/2/2 cm, no UIB footer",
    ]


def _check_tables(document: Document, *, report_mode: bool) -> list[str]:
    tables = _report_tables(document) if report_mode else document.tables
    if len(tables) != EXPECTED_TABLE_COUNT:
        raise CheckFailure(
            f"tables: got {len(tables)}, expected {EXPECTED_TABLE_COUNT}"
            + (" report tables" if report_mode else "")
        )
    captions = _table_captions(document)

    for index, table in enumerate(tables, start=1):
        _check_child_order(f"table {index} tblPr", table._tbl.tblPr, TBLPR_ORDER)
        if not table.rows:
            raise CheckFailure(f"table {index} has no rows")

        margins = table._tbl.tblPr.find(qn("w:tblCellMar"))
        if margins is None:
            raise CheckFailure(f"table {index} has no tblCellMar")
        caption = captions[index - 1] if captions else None
        expected_margin = (
            WIDE_TABLE_MARGIN_TWIPS
            if len(table.columns) >= WIDE_TABLE_COLUMNS
            else (
                14
                if caption is not None and caption.startswith("Tabel 4.3 ")
                else NORMAL_TABLE_MARGIN_TWIPS
            )
        )
        left = margins.find(qn("w:left"))
        if left is None or left.get(qn("w:w")) != str(expected_margin):
            measured = None if left is None else left.get(qn("w:w"))
            raise CheckFailure(
                f"table {index} left cell margin: got {measured}, "
                f"expected {expected_margin}"
            )

        for row_index, row in enumerate(table.rows):
            properties = row._tr.trPr
            if properties is None:
                raise CheckFailure(f"table {index} row {row_index} has no trPr")
            _check_child_order(
                f"table {index} row {row_index} trPr", properties, TRPR_ORDER
            )
            if properties.find(qn("w:cantSplit")) is None:
                raise CheckFailure(
                    f"table {index} row {row_index} is missing cantSplit"
                )

        header = table.rows[0]._tr.trPr.find(qn("w:tblHeader"))
        if header is None:
            raise CheckFailure(f"table {index} row 0 is missing tblHeader")

    results = [
        f"OK   tables: {EXPECTED_TABLE_COUNT}, header row repeat, ordered OOXML",
        "OK   table cell margins: 72 normal, 28 wide, 14 fault table",
    ]
    return results


def check(path: Path, *, report_mode: bool = False) -> list[str]:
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
    # are a deliberate exception to the body margins. A body-only DOCX starts
    # with the main section, so only a 3 cm top margin marks a cover.
    cover = document.sections[0]
    if _cm(cover.top_margin) == 3.0 and not _has_footer(cover):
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
    is_full_report = report_mode or (
        len(_report_tables(document)) >= FULL_REPORT_TABLE_THRESHOLD
    )
    if is_full_report:
        results.extend(_check_captions(document))
        results.extend(_check_tables(document, report_mode=report_mode))
        results.extend(_check_figures(document))
        if report_mode:
            results.extend(_check_lists(document, path.with_suffix(".pdf")))
            results.extend(_check_page_numbering(document))
    else:
        results.append("SKIP caption/table checks: not a full report")
    return results


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("docx", type=Path, help="DOCX file to inspect")
    parser.add_argument(
        "--report",
        action="store_true",
        help="check a merged report and skip front-matter form tables",
    )
    args = parser.parse_args(argv)

    try:
        results = check(args.docx, report_mode=args.report)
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
