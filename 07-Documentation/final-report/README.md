# Laporan Akhir — Jaringan Terapan

Sumber laporan ada di `report.qmd`, dengan bab-bab di `chapters/` dan aset di
`assets/`. `reference.docx` adalah referensi gaya DOCX untuk Pandoc.

## Tool (versi terverifikasi, 9 Desember 2026)

- Quarto `1.11.9`
- Pandoc `3.14`
- Vale `3.30.0` untuk lint prosa
- LibreOffice `26.8.3.1` (Flatpak `org.libreoffice.LibreOffice`)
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
