#!/usr/bin/env python3
"""Build the UIB front matter DOCX for the Jaringan Terapan report."""

from __future__ import annotations

import argparse
import sys
from datetime import datetime, timezone
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

REPORT_LABEL = "LAPORAN TUGAS AKHIR"
REPORT_TITLE = (
    "PERANCANGAN JARINGAN DUA KAMPUS UNTUK MENDUKUNG PEMBELAJARAN DAN "
    "UJIAN BERBASIS KOMPUTER DI UNIVERSITAS INTERNASIONAL BATAM"
)
SUBMISSION_LINE = (
    "Diajukan sebagai salah satu syarat untuk menyelesaikan mata kuliah "
    "Jaringan Terapan"
)
GROUP = "Kelompok 4 \u2014 AI (Aldo Intelligence)"
MEMBERS = (
    "Jonatan \u2014 NPM 2532035 (Ketua)",
    "Kevin Li \u2014 NPM 2532042",
    "Vincent Yongky \u2014 NPM 2532039",
    "Aldo Kristian \u2014 NPM 2532015",
)
PROGRAM = "PROGRAM STUDI TEKNOLOGI INFORMASI"
FACULTY = "FAKULTAS ILMU KOMPUTER"
UNIVERSITY = "UNIVERSITAS INTERNASIONAL BATAM"
YEAR = "2026"
FOOTER_TEXT = "Universitas Internasional Batam"
DATE = "Batam, 12 Desember 2026"
PEMBIMBING_I = "Jhonny, S.Kom., M.Sc."
PEMBIMBING_II = "Haeruddin, S.Kom., M.MSI."
TNR = "Times New Roman"
BUILD_TIMESTAMP = datetime(2026, 12, 9, tzinfo=timezone.utc)


def _set_run_font(run, size: float, bold: bool = False, italic: bool = False) -> None:
    run.font.name = TNR
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    r_pr = run._element.get_or_add_rPr()
    r_fonts = r_pr.get_or_add_rFonts()
    r_fonts.set(qn("w:ascii"), TNR)
    r_fonts.set(qn("w:hAnsi"), TNR)
    r_fonts.set(qn("w:eastAsia"), TNR)
    r_fonts.set(qn("w:cs"), TNR)


def _add_style(
    document: Document,
    name: str,
    *,
    size: float,
    bold: bool = False,
    italic: bool = False,
    all_caps: bool = False,
    alignment: WD_ALIGN_PARAGRAPH = WD_ALIGN_PARAGRAPH.JUSTIFY,
    line_spacing: float = 2.0,
    first_line: float = 0.0,
    left_indent: float = 0.0,
    hanging: bool = False,
    space_before: float = 0.0,
    space_after: float = 0.0,
    keep_with_next: bool = False,
):
    styles = document.styles
    style = styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
    style.base_style = styles["Normal"]
    style.font.name = TNR
    style.font.size = Pt(size)
    style.font.bold = bold
    style.font.italic = italic
    style.font.all_caps = all_caps
    r_pr = style.element.get_or_add_rPr()
    r_fonts = r_pr.get_or_add_rFonts()
    r_fonts.set(qn("w:ascii"), TNR)
    r_fonts.set(qn("w:hAnsi"), TNR)
    r_fonts.set(qn("w:eastAsia"), TNR)
    r_fonts.set(qn("w:cs"), TNR)

    paragraph = style.paragraph_format
    paragraph.alignment = alignment
    paragraph.line_spacing = line_spacing
    paragraph.first_line_indent = Cm(-first_line if hanging else first_line)
    if left_indent:
        paragraph.left_indent = Cm(left_indent)
    paragraph.space_before = Pt(space_before)
    paragraph.space_after = Pt(space_after)
    paragraph.keep_with_next = keep_with_next
    paragraph.widow_control = True
    return style


def _add_paragraph(document: Document, text: str, style: str):
    return document.add_paragraph(text, style=style)


def _add_spacer(
    document: Document, points: float, style: str = "Cover Program"
) -> None:
    paragraph = document.add_paragraph(style=style)
    paragraph.paragraph_format.space_before = Pt(points)
    paragraph.paragraph_format.space_after = Pt(0)
    paragraph.paragraph_format.line_spacing = 1.0


def _add_page_break(document: Document) -> None:
    paragraph = document.add_paragraph()
    paragraph.paragraph_format.space_before = Pt(0)
    paragraph.paragraph_format.space_after = Pt(0)
    paragraph.paragraph_format.line_spacing = 1.0
    paragraph.paragraph_format.first_line_indent = Cm(0)
    paragraph.add_run().add_break(WD_BREAK.PAGE)


def _remove_table_borders(table) -> None:
    tbl_pr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        node = OxmlElement(f"w:{edge}")
        node.set(qn("w:val"), "nil")
        node.set(qn("w:space"), "0")
        borders.append(node)
    tbl_pr.append(borders)


def _add_cell_text(
    cell,
    text: str,
    style: str,
    alignment=WD_ALIGN_PARAGRAPH.CENTER,
    vertical=WD_CELL_VERTICAL_ALIGNMENT.CENTER,
) -> None:
    cell.vertical_alignment = vertical
    paragraph = cell.paragraphs[0]
    paragraph.style = style
    paragraph.alignment = alignment
    paragraph.add_run(text)


def _add_signature_table(document: Document, rows, style: str, widths):
    columns = len(widths)
    table = document.add_table(rows=len(rows), cols=columns)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    _remove_table_borders(table)
    for column, width in zip(table.columns, widths):
        column.width = Cm(width)
    for row, values in zip(table.rows, rows):
        for index in range(columns):
            value = values[index] if index < len(values) else ""
            cell = row.cells[index]
            cell.width = Cm(widths[index])
            _add_cell_text(cell, value, style)
    return table


def _configure_cover_section(section) -> None:
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.left_margin = Cm(4)
    section.right_margin = Cm(3)
    section.top_margin = Cm(3)
    section.bottom_margin = Cm(3)
    section.header_distance = Cm(2)
    section.footer_distance = Cm(2)
    section.footer.is_linked_to_previous = False
    for paragraph in section.footer.paragraphs:
        paragraph.text = ""


def _configure_body_section(section, *, with_footer: bool) -> None:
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
    paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    paragraph.paragraph_format.first_line_indent = Cm(0)
    paragraph.paragraph_format.line_spacing = 1.0
    paragraph.paragraph_format.space_before = Pt(0)
    paragraph.paragraph_format.space_after = Pt(0)
    if with_footer:
        run = paragraph.add_run(FOOTER_TEXT)
        _set_run_font(run, 10, bold=True)


def _style_document(document: Document) -> None:
    normal = document.styles["Normal"]
    normal.font.name = TNR
    normal.font.size = Pt(12)
    r_pr = normal.element.get_or_add_rPr()
    r_fonts = r_pr.get_or_add_rFonts()
    for attribute in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        r_fonts.set(qn(attribute), TNR)
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    normal.paragraph_format.line_spacing = 2.0
    normal.paragraph_format.first_line_indent = Cm(1.5)
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(0)

    _add_style(
        document,
        "Cover Report Label",
        size=16,
        bold=True,
        alignment=WD_ALIGN_PARAGRAPH.CENTER,
        line_spacing=1.0,
    )
    _add_style(
        document,
        "Cover Title",
        size=14,
        bold=True,
        alignment=WD_ALIGN_PARAGRAPH.CENTER,
        line_spacing=1.0,
    )
    _add_style(
        document,
        "Cover Submission",
        size=12,
        alignment=WD_ALIGN_PARAGRAPH.CENTER,
        line_spacing=1.0,
    )
    _add_style(
        document,
        "Cover Group",
        size=14,
        alignment=WD_ALIGN_PARAGRAPH.CENTER,
        line_spacing=1.0,
    )
    _add_style(
        document,
        "Cover Member",
        size=14,
        alignment=WD_ALIGN_PARAGRAPH.CENTER,
        line_spacing=1.0,
    )
    _add_style(
        document,
        "Cover Program",
        size=14,
        alignment=WD_ALIGN_PARAGRAPH.CENTER,
        line_spacing=1.0,
    )
    _add_style(
        document,
        "Front Matter Heading",
        size=14,
        bold=True,
        all_caps=True,
        alignment=WD_ALIGN_PARAGRAPH.CENTER,
        line_spacing=1.0,
        keep_with_next=True,
    )
    _add_style(
        document,
        "Front Matter Subheading",
        size=12,
        bold=True,
        all_caps=True,
        alignment=WD_ALIGN_PARAGRAPH.CENTER,
        line_spacing=1.5,
        keep_with_next=True,
    )
    _add_style(
        document,
        "Body Paragraph",
        size=12,
        alignment=WD_ALIGN_PARAGRAPH.JUSTIFY,
        line_spacing=2.0,
        first_line=1.5,
    )
    _add_style(
        document,
        "Abstract Paragraph",
        size=12,
        alignment=WD_ALIGN_PARAGRAPH.JUSTIFY,
        line_spacing=1.0,
        first_line=1.5,
    )
    _add_style(
        document,
        "Statement Paragraph",
        size=12,
        alignment=WD_ALIGN_PARAGRAPH.JUSTIFY,
        line_spacing=1.0,
        first_line=0.0,
    )
    _add_style(
        document,
        "Statement Numbered",
        size=12,
        alignment=WD_ALIGN_PARAGRAPH.JUSTIFY,
        line_spacing=1.0,
        first_line=0.75,
        left_indent=0.75,
        hanging=True,
    )
    _add_style(
        document,
        "Statement Title",
        size=12,
        bold=True,
        italic=True,
        alignment=WD_ALIGN_PARAGRAPH.CENTER,
        line_spacing=1.5,
    )
    _add_style(
        document,
        "Signature",
        size=12,
        alignment=WD_ALIGN_PARAGRAPH.CENTER,
        line_spacing=1.0,
    )
    _add_style(
        document,
        "Field",
        size=12,
        alignment=WD_ALIGN_PARAGRAPH.LEFT,
        line_spacing=1.0,
    )


def _build_cover(document: Document, logo: Path) -> None:
    _add_paragraph(document, REPORT_LABEL, "Cover Report Label")
    _add_spacer(document, 24)
    _add_paragraph(document, REPORT_TITLE, "Cover Title")
    _add_spacer(document, 24)
    _add_paragraph(document, SUBMISSION_LINE, "Cover Submission")
    _add_spacer(document, 18)
    _add_paragraph(document, GROUP, "Cover Group")
    for member in MEMBERS:
        _add_paragraph(document, member, "Cover Member")
    _add_spacer(document, 18)

    logo_paragraph = document.add_paragraph(style="Cover Program")
    logo_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    logo_paragraph.paragraph_format.first_line_indent = Cm(0)
    logo_paragraph.add_run().add_picture(str(logo), width=Cm(5.5), height=Cm(5))
    _add_spacer(document, 18)

    _add_paragraph(document, PROGRAM, "Cover Program")
    _add_paragraph(document, FACULTY, "Cover Program")
    _add_paragraph(document, UNIVERSITY, "Cover Program")
    _add_paragraph(document, YEAR, "Cover Program")


def _build_pengesahan(document: Document) -> None:
    _add_paragraph(document, "LEMBAR PENGESAHAN KARYA ILMIAH", "Front Matter Heading")
    _add_paragraph(document, REPORT_LABEL, "Front Matter Subheading")
    _add_paragraph(document, REPORT_TITLE, "Cover Title")
    _add_paragraph(document, GROUP, "Cover Member")
    _add_paragraph(
        document,
        "Laporan ini telah disusun dan dipertahankan oleh Kelompok 4 \u2014 AI "
        "(Aldo Intelligence) di depan tim penguji pada tanggal 12 Desember 2026 "
        "dan dinyatakan memenuhi sebagian syarat untuk menyelesaikan mata kuliah "
        "Jaringan Terapan.",
        "Body Paragraph",
    )
    _add_spacer(document, 12)
    _add_signature_table(
        document,
        [
            ("(Nama Ketua Penguji)", PEMBIMBING_I, PEMBIMBING_II),
            ("____________________", "____________________", "____________________"),
            ("Ketua Penguji", "Pembimbing I", "Pembimbing II"),
        ],
        "Signature",
        widths=(4.4, 4.8, 4.8),
    )
    _add_spacer(document, 18)
    _add_paragraph(document, DATE, "Signature")
    _add_paragraph(document, "Universitas Internasional Batam", "Signature")
    _add_paragraph(document, "Program Studi Teknologi Informasi", "Signature")
    _add_spacer(document, 18)
    _add_signature_table(
        document,
        [
            ("(Nama Ketua Program Studi)", ""),
            ("____________________", ""),
            ("Ketua Program Studi", ""),
        ],
        "Signature",
        widths=(7.0, 7.0),
    )


def _build_anti_plagiat(document: Document) -> None:
    _add_paragraph(
        document,
        "LEMBAR PERNYATAAN ANTI-PLAGIAT DAN HAK PUBLIKASI",
        "Front Matter Heading",
    )
    _add_paragraph(
        document,
        "PERNYATAAN ANTI-PLAGIAT DAN HAK PUBLIKASI",
        "Front Matter Subheading",
    )
    _add_paragraph(document, "Yang bertandatangan di bawah ini:", "Statement Paragraph")

    fields = (
        (
            "Nama/NPM",
            "Jonatan \u2014 NPM 2532035 (Ketua)\n"
            "Kevin Li \u2014 NPM 2532042\n"
            "Vincent Yongky \u2014 NPM 2532039\n"
            "Aldo Kristian \u2014 NPM 2532015",
        ),
        ("Program Sarjana", "Teknologi Informasi"),
        ("Fakultas", "Ilmu Komputer"),
        ("Telp/Email", "(isi nomor telepon/email)"),
    )
    table = document.add_table(rows=len(fields), cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    _remove_table_borders(table)
    table.columns[0].width = Cm(5.0)
    table.columns[1].width = Cm(9.0)
    for row, (label, value) in zip(table.rows, fields):
        row.cells[0].width = Cm(5.0)
        row.cells[1].width = Cm(9.0)
        _add_cell_text(
            row.cells[0],
            label,
            "Field",
            WD_ALIGN_PARAGRAPH.LEFT,
            WD_CELL_VERTICAL_ALIGNMENT.TOP,
        )
        _add_cell_text(
            row.cells[1],
            f": {value}",
            "Field",
            WD_ALIGN_PARAGRAPH.LEFT,
            WD_CELL_VERTICAL_ALIGNMENT.TOP,
        )

    _add_paragraph(document, "Menyatakan bahwa:", "Statement Paragraph")
    statements = (
        "1. Karya ilmiah ini merupakan hasil karya saya sendiri dan tidak memuat "
        "karya/pendapat yang pernah diajukan untuk memperoleh gelar di suatu "
        "perguruan tinggi, serta tidak terdapat karya/pendapat yang pernah "
        "ditulis/diterbitkan oleh orang lain, kecuali yang secara tertulis diacu "
        "dalam karya ilmiah ini dan disebutkan dalam daftar pustaka.",
        "2. Demi pengembangan ilmu pengetahuan, menyetujui untuk memberikan kepada "
        "Universitas Internasional Batam, Hak Bebas Royalti Non-Eksklusif "
        "(Non-exclusive Royalty-Free Right) beserta perangkat yang diperlukan "
        "(bila ada) atas karya ilmiah saya yang berjudul:",
    )
    for statement in statements:
        _add_paragraph(document, statement, "Statement Numbered")
    _add_paragraph(document, REPORT_TITLE, "Statement Title")
    statements = (
        "3. Dengan Hak Bebas Royalti Non-Eksklusif ini Universitas Internasional "
        "Batam berhak menyimpan, mengalih-media/format-kan, mengelolanya dalam "
        "bentuk pangkalan data (database), mendistribusikannya, dan "
        "menampilkan/mempublikasikannya di internet atau media lain untuk "
        "kepentingan akademis tanpa perlu meminta ijin dari saya selama tetap "
        "mencantumkan nama saya sebagai penulis/pencipta.",
        "4. Segala bentuk tuntutan hukum yang timbul atas pelanggaran Hak Cipta "
        "dalam karya ilmiah saya ini akan menjadi tanggung jawab penuh saya "
        "pribadi, dan tidak akan melibatkan pihak Universitas Internasional Batam.",
    )
    for statement in statements:
        _add_paragraph(document, statement, "Statement Numbered")
    _add_paragraph(
        document,
        "Demikian pernyataan ini yang saya buat dengan sebenarnya.",
        "Statement Paragraph",
    )
    _add_signature_table(
        document,
        [(DATE, "Mengetahui,")],
        "Signature",
        widths=(7.0, 7.0),
    )
    _add_signature_table(
        document,
        [
            (
                "(Jonatan)\nKetua Kelompok",
                "(Kevin Li)\nAnggota",
                "(Vincent Yongky)\nAnggota",
                "(Aldo Kristian)\nAnggota",
            ),
            (
                "______________",
                "______________",
                "______________",
                "______________",
            ),
        ],
        "Signature",
        widths=(3.5, 3.5, 3.5, 3.5),
    )
    _add_paragraph(
        document,
        "[Materi Rp 10.000 & tanda tangan]",
        "Signature",
    )
    _add_signature_table(
        document,
        [
            (PEMBIMBING_I, PEMBIMBING_II),
            ("____________________", "____________________"),
            ("Pembimbing I", "Pembimbing II"),
        ],
        "Signature",
        widths=(7.0, 7.0),
    )


def _build_placeholders(document: Document) -> None:
    _add_paragraph(document, "ABSTRAK", "Front Matter Heading")
    _add_paragraph(
        document,
        "[Abstrak belum diisi. Bagian ini akan memuat ringkasan rumusan masalah, "
        "ruang lingkup, metode, proses perancangan, dan hasil penelitian.]",
        "Abstract Paragraph",
    )

    _add_page_break(document)
    _add_paragraph(document, "ABSTRACT", "Front Matter Heading")
    _add_paragraph(
        document,
        "[The abstract has not been written yet. This section will summarise the "
        "problem, scope, method, design process, and results.]",
        "Abstract Paragraph",
    )

    _add_page_break(document)
    _add_paragraph(document, "KATA PENGANTAR", "Front Matter Heading")
    _add_paragraph(
        document,
        "[Kata pengantar belum diisi. Bagian ini akan memuat maksud dan tujuan "
        "penyusunan laporan.]",
        "Body Paragraph",
    )

    _add_page_break(document)
    _add_paragraph(document, "UCAPAN TERIMA KASIH", "Front Matter Heading")
    _add_paragraph(
        document,
        "[Ucapan terima kasih belum diisi. Bagian ini akan memuat penghargaan "
        "kepada pihak yang membantu penyusunan laporan.]",
        "Body Paragraph",
    )


def build(out: Path, logo: Path) -> Path:
    if not logo.is_file():
        raise FileNotFoundError(f"logo not found: {logo}")

    document = Document()
    _style_document(document)

    properties = document.core_properties
    properties.title = REPORT_TITLE
    properties.subject = "Laporan Tugas Akhir \u2014 Jaringan Terapan"
    properties.author = GROUP
    properties.last_modified_by = GROUP
    properties.keywords = "UIB; Jaringan Terapan; Kelompok 4"
    properties.category = "Laporan Tugas Akhir"
    properties.comments = ""
    properties.created = BUILD_TIMESTAMP
    properties.modified = BUILD_TIMESTAMP

    cover = document.sections[0]
    _configure_cover_section(cover)
    _build_cover(document, logo)

    forms = document.add_section(WD_SECTION.NEW_PAGE)
    _configure_body_section(forms, with_footer=False)
    _build_pengesahan(document)

    _add_page_break(document)
    _build_anti_plagiat(document)

    body = document.add_section(WD_SECTION.NEW_PAGE)
    _configure_body_section(body, with_footer=True)
    _build_placeholders(document)

    out.parent.mkdir(parents=True, exist_ok=True)
    document.save(out)
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="output DOCX path")
    parser.add_argument(
        "--logo",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "assets" / "uib-logo.png",
        help="UIB logo PNG (default: ../assets/uib-logo.png)",
    )
    args = parser.parse_args(argv)

    try:
        output = build(args.out, args.logo)
    except FileNotFoundError as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1

    print(f"Wrote {output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
