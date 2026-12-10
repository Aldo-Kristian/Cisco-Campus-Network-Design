# Audit Naming Convention — 3TIMA Campus Network

**Status:** inventaris read-only. Tidak ada file lain yang diubah. Laporan ini tidak di-stage, tidak di-commit, dan tidak di-push.

**Tanggal audit:** 10 Desember 2026
**Ruang lingkup:** seluruh dokumentasi teks di repo, seluruh konfigurasi CLI/startup/paste package, seluruh file Packet Tracer, dan topologi Packet Tracer yang sedang terbuka.
**Sifat laporan:** hanya mengumpulkan nama, bukti, dampak, dan pertanyaan. Tidak ada keputusan penamaan di sini.

---

## 1. Cakupan dan Metode

### 1.1 File dan objek yang dipindai

| Kelompok | Yang dipindai | Jumlah | Keterangan |
|---|---|---:|---|
| Fondasi | `00-Foundation/01-latar-belakang.md`, `02-kapasitas.md`, `03-perbedaan-kampus.md`, `04-wireless.md`, `05-glosarium.md` | 5 file | Teks penuh |
| Requirements | `01-Requirements/project-requirements.md`, `traceability-matrix.xlsx` | 2 file | MD teks penuh; XLSX dibaca per sheet |
| Arsitektur | `02-Architecture/*.md`, `*.tex`, `README.md`, `generated/rack-tables.tex`, `diagrams/scene/*.json`, `diagrams/data/rack-plan.json`, `diagrams/src/*.d2`, `diagrams/rendered/*.svg` | 30+ file teks | PDF/PNG tidak diekstrak teksnya; SVG dan JSON dibaca |
| Addressing | `03-Addressing/ipv4-plan.md`, `ipv6-plan.md`, `vlan-ip-plan.md` | 3 file | Teks penuh |
| Implementasi | `04-Implementation/*.md`, `paste-package/**/*.txt`, `pt-startup-configs/**/*.txt`, `MANIFEST.md`, `PASTE-README.md` | 4 MD utama + 120+ TXT | Teks penuh; blok CLI dibaca |
| Verifikasi | `05-Verification/test-matrix.xlsx` | 1 file | XLSX dibaca per sheet |
| Troubleshooting | `06-Troubleshooting/*.md`, `evidence/*.md`, `_instructor/*.md`, README evidence FLT-05 | 20+ file | Teks penuh |
| Dokumentasi akhir | `07-Documentation/final-report.md`, `final-report.tex`, `project-master-blueprint.md` | 3 file teks | PDF tidak diekstrak |
| Packet Tracer | `08-Packet-Tracer/3TIMA-REWORK.pkt` (aktif), `3TIMA-REWORK - Copy.pkt`, `checkpoints/A-physical.pkt`, seluruh `.pkt` di `_arsip/` dan `_arsip/backups/` | 12 file `.pkt` | Hanya topologi live yang dapat dibaca; isi biner `.pkt` tidak |
| Root | `README.md`, `DESIGN-BRIEF-v2.md`, `OPENCODE-TASKS.md`, `OPENCODE-BUILD-PKT.md` | 4 file | Teks penuh |
| Kerja lokal | `configs-test/*.txt`, `dev-test/**/*.txt`, `dev-test/**/*.md` | 100+ file | Dipindai untuk nama uji; bukan deliverable |
| Catatan kerja | `_opencode/OPEN-QUESTIONS.md`, `LIMITASI-AWAL.md`, `UPDATE-PLAN.md`, `UPDATE-LOG.md`, skrip `*.py` | 4 MD + 40 skrip | Catatan kerja (gitignored); dibaca untuk jejak keputusan dan nama lama |
| Arsip | `_arsip/*.md`, `_arsip/backups/*.pkt`, `_arsip/*.pkt` | 5 MD + 6 PKT | Dipindai sebagai pembanding; arsip tidak dipakai sebagai acuan desain |

### 1.2 Cara membaca Packet Tracer

- Topologi live dibaca lewat bridge Packet Tracer MCP: **71 perangkat**, lengkap dengan nama, model, port, dan koneksi.
- File yang sedang terbuka dipastikan dari judul jendela Packet Tracer: `C:\3TIMA-SRWE-FINAL\08-Packet-Tracer\3TIMA-REWORK.pkt`.
- Konfigurasi IOS dibaca lewat `show running-config` pada 22 perangkat IOS. Angka kemunculan di laporan ini dihitung dari 109 file teks aktif (`*.md`, `*.txt`) di luar `tools/`, `_opencode-build/`, `dev-test/`, `_arsip/`, `_backup/`, dan folder `parts/`. Untuk PT, yang dihitung adalah objek (nama perangkat, port, VLAN, deskripsi), bukan baris teks.
- Nama yang hanya ada di XLSX tidak masuk hitungan teks; XLSX dibaca terpisah dan disebutkan di bagian kode.

### 1.3 Batas yang harus dibaca sebelum tabel

1. **Nama yang tidak ditemukan tetap dilaporkan sebagai nol.** Contoh: `PC-FLC`, `LAPTOP-MHS`, dan `Kampus-A` sebagai nama mandiri tidak ditemukan. `WLC-A` justru ditemukan sebagai nama sistem di playbook, bukan sebagai nama perangkat PT.
2. **Kepanjangan tidak ditebak.** Kalau sumber tidak menulis kepanjangan, kolom arti berisi `TIDAK DIKETAHUI`.
3. **Baris keluarga.** Untuk nama yang berpola sama dan hanya berbeda indeks, satu baris memuat semua nama persisnya. Ini berlaku untuk AP, PC, hostname jaringan, dan kode.
4. **Uji kejelasan** memakai tiga pertanyaan: (1) benda/entitas apa, (2) milik siapa/di mana, (3) fungsinya. `Lulus` = ketiganya dapat ditebak dari nama saja; `Sebagian` = satu tidak dapat ditebak; `Gagal` = dua atau lebih tidak dapat ditebak.
5. **Kode masalah** bisa lebih dari satu: S, K, G, T, I, P, B, X.

---

## 2. Ringkasan Statistik

<!-- STATS_START -->
> Angka di bawah dihitung dari baris inventaris di bagian 3. Satu baris keluarga dihitung satu entri; jumlah nama persisnya dicantumkan di kolom “Nama unik”.

| Kategori | Nama unik | Entri | Lulus | Sebagian | Gagal | Kode masalah yang muncul |
|---|---:|---:|---:|---:|---:|---|
| Kampus | 5 | 5 | 2 | 0 | 3 | S, K, I, P, X |
| Gedung-Fakultas | 28 | 13 | 0 | 0 | 13 | S, K, T, I, P, B, X |
| Perangkat jaringan | 29 | 15 | 2 | 6 | 7 | S, K, G, T, I, P, B, X |
| Server | 11 | 7 | 0 | 5 | 2 | S, G, T, I, P, X |
| PC-Laptop | 35 | 14 | 0 | 8 | 6 | S, K, G, T, I, P, B, X |
| AP | 18 | 9 | 0 | 3 | 6 | S, K, T, I, X |
| VLAN | 30 | 23 | 6 | 9 | 8 | S, K, G, T, I, P, B, X |
| ACL | 15 | 15 | 0 | 13 | 2 | S, K, T, I, B, X |
| DHCP pool | 24 | 9 | 1 | 2 | 6 | S, K, G, T, I, B, X |
| SSID | 13 | 5 | 0 | 2 | 3 | S, K, I, P, B, X |
| WLC interface | 12 | 7 | 1 | 3 | 3 | S, K, G, T, I, B, X |
| AP Group | 11 | 7 | 1 | 3 | 3 | S, K, T, I, B, X |
| Username | 1 | 1 | 0 | 1 | 0 | G |
| DNS | 5 | 3 | 2 | 0 | 1 | S, K, B |
| File | 32 | 12 | 0 | 1 | 11 | S, K, G, T, I, P, X |
| Kode internal | ±250 kode | 18 keluarga | 3 | 5 | 10 | S, K, T, I, X |
| Istilah dokumen | 15 | 9 | 1 | 3 | 5 | S, K, G, T, I, B, X |

**Jumlah entri inventaris:** 172 baris. **Jumlah nama persis yang tercantum:** 284 nama, ditambah sekitar 250 kode internal.

**Jumlah entri yang gagal uji:** 89. **Sebagian:** 64. **Lulus:** 19.

### 2.1 Jumlah entri per jenis masalah

| Kode | Arti | Entri yang membawa kode ini |
|---|---|---:|
| S | Singkatan/kode tanpa kepanjangan di tempat yang sama | 110 |
| K | Kode internal proyek | 62 |
| G | Terlalu generik/kata tidak jelas | 48 |
| T | Tidak lengkap/terpotong | 69 |
| I | Tidak konsisten | 48 |
| P | Abstrak/tidak mencerminkan dunia nyata | 41 |
| B | Campuran bahasa/gaya | 32 |
| X | Salah/menyesatkan | 39 |

### 2.2 15 nama yang paling sering muncul dan gagal uji kejelasan

| Peringkat | Nama | Kemunculan teks | File | Alasan gagal (satu kalimat) |
|---:|---|---:|---:|---|
| 1 | `WLC` | 489 | 37 | Nama perangkat `WLC` tidak menandai kampus; Kampus B memakai `WLC-B`, sedangkan nama sistem Kampus A `WLC-A` hanya ada di playbook. |
| 2 | `PC-F1` | 244 | 21 | `F1` tidak menyebut fakultas; di PT Kampus B nama yang sama menjadi `PC-F1-B`. |
| 3 | `ACC-F1` | 221 | 37 | `ACC` dan `F1` sama-sama kode; pembaca tidak tahu switch gedung apa dan fakultas mana. |
| 4 | `Kampus B` | 150 | 36 | Huruf B tidak menyebut Tanjungpinang dan terdengar seperti kampus cabang. |
| 5 | `Kampus A` | 135 | 34 | Huruf A tidak menyebut Batam; nama ini juga dipakai untuk dua entitas berbeda di banyak tabel. |
| 6 | `ACC-SHARED` | 93 | 27 | `SHARED` tidak menjelaskan siapa yang berbagi dan layanan apa yang ada di dalamnya. |
| 7 | `ACC-LIB` | 83 | 26 | `LIB` adalah potongan `LIBRARY`; sumber lain memakai `LIBRARY` dan `pustaka`. |
| 8 | `AP_MGMT` | 81 | 48 | `MGMT` tidak baku; VLAN ini juga mudah tertukar dengan `MANAGEMENT` dan pool `MGMT_AP`. |
| 9 | `ADMIN` | 64 | 23 | Generik: tidak jelas admin kampus, rektorat, atau administrator jaringan. |
| 10 | `WLAN_CORP` | 53 | 23 | `CORP` tidak dijelaskan; entitas yang sama memakai `Kampus-Staf`, `corp-int`, dan `ACL_CORP_IN`. |
| 11 | `FTIM` | 50 | 19 | Kepanjangan hanya ada di `DESIGN-BRIEF-v2.md`, bukan di tempat nama itu dipakai. |
| 12 | `ACC-F2` | 50 | 21 | Pola `ACC-F2` mengulang masalah `ACC` + `F2`. |
| 13 | `FKP` | 47 | 19 | Kepanjangan tidak muncul di requirements, arsitektur, VLAN, atau CLI. |
| 14 | `ACC-F4` | 44 | 21 | Sama seperti `ACC-F1`; `F4` juga berarti fakultas berbeda di kampus berbeda. |
| 15 | `ACC-F1-B` | 43 | 21 | Tiga kode bertumpuk (`ACC`, `F1`, `B`) tanpa satu pun kepanjangan di nama itu. |
<!-- STATS_END -->

---

## 3. Inventaris per Kategori

### 3.1 Kampus

| Nama persis | Kategori | Dipakai di mana | Jml | Arti menurut sumber | Uji | Kode | Pertanyaan orang awam | Dampak jika diganti | Data yang kurang |
|---|---|---|---|---|---:|---|---|---|---|
| `Kampus A` | Kampus | `01-Requirements/project-requirements.md:71`; `README.md:6`; `04-Implementation/campus-cli-per-device.md:94` (banner); 34 file | 135 / 34 file | “Campus A — Batam”, kawasan industri dan perdagangan (`project-requirements.md:71`; `00-Foundation/03-perbedaan-kampus.md:10`) | Gagal | S, K, P, X | “A itu kampus mana, dan kenapa tidak ada nama kotanya?” | 37 nama perangkat A tanpa penanda + 4 banner + 4 SSID + seluruh tabel dokumen | Q-K1 |
| `Kampus B` | Kampus | `project-requirements.md:72`; `README.md:7`; `04-Implementation/campus-cli-per-device-KampusB.md:92` (banner); 36 file | 150 / 36 file | “Campus B — Tanjungpinang”, kampus maritim dan pemerintahan (`project-requirements.md:72`); ditegaskan bukan cabang Kampus A (`:158`) | Gagal | S, K, P, X | “B itu cabang A atau kampus mandiri? Kota mana?” | 34 nama perangkat B ber-sufiks `-B` + 4 banner + 4 SSID + seluruh tabel dokumen | Q-K2 |
| `KampusB` | Kampus | Nama file `campus-cli-per-device-KampusB.md`, `campus-network-device-playbook-KampusB.md`; rujukan `OPENCODE-BUILD-PKT.md:55`; 9 file | 33 / 9 file | Varian tertulis dari `Kampus B`; tidak ada definisi terpisah | Gagal | I, B | “Kenapa ada ‘Kampus B’ dan ‘KampusB’?” | 2 nama file + semua rujukan silang ke file itu | Q-K2 |
| `Batam` | Kampus | `00-Foundation/03-perbedaan-kampus.md:10`; `01-Requirements/project-requirements.md:71`; `DESIGN-BRIEF-v2.md:5`; 14 file | 53 / 14 file | Kota Batam, lokasi Kampus A (`project-requirements.md:71`) | Lulus | — | “Batam ini kampus A, ya?” | 0 nama perangkat/SSID memakai kata ini; hanya prosa dan tabel | Q-K1 |
| `Tanjungpinang` | Kampus | `00-Foundation/03-perbedaan-kampus.md:10`; `project-requirements.md:72`; `README.md:7`; 13 file | 44 / 13 file | Kota Tanjungpinang, lokasi Kampus B (`project-requirements.md:72`) | Lulus | — | “Tanjungpinang ini kampus B, ya?” | 0 nama perangkat/SSID memakai kata ini; hanya prosa dan tabel | Q-K2 |

**Hasil pencarian negatif:** `Kampus-A` dan `Kampus-B` sebagai nama mandiri: **0 kemunculan**. `PC-FLC`: **0**. `LAPTOP-MHS`: **0**. Ejaan `Tanjung Pinang` (dua kata): **0**; sumber selalu menulis `Tanjungpinang` (44 kemunculan di 13 file). `WLC-A` **ditemukan** sebagai nama sistem di `campus-network-device-playbook.md:1713` dan `_opencode/OPEN-QUESTIONS.md:13`; nama lama `WLC-3TIMA` muncul 2 kali di `_opencode` dan `3TIMA-WLC` hanya di arsip.

### 3.2 Gedung-Fakultas

| Nama persis | Kategori | Dipakai di mana | Jml | Arti menurut sumber | Uji | Kode | Pertanyaan orang awam | Dampak jika diganti | Data yang kurang |
|---|---|---|---|---|---:|---|---|---|---|
| `FTIM` | Gedung-Fakultas | `DESIGN-BRIEF-v2.md:205`; VLAN 10 A (`project-requirements.md:275`); `ACC-F1`; `AP-F1`; `PC-F1`; `AG-F1`; 19 file | 50 / 19 file | Fakultas Teknik Industri dan Manufaktur Cerdas (`DESIGN-BRIEF-v2.md:205`) | Gagal | S, K, P | “FTIM itu fakultas apa?” | VLAN 10 + VLAN 11 + switch + AP + PC + AP group + 2 pool + WLC interface + deskripsi interface | Q-F1 |
| `FTDS` | Gedung-Fakultas | `DESIGN-BRIEF-v2.md:206`; VLAN 20 A (`project-requirements.md:276`); `ACC-F2`; `AP-F2`; `AG-F2`; 19 file | 50 / 19 file | Fakultas Teknologi Digital dan Siber (`DESIGN-BRIEF-v2.md:206`) | Gagal | S, K, P | “FTDS itu fakultas apa?” | VLAN 20 + VLAN 21 + switch + AP + PC + AP group + 2 pool + WLC interface | Q-F2 |
| `FMPL` | Gedung-Fakultas | `DESIGN-BRIEF-v2.md:207`; VLAN 30 A (`project-requirements.md:277`); `ACC-F3`; `AP-F3`; `AG-F3`; 19 file | 46 / 19 file | Fakultas Maritim, Perkapalan dan Logistik (`DESIGN-BRIEF-v2.md:207`) | Gagal | S, K, P | “FMPL itu fakultas apa?” | VLAN 30 + VLAN 31 + switch + AP + PC + AP group + 2 pool + WLC interface | Q-F3 |
| `FBPI` | Gedung-Fakultas | `DESIGN-BRIEF-v2.md:208`; VLAN 40 A (`project-requirements.md:278`); `ACC-F4`; `AP-F4`; `AG-F4`; 19 file | 46 / 19 file | Fakultas Bisnis dan Perdagangan Internasional (`DESIGN-BRIEF-v2.md:208`) | Gagal | S, K, P | “FBPI itu fakultas apa?” | VLAN 40 + VLAN 41 + switch + AP + PC + AP group + 2 pool + WLC interface | Q-F4 |
| `FKP` | Gedung-Fakultas | `DESIGN-BRIEF-v2.md:217`; VLAN 10 B (`project-requirements.md:275`); `ACC-F1-B`; `AP-F1-B`; 19 file | 47 / 19 file | Fakultas Kelautan dan Perikanan (`DESIGN-BRIEF-v2.md:217`) | Gagal | S, K, P | “FKP itu fakultas apa?” | VLAN 10 B + VLAN 11 B + switch + AP + PC + AP group + 2 pool + WLC interface | Q-F5 |
| `FPP` | Gedung-Fakultas | `DESIGN-BRIEF-v2.md:218`; VLAN 20 B (`project-requirements.md:276`); `ACC-F2-B`; `AP-F2-B`; 19 file | 44 / 19 file | Fakultas Pariwisata dan Perhotelan (`DESIGN-BRIEF-v2.md:218`) | Gagal | S, K, P | “FPP itu fakultas apa?” | VLAN 20 B + VLAN 21 B + switch + AP + PC + AP group + 2 pool + WLC interface | Q-F6 |
| `FAPP` | Gedung-Fakultas | `DESIGN-BRIEF-v2.md:219`; VLAN 30 B (`project-requirements.md:277`); `ACC-F3-B`; `AP-F3-B`; 19 file | 44 / 19 file | Fakultas Administrasi Publik dan Pemerintahan (`DESIGN-BRIEF-v2.md:219`) | Gagal | S, K, P | “FAPP itu fakultas apa?” | VLAN 30 B + VLAN 31 B + switch + AP + PC + AP group + 2 pool + WLC interface | Q-F7 |
| `FKBM` | Gedung-Fakultas | `DESIGN-BRIEF-v2.md:220`; VLAN 40 B (`project-requirements.md:278`); `ACC-F4-B`; `AP-F4-B`; 19 file | 44 / 19 file | Fakultas Keguruan dan Budaya Melayu (`DESIGN-BRIEF-v2.md:220`) | Gagal | S, K, P | “FKBM itu fakultas apa?” | VLAN 40 B + VLAN 41 B + switch + AP + PC + AP group + 2 pool + WLC interface | Q-F8 |
| `F1`, `F2`, `F3`, `F4` | Gedung-Fakultas | `project-requirements.md:275-278` (“faculty 1–4”); `WIFI_MHS_F1..F4`; `ACC-F1..F4`; `AP-F1..F4`; `AG-F1..F4`; 55/37/37/38 file | 717/169/159/189 (substring) | Tidak ada kepanjangan. Di A: FTIM/FTDS/FMPL/FBPI; di B: FKP/FPP/FAPP/FKBM (`DESIGN-BRIEF-v2.md:205-220`) | Gagal | S, K, I, P, X | “F1 itu fakultas nomor satu yang mana? Kampus A atau B?” | 7 pola nama per fakultas per kampus; nomor yang sama menunjuk fakultas berbeda di A dan B | Q-F9 |
| `F1-B`, `F2-B`, `F3-B`, `F4-B` | Gedung-Fakultas | `DESIGN-BRIEF-v2.md:217-220`; `campus-cli-per-device-KampusB.md:119-125`; `ACC-F1-B..F4-B`; 19–21 file | 55/43/43/53 | Fakultas 1–4 versi Kampus B; `B` tidak dijelaskan sebagai kampus | Gagal | S, K, I, P, X | “F1-B itu fakultas B nomor satu, atau fakultas satu kampus B?” | 4 switch + 4 AP + 4 PC + 4 AP group + 4 VLAN + 4 pool | Q-F9 |
| `Faculty 1`, `Faculty 2`, `Faculty 3`, `Faculty 4` | Gedung-Fakultas | `project-requirements.md:275-278` (kolom Intended Use); `03-Addressing/vlan-ip-plan.md:312` | 1 / 1 file each | Nomor fakultas, bukan nama fakultas | Gagal | G, T, B | “Faculty 1 itu siapa?” | 1 baris tabel requirements + 1 baris tabel IPv6 | Q-F2 |
| `FACULTY_A`, `FACULTY_B`, `FACULTY_C`, `FACULTY_D` | Gedung-Fakultas | `02-Architecture/logical-topology.tex:287-290` (tabel VLAN) | 1 / 1 file | Nama VLAN lama; tidak sama dengan `FTIM` dan kawan-kawan | Gagal | I, T, X | “FACULTY_A ini fakultas apa?” | Tabel VLAN di PDF logical-topology (sumber `.tex`) + pembaca yang membandingkan dengan MD | Q-F9 |
| `Faculty A`, `Faculty B`, `Faculty C`, `Faculty D` | Gedung-Fakultas | `02-Architecture/physical-topology.tex:90`; `diagrams/scene/physical-floor.json` (label ruangan); `diagrams/rendered/physical-floor.svg:85` | 1 / 3 file | Label ruangan IDF; tidak menyebut FTIM/FKP | Gagal | G, I, P, B, X | “Faculty A ini gedung fakultas apa?” | Label ruangan + PDF/SVG physical-floor + teks `.tex` | Q-F9 |

### 3.3 Perangkat jaringan

| Nama persis | Kategori | Dipakai di mana | Jml | Arti menurut sumber | Uji | Kode | Pertanyaan orang awam | Dampak jika diganti | Data yang kurang |
|---|---|---|---|---|---:|---|---|---|---|
| `CORE-SW1`, `CORE-SW2` | Perangkat jaringan | `project-requirements.md:185`; `packet-tracer-build-map.md:66-67`; PT live; 37 file | `CORE-SW1` 221/37 | Core switch 1 dan 2 Kampus A (`project-requirements.md:185`) | Sebagian | G, I, P | “Ini core kampus mana?” | 2 hostname + 2 banner + 14 deskripsi trunk + semua tabel/CLI | Q-P1 |
| `CORE-SW1-B`, `CORE-SW2-B` | Perangkat jaringan | `project-requirements.md:186`; PT live; `campus-cli-per-device-KampusB.md:84,655` | `CORE-SW1-B` 43/21; `CORE-SW2-B` 33/18 | Core switch 1 dan 2 Kampus B | Lulus | S, K | “B ini kampus B, ya?” | 2 hostname + 2 banner + 14 deskripsi trunk | Q-P2 |
| `EDGE-R1`, `ISP-R1` | Perangkat jaringan | `project-requirements.md:195`; `packet-tracer-build-map.md:75-76`; PT live | `EDGE-R1` 44/22; `ISP-R1` 50/21 | Edge router dan ISP router Kampus A | Sebagian | S, G, P | “Edge/ISP ini punya kampus mana?” | 2 hostname + 2 banner + deskripsi link + semua tabel/CLI | Q-P3 |
| `EDGE-R1-B`, `ISP-R1-B` | Perangkat jaringan | `project-requirements.md:196`; PT live; CLI B:3342,3466 | `EDGE-R1-B` 38/20; `ISP-R1-B` 41/20 | Edge router dan ISP router Kampus B | Lulus | S, K | “B ini kampus B, ya?” | 2 hostname + 2 banner + deskripsi link | Q-P4 |
| `ACC-F1`, `ACC-F2`, `ACC-F3`, `ACC-F4` | Perangkat jaringan | `project-requirements.md:187,209`; `packet-tracer-build-map.md:68-71`; PT live | 221/50/38/44; 21–37 file | Access switch gedung fakultas 1–4 Kampus A | Gagal | S, K, P | “ACC itu apa? F1 fakultas apa?” | 4 hostname + 4 banner + 4 blok VLAN + 4 trunk + 4 deskripsi + 4 AP group | Q-P5 |
| `ACC-F1-B`, `ACC-F2-B`, `ACC-F3-B`, `ACC-F4-B` | Perangkat jaringan | `project-requirements.md:188,210`; PT live; CLI B:1226,1571,1916,2261 | 43/33/32/38; 18–21 file | Access switch gedung fakultas 1–4 Kampus B | Gagal | S, K, P | “ACC-F1-B itu switch fakultas apa?” | 4 hostname + 4 banner + 4 blok VLAN + 4 trunk | Q-P6 |
| `ACC-SHARED`, `ACC-SHARED-B` | Perangkat jaringan | `project-requirements.md:189-190`; PT live; `physical-topology.md:169,213` | 93/27; 69/23 | Switch layanan bersama: administrasi, server farm, DMZ, WLAN, manajemen (`project-requirements.md:189-190`) | Gagal | S, G, T, P | “Shared dengan siapa? Isinya apa?” | 2 hostname + 2 banner + 2 AP + 2 AP group + 2 trunk + semua tabel | Q-P7 |
| `ACC-LIB` | Perangkat jaringan | `project-requirements.md:191`; PT live; `campus-network-device-playbook.md:2900` | 83 / 26 file | Access switch perpustakaan Kampus A (`project-requirements.md:191`) | Gagal | S, T, I | “LIB itu library atau apa?” | 1 hostname + 1 banner + 1 AP + 1 AP group + VLAN 60/95/99 + ACL/pool | Q-P8 |
| `ACC-ASRAMA`, `ACC-ASRAMA-B` | Perangkat jaringan | `project-requirements.md:192-193`; PT live | `ACC-ASRAMA` 4/1; `ACC-ASRAMA-B` 6/2 | Switch asrama internasional A dan asrama putra/putri B | Sebagian | S, G, T | “Asrama yang mana? Putra, putri, atau internasional?” | 2 hostname + 2 banner + 20 AP + 2 AP group | Q-P9 |
| `ACC-LAUT-B` | Perangkat jaringan | `project-requirements.md:194`; PT live; `physical-topology.md:228` | 37 / 14 file | Switch Stasiun Laut Kampus B (`project-requirements.md:194`) | Sebagian | S, T | “LAUT itu laut, stasiun laut, atau nama orang?” | 1 hostname + 1 banner + 2 AP + 1 AP group + ACL/pool | Q-P10 |
| `WLC`, `WLC-A`, `WLC-B` | Perangkat jaringan | `project-requirements.md:201-202`; `campus-network-device-playbook.md:1713` (`WLC-A`); `campus-network-device-playbook-KampusB.md:1701` (`WLC-B`); `_opencode/OPEN-QUESTIONS.md:13`; PT live; `logical-topology.md:125` | `WLC` 489/37; `WLC-A` 3/2; `WLC-B` 31/12 | Wireless LAN Controller Kampus A dan B (`project-requirements.md:201-202`); nama sistem `WLC-A`/`WLC-B` (`_opencode/OPEN-QUESTIONS.md:13`); `WLC-A`/`WLC-B` lulus, `WLC` gagal karena tidak menandai kampus | Sebagian | S, I, P | “WLC tanpa huruf itu kampus A atau B?” | 2 hostname + 2 banner + 2 trunk + 2 AP group + semua tabel; nama sistem WLC-A hanya di playbook, bukan di PT | Q-P11 |
| `WLC-PT` | Perangkat jaringan | `packet-tracer-build-map.md:41`; 7 file | 8 / 7 file | Platform WLC lama yang digantikan WLC 3504 (`packet-tracer-build-map.md:41`; `05-Verification/test-matrix.xlsx` V18) | Gagal | S, T, X | “WLC-PT ini perangkat yang mana? Masih dipakai?” | 7 dokumen + tabel limitasi | Q-P11 |
| `ACC-SHARED2` | Perangkat jaringan | `02-Architecture/physical-topology.md:257`; `project-master-blueprint.md:379`; 3 file | 3 / 3 file | Slot cadangan untuk switch shared kedua (`physical-topology.md:257`) | Sebagian | G, T | “Ini switch kedua atau angka 2?” | 3 dokumen + expansion register | Q-P12 |
| `ACC-Fx` | Perangkat jaringan | `02-Architecture/diagrams/data/rack-plan.json:50` | 1 / 1 file | Placeholder untuk salah satu `ACC-F1..F4` | Gagal | T, X | “Fx itu F1, F2, F3, atau F4?” | 1 rack plan + render rack-faculty | Q-P5 |
| `<DEVICE>` | Perangkat jaringan | `04-Implementation/campus-network-device-playbook.md:153,190`; B:154,191 | 4 / 2 file | Placeholder hostname di blok bersama | Gagal | T, X | “DEVICE ini diisi apa?” | 2 playbook + semua blok yang memakai placeholder | Q-P13 |

### 3.4 Server

| Nama persis | Kategori | Dipakai di mana | Jml | Arti menurut sumber | Uji | Kode | Pertanyaan orang awam | Dampak jika diganti | Data yang kurang |
|---|---|---|---|---|---:|---|---|---|---|
| `DHCP-DNS-SRV`, `DHCP-DNS-SRV-B` | Server | `project-requirements.md:197,199`; PT live; `packet-tracer-build-map.md:77` | 44/18; 15/10 | DHCPv4 + DNS server Kampus A/B (`project-requirements.md:197-199`) | Sebagian | S, G, T | “SRV itu server, tapi kenapa dua layanan digabung dalam satu nama?” | 2 hostname + 2 DNS record + 15 pool + semua tabel | Q-S1 |
| `WEB-SRV`, `WEB-SRV-B` | Server | `project-requirements.md:197,199`; PT live; `packet-tracer-build-map.md:78` | 102/22; 15/10 | HTTPS campus portal (`project-requirements.md:252`; `01-latar-belakang.md:38`) | Sebagian | S, G, P | “WEB-SRV itu portal, web biasa, atau server ujian?” | 2 hostname + DNS record + ACL + semua tabel | Q-S2 |
| `DMZ-SRV` | Server | `project-requirements.md:198`; PT live; `packet-tracer-build-map.md:79` | 23 / 12 file | Research and partner portal di VLAN 71 (`project-requirements.md:198`) | Sebagian | S, G, P | “DMZ-SRV itu server apa? Portal riset atau mitra?” | 1 hostname + static NAT + ACL + DNS + semua tabel | Q-S3 |
| `INET-SRV` | Server | `project-requirements.md:200`; PT live; `packet-tracer-build-map.md:80` | 103 / 24 file | External web server simulasi Internet (`project-requirements.md:200`) | Sebagian | S, P | “INET itu Internet, atau nama server?” | 1 hostname + 1 DNS record + 1 NAT + semua tabel | Q-S4 |
| `OPS-SRV`, `OPS-SRV-B` | Server | `project-requirements.md:214,447`; `03-Addressing/vlan-ip-plan.md:184,196`; 9–12 file | 19/9; 6/6 | Slot server operasional untuk AAA/RADIUS, Syslog, NTP; belum dibangun (`vlan-ip-plan.md:184`) | Gagal | S, K, T | “OPS itu operations, atau apa? Server ini ada?” | 2 alamat reserved + expansion register + blueprint | Q-S5 |
| `DNS-SRV` / “Dedicated DNS” | Server | `02-Architecture/physical-topology.md:256`; `03-Addressing/ipv4-plan.md:135` | 3 / 3 file | Alamat DNS khusus `.11`; belum dibangun (`ipv4-plan.md:135`) | Sebagian | G, T | “DNS-SRV ini server terpisah atau hanya alamat cadangan?” | 2 alamat + expansion register + tabel alamat | Q-S6 |
| `DHCP/DNS`, `WEB` (label diagram) | Server | `02-Architecture/diagrams/scene/devices.json:12-13`; `diagrams/rendered/logical-topology.svg` (label) | 1 / 2 file | Label tampilan untuk `DHCP-DNS-SRV` dan `WEB-SRV`; bukan nama hostname | Gagal | I, T, X | “DHCP/DNS ini perangkat yang sama dengan DHCP-DNS-SRV?” | 1 diagram scene + 1 SVG + 1 PDF | Q-S1 |

### 3.5 PC-Laptop

| Nama persis | Kategori | Dipakai di mana | Jml | Arti menurut sumber | Uji | Kode | Pertanyaan orang awam | Dampak jika diganti | Data yang kurang |
|---|---|---|---|---|---:|---|---|---|---|
| `PC-F1`, `PC-F2`, `PC-F3`, `PC-F4` | PC-Laptop | `packet-tracer-build-map.md:84`; PT live (A); `04-Implementation/campus-network-device-playbook-KampusB.md:1941-1944` (B juga memakai `PC-F1`) | 244/12/13/13; 21/5/5/5 file | PC endpoint fakultas 1–4; di A di `ACC-F1..F4 F0/11` | Gagal | S, K, T, I, X | “F1 itu fakultas apa? Ini PC kampus A atau B?” | 4 PC + 4 port + 4 VLAN + semua skenario fault | Q-E1 |
| `PC-F1-B`, `PC-F2-B`, `PC-F3-B`, `PC-F4-B` | PC-Laptop | PT live: `PC-F1-B` di `ACC-F1-B F0/11`, dst.; dokumen B hampir selalu menulis `PC-F1` tanpa `-B` (`campus-network-device-playbook-KampusB.md:69`) | 3/0/0/0; 2/0/0/0 file | PC endpoint fakultas 1–4 Kampus B; hanya `PC-F1-B` yang muncul di teks | Gagal | S, K, T, I, X | “Kenapa PT menulis `PC-F1-B` tetapi dokumen B menulis `PC-F1`?” | 4 PC + 4 port + 4 VLAN + seluruh dokumen B | Q-E2 |
| `PC-ADMIN`, `PC-ADMIN-B` | PC-Laptop | `packet-tracer-build-map.md:85`; PT live A `PC-ADMIN`, B `PC-ADMIN-B`; B CLI deskripsi `PC-ADMIN` (`campus-cli-per-device-KampusB.md:1350`) | 48/17; 5/3 | PC administrasi di VLAN 50 | Sebagian | S, G, I | “Admin kampus, rektorat, atau admin jaringan?” | 2 PC + 2 port + VLAN 50 + ACL + dokumen B | Q-E3 |
| `PC-LIB`, `PC-LIB-B` | PC-Laptop | `packet-tracer-build-map.md:85`; PT live; B CLI `PC-LIB` (`campus-cli-per-device-KampusB.md:1365`) | 34/13; 4/3 | PC perpustakaan di VLAN 60 | Gagal | S, T, I | “LIB itu library? Ini PC kampus mana?” | 2 PC + 2 port + VLAN 60 + ACL + pool | Q-E4 |
| `PC-MGMT`, `PC-MGMT-B` | PC-Laptop | `project-requirements.md:205`; PT live A/B; B CLI `PC-MGMT` (`:1408`) | 114/21; 6/4 | PC manajemen, sumber SSH resmi (`project-requirements.md:235`) | Sebagian | S, G, P | “MGMT itu management, tapi kampus mana?” | 2 PC + 2 port + VLAN 99 + ACL VTY + semua dokumen | Q-E5 |
| `PC-PLC` | PC-Laptop | `packet-tracer-build-map.md:86`; PT live `ACC-F1 F0/20`; `campus-network-device-playbook.md:1957` | 7 / 3 file | PC di Lab Industri, VLAN 110, alamat statis `10.30.110.10` (`vlan-ip-plan.md:505`) | Sebagian | S, K | “PLC itu apa? PC ini untuk lab apa?” | 1 PC + 1 port + VLAN 110 + ACL + semua dokumen | Q-E6 |
| `PC-CYBER` | PC-Laptop | `packet-tracer-build-map.md:86`; PT live `ACC-F2 F0/20`; `campus-network-device-playbook.md:1939` | 7 / 3 file | PC Cyber Lab, VLAN 120, DHCP (`vlan-ip-plan.md:506`) | Sebagian | S, K | “Cyber itu lab keamanan atau nama orang?” | 1 PC + 1 port + VLAN 120 + ACL + pool | Q-E7 |
| `PC-SENSOR`, `PC-SENSOR-B` | PC-Laptop | B playbook `:69` menulis `PC-SENSOR`; PT live `PC-SENSOR-B` di `ACC-LAUT-B F0/1`; `vlan-ip-plan.md:512` “Sea station sensor” | 1/1; 1/1 | PC sensor Stasiun Laut, VLAN 115 | Sebagian | S, T, I | “Sensor apa? Kenapa dokumen dan PT beda nama?” | 1 PC + 1 port + VLAN 115 + ACL + semua dokumen | Q-E8 |
| `PC0` | PC-Laptop | PT live: `PC0` di `WLC GigabitEthernet2`; tidak ada di dokumen mana pun | 1 objek | TIDAK DIKETAHUI. Tidak ada deskripsi, tidak ada dokumen, tidak ada koneksi ke jaringan kampus selain WLC G2 | Gagal | G, T, X | “PC0 ini PC apa? Kenapa tidak ada namanya?” | 1 PC + 1 port WLC G2 + topologi + semua screenshot | Q-E9 |
| `LAP-CORP`, `LAP-CORP-B` | PC-Laptop | `packet-tracer-build-map.md:87`; PT live A/B; B playbook `:1976` | 28/5; 2/2 | Laptop uji SSID `Kampus-Staf` (`campus-network-device-playbook.md:2012`) | Sebagian | S, G, T | “CORP itu corporate? Kampus mana?” | 2 laptop + 2 AP group + SSID + semua dokumen | Q-E10 |
| `LAP-GUEST`, `LAP-GUEST-B` | PC-Laptop | `packet-tracer-build-map.md:87`; PT live; B playbook `:1977` | 25/5; 2/2 | Laptop uji SSID `Kampus-Tamu` (`campus-network-device-playbook.md:2013`) | Sebagian | S, T | “Guest itu tamu, tapi kampus mana?” | 2 laptop + SSID + AP group + semua dokumen | Q-E11 |
| `LAP-ASRAMA`, `LAP-ASRAMA-B` | PC-Laptop | `packet-tracer-build-map.md:87`; PT live; B playbook `:1978` | 16/3; 2/2 | Laptop uji SSID `Kampus-Asrama` (`campus-network-device-playbook.md:2014`) | Sebagian | S, T | “Asrama putra, putri, atau internasional?” | 2 laptop + SSID + 2 AP group + semua dokumen | Q-E12 |
| `LAP-MHS`, `LAP-MHS-B` | PC-Laptop | PT live: dua laptop tanpa dokumen; `campus-network-device-playbook.md:1979` justru menulis “tidak ada laptop khusus di baseline” | 0 di dokumen; 2 objek PT | Laptop mahasiswa (dari pola `LAP` + `MHS`); tidak ada definisi resmi | Gagal | S, T, X | “MHS itu mahasiswa? Kenapa dokumen bilang tidak ada?” | 2 laptop + semua screenshot + SSID Kampus-Mahasiswa | Q-E13 |
| `PC-F1A`, `PC-F1B`, `PC-F2A`, `PC-F2B`, `PC-F3A`, `PC-F3B`, `PC-F4A`, `PC-F4B` | PC-Laptop | `02-Architecture/diagrams/scene/devices.json:20-27`; `diagrams/scene/logical.json`; `diagrams/rendered/logical-topology.svg:96` | 8 / 3 file | Dua PC per fakultas di diagram; huruf A/B tidak dijelaskan | Gagal | S, T, I, P, X | “F1A dan F1B itu dua kampus atau dua PC?” | 8 label diagram + 2 SVG/PDF + scene JSON | Q-E14 |

### 3.6 AP

| Nama persis | Kategori | Dipakai di mana | Jml | Arti menurut sumber | Uji | Kode | Pertanyaan orang awam | Dampak jika diganti | Data yang kurang |
|---|---|---|---|---|---:|---|---|---|---|
| `AP-F1`, `AP-F2`, `AP-F3`, `AP-F4` | AP | `project-requirements.md:203`; `campus-network-device-playbook.md:1838`; PT live `ACC-F1..F4 F0/1` | 16/4/3/3; 1–4 file | AP gedung fakultas 1–4 Kampus A | Gagal | S, K, P | “AP ini di gedung apa? F1 fakultas apa?” | 4 nama AP + 4 port + 4 AP group + 4 SSID mapping | Q-A1 |
| `AP-F1-B`, `AP-F2-B`, `AP-F3-B`, `AP-F4-B` | AP | `campus-network-device-playbook-KampusB.md:1827`; PT live | 5/4/3/3; 1 file | AP gedung fakultas 1–4 Kampus B | Gagal | S, K, P | “F1-B itu fakultas apa?” | 4 nama AP + 4 port + 4 AP group | Q-A2 |
| `AP-SHARED`, `AP-SHARED-B` | AP | `campus-network-device-playbook.md:1838,1887`; PT live `ACC-SHARED F0/5`, `ACC-SHARED-B F0/5` | 3/1; 3/1 | AP di gedung layanan bersama | Gagal | S, G, P | “Shared itu area apa?” | 2 AP + 2 port + 2 AP group | Q-A3 |
| `AP-LIB` | AP | `campus-network-device-playbook.md:1838,1886`; PT live `ACC-LIB F0/1` | 3 / 1 file | AP perpustakaan Kampus A | Gagal | S, T, I | “LIB itu library?” | 1 AP + 1 port + 1 AP group + SSID | Q-A4 |
| `AP-ASRAMA` | AP | `campus-network-device-playbook.md:1838,1888`; PT live `ACC-ASRAMA F0/1` | 4 / 1 file | AP asrama internasional Kampus A | Sebagian | S, G, T | “Asrama yang mana?” | 1 AP + 1 port + 1 AP group | Q-A5 |
| `AP-ASRAMA-B1`, `AP-ASRAMA-B2` | AP | `campus-network-device-playbook-KampusB.md:1827,1881-1882`; PT live `ACC-ASRAMA-B F0/1-F0/2` | 4/4; 1 file | Dua AP asrama B; B1/B2 tidak dijelaskan sebagai putra/putri | Sebagian | S, T | “B1 itu putra atau putri?” | 2 AP + 2 port + 2 AP group | Q-A6 |
| `AP-LAUT-B` | AP | `campus-network-device-playbook-KampusB.md:1827,1880`; PT live `ACC-LAUT-B F0/2` | 3 / 1 file | AP Stasiun Laut Kampus B | Sebagian | S, T | “LAUT itu laut, stasiun, atau nama?” | 1 AP + 1 port + 1 AP group | Q-A7 |
| `AP-1`, `AP-2` | AP | `02-Architecture/diagrams/scene/devices.json:16-17`; `logical-topology.svg:120-123`; `physical-floor.svg:111-114` | 2 / 3 file | Dua AP generik di diagram; diagram menaruhnya di VLAN 99 (`logical-topology.svg:132`) | Gagal | G, I, X | “AP-1 dan AP-2 ada di gedung mana?” | 2 label + 2 SVG/PDF + scene JSON | Q-A8 |
| `AP-3` | AP | `04-Implementation/campus-network-device-playbook.md:1431`; B:1428 (hanya komentar `description`) | 2 / 2 file | AP cadangan yang disebut di deskripsi port; tidak ada perangkat di PT | Gagal | T, X | “AP-3 ini ada atau hanya catatan?” | 2 dokumen + 2 deskripsi port | Q-A9 |

### 3.7 VLAN

| Nama persis | Kategori | Dipakai di mana | Jml | Arti menurut sumber | Uji | Kode | Pertanyaan orang awam | Dampak jika diganti | Data yang kurang |
|---|---|---|---|---|---:|---|---|---|---|
| `FTIM` / `FKP` (VLAN 10) | VLAN | `project-requirements.md:275`; CLI A:121, B:119; PT `Vlan10` | 50 + 47 | Nama fakultas 1 di A dan B; VLAN ID sama, fakultas berbeda | Gagal | S, K, I, P, X | “VLAN 10 ini fakultas apa? Kampus mana?” | 2 nama VLAN + 2 SVI + 2 deskripsi + 2 pool + 2 dokumen | Q-V1 |
| `FTDS` / `FPP` (VLAN 20) | VLAN | `project-requirements.md:276`; CLI A:123, B:121 | 50 + 44 | Nama fakultas 2 di A dan B | Gagal | S, K, I, P, X | “VLAN 20 fakultas apa?” | 2 nama VLAN + 2 SVI + 2 pool | Q-V2 |
| `FMPL` / `FAPP` (VLAN 30) | VLAN | `project-requirements.md:277`; CLI A:125, B:123 | 46 + 44 | Nama fakultas 3 di A dan B | Gagal | S, K, I, P, X | “VLAN 30 fakultas apa?” | 2 nama VLAN + 2 SVI + 2 pool | Q-V3 |
| `FBPI` / `FKBM` (VLAN 40) | VLAN | `project-requirements.md:278`; CLI A:127, B:125 | 46 + 44 | Nama fakultas 4 di A dan B | Gagal | S, K, I, P, X | “VLAN 40 fakultas apa?” | 2 nama VLAN + 2 SVI + 2 pool | Q-V4 |
| `ADMIN` (VLAN 50) | VLAN | `project-requirements.md:279`; CLI A:129, B:127; PT `Vlan50` | 64 / 23 file | Administrasi (`project-requirements.md:279`) | Sebagian | G, B | “Admin kampus atau admin jaringan?” | 2 nama VLAN + 2 SVI + 2 pool + ACL/pool | Q-V5 |
| `LIBRARY` (VLAN 60) | VLAN | `project-requirements.md:280`; CLI A:131, B:129; PT `Vlan60` | 67 / 25 file | Komputer perpustakaan (`project-requirements.md:280`) | Lulus | I, B | “Library atau perpustakaan?” | 2 nama VLAN + 2 SVI + 2 pool + ACL/pool | Q-V6 |
| `SERVER_FARM` (VLAN 70) | VLAN | `project-requirements.md:281`; CLI A:133, B:131; PT `Vlan70` | 54 / 22 file | Server kampus (`project-requirements.md:281`) | Lulus | B | “Server farm itu semua server?” | 2 nama VLAN + 2 SVI + server + ACL | Q-V7 |
| `GUEST` (VLAN 80) | VLAN | `project-requirements.md:282`; CLI A:135, B:133 | 53 / 23 file | Guest wireless (`project-requirements.md:282`) | Lulus | I, B | “Guest itu tamu, ya?” | 2 nama VLAN + 2 SVI + SSID + ACL + pool | Q-V8 |
| `WLAN_CORP` (VLAN 90) | VLAN | `project-requirements.md:283`; CLI A:137, B:135 | 53 / 23 file | Staff wireless (`project-requirements.md:283`) | Gagal | S, G, B | “CORP itu apa? Staff atau corporate?” | 2 nama VLAN + 2 SVI + SSID + ACL + pool | Q-V9 |
| `AP_MGMT` (VLAN 95) | VLAN | `project-requirements.md:284`; CLI A:139, B:137; PT `Vlan95` | 81 / 48 file | AP management (`project-requirements.md:284`) | Gagal | S, G, T, X | “AP_MGMT ini VLAN AP atau VLAN manajemen?” | 2 nama VLAN + 2 SVI + pool `AP_POOL` + ACL + semua dokumen | Q-V10 |
| `MANAGEMENT` (VLAN 99) | VLAN | `project-requirements.md:285`; CLI A:141, B:139; PT `Vlan99` | 178 / 46 file | Network and WLAN management (`project-requirements.md:285`) | Sebagian | G, B | “Management apa? Switch, WLC, atau keduanya?” | 2 nama VLAN + 2 SVI + ACL + pool `MGMT_AP` | Q-V11 |
| `WIFI_MHS_F1`..`F4` (VLAN 11/21/31/41) | VLAN | `project-requirements.md:286-289`; CLI A:143-149, B:141-147 | 42 each / 23 file | Student Wi-Fi fakultas 1–4 (`project-requirements.md:286-289`) | Gagal | S, K, T, B | “MHS itu mahasiswa? F1 fakultas apa?” | 8 nama VLAN (A/B) + 8 SVI + 8 pool + 8 WLC interface | Q-V12 |
| `WIFI_PUSTAKA` (VLAN 61) | VLAN | `project-requirements.md:290`; CLI A:151, B:149 | 43 / 23 file | Library Wi-Fi (`project-requirements.md:290`) | Gagal | S, T, I, B | “Pustaka itu library, ya?” | 2 nama VLAN + 2 SVI + 2 pool + interface `pustaka` + SSID | Q-V13 |
| `DMZ` (VLAN 71) | VLAN | `project-requirements.md:296`; CLI A:153; PT `Vlan71` | 118 / 31 file | Research and partner portal (`project-requirements.md:296`) | Lulus | — | “DMZ itu area server publik, ya?” | 1 nama VLAN + 1 SVI + DMZ-SRV + ACL | Q-V14 |
| `LAB_INDUSTRI` (VLAN 110) | VLAN | `project-requirements.md:297`; CLI A:155; PT `Vlan110` | 26 / 15 file | PLC and robotics lab, static addressing (`project-requirements.md:297`) | Lulus | I, B | “Lab industri itu lab apa?” | 1 nama VLAN + 1 SVI + PC-PLC + ACL | Q-V15 |
| `CYBER_LAB` (VLAN 120) | VLAN | `project-requirements.md:298`; CLI A:157; PT `Vlan120` | 30 / 15 file | Cyber range, Internet only (`project-requirements.md:298`) | Lulus | B | “Cyber lab itu lab keamanan?” | 1 nama VLAN + 1 SVI + PC-CYBER + ACL | Q-V16 |
| `ASRAMA_INTL` (VLAN 150 A) | VLAN | `project-requirements.md:299`; CLI A:159; PT `Vlan150` | 25 / 15 file | International dormitory (`project-requirements.md:299`) | Sebagian | S, T, B | “INTL itu internasional? Kampus mana?” | 1 nama VLAN + 1 SVI + interface `asrama-int` + AP group + ACSS | Q-V17 |
| `ASRAMA_PUTRA` (VLAN 150 B) | VLAN | `project-requirements.md:306`; CLI B:153; PT `Vlan150` | 26 / 16 file | Male dormitory (`project-requirements.md:306`) | Sebagian | I, P, X | “VLAN 150 di B ini putra, sedangkan di A internasional?” | 1 nama VLAN + 1 SVI + interface `asrama-putra`/`asrama-int` + AP group | Q-V18 |
| `ASRAMA_PUTRI` (VLAN 151 B) | VLAN | `project-requirements.md:307`; CLI B:155; PT `Vlan151` | 26 / 16 file | Female dormitory (`project-requirements.md:307`) | Sebagian | P | “Putri itu female dorm?” | 1 nama VLAN + 1 SVI + interface `asrama-putri` + AP group | Q-V19 |
| `STASIUN_LAUT` (VLAN 115 B) | VLAN | `project-requirements.md:305`; CLI B:151; PT `Vlan115` | 27 / 16 file | Sea station sensors and local lab (`project-requirements.md:305`) | Sebagian | I, B | “Stasiun Laut itu gedung atau lab?” | 1 nama VLAN + 1 SVI + switch + AP + ACL + sensor | Q-V20 |
| `CORE_TRANSIT` (VLAN 100) | VLAN | `project-requirements.md:313`; CLI A:161, B:157 | 45 / 19 file | Core-to-core floating-default transit (`project-requirements.md:313`) | Sebagian | G, T | “Transit itu apa?” | 2 nama VLAN + 2 SVI + Po1 + route | Q-V21 |
| `PARKING` (VLAN 998) | VLAN | `project-requirements.md:314`; CLI A:163, B:159 | 73 / 47 file | Unused switch ports (`project-requirements.md:314`) | Sebagian | G, P | “Parking itu VLAN untuk port kosong?” | 14 switch + semua port unused + dokumen | Q-V22 |
| `NATIVE` (VLAN 999) | VLAN | `project-requirements.md:315`; CLI A:165, B:161 | 73 / 47 file | Native VLAN on trunks (`project-requirements.md:315`) | Sebagian | G, T | “Native itu VLAN asli atau VLAN trunk?” | 14 switch + semua trunk + dokumen | Q-V23 |

### 3.8 ACL

| Nama persis | Kategori | Dipakai di mana | Jml | Arti menurut sumber | Uji | Kode | Pertanyaan orang awam | Dampak jika diganti | Data yang kurang |
|---|---|---|---|---|---:|---|---|---|---|
| `ACL_FACULTY_IN` | ACL | `04-Implementation/campus-cli-per-device.md:173`; B:169; 15+ file | 40+ / 10 file | ACL untuk VLAN fakultas 10–40 (`campus-network-device-playbook.md:247`) | Sebagian | S, G | “Faculty yang mana? Semua fakultas digabung?” | 2 core + 8 SVI + semua dokumen | Q-C1 |
| `ACL_ADMIN_IN` | ACL | CLI A:183, B:179 | 20+ / 8 file | ACL VLAN administrasi (`campus-network-device-playbook.md:271`) | Sebagian | G | “Admin kampus atau admin jaringan?” | 2 core + VLAN 50 + dokumen | Q-C2 |
| `ACL_LIBRARY_IN` | ACL | CLI A:193, B:189 | 20+ / 8 file | ACL VLAN perpustakaan (`campus-network-device-playbook.md:294`) | Sebagian | I, T | “Library atau LIB?” | 2 core + VLAN 60 + dokumen | Q-C3 |
| `ACL_GUEST_IN` | ACL | CLI A:203, B:199 | 20+ / 8 file | ACL VLAN guest (`campus-network-device-playbook.md:304`) | Sebagian | G, B | “Guest itu tamu?” | 2 core + VLAN 80 + dokumen | Q-C4 |
| `ACL_CORP_IN` | ACL | CLI A:211, B:207 | 20+ / 8 file | ACL VLAN staf (`campus-network-device-playbook.md:313`) | Gagal | S, G, B | “CORP itu apa?” | 2 core + VLAN 90 + dokumen | Q-C5 |
| `ACL_MGMT_IN` | ACL | CLI A:221, B:217 | 20+ / 8 file | ACL VLAN manajemen (`campus-network-device-playbook.md:335`) | Sebagian | S, G | “MGMT itu management?” | 2 core + VLAN 99 + dokumen | Q-C6 |
| `ACL_WIFI_MHS_IN` | ACL | CLI A:224, B:220 | 20+ / 8 file | ACL Wi-Fi mahasiswa (`campus-network-device-playbook.md:371`) | Gagal | S, T, B | “MHS itu mahasiswa?” | 2 core + 10 SVI + dokumen | Q-C7 |
| `ACL_ASRAMA_IN` | ACL | CLI A:232, B:228 | 20+ / 8 file | ACL asrama (`campus-network-device-playbook.md:372`) | Sebagian | G, T | “Asrama yang mana?” | 2 core + 3 SVI + dokumen | Q-C8 |
| `ACL_AP_IN` | ACL | CLI A:240, B:236 | 20+ / 8 file | ACL VLAN 95 AP management (`campus-network-device-playbook.md:373`) | Sebagian | S, G | “AP atau AP management?” | 2 core + VLAN 95 + dokumen | Q-C9 |
| `ACL_DMZ_IN` | ACL | CLI A:247; `packet-tracer-build-map.md:245` | 15+ / 7 file | ACL VLAN 71 DMZ (`campus-network-device-playbook.md:374`) | Sebagian | S, G | “DMZ itu area server?” | 2 core + VLAN 71 + dokumen | Q-C10 |
| `ACL_LAB_INDUSTRI_IN` | ACL | CLI A:255; `campus-network-device-playbook.md:375` | 15+ / 7 file | ACL VLAN 110 (`campus-network-device-playbook.md:375`) | Sebagian | S, T | “LAB_INDUSTRI_IN itu lab industri?” | 2 core + VLAN 110 + dokumen | Q-C11 |
| `ACL_CYBER_IN` | ACL | CLI A:259; `campus-network-device-playbook.md:376` | 15+ / 7 file | ACL VLAN 120 (`campus-network-device-playbook.md:376`) | Sebagian | S, T | “CYBER itu lab cyber?” | 2 core + VLAN 120 + dokumen | Q-C12 |
| `ACL_LAUT_IN` | ACL | CLI B:243; `campus-network-device-playbook-KampusB.md:374` | 15+ / 7 file | ACL VLAN 115 (`campus-network-device-playbook-KampusB.md:374`) | Sebagian | S, T | “LAUT itu Stasiun Laut?” | 2 core + VLAN 115 + dokumen | Q-C13 |
| `ACL_VTY_MGMT` | ACL | CLI A:266, B:251; 11 file | 30+ / 11 file | ACL standar untuk akses VTY dari `PC-MGMT` (`network-architecture.md:494`) | Sebagian | S, G | “VTY itu apa? MGMT itu management?” | 22 IOS device + semua dokumen | Q-C14 |
| `V6_CLIENT_IN` | ACL | CLI A:626, B:602; `ipv6-plan.md:314` | 30+ / 8 file | ACL IPv6 untuk VLAN 10–60 (`ipv6-plan.md:314`) | Sebagian | S, K | “V6 itu IPv6? CLIENT_IN itu arah masuk?” | 2 core + 6 SVI + semua dokumen | Q-C15 |

### 3.9 DHCP pool

| Nama persis | Kategori | Dipakai di mana | Jml | Arti menurut sumber | Uji | Kode | Pertanyaan orang awam | Dampak jika diganti | Data yang kurang |
|---|---|---|---|---|---:|---|---|---|---|
| `AP_POOL` | DHCP pool | `03-Addressing/vlan-ip-plan.md:243-253`; `04-Implementation/campus-network-device-playbook.md:1840`; PT live CORE-SW2 | 74 / 19 file | Pool DHCP AP di VLAN 95, option 150 ke WLC (`vlan-ip-plan.md:243`) | Lulus | S, K | “Pool AP untuk semua AP?” | 2 core + 2 VLAN 95 + semua dokumen | Q-D1 |
| `MGMT_AP` | DHCP pool | `03-Addressing/vlan-ip-plan.md:257-267`; `00-Foundation/04-wireless.md:72`; PT live CORE-SW2 | 62 / 20 file | Pool cadangan di VLAN 99, lease `.100–.119` (`vlan-ip-plan.md:257`) | Gagal | S, K, G, X | “Kenapa pool `MGMT_AP` ada di VLAN 99, bukan VLAN `AP_MGMT` 95?” | 2 core + 2 VLAN 99 + semua dokumen | Q-D2 |
| `FTIM`, `FTDS`, `FMPL`, `FBPI`, `FKP`, `FPP`, `FAPP`, `FKBM` | DHCP pool | `04-Implementation/campus-network-device-playbook.md:1596-1599`; B:1593-1596 | 8 nama / 2 file | Nama pool mengikuti nama VLAN fakultas (`campus-network-device-playbook.md:1614`) | Gagal | S, K, P | “Pool ini untuk fakultas apa?” | 8 pool Server-PT + 8 VLAN + semua dokumen | Q-D3 |
| `ADMIN`, `LIBRARY`, `CYBER_LAB` | DHCP pool | A playbook `:1600-1604`; B `:1597-1598` | 3 nama / 2 file | Pool VLAN 50/60/120 | Sebagian | G, I | “ADMIN, LIBRARY, CYBER_LAB ini pool atau VLAN?” | 3 pool + 3 VLAN + dokumen | Q-D4 |
| `guest-int`, `corp-int` | DHCP pool | A playbook `:1602-1603`; B `:1599-1600` | 2 nama / 2 file | Pool untuk interface WLC `guest-int` dan `corp-int` (`campus-network-device-playbook.md:1614`) | Gagal | S, G, B | “`-int` itu interface atau internet?” | 2 pool + 2 WLC interface + 2 SSID | Q-D5 |
| `mhs-f1`, `mhs-f2`, `mhs-f3`, `mhs-f4` | DHCP pool | A playbook `:1605-1608`; B `:1601-1604` | 4 nama / 2 file | Pool Wi-Fi mahasiswa per fakultas (`campus-network-device-playbook.md:1614`) | Gagal | S, K, B | “mhs itu mahasiswa? f1 fakultas apa?” | 8 pool (A/B) + 8 WLC interface + 8 VLAN | Q-D6 |
| `pustaka` | DHCP pool | A playbook `:1609`; B `:1605` | 1 nama / 2 file | Pool Wi-Fi perpustakaan, mengikuti interface `pustaka` | Sebagian | T, I, B | “pustaka itu library?” | 2 pool + 2 interface + 2 VLAN + SSID | Q-D7 |
| `asrama-int`, `asrama-putra`, `asrama-putri` | DHCP pool | A playbook `:1610`; B `:1606-1607`; `ipv4-plan.md:199-200` | 3 nama / 3 file | Pool asrama; `asrama-int` dipakai untuk A dan (di `ipv4-plan.md`) B; `asrama-putra` hanya di B | Gagal | S, T, I, X | “`asrama-int` itu internasional atau interface?” | 3 pool + 3 interface + 3 VLAN + 3 AP group | Q-D8 |
| `serverPool` | DHCP pool | A playbook `:1592`; B `:1589`; `ipv4-plan.md:244` | 3 / 3 file | Pool bawaan Server-PT yang harus dihapus/dibiarkan tidak dipakai (`ipv4-plan.md:244`) | Gagal | G, X | “serverPool ini pool proyek atau default PT?” | 2 Server-PT + 3 dokumen | Q-D9 |

### 3.10 SSID

| Nama persis | Kategori | Dipakai di mana | Jml | Arti menurut sumber | Uji | Kode | Pertanyaan orang awam | Dampak jika diganti | Data yang kurang |
|---|---|---|---|---|---:|---|---|---|---|
| `Kampus-Mahasiswa`, `Kampus-Staf`, `Kampus-Tamu`, `Kampus-Asrama` | SSID | `project-requirements.md:406`; `00-Foundation/04-wireless.md:58-64`; playbook A `:1825-1827`; B `:1814-1816` | 56/54/50/29; 8 file | Empat SSID utama: mahasiswa, staf, tamu, asrama (`project-requirements.md:406`) | Sebagian | S, G, P | “Kampus yang mana? SSID ini sama di dua kota?” | 4 SSID + 4 WLAN + 10 AP group + semua dokumen | Q-W1 |
| `Kampus-Mahasiswa-F1`, `-F2`, `-F3`, `-F4` | SSID | `04-Implementation/campus-network-device-playbook.md:1896` (nama cadangan); `Kampus-Mahasiswa-Pustaka` juga di baris yang sama | 2 / 2 file | SSID cadangan per gedung jika AP group tidak didukung (`campus-network-device-playbook.md:1896`) | Gagal | S, K, T, I | “F1 itu fakultas apa? Ini SSID cadangan atau utama?” | 5 nama cadangan + semua dokumen WLC | Q-W2 |
| `Kampus-Mahasiswa-Pustaka` | SSID | `campus-network-device-playbook.md:1896` | 1 / 1 file | SSID cadangan perpustakaan | Gagal | S, T, B | “Pustaka itu library?” | 1 nama cadangan + WLC | Q-W3 |
| `Kampus-Asrama-Putra`, `Kampus-Asrama-Putri` | SSID | `campus-network-device-playbook-KampusB.md:1890` (nama cadangan) | 1/1; 1 file | SSID cadangan asrama putra/putri | Sebagian | S, T | “Ini SSID cadangan atau SSID utama?” | 2 nama cadangan + WLC B | Q-W4 |
| `3TIMA-Corporate`, `3TIMA-Guest` | SSID | `02-Architecture/diagrams/rendered/logical-topology.svg:132`; `diagrams/scene/logical.json` (annotation); `_arsip/EVIDENCE-CHECKLIST.md:98` (disebut legacy) | 2 / 2 file | SSID lama: corporate/staff dan guest; digantikan `Kampus-Staf`/`Kampus-Tamu` | Gagal | S, K, I, B, X | “3TIMA-Corporate itu SSID yang mana? Masih dipakai?” | 1 SVG + 1 PDF + 1 scene JSON + arsip | Q-W5 |

### 3.11 WLC interface

| Nama persis | Kategori | Dipakai di mana | Jml | Arti menurut sumber | Uji | Kode | Pertanyaan orang awam | Dampak jika diganti | Data yang kurang |
|---|---|---|---|---|---:|---|---|---|---|
| `mhs-f1`, `mhs-f2`, `mhs-f3`, `mhs-f4` | WLC interface | `03-Addressing/vlan-ip-plan.md:422-425,435-438`; `ipv4-plan.md:192-195`; playbook A `:1796-1799`; B `:1784-1787` | 25/11/11/15; 4 file | Dynamic interface WLC untuk VLAN 11/21/31/41 (`vlan-ip-plan.md:422-425`) | Gagal | S, K, B | “mhs itu mahasiswa? f1 fakultas apa?” | 8 interface (A/B) + 8 pool + 8 VLAN | Q-I1 |
| `pustaka` | WLC interface | `vlan-ip-plan.md:426,439`; `ipv4-plan.md:196`; playbook A `:1800`; B `:1788` | 17 / 6 file | Dynamic interface WLC untuk VLAN 61 (`vlan-ip-plan.md:426`) | Sebagian | T, I, B | “pustaka itu library?” | 2 interface + 2 pool + 2 VLAN + SSID | Q-I2 |
| `corp-int`, `guest-int` | WLC interface | `vlan-ip-plan.md:427-428,440-441`; `ipv4-plan.md:197-198`; playbook `:1801-1802`; B `:1789-1790` | 50/49; 6 file | Dynamic interface VLAN 90 dan VLAN 80 (`vlan-ip-plan.md:427-428`) | Gagal | S, G, B | “`-int` itu interface, internet, atau internal?” | 4 interface + 4 pool + 4 VLAN + 2 SSID | Q-I3 |
| `asrama-int` | WLC interface | `vlan-ip-plan.md:429`; `ipv4-plan.md:199`; playbook A `:1803` | 9 / 3 file | Dynamic interface VLAN 150 A; di `ipv4-plan.md` juga dipakai untuk B | Gagal | S, T, I, X | “`int` di sini internasional atau interface?” | 1–2 interface + pool + VLAN 150 | Q-I4 |
| `asrama-putra` | WLC interface | `vlan-ip-plan.md:442`; playbook B `:1791` | 9 / 2 file | Dynamic interface VLAN 150 B (`vlan-ip-plan.md:442`) | Sebagian | T, I | “Putra itu male dorm?” | 1 interface + pool + VLAN 150 B + AP group | Q-I5 |
| `asrama-putri` | WLC interface | `vlan-ip-plan.md:443`; playbook B `:1792` | 9 / 3 file | Dynamic interface VLAN 151 B (`vlan-ip-plan.md:443`) | Sebagian | T | “Putri itu female dorm?” | 1 interface + pool + VLAN 151 + AP group | Q-I6 |
| `management`, `virtual` | WLC interface | Playbook A `:1776,1783`; B `:1764,1771` | 2 / 2 file | Interface bawaan WLC: management dan virtual (`campus-network-device-playbook.md:1776`) | Lulus | — | “Ini interface default WLC?” | 2 WLC + semua dokumen | Q-I7 |

### 3.12 AP Group

| Nama persis | Kategori | Dipakai di mana | Jml | Arti menurut sumber | Uji | Kode | Pertanyaan orang awam | Dampak jika diganti | Data yang kurang |
|---|---|---|---|---|---:|---|---|---|---|
| `AG-F1`, `AG-F2`, `AG-F3`, `AG-F4` | AP Group | `04-Implementation/campus-network-device-playbook.md:1860-1863`; B `:1849-1852` | 10/4/4/6; 2 file | AP Group per gedung fakultas; `AG` tidak ditulis kepanjangannya (`campus-network-device-playbook.md:1854`) | Gagal | S, K, T | “AG itu apa? F1 fakultas apa?” | 8 grup (A/B) + 8 AP + semua WLAN | Q-G1 |
| `AG-SHARED` | AP Group | A `:1865`; B `:1853` | 6 / 2 file | AP Group gedung layanan bersama | Gagal | S, G | “Shared itu area apa?” | 2 grup + 2 AP | Q-G2 |
| `AG-LIB` | AP Group | A `:1864`; B `:1857,1859` | 7 / 2 file | AP Group perpustakaan; di B tidak ada AP, hanya dokumentasi (`campus-network-device-playbook-KampusB.md:1859`) | Gagal | S, T, X | “Grup ini ada AP-nya atau tidak?” | 2 grup + 1 AP (A) + dokumen B | Q-G3 |
| `AG-ASRAMA` | AP Group | A `:1866` | 3 / 1 file | AP Group asrama internasional A | Sebagian | S, G | “Asrama yang mana?” | 1 grup + 1 AP | Q-G4 |
| `AG-LAUT` | AP Group | B `:1854` | 3 / 1 file | AP Group Stasiun Laut B | Sebagian | S, T | “LAUT itu Stasiun Laut?” | 1 grup + 1 AP | Q-G5 |
| `AG-ASRAMA-PUTRA`, `AG-ASRAMA-PUTRI` | AP Group | B `:1855-1856` | 3/3; 1 file | AP Group asrama putra/putri B | Sebagian | S, T | “Putra/putri ini asrama atau nama grup?” | 2 grup + 2 AP | Q-G6 |
| `default-group` | AP Group | `campus-network-device-playbook.md:1854,1898`; B `:1843,1859` | 18 / 2 file | Grup bawaan WLC; target kosong (`campus-network-device-playbook.md:1898`) | Lulus | — | “Ini grup default WLC?” | 2 WLC + semua dokumen | Q-G7 |

### 3.13 Username

| Nama persis | Kategori | Dipakai di mana | Jml | Arti menurut sumber | Uji | Kode | Pertanyaan orang awam | Dampak jika diganti | Data yang kurang |
|---|---|---|---|---|---:|---|---|---|---|
| `admin` | Username | Semua CLI A/B (`campus-cli-per-device.md:91`; B:91); semua playbook (`:197`); WLC login | 100+ / 20+ file | Akun lokal privilege 15 di IOS; akun GUI WLC (`campus-network-device-playbook.md:1669`) | Sebagian | G | “Admin perangkat mana? Semua perangkat memakai akun yang sama?” | 22 IOS device + 2 WLC + semua dokumen | Q-U1 |

### 3.14 DNS

| Nama persis | Kategori | Dipakai di mana | Jml | Arti menurut sumber | Uji | Kode | Pertanyaan orang awam | Dampak jika diganti | Data yang kurang |
|---|---|---|---|---|---:|---|---|---|---|
| `portal.3tima.test`, `www.3tima.test`, `dns.3tima.test` | DNS | `04-Implementation/campus-network-device-playbook.md:1622-1624`; B `:1619-1621` | 18/3/3; 4 file | Record A/CNAME portal, www, DNS (`campus-network-device-playbook.md:1618-1625`) | Lulus | S, K | “3tima.test itu domain resmi?” | 2 Server-PT + 3 record + semua dokumen | Q-N1 |
| `www.internet.test` | DNS | A `:1625`; B `:1622`; `network-architecture.md:362` | 16 / 4 file | Record A ke `198.51.100.10` (INET-SRV) | Lulus | — | “internet.test itu domain simulasi?” | 2 Server-PT + 1 record + semua dokumen | Q-N2 |
| `3tima.test` | DNS | `ip domain-name 3tima.test` di 22 CLI; `network-architecture.md:362` | 87 / 47 file | Domain lab; `.test` dicadangkan RFC 2606 (`network-architecture.md:362`) | Gagal | S, K, B | “3tima itu singkatan apa?” | 22 IOS device + 2 DNS server + semua dokumen | Q-N3 |

### 3.15 File

| Nama persis | Kategori | Dipakai di mana | Jml | Arti menurut sumber | Uji | Kode | Pertanyaan orang awam | Dampak jika diganti | Data yang kurang |
|---|---|---|---|---|---:|---|---|---|---|
| `3TIMA-REWORK.pkt` | File | `README.md:58`; PT window title (aktif); `.gitignore` | 1 file | File Packet Tracer utama; `REWORK` tidak dijelaskan | Gagal | K, T, P | “REWORK itu versi berapa? Ini file terbaru?” | 1 file + README + semua rujukan | Q-X1 |
| `3TIMA-REWORK - Copy.pkt` | File | `08-Packet-Tracer/` (untracked); git status | 1 file | Salinan; hash berbeda dari `3TIMA-REWORK.pkt` dan ukuran 302.995 vs 400.593 byte | Gagal | G, I, X | “Copy dari file yang mana? Kenapa isinya beda?” | 1 file + git status + semua rujukan | Q-X2 |
| `A-physical.pkt` | File | `08-Packet-Tracer/checkpoints/`; `packet-tracer-build-map.md:239` | 1 file | Checkpoint Fase A (physical) (`packet-tracer-build-map.md:239`) | Sebagian | S, I, X | “A ini Fase A atau Kampus A?” | 1 file + build map + README | Q-X3 |
| `B-base.pkt`, `C-l2.pkt`, `D-l3.pkt`, `E-external.pkt`, `F-services.pkt`, `G-ipv6.pkt`, `H-wlan.pkt`, `I-final.pkt`, `J-intercampus.pkt`, `K-expansion-A.pkt`, `L-expansion-B.pkt` | File | `packet-tracer-build-map.md:240-250`; playbook A `:2168-2178`; B `:2131-2141` | 11 nama / 3 file | Nama backup per fase build; hanya `A-physical.pkt` yang ada di repo | Gagal | S, K, T, X | “File-file ini ada di mana? Huruf B itu fase atau kampus?” | 11 nama file + 3 dokumen + folder checkpoints | Q-X4 |
| `B-base-B.pkt`, `C-l2-B.pkt`, `D-l3-B.pkt`, `E-external-B.pkt`, `F-services-B.pkt`, `G-ipv6-B.pkt`, `H-wlan-B.pkt`, `I-final-B.pkt`, `J-intercampus-B.pkt` | File | `campus-network-device-playbook-KampusB.md:2131-2139` | 9 nama / 1 file | Nama backup fase versi Kampus B; berbeda dari build map yang memakai nama tanpa `-B` | Gagal | S, K, I, X | “Kenapa build map dan playbook B memakai nama file berbeda?” | 9 nama + 1 playbook + build map | Q-X5 |
| `3TIMA-Campus-Network-Complete.pkt`, `3TIMA-Campus-Network-Ongoing.pkt` | File | `_arsip/` | 2 file | Dua nama berlawanan; ukuran sama 29.938.457 byte dan SHA-256 identik | Gagal | G, T, X | “Kalau isinya sama, kenapa satu Complete dan satu Ongoing?” | 2 file + arsip README | Q-X6 |
| `2026-11-29-post-rename.pkt` | File | `_arsip/` | 1 file | Snapshot setelah proses rename; nama menyebut proses, bukan isi | Gagal | K, T, P | “Isi snapshot ini versi apa?” | 1 file + arsip | Q-X7 |
| `Backup-1.pkt` | File | `_arsip/backups/` | 1 file | Backup generik; tidak ada tanggal/versi | Gagal | G, T | “Backup ke-1 dari apa?” | 1 file + arsip | Q-X8 |
| `test-before-builder-test.pkt` | File | `_arsip/backups/` | 1 file | File uji sebelum tes builder; nama proses | Gagal | G, T, P | “Ini file uji apa?” | 1 file + arsip | Q-X9 |
| `test.pkt` | File | `.gitignore`; `dev-test/stage1/active-file.txt`; `dev-test/stage4/*.md` | 0 file (hilang) | File uji yang disebut sebagai file aktif, tetapi tidak ada di `08-Packet-Tracer/` | Gagal | T, X | “File aktif yang disebut di log itu mana?” | 1 nama + log uji + gitignore | Q-X10 |
| `MANUAL-STEPS-A.md`, `MANUAL-STEPS-B.md` | File | `04-Implementation/paste-package/PASTE-README.md:14` | 2 nama / 1 file | Langkah GUI manual untuk server/WLC/AP/PC; file tidak ditemukan di repo | Gagal | T, X | “File langkah manual ini ada di mana?” | 1 README + semua device GUI | Q-X11 |
| `NN-CORE-...` | File | `04-Implementation/paste-package/PASTE-README.md:51` | 1 / 1 file | Placeholder nama file full-set core | Gagal | T | “NN itu nomor berapa?” | 1 README + 4 file core | Q-X12 |

### 3.16 Kode internal

| Nama persis | Kategori | Dipakai di mana | Jml | Arti menurut sumber | Uji | Kode | Pertanyaan orang awam | Dampak jika diganti | Data yang kurang |
|---|---|---|---|---|---:|---|---|---|---|
| `FR-01` … `FR-27` | Kode internal | `01-Requirements/project-requirements.md` seluruh bagian 6; 120 kemunculan | 120 / 20+ file | Functional requirement; header tabel “ID / Module Area / Functional Requirement” (`project-requirements.md:233`) | Sebagian | S, K | “FR itu apa? Nomor 22 untuk apa?” | Semua requirements, RTM, test matrix, laporan | Q-KD1 |
| `CHG-01` … `CHG-26` | Kode internal | `project-requirements.md:16-46`; 37 kemunculan | 37 / 10+ file | Change record di Revision History (`project-requirements.md:16`) | Sebagian | S, K | “CHG itu change?” | Revision History + semua dokumen yang merujuk | Q-KD2 |
| `V5` … `V37` | Kode internal | `network-architecture.md:658`; `vlan-ip-plan.md:602-617`; playbook changelog; 460 kemunculan | 460 / 30+ file | Limitation ID; daftar V18–V35 ada di `network-architecture.md:658`; V36/V37 hanya di playbook `:2152-2153` | Gagal | S, K, T | “V itu versi atau limitasi? Kenapa nomornya melompat?” | Semua dokumen limitasi + test matrix + laporan | Q-KD3 |
| `R-A1` … `R-A7`, `R-B1` … `R-B7` | Kode internal | `00-Foundation/03-perbedaan-kampus.md:30-48`; `DESIGN-BRIEF-v2.md:273-291`; 40 kemunculan | 40 / 8 file | Perbedaan kampus A/B; `R` tidak dijelaskan | Gagal | S, K, T | “R-A1 itu requirement atau risiko?” | Foundation, brief, requirements, blueprint | Q-KD4 |
| `Z01` … `Z15` | Kode internal | `07-Documentation/project-master-blueprint.md:100-138` | 16 / 1 file | Formal security zone (`project-master-blueprint.md:96`) | Sebagian | S, K | “Z01 itu zona apa?” | Blueprint + matriks zona | Q-KD5 |
| `FLT-01` … `FLT-06` | Kode internal | `06-Troubleshooting/README.md:25-30`; 523 kemunculan | 523 / 30+ file | Fault scenario ID; `FLT` tidak dijelaskan | Gagal | S, K | “FLT itu fault?” | 6 worksheet + evidence + test matrix + laporan | Q-KD6 |
| `ARC-01` … `ARC-30` | Kode internal | `05-Verification/test-matrix.xlsx` sheet Test Matrix; `network-architecture.md:560-589` | 100 / 5 file | Test dari `network-architecture.md`; didefinisikan di sheet Summary (`test-matrix.xlsx:6`) | Lulus | K | “ARC itu architecture test?” | Test matrix + architecture + laporan | Q-KD7 |
| `IP-01` … `IP-25` dan `IP-001` … `IP-018` | Kode internal | `03-Addressing/vlan-ip-plan.md:571-595` (IP-01…IP-25); `ipv4-plan.md:381-398` (IP-001…IP-018); `test-matrix.xlsx` ID Mapping | 90 / 6 file | Dua sistem penomoran untuk prefix yang sama; `IP` = ipv4-plan (`test-matrix.xlsx` Summary) | Gagal | S, K, I, X | “IP-01 dan IP-001 itu tes yang sama atau berbeda?” | 2 addressing plan + test matrix + ID Mapping | Q-KD8 |
| `V6-001` … `V6-017` | Kode internal | `03-Addressing/ipv6-plan.md:366-382`; `test-matrix.xlsx` Summary | 56 / 4 file | Test IPv6; `V6` = ipv6-plan (`test-matrix.xlsx` Summary) | Lulus | K | “V6 itu IPv6?” | IPv6 plan + test matrix | Q-KD9 |
| `MGT-01`, `MGT-02`, `WL-01` … `WL-06`, `RED-01` … `RED-06` | Kode internal | `test-matrix.xlsx` Test Matrix; Summary `:6` | 36 / 2 file | Tes tambahan management, wireless, redundancy; hanya “added for management, AP placement and failure scenarios” (`test-matrix.xlsx` Summary) | Sebagian | S, K | “MGT/WL/RED itu apa?” | Test matrix + laporan | Q-KD10 |
| `EXP-01` … `EXP-12` | Kode internal | `test-matrix.xlsx` Test Matrix; hanya `EXP-08` yang muncul di dokumen teks (`project-requirements.md:421`) | 8 di teks / 12 di XLSX | Tes ekspansi; tidak ada definisi resmi di Summary | Gagal | S, K | “EXP itu expansion?” | Test matrix + requirements + laporan | Q-KD11 |
| `SRWE-01` … `SRWE-16` | Kode internal | `01-Requirements/traceability-matrix.xlsx`; 121 kemunculan | 121 / 10+ file | Modul SRWE 01–16 (`traceability-matrix.xlsx` sheet Traceability Matrix) | Lulus | K | “SRWE-01 itu modul apa?” | RTM + test matrix + laporan | Q-KD12 |
| `AR-01` … `AR-22` | Kode internal | Hanya di `traceability-matrix.xlsx` dan `test-matrix.xlsx` kolom Related Requirement; 82 kemunculan | 82 / 2 file | TIDAK DIKETAHUI. Tidak ada definisi di dokumen teks mana pun | Gagal | S, K, X | “AR itu architecture requirement? Nomornya untuk apa?” | 2 XLSX + semua rujukan | Q-KD13 |
| `EV-001` … `EV-051` | Kode internal | `traceability-matrix.xlsx` sheet Test Evidence; `06-Troubleshooting/evidence/INDEX.md` memakai `EV-FLT-...` | 32 di teks / 51 di XLSX | Evidence ID; dua pola (`EV-001` dan `EV-FLT-01-...`) | Gagal | S, K, I | “EV-001 dan EV-FLT-01-01 itu sama?” | Evidence index + RTM + laporan | Q-KD14 |
| `TS-01` … `TS-06`, `DV-...`, `PF-...` | Kode internal | Hanya `_arsip/EVIDENCE-CHECKLIST.md`, `_arsip/FAULT-INJECTION-AND-RECOVERY-PLAN.md` | 0 di dokumen aktif; ratusan di arsip | TS = troubleshooting scenario; DV = device verification; PF = preflight? Tidak ada definisi resmi di arsip | Gagal | S, K, T | “TS/DV/PF itu apa?” | Arsip saja | Q-KD15 |
| `Blok S`, `Blok A`, `Blok A-R`, `Blok V`, `Blok P`, `Blok P-6`, `Blok 0`, `Blok 2`, `Blok 3` | Kode internal | Playbook A `:155-405`; B `:152-403`; CLI A `:68,596`; B `:66,572` | 132 / 6 file | Blok konfigurasi; huruf/angka tidak dijelaskan konsisten. `Blok 3` dirujuk tetapi tidak punya judul (`campus-network-device-playbook.md:692`) | Gagal | S, K, T, I | “Blok 0, 2, 3 itu urutannya bagaimana? Kenapa tidak ada Blok 1?” | 4 dokumen + semua urutan paste | Q-KD16 |
| `Fase A` … `Fase L` | Kode internal | `packet-tracer-build-map.md:239-250`; playbook A `:2168-2178`; B `:2131-2141` | 46 / 3 file | Fase build; tabel memetakan huruf ke nama fase | Sebagian | S, K | “Fase K itu perluasan A atau B?” | 3 dokumen + 12 nama file backup | Q-KD17 |
| `G2` / `Blok G2` | Kode internal | Playbook A `:752`; B `:750`; 26 kemunculan | 26 / 2 file | Blok ACL IPv6 untuk VLAN 30–60; `G2` tidak dijelaskan (`campus-network-device-playbook.md:752`) | Gagal | S, K, T | “G2 itu generasi kedua, grup, atau apa?” | 2 playbook + semua urutan paste | Q-KD18 |

### 3.17 Istilah dokumen

| Nama persis | Kategori | Dipakai di mana | Jml | Arti menurut sumber | Uji | Kode | Pertanyaan orang awam | Dampak jika diganti | Data yang kurang |
|---|---|---|---|---|---:|---|---|---|---|
| `3TIMA` | Istilah dokumen | 69 file; judul, domain, banner, nama file | 134 / 69 file | TIDAK DIKETAHUI. Tidak ada satu pun baris yang menulis kepanjangan `3TIMA` | Gagal | S, K, P | “3TIMA itu singkatan apa? Tiga apa?” | 69 file + domain + banner + nama file + SSID lama | Q-T1 |
| `SRWE` | Istilah dokumen | `project-requirements.md:7`; 135 kemunculan | 135 / 10+ file | Switching, Routing, and Wireless Essentials v7.0 (`project-requirements.md:7`) | Lulus | S | “SRWE itu nama mata kuliah?” | 10+ file + laporan | Q-T2 |
| `Class A` | Istilah dokumen | `project-requirements.md:5`; `ipv4-plan.md:5`; `ipv6-plan.md:5`; `network-architecture.md:5` | 4 / 4 file | Kelas mata kuliah SRWE; bukan Kampus A | Gagal | I, X | “Class A itu kelas atau Kampus A?” | 4 header dokumen + laporan | Q-T3 |
| `Campus` / `Kampus` | Istilah dokumen | `project-requirements.md` (English) vs `00-Foundation` dan CLI (Indonesia); banner `3TIMA Kampus A` | 500+ / 50+ file | Dua ejaan untuk konsep yang sama | Gagal | B, I | “Campus dan Kampus itu sama?” | Semua dokumen + banner + SSID | Q-T4 |
| `Faculty` / `Fakultas` | Istilah dokumen | `project-requirements.md` (English) vs `DESIGN-BRIEF-v2.md` (Indonesia) | 100+ / 20+ file | Dua ejaan untuk konsep yang sama | Sebagian | B, I | “Faculty dan Fakultas itu sama?” | Semua dokumen | Q-T5 |
| `Dormitory` / `Asrama` | Istilah dokumen | Requirements (English) vs foundation/CLI (Indonesia) | 100+ / 20+ file | Dua istilah untuk entitas yang sama | Sebagian | B, I | “Dormitory itu asrama?” | Semua dokumen + VLAN + AP group | Q-T6 |
| `Library` / `Perpustakaan` / `Pustaka` | Istilah dokumen | Requirements (English), foundation (Indonesia), VLAN `WIFI_PUSTAKA`, interface/pool `pustaka` | 200+ / 30+ file | Tiga istilah untuk entitas yang sama | Gagal | B, I, T | “Library, Perpustakaan, Pustaka itu satu gedung?” | Semua dokumen + VLAN + WLC + pool | Q-T7 |
| `Sea station` / `Stasiun Laut` | Istilah dokumen | Requirements (English) vs foundation/CLI (Indonesia) | 50+ / 15+ file | Dua istilah untuk entitas yang sama | Sebagian | B, I | “Sea station itu Stasiun Laut?” | Semua dokumen + VLAN + switch + AP | Q-T8 |
| `Shared` | Istilah dokumen | Requirements `:189-190`; 37 file | 190+ / 37 file | Layanan bersama: administrasi, server farm, DMZ, WLAN, manajemen (`project-requirements.md:189-190`); kata `SHARED` sendiri tidak didefinisikan | Gagal | G, P | “Shared itu apa yang dibagi, dan dengan siapa?” | 2 switch + 2 AP + 2 AP group + semua dokumen | Q-T9 |

---

## 4. Delapan Temuan yang Sudah Diketahui — Pemeriksaan Mendalam

### 4.1 “Kampus A” dan “Kampus B” padahal dunia nyata Batam dan Tanjungpinang

| Pertanyaan | Temuan | Bukti |
|---|---|---|
| Apakah nama kota disebut di sumber? | Ya. Batam dan Tanjungpinang disebut eksplisit sebagai lokasi kampus. | `project-requirements.md:71-72`; `README.md:6-7`; `00-Foundation/03-perbedaan-kampus.md:10`; `DESIGN-BRIEF-v2.md:5` |
| Apakah nama kota dipakai di nama perangkat/SSID? | Tidak. Tidak ada satu pun hostname, AP, PC, VLAN, SSID, atau DNS record yang memakai `Batam` atau `Tanjungpinang`. | Daftar 71 perangkat PT; daftar SSID `project-requirements.md:406`; CLI banner `campus-cli-per-device.md:94`, B `:92` |
| Berapa kali `Kampus A` muncul? | 135 kali di 34 file. | Hitungan teks aktif |
| Berapa kali `Kampus B` muncul? | 150 kali di 36 file. | Hitungan teks aktif |
| Apakah ada varian `Kampus-A` / `Kampus-B`? | Tidak sebagai nama mandiri. Yang ada `KampusB` (33 kali di 9 file) pada nama file dan rujukan silang. | `OPENCODE-BUILD-PKT.md:55`; `campus-network-device-playbook-KampusB.md:11` |
| Apakah ada `WLC-A`? | Ya, sebagai nama sistem di playbook (`campus-network-device-playbook.md:1713`) dan catatan `_opencode/OPEN-QUESTIONS.md:13`; perangkat PT tetap bernama `WLC`. Nama lama `WLC-3TIMA` muncul di `_opencode`; `3TIMA-WLC` hanya di arsip. | `campus-network-device-playbook.md:1713`; `_opencode/OPEN-QUESTIONS.md:13`; `_arsip/EVIDENCE-CHECKLIST.md:98` |
| Apakah “B” berarti cabang? | Sumber menegaskan Kampus B mandiri, bukan cabang. Tetapi nama `B` tetap memberi kesan cabang. | `project-requirements.md:158` |
| Di mana semua tempat kemunculan utama? | Requirements (71-72, 158, 185-210, 269), README (6-7), foundation 03 (10, 26-67), brief (5, 201-225), CLI banner (A:94, B:92), semua tabel VLAN/device, blueprint (33,43,45), final-report (73-74). | Lihat tabel 3.1 dan 5 |

**Kesimpulan factual:** nama kota sudah ada di sumber, tetapi hanya di prosa; nama yang dipakai sehari-hari (perangkat, SSID, banner, WLC) memakai huruf A/B. Pembaca yang hanya melihat nama perangkat/SSID tidak dapat mengetahui kota. Satu pengecualian: nama sistem `WLC-A` sudah ada di playbook, tetapi perangkat PT-nya tetap `WLC`.

### 4.2 F1, F2, F3, F4 dan F1-B … F4-B

| Pertanyaan | Temuan | Bukti |
|---|---|---|
| Apakah F1–F4 punya kepanjangan? | Tidak di tempat pemakaian. Kepanjangan fakultas ada hanya di `DESIGN-BRIEF-v2.md` (bukan di requirements, arsitektur, VLAN, atau CLI). | `DESIGN-BRIEF-v2.md:205-208,217-220` vs `project-requirements.md:275-278` |
| Apakah F1 menunjuk entitas yang sama di A dan B? | Tidak. F1 = FTIM di A, FKP di B; F2 = FTDS/FPP; F3 = FMPL/FAPP; F4 = FBPI/FKBM. | `DESIGN-BRIEF-v2.md:205-208` dan `:217-220` |
| Berapa banyak pola nama yang memakai F1? | Enam pola: `ACC-F1`, `AP-F1`, `PC-F1`, `AG-F1`, `WIFI_MHS_F1`, `mhs-f1`. Total substring `F1` 717 kali di 55 file. | Hitungan teks; `project-requirements.md:286`; playbook `:1860`; vlan-ip `:422` |
| Apakah F1-B … F4-B konsisten? | PT memakai `ACC-F1-B`, `AP-F1-B`, `PC-F1-B`; dokumen B hampir selalu memakai `PC-F1` tanpa `-B`. `PC-F2-B`, `PC-F3-B`, `PC-F4-B` tidak muncul di teks. | `campus-network-device-playbook-KampusB.md:69`; PT live |
| Apakah VLAN 10–40 dan 11–41 memakai F1–F4? | Ya. VLAN 10/11 = F1, 20/21 = F2, 30/31 = F3, 40/41 = F4. | `project-requirements.md:275-290` |
| Di mana semua tempat kemunculan utama? | Requirements 275-290; brief 205-220, 273-291; vlan-ip 39-54, 312-317; ipv4 61-82; ipv6 57-62; CLI A 121-159; CLI B 119-155; playbook 78-105, 1854-1888; PT device/port names. | Lihat tabel 3.2, 3.3, 3.5, 3.6, 3.7, 3.10, 3.11, 3.12 |

### 4.3 Singkatan fakultas yang ada

| Singkatan | Kepanjangan menurut sumber | Lokasi sumber | Apakah kepanjangan muncul di dokumen lain? | Petunjuk spesialisasi |
|---|---|---|---|---|
| `FTIM` | Fakultas Teknik Industri dan Manufaktur Cerdas | `DESIGN-BRIEF-v2.md:205` | Tidak. Requirements/arsitektur/VLAN/CLI hanya menulis `FTIM`. | PLC dan robotika (`00-Foundation/03-perbedaan-kampus.md:30`; brief `:273`) |
| `FTDS` | Fakultas Teknologi Digital dan Siber | `DESIGN-BRIEF-v2.md:206` | Tidak. | Serangan dan pertahanan siber (`03-perbedaan-kampus.md:31`; brief `:274`) |
| `FMPL` | Fakultas Maritim, Perkapalan dan Logistik | `DESIGN-BRIEF-v2.md:207` | Tidak. | Lab simulasi (`brief:207`); Batam industri dan perdagangan (`01-latar-belakang.md:8`) |
| `FBPI` | Fakultas Bisnis dan Perdagangan Internasional | `DESIGN-BRIEF-v2.md:208` | Tidak. | Perdagangan internasional (`brief:208`) |
| `FKP` | Fakultas Kelautan dan Perikanan | `DESIGN-BRIEF-v2.md:217` | Hanya “Fakultas Kelautan” di `00-Foundation/01-latar-belakang.md:18` | Stasiun Laut, lab lapangan (`brief:217,223`) |
| `FPP` | Fakultas Pariwisata dan Perhotelan | `DESIGN-BRIEF-v2.md:218` | Tidak. | Lab hotel (`brief:218`); pariwisata (`01-latar-belakang.md:18`) |
| `FAPP` | Fakultas Administrasi Publik dan Pemerintahan | `DESIGN-BRIEF-v2.md:219` | Tidak. | Pemerintahan (`01-latar-belakang.md:18`) |
| `FKBM` | Fakultas Keguruan dan Budaya Melayu | `DESIGN-BRIEF-v2.md:220` | Tidak. | Budaya Melayu (`brief:220`) |

**Catatan:** `DESIGN-BRIEF-v2.md:31` menyatakan “Nama VLAN diganti sesuai nama fakultas asli”, tetapi yang dipakai di VLAN adalah singkatan, bukan nama lengkap. Ini adalah temuan `X` (nama mengatakan “nama fakultas asli”, isinya kode).

### 4.4 AP-SHARED / ACC-SHARED / SHARED-B

| Pertanyaan | Temuan | Bukti |
|---|---|---|
| Apa maksud “SHARED”? | Tidak ada definisi kata. Tabel peran menyebut isinya: “Administration, server farm, DMZ, WLAN, management” untuk A dan “Administration, library, server farm, WLAN, management” untuk B. | `project-requirements.md:189-190` |
| Apakah “shared” berarti satu gedung? | Di A: “Rektorat dan Gedung IT/Data Center” + “Shared Services IDF” (`DESIGN-BRIEF-v2.md:209`; `physical-topology.md:42`). Di B: “Rektorat, IT, dan Perpustakaan” (`brief:221`). | `physical-topology.md:42,47` |
| Berapa nama turunannya? | `ACC-SHARED`, `ACC-SHARED-B`, `AP-SHARED`, `AP-SHARED-B`, `AG-SHARED`; tidak ada VLAN bernama `SHARED`. | `project-requirements.md:189-190`; playbook `:1865`; PT live |
| Apakah `SHARED-B` nama mandiri? | Tidak. Yang ada `ACC-SHARED-B` dan `AP-SHARED-B`. | `project-requirements.md:190`; PT live |
| Di mana semua tempat kemunculan utama? | Requirements 189-190, 209-210; foundation 03:58,65; physical 42,47,153-162; logical 43,102; CLI A:333,944,2646; B:318,907,2597; PT. | Lihat tabel 3.3 dan 5 |

### 4.5 LIB / LIBRARY / PUSTAKA

| Nama | Jenis objek | Lokasi | Arti |
|---|---|---|---|
| `LIBRARY` | Nama VLAN 60 | `project-requirements.md:280`; CLI A:131; B:129 | Perpustakaan |
| `ACC-LIB` | Switch | `project-requirements.md:191`; PT live | Switch perpustakaan A |
| `AP-LIB` | AP | `campus-network-device-playbook.md:1838`; PT live | AP perpustakaan A |
| `AG-LIB` | AP Group | A `:1864`; B `:1857` | Grup AP perpustakaan; B tanpa AP |
| `PC-LIB` / `PC-LIB-B` | PC | `packet-tracer-build-map.md:85`; PT live | PC perpustakaan |
| `ACL_LIBRARY_IN` | ACL | CLI A:193; B:189 | ACL VLAN 60 |
| `pustaka` | WLC interface + DHCP pool | `vlan-ip-plan.md:426`; playbook `:1800,1609` | Interface/pool Wi-Fi perpustakaan |
| `WIFI_PUSTAKA` | VLAN 61 | `project-requirements.md:290` | Wi-Fi perpustakaan |
| `Kampus-Mahasiswa` | SSID untuk VLAN 61 | `vlan-ip-plan.md:426` | SSID perpustakaan memakai nama mahasiswa, bukan nama perpustakaan |

**Kesimpulan:** satu entitas memakai tiga akar kata (`LIB`, `LIBRARY`, `pustaka`) dan dua bahasa. `LIB` bukan singkatan resmi; tidak ada definisi “LIB” di glosarium.

### 4.6 PC-FLC, PC-CYBER, PC-PLC, PC-ADMIN, PC-MGMT, DMZ-SRV, DHCP-DNS-SRV, WEB-SRV, INET-SRV, OPS-SRV

| Nama | Ditemukan? | Arti/fungsi menurut sumber | Bukti | Catatan |
|---|---|---|---|---|
| `PC-FLC` | **Tidak ditemukan** (0 kemunculan di 109 file teks dan 71 perangkat PT) | TIDAK DIKETAHUI | — | Yang ada `PC-PLC`; kemungkinan salah dengar, tetapi tidak ditebak |
| `PC-PLC` | Ya (7 kali, 3 file) | PC Lab Industri, VLAN 110, static `10.30.110.10` | `packet-tracer-build-map.md:86`; `vlan-ip-plan.md:505`; PT live `ACC-F1 F0/20` | PLC tidak dieja kepanjangannya; konteks “PLC dan robotika” (`03-perbedaan-kampus.md:30`) |
| `PC-CYBER` | Ya (7 kali, 3 file) | PC Cyber Lab, VLAN 120, DHCP | `packet-tracer-build-map.md:86`; `vlan-ip-plan.md:506`; PT live `ACC-F2 F0/20` | “Cyber” tidak dijelaskan sebagai keamanan siber |
| `PC-ADMIN` | Ya (48 kali, 17 file) | PC administrasi, VLAN 50 | `packet-tracer-build-map.md:85`; PT live; playbook `:1934` | Generik: admin kampus/rektorat/jaringan |
| `PC-MGMT` | Ya (114 kali, 21 file) | PC manajemen, VLAN 99, sumber SSH | `project-requirements.md:205`; PT live; playbook `:1946` | Lokasi kampus tidak ada di nama |
| `DMZ-SRV` | Ya (23 kali, 12 file) | Server DMZ, portal riset dan mitra, VLAN 71 | `project-requirements.md:198`; PT live | Fungsi “portal” tidak ada di nama |
| `DHCP-DNS-SRV` | Ya (44 kali, 18 file) | DHCPv4 + DNS server, VLAN 70 | `project-requirements.md:197`; PT live | Dua layanan dalam satu nama |
| `WEB-SRV` | Ya (102 kali, 22 file) | HTTPS campus portal, VLAN 70 | `project-requirements.md:252`; `01-latar-belakang.md:38` | “Web” generik; portal/ujian tidak ada di nama |
| `INET-SRV` | Ya (103 kali, 24 file) | External web server simulasi Internet | `project-requirements.md:200`; PT live | “INET” tidak dijelaskan sebagai Internet |
| `OPS-SRV` | Ya (19 kali, 9 file) | Reserved AAA/RADIUS, Syslog, NTP; belum dibangun | `vlan-ip-plan.md:184`; `physical-topology.md:255` | OPS tidak dijelaskan; perangkat tidak ada di PT |

### 4.7 LAPTOP / Laptop mahasiswa

| Nama | Ditemukan? | Arti menurut sumber | Bukti | Catatan |
|---|---|---|---|---|
| `LAPTOP-MHS` | **Tidak ditemukan** (0) | TIDAK DIKETAHUI | — | Tidak ada di dokumen maupun PT |
| `LAP-MHS` | Hanya di PT (0 di dokumen) | Laptop mahasiswa (dari pola `LAP` + `MHS`); tidak ada definisi resmi | PT live; `campus-network-device-playbook.md:1979` justru menulis “tidak ada laptop khusus di baseline” | Nama dan dokumentasi bertentangan |
| `LAP-MHS-B` | Hanya di PT (0 di dokumen) | Laptop mahasiswa Kampus B | PT live | Sama |
| `LAP-CORP` / `LAP-CORP-B` | Ya | Laptop uji SSID `Kampus-Staf` | `packet-tracer-build-map.md:87`; playbook `:2012`; PT live | `CORP` tidak dijelaskan |
| `LAP-GUEST` / `LAP-GUEST-B` | Ya | Laptop uji SSID `Kampus-Tamu` | `packet-tracer-build-map.md:87`; playbook `:2013`; PT live | `GUEST` bahasa Inggris |
| `LAP-ASRAMA` / `LAP-ASRAMA-B` | Ya | Laptop uji SSID `Kampus-Asrama` | `packet-tracer-build-map.md:87`; playbook `:2014`; PT live | Tidak jelas putra/putri/internasional |

### 4.8 Nama di Packet Tracer yang tidak sama dengan dokumentasi

| Entitas | Dokumentasi | CLI | Packet Tracer | Bukti |
|---|---|---|---|---|
| PC fakultas B | `PC-F1` (`campus-network-device-playbook-KampusB.md:69,1941`) | `PC-F1` (tidak ada di perintah) | `PC-F1-B` | PT live; playbook B `:69` |
| PC admin B | `PC-ADMIN` (`playbook B:69,1945`) | deskripsi `PC-ADMIN` (`CLI B:1350,1365`) | `PC-ADMIN-B` | PT live |
| PC library B | `PC-LIB` (`playbook B:69,1946`) | deskripsi `PC-LIB` (`CLI B:1365`) | `PC-LIB-B` | PT live |
| PC management B | `PC-MGMT` (`playbook B:69,1947`) | deskripsi `PC-MGMT` (`CLI B:1408`) | `PC-MGMT-B` | PT live |
| Sensor B | `PC-SENSOR` (`playbook B:69`) | tidak ada | `PC-SENSOR-B` | PT live |
| Laptop mahasiswa | Tidak ada di dokumen; playbook `:1979` bilang tidak ada | tidak ada | `LAP-MHS`, `LAP-MHS-B` | PT live |
| AP diagram | `AP-F1` (`playbook:1882`) | `AP-F1` | `AP-F1`; diagram `AP-1` | `logical-topology.svg:120-123` |
| SSID | `Kampus-Staf`/`Kampus-Tamu` (`project-requirements.md:406`) | tidak ada | tidak terbaca di WLC; diagram `3TIMA-Corporate`/`3TIMA-Guest` | `logical-topology.svg:132` |
| WLC B | `WLC-B` (`project-requirements.md:202`) | `WLC-B` (`CLI B:2606`) | `WLC-B`; satu tempat `WLC 3504-B` | `logical-topology.md:125` |
| WLC A nama sistem | `WLC-A` (`campus-network-device-playbook.md:1713`) | `hostname WLC` (`CLI A:84`) | `WLC` | PT live; playbook A `:1713` |
| PC tanpa nama | Tidak ada | tidak ada | `PC0` | PT live `WLC G2` |

---

## 5. Peta Saudara Kandung Nama

Tabel ini menunjukkan nama-nama yang berasal dari satu entitas dunia nyata dan harus diputuskan bersama. Tidak ada nama baru yang diusulkan.

| Entitas dunia nyata | Semua nama yang mewakili | Tempat kemunculan |
|---|---|---|
| Kampus A / Batam | `Kampus A`, `A`, `Batam`, `10.30.x.x`, `CORE-SW1/2`, `WLC`, `EDGE-R1`, `ISP-R1`, `ACC-F*`, `PC-F*`, `AP-F*`, `AG-F*` | `project-requirements.md:71`; `README.md:6`; foundation 03:10; CLI A:94; PT live |
| Kampus B / Tanjungpinang | `Kampus B`, `B`, `Tanjungpinang`, `10.31.x.x`, `*-B`, `KampusB` (nama file) | `project-requirements.md:72`; `README.md:7`; foundation 03:10; CLI B:92; PT live |
| Fakultas 1 A / FTIM | `FTIM`, `F1`, `Faculty 1`, `FACULTY_A`, `ACC-F1`, `AP-F1`, `PC-F1`, `AG-F1`, `VLAN 10`, `WIFI_MHS_F1`/VLAN 11, `mhs-f1`, pool `FTIM`, pool `mhs-f1`, `ACL_FACULTY_IN` | Brief 205; requirements 275-276; CLI A:121,143; playbook 1860,1882; PT live |
| Fakultas 2 A / FTDS | `FTDS`, `F2`, `Faculty 2`, `FACULTY_B`, `ACC-F2`, `AP-F2`, `PC-F2`, `AG-F2`, `VLAN 20`, `WIFI_MHS_F2`/VLAN 21, `mhs-f2`, pool `FTDS`, pool `mhs-f2` | Brief 206; requirements 276-277; CLI A:123,145; playbook 1861,1883 |
| Fakultas 3 A / FMPL | `FMPL`, `F3`, `Faculty 3`, `FACULTY_C`, `ACC-F3`, `AP-F3`, `PC-F3`, `AG-F3`, `VLAN 30`, `WIFI_MHS_F3`/VLAN 31, `mhs-f3`, pool `FMPL`, pool `mhs-f3` | Brief 207; requirements 277-278; CLI A:125,147; playbook 1862,1884 |
| Fakultas 4 A / FBPI | `FBPI`, `F4`, `Faculty 4`, `FACULTY_D`, `ACC-F4`, `AP-F4`, `PC-F4`, `AG-F4`, `VLAN 40`, `WIFI_MHS_F4`/VLAN 41, `mhs-f4`, pool `FBPI`, pool `mhs-f4` | Brief 208; requirements 278-279; CLI A:127,149; playbook 1863,1885 |
| Fakultas 1 B / FKP | `FKP`, `F1-B`, `Faculty 1`, `ACC-F1-B`, `AP-F1-B`, `PC-F1-B` (PT) / `PC-F1` (dokumen), `AG-F1`, `VLAN 10`, `WIFI_MHS_F1`/VLAN 11, `mhs-f1`, pool `FKP`, pool `mhs-f1` | Brief 217; requirements 275; CLI B:119,141; playbook B 1849,1875 |
| Fakultas 2 B / FPP | `FPP`, `F2-B`, `ACC-F2-B`, `AP-F2-B`, `PC-F2-B` (PT) / `PC-F2` (dokumen), `AG-F2`, `VLAN 20`, `WIFI_MHS_F2`/VLAN 21, `mhs-f2`, pool `FPP`, pool `mhs-f2` | Brief 218; requirements 276; CLI B:121,143; playbook B 1850,1876 |
| Fakultas 3 B / FAPP | `FAPP`, `F3-B`, `ACC-F3-B`, `AP-F3-B`, `PC-F3-B` (PT) / `PC-F3` (dokumen), `AG-F3`, `VLAN 30`, `WIFI_MHS_F3`/VLAN 31, `mhs-f3`, pool `FAPP`, pool `mhs-f3` | Brief 219; requirements 277; CLI B:123,145; playbook B 1851,1877 |
| Fakultas 4 B / FKBM | `FKBM`, `F4-B`, `ACC-F4-B`, `AP-F4-B`, `PC-F4-B` (PT) / `PC-F4` (dokumen), `AG-F4`, `VLAN 40`, `WIFI_MHS_F4`/VLAN 41, `mhs-f4`, pool `FKBM`, pool `mhs-f4` | Brief 220; requirements 278; CLI B:125,147; playbook B 1852,1878 |
| Perpustakaan A | `LIBRARY`, `LIB`, `ACC-LIB`, `AP-LIB`, `AG-LIB`, `PC-LIB`, `VLAN 60`, `WIFI_PUSTAKA`/VLAN 61, `pustaka`, pool `LIBRARY`, pool `pustaka`, `ACL_LIBRARY_IN`, SSID `Kampus-Mahasiswa` | Requirements 191,280,290; CLI A:131,151,193; playbook 1864,1886; PT live |
| Perpustakaan B | `LIBRARY`, `PC-LIB-B`, `ACC-SHARED-B`, `AG-LIB` (tanpa AP), `VLAN 60`, `WIFI_PUSTAKA`/VLAN 61, `pustaka`, pool `LIBRARY`, pool `pustaka`, `ACL_LIBRARY_IN` | Requirements 190,280,290; CLI B:129,149,189; playbook B 1857,1859; PT live |
| Layanan bersama A | `SHARED`, `ACC-SHARED`, `AP-SHARED`, `AG-SHARED`, “Shared Services IDF”, “Rektorat dan Gedung IT/Data Center” | Requirements 189; foundation 03:58; physical 42; playbook 1865,1887; PT live |
| Layanan bersama B | `SHARED`, `ACC-SHARED-B`, `AP-SHARED-B`, `AG-SHARED`, “Shared Services IDF”, “Rektorat, IT, dan Perpustakaan” | Requirements 190; foundation 03:65; physical 47; playbook B 1853,1879; PT live |
| Administrasi | `ADMIN` (VLAN 50), `PC-ADMIN`, `ACL_ADMIN_IN`, “Administration”, “Rektorat” | Requirements 279; CLI A:129,183; playbook 1934; PT live |
| Server farm | `SERVER_FARM` (VLAN 70), `DHCP-DNS-SRV`, `WEB-SRV`, `OPS-SRV`, “Campus Services”, “server farm” | Requirements 197-200,281; vlan-ip 181-196; CLI A:133; PT live |
| DMZ | `DMZ` (VLAN 71), `DMZ-SRV`, `ACL_DMZ_IN`, “research and partner portal” | Requirements 198,296; CLI A:153,247; PT live |
| Guest | `GUEST` (VLAN 80), `Kampus-Tamu`, `guest-int`, pool `guest-int`, `ACL_GUEST_IN`, `LAP-GUEST` | Requirements 282,406; vlan-ip 428,441; playbook 1825,2013; PT live |
| Staff | `WLAN_CORP` (VLAN 90), `Kampus-Staf`, `corp-int`, pool `corp-int`, `ACL_CORP_IN`, `LAP-CORP` | Requirements 283,406; vlan-ip 427,440; playbook 1826,2012; PT live |
| Asrama A | `ASRAMA_INTL` (VLAN 150), `asrama-int`, `Kampus-Asrama`, `AG-ASRAMA`, `AP-ASRAMA`, `ACC-ASRAMA`, `ACL_ASRAMA_IN`, `LAP-ASRAMA`, “international dormitory” | Requirements 299; vlan-ip 429; playbook 1866,1888,2014; PT live |
| Asrama B putra | `ASRAMA_PUTRA` (VLAN 150), `asrama-putra` (vlan-ip) / `asrama-int` (ipv4-plan), `Kampus-Asrama`, `AG-ASRAMA-PUTRA`, `AP-ASRAMA-B1`, `ACC-ASRAMA-B`, `ACL_ASRAMA_IN`, `LAP-ASRAMA-B` | Requirements 306; vlan-ip 442; ipv4 199; playbook B 1855,1881; PT live |
| Asrama B putri | `ASRAMA_PUTRI` (VLAN 151), `asrama-putri`, `Kampus-Asrama`, `AG-ASRAMA-PUTRI`, `AP-ASRAMA-B2`, `ACC-ASRAMA-B`, `ACL_ASRAMA_IN`, `LAP-ASRAMA-B` | Requirements 307; vlan-ip 443; playbook B 1856,1882; PT live |
| Stasiun Laut | `STASIUN_LAUT` (VLAN 115), `ACC-LAUT-B`, `AP-LAUT-B`, `AG-LAUT`, `ACL_LAUT_IN`, `PC-SENSOR-B`, “sea station”, “Stasiun Laut FKP” | Requirements 305; physical 49,228; playbook B 1854,1880; PT live |
| WLC A | `WLC`, `WLC-A`, `Cisco WLC 3504`, “WLC 10.30.99.20”, arsip `3TIMA-WLC` / `A-WLC` | Requirements 201; playbook `:1713`; PT live; `_arsip/EVIDENCE-CHECKLIST.md:98,239` |
| WLC B | `WLC-B`, `WLC 3504-B`, “WLC-B 10.31.99.20” | Requirements 202; `logical-topology.md:125`; PT live |
| Domain lab | `3tima.test`, `portal.3tima.test`, `www.3tima.test`, `dns.3tima.test`, `www.internet.test`, arsip `portal.3TIMA.test` | Playbook A 1622-1625; B 1619-1622; CLI domain; arsip `EVIDENCE-CHECKLIST.md:98` |

---

## 6. Inkonsistensi Antar Tempat

### 6.1 Dokumen vs CLI vs Packet Tracer

| Entitas | Dokumentasi | CLI | Packet Tracer |
|---|---|---|---|
| Kampus A | “Kampus A — Batam” (`project-requirements.md:71`); “Kampus A” di semua tabel | banner `3TIMA Kampus A` (`CLI A:94`); tidak ada nama kota | 37 perangkat tanpa penanda kampus; `WLC` tanpa `-A` |
| Kampus B | “Kampus B — Tanjungpinang” (`:72`) | banner `3TIMA Kampus B` (`CLI B:92`) | 34 perangkat ber-sufiks `-B` |
| Fakultas 1 A | `FTIM` (brief 205); VLAN `FTIM`; `ACC-F1`; `PC-F1` | VLAN `FTIM` (`CLI A:121`); deskripsi `FTIM` | `ACC-F1`, `AP-F1`, `PC-F1`, `AG-F1`, `mhs-f1` |
| Fakultas 1 B | `FKP` (brief 217); VLAN `FKP`; `ACC-F1-B`; `PC-F1` (playbook B:69) | VLAN `FKP` (`CLI B:119`) | `ACC-F1-B`, `AP-F1-B`, `PC-F1-B`, `AG-F1`, `mhs-f1` |
| Perpustakaan A | `Library`, `ACC-LIB`, VLAN `LIBRARY`, VLAN 61 `WIFI_PUSTAKA` | `ACC-LIB`; `name LIBRARY` (`CLI A:131`); `ACL_LIBRARY_IN` | `ACC-LIB`, `AP-LIB`, `PC-LIB`, `AG-LIB`; WLC `pustaka` |
| Perpustakaan B | `Library` di gedung rektorat (`03-perbedaan-kampus.md:69`) | `ACC-SHARED-B`; `name LIBRARY`; `PC-LIB` | `ACC-SHARED-B`, `PC-LIB-B`, `AG-LIB` tanpa AP |
| Layanan bersama A | `ACC-SHARED`, “Shared Services” | `ACC-SHARED` (`CLI A:2655`) | `ACC-SHARED`, `AP-SHARED`, `AG-SHARED` |
| Layanan bersama B | `ACC-SHARED-B` | `ACC-SHARED-B` (`CLI B:2606`) | `ACC-SHARED-B`, `AP-SHARED-B`, `AG-SHARED` |
| Admin | VLAN `ADMIN`, `PC-ADMIN`, “Administration” | `name ADMIN`; deskripsi `PC-ADMIN` | `PC-ADMIN` A, `PC-ADMIN-B` B |
| Guest | VLAN `GUEST`, SSID `Kampus-Tamu`, `guest-int` | `name GUEST`; pool `guest-int` | `LAP-GUEST` A, `LAP-GUEST-B` B |
| Staff | VLAN `WLAN_CORP`, SSID `Kampus-Staf`, `corp-int` | `name WLAN_CORP`; pool `corp-int` | `LAP-CORP` A, `LAP-CORP-B` B |
| Asrama A | VLAN `ASRAMA_INTL`, interface `asrama-int`, SSID `Kampus-Asrama` | `name ASRAMA_INTL`; SVI description `ASRAMA_INTL` | `ACC-ASRAMA`, `AP-ASRAMA`, `AG-ASRAMA`, `LAP-ASRAMA` |
| Asrama B putra | VLAN `ASRAMA_PUTRA`, interface `asrama-putra` (vlan-ip) / `asrama-int` (ipv4-plan) | `name ASRAMA_PUTRA`; SVI description `ASRAMA_PUTRA` | `ACC-ASRAMA-B`, `AP-ASRAMA-B1`, `AG-ASRAMA-PUTRA`, `LAP-ASRAMA-B` |
| Asrama B putri | VLAN `ASRAMA_PUTRI`, interface `asrama-putri` | `name ASRAMA_PUTRI` | `AP-ASRAMA-B2`, `AG-ASRAMA-PUTRI` |
| Stasiun Laut | VLAN `STASIUN_LAUT`, “sea station” | `name STASIUN_LAUT`; deskripsi `Sea sensor - VLAN 115` | `ACC-LAUT-B`, `AP-LAUT-B`, `AG-LAUT`, `PC-SENSOR-B` |
| DNS/DHCP server | `DHCP-DNS-SRV`; label diagram `DHCP/DNS` | hostname `DHCP-DNS-SRV` | `DHCP-DNS-SRV` |
| Web server A | `WEB-SRV`; label diagram `WEB` | hostname `WEB-SRV` | `WEB-SRV` |
| WLC A | `WLC` / “Cisco WLC 3504”; nama sistem `WLC-A` di playbook `:1713`; arsip `3TIMA-WLC`/`A-WLC` | hostname `WLC` (`CLI A:84`) | `WLC` |
| WLC B | `WLC-B`; satu tempat `WLC 3504-B` (`logical-topology.md:125`) | hostname `WLC-B` | `WLC-B` |
| PC tanpa nama | tidak ada | tidak ada | `PC0` di `WLC G2` |

### 6.2 Dokumen vs dokumen

| Entitas | Versi 1 | Versi 2 | Bukti |
|---|---|---|---|
| VLAN 10 A | `FTIM` | `FACULTY_A` | `project-requirements.md:275` vs `logical-topology.tex:287` |
| VLAN 20 A | `FTDS` | `FACULTY_B` | `:276` vs `:288` |
| VLAN 30 A | `FMPL` | `FACULTY_C` | `:277` vs `:289` |
| VLAN 40 A | `FBPI` | `FACULTY_D` | `:278` vs `:290` |
| `.tex`/PDF lama | Teks MD sudah `FTIM` dkk | `.tex` masih `FACULTY_A-D`; PDF belum diregenerasi | `_opencode/UPDATE-PLAN.md:72` (rencana membersihkan nama lama); `_opencode/OPEN-QUESTIONS.md:24-25` (tex/pdf masih versi lama) |
| AP diagram | `AP-F1`/`AP-F2` | `AP-1`/`AP-2` | `playbook:1882` vs `logical-topology.svg:120-123` |
| SSID staff | `Kampus-Staf` | `3TIMA-Corporate` | `project-requirements.md:406` vs `logical-topology.svg:132` |
| SSID guest | `Kampus-Tamu` | `3TIMA-Guest` | `:406` vs `:132` |
| PC fakultas | `PC-F1..F4` | `PC-F1A..F4B` | `packet-tracer-build-map.md:84` vs `devices.json:20-27` |
| Interface asrama B | `asrama-putra` | `asrama-int` | `vlan-ip-plan.md:442` vs `ipv4-plan.md:199` |
| Pool B putra | `asrama-putra` | `asrama-int` (implied by interface) | `playbook B:1606` vs `ipv4-plan.md:199` |
| WLC B | `WLC-B` | `WLC 3504-B` | `project-requirements.md:202` vs `logical-topology.md:125` |
| Nama file backup B | `B-base-B.pkt` | `B-base.pkt` | `playbook B:2131` vs `packet-tracer-build-map.md:240` |
| VLAN 95 di playbook | Ada di CLI dan PT | Tidak ada di blok VLAN database playbook | `CLI A:139` vs `playbook:435-459`; `CLI B:137` vs `playbook B:432-457` |
| `F1` mapping | FTIM (A) | FKP (B) | `DESIGN-BRIEF-v2.md:205` vs `:217` |
| VLAN 150 | `ASRAMA_INTL` (A) | `ASRAMA_PUTRA` (B) | `project-requirements.md:299` vs `:306` |
| Test IP | `IP-01..IP-25` | `IP-001..IP-018` | `vlan-ip-plan.md:571-595` vs `ipv4-plan.md:381-398` |
| Limitasi | V18–V35 di architecture | V36–V37 hanya di playbook | `network-architecture.md:658` vs `playbook:2152-2153` |

### 6.3 Packet Tracer vs dokumentasi (ringkas)

| Packet Tracer | Dokumentasi | Bukti |
|---|---|---|
| `PC-F1-B`, `PC-F2-B`, `PC-F3-B`, `PC-F4-B` | `PC-F1`, `PC-F2`, `PC-F3`, `PC-F4` (playbook B:69,1941-1944) | PT live; `playbook B:69` |
| `PC-ADMIN-B`, `PC-LIB-B`, `PC-MGMT-B` | `PC-ADMIN`, `PC-LIB`, `PC-MGMT` (playbook B:69,1945-1947) | PT live; CLI B deskripsi `:1350,1365,1408` |
| `PC-SENSOR-B` | `PC-SENSOR` (playbook B:69) | PT live |
| `LAP-MHS`, `LAP-MHS-B` | Tidak ada; playbook `:1979` bilang tidak ada laptop khusus | PT live |
| `PC0` | Tidak ada | PT live |
| `AP-F1`..`AP-ASRAMA` | `AP-1`/`AP-2` di diagram | PT live vs `logical-topology.svg:120-123` |
| `WLC` / `WLC-B` | `WLC` / `WLC-B`; `WLC 3504-B` di satu tempat | PT live; `logical-topology.md:125` |
| `ACC-F1`..`ACC-LAUT-B` | Sama, kecuali `ACC-Fx` di rack plan | PT live vs `rack-plan.json:50` |
| Device `WLC` punya port `GigabitEthernet2` ke `PC0` | Tidak ada di dokumen | PT live |

---

## 7. Pola Penamaan Saat Ini

### 7.1 Aturan implisit yang terlihat

| Lapisan | Pola yang terlihat | Contoh | Sumber pola |
|---|---|---|---|
| Kampus | Huruf A/B; A tanpa sufiks, B dengan sufiks `-B`; kota hanya di prosa | `CORE-SW1`, `CORE-SW1-B`; `Kampus A — Batam` | Requirements 71-72, 185-210; README 6-7 |
| Perangkat | Peran + nomor, huruf besar, tanda hubung | `CORE-SW1`, `EDGE-R1`, `ACC-F1`, `AP-F1`, `PC-F1`, `LAP-CORP` | Build map 66-87; PT live |
| Fakultas | Kode 3–4 huruf, atau `F` + nomor | `FTIM`, `FKP`, `F1`, `F1-B` | Brief 205-220; requirements 275-278 |
| VLAN | Kata fungsi huruf besar + garis bawah; fakultas memakai akronim; Wi-Fi `WIFI_` + pengguna + gedung | `SERVER_FARM`, `AP_MGMT`, `WIFI_MHS_F1`, `WIFI_PUSTAKA` | Requirements 273-315 |
| VLAN ID | 10–40 kabel fakultas, 11–41 Wi-Fi fakultas (+10), 50–99 layanan, 110–151 khusus, 998/999 reserved | `10`/`11`, `20`/`21`, `110`, `150`, `151` | Requirements 275-315 |
| Subnet | `10.30.<VLAN>.x` untuk A, `10.31.<VLAN>.x` untuk B | `10.30.10.0/24`, `10.31.10.0/24` | vlan-ip 94-130 |
| Interface | Deskripsi `<entitas> - <peran>` atau `<endpoint>` | `FTIM - HSRP active`, `PC-ADMIN`, `AP - access VLAN 95` | CLI A/B deskripsi |
| ACL | `ACL_<entitas>_IN`; IPv6 `V6_CLIENT_IN` | `ACL_FACULTY_IN`, `ACL_LIBRARY_IN`, `V6_CLIENT_IN` | CLI A:173-266; B:169-251 |
| DHCP pool | Lima gaya: `UPPER_SNAKE`, akronim fakultas, `lower-hyphen`, `lowercase`, `camelCase` | `AP_POOL`, `FTIM`, `guest-int`, `pustaka`, `serverPool` | Playbook 1592-1610; B 1589-1607 |
| SSID | `Kampus-<pengguna>`; nama cadangan menambah kode gedung | `Kampus-Mahasiswa`, `Kampus-Staf`, `Kampus-Mahasiswa-F1` | Requirements 406; playbook 1896 |
| WLC interface | huruf kecil + tanda hubung; campuran kata Inggris/Indonesia/akronim | `mhs-f1`, `pustaka`, `corp-int`, `asrama-int` | vlan-ip 420-443 |
| AP Group | `AG-<entitas>` | `AG-F1`, `AG-SHARED`, `AG-ASRAMA-PUTRA` | Playbook 1860-1866; B 1849-1857 |
| File konfigurasi | `NN-<DEVICE>.txt`; core punya `.0-sdm.txt` | `01-CORE-SW1.txt`, `01-CORE-SW1.0-sdm.txt` | PASTE-README 81-109 |
| File backup | Huruf fase + nama fase | `A-physical.pkt`, `B-base.pkt`, `K-expansion-A.pkt` | Build map 239-250 |
| Kode | Prefix + nomor; beberapa zero-padded, beberapa tidak | `FR-01`, `V5`, `FLT-01`, `IP-01`, `IP-001` | Requirements; test matrix |
| Bahasa | Dokumen lama Inggris, fondasi/CLI Indonesia; nama teknis mencampur keduanya | `Campus` vs `Kampus`, `Library` vs `Pustaka`, `Guest` vs `Tamu` | `_opencode/OPEN-QUESTIONS.md:4` menyatakan pembagian bahasa; nama tetap campur |

### 7.2 Di mana pola itu dilanggar

| Pelanggaran | Contoh | Bukti |
|---|---|---|
| A tanpa penanda, B dengan `-B` | `CORE-SW1` vs `CORE-SW1-B`; `WLC` vs `WLC-B`; nama sistem `WLC-A` hanya di playbook | Requirements 185-202; playbook `:1713`; PT live |
| Nama fakultas punya 4 bentuk | `FTIM`, `F1`, `FACULTY_A`, `Faculty A` | Brief 205; logical.tex 287; physical.svg 85 |
| `F1` menunjuk fakultas berbeda di A dan B | FTIM vs FKP | Brief 205 vs 217 |
| `LIB` vs `LIBRARY` vs `pustaka` | `ACC-LIB`, `LIBRARY`, `pustaka` | Requirements 191,280; vlan-ip 426 |
| `int` punya dua arti potensial | `corp-int`, `guest-int` vs `asrama-int` | vlan-ip 427-429 |
| Pool `MGMT_AP` ada di VLAN 99, bukan VLAN `AP_MGMT` 95 | `MGMT_AP` vs `AP_MGMT` | vlan-ip 243-269; 04-wireless 67-72 |
| `PC-F1` di dokumen B vs `PC-F1-B` di PT | playbook B 69 vs PT live | Lihat 6.3 |
| `PC-ADMIN` di CLI B vs `PC-ADMIN-B` di PT | CLI B 1350 vs PT live | Lihat 6.3 |
| `AP-1`/`AP-2` di diagram vs `AP-F1`/`AP-F2` di dokumen | SVG 120-123 vs playbook 1882 | Lihat 6.2 |
| `3TIMA-Corporate`/`3TIMA-Guest` vs `Kampus-Staf`/`Kampus-Tamu` | SVG 132 vs requirements 406 | Lihat 6.2 |
| `FACULTY_A-D` vs `FTIM` dkk | logical.tex 287-290 vs requirements 275-278 | Lihat 6.2 |
| `Vlan10` vs `VLAN 10` vs `vlan 10` | PT port `Vlan10`; dokumen `VLAN 10`; CLI `interface Vlan10` | PT live; CLI |
| `F0/1` vs `Gi0/1` vs `GigabitEthernet0/1` vs `Fa0/1` | Deskripsi dan tabel | CLI; build map; PT |
| `Blok` (Indonesia) vs `Block` (Inggris) | `Blok S` vs “block” di PASTE-README | Playbook 155; PASTE-README 57 |
| `Fase` vs `Phase` | `Fase A-L` vs “phased” di build map | Playbook 2168; build map 235 |
| `Campus` vs `Kampus` | `Campus A` vs `Kampus A` | Requirements vs foundation/CLI |
| `Class A` vs `Campus A` | Header “Class A” vs “Campus A” | Requirements 5 vs 71 |
| `IP-01` vs `IP-001` | Dua sistem nomor | vlan-ip 571 vs ipv4 381 |
| `Blok 0/2/3` vs `Blok S/A/V/P/P-6` | Dua sistem blok | CLI 68 vs playbook 155 |
| `B-base-B.pkt` vs `B-base.pkt` | Dua nama file | Playbook B 2131 vs build map 240 |
| `Complete` vs `Ongoing` untuk file identik | Dua nama berlawanan, hash sama | `_arsip` |
| `A-physical.pkt`: A = fase atau kampus | Satu huruf dua arti | Build map 239; README 58 |
| `ACC-Fx` placeholder | Satu nama untuk 4 switch | rack-plan 50 |
| `PC-F1A`/`PC-F1B`: A/B = kampus atau PC | Satu huruf dua arti | devices.json 20-27 |
| `WLC 3504-B` vs `WLC-B` | Dua nama untuk satu WLC | logical-topology.md 125 vs requirements 202 |

---

## 8. Kode Internal dan Nomor Rujukan

| Keluarga kode | Arti menurut sumber | Anggota | Di mana dirujuk | Status kejelasan |
|---|---|---|---|---|
| `FR-xx` | Functional requirement (`project-requirements.md:233`) | FR-01 … FR-27 | Requirements, RTM, test matrix, blueprint, laporan | Sebagian: `FR` tidak dieja |
| `CHG-xx` | Change record (`project-requirements.md:16`) | CHG-01 … CHG-26 | Requirements Revision History + brief | Sebagian |
| `Vxx` | Limitation ID; daftar V18–V35 di `network-architecture.md:658` | V5 … V37 | Semua dokumen, test matrix, playbook | Gagal: `V` tidak dieja; V36/V37 hanya di playbook |
| `R-Ax`, `R-Bx` | Perbedaan kampus A/B (`03-perbedaan-kampus.md:30-48`) | R-A1…R-A7, R-B1…R-B7 | Foundation, brief, requirements, blueprint | Gagal: `R` tidak dieja |
| `Zxx` | Formal security zone (`project-master-blueprint.md:96`) | Z01 … Z15 | Blueprint | Sebagian |
| `FLT-xx` | Fault scenario (`06-Troubleshooting/README.md:25-30`) | FLT-01 … FLT-06 | 6 worksheet, evidence, test matrix | Gagal: `FLT` tidak dieja |
| `ARC-xx` | Test dari `network-architecture.md` (`test-matrix.xlsx` Summary) | ARC-01 … ARC-30 | Test matrix, architecture | Lulus |
| `IP-xx` / `IP-xxx` | Test dari `ipv4-plan.md` (`test-matrix.xlsx` Summary) | IP-01…IP-25 dan IP-001…IP-018 | Dua addressing plan, test matrix | Gagal: dua sistem nomor |
| `V6-xxx` | Test dari `ipv6-plan.md` (`test-matrix.xlsx` Summary) | V6-001 … V6-017 | IPv6 plan, test matrix | Lulus |
| `MGT-xx`, `WL-xx`, `RED-xx` | Tes tambahan management/wireless/redundancy (`test-matrix.xlsx` Summary) | MGT-01/02, WL-01…06, RED-01…06 | Test matrix | Sebagian: hanya kategori, bukan kepanjangan |
| `EXP-xx` | Tes ekspansi; tidak ada definisi di Summary | EXP-01 … EXP-12 | Test matrix; hanya EXP-08 di teks | Gagal |
| `SRWE-xx` | Modul SRWE 01–16 (`traceability-matrix.xlsx`) | SRWE-01 … SRWE-16 | RTM, test matrix | Lulus |
| `AR-xx` | TIDAK DIKETAHUI; hanya muncul sebagai “Related Requirement” di XLSX | AR-01 … AR-22 | 2 XLSX | Gagal |
| `EV-xxx` / `EV-FLT-...` | Evidence ID; dua pola | EV-001…EV-051 dan EV-FLT-01-… | RTM, evidence INDEX | Gagal: dua pola |
| `TS-xx`, `DV-...`, `PF-xx` | Troubleshooting scenario / device verification / preflight; hanya arsip | TS-01…TS-06, DV-*, PF-* | `_arsip` | Gagal: tidak ada definisi resmi |
| `Blok ...` | Blok konfigurasi; huruf/angka tidak konsisten | `Blok S`, `A`, `A-R`, `V`, `P`, `P-6`, `0`, `2`, `3` | Playbook, CLI | Gagal: `Blok 3` tanpa judul; tidak ada `Blok 1` |
| `Fase A`…`Fase L` | Fase build (`packet-tracer-build-map.md:239-250`) | A–L | Build map, playbook | Sebagian: huruf dipetakan di tabel, tidak di judul |
| `G2` | Blok ACL IPv6; tidak dieja | G2 | Playbook | Gagal |

---

## 9. Singkatan

| Singkatan | Kepanjangan menurut sumber | Lokasi sumber | Status |
|---|---|---|---|
| `3TIMA` | TIDAK DIKETAHUI | — | Gagal |
| `SRWE` | Switching, Routing, and Wireless Essentials | `project-requirements.md:7` | Lulus |
| `PT` | Packet Tracer (dari konteks; tidak ada baris definisi) | Judul playbook; `06-Troubleshooting/README.md:9` | Sebagian |
| `AP` | Access point | `05-glosarium.md:10` | Lulus |
| `WLC` | Wireless LAN Controller | `05-glosarium.md:40` | Lulus |
| `SSID` | Nama Wi-Fi yang terlihat di HP/laptop | `05-glosarium.md:35` | Lulus |
| `ACL` | Daftar izin dan tolak untuk trafik | `05-glosarium.md:8` | Lulus |
| `DHCP` | Layanan yang memberi alamat IP otomatis | `05-glosarium.md:15` | Lulus |
| `DNS` | TIDAK DIKETAHUI secara eksplisit (tidak ada di glosarium) | — | Gagal |
| `DMZ` | Area terpisah untuk server yang boleh diakses dari luar | `05-glosarium.md:16` | Lulus |
| `HSRP` | Dua router/switch berbagi satu alamat gateway | `05-glosarium.md:22` | Lulus |
| `FHRP` | Tidak dieja; konteks “first-hop gateway redundancy using HSRP or another supported FHRP” | `project-requirements.md:243` | Sebagian |
| `STP` | Spanning Tree Protocol | `05-glosarium.md:36` | Lulus |
| `Rapid PVST+` | Protokol STP Cisco | `05-glosarium.md:31` | Lulus |
| `LACP` | TIDAK DIKETAHUI secara eksplisit | — | Gagal |
| `PAgP` | TIDAK DIKETAHUI secara eksplisit | — | Gagal |
| `Po1` | Port-channel 1 (dari konteks; tidak dieja) | `network-architecture.md:258` | Sebagian |
| `SVI` | Interface virtual di switch Layer 3 | `05-glosarium.md:32` | Lulus |
| `VLAN` | Kelompok jaringan logis | `05-glosarium.md:39` | Lulus |
| `VTP` | TIDAK DIKETAHUI secara eksplisit | — | Gagal |
| `DTP` | TIDAK DIKETAHUI secara eksplisit | — | Gagal |
| `BPDU` | TIDAK DIKETAHUI secara eksplisit | — | Gagal |
| `DAI` | TIDAK DIKETAHUI secara eksplisit | — | Gagal |
| `IPSG` | TIDAK DIKETAHUI secara eksplisit | — | Gagal |
| `SPOF` | Single point of failure | `05-glosarium.md:34` | Lulus |
| `CBT` | Computer-based test | `05-glosarium.md:14` | Lulus |
| `CAPWAP` | Terowongan antara AP dan WLC (bukan kepanjangan) | `05-glosarium.md:13` | Sebagian |
| `SDM` | TIDAK DIKETAHUI secara eksplisit | — | Gagal |
| `WPA2` | TIDAK DIKETAHUI secara eksplisit | — | Gagal |
| `PSK` | TIDAK DIKETAHUI secara eksplisit | — | Gagal |
| `AES` | TIDAK DIKETAHUI secara eksplisit | — | Gagal |
| `EUI-64` | TIDAK DIKETAHUI secara eksplisit | — | Gagal |
| `RA` | TIDAK DIKETAHUI secara eksplisit | — | Gagal |
| `ND` | TIDAK DIKETAHUI secara eksplisit | — | Gagal |
| `DAD` | TIDAK DIKETAHUI secara eksplisit | — | Gagal |
| `TLS` | TIDAK DIKETAHUI secara eksplisit | — | Gagal |
| `PKI` | TIDAK DIKETAHUI secara eksplisit | — | Gagal |
| `AAA` | TIDAK DIKETAHUI secara eksplisit | — | Gagal |
| `RADIUS` | TIDAK DIKETAHUI secara eksplisit | — | Gagal |
| `NTP` | TIDAK DIKETAHUI secara eksplisit | — | Gagal |
| `Syslog` | TIDAK DIKETAHUI secara eksplisit (istilah, bukan singkatan) | — | Gagal |
| `ACC` | TIDAK DIKETAHUI secara eksplisit; hanya `ACC = 2960-24TT` (model) | `campus-cli-per-device.md:9` | Gagal |
| `LIB` | TIDAK DIKETAHUI; potongan `LIBRARY` | — | Gagal |
| `MGMT` | TIDAK DIKETAHUI; dipakai sebagai potongan `MANAGEMENT` | — | Gagal |
| `MHS` | TIDAK DIKETAHUI; dari `mhs-f1`/`WIFI_MHS_F1` | — | Gagal |
| `INTL` | TIDAK DIKETAHUI; dari `ASRAMA_INTL` | — | Gagal |
| `CORP` | TIDAK DIKETAHUI; dari `WLAN_CORP`/`corp-int` | — | Gagal |
| `OPS` | TIDAK DIKETAHUI; dari `OPS-SRV` | — | Gagal |
| `INET` | TIDAK DIKETAHUI; dari `INET-SRV` | — | Gagal |
| `LAUT` | Kata Indonesia “laut”; bukan singkatan | — | Lulus |
| `PUSTAKA` | Kata Indonesia “pustaka”; bukan singkatan | — | Lulus |
| `ASRAMA` | Kata Indonesia “asrama”; bukan singkatan | — | Lulus |
| `STASIUN` | Kata Indonesia “stasiun”; bukan singkatan | — | Lulus |
| `GUEST` | Kata Inggris “guest”; bukan singkatan | — | Lulus |
| `SHARED` | Kata Inggris “shared”; bukan singkatan | — | Gagal (tidak dijelaskan maknanya) |
| `ADMIN` | Potongan `Administration`; tidak dieja | — | Sebagian |
| `SIAKAD` | TIDAK DIKETAHUI secara eksplisit | `01-latar-belakang.md:46` | Gagal |
| `UU PDP` | TIDAK DIKETAHUI secara eksplisit | `01-latar-belakang.md:34` | Gagal |

---

## 10. Bagian Packet Tracer yang Tidak Terbaca

| Bagian | Status | Alasan |
|---|---|---|
| Isi biner `.pkt` (`3TIMA-REWORK.pkt`, `3TIMA-REWORK - Copy.pkt`, `checkpoints/A-physical.pkt`, semua `_arsip/*.pkt`) | **Tidak terbaca sebagai teks** | Header bukan gzip/zip/plaintext; `strings` tidak menghasilkan label yang bermakna. Tidak ditebak. |
| Catatan perangkat (`notes`) | **Tidak terbaca** | MCP hanya mengembalikan nama, model, kategori, posisi, port, dan koneksi; tidak ada field notes. |
| Label teks di kanvas / anotasi | **Tidak terbaca** | Tidak diekspos oleh MCP; tidak ada export anotasi. |
| Nama cluster/grup di kanvas | **Tidak terbaca** | Tidak diekspos. |
| Label kabel/port yang digambar manual | **Tidak terbaca** | Tidak diekspos. |
| Nama sistem WLC (`WLC`/`WLC-B`) | **Tidak terbaca** | WLC hanya GUI; MCP tidak membaca GUI. Bukti nama hanya dari dokumen dan arsip. |
| Daftar interface dinamis WLC | **Tidak terbaca** | Sama; bukti dari `vlan-ip-plan.md:420-443` dan playbook. |
| Daftar AP Group dan WLAN di WLC | **Tidak terbaca** | Sama; bukti dari playbook 1849-1866. |
| Daftar AP yang join di WLC | **Tidak terbaca** | Sama; hanya 15 nama AP dari topologi, bukan status join. |
| Nama DHCP pool di Server-PT | **Tidak terbaca** | Server-PT tidak punya CLI; MCP tidak membaca tab Services. Bukti dari playbook 1592-1610. |
| Record DNS di Server-PT | **Tidak terbaca** | Sama; bukti dari playbook 1622-1625. |
| Isi `3TIMA-REWORK - Copy.pkt` | **Tidak dibuka** | File tidak disentuh sesuai aturan; hanya hash/ukuran yang dibaca. |
| Isi `checkpoints/A-physical.pkt` | **Tidak dibuka** | Hanya nama file; bukan topologi live. |
| Isi seluruh `.pkt` di `_arsip/` | **Tidak dibuka** | Hanya nama file, ukuran, dan hash; arsip tidak dipakai sebagai acuan. |
| PDF/PNG | **Tidak diekstrak teksnya** | Tidak ada alat ekstraksi PDF di environment; SVG dan `.tex` sumber dibaca. |

**Yang terbaca dari PT:** 71 nama perangkat, model, kategori, posisi, 100+ port, koneksi antarperangkat, dan `show running-config` pada 22 perangkat IOS (hostname, VLAN name, description, ACL name, pool name, banner, username, domain).

---

## 11. Daftar Pertanyaan untuk Anda

> Semua pertanyaan di bawah hanya meminta data yang belum ada di sumber. Tidak ada jawaban atau nama baru yang diusulkan.

### 11.1 Kampus

| ID | Pertanyaan | Sudah ditemukan di sumber |
|---|---|---|
| Q-K1 | Apa nama resmi Kampus A, dan apakah “Batam” adalah bagian dari nama resmi atau hanya kota? | “Campus A — Batam” (`project-requirements.md:71`); “Kampus Batam” (`03-perbedaan-kampus.md:26`); tidak ada nama resmi lain |
| Q-K2 | Apa nama resmi Kampus B, dan apakah “Tanjungpinang” adalah bagian dari nama resmi atau hanya kota? | “Campus B — Tanjungpinang” (`:72`); “Kampus Tanjungpinang” (`03-perbedaan-kampus.md:38`); ditegaskan bukan cabang (`:158`) |
| Q-K3 | Apakah ejaan resmi kota adalah “Tanjungpinang” (satu kata) atau “Tanjung Pinang” (dua kata)? | Sumber selalu “Tanjungpinang” (44 kali, 13 file); “Tanjung Pinang” 0 kali |
| Q-K4 | Apakah “3TIMA” singkatan dari tiga fakultas, tiga pilar, atau nama lain? | Tidak ada kepanjangan di 69 file; hanya muncul sebagai nama proyek/domain/banner |
| Q-K5 | Apakah “Class A” di header dokumen berarti kelas mata kuliah, dan bagaimana membedakannya dari “Campus A” di teks? | `project-requirements.md:5` “SRWE Final Project — Class A”; `:71` “Campus A — Batam” |
| Q-K6 | Apakah “Kampus B” boleh disebut “kampus cabang” dalam komunikasi sehari-hari? | `:158` menyatakan Kampus B mandiri, bukan cabang |

### 11.2 Fakultas dan spesialisasi

| ID | Pertanyaan | Sudah ditemukan di sumber |
|---|---|---|
| Q-F1 | Apa nama resmi FTIM dalam bahasa Indonesia dan Inggris, dan apakah “Manufaktur Cerdas” adalah bagian resmi? | “Fakultas Teknik Industri dan Manufaktur Cerdas” (`DESIGN-BRIEF-v2.md:205`) |
| Q-F2 | Apa nama resmi FTDS, dan apakah “Siber” resmi atau tambahan proyek? | “Fakultas Teknologi Digital dan Siber” (`:206`) |
| Q-F3 | Apa nama resmi FMPL, dan apakah “Perkapalan” dan “Logistik” dua program studi atau satu fakultas? | “Fakultas Maritim, Perkapalan dan Logistik” (`:207`) |
| Q-F4 | Apa nama resmi FBPI, dan apakah “Perdagangan Internasional” adalah nama fakultas atau program studi? | “Fakultas Bisnis dan Perdagangan Internasional” (`:208`) |
| Q-F5 | Apa nama resmi FKP, dan apakah “Kelautan dan Perikanan” dua program studi? | “Fakultas Kelautan dan Perikanan” (`:217`) |
| Q-F6 | Apa nama resmi FPP, dan apakah “Pariwisata dan Perhotelan” dua program studi? | “Fakultas Pariwisata dan Perhotelan” (`:218`) |
| Q-F7 | Apa nama resmi FAPP, dan apakah “Administrasi Publik dan Pemerintahan” dua program studi? | “Fakultas Administrasi Publik dan Pemerintahan” (`:219`) |
| Q-F8 | Apa nama resmi FKBM, dan apakah “Keguruan dan Budaya Melayu” dua program studi? | “Fakultas Keguruan dan Budaya Melayu” (`:220`) |
| Q-F9 | Apakah F1–F4 adalah nomor fakultas global, atau hanya urutan lokal per kampus? | F1 = FTIM di A dan FKP di B (`:205` vs `:217`); requirements hanya menulis “faculty 1–4” (`:275-278`) |
| Q-F10 | Apakah setiap fakultas punya nama gedung resmi, nomor gedung, atau singkatan resmi? | Sumber hanya menyebut “gedung fakultas” dan “IDF”; tidak ada nama gedung |
| Q-F11 | Apakah “Fakultas Kelautan” di `01-latar-belakang.md:18` sama dengan FKP? | FKP = Fakultas Kelautan dan Perikanan (`brief:217`); teks lain hanya “Fakultas Kelautan” |

### 11.3 Gedung dan lantai

| ID | Pertanyaan | Sudah ditemukan di sumber |
|---|---|---|
| Q-B1 | Berapa jumlah lantai resmi setiap gedung A dan B? | A: 5 lantai (`03-perbedaan-kampus.md:13`); B: 2–3 lantai (`:13`) |
| Q-B2 | Apa nama resmi gedung rektorat/IT, perpustakaan, asrama, dan Stasiun Laut? | Hanya deskripsi fungsi: “Rektorat dan Gedung IT/Data Center”, “Perpustakaan”, “Asrama internasional”, “Stasiun Laut FKP” (`brief:209-223`) |
| Q-B3 | Apakah “MDF” dan “IDF” punya nama ruangan resmi atau nomor ruang? | Hanya “MDF / SERVER ROOM”, “Shared Services IDF”, “Faculty IDF” (`physical-floor.json`; `physical-topology.md:38-49`) |
| Q-B4 | Apakah gedung fakultas A dan B punya nama gedung selain nama fakultas? | Tidak ada di sumber; tabel hanya memakai nama fakultas |
| Q-B5 | Apakah perpustakaan B benar-benar satu gedung dengan rektorat, dan apa nama gedungnya? | “Perpustakaan kecil, satu gedung dengan rektorat” (`03-perbedaan-kampus.md:69`); “Rektorat, IT, dan Perpustakaan (satu gedung kecil)” (`brief:221`) |

### 11.4 Perangkat

| ID | Pertanyaan | Sudah ditemukan di sumber |
|---|---|---|
| Q-P1 | Apakah core A punya nama resmi selain `CORE-SW1/2`, dan apakah “CORE” adalah peran atau nama gedung? | Hanya “Layer 3 Core” (`project-requirements.md:185`); tidak ada nama lain |
| Q-P2 | Apakah core B cukup dibedakan dengan sufiks `-B`, atau perlu penanda kota? | `CORE-SW1-B`, `CORE-SW2-B` (`:186`); tidak ada penanda kota |
| Q-P3 | Apakah `EDGE-R1` dan `ISP-R1` berada di gedung yang sama dengan core A? | “Main Building MDF / Server Room” berisi CORE-SW1/2, EDGE-R1, ISP-R1, INET-SRV (`physical-topology.md:40`) |
| Q-P4 | Apakah `EDGE-R1-B` dan `ISP-R1-B` berada di gedung yang sama dengan core B? | “Main Building MDF / Server Room” B (`physical-topology.md:45`) |
| Q-P5 | Apakah `ACC` adalah singkatan resmi “access”, atau ada kepanjangan lain? | Tidak ada kepanjangan; hanya `ACC = 2960-24TT` (model) di `campus-cli-per-device.md:9` |
| Q-P6 | Apakah setiap access switch punya nama gedung resmi? | Hanya `ACC-F1..F4`, `ACC-SHARED`, `ACC-LIB`, `ACC-ASRAMA`, `ACC-LAUT-B`; tidak ada nama gedung |
| Q-P7 | Layanan apa saja yang resmi berada di `ACC-SHARED` A dan B? | A: administration, server farm, DMZ, WLAN, management (`:189`); B: administration, library, server farm, WLAN, management (`:190`) |
| Q-P8 | Apakah `ACC-LIB` melayani satu gedung perpustakaan atau beberapa lantai? | “Library building and its APs” (`:191`); “Perpustakaan adalah gedung sendiri” (`03-perbedaan-kampus.md:33`) |
| Q-P9 | Apakah `ACC-ASRAMA` dan `ACC-ASRAMA-B` melayani satu atau dua gedung? | A: satu asrama internasional (`:192`); B: “Male and female dormitories” (`:193`), “dua gedung, satu switch di PT” (`brief:222`) |
| Q-P10 | Apakah `ACC-LAUT-B` melayani satu stasiun atau beberapa titik? | “Sea station, sensors, and local APs” (`:194`); “Stasiun Laut FKP (jauh dari kampus, asumsi sekitar 3 km)” (`brief:223`) |
| Q-P11 | Apakah WLC A dan B punya nama sistem resmi? | Ya. `WLC-A` (`campus-network-device-playbook.md:1713`) dan `WLC-B` (`campus-network-device-playbook-KampusB.md:1701`); arsip juga menyebut `3TIMA-WLC`/`A-WLC` (`_arsip/EVIDENCE-CHECKLIST.md:98,239`). Perangkat PT tetap `WLC`/`WLC-B`. |
| Q-P12 | Apakah `ACC-SHARED2` akan menjadi switch kedua di gedung yang sama atau gedung lain? | “Second shared access switch” (`physical-topology.md:257`); “Removes the shared-switch SPOF” |
| Q-P13 | Apakah placeholder `<DEVICE>` hanya untuk playbook, atau ada nama device yang belum diisi? | `<DEVICE>` muncul di blok bersama (`playbook:190`); tidak ada nilai konkret |

### 11.5 Server

| ID | Pertanyaan | Sudah ditemukan di sumber |
|---|---|---|
| Q-S1 | Apakah DHCP dan DNS akan tetap satu server atau dipisah? | Satu `DHCP-DNS-SRV` (`project-requirements.md:197`); DNS khusus `.11` reserved (`vlan-ip-plan.md:182`) |
| Q-S2 | Apakah `WEB-SRV` hanya portal, atau juga host ujian CBT? | “HTTPS campus portal” (`:252`); “portal and CBT exam host” (`01-latar-belakang.md:38`) |
| Q-S3 | Apakah `DMZ-SRV` portal riset, portal mitra industri, atau keduanya? | “Research and partner portal” (`:198`) |
| Q-S4 | Apakah `INET-SRV` akan tetap satu-satunya server Internet simulasi? | “External web server” (`:200`); “Simulated Internet” (`ipv4-plan.md:339`) |
| Q-S5 | Apakah `OPS-SRV` akan berisi AAA, Syslog, NTP, atau layanan lain? | “AAA/RADIUS, Syslog, NTP” (`physical-topology.md:255`); “AAA/Syslog/NTP” (`vlan-ip-plan.md:184`) |
| Q-S6 | Apakah `DNS-SRV` akan benar-benar dipisah dari `DHCP-DNS-SRV`? | “Dedicated DNS server reservation” (`ipv4-plan.md:135`); “Reserved (not built)” (`vlan-ip-plan.md:182`) |
| Q-S7 | Apakah server B memakai nama yang sama tanpa `-B` di dokumen, atau selalu `-B`? | Dokumen B memakai `DHCP-DNS-SRV-B`, `WEB-SRV-B` (`project-requirements.md:199`); PT juga `-B` |

### 11.6 Endpoint

| ID | Pertanyaan | Sudah ditemukan di sumber |
|---|---|---|
| Q-E1 | Apakah `PC-F1..F4` adalah PC staf, PC lab, atau PC mahasiswa? | “Faculty endpoints” (`packet-tracer-build-map.md:84`); “Staff and lab PCs” (`physical-topology.md:209`) |
| Q-E2 | Apakah PC B harus memakai sufiks `-B` di dokumen, mengikuti PT? | PT `PC-F1-B..F4-B`; dokumen B `PC-F1..F4` (`playbook B:69,1941-1944`) |
| Q-E3 | Apakah `PC-ADMIN` ada di rektorat, administrasi, atau ruang IT? | “Administration client” (`physical-topology.md:176`); VLAN 50 |
| Q-E4 | Apakah `PC-LIB` ada di perpustakaan A dan B? | A: `ACC-SHARED F0/4` (`physical-topology.md:177`); B: `ACC-SHARED-B F0/4` (`:221`) |
| Q-E5 | Apakah `PC-MGMT` ada di setiap kampus atau satu PC untuk dua kampus? | A: `10.30.99.30`; B: `10.31.99.30` (`project-requirements.md:205`) |
| Q-E6 | Apakah `PC-PLC` adalah satu PC atau mewakili beberapa perangkat PLC? | “PC-PT” (`packet-tracer-build-map.md:86`); “PLC dan robotika” (`03-perbedaan-kampus.md:30`) |
| Q-E7 | Apakah `PC-CYBER` adalah PC penyerang, PC korban, atau PC admin lab? | “Cyber range, Internet only” (`project-requirements.md:298`); tidak ada peran rinci |
| Q-E8 | Apakah sensor Stasiun Laut adalah PC, perangkat IoT, atau server? | “Sea station sensor” (`vlan-ip-plan.md:512`); PT `PC-SENSOR-B` |
| Q-E9 | Apa fungsi `PC0` yang terhubung ke `WLC GigabitEthernet2`? | Tidak ada di dokumen; hanya ada di PT |
| Q-E10 | Apakah `LAP-CORP` mewakili staf, dosen, atau karyawan? | “Laptop uji SSID Kampus-Staf” (`playbook:2012`); tidak ada peran rinci |
| Q-E11 | Apakah `LAP-GUEST` mewakili tamu acara, mitra, atau keduanya? | “SSID Kampus-Tamu” (`playbook:2013`); tidak ada peran rinci |
| Q-E12 | Apakah `LAP-ASRAMA` mewakili asrama A, B putra, atau B putri? | A: `LAP-ASRAMA`; B: `LAP-ASRAMA-B` (`playbook:2014`; PT) |
| Q-E13 | Apakah laptop mahasiswa (`LAP-MHS`, `LAP-MHS-B`) termasuk baseline atau hanya perangkat uji? | PT punya dua; playbook `:1979` bilang “tidak ada laptop khusus di baseline” |
| Q-E14 | Apakah `PC-F1A` dan `PC-F1B` di diagram adalah dua PC dalam satu fakultas, atau PC kampus A/B? | `devices.json:20-27`; tidak ada penjelasan huruf A/B |

### 11.7 Kode internal

| ID | Pertanyaan | Sudah ditemukan di sumber |
|---|---|---|
| Q-KD1 | Siapa pemilik daftar `FR-01..FR-27`, dan apakah `FR` harus selalu ditulis dengan kepanjangan? | `project-requirements.md:233`; tidak ada kepanjangan eksplisit |
| Q-KD2 | Apakah `CHG` adalah change request, change log, atau change ID? | `project-requirements.md:16`; tidak ada kepanjangan |
| Q-KD3 | Apakah `V` berarti version, vulnerability, atau limitation? Mengapa V36/V37 tidak ada di daftar V18–V35? | `network-architecture.md:658`; playbook `:2152-2153` |
| Q-KD4 | Apakah `R-A`/`R-B` berarti requirement, risk, atau rule? | `03-perbedaan-kampus.md:30-48`; tidak ada kepanjangan |
| Q-KD5 | Apakah `Z01..Z15` zona resmi organisasi atau hanya alat analisis blueprint? | `project-master-blueprint.md:96`; hanya di blueprint |
| Q-KD6 | Apakah `FLT` berarti fault, filter, atau failure? | `06-Troubleshooting/README.md:25-30`; tidak ada kepanjangan |
| Q-KD7 | Apakah `ARC` hanya untuk test architecture, atau juga untuk requirement architecture? | `test-matrix.xlsx` Summary `:6` |
| Q-KD8 | Mana yang resmi: `IP-01..IP-25` atau `IP-001..IP-018`? | Dua-duanya ada (`vlan-ip-plan.md:571-595`; `ipv4-plan.md:381-398`) |
| Q-KD9 | Apakah `V6` adalah singkatan IPv6 atau versi 6? | `ipv6-plan.md:366-382`; `test-matrix.xlsx` Summary |
| Q-KD10 | Apa kepanjangan `MGT`, `WL`, dan `RED`? | `test-matrix.xlsx` Summary `:6` hanya menyebut kategori |
| Q-KD11 | Apakah `EXP` berarti expansion, experiment, atau expected? | Tidak ada definisi; hanya `EXP-08` di teks |
| Q-KD12 | Apakah `SRWE-01..16` harus selalu merujuk ke modul mata kuliah yang sama? | `traceability-matrix.xlsx`; 16 modul |
| Q-KD13 | Apa itu `AR-01..AR-22`, dan mengapa hanya muncul di XLSX? | `traceability-matrix.xlsx`; `test-matrix.xlsx`; tidak ada definisi |
| Q-KD14 | Apakah `EV-001..EV-051` dan `EV-FLT-01-...` dua sistem evidence yang berbeda? | `traceability-matrix.xlsx`; `06-Troubleshooting/evidence/INDEX.md` |
| Q-KD15 | Apakah `TS`, `DV`, dan `PF` masih dipakai, atau hanya warisan arsip? | Hanya `_arsip` |
| Q-KD16 | Apa urutan resmi `Blok 0/1/2/3` dan hubungannya dengan `Blok S/A/V/P/P-6`? | CLI `:68,596`; playbook `:155-405`; `Blok 1` tidak ada, `Blok 3` tanpa judul |
| Q-KD17 | Apakah `Fase K` dan `Fase L` adalah perluasan A dan B, atau urutan lain? | Build map `:249-250`; playbook `:2177-2178` |
| Q-KD18 | Apa itu `G2`? | Playbook `:752`; hanya judul blok ACL IPv6 |

### 11.8 Pertanyaan umum

| ID | Pertanyaan | Sudah ditemukan di sumber |
|---|---|---|
| Q-U1 | Apakah akun `admin` dipakai di semua perangkat dan WLC, atau ada akun per peran? | `username admin` di semua CLI; login WLC `admin` (`playbook:1669`) |
| Q-N1 | Apakah domain resmi proyek `3tima.test`, dan siapa yang memiliki `3tima`? | `ip domain-name 3tima.test` di 22 CLI; `.test` reserved (`network-architecture.md:362`) |
| Q-N2 | Apakah `www.internet.test` harus tetap ada di kedua DNS server? | A `:1625`; B `:1622` |
| Q-N3 | Apakah `3TIMA` harus selalu huruf besar, atau boleh `3tima` di domain? | Banner `3TIMA`; domain `3tima.test` |
| Q-X1 | File `.pkt` mana yang resmi: `3TIMA-REWORK.pkt`, `3TIMA-REWORK - Copy.pkt`, atau `A-physical.pkt`? | README `:58`; PT window title; git status |
| Q-X2 | Apakah `3TIMA-REWORK - Copy.pkt` boleh dihapus, atau ada isi yang belum masuk ke file utama? | Hash berbeda; ukuran 302.995 vs 400.593 byte |
| Q-X3 | Apakah `A-physical.pkt` adalah Fase A atau Kampus A? | Build map `:239`; nama file |
| Q-X4 | Di mana 11 file backup fase (`B-base.pkt` … `L-expansion-B.pkt`)? | Build map `:240-250`; hanya `A-physical.pkt` yang ada |
| Q-X5 | Mengapa playbook B memakai `B-base-B.pkt` dan build map memakai `B-base.pkt`? | `playbook B:2131`; `build-map:240` |
| Q-X6 | Apakah `Complete` dan `Ongoing` sengaja identik? | SHA-256 sama; ukuran sama |
| Q-X7 | Apakah `2026-11-29-post-rename.pkt` masih diperlukan? | Nama proses; tidak ada keterangan isi |
| Q-X8 | Apakah `Backup-1.pkt` adalah backup pertama atau backup nomor satu? | Nama generik |
| Q-X9 | Apakah `test-before-builder-test.pkt` masih diperlukan? | Nama proses |
| Q-X10 | Di mana `test.pkt` yang disebut sebagai file aktif di log? | `.gitignore`; `dev-test/stage1/active-file.txt`; file tidak ada |
| Q-X11 | Di mana `MANUAL-STEPS-A.md` dan `MANUAL-STEPS-B.md`? | `PASTE-README.md:14`; file tidak ditemukan |
| Q-X12 | Apa arti `NN` di `NN-CORE-...`? | `PASTE-README.md:51`; tidak dijelaskan |

---

## 12. Catatan Verifikasi

- Laporan ini hanya menambah `docs/naming-audit.md`. Tidak ada file lain yang diubah.
- Tidak ada `git add`, `git commit`, atau `git push`.
- Semua temuan di atas memiliki bukti file:baris atau nama perangkat/objek PT.
- Delapan temuan yang sudah diketahui semuanya tercantum di bagian 4, dengan tempat kemunculan utama dan hasil pencarian negatif.
- Tidak ada nama baru yang diusulkan di laporan ini. Kolom “Dampak jika diganti” hanya menyebut jenis tempat yang harus ikut berubah, bukan nama pengganti.
