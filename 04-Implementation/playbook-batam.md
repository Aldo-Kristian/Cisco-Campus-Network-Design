# 3TIMA Campus Network — Device Configuration Playbook

> **Singkatan:** WLC = Wireless LAN Controller (pengendali Wi-Fi); VLAN = Virtual Local Area Network; ACL = Access Control List (daftar kendali akses); DHCP = Dynamic Host Configuration Protocol; DNS = Domain Name System; HSRP = Hot Standby Router Protocol; DMZ = Demilitarized Zone (zona terisolasi); PoE = Power over Ethernet; PLC = Programmable Logic Controller; SSID = Service Set Identifier (nama Wi-Fi).

**Konfigurasi CLI lengkap per device + panduan GUI untuk Cisco Packet Tracer**

| Item | Nilai |
|---|---|
| Project | SRWE Final Project - Class A |
| Skenario | 3TIMA Campus Network |
| Versi | 1.8 |
| Tanggal | 11 Desember 2026 |
| Status | Panduan build dan GUI. Konfigurasi final per device ada di `cli-batam.md` dan `cli-tanjungpinang.md`; bagian yang belum diuji berstatus Planned |

---

> **Sumber konfigurasi.** Dokumen ini menjelaskan urutan build, langkah GUI, dan verifikasi. Blok CLI final ada di `cli-batam.md` (Kampus Batam) dan `cli-tanjungpinang.md` (Kampus Tanjungpinang). Kalau blok di playbook berbeda dengan CLI, CLI yang dipakai.
>
> Kampus Batam (`10.30.x.x`) dan Kampus Tanjungpinang (`10.31.x.x`) adalah dua kampus mandiri. Masing-masing punya core, edge, ISP, dan Batam-WLC sendiri. Tidak ada akses privat antar-kampus; internet Kampus Tanjungpinang lewat Tanjungpinang-ISP ke Batam-ISP Kampus Batam.

## Daftar Isi

1. [Cara Memakai Dokumen Ini](#1-cara-memakai-dokumen-ini)
2. [Peta Device: CLI vs GUI](#2-peta-device-cli-vs-gui)
3. [Ringkasan Addressing](#3-ringkasan-addressing)
4. [Blok Bersama (dipakai banyak device)](#4-blok-bersama)
5. [Batam-Core-1](#5-batam-core-1)
6. [Batam-Core-2](#6-batam-core-2)
7. [Batam-Access-FTIM + Batam-Access-FTDS + Batam-Access-FMPL + Batam-Access-FBPI](#7-batam-access-ftim--batam-access-ftds--batam-access-fmpl--batam-access-fbpi)
8. [Batam-Access-Rektorat-IT](#8-batam-access-rektorat-it)
9. [Batam-Edge](#9-batam-edge)
10. [Batam-ISP](#10-batam-isp)
11. [Server-PT: Batam-Server-DHCP-DNS, Batam-Server-Web-Portal, Batam-Server-Portal-Riset-DMZ, Internet-Simulasi (GUI)](#11-server-pt-gui)
12. [Batam-WLC 3504 + AP 3702i (GUI)](#12-batam-wlc-3504--ap-3702i-gui)
13. [Endpoint: PC & Laptop (GUI)](#13-endpoint-pc--laptop-gui)
14. [Verifikasi](#14-verifikasi)
15. [Log Limitasi PT](#15-log-limitasi-pt)
16. [Urutan Build (Tahap 1-12)](#16-urutan-build-tahap-1-12)
17. [Inter-Campus Link ke Kampus Tanjungpinang](#17-inter-campus-link-ke-kampus-tanjungpinang-batam-isp-ke-tanjungpinang-isp)
18. [Perluasan Kampus Batam: Batam-Access-Perpustakaan dan Batam-Access-Asrama](#18-perluasan-kampus-batam-batam-access-perpustakaan-dan-batam-access-asrama)
19. [Tahap 11 dan 12 (perluasan Batam dan Tanjungpinang)](#19-tahap-11-dan-12-perluasan-batam-dan-tanjungpinang)

---

## 1. Cara Memakai Dokumen Ini

- Buka tab **CLI** di tiap router/switch (atau **Config → CLI**), lalu paste per blok. Masuk dulu dengan `enable` → `configure terminal`.
- Setiap device punya **urutan paste** di bagian atasnya. Ikuti urutannya persis.
- **ACL dan pembatasan VTY sengaja dipisah** ke blok "Tahap 9 (kebijakan akses)" dan dipasang **paling akhir**. Kalau ACL dipasang terlalu awal, kamu tidak bisa membedakan masalah konektivitas dengan masalah policy.
- Blok per device dipaste **berurutan dalam satu sesi config mode**. Hanya Batasi remote login hanya dari PC pengelola jaringan yang menutup dengan `end` + `write memory`. Pengecualian: Ganti template memori switch untuk IPv6 punya sesi sendiri karena butuh `reload`.
- Simpan file `.pkt` di tiap akhir fase (lihat bagian 16).
- **Batam-Core-1/2 wajib ganti template SDM dulu** (Ganti template memori switch untuk IPv6 di bagian 4, butuh `reload`). Template bawaan `desktop default` menolak semua konfigurasi IPv6. Access switch 2960 tidak perlu.
- Fitur yang **ditolak PT** (misalnya DHCP snooping di sebagian image 2960) **jangan diklaim berhasil**. Catat di bagian 15. Untuk IPv6 di core, pastikan dulu SDM sudah dual sebelum menyimpulkan fitur tidak didukung.
- Password `class` hanya untuk lab. Jangan dipakai di jaringan sungguhan.
- Model yang diasumsikan: Batam-Core-1/2 = **3560-24PS**, Batam-Access-* = **2960-24TT**, Batam-Edge/Batam-ISP = **2911**.

> Kalau PT menolak sebuah perintah, jangan langsung menyimpulkan salah ketik. Cek dulu apakah itu fitur yang tidak didukung (bagian 15), atau prasyaratnya belum aktif (contoh: SDM template untuk IPv6).

---

## 2. Peta Device: CLI vs GUI

| Device | Model PT | Cara konfigurasi |
|---|---|---|
| Batam-Core-1, Batam-Core-2 | Cisco 3560-24PS | CLI |
| Batam-Access-FTIM, Batam-Access-FTDS, Batam-Access-FMPL, Batam-Access-FBPI, Batam-Access-Rektorat-IT, Batam-Access-Perpustakaan, Batam-Access-Asrama | Cisco 2960-24TT | CLI |
| Batam-Edge, Batam-ISP | Cisco 2911 | CLI |
| Batam-Server-DHCP-DNS, Batam-Server-Web-Portal, Batam-Server-Portal-Riset-DMZ, Internet-Simulasi | Server-PT | GUI saja (Desktop + Services) |
| Batam-WLC | Cisco Batam-WLC 3504 | GUI saja (browser HTTPS dari Batam-PC-Pengelola-Jaringan) |
| APs (56 secara desain, 7 di PT) | Cisco 3702i Aironet Lightweight AP | GUI saja (join via DHCP option 150) |
| Batam-PC-FTIM, Batam-PC-FTDS, Batam-PC-FMPL, Batam-PC-FBPI, Batam-PC-Administrasi-Kampus, Batam-PC-Perpustakaan, Batam-PC-Pengelola-Jaringan, Batam-PC-Lab-Siber, Batam-PLC-Lab-Industri | PC-PT | GUI saja (Desktop) |
| Batam-Laptop-Staf, Batam-Laptop-Tamu, Batam-Laptop-Asrama | Laptop-PT | GUI saja (Desktop + Config) |

---

## 3. Ringkasan Addressing

### VLAN dan HSRP

| VLAN | Nama Batam / Tanjungpinang | Subnet Batam | Subnet Tanjungpinang | HSRP Active |
|---:|---|---|---|---|
| 10 | KABEL-FTIM / KABEL-FKP | 10.30.10.0/24 | 10.31.10.0/24 | Batam-Core-1 / Tanjungpinang-Core-1 |
| 20 | KABEL-FTDS / KABEL-FPP | 10.30.20.0/24 | 10.31.20.0/24 | Batam-Core-2 / Tanjungpinang-Core-2 |
| 30 | KABEL-FMPL / KABEL-FAPP | 10.30.30.0/24 | 10.31.30.0/24 | Batam-Core-1 / Tanjungpinang-Core-1 |
| 40 | KABEL-FBPI / KABEL-FKBM | 10.30.40.0/24 | 10.31.40.0/24 | Batam-Core-2 / Tanjungpinang-Core-2 |
| 50 | KABEL-ADMINISTRASI | 10.30.50.0/24 | 10.31.50.0/24 | Batam-Core-1 / Tanjungpinang-Core-1 |
| 60 | KABEL-PERPUSTAKAAN | 10.30.60.0/24 | 10.31.60.0/24 | Batam-Core-2 / Tanjungpinang-Core-2 |
| 70 | SERVER-INTERNAL | 10.30.70.0/24 | 10.31.70.0/24 | Batam-Core-1 / Tanjungpinang-Core-1 |
| 80 | WIFI-TAMU | 10.30.80.0/24 | 10.31.80.0/23 | Batam-Core-2 / Tanjungpinang-Core-2 |
| 90 | WIFI-STAF | 10.30.90.0/23 | 10.31.90.0/23 | Batam-Core-1 / Tanjungpinang-Core-1 |
| 95 | MANAJEMEN-AP | 10.30.95.0/24 | 10.31.95.0/24 | Batam-Core-1 / Tanjungpinang-Core-1 |
| 99 | MANAJEMEN-PERANGKAT | 10.30.99.0/24 | 10.31.99.0/24 | Batam-Core-2 / Tanjungpinang-Core-2 |
| 11 | WIFI-MAHASISWA-FTIM | 10.30.128.0/22 | 10.31.128.0/22 | Batam-Core-1 / Tanjungpinang-Core-1 |
| 21 | WIFI-MAHASISWA-FTDS | 10.30.132.0/22 | 10.31.132.0/22 | Batam-Core-2 / Tanjungpinang-Core-2 |
| 31 | WIFI-MAHASISWA-FMPL | 10.30.136.0/22 | 10.31.136.0/22 | Batam-Core-1 / Tanjungpinang-Core-1 |
| 41 | WIFI-MAHASISWA-FBPI | 10.30.140.0/22 | 10.31.140.0/22 | Batam-Core-2 / Tanjungpinang-Core-2 |
| 61 | WIFI-PERPUSTAKAAN | 10.30.144.0/22 | 10.31.144.0/23 | Batam-Core-2 / Tanjungpinang-Core-2 |
| 71 | SERVER-DMZ | 10.30.71.0/24 | - | Batam-Core-1 |
| 110 | LAB-INDUSTRI | 10.30.110.0/24 | - | Batam-Core-1 |
| 120 | LAB-SIBER | 10.30.120.0/24 | - | Batam-Core-2 |
| 150 | WIFI-ASRAMA / WIFI-ASRAMA-PUTRA | 10.30.148.0/23 | 10.31.148.0/22 | Batam-Core-2 / Tanjungpinang-Core-2 |
| 151 | WIFI-ASRAMA-PUTRI | - | 10.31.152.0/22 | Tanjungpinang-Core-1 |
| 115 | STASIUN-LAUT | - | 10.31.115.0/24 | Tanjungpinang-Core-1 |
| 100 | TRANSIT-INTI | 10.30.100.8/30 | 10.31.100.8/30 | tanpa HSRP |
| 998 | TIDAK-DIPAKAI | port tidak dipakai | port tidak dipakai | - |
| 999 | NATIVE-TRUNK | native VLAN trunk | native VLAN trunk | - |

Wi-Fi client VLANs (11, 21, 31, 41, 61, 150, 151) tidak ditulis di switch access biasa. Port AP memakai access VLAN 95; VLAN klien hanya lewat trunk Batam-WLC ke core.

### Link routed dan alamat penting

| Link | Subnet | Alamat |
|---|---|---|
| Batam-Core-1 F0/24 ↔ Batam-Edge G0/0 | 10.30.100.0/30 | CORE `.1`, EDGE `.2` |
| Batam-Core-2 F0/24 ↔ Batam-Edge G0/1 | 10.30.100.4/30 | CORE `.5`, EDGE `.6` |
| Tanjungpinang-Core-1 F0/24 ↔ Tanjungpinang-Edge G0/0 | 10.31.100.0/30 | CORE `.1`, EDGE `.2` |
| Tanjungpinang-Core-2 F0/24 ↔ Tanjungpinang-Edge G0/1 | 10.31.100.4/30 | CORE `.5`, EDGE `.6` |
| Batam-Edge G0/2 ↔ Batam-ISP G0/0 | 203.0.113.0/30 | ISP `.1`, EDGE `.2` |
| Tanjungpinang-Edge G0/2 ↔ Tanjungpinang-ISP G0/0 | 203.0.113.4/30 | Tanjungpinang-ISP `.5`, Tanjungpinang-Edge `.6` |
| Batam-ISP G0/1 ↔ Internet-Simulasi | 198.51.100.0/24 | ISP `.1`, Internet-Simulasi `.10` |
| Batam-ISP G0/2 ↔ Tanjungpinang-ISP G0/1 | 203.0.113.8/30 | ISP `.9`, Tanjungpinang-ISP `.10` |

| Device | IP management Kampus Batam | IP management Kampus Tanjungpinang |
|---|---|---|
| Batam-Access-FTIM / Batam-Access-FTDS / Batam-Access-FMPL / Batam-Access-FBPI | 10.30.99.10 / .11 / .12 / .13 | 10.31.99.10 / .11 / .12 / .13 |
| Batam-Access-Rektorat-IT | 10.30.99.14 | 10.31.99.14 |
| Batam-Access-Perpustakaan / Batam-Access-Asrama | 10.30.99.15 / .16 | - |
| Tanjungpinang-Access-Asrama / Tanjungpinang-Access-Stasiun-Laut | - | 10.31.99.15 / .16 |
| Batam-WLC | 10.30.99.20 | 10.31.99.20 |
| Batam-PC-Pengelola-Jaringan | 10.30.99.30 | 10.31.99.30 |
| AP (DHCP `AP-UTAMA-VLAN95`) | 10.30.95.10-.250 | 10.31.95.10-.250 |
| Batam-Server-DHCP-DNS / Batam-Server-Web-Portal | 10.30.70.10 / 10.30.70.12 | 10.31.70.10 / 10.31.70.12 |
| Batam-Server-Portal-Riset-DMZ | 10.30.71.10 | - |
| Internet-Simulasi | 198.51.100.10 | 198.51.100.10 |

### Prefix IPv6 (SLAAC)

Batam prefix `2001:DB8:3000::/48`, Tanjungpinang prefix `2001:DB8:3001::/48`. Setiap VLAN memakai `/64`. DHCPv6 tidak dipakai (limitasi limitasi DHCPv6 tidak didukung). IPv6 tidak memakai HSRP; pengirim RA adalah core yang HSRP-Active untuk VLAN tersebut. Hanya VLAN 10-60 yang punya IPv6; VLAN tambahan IPv4 saja.

| VLAN | Nama Batam / Tanjungpinang | Prefix Batam | Prefix Tanjungpinang | Pengirim RA | Status |
|---:|---|---|---|---|---|
| 10 | KABEL-FTIM / KABEL-FKP | `2001:DB8:3000:10::/64` | `2001:DB8:3001:10::/64` | Batam-Core-1 / Tanjungpinang-Core-1 | Implemented, verifikasi klien tertunda |
| 20 | KABEL-FTDS / KABEL-FPP | `2001:DB8:3000:20::/64` | `2001:DB8:3001:20::/64` | Batam-Core-2 / Tanjungpinang-Core-2 | Implemented, verifikasi klien tertunda |
| 30 | KABEL-FMPL / KABEL-FAPP | `2001:DB8:3000:30::/64` | `2001:DB8:3001:30::/64` | Batam-Core-1 / Tanjungpinang-Core-1 | Planned |
| 40 | KABEL-FBPI / KABEL-FKBM | `2001:DB8:3000:40::/64` | `2001:DB8:3001:40::/64` | Batam-Core-2 / Tanjungpinang-Core-2 | Planned |
| 50 | KABEL-ADMINISTRASI | `2001:DB8:3000:50::/64` | `2001:DB8:3001:50::/64` | Batam-Core-1 / Tanjungpinang-Core-1 | Planned |
| 60 | KABEL-PERPUSTAKAAN | `2001:DB8:3000:60::/64` | `2001:DB8:3001:60::/64` | Batam-Core-2 / Tanjungpinang-Core-2 | Planned |

VLAN 70, 80, 90, 99 dan semua VLAN tambahan tidak punya IPv6. Status Planned diubah menjadi Implemented hanya setelah konfigurasi diterima dan klien terbukti dapat alamat SLAAC.

---

## 4. Blok Bersama

Blok-blok ini dipakai berulang oleh beberapa device. Ganti `<DEVICE>` dengan hostname-nya.

### Ganti template memori switch untuk IPv6 — SDM template (hanya Batam-Core-1 dan Batam-Core-2, Tahap 2 (konfigurasi dasar))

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

### Pengaturan dasar router — Baseline ROUTER (Batam-Edge)

Sama seperti Pengaturan dasar switch, tetapi **tanpa** dua baris terakhir (`vtp mode transparent` dan `spanning-tree mode rapid-pvst`).

### Batasi remote login hanya dari PC pengelola jaringan — Pembatasan VTY (Tahap 9 (kebijakan akses), dipasang paling akhir)

Hanya **Batam-PC-Pengelola-Jaringan (10.30.99.30)** yang boleh SSH. Pasang di semua IOS device kecuali Batam-ISP.

```text
ip access-list standard ACL-AKSES-REMOTE-ADMIN
 permit host 10.30.99.30
line vty 0 4
 access-class ACL-AKSES-REMOTE-ADMIN in
line vty 5 15
 access-class ACL-AKSES-REMOTE-ADMIN in
end
write memory
```

### Aturan akses antar-jaringan (ACL IPv4) — Policy ACL di kedua core (Tahap 9 (kebijakan akses), identik di Batam-Core-1 dan Batam-Core-2)

Nama dan isi ACL **harus sama persis** di kedua core. Itu bagian dari requirement.

```text
ip access-list extended ACL-FAKULTAS-MASUK
 permit udp any eq 68 any eq 67
 permit icmp any any echo-reply
 permit icmp any 10.30.10.0 0.0.0.255
 permit icmp any 10.30.20.0 0.0.0.255
 permit icmp any 10.30.30.0 0.0.0.255
 permit icmp any 10.30.40.0 0.0.0.255
 permit icmp any 10.30.60.0 0.0.0.255
 permit icmp any 10.30.90.0 0.0.1.255
 permit udp any host 10.30.70.10 eq 53
 permit tcp any host 10.30.70.12 eq 443
 permit icmp any 10.30.70.0 0.0.0.255
 deny   ip any 10.30.10.0 0.0.0.255
 deny   ip any 10.30.20.0 0.0.0.255
 deny   ip any 10.30.30.0 0.0.0.255
 deny   ip any 10.30.40.0 0.0.0.255
 deny   ip any 10.30.50.0 0.0.0.255
 deny   ip any 10.30.60.0 0.0.0.255
 deny   ip any 10.30.70.0 0.0.0.255
 deny   ip any 10.30.80.0 0.0.0.255
 deny   ip any 10.30.90.0 0.0.1.255
 deny   ip any 10.30.99.0 0.0.0.255
 permit ip any any

ip access-list extended ACL-ADMINISTRASI-MASUK
 permit udp any eq 68 any eq 67
 permit icmp any any echo-reply
 permit icmp any 10.30.10.0 0.0.0.255
 permit icmp any 10.30.20.0 0.0.0.255
 permit icmp any 10.30.30.0 0.0.0.255
 permit icmp any 10.30.40.0 0.0.0.255
 permit icmp any 10.30.60.0 0.0.0.255
 permit icmp any 10.30.90.0 0.0.1.255
 permit udp any host 10.30.70.10 eq 53
 permit tcp any host 10.30.70.12 eq 443
 permit icmp any 10.30.70.0 0.0.0.255
 deny   ip any 10.30.10.0 0.0.0.255
 deny   ip any 10.30.20.0 0.0.0.255
 deny   ip any 10.30.30.0 0.0.0.255
 deny   ip any 10.30.40.0 0.0.0.255
 deny   ip any 10.30.60.0 0.0.0.255
 deny   ip any 10.30.70.0 0.0.0.255
 deny   ip any 10.30.80.0 0.0.0.255
 deny   ip any 10.30.90.0 0.0.1.255
 deny   ip any 10.30.99.0 0.0.0.255
 permit ip any any

ip access-list extended ACL-PERPUSTAKAAN-MASUK
 permit udp any eq 68 any eq 67
 permit icmp any any echo-reply
 permit icmp any 10.30.60.0 0.0.0.255
 permit udp any host 10.30.70.10 eq 53
 permit tcp any host 10.30.70.12 eq 443
 permit icmp any 10.30.70.0 0.0.0.255
 deny   ip any 10.30.0.0 0.0.255.255
 permit ip any any

ip access-list extended ACL-TAMU-MASUK
 permit udp any eq 68 any eq 67
 permit icmp any any echo-reply
 permit icmp any 10.30.80.0 0.0.0.255
 permit udp any host 10.30.70.10 eq 53
 permit tcp any host 10.30.70.12 eq 443
 deny   ip any 10.30.0.0 0.0.255.255
 permit ip any any

ip access-list extended ACL-STAF-MASUK
 permit udp any eq 68 any eq 67
 permit icmp any any echo-reply
 permit icmp any 10.30.10.0 0.0.0.255
 permit icmp any 10.30.20.0 0.0.0.255
 permit icmp any 10.30.30.0 0.0.0.255
 permit icmp any 10.30.40.0 0.0.0.255
 permit icmp any 10.30.60.0 0.0.0.255
 permit udp any host 10.30.70.10 eq 53
 permit tcp any host 10.30.70.12 eq 443
 permit icmp any 10.30.70.0 0.0.0.255
 deny   ip any 10.30.10.0 0.0.0.255
 deny   ip any 10.30.20.0 0.0.0.255
 deny   ip any 10.30.30.0 0.0.0.255
 deny   ip any 10.30.40.0 0.0.0.255
 deny   ip any 10.30.50.0 0.0.0.255
 deny   ip any 10.30.60.0 0.0.0.255
 deny   ip any 10.30.70.0 0.0.0.255
 deny   ip any 10.30.80.0 0.0.0.255
 deny   ip any 10.30.99.0 0.0.0.255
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
> - **Antar-VLAN client hanya ICMP yang lolos.** `ACL-FAKULTAS-MASUK`, `ACL-ADMINISTRASI-MASUK`, dan `ACL-STAF-MASUK` memuat `deny ip` ke segmen client setelah baris `permit icmp`, sehingga TCP/UDP antar-VLAN client jatuh ke `deny`, sementara internet tetap lewat `permit ip any any` terakhir. Ini mengikuti policy matrix "ICMP only". Kalau matrix proyekmu mengizinkan semua trafik antar-VLAN client, hapus baris `deny ip any 10.30.x.0 ...` itu dari ketiga ACL di **kedua core** (isi tetap harus identik).
> - **IPv6 ACL ada di Aturan akses antar-jaringan (ACL IPv6) (validated), bukan di Aturan akses antar-jaringan (ACL IPv4).** Lihat Aturan akses antar-jaringan (ACL IPv6) di bawah.

### ACL yang hanya ada di CLI

Aturan akses antar-jaringan (ACL IPv4) di playbook adalah ACL dasar per-VLAN; versi final lengkap mengikuti CLI. Tabel ini hanya pointer, bukan salinan konfigurasi.

| Nama ACL | Dipasang di SVI/VLAN | Bagian CLI |
|---|---|---|
| `ACL-WIFI-MAHASISWA-MASUK` | VLAN 11, 21, 31, 41, 61 | `cli-batam.md` bagian 1-2 (Batam-Core-1/Batam-Core-2), blok ACL global |
| `ACL-ASRAMA-MASUK` | VLAN 150 | `cli-batam.md` bagian 1-2 (Batam-Core-1/Batam-Core-2), blok ACL global |
| `ACL-AP-MASUK` | VLAN 95 | `cli-batam.md` bagian 1-2 (Batam-Core-1/Batam-Core-2), blok ACL global |
| `ACL-DMZ-MASUK` | VLAN 71 | `cli-batam.md` bagian 1-2 (Batam-Core-1/Batam-Core-2), blok ACL global |
| `ACL-LAB-INDUSTRI-MASUK` | VLAN 110 | `cli-batam.md` bagian 1-2 (Batam-Core-1/Batam-Core-2), blok ACL global |
| `ACL-LAB-SIBER-MASUK` | VLAN 120 | `cli-batam.md` bagian 1-2 (Batam-Core-1/Batam-Core-2), blok ACL global |

> **HSRP 95/110:** ACL `ACL-AP-MASUK` dan `ACL-LAB-INDUSTRI-MASUK` harus mengizinkan HSRP (`permit udp any any eq 1985` dan `permit ip any 224.0.0.0 0.0.0.255`) sebelum `deny ip any any`. Tanpa itu kedua core tetap Active. **Live 2026-12-12:** VLAN 95/110 Batam-Core-1 Active, Batam-Core-2 Standby; STP VLAN 11 root Batam-Core-1, VLAN 60 root Batam-Core-2; Po1 LACP `SU/P`.

### Aturan akses antar-jaringan (ACL IPv6) — IPv6 ACL (validated, pasang di kedua core)

**Status: validated** di Batam-Core-1 dan Batam-Core-2. `ipv6 access-list` dan `ipv6 traffic-filter` diterima setelah Ganti template memori switch untuk IPv6 (SDM `dual-ipv4-and-ipv6`). Penolakan awal hanya karena template `desktop default`, bukan kurangnya dukungan ACL IPv6. Jalankan **hanya setelah** Ganti template memori switch untuk IPv6 dan bagian 5.4 / 6.4 berhasil. Isi identik di kedua core. Blok ini dipaste di config mode, sesudah Aturan akses antar-jaringan (ACL IPv4) dan sebelum Batasi remote login hanya dari PC pengelola jaringan.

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
> **Bukti limitasi IPv6 ACL awalnya ditolak template desktop default / paritas keamanan IPv6:** simpan output ketiga perintah di atas dari Batam-Core-1 dan Batam-Core-2 sebagai lampiran. Jangan klaim filtering aktif tanpa bukti ini.
>
> **Versi tambahan VLAN 30–60:** blok paste terpisah (SVI + filter, per core) ada di **Perluasan IPv6 untuk VLAN fakultas 3 sampai 6** pada bagian 5.4 (Batam-Core-1) dan 6.4 (Batam-Core-2).

---

> **Konfigurasi final per device ada di file CLI.** Bagian 5-10 menjelaskan urutan build dan verifikasi. Blok konfigurasi final ada di `cli-batam.md` (Kampus Batam) dan `cli-tanjungpinang.md` (Kampus Tanjungpinang); kalau ada perbedaan, CLI yang dipakai.

## 5. Batam-Core-1

**Urutan paste:** Ganti template memori switch untuk IPv6 (SDM + `reload`) → Pengaturan dasar switch (`hostname Batam-Core-1`) → 5.1 → 5.2 → 5.3 → 5.4 (Fase IPv6) → Aturan akses antar-jaringan (ACL IPv4) → Aturan akses antar-jaringan (ACL IPv6) → Batasi remote login hanya dari PC pengelola jaringan → `write memory`

### 5.1 VLAN database dan Layer 2 (Tahap 3 (Layer 2))

```text
ip routing

vlan 10
 name KABEL-FTIM
vlan 20
 name KABEL-FTDS
vlan 30
 name KABEL-FMPL
vlan 40
 name KABEL-FBPI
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
 description LACP member to Batam-Core-2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10-99,100,110,120,150
 switchport nonegotiate
 channel-group 1 mode active
 no shutdown

interface Port-channel1
 description Core-to-Core EtherChannel (carries VLAN 100)
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10-99,100,110,120,150
 switchport nonegotiate

! ---- Trunk ke access switch (VLAN 100 TIDAK diizinkan) + Root Guard ----
interface FastEthernet0/1
 description Trunk to Batam-Access-FTIM G0/1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10,95,99,110
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
interface FastEthernet0/2
 description Trunk to Batam-Access-FTDS G0/1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 20,95,99,120
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
interface FastEthernet0/3
 description Trunk to Batam-Access-FMPL G0/1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 30,95,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
interface FastEthernet0/4
 description Trunk to Batam-Access-FBPI G0/1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 40,95,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
interface FastEthernet0/5
 description Trunk to Batam-Access-Rektorat-IT G0/1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 50,60,70,71,80,90,95,99,11,21,31,41,61,150
 switchport nonegotiate
 spanning-tree guard root
 no shutdown

! ---- Port tidak dipakai ----
interface range FastEthernet0/8 - 23
 switchport mode access
 switchport access vlan 998
 shutdown

! ---- STP root: primary untuk VLAN 10,30,50,70,90 ----
spanning-tree vlan 10,30,50,70,90 root primary
spanning-tree vlan 20,40,60,80,99 root secondary
```

> Setelah ini jalankan `show etherchannel summary` dan `show etherchannel port-channel`. Po1 harus berstatus **SU** dengan Gi0/1 dan Gi0/2 berstatus **P**. Status live 2026-12-12: Po1 **SU** dengan Gi0/1 dan Gi0/2 **P** (LACP `mode active`). `show lacp neighbor` tidak didukung PT 9.0.1; verifikasi memakai `show etherchannel summary`. Lihat T1 untuk recovery.

### 5.2 Layer 3: SVI, HSRP, routed port, routing (Tahap 4 (Layer 3) dan E)

```text
! ---- Active: VLAN 10, 30, 50, 70, 90 (priority 110) ----
interface Vlan10
 description KABEL-FTIM - HSRP active
 ip address 10.30.10.2 255.255.255.0
 standby 10 ip 10.30.10.1
 standby 10 priority 110
 standby 10 preempt
 ip helper-address 10.30.70.10
 no shutdown
interface Vlan30
 description KABEL-FMPL - HSRP active
 ip address 10.30.30.2 255.255.255.0
 standby 30 ip 10.30.30.1
 standby 30 priority 110
 standby 30 preempt
 ip helper-address 10.30.70.10
 no shutdown
interface Vlan50
 description KABEL-ADMINISTRASI - HSRP active
 ip address 10.30.50.2 255.255.255.0
 standby 50 ip 10.30.50.1
 standby 50 priority 110
 standby 50 preempt
 ip helper-address 10.30.70.10
 no shutdown
interface Vlan70
 description SERVER-INTERNAL - HSRP active (no helper)
 ip address 10.30.70.2 255.255.255.0
 standby 70 ip 10.30.70.1
 standby 70 priority 110
 standby 70 preempt
 no shutdown
interface Vlan90
 description WIFI-STAF - HSRP active
 ip address 10.30.90.2 255.255.254.0
 standby 90 ip 10.30.90.1
 standby 90 priority 110
 standby 90 preempt
 ip helper-address 10.30.70.10
 no shutdown

! ---- Standby: VLAN 20, 40, 60, 80, 99 (priority 100) ----
interface Vlan20
 description KABEL-FTDS - HSRP standby
 ip address 10.30.20.2 255.255.255.0
 standby 20 ip 10.30.20.1
 standby 20 priority 100
 standby 20 preempt
 ip helper-address 10.30.70.10
 no shutdown
interface Vlan40
 description KABEL-FBPI - HSRP standby
 ip address 10.30.40.2 255.255.255.0
 standby 40 ip 10.30.40.1
 standby 40 priority 100
 standby 40 preempt
 ip helper-address 10.30.70.10
 no shutdown
interface Vlan60
 description KABEL-PERPUSTAKAAN - HSRP standby
 ip address 10.30.60.2 255.255.255.0
 standby 60 ip 10.30.60.1
 standby 60 priority 100
 standby 60 preempt
 ip helper-address 10.30.70.10
 no shutdown
interface Vlan80
 description WIFI-TAMU - HSRP standby
 ip address 10.30.80.2 255.255.255.0
 standby 80 ip 10.30.80.1
 standby 80 priority 100
 standby 80 preempt
 ip helper-address 10.30.70.10
 no shutdown
interface Vlan99
 description MANAJEMEN-PERANGKAT - HSRP standby (no helper)
 ip address 10.30.99.2 255.255.255.0
 standby 99 ip 10.30.99.1
 standby 99 priority 100
 standby 99 preempt
 no shutdown

! ---- VLAN 100 transit: tanpa HSRP, tanpa ACL, tanpa helper ----
interface Vlan100
 description TRANSIT-INTI - floating default next-hop (Po1 only)
 ip address 10.30.100.9 255.255.255.252
 no shutdown

! ---- Routed link ke Batam-Edge ----
interface FastEthernet0/24
 description Routed link to Batam-Edge G0/0
 no switchport
 ip address 10.30.100.1 255.255.255.252
 no shutdown

! ---- Default route: utama via EDGE, cadangan via SVI 100 Batam-Core-2 ----
ip route 0.0.0.0 0.0.0.0 10.30.100.2
ip route 0.0.0.0 0.0.0.0 10.30.100.10 10
```

> **SVI tambahan:** SVI/HSRP VLAN 61, 71, 110, 120, dan 150 ada di CLI `cli-batam.md` bagian 1 (Batam-Core-1) dan bagian 2 (Batam-Core-2). Playbook tidak menyalin blok itu; CLI yang dipakai.

### 5.3 Verifikasi cepat sebelum lanjut

```text
show standby brief
show ip interface brief
show ip route
```

### 5.4 IPv6 (Tahap 7 (IPv6))

**Prasyarat:** Ganti template memori switch untuk IPv6 sudah aktif (`show sdm prefer` = `dual-ipv4-and-ipv6`). Batam-Core-1 mengirim RA untuk **VLAN 10, 30, dan 50** (SLAAC). RA untuk VLAN 20, 40, dan 60 di-suppress. VLAN 30–60 berstatus **Planned**: paste setelah VLAN 10/20 lulus uji.

```text
ipv6 unicast-routing

interface Vlan10
 ipv6 address 2001:DB8:3000:10::1/64
exit
interface Vlan20
 ipv6 address 2001:DB8:3000:20::1/64
 ipv6 nd ra suppress
exit

! ---- Ekspansi SLAAC VLAN 30/40/50/60 (Planned) ----
interface Vlan30
 ipv6 address 2001:DB8:3000:30::1/64
exit
interface Vlan40
 ipv6 address 2001:DB8:3000:40::1/64
 ipv6 nd ra suppress
exit
interface Vlan50
 ipv6 address 2001:DB8:3000:50::1/64
exit
interface Vlan60
 ipv6 address 2001:DB8:3000:60::1/64
 ipv6 nd ra suppress
exit
```

> Kalau `ipv6 unicast-routing` ditolak, cek `show sdm prefer` dulu. Kalau `ipv6 nd ra suppress` ditolak, coba `ipv6 nd suppress-ra` (sintaks image IOS yang lebih lama). Kalau masih gagal setelah SDM dual, catat sebagai limitasi limitasi DHCPv6 tidak didukung.
>
> **Status di lab:** SDM dual dan `ipv6 unicast-routing` sudah diterima di Batam-Core-1. Alamat IPv6 SVI VLAN 10/20 **belum diuji ulang**. SVI VLAN 30–60 **belum diterapkan** (Planned). Cek dengan `show ipv6 interface brief`.

**Perluasan IPv6 untuk VLAN fakultas 3 sampai 6 — Delta IPv6 khusus VLAN 30, 40, 50, 60 (Batam-Core-1, siap paste)**

Blok ini hanya menyentuh **VLAN 30, 40, 50, 60**. VLAN 10/20 (sudah terpasang) dan VLAN 70, 80, 90, 99 tidak disentuh. Tidak ada perubahan IPv4, HSRP, STP, EtherChannel, maupun ACL IPv4. Baris di bawah sama persis dengan ekspansi VLAN 30–60 di Konfigurasi IPv6 dan Perluasan IPv6 VLAN fakultas 3 sampai 6 Batam-Core-1, hanya dipisah supaya bisa dipaste sendiri. Kalau Konfigurasi IPv6/3 versi lengkap sudah dipaste, mengulang blok ini aman (alamat dan filter yang sama hanya ditimpa).

Batam-Core-1 mengirim RA untuk VLAN 30, 50. RA untuk VLAN 40, 60 di-suppress. Pola ini **sengaja kebalikan** dari Batam-Core-2: IPv6 tidak memakai HSRP, jadi hanya satu core yang jadi pengirim RA per VLAN.

| VLAN | Alamat SVI | RA | Filter |
|---:|---|---|---|
| 30 | `2001:DB8:3000:30::1/64` | aktif (mengirim RA) | `ACL-IPV6-KLIEN-MASUK` inbound |
| 40 | `2001:DB8:3000:40::1/64` | `ipv6 nd ra suppress` | `ACL-IPV6-KLIEN-MASUK` inbound |
| 50 | `2001:DB8:3000:50::1/64` | aktif (mengirim RA) | `ACL-IPV6-KLIEN-MASUK` inbound |
| 60 | `2001:DB8:3000:60::1/64` | `ipv6 nd ra suppress` | `ACL-IPV6-KLIEN-MASUK` inbound |

*Langkah 1 — cek prasyarat (mode exec):*

```text
show sdm prefer
show ipv6 access-list ACL-IPV6-KLIEN-MASUK
show standby brief
```

Yang diharapkan: SDM `dual-ipv4-and-ipv6`. `ACL-IPV6-KLIEN-MASUK` sudah ada dengan tiga baris (`permit icmp any any`, `permit udp any eq 546 any eq 547`, `deny ipv6 any any`). Di `show standby brief`, HSRP Active untuk VLAN 30 dan 50 = Batam-Core-1, VLAN 40 dan 60 = Batam-Core-2. Kalau `ACL-IPV6-KLIEN-MASUK` **sudah ada**, lewati Langkah 2.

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

! ---- Perluasan IPv6 untuk VLAN fakultas 3 sampai 6: SVI IPv6 VLAN 30/40/50/60 (Batam-Core-1) ----
ipv6 unicast-routing

interface Vlan30
 ipv6 address 2001:DB8:3000:30::1/64
exit
interface Vlan40
 ipv6 address 2001:DB8:3000:40::1/64
 ipv6 nd ra suppress
exit
interface Vlan50
 ipv6 address 2001:DB8:3000:50::1/64
exit
interface Vlan60
 ipv6 address 2001:DB8:3000:60::1/64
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

Status yang diharapkan di Batam-Core-1 (format teks PT bisa sedikit berbeda dari IOS asli):

| Perintah | Yang diharapkan |
|---|---|
| `show ipv6 interface brief` | `Vlan30`, `Vlan40`, `Vlan50`, `Vlan60` berstatus `[up/up]`, masing-masing dengan alamat `2001:DB8:3000:XX::1`. Tidak ada alamat IPv6 di Vlan70, Vlan80, Vlan90, Vlan99 |
| `show ipv6 interface vlan XX` | `IPv6 is enabled`, `Global unicast address(es): 2001:DB8:3000:XX::1, subnet is 2001:DB8:3000:XX::/64`, dan `Inbound access list ACL-IPV6-KLIEN-MASUK` |
| `show ipv6 interface vlan 30` dan `vlan 50` | RA **tidak** ter-suppress (muncul baris `ND router advertisements are sent every ...`) |
| `show ipv6 interface vlan 40` dan `vlan 60` | RA ter-suppress (muncul `ND RAs are suppressed`) |
| `show ipv6 access-list ACL-IPV6-KLIEN-MASUK` | Tiga baris ACL; hit counter `permit icmp` naik setelah klien ping SVI |
| `show running-config \| include ipv6 address` | Tepat **enam** alamat: VLAN 10, 20, 30, 40, 50, 60 |
| `show running-config \| include ipv6 traffic-filter` | Tepat **enam** baris `ipv6 traffic-filter ACL-IPV6-KLIEN-MASUK in` (VLAN 10–60), tidak ada di VLAN 70/80/90/99 |
| `show running-config \| include ipv6 nd` | `ipv6 nd ra suppress` untuk VLAN 40 dan 60 (ditambah VLAN 20 dari konfigurasi lama) |

Status VLAN 30–60 tetap **Planned** sampai klien (Batam-PC-FMPL, Batam-PC-FBPI, Batam-PC-Administrasi-Kampus, Batam-PC-Perpustakaan) terbukti dapat alamat SLAAC dan output di atas disimpan sebagai lampiran limitasi IPv6 ACL awalnya ditolak template desktop default / paritas keamanan IPv6. Setelah itu baru ubah menjadi **Implemented**.

---

## 6. Batam-Core-2

**Urutan paste:** Ganti template memori switch untuk IPv6 (SDM + `reload`) → Pengaturan dasar switch (`hostname Batam-Core-2`) → 6.1 → 6.2 → 6.3 → 6.4 (IPv6) → Aturan akses antar-jaringan (ACL IPv4) → Aturan akses antar-jaringan (ACL IPv6) → Batasi remote login hanya dari PC pengelola jaringan → `write memory`

### 6.1 VLAN database dan Layer 2 (Tahap 3 (Layer 2))

Isinya sama dengan Batam-Core-1 bagian 5.1. Satu-satunya beda ada di STP root di bagian akhir, jadi seluruh blok ditulis ulang supaya bisa langsung dipaste.

```text
ip routing

vlan 10
 name KABEL-FTIM
vlan 20
 name KABEL-FTDS
vlan 30
 name KABEL-FMPL
vlan 40
 name KABEL-FBPI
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
 description LACP member to Batam-Core-1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10-99,100,110,120,150
 switchport nonegotiate
 channel-group 1 mode active
 no shutdown

interface Port-channel1
 description Core-to-Core EtherChannel (carries VLAN 100)
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10-99,100,110,120,150
 switchport nonegotiate

interface FastEthernet0/1
 description Trunk to Batam-Access-FTIM G0/2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10,95,99,110
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
interface FastEthernet0/2
 description Trunk to Batam-Access-FTDS G0/2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 20,95,99,120
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
interface FastEthernet0/3
 description Trunk to Batam-Access-FMPL G0/2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 30,95,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
interface FastEthernet0/4
 description Trunk to Batam-Access-FBPI G0/2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 40,95,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
interface FastEthernet0/5
 description Trunk to Batam-Access-Rektorat-IT G0/2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 50,60,70,71,80,90,95,99,11,21,31,41,61,150
 switchport nonegotiate
 spanning-tree guard root
 no shutdown

interface range FastEthernet0/8 - 23
 switchport mode access
 switchport access vlan 998
 shutdown

! ---- STP root: primary untuk VLAN 20,40,60,80,99 ----
spanning-tree vlan 20,40,60,80,99 root primary
spanning-tree vlan 10,30,50,70,90 root secondary
```

### 6.2 Layer 3: SVI, HSRP, routed port, routing (Tahap 4 (Layer 3) dan E)

```text
! ---- Active: VLAN 20, 40, 60, 80, 99 (priority 110) ----
interface Vlan20
 description KABEL-FTDS - HSRP active
 ip address 10.30.20.3 255.255.255.0
 standby 20 ip 10.30.20.1
 standby 20 priority 110
 standby 20 preempt
 ip helper-address 10.30.70.10
 no shutdown
interface Vlan40
 description KABEL-FBPI - HSRP active
 ip address 10.30.40.3 255.255.255.0
 standby 40 ip 10.30.40.1
 standby 40 priority 110
 standby 40 preempt
 ip helper-address 10.30.70.10
 no shutdown
interface Vlan60
 description KABEL-PERPUSTAKAAN - HSRP active
 ip address 10.30.60.3 255.255.255.0
 standby 60 ip 10.30.60.1
 standby 60 priority 110
 standby 60 preempt
 ip helper-address 10.30.70.10
 no shutdown
interface Vlan80
 description WIFI-TAMU - HSRP active
 ip address 10.30.80.3 255.255.255.0
 standby 80 ip 10.30.80.1
 standby 80 priority 110
 standby 80 preempt
 ip helper-address 10.30.70.10
 no shutdown
interface Vlan99
 description MANAJEMEN-PERANGKAT - HSRP active (no helper; local DHCP pool AP-CADANGAN-VLAN99)
 ip address 10.30.99.3 255.255.255.0
 standby 99 ip 10.30.99.1
 standby 99 priority 110
 standby 99 preempt
 no shutdown

! ---- Standby: VLAN 10, 30, 50, 70, 90 (priority 100) ----
interface Vlan10
 description KABEL-FTIM - HSRP standby
 ip address 10.30.10.3 255.255.255.0
 standby 10 ip 10.30.10.1
 standby 10 priority 100
 standby 10 preempt
 ip helper-address 10.30.70.10
 no shutdown
interface Vlan30
 description KABEL-FMPL - HSRP standby
 ip address 10.30.30.3 255.255.255.0
 standby 30 ip 10.30.30.1
 standby 30 priority 100
 standby 30 preempt
 ip helper-address 10.30.70.10
 no shutdown
interface Vlan50
 description KABEL-ADMINISTRASI - HSRP standby
 ip address 10.30.50.3 255.255.255.0
 standby 50 ip 10.30.50.1
 standby 50 priority 100
 standby 50 preempt
 ip helper-address 10.30.70.10
 no shutdown
interface Vlan70
 description SERVER-INTERNAL - HSRP standby (no helper)
 ip address 10.30.70.3 255.255.255.0
 standby 70 ip 10.30.70.1
 standby 70 priority 100
 standby 70 preempt
 no shutdown
interface Vlan90
 description WIFI-STAF - HSRP standby
 ip address 10.30.90.3 255.255.254.0
 standby 90 ip 10.30.90.1
 standby 90 priority 100
 standby 90 preempt
 ip helper-address 10.30.70.10
 no shutdown

interface Vlan100
 description TRANSIT-INTI - floating default next-hop (Po1 only)
 ip address 10.30.100.10 255.255.255.252
 no shutdown

interface FastEthernet0/24
 description Routed link to Batam-Edge G0/1
 no switchport
 ip address 10.30.100.5 255.255.255.252
 no shutdown

ip route 0.0.0.0 0.0.0.0 10.30.100.6
ip route 0.0.0.0 0.0.0.0 10.30.100.9 10
```

> **SVI tambahan:** SVI/HSRP VLAN 61, 71, 110, 120, dan 150 ada di CLI `cli-batam.md` bagian 1 (Batam-Core-1) dan bagian 2 (Batam-Core-2). Playbook tidak menyalin blok itu; CLI yang dipakai.

### 6.3 DHCP cadangan untuk AP (Tahap 6 (layanan))

Pool utama AP adalah `AP-UTAMA-VLAN95` di VLAN 95 (lihat CLI). Blok `AP-CADANGAN-VLAN99` di bawah adalah cadangan di VLAN 99. Ini yang mendemonstrasikan `ip dhcp excluded-address` sungguhan, karena Server-PT tidak punya exclusion list.

```text
ip dhcp excluded-address 10.30.99.1 10.30.99.99
ip dhcp excluded-address 10.30.99.120 10.30.99.254

ip dhcp pool AP-CADANGAN-VLAN99
 network 10.30.99.0 255.255.255.0
 default-router 10.30.99.1
 option 150 ip 10.30.99.20
 lease 0 8
```

> **Catatan:** `option 43` diganti **`option 150`**. PT 9.0.1 menerima command ini, tetapi AP 3702i bisa tetap tidak join. Verifikasi di WLC; jika AP tetap `0.0.0.0`, gunakan fallback IP statis/controller manual atau pindahkan AP ke VLAN 99.

### 6.4 IPv6 (Tahap 7 (IPv6))

**Prasyarat:** Ganti template memori switch untuk IPv6 sudah aktif di Batam-Core-2 (sudah berhasil di lab). Batam-Core-2 mengirim RA untuk **VLAN 20, 40, dan 60** (**SLAAC**). RA untuk VLAN 10, 30, dan 50 di-suppress. VLAN 30–60 berstatus **Planned**: paste setelah VLAN 10/20 lulus uji. DHCPv6 stateful tidak dipakai karena `ipv6 dhcp pool` dan `ipv6 nd prefix ... no-autoconfig` ditolak di PT (limitasi limitasi DHCPv6 tidak didukung).

```text
ipv6 unicast-routing

interface Vlan10
 ipv6 address 2001:DB8:3000:10::2/64
 ipv6 nd ra suppress
exit
interface Vlan20
 ipv6 address 2001:DB8:3000:20::2/64
exit

! ---- Ekspansi SLAAC VLAN 30/40/50/60 (Planned) ----
interface Vlan30
 ipv6 address 2001:DB8:3000:30::2/64
 ipv6 nd ra suppress
exit
interface Vlan40
 ipv6 address 2001:DB8:3000:40::2/64
exit
interface Vlan50
 ipv6 address 2001:DB8:3000:50::2/64
 ipv6 nd ra suppress
exit
interface Vlan60
 ipv6 address 2001:DB8:3000:60::2/64
exit
```

> `ipv6 nd managed-config-flag` **sengaja tidak ada**: flag itu menyuruh klien meminta alamat ke server DHCPv6 yang tidak ada. Prefix `/64` dari `ipv6 address` otomatis diiklankan RA, jadi `ipv6 nd prefix` tidak diperlukan.
>
> **Sudah terlanjur paste versi DHCPv6?** Mulai dari mode exec (`end`), lalu: `configure terminal` → `interface Vlan20` → `no ipv6 nd managed-config-flag` → `no ipv6 dhcp server V20_DHCPV6` → `end`. Kalau perintah terakhir ditolak, abaikan. Cek dengan `show running-config interface vlan 20`.
>
> **Bukti untuk log limitasi (opsional):** `ipv6 dhcp ?` dan, di `interface Vlan20`, `ipv6 nd ?`. Kalau tidak ada `pool` dan `prefix`, catat "tidak didukung di image PT".
>
> **Catatan desain:** IPv6 tidak memakai HSRP. VLAN 10, 30, dan 50 bergantung ke Batam-Core-1; VLAN 20, 40, dan 60 bergantung ke Batam-Core-2 untuk IPv6. Kalau salah satu core mati, IPv6 di VLAN itu tidak punya failover, sedangkan IPv4 tetap aman karena HSRP. Catat di SPOF register.
>
> **Status di lab:** SDM dual, `ipv6 unicast-routing`, alamat SVI, dan `ipv6 nd ra suppress` **berhasil** di Batam-Core-2. Klien IPv6 **belum diuji**. SVI VLAN 30–60 **belum diterapkan** (Planned). Cek `show ipv6 interface brief` dan `show ipv6 interface vlan 20` (dan `vlan 30` sampai `vlan 60` setelah ekspansi).

**Perluasan IPv6 untuk VLAN fakultas 3 sampai 6 — Delta IPv6 khusus VLAN 30, 40, 50, 60 (Batam-Core-2, siap paste)**

Blok ini hanya menyentuh **VLAN 30, 40, 50, 60**. VLAN 10/20 (sudah terpasang) dan VLAN 70, 80, 90, 99 tidak disentuh. Tidak ada perubahan IPv4, HSRP, STP, EtherChannel, maupun ACL IPv4. Baris di bawah sama persis dengan ekspansi VLAN 30–60 di Konfigurasi IPv6 dan Perluasan IPv6 VLAN fakultas 3 sampai 6 Batam-Core-2, hanya dipisah supaya bisa dipaste sendiri. Kalau Konfigurasi IPv6/3 versi lengkap sudah dipaste, mengulang blok ini aman (alamat dan filter yang sama hanya ditimpa).

Batam-Core-2 mengirim RA untuk VLAN 40, 60. RA untuk VLAN 30, 50 di-suppress. Pola ini **sengaja kebalikan** dari Batam-Core-1: IPv6 tidak memakai HSRP, jadi hanya satu core yang jadi pengirim RA per VLAN.

| VLAN | Alamat SVI | RA | Filter |
|---:|---|---|---|
| 30 | `2001:DB8:3000:30::2/64` | `ipv6 nd ra suppress` | `ACL-IPV6-KLIEN-MASUK` inbound |
| 40 | `2001:DB8:3000:40::2/64` | aktif (mengirim RA) | `ACL-IPV6-KLIEN-MASUK` inbound |
| 50 | `2001:DB8:3000:50::2/64` | `ipv6 nd ra suppress` | `ACL-IPV6-KLIEN-MASUK` inbound |
| 60 | `2001:DB8:3000:60::2/64` | aktif (mengirim RA) | `ACL-IPV6-KLIEN-MASUK` inbound |

*Langkah 1 — cek prasyarat (mode exec):*

```text
show sdm prefer
show ipv6 access-list ACL-IPV6-KLIEN-MASUK
show standby brief
```

Yang diharapkan: SDM `dual-ipv4-and-ipv6`. `ACL-IPV6-KLIEN-MASUK` sudah ada dengan tiga baris (`permit icmp any any`, `permit udp any eq 546 any eq 547`, `deny ipv6 any any`). Di `show standby brief`, HSRP Active untuk VLAN 30 dan 50 = Batam-Core-1, VLAN 40 dan 60 = Batam-Core-2. Kalau `ACL-IPV6-KLIEN-MASUK` **sudah ada**, lewati Langkah 2.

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

! ---- Perluasan IPv6 untuk VLAN fakultas 3 sampai 6: SVI IPv6 VLAN 30/40/50/60 (Batam-Core-2) ----
ipv6 unicast-routing

interface Vlan30
 ipv6 address 2001:DB8:3000:30::2/64
 ipv6 nd ra suppress
exit
interface Vlan40
 ipv6 address 2001:DB8:3000:40::2/64
exit
interface Vlan50
 ipv6 address 2001:DB8:3000:50::2/64
 ipv6 nd ra suppress
exit
interface Vlan60
 ipv6 address 2001:DB8:3000:60::2/64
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

Status yang diharapkan di Batam-Core-2 (format teks PT bisa sedikit berbeda dari IOS asli):

| Perintah | Yang diharapkan |
|---|---|
| `show ipv6 interface brief` | `Vlan30`, `Vlan40`, `Vlan50`, `Vlan60` berstatus `[up/up]`, masing-masing dengan alamat `2001:DB8:3000:XX::2`. Tidak ada alamat IPv6 di Vlan70, Vlan80, Vlan90, Vlan99 |
| `show ipv6 interface vlan XX` | `IPv6 is enabled`, `Global unicast address(es): 2001:DB8:3000:XX::2, subnet is 2001:DB8:3000:XX::/64`, dan `Inbound access list ACL-IPV6-KLIEN-MASUK` |
| `show ipv6 interface vlan 40` dan `vlan 60` | RA **tidak** ter-suppress (muncul baris `ND router advertisements are sent every ...`) |
| `show ipv6 interface vlan 30` dan `vlan 50` | RA ter-suppress (muncul `ND RAs are suppressed`) |
| `show ipv6 access-list ACL-IPV6-KLIEN-MASUK` | Tiga baris ACL; hit counter `permit icmp` naik setelah klien ping SVI |
| `show running-config \| include ipv6 address` | Tepat **enam** alamat: VLAN 10, 20, 30, 40, 50, 60 |
| `show running-config \| include ipv6 traffic-filter` | Tepat **enam** baris `ipv6 traffic-filter ACL-IPV6-KLIEN-MASUK in` (VLAN 10–60), tidak ada di VLAN 70/80/90/99 |
| `show running-config \| include ipv6 nd` | `ipv6 nd ra suppress` untuk VLAN 30 dan 50 (ditambah VLAN 10 dari konfigurasi lama) |

Status VLAN 30–60 tetap **Planned** sampai klien (Batam-PC-FMPL, Batam-PC-FBPI, Batam-PC-Administrasi-Kampus, Batam-PC-Perpustakaan) terbukti dapat alamat SLAAC dan output di atas disimpan sebagai lampiran limitasi IPv6 ACL awalnya ditolak template desktop default / paritas keamanan IPv6. Setelah itu baru ubah menjadi **Implemented**.

---

## 7. Batam-Access-FTIM + Batam-Access-FTDS + Batam-Access-FMPL + Batam-Access-FBPI

**Urutan paste:** Pengaturan dasar switch (`hostname Batam-Access-FTIM`) → 7.1 → Batasi remote login hanya dari PC pengelola jaringan → `write memory`

### 7.1 Batam-Access-FTIM (VLAN 10, management 10.30.99.10)

```text
vlan 10
 name KABEL-FTIM
vlan 99
 name MANAJEMEN-PERANGKAT
vlan 998
 name TIDAK-DIPAKAI
vlan 999
 name NATIVE-TRUNK
exit

interface Vlan99
 description MANAJEMEN-PERANGKAT
 ip address 10.30.99.10 255.255.255.0
 no shutdown
ip default-gateway 10.30.99.1

! ---- DHCP snooping: aktifkan global DULU, baru atur port ----
ip dhcp snooping
ip dhcp snooping vlan 10,95,110
no ip dhcp snooping information option

! ---- Uplink ke kedua core ----
interface range GigabitEthernet0/1 - 2
 description Trunk to Batam-Core-1 / Batam-Core-2
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10,95,99,110
 switchport nonegotiate
 ip dhcp snooping trust
 no shutdown

! ---- Port AP (F0/1-10, VLAN 95, tanpa port-security) ----
interface range FastEthernet0/1 - 10
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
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

### 7.2 Delta untuk Batam-Access-FTDS, Batam-Access-FMPL, Batam-Access-FBPI

Pakai template 7.1, ubah hanya item berikut:

| Item | Batam-Access-FTDS | Batam-Access-FMPL | Batam-Access-FBPI |
|---|---|---|---|
| `hostname` (Pengaturan dasar switch) | `Batam-Access-FTDS` | `Batam-Access-FMPL` | `Batam-Access-FBPI` |
| Blok `vlan` pertama | `vlan 20` / `name KABEL-FTDS` | `vlan 30` / `name KABEL-FMPL` | `vlan 40` / `name KABEL-FBPI` |
| IP `interface Vlan99` | `10.30.99.11` | `10.30.99.12` | `10.30.99.13` |
| `allowed vlan` uplink G0/1-2 | `20,95,99,120` | `30,95,99` | `40,95,99` |
| `ip dhcp snooping vlan` | `20,95,120` | `30,95` | `40,95` |
| VLAN khusus | ganti `vlan 110` menjadi `vlan 120` / `name LAB-SIBER` | hapus `vlan 110` | hapus `vlan 110` |
| `switchport access vlan` di F0/11-20 | `20` | `30` | `40` |
| `description` range F0/11-20 | `Faculty B endpoints` | `Faculty C endpoints` | `Faculty D endpoints` |

F0/1-10 tetap port AP VLAN 95 tanpa port-security untuk semua switch. Sisanya identik: port-security endpoint, PortFast + BPDU Guard, DTP off, DHCP snooping, dan VTY. Pemulihan port err-disabled dilakukan manual karena PT 9.0.1 menolak `errdisable recovery` (limitasi errdisable recovery ditolak).

---

## 8. Batam-Access-Rektorat-IT

Management IP **10.30.99.14**. Switch ini menampung server, Batam-WLC, AP, Batam-PC-Administrasi-Kampus, Batam-PC-Perpustakaan, dan Batam-PC-Pengelola-Jaringan.

**Urutan paste:** Pengaturan dasar switch (`hostname Batam-Access-Rektorat-IT`) → 8.1 → Batasi remote login hanya dari PC pengelola jaringan → `write memory`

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
 ip address 10.30.99.14 255.255.255.0
 no shutdown
ip default-gateway 10.30.99.1

! ---- DHCP snooping: global dulu ----
ip dhcp snooping
ip dhcp snooping vlan 50,60,70,71,80,90,95,99,11,21,31,41,61,150
no ip dhcp snooping information option

! ---- Uplink ke kedua core ----
interface range GigabitEthernet0/1 - 2
 description Trunk to Batam-Core-1 / Batam-Core-2
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 50,60,70,71,80,90,95,99,11,21,31,41,61,150
 switchport nonegotiate
 ip dhcp snooping trust
 no shutdown

! ---- F0/1 Batam-Server-DHCP-DNS (VLAN 70, snooping trusted, tanpa port-security) ----
interface FastEthernet0/1
 description Batam-Server-DHCP-DNS 10.30.70.10
 switchport mode access
 switchport access vlan 70
 switchport nonegotiate
 spanning-tree portfast
 ip dhcp snooping trust
 no shutdown

! ---- F0/2 Batam-WLC 3504 trunk (native 99, Wi-Fi VLANs) ----
! TANPA portfast dan TANPA bpduguard. Wajib snooping trust.
! Catatan: Batam-WLC 3504 mengirim management UNTAGGED, jadi native VLAN = 99 (awalnya 999).
interface FastEthernet0/2
 description To Batam-WLC trunk - native 99, Wi-Fi VLANs
 switchport mode trunk
 switchport trunk native vlan 99
 switchport trunk allowed vlan 11,21,31,41,61,80,90,99,150
 switchport nonegotiate
 ip dhcp snooping trust
 no shutdown

! ---- F0/3 Batam-PC-Administrasi-Kampus (VLAN 50) ----
interface FastEthernet0/3
 description Batam-PC-Administrasi-Kampus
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

! ---- F0/4 Batam-PC-Perpustakaan (VLAN 60) ----
interface FastEthernet0/4
 description Batam-PC-Perpustakaan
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
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
interface FastEthernet0/6
 description AP VLAN95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown

! ---- F0/7 Batam-Server-Web-Portal (VLAN 70, tanpa port-security) ----
interface FastEthernet0/7
 description Batam-Server-Web-Portal 10.30.70.12 (HTTPS portal)
 switchport mode access
 switchport access vlan 70
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown

! ---- F0/8 Batam-PC-Pengelola-Jaringan (VLAN 99) ----
interface FastEthernet0/8
 description Batam-PC-Pengelola-Jaringan 10.30.99.30 - authorized SSH source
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
 description Batam-Server-Operasional reserved (10.30.70.13)
 switchport mode access
 switchport access vlan 70
 shutdown
interface range FastEthernet0/10 - 12
 description Batam-AP-Rektorat-IT-2 / Batam-PC-Administrasi-Kampus-2 / Batam-PC-Perpustakaan-2 reserved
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
> - Jawaban DHCP (Offer) untuk klien wireless kembali lewat trunk Batam-WLC. Kalau F0/2 untrusted, snooping membuangnya dan Batam-Laptop-Staf/Batam-Laptop-Tamu tidak pernah dapat IP (validasi V8/V10).
> - PortFast atau BPDU Guard di trunk kritis berisiko membuat port err-disabled.
> - Port-security hanya dipasang di port end-user (F0/3, F0/4, F0/8). Server, trunk Batam-WLC, dan port AP sengaja dikecualikan.

---

## 9. Batam-Edge

Cisco 2911. Melakukan routing keluar, PAT, dan return route per grup HSRP.

**Urutan paste:** Pengaturan dasar router (`hostname Batam-Edge`) → 9.1 → Batasi remote login hanya dari PC pengelola jaringan → `write memory`

### 9.1 Konfigurasi

```text
! ---- Interface ----
interface GigabitEthernet0/0
 description To Batam-Core-1 F0/24
 ip address 10.30.100.2 255.255.255.252
 ip nat inside
 no shutdown
interface GigabitEthernet0/1
 description To Batam-Core-2 F0/24
 ip address 10.30.100.6 255.255.255.252
 ip nat inside
 no shutdown
interface GigabitEthernet0/2
 description To Batam-ISP G0/0 (PAT outside)
 ip address 203.0.113.2 255.255.255.252
 ip nat outside
 no shutdown

! ---- PAT ----
access-list 1 permit 10.30.0.0 0.0.255.255
ip nat inside source list 1 interface GigabitEthernet0/2 overload

! ---- Default route ke ISP ----
ip route 0.0.0.0 0.0.0.0 203.0.113.1

! ---- Return route utama (AD 1) ----
ip route 10.30.10.0 255.255.255.0 10.30.100.1
ip route 10.30.128.0 255.255.252.0 10.30.100.1
ip route 10.30.30.0 255.255.255.0 10.30.100.1
ip route 10.30.136.0 255.255.252.0 10.30.100.1
ip route 10.30.50.0 255.255.255.0 10.30.100.1
ip route 10.30.70.0 255.255.255.0 10.30.100.1
ip route 10.30.71.0 255.255.255.0 10.30.100.1
ip route 10.30.90.0 255.255.254.0 10.30.100.1
ip route 10.30.95.0 255.255.255.0 10.30.100.1
ip route 10.30.110.0 255.255.255.0 10.30.100.1
ip route 10.30.20.0 255.255.255.0 10.30.100.5
ip route 10.30.132.0 255.255.252.0 10.30.100.5
ip route 10.30.40.0 255.255.255.0 10.30.100.5
ip route 10.30.140.0 255.255.252.0 10.30.100.5
ip route 10.30.60.0 255.255.255.0 10.30.100.5
ip route 10.30.144.0 255.255.252.0 10.30.100.5
ip route 10.30.80.0 255.255.255.0 10.30.100.5
ip route 10.30.99.0 255.255.255.0 10.30.100.5
ip route 10.30.120.0 255.255.255.0 10.30.100.5
ip route 10.30.148.0 255.255.254.0 10.30.100.5

! ---- Return route floating (AD 5) ----
ip route 10.30.10.0 255.255.255.0 10.30.100.5 5
ip route 10.30.128.0 255.255.252.0 10.30.100.5 5
ip route 10.30.30.0 255.255.255.0 10.30.100.5 5
ip route 10.30.136.0 255.255.252.0 10.30.100.5 5
ip route 10.30.50.0 255.255.255.0 10.30.100.5 5
ip route 10.30.70.0 255.255.255.0 10.30.100.5 5
ip route 10.30.71.0 255.255.255.0 10.30.100.5 5
ip route 10.30.90.0 255.255.254.0 10.30.100.5 5
ip route 10.30.95.0 255.255.255.0 10.30.100.5 5
ip route 10.30.110.0 255.255.255.0 10.30.100.5 5
ip route 10.30.20.0 255.255.255.0 10.30.100.1 5
ip route 10.30.132.0 255.255.252.0 10.30.100.1 5
ip route 10.30.40.0 255.255.255.0 10.30.100.1 5
ip route 10.30.140.0 255.255.252.0 10.30.100.1 5
ip route 10.30.60.0 255.255.255.0 10.30.100.1 5
ip route 10.30.144.0 255.255.252.0 10.30.100.1 5
ip route 10.30.80.0 255.255.255.0 10.30.100.1 5
ip route 10.30.99.0 255.255.255.0 10.30.100.1 5
ip route 10.30.120.0 255.255.255.0 10.30.100.1 5
ip route 10.30.148.0 255.255.254.0 10.30.100.1 5
```

> **Cakupan floating static (jangan di-overclaim).** Dengan satu Batam-Edge dan satu Batam-ISP, route cadangan hanya membuktikan pemulihan saat **satu link Core-ke-Edge putus atau satu core mati**. Itu **tidak** membuktikan Batam-Edge atau Batam-ISP mati bisa dipulihkan.
> Kalau **kedua** link Core-ke-Edge putus, default AD 10 di Batam-Core-1 dan Batam-Core-2 saling menunjuk dan paket berputar sampai TTL habis. Ini perilaku yang didokumentasikan, bukan fault. Catat di SPOF register.

---

## 10. Batam-ISP

Cisco 2911. Simulasi ISP yang hanya bisa diakses lewat console.

> **Kampus Tanjungpinang.** Blok di bawah adalah Batam-ISP Kampus Batam saja. Untuk tersambung ke Tanjungpinang-ISP, tambahkan `Gi0/2` dan satu route lewat patch di bagian 17.2 (setelah blok ini).

```text
hostname Batam-ISP
no ip domain-lookup
service password-encryption
service timestamps debug datetime msec
service timestamps log datetime msec
enable secret class
username admin privilege 15 secret class
banner motd # Simulated ISP - Console Only #

line con 0
 exec-timeout 5 0
 logging synchronous
exit

interface GigabitEthernet0/0
 description To Batam-Edge G0/2
 ip address 203.0.113.1 255.255.255.252
 no shutdown

interface GigabitEthernet0/1
 description To Internet-Simulasi
 ip address 198.51.100.1 255.255.255.0
 no shutdown

end
write memory
```

- Tidak perlu route ke `10.30.0.0/16`. Balasan PAT selalu ditujukan ke `203.0.113.2`, yang terhubung langsung.
- **Fallback hanya jika NAT overload ditolak PT** (catat sebagai limitasi V12):

```text
ip route 10.30.0.0 255.255.0.0 203.0.113.2
```

---

## 11. Server-PT (GUI)

Server-PT tidak punya CLI yang bisa dipakai. Semua diatur lewat tab **Desktop** dan **Services**.

### 11.1 Batam-Server-DHCP-DNS — 10.30.70.10

**Desktop → IP Configuration (Static)**

| Field | Nilai |
|---|---|
| IP Address | `10.30.70.10` |
| Subnet Mask | `255.255.255.0` |
| Default Gateway | `10.30.70.1` |
| DNS Server | `10.30.70.10` |

**Services -> DHCP -> Service: On.** Buat 15 pool: 9 pool yang sudah ada ditambah `mhs-f1` sampai `mhs-f4`, `pustaka`, dan `asrama-int` untuk interface Batam-WLC. `serverPool` bawaan dipertahankan (jangan dihapus); total pool di server menjadi 16, tetapi tabel target tetap 15 pool yang dikelola. Pastikan tidak ada klien DHCP di VLAN 70/71 agar `serverPool` tidak memberi alamat yang salah.

| Pool Name | Default Gateway | DNS Server | Start IP | Subnet Mask | Max Users |
|---|---|---|---|---|---:|
| KABEL-FTIM | 10.30.10.1 | 10.30.70.10 | 10.30.10.21 | 255.255.255.0 | 234 |
| KABEL-FTDS | 10.30.20.1 | 10.30.70.10 | 10.30.20.21 | 255.255.255.0 | 234 |
| KABEL-FMPL | 10.30.30.1 | 10.30.70.10 | 10.30.30.21 | 255.255.255.0 | 234 |
| KABEL-FBPI | 10.30.40.1 | 10.30.70.10 | 10.30.40.21 | 255.255.255.0 | 234 |
| KABEL-ADMINISTRASI | 10.30.50.1 | 10.30.70.10 | 10.30.50.21 | 255.255.255.0 | 234 |
| KABEL-PERPUSTAKAAN | 10.30.60.1 | 10.30.70.10 | 10.30.60.21 | 255.255.255.0 | 234 |
| guest-int | 10.30.80.1 | 10.30.70.10 | 10.30.80.21 | 255.255.255.0 | 234 |
| corp-int | 10.30.90.1 | 10.30.70.10 | 10.30.90.21 | 255.255.254.0 | 490 |
| LAB-SIBER | 10.30.120.1 | 10.30.70.10 | 10.30.120.21 | 255.255.255.0 | 234 |
| mhs-f1 | 10.30.128.1 | 10.30.70.10 | 10.30.128.21 | 255.255.252.0 | 1002 |
| mhs-f2 | 10.30.132.1 | 10.30.70.10 | 10.30.132.21 | 255.255.252.0 | 1002 |
| mhs-f3 | 10.30.136.1 | 10.30.70.10 | 10.30.136.21 | 255.255.252.0 | 1002 |
| mhs-f4 | 10.30.140.1 | 10.30.70.10 | 10.30.140.21 | 255.255.252.0 | 1002 |
| pustaka | 10.30.144.1 | 10.30.70.10 | 10.30.144.21 | 255.255.252.0 | 1002 |
| asrama-int | 10.30.148.1 | 10.30.70.10 | 10.30.148.21 | 255.255.254.0 | 490 |

> VLAN 110 (`LAB-INDUSTRI`) tidak memakai DHCP. Alamat Batam-PLC-Lab-Industri diatur static pada bagian 13.3; pool `LAB-SIBER` di atas melayani Batam-PC-Lab-Siber di VLAN 120.
>
> Nama pool mengikuti nama interface Batam-WLC di 12.2. Setiap interface Batam-WLC yang memakai DHCP server `10.30.70.10` punya pool padanan; pool wired (`KABEL-FTIM`, `KABEL-FTDS`, `KABEL-FMPL`, `KABEL-FBPI`, `KABEL-ADMINISTRASI`, `KABEL-PERPUSTAKAAN`, `LAB-SIBER`) tetap terpisah.

> Server-PT tidak punya exclusion list. Start IP `.21` yang melindungi alamat `.1–.20` (VIP, SVI, dan cadangan). Server memilih pool berdasarkan alamat relay (`giaddr`), yaitu validasi V10.

**Services → DNS → Service: On.** Tambahkan record:

| Name | Type | Address |
|---|---|---|
| `portal.3tima.test` | A Record | `10.30.70.12` |
| `www.3tima.test` | CNAME | `portal.3tima.test` |
| `dns.3tima.test` | A Record | `10.30.70.10` |
| `www.internet.test` | A Record | `198.51.100.10` |

### 11.2 Batam-Server-Web-Portal — 10.30.70.12

**Desktop → IP Configuration (Static)**

| Field | Nilai |
|---|---|
| IP Address | `10.30.70.12` |
| Subnet Mask | `255.255.255.0` |
| Default Gateway | `10.30.70.1` |
| DNS Server | `10.30.70.10` |

**Services → HTTP**

1. **HTTP: Off**
2. **HTTPS: On**
3. Edit `index.html` jadi halaman portal, misalnya `<h1>3TIMA Campus Portal</h1>`.

> HTTPS di Packet Tracer hanya **simulasi**, tanpa sertifikat dan tanpa negosiasi cipher. Jangan klaim keamanan TLS di laporan. Rekomendasi produksi: CA internal, TLS 1.2+, HSTS, dan redirect HTTP→HTTPS.

### 11.3 Batam-Server-Portal-Riset-DMZ — 10.30.71.10

**Desktop → IP Configuration (Static)**

| Field | Nilai |
|---|---|
| IP Address | `10.30.71.10` |
| Subnet Mask | `255.255.255.0` |
| Default Gateway | `10.30.71.1` (VIP HSRP VLAN 71) |
| DNS Server | `10.30.70.10` |

**Services → HTTP**

1. **HTTP: Off**
2. **HTTPS: On**
3. Edit `index.html` jadi halaman portal riset/mitra, misalnya `<h1>3TIMA Research &amp; Industry Portal</h1>`.

**Verifikasi:**
- Di `Batam-Edge`, `show ip nat translations` harus menampilkan `tcp 203.0.113.2:443` → `10.30.71.10:443`. Static NAT sudah ada di `cli-batam.md`: `ip nat inside source static tcp 10.30.71.10 443 203.0.113.2 443`.
- `ACL-DMZ-MASUK` di VLAN 71 aktif: DNS ke `10.30.70.10`, HTTPS ke `10.30.70.12`, dan Internet boleh; koneksi ke VLAN klien (`10.30.0.0/16`) ditolak.
- Dari `Internet-Simulasi` (`198.51.100.10`), `https://203.0.113.2` menampilkan halaman portal DMZ. **Terverifikasi live PT 9.0.1.**

> Catatan HTTPS sama seperti 11.2: hanya simulasi, tanpa sertifikat dan negosiasi cipher; jangan klaim keamanan TLS.

### 11.4 Internet-Simulasi — 198.51.100.10

**Desktop → IP Configuration (Static)**

| Field | Nilai |
|---|---|
| IP Address | `198.51.100.10` |
| Subnet Mask | `255.255.255.0` |
| Default Gateway | `198.51.100.1` |
| DNS Server | `198.51.100.1` (boleh dikosongkan) |

**Services → HTTP:** HTTP **On**, HTTPS **On**, edit `index.html` jadi `<h1>Simulated Internet</h1>`.

---

> **Baseline PT 2026-12-12:** WLC memakai flat VLAN 99 dan satu SSID unik per AP. Daftar `3TIMA-BTM-*` / `3TIMA-TJP-*` ada di `07-Documentation/wlc-flat-ssid-plan.md`; tabel role-based di bawah adalah desain produksi.

## 12. Batam-WLC 3504 + AP 3702i (GUI)

Batam-WLC platform lama dan LAP-PT tidak dipakai. Wireless memakai Cisco Batam-WLC 3504 dan Cisco 3702i. Nama menu bisa sedikit berbeda antar versi PT; prinsipnya sama.

### 12.0 Konsep dan Urutan Kerja

**Koneksi:** port Batam-WLC ke **Batam-Access-Rektorat-IT F0/2** (trunk, native VLAN 99). Trunk ini membawa VLAN 11, 21, 31, 41, 61, 80, 90, 99, dan 150. Management Batam-WLC masuk **untagged** lewat native VLAN 99.

**Akses GUI:** dari **Batam-PC-Pengelola-Jaringan** (`10.30.99.30`) buka Desktop -> Web Browser -> `https://10.30.99.20`, lalu login. Akses dari Batam-PC-Administrasi-Kampus terblokir oleh `ACL-ADMINISTRASI-MASUK`. Itu sesuai desain, bukan error.

| Komponen | Peran | Dibuat di |
|---|---|---|
| AP fisik | Pemancar Wi-Fi di gedung; tidak punya aturan sendiri, semua diatur Batam-WLC | Topologi PT; join di 12.4 |
| WLAN (SSID) | Nama Wi-Fi + keamanan yang dilihat klien | WLANs -> Create New (12.3) |
| Interface | Jalur Batam-WLC ke satu VLAN: IP, gateway, DHCP; menentukan klien dapat IP dari mana | Controller -> Interfaces (12.2) |
| AP Group | Kelompok AP yang diberi aturan "WLAN ini pakai interface itu" | WLANs -> Advanced -> AP Groups (12.5) |

**Alur satu klien:**

```text
Klien pilih "Kampus-Mahasiswa-F2" -> dipancarkan AP fisik (mis. Batam-AP-FTDS-1) -> AP anggota
AP Group AG-F2 -> aturan AG-F2: Kampus-Mahasiswa-F2 -> interface mhs-f2 -> mhs-f2 = VLAN 21,
10.30.132.x, DHCP 10.30.70.10 -> klien dapat IP 10.30.132.21+.
```

**Aturan pegangan:**

- Satu WLAN hanya menunjuk satu interface. Di PT 9.0.1 interface itu terkunci; tidak bisa dioverride per AP Group.
- Interface harus dibuat SEBELUM WLAN (dropdown hanya menampilkan interface yang sudah ada).
- Karena override tidak tersedia, tiap gedung punya SSID mahasiswa sendiri: `Kampus-Mahasiswa-F1` sampai `Kampus-Mahasiswa-F4`, plus `Kampus-Mahasiswa-Pustaka`.
- AP di grup khusus hanya memancarkan WLAN yang ada di grup itu; karena itu setiap grup harus ditambahi `Kampus-Staf` dan `Kampus-Tamu` juga.
- Tiap gedung punya grupnya sendiri; `default-group` dikosongkan.

**Urutan kerja:**

- [ ] 12.1 Wizard Batam-WLC
- [ ] 12.2 Buat 10 interface (Batam), Port Number 1
- [ ] 12.3 Perbaiki Kampus-Staf; buat Kampus-Tamu, Kampus-Mahasiswa-F1..F4, Kampus-Mahasiswa-Pustaka, Kampus-Asrama
- [ ] 12.4 Pastikan semua AP joined (A: 7)
- [ ] 12.5 Buat AP Group, pilih WLAN per grup (interface mengikuti default WLAN), lalu pindahkan AP
- [ ] 12.6 Verifikasi akhir

### 12.1 Wizard Batam-WLC

**Tujuan:** menyelesaikan wizard awal Batam-WLC dan menetapkan management IP, gateway, admin, serta satu WLAN awal.
**Prasyarat:** Batam-WLC 3504 terpasang dan dapat dibuka dari Batam-PC-Pengelola-Jaringan.

#### 12.1.1 Wizard langkah 1 - "Set Up Your Controller"

Jalankan wizard saat Batam-WLC pertama kali dibuka. Isi field satu per satu:

| Field | Isi |
|---|---|
| System Name | `Batam-WLC` |
| Country | `Indonesia (ID)` bila tersedia; jika tidak, pilih default. Tidak berpengaruh di PT. |
| Date & Time | Biarkan default. |
| Timezone | Biarkan default (Saigon, Hanoi, Bangkok, atau Jakarta). |
| NTP Server | Kosongkan (opsional). |
| Management IP | `10.30.99.20` |
| Subnet Mask | `255.255.255.0` |
| Default Gateway | `10.30.99.1` (VIP HSRP VLAN 99) |
| Management VLAN | Untagged (native VLAN 99 di Batam-Access-Rektorat-IT F0/2) |
| Admin Username | `admin` |
| Admin Password | `3TimaWLC!` |
| Confirm Password | `3TimaWLC!` |

Password ini hanya untuk lab. Jangan dipakai di jaringan sungguhan.

#### 12.1.2 Wizard langkah 2 - "Create Your Wireless Networks"

Wizard hanya menyediakan dua jaringan: **Employee** dan **Guest**. Pada PT 9.0.1, WLAN yang benar-benar terbentuk setelah wizard adalah `Kampus-Staf`; WLAN Guest dan SSID lain dibuat manual setelah wizard.

**Employee Network (toggle ON)**

| Field | Isi |
|---|---|
| Network Name | `Kampus-Staf` |
| Security | `WPA2 Personal` |
| Passphrase | `3timaCorp!` |
| Confirm Passphrase | `3timaCorp!` |
| VLAN | `-New VLAN-` |
| VLAN IP Address | `10.30.90.20` |
| VLAN Subnet Mask | `255.255.254.0` |
| VLAN Default Gateway | `10.30.90.1` |
| VLAN ID | `90` |
| DHCP Server | `10.30.70.10` |

**Guest Network (toggle ON)**

| Field | Isi |
|---|---|
| Network Name | `Kampus-Tamu` |
| Security | `WPA2 Personal` |
| Passphrase | `3timaGuest!` |
| Confirm Passphrase | `3timaGuest!` |
| VLAN | `-New VLAN-` |
| VLAN IP Address | `10.30.80.20` |
| VLAN Subnet Mask | `255.255.255.0` |
| VLAN Default Gateway | `10.30.80.1` |
| VLAN ID | `80` |
| DHCP Server | `10.30.70.10` |

> **Peringatan:** jangan memilih **Management VLAN** untuk klien Wi-Fi. VLAN klien ditentukan oleh interface yang dipetakan ke WLAN, bukan oleh nama SSID.
>
> **Catatan:** field VLAN IP / Mask / Gateway / VLAN ID di wizard tidak menghasilkan interface dinamis yang terlihat di Controller -> Interfaces, dan WLAN Guest bisa tidak terbentuk. Isi wizard sesuai tabel, lalu buat dan periksa interface dan WLAN secara manual pada tahap interface dan WLAN setelah wizard. Jangan memetakan WLAN klien ke `management`.

#### 12.1.3 Wizard langkah 3 - "Advanced Setting"

| Field | Isi | Alasan |
|---|---|---|
| RF Parameter Optimization | Biarkan **OFF** | Tidak ada RF nyata di Packet Tracer. |
| Virtual IP Address | `192.0.2.1` (default) | IP virtual Batam-WLC untuk mobility dan redirect web-auth; tidak perlu dirutekan. Blok `192.0.2.0/24` tidak bentrok dengan rencana addressing (Internet-Simulasi `198.51.100.x`, link ISP `203.0.113.x`). |
| Local Mobility Group | `Default` | Tidak ada roaming antar-kampus, jadi tidak perlu nama grup berbeda. |

Klik **Next**. Selesaikan wizard dengan Next/Apply pada layar berikutnya; tidak ada nilai tambahan dari playbook.

**Hasil yang benar:** Batam-WLC memiliki management IP, gateway, admin, dan satu WLAN `Kampus-Staf`; `Controller -> Interfaces` baru berisi `management` dan `virtual`.

### 12.2 Buat interface dinamis

**Tujuan:** membuat interface dinamis untuk setiap VLAN klien, dengan Port Number 1.
**Prasyarat:** 12.1 selesai.

Setelah wizard, **Controller -> Interfaces** hanya berisi `management` dan `virtual`. Wizard tidak membentuk interface dinamis, termasuk `corp-int` dan `guest-int`. Buat semua interface berikut lewat **Controller -> Interfaces -> New...**.

Cara membuat satu interface:

1. Klik **New...**, isi **Interface Name** dan **VLAN Id**, lalu **Apply**.
2. Di halaman **Edit** yang terbuka, isi **Port Number = 1** (nilai 0 ditolak; rentang 1-4), **IP Address**, **Netmask**, **Gateway**, dan **Primary DHCP Server**.
3. Biarkan **Enable Dynamic AP Management** TIDAK dicentang (hanya untuk management).
4. Klik **Apply**. Ulangi untuk interface berikutnya.

**Kampus Batam**

| Interface | VLAN ID | IP Address | Subnet Mask | Gateway | DHCP Server | Port |
|---|---:|---|---|---|---|---:|
| `mhs-f1` | 11 | `10.30.128.20` | `255.255.252.0` | `10.30.128.1` | `10.30.70.10` | 1 |
| `mhs-f2` | 21 | `10.30.132.20` | `255.255.252.0` | `10.30.132.1` | `10.30.70.10` | 1 |
| `mhs-f3` | 31 | `10.30.136.20` | `255.255.252.0` | `10.30.136.1` | `10.30.70.10` | 1 |
| `mhs-f4` | 41 | `10.30.140.20` | `255.255.252.0` | `10.30.140.1` | `10.30.70.10` | 1 |
| `pustaka` | 61 | `10.30.144.20` | `255.255.252.0` | `10.30.144.1` | `10.30.70.10` | 1 |
| `corp-int` | 90 | `10.30.90.20` | `255.255.254.0` | `10.30.90.1` | `10.30.70.10` | 1 |
| `guest-int` | 80 | `10.30.80.20` | `255.255.255.0` | `10.30.80.1` | `10.30.70.10` | 1 |
| `asrama-int` | 150 | `10.30.148.20` | `255.255.254.0` | `10.30.148.1` | `10.30.70.10` | 1 |

> **Port Number:** nilai 1 adalah port Batam-WLC yang terhubung ke Batam-Access-Rektorat-IT F0/2. Sesuaikan bila kabel Batam-WLC di port lain.

**Hasil yang benar:** **Controller -> Interfaces** berisi **10 baris** (`management`, `virtual`, dan 8 interface dinamis di atas), tanpa entri ganda; setiap interface dinamis menunjukkan **Port = 1**.

### 12.3 Perbaiki dan buat WLAN

**Tujuan:** memperbaiki WLAN bawaan wizard dan membuat WLAN yang belum ada.
**Prasyarat:** 12.2 selesai.

Urutan wajib: **interface dulu (12.2), baru WLAN**. Dropdown Interface pada WLAN hanya menampilkan interface yang sudah dibuat.

**Langkah A - perbaiki WLAN bawaan wizard**

- **WLANs -> klik ID 1 (Kampus-Staf) -> tab General:** Interface = `corp-int`; Status **Enabled**; klik **Apply**.
- **Tab Security -> Layer 2:** `WPA+WPA2`, WPA2 Policy + AES, PSK Enable, format ASCII, passphrase `3timaCorp!`; klik **Apply**.

**Langkah B - buat WLAN yang belum ada** lewat **WLANs -> Create New -> Go**; isi **Profile Name** dan **SSID** dengan nama yang sama.

| WLAN / SSID | Interface (tab General) | Security (tab Security -> Layer 2) | Passphrase |
|---|---|---|---|
| `Kampus-Tamu` | `guest-int` | WPA+WPA2, WPA2 Policy + AES, PSK Enable, ASCII | `3timaGuest!` |
| `Kampus-Mahasiswa-F1` | `mhs-f1` | WPA+WPA2, WPA2 + AES, PSK Enable, ASCII | `3timaMhs!` |
| `Kampus-Mahasiswa-F2` | `mhs-f2` | WPA+WPA2, WPA2 + AES, PSK Enable, ASCII | `3timaMhs!` |
| `Kampus-Mahasiswa-F3` | `mhs-f3` | WPA+WPA2, WPA2 + AES, PSK Enable, ASCII | `3timaMhs!` |
| `Kampus-Mahasiswa-F4` | `mhs-f4` | WPA+WPA2, WPA2 + AES, PSK Enable, ASCII | `3timaMhs!` |
| `Kampus-Mahasiswa-Pustaka` | `pustaka` | WPA+WPA2, WPA2 + AES, PSK Enable, ASCII | `3timaMhs!` |
| `Kampus-Asrama` | `asrama-int` | WPA+WPA2, WPA2 + AES, PSK Enable, ASCII | `3timaAsrama!` |

> **Limitasi PT 9.0.1:** satu WLAN hanya bisa memilih satu interface. Interface WLAN tidak bisa dioverride per AP Group. Karena itu SSID mahasiswa dipecah per gedung; jangan mencoba membuat satu `Kampus-Mahasiswa` dengan empat interface.
>
> Kalau WLAN `Kampus-Mahasiswa` lama sudah ada, nonaktifkan atau hapus setelah WLAN per gedung dibuat. Jangan biarkan dua SSID mahasiswa aktif.

Setelah **Apply** di tab Security, kolom **Security Policies** pada daftar WLANs harus **[WPA2][Auth(PSK)]**. Kalau masih `None`, Apply belum tersimpan.

**Hasil yang benar:** 8 WLAN (`Kampus-Staf`, `Kampus-Tamu`, `Kampus-Mahasiswa-F1`..`Kampus-Mahasiswa-F4`, `Kampus-Mahasiswa-Pustaka`, `Kampus-Asrama`) ada dan Enabled; Security Policies `[WPA2][Auth(PSK)]`; setiap WLAN memakai interface default yang sesuai tabel.

### 12.4 AP join ke Batam-WLC

**Tujuan:** memastikan semua AP fisik joined ke Batam-WLC dan mendapat IP dari `AP-UTAMA-VLAN95`.
**Prasyarat:** 12.1, 12.2, dan 12.3 selesai.

1. AP sudah terpasang di PT: 7 AP (Batam-AP-FTIM-1, Batam-AP-FTDS-1, Batam-AP-FMPL-1, Batam-AP-FBPI-1, Batam-AP-Rektorat-IT-1, Batam-AP-Perpustakaan-1, Batam-AP-Asrama-1). Jangan menambah AP baru di luar daftar ini.
2. Kalau tidak ada link light, cek tab Physical: 2960-24TT bukan PoE, jadi AP butuh sumber daya terpisah (limitasi limitasi switch 2960-24TT tidak punya PoE).
3. Pastikan Batam-Core-2 punya pool `AP-UTAMA-VLAN95` di VLAN 95 dengan option 150 (lihat CLI Batam-Core-2; `AP-CADANGAN-VLAN99` adalah pool cadangan VLAN 99). AP harus dapat IP `10.30.95.10-.250` dan menemukan Batam-WLC `10.30.99.20`. Jika AP tetap `0.0.0.0` di WLC, option 150 tidak dihormati PT; gunakan fallback IP statis/controller manual atau VLAN 99.
4. Buka GUI Batam-WLC dari Batam-PC-Pengelola-Jaringan, lalu cek **Wireless -> Access Points**. AP harus joined.
5. Kalau AP tidak join, cek trunk Batam-WLC, VLAN 95, option 150, dan ACL `ACL-AP-MASUK` (lihat tabel "ACL yang hanya ada di CLI" setelah Aturan akses antar-jaringan (ACL IPv4)). Kalau join lintas VLAN tetap gagal, pindahkan AP ke VLAN 99, perluas `AP-CADANGAN-VLAN99` ke `.100-.199`, dan catat limitasi limitasi AP join VLAN 95 ke WLC VLAN 99.
6. Kalau Batam-WLC 3504 tetap tidak bisa mengelola AP 3702i di versimu, pakai AccessPoint-PT standalone dengan WPA2-PSK dan catat limitasinya.

**Hasil yang benar:** 7 AP terdaftar joined di **Wireless -> Access Points** dan sudah mendapat IP `AP-UTAMA-VLAN95`; AP belum dipindah ke grup khusus.

> **Fallback PT 9.0.1 (verified 2026-12-12):** WLC 3504 tidak meneruskan client wireless ke dynamic VLAN 11/21/31/41/61/80/90/150/151. Semua WLAN dipetakan ke interface `management` (VLAN 0/untagged, switch native VLAN 99). AP memakai IP static + controller static. AP management tetap VLAN 95 static; hanya client wireless yang flat VLAN 99. Client wireless memakai DHCP lokal `WIFI-FLAT-VLAN99` di Core-2; client mendapat `10.30.99.x` / `10.31.99.x` dan bisa ping gateway. VLAN per gedung tetap desain produksi, bukan baseline PT. Lihat `07-Documentation/session-decisions-20261212.md`.

### 12.5 AP Group per Gedung

**Status: hasil uji GUI PT 9.0.1.** Di **AP Groups -> Add New**, beberapa WLAN bisa dipilih, tetapi interface mengikuti interface default WLAN dan tidak bisa diubah. Override interface per AP Group tidak tersedia. Penyaringan WLAN per grup masih perlu diuji dengan klien.

**Tujuan:** membuat grup per AP/gedung, memilih WLAN yang dipancarkan tiap grup, lalu memindahkan semua AP ke grupnya. Interface mengikuti interface default WLAN.
**Prasyarat:** 12.2 (interface), 12.3 (WLAN), dan 12.4 (AP joined) selesai.

**Aturan desain:** AP di grup khusus hanya memancarkan WLAN yang ditambahkan ke grup itu. Setiap grup khusus harus memuat `Kampus-Staf` (corp-int) dan `Kampus-Tamu` (guest-int), ditambah SSID khas gedung bila ada. SSID mahasiswa sudah unik per gedung, jadi tidak perlu override interface. `default-group` dikosongkan; tidak ada AP yang boleh tinggal di sana.

**Tabel rancangan grup (Kampus Batam):**

| AP Group | AP | WLAN -> interface default |
|---|---|---|
| `AG-F1` | `Batam-AP-FTIM-1` | `Kampus-Mahasiswa-F1` -> `mhs-f1`; `Kampus-Staf` -> `corp-int`; `Kampus-Tamu` -> `guest-int` |
| `AG-F2` | `Batam-AP-FTDS-1` | `Kampus-Mahasiswa-F2` -> `mhs-f2`; `Kampus-Staf` -> `corp-int`; `Kampus-Tamu` -> `guest-int` |
| `AG-F3` | `Batam-AP-FMPL-1` | `Kampus-Mahasiswa-F3` -> `mhs-f3`; `Kampus-Staf` -> `corp-int`; `Kampus-Tamu` -> `guest-int` |
| `AG-F4` | `Batam-AP-FBPI-1` | `Kampus-Mahasiswa-F4` -> `mhs-f4`; `Kampus-Staf` -> `corp-int`; `Kampus-Tamu` -> `guest-int` |
| `AG-LIB` | `Batam-AP-Perpustakaan-1` | `Kampus-Mahasiswa-Pustaka` -> `pustaka`; `Kampus-Staf` -> `corp-int`; `Kampus-Tamu` -> `guest-int` |
| `AG-SHARED` | `Batam-AP-Rektorat-IT-1` | `Kampus-Staf` -> `corp-int`; `Kampus-Tamu` -> `guest-int` |
| `AG-ASRAMA` | `Batam-AP-Asrama-1` | `Kampus-Asrama` -> `asrama-int`; `Kampus-Staf` -> `corp-int`; `Kampus-Tamu` -> `guest-int` |

> Kolom `-> interface` adalah konfirmasi interface default WLAN, bukan override. Di PT 9.0.1 interface tidak bisa diganti dari halaman AP Group.
>
> Kalau grup sudah berisi `Kampus-Mahasiswa` lama, hapus dari grup sebelum menambahkan SSID per gedung.

**Cara membuat satu grup (ulangi untuk setiap baris tabel):**

1. Buka **WLANs -> Advanced -> AP Groups**.
2. Klik **Add Group**, isi **AP Group Name** dan **Description**, lalu klik **Add**.
3. Klik nama grup yang baru dibuat, lalu buka tab **WLANs**.
4. Klik **Add New**, pilih WLAN. Interface mengikuti default WLAN dan tidak bisa diubah di PT 9.0.1; klik **Add**.
5. Ulangi langkah 4 untuk setiap WLAN di baris grup itu.
6. Buka tab **APs**, pilih AP sesuai tabel, klik **Add APs**, lalu klik **Apply**.
7. Ulangi langkah 1-6 untuk semua grup. Setelah selesai, `default-group` harus kosong.

**Tabel pemetaan AP -> grup (Kampus Batam):**

| AP | Port switch | Grup | SSID yang dipancarkan (interface/VLAN) | Range IP yang diharapkan |
|---|---|---|---|---|
| Batam-AP-FTIM-1 | Batam-Access-FTIM F0/1 | `AG-F1` | Mahasiswa (`Kampus-Mahasiswa-F1`/`mhs-f1`/11); Staf (`Kampus-Staf`/`corp-int`/90); Tamu (`Kampus-Tamu`/`guest-int`/80) | Mahasiswa `10.30.128.21+`; Staf `10.30.90.21+`; Tamu `10.30.80.21+` |
| Batam-AP-FTDS-1 | Batam-Access-FTDS F0/1 | `AG-F2` | Mahasiswa (`Kampus-Mahasiswa-F2`/`mhs-f2`/21); Staf (`Kampus-Staf`/`corp-int`/90); Tamu (`Kampus-Tamu`/`guest-int`/80) | Mahasiswa `10.30.132.21+`; Staf `10.30.90.21+`; Tamu `10.30.80.21+` |
| Batam-AP-FMPL-1 | Batam-Access-FMPL F0/1 | `AG-F3` | Mahasiswa (`Kampus-Mahasiswa-F3`/`mhs-f3`/31); Staf (`Kampus-Staf`/`corp-int`/90); Tamu (`Kampus-Tamu`/`guest-int`/80) | Mahasiswa `10.30.136.21+`; Staf `10.30.90.21+`; Tamu `10.30.80.21+` |
| Batam-AP-FBPI-1 | Batam-Access-FBPI F0/1 | `AG-F4` | Mahasiswa (`Kampus-Mahasiswa-F4`/`mhs-f4`/41); Staf (`Kampus-Staf`/`corp-int`/90); Tamu (`Kampus-Tamu`/`guest-int`/80) | Mahasiswa `10.30.140.21+`; Staf `10.30.90.21+`; Tamu `10.30.80.21+` |
| Batam-AP-Perpustakaan-1 | Batam-Access-Perpustakaan F0/1 | `AG-LIB` | Mahasiswa (`Kampus-Mahasiswa-Pustaka`/`pustaka`/61); Staf (`Kampus-Staf`/`corp-int`/90); Tamu (`Kampus-Tamu`/`guest-int`/80) | Mahasiswa `10.30.144.21+`; Staf `10.30.90.21+`; Tamu `10.30.80.21+` |
| Batam-AP-Rektorat-IT-1 | Batam-Access-Rektorat-IT F0/5 | `AG-SHARED` | Staf (`Kampus-Staf`/`corp-int`/90); Tamu (`Kampus-Tamu`/`guest-int`/80) | Staf `10.30.90.21+`; Tamu `10.30.80.21+` |
| Batam-AP-Asrama-1 | Batam-Access-Asrama F0/1 | `AG-ASRAMA` | Asrama (`Kampus-Asrama`/`asrama-int`/150); Staf (`Kampus-Staf`/`corp-int`/90); Tamu (`Kampus-Tamu`/`guest-int`/80) | Asrama `10.30.148.21+`; Staf `10.30.90.21+`; Tamu `10.30.80.21+` |

**Uji (broadcast per grup belum diuji dengan klien):**

1. Dekat `Batam-AP-FTIM-1`, laptop melihat SSID `Kampus-Mahasiswa-F1`, `Kampus-Staf`, dan `Kampus-Tamu`; tidak melihat `Kampus-Mahasiswa-F2`..`F4`, `Kampus-Mahasiswa-Pustaka`, atau `Kampus-Asrama`. `Kampus-Mahasiswa-F1` harus memberi IP `10.30.128.21+`.
2. Dekat `Batam-AP-FTDS-1`, laptop melihat `Kampus-Mahasiswa-F2`; SSID itu harus memberi IP `10.30.132.21+`.
3. Dekat `Batam-AP-Asrama-1`, laptop melihat `Kampus-Asrama`, `Kampus-Staf`, dan `Kampus-Tamu`; tidak melihat SSID mahasiswa. `Kampus-Asrama` harus memberi IP `10.30.148.21+`.

**Catatan limitasi PT 9.0.1:** AP Group bisa memilih WLAN per grup, tetapi interface WLAN terkunci pada interface default; override interface per grup tidak tersedia. Karena itu SSID mahasiswa dipecah per gedung. Di WLC 3504 asli, satu SSID `Kampus-Mahasiswa` bisa di-override per AP Group; desain itu tetap menjadi target produksi, bukan konfigurasi PT.

**Hasil yang benar:** semua AP berada di grup khusus, `default-group` kosong, setiap grup berisi `Kampus-Staf` dan `Kampus-Tamu` plus SSID khas gedung bila ada, dan tidak ada AP yang memancarkan SSID mahasiswa gedung lain.

### 12.6 Verifikasi akhir Batam-WLC

> **Status AP Group: WLAN per grup bisa dipilih di PT 9.0.1; override interface tidak didukung.** Baris AP Group di bawah adalah target verifikasi; broadcast per grup belum diuji dengan klien.

| Cek | Hasil yang benar |
|---|---|
| **Controller -> Interfaces** | 10 baris (Batam), tanpa entri ganda; setiap interface dinamis Port = 1 |
| **WLANs** | 8 WLAN (`Kampus-Staf`, `Kampus-Tamu`, `Kampus-Mahasiswa-F1`..`Kampus-Mahasiswa-F4`, `Kampus-Mahasiswa-Pustaka`, `Kampus-Asrama`), semua Enabled; interface benar (BUKAN `management`); Security Policies `[WPA2][Auth(PSK)]` |
| **WLANs -> Advanced -> AP Groups** | Target: 7 grup (`AG-F1`-`AG-F4`, `AG-LIB`, `AG-SHARED`, `AG-ASRAMA`) dengan WLAN per grup; interface mengikuti default WLAN (tidak ada override); semua AP dipindah; `default-group` kosong; broadcast per grup belum diuji dengan klien |
| **default-group** | kosong; tidak ada AP yang tersisa |
| **Wireless -> Access Points** | 7 AP Kampus Batam terdaftar (joined) |
| **Batam-Laptop-Staf, Batam-Laptop-Tamu, Batam-Laptop-Asrama** | `ipconfig /all` mendapat IP dari pool VLAN 90, 80, 150 |

### 12.7 Troubleshooting Batam-WLC

| Gejala | Penyebab dan perbaikan |
|---|---|
| `Port Number: 0 is an invalid value. Valid range is 1 <> 4` | Isi **Port Number = 1**, lalu **Apply**. |
| Interface tidak muncul di dropdown WLAN | Interface belum dibuat atau belum di-Apply; buat dulu di 12.2. |
| Security Policies = `None` | Security belum di-Apply; buka tab Security -> Layer 2 dan klik **Apply**. |
| Klien Wi-Fi mendapat IP `10.30.99.x` | WLAN terpetakan ke `management`; ganti ke interface VLAN yang benar. |
| WLAN Guest tidak ada setelah wizard | Normal di PT 9.0.1; buat manual di 12.3. |
| Interface di AP Group tidak bisa diubah | Normal di PT 9.0.1; interface mengikuti default WLAN. Gunakan SSID per gedung di 12.3. |
| AP belum masuk grup gedung | Pindahkan AP ke grupnya di 12.5; `default-group` harus kosong. |
| SSID muncul di AP yang salah | WLAN belum ditambahkan atau belum dihapus dari grup; cek tab WLANs grup di 12.5. |
| Klien dapat IP VLAN yang salah | WLAN di grup salah; cek SSID -> interface di 12.3 dan WLAN per grup di 12.5. |

---

## 13. Endpoint: PC & Laptop (GUI)

### 13.1 Ringkasan metode addressing

| Device | VLAN | Metode | Alamat |
|---|---:|---|---|
| Batam-PC-Pengelola-Jaringan | 99 | Static | `10.30.99.30` |
| Batam-PLC-Lab-Industri | 110 | Static | `10.30.110.10` |
| Batam-PC-FTIM, Batam-PC-FTDS, Batam-PC-FMPL, Batam-PC-FBPI | 10 / 20 / 30 / 40 | DHCP | `.21+` |
| Batam-PC-Administrasi-Kampus | 50 | DHCP | `.21+` |
| Batam-PC-Perpustakaan | 60 | DHCP | `.21+` |
| Batam-PC-Lab-Siber | 120 | DHCP | `10.30.120.21+` |
| Batam-Laptop-Staf | 90 | DHCP | `10.30.90.21+` |
| Batam-Laptop-Tamu | 80 | DHCP | `10.30.80.21+` |
| Batam-Laptop-Asrama | 150 | DHCP | `10.30.148.21+` |

> VLAN 110 memang **static** dan tidak punya DHCP pool. VLAN 120 memakai **DHCP** dengan pool `LAB-SIBER` dari bagian 11.1.

### 13.2 Batam-PC-Pengelola-Jaringan (static)

**Desktop → IP Configuration (Static)**

| Field | Nilai |
|---|---|
| IP Address | `10.30.99.30` |
| Subnet Mask | `255.255.255.0` |
| Default Gateway | `10.30.99.1` |
| DNS Server | `10.30.70.10` |

### 13.3 Batam-PLC-Lab-Industri (static)

**Desktop → IP Configuration (Static)**

| Field | Nilai |
|---|---|
| IP Address | `10.30.110.10` |
| Subnet Mask | `255.255.255.0` |
| Default Gateway | `10.30.110.1` |
| DNS Server | - |

> `ACL-LAB-INDUSTRI-MASUK` hanya mengizinkan ICMP ke gateway `10.30.110.1`; DNS dan Internet dari Batam-PLC-Lab-Industri memang diblokir.

### 13.4 Klien DHCP

Set **Desktop → IP Configuration → DHCP** pada:

| Device | Port | VLAN dan range yang diharapkan |
|---|---|---|
| Batam-PC-FTIM | Batam-Access-FTIM F0/11 | VLAN 10, `10.30.10.21+` |
| Batam-PC-FTDS | Batam-Access-FTDS F0/11 | VLAN 20, `10.30.20.21+` |
| Batam-PC-FMPL | Batam-Access-FMPL F0/11 | VLAN 30, `10.30.30.21+` |
| Batam-PC-FBPI | Batam-Access-FBPI F0/11 | VLAN 40, `10.30.40.21+` |
| Batam-PC-Administrasi-Kampus | Batam-Access-Rektorat-IT F0/3 | VLAN 50, `10.30.50.21+` |
| Batam-PC-Perpustakaan | Batam-Access-Rektorat-IT F0/4 | VLAN 60, `10.30.60.21+` |
| Batam-PC-Lab-Siber | Batam-Access-FTDS F0/20 | VLAN 120, `10.30.120.21+` |
| Batam-Laptop-Staf | Wireless | VLAN 90, `10.30.90.21+` |
| Batam-Laptop-Tamu | Wireless | VLAN 80, `10.30.80.21+` |
| Batam-Laptop-Asrama | Wireless | VLAN 150, `10.30.148.21+` |

Setiap klien harus menerima mask yang benar, gateway = `.1` (VIP HSRP), dan DNS = `10.30.70.10`.

**Uji IPv6 (setelah bagian 5.4 dan 6.4):** di Batam-PC-FTIM (VLAN 10, SLAAC dari Batam-Core-1) dan Batam-PC-FTDS (VLAN 20, SLAAC dari Batam-Core-2) buka **Desktop → IP Configuration → IPv6 Configuration → Automatic**, lalu `ipconfig`. Alamat harus berawalan `2001:DB8:3000:10::` (Batam-PC-FTIM) atau `2001:DB8:3000:20::` (Batam-PC-FTDS). Kalau klien tidak dapat alamat otomatis, catat limitasi limitasi DHCPv6 tidak didukung.

**Uji IPv6 VLAN 30–60 (Planned, setelah ekspansi 5.4 dan 6.4):** di keempat klien buka **Desktop → IP Configuration → IPv6 Configuration → Automatic**, lalu `ipconfig`. Access switch (Batam-Access-FMPL, Batam-Access-FBPI, Batam-Access-Rektorat-IT) tidak perlu diubah karena tetap Layer 2 saja.

| Klien | VLAN | Prefix yang diharapkan | Pengirim RA | Ping gateway |
|---|---:|---|---|---|
| Batam-PC-FMPL | 30 | `2001:DB8:3000:30::` | Batam-Core-1 | `2001:DB8:3000:30::1` |
| Batam-PC-FBPI | 40 | `2001:DB8:3000:40::` | Batam-Core-2 | `2001:DB8:3000:40::2` |
| Batam-PC-Administrasi-Kampus | 50 | `2001:DB8:3000:50::` | Batam-Core-1 | `2001:DB8:3000:50::1` |
| Batam-PC-Perpustakaan | 60 | `2001:DB8:3000:60::` | Batam-Core-2 | `2001:DB8:3000:60::2` |

**Uji efektivitas IPv6 ACL** (opsional, membuktikan filter bekerja):

1. Dari Batam-PC-FTIM, ping `2001:DB8:3000:20::2` → harus reply (ICMPv6 lolos).
2. Dari Batam-PC-FTIM, coba trafik non-ICMP ke `2001:DB8:3000:20::2` (misalnya `telnet 2001:DB8:3000:20::2` di Command Prompt PC) → harus **timeout / unreachable** karena `deny ipv6 any any` menangkap non-ICMP.
3. Di Batam-Core-1, jalankan `show ipv6 access-list ACL-IPV6-KLIEN-MASUK` → hit counter baris `deny ipv6 any any` naik, membuktikan filter aktif.

Kalau langkah 2 masih berhasil, filter belum terpasang di SVI sumber klien — ulangi `ipv6 traffic-filter ACL-IPV6-KLIEN-MASUK in` di SVI VLAN 10 dan 20 (serta VLAN 30–60 setelah ekspansi) kedua core.

### 13.5 Batam-Laptop-Staf, Batam-Laptop-Tamu, dan Batam-Laptop-Asrama (Laptop-PT, wireless)

1. **Matikan** laptop (tombol power di tab Physical), cabut modul NIC kabel, lalu pasang modul wireless **WPC300N**, dan nyalakan lagi.
2. **Config → Wireless0**
   - Batam-Laptop-Staf: SSID `Kampus-Staf`, WPA2-PSK, passphrase `3timaCorp!`
   - Batam-Laptop-Tamu: SSID `Kampus-Tamu`, WPA2-PSK, passphrase `3timaGuest!`
   - Batam-Laptop-Asrama: SSID `Kampus-Asrama`, WPA2-PSK, passphrase `3timaAsrama!`
   - Laptop mahasiswa: pilih SSID sesuai gedung (`Kampus-Mahasiswa-F1`..`Kampus-Mahasiswa-F4` atau `Kampus-Mahasiswa-Pustaka`), passphrase `3timaMhs!`; tidak ada laptop khusus di baseline, gunakan laptop uji bila perlu.
3. **Desktop -> IP Configuration -> DHCP**.

Passphrase di atas hanya untuk lab.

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

**IPv6 VLAN 30–60 (Planned, setelah ekspansi):** `show ipv6 interface brief` harus menampilkan `Vlan30` sampai `Vlan60` berstatus `[up/up]` dengan alamat `2001:DB8:3000:XX::1` di Batam-Core-1 dan `::2` di Batam-Core-2. `show ipv6 interface vlan XX` harus menampilkan `Inbound access list ACL-IPV6-KLIEN-MASUK` dan, di core pengirim RA saja, RA tidak ter-suppress (Batam-Core-1 untuk VLAN 30 dan 50, Batam-Core-2 untuk VLAN 40 dan 60).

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

Setelah Kampus Tanjungpinang tersambung (bagian 17.2): di Batam-ISP, `show ip route 203.0.113.4` harus `S` via `203.0.113.10`. Detail di bagian 17.3.

### Dari klien

```text
ipconfig /all
ping 10.30.70.10
ping 198.51.100.10
nslookup portal.3tima.test
nslookup www.internet.test
```

| Browser | Hasil yang benar |
|---|---|
| `https://portal.3tima.test` | Terbuka |
| `http://portal.3tima.test` | **Gagal** (HTTP off) |
| `https://www.internet.test` | Terbuka lewat PAT (cek `show ip nat translations`) |

### Wireless (Batam-WLC 3504)

| Dari | Cek | Hasil |
|---|---|---|
| Batam-PC-Pengelola-Jaringan | Browser ke `https://10.30.99.20` | GUI Batam-WLC terbuka, login `admin` berhasil |
| Batam-PC-Administrasi-Kampus | Browser ke `https://10.30.99.20` | **Gagal** (`ACL-ADMINISTRASI-MASUK`, sesuai desain) |
| GUI Batam-WLC | **Wireless -> Access Points** | 7 AP Kampus Batam terdaftar (joined) |
| Batam-Core-2 | `show ip dhcp binding` | AP mendapat `10.30.95.10-.250` dari `AP-UTAMA-VLAN95` |
| Batam-Access-Rektorat-IT | `show interfaces trunk` | F0/2 trunk, native VLAN 99, Wi-Fi client VLANs |
| Batam-Laptop-Staf / Batam-Laptop-Tamu | `ipconfig /all` | VLAN 90 `10.30.90.21+` / VLAN 80 `10.30.80.21+` |
| Batam-Laptop-Asrama | `ipconfig /all` | VLAN 150 `10.30.148.21+` |

> AP normal memakai VLAN 95 dan `AP-UTAMA-VLAN95` (`10.30.95.10-.250`). `AP-CADANGAN-VLAN99` (`10.30.99.100-.119`) hanya fallback jika AP dipindah ke VLAN 99 (limitasi AP join VLAN 95 ke WLC VLAN 99).

### Management plane

| Dari | Perintah | Hasil |
|---|---|---|
| Batam-PC-Pengelola-Jaringan | `ssh -l admin 10.30.99.2` | Berhasil |
| Batam-PC-FTIM | `ssh -l admin 10.30.99.2` | **Gagal** (`access-class` VTY + ACL) |

---

## 15. Log Limitasi PT

Catat setiap item sebagai implemented, unsupported (+fallback), atau limitation.

| Item | Lokasi | Yang dicatat |
|---|---|---|
| SDM template `dual-ipv4-and-ipv6` | Batam-Core-1/2 | Wajib untuk IPv6. `desktop default` menolak perintah IPv6 |
| `ipv6 access-list`, `ipv6 traffic-filter` | Batam-Core-1/2 VLAN 10/20 (30-60 Planned) | Diterima setelah SDM dual; bukti lama VLAN 10/20 dipertahankan. Untuk VLAN 30-60, uji ulang |
| `ipv6 unicast-routing`, alamat SVI, RA suppress | Batam-Core-1/2 | Diterima setelah SDM dual. Alamat SVI VLAN 10/20 punya bukti lama |
| `ipv6 dhcp pool`, `ipv6 nd prefix ... no-autoconfig`, `ipv6 dhcp relay destination` | Batam-Core-1/2 VLAN 10-60 | Ditolak walau SDM dual. Semua VLAN IPv6 memakai SLAAC. Catat limitasi DHCPv6 tidak didukung |
| `ip dhcp snooping`, `no ip dhcp snooping information option` | Batam-Access-* | Jika tidak didukung, keamanan switch jadi limitasi |
| DAI / IP Source Guard | Batam-Access-* | Bukan baseline; catat jika PT tidak punya |
| LACP / HSRP / routed port di 3560 | Batam-Core-1/2 | Catat hasil V1, V2 |
| NAT overload | Batam-Edge / Tanjungpinang-Edge | Jika gagal, pakai route fallback di ISP dan catat (V12) |
| Static NAT DMZ | Batam-Edge | Bentuk `interface` ditolak PT 9.0.1; bentuk alamat global `203.0.113.2` diterima; HTTPS end-to-end dari Internet-Simulasi terverifikasi live PT 9.0.1 (halaman portal DMZ tampil). Catat limitasi static NAT bentuk interface ditolak PT |
| HTTPS | Batam-Server-Web-Portal | Simulasi saja, jangan klaim TLS |
| Exclusion list DHCP | Batam-Server-DHCP-DNS | Pakai metode Start IP `.21`; terdokumentasi |
| Batam-WLC 3504 / AP 3702i join / VLAN tagging | Batam-WLC | Catat hasil V4, V7, V8. WPA2-Enterprise hanya rekomendasi produksi |
| AP join VLAN 95 ke Batam-WLC VLAN 99 | Batam-WLC | Jika gagal, AP kembali ke VLAN 99, `AP-CADANGAN-VLAN99` diperluas ke `.100-.199`, catat limitasi AP join VLAN 95 ke WLC VLAN 99 |
| AP Group per AP | Batam-WLC | AP Group per AP (7 Batam / 9 Tanjungpinang) dengan WLAN per grup: WLAN per grup bisa dipilih di PT 9.0.1; override interface tidak didukung, jadi SSID mahasiswa dipecah per gedung. Penyaringan WLAN per grup belum diuji dengan klien. |
| FlexConnect | Batam-WLC | Hanya desain; catat limitasi FlexConnect hanya desain |
| PoE | Batam-Access-* | 2960-24TT tidak PoE; AP diberi daya terpisah; catat limitasi switch 2960-24TT tidak punya PoE |
| Kapasitas Batam-WLC | Batam-WLC | 2.850 dari 3.000 klien; Batam-WLC HA atau model lebih besar; catat limitasi Batam dekat batas klien WLC |
| Uplink Tanjungpinang-Access-Stasiun-Laut | Tanjungpinang-Access-Stasiun-Laut | Hanya satu; catat limitasi Stasiun Laut hanya satu uplink |
| Satu switch per gedung | Batam-Access-* | PT hanya satu switch; stack di produksi; catat limitasi satu switch mewakili satu gedung |
| Rate limit guest/asrama | Batam-WLC | Hanya desain; catat limitasi rate limit hanya desain |
| Batam-WLC HA | Batam-WLC | Tidak disimulasikan; catat limitasi WLC HA tidak disimulasikan |
| IPv6 VLAN tambahan | Semua | IPv4 only; catat limitasi VLAN baru IPv4 saja |
| AP outdoor dan fiber | Dokumentasi | Tidak ada di PT; catat limitasi AP outdoor dan fiber hanya dokumentasi |
| Kapasitas 1.000+ pengguna | Dokumen | Dihitung, bukan ribuan klien PT; catat limitasi kapasitas dibuktikan lewat perhitungan |
| `errdisable recovery` | Batam-Access-* | Ditolak PT 9.0.1; pulihkan port manual dengan `shutdown` lalu `no shutdown`; catat limitasi errdisable recovery ditolak |
| Po1 LACP | Batam-Core-1/2 | Live 2026-12-12: Po1 `SU` dengan `mode active` (LACP); member `P`; terverifikasi lewat `show etherchannel summary` |
| Wizard Batam-WLC | Batam-WLC | Wizard Batam-WLC tidak membuat interface dinamis maupun WLAN Guest; interface dan WLAN dibuat manual setelah wizard (12.2-12.3). Catat limitasi wizard WLC tidak membuat interface dinamis |
| Jumlah AP di PT | Topologi / Batam-WLC | PT memuat 15 AP total: 7 di Kampus Batam dan 8 di Kampus Tanjungpinang, bukan 56/72 unit desain; kapasitas dan coverage tidak diuji. Catat limitasi PT memuat 15 AP total |
| `standby` group number | Batam-Core-1/2 | HSRP v1 (grup 0-255), VLAN ID dipakai sebagai nomor grup |
| `switchport trunk encapsulation` di 2960 | Batam-Access-* | Tidak tersedia, hanya 802.1Q. Ini normal |
| IPv6 antar-kampus | Batam-ISP dan Tanjungpinang-ISP | Tidak dirutekan: link `203.0.113.8/30` hanya IPv4 |
| Akses privat antar-kampus | EDGE dan ISP | Tidak ada, disengaja: alamat `10.x` kena PAT dan tidak dirutekan di ISP |

Terverifikasi live PT 9.0.1 (2026-12-10): `show ip nat statistics`, `ipv6 nd ra suppress`, `ipv6 traffic-filter`, dan `ip dhcp snooping` diterima. `errdisable recovery` dan `show errdisable recovery` tidak didukung (limitasi errdisable recovery ditolak). Static NAT bentuk eksplisit diterima (limitasi static NAT bentuk interface ditolak PT).

---

## 16. Urutan Build (Tahap 1-12)

| Fase | Isi | Backup file |
|---|---|---|
| A. Physical | Pasang semua kabel (lihat tabel port), pastikan tidak ada port err-disabled | `01-pemasangan-kabel.pkt` |
| B. Base | Ganti template memori switch untuk IPv6 (SDM + reload, hanya core), lalu Pengaturan dasar switch / A-R di semua IOS device, IP management | `B-base.pkt` |
| C. Layer 2 | VLAN, trunk, LACP Po1, Rapid PVST+, STP root, PortFast/BPDU Guard, Root Guard, DHCP snooping, port-security | `C-l2.pkt` |
| D. Layer 3 | SVI, HSRP, helper, routed port F0/24, VLAN 100 | `D-l3.pkt` |
| E. External | Default route core, edge return route, PAT, ISP, Internet-Simulasi | `E-external.pkt` |
| F. Services | Pool DHCP dan DNS Server-PT, Batam-Server-Web-Portal, pool `AP-UTAMA-VLAN95` (option 150), Batam-Server-Portal-Riset-DMZ | `F-services.pkt` |
| G. IPv6 | SDM dual di kedua core, lalu VLAN 10/20; VLAN 30-60 planned | `G-ipv6.pkt` |
| H. Wireless | Batam-WLC, dynamic interface, SSID, AP join VLAN 95, laptop wireless | `H-wlan.pkt` |
| I. Policy | Aturan akses antar-jaringan (ACL IPv4) dan P-6 di kedua core, Batasi remote login hanya dari PC pengelola jaringan di semua device, test matrix dan fault injection | `I-final.pkt` |
| J. Inter-Campus | Link Batam-ISP ↔ Tanjungpinang-ISP, verifikasi internet Kampus Tanjungpinang | `J-intercampus.pkt` |
| K. Perluasan A | Batam-Access-Perpustakaan, Batam-Access-Asrama, VLAN 71/110/120/150, DMZ, AP per gedung | `11-perluasan-batam.pkt` |
| L. Perluasan B | Tanjungpinang-Access-Asrama, Tanjungpinang-Access-Stasiun-Laut, VLAN 115/150/151, guest /23, AP per gedung | `12-perluasan-tanjungpinang.pkt` |

> Jangan pasang ACL (Tahap 9 (kebijakan akses)) sebelum konektivitas dan layanan lulus. Kalau tidak, kegagalan sulit dipisahkan antara masalah jaringan dan masalah policy.

---

## 17. Inter-Campus Link ke Kampus Tanjungpinang (Batam-ISP ke Tanjungpinang-ISP)

Kampus Batam dan Kampus Tanjungpinang tersambung lewat **Batam-ISP ↔ Tanjungpinang-ISP** (`Gi0/2` di Batam-ISP, `Gi0/1` di Tanjungpinang-ISP). Kampus Tanjungpinang punya ISP dan PAT sendiri, jadi internetnya keluar lewat Tanjungpinang-ISP lalu ke Internet-Simulasi Kampus Batam (`198.51.100.10`) melewati link ini. Konfigurasi final Batam-ISP dan Tanjungpinang-ISP sudah ada di CLI; tidak ada patch tambahan. Kerjakan Tahap 10 (koneksi antar-kampus) (bagian 16).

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

Blok final Batam-ISP ada di `cli-batam.md` bagian 9. Batam-ISP memakai `Gi0/0` ke Batam-Edge, `Gi0/1` ke Internet-Simulasi, dan `Gi0/2` ke Tanjungpinang-ISP. Route `203.0.113.4/30` via `203.0.113.10` sudah termasuk di blok itu. Di sisi Tanjungpinang, Tanjungpinang-ISP memakai route `198.51.100.0/24` via `203.0.113.9`.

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

---

## 18. Perluasan Kampus Batam: Batam-Access-Perpustakaan dan Batam-Access-Asrama

**Batam-Access-Perpustakaan** (management `10.30.99.15`):
- Uplink Gi0/1 ke Batam-Core-1 F0/6, Gi0/2 ke Batam-Core-2 F0/6. Trunk native 999, allowed 60,95,99.
- F0/1-F0/6 AP, access VLAN 95.
- F0/7-F0/20 PC perpustakaan, access VLAN 60.
- F0/21-F0/24 unused, VLAN 998, shutdown.

**Batam-Access-Asrama** (management `10.30.99.16`):
- Uplink Gi0/1 ke Batam-Core-1 F0/7, Gi0/2 ke Batam-Core-2 F0/7. Trunk native 999, allowed 95,99.
- F0/1-F0/6 AP, access VLAN 95.
- F0/7-F0/24 unused, VLAN 998, shutdown.

Blok final kedua switch ada di `cli-batam.md` bagian 7A dan 7B. Jangan menambahkan VLAN Wi-Fi klien ke trunk kedua switch ini; VLAN itu hanya lewat Batam-WLC ke core.

## 19. Tahap 11 dan 12 (perluasan Batam dan Tanjungpinang)

**Tahap 11 (perluasan Batam) - Perluasan Kampus Batam:**
1. Tambah Batam-Access-Perpustakaan dan Batam-Access-Asrama, kabel uplink ke F0/6 dan F0/7 di kedua core.
2. Tambah VLAN 71, 110, 120, 150 dan SVI/HSRP di kedua core.
3. Tambah Batam-Server-Portal-Riset-DMZ di Batam-Access-Rektorat-IT F0/9, PLC di Batam-Access-FTIM F0/20 (static `10.30.110.10`), PC-Cyber di Batam-Access-FTDS F0/20 (DHCP VLAN 120). Konfigurasi server DMZ ada di bagian 11.3; konfigurasi endpoint ada di bagian 13.3 dan 13.4.
4. Tambah AP di setiap gedung (port AP sudah disiapkan), lalu dynamic interface dan SSID di Batam-WLC.
5. Uji AP join VLAN 95 lebih awal. Kalau gagal, pakai fallback VLAN 99 dan catat limitasi AP join VLAN 95 ke WLC VLAN 99.
6. Uji static NAT DMZ. Bentuk eksplisit `ip nat inside source static tcp 10.30.71.10 443 203.0.113.2 443` sudah diterima live; HTTPS end-to-end dari Internet-Simulasi terverifikasi live PT 9.0.1 (halaman portal DMZ tampil).

**Tahap 12 (perluasan Tanjungpinang) - Perluasan Kampus Tanjungpinang:**
1. Tambah Tanjungpinang-Access-Asrama dan Tanjungpinang-Access-Stasiun-Laut (AP dan sensor), kabel uplink ke F0/6 dan F0/7. Jumlah AP aktual ada di tabel 12.5.
2. Tambah VLAN 115, 150, 151 dan SVI/HSRP; ubah guest 80 menjadi /23.
3. Tambah AP di setiap gedung dan AP outdoor (10 port di Tanjungpinang-Access-Rektorat-IT).
4. Uji single uplink Tanjungpinang-Access-Stasiun-Laut: link putus hanya mengisolasi stasiun.
5. Uji guest /23 dan asrama putra/putri.

---

## Changelog

- **1.8 - 11 Desember 2026:** PT 9.0.1 mengunci interface WLAN pada interface default; override interface per AP Group tidak tersedia. SSID mahasiswa dipecah per gedung (`Kampus-Mahasiswa-F1`-`Kampus-Mahasiswa-F4`, `Kampus-Mahasiswa-Pustaka`); AP Group tetap dipakai untuk memilih WLAN per grup. Hasil uji GUI: beberapa WLAN bisa dipilih dalam satu AP Group, interface tidak bisa diubah. Tutorial DMZ 11.3 ditambahkan; HTTPS end-to-end dari Internet-Simulasi ke `203.0.113.2` terverifikasi live PT 9.0.1.
- **1.7 - 10 Desember 2026:** Alur Batam-WLC dibuat linear (12.0-12.7); interface dinamis dan WLAN Guest dibuat manual, Port Number 1; AP Group per AP (7 grup Batam / 9 grup Tanjungpinang) dengan Kampus-Staf dan Kampus-Tamu di setiap grup, default-group kosong; jumlah AP PT 15 (Batam 7, Tanjungpinang 8); limitasi wizard WLC tidak membuat interface dinamis, limitasi PT memuat 15 AP total.
- **1.6 - 10 Desember 2026:** VLAN 90 diselaraskan ke `/23` (SVI, wildcard ACL, pool DHCP `corp-int`); VLAN 80 Kampus Tanjungpinang diverifikasi `/23`; tutorial Batam-WLC 3504 ditulis ulang mengikuti wizard PT 9.0.1; pool DHCP Wi-Fi (`mhs-f1`-`mhs-f4`, `pustaka`, `asrama-int`) dan Batam-Laptop-Asrama dilengkapi; temuan audit playbook diselesaikan.
- **1.5 - 5 Desember 2026:** Baseline 1.5.

*Akhir dokumen - panduan build Kampus Batam.*
