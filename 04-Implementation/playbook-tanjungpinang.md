# 3TIMA Campus Network — Device Configuration Playbook (Kampus Tanjungpinang)

> **Singkatan:** WLC = Wireless LAN Controller (pengendali Wi-Fi); VLAN = Virtual Local Area Network; ACL = Access Control List (daftar kendali akses); DHCP = Dynamic Host Configuration Protocol; DNS = Domain Name System; HSRP = Hot Standby Router Protocol; DMZ = Demilitarized Zone (zona terisolasi); PoE = Power over Ethernet; PLC = Programmable Logic Controller; SSID = Service Set Identifier (nama Wi-Fi).

**Konfigurasi CLI lengkap per device + panduan GUI untuk Cisco Packet Tracer**

| Item | Nilai |
|---|---|
| Project | SRWE Final Project - Class A |
| Skenario | 3TIMA Campus Network |
| Versi | 1.8 |
| Tanggal | 11 Desember 2026 |
| Status | Panduan build dan GUI Kampus Tanjungpinang. Konfigurasi final per device ada di `cli-tanjungpinang.md`; bagian yang belum diuji berstatus Planned |

---

> **Sumber konfigurasi.** Dokumen ini menjelaskan urutan build, langkah GUI, dan verifikasi Kampus Tanjungpinang. Blok CLI final ada di `cli-tanjungpinang.md`. Kalau blok di playbook berbeda dengan CLI, CLI yang dipakai.
>
> Kampus Tanjungpinang (`10.31.x.x`) adalah kampus mandiri dengan core, edge, ISP, dan WLC sendiri. Internet Kampus Tanjungpinang keluar lewat Tanjungpinang-ISP ke Batam-ISP Kampus Batam. Tidak ada akses privat `10.30.x.x` ↔ `10.31.x.x`; yang disambungkan hanya jalur internet.

## Daftar Isi

1. [Cara Memakai Dokumen Ini](#1-cara-memakai-dokumen-ini)
2. [Peta Device: CLI vs GUI](#2-peta-device-cli-vs-gui)
3. [Ringkasan Addressing](#3-ringkasan-addressing)
4. [Blok Bersama (dipakai banyak device)](#4-blok-bersama)
5. [Tanjungpinang-Core-1](#5-tanjungpinang-core-1)
6. [Tanjungpinang-Core-2](#6-tanjungpinang-core-2)
7. [Tanjungpinang-Access-FKP + tambahan Tanjungpinang-Access-FPP/Tanjungpinang-Access-FAPP/Tanjungpinang-Access-FKBM](#7-tanjungpinang-access-fkp--tambahan-tanjungpinang-access-fpptanjungpinang-access-fapptanjungpinang-access-fkbm)
8. [Tanjungpinang-Access-Rektorat-IT](#8-tanjungpinang-access-rektorat-it)
9. [Tanjungpinang-Edge](#9-tanjungpinang-edge)
10. [Tanjungpinang-ISP](#10-tanjungpinang-isp)
11. [Server-PT: Tanjungpinang-Server-DHCP-DNS, Tanjungpinang-Server-Web-Portal (GUI)](#11-server-pt-gui)
12. [Tanjungpinang-WLC 3504 + AP 3702i (GUI)](#12-tanjungpinang-wlc-3504--ap-3702i-gui)
13. [Endpoint: PC & Laptop (GUI)](#13-endpoint-pc--laptop-gui)
14. [Verifikasi](#14-verifikasi)
15. [Log Limitasi PT](#15-log-limitasi-pt)
16. [Urutan Build (Tahap 1-12)](#16-urutan-build-tahap-1-12)
17. [Inter-Campus Link ke Kampus Batam](#17-inter-campus-link-ke-kampus-batam-tanjungpinang-isp-ke-batam-isp)
18. [Perluasan Kampus Tanjungpinang: Tanjungpinang-Access-Asrama dan Tanjungpinang-Access-Stasiun-Laut](#18-perluasan-kampus-tanjungpinang-tanjungpinang-access-asrama-dan-tanjungpinang-access-stasiun-laut)
19. [Tahap 11 dan 12 (perluasan Batam dan Tanjungpinang)](#19-tahap-11-dan-12-perluasan-batam-dan-tanjungpinang)

---

## 1. Cara Memakai Dokumen Ini

- Buka tab **CLI** di tiap router/switch (atau **Config → CLI**), lalu paste per blok. Masuk dulu dengan `enable` → `configure terminal`.
- Setiap device punya **urutan paste** di bagian atasnya. Ikuti urutannya persis.
- **ACL dan pembatasan VTY sengaja dipisah** ke blok "Tahap 9 (kebijakan akses)" dan dipasang **paling akhir**. Kalau ACL dipasang terlalu awal, kamu tidak bisa membedakan masalah konektivitas dengan masalah policy.
- Blok per device dipaste **berurutan dalam satu sesi config mode**. Hanya Batasi remote login hanya dari PC pengelola jaringan yang menutup dengan `end` + `write memory`. Pengecualian: Ganti template memori switch untuk IPv6 punya sesi sendiri karena butuh `reload`.
- Simpan file `.pkt` di tiap akhir fase (lihat bagian 16).
- **Tanjungpinang-Core-1/Tanjungpinang-Core-2 wajib ganti template SDM dulu** (Ganti template memori switch untuk IPv6 di bagian 4, butuh `reload`). Template bawaan `desktop default` menolak semua konfigurasi IPv6. Access switch 2960 tidak perlu.
- Fitur yang **ditolak PT** (misalnya DHCP snooping di sebagian image 2960) **jangan diklaim berhasil**. Catat di bagian 15. Untuk IPv6 di core, pastikan dulu SDM sudah dual sebelum menyimpulkan fitur tidak didukung.
- Password `class` hanya untuk lab. Jangan dipakai di jaringan sungguhan.
- Model yang diasumsikan: Tanjungpinang-Core-1/Tanjungpinang-Core-2 = **3560-24PS**, Tanjungpinang-Access-* = **2960-24TT**, Tanjungpinang-Edge dan Tanjungpinang-ISP = **2911**.

> Kalau PT menolak sebuah perintah, jangan langsung menyimpulkan salah ketik. Cek dulu apakah itu fitur yang tidak didukung (bagian 15), atau prasyaratnya belum aktif (contoh: SDM template untuk IPv6).

---

## 2. Peta Device: CLI vs GUI

| Device | Model PT | Cara konfigurasi |
|---|---|---|
| Tanjungpinang-Core-1, Tanjungpinang-Core-2 | Cisco 3560-24PS | CLI |
| Tanjungpinang-Access-FKP, Tanjungpinang-Access-FPP, Tanjungpinang-Access-FAPP, Tanjungpinang-Access-FKBM, Tanjungpinang-Access-Rektorat-IT, Tanjungpinang-Access-Asrama, Tanjungpinang-Access-Stasiun-Laut | Cisco 2960-24TT | CLI |
| Tanjungpinang-Edge, Tanjungpinang-ISP | Cisco 2911 | CLI |
| Tanjungpinang-Server-DHCP-DNS, Tanjungpinang-Server-Web-Portal (Internet-Simulasi ada di Kampus Batam) | Server-PT | GUI saja (Desktop + Services) |
| Tanjungpinang-WLC | Cisco WLC 3504 | GUI saja (browser HTTPS dari Tanjungpinang-PC-Pengelola-Jaringan) |
| APs (72 secara desain, 8 di PT) | Cisco 3702i Aironet Lightweight AP | GUI saja (join via DHCP option 150) |
| Tanjungpinang-PC-FKP, Tanjungpinang-PC-FPP, Tanjungpinang-PC-FAPP, Tanjungpinang-PC-FKBM, Tanjungpinang-PC-Administrasi-Kampus, Tanjungpinang-PC-Perpustakaan, Tanjungpinang-PC-Pengelola-Jaringan, Tanjungpinang-Sensor-Stasiun-Laut | PC-PT | GUI saja (Desktop) |
| Tanjungpinang-Laptop-Staf, Tanjungpinang-Laptop-Tamu, Tanjungpinang-Laptop-Asrama | Laptop-PT | GUI saja (Desktop + Config) |

---

## 3. Ringkasan Addressing

### VLAN dan HSRP

| VLAN | Nama | Subnet | HSRP Active |
|---:|---|---|---|
| 10 | KABEL-FKP | 10.31.10.0/24 | Tanjungpinang-Core-1 |
| 20 | KABEL-FPP | 10.31.20.0/24 | Tanjungpinang-Core-2 |
| 30 | KABEL-FAPP | 10.31.30.0/24 | Tanjungpinang-Core-1 |
| 40 | KABEL-FKBM | 10.31.40.0/24 | Tanjungpinang-Core-2 |
| 50 | KABEL-ADMINISTRASI | 10.31.50.0/24 | Tanjungpinang-Core-1 |
| 60 | KABEL-PERPUSTAKAAN | 10.31.60.0/24 | Tanjungpinang-Core-2 |
| 70 | SERVER-INTERNAL | 10.31.70.0/24 | Tanjungpinang-Core-1 |
| 80 | WIFI-TAMU | 10.31.80.0/23 | Tanjungpinang-Core-2 |
| 90 | WIFI-STAF | 10.31.90.0/23 | Tanjungpinang-Core-1 |
| 95 | MANAJEMEN-AP | 10.31.95.0/24 | Tanjungpinang-Core-1 |
| 99 | MANAJEMEN-PERANGKAT | 10.31.99.0/24 | Tanjungpinang-Core-2 |
| 11 | WIFI-MAHASISWA-FTIM | 10.31.128.0/22 | Tanjungpinang-Core-1 |
| 21 | WIFI-MAHASISWA-FTDS | 10.31.132.0/22 | Tanjungpinang-Core-2 |
| 31 | WIFI-MAHASISWA-FMPL | 10.31.136.0/22 | Tanjungpinang-Core-1 |
| 41 | WIFI-MAHASISWA-FBPI | 10.31.140.0/22 | Tanjungpinang-Core-2 |
| 61 | WIFI-PERPUSTAKAAN | 10.31.144.0/23 | Tanjungpinang-Core-2 |
| 115 | STASIUN-LAUT | 10.31.115.0/24 | Tanjungpinang-Core-1 |
| 150 | WIFI-ASRAMA-PUTRA | 10.31.148.0/22 | Tanjungpinang-Core-2 |
| 151 | WIFI-ASRAMA-PUTRI | 10.31.152.0/22 | Tanjungpinang-Core-1 |
| 100 | TRANSIT-INTI | 10.31.100.8/30 | tanpa HSRP |
| 998 | TIDAK-DIPAKAI | port tidak dipakai | - |
| 999 | NATIVE-TRUNK | native VLAN trunk | - |

Wi-Fi client VLANs (11, 21, 31, 41, 61, 150, 151) tidak ditulis di switch access biasa. Baseline PT: port AP access VLAN 99; produksi: access VLAN 95. VLAN klien produksi hanya lewat trunk WLC ke core.

### Link routed dan alamat penting

| Link | Subnet | Alamat |
|---|---|---|
| Tanjungpinang-Core-1 F0/24 ↔ Tanjungpinang-Edge G0/0 | 10.31.100.0/30 | CORE `.1`, EDGE `.2` |
| Tanjungpinang-Core-2 F0/24 ↔ Tanjungpinang-Edge G0/1 | 10.31.100.4/30 | CORE `.5`, EDGE `.6` |
| Tanjungpinang-Edge G0/2 ↔ Tanjungpinang-ISP G0/0 | 203.0.113.4/30 | Tanjungpinang-ISP `.5`, Tanjungpinang-Edge `.6` |
| Tanjungpinang-ISP G0/1 ↔ Batam-ISP G0/2 (Kampus Batam) | 203.0.113.8/30 | Batam-ISP `.9`, Tanjungpinang-ISP `.10` |

| Device | IP management Kampus Tanjungpinang |
|---|---|
| Tanjungpinang-Access-FKP / Tanjungpinang-Access-FPP / Tanjungpinang-Access-FAPP / Tanjungpinang-Access-FKBM | 10.31.99.10 / .11 / .12 / .13 |
| Tanjungpinang-Access-Rektorat-IT | 10.31.99.14 |
| Tanjungpinang-Access-Asrama / Tanjungpinang-Access-Stasiun-Laut | 10.31.99.15 / .16 |
| Tanjungpinang-WLC | 10.31.99.20 |
| Tanjungpinang-PC-Pengelola-Jaringan | 10.31.99.30 |
| AP (PT static VLAN 99 / produksi DHCP `AP-UTAMA-VLAN95`) | 10.31.99.101-.108 (PT) / 10.31.95.10-.250 (produksi) |
| Tanjungpinang-Server-DHCP-DNS / Tanjungpinang-Server-Web-Portal | 10.31.70.10 / 10.31.70.12 |
| Internet-Simulasi (milik Kampus Batam) | 198.51.100.10 |

### Prefix IPv6 (SLAAC)

Campus prefix `2001:DB8:3001::/48`. Setiap VLAN memakai `/64`. DHCPv6 tidak dipakai (limitasi limitasi DHCPv6 tidak didukung). IPv6 tidak memakai HSRP; pengirim RA adalah core yang HSRP-Active. Hanya VLAN 10-60 yang punya IPv6; VLAN tambahan IPv4 saja.

| VLAN | Nama | Prefix IPv6 | Pengirim RA | Status |
|---:|---|---|---|---|
| 10 | KABEL-FKP | `2001:DB8:3001:10::/64` | Tanjungpinang-Core-1 | Implemented, verifikasi klien tertunda |
| 20 | KABEL-FPP | `2001:DB8:3001:20::/64` | Tanjungpinang-Core-2 | Implemented, verifikasi klien tertunda |
| 30 | KABEL-FAPP | `2001:DB8:3001:30::/64` | Tanjungpinang-Core-1 | Planned |
| 40 | KABEL-FKBM | `2001:DB8:3001:40::/64` | Tanjungpinang-Core-2 | Planned |
| 50 | KABEL-ADMINISTRASI | `2001:DB8:3001:50::/64` | Tanjungpinang-Core-1 | Planned |
| 60 | KABEL-PERPUSTAKAAN | `2001:DB8:3001:60::/64` | Tanjungpinang-Core-2 | Planned |

VLAN 70, 80, 90, 99 dan semua VLAN tambahan tidak punya IPv6.

---:|---|---|---|---|---|---|
| 10 | KABEL-FKP | `2001:DB8:3001:10::/64` | `::1` | `::2` | Tanjungpinang-Core-1 | Implemented (verifikasi klien tertunda) |
| 20 | KABEL-FPP | `2001:DB8:3001:20::/64` | `::1` | `::2` | Tanjungpinang-Core-2 | Implemented (verifikasi klien tertunda) |
| 30 | KABEL-FAPP | `2001:DB8:3001:30::/64` | `::1` | `::2` | Tanjungpinang-Core-1 | **Planned** |
| 40 | KABEL-FKBM | `2001:DB8:3001:40::/64` | `::1` | `::2` | Tanjungpinang-Core-2 | **Planned** |
| 50 | KABEL-ADMINISTRASI | `2001:DB8:3001:50::/64` | `::1` | `::2` | Tanjungpinang-Core-1 | **Planned** |
| 60 | KABEL-PERPUSTAKAAN | `2001:DB8:3001:60::/64` | `::1` | `::2` | Tanjungpinang-Core-2 | **Planned** |

VLAN 70, 80, 90, 99 hanya prefix cadangan di `ipv6-plan.md` (belum ada konfigurasi). VLAN 100, 998, 999 tanpa IPv6. Status **Planned** diubah jadi **Implemented** hanya setelah konfigurasi diterima dan klien terbukti dapat alamat SLAAC.

---

## 4. Blok Bersama

Blok-blok ini dipakai berulang oleh beberapa device. Ganti `<DEVICE>` dengan hostname-nya.

### Ganti template memori switch untuk IPv6 — SDM template (hanya Tanjungpinang-Core-1 dan Tanjungpinang-Core-2, Tahap 2 (konfigurasi dasar))

3560-24PS di PT memakai template `desktop default`, yang **tidak** mengalokasikan sumber daya IPv6. Akibatnya `ipv6 unicast-routing`, alamat IPv6 SVI, dan perintah IPv6 lain ditolak. Ganti template sekali per core, **sebelum** Pengaturan dasar switch pada device baru.

```text
show sdm prefer
sdm prefer ?
```

```text
enable
configure terminal
sdm prefer dual-ipv4-and-ipv6 default
end
write memory
```

Lalu ketik `reload` dan Enter untuk konfirmasi. Setelah booting:

```text
show sdm prefer
configure terminal
ipv6 unicast-routing
end
```

Yang diharapkan: `show sdm prefer` menampilkan `dual-ipv4-and-ipv6 default`, dan `ipv6 unicast-routing` diterima tanpa `% Invalid input`.

> Kalau `default` ditolak, pilih varian berawalan `dual-ipv4-and-ipv6` dari output `sdm prefer ?`. Kalau `ipv6 unicast-routing` masih ditolak setelah reload, baru catat sebagai limitasi (bagian 15).
>
> Core yang sudah punya konfigurasi dan sudah `write memory` aman di-reload. Kalau belum disimpan, simpan dulu.

### Pengaturan dasar switch — Baseline SWITCH (semua core + access)

```text
hostname <DEVICE>
no ip domain-lookup
ip domain-name 3tima.test
service password-encryption
service timestamps debug datetime msec
service timestamps log datetime msec
enable secret class
username admin privilege 15 secret class
banner motd # 3TIMA Campus - Authorized Access Only #

line con 0
 exec-timeout 5 0
 logging synchronous
 login local
line vty 0 4
 exec-timeout 5 0
 login local
 transport input ssh
line vty 5 15
 exec-timeout 5 0
 login local
 transport input ssh
exit

crypto key generate rsa general-keys modulus 1024
ip ssh version 2

vtp mode transparent
spanning-tree mode rapid-pvst
```

> `crypto key generate` butuh hostname dan `ip domain-name` sudah terisi, jadi urutannya jangan diubah. PT membatasi modulus 1024. Produksi sebaiknya ≥ 2048.

### Pengaturan dasar router — Baseline ROUTER (Tanjungpinang-Edge)

Sama seperti Pengaturan dasar switch, tetapi **tanpa** dua baris terakhir (`vtp mode transparent` dan `spanning-tree mode rapid-pvst`).

### Batasi remote login hanya dari PC pengelola jaringan — Pembatasan VTY (Tahap 9 (kebijakan akses), dipasang paling akhir)

Hanya **Tanjungpinang-PC-Pengelola-Jaringan (10.31.99.30)** yang boleh SSH. Pasang di semua IOS device Kampus Tanjungpinang kecuali Tanjungpinang-ISP.

```text
ip access-list standard ACL-AKSES-REMOTE-ADMIN
 permit host 10.31.99.30
line vty 0 4
 access-class ACL-AKSES-REMOTE-ADMIN in
line vty 5 15
 access-class ACL-AKSES-REMOTE-ADMIN in
end
write memory
```

### Aturan akses antar-jaringan (ACL IPv4) — Policy ACL di kedua core (Tahap 9 (kebijakan akses), identik di Tanjungpinang-Core-1 dan Tanjungpinang-Core-2)

Nama dan isi ACL **harus sama persis** di kedua core. Itu bagian dari requirement.

```text
ip access-list extended ACL-FAKULTAS-MASUK
 permit udp any eq 68 any eq 67
 permit icmp any any echo-reply
 permit icmp any 10.31.10.0 0.0.0.255
 permit icmp any 10.31.20.0 0.0.0.255
 permit icmp any 10.31.30.0 0.0.0.255
 permit icmp any 10.31.40.0 0.0.0.255
 permit icmp any 10.31.60.0 0.0.0.255
 permit icmp any 10.31.90.0 0.0.1.255
 permit udp any host 10.31.70.10 eq 53
 permit tcp any host 10.31.70.12 eq 443
 permit icmp any 10.31.70.0 0.0.0.255
 deny   ip any 10.31.10.0 0.0.0.255
 deny   ip any 10.31.20.0 0.0.0.255
 deny   ip any 10.31.30.0 0.0.0.255
 deny   ip any 10.31.40.0 0.0.0.255
 deny   ip any 10.31.50.0 0.0.0.255
 deny   ip any 10.31.60.0 0.0.0.255
 deny   ip any 10.31.70.0 0.0.0.255
 deny   ip any 10.31.80.0 0.0.1.255
 deny   ip any 10.31.90.0 0.0.1.255
 deny   ip any 10.31.99.0 0.0.0.255
 permit ip any any

ip access-list extended ACL-ADMINISTRASI-MASUK
 permit udp any eq 68 any eq 67
 permit icmp any any echo-reply
 permit icmp any 10.31.10.0 0.0.0.255
 permit icmp any 10.31.20.0 0.0.0.255
 permit icmp any 10.31.30.0 0.0.0.255
 permit icmp any 10.31.40.0 0.0.0.255
 permit icmp any 10.31.60.0 0.0.0.255
 permit icmp any 10.31.90.0 0.0.1.255
 permit udp any host 10.31.70.10 eq 53
 permit tcp any host 10.31.70.12 eq 443
 permit icmp any 10.31.70.0 0.0.0.255
 deny   ip any 10.31.10.0 0.0.0.255
 deny   ip any 10.31.20.0 0.0.0.255
 deny   ip any 10.31.30.0 0.0.0.255
 deny   ip any 10.31.40.0 0.0.0.255
 deny   ip any 10.31.60.0 0.0.0.255
 deny   ip any 10.31.70.0 0.0.0.255
 deny   ip any 10.31.80.0 0.0.1.255
 deny   ip any 10.31.90.0 0.0.1.255
 deny   ip any 10.31.99.0 0.0.0.255
 permit ip any any

ip access-list extended ACL-PERPUSTAKAAN-MASUK
 permit udp any eq 68 any eq 67
 permit icmp any any echo-reply
 permit icmp any 10.31.60.0 0.0.0.255
 permit udp any host 10.31.70.10 eq 53
 permit tcp any host 10.31.70.12 eq 443
 permit icmp any 10.31.70.0 0.0.0.255
 deny   ip any 10.31.0.0 0.0.255.255
 permit ip any any

ip access-list extended ACL-TAMU-MASUK
 permit udp any eq 68 any eq 67
 permit icmp any any echo-reply
 permit udp any host 10.31.70.10 eq 53
 permit tcp any host 10.31.70.12 eq 443
 deny   ip any 10.31.0.0 0.0.255.255
 permit ip any any

ip access-list extended ACL-STAF-MASUK
 permit udp any eq 68 any eq 67
 permit icmp any any echo-reply
 permit icmp any 10.31.10.0 0.0.0.255
 permit icmp any 10.31.20.0 0.0.0.255
 permit icmp any 10.31.30.0 0.0.0.255
 permit icmp any 10.31.40.0 0.0.0.255
 permit icmp any 10.31.60.0 0.0.0.255
 permit udp any host 10.31.70.10 eq 53
 permit tcp any host 10.31.70.12 eq 443
 permit icmp any 10.31.70.0 0.0.0.255
 deny   ip any 10.31.10.0 0.0.0.255
 deny   ip any 10.31.20.0 0.0.0.255
 deny   ip any 10.31.30.0 0.0.0.255
 deny   ip any 10.31.40.0 0.0.0.255
 deny   ip any 10.31.50.0 0.0.0.255
 deny   ip any 10.31.60.0 0.0.0.255
 deny   ip any 10.31.70.0 0.0.0.255
 deny   ip any 10.31.80.0 0.0.1.255
 deny   ip any 10.31.99.0 0.0.0.255
 permit ip any any

ip access-list extended ACL-MANAJEMEN-MASUK
 permit ip any any

! ---- Apply inbound on each client SVI ----
interface Vlan10
 ip access-group ACL-FAKULTAS-MASUK in
interface Vlan20
 ip access-group ACL-FAKULTAS-MASUK in
interface Vlan30
 ip access-group ACL-FAKULTAS-MASUK in
interface Vlan40
 ip access-group ACL-FAKULTAS-MASUK in
interface Vlan50
 ip access-group ACL-ADMINISTRASI-MASUK in
interface Vlan60
 ip access-group ACL-PERPUSTAKAAN-MASUK in
interface Vlan80
 ip access-group ACL-TAMU-MASUK in
interface Vlan90
 ip access-group ACL-STAF-MASUK in
interface Vlan99
 ip access-group ACL-MANAJEMEN-MASUK in
exit
```

> - ACL **tidak** dipasang di VLAN 70 (server farm) dan VLAN 100 (transit).
> - PT ACL **tidak stateful**, jadi `permit icmp any any echo-reply` wajib ada di setiap ACL. ACL Guest sengaja tidak memakai `established`.
> - **Antar-VLAN client hanya ICMP yang lolos.** `ACL-FAKULTAS-MASUK`, `ACL-ADMINISTRASI-MASUK`, dan `ACL-STAF-MASUK` memuat `deny ip` ke segmen client setelah baris `permit icmp`, sehingga TCP/UDP antar-VLAN client jatuh ke `deny`, sementara internet tetap lewat `permit ip any any` terakhir. Ini mengikuti policy matrix "ICMP only". Kalau matrix proyekmu mengizinkan semua trafik antar-VLAN client, hapus baris `deny ip any 10.31.x.0 ...` itu dari ketiga ACL di **kedua core** (isi tetap harus identik).
> - **IPv6 ACL ada di Aturan akses antar-jaringan (ACL IPv6) (validated), bukan di Aturan akses antar-jaringan (ACL IPv4).** Lihat Aturan akses antar-jaringan (ACL IPv6) di bawah.

### ACL yang hanya ada di CLI

Aturan akses antar-jaringan (ACL IPv4) di playbook adalah ACL dasar per-VLAN; versi final lengkap mengikuti CLI. Tabel ini hanya pointer, bukan salinan konfigurasi.

| Nama ACL | Dipasang di SVI/VLAN | Bagian CLI |
|---|---|---|
| `ACL-WIFI-MAHASISWA-MASUK` | VLAN 11, 21, 31, 41, 61 | `cli-tanjungpinang.md` bagian 1-2 (Tanjungpinang-Core-1/Tanjungpinang-Core-2), blok ACL global |
| `ACL-ASRAMA-MASUK` | VLAN 150, 151 | `cli-tanjungpinang.md` bagian 1-2 (Tanjungpinang-Core-1/Tanjungpinang-Core-2), blok ACL global |
| `ACL-AP-MASUK` | VLAN 95 | `cli-tanjungpinang.md` bagian 1-2 (Tanjungpinang-Core-1/Tanjungpinang-Core-2), blok ACL global |
| `ACL-STASIUN-LAUT-MASUK` | VLAN 115 | `cli-tanjungpinang.md` bagian 1-2 (Tanjungpinang-Core-1/Tanjungpinang-Core-2), blok ACL global |

> **HSRP 95:** ACL `ACL-AP-MASUK` harus mengizinkan HSRP (`permit udp any any eq 1985` dan `permit ip any 224.0.0.0 0.0.0.255`) sebelum `deny ip any any`. Tanpa itu kedua core tetap Active. **Live 2026-12-12:** VLAN 95 Tanjungpinang-Core-1 Active, Tanjungpinang-Core-2 Standby; STP VLAN 11 root Tanjungpinang-Core-1, VLAN 60 root Tanjungpinang-Core-2; Po1 LACP `SU/P`.

### Aturan akses antar-jaringan (ACL IPv6) — IPv6 ACL (validated, pasang di kedua core)

**Status: validated** di Tanjungpinang-Core-1 dan Tanjungpinang-Core-2. `ipv6 access-list` dan `ipv6 traffic-filter` diterima setelah Ganti template memori switch untuk IPv6 (SDM `dual-ipv4-and-ipv6`). Penolakan awal hanya karena template `desktop default`, bukan kurangnya dukungan ACL IPv6. Jalankan **hanya setelah** Ganti template memori switch untuk IPv6 dan bagian 5.4 / 6.4 berhasil. Isi identik di kedua core. Blok ini dipaste di config mode, sesudah Aturan akses antar-jaringan (ACL IPv4) dan sebelum Batasi remote login hanya dari PC pengelola jaringan.

```text
ipv6 access-list ACL-IPV6-KLIEN-MASUK
 permit icmp any any
 permit udp any eq 546 any eq 547
 deny ipv6 any any
exit
interface Vlan10
 ipv6 traffic-filter ACL-IPV6-KLIEN-MASUK in
exit
interface Vlan20
 ipv6 traffic-filter ACL-IPV6-KLIEN-MASUK in
exit
! ---- Ekspansi VLAN 30/40/50/60 (Planned, pasang hanya jika SVI IPv6 sudah ada) ----
interface Vlan30
 ipv6 traffic-filter ACL-IPV6-KLIEN-MASUK in
exit
interface Vlan40
 ipv6 traffic-filter ACL-IPV6-KLIEN-MASUK in
exit
interface Vlan50
 ipv6 traffic-filter ACL-IPV6-KLIEN-MASUK in
exit
interface Vlan60
 ipv6 traffic-filter ACL-IPV6-KLIEN-MASUK in
exit
```

> **Ekspansi VLAN 30–60 (Planned):** keputusan parity paritas keamanan IPv6: ACL yang sama dipasang inbound di SVI VLAN 30, 40, 50, 60 di **kedua core**. Terbukti berhasil hanya untuk VLAN 10/20. Untuk VLAN 30–60 lampirkan bukti baru setelah diterapkan. Kalau ada SVI yang menolak, catat limitasi di bagian 15 dan jangan klaim filtering aktif di VLAN itu. Kalau kamu memutuskan menunda parity, hapus empat blok `interface Vlan30`–`Vlan60` di atas dan catat penundaan di bagian 15.
>
> **Verifikasi setelah paste (kedua core):** `show ipv6 access-list`, `show ipv6 interface vlan 10`, `show ipv6 interface vlan 20` (dan `vlan 30` sampai `vlan 60` setelah ekspansi).
>
> `show ipv6 access-list` harus menampilkan `ACL-IPV6-KLIEN-MASUK` beserta tiga baris (`permit icmp`, `permit udp eq 546 ... eq 547`, `deny ipv6`). `show ipv6 interface vlan 10` dan `vlan 20` harus menampilkan `Inbound access list ACL-IPV6-KLIEN-MASUK`. Kalau filter tidak muncul di salah satu SVI, ulangi `ipv6 traffic-filter ACL-IPV6-KLIEN-MASUK in` di SVI tersebut.
>
> **Efek ACL:** klien hanya diizinkan ICMPv6 (termasuk ND, RS/RA, echo) dan DHCPv6. Trafik IPv6 lain (TCP/UDP ke server, DNS over IPv6) ditolak. Ini konsisten dengan desain: IPv6 dipakai untuk addressing (SLAAC) dan uji reachability, sementara DNS/aplikasi tetap via IPv4. Baris `permit udp any eq 546 any eq 547` dipertahankan sebagai placeholder bila DHCPv6 suatu saat didukung image PT.
>
> **Bukti limitasi IPv6 ACL awalnya ditolak template desktop default / paritas keamanan IPv6:** simpan output ketiga perintah di atas dari Tanjungpinang-Core-1 dan Tanjungpinang-Core-2 sebagai lampiran. Jangan klaim filtering aktif tanpa bukti ini.
>
> **Versi tambahan VLAN 30–60:** blok paste terpisah (SVI + filter, per core) ada di **Perluasan IPv6 untuk VLAN fakultas 3 sampai 6** pada bagian 5.4 (Tanjungpinang-Core-1) dan 6.4 (Tanjungpinang-Core-2).

---

> **Konfigurasi final per device ada di file CLI.** Bagian 5-10 menjelaskan urutan build dan verifikasi. Blok konfigurasi final ada di `cli-batam.md` (Kampus Batam) dan `cli-tanjungpinang.md` (Kampus Tanjungpinang); kalau ada perbedaan, CLI yang dipakai.

## 5. Tanjungpinang-Core-1

**Urutan paste:** Ganti template memori switch untuk IPv6 (SDM + `reload`) → Pengaturan dasar switch (`hostname Tanjungpinang-Core-1`) → 5.1 → 5.2 → 5.3 → 5.4 (Fase IPv6) → Aturan akses antar-jaringan (ACL IPv4) → Aturan akses antar-jaringan (ACL IPv6) → Batasi remote login hanya dari PC pengelola jaringan → `write memory`

### 5.1 VLAN database dan Layer 2 (Tahap 3 (Layer 2))

```text
ip routing

vlan 10
 name KABEL-FKP
vlan 20
 name KABEL-FPP
vlan 30
 name KABEL-FAPP
vlan 40
 name KABEL-FKBM
vlan 50
 name KABEL-ADMINISTRASI
vlan 60
 name KABEL-PERPUSTAKAAN
vlan 70
 name SERVER-INTERNAL
vlan 80
 name WIFI-TAMU
vlan 90
 name WIFI-STAF
vlan 99
 name MANAJEMEN-PERANGKAT
vlan 100
 name TRANSIT-INTI
vlan 998
 name TIDAK-DIPAKAI
vlan 999
 name NATIVE-TRUNK
exit

! ---- Core-to-Core LACP (satu-satunya link yang membawa VLAN 100) ----
interface range GigabitEthernet0/1 - 2
 description LACP member to Tanjungpinang-Core-2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10-99,100,115,150,151
 switchport nonegotiate
 channel-group 1 mode active
 no shutdown

interface Port-channel1
 description Core-to-Core EtherChannel (carries VLAN 100)
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10-99,100,115,150,151
 switchport nonegotiate

! ---- Trunk ke access switch (VLAN 100 TIDAK diizinkan) + Root Guard ----
interface FastEthernet0/1
 description Trunk to Tanjungpinang-Access-FKP G0/1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10,95,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
interface FastEthernet0/2
 description Trunk to Tanjungpinang-Access-FPP G0/1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 20,95,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
interface FastEthernet0/3
 description Trunk to Tanjungpinang-Access-FAPP G0/1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 30,95,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
interface FastEthernet0/4
 description Trunk to Tanjungpinang-Access-FKBM G0/1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 40,95,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
interface FastEthernet0/5
 description Trunk to Tanjungpinang-Access-Rektorat-IT G0/1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 50,60,70,80,90,95,99,11,21,31,41,61,150,151
 switchport nonegotiate
 spanning-tree guard root
 no shutdown

! ---- Port tidak dipakai ----
interface range FastEthernet0/8 - 23
 switchport mode access
 switchport access vlan 998
 shutdown

! ---- STP root: primary untuk VLAN 10,30,50,70,90 ----
spanning-tree vlan 10,30,50,70,90,999 root primary
spanning-tree vlan 20,40,60,80,99 root secondary
```

> Setelah ini jalankan `show etherchannel summary` dan `show etherchannel port-channel`. Po1 harus berstatus **SU** dengan Gi0/1 dan Gi0/2 berstatus **P**. Status live 2026-12-12: Po1 **SU** dengan Gi0/1 dan Gi0/2 **P** (LACP `mode active`). `show lacp neighbor` tidak didukung PT 9.0.1; verifikasi memakai `show etherchannel summary`. Lihat T1 untuk recovery.

### 5.2 Layer 3: SVI, HSRP, routed port, routing (Tahap 4 (Layer 3) dan E)

```text
! ---- Active: VLAN 10, 30, 50, 70, 90 (priority 110) ----
interface Vlan10
 description KABEL-FKP - HSRP active
 ip address 10.31.10.2 255.255.255.0
 standby 10 ip 10.31.10.1
 standby 10 priority 110
 standby 10 preempt
 ip helper-address 10.31.70.10
 no shutdown
interface Vlan30
 description KABEL-FAPP - HSRP active
 ip address 10.31.30.2 255.255.255.0
 standby 30 ip 10.31.30.1
 standby 30 priority 110
 standby 30 preempt
 ip helper-address 10.31.70.10
 no shutdown
interface Vlan50
 description KABEL-ADMINISTRASI - HSRP active
 ip address 10.31.50.2 255.255.255.0
 standby 50 ip 10.31.50.1
 standby 50 priority 110
 standby 50 preempt
 ip helper-address 10.31.70.10
 no shutdown
interface Vlan70
 description SERVER-INTERNAL - HSRP active (no helper)
 ip address 10.31.70.2 255.255.255.0
 standby 70 ip 10.31.70.1
 standby 70 priority 110
 standby 70 preempt
 no shutdown
interface Vlan90
 description WIFI-STAF - HSRP active
 ip address 10.31.90.2 255.255.254.0
 standby 90 ip 10.31.90.1
 standby 90 priority 110
 standby 90 preempt
 ip helper-address 10.31.70.10
 no shutdown

! ---- Standby: VLAN 20, 40, 60, 80, 99 (priority 100) ----
interface Vlan20
 description KABEL-FPP - HSRP standby
 ip address 10.31.20.2 255.255.255.0
 standby 20 ip 10.31.20.1
 standby 20 priority 100
 standby 20 preempt
 ip helper-address 10.31.70.10
 no shutdown
interface Vlan40
 description KABEL-FKBM - HSRP standby
 ip address 10.31.40.2 255.255.255.0
 standby 40 ip 10.31.40.1
 standby 40 priority 100
 standby 40 preempt
 ip helper-address 10.31.70.10
 no shutdown
interface Vlan60
 description KABEL-PERPUSTAKAAN - HSRP standby
 ip address 10.31.60.2 255.255.255.0
 standby 60 ip 10.31.60.1
 standby 60 priority 100
 standby 60 preempt
 ip helper-address 10.31.70.10
 no shutdown
interface Vlan80
 description WIFI-TAMU - HSRP standby
 ip address 10.31.80.2 255.255.254.0
 standby 80 ip 10.31.80.1
 standby 80 priority 100
 standby 80 preempt
 ip helper-address 10.31.70.10
 no shutdown
interface Vlan99
 description MANAJEMEN-PERANGKAT - HSRP standby (no helper)
 ip address 10.31.99.2 255.255.255.0
 standby 99 ip 10.31.99.1
 standby 99 priority 100
 standby 99 preempt
 no shutdown

! ---- VLAN 100 transit: tanpa HSRP, tanpa ACL, tanpa helper ----
interface Vlan100
 description TRANSIT-INTI - floating default next-hop (Po1 only)
 ip address 10.31.100.9 255.255.255.252
 no shutdown

! ---- Routed link ke Tanjungpinang-Edge ----
interface FastEthernet0/24
 description Routed link to Tanjungpinang-Edge G0/0
 no switchport
 ip address 10.31.100.1 255.255.255.252
 no shutdown

! ---- Default route: utama via EDGE, cadangan via SVI 100 Tanjungpinang-Core-2 ----
ip route 0.0.0.0 0.0.0.0 10.31.100.2
ip route 0.0.0.0 0.0.0.0 10.31.100.10 10
```

> **SVI tambahan:** SVI/HSRP VLAN 61, 115, 150, dan 151 ada di CLI `cli-tanjungpinang.md` bagian 1 (Tanjungpinang-Core-1) dan bagian 2 (Tanjungpinang-Core-2). Playbook tidak menyalin blok itu; CLI yang dipakai.

### 5.3 Verifikasi cepat sebelum lanjut

```text
show standby brief
show ip interface brief
show ip route
```

### 5.4 IPv6 (Tahap 7 (IPv6))

**Prasyarat:** Ganti template memori switch untuk IPv6 sudah aktif (`show sdm prefer` = `dual-ipv4-and-ipv6`). Tanjungpinang-Core-1 mengirim RA untuk **VLAN 10, 30, dan 50** (SLAAC). RA untuk VLAN 20, 40, dan 60 di-suppress. VLAN 30–60 berstatus **Planned**: paste setelah VLAN 10/20 lulus uji.

```text
ipv6 unicast-routing

interface Vlan10
 ipv6 address 2001:DB8:3001:10::1/64
exit
interface Vlan20
 ipv6 address 2001:DB8:3001:20::1/64
 ipv6 nd ra suppress
exit

! ---- Ekspansi SLAAC VLAN 30/40/50/60 (Planned) ----
interface Vlan30
 ipv6 address 2001:DB8:3001:30::1/64
exit
interface Vlan40
 ipv6 address 2001:DB8:3001:40::1/64
 ipv6 nd ra suppress
exit
interface Vlan50
 ipv6 address 2001:DB8:3001:50::1/64
exit
interface Vlan60
 ipv6 address 2001:DB8:3001:60::1/64
 ipv6 nd ra suppress
exit
```

> Kalau `ipv6 unicast-routing` ditolak, cek `show sdm prefer` dulu. Kalau `ipv6 nd ra suppress` ditolak, coba `ipv6 nd suppress-ra` (sintaks image IOS yang lebih lama). Kalau masih gagal setelah SDM dual, catat sebagai limitasi limitasi DHCPv6 tidak didukung.
>
> **Status di lab:** SDM dual dan `ipv6 unicast-routing` sudah diterima di Tanjungpinang-Core-1. Alamat IPv6 SVI VLAN 10/20 **belum diuji ulang**. SVI VLAN 30–60 **belum diterapkan** (Planned). Cek dengan `show ipv6 interface brief`.

**Perluasan IPv6 untuk VLAN fakultas 3 sampai 6 — Delta IPv6 khusus VLAN 30, 40, 50, 60 (Tanjungpinang-Core-1, siap paste)**

Blok ini hanya menyentuh **VLAN 30, 40, 50, 60**. VLAN 10/20 (sudah terpasang) dan VLAN 70, 80, 90, 99 tidak disentuh. Tidak ada perubahan IPv4, HSRP, STP, EtherChannel, maupun ACL IPv4. Baris di bawah sama persis dengan ekspansi VLAN 30–60 di Konfigurasi IPv6 dan Perluasan IPv6 VLAN fakultas 3 sampai 6 Tanjungpinang-Core-1, hanya dipisah supaya bisa dipaste sendiri. Kalau Konfigurasi IPv6/3 versi lengkap sudah dipaste, mengulang blok ini aman (alamat dan filter yang sama hanya ditimpa).

Tanjungpinang-Core-1 mengirim RA untuk VLAN 30, 50. RA untuk VLAN 40, 60 di-suppress. Pola ini **sengaja kebalikan** dari Tanjungpinang-Core-2: IPv6 tidak memakai HSRP, jadi hanya satu core yang jadi pengirim RA per VLAN.

| VLAN | Alamat SVI | RA | Filter |
|---:|---|---|---|
| 30 | `2001:DB8:3001:30::1/64` | aktif (mengirim RA) | `ACL-IPV6-KLIEN-MASUK` inbound |
| 40 | `2001:DB8:3001:40::1/64` | `ipv6 nd ra suppress` | `ACL-IPV6-KLIEN-MASUK` inbound |
| 50 | `2001:DB8:3001:50::1/64` | aktif (mengirim RA) | `ACL-IPV6-KLIEN-MASUK` inbound |
| 60 | `2001:DB8:3001:60::1/64` | `ipv6 nd ra suppress` | `ACL-IPV6-KLIEN-MASUK` inbound |

*Langkah 1 — cek prasyarat (mode exec):*

```text
show sdm prefer
show ipv6 access-list ACL-IPV6-KLIEN-MASUK
show standby brief
```

Yang diharapkan: SDM `dual-ipv4-and-ipv6`. `ACL-IPV6-KLIEN-MASUK` sudah ada dengan tiga baris (`permit icmp any any`, `permit udp any eq 546 any eq 547`, `deny ipv6 any any`). Di `show standby brief`, HSRP Active untuk VLAN 30 dan 50 = Tanjungpinang-Core-1, VLAN 40 dan 60 = Tanjungpinang-Core-2. Kalau `ACL-IPV6-KLIEN-MASUK` **sudah ada**, lewati Langkah 2.

*Langkah 2 — hanya jika `ACL-IPV6-KLIEN-MASUK` belum ada* (jangan dipaste kalau ACL sudah ada, supaya baris tidak berulang):

```text
enable
configure terminal

ipv6 access-list ACL-IPV6-KLIEN-MASUK
 permit icmp any any
 permit udp any eq 546 any eq 547
 deny ipv6 any any
exit

end
```

*Langkah 3 — paste utama:*

```text
enable
configure terminal

! ---- Perluasan IPv6 untuk VLAN fakultas 3 sampai 6: SVI IPv6 VLAN 30/40/50/60 (Tanjungpinang-Core-1) ----
ipv6 unicast-routing

interface Vlan30
 ipv6 address 2001:DB8:3001:30::1/64
exit
interface Vlan40
 ipv6 address 2001:DB8:3001:40::1/64
 ipv6 nd ra suppress
exit
interface Vlan50
 ipv6 address 2001:DB8:3001:50::1/64
exit
interface Vlan60
 ipv6 address 2001:DB8:3001:60::1/64
 ipv6 nd ra suppress
exit

! ---- Perluasan IPv6 untuk VLAN fakultas 3 sampai 6: ACL ACL-IPV6-KLIEN-MASUK inbound VLAN 30/40/50/60 ----
interface Vlan30
 ipv6 traffic-filter ACL-IPV6-KLIEN-MASUK in
exit
interface Vlan40
 ipv6 traffic-filter ACL-IPV6-KLIEN-MASUK in
exit
interface Vlan50
 ipv6 traffic-filter ACL-IPV6-KLIEN-MASUK in
exit
interface Vlan60
 ipv6 traffic-filter ACL-IPV6-KLIEN-MASUK in
exit

end
write memory
```

> Kalau `ipv6 nd ra suppress` ditolak, coba `ipv6 nd suppress-ra` (sintaks image lama). Kalau `ipv6 traffic-filter` ditolak di salah satu SVI, catat limitasi dan **jangan klaim** filtering aktif di VLAN itu.

*Langkah 4 — verifikasi (mode exec):*

```text
show ipv6 interface brief
show ipv6 interface vlan 30
show ipv6 interface vlan 40
show ipv6 interface vlan 50
show ipv6 interface vlan 60
show ipv6 access-list ACL-IPV6-KLIEN-MASUK
show running-config | include ipv6 address
show running-config | include ipv6 traffic-filter
show running-config | include ipv6 nd
```

Status yang diharapkan di Tanjungpinang-Core-1 (format teks PT bisa sedikit berbeda dari IOS asli):

| Perintah | Yang diharapkan |
|---|---|
| `show ipv6 interface brief` | `Vlan30`, `Vlan40`, `Vlan50`, `Vlan60` berstatus `[up/up]`, masing-masing dengan alamat `2001:DB8:3001:XX::1`. Tidak ada alamat IPv6 di Vlan70, Vlan80, Vlan90, Vlan99 |
| `show ipv6 interface vlan XX` | `IPv6 is enabled`, `Global unicast address(es): 2001:DB8:3001:XX::1, subnet is 2001:DB8:3001:XX::/64`, dan `Inbound access list ACL-IPV6-KLIEN-MASUK` |
| `show ipv6 interface vlan 30` dan `vlan 50` | RA **tidak** ter-suppress (muncul baris `ND router advertisements are sent every ...`) |
| `show ipv6 interface vlan 40` dan `vlan 60` | RA ter-suppress (muncul `ND RAs are suppressed`) |
| `show ipv6 access-list ACL-IPV6-KLIEN-MASUK` | Tiga baris ACL; hit counter `permit icmp` naik setelah klien ping SVI |
| `show running-config \| include ipv6 address` | Tepat **enam** alamat: VLAN 10, 20, 30, 40, 50, 60 |
| `show running-config \| include ipv6 traffic-filter` | Tepat **enam** baris `ipv6 traffic-filter ACL-IPV6-KLIEN-MASUK in` (VLAN 10–60), tidak ada di VLAN 70/80/90/99 |
| `show running-config \| include ipv6 nd` | `ipv6 nd ra suppress` untuk VLAN 40 dan 60 (ditambah VLAN 20 dari konfigurasi lama) |

Status VLAN 30–60 tetap **Planned** sampai klien (Tanjungpinang-PC-FAPP, Tanjungpinang-PC-FKBM, Tanjungpinang-PC-Administrasi-Kampus, Tanjungpinang-PC-Perpustakaan) terbukti dapat alamat SLAAC dan output di atas disimpan sebagai lampiran limitasi IPv6 ACL awalnya ditolak template desktop default / paritas keamanan IPv6. Setelah itu baru ubah menjadi **Implemented**.

---

## 6. Tanjungpinang-Core-2

**Urutan paste:** Ganti template memori switch untuk IPv6 (SDM + `reload`) → Pengaturan dasar switch (`hostname Tanjungpinang-Core-2`) → 6.1 → 6.2 → 6.3 → 6.4 (IPv6) → Aturan akses antar-jaringan (ACL IPv4) → Aturan akses antar-jaringan (ACL IPv6) → Batasi remote login hanya dari PC pengelola jaringan → `write memory`

### 6.1 VLAN database dan Layer 2 (Tahap 3 (Layer 2))

Isinya sama dengan Tanjungpinang-Core-1 bagian 5.1. Satu-satunya beda ada di STP root di bagian akhir, jadi seluruh blok ditulis ulang supaya bisa langsung dipaste.

```text
ip routing

vlan 10
 name KABEL-FKP
vlan 20
 name KABEL-FPP
vlan 30
 name KABEL-FAPP
vlan 40
 name KABEL-FKBM
vlan 50
 name KABEL-ADMINISTRASI
vlan 60
 name KABEL-PERPUSTAKAAN
vlan 70
 name SERVER-INTERNAL
vlan 80
 name WIFI-TAMU
vlan 90
 name WIFI-STAF
vlan 99
 name MANAJEMEN-PERANGKAT
vlan 100
 name TRANSIT-INTI
vlan 998
 name TIDAK-DIPAKAI
vlan 999
 name NATIVE-TRUNK
exit

interface range GigabitEthernet0/1 - 2
 description LACP member to Tanjungpinang-Core-1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10-99,100,115,150,151
 switchport nonegotiate
 channel-group 1 mode active
 no shutdown

interface Port-channel1
 description Core-to-Core EtherChannel (carries VLAN 100)
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10-99,100,115,150,151
 switchport nonegotiate

interface FastEthernet0/1
 description Trunk to Tanjungpinang-Access-FKP G0/2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10,95,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
interface FastEthernet0/2
 description Trunk to Tanjungpinang-Access-FPP G0/2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 20,95,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
interface FastEthernet0/3
 description Trunk to Tanjungpinang-Access-FAPP G0/2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 30,95,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
interface FastEthernet0/4
 description Trunk to Tanjungpinang-Access-FKBM G0/2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 40,95,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
interface FastEthernet0/5
 description Trunk to Tanjungpinang-Access-Rektorat-IT G0/2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 50,60,70,80,90,95,99,11,21,31,41,61,150,151
 switchport nonegotiate
 spanning-tree guard root
 no shutdown

interface range FastEthernet0/7 - 23
 switchport mode access
 switchport access vlan 998
 shutdown

! ---- STP root: primary untuk VLAN 20,40,60,80,99 ----
spanning-tree vlan 20,40,60,80,99 root primary
spanning-tree vlan 10,30,50,70,90,999 root secondary
```

### 6.2 Layer 3: SVI, HSRP, routed port, routing (Tahap 4 (Layer 3) dan E)

```text
! ---- Active: VLAN 20, 40, 60, 80, 99 (priority 110) ----
interface Vlan20
 description KABEL-FPP - HSRP active
 ip address 10.31.20.3 255.255.255.0
 standby 20 ip 10.31.20.1
 standby 20 priority 110
 standby 20 preempt
 ip helper-address 10.31.70.10
 no shutdown
interface Vlan40
 description KABEL-FKBM - HSRP active
 ip address 10.31.40.3 255.255.255.0
 standby 40 ip 10.31.40.1
 standby 40 priority 110
 standby 40 preempt
 ip helper-address 10.31.70.10
 no shutdown
interface Vlan60
 description KABEL-PERPUSTAKAAN - HSRP active
 ip address 10.31.60.3 255.255.255.0
 standby 60 ip 10.31.60.1
 standby 60 priority 110
 standby 60 preempt
 ip helper-address 10.31.70.10
 no shutdown
interface Vlan80
 description WIFI-TAMU - HSRP active
 ip address 10.31.80.3 255.255.254.0
 standby 80 ip 10.31.80.1
 standby 80 priority 110
 standby 80 preempt
 ip helper-address 10.31.70.10
 no shutdown
interface Vlan99
 description MANAJEMEN-PERANGKAT - HSRP active (no helper; local DHCP pool WIFI-FLAT-VLAN99)
 ip address 10.31.99.3 255.255.255.0
 standby 99 ip 10.31.99.1
 standby 99 priority 110
 standby 99 preempt
 no shutdown

! ---- Standby: VLAN 10, 30, 50, 70, 90 (priority 100) ----
interface Vlan10
 description KABEL-FKP - HSRP standby
 ip address 10.31.10.3 255.255.255.0
 standby 10 ip 10.31.10.1
 standby 10 priority 100
 standby 10 preempt
 ip helper-address 10.31.70.10
 no shutdown
interface Vlan30
 description KABEL-FAPP - HSRP standby
 ip address 10.31.30.3 255.255.255.0
 standby 30 ip 10.31.30.1
 standby 30 priority 100
 standby 30 preempt
 ip helper-address 10.31.70.10
 no shutdown
interface Vlan50
 description KABEL-ADMINISTRASI - HSRP standby
 ip address 10.31.50.3 255.255.255.0
 standby 50 ip 10.31.50.1
 standby 50 priority 100
 standby 50 preempt
 ip helper-address 10.31.70.10
 no shutdown
interface Vlan70
 description SERVER-INTERNAL - HSRP standby (no helper)
 ip address 10.31.70.3 255.255.255.0
 standby 70 ip 10.31.70.1
 standby 70 priority 100
 standby 70 preempt
 no shutdown
interface Vlan90
 description WIFI-STAF - HSRP standby
 ip address 10.31.90.3 255.255.254.0
 standby 90 ip 10.31.90.1
 standby 90 priority 100
 standby 90 preempt
 ip helper-address 10.31.70.10
 no shutdown

interface Vlan100
 description TRANSIT-INTI - floating default next-hop (Po1 only)
 ip address 10.31.100.10 255.255.255.252
 no shutdown

interface FastEthernet0/24
 description Routed link to Tanjungpinang-Edge G0/1
 no switchport
 ip address 10.31.100.5 255.255.255.252
 no shutdown

ip route 0.0.0.0 0.0.0.0 10.31.100.6
ip route 0.0.0.0 0.0.0.0 10.31.100.9 10
```

> **SVI tambahan:** SVI/HSRP VLAN 61, 115, 150, dan 151 ada di CLI `cli-tanjungpinang.md` bagian 1 (Tanjungpinang-Core-1) dan bagian 2 (Tanjungpinang-Core-2). Playbook tidak menyalin blok itu; CLI yang dipakai.

### 6.3 DHCP client wireless flat VLAN 99 (Tahap 6 (layanan))

Baseline PT: AP memakai static VLAN 99, jadi tidak ada pool AP. Satu-satunya pool lokal untuk wireless adalah `WIFI-FLAT-VLAN99`; ini yang mendemonstrasikan `ip dhcp excluded-address` sungguhan, karena Server-PT tidak punya exclusion list.

```text
ip dhcp excluded-address 10.31.99.1 10.31.99.149
ip dhcp excluded-address 10.31.99.200 10.31.99.254

ip dhcp pool WIFI-FLAT-VLAN99
 network 10.31.99.0 255.255.255.0
 default-router 10.31.99.1
 dns-server 10.31.70.10
 lease 0 8
```

> Client mendapat `.150-.199`. AP static `.101-.108`, WLC `.20`, switch `.10-.16`, dan PC pengelola `.30` berada di excluded range. Pool AP produksi `AP-UTAMA-VLAN95` tetap didokumentasikan di arsitektur, tetapi tidak dipakai di PT baseline.

### 6.4 IPv6 (Tahap 7 (IPv6))

**Prasyarat:** Ganti template memori switch untuk IPv6 sudah aktif di Tanjungpinang-Core-2 (sudah berhasil di lab). Tanjungpinang-Core-2 mengirim RA untuk **VLAN 20, 40, dan 60** (**SLAAC**). RA untuk VLAN 10, 30, dan 50 di-suppress. VLAN 30–60 berstatus **Planned**: paste setelah VLAN 10/20 lulus uji. DHCPv6 stateful tidak dipakai karena `ipv6 dhcp pool` dan `ipv6 nd prefix ... no-autoconfig` ditolak di PT (limitasi limitasi DHCPv6 tidak didukung).

```text
ipv6 unicast-routing

interface Vlan10
 ipv6 address 2001:DB8:3001:10::2/64
 ipv6 nd ra suppress
exit
interface Vlan20
 ipv6 address 2001:DB8:3001:20::2/64
exit

! ---- Ekspansi SLAAC VLAN 30/40/50/60 (Planned) ----
interface Vlan30
 ipv6 address 2001:DB8:3001:30::2/64
 ipv6 nd ra suppress
exit
interface Vlan40
 ipv6 address 2001:DB8:3001:40::2/64
exit
interface Vlan50
 ipv6 address 2001:DB8:3001:50::2/64
 ipv6 nd ra suppress
exit
interface Vlan60
 ipv6 address 2001:DB8:3001:60::2/64
exit
```

> `ipv6 nd managed-config-flag` **sengaja tidak ada**: flag itu menyuruh klien meminta alamat ke server DHCPv6 yang tidak ada. Prefix `/64` dari `ipv6 address` otomatis diiklankan RA, jadi `ipv6 nd prefix` tidak diperlukan.
>
> **Sudah terlanjur paste versi DHCPv6?** Mulai dari mode exec (`end`), lalu: `configure terminal` → `interface Vlan20` → `no ipv6 nd managed-config-flag` → `no ipv6 dhcp server V20_DHCPV6` → `end`. Kalau perintah terakhir ditolak, abaikan. Cek dengan `show running-config interface vlan 20`.
>
> **Bukti untuk log limitasi (opsional):** `ipv6 dhcp ?` dan, di `interface Vlan20`, `ipv6 nd ?`. Kalau tidak ada `pool` dan `prefix`, catat "tidak didukung di image PT".
>
> **Catatan desain:** IPv6 tidak memakai HSRP. VLAN 10, 30, dan 50 bergantung ke Tanjungpinang-Core-1; VLAN 20, 40, dan 60 bergantung ke Tanjungpinang-Core-2 untuk IPv6. Kalau salah satu core mati, IPv6 di VLAN itu tidak punya failover, sedangkan IPv4 tetap aman karena HSRP. Catat di SPOF register.
>
> **Status di lab:** SDM dual, `ipv6 unicast-routing`, alamat SVI, dan `ipv6 nd ra suppress` **berhasil** di Tanjungpinang-Core-2. Klien IPv6 **belum diuji**. SVI VLAN 30–60 **belum diterapkan** (Planned). Cek `show ipv6 interface brief` dan `show ipv6 interface vlan 20` (dan `vlan 30` sampai `vlan 60` setelah ekspansi).

**Perluasan IPv6 untuk VLAN fakultas 3 sampai 6 — Delta IPv6 khusus VLAN 30, 40, 50, 60 (Tanjungpinang-Core-2, siap paste)**

Blok ini hanya menyentuh **VLAN 30, 40, 50, 60**. VLAN 10/20 (sudah terpasang) dan VLAN 70, 80, 90, 99 tidak disentuh. Tidak ada perubahan IPv4, HSRP, STP, EtherChannel, maupun ACL IPv4. Baris di bawah sama persis dengan ekspansi VLAN 30–60 di Konfigurasi IPv6 dan Perluasan IPv6 VLAN fakultas 3 sampai 6 Tanjungpinang-Core-2, hanya dipisah supaya bisa dipaste sendiri. Kalau Konfigurasi IPv6/3 versi lengkap sudah dipaste, mengulang blok ini aman (alamat dan filter yang sama hanya ditimpa).

Tanjungpinang-Core-2 mengirim RA untuk VLAN 40, 60. RA untuk VLAN 30, 50 di-suppress. Pola ini **sengaja kebalikan** dari Tanjungpinang-Core-1: IPv6 tidak memakai HSRP, jadi hanya satu core yang jadi pengirim RA per VLAN.

| VLAN | Alamat SVI | RA | Filter |
|---:|---|---|---|
| 30 | `2001:DB8:3001:30::2/64` | `ipv6 nd ra suppress` | `ACL-IPV6-KLIEN-MASUK` inbound |
| 40 | `2001:DB8:3001:40::2/64` | aktif (mengirim RA) | `ACL-IPV6-KLIEN-MASUK` inbound |
| 50 | `2001:DB8:3001:50::2/64` | `ipv6 nd ra suppress` | `ACL-IPV6-KLIEN-MASUK` inbound |
| 60 | `2001:DB8:3001:60::2/64` | aktif (mengirim RA) | `ACL-IPV6-KLIEN-MASUK` inbound |

*Langkah 1 — cek prasyarat (mode exec):*

```text
show sdm prefer
show ipv6 access-list ACL-IPV6-KLIEN-MASUK
show standby brief
```

Yang diharapkan: SDM `dual-ipv4-and-ipv6`. `ACL-IPV6-KLIEN-MASUK` sudah ada dengan tiga baris (`permit icmp any any`, `permit udp any eq 546 any eq 547`, `deny ipv6 any any`). Di `show standby brief`, HSRP Active untuk VLAN 30 dan 50 = Tanjungpinang-Core-1, VLAN 40 dan 60 = Tanjungpinang-Core-2. Kalau `ACL-IPV6-KLIEN-MASUK` **sudah ada**, lewati Langkah 2.

*Langkah 2 — hanya jika `ACL-IPV6-KLIEN-MASUK` belum ada* (jangan dipaste kalau ACL sudah ada, supaya baris tidak berulang):

```text
enable
configure terminal

ipv6 access-list ACL-IPV6-KLIEN-MASUK
 permit icmp any any
 permit udp any eq 546 any eq 547
 deny ipv6 any any
exit

end
```

*Langkah 3 — paste utama:*

```text
enable
configure terminal

! ---- Perluasan IPv6 untuk VLAN fakultas 3 sampai 6: SVI IPv6 VLAN 30/40/50/60 (Tanjungpinang-Core-2) ----
ipv6 unicast-routing

interface Vlan30
 ipv6 address 2001:DB8:3001:30::2/64
 ipv6 nd ra suppress
exit
interface Vlan40
 ipv6 address 2001:DB8:3001:40::2/64
exit
interface Vlan50
 ipv6 address 2001:DB8:3001:50::2/64
 ipv6 nd ra suppress
exit
interface Vlan60
 ipv6 address 2001:DB8:3001:60::2/64
exit

! ---- Perluasan IPv6 untuk VLAN fakultas 3 sampai 6: ACL ACL-IPV6-KLIEN-MASUK inbound VLAN 30/40/50/60 ----
interface Vlan30
 ipv6 traffic-filter ACL-IPV6-KLIEN-MASUK in
exit
interface Vlan40
 ipv6 traffic-filter ACL-IPV6-KLIEN-MASUK in
exit
interface Vlan50
 ipv6 traffic-filter ACL-IPV6-KLIEN-MASUK in
exit
interface Vlan60
 ipv6 traffic-filter ACL-IPV6-KLIEN-MASUK in
exit

end
write memory
```

> Kalau `ipv6 nd ra suppress` ditolak, coba `ipv6 nd suppress-ra` (sintaks image lama). Kalau `ipv6 traffic-filter` ditolak di salah satu SVI, catat limitasi dan **jangan klaim** filtering aktif di VLAN itu.

*Langkah 4 — verifikasi (mode exec):*

```text
show ipv6 interface brief
show ipv6 interface vlan 30
show ipv6 interface vlan 40
show ipv6 interface vlan 50
show ipv6 interface vlan 60
show ipv6 access-list ACL-IPV6-KLIEN-MASUK
show running-config | include ipv6 address
show running-config | include ipv6 traffic-filter
show running-config | include ipv6 nd
```

Status yang diharapkan di Tanjungpinang-Core-2 (format teks PT bisa sedikit berbeda dari IOS asli):

| Perintah | Yang diharapkan |
|---|---|
| `show ipv6 interface brief` | `Vlan30`, `Vlan40`, `Vlan50`, `Vlan60` berstatus `[up/up]`, masing-masing dengan alamat `2001:DB8:3001:XX::2`. Tidak ada alamat IPv6 di Vlan70, Vlan80, Vlan90, Vlan99 |
| `show ipv6 interface vlan XX` | `IPv6 is enabled`, `Global unicast address(es): 2001:DB8:3001:XX::2, subnet is 2001:DB8:3001:XX::/64`, dan `Inbound access list ACL-IPV6-KLIEN-MASUK` |
| `show ipv6 interface vlan 40` dan `vlan 60` | RA **tidak** ter-suppress (muncul baris `ND router advertisements are sent every ...`) |
| `show ipv6 interface vlan 30` dan `vlan 50` | RA ter-suppress (muncul `ND RAs are suppressed`) |
| `show ipv6 access-list ACL-IPV6-KLIEN-MASUK` | Tiga baris ACL; hit counter `permit icmp` naik setelah klien ping SVI |
| `show running-config \| include ipv6 address` | Tepat **enam** alamat: VLAN 10, 20, 30, 40, 50, 60 |
| `show running-config \| include ipv6 traffic-filter` | Tepat **enam** baris `ipv6 traffic-filter ACL-IPV6-KLIEN-MASUK in` (VLAN 10–60), tidak ada di VLAN 70/80/90/99 |
| `show running-config \| include ipv6 nd` | `ipv6 nd ra suppress` untuk VLAN 30 dan 50 (ditambah VLAN 10 dari konfigurasi lama) |

Status VLAN 30–60 tetap **Planned** sampai klien (Tanjungpinang-PC-FAPP, Tanjungpinang-PC-FKBM, Tanjungpinang-PC-Administrasi-Kampus, Tanjungpinang-PC-Perpustakaan) terbukti dapat alamat SLAAC dan output di atas disimpan sebagai lampiran limitasi IPv6 ACL awalnya ditolak template desktop default / paritas keamanan IPv6. Setelah itu baru ubah menjadi **Implemented**.

---

## 7. Tanjungpinang-Access-FKP + tambahan Tanjungpinang-Access-FPP/Tanjungpinang-Access-FAPP/Tanjungpinang-Access-FKBM

**Urutan paste:** Pengaturan dasar switch (`hostname Tanjungpinang-Access-FKP`) → 7.1 → Batasi remote login hanya dari PC pengelola jaringan → `write memory`

### 7.1 Tanjungpinang-Access-FKP (VLAN 10, management 10.31.99.10)

```text
vlan 10
 name KABEL-FKP
vlan 99
 name MANAJEMEN-PERANGKAT
vlan 998
 name TIDAK-DIPAKAI
vlan 999
 name NATIVE-TRUNK
exit

interface Vlan99
 description MANAJEMEN-PERANGKAT
 ip address 10.31.99.10 255.255.255.0
 no shutdown
ip default-gateway 10.31.99.1

! ---- DHCP snooping: aktifkan global DULU, baru atur port ----
ip dhcp snooping
ip dhcp snooping vlan 10,95
no ip dhcp snooping information option

! ---- Uplink ke kedua core ----
interface range GigabitEthernet0/1 - 2
 description Trunk to Tanjungpinang-Core-1 / Tanjungpinang-Core-2
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10,95,99
 switchport nonegotiate
 ip dhcp snooping trust
 no shutdown

! ---- Port AP (F0/1-10, VLAN 95, tanpa port-security) ----
interface range FastEthernet0/1 - 10
 description AP - access VLAN 99 (PT baseline)
 switchport mode access
 switchport access vlan 99
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown

! ---- Port endpoint (F0/11-20, VLAN lokal + port-security) ----
interface range FastEthernet0/11 - 20
 description Faculty A endpoints
 switchport mode access
 switchport access vlan 10
 switchport nonegotiate
 switchport port-security
 switchport port-security maximum 1
 switchport port-security mac-address sticky
 switchport port-security violation shutdown
 spanning-tree portfast
 spanning-tree bpduguard enable
 ip dhcp snooping limit rate 15
 no shutdown

! ---- Port tidak dipakai ----
interface range FastEthernet0/21 - 24
 switchport mode access
 switchport access vlan 998
 shutdown
```

> Switch 2960 tidak punya `switchport trunk encapsulation` karena hanya mendukung 802.1Q. Itu normal.

### 7.2 Delta untuk Tanjungpinang-Access-FPP, Tanjungpinang-Access-FAPP, Tanjungpinang-Access-FKBM

Pakai template 7.1, ubah hanya item berikut:

| Item | Tanjungpinang-Access-FPP | Tanjungpinang-Access-FAPP | Tanjungpinang-Access-FKBM |
|---|---|---|---|
| `hostname` (Pengaturan dasar switch) | `Tanjungpinang-Access-FPP` | `Tanjungpinang-Access-FAPP` | `Tanjungpinang-Access-FKBM` |
| Blok `vlan` pertama | `vlan 20` / `name KABEL-FPP` | `vlan 30` / `name KABEL-FAPP` | `vlan 40` / `name KABEL-FKBM` |
| IP `interface Vlan99` | `10.31.99.11` | `10.31.99.12` | `10.31.99.13` |
| `allowed vlan` uplink G0/1-2 | `20,95,99` | `30,95,99` | `40,95,99` |
| `ip dhcp snooping vlan` | `20,95` | `30,95` | `40,95` |
| `switchport access vlan` di F0/11-20 | `20` | `30` | `40` |
| `description` range F0/11-20 | `Faculty B endpoints` | `Faculty C endpoints` | `Faculty D endpoints` |

F0/1-10 tetap port AP VLAN 95 tanpa port-security untuk semua switch. Sisanya identik: port-security endpoint, PortFast + BPDU Guard, DTP off, DHCP snooping, dan VTY. Pemulihan port err-disabled dilakukan manual karena PT 9.0.1 menolak `errdisable recovery` (limitasi errdisable recovery ditolak).

---

## 8. Tanjungpinang-Access-Rektorat-IT

Management IP **10.31.99.14**. Switch ini menampung server, WLC, AP, Tanjungpinang-PC-Administrasi-Kampus, Tanjungpinang-PC-Perpustakaan, dan Tanjungpinang-PC-Pengelola-Jaringan.

**Urutan paste:** Pengaturan dasar switch (`hostname Tanjungpinang-Access-Rektorat-IT`) → 8.1 → Batasi remote login hanya dari PC pengelola jaringan → `write memory`

### 8.1 Konfigurasi

```text
vlan 50
 name KABEL-ADMINISTRASI
vlan 60
 name KABEL-PERPUSTAKAAN
vlan 70
 name SERVER-INTERNAL
vlan 80
 name WIFI-TAMU
vlan 90
 name WIFI-STAF
vlan 99
 name MANAJEMEN-PERANGKAT
vlan 998
 name TIDAK-DIPAKAI
vlan 999
 name NATIVE-TRUNK
exit

interface Vlan99
 description MANAJEMEN-PERANGKAT
 ip address 10.31.99.14 255.255.255.0
 no shutdown
ip default-gateway 10.31.99.1

! ---- DHCP snooping: global dulu ----
ip dhcp snooping
ip dhcp snooping vlan 50,60,70,80,90,95,99,11,21,31,41,61,150,151
no ip dhcp snooping information option

! ---- Uplink ke kedua core ----
interface range GigabitEthernet0/1 - 2
 description Trunk to Tanjungpinang-Core-1 / Tanjungpinang-Core-2
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 50,60,70,80,90,95,99,11,21,31,41,61,150,151
 switchport nonegotiate
 ip dhcp snooping trust
 no shutdown

! ---- F0/1 Tanjungpinang-Server-DHCP-DNS (VLAN 70, snooping trusted, tanpa port-security) ----
interface FastEthernet0/1
 description Tanjungpinang-Server-DHCP-DNS 10.31.70.10
 switchport mode access
 switchport access vlan 70
 switchport nonegotiate
 spanning-tree portfast
 ip dhcp snooping trust
 no shutdown

! ---- F0/2 WLC 3504 trunk (native 99, Wi-Fi VLANs) ----
! TANPA portfast dan TANPA bpduguard. Wajib snooping trust.
! Catatan: WLC 3504 mengirim management UNTAGGED, jadi native VLAN = 99 (awalnya 999).
interface FastEthernet0/2
 description To Tanjungpinang-WLC trunk - native 99, Wi-Fi VLANs
 switchport mode trunk
 switchport trunk native vlan 99
 switchport trunk allowed vlan 11,21,31,41,61,80,90,99,150,151
 switchport nonegotiate
 ip dhcp snooping trust
 no shutdown

! ---- F0/3 Tanjungpinang-PC-Administrasi-Kampus (VLAN 50) ----
interface FastEthernet0/3
 description Tanjungpinang-PC-Administrasi-Kampus
 switchport mode access
 switchport access vlan 50
 switchport nonegotiate
 switchport port-security
 switchport port-security maximum 1
 switchport port-security mac-address sticky
 switchport port-security violation shutdown
 spanning-tree portfast
 spanning-tree bpduguard enable
 ip dhcp snooping limit rate 15
 no shutdown

! ---- F0/4 Tanjungpinang-PC-Perpustakaan (VLAN 60) ----
interface FastEthernet0/4
 description Tanjungpinang-PC-Perpustakaan
 switchport mode access
 switchport access vlan 60
 switchport nonegotiate
 switchport port-security
 switchport port-security maximum 1
 switchport port-security mac-address sticky
 switchport port-security violation shutdown
 spanning-tree portfast
 spanning-tree bpduguard enable
 ip dhcp snooping limit rate 15
 no shutdown

! ---- F0/5, F0/6, F0/10, F0/11: AP (AP 3702i, VLAN 95, tanpa port-security) ----
interface FastEthernet0/5
 description AP VLAN95
 switchport mode access
 switchport access vlan 99
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
interface FastEthernet0/6
 description AP VLAN95
 switchport mode access
 switchport access vlan 99
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown

! ---- F0/7 Tanjungpinang-Server-Web-Portal (VLAN 70, tanpa port-security) ----
interface FastEthernet0/7
 description Tanjungpinang-Server-Web-Portal 10.31.70.12 (HTTPS portal)
 switchport mode access
 switchport access vlan 70
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown

! ---- F0/8 Tanjungpinang-PC-Pengelola-Jaringan (VLAN 99) ----
interface FastEthernet0/8
 description Tanjungpinang-PC-Pengelola-Jaringan 10.31.99.30 - authorized SSH source
 switchport mode access
 switchport access vlan 99
 switchport nonegotiate
 switchport port-security
 switchport port-security maximum 1
 switchport port-security mac-address sticky
 switchport port-security violation shutdown
 spanning-tree portfast
 spanning-tree bpduguard enable
 ip dhcp snooping limit rate 15
 no shutdown

! ---- Slot cadangan ----
interface FastEthernet0/9
 description Tanjungpinang-Server-Operasional reserved (10.31.70.13)
 switchport mode access
 switchport access vlan 70
 shutdown
interface range FastEthernet0/10 - 12
 description AP-3 / Tanjungpinang-PC-Administrasi-Kampus-2 / Tanjungpinang-PC-Perpustakaan-2 reserved
 switchport mode access
 switchport access vlan 998
 shutdown
interface range FastEthernet0/13 - 24
 description Unused
 switchport mode access
 switchport access vlan 998
 shutdown

```

> **Kenapa F0/2 harus trusted dan tanpa PortFast/BPDU Guard?**
> - Jawaban DHCP (Offer) untuk klien wireless kembali lewat trunk WLC. Kalau F0/2 untrusted, snooping membuangnya dan Tanjungpinang-Laptop-Staf/Tanjungpinang-Laptop-Tamu tidak pernah dapat IP (validasi V8/V10).
> - PortFast atau BPDU Guard di trunk kritis berisiko membuat port err-disabled.
> - Port-security hanya dipasang di port end-user (F0/3, F0/4, F0/8). Server, trunk WLC, dan port AP sengaja dikecualikan.

---

## 9. Tanjungpinang-Edge

Cisco 2911. Melakukan routing keluar, PAT, dan return route per grup HSRP. Internet lewat Tanjungpinang-ISP (bagian 10), lalu Batam-ISP Kampus Batam.

**Urutan paste:** Pengaturan dasar router (`hostname Tanjungpinang-Edge`) → 9.1 → Batasi remote login hanya dari PC pengelola jaringan → `write memory`

### 9.1 Konfigurasi

```text
! ---- Interface ----
interface GigabitEthernet0/0
 description To Tanjungpinang-Core-1 F0/24
 ip address 10.31.100.2 255.255.255.252
 ip nat inside
 no shutdown
interface GigabitEthernet0/1
 description To Tanjungpinang-Core-2 F0/24
 ip address 10.31.100.6 255.255.255.252
 ip nat inside
 no shutdown
interface GigabitEthernet0/2
 description To Tanjungpinang-ISP G0/0 (PAT outside)
 ip address 203.0.113.6 255.255.255.252
 ip nat outside
 no shutdown

! ---- PAT ----
access-list 1 permit 10.31.0.0 0.0.255.255
ip nat inside source list 1 interface GigabitEthernet0/2 overload

! ---- Default route ke Tanjungpinang-ISP ----
ip route 0.0.0.0 0.0.0.0 203.0.113.5

! ---- Return route utama (AD 1) ----
ip route 10.31.10.0 255.255.255.0 10.31.100.1
ip route 10.31.128.0 255.255.252.0 10.31.100.1
ip route 10.31.30.0 255.255.255.0 10.31.100.1
ip route 10.31.136.0 255.255.252.0 10.31.100.1
ip route 10.31.50.0 255.255.255.0 10.31.100.1
ip route 10.31.70.0 255.255.255.0 10.31.100.1
ip route 10.31.90.0 255.255.254.0 10.31.100.1
ip route 10.31.95.0 255.255.255.0 10.31.100.1
ip route 10.31.115.0 255.255.255.0 10.31.100.1
ip route 10.31.152.0 255.255.252.0 10.31.100.1
ip route 10.31.20.0 255.255.255.0 10.31.100.5
ip route 10.31.132.0 255.255.252.0 10.31.100.5
ip route 10.31.40.0 255.255.255.0 10.31.100.5
ip route 10.31.140.0 255.255.252.0 10.31.100.5
ip route 10.31.60.0 255.255.255.0 10.31.100.5
ip route 10.31.144.0 255.255.254.0 10.31.100.5
ip route 10.31.80.0 255.255.254.0 10.31.100.5
ip route 10.31.99.0 255.255.255.0 10.31.100.5
ip route 10.31.148.0 255.255.252.0 10.31.100.5

! ---- Return route floating (AD 5) ----
ip route 10.31.10.0 255.255.255.0 10.31.100.5 5
ip route 10.31.128.0 255.255.252.0 10.31.100.5 5
ip route 10.31.30.0 255.255.255.0 10.31.100.5 5
ip route 10.31.136.0 255.255.252.0 10.31.100.5 5
ip route 10.31.50.0 255.255.255.0 10.31.100.5 5
ip route 10.31.70.0 255.255.255.0 10.31.100.5 5
ip route 10.31.90.0 255.255.254.0 10.31.100.5 5
ip route 10.31.95.0 255.255.255.0 10.31.100.5 5
ip route 10.31.115.0 255.255.255.0 10.31.100.5 5
ip route 10.31.152.0 255.255.252.0 10.31.100.5 5
ip route 10.31.20.0 255.255.255.0 10.31.100.1 5
ip route 10.31.132.0 255.255.252.0 10.31.100.1 5
ip route 10.31.40.0 255.255.255.0 10.31.100.1 5
ip route 10.31.140.0 255.255.252.0 10.31.100.1 5
ip route 10.31.60.0 255.255.255.0 10.31.100.1 5
ip route 10.31.144.0 255.255.254.0 10.31.100.1 5
ip route 10.31.80.0 255.255.254.0 10.31.100.1 5
ip route 10.31.99.0 255.255.255.0 10.31.100.1 5
ip route 10.31.148.0 255.255.252.0 10.31.100.1 5
```

> **Cakupan floating static (jangan di-overclaim).** Dengan satu Tanjungpinang-Edge dan satu Tanjungpinang-ISP, route cadangan hanya membuktikan pemulihan saat **satu link Core-ke-Edge putus atau satu core mati**. Itu **tidak** membuktikan Tanjungpinang-Edge atau Tanjungpinang-ISP mati bisa dipulihkan.
> Kalau **kedua** link Core-ke-Edge putus, default AD 10 di Tanjungpinang-Core-1 dan Tanjungpinang-Core-2 saling menunjuk dan paket berputar sampai TTL habis. Ini perilaku yang didokumentasikan, bukan fault. Catat di SPOF register.

---

## 10. Tanjungpinang-ISP

Cisco 2911. Simulasi ISP Kampus Tanjungpinang yang hanya bisa diakses lewat console. Tersambung ke Tanjungpinang-Edge (`Gi0/0`) dan Batam-ISP Kampus Batam (`Gi0/1`). Tidak ada Internet-Simulasi di sini.

```text
hostname Tanjungpinang-ISP
no ip domain-lookup
service password-encryption
service timestamps debug datetime msec
service timestamps log datetime msec
enable secret class
username admin privilege 15 secret class
banner motd # Simulated ISP B - Console Only #

line con 0
 exec-timeout 5 0
 logging synchronous
exit

interface GigabitEthernet0/0
 description To Tanjungpinang-Edge G0/2
 ip address 203.0.113.5 255.255.255.252
 no shutdown

interface GigabitEthernet0/1
 description To Batam-ISP (Kampus Batam) G0/2
 ip address 203.0.113.10 255.255.255.252
 no shutdown

! Internet Kampus Tanjungpinang: Internet-Simulasi ada di Kampus Batam
ip route 198.51.100.0 255.255.255.0 203.0.113.9

end
write memory
```

- Tidak perlu route ke `10.31.0.0/16`. Balasan PAT selalu ditujukan ke `203.0.113.6`, yang terhubung langsung.
- Sisi Batam-ISP Kampus Batam (`Gi0/2` dan route `203.0.113.4/30`) ada di bagian 17.2.
- **Fallback hanya jika NAT overload ditolak PT** (catat sebagai limitasi V12):

```text
ip route 10.31.0.0 255.255.0.0 203.0.113.6
```

---

## 11. Server-PT (GUI)

Server-PT tidak punya CLI yang bisa dipakai. Semua diatur lewat tab **Desktop** dan **Services**.

### 11.1 Tanjungpinang-Server-DHCP-DNS — 10.31.70.10

**Desktop → IP Configuration (Static)**

| Field | Nilai |
|---|---|
| IP Address | `10.31.70.10` |
| Subnet Mask | `255.255.255.0` |
| Default Gateway | `10.31.70.1` |
| DNS Server | `10.31.70.10` |

**Services -> DHCP -> Service: On.** Lengkapi sampai 16 pool: `KABEL-FKP` sampai `KABEL-PERPUSTAKAAN`, `guest-int`, `corp-int`, `STASIUN-LAUT`, `mhs-f1` sampai `mhs-f4`, `pustaka`, `asrama-putra`, dan `asrama-putri`. `serverPool` bawaan dipertahankan (jangan dihapus); total pool di server menjadi 17, tetapi tabel target tetap 16 pool yang dikelola. Pastikan tidak ada klien DHCP di VLAN 70/71 agar `serverPool` tidak memberi alamat yang salah.

| Pool Name | Default Gateway | DNS Server | Start IP | Subnet Mask | Max Users |
|---|---|---|---|---|---:|
| KABEL-FKP | 10.31.10.1 | 10.31.70.10 | 10.31.10.21 | 255.255.255.0 | 234 |
| KABEL-FPP | 10.31.20.1 | 10.31.70.10 | 10.31.20.21 | 255.255.255.0 | 234 |
| KABEL-FAPP | 10.31.30.1 | 10.31.70.10 | 10.31.30.21 | 255.255.255.0 | 234 |
| KABEL-FKBM | 10.31.40.1 | 10.31.70.10 | 10.31.40.21 | 255.255.255.0 | 234 |
| KABEL-ADMINISTRASI | 10.31.50.1 | 10.31.70.10 | 10.31.50.21 | 255.255.255.0 | 234 |
| KABEL-PERPUSTAKAAN | 10.31.60.1 | 10.31.70.10 | 10.31.60.21 | 255.255.255.0 | 234 |
| guest-int | 10.31.80.1 | 10.31.70.10 | 10.31.80.21 | 255.255.254.0 | 490 |
| corp-int | 10.31.90.1 | 10.31.70.10 | 10.31.90.21 | 255.255.254.0 | 490 |
| STASIUN-LAUT | 10.31.115.1 | 10.31.70.10 | 10.31.115.21 | 255.255.255.0 | 234 |
| mhs-f1 | 10.31.128.1 | 10.31.70.10 | 10.31.128.21 | 255.255.252.0 | 1002 |
| mhs-f2 | 10.31.132.1 | 10.31.70.10 | 10.31.132.21 | 255.255.252.0 | 1002 |
| mhs-f3 | 10.31.136.1 | 10.31.70.10 | 10.31.136.21 | 255.255.252.0 | 1002 |
| mhs-f4 | 10.31.140.1 | 10.31.70.10 | 10.31.140.21 | 255.255.252.0 | 1002 |
| pustaka | 10.31.144.1 | 10.31.70.10 | 10.31.144.21 | 255.255.254.0 | 490 |
| asrama-putra | 10.31.148.1 | 10.31.70.10 | 10.31.148.21 | 255.255.252.0 | 1002 |
| asrama-putri | 10.31.152.1 | 10.31.70.10 | 10.31.152.21 | 255.255.252.0 | 1002 |

> Server-PT tidak punya exclusion list. Start IP `.21` yang melindungi alamat `.1–.20` (VIP, SVI, dan cadangan). Server memilih pool berdasarkan alamat relay (`giaddr`), yaitu validasi V10.
>
> `guest-int` memakai mask `/23` (`255.255.254.0`) agar `10.31.81.0/24` ikut terlayani. Nilai Max Users `490` sudah diverifikasi di PT 9.0.1 (10.31.80.21–10.31.81.254).
>
> Nama pool mengikuti nama interface WLC di 12.2. Setiap interface WLC yang memakai DHCP server `10.31.70.10` punya pool padanan; pool wired (`KABEL-FKP`, `KABEL-FPP`, `KABEL-FAPP`, `KABEL-FKBM`, `KABEL-ADMINISTRASI`, `KABEL-PERPUSTAKAAN`, `STASIUN-LAUT`) tetap terpisah.

**Services → DNS → Service: On.** Tambahkan record:

| Name | Type | Address |
|---|---|---|
| `portal.3tima.test` | A Record | `10.31.70.12` |
| `www.3tima.test` | CNAME | `portal.3tima.test` |
| `dns.3tima.test` | A Record | `10.31.70.10` |
| `www.internet.test` | A Record | `198.51.100.10` |

> Verifikasi PT 9.0.1: `nslookup portal.3tima.test` → `10.31.70.12`; `www.3tima.test` → CNAME `portal.3tima.test`; `dns.3tima.test` → `10.31.70.10`; `www.internet.test` → `198.51.100.10`.

### 11.2 Tanjungpinang-Server-Web-Portal — 10.31.70.12

**Desktop → IP Configuration (Static)**

| Field | Nilai |
|---|---|
| IP Address | `10.31.70.12` |
| Subnet Mask | `255.255.255.0` |
| Default Gateway | `10.31.70.1` |
| DNS Server | `10.31.70.10` |

**Services → HTTP**

1. **HTTP: Off**
2. **HTTPS: On**
3. Edit `index.html` jadi halaman portal, misalnya `<h1>3TIMA Campus Portal</h1>`.

> HTTPS di Packet Tracer hanya **simulasi**, tanpa sertifikat dan tanpa negosiasi cipher. Jangan klaim keamanan TLS di laporan. Rekomendasi produksi: CA internal, TLS 1.2+, HSTS, dan redirect HTTP→HTTPS.

### 11.3 Internet-Simulasi — tidak dipakai di Kampus Tanjungpinang

Kampus Tanjungpinang memakai Internet-Simulasi Kampus Batam (`198.51.100.10`) lewat Tanjungpinang-ISP dan Batam-ISP. Tidak ada konfigurasi di Kampus Tanjungpinang. Record DNS `www.internet.test` di Tanjungpinang-Server-DHCP-DNS Kampus Tanjungpinang menunjuk ke `198.51.100.10`.

---

> **Baseline PT 2026-12-12:** WLC memakai flat VLAN 99 dan satu SSID unik per AP. Daftar `3TIMA-BTM-*` / `3TIMA-TJP-*` ada di `07-Documentation/wlc-flat-ssid-plan.md`; tabel role-based di bawah adalah desain produksi.

## 12. Tanjungpinang-WLC 3504 + AP 3702i (GUI)

Bagian ini adalah tutorial **baseline PT 9.0.1** yang dipakai untuk deliverable: flat VLAN 99, satu SSID unik per AP, AP static VLAN 99, dan client DHCP dari `WIFI-FLAT-VLAN99`. Desain produksi (AP VLAN 95, VLAN Wi-Fi per gedung, SSID role-based) tetap menjadi target arsitektur, tetapi **tidak dipakai di PT** karena WLC 3504 PT tidak meneruskan client ke dynamic VLAN.

**Mengapa VLAN 99?** WLC PT hanya bisa management untagged (`VLAN Identifier 0`), dan port WLC memakai trunk native 99 sehingga trafik untagged masuk VLAN 99. Client ke dynamic VLAN gagal, AP VLAN 95 ke WLC VLAN 99 juga gagal, jadi AP, WLC, dan client harus berada di L2 yang sama: VLAN 99. Client lalu memakai DHCP `WIFI-FLAT-VLAN99`.

### 12.0 Konsep dan Urutan Kerja

**Jalur data baseline PT:**

```text
Client Wi-Fi 10.31.99.150-199
        |
Tanjungpinang-AP-xxx  static 10.31.99.101-108, port access VLAN 99
        |
Access switch  trunk VLAN 99 ke Core-1/Core-2 (SVI 99, HSRP 10.31.99.1)
        |
Tanjungpinang-Access-Rektorat-IT F0/2  trunk native 99
        |
Tanjungpinang-WLC  management untagged, 10.31.99.20
```

**Koneksi:** port Tanjungpinang-WLC ke **Tanjungpinang-Access-Rektorat-IT F0/2** (trunk, native VLAN 99). Management WLC masuk **untagged**. Trunk tetap membawa VLAN 11, 21, 31, 41, 61, 80, 90, 99, 150, dan 151 untuk kebutuhan produksi, tetapi di baseline PT semua WLAN memakai interface `management`.

**Akses GUI:** dari **Tanjungpinang-PC-Pengelola-Jaringan** (`10.31.99.30`) buka Desktop -> Web Browser -> `https://10.31.99.20`, lalu login `admin` / `3TimaWLC!`.

| Komponen | Peran | Dibuat di |
|---|---|---|
| AP fisik | Pemancar Wi-Fi di gedung; tidak punya aturan sendiri, semua diatur WLC | Topologi PT; IP static di 12.4 |
| WLAN (SSID) | Nama Wi-Fi + keamanan yang dilihat klien; satu SSID unik per AP | WLANs -> Create New (12.3) |
| Interface | Hanya `management` (untagged) dan `virtual`; semua WLAN memakai `management` | Controller -> Interfaces (12.2) |
| AP Group | Kelompok AP yang diberi WLAN/SSID AP itu | WLANs -> Advanced -> AP Groups (12.5) |

**Alur satu klien:**

```text
Klien pilih "3TIMA-TJP-FKP" -> dipancarkan Tanjungpinang-AP-FKP-1 -> AP Group AG-TJP-FKP
-> WLAN 3TIMA-TJP-FKP memakai interface management (VLAN 0/untagged)
-> switch native VLAN 99 -> DHCP WIFI-FLAT-VLAN99 di Core-2
-> klien dapat 10.31.99.150-199, gateway 10.31.99.1, DNS 10.31.70.10.
```

**Aturan pegangan:**

- WLC PT hanya mendukung management **VLAN Identifier 0 / untagged**. Jangan isi 99.
- Jangan buat dynamic interface `mhs-f1`, `mhs-f2`, `mhs-f3`, `mhs-f4`, `pustaka`, `corp-int`, `guest-int`, `asrama-putra`, atau `asrama-putri`.
- Semua WLAN memakai **Interface = `management`**. Interface WLAN tidak bisa dioverride per AP Group di PT.
- Satu AP satu SSID unik. Tidak ada SSID yang sama antar-AP. Passphrase semua WLAN: `3timaAP!`.
- AP memakai **static IP VLAN 99** dan static controller. AP tidak memakai DHCP dan tidak memakai option 150 pada baseline ini.
- Client wireless memakai DHCP `WIFI-FLAT-VLAN99` di Tanjungpinang-Core-2, range `.150-.199`.
- AP Group per AP bersifat opsional. Kalau PT tidak menyaring WLAN per grup, semua AP akan memancarkan semua SSID unik; client tetap bisa memilih SSID AP yang dituju.
- Flat VLAN 99 adalah kompromi lab. Client berada di VLAN manajemen; jangan klaim segmentasi produksi untuk baseline PT.

**Urutan kerja:**

- [ ] 12.1 Wizard WLC
- [ ] 12.2 Bersihkan interface (sisakan `management` dan `virtual`)
- [ ] 12.3 Buat 8 WLAN unik
- [ ] 12.4 AP static VLAN 99 + join
- [ ] 12.5 AP Group per AP
- [ ] 12.6 Verifikasi akhir
- [ ] 12.7 Troubleshooting

### 12.1 Wizard WLC

**Tujuan:** menyelesaikan wizard awal WLC dan menetapkan management IP, gateway, admin, serta virtual IP.
**Prasyarat:** Tanjungpinang-WLC terpasang dan dapat dibuka dari Tanjungpinang-PC-Pengelola-Jaringan.

#### 12.1.1 Wizard langkah 1 - "Set Up Your Controller"

Jalankan wizard saat WLC pertama kali dibuka. Isi field satu per satu:

| Field | Isi |
|---|---|
| System Name | `Tanjungpinang-WLC` |
| Country | `Indonesia (ID)` bila tersedia; jika tidak, pilih default. Tidak berpengaruh di PT. |
| Date & Time | Biarkan default. |
| Timezone | Biarkan default (Saigon, Hanoi, Bangkok, atau Jakarta). |
| NTP Server | Kosongkan (opsional). |
| Management IP | `10.31.99.20` |
| Subnet Mask | `255.255.255.0` |
| Default Gateway | `10.31.99.1` (VIP HSRP VLAN 99) |
| Management VLAN | Untagged / `VLAN Identifier 0` (switch native VLAN 99) |
| Admin Username | `admin` |
| Admin Password | `3TimaWLC!` |
| Confirm Password | `3TimaWLC!` |

Password ini hanya untuk lab. Jangan dipakai di jaringan sungguhan.

#### 12.1.2 Wizard langkah 2 - "Create Your Wireless Networks"

Di PT 9.0.1, **Employee Network wajib diisi**. Wizard tidak mengizinkan Employee dan Guest sama-sama dimatikan, jadi jangan buang waktu mencari cara skip.

Isi Employee Network dengan SSID AP pertama, Guest OFF bila bisa:

| Field | Isi |
|---|---|
| Employee Network | ON |
| Guest Network | OFF bila diizinkan; kalau wajib, beri nama `TEMP-WLAN` dan hapus di 12.2 |
| Network Name | `3TIMA-TJP-FKP` |
| Security | `WPA2 Personal` |
| Passphrase | `3timaAP!` |
| Confirm Passphrase | `3timaAP!` |
| VLAN | pilih `Management VLAN` / untagged bila tersedia |

- Kalau wizard memaksa VLAN ID/IP/gateway/DHCP, isi nilai sementara atau biarkan default. **Jangan membuat dynamic interface baru.**
- Setelah wizard, WLAN `3TIMA-TJP-FKP` sudah ada. WLAN ini **jangan dihapus**; di 12.3 cukup dirapikan: Interface = `management`, Status Enabled, Security WPA2/AES/PSK.
- Kalau wizard membuat nama lain (`TEMP-WLAN`), hapus WLAN itu lalu buat ulang di 12.3.
- Wizard tidak mengatur AP Group. AP Group dibuat opsional di 12.5.

#### 12.1.3 Wizard langkah 3 - "Advanced Setting"

| Field | Isi | Alasan |
|---|---|---|
| RF Parameter Optimization | Biarkan **OFF** | Tidak ada RF nyata di Packet Tracer. |
| Virtual IP Address | `192.0.2.1` (default) | IP virtual WLC untuk mobility dan redirect web-auth; tidak perlu dirutekan. Blok `192.0.2.0/24` tidak bentrok dengan rencana addressing (Internet-Simulasi `198.51.100.x`, link ISP `203.0.113.x`). Kampus Tanjungpinang boleh memakai nilai yang sama karena WLC Batam dan Tanjungpinang terpisah. |
| Local Mobility Group | `Default` | Tidak ada roaming antar-kampus, jadi tidak perlu nama grup berbeda. |

Klik **Next**. Selesaikan wizard dengan Next/Apply pada layar berikutnya.

**Hasil yang benar:** Tanjungpinang-WLC memiliki management IP `10.31.99.20`, gateway `10.31.99.1`, admin `admin`, dan WLAN pertama `3TIMA-TJP-FKP` sudah ada. Setelah 12.2, `Controller -> Interfaces` hanya berisi `management` dan `virtual`; kalau wizard membuat Guest `TEMP-WLAN` atau dynamic interface, hapus di 12.2.

### 12.2 Bersihkan interface

**Tujuan:** memastikan hanya ada interface `management` dan `virtual`; tidak ada dynamic interface yang bisa membuat client salah VLAN.
**Prasyarat:** 12.1 selesai.

1. Buka **WLANs**. **Pertahankan WLAN pertama dari wizard** (`3TIMA-TJP-FKP`). Hapus `TEMP-WLAN` dan semua WLAN lama (`Kampus-Staf`, `Kampus-Tamu`, `Kampus-Mahasiswa-F1`..`F4`, `Kampus-Mahasiswa-Pustaka`, `Kampus-Asrama-Putra`, `Kampus-Asrama-Putri`, dst.). Kalau WLAN wizard memakai nama lain, hapus dan buat ulang di 12.3. Setelah itu buka **WLANs -> Advanced -> AP Groups** dan hapus grup lama (`AG-F1`, `AG-F2`, dst.) supaya tidak ada AP yang masih terikat ke WLAN lama.
2. Buka **Controller -> Interfaces**. Sisakan hanya:
   - `management`
   - `virtual`
3. Hapus semua interface dinamis berikut bila masih ada: `mhs-f1`, `mhs-f2`, `mhs-f3`, `mhs-f4`, `pustaka`, `corp-int`, `guest-int`, `asrama-putra`, `asrama-putri`.
4. Kalau interface tidak bisa dihapus karena masih dipakai WLAN, ubah dulu **Interface** WLAN itu ke `management` (langkah 12.3), lalu hapus interface. Jangan menghapus WLAN pertama hanya karena interface-nya.
5. Buka **management** dan isi:

| Field | Isi |
|---|---|
| Interface Name | `management` |
| VLAN Identifier | `0` |
| IP Address | `10.31.99.20` |
| Netmask | `255.255.255.0` |
| Gateway | `10.31.99.1` |
| Port Number | `1` |
| Enable Dynamic AP Management | dicentang |

6. Klik **Apply**.

> **Jangan set `VLAN Identifier = 99` di management WLC PT.** Yang didukung hanya `0`/untagged. Memaksa 99 memunculkan error `Duplicate IP Address! Primary and secondary DHCP servers have the same IP Address` walaupun Primary/Secondary DHCP kosong.

**Hasil yang benar:** **Controller -> Interfaces** hanya berisi 2 baris: `management` (VLAN 0, IP `10.31.99.20`, Port 1) dan `virtual`. Tidak ada interface dinamis.

### 12.3 Buat 8 WLAN unik

**Tujuan:** membuat satu WLAN/SSID untuk setiap AP Tanjungpinang.
**Prasyarat:** 12.2 selesai.

| AP | SSID / Profile Name | AP Group |
|---|---|---|
| `Tanjungpinang-AP-FKP-1` | `3TIMA-TJP-FKP` | `AG-TJP-FKP` |
| `Tanjungpinang-AP-FPP-1` | `3TIMA-TJP-FPP` | `AG-TJP-FPP` |
| `Tanjungpinang-AP-FAPP-1` | `3TIMA-TJP-FAPP` | `AG-TJP-FAPP` |
| `Tanjungpinang-AP-FKBM-1` | `3TIMA-TJP-FKBM` | `AG-TJP-FKBM` |
| `Tanjungpinang-AP-Rektorat-IT-1` | `3TIMA-TJP-REKTORAT` | `AG-TJP-REKTORAT` |
| `Tanjungpinang-AP-Asrama-Putra-1` | `3TIMA-TJP-ASRAMA-PUTRA` | `AG-TJP-ASRAMA-PUTRA` |
| `Tanjungpinang-AP-Asrama-Putri-1` | `3TIMA-TJP-ASRAMA-PUTRI` | `AG-TJP-ASRAMA-PUTRI` |
| `Tanjungpinang-AP-Stasiun-Laut-1` | `3TIMA-TJP-LAUT` | `AG-TJP-LAUT` |

**Untuk WLAN pertama (`3TIMA-TJP-FKP`) yang sudah dibuat wizard:**

1. Buka **WLANs**, klik WLAN `3TIMA-TJP-FKP`. **Jangan** klik Create New.
2. Tab **General**: Status **Enabled**, Interface `management`, lalu **Apply**.
3. Tab **Security -> Layer 2**: `WPA+WPA2`, WPA2 Policy + `AES`, PSK Enable/`ASCII`, passphrase `3timaAP!`, lalu **Apply**.
4. Kalau nama WLAN dari wizard bukan `3TIMA-TJP-FKP`, hapus WLAN itu dan buat ulang memakai langkah di bawah.

**Untuk 7 WLAN sisanya:**

1. Buka **WLANs -> Create New -> Go**.
2. Isi **Profile Name** dan **SSID** dengan nama yang sama dari tabel.
3. Tab **General**: Status **Enabled**, Interface `management`.
4. Tab **Security -> Layer 2**: `WPA+WPA2`, WPA2 Policy + `AES`, PSK Enable/`ASCII`, passphrase `3timaAP!`.
5. Klik **Apply**.

Setelah **Apply** di tab Security, kolom **Security Policies** pada daftar WLANs harus `[WPA2][Auth(PSK)]`. Kalau masih `None`, Apply belum tersimpan.

> Jangan membuat SSID role-based (`Kampus-Staf`, `Kampus-Tamu`, `Kampus-Mahasiswa-*`, `Kampus-Asrama-*`) di baseline PT. SSID harus unik per AP.

**Hasil yang benar:** 8 WLAN Tanjungpinang ada dan Enabled; semuanya memakai interface `management`; Security Policies `[WPA2][Auth(PSK)]`; passphrase `3timaAP!`.

### 12.4 AP static VLAN 99 + join

**Tujuan:** memberi setiap AP IP static di VLAN 99 dan memastikan AP join ke Tanjungpinang-WLC.
**Prasyarat:** 12.2 dan 12.3 selesai.

| AP | Port switch | IP static | Gateway | Controller |
|---|---|---|---|---|
| `Tanjungpinang-AP-FKP-1` | `Tanjungpinang-Access-FKP Fa0/1` | `10.31.99.101` | `10.31.99.1` | `10.31.99.20` |
| `Tanjungpinang-AP-FPP-1` | `Tanjungpinang-Access-FPP Fa0/1` | `10.31.99.102` | `10.31.99.1` | `10.31.99.20` |
| `Tanjungpinang-AP-FAPP-1` | `Tanjungpinang-Access-FAPP Fa0/1` | `10.31.99.103` | `10.31.99.1` | `10.31.99.20` |
| `Tanjungpinang-AP-FKBM-1` | `Tanjungpinang-Access-FKBM Fa0/1` | `10.31.99.104` | `10.31.99.1` | `10.31.99.20` |
| `Tanjungpinang-AP-Rektorat-IT-1` | `Tanjungpinang-Access-Rektorat-IT Fa0/5` | `10.31.99.105` | `10.31.99.1` | `10.31.99.20` |
| `Tanjungpinang-AP-Asrama-Putra-1` | `Tanjungpinang-Access-Asrama Fa0/1` | `10.31.99.106` | `10.31.99.1` | `10.31.99.20` |
| `Tanjungpinang-AP-Asrama-Putri-1` | `Tanjungpinang-Access-Asrama Fa0/2` | `10.31.99.107` | `10.31.99.1` | `10.31.99.20` |
| `Tanjungpinang-AP-Stasiun-Laut-1` | `Tanjungpinang-Access-Stasiun-Laut Fa0/2` | `10.31.99.108` | `10.31.99.1` | `10.31.99.20` |

**Langkah 1 - port switch AP.** Di access switch tempat AP terpasang:

```text
enable
configure terminal
interface FastEthernet0/1
 switchport mode access
 switchport access vlan 99
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
end
write memory
```

Ganti `FastEthernet0/1` sesuai tabel. Port WLC (`Rektorat-IT F0/2`) tetap trunk native 99; uplink `Gi0/1`/`Gi0/2` tetap trunk.

**Langkah 2 - IP static AP.** Di GUI setiap AP:

`Config -> GigabitEthernet0`

| Field | Isi |
|---|---|
| Addressing | **Static** |
| IP Address | sesuai tabel |
| Subnet Mask | `255.255.255.0` |
| Default Gateway | `10.31.99.1` |

**Langkah 3 - controller static.** Di GUI AP, `Config -> WLC`:

| Field | Isi |
|---|---|
| Primary Controller | `10.31.99.20` |

**Langkah 4 - verifikasi join.** Buka GUI Tanjungpinang-WLC dari Tanjungpinang-PC-Pengelola-Jaringan, lalu **Wireless -> Access Points**. Setiap AP harus muncul dengan IP yang sesuai tabel, bukan `0.0.0.0`.

> AP tidak memakai DHCP di baseline ini. Jangan membuat pool AP dan jangan mengandalkan option 150. AP static lebih stabil di PT 9.0.1.

**Hasil yang benar:** 8 AP Tanjungpinang terdaftar joined di WLC dengan IP `10.31.99.101-.108`; port AP access VLAN 99.

### 12.5 AP Group per AP

**Tujuan:** membatasi setiap AP hanya memancarkan SSID-nya sendiri.
**Prasyarat:** 12.3 dan 12.4 selesai.

| AP Group | AP | WLAN |
|---|---|---|
| `AG-TJP-FKP` | `Tanjungpinang-AP-FKP-1` | `3TIMA-TJP-FKP` |
| `AG-TJP-FPP` | `Tanjungpinang-AP-FPP-1` | `3TIMA-TJP-FPP` |
| `AG-TJP-FAPP` | `Tanjungpinang-AP-FAPP-1` | `3TIMA-TJP-FAPP` |
| `AG-TJP-FKBM` | `Tanjungpinang-AP-FKBM-1` | `3TIMA-TJP-FKBM` |
| `AG-TJP-REKTORAT` | `Tanjungpinang-AP-Rektorat-IT-1` | `3TIMA-TJP-REKTORAT` |
| `AG-TJP-ASRAMA-PUTRA` | `Tanjungpinang-AP-Asrama-Putra-1` | `3TIMA-TJP-ASRAMA-PUTRA` |
| `AG-TJP-ASRAMA-PUTRI` | `Tanjungpinang-AP-Asrama-Putri-1` | `3TIMA-TJP-ASRAMA-PUTRI` |
| `AG-TJP-LAUT` | `Tanjungpinang-AP-Stasiun-Laut-1` | `3TIMA-TJP-LAUT` |

**Cara membuat satu grup:**

1. Buka **WLANs -> Advanced -> AP Groups**.
2. Klik **Add Group**, isi **AP Group Name** sesuai tabel dan **Description**, lalu **Add**.
3. Buka tab **WLANs**, klik **Add New**, pilih hanya WLAN milik AP itu, lalu **Add**.
4. Buka tab **APs**, pilih hanya AP itu, klik **Add APs**, lalu **Apply**.
5. Ulangi untuk 8 grup. Setelah selesai, `default-group` harus kosong.

> Kalau PT tidak mendukung AP Group atau tidak menyaring WLAN per grup, semua AP akan memancarkan semua SSID unik. Itu bukan kegagalan fungsi: client tetap bisa memilih SSID AP yang dituju. Catat sebagai limitasi AP Group.

**Hasil yang benar:** 8 grup ada; setiap grup hanya berisi satu AP dan satu WLAN; `default-group` kosong.

### 12.6 Verifikasi akhir WLC

| Cek | Hasil yang benar |
|---|---|
| **Controller -> Interfaces** | Hanya `management` dan `virtual`; management VLAN Identifier `0`, IP `10.31.99.20`, Port 1 |
| **WLANs** | 8 WLAN (`3TIMA-TJP-FKP`..`3TIMA-TJP-LAUT`), semua Enabled; Interface `management`; Security Policies `[WPA2][Auth(PSK)]` |
| **WLANs -> Advanced -> AP Groups** | 8 grup (`AG-TJP-*`), satu AP + satu WLAN per grup; `default-group` kosong |
| **Wireless -> Access Points** | 8 AP Tanjungpinang joined dengan IP `10.31.99.101-.108` |
| **Tanjungpinang-Core-2** `show ip dhcp binding` | Client wireless mendapat `10.31.99.150-.199`; AP static tidak muncul sebagai lease |
| **Tanjungpinang-Access-FKP** `show vlan brief` | `Fa0/1` ada di VLAN 99 |
| **Tanjungpinang-Access-Rektorat-IT** `show interfaces trunk` | `Fa0/2` trunk, native VLAN 99 |
| **Laptop** `ipconfig /all` | IP `10.31.99.150-.199`, mask `255.255.255.0`, gateway `10.31.99.1`, DNS `10.31.70.10` |
| **Laptop** `ping 10.31.99.1` dan `ping 10.31.70.10` | Reply |

> **Catatan keamanan:** karena client dan perangkat manajemen sama-sama di VLAN 99, baseline PT tidak memisahkan trafik client dari perangkat. Ini kompromi simulator. Produksi tetap memakai VLAN Wi-Fi per gedung dan AP management VLAN 95.

### 12.7 Troubleshooting WLC

| Gejala | Penyebab dan perbaikan |
|---|---|
| `Duplicate IP Address! Primary and secondary DHCP servers have the same IP Address` | Management VLAN Identifier diisi 99. Kembalikan ke `0`/untagged; switch port WLC tetap native 99. |
| Client dapat `169.254.x.x` | WLAN belum memakai interface `management`, port AP belum VLAN 99, atau pool `WIFI-FLAT-VLAN99` belum ada. Cek ketiganya. |
| Client associate tetapi tidak dapat DHCP | AP masih di VLAN 95 atau port AP masih `switchport access vlan 95`. Pindahkan AP dan port ke VLAN 99. |
| AP tidak muncul di **Wireless -> Access Points** | IP static/gateway/controller AP salah, port AP bukan VLAN 99, atau WLC belum reachable dari AP. |
| AP muncul dengan `0.0.0.0` | AP belum diberi static IP atau belum di-Apply. Isi ulang `Config -> GigabitEthernet0`. |
| SSID tidak muncul di laptop | WLAN belum Enabled, belum ditambahkan ke AP Group, atau AP belum join. |
| SSID muncul di AP lain | AP Group tidak menyaring WLAN. Karena SSID unik, pilih SSID AP yang dituju; catat limitasi. |
| Security Policies `None` | Security belum di-Apply. Buka Security -> Layer 2 dan klik **Apply**. |
| Client mendapat IP kampus lain | Laptop associate ke AP kampus lain. Jauhkan/dekatkan laptop atau matikan sementara AP kampus lain saat tes. |
| Dynamic interface masih muncul | Hapus WLAN yang memakainya, lalu hapus interface di **Controller -> Interfaces**. |
| Client dapat `10.31.99.101-.108` | IP itu milik AP static. Pastikan pool client mulai `.150` dan excluded-address `.1-.149`. |
| Ping gateway gagal tetapi DHCP dapat | Cek HSRP VLAN 99 di kedua core (`show standby brief`) dan trunk native 99. |

Setelah semua lulus: di semua IOS `write memory`, simpan project PT, lalu cek `show startup-config` sebelum power cycle.

---

## 13. Endpoint: PC & Laptop (GUI)

### 13.1 Tanjungpinang-PC-Pengelola-Jaringan (static)

**Desktop → IP Configuration (Static)**

| Field | Nilai |
|---|---|
| IP Address | `10.31.99.30` |
| Subnet Mask | `255.255.255.0` |
| Default Gateway | `10.31.99.1` |
| DNS Server | `10.31.70.10` |

### 13.2 Klien DHCP

Set **Desktop → IP Configuration → DHCP** pada:

| Device | Port | VLAN dan range yang diharapkan |
|---|---|---|
| Tanjungpinang-PC-FKP | Tanjungpinang-Access-FKP F0/1 | VLAN 10, `10.31.10.21+` |
| Tanjungpinang-PC-FPP | Tanjungpinang-Access-FPP F0/1 | VLAN 20, `10.31.20.21+` |
| Tanjungpinang-PC-FAPP | Tanjungpinang-Access-FAPP F0/1 | VLAN 30, `10.31.30.21+` |
| Tanjungpinang-PC-FKBM | Tanjungpinang-Access-FKBM F0/1 | VLAN 40, `10.31.40.21+` |
| Tanjungpinang-PC-Administrasi-Kampus | Tanjungpinang-Access-Rektorat-IT F0/3 | VLAN 50, `10.31.50.21+` |
| Tanjungpinang-PC-Perpustakaan | Tanjungpinang-Access-Rektorat-IT F0/4 | VLAN 60, `10.31.60.21+` |
| Tanjungpinang-Sensor-Stasiun-Laut | Tanjungpinang-Access-Stasiun-Laut F0/1 | VLAN 115, `10.31.115.21+` |
| Tanjungpinang-Laptop-Staf | Wireless | VLAN 99, `10.31.99.150+` |
| Tanjungpinang-Laptop-Tamu | Wireless | VLAN 99, `10.31.99.150+` |
| Tanjungpinang-Laptop-Asrama | Wireless | VLAN 99, `10.31.99.150+` |

Setiap klien harus menerima mask yang benar, gateway = `.1` (VIP HSRP), dan DNS = `10.31.70.10`.

**Uji IPv6 (setelah bagian 5.4 dan 6.4):** di Tanjungpinang-PC-FKP (VLAN 10, SLAAC dari Tanjungpinang-Core-1) dan Tanjungpinang-PC-FPP (VLAN 20, SLAAC dari Tanjungpinang-Core-2) buka **Desktop → IP Configuration → IPv6 Configuration → Automatic**, lalu `ipconfig`. Alamat harus berawalan `2001:DB8:3001:10::` (Tanjungpinang-PC-FKP) atau `2001:DB8:3001:20::` (Tanjungpinang-PC-FPP). Kalau klien tidak dapat alamat otomatis, catat limitasi limitasi DHCPv6 tidak didukung.

**Uji IPv6 VLAN 30–60 (Planned, setelah ekspansi 5.4 dan 6.4):** di keempat klien buka **Desktop → IP Configuration → IPv6 Configuration → Automatic**, lalu `ipconfig`. Access switch (Tanjungpinang-Access-FAPP, Tanjungpinang-Access-FKBM, Tanjungpinang-Access-Rektorat-IT) tidak perlu diubah karena tetap Layer 2 saja.

| Klien | VLAN | Prefix yang diharapkan | Pengirim RA | Ping gateway |
|---|---:|---|---|---|
| Tanjungpinang-PC-FAPP | 30 | `2001:DB8:3001:30::` | Tanjungpinang-Core-1 | `2001:DB8:3001:30::1` |
| Tanjungpinang-PC-FKBM | 40 | `2001:DB8:3001:40::` | Tanjungpinang-Core-2 | `2001:DB8:3001:40::2` |
| Tanjungpinang-PC-Administrasi-Kampus | 50 | `2001:DB8:3001:50::` | Tanjungpinang-Core-1 | `2001:DB8:3001:50::1` |
| Tanjungpinang-PC-Perpustakaan | 60 | `2001:DB8:3001:60::` | Tanjungpinang-Core-2 | `2001:DB8:3001:60::2` |

**Uji efektivitas IPv6 ACL** (opsional, membuktikan filter bekerja):

1. Dari Tanjungpinang-PC-FKP, ping `2001:DB8:3001:20::2` → harus reply (ICMPv6 lolos).
2. Dari Tanjungpinang-PC-FKP, coba trafik non-ICMP ke `2001:DB8:3001:20::2` (misalnya `telnet 2001:DB8:3001:20::2` di Command Prompt PC) → harus **timeout / unreachable** karena `deny ipv6 any any` menangkap non-ICMP.
3. Di Tanjungpinang-Core-1, jalankan `show ipv6 access-list ACL-IPV6-KLIEN-MASUK` → hit counter baris `deny ipv6 any any` naik, membuktikan filter aktif.

Kalau langkah 2 masih berhasil, filter belum terpasang di SVI sumber klien — ulangi `ipv6 traffic-filter ACL-IPV6-KLIEN-MASUK in` di SVI VLAN 10 dan 20 (serta VLAN 30–60 setelah ekspansi) kedua core.

### 13.3 Tanjungpinang-Laptop-Staf, Tanjungpinang-Laptop-Tamu, dan Tanjungpinang-Laptop-Asrama (Laptop-PT, wireless)

1. **Matikan** laptop (tombol power di tab Physical), cabut modul NIC kabel, lalu pasang modul wireless **WPC300N**, dan nyalakan lagi.
2. **Config ? Wireless0**
   - Semua laptop wireless memakai passphrase `3timaAP!`.
   - Tanjungpinang-Laptop-Staf: pilih SSID AP yang sedang diuji, mis. `3TIMA-TJP-REKTORAT`.
   - Tanjungpinang-Laptop-Tamu: pilih SSID AP yang sedang diuji, mis. `3TIMA-TJP-FKP`.
   - Tanjungpinang-Laptop-Asrama: `3TIMA-TJP-ASRAMA-PUTRA`; laptop kedua untuk `3TIMA-TJP-ASRAMA-PUTRI`.
   - Untuk menguji semua AP, tambahkan satu laptop uji per AP dan pakai SSID AP itu. Baseline hanya memiliki tiga laptop wireless; 15 AP butuh 15 laptop uji bila ingin tes serentak.
3. **Desktop -> IP Configuration -> DHCP**.

Passphrase di atas hanya untuk lab.

### 13.4 Tanjungpinang-Sensor-Stasiun-Laut (DHCP)

**Koneksi:** `Tanjungpinang-Access-Stasiun-Laut F0/1`, access VLAN 115.

**Desktop → IP Configuration → DHCP**

| Field | Nilai yang diharapkan |
|---|---|
| IP Address | `10.31.115.21+` |
| Subnet Mask | `255.255.255.0` |
| Default Gateway | `10.31.115.1` (VIP HSRP VLAN 115) |
| DNS Server | `10.31.70.10` |
| DHCP Server | `10.31.70.10` |

**Hasil uji live PT 9.0.1:** sensor mendapat `10.31.115.22` dari pool `STASIUN-LAUT`, gateway `10.31.115.1`, DNS `10.31.70.10`.

> Stasiun Laut hanya punya satu uplink ke `Tanjungpinang-Core-1`; kalau link putus, sensor dan AP stasiun terisolasi. VLAN 115 mengizinkan DHCP, DNS, portal, HTTPS ke VLAN 70, dan Internet; VLAN kampus lain ditolak.

---

## 14. Verifikasi

### Core switch

```text
show sdm prefer
show vlan brief
show interfaces trunk
show etherchannel summary
show etherchannel port-channel
show spanning-tree vlan 10
show spanning-tree vlan 11
show spanning-tree vlan 60
show standby brief
show ip interface brief
show ip route
show ipv6 interface brief
show ipv6 route
show ip dhcp binding
show ip dhcp pool
show running-config | include excluded
show ip access-lists
show ipv6 access-list
show ipv6 interface vlan 10
show ipv6 interface vlan 20
show ipv6 interface vlan 30
show ipv6 interface vlan 40
show ipv6 interface vlan 50
show ipv6 interface vlan 60
```

**IPv6 VLAN 30–60 (Planned, setelah ekspansi):** `show ipv6 interface brief` harus menampilkan `Vlan30` sampai `Vlan60` berstatus `[up/up]` dengan alamat `2001:DB8:3001:XX::1` di Tanjungpinang-Core-1 dan `::2` di Tanjungpinang-Core-2. `show ipv6 interface vlan XX` harus menampilkan `Inbound access list ACL-IPV6-KLIEN-MASUK` dan, di core pengirim RA saja, RA tidak ter-suppress (Tanjungpinang-Core-1 untuk VLAN 30 dan 50, Tanjungpinang-Core-2 untuk VLAN 40 dan 60).

Perintah verifikasi lengkap dan tabel status yang diharapkan per core ada di **Perluasan IPv6 untuk VLAN fakultas 3 sampai 6** (bagian 5.4 dan 6.4). Pemeriksaan cakupan: `show running-config | include ipv6 address` harus tepat enam alamat (VLAN 10–60) dan `show ipv6 interface brief` tidak boleh menampilkan alamat IPv6 di Vlan70, Vlan80, Vlan90, Vlan99.

### Access switch

```text
show vlan brief
show interfaces trunk
show mac address-table
show port-security
show port-security interface f0/1
show ip dhcp snooping
show ip dhcp snooping binding
show spanning-tree
```

### Edge dan ISP

```text
show ip interface brief
show ip route
show ip nat translations
show ip nat statistics
show access-lists
```

Yang diharapkan: `Gi0/2` Tanjungpinang-Edge `up/up` dengan `203.0.113.6`, default route `S*` via `203.0.113.5`, dan `show ip nat translations` berisi inside local `10.31.x.x` saat klien ping `198.51.100.10`. Di Tanjungpinang-ISP: `S 198.51.100.0/24` via `203.0.113.9`.

### Dari klien

```text
ipconfig /all
ping 10.31.70.10
ping 198.51.100.10
nslookup portal.3tima.test
nslookup www.internet.test
```

| Browser | Hasil yang benar |
|---|---|
| `https://portal.3tima.test` | Terbuka |
| `http://portal.3tima.test` | **Gagal** (HTTP off) |
| `https://www.internet.test` | Terbuka lewat PAT di Tanjungpinang-Edge, Tanjungpinang-ISP, dan Batam-ISP (cek `show ip nat translations`) |

### Wireless (WLC 3504)

| Dari | Cek | Hasil |
|---|---|---|
| Tanjungpinang-PC-Pengelola-Jaringan | Browser ke `https://10.31.99.20` | GUI WLC terbuka, login `admin` berhasil |
| Tanjungpinang-PC-Administrasi-Kampus | Browser ke `https://10.31.99.20` | **Gagal** (`ACL-ADMINISTRASI-MASUK`, sesuai desain) |
| GUI WLC | **Wireless -> Access Points** | 8 AP Kampus Tanjungpinang joined, IP static `10.31.99.101-.108` |
| Tanjungpinang-Core-2 | `show ip dhcp binding` | Client wireless mendapat `10.31.99.150-.199` dari `WIFI-FLAT-VLAN99`; AP static tidak menjadi lease |
| Tanjungpinang-Access-Rektorat-IT | `show interfaces trunk` | F0/2 trunk, native VLAN 99, Wi-Fi client VLANs |
| Tanjungpinang-Laptop-Staf / Tanjungpinang-Laptop-Tamu | `ipconfig /all` | VLAN 99 `10.31.99.150+` |
| Tanjungpinang-Laptop-Asrama | `ipconfig /all` | VLAN 99 `10.31.99.150+` |

> Baseline PT: AP static VLAN 99 (`10.31.99.101-.108`), client DHCP `WIFI-FLAT-VLAN99` (`10.31.99.150-.199`), semua WLAN interface `management`. Pool AP produksi `AP-UTAMA-VLAN95` hanya referensi arsitektur.

### Management plane

| Dari | Perintah | Hasil |
|---|---|---|
| Tanjungpinang-PC-Pengelola-Jaringan | `ssh -l admin 10.31.99.2` | Berhasil |
| Tanjungpinang-PC-FKP | `ssh -l admin 10.31.99.2` | **Gagal** (`access-class` VTY + ACL) |

---

## 15. Log Limitasi PT

Catat setiap item sebagai implemented, unsupported (+fallback), atau limitation.

| Item | Lokasi | Yang dicatat |
|---|---|---|
| SDM template `dual-ipv4-and-ipv6` | Tanjungpinang-Core-1/Tanjungpinang-Core-2 | Wajib untuk IPv6. `desktop default` menolak perintah IPv6 |
| `ipv6 access-list`, `ipv6 traffic-filter` | Tanjungpinang-Core-1/Tanjungpinang-Core-2 VLAN 10/20 (30-60 Planned) | Diterima setelah SDM dual; terverifikasi live PT 9.0.1 di Kampus Batam. Untuk Tanjungpinang, uji ulang |
| `ipv6 unicast-routing`, alamat SVI, RA suppress | Tanjungpinang-Core-1/Tanjungpinang-Core-2 | Diterima setelah SDM dual; `ipv6 nd ra suppress` terverifikasi live PT 9.0.1 di Kampus Batam. Alamat SVI VLAN 10/20 perlu bukti Tanjungpinang |
| `ipv6 dhcp pool`, `ipv6 nd prefix ... no-autoconfig`, `ipv6 dhcp relay destination` | Tanjungpinang-Core-1/Tanjungpinang-Core-2 VLAN 10-60 | Ditolak walau SDM dual. Semua VLAN IPv6 memakai SLAAC. Catat limitasi DHCPv6 tidak didukung |
| `ip dhcp snooping`, `no ip dhcp snooping information option` | switch access Tanjungpinang | Terverifikasi live PT 9.0.1 di Batam-Access-FTIM; terapkan di Kampus Tanjungpinang. Jika model lain menolak, keamanan switch jadi limitasi |
| DAI / IP Source Guard | Tanjungpinang-Access-* | Bukan baseline; catat jika PT tidak punya |
| LACP / HSRP / routed port di 3560 | Tanjungpinang-Core-1/Tanjungpinang-Core-2 | Catat hasil V1, V2 |
| NAT overload | Tanjungpinang-Edge | Jika gagal, pakai route fallback di Tanjungpinang-ISP dan catat (V12) |
| HTTPS | Tanjungpinang-Server-Web-Portal | Simulasi saja, jangan klaim TLS |
| Exclusion list DHCP | Tanjungpinang-Server-DHCP-DNS | Pakai metode Start IP `.21`; terdokumentasi |
| WLC 3504 / AP 3702i join / VLAN tagging | Tanjungpinang-WLC | Catat hasil V4, V7, V8. WPA2-Enterprise hanya rekomendasi produksi |
| AP static VLAN 99 | Tanjungpinang-WLC | Baseline PT: AP static `10.31.99.101-.108`, gateway `.99.1`, controller `.99.20`; port AP access VLAN 99. Tidak memakai DHCP/option 150 |
| AP Group per AP | Tanjungpinang-WLC | AP Group per AP (7 Batam / 8 Tanjungpinang), satu SSID unik per AP, interface `management`. Penyaringan WLAN per grup belum diuji dengan klien; jika tidak didukung, semua SSID unik dipancarkan semua AP |
| FlexConnect | Tanjungpinang-WLC | Hanya desain; catat limitasi FlexConnect hanya desain |
| PoE | Tanjungpinang-Access-* | 2960-24TT tidak PoE; AP diberi daya terpisah; catat limitasi switch 2960-24TT tidak punya PoE |
| Uplink Tanjungpinang-Access-Stasiun-Laut | Tanjungpinang-Access-Stasiun-Laut | Hanya satu; catat limitasi Stasiun Laut hanya satu uplink |
| Satu switch per gedung | Tanjungpinang-Access-* | PT hanya satu switch; stack di produksi; catat limitasi satu switch mewakili satu gedung |
| Rate limit guest/asrama | Tanjungpinang-WLC | Hanya desain; catat limitasi rate limit hanya desain |
| WLC HA | Tanjungpinang-WLC | Tidak disimulasikan; catat limitasi WLC HA tidak disimulasikan |
| IPv6 VLAN tambahan | Semua | IPv4 only; catat limitasi VLAN baru IPv4 saja |
| AP outdoor dan fiber | Dokumentasi | Tidak ada di PT; catat limitasi AP outdoor dan fiber hanya dokumentasi |
| Kapasitas 1.000+ pengguna | Dokumen | Dihitung, bukan ribuan klien PT; catat limitasi kapasitas dibuktikan lewat perhitungan |
| `errdisable recovery` | Tanjungpinang-Access-* | Ditolak PT 9.0.1; pulihkan port manual dengan `shutdown` lalu `no shutdown`; catat limitasi errdisable recovery ditolak |
| Po1 LACP | Tanjungpinang-Core-1/Tanjungpinang-Core-2 | Live 2026-12-12: Po1 `SU` dengan `mode active` (LACP); member `P`; terverifikasi lewat `show etherchannel summary` |
| STP root split VLAN 20/40/60 | Tanjungpinang-Core-1/2 | Live 2026-12-12: kedua core sama-sama root, `ROOTGUARDBLOCK`, HSRP sempat dobel Active. Jalankan `FINAL-STP-PVST.txt` lalu `FINAL-STP-RAPID.txt` di keempat core setelah semua device up; VLAN 999 sudah masuk root list |
| Wizard WLC | Tanjungpinang-WLC | Wizard PT mewajibkan Employee Network. Isi dengan SSID AP pertama, lalu rapikan Interface ke `management` di 12.3; Guest/TEMP dihapus. Wizard tidak dipakai untuk dynamic interface |
| Jumlah AP di PT | Topologi / WLC | PT memuat 15 AP total: 7 di Kampus Batam dan 8 di Kampus Tanjungpinang, bukan 56/72 unit desain; kapasitas dan coverage tidak diuji. Catat limitasi PT memuat 15 AP total |
| `standby` group number | Tanjungpinang-Core-1/Tanjungpinang-Core-2 | HSRP v1 (grup 0-255), VLAN ID dipakai sebagai nomor grup |
| `switchport trunk encapsulation` di 2960 | Tanjungpinang-Access-* | Tidak tersedia, hanya 802.1Q. Ini normal |
| IPv6 antar-kampus | Batam-ISP dan Tanjungpinang-ISP | Tidak dirutekan: link `203.0.113.8/30` hanya IPv4 |
| Akses privat antar-kampus | EDGE dan ISP | Tidak ada, disengaja: alamat `10.x` kena PAT dan tidak dirutekan di ISP |

Terverifikasi live PT 9.0.1 (2026-12-10): `ipv6 nd ra suppress`, `ipv6 traffic-filter`, dan `ip dhcp snooping` diterima. `errdisable recovery` dan `show errdisable recovery` tidak didukung (limitasi errdisable recovery ditolak).

---

## 16. Urutan Build (Tahap 1-12)

| Fase | Isi | Backup file |
|---|---|---|
| A. Physical | Pasang semua kabel (lihat tabel port), pastikan tidak ada port err-disabled | `01-pemasangan-kabel-tanjungpinang.pkt` |
| B. Base | Ganti template memori switch untuk IPv6 (SDM + reload, hanya core), lalu Pengaturan dasar switch / A-R di semua IOS device, IP management | `02-konfigurasi-dasar-tanjungpinang.pkt` |
| C. Layer 2 | VLAN, trunk, LACP Po1, Rapid PVST+, STP root, PortFast/BPDU Guard, Root Guard, DHCP snooping, port-security | `03-layer-2-tanjungpinang.pkt` |
| D. Layer 3 | SVI, HSRP, helper, routed port F0/24, VLAN 100 | `04-layer-3-tanjungpinang.pkt` |
| E. External | Default route core, edge return route, PAT, Tanjungpinang-ISP | `05-jaringan-eksternal-tanjungpinang.pkt` |
| F. Services | Pool DHCP dan DNS Server-PT B, Tanjungpinang-Server-Web-Portal, pool `WIFI-FLAT-VLAN99` | `06-layanan-tanjungpinang.pkt` |
| G. IPv6 | SDM dual di kedua core, lalu VLAN 10/20; VLAN 30-60 planned | `07-ipv6-tanjungpinang.pkt` |
| H. Wireless | Tanjungpinang-WLC flat VLAN 99, 8 SSID unik, AP static VLAN 99, laptop wireless | `08-wireless-tanjungpinang.pkt` |
| I. Policy | Aturan akses antar-jaringan (ACL IPv4) dan P-6 di kedua core, Batasi remote login hanya dari PC pengelola jaringan di semua device, test matrix dan fault injection | `09-kebijakan-tanjungpinang.pkt` |
| J. Inter-Campus | Link Tanjungpinang-ISP ↔ Batam-ISP, verifikasi internet Kampus Tanjungpinang | `10-koneksi-antar-kampus-tanjungpinang.pkt` |
| K. Perluasan A | Batam-Access-Perpustakaan, Batam-Access-Asrama, VLAN 71/110/120/150, DMZ | `11-perluasan-batam.pkt` |
| L. Perluasan B | Tanjungpinang-Access-Asrama, Tanjungpinang-Access-Stasiun-Laut, VLAN 115/150/151, guest /23, AP per gedung | `12-perluasan-tanjungpinang.pkt` |

> Jangan pasang ACL (Tahap 9 (kebijakan akses)) sebelum konektivitas dan layanan lulus.

## 17. Inter-Campus Link ke Kampus Batam (Tanjungpinang-ISP ke Batam-ISP)

Kampus Tanjungpinang tersambung ke Kampus Batam lewat **Tanjungpinang-ISP ↔ Batam-ISP** (`Gi0/1` di Tanjungpinang-ISP, `Gi0/2` di Batam-ISP Kampus Batam). Kampus Tanjungpinang punya Tanjungpinang-ISP dan PAT sendiri di Tanjungpinang-Edge (bagian 9 dan bagian 10), jadi tidak ada paste tambahan di sisi Tanjungpinang. Internet Kampus Tanjungpinang keluar lewat Tanjungpinang-ISP lalu ke Internet-Simulasi Kampus Batam (`198.51.100.10`). Konfigurasi final Batam-ISP dan Tanjungpinang-ISP sudah ada di CLI; tidak ada patch tambahan. Kerjakan Tahap 10 (koneksi antar-kampus) (bagian 16).

### 17.1 Parameter link

| Link | Subnet | Alamat |
|---|---|---|
| Tanjungpinang-Edge G0/2 ↔ Tanjungpinang-ISP G0/0 | `203.0.113.4/30` | Tanjungpinang-ISP `.5`, Tanjungpinang-Edge `.6` |
| Batam-ISP (Kampus Batam) G0/2 ↔ Tanjungpinang-ISP G0/1 | `203.0.113.8/30` | Batam-ISP `.9`, Tanjungpinang-ISP `.10` |

| Item | Nilai |
|---|---|
| Kabel | Copper **cross-over** (router ke router di PT), untuk kedua link |
| PAT | Masing-masing kampus di EDGE-nya sendiri. Tanjungpinang-Edge: `access-list 1` = `10.31.0.0/16`, outside `Gi0/2` |
| Default route Tanjungpinang-Edge | `ip route 0.0.0.0 0.0.0.0 203.0.113.5` |
| Route Tanjungpinang-ISP | `ip route 198.51.100.0 255.255.255.0 203.0.113.9` (ke Internet-Simulasi Kampus Batam) |
| Route Batam-ISP (Kampus Batam) | `ip route 203.0.113.4 255.255.255.252 203.0.113.10` (supaya balasan ke alamat PAT Kampus Tanjungpinang `203.0.113.6` kembali) |
| Internet Kampus Tanjungpinang | Internet-Simulasi Kampus Batam (`198.51.100.10`). Tidak ada Internet-Simulasi di Kampus Tanjungpinang |
| Akses antar-kampus privat (`10.30.x.x` ↔ `10.31.x.x`) | **Tidak ada.** Alamat privat kena PAT di EDGE dan tidak dirutekan di ISP. Itu disengaja |
| IPv6 antar-kampus | **Tidak dirutekan.** Link hanya IPv4. IPv6 SLAAC hanya diuji di dalam tiap kampus |

Jumlah port per router tetap muat: Batam-Edge dan Tanjungpinang-Edge masing-masing memakai `Gi0/0`–`Gi0/2`, Batam-ISP memakai `Gi0/0`–`Gi0/2` (Batam-Edge, Internet-Simulasi, Tanjungpinang-ISP), dan Tanjungpinang-ISP memakai `Gi0/0`–`Gi0/1`. Tidak perlu modul tambahan.

### 17.2 Konfigurasi final

Blok final Tanjungpinang-ISP ada di `cli-tanjungpinang.md` bagian 9. Tanjungpinang-ISP memakai `Gi0/0` ke Tanjungpinang-Edge dan `Gi0/1` ke Batam-ISP. Route `198.51.100.0/24` via `203.0.113.9` sudah termasuk. Di sisi Batam, Batam-ISP memakai `Gi0/2` ke Tanjungpinang-ISP dan route `203.0.113.4/30` via `203.0.113.10`.

### 17.3 Verifikasi inter-campus dan internet

```text
! Di Tanjungpinang-ISP
show ip interface brief
show ip route
ping 203.0.113.9
ping 198.51.100.10

! Di Batam-ISP (Kampus Batam)
show ip interface brief
show ip route 203.0.113.4
ping 203.0.113.10

! Di Tanjungpinang-Edge
show ip route 0.0.0.0
show ip nat translations
ping 203.0.113.5
```

Yang diharapkan:

| Pemeriksaan | Hasil |
|---|---|
| `show ip interface brief` di Batam-ISP dan Tanjungpinang-ISP | `Gi0/2` Batam-ISP = `203.0.113.9`, `Gi0/1` Tanjungpinang-ISP = `203.0.113.10`, keduanya `up/up` |
| `show ip route` di Tanjungpinang-ISP | `S 198.51.100.0/24` via `203.0.113.9` |
| `show ip route 203.0.113.4` di Batam-ISP | Route static (`S`) via `203.0.113.10` |
| `show ip route 0.0.0.0` di Tanjungpinang-Edge | Default route static (`S*`) via `203.0.113.5` |
| `ping` antar ujung tiap link | Berhasil (paket pertama boleh timeout karena ARP) |
| Ping dari PC Kampus Tanjungpinang ke `198.51.100.10` | Reply. `show ip nat translations` di Tanjungpinang-Edge menampilkan inside local `10.31.x.x` dan inside global `203.0.113.6` |
| `nslookup www.internet.test` dari klien Kampus Tanjungpinang | `198.51.100.10`, lalu `https://www.internet.test` terbuka |
| Ping dari PC Kampus Batam ke `198.51.100.10` (regresi) | Tetap reply. Link ISP–EDGE Kampus Batam tidak terganggu |
| Ping `10.31.x.x` ↔ `10.30.x.x` | **Gagal.** Memang tidak ada akses privat antar-kampus |
| Ping IPv6 antar-kampus | Gagal. Memang tidak dirutekan |

### 17.4 Jebakan saat menghubungkan dua kampus

1. **NAT di Tanjungpinang-Edge:** `Gi0/0` dan `Gi0/1` harus `ip nat inside`, `Gi0/2` harus `ip nat outside`, dan `access-list 1` harus `10.31.0.0/16`. Tanpa itu trafik Kampus Tanjungpinang keluar dengan alamat privat dan tidak ada balasan.
2. **Dua route kunci:** `203.0.113.4/30` di Batam-ISP dan `198.51.100.0/24` di Tanjungpinang-ISP. Kalau salah satu hilang, ping dari Kampus Tanjungpinang ke `198.51.100.10` timeout walau link `up/up`.
3. **Kabel:** semua link router ke router memakai kabel **cross-over** (copper).
4. **Jangan menyiasati dengan route privat di ISP.** Menambah `10.30.0.0/16` atau `10.31.0.0/16` di ISP membuat ISP merutekan alamat privat dan merusak model "ISP tidak tahu jaringan kampus". Kalau akses privat antar-kampus nanti dibutuhkan, itu desain terpisah (misalnya tunnel EDGE ke EDGE), bukan bagian dokumen ini.
5. **Fallback NAT:** kalau PT menolak `ip nat inside source list 1 ... overload` di Tanjungpinang-Edge, pakai route statis: di Tanjungpinang-ISP `ip route 10.31.0.0 255.255.0.0 203.0.113.6`, di Batam-ISP `ip route 10.31.0.0 255.255.0.0 203.0.113.10`. Catat sebagai limitasi V12.
6. **Single point of failure:** internet Kampus Tanjungpinang bergantung pada satu link Tanjungpinang-ISP ↔ Batam-ISP, satu Internet-Simulasi, dan Batam-ISP Kampus Batam. Catat di SPOF register.
8. **Sticky MAC:** kalau topologi Kampus Tanjungpinang kamu salin dari file `.pkt` Kampus Batam (bukan dibangun dari nol), MAC sticky lama masih tersimpan dan PC baru bisa membuat port `err-disabled`. Bersihkan di semua access switch Kampus Tanjungpinang dengan `clear port-security sticky` (atau `clear port-security all`) lalu `shutdown` / `no shutdown` pada port yang err-disabled. Kalau PT menolak perintah itu, hapus baris `switchport port-security mac-address sticky <MAC>` dari running-config. Kalau access switch dibangun dari paste dokumen ini, langkah ini tidak diperlukan.

---

## 18. Perluasan Kampus Tanjungpinang: Tanjungpinang-Access-Asrama dan Tanjungpinang-Access-Stasiun-Laut

**Tanjungpinang-Access-Asrama** (management `10.31.99.15`):
- Uplink Gi0/1 ke Tanjungpinang-Core-1 F0/6, Gi0/2 ke Tanjungpinang-Core-2 F0/6. Trunk native 999, allowed 95,99.
- F0/1-F0/20 AP, access VLAN 99 (PT baseline; produksi VLAN 95).
- F0/21-F0/24 unused, VLAN 998, shutdown.

**Tanjungpinang-Access-Stasiun-Laut** (management `10.31.99.16`):
- Uplink Gi0/1 ke Tanjungpinang-Core-1 F0/7. Trunk native 999, allowed 115,95,99.
- Gi0/2 shutdown; tidak ada uplink kedua.
- F0/1 sensor VLAN 115, F0/2-F0/3 AP VLAN 99 (PT baseline; produksi VLAN 95).
- F0/4-F0/24 unused, VLAN 998, shutdown.

Blok final kedua switch ada di `cli-tanjungpinang.md` bagian 7A dan 7B.

## 19. Tahap 11 dan 12 (perluasan Batam dan Tanjungpinang)

**Tahap 11 (perluasan Batam) - Perluasan Kampus Batam:** lihat playbook Kampus Batam bagian 19.

**Tahap 12 (perluasan Tanjungpinang) - Perluasan Kampus Tanjungpinang:**
1. Tambah Tanjungpinang-Access-Asrama dan Tanjungpinang-Access-Stasiun-Laut (AP dan sensor), kabel uplink ke F0/6 dan F0/7. Jumlah AP aktual ada di tabel 12.5. Konfigurasi sensor Stasiun Laut ada di 13.4.
2. Tambah VLAN 115, 150, 151 dan SVI/HSRP; ubah guest 80 menjadi /23.
3. Tambah AP di setiap gedung dan AP outdoor (10 port di Tanjungpinang-Access-Rektorat-IT).
4. Uji single uplink Tanjungpinang-Access-Stasiun-Laut: link putus hanya mengisolasi stasiun.
5. Uji guest /23 dan asrama putra/putri.

---

## Changelog

- **1.9 - 12 Desember 2026:** Baseline PT 9.0.1 diselaraskan: WLC flat VLAN 99, management WLC VLAN 0/untagged, satu SSID unik per AP (`3TIMA-TJP-*`), AP static VLAN 99, client DHCP `WIFI-FLAT-VLAN99`. Desain produksi VLAN per gedung tetap.
- **1.8 - 11 Desember 2026:** PT 9.0.1 mengunci interface WLAN pada interface default; override interface per AP Group tidak tersedia. SSID mahasiswa dipecah per gedung (`Kampus-Mahasiswa-F1`-`Kampus-Mahasiswa-F4`, `Kampus-Mahasiswa-Pustaka`) dan SSID asrama dipecah (`Kampus-Asrama-Putra`, `Kampus-Asrama-Putri`); AP Group tetap dipakai untuk memilih WLAN per grup. Hasil uji GUI: beberapa WLAN bisa dipilih dalam satu AP Group, interface tidak bisa diubah.
- **1.7 - 10 Desember 2026:** Alur WLC dibuat linear (12.0-12.7); interface dinamis dan WLAN Guest dibuat manual, Port Number 1; AP Group per AP (7 grup Batam / 9 grup Tanjungpinang) dengan Kampus-Staf dan Kampus-Tamu di setiap grup, default-group kosong; jumlah AP PT 15 (Batam 7, Tanjungpinang 8); limitasi wizard WLC tidak membuat interface dinamis, limitasi PT memuat 15 AP total.
- **1.6 - 10 Desember 2026:** VLAN 90 diselaraskan ke `/23` (SVI, wildcard ACL, pool DHCP `corp-int`); VLAN 80 `/23` dan interface WLC VLAN 61/150/151 diverifikasi; tutorial WLC 3504 ditulis ulang mengikuti wizard PT 9.0.1; pool DHCP Wi-Fi (`mhs-f1`-`mhs-f4`, `pustaka`, `asrama-putra`, `asrama-putri`) dan Tanjungpinang-Laptop-Asrama dilengkapi; temuan audit playbook diselesaikan.
- **1.5 - 5 Desember 2026:** Baseline 1.5.

*Akhir dokumen - panduan build Kampus Tanjungpinang.*
