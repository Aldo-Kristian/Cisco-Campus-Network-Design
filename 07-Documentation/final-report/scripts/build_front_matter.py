#!/usr/bin/env python3
"""Build the UIB front matter DOCX for the Jaringan Terapan report."""

from __future__ import annotations

import argparse
import os
import re
import shlex
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import (
    WD_ALIGN_PARAGRAPH,
    WD_BREAK,
    WD_TAB_ALIGNMENT,
    WD_TAB_LEADER,
)
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

REPORT_DIR = Path(__file__).resolve().parent.parent
CHAPTER_FILES = [
    REPORT_DIR / "chapters" / f"0{number}-bab{number}.qmd" for number in range(1, 6)
]
BIBLIOGRAPHY_FILE = REPORT_DIR / "chapters" / "06-daftar-pustaka.qmd"
APPENDIX_FILES = [
    REPORT_DIR / "appendices" / f"{number:02d}-{name}.qmd"
    for number, name in (
        (1, "teori"),
        (2, "konfigurasi"),
        (3, "verifikasi"),
        (4, "gangguan"),
        (5, "glosarium"),
        (6, "peta-kebutuhan"),
    )
]
LIST_TAB_POSITION = Cm(14.0)
TABLE_CAPTION_RE = re.compile(r"^: (Tabel [A-Z0-9]+\.\d+ .+?)(?:\s+\{.*)?$")
FIGURE_CAPTION_RE = re.compile(r"^!\[(Gambar \d+\.\d+ .+?)\]\(.+$")
FRONT_MATTER_TOC = (
    "ABSTRAK",
    "ABSTRACT",
    "KATA PENGANTAR",
    "UCAPAN TERIMA KASIH",
    "DAFTAR ISI",
    "DAFTAR TABEL",
    "DAFTAR GAMBAR",
    "DAFTAR LAMPIRAN",
)
FRONT_MATTER_PLACEHOLDER = "00"
DEFAULT_SOFFICE = "flatpak run org.libreoffice.LibreOffice"


class BuildError(Exception):
    pass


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

ABSTRAK = (
    "Penyelenggaraan pembelajaran dan ujian berbasis komputer di Universitas "
    "Internasional Batam menuntut jaringan yang tetap tersedia pada jam puncak, "
    "memisahkan data sensitif, dan melayani dua kampus dengan karakter berbeda. "
    "Kampus A di Batam dan Kampus B di Tanjungpinang memiliki populasi, bentuk "
    "lahan, dan pola pemakaian yang tidak sama. Laporan ini merancang jaringan "
    "dua kampus untuk memenuhi kebutuhan tersebut tanpa mengklaim hasil "
    "pengujian yang belum dijalankan.",
    "Perancangan berangkat dari kebutuhan bisnis dan pengguna, lalu "
    "diterjemahkan menjadi zona keamanan Z01\u2013Z15, peta VLAN, pengalamatan "
    "IPv4 VLSM, dan topologi collapsed core. Setiap kampus memperoleh dua core "
    "3560-24PS, tujuh switch akses 2960-24TT, satu edge 2911, satu WLC 3504, dan "
    "access point 3702i. Gateway memakai HSRP, tautan core memakai EtherChannel "
    "LACP, dan rute statis dilengkapi default mengambang. Layanan DHCP, DNS, dan "
    "portal HTTPS ditempatkan pada VLAN server; kebijakan akses diterjemahkan "
    "menjadi ACL bernama pada SVI klien. Wireless memakai VLAN 95 untuk "
    "manajemen AP, empat SSID, dan mode local. Kapasitas dihitung untuk puncak "
    "siang dan pertumbuhan tiga tahun, termasuk 56 AP di Kampus A dan 72 AP di "
    "Kampus B.",
    "Hasil perancangan menjawab kebutuhan segmentasi, kapasitas, redundansi, "
    "keamanan, wireless, dan pengelolaan pada tingkat desain. Kapasitas LAN dan "
    "pengalamatan memadai, tetapi kapasitas WAN, terutama uplink Kampus B, "
    "masih di bawah beban puncak. Laporan tidak "
    "menyajikan bukti Packet Tracer; seluruh 80 butir uji pada 13 kategori "
    "berstatus Belum diuji. Keterbatasan utama meliputi kapasitas WLC 3504 yang "
    "mendekati batas, celah ACL server farm, IPv6 di luar tabel bab inti, risiko "
    "join AP lintas VLAN, dan ketergantungan pada NAT statis DMZ. Rekomendasi "
    "diarahkan pada serah terima bukti, pengendali produksi, penutupan celah "
    "ACL, pemantauan, dan perluasan bertahap.",
)
ABSTRAK_KEYWORDS = "jaringan kampus; VLAN; VLSM; HSRP; keamanan jaringan"

ABSTRACT = (
    "Learning and computer-based examinations at Universitas Internasional "
    "Batam require a network that remains available at peak hours, separates "
    "sensitive data, and serves two campuses with different characteristics. "
    "Campus A in Batam and Campus B in Tanjungpinang differ in population, land "
    "shape, and usage patterns. This report designs a two-campus network to meet "
    "those requirements without claiming test results that have not been "
    "produced.",
    "The design starts from business and user requirements and translates them "
    "into security zones Z01\u2013Z15, a VLAN map, IPv4 VLSM addressing, and a "
    "collapsed-core topology. Each campus receives two 3560-24PS core switches, "
    "seven 2960-24TT access switches, one 2911 edge router, one 3504 WLC, and "
    "3702i access points. Gateways use HSRP, core links use LACP EtherChannel, "
    "and static routes are backed by floating defaults. DHCP, DNS, and the HTTPS "
    "portal reside in the server VLAN; access policy is expressed as named ACLs "
    "on client SVIs. Wireless uses VLAN 95 for AP management, four SSIDs, and "
    "local mode. Capacity is calculated for the daytime peak and three-year "
    "growth, including 56 APs at Campus A and 72 APs at Campus B.",
    "The design answers the requirements for segmentation, capacity, redundancy, "
    "security, wireless, and manageability at the design level. LAN and addressing "
    "capacity are adequate, but WAN capacity, especially Campus B's uplink, "
    "remains below peak demand. The report "
    "presents no Packet Tracer evidence; all 80 tests in 13 categories remain "
    "untested. Main limitations include the near-limit capacity of the 3504 WLC, "
    "the server-farm ACL gap, IPv6 outside the chapter tables, the cross-VLAN AP "
    "join risk, and dependence on static NAT for the DMZ. Recommendations cover "
    "evidence handoff, a production controller, closing the ACL gap, monitoring, "
    "and staged expansion.",
)
ABSTRACT_KEYWORDS = "campus network; VLAN; VLSM; HSRP; network security"

KATA_PENGANTAR = (
    "Puji syukur dipanjatkan kepada Tuhan Yang Maha Esa karena laporan Tugas "
    "Akhir berjudul \u201cPerancangan Jaringan Dua Kampus untuk Mendukung "
    "Pembelajaran dan Ujian Berbasis Komputer di Universitas Internasional "
    "Batam\u201d dapat disusun. Laporan ini disusun untuk memenuhi salah satu "
    "syarat mata kuliah Jaringan Terapan pada Program Studi Teknologi "
    "Informasi, Fakultas Ilmu Komputer, Universitas Internasional Batam.",
    "Laporan ini membahas perancangan jaringan dua kampus, yaitu Kampus A di "
    "Batam dan Kampus B di Tanjungpinang. Penyusunan laporan mengikuti Pedoman "
    "Pelaksanaan, Penulisan, dan Publikasi Tugas Akhir (Universitas Internasional "
    "Batam, 2021). Pembahasan mencakup kebutuhan bisnis "
    "dan pengguna, topologi, VLAN, VLSM, routing, layanan, wireless, keamanan, "
    "metodologi implementasi, analisis desain, dan rencana verifikasi. Penulis "
    "berupaya menjaga agar setiap angka yang dipakai berasal dari asumsi "
    "perencanaan yang dinyatakan, dan setiap pernyataan tentang perilaku "
    "perangkat tetap berada dalam batas bukti yang tersedia.",
    "Penulis menyampaikan terima kasih kepada Bapak Jhonny, S.Kom., M.Sc. dan "
    "Bapak Haeruddin, S.Kom., M.MSI. selaku dosen pembimbing, seluruh dosen "
    "Program Studi Teknologi Informasi, staf laboratorium, dan "
    "keluarga yang memberikan dukungan.",
    "Penulis menyadari bahwa laporan ini memiliki keterbatasan, terutama karena "
    "tidak menyajikan bukti pengujian Packet Tracer. Kritik dan saran yang "
    "membangun akan diterima untuk perbaikan rancangan dan penyusunan laporan "
    "berikutnya.",
)

UCAPAN_TERIMA_KASIH = (
    "Ucapan terima kasih disampaikan kepada Rektor Universitas Internasional "
    "Batam, Dekan Fakultas Ilmu Komputer, dan Ketua Program Studi Teknologi "
    "Informasi atas arahan dan fasilitas yang diberikan selama penyusunan "
    "laporan.",
    "Terima kasih juga disampaikan kepada Bapak Jhonny, S.Kom., M.Sc. dan Bapak "
    "Haeruddin, S.Kom., M.MSI. selaku dosen pembimbing atas bimbingan, koreksi, "
    "dan masukan selama proses perancangan. Penghargaan diberikan kepada seluruh "
    "dosen pengampu mata kuliah Jaringan Terapan, staf laboratorium komputer, "
    "dan staf administrasi program studi yang membantu kelancaran kegiatan.",
    "Terima kasih juga disampaikan kepada keluarga dan pihak lain yang "
    "memberikan dukungan moral maupun teknis.",
    "Semoga laporan ini bermanfaat bagi pengembangan jaringan kampus dan menjadi "
    "rujukan awal bagi tim implementasi dalam menjalankan verifikasi serta "
    "menutup keterbatasan yang tercatat.",
)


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
    paragraph.paragraph_format.line_spacing = Pt(1)
    paragraph.paragraph_format.first_line_indent = Cm(0)
    run = paragraph.add_run()
    run.font.size = Pt(1)
    run.add_break(WD_BREAK.PAGE)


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


def _fix_signature_layout(table, widths) -> None:
    table_properties = table._tbl.tblPr
    total_twips = str(round(sum(widths) * 567))
    width = table_properties.find(qn("w:tblW"))
    if width is None:
        width = OxmlElement("w:tblW")
        table_properties.insert_element_before(
            width,
            "w:jc",
            "w:tblCellSpacing",
            "w:tblInd",
            "w:tblBorders",
            "w:shd",
            "w:tblLayout",
            "w:tblCellMar",
            "w:tblLook",
        )
    width.set(qn("w:type"), "dxa")
    width.set(qn("w:w"), total_twips)

    layout = table_properties.find(qn("w:tblLayout"))
    if layout is None:
        layout = OxmlElement("w:tblLayout")
        table_properties.insert_element_before(layout, "w:tblCellMar", "w:tblLook")
    layout.set(qn("w:type"), "fixed")

    margins = OxmlElement("w:tblCellMar")
    for side in ("top", "left", "bottom", "right"):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), "0")
        node.set(qn("w:type"), "dxa")
        margins.append(node)
    table_properties.insert_element_before(margins, "w:tblLook")


def _add_signature_table(document: Document, rows, style: str, widths):
    columns = len(widths)
    table = document.add_table(rows=len(rows), cols=columns)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    _remove_table_borders(table)
    _fix_signature_layout(table, widths)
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
        "Signature Small",
        size=11,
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
    _add_style(
        document,
        "List Entry",
        size=12,
        alignment=WD_ALIGN_PARAGRAPH.LEFT,
        line_spacing=Pt(13.2),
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
        "Laporan ini telah disusun dan dipertahankan oleh Jonatan, NPM "
        "2532035, mewakili Kelompok 4 \u2014 AI (Aldo Intelligence) di depan tim "
        "penguji pada tanggal 12 Desember 2026 dan dinyatakan memenuhi sebagian "
        "syarat untuk menyelesaikan mata kuliah Jaringan Terapan.",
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
        "Signature Small",
        widths=(4.0, 5.0, 5.0),
    )
    _add_spacer(document, 18)
    _add_paragraph(document, DATE, "Signature")
    _add_paragraph(document, "Universitas Internasional Batam", "Signature")
    _add_paragraph(document, "Program Studi Teknologi Informasi", "Signature")
    _add_spacer(document, 18)
    _add_signature_table(
        document,
        [
            ("(Nama Ketua Program Studi)",),
            ("____________________",),
            ("Ketua Program Studi",),
        ],
        "Signature",
        widths=(7.0,),
    )


def _build_anti_plagiat(document: Document) -> None:
    _add_paragraph(
        document,
        "LEMBAR PERNYATAAN ANTI-PLAGIAT DAN HAK PUBLIKASI",
        "Front Matter Heading",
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


def _add_keywords(document: Document, label: str, keywords: str) -> None:
    paragraph = document.add_paragraph(style="Abstract Paragraph")
    run = paragraph.add_run(label)
    run.bold = True
    paragraph.add_run(keywords)


def _normalise(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().lower()


def _pdf_pages(pdf_path: Path) -> list[str]:
    if not pdf_path.is_file():
        raise BuildError(f"PDF not found: {pdf_path}")
    info = subprocess.run(
        ["pdfinfo", str(pdf_path)], check=True, capture_output=True, text=True
    ).stdout
    match = re.search(r"^Pages:\s+(\d+)$", info, re.MULTILINE)
    if match is None:
        raise BuildError(f"cannot read page count from {pdf_path}")
    pages = []
    for page in range(1, int(match.group(1)) + 1):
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
        pages.append(_normalise(text))
    return pages


def _locate(pages: list[str], label: str, *, at_start: bool) -> int:
    needle = _normalise(label)
    hits = [
        index + 1
        for index, page in enumerate(pages)
        if (page.startswith(needle) if at_start else needle in page)
    ]
    if len(hits) != 1:
        raise BuildError(
            f"cannot locate {label!r}: found on pages {hits or 'none'}; "
            "fix the heading or rebuild report.pdf"
        )
    return hits[0]


def _roman(number: int) -> str:
    numerals = (
        (1000, "m"),
        (900, "cm"),
        (500, "d"),
        (400, "cd"),
        (100, "c"),
        (90, "xc"),
        (50, "l"),
        (40, "xl"),
        (10, "x"),
        (9, "ix"),
        (5, "v"),
        (4, "iv"),
        (1, "i"),
    )
    result = []
    for value, symbol in numerals:
        while number >= value:
            result.append(symbol)
            number -= value
    return "".join(result)


def _front_matter_page_map(docx_path: Path, soffice: list[str]) -> dict[str, str]:
    pdf_path = docx_path.with_suffix(".pdf")
    try:
        subprocess.run(
            [
                *soffice,
                "--headless",
                "--convert-to",
                "pdf",
                "--outdir",
                str(docx_path.parent),
                str(docx_path),
            ],
            check=True,
            capture_output=True,
            text=True,
        )
    except FileNotFoundError as error:
        raise BuildError(f"LibreOffice command not found: {soffice[0]}") from error
    except subprocess.CalledProcessError as error:
        raise BuildError(
            f"LibreOffice failed to convert {docx_path.name}: {error.stderr.strip()}"
        ) from error
    if not pdf_path.is_file():
        raise BuildError(f"LibreOffice did not write {pdf_path}")
    pages = _pdf_pages(pdf_path)
    return {
        label: _roman(_locate(pages, label, at_start=True))
        for label in FRONT_MATTER_TOC
    }


def _headings(path: Path) -> list[tuple[int, str]]:
    headings = []
    for line in path.read_text(encoding="utf-8").splitlines():
        match = re.match(r"^(#{1,3})\s+(.*?)\s*$", line)
        if match is not None:
            headings.append((len(match.group(1)), match.group(2)))
    return headings


def _captions(path: Path, pattern: re.Pattern[str]) -> list[str]:
    captions = []
    for line in path.read_text(encoding="utf-8").splitlines():
        match = pattern.match(line)
        if match is not None:
            captions.append(match.group(1).strip())
    return captions


def _toc_entries(
    pages: list[str], front_pages: dict[str, str]
) -> list[tuple[str, str, int]]:
    entries: list[tuple[str, str, int]] = [
        (label, front_pages[label], 1) for label in FRONT_MATTER_TOC
    ]
    for path in CHAPTER_FILES:
        for level, text in _headings(path):
            page = str(_locate(pages, text, at_start=level == 1))
            entries.append((text.upper() if level == 1 else text, page, level))
    bibliography = _headings(BIBLIOGRAPHY_FILE)[0][1]
    entries.append((bibliography, str(_locate(pages, bibliography, at_start=True)), 1))
    for path in APPENDIX_FILES:
        for level, text in _headings(path):
            if level == 1:
                label = text.upper()
                page = str(_locate(pages, label, at_start=True))
            else:
                label = text
                page = str(_locate(pages, label, at_start=False))
            entries.append((label, page, level))
    return entries


def _table_entries(pages: list[str]) -> list[tuple[str, int]]:
    entries = []
    for path in CHAPTER_FILES + APPENDIX_FILES:
        for caption in _captions(path, TABLE_CAPTION_RE):
            entries.append((caption, _locate(pages, caption, at_start=False)))
    return entries


def _figure_entries(pages: list[str]) -> list[tuple[str, int]]:
    entries = []
    for path in CHAPTER_FILES:
        for caption in _captions(path, FIGURE_CAPTION_RE):
            entries.append((caption, _locate(pages, caption, at_start=False)))
    return entries


def _appendix_entries(pages: list[str]) -> list[tuple[str, int]]:
    entries = []
    for path in APPENDIX_FILES:
        text = _headings(path)[0][1].upper()
        entries.append((text, _locate(pages, text, at_start=True)))
    return entries


def _add_list_entry(
    document: Document, text: str, page: str, *, indent: float = 0.0, bold: bool = False
) -> None:
    paragraph = document.add_paragraph(style="List Entry")
    paragraph.paragraph_format.left_indent = Cm(indent)
    paragraph.paragraph_format.tab_stops.add_tab_stop(
        LIST_TAB_POSITION, WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS
    )
    run = paragraph.add_run(text)
    run.bold = bold
    paragraph.add_run("\t")
    paragraph.add_run(page)


def _build_list(
    document: Document,
    title: str,
    entries: list[tuple[str, int]] | list[tuple[str, str, int]],
    *,
    structured: bool = False,
) -> None:
    _add_page_break(document)
    _add_paragraph(document, title, "Front Matter Heading")
    for entry in entries:
        if structured:
            text, page, level = entry
            _add_list_entry(
                document,
                text,
                page,
                indent=0.0 if level == 1 else 0.75 * (level - 1),
                bold=level == 1,
            )
        else:
            text, page = entry
            _add_list_entry(document, text, str(page))


def _build_lists(
    document: Document, pages: list[str], front_pages: dict[str, str]
) -> None:
    _build_list(
        document, "DAFTAR ISI", _toc_entries(pages, front_pages), structured=True
    )
    _build_list(document, "DAFTAR TABEL", _table_entries(pages))
    _build_list(document, "DAFTAR GAMBAR", _figure_entries(pages))
    _build_list(document, "DAFTAR LAMPIRAN", _appendix_entries(pages))


def _build_front_matter_content(document: Document) -> None:
    _add_paragraph(document, "ABSTRAK", "Front Matter Heading")
    for paragraph in ABSTRAK:
        _add_paragraph(document, paragraph, "Abstract Paragraph")
    _add_keywords(document, "Kata kunci: ", ABSTRAK_KEYWORDS)

    _add_page_break(document)
    _add_paragraph(document, "ABSTRACT", "Front Matter Heading")
    for paragraph in ABSTRACT:
        _add_paragraph(document, paragraph, "Abstract Paragraph")
    _add_keywords(document, "Keywords: ", ABSTRACT_KEYWORDS)

    _add_page_break(document)
    _add_paragraph(document, "KATA PENGANTAR", "Front Matter Heading")
    for paragraph in KATA_PENGANTAR:
        _add_paragraph(document, paragraph, "Body Paragraph")

    thanks = _add_paragraph(document, "UCAPAN TERIMA KASIH", "Front Matter Heading")
    thanks.paragraph_format.page_break_before = True
    for paragraph in UCAPAN_TERIMA_KASIH:
        _add_paragraph(document, paragraph, "Body Paragraph")


def _build_document(
    logo: Path, pages: list[str], front_pages: dict[str, str]
) -> Document:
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
    _build_front_matter_content(document)
    _build_lists(document, pages, front_pages)
    return document


def build(out: Path, logo: Path, body_pdf: Path, soffice: list[str]) -> Path:
    if not logo.is_file():
        raise FileNotFoundError(f"logo not found: {logo}")
    if not soffice:
        raise BuildError("LibreOffice command is empty")
    pages = _pdf_pages(body_pdf)
    front_pages = {label: FRONT_MATTER_PLACEHOLDER for label in FRONT_MATTER_TOC}
    out.parent.mkdir(parents=True, exist_ok=True)
    temporary_docx = out.parent / f".{out.stem}-tmp.docx"
    temporary_pdf = temporary_docx.with_suffix(".pdf")
    try:
        for _ in range(4):
            document = _build_document(logo, pages, front_pages)
            document.save(temporary_docx)
            resolved = _front_matter_page_map(temporary_docx, soffice)
            if resolved == front_pages:
                document.save(out)
                return out
            front_pages = resolved
    finally:
        temporary_docx.unlink(missing_ok=True)
        temporary_pdf.unlink(missing_ok=True)
    raise BuildError("front matter page numbers did not stabilise after 4 passes")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="output DOCX path")
    parser.add_argument(
        "--logo",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "assets" / "uib-logo.png",
        help="UIB logo PNG (default: ../assets/uib-logo.png)",
    )
    parser.add_argument(
        "--body-pdf",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "report.pdf",
        help="body PDF used for list page numbers (default: ../report.pdf)",
    )
    parser.add_argument(
        "--soffice",
        default=os.environ.get("SOFFICE", DEFAULT_SOFFICE),
        help="LibreOffice command used for the front-matter page pass",
    )
    args = parser.parse_args(argv)

    try:
        output = build(args.out, args.logo, args.body_pdf, shlex.split(args.soffice))
    except (FileNotFoundError, BuildError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1

    print(f"Wrote {output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
