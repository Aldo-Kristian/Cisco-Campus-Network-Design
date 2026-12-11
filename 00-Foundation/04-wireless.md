# Desain Wireless 3TIMA

## Ringkasan
Wi-Fi adalah jalur utama mahasiswa. Setiap gedung punya AP sendiri yang dicolok langsung ke switch gedung. AP diatur oleh satu WLC di gedung IT. Ada tiga jenis VLAN yang harus dipisahkan: VLAN kabel, VLAN Wi-Fi klien, dan VLAN manajemen AP. Dokumen ini menjelaskan jumlah AP, mode kerja, SSID, dan risiko yang harus diuji.

## Tiga jenis VLAN

| Jenis | VLAN | Isi | Ada di switch access? |
|---|---|---|---|
| VLAN kabel | 10, 20, 30, 40, 50, 60, 70, 80, 90 | PC, server, staf, guest | Ya |
| VLAN Wi-Fi klien | 11, 21, 31, 41, 61, 150, 151 | HP dan laptop yang lewat WLC | Tidak; hanya di jalur WLC ke core |
| VLAN manajemen AP | 95 | AP itu sendiri | Ya, sebagai access port AP |

Batas “250 pengguna” adalah batas subnet /24, bukan batas VLAN. VLAN Wi-Fi klien memakai /22 sehingga muat sekitar 1.000 alamat.

## Mode kerja

| Mode | Trafik klien | Kelebihan | Kekurangan | Dipakai di |
|---|---|---|---|---|
| Local (central switching) | Lewat WLC | Sederhana, kebijakan terpusat | Semua trafik lewat WLC; AP berhenti melayani kalau WLC putus | Baseline kedua kampus |
| FlexConnect | Langsung di switch setempat | WLC tidak jadi hambatan; AP tetap melayani kalau WLC atau link putus | Konfigurasi lebih rumit; VLAN klien harus ada di port AP | Rekomendasi produksi untuk gedung ramai dan Stasiun Laut |

Port AP produksi cukup access VLAN 95; baseline PT memakai access VLAN 99.

FlexConnect hanya desain. Di Packet Tracer, VLAN klien tidak perlu ditambahkan ke port AP karena mode yang dipakai adalah local.

## Jumlah AP per gedung

| Gedung | Kampus Batam | Kampus Tanjungpinang | Catatan |
|---|---:|---:|---|
| Tiap gedung fakultas (4 gedung) | 10 | 10 | A: 2 per lantai x 5. B: 3–4 per lantai x 3 |
| Perpustakaan | 6 | digabung di rektorat | A punya Batam-Access-Perpustakaan sendiri |
| Rektorat dan IT | 4 | 6 | Di B termasuk perpustakaan |
| Asrama | 6 | 20 | A: 150 penghuni. B: dua gedung, 10 per gedung |
| Stasiun Laut | tidak ada | 2 | |
| AP outdoor (plaza, area acara) | tidak ada | 4 | Sesuai bentuk kampus yang tersebar |
| **Total** | **56** | **72** | Di bawah batas sekitar 150 AP untuk WLC 3504 |

Port AP di tiap switch sama dengan jumlah AP di gedung itu, dan semuanya butuh PoE. Switch 2960-24TT di Packet Tracer tidak punya PoE. Di dunia nyata dipakai switch PoE. Di PT, cara AP mendapat daya dicatat sebagai limitasi.

## Port AP di switch

| Switch | Jumlah AP | Port AP |
|---|---:|---|
| Batam-Access-FTIM / Batam-Access-FTDS / Batam-Access-FMPL / Batam-Access-FBPI | 10 tiap switch | F0/1-F0/10, access VLAN 95 (produksi) / VLAN 99 (PT baseline) |
| Batam-Access-Rektorat-IT (Batam) | 4 | F0/5, F0/6, F0/10, F0/11 |
| Batam-Access-Perpustakaan | 6 | F0/1–F0/6 |
| Batam-Access-Asrama | 6 | F0/1–F0/6 |
| Tanjungpinang-Access-FKP / Tanjungpinang-Access-FPP / Tanjungpinang-Access-FAPP / Tanjungpinang-Access-FKBM | 10 tiap switch | F0/1–F0/10 |
| Tanjungpinang-Access-Rektorat-IT | 10 | F0/5, F0/6, F0/10–F0/17 |
| Tanjungpinang-Access-Asrama | 20 | F0/1–F0/20 |
| Tanjungpinang-Access-Stasiun-Laut | 2 | F0/2, F0/3 |

Jumlah port AP di tabel ini harus sama dengan tabel jumlah AP. Kalau port kurang di dunia nyata, yang ditambah adalah anggota stack di gedung itu, bukan switch anak di bawah switch access.

> **Baseline PT 2026-12-12:** WLC memakai flat VLAN 99 dan **satu SSID unik per AP** untuk pengujian. AP memakai static VLAN 99 dan client DHCP `WIFI-FLAT-VLAN99`; tabel SSID role-based di bawah tetap menjadi desain produksi. Daftar SSID/AP Group PT ada di `07-Documentation/wlc-flat-ssid-plan.md`.

## SSID dan pemetaan VLAN

| SSID | Pengguna | VLAN klien | Catatan |
|---|---|---|---|
| `Kampus-Mahasiswa-F1` | Mahasiswa FTIM | 11 | SSID per gedung; PT 9.0.1 tidak mendukung override interface AP Group |
| `Kampus-Mahasiswa-F2` | Mahasiswa FTDS | 21 | SSID per gedung |
| `Kampus-Mahasiswa-F3` | Mahasiswa FMPL | 31 | SSID per gedung |
| `Kampus-Mahasiswa-F4` | Mahasiswa FBPI | 41 | SSID per gedung |
| `Kampus-Mahasiswa-Pustaka` | Mahasiswa perpustakaan | 61 | SSID per gedung |
| `Kampus-Staf` | Dosen dan staf | 90 | |
| `Kampus-Tamu` | Tamu | 80 | |
| `Kampus-Asrama` | Penghuni asrama Batam | 150 | |
| `Kampus-Asrama-Putra` | Penghuni asrama putra Tanjungpinang | 150 | |
| `Kampus-Asrama-Putri` | Penghuni asrama putri Tanjungpinang | 151 | |

Di WLC 3504 asli, satu SSID `Kampus-Mahasiswa` dan satu `Kampus-Asrama` bisa di-override per AP Group. PT 9.0.1 mengunci interface per WLAN, jadi SSID dipecah per gedung/putra-putri.

Di PT 9.0.1, AP Group tetap dipakai untuk memilih WLAN per grup; yang tidak didukung adalah override interface. Berpindah gedung berarti mendapat IP baru. Itu diterima karena mahasiswa jarang berpindah gedung saat sesi panjang.

## VLAN 95: manajemen AP (desain produksi)

- Kampus Batam: `10.30.95.0/24`. Kampus Tanjungpinang: `10.31.95.0/24`.
- HSRP Active: Batam-Core-1. Alamat virtual `.1`, Batam-Core-1 `.2`, Batam-Core-2 `.3`.
- Produksi: pool DHCP `AP-UTAMA-VLAN95` di Batam-Core-2 membagikan `.10` sampai `.250`, dengan option 150 yang menunjuk WLC (`10.X.99.20`). Dengan paling banyak 72 AP, /24 cukup.
- Baseline PT: AP memakai static VLAN 99 (`10.30.99.101-.107` / `10.31.99.101-.108`), sehingga tidak ada pool AP. Client wireless memakai `WIFI-FLAT-VLAN99` `.150-.199`; pool lama `AP-CADANGAN-VLAN99` tidak dipakai lagi.
- ACL VLAN 95 hanya mengizinkan DHCP, CAPWAP UDP 5246 dan 5247 ke WLC, dan ICMP diagnostik. Tolak yang lain.
- VLAN 95 tidak butuh Internet, jadi tidak masuk ACL PAT dan tidak perlu route balik di Batam-Edge.
- Kalau VLAN 99 punya ACL, balasan ke VLAN 95 harus diizinkan.

## WLC dan trunk

WLC berada di gedung IT, terhubung ke Batam-Access-Rektorat-IT lewat trunk dengan native VLAN 99. Trunk ini membawa VLAN 80, 90, 99, dan semua VLAN Wi-Fi klien kampus itu.

| Kampus | VLAN di trunk WLC |
|---|---|
| Batam | 11, 21, 31, 41, 61, 80, 90, 99, 150 |
| Tanjungpinang | 11, 21, 31, 41, 61, 80, 90, 99, 150, 151 |

Trunk dari Batam-Access-Rektorat-IT ke core juga harus membawa VLAN yang sama. Trunk access biasa (Batam-Access-FTIM dan seterusnya) tidak membawa VLAN Wi-Fi klien.

## Kapasitas WLC

| Kampus | Klien puncak | Batas WLC 3504 | Pemakaian | Keputusan |
|---|---:|---:|---:|---|
| Batam | 2.850 | 3.000 | 95% | Butuh WLC kedua (HA) atau model lebih besar |
| Tanjungpinang | 2.490 | 3.000 | 83% | Satu WLC cukup |

WLC HA tidak disimulasikan. Kalau WLC gagal, seluruh Wi-Fi di kampus itu hilang. Ini dicatat di SPOF register.

## Risiko yang harus diuji paling awal

1. **AP join lintas VLAN.** AP di VLAN 95 harus bergabung ke WLC di VLAN 99 lewat jalur Layer 3 dengan option 150. Ini belum tentu berjalan di Packet Tracer. Uji paling awal. Kalau gagal, AP dikembalikan ke VLAN 99, pool diperluas menjadi `.100`–`.199`, dan dicatat sebagai limitasi.
2. **Static NAT DMZ.** Batam-Edge harus meneruskan HTTPS dari luar ke server DMZ. PT 9.0.1 menolak bentuk `interface`; bentuk alamat global eksplisit `ip nat inside source static tcp 10.30.71.10 443 203.0.113.2 443` diterima dan tampil di `show ip nat translations`. Uji HTTPS end-to-end dari Internet-Simulasi terverifikasi live PT 9.0.1: `https://203.0.113.2` menampilkan halaman portal DMZ.

## Keputusan desain

**Apa:** AP dicolok langsung ke switch gedung, tanpa switch anak.
**Kenapa:** switch bertingkat menambah titik gagal, membuat uplink padat, dan menyulitkan PoE.
**Risikonya:** jumlah port switch gedung harus cukup; kalau kurang, tambah anggota stack.

**Apa:** AP punya VLAN sendiri, yaitu VLAN 95.
**Kenapa:** AP banyak dan tersebar di area publik; jangan dicampur dengan switch dan Batam-PC-Pengelola-Jaringan di VLAN 99.
**Risikonya:** AP harus bergabung lintas VLAN ke WLC; ini risiko utama di Packet Tracer.

**Apa:** VLAN Wi-Fi klien tidak ditulis di switch access.
**Kenapa:** di mode local, trafik klien baru keluar dari WLC menuju core.
**Risikonya:** trunk WLC dan trunk Batam-Access-Rektorat-IT harus membawa semua VLAN klien; kalau ada yang lupa, klien tidak dapat IP.
