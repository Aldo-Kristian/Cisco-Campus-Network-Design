#!/usr/bin/env python3
"""Merge the front matter and body, then set page numbering and footers."""

from __future__ import annotations

import argparse
import copy
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt
from docxcompose.composer import Composer

FOOTER_TEXT = "Universitas Internasional Batam"
TNR = "Times New Roman"
PAGE_NUMBER_SIZE = 12
FOOTER_TEXT_WIDTH = Cm(14)
FOOTER_CENTER_TAB = Cm(7)
BODY_STYLE_NAMES = [
    "Body Text",
    "First Paragraph",
    "Compact",
    "Table Text",
    "Table Caption",
    "Image Caption",
    "Captioned Figure",
    "Bibliography",
    "Heading 1",
    "Heading 2",
    "Heading 3",
    "Heading 4",
    "Heading 5",
    "Heading 6",
    "Heading 1 Char",
    "Heading 2 Char",
    "Heading 3 Char",
    "Heading 4 Char",
    "Heading 5 Char",
    "Heading 6 Char",
]


def _clear_paragraph(paragraph) -> None:
    for child in list(paragraph._p):
        if child.tag == qn("w:pPr"):
            continue
        paragraph._p.remove(child)


def _format_run(run, *, size: float, bold: bool = False) -> None:
    run.font.name = TNR
    run.font.size = Pt(size)
    run.font.bold = bold
    r_fonts = run._element.get_or_add_rPr().get_or_add_rFonts()
    for attribute in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        r_fonts.set(qn(attribute), TNR)


def _add_page_field(paragraph, *, size: float = PAGE_NUMBER_SIZE) -> None:
    run = paragraph.add_run()
    _format_run(run, size=size)
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instruction = OxmlElement("w:instrText")
    instruction.set(qn("xml:space"), "preserve")
    instruction.text = " PAGE "
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    cached = OxmlElement("w:t")
    cached.text = "1"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    for element in (begin, instruction, separate, cached, end):
        run._r.append(element)


def _prepare_paragraph(paragraph, alignment) -> None:
    _clear_paragraph(paragraph)
    paragraph.alignment = alignment
    paragraph.paragraph_format.first_line_indent = Cm(0)
    paragraph.paragraph_format.left_indent = Cm(0)
    paragraph.paragraph_format.right_indent = Cm(0)
    paragraph.paragraph_format.line_spacing = 1.0
    paragraph.paragraph_format.space_before = Pt(0)
    paragraph.paragraph_format.space_after = Pt(0)


def _add_footer_text(paragraph) -> None:
    run = paragraph.add_run(FOOTER_TEXT)
    _format_run(run, size=10, bold=True)


def _configure_footer(section, *, page_number: bool, footer_text: bool) -> None:
    section.footer.is_linked_to_previous = False
    paragraph = section.footer.paragraphs[0]
    if not page_number and not footer_text:
        _prepare_paragraph(paragraph, WD_ALIGN_PARAGRAPH.CENTER)
        return

    if not page_number:
        _prepare_paragraph(paragraph, WD_ALIGN_PARAGRAPH.RIGHT)
        _add_footer_text(paragraph)
        return

    _prepare_paragraph(paragraph, WD_ALIGN_PARAGRAPH.LEFT)
    paragraph.paragraph_format.tab_stops.add_tab_stop(
        FOOTER_CENTER_TAB, WD_TAB_ALIGNMENT.CENTER
    )
    paragraph.paragraph_format.tab_stops.add_tab_stop(
        FOOTER_TEXT_WIDTH, WD_TAB_ALIGNMENT.RIGHT
    )
    paragraph.add_run("\t")
    _add_page_field(paragraph)
    if footer_text:
        paragraph.add_run("\t")
        _add_footer_text(paragraph)


def _configure_header(section, *, page_number: bool) -> None:
    section.header.is_linked_to_previous = False
    paragraph = section.header.paragraphs[0]
    alignment = WD_ALIGN_PARAGRAPH.RIGHT if page_number else WD_ALIGN_PARAGRAPH.LEFT
    _prepare_paragraph(paragraph, alignment)
    if page_number:
        _add_page_field(paragraph)


def _configure_first_page_footer(section) -> None:
    section.first_page_footer.is_linked_to_previous = False
    paragraph = section.first_page_footer.paragraphs[0]
    _prepare_paragraph(paragraph, WD_ALIGN_PARAGRAPH.LEFT)
    paragraph.paragraph_format.tab_stops.add_tab_stop(
        FOOTER_CENTER_TAB, WD_TAB_ALIGNMENT.CENTER
    )
    paragraph.paragraph_format.tab_stops.add_tab_stop(
        FOOTER_TEXT_WIDTH, WD_TAB_ALIGNMENT.RIGHT
    )
    paragraph.add_run("\t")
    _add_page_field(paragraph)
    paragraph.add_run("\t")
    _add_footer_text(paragraph)


def _configure_chapter_section(section) -> None:
    section.different_first_page_header_footer = True
    _configure_header(section, page_number=True)
    _configure_footer(section, page_number=False, footer_text=True)
    section.first_page_header.is_linked_to_previous = False
    _prepare_paragraph(section.first_page_header.paragraphs[0], WD_ALIGN_PARAGRAPH.LEFT)
    _configure_first_page_footer(section)


def _set_page_numbering(section, *, fmt: str, start: int | None) -> None:
    sect_pr = section._sectPr
    existing = sect_pr.find(qn("w:pgNumType"))
    if existing is not None:
        sect_pr.remove(existing)
    numbering = OxmlElement("w:pgNumType")
    numbering.set(qn("w:fmt"), fmt)
    if start is not None:
        numbering.set(qn("w:start"), str(start))
    columns = sect_pr.find(qn("w:cols"))
    if columns is not None:
        columns.addprevious(numbering)
    else:
        sect_pr.append(numbering)


def _clear_page_numbering(section) -> None:
    sect_pr = section._sectPr
    existing = sect_pr.find(qn("w:pgNumType"))
    if existing is not None:
        sect_pr.remove(existing)


def _copy_body_styles(front, body) -> None:
    # docxcompose lets the master win on every conflicting style. The front
    # matter template carries stock heading and body styles, so the body's
    # definitions (page break before headings, spacing, caption typography)
    # must replace them before composing or the body paginates differently.
    source = {
        style.style_id: style.element
        for style in body.styles
        if style.style_id is not None
    }
    target_root = front.styles.element
    target = {
        element.get(qn("w:styleId")): element
        for element in target_root.findall(qn("w:style"))
    }
    for name in BODY_STYLE_NAMES:
        try:
            style_id = body.styles[name].style_id
        except KeyError:
            continue
        element = source.get(style_id)
        if element is None:
            continue
        replacement = copy.deepcopy(element)
        existing = target.get(style_id)
        if existing is not None:
            existing.addprevious(replacement)
            target_root.remove(existing)
        else:
            target_root.append(replacement)
        target[style_id] = replacement


def merge(front_path: Path, body_path: Path, out_path: Path) -> Path:
    front = Document(str(front_path))
    body = Document(str(body_path))
    _copy_body_styles(front, body)
    front.add_section(WD_SECTION.NEW_PAGE)

    composer = Composer(front)
    composer.append(body)
    composer.save(str(out_path))

    document = Document(str(out_path))
    if len(document.sections) != 9:
        raise RuntimeError(
            f"expected 9 sections after merge, got {len(document.sections)}"
        )

    # The stock Footer style carries centre/right tabs at 8.25/16.5 cm. They
    # compete with the tab stops used to place the page number and footer text.
    document.styles["Footer"].paragraph_format.tab_stops.clear_all()

    _clear_page_numbering(document.sections[0])
    _configure_header(document.sections[0], page_number=False)
    _configure_footer(document.sections[0], page_number=False, footer_text=False)

    _set_page_numbering(document.sections[1], fmt="lowerRoman", start=2)
    _configure_header(document.sections[1], page_number=False)
    _configure_footer(document.sections[1], page_number=True, footer_text=False)

    _set_page_numbering(document.sections[2], fmt="lowerRoman", start=None)
    _configure_header(document.sections[2], page_number=False)
    _configure_footer(document.sections[2], page_number=True, footer_text=True)

    for index, section in enumerate(document.sections[3:8], start=3):
        _set_page_numbering(section, fmt="decimal", start=1 if index == 3 else None)
        _configure_chapter_section(section)

    appendix = document.sections[8]
    appendix.left_margin = Cm(4)
    appendix.right_margin = Cm(2)
    appendix.top_margin = Cm(2)
    appendix.bottom_margin = Cm(2)
    appendix.header_distance = Cm(1.5)
    appendix.footer_distance = Cm(2)
    appendix.different_first_page_header_footer = False
    _set_page_numbering(appendix, fmt="decimal", start=None)
    _configure_header(appendix, page_number=False)
    _configure_footer(appendix, page_number=False, footer_text=False)

    document.save(str(out_path))
    return out_path


def main(argv: list[str] | None = None) -> int:
    base = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--front",
        type=Path,
        default=base / "front-matter.docx",
        help="front matter DOCX (default: ../front-matter.docx)",
    )
    parser.add_argument(
        "--body",
        type=Path,
        default=base / "report.docx",
        help="body DOCX (default: ../report.docx)",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=base / "final-report.docx",
        help="merged DOCX (default: ../final-report.docx)",
    )
    args = parser.parse_args(argv)

    for path in (args.front, args.body):
        if not path.is_file():
            print(f"FAIL: file not found: {path}", file=sys.stderr)
            return 1

    try:
        output = merge(args.front, args.body, args.out)
    except RuntimeError as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1

    print(f"Wrote {output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
