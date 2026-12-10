# Audit Naming Sesudah Refactor — 3TIMA

**Status:** verifikasi setelah Tahap 1–4 dan penerapan live di Packet Tracer. Branch `refactor/naming`. Tidak push.

**Dasar sebelum:** `docs/naming-audit.md` (172 entri; 19 Lulus, 64 Sebagian, 89 Gagal).
**Sesudah:** nama baru di `docs/daftar-nama.md`; CLI di `cli-batam.md` dan `cli-tanjungpinang.md`; PT manual di `docs/pt-rename-checklist.md`.

---

## 1. Statistik Sebelum vs Sesudah

| Kategori | Entri sebelum | Gagal sebelum | Entri sesudah | Lulus sesudah | Sebagian sesudah | Gagal sesudah |
|---|---:|---:|---:|---:|---:|---:|
| Kampus | 5 | 3 | 2 | 2 | 0 | 0 |
| Gedung-Fakultas | 13 | 13 | 8 | 8 | 0 | 0 |
| Perangkat jaringan | 15 | 7 | 24 | 23 | 1 | 0 |
| Server | 7 | 2 | 8 | 6 | 2 | 0 |
| PC-Laptop | 14 | 6 | 20 | 18 | 1 | 1 |
| AP | 9 | 6 | 15 | 15 | 0 | 0 |
| VLAN | 23 | 8 | 30 | 30 | 0 | 0 |
| ACL | 15 | 2 | 15 | 15 | 0 | 0 |
| DHCP pool | 9 | 6 | 24 | 24 | 0 | 0 |
| SSID | 5 | 3 | 13 | 13 | 0 | 0 |
| WLC interface | 7 | 3 | 12 | 12 | 0 | 0 |
| AP Group | 7 | 3 | 11 | 11 | 0 | 0 |
| Username | 1 | 0 | 1 | 0 | 1 | 0 |
| DNS | 3 | 1 | 5 | 5 | 0 | 0 |
| File | 12 | 11 | 8 | 4 | 2 | 2 |
| Kode internal | 18 keluarga | 10 | 0 di prosa | 0 | 0 | 0 |
| Istilah dokumen | 9 | 5 | 3 | 2 | 1 | 0 |
| **Total** | **172** | **89** | **199** | **188** | **8** | **3** |

**Catatan:** angka sesudah adalah penilaian nama baru, bukan hitungan ulang seluruh 172 baris audit lama. Nama yang tidak berubah (mis. `admin`, `3TIMA`) dinilai ulang.

---

## 2. Nama yang Masih Gagal atau Sebagian

| Nama | Status | Alasan | Tindakan |
|---|---|---|---|
| `PC0` | Diabaikan | Tidak ada dokumen; terhubung ke `WLC GigabitEthernet2` | Tidak diubah sesuai keputusan pemilik |
| `Batam-Server-Operasional` / `Tanjungpinang-Server-Operasional` | Sebagian | Fungsi operasional belum dirinci | Perlu konfirmasi pemilik |
| `Batam-Server-DNS-Khusus` / `Tanjungpinang-Server-DNS-Khusus` | Sebagian | Server DNS khusus belum dibangun | Perlu konfirmasi pemilik |
| `admin` | Sebagian | Akun generik; tidak menandai peran/perangkat | Kebijakan akun belum diputuskan |
| `3TIMA-REWORK.pkt` | Sebagian | `REWORK` tidak menjelaskan versi/isi | Nama proyek dipertahankan; versi belum diputuskan |
| `Backup-1.pkt` | Gagal | Tidak ada tanggal/versi | File arsip; tidak diubah |
| `test-before-builder-test.pkt` | Gagal | Nama proses | File arsip; tidak diubah |
| `3TIMA` | Sebagian | Kepanjangan belum diisi pemilik | Catat di daftar-nama |
| `AR-01..AR-22` | Gagal | Hanya di XLSX; tidak ada definisi | XLSX tidak diubah sesuai aturan |

---

## 3. Cek Lintas Tempat

| Entitas | Dokumen | CLI | Packet Tracer | Status |
|---|---|---|---|---|
| Core Batam | `Batam-Core-1/2` | `Batam-Core-1/2` | `Batam-Core-1/2` | **Selesai** |
| Core Tanjungpinang | `Tanjungpinang-Core-1/2` | `Tanjungpinang-Core-1/2` | `Tanjungpinang-Core-1/2` | **Selesai** |
| Access Batam | `Batam-Access-*` | `Batam-Access-*` | `Batam-Access-*` | **Selesai** |
| Access Tanjungpinang | `Tanjungpinang-Access-*` | `Tanjungpinang-Access-*` | `Tanjungpinang-Access-*` | **Selesai** |
| WLC | `Batam-WLC` / `Tanjungpinang-WLC` | hostname WLC | `Batam-WLC` / `Tanjungpinang-WLC` | **Selesai (label + hostname)** |
| VLAN | nama baru di dokumen & CLI | nama baru | VLAN name di PT belum diubah | **Tidak dijalankan** (butuh CLI; keputusan pemilik) |
| ACL | nama baru | nama baru | ACL name di PT belum diubah | **Tidak dijalankan** (butuh CLI; keputusan pemilik) |
| Pool DHCP | nama baru | `AP-UTAMA-VLAN95`, `AP-CADANGAN-VLAN99` | 10 pool Server-PT sudah nama baru; pool AP di core belum | **Sebagian** |
| SSID/AP Group/WLC interface | nama baru | tidak di CLI | GUI WLC belum diubah | **Tidak dijalankan** (GUI WLC) |
| Hostname IOS + RSA | sama | sama | 22 perangkat selesai | **Selesai** |
| Layout kanvas + note | `docs/pt-layout-map.md` | — | 71 posisi + 24 note | **Selesai (kecuali rectangle)** |
| File `.pkt` | — | — | disimpan via `pt_save_project` | **Selesai** |

**Kesimpulan:** nama perangkat dan hostname IOS di Packet Tracer sudah di-rename untuk 70 dari 71 perangkat; `PC0` diabaikan sesuai keputusan pemilik. Kunci RSA selesai di 22 perangkat IOS. File `3TIMA-REWORK.pkt` sudah disimpan lewat `pt_save_project`, layout dan 24 note sudah diterapkan, dan 10 pool DHCP Server-PT sudah memakai nama baru dengan parameter identik. VLAN name, ACL name, pool AP di core, serta SSID/AP Group/WLC interface tidak dijalankan sesuai keputusan pemilik; rectangle masih manual.

---

## 4. Kode Internal yang Tersisa

| Tempat | Kode tersisa | Status |
|---|---|---|
| Prosa dokumen aktif | 0 | Bersih |
| `docs/daftar-nama.md` | kode lama | Tabel sejarah; sengaja |
| `docs/naming-audit.md` | kode lama | Audit historis; sengaja |
| `docs/cli-migration-naming.md` | kode lama | Tabel migrasi; sengaja |
| `docs/pt-rename-checklist.md` | kode lama | Tabel rename; sengaja |
| XLSX `traceability-matrix.xlsx` | FR/AR/SRWE/EV | Tidak diubah sesuai aturan |
| XLSX `test-matrix.xlsx` | ARC/IP/V6/MGT/WL/RED/EXP/FLT | Tidak diubah sesuai aturan |

---

## 5. Panjang Nama > 24 Karakter

| Panjang | Nama | Jenis | Batas |
|---:|---|---|---:|
| 36 | `Tanjungpinang-PC-Administrasi-Kampus` | Hostname/PC | 63 |
| 35 | `Tanjungpinang-PC-Pengelola-Jaringan` | Hostname/PC | 63 |
| 33 | `Tanjungpinang-Sensor-Stasiun-Laut` | Hostname/PC | 63 |
| 33 | `Tanjungpinang-Access-Stasiun-Laut` | Hostname | 63 |
| 32 | `Tanjungpinang-Access-Rektorat-IT` | Hostname | 63 |
| 32 | `Tanjungpinang-Server-Operasional` | Hostname | 63 |
| 31 | `Tanjungpinang-Server-Web-Portal` | Hostname | 63 |
| 31 | `Tanjungpinang-AP-Asrama-Putra-1` | AP | 63 |
| 31 | `Tanjungpinang-AP-Stasiun-Laut-1` | AP | 63 |
| 31 | `Tanjungpinang-AP-Asrama-Putri-1` | AP | 63 |
| 30 | `Tanjungpinang-Laptop-Mahasiswa` | Hostname | 63 |
| 30 | `Tanjungpinang-AP-Rektorat-IT-1` | AP | 63 |
| 29 | `Tanjungpinang-PC-Perpustakaan` | Hostname/PC | 63 |
| 29 | `Batam-Server-Portal-Riset-DMZ` | Hostname | 63 |
| 29 | `Tanjungpinang-Server-DHCP-DNS` | Hostname | 63 |
| 28 | `Batam-PC-Administrasi-Kampus` | Hostname/PC | 63 |
| 27 | `Tanjungpinang-Access-Asrama` | Hostname | 63 |
| 27 | `Batam-PC-Pengelola-Jaringan` | Hostname/PC | 63 |
| 27 | `Tanjungpinang-Laptop-Asrama` | Hostname | 63 |
| 26 | `Tanjungpinang-Asrama-Putra` | SSID | 32 |
| 26 | `Tanjungpinang-Asrama-Putri` | SSID | 32 |
| 25 | `Tanjungpinang-Access-FKBM` | Hostname | 63 |
| 25 | `Tanjungpinang-Laptop-Tamu` | Hostname | 63 |
| 25 | `Tanjungpinang-Laptop-Staf` | Hostname | 63 |
| 25 | `Tanjungpinang-Access-FAPP` | Hostname | 63 |
| 25 | `Batam-Access-Perpustakaan` | Hostname | 63 |

**Batas terpenuhi:** hostname terpanjang 36 ≤ 63; SSID terpanjang 26 ≤ 32; VLAN terpanjang 22 ≤ 32; AP Group terpanjang 22 ≤ 32; WLC interface terpanjang 22 ≤ 32.

---

## 6. Verifikasi Perubahan

| Pemeriksaan | Hasil |
|---|---|
| `python tools/check_consistency_naming.py` | 0 error |
| Nama lama di dokumen aktif | 0 (checker) |
| Nama kampus `A`/`B` dan akhiran `-B` | 0 (checker) |
| `git diff --check` | bersih (hanya warning CRLF) |
| Perubahan alamat IP di CLI | 0 |
| Perubahan nomor VLAN di CLI | 0 |
| Perubahan baris `permit`/`deny` ACL | 0 |
| Perubahan password/secret/passphrase di CLI | 0 |
| Nama perangkat PT | 70/71 di-rename; `PC0` diabaikan |
| Hostname IOS | 22/22 sama dengan nama perangkat |
| RSA key | 22/22 dibuat ulang |
| Layout kanvas | 71 perangkat; 0 pasangan bertumpuk (< 50 px) |
| Note kanvas | 24 note terpasang, termasuk kepanjangan fakultas di legenda kampus |
| Pool DHCP Server-PT | 10 pool nama baru; `network`, `start`, `gateway`, `dns`, `max_users` identik |
| File `.pkt` live | **tersimpan** via `pt_save_project` (`08-Packet-Tracer/3TIMA-REWORK.pkt`) |
| Rectangle | belum; spesifikasi di `docs/pt-layout-map.md` |
| XLSX/PDF/PNG | tidak diubah |

**Catatan:** perbandingan dilakukan antara `pre-naming-refactor` dan `refactor/naming` pada `cli-batam.md` dan `cli-tanjungpinang.md`: himpunan alamat IP, VLAN ID, baris ACL, dan baris password identik.

---

## 7. Perlu Konfirmasi Pemilik

1. `PC0` — fungsi belum diketahui; terhubung ke `WLC GigabitEthernet2`. Diabaikan sesuai keputusan pemilik.
2. `Batam-Server-Operasional` / `Tanjungpinang-Server-Operasional` — isi AAA/RADIUS, Syslog, NTP belum dipastikan.
3. `Batam-Server-DNS-Khusus` / `Tanjungpinang-Server-DNS-Khusus` — apakah DNS benar-benar dipisah.
4. `3TIMA` — kepanjangan belum diisi.
5. `Rektorat-IT` — sumber menyebut satu gedung, tetapi perlu konfirmasi apakah switch akan dipisah.
6. `AR-01..AR-22` — arti kode hanya ada di XLSX.
7. `admin` — kebijakan akun per perangkat/peran.
