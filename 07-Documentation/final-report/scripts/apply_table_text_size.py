#!/usr/bin/env python3
"""Set table-cell paragraphs to 10 pt without changing tight-list styles."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

STYLE_NAME = "Table Text"
TNR = "Times New Roman"
SIZE = 10
WIDE_TABLE_COLUMNS = 10
WIDE_TABLE_MARGIN_TWIPS = 28
TABLE_MARGIN_TWIPS = 28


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
    if margins is None:
        margins = OxmlElement("w:tblCellMar")
        table_properties.append(margins)
    for side, value in (("top", 0), ("left", twips), ("bottom", 0), ("right", twips)):
        element = margins.find(qn(f"w:{side}"))
        if element is None:
            element = OxmlElement(f"w:{side}")
            margins.append(element)
        element.set(qn("w:w"), str(value))
        element.set(qn("w:type"), "dxa")


def _protect_table_rows(table) -> None:
    for row in table.rows:
        properties = row._tr.get_or_add_trPr()
        if properties.find(qn("w:cantSplit")) is None:
            properties.append(OxmlElement("w:cantSplit"))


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
    _keep_captions_with_content(document)
    count = 0
    for table in document.tables:
        if _is_form_table(table):
            continue
        if len(table.columns) >= WIDE_TABLE_COLUMNS:
            _set_cell_margins(table, WIDE_TABLE_MARGIN_TWIPS)
        else:
            _set_cell_margins(table, TABLE_MARGIN_TWIPS)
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
                        run.font.size = Pt(SIZE)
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
    print(f"Styled {count} table-cell paragraphs at {SIZE} pt in {args.docx}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
