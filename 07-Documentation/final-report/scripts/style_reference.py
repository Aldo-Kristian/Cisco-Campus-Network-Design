#!/usr/bin/env python3
"""Apply the UIB DOCX styles to a Pandoc reference document."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

TNR = "Times New Roman"
FOOTER_TEXT = "Universitas Internasional Batam"


def _rfonts(style):
    r_pr = style.element.get_or_add_rPr()
    return r_pr.get_or_add_rFonts(), r_pr


def _style(document: Document, name: str):
    for style in document.styles:
        if style.name.lower() == name.lower():
            return style
    raise KeyError(f"style not found: {name}")


def _set_font(style, size: float, *, bold=None, italic=None, all_caps=None) -> None:
    style.font.name = TNR
    style.font.size = Pt(size)
    if bold is not None:
        style.font.bold = bold
    if italic is not None:
        style.font.italic = italic
    if all_caps is not None:
        style.font.all_caps = all_caps
    r_fonts, r_pr = _rfonts(style)
    for attribute in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        r_fonts.attrib.pop(qn(attribute), None)
    for attribute in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        r_fonts.set(qn(attribute), TNR)

    sz_cs = r_pr.find(qn("w:szCs"))
    if sz_cs is not None:
        r_pr.remove(sz_cs)

    style.font.color.rgb = RGBColor(0, 0, 0)
    color = r_pr.find(qn("w:color"))
    if color is not None:
        for attribute in ("w:themeColor", "w:themeTint", "w:themeShade"):
            color.attrib.pop(qn(attribute), None)


def _paragraph_style(
    style,
    *,
    size: float,
    bold=None,
    italic=None,
    all_caps=None,
    alignment=WD_ALIGN_PARAGRAPH.JUSTIFY,
    line_spacing=2.0,
    first_line=0.0,
    left_indent=0.0,
    hanging=False,
    space_before=0.0,
    space_after=0.0,
    keep_with_next=False,
    page_break_before=False,
) -> None:
    _set_font(style, size, bold=bold, italic=italic, all_caps=all_caps)
    paragraph = style.paragraph_format
    paragraph.alignment = alignment
    paragraph.line_spacing = line_spacing
    paragraph.left_indent = Cm(left_indent)
    paragraph.first_line_indent = Cm(-first_line if hanging else first_line)
    paragraph.space_before = Pt(space_before)
    paragraph.space_after = Pt(space_after)
    paragraph.keep_with_next = keep_with_next
    paragraph.page_break_before = page_break_before
    paragraph.widow_control = True


def _apply_styles(document: Document) -> None:
    normal = _style(document, "Normal")
    _paragraph_style(
        normal,
        size=12,
        alignment=WD_ALIGN_PARAGRAPH.JUSTIFY,
        line_spacing=2.0,
        first_line=1.5,
    )

    for name in ("Body Text", "First Paragraph"):
        _paragraph_style(
            _style(document, name),
            size=12,
            alignment=WD_ALIGN_PARAGRAPH.JUSTIFY,
            line_spacing=2.0,
            first_line=1.5,
        )

    _paragraph_style(
        _style(document, "Compact"),
        size=12,
        alignment=WD_ALIGN_PARAGRAPH.LEFT,
        line_spacing=1.0,
        first_line=0.0,
        space_before=0.0,
        space_after=0.0,
    )

    try:
        table_text = _style(document, "Table Text")
    except KeyError:
        table_text = document.styles.add_style("Table Text", WD_STYLE_TYPE.PARAGRAPH)
        table_text.base_style = _style(document, "Normal")
    _paragraph_style(
        table_text,
        size=10,
        alignment=WD_ALIGN_PARAGRAPH.LEFT,
        line_spacing=1.0,
        first_line=0.0,
        space_before=0.0,
        space_after=0.0,
    )

    _paragraph_style(
        _style(document, "Heading 1"),
        size=14,
        bold=True,
        all_caps=True,
        alignment=WD_ALIGN_PARAGRAPH.CENTER,
        line_spacing=1.5,
        first_line=0.0,
        space_before=0.0,
        space_after=24.0,
        keep_with_next=True,
        page_break_before=True,
    )
    _paragraph_style(
        _style(document, "Heading 2"),
        size=12,
        bold=True,
        alignment=WD_ALIGN_PARAGRAPH.LEFT,
        line_spacing=1.5,
        first_line=0.0,
        space_before=12.0,
        space_after=6.0,
        keep_with_next=True,
    )
    _paragraph_style(
        _style(document, "Heading 3"),
        size=12,
        bold=True,
        alignment=WD_ALIGN_PARAGRAPH.LEFT,
        line_spacing=1.5,
        first_line=0.0,
        space_before=6.0,
        space_after=0.0,
        keep_with_next=True,
    )
    for name in ("Heading 4", "Heading 5", "Heading 6"):
        _paragraph_style(
            _style(document, name),
            size=12,
            bold=True,
            alignment=WD_ALIGN_PARAGRAPH.LEFT,
            line_spacing=1.5,
            first_line=0.0,
            space_before=6.0,
            space_after=0.0,
            keep_with_next=True,
        )

    # Word links each heading to a character style that still carries the
    # Pandoc theme accent colour. LibreOffice applies it to heading runs, so
    # the linked styles must be black with the same serif font.
    for level, size in ((1, 14), (2, 12), (3, 12), (4, 12), (5, 12), (6, 12)):
        try:
            linked = _style(document, f"Heading {level} Char")
        except KeyError:
            continue
        _set_font(linked, size)

    for name in ("Caption", "Image Caption"):
        _paragraph_style(
            _style(document, name),
            size=12,
            italic=False,
            alignment=WD_ALIGN_PARAGRAPH.LEFT,
            line_spacing=1.0,
            first_line=0.0,
        )

    _paragraph_style(
        _style(document, "Table Caption"),
        size=12,
        italic=True,
        alignment=WD_ALIGN_PARAGRAPH.LEFT,
        line_spacing=1.0,
        first_line=0.0,
    )

    footnote = _style(document, "Footnote Text")
    _paragraph_style(
        footnote,
        size=10,
        alignment=WD_ALIGN_PARAGRAPH.LEFT,
        line_spacing=1.0,
        first_line=0.0,
        space_before=0.0,
        space_after=0.0,
    )
    word_wrap = OxmlElement("w:wordWrap")
    word_wrap.set(qn("w:val"), "off")
    footnote.element.get_or_add_pPr().append(word_wrap)

    verbatim = _style(document, "Verbatim Char")
    _set_font(verbatim, 11, italic=True)

    # The Normal style carries a 1.5 cm first-line indent. A figure paragraph
    # inherits it and pushes the image past the right margin, so the figure
    # style must clear the indent and centre the image in the text area.
    _paragraph_style(
        _style(document, "Captioned Figure"),
        size=12,
        alignment=WD_ALIGN_PARAGRAPH.CENTER,
        line_spacing=1.0,
        first_line=0.0,
        space_before=6.0,
        space_after=0.0,
        keep_with_next=True,
    )

    try:
        bibliography = _style(document, "Bibliography")
    except KeyError:
        bibliography = None
    if bibliography is not None:
        _paragraph_style(
            bibliography,
            size=12,
            alignment=WD_ALIGN_PARAGRAPH.LEFT,
            line_spacing=1.0,
            first_line=1.5,
            left_indent=1.5,
            hanging=True,
            space_after=6.0,
        )

    try:
        _style(document, "Footer")
    except KeyError:
        document.styles.add_style("Footer", WD_STYLE_TYPE.PARAGRAPH)
    _paragraph_style(
        _style(document, "Footer"),
        size=10,
        bold=True,
        alignment=WD_ALIGN_PARAGRAPH.RIGHT,
        line_spacing=1.0,
        first_line=0.0,
    )


def _apply_page_setup(document: Document) -> None:
    for section in document.sections:
        section.page_width = Cm(21)
        section.page_height = Cm(29.7)
        section.left_margin = Cm(4)
        section.right_margin = Cm(3)
        section.top_margin = Cm(4)
        section.bottom_margin = Cm(3)
        section.header_distance = Cm(2)
        section.footer_distance = Cm(2)
        section.footer.is_linked_to_previous = False

        footer = section.footer
        paragraph = footer.paragraphs[0]
        paragraph.text = ""
        paragraph.style = "Footer"
        paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        paragraph.paragraph_format.first_line_indent = Cm(0)
        paragraph.paragraph_format.line_spacing = 1.0
        paragraph.paragraph_format.space_before = Pt(0)
        paragraph.paragraph_format.space_after = Pt(0)
        run = paragraph.add_run(FOOTER_TEXT)
        run.font.name = TNR
        run.font.size = Pt(10)
        run.font.bold = True
        r_pr = run._element.get_or_add_rPr()
        r_fonts = r_pr.get_or_add_rFonts()
        for attribute in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
            r_fonts.set(qn(attribute), TNR)


def apply(path: Path) -> None:
    document = Document(str(path))
    _apply_styles(document)
    _apply_page_setup(document)
    document.save(str(path))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "docx",
        nargs="?",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "reference.docx",
        help="reference DOCX to modify in place",
    )
    args = parser.parse_args(argv)

    if not args.docx.is_file():
        print(f"FAIL: file not found: {args.docx}", file=sys.stderr)
        return 1

    apply(args.docx)
    print(f"Styled {args.docx}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
