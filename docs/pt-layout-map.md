# Peta Layout Packet Tracer — 3TIMA

**Status:** layout kanvas, posisi 71 perangkat, dan note sudah diterapkan di `08-Packet-Tracer/3TIMA-REWORK.pkt`. Rectangle masih digambar manual karena API Packet Tracer tidak menyediakan drawing tool yang dapat dipakai dari MCP.

**Prinsip:** dua blok kampus berdampingan; alur vertikal Internet → ISP → Edge → Core → Access → AP/PC → layanan; setiap gedung menjadi satu kolom dengan note nama gedung dan VLAN.

---

## 1. Opsi Kanvas

| Opsi | Nilai | Alasan |
|---|---|---|
| Device label | nonaktif | Nama panjang membuat label bertumpuk; identitas gedung ada di note |
| Port label | nonaktif | Label `Fa0/1`, `Gi0/1` memenuhi kanvas |
| Link light | nonaktif | Mengurangi noise visual |
| Grid | bebas | Tidak memengaruhi koordinat |

Device label bisa diaktifkan kembali lewat **Options → Preferences → Show Device Labels** bila diperlukan.

---

## 2. Koordinat Perangkat

Koordinat adalah posisi kiri-atas ikon pada logical workspace Packet Tracer.

### 2.1 WAN dan Kampus

| Perangkat | x | y |
|---|---:|---:|
| `Internet-Simulasi` | 960 | 30 |
| `Batam-ISP` | 820 | 90 |
| `Tanjungpinang-ISP` | 1100 | 90 |
| `Batam-Edge` | 480 | 220 |
| `Tanjungpinang-Edge` | 1440 | 220 |
| `Batam-Core-1` | 430 | 300 |
| `Batam-Core-2` | 550 | 300 |
| `Tanjungpinang-Core-1` | 1390 | 300 |
| `Tanjungpinang-Core-2` | 1510 | 300 |

### 2.2 Kampus Batam

| Gedung | Access (x, 410) | AP (x+5, 500) | PC (x+15, 585) | Tambahan |
|---|---:|---:|---:|---|
| FTIM | 55 | 60 | 70 | `Batam-PLC-Lab-Industri` (70, 670), `Batam-PC-Lab-Siber` (195, 670) |
| FTDS | 180 | 185 | 195 | — |
| FMPL | 305 | 310 | 320 | — |
| FBPI | 430 | 435 | 445 | — |
| Rektorat-IT | 555 | 560 | 570 | `Batam-PC-Pengelola-Jaringan` (570, 670) |
| Perpustakaan | 680 | 685 | 695 | — |
| Asrama | 805 | 810 | — | — |

| Kelompok | Perangkat | x | y |
|---|---|---:|---:|
| Klien Wi-Fi | `Batam-Laptop-Mahasiswa` | 65 | 800 |
| Klien Wi-Fi | `Batam-Laptop-Staf` | 165 | 800 |
| Klien Wi-Fi | `Batam-Laptop-Tamu` | 265 | 800 |
| Klien Wi-Fi | `Batam-Laptop-Asrama` | 365 | 800 |
| Layanan | `Batam-WLC` | 500 | 800 |
| Layanan | `Batam-Server-DHCP-DNS` | 600 | 800 |
| Layanan | `Batam-Server-Web-Portal` | 700 | 800 |
| Layanan | `Batam-Server-Portal-Riset-DMZ` | 800 | 800 |
| Tidak diubah | `PC0` | 465 | 887 |

### 2.3 Kampus Tanjungpinang

| Gedung | Access (x, 410) | AP (x+5, 500) | PC (x+15, 585) | Tambahan |
|---|---:|---:|---:|---|
| FKP | 1015 | 1020 | 1030 | — |
| FPP | 1140 | 1145 | 1155 | — |
| FAPP | 1265 | 1270 | 1280 | — |
| FKBM | 1390 | 1395 | 1405 | — |
| Rektorat-IT | 1515 | 1520 | 1530 | `Tanjungpinang-PC-Perpustakaan` (1530, 640), `Tanjungpinang-PC-Pengelola-Jaringan` (1530, 695) |
| Asrama | 1640 | 1645 | — | `Tanjungpinang-AP-Asrama-Putri-1` (1645, 555) |
| Stasiun Laut | 1765 | 1770 | 1780 | `Tanjungpinang-Sensor-Stasiun-Laut` (1780, 585) |

| Kelompok | Perangkat | x | y |
|---|---|---:|---:|
| Klien Wi-Fi | `Tanjungpinang-Laptop-Mahasiswa` | 1025 | 800 |
| Klien Wi-Fi | `Tanjungpinang-Laptop-Staf` | 1125 | 800 |
| Klien Wi-Fi | `Tanjungpinang-Laptop-Tamu` | 1225 | 800 |
| Klien Wi-Fi | `Tanjungpinang-Laptop-Asrama` | 1325 | 800 |
| Layanan | `Tanjungpinang-WLC` | 1460 | 800 |
| Layanan | `Tanjungpinang-Server-DHCP-DNS` | 1560 | 800 |
| Layanan | `Tanjungpinang-Server-Web-Portal` | 1660 | 800 |

---

## 3. Daftar Note

Semua note sudah dipasang di `.pkt`.

| x | y | Teks |
|---:|---:|---|
| 30 | 20 | `3TIMA — TOPOLOGI DUA KAMPUS` |
| 740 | 20 | `WAN / INTERNET` |
| 50 | 170 | `KAMPUS BATAM` |
| 1010 | 170 | `KAMPUS TANJUNGPINANG` |
| 50 | 375 | `FTIM` / `V10 · V11` |
| 175 | 375 | `FTDS` / `V20 · V21` |
| 300 | 375 | `FMPL` / `V30 · V31` |
| 425 | 375 | `FBPI` / `V40 · V41` |
| 550 | 375 | `REKTORAT-IT` / `V50 · V70 · V99` |
| 675 | 375 | `PERPUSTAKAAN` / `V60 · V61` |
| 800 | 375 | `ASRAMA` / `V150` |
| 1010 | 375 | `FKP` / `V10 · V11` |
| 1135 | 375 | `FPP` / `V20 · V21` |
| 1260 | 375 | `FAPP` / `V30 · V31` |
| 1385 | 375 | `FKBM` / `V40 · V41` |
| 1510 | 375 | `REKTORAT-IT` / `V50 · V70 · V99` |
| 1635 | 375 | `ASRAMA` / `V150 · V151` |
| 1760 | 375 | `STASIUN LAUT` / `V115` |
| 55 | 740 | `KLIEN WIFI` |
| 480 | 740 | `LAYANAN & WLC` |
| 1015 | 740 | `KLIEN WIFI` |
| 1440 | 740 | `LAYANAN & WLC` |
| 50 | 890 | `LEGENDA BATAM` + daftar VLAN + kepanjangan fakultas |
| 1010 | 890 | `LEGENDA TANJUNGPINANG` + daftar VLAN + kepanjangan fakultas |

### 3.1 Kepanjangan Fakultas

| Singkatan | Kepanjangan |
|---|---|
| FTIM | Fakultas Teknik Industri dan Manufaktur Cerdas |
| FTDS | Fakultas Teknologi Digital dan Siber |
| FMPL | Fakultas Maritim, Perkapalan dan Logistik |
| FBPI | Fakultas Bisnis dan Perdagangan Internasional |
| FKP | Fakultas Kelautan dan Perikanan |
| FPP | Fakultas Pariwisata dan Perhotelan |
| FAPP | Fakultas Administrasi Publik dan Pemerintahan |
| FKBM | Fakultas Keguruan dan Budaya Melayu |

Nama lengkap di atas sudah ditulis di note legenda masing-masing kampus, bukan note terpisah, agar tidak bertumpuk dengan kolom gedung.

---

## 4. Spesifikasi Rectangle (Manual)

Gambar di **Common Tools → Draw Rectangle**, lalu **Send to Back** agar berada di belakang kabel dan perangkat.

| Area | x1 | y1 | x2 | y2 | Border | Isi |
|---|---:|---:|---:|---:|---|---|
| Kampus Batam | 25 | 155 | 925 | 1025 | biru `#1F6FEB` | 8–10% |
| Kampus Tanjungpinang | 985 | 155 | 1885 | 1025 | hijau `#2EA043` | 8–10% |
| WAN / Internet | 730 | 10 | 1190 | 150 | abu `#6E7781` | 8–10% |
| FTIM | 40 | 365 | 160 | 715 | biru `#1F6FEB` | 10% |
| FTDS | 165 | 365 | 285 | 715 | biru `#1F6FEB` | 10% |
| FMPL | 290 | 365 | 410 | 715 | biru `#1F6FEB` | 10% |
| FBPI | 415 | 365 | 535 | 715 | biru `#1F6FEB` | 10% |
| Rektorat-IT Batam | 540 | 365 | 660 | 715 | ungu `#8250DF` | 10% |
| Perpustakaan Batam | 665 | 365 | 785 | 715 | hijau tua `#1A7F37` | 10% |
| Asrama Batam | 790 | 365 | 910 | 715 | oranye `#BC4C00` | 10% |
| FKP | 1000 | 365 | 1120 | 715 | biru `#1F6FEB` | 10% |
| FPP | 1125 | 365 | 1245 | 715 | biru `#1F6FEB` | 10% |
| FAPP | 1250 | 365 | 1370 | 715 | biru `#1F6FEB` | 10% |
| FKBM | 1375 | 365 | 1495 | 715 | biru `#1F6FEB` | 10% |
| Rektorat-IT Tanjungpinang | 1500 | 365 | 1620 | 715 | ungu `#8250DF` | 10% |
| Asrama Tanjungpinang | 1625 | 365 | 1745 | 715 | oranye `#BC4C00` | 10% |
| Stasiun Laut | 1750 | 365 | 1870 | 715 | cyan `#0E7490` | 10% |
| Klien Wi-Fi Batam | 40 | 730 | 435 | 885 | ungu muda `#A475F9` | 8% |
| Layanan Batam | 465 | 730 | 915 | 885 | abu `#57606A` | 8% |
| Klien Wi-Fi Tanjungpinang | 1000 | 730 | 1395 | 885 | ungu muda `#A475F9` | 8% |
| Layanan Tanjungpinang | 1425 | 730 | 1875 | 885 | abu `#57606A` | 8% |
| Legenda Batam | 35 | 880 | 915 | 1000 | abu `#6E7781` | 5% |
| Legenda Tanjungpinang | 995 | 880 | 1875 | 1000 | abu `#6E7781` | 5% |

**Tips:** gambar satu rectangle gedung, atur warna, lalu copy-paste 13 kali dan geser ke kolom berikutnya. Itu lebih cepat daripada menggambar 14 kotak dari nol.

---

## 5. Verifikasi

| Pemeriksaan | Hasil |
|---|---|
| Jumlah perangkat pada logical canvas | 71 (4 Power Distribution Device tidak dihitung) |
| Perangkat bertumpuk (< 50 px) | 0 |
| Bounding box | x 55–1780, y 30–887 |
| Nama perangkat lama | 0 |
| Note terpasang | 24 |
| File tersimpan | `08-Packet-Tracer/3TIMA-REWORK.pkt` |
| Rectangle | belum; spesifikasi di atas |

---

## 6. Batasan

| Bagian | Alasan |
|---|---|
| Rectangle otomatis | API Packet Tracer tidak menyediakan drawing tool yang andal dari MCP |
| Warna note | `pt_add_note` hanya teks; tidak ada parameter warna |
| Ukuran font note | Tetap, tidak dapat diubah dari MCP |
| Label perangkat | Disembunyikan agar tidak bertumpuk; bisa diaktifkan manual |
| `PC0` | Tidak diubah sesuai keputusan pemilik |
