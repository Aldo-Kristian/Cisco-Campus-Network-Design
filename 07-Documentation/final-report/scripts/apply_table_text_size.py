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
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from docx.table import Table
from docx.text.paragraph import Paragraph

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


def _split_body_sections(document: Document) -> None:
    # One section per chapter lets the first page use a bottom-centre page
    # number while later pages keep the top-right one. The appendix section
    # uses UIB's 4/2/2/2 cm margins and is not numbered in the final report.
    # Splitting before conversion also keeps report.pdf page numbers aligned
    # with the final document for the static lists.
    prefixes = ("BAB II ", "BAB III ", "BAB IV ", "BAB V ", "LAMPIRAN 1:")
    for heading in list(document.paragraphs):
        if heading.style.name != "Heading 1":
            continue
        text = heading.text.strip().upper()
        if not any(text.startswith(prefix) for prefix in prefixes):
            continue
        previous = heading._p.getprevious()
        while previous is not None and previous.tag != qn("w:p"):
            previous = previous.getprevious()
        if previous is None:
            continue
        paragraph_properties = previous.find(qn("w:pPr"))
        if paragraph_properties is None:
            paragraph_properties = OxmlElement("w:pPr")
            previous.insert(0, paragraph_properties)
        heading.paragraph_format.page_break_before = False
        if paragraph_properties.find(qn("w:sectPr")) is not None:
            continue
        paragraph_properties.append(copy.deepcopy(document.sections[-1]._sectPr))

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


def _set_footnote_numbering(document: Document) -> None:
    settings = document.settings.element
    footnote_properties = settings.find(qn("w:footnotePr"))
    if footnote_properties is None:
        footnote_properties = OxmlElement("w:footnotePr")
        for successor in ("w:endnotePr", "w:compat", "w:docVars", "w:rsids"):
            element = settings.find(qn(successor))
            if element is not None:
                element.addprevious(footnote_properties)
                break
        else:
            settings.append(footnote_properties)
    for tag in ("w:numFmt", "w:numStart", "w:numRestart"):
        existing = footnote_properties.find(qn(tag))
        if existing is not None:
            footnote_properties.remove(existing)
    number_format = OxmlElement("w:numFmt")
    number_format.set(qn("w:val"), "decimal")
    number_start = OxmlElement("w:numStart")
    number_start.set(qn("w:val"), "1")
    number_restart = OxmlElement("w:numRestart")
    number_restart.set(qn("w:val"), "continuous")
    for element in (number_format, number_start, number_restart):
        footnote_properties.append(element)

    for index, section in enumerate(document.sections):
        section_properties = section._sectPr
        section_footnotes = section_properties.find(qn("w:footnotePr"))
        if section_footnotes is None:
            section_footnotes = OxmlElement("w:footnotePr")
            section_properties.insert_element_before(
                section_footnotes,
                "w:endnotePr",
                "w:type",
                "w:pgSz",
                "w:pgMar",
                "w:pgNumType",
                "w:cols",
                "w:titlePg",
                "w:docGrid",
            )
        for tag in ("w:numFmt", "w:numStart", "w:numRestart"):
            existing = section_footnotes.find(qn(tag))
            if existing is not None:
                section_footnotes.remove(existing)
        fmt = OxmlElement("w:numFmt")
        fmt.set(qn("w:val"), "decimal")
        section_footnotes.append(fmt)
        if index == 0:
            start = OxmlElement("w:numStart")
            start.set(qn("w:val"), "1")
            section_footnotes.append(start)
        restart = OxmlElement("w:numRestart")
        restart.set(qn("w:val"), "continuous")
        section_footnotes.append(restart)


def _format_source_notes(document: Document) -> None:
    for paragraph in document.paragraphs:
        if not paragraph.text.strip().startswith("Sumber:"):
            continue
        paragraph.style = "Compact"
        paragraph.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
        paragraph.paragraph_format.first_line_indent = Cm(0)
        paragraph.paragraph_format.left_indent = Cm(0)
        paragraph.paragraph_format.line_spacing = 1.0
        paragraph.paragraph_format.space_before = Pt(0)
        paragraph.paragraph_format.space_after = Pt(0)
        for run in paragraph.runs:
            run.font.size = Pt(10)


def _force_table_starts(document: Document) -> None:
    prefixes = ("Tabel 4.1 ", "Tabel L2.1 ")
    for paragraph in document.paragraphs:
        if paragraph.style.name != "Table Caption":
            continue
        if paragraph.text.strip().startswith(prefixes):
            paragraph.paragraph_format.page_break_before = True


def _center_named_table_headers(document: Document) -> None:
    names = ("Tabel 2.3 ", "Tabel 2.4 ")
    pending = False
    for child in document.element.body.iterchildren():
        if child.tag == qn("w:p"):
            paragraph = Paragraph(child, document)
            pending = (
                paragraph.style.name == "Table Caption"
                and paragraph.text.strip().startswith(names)
            )
        elif child.tag == qn("w:tbl") and pending:
            table = Table(child, document)
            for cell in table.rows[0].cells:
                cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
                for paragraph in cell.paragraphs:
                    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pending = False


def _protect_hyphen_token(paragraph, token: str) -> None:
    for run in list(paragraph.runs):
        if token not in run.text:
            continue
        before, after = run.text.split(token, 1)
        prefix, suffix = token.split("-", 1)
        formatted = copy.deepcopy(run._r.get_or_add_rPr())
        run.text = f"{before}{prefix}"
        hyphen = OxmlElement("w:r")
        if formatted is not None:
            hyphen.append(copy.deepcopy(formatted))
        hyphen.append(OxmlElement("w:noBreakHyphen"))
        run._r.addnext(hyphen)
        tail = OxmlElement("w:r")
        if formatted is not None:
            tail.append(copy.deepcopy(formatted))
        text = OxmlElement("w:t")
        text.set(qn("xml:space"), "preserve")
        text.text = f"{suffix}{after}"
        tail.append(text)
        hyphen.addnext(tail)
        break


def _tighten_fault_table(document: Document) -> None:
    pending = False
    for child in document.element.body.iterchildren():
        if child.tag == qn("w:p"):
            paragraph = Paragraph(child, document)
            pending = (
                paragraph.style.name == "Table Caption"
                and paragraph.text.strip().startswith("Tabel 4.3 ")
            )
        elif child.tag == qn("w:tbl") and pending:
            table = Table(child, document)
            _set_cell_margins(table, 14)
            for row in table.rows:
                for cell in row.cells:
                    for paragraph in cell.paragraphs:
                        for run in paragraph.runs:
                            run.font.size = Pt(WIDE_SIZE)
                        _protect_hyphen_token(paragraph, "V6-002")
            pending = False


def _protect_table_token(document: Document, caption_prefix: str, token: str) -> None:
    pending = False
    for child in document.element.body.iterchildren():
        if child.tag == qn("w:p"):
            paragraph = Paragraph(child, document)
            pending = (
                paragraph.style.name == "Table Caption"
                and paragraph.text.strip().startswith(caption_prefix)
            )
        elif child.tag == qn("w:tbl") and pending:
            table = Table(child, document)
            for row in table.rows:
                for cell in row.cells:
                    for paragraph in cell.paragraphs:
                        _protect_hyphen_token(paragraph, token)
            pending = False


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
    _format_source_notes(document)
    _force_table_starts(document)
    _center_named_table_headers(document)
    _split_body_sections(document)
    _set_footnote_numbering(document)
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
    _tighten_fault_table(document)
    _protect_table_token(document, "Tabel L4.1 ", "PC-F1")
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
