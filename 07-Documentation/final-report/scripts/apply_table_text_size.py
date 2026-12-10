#!/usr/bin/env python3
"""Set table typography, fix OOXML table order, and format figure captions."""

from __future__ import annotations

import argparse
import copy
import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

STYLE_NAME = "Table Text"
TNR = "Times New Roman"
SIZE = 10
WIDE_SIZE = 8
WIDE_TABLE_COLUMNS = 10
WIDE_TABLE_MARGIN_TWIPS = 28
NORMAL_TABLE_MARGIN_TWIPS = 72
FIGURE_PREFIX_RE = re.compile(r"^(Gambar\s+\d+\.\d+)\s*(.*)$")
HEADING_SIZES = {
    "Heading 1": 14,
    "Heading 2": 12,
    "Heading 3": 12,
    "Heading 4": 12,
    "Heading 5": 12,
    "Heading 6": 12,
}

TBLPR_SUCCESSORS = (
    "w:tblLook",
    "w:tblCaption",
    "w:tblDescription",
    "w:tblPrChange",
)
CANT_SPLIT_SUCCESSORS = (
    "w:trHeight",
    "w:tblHeader",
    "w:tblCellSpacing",
    "w:jc",
    "w:hidden",
    "w:ins",
    "w:del",
    "w:trPrChange",
)
TBL_HEADER_SUCCESSORS = (
    "w:tblCellSpacing",
    "w:jc",
    "w:hidden",
    "w:ins",
    "w:del",
    "w:trPrChange",
)


def _table_text_style(document: Document):
    try:
        style = document.styles[STYLE_NAME]
    except KeyError:
        style = document.styles.add_style(STYLE_NAME, WD_STYLE_TYPE.PARAGRAPH)
        style.base_style = document.styles["Normal"]

    style.font.name = TNR
    style.font.size = Pt(SIZE)
    r_pr = style.element.get_or_add_rPr()
    r_fonts = r_pr.get_or_add_rFonts()
    for attribute in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        r_fonts.set(qn(attribute), TNR)
    paragraph = style.paragraph_format
    paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
    paragraph.line_spacing = 1.0
    paragraph.first_line_indent = Cm(0)
    paragraph.space_before = Pt(0)
    paragraph.space_after = Pt(0)
    return style


def _set_cell_margins(table, twips: int) -> None:
    table_properties = table._tbl.tblPr
    margins = table_properties.find(qn("w:tblCellMar"))
    if margins is not None:
        table_properties.remove(margins)
    else:
        margins = OxmlElement("w:tblCellMar")
    table_properties.insert_element_before(margins, *TBLPR_SUCCESSORS)
    for side, value in (("top", 0), ("left", twips), ("bottom", 0), ("right", twips)):
        element = margins.find(qn(f"w:{side}"))
        if element is None:
            element = OxmlElement(f"w:{side}")
            margins.append(element)
        element.set(qn("w:w"), str(value))
        element.set(qn("w:type"), "dxa")


def _insert_row_flag(properties, tag: str, successors: tuple[str, ...]) -> None:
    existing = properties.find(qn(tag))
    if existing is not None:
        properties.remove(existing)
    properties.insert_element_before(OxmlElement(tag), *successors)


def _protect_table_rows(table) -> None:
    for index, row in enumerate(table.rows):
        properties = row._tr.get_or_add_trPr()
        _insert_row_flag(properties, "w:cantSplit", CANT_SPLIT_SUCCESSORS)
        if index == 0:
            _insert_row_flag(properties, "w:tblHeader", TBL_HEADER_SUCCESSORS)


def _format_figure_captions(document: Document) -> None:
    for paragraph in document.paragraphs:
        if paragraph.style.name != "Image Caption":
            continue
        text = paragraph.text.strip()
        match = FIGURE_PREFIX_RE.match(text)
        if match is None:
            continue
        prefix, title = match.groups()
        for run in list(paragraph.runs):
            paragraph._p.remove(run._r)
        prefix_run = paragraph.add_run(f"{prefix} ")
        prefix_run.font.bold = True
        prefix_run.font.italic = True
        if title:
            paragraph.add_run(title)


def _keep_captions_with_content(document: Document) -> None:
    paragraphs = document.paragraphs
    for index, paragraph in enumerate(paragraphs):
        if paragraph.style.name == "Table Caption":
            paragraph.paragraph_format.keep_with_next = True
            paragraph.paragraph_format.keep_together = True
            paragraph.paragraph_format.space_after = Pt(6)
        if paragraph.style.name == "Image Caption":
            paragraph.paragraph_format.keep_together = True
            if index > 0:
                image = paragraphs[index - 1]
                image.paragraph_format.keep_with_next = True
                image.paragraph_format.keep_together = True


def _normalize_headings(document: Document) -> None:
    # LibreOffice imports the linked Pandoc heading character styles and
    # renders the theme accent colour and Carlito instead of the black Times
    # New Roman paragraph style. Direct run formatting wins in every renderer.
    for paragraph in document.paragraphs:
        size = HEADING_SIZES.get(paragraph.style.name)
        if size is None:
            continue
        for run in paragraph.runs:
            run.font.name = TNR
            run.font.size = Pt(size)
            run.font.bold = True
            run.font.color.rgb = RGBColor(0, 0, 0)
            r_fonts = run._element.get_or_add_rPr().get_or_add_rFonts()
            for attribute in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
                r_fonts.set(qn(attribute), TNR)


def _split_appendix_section(document: Document) -> None:
    # UIB appendix pages use 4/2/2/2 cm margins and no UIB footer. Splitting
    # the body here also makes report.pdf page numbers match the final report,
    # so the static lists can use report.pdf without a second pass.
    if len(document.sections) > 1:
        return
    heading = next(
        (
            paragraph
            for paragraph in document.paragraphs
            if paragraph.style.name == "Heading 1"
            and paragraph.text.strip().lower().startswith("lampiran 1:")
        ),
        None,
    )
    if heading is None:
        return
    previous = heading._p.getprevious()
    while previous is not None and previous.tag != qn("w:p"):
        previous = previous.getprevious()
    if previous is None:
        return
    paragraph_properties = previous.find(qn("w:pPr"))
    if paragraph_properties is None:
        paragraph_properties = OxmlElement("w:pPr")
        previous.insert(0, paragraph_properties)
    if paragraph_properties.find(qn("w:sectPr")) is not None:
        return

    section_properties = copy.deepcopy(document.sections[-1]._sectPr)
    paragraph_properties.append(section_properties)
    heading.paragraph_format.page_break_before = False

    appendix = document.sections[-1]
    appendix.page_width = Cm(21)
    appendix.page_height = Cm(29.7)
    appendix.left_margin = Cm(4)
    appendix.right_margin = Cm(2)
    appendix.top_margin = Cm(2)
    appendix.bottom_margin = Cm(2)
    appendix.header_distance = Cm(1.5)
    appendix.footer_distance = Cm(2)
    for reference in appendix._sectPr.findall(qn("w:footerReference")):
        appendix._sectPr.remove(reference)
    appendix.footer.is_linked_to_previous = False
    for paragraph in appendix.footer.paragraphs:
        paragraph.text = ""


def _is_form_table(table) -> bool:
    for row in table.rows:
        for cell in row.cells:
            for paragraph in cell.paragraphs:
                if paragraph.style.name in {"Field", "Signature"}:
                    return True
    return False


def apply(path: Path) -> int:
    document = Document(str(path))
    style = _table_text_style(document)
    _normalize_headings(document)
    _keep_captions_with_content(document)
    _format_figure_captions(document)
    _split_appendix_section(document)
    count = 0
    for table in document.tables:
        if _is_form_table(table):
            continue
        wide = len(table.columns) >= WIDE_TABLE_COLUMNS
        cell_margin = WIDE_TABLE_MARGIN_TWIPS if wide else NORMAL_TABLE_MARGIN_TWIPS
        font_size = WIDE_SIZE if wide else SIZE
        _set_cell_margins(table, cell_margin)
        _protect_table_rows(table)
        for row in table.rows:
            for cell in row.cells:
                for paragraph in cell.paragraphs:
                    paragraph.style = style
                    paragraph.paragraph_format.first_line_indent = Cm(0)
                    paragraph.paragraph_format.line_spacing = 1.0
                    paragraph.paragraph_format.space_before = Pt(0)
                    paragraph.paragraph_format.space_after = Pt(0)
                    for run in paragraph.runs:
                        run.font.name = TNR
                        run.font.size = Pt(font_size)
                    count += 1
    document.save(str(path))
    return count


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("docx", type=Path, help="DOCX to update in place")
    args = parser.parse_args(argv)

    if not args.docx.is_file():
        print(f"FAIL: file not found: {args.docx}", file=sys.stderr)
        return 1

    count = apply(args.docx)
    print(f"Styled {count} table-cell paragraphs in {args.docx}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
