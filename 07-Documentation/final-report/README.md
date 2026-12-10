# Laporan Akhir — Jaringan Terapan

Sumber laporan ada di `report.qmd`, dengan bab-bab di `chapters/` dan aset di
`assets/`. `reference.docx` adalah referensi gaya DOCX untuk Pandoc.

## Tool (versi terverifikasi, 9 Desember 2026)

- Quarto `1.11.9`
- Pandoc `3.14`
- Vale `3.30.0` untuk lint prosa
- LibreOffice `26.8.3.1` (Flatpak `org.libreoffice.LibreOffice`)
- Poppler `26.08.0` (`pdfinfo`, `pdftotext`) untuk membaca nomor halaman PDF
- `python-docx` `1.2.0` untuk membangun dan memeriksa DOCX
- `docxcompose` `2.2.0` untuk menggabungkan front matter dan isi
- GNU Make

## Build

```bash
make docx    # render report.qmd menjadi report.docx
make pdf     # konversi report.docx menjadi report.pdf via LibreOffice
make clean   # hapus report.docx, report.pdf, dan .quarto/
```

- `make pdf` bergantung pada target `docx`, jadi `make pdf` dari checkout
  bersih akan membangun `report.docx` lebih dulu.
- Konverter PDF memakai `SOFFICE`, yang default-nya
  `flatpak run org.libreoffice.LibreOffice`. Bila LibreOffice tersedia sebagai
  binary biasa, jalankan misalnya `make pdf SOFFICE=soffice`.
- Hasil build (`report.docx`, `report.pdf`) dan cache `.quarto/` diabaikan Git.
- `make docx` menjalankan `scripts/apply_table_text_size.py` setelah render.
  Tabel normal memakai 10 pt dan margin sel 72 twips; tabel lebar (10 kolom
  atau lebih) memakai 8 pt dan margin sel 28 twips. Skrip juga memperbaiki
  urutan OOXML, menandai baris pertama sebagai `w:tblHeader`, dan memformat
  awalan `Gambar x.y` sebagai bold italic.
- `python3 scripts/check_captions.py` memeriksa bahwa setiap tabel dan gambar
  memiliki caption serta dirujuk di prosa.

## Gambar

Sumber Mermaid ada di `assets/figures/*.mmd`. Render ulang dengan:

```bash
cd assets/figures
mmdc -i logical-topology-a-v2.mmd -o logical-topology-a-v2.png -b white -c report-figures.json
mmdc -i logical-topology-b-v2.mmd -o logical-topology-b-v2.png -b white -c report-figures.json
mmdc -i physical-topology-v2.mmd -o physical-topology-v2.png -b white -c report-figures.json
```

Ketiga gambar dicetak selebar 13,5 cm di dalam area teks 14 cm sehingga label
tetap terbaca tanpa melewati margin kanan.

## Front matter dan referensi gaya

```bash
uv run --with python-docx==1.2.0 python scripts/build_front_matter.py --out front-matter.docx
uv run --with python-docx==1.2.0 python scripts/check_docx.py front-matter.docx
uv run --with python-docx==1.2.0 python scripts/style_reference.py reference.docx
```

- `build_front_matter.py` membaca `report.pdf` untuk nomor halaman isi dan
  Lampiran, lalu menjalankan satu putaran LibreOffice pada front matter untuk
  nomor halaman Romawi (Abstrak sampai Daftar Lampiran). Jalankan `make pdf`
  lebih dulu; skrip berhenti bila ada judul atau caption yang tidak ditemukan.
- Footer dimulai pada halaman Abstrak; halaman judul, Lembar Pengesahan, dan
  Lembar Pernyataan tidak memakai footer.
- Daftar Pustaka dikelola manual di `chapters/06-daftar-pustaka.qmd`; tidak ada
  `references.bib`, sehingga daftar manual menjadi sumber acuan.
- Teks tabel memakai gaya `Table Text` 10 pt. Gaya `Compact` tetap 12 pt untuk
  daftar rapat.
- Baris `Sumber:` memakai judul dokumen publik, bukan path repositori. Path
  internal hanya dicantumkan di README dan skrip build.
- Catatan kaki bernomor kontinu mulai 1, rata kiri, 10 pt, dan memakai Times
  New Roman seperti teks utama.

## Laporan final

Urutan build dari checkout bersih:

```bash
make pdf
uv run --with python-docx==1.2.0 python scripts/build_front_matter.py --out front-matter.docx
uv run --with python-docx==1.2.0 --with docxcompose==2.2.0 python scripts/build_docx.py
flatpak run org.libreoffice.LibreOffice --headless --convert-to pdf final-report.docx
uv run --with python-docx==1.2.0 python scripts/check_docx.py final-report.docx --report
```

- `build_docx.py` menggabungkan `front-matter.docx` dan `report.docx`, lalu
  menetapkan sembilan bagian: sampul tanpa nomor halaman, front matter angka
  Romawi mulai ii, lima bagian bab dengan angka Arab mulai 1, dan Lampiran
  dengan angka Arab lanjutan. Footer UIB berhenti di Daftar Pustaka.
- Halaman pertama setiap bab memakai nomor halaman di tengah bawah; halaman
  berikutnya memakai nomor di kanan atas. Halaman Lampiran tidak memakai nomor
  halaman maupun footer UIB.
- Halaman Lampiran memakai margin kiri 4 cm dan atas/bawah/kanan 2 cm, tanpa
  nomor halaman dan tanpa footer UIB.
- Daftar Isi memuat front matter, bab dan subbab sampai level 3, Daftar
  Pustaka, serta Lampiran dan subbagiannya; daftar ini menempati dua halaman.
- `final-report.docx` dan `final-report.pdf` adalah keluaran akhir yang
  disimpan di repositori. Setelah TNR terpasang, `pdffonts final-report.pdf`
  harus menampilkan `TimesNewRoman`, bukan `LiberationSerif`.
