# Jaringan Kampus 3TIMA (SRWE)

> **Singkatan:** WLC = Wireless LAN Controller (pengendali Wi-Fi); VLAN = Virtual Local Area Network; ACL = Access Control List (daftar kendali akses); DHCP = Dynamic Host Configuration Protocol; DNS = Domain Name System; HSRP = Hot Standby Router Protocol; DMZ = Demilitarized Zone (zona terisolasi); PoE = Power over Ethernet; PLC = Programmable Logic Controller; SSID = Service Set Identifier (nama Wi-Fi).

Dokumentasi dan implementasi jaringan dua kampus untuk tugas Switching,
Routing, and Wireless Essentials (SRWE) v7.0.

- Kampus Batam — Batam: `10.30.0.0/16`
- Kampus Tanjungpinang — Tanjungpinang: `10.31.0.0/16`
- Baseline desain 1.5 · 5 Desember 2026

## Struktur folder

| Folder | Isi |
|---|---|
| `00-Foundation/` | Latar belakang, kapasitas, perbedaan kampus, wireless, glosarium |
| `01-Requirements/` | Kebutuhan fungsional dan traceability matrix |
| `02-Architecture/` | Arsitektur jaringan, topologi logis/fisik, diagram, dan build LaTeX |
| `03-Addressing/` | Rencana IPv4, IPv6, dan VLAN/IP |
| `04-Implementation/` | Konfigurasi CLI per device, playbook, dan build map Packet Tracer |
| `05-Verification/` | Test matrix |
| [`06-Troubleshooting/`](06-Troubleshooting/README.md) | Laporan lima skenario wajib, satu skenario opsional, dan tutorial troubleshooting |
| `07-Documentation/` | Laporan akhir English (`final-report-en/`, build PDF) |
| `08-Packet-Tracer/` | File simulasi Packet Tracer dan backup-nya |

## Dokumen acuan

- `DESIGN-BRIEF-v2.md` — sumber kebenaran revisi v2.
- `OPENCODE-TASKS.md` — aturan penulisan dan pembaruan dokumentasi.
- `OPENCODE-BUILD-PKT.md` — urutan pembangunan file Packet Tracer.
- `opencode.json` — konfigurasi MCP `packet-tracer` untuk OpenCode.
- [`docs/guide/thericers-handoff.md`](docs/guide/thericers-handoff.md) — panduan implementasi, fault, dan evidence untuk kolaborator.

Urutan prioritas isi konfigurasi ada di `OPENCODE-BUILD-PKT.md`. Folder
`_arsip/` berisi dokumen lama dan tidak boleh dipakai sebagai acuan.

## Build dokumen

```bash
make diagrams   # render diagram dan rack elevation
make docs       # compile dokumen LaTeX, master A3, dan laporan DOCX
make report     # build laporan akhir English (PDF)
make all        # diagrams + docs
make check      # cek diagram, label, font, dan PDF
make clean      # hapus file bantu LaTeX dan hasil build laporan
```

Kebutuhan tool (D2, Python/uv, LuaLaTeX, Quarto, Pandoc, LibreOffice) dan
detail render ada di `02-Architecture/README.md`. Versi tool dan perintah
build laporan ada di `07-Documentation/final-report-en/README.md`.

## Berkas lokal (bukan deliverable)

Folder berikut dipakai untuk kerja lokal dan sudah diabaikan Git:

- `configs-test/` dan `dev-test/` — konfigurasi uji dan log hasil uji CLI.
- `_opencode/` — catatan kerja, rencana, dan skrip pengecekan.
- `_arsip/` — arsip dokumen lama; jangan dipakai sebagai acuan desain. Cadangan
  sebelum revisi v2 ada di `_arsip/_backup-pra-v2-2026-12-05.zip`.
- `tools/` — server MCP Packet Tracer dan virtualenv lokal.

## Status Packet Tracer

File utama ada di `08-Packet-Tracer/`: `3TIMA-REWORK.pkt` (di-gitignore; distribusi terpisah) dan checkpoint `checkpoints/01-pemasangan-kabel.pkt`. `backups/` menyimpan snapshot lama.
