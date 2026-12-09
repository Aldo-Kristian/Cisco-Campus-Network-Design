# Laporan Akhir — Jaringan Terapan

Sumber laporan ada di `report.qmd`, dengan bab-bab di `chapters/` dan aset di
`assets/`. `reference.docx` adalah referensi gaya DOCX untuk Pandoc.

## Tool (versi terverifikasi, 9 Desember 2026)

- Quarto `1.11.9`
- Pandoc `3.14`
- Vale `3.30.0` untuk lint prosa
- LibreOffice `26.8.3.1` (Flatpak `org.libreoffice.LibreOffice`)
- `python-docx` `1.2.0` untuk membangun dan memeriksa DOCX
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
- `make docx` menjalankan `scripts/apply_table_text_size.py` setelah render agar
  teks tabel 10 pt tanpa mengubah spasi daftar. Ukuran 10 pt berada dalam
  rentang 8–10 pt yang diizinkan pedoman UIB untuk tabel lebar.
- `python3 scripts/check_captions.py` memeriksa bahwa setiap tabel dan gambar
  memiliki caption serta dirujuk di prosa.

## Front matter dan referensi gaya

```bash
uv run --with python-docx==1.2.0 python scripts/build_front_matter.py --out front-matter.docx
uv run --with python-docx==1.2.0 python scripts/check_docx.py front-matter.docx
uv run --with python-docx==1.2.0 python scripts/style_reference.py reference.docx
```

- Footer dimulai pada halaman Abstrak; halaman judul, Lembar Pengesahan, dan
  Lembar Pernyataan tidak memakai footer.
- Daftar Pustaka dikelola manual di `chapters/06-daftar-pustaka.qmd`; tidak ada
  `references.bib`, sehingga daftar manual menjadi sumber acuan.
- Teks tabel memakai gaya `Table Text` 10 pt. Gaya `Compact` tetap 12 pt untuk
  daftar rapat.
