# 3TIMA Campus Network — Device Configuration Playbook

**Konfigurasi CLI lengkap per device + panduan GUI untuk Cisco Packet Tracer**

| Item | Nilai |
|---|---|
| Project | SRWE Final Project - Class A |
| Skenario | 3TIMA Campus Network |
| Versi | 1.7 |
| Tanggal | 10 Desember 2026 |
| Status | Panduan build dan GUI. Konfigurasi final per device ada di `campus-cli-per-device.md` dan `campus-cli-per-device-KampusB.md`; bagian yang belum diuji berstatus Planned |

---

> **Sumber konfigurasi.** Dokumen ini menjelaskan urutan build, langkah GUI, dan verifikasi. Blok CLI final ada di `campus-cli-per-device.md` (Kampus A) dan `campus-cli-per-device-KampusB.md` (Kampus B). Kalau blok di playbook berbeda dengan CLI, CLI yang dipakai.
>
> Kampus A (`10.30.x.x`) dan Kampus B (`10.31.x.x`) adalah dua kampus mandiri. Masing-masing punya core, edge, ISP, dan WLC sendiri. Tidak ada akses privat antar-kampus; internet Kampus B lewat ISP-R1-B ke ISP-R1 Kampus A.

## Daftar Isi

1. [Cara Memakai Dokumen Ini](#1-cara-memakai-dokumen-ini)
2. [Peta Device: CLI vs GUI](#2-peta-device-cli-vs-gui)
3. [Ringkasan Addressing](#3-ringkasan-addressing)
4. [Blok Bersama (dipakai banyak device)](#4-blok-bersama)
5. [CORE-SW1](#5-core-sw1)
6. [CORE-SW2](#6-core-sw2)
7. [ACC-F1 + ACC-F2/F3/F4](#7-acc-f1--acc-f2f3f4)
8. [ACC-SHARED](#8-acc-shared)
9. [EDGE-R1](#9-edge-r1)
10. [ISP-R1](#10-isp-r1)
11. [Server-PT: DHCP-DNS-SRV, WEB-SRV, INET-SRV (GUI)](#11-server-pt-gui)
12. [WLC 3504 + AP 3702i (GUI)](#12-wlc-3504--ap-3702i-gui)
13. [Endpoint: PC & Laptop (GUI)](#13-endpoint-pc--laptop-gui)
14. [Verifikasi](#14-verifikasi)
15. [Log Limitasi PT](#15-log-limitasi-pt)
16. [Urutan Build (Fase A-L)](#16-urutan-build-fase-a-l)
17. [Inter-Campus Link ke Kampus B](#17-inter-campus-link-ke-kampus-b-isp-r1--isp-r1-b)
18. [Perluasan Kampus A: ACC-LIB dan ACC-ASRAMA](#18-perluasan-kampus-a-acc-lib-dan-acc-asrama)
19. [Fase K dan L](#19-fase-k-dan-l)

---

## 1. Cara Memakai Dokumen Ini

- Buka tab **CLI** di tiap router/switch (atau **Config → CLI**), lalu paste per blok. Masuk dulu dengan `enable` → `configure terminal`.
- Setiap device punya **urutan paste** di bagian atasnya. Ikuti urutannya persis.
- **ACL dan pembatasan VTY sengaja dipisah** ke blok "Fase I" dan dipasang **paling akhir**. Kalau ACL dipasang terlalu awal, kamu tidak bisa membedakan masalah konektivitas dengan masalah policy.
- Blok per device dipaste **berurutan dalam satu sesi config mode**. Hanya Blok V yang menutup dengan `end` + `write memory`. Pengecualian: Blok S punya sesi sendiri karena butuh `reload`.
- Simpan file `.pkt` di tiap akhir fase (lihat bagian 16).
- **CORE-SW1/2 wajib ganti template SDM dulu** (Blok S di bagian 4, butuh `reload`). Template bawaan `desktop default` menolak semua konfigurasi IPv6. Access switch 2960 tidak perlu.
- Fitur yang **ditolak PT** (misalnya DHCP snooping di sebagian image 2960) **jangan diklaim berhasil**. Catat di bagian 15. Untuk IPv6 di core, pastikan dulu SDM sudah dual sebelum menyimpulkan fitur tidak didukung.
- Password `class` hanya untuk lab. Jangan dipakai di jaringan sungguhan.
- Model yang diasumsikan: CORE-SW1/2 = **3560-24PS**, ACC-* = **2960-24TT**, EDGE-R1/ISP-R1 = **2911**.

> Kalau PT menolak sebuah perintah, jangan langsung menyimpulkan salah ketik. Cek dulu apakah itu fitur yang tidak didukung (bagian 15), atau prasyaratnya belum aktif (contoh: SDM template untuk IPv6).

---

## 2. Peta Device: CLI vs GUI

| Device | Model PT | Cara konfigurasi |
|---|---|---|
| CORE-SW1, CORE-SW2 | Cisco 3560-24PS | CLI |
| ACC-F1, ACC-F2, ACC-F3, ACC-F4, ACC-SHARED, ACC-LIB, ACC-ASRAMA | Cisco 2960-24TT | CLI |
| EDGE-R1, ISP-R1 | Cisco 2911 | CLI |
| DHCP-DNS-SRV, WEB-SRV, DMZ-SRV, INET-SRV | Server-PT | GUI saja (Desktop + Services) |
| WLC | Cisco WLC 3504 | GUI saja (browser HTTPS dari PC-MGMT) |
| APs (56 secara desain, 7 di PT) | Cisco 3702i Aironet Lightweight AP | GUI saja (join via DHCP option 150) |
| PC-F1…F4, PC-ADMIN, PC-LIB, PC-MGMT, PC-CYBER, PC-PLC | PC-PT | GUI saja (Desktop) |
| LAP-CORP, LAP-GUEST, LAP-ASRAMA | Laptop-PT | GUI saja (Desktop + Config) |

---

## 3. Ringkasan Addressing

### VLAN dan HSRP

| VLAN | Nama A / B | Subnet A | Subnet B | HSRP Active |
|---:|---|---|---|---|
| 10 | FTIM / FKP | 10.30.10.0/24 | 10.31.10.0/24 | CORE-SW1 / CORE-SW1-B |
| 20 | FTDS / FPP | 10.30.20.0/24 | 10.31.20.0/24 | CORE-SW2 / CORE-SW2-B |
| 30 | FMPL / FAPP | 10.30.30.0/24 | 10.31.30.0/24 | CORE-SW1 / CORE-SW1-B |
| 40 | FBPI / FKBM | 10.30.40.0/24 | 10.31.40.0/24 | CORE-SW2 / CORE-SW2-B |
| 50 | ADMIN | 10.30.50.0/24 | 10.31.50.0/24 | CORE-SW1 / CORE-SW1-B |
| 60 | LIBRARY | 10.30.60.0/24 | 10.31.60.0/24 | CORE-SW2 / CORE-SW2-B |
| 70 | SERVER_FARM | 10.30.70.0/24 | 10.31.70.0/24 | CORE-SW1 / CORE-SW1-B |
| 80 | GUEST | 10.30.80.0/24 | 10.31.80.0/23 | CORE-SW2 / CORE-SW2-B |
| 90 | WLAN_CORP | 10.30.90.0/23 | 10.31.90.0/23 | CORE-SW1 / CORE-SW1-B |
| 95 | AP_MGMT | 10.30.95.0/24 | 10.31.95.0/24 | CORE-SW1 / CORE-SW1-B |
| 99 | MANAGEMENT | 10.30.99.0/24 | 10.31.99.0/24 | CORE-SW2 / CORE-SW2-B |
| 11 | WIFI_MHS_F1 | 10.30.128.0/22 | 10.31.128.0/22 | CORE-SW1 / CORE-SW1-B |
| 21 | WIFI_MHS_F2 | 10.30.132.0/22 | 10.31.132.0/22 | CORE-SW2 / CORE-SW2-B |
| 31 | WIFI_MHS_F3 | 10.30.136.0/22 | 10.31.136.0/22 | CORE-SW1 / CORE-SW1-B |
| 41 | WIFI_MHS_F4 | 10.30.140.0/22 | 10.31.140.0/22 | CORE-SW2 / CORE-SW2-B |
| 61 | WIFI_PUSTAKA | 10.30.144.0/22 | 10.31.144.0/23 | CORE-SW2 / CORE-SW2-B |
| 71 | DMZ | 10.30.71.0/24 | - | CORE-SW1 |
| 110 | LAB_INDUSTRI | 10.30.110.0/24 | - | CORE-SW1 |
| 120 | CYBER_LAB | 10.30.120.0/24 | - | CORE-SW2 |
| 150 | ASRAMA_INTL / ASRAMA_PUTRA | 10.30.148.0/23 | 10.31.148.0/22 | CORE-SW2 / CORE-SW2-B |
| 151 | ASRAMA_PUTRI | - | 10.31.152.0/22 | CORE-SW1-B |
| 115 | STASIUN_LAUT | - | 10.31.115.0/24 | CORE-SW1-B |
| 100 | CORE_TRANSIT | 10.30.100.8/30 | 10.31.100.8/30 | tanpa HSRP |
| 998 | PARKING | port tidak dipakai | port tidak dipakai | - |
| 999 | NATIVE | native VLAN trunk | native VLAN trunk | - |

Wi-Fi client VLANs (11, 21, 31, 41, 61, 150, 151) tidak ditulis di switch access biasa. Port AP memakai access VLAN 95; VLAN klien hanya lewat trunk WLC ke core.

### Link routed dan alamat penting

| Link | Subnet | Alamat |
|---|---|---|
| CORE-SW1 F0/24 ↔ EDGE-R1 G0/0 | 10.30.100.0/30 | CORE `.1`, EDGE `.2` |
| CORE-SW2 F0/24 ↔ EDGE-R1 G0/1 | 10.30.100.4/30 | CORE `.5`, EDGE `.6` |
| CORE-SW1-B F0/24 ↔ EDGE-R1-B G0/0 | 10.31.100.0/30 | CORE `.1`, EDGE `.2` |
| CORE-SW2-B F0/24 ↔ EDGE-R1-B G0/1 | 10.31.100.4/30 | CORE `.5`, EDGE `.6` |
| EDGE-R1 G0/2 ↔ ISP-R1 G0/0 | 203.0.113.0/30 | ISP `.1`, EDGE `.2` |
| EDGE-R1-B G0/2 ↔ ISP-R1-B G0/0 | 203.0.113.4/30 | ISP-B `.5`, EDGE-B `.6` |
| ISP-R1 G0/1 ↔ INET-SRV | 198.51.100.0/24 | ISP `.1`, INET-SRV `.10` |
| ISP-R1 G0/2 ↔ ISP-R1-B G0/1 | 203.0.113.8/30 | ISP `.9`, ISP-B `.10` |

| Device | IP management Kampus A | IP management Kampus B |
|---|---|---|
| ACC-F1 / F2 / F3 / F4 | 10.30.99.10 / .11 / .12 / .13 | 10.31.99.10 / .11 / .12 / .13 |
| ACC-SHARED | 10.30.99.14 | 10.31.99.14 |
| ACC-LIB / ACC-ASRAMA | 10.30.99.15 / .16 | - |
| ACC-ASRAMA-B / ACC-LAUT-B | - | 10.31.99.15 / .16 |
| WLC | 10.30.99.20 | 10.31.99.20 |
| PC-MGMT | 10.30.99.30 | 10.31.99.30 |
| AP (DHCP `AP_POOL`) | 10.30.95.10-.250 | 10.31.95.10-.250 |
| DHCP-DNS-SRV / WEB-SRV | 10.30.70.10 / 10.30.70.12 | 10.31.70.10 / 10.31.70.12 |
| DMZ-SRV | 10.30.71.10 | - |
| INET-SRV | 198.51.100.10 | 198.51.100.10 |

### Prefix IPv6 (SLAAC)

Campus A prefix `2001:DB8:3000::/48`, Campus B prefix `2001:DB8:3001::/48`. Setiap VLAN memakai `/64`. DHCPv6 tidak dipakai (limitasi V5). IPv6 tidak memakai HSRP; pengirim RA adalah core yang HSRP-Active untuk VLAN tersebut. Hanya VLAN 10-60 yang punya IPv6; VLAN tambahan IPv4 saja.

| VLAN | Nama A / B | Prefix A | Prefix B | Pengirim RA | Status |
|---:|---|---|---|---|---|
| 10 | FTIM / FKP | `2001:DB8:3000:10::/64` | `2001:DB8:3001:10::/64` | CORE-SW1 / CORE-SW1-B | Implemented, verifikasi klien tertunda |
| 20 | FTDS / FPP | `2001:DB8:3000:20::/64` | `2001:DB8:3001:20::/64` | CORE-SW2 / CORE-SW2-B | Implemented, verifikasi klien tertunda |
| 30 | FMPL / FAPP | `2001:DB8:3000:30::/64` | `2001:DB8:3001:30::/64` | CORE-SW1 / CORE-SW1-B | Planned |
| 40 | FBPI / FKBM | `2001:DB8:3000:40::/64` | `2001:DB8:3001:40::/64` | CORE-SW2 / CORE-SW2-B | Planned |
| 50 | ADMIN | `2001:DB8:3000:50::/64` | `2001:DB8:3001:50::/64` | CORE-SW1 / CORE-SW1-B | Planned |
| 60 | LIBRARY | `2001:DB8:3000:60::/64` | `2001:DB8:3001:60::/64` | CORE-SW2 / CORE-SW2-B | Planned |

VLAN 70, 80, 90, 99 dan semua VLAN tambahan tidak punya IPv6. Status Planned diubah menjadi Implemented hanya setelah konfigurasi diterima dan klien terbukti dapat alamat SLAAC.

---

## 4. Blok Bersama

Blok-blok ini dipakai berulang oleh beberapa device. Ganti `<DEVICE>` dengan hostname-nya.

### Blok S — SDM template (hanya CORE-SW1 dan CORE-SW2, Fase B)

3560-24PS di PT memakai template `desktop default`, yang **tidak** mengalokasikan sumber daya IPv6. Akibatnya `ipv6 unicast-routing`, alamat IPv6 SVI, dan perintah IPv6 lain ditolak. Ganti template sekali per core, **sebelum** Blok A pada device baru.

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

### Blok A — Baseline SWITCH (semua core + access)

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

### Blok A-R — Baseline ROUTER (EDGE-R1)

Sama seperti Blok A, tetapi **tanpa** dua baris terakhir (`vtp mode transparent` dan `spanning-tree mode rapid-pvst`).

### Blok V — Pembatasan VTY (Fase I, dipasang paling akhir)

Hanya **PC-MGMT (10.30.99.30)** yang boleh SSH. Pasang di semua IOS device kecuali ISP-R1.

```text
ip access-list standard ACL_VTY_MGMT
 permit host 10.30.99.30
line vty 0 4
 access-class ACL_VTY_MGMT in
line vty 5 15
 access-class ACL_VTY_MGMT in
end
write memory
```

### Blok P — Policy ACL di kedua core (Fase I, identik di CORE-SW1 dan CORE-SW2)

Nama dan isi ACL **harus sama persis** di kedua core. Itu bagian dari requirement.

```text
ip access-list extended ACL_FACULTY_IN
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

ip access-list extended ACL_ADMIN_IN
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

ip access-list extended ACL_LIBRARY_IN
 permit udp any eq 68 any eq 67
 permit icmp any any echo-reply
 permit icmp any 10.30.60.0 0.0.0.255
 permit udp any host 10.30.70.10 eq 53
 permit tcp any host 10.30.70.12 eq 443
 permit icmp any 10.30.70.0 0.0.0.255
 deny   ip any 10.30.0.0 0.0.255.255
 permit ip any any

ip access-list extended ACL_GUEST_IN
 permit udp any eq 68 any eq 67
 permit icmp any any echo-reply
 permit icmp any 10.30.80.0 0.0.0.255
 permit udp any host 10.30.70.10 eq 53
 permit tcp any host 10.30.70.12 eq 443
 deny   ip any 10.30.0.0 0.0.255.255
 permit ip any any

ip access-list extended ACL_CORP_IN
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

ip access-list extended ACL_MGMT_IN
 permit ip any any

! ---- Apply inbound on each client SVI ----
interface Vlan10
 ip access-group ACL_FACULTY_IN in
interface Vlan20
 ip access-group ACL_FACULTY_IN in
interface Vlan30
 ip access-group ACL_FACULTY_IN in
interface Vlan40
 ip access-group ACL_FACULTY_IN in
interface Vlan50
 ip access-group ACL_ADMIN_IN in
interface Vlan60
 ip access-group ACL_LIBRARY_IN in
interface Vlan80
 ip access-group ACL_GUEST_IN in
interface Vlan90
 ip access-group ACL_CORP_IN in
interface Vlan99
 ip access-group ACL_MGMT_IN in
exit
```

> - ACL **tidak** dipasang di VLAN 70 (server farm) dan VLAN 100 (transit).
> - PT ACL **tidak stateful**, jadi `permit icmp any any echo-reply` wajib ada di setiap ACL. ACL Guest sengaja tidak memakai `established`.
> - **Antar-VLAN client hanya ICMP yang lolos.** `ACL_FACULTY_IN`, `ACL_ADMIN_IN`, dan `ACL_CORP_IN` memuat `deny ip` ke segmen client setelah baris `permit icmp`, sehingga TCP/UDP antar-VLAN client jatuh ke `deny`, sementara internet tetap lewat `permit ip any any` terakhir. Ini mengikuti policy matrix "ICMP only". Kalau matrix proyekmu mengizinkan semua trafik antar-VLAN client, hapus baris `deny ip any 10.30.x.0 ...` itu dari ketiga ACL di **kedua core** (isi tetap harus identik).
> - **IPv6 ACL ada di Blok P-6 (validated), bukan di Blok P.** Lihat Blok P-6 di bawah.

### ACL yang hanya ada di CLI

Blok P di playbook adalah ACL dasar per-VLAN; versi final lengkap mengikuti CLI. Tabel ini hanya pointer, bukan salinan konfigurasi.

| Nama ACL | Dipasang di SVI/VLAN | Bagian CLI |
|---|---|---|
| `ACL_WIFI_MHS_IN` | VLAN 11, 21, 31, 41, 61 | `campus-cli-per-device.md` bagian 1-2 (CORE-SW1/CORE-SW2), blok ACL global |
| `ACL_ASRAMA_IN` | VLAN 150 | `campus-cli-per-device.md` bagian 1-2 (CORE-SW1/CORE-SW2), blok ACL global |
| `ACL_AP_IN` | VLAN 95 | `campus-cli-per-device.md` bagian 1-2 (CORE-SW1/CORE-SW2), blok ACL global |
| `ACL_DMZ_IN` | VLAN 71 | `campus-cli-per-device.md` bagian 1-2 (CORE-SW1/CORE-SW2), blok ACL global |
| `ACL_LAB_INDUSTRI_IN` | VLAN 110 | `campus-cli-per-device.md` bagian 1-2 (CORE-SW1/CORE-SW2), blok ACL global |
| `ACL_CYBER_IN` | VLAN 120 | `campus-cli-per-device.md` bagian 1-2 (CORE-SW1/CORE-SW2), blok ACL global |

### Blok P-6 — IPv6 ACL (validated, pasang di kedua core)

**Status: validated** di CORE-SW1 dan CORE-SW2. `ipv6 access-list` dan `ipv6 traffic-filter` diterima setelah Blok S (SDM `dual-ipv4-and-ipv6`). Penolakan awal hanya karena template `desktop default`, bukan kurangnya dukungan ACL IPv6. Jalankan **hanya setelah** Blok S dan bagian 5.4 / 6.4 berhasil. Isi identik di kedua core. Blok ini dipaste di config mode, sesudah Blok P dan sebelum Blok V.

```text
ipv6 access-list V6_CLIENT_IN
 permit icmp any any
 permit udp any eq 546 any eq 547
 deny ipv6 any any
exit
interface Vlan10
 ipv6 traffic-filter V6_CLIENT_IN in
exit
interface Vlan20
 ipv6 traffic-filter V6_CLIENT_IN in
exit
! ---- Ekspansi VLAN 30/40/50/60 (Planned, pasang hanya jika SVI IPv6 sudah ada) ----
interface Vlan30
 ipv6 traffic-filter V6_CLIENT_IN in
exit
interface Vlan40
 ipv6 traffic-filter V6_CLIENT_IN in
exit
interface Vlan50
 ipv6 traffic-filter V6_CLIENT_IN in
exit
interface Vlan60
 ipv6 traffic-filter V6_CLIENT_IN in
exit
```

> **Ekspansi VLAN 30–60 (Planned):** keputusan parity FR-22: ACL yang sama dipasang inbound di SVI VLAN 30, 40, 50, 60 di **kedua core**. Terbukti berhasil hanya untuk VLAN 10/20. Untuk VLAN 30–60 lampirkan bukti baru setelah diterapkan. Kalau ada SVI yang menolak, catat limitasi di bagian 15 dan jangan klaim filtering aktif di VLAN itu. Kalau kamu memutuskan menunda parity, hapus empat blok `interface Vlan30`–`Vlan60` di atas dan catat penundaan di bagian 15.
>
> **Verifikasi setelah paste (kedua core):** `show ipv6 access-list`, `show ipv6 interface vlan 10`, `show ipv6 interface vlan 20` (dan `vlan 30` sampai `vlan 60` setelah ekspansi).
>
> `show ipv6 access-list` harus menampilkan `V6_CLIENT_IN` beserta tiga baris (`permit icmp`, `permit udp eq 546 ... eq 547`, `deny ipv6`). `show ipv6 interface vlan 10` dan `vlan 20` harus menampilkan `Inbound access list V6_CLIENT_IN`. Kalau filter tidak muncul di salah satu SVI, ulangi `ipv6 traffic-filter V6_CLIENT_IN in` di SVI tersebut.
>
> **Efek ACL:** klien hanya diizinkan ICMPv6 (termasuk ND, RS/RA, echo) dan DHCPv6. Trafik IPv6 lain (TCP/UDP ke server, DNS over IPv6) ditolak. Ini konsisten dengan desain: IPv6 dipakai untuk addressing (SLAAC) dan uji reachability, sementara DNS/aplikasi tetap via IPv4. Baris `permit udp any eq 546 any eq 547` dipertahankan sebagai placeholder bila DHCPv6 suatu saat didukung image PT.
>
> **Bukti V13 / FR-22:** simpan output ketiga perintah di atas dari CORE-SW1 dan CORE-SW2 sebagai lampiran. Jangan klaim filtering aktif tanpa bukti ini.
>
> **Versi tambahan VLAN 30–60:** blok paste terpisah (SVI + filter, per core) ada di **Blok G2** pada bagian 5.4 (CORE-SW1) dan 6.4 (CORE-SW2).

---

> **Konfigurasi final per device ada di file CLI.** Bagian 5-10 menjelaskan urutan build dan verifikasi. Blok konfigurasi final ada di `campus-cli-per-device.md` (Kampus A) dan `campus-cli-per-device-KampusB.md` (Kampus B); kalau ada perbedaan, CLI yang dipakai.

## 5. CORE-SW1

**Urutan paste:** Blok S (SDM + `reload`) → Blok A (`hostname CORE-SW1`) → 5.1 → 5.2 → 5.3 → 5.4 (Fase IPv6) → Blok P → Blok P-6 → Blok V → `write memory`

### 5.1 VLAN database dan Layer 2 (Fase C)

```text
ip routing

vlan 10
 name FTIM
vlan 20
 name FTDS
vlan 30
 name FMPL
vlan 40
 name FBPI
vlan 50
 name ADMIN
vlan 60
 name LIBRARY
vlan 70
 name SERVER_FARM
vlan 80
 name GUEST
vlan 90
 name WLAN_CORP
vlan 99
 name MANAGEMENT
vlan 100
 name CORE_TRANSIT
vlan 998
 name PARKING
vlan 999
 name NATIVE
exit

! ---- Core-to-Core LACP (satu-satunya link yang membawa VLAN 100) ----
interface range GigabitEthernet0/1 - 2
 description LACP member to CORE-SW2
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
 description Trunk to ACC-F1 G0/1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10,95,99,110
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
interface FastEthernet0/2
 description Trunk to ACC-F2 G0/1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 20,95,99,120
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
interface FastEthernet0/3
 description Trunk to ACC-F3 G0/1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 30,95,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
interface FastEthernet0/4
 description Trunk to ACC-F4 G0/1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 40,95,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
interface FastEthernet0/5
 description Trunk to ACC-SHARED G0/1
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

> Setelah ini jalankan `show etherchannel summary` dan `show etherchannel port-channel`. Po1 harus berstatus **SU** dengan Gi0/1 dan Gi0/2 berstatus **P**. Status live 2026-12-10: Po1 masih **SD** dengan member **I** walau config identik; lihat V35 dan urutan pemulihan T1 di CLI. Jangan langsung memakai `mode on`.

### 5.2 Layer 3: SVI, HSRP, routed port, routing (Fase D dan E)

```text
! ---- Active: VLAN 10, 30, 50, 70, 90 (priority 110) ----
interface Vlan10
 description FTIM - HSRP active
 ip address 10.30.10.2 255.255.255.0
 standby 10 ip 10.30.10.1
 standby 10 priority 110
 standby 10 preempt
 ip helper-address 10.30.70.10
 no shutdown
interface Vlan30
 description FMPL - HSRP active
 ip address 10.30.30.2 255.255.255.0
 standby 30 ip 10.30.30.1
 standby 30 priority 110
 standby 30 preempt
 ip helper-address 10.30.70.10
 no shutdown
interface Vlan50
 description ADMIN - HSRP active
 ip address 10.30.50.2 255.255.255.0
 standby 50 ip 10.30.50.1
 standby 50 priority 110
 standby 50 preempt
 ip helper-address 10.30.70.10
 no shutdown
interface Vlan70
 description SERVER_FARM - HSRP active (no helper)
 ip address 10.30.70.2 255.255.255.0
 standby 70 ip 10.30.70.1
 standby 70 priority 110
 standby 70 preempt
 no shutdown
interface Vlan90
 description WLAN_CORP - HSRP active
 ip address 10.30.90.2 255.255.254.0
 standby 90 ip 10.30.90.1
 standby 90 priority 110
 standby 90 preempt
 ip helper-address 10.30.70.10
 no shutdown

! ---- Standby: VLAN 20, 40, 60, 80, 99 (priority 100) ----
interface Vlan20
 description FTDS - HSRP standby
 ip address 10.30.20.2 255.255.255.0
 standby 20 ip 10.30.20.1
 standby 20 priority 100
 standby 20 preempt
 ip helper-address 10.30.70.10
 no shutdown
interface Vlan40
 description FBPI - HSRP standby
 ip address 10.30.40.2 255.255.255.0
 standby 40 ip 10.30.40.1
 standby 40 priority 100
 standby 40 preempt
 ip helper-address 10.30.70.10
 no shutdown
interface Vlan60
 description LIBRARY - HSRP standby
 ip address 10.30.60.2 255.255.255.0
 standby 60 ip 10.30.60.1
 standby 60 priority 100
 standby 60 preempt
 ip helper-address 10.30.70.10
 no shutdown
interface Vlan80
 description GUEST - HSRP standby
 ip address 10.30.80.2 255.255.255.0
 standby 80 ip 10.30.80.1
 standby 80 priority 100
 standby 80 preempt
 ip helper-address 10.30.70.10
 no shutdown
interface Vlan99
 description MANAGEMENT - HSRP standby (no helper)
 ip address 10.30.99.2 255.255.255.0
 standby 99 ip 10.30.99.1
 standby 99 priority 100
 standby 99 preempt
 no shutdown

! ---- VLAN 100 transit: tanpa HSRP, tanpa ACL, tanpa helper ----
interface Vlan100
 description CORE_TRANSIT - floating default next-hop (Po1 only)
 ip address 10.30.100.9 255.255.255.252
 no shutdown

! ---- Routed link ke EDGE-R1 ----
interface FastEthernet0/24
 description Routed link to EDGE-R1 G0/0
 no switchport
 ip address 10.30.100.1 255.255.255.252
 no shutdown

! ---- Default route: utama via EDGE, cadangan via SVI 100 CORE-SW2 ----
ip route 0.0.0.0 0.0.0.0 10.30.100.2
ip route 0.0.0.0 0.0.0.0 10.30.100.10 10
```

> **SVI tambahan:** SVI/HSRP VLAN 61, 71, 110, 120, dan 150 ada di CLI `campus-cli-per-device.md` bagian 1 (CORE-SW1) dan bagian 2 (CORE-SW2). Playbook tidak menyalin blok itu; CLI yang dipakai.

### 5.3 Verifikasi cepat sebelum lanjut

```text
show standby brief
show ip interface brief
show ip route
```

### 5.4 IPv6 (Fase G)

**Prasyarat:** Blok S sudah aktif (`show sdm prefer` = `dual-ipv4-and-ipv6`). CORE-SW1 mengirim RA untuk **VLAN 10, 30, dan 50** (SLAAC). RA untuk VLAN 20, 40, dan 60 di-suppress. VLAN 30–60 berstatus **Planned**: paste setelah VLAN 10/20 lulus uji.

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

> Kalau `ipv6 unicast-routing` ditolak, cek `show sdm prefer` dulu. Kalau `ipv6 nd ra suppress` ditolak, coba `ipv6 nd suppress-ra` (sintaks image IOS yang lebih lama). Kalau masih gagal setelah SDM dual, catat sebagai limitasi V5.
>
> **Status di lab:** SDM dual dan `ipv6 unicast-routing` sudah diterima di CORE-SW1. Alamat IPv6 SVI VLAN 10/20 **belum diuji ulang**. SVI VLAN 30–60 **belum diterapkan** (Planned). Cek dengan `show ipv6 interface brief`.

**Blok G2 — Delta IPv6 khusus VLAN 30, 40, 50, 60 (CORE-SW1, siap paste)**

Blok ini hanya menyentuh **VLAN 30, 40, 50, 60**. VLAN 10/20 (sudah terpasang) dan VLAN 70, 80, 90, 99 tidak disentuh. Tidak ada perubahan IPv4, HSRP, STP, EtherChannel, maupun ACL IPv4. Baris di bawah sama persis dengan ekspansi VLAN 30–60 di Blok 2 dan Blok 3 CORE-SW1, hanya dipisah supaya bisa dipaste sendiri. Kalau Blok 2/3 versi lengkap sudah dipaste, mengulang blok ini aman (alamat dan filter yang sama hanya ditimpa).

CORE-SW1 mengirim RA untuk VLAN 30, 50. RA untuk VLAN 40, 60 di-suppress. Pola ini **sengaja kebalikan** dari CORE-SW2: IPv6 tidak memakai HSRP, jadi hanya satu core yang jadi pengirim RA per VLAN.

| VLAN | Alamat SVI | RA | Filter |
|---:|---|---|---|
| 30 | `2001:DB8:3000:30::1/64` | aktif (mengirim RA) | `V6_CLIENT_IN` inbound |
| 40 | `2001:DB8:3000:40::1/64` | `ipv6 nd ra suppress` | `V6_CLIENT_IN` inbound |
| 50 | `2001:DB8:3000:50::1/64` | aktif (mengirim RA) | `V6_CLIENT_IN` inbound |
| 60 | `2001:DB8:3000:60::1/64` | `ipv6 nd ra suppress` | `V6_CLIENT_IN` inbound |

*Langkah 1 — cek prasyarat (mode exec):*

```text
show sdm prefer
show ipv6 access-list V6_CLIENT_IN
show standby brief
```

Yang diharapkan: SDM `dual-ipv4-and-ipv6`. `V6_CLIENT_IN` sudah ada dengan tiga baris (`permit icmp any any`, `permit udp any eq 546 any eq 547`, `deny ipv6 any any`). Di `show standby brief`, HSRP Active untuk VLAN 30 dan 50 = CORE-SW1, VLAN 40 dan 60 = CORE-SW2. Kalau `V6_CLIENT_IN` **sudah ada**, lewati Langkah 2.

*Langkah 2 — hanya jika `V6_CLIENT_IN` belum ada* (jangan dipaste kalau ACL sudah ada, supaya baris tidak berulang):

```text
enable
configure terminal

ipv6 access-list V6_CLIENT_IN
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

! ---- Blok G2: SVI IPv6 VLAN 30/40/50/60 (CORE-SW1) ----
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

! ---- Blok G2: ACL V6_CLIENT_IN inbound VLAN 30/40/50/60 ----
interface Vlan30
 ipv6 traffic-filter V6_CLIENT_IN in
exit
interface Vlan40
 ipv6 traffic-filter V6_CLIENT_IN in
exit
interface Vlan50
 ipv6 traffic-filter V6_CLIENT_IN in
exit
interface Vlan60
 ipv6 traffic-filter V6_CLIENT_IN in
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
show ipv6 access-list V6_CLIENT_IN
show running-config | include ipv6 address
show running-config | include ipv6 traffic-filter
show running-config | include ipv6 nd
```

Status yang diharapkan di CORE-SW1 (format teks PT bisa sedikit berbeda dari IOS asli):

| Perintah | Yang diharapkan |
|---|---|
| `show ipv6 interface brief` | `Vlan30`, `Vlan40`, `Vlan50`, `Vlan60` berstatus `[up/up]`, masing-masing dengan alamat `2001:DB8:3000:XX::1`. Tidak ada alamat IPv6 di Vlan70, Vlan80, Vlan90, Vlan99 |
| `show ipv6 interface vlan XX` | `IPv6 is enabled`, `Global unicast address(es): 2001:DB8:3000:XX::1, subnet is 2001:DB8:3000:XX::/64`, dan `Inbound access list V6_CLIENT_IN` |
| `show ipv6 interface vlan 30` dan `vlan 50` | RA **tidak** ter-suppress (muncul baris `ND router advertisements are sent every ...`) |
| `show ipv6 interface vlan 40` dan `vlan 60` | RA ter-suppress (muncul `ND RAs are suppressed`) |
| `show ipv6 access-list V6_CLIENT_IN` | Tiga baris ACL; hit counter `permit icmp` naik setelah klien ping SVI |
| `show running-config \| include ipv6 address` | Tepat **enam** alamat: VLAN 10, 20, 30, 40, 50, 60 |
| `show running-config \| include ipv6 traffic-filter` | Tepat **enam** baris `ipv6 traffic-filter V6_CLIENT_IN in` (VLAN 10–60), tidak ada di VLAN 70/80/90/99 |
| `show running-config \| include ipv6 nd` | `ipv6 nd ra suppress` untuk VLAN 40 dan 60 (ditambah VLAN 20 dari konfigurasi lama) |

Status VLAN 30–60 tetap **Planned** sampai klien (PC-F3, PC-F4, PC-ADMIN, PC-LIB) terbukti dapat alamat SLAAC dan output di atas disimpan sebagai lampiran V13 / FR-22. Setelah itu baru ubah menjadi **Implemented**.

---

## 6. CORE-SW2

**Urutan paste:** Blok S (SDM + `reload`) → Blok A (`hostname CORE-SW2`) → 6.1 → 6.2 → 6.3 → 6.4 (IPv6) → Blok P → Blok P-6 → Blok V → `write memory`

### 6.1 VLAN database dan Layer 2 (Fase C)

Isinya sama dengan CORE-SW1 bagian 5.1. Satu-satunya beda ada di STP root di bagian akhir, jadi seluruh blok ditulis ulang supaya bisa langsung dipaste.

```text
ip routing

vlan 10
 name FTIM
vlan 20
 name FTDS
vlan 30
 name FMPL
vlan 40
 name FBPI
vlan 50
 name ADMIN
vlan 60
 name LIBRARY
vlan 70
 name SERVER_FARM
vlan 80
 name GUEST
vlan 90
 name WLAN_CORP
vlan 99
 name MANAGEMENT
vlan 100
 name CORE_TRANSIT
vlan 998
 name PARKING
vlan 999
 name NATIVE
exit

interface range GigabitEthernet0/1 - 2
 description LACP member to CORE-SW1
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
 description Trunk to ACC-F1 G0/2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10,95,99,110
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
interface FastEthernet0/2
 description Trunk to ACC-F2 G0/2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 20,95,99,120
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
interface FastEthernet0/3
 description Trunk to ACC-F3 G0/2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 30,95,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
interface FastEthernet0/4
 description Trunk to ACC-F4 G0/2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 40,95,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
interface FastEthernet0/5
 description Trunk to ACC-SHARED G0/2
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

### 6.2 Layer 3: SVI, HSRP, routed port, routing (Fase D dan E)

```text
! ---- Active: VLAN 20, 40, 60, 80, 99 (priority 110) ----
interface Vlan20
 description FTDS - HSRP active
 ip address 10.30.20.3 255.255.255.0
 standby 20 ip 10.30.20.1
 standby 20 priority 110
 standby 20 preempt
 ip helper-address 10.30.70.10
 no shutdown
interface Vlan40
 description FBPI - HSRP active
 ip address 10.30.40.3 255.255.255.0
 standby 40 ip 10.30.40.1
 standby 40 priority 110
 standby 40 preempt
 ip helper-address 10.30.70.10
 no shutdown
interface Vlan60
 description LIBRARY - HSRP active
 ip address 10.30.60.3 255.255.255.0
 standby 60 ip 10.30.60.1
 standby 60 priority 110
 standby 60 preempt
 ip helper-address 10.30.70.10
 no shutdown
interface Vlan80
 description GUEST - HSRP active
 ip address 10.30.80.3 255.255.255.0
 standby 80 ip 10.30.80.1
 standby 80 priority 110
 standby 80 preempt
 ip helper-address 10.30.70.10
 no shutdown
interface Vlan99
 description MANAGEMENT - HSRP active (no helper; local DHCP pool MGMT_AP)
 ip address 10.30.99.3 255.255.255.0
 standby 99 ip 10.30.99.1
 standby 99 priority 110
 standby 99 preempt
 no shutdown

! ---- Standby: VLAN 10, 30, 50, 70, 90 (priority 100) ----
interface Vlan10
 description FTIM - HSRP standby
 ip address 10.30.10.3 255.255.255.0
 standby 10 ip 10.30.10.1
 standby 10 priority 100
 standby 10 preempt
 ip helper-address 10.30.70.10
 no shutdown
interface Vlan30
 description FMPL - HSRP standby
 ip address 10.30.30.3 255.255.255.0
 standby 30 ip 10.30.30.1
 standby 30 priority 100
 standby 30 preempt
 ip helper-address 10.30.70.10
 no shutdown
interface Vlan50
 description ADMIN - HSRP standby
 ip address 10.30.50.3 255.255.255.0
 standby 50 ip 10.30.50.1
 standby 50 priority 100
 standby 50 preempt
 ip helper-address 10.30.70.10
 no shutdown
interface Vlan70
 description SERVER_FARM - HSRP standby (no helper)
 ip address 10.30.70.3 255.255.255.0
 standby 70 ip 10.30.70.1
 standby 70 priority 100
 standby 70 preempt
 no shutdown
interface Vlan90
 description WLAN_CORP - HSRP standby
 ip address 10.30.90.3 255.255.254.0
 standby 90 ip 10.30.90.1
 standby 90 priority 100
 standby 90 preempt
 ip helper-address 10.30.70.10
 no shutdown

interface Vlan100
 description CORE_TRANSIT - floating default next-hop (Po1 only)
 ip address 10.30.100.10 255.255.255.252
 no shutdown

interface FastEthernet0/24
 description Routed link to EDGE-R1 G0/1
 no switchport
 ip address 10.30.100.5 255.255.255.252
 no shutdown

ip route 0.0.0.0 0.0.0.0 10.30.100.6
ip route 0.0.0.0 0.0.0.0 10.30.100.9 10
```

> **SVI tambahan:** SVI/HSRP VLAN 61, 71, 110, 120, dan 150 ada di CLI `campus-cli-per-device.md` bagian 1 (CORE-SW1) dan bagian 2 (CORE-SW2). Playbook tidak menyalin blok itu; CLI yang dipakai.

### 6.3 DHCP cadangan untuk AP (Fase F)

Pool utama AP adalah `AP_POOL` di VLAN 95 (lihat CLI). Blok `MGMT_AP` di bawah adalah cadangan di VLAN 99. Ini yang mendemonstrasikan `ip dhcp excluded-address` sungguhan, karena Server-PT tidak punya exclusion list.

```text
ip dhcp excluded-address 10.30.99.1 10.30.99.99
ip dhcp excluded-address 10.30.99.120 10.30.99.254

ip dhcp pool MGMT_AP
 network 10.30.99.0 255.255.255.0
 default-router 10.30.99.1
 option 150 ip 10.30.99.20
 lease 0 8
```

> **Catatan:** `option 43` diganti **`option 150`**. AP Cisco 3702i di PT menemukan WLC 3504 lewat option 150, bukan option 43. Cek dengan `show running-config | section dhcp pool`.

### 6.4 IPv6 (Fase G)

**Prasyarat:** Blok S sudah aktif di CORE-SW2 (sudah berhasil di lab). CORE-SW2 mengirim RA untuk **VLAN 20, 40, dan 60** (**SLAAC**). RA untuk VLAN 10, 30, dan 50 di-suppress. VLAN 30–60 berstatus **Planned**: paste setelah VLAN 10/20 lulus uji. DHCPv6 stateful tidak dipakai karena `ipv6 dhcp pool` dan `ipv6 nd prefix ... no-autoconfig` ditolak di PT (limitasi V5).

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
> **Catatan desain:** IPv6 tidak memakai HSRP. VLAN 10, 30, dan 50 bergantung ke CORE-SW1; VLAN 20, 40, dan 60 bergantung ke CORE-SW2 untuk IPv6. Kalau salah satu core mati, IPv6 di VLAN itu tidak punya failover, sedangkan IPv4 tetap aman karena HSRP. Catat di SPOF register.
>
> **Status di lab:** SDM dual, `ipv6 unicast-routing`, alamat SVI, dan `ipv6 nd ra suppress` **berhasil** di CORE-SW2. Klien IPv6 **belum diuji**. SVI VLAN 30–60 **belum diterapkan** (Planned). Cek `show ipv6 interface brief` dan `show ipv6 interface vlan 20` (dan `vlan 30` sampai `vlan 60` setelah ekspansi).

**Blok G2 — Delta IPv6 khusus VLAN 30, 40, 50, 60 (CORE-SW2, siap paste)**

Blok ini hanya menyentuh **VLAN 30, 40, 50, 60**. VLAN 10/20 (sudah terpasang) dan VLAN 70, 80, 90, 99 tidak disentuh. Tidak ada perubahan IPv4, HSRP, STP, EtherChannel, maupun ACL IPv4. Baris di bawah sama persis dengan ekspansi VLAN 30–60 di Blok 2 dan Blok 3 CORE-SW2, hanya dipisah supaya bisa dipaste sendiri. Kalau Blok 2/3 versi lengkap sudah dipaste, mengulang blok ini aman (alamat dan filter yang sama hanya ditimpa).

CORE-SW2 mengirim RA untuk VLAN 40, 60. RA untuk VLAN 30, 50 di-suppress. Pola ini **sengaja kebalikan** dari CORE-SW1: IPv6 tidak memakai HSRP, jadi hanya satu core yang jadi pengirim RA per VLAN.

| VLAN | Alamat SVI | RA | Filter |
|---:|---|---|---|
| 30 | `2001:DB8:3000:30::2/64` | `ipv6 nd ra suppress` | `V6_CLIENT_IN` inbound |
| 40 | `2001:DB8:3000:40::2/64` | aktif (mengirim RA) | `V6_CLIENT_IN` inbound |
| 50 | `2001:DB8:3000:50::2/64` | `ipv6 nd ra suppress` | `V6_CLIENT_IN` inbound |
| 60 | `2001:DB8:3000:60::2/64` | aktif (mengirim RA) | `V6_CLIENT_IN` inbound |

*Langkah 1 — cek prasyarat (mode exec):*

```text
show sdm prefer
show ipv6 access-list V6_CLIENT_IN
show standby brief
```

Yang diharapkan: SDM `dual-ipv4-and-ipv6`. `V6_CLIENT_IN` sudah ada dengan tiga baris (`permit icmp any any`, `permit udp any eq 546 any eq 547`, `deny ipv6 any any`). Di `show standby brief`, HSRP Active untuk VLAN 30 dan 50 = CORE-SW1, VLAN 40 dan 60 = CORE-SW2. Kalau `V6_CLIENT_IN` **sudah ada**, lewati Langkah 2.

*Langkah 2 — hanya jika `V6_CLIENT_IN` belum ada* (jangan dipaste kalau ACL sudah ada, supaya baris tidak berulang):

```text
enable
configure terminal

ipv6 access-list V6_CLIENT_IN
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

! ---- Blok G2: SVI IPv6 VLAN 30/40/50/60 (CORE-SW2) ----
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

! ---- Blok G2: ACL V6_CLIENT_IN inbound VLAN 30/40/50/60 ----
interface Vlan30
 ipv6 traffic-filter V6_CLIENT_IN in
exit
interface Vlan40
 ipv6 traffic-filter V6_CLIENT_IN in
exit
interface Vlan50
 ipv6 traffic-filter V6_CLIENT_IN in
exit
interface Vlan60
 ipv6 traffic-filter V6_CLIENT_IN in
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
show ipv6 access-list V6_CLIENT_IN
show running-config | include ipv6 address
show running-config | include ipv6 traffic-filter
show running-config | include ipv6 nd
```

Status yang diharapkan di CORE-SW2 (format teks PT bisa sedikit berbeda dari IOS asli):

| Perintah | Yang diharapkan |
|---|---|
| `show ipv6 interface brief` | `Vlan30`, `Vlan40`, `Vlan50`, `Vlan60` berstatus `[up/up]`, masing-masing dengan alamat `2001:DB8:3000:XX::2`. Tidak ada alamat IPv6 di Vlan70, Vlan80, Vlan90, Vlan99 |
| `show ipv6 interface vlan XX` | `IPv6 is enabled`, `Global unicast address(es): 2001:DB8:3000:XX::2, subnet is 2001:DB8:3000:XX::/64`, dan `Inbound access list V6_CLIENT_IN` |
| `show ipv6 interface vlan 40` dan `vlan 60` | RA **tidak** ter-suppress (muncul baris `ND router advertisements are sent every ...`) |
| `show ipv6 interface vlan 30` dan `vlan 50` | RA ter-suppress (muncul `ND RAs are suppressed`) |
| `show ipv6 access-list V6_CLIENT_IN` | Tiga baris ACL; hit counter `permit icmp` naik setelah klien ping SVI |
| `show running-config \| include ipv6 address` | Tepat **enam** alamat: VLAN 10, 20, 30, 40, 50, 60 |
| `show running-config \| include ipv6 traffic-filter` | Tepat **enam** baris `ipv6 traffic-filter V6_CLIENT_IN in` (VLAN 10–60), tidak ada di VLAN 70/80/90/99 |
| `show running-config \| include ipv6 nd` | `ipv6 nd ra suppress` untuk VLAN 30 dan 50 (ditambah VLAN 10 dari konfigurasi lama) |

Status VLAN 30–60 tetap **Planned** sampai klien (PC-F3, PC-F4, PC-ADMIN, PC-LIB) terbukti dapat alamat SLAAC dan output di atas disimpan sebagai lampiran V13 / FR-22. Setelah itu baru ubah menjadi **Implemented**.

---

## 7. ACC-F1 + ACC-F2/F3/F4

**Urutan paste:** Blok A (`hostname ACC-F1`) → 7.1 → Blok V → `write memory`

### 7.1 ACC-F1 (VLAN 10, management 10.30.99.10)

```text
vlan 10
 name FTIM
vlan 99
 name MANAGEMENT
vlan 998
 name PARKING
vlan 999
 name NATIVE
exit

interface Vlan99
 description MANAGEMENT
 ip address 10.30.99.10 255.255.255.0
 no shutdown
ip default-gateway 10.30.99.1

! ---- DHCP snooping: aktifkan global DULU, baru atur port ----
ip dhcp snooping
ip dhcp snooping vlan 10,95,110
no ip dhcp snooping information option

! ---- Uplink ke kedua core ----
interface range GigabitEthernet0/1 - 2
 description Trunk to CORE-SW1 / CORE-SW2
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

### 7.2 Delta untuk ACC-F2, ACC-F3, ACC-F4

Pakai template 7.1, ubah hanya item berikut:

| Item | ACC-F2 | ACC-F3 | ACC-F4 |
|---|---|---|---|
| `hostname` (Blok A) | `ACC-F2` | `ACC-F3` | `ACC-F4` |
| Blok `vlan` pertama | `vlan 20` / `name FTDS` | `vlan 30` / `name FMPL` | `vlan 40` / `name FBPI` |
| IP `interface Vlan99` | `10.30.99.11` | `10.30.99.12` | `10.30.99.13` |
| `allowed vlan` uplink G0/1-2 | `20,95,99,120` | `30,95,99` | `40,95,99` |
| `ip dhcp snooping vlan` | `20,95,120` | `30,95` | `40,95` |
| VLAN khusus | ganti `vlan 110` menjadi `vlan 120` / `name CYBER_LAB` | hapus `vlan 110` | hapus `vlan 110` |
| `switchport access vlan` di F0/11-20 | `20` | `30` | `40` |
| `description` range F0/11-20 | `Faculty B endpoints` | `Faculty C endpoints` | `Faculty D endpoints` |

F0/1-10 tetap port AP VLAN 95 tanpa port-security untuk semua switch. Sisanya identik: port-security endpoint, PortFast + BPDU Guard, DTP off, DHCP snooping, dan VTY. Pemulihan port err-disabled dilakukan manual karena PT 9.0.1 menolak `errdisable recovery` (V34).

---

## 8. ACC-SHARED

Management IP **10.30.99.14**. Switch ini menampung server, WLC, AP, PC-ADMIN, PC-LIB, dan PC-MGMT.

**Urutan paste:** Blok A (`hostname ACC-SHARED`) → 8.1 → Blok V → `write memory`

### 8.1 Konfigurasi

```text
vlan 50
 name ADMIN
vlan 60
 name LIBRARY
vlan 70
 name SERVER_FARM
vlan 80
 name GUEST
vlan 90
 name WLAN_CORP
vlan 99
 name MANAGEMENT
vlan 998
 name PARKING
vlan 999
 name NATIVE
exit

interface Vlan99
 description MANAGEMENT
 ip address 10.30.99.14 255.255.255.0
 no shutdown
ip default-gateway 10.30.99.1

! ---- DHCP snooping: global dulu ----
ip dhcp snooping
ip dhcp snooping vlan 50,60,70,71,80,90,95,99,11,21,31,41,61,150
no ip dhcp snooping information option

! ---- Uplink ke kedua core ----
interface range GigabitEthernet0/1 - 2
 description Trunk to CORE-SW1 / CORE-SW2
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 50,60,70,71,80,90,95,99,11,21,31,41,61,150
 switchport nonegotiate
 ip dhcp snooping trust
 no shutdown

! ---- F0/1 DHCP-DNS-SRV (VLAN 70, snooping trusted, tanpa port-security) ----
interface FastEthernet0/1
 description DHCP-DNS-SRV 10.30.70.10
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
 description WLC-3504 trunk - native 99, Wi-Fi VLANs
 switchport mode trunk
 switchport trunk native vlan 99
 switchport trunk allowed vlan 11,21,31,41,61,80,90,99,150
 switchport nonegotiate
 ip dhcp snooping trust
 no shutdown

! ---- F0/3 PC-ADMIN (VLAN 50) ----
interface FastEthernet0/3
 description PC-ADMIN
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

! ---- F0/4 PC-LIB (VLAN 60) ----
interface FastEthernet0/4
 description PC-LIB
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

! ---- F0/7 WEB-SRV (VLAN 70, tanpa port-security) ----
interface FastEthernet0/7
 description WEB-SRV 10.30.70.12 (HTTPS portal)
 switchport mode access
 switchport access vlan 70
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown

! ---- F0/8 PC-MGMT (VLAN 99) ----
interface FastEthernet0/8
 description PC-MGMT 10.30.99.30 - authorized SSH source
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
 description OPS-SRV reserved (10.30.70.13)
 switchport mode access
 switchport access vlan 70
 shutdown
interface range FastEthernet0/10 - 12
 description AP-3 / PC-ADMIN2 / PC-LIB2 reserved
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
> - Jawaban DHCP (Offer) untuk klien wireless kembali lewat trunk WLC. Kalau F0/2 untrusted, snooping membuangnya dan LAP-CORP/LAP-GUEST tidak pernah dapat IP (validasi V8/V10).
> - PortFast atau BPDU Guard di trunk kritis berisiko membuat port err-disabled.
> - Port-security hanya dipasang di port end-user (F0/3, F0/4, F0/8). Server, trunk WLC, dan port AP sengaja dikecualikan.

---

## 9. EDGE-R1

Cisco 2911. Melakukan routing keluar, PAT, dan return route per grup HSRP.

**Urutan paste:** Blok A-R (`hostname EDGE-R1`) → 9.1 → Blok V → `write memory`

### 9.1 Konfigurasi

```text
! ---- Interface ----
interface GigabitEthernet0/0
 description To CORE-SW1 F0/24
 ip address 10.30.100.2 255.255.255.252
 ip nat inside
 no shutdown
interface GigabitEthernet0/1
 description To CORE-SW2 F0/24
 ip address 10.30.100.6 255.255.255.252
 ip nat inside
 no shutdown
interface GigabitEthernet0/2
 description To ISP-R1 G0/0 (PAT outside)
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

> **Cakupan floating static (jangan di-overclaim).** Dengan satu EDGE-R1 dan satu ISP-R1, route cadangan hanya membuktikan pemulihan saat **satu link Core-ke-Edge putus atau satu core mati**. Itu **tidak** membuktikan EDGE-R1 atau ISP-R1 mati bisa dipulihkan.
> Kalau **kedua** link Core-ke-Edge putus, default AD 10 di CORE-SW1 dan CORE-SW2 saling menunjuk dan paket berputar sampai TTL habis. Ini perilaku yang didokumentasikan, bukan fault. Catat di SPOF register.

---

## 10. ISP-R1

Cisco 2911. Simulasi ISP yang hanya bisa diakses lewat console.

> **Kampus B.** Blok di bawah adalah ISP-R1 Kampus A saja. Untuk tersambung ke ISP-R1-B, tambahkan `Gi0/2` dan satu route lewat patch di bagian 17.2 (setelah blok ini).

```text
hostname ISP-R1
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
 description To EDGE-R1 G0/2
 ip address 203.0.113.1 255.255.255.252
 no shutdown

interface GigabitEthernet0/1
 description To INET-SRV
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

### 11.1 DHCP-DNS-SRV — 10.30.70.10

**Desktop → IP Configuration (Static)**

| Field | Nilai |
|---|---|
| IP Address | `10.30.70.10` |
| Subnet Mask | `255.255.255.0` |
| Default Gateway | `10.30.70.1` |
| DNS Server | `10.30.70.10` |

**Services -> DHCP -> Service: On.** Buat 15 pool: 9 pool yang sudah ada ditambah `mhs-f1` sampai `mhs-f4`, `pustaka`, dan `asrama-int` untuk interface WLC. Hapus atau ubah `serverPool` bawaan supaya tidak bentrok.

| Pool Name | Default Gateway | DNS Server | Start IP | Subnet Mask | Max Users |
|---|---|---|---|---|---:|
| FTIM | 10.30.10.1 | 10.30.70.10 | 10.30.10.21 | 255.255.255.0 | 234 |
| FTDS | 10.30.20.1 | 10.30.70.10 | 10.30.20.21 | 255.255.255.0 | 234 |
| FMPL | 10.30.30.1 | 10.30.70.10 | 10.30.30.21 | 255.255.255.0 | 234 |
| FBPI | 10.30.40.1 | 10.30.70.10 | 10.30.40.21 | 255.255.255.0 | 234 |
| ADMIN | 10.30.50.1 | 10.30.70.10 | 10.30.50.21 | 255.255.255.0 | 234 |
| LIBRARY | 10.30.60.1 | 10.30.70.10 | 10.30.60.21 | 255.255.255.0 | 234 |
| guest-int | 10.30.80.1 | 10.30.70.10 | 10.30.80.21 | 255.255.255.0 | 234 |
| corp-int | 10.30.90.1 | 10.30.70.10 | 10.30.90.21 | 255.255.254.0 | 490 |
| CYBER_LAB | 10.30.120.1 | 10.30.70.10 | 10.30.120.21 | 255.255.255.0 | 234 |
| mhs-f1 | 10.30.128.1 | 10.30.70.10 | 10.30.128.21 | 255.255.252.0 | 1002 |
| mhs-f2 | 10.30.132.1 | 10.30.70.10 | 10.30.132.21 | 255.255.252.0 | 1002 |
| mhs-f3 | 10.30.136.1 | 10.30.70.10 | 10.30.136.21 | 255.255.252.0 | 1002 |
| mhs-f4 | 10.30.140.1 | 10.30.70.10 | 10.30.140.21 | 255.255.252.0 | 1002 |
| pustaka | 10.30.144.1 | 10.30.70.10 | 10.30.144.21 | 255.255.252.0 | 1002 |
| asrama-int | 10.30.148.1 | 10.30.70.10 | 10.30.148.21 | 255.255.254.0 | 490 |

> VLAN 110 (`LAB_INDUSTRI`) tidak memakai DHCP. Alamat PC-PLC diatur static pada bagian 13.3; pool `CYBER_LAB` di atas melayani PC-CYBER di VLAN 120.
>
> Nama pool mengikuti nama interface WLC di 12.2. Setiap interface WLC yang memakai DHCP server `10.30.70.10` punya pool padanan; pool wired (`FTIM`, `FTDS`, `FMPL`, `FBPI`, `ADMIN`, `LIBRARY`, `CYBER_LAB`) tetap terpisah.

> Server-PT tidak punya exclusion list. Start IP `.21` yang melindungi alamat `.1–.20` (VIP, SVI, dan cadangan). Server memilih pool berdasarkan alamat relay (`giaddr`), yaitu validasi V10.

**Services → DNS → Service: On.** Tambahkan record:

| Name | Type | Address |
|---|---|---|
| `portal.3tima.test` | A Record | `10.30.70.12` |
| `www.3tima.test` | CNAME | `portal.3tima.test` |
| `dns.3tima.test` | A Record | `10.30.70.10` |
| `www.internet.test` | A Record | `198.51.100.10` |

### 11.2 WEB-SRV — 10.30.70.12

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

### 11.3 INET-SRV — 198.51.100.10

**Desktop → IP Configuration (Static)**

| Field | Nilai |
|---|---|
| IP Address | `198.51.100.10` |
| Subnet Mask | `255.255.255.0` |
| Default Gateway | `198.51.100.1` |
| DNS Server | `198.51.100.1` (boleh dikosongkan) |

**Services → HTTP:** HTTP **On**, HTTPS **On**, edit `index.html` jadi `<h1>Simulated Internet</h1>`.

---

## 12. WLC 3504 + AP 3702i (GUI)

WLC-PT dan LAP-PT tidak dipakai. Wireless memakai Cisco WLC 3504 dan Cisco 3702i. Nama menu bisa sedikit berbeda antar versi PT; prinsipnya sama.

### 12.0 Konsep dan Urutan Kerja

**Koneksi:** port WLC ke **ACC-SHARED F0/2** (trunk, native VLAN 99). Trunk ini membawa VLAN 11, 21, 31, 41, 61, 80, 90, 99, dan 150. Management WLC masuk **untagged** lewat native VLAN 99.

**Akses GUI:** dari **PC-MGMT** (`10.30.99.30`) buka Desktop -> Web Browser -> `https://10.30.99.20`, lalu login. Akses dari PC-ADMIN terblokir oleh `ACL_ADMIN_IN`. Itu sesuai desain, bukan error.

| Komponen | Peran | Dibuat di |
|---|---|---|
| AP fisik | Pemancar Wi-Fi di gedung; tidak punya aturan sendiri, semua diatur WLC | Topologi PT; join di 12.4 |
| WLAN (SSID) | Nama Wi-Fi + keamanan yang dilihat klien | WLANs -> Create New (12.3) |
| Interface | Jalur WLC ke satu VLAN: IP, gateway, DHCP; menentukan klien dapat IP dari mana | Controller -> Interfaces (12.2) |
| AP Group | Kelompok AP yang diberi aturan "WLAN ini pakai interface itu" | WLANs -> Advanced -> AP Groups (12.5) |

**Alur satu klien:**

```text
Klien pilih "Kampus-Mahasiswa" -> dipancarkan AP fisik (mis. AP-F1) -> AP anggota
AP Group AG-F1 -> aturan AG-F1: Kampus-Mahasiswa -> interface mhs-f1 -> mhs-f1 = VLAN 11,
10.30.128.x, DHCP 10.30.70.10 -> klien dapat IP 10.30.128.21+.
```

**Aturan pegangan:**

- Satu WLAN hanya menunjuk satu interface.
- Interface harus dibuat SEBELUM WLAN (dropdown hanya menampilkan interface yang sudah ada).
- AP di grup khusus hanya memancarkan WLAN yang ada di grup itu; karena itu setiap grup harus ditambahi `Kampus-Staf` dan `Kampus-Tamu` juga.
- Tiap gedung punya grupnya sendiri; `default-group` dikosongkan.

**Urutan kerja:**

- [ ] 12.1 Wizard WLC
- [ ] 12.2 Buat 10 interface (A), Port Number 1
- [ ] 12.3 Perbaiki Kampus-Staf; buat Kampus-Tamu, Kampus-Mahasiswa, Kampus-Asrama
- [ ] 12.4 Pastikan semua AP joined (A: 7)
- [ ] 12.5 Buat AP Group, isi WLAN-nya, lalu pindahkan AP
- [ ] 12.6 Verifikasi akhir

### 12.1 Wizard WLC

**Tujuan:** menyelesaikan wizard awal WLC dan menetapkan management IP, gateway, admin, serta satu WLAN awal.
**Prasyarat:** WLC 3504 terpasang dan dapat dibuka dari PC-MGMT.

#### 12.1.1 Wizard langkah 1 - "Set Up Your Controller"

Jalankan wizard saat WLC pertama kali dibuka. Isi field satu per satu:

| Field | Isi |
|---|---|
| System Name | `WLC-A` |
| Country | `Indonesia (ID)` bila tersedia; jika tidak, pilih default. Tidak berpengaruh di PT. |
| Date & Time | Biarkan default. |
| Timezone | Biarkan default (Saigon, Hanoi, Bangkok, atau Jakarta). |
| NTP Server | Kosongkan (opsional). |
| Management IP | `10.30.99.20` |
| Subnet Mask | `255.255.255.0` |
| Default Gateway | `10.30.99.1` (VIP HSRP VLAN 99) |
| Management VLAN | Untagged (native VLAN 99 di ACC-SHARED F0/2) |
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
| Virtual IP Address | `192.0.2.1` (default) | IP virtual WLC untuk mobility dan redirect web-auth; tidak perlu dirutekan. Blok `192.0.2.0/24` tidak bentrok dengan rencana addressing (INET-SRV `198.51.100.x`, link ISP `203.0.113.x`). |
| Local Mobility Group | `Default` | Tidak ada roaming antar-kampus, jadi tidak perlu nama grup berbeda. |

Klik **Next**. Selesaikan wizard dengan Next/Apply pada layar berikutnya; tidak ada nilai tambahan dari playbook.

**Hasil yang benar:** WLC memiliki management IP, gateway, admin, dan satu WLAN `Kampus-Staf`; `Controller -> Interfaces` baru berisi `management` dan `virtual`.

### 12.2 Buat interface dinamis

**Tujuan:** membuat interface dinamis untuk setiap VLAN klien, dengan Port Number 1.
**Prasyarat:** 12.1 selesai.

Setelah wizard, **Controller -> Interfaces** hanya berisi `management` dan `virtual`. Wizard tidak membentuk interface dinamis, termasuk `corp-int` dan `guest-int`. Buat semua interface berikut lewat **Controller -> Interfaces -> New...**.

Cara membuat satu interface:

1. Klik **New...**, isi **Interface Name** dan **VLAN Id**, lalu **Apply**.
2. Di halaman **Edit** yang terbuka, isi **Port Number = 1** (nilai 0 ditolak; rentang 1-4), **IP Address**, **Netmask**, **Gateway**, dan **Primary DHCP Server**.
3. Biarkan **Enable Dynamic AP Management** TIDAK dicentang (hanya untuk management).
4. Klik **Apply**. Ulangi untuk interface berikutnya.

**Kampus A**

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

> **Port Number:** nilai 1 adalah port WLC yang terhubung ke ACC-SHARED F0/2. Sesuaikan bila kabel WLC di port lain.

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
| `Kampus-Mahasiswa` | `mhs-f1` (default, dioverride per AP Group) | WPA+WPA2, WPA2 + AES, PSK Enable, ASCII | `3timaMhs!` |
| `Kampus-Asrama` | `asrama-int` | WPA+WPA2, WPA2 + AES, PSK Enable, ASCII | `3timaAsrama!` |

Setelah **Apply** di tab Security, kolom **Security Policies** pada daftar WLANs harus **[WPA2][Auth(PSK)]**. Kalau masih `None`, Apply belum tersimpan.

**Hasil yang benar:** 4 WLAN (`Kampus-Staf`, `Kampus-Tamu`, `Kampus-Mahasiswa`, `Kampus-Asrama`) ada dan Enabled; Security Policies `[WPA2][Auth(PSK)]`; `Kampus-Mahasiswa` memakai `mhs-f1` sebagai default.

### 12.4 AP join ke WLC

**Tujuan:** memastikan semua AP fisik joined ke WLC dan mendapat IP dari `AP_POOL`.
**Prasyarat:** 12.1, 12.2, dan 12.3 selesai.

1. AP sudah terpasang di PT: 7 AP (AP-F1, AP-F2, AP-F3, AP-F4, AP-SHARED, AP-LIB, AP-ASRAMA). Jangan menambah AP baru di luar daftar ini.
2. Kalau tidak ada link light, cek tab Physical: 2960-24TT bukan PoE, jadi AP butuh sumber daya terpisah (limitasi V25).
3. Pastikan CORE-SW2 punya pool `AP_POOL` di VLAN 95 dengan option 150 (lihat CLI CORE-SW2; `MGMT_AP` adalah pool cadangan VLAN 99). AP harus dapat IP `10.30.95.10-.250` dan menemukan WLC `10.30.99.20`.
4. Buka GUI WLC dari PC-MGMT, lalu cek **Wireless -> Access Points**. AP harus joined.
5. Kalau AP tidak join, cek trunk WLC, VLAN 95, option 150, dan ACL `ACL_AP_IN` (lihat tabel "ACL yang hanya ada di CLI" setelah Blok P). Kalau join lintas VLAN tetap gagal, pindahkan AP ke VLAN 99, perluas `MGMT_AP` ke `.100-.199`, dan catat limitasi V22.
6. Kalau WLC 3504 tetap tidak bisa mengelola AP 3702i di versimu, pakai AccessPoint-PT standalone dengan WPA2-PSK dan catat limitasinya.

**Hasil yang benar:** 7 AP terdaftar joined di **Wireless -> Access Points** dan sudah mendapat IP `AP_POOL`; AP belum dipindah ke grup khusus.

### 12.5 AP Group per Gedung

**Status: rancangan, belum diuji di PT 9.0.1.** Jangan klaim AP Group atau override interface berhasil sebelum ada hasil uji.

**Tujuan:** membuat grup per AP/gedung, memetakan WLAN ke interface di dalam grup, lalu memindahkan semua AP ke grupnya.
**Prasyarat:** 12.2 (interface), 12.3 (WLAN), dan 12.4 (AP joined) selesai.

**Aturan desain:** AP di grup khusus hanya memancarkan WLAN yang ditambahkan ke grup itu. Setiap grup khusus harus memuat `Kampus-Staf` (corp-int) dan `Kampus-Tamu` (guest-int), ditambah SSID khas gedung. `default-group` dikosongkan; tidak ada AP yang boleh tinggal di sana.

**Tabel rancangan grup (Kampus A):**

| AP Group | AP | WLAN -> interface di grup |
|---|---|---|
| `AG-F1` | `AP-F1` | `Kampus-Mahasiswa` -> `mhs-f1`; `Kampus-Staf` -> `corp-int`; `Kampus-Tamu` -> `guest-int` |
| `AG-F2` | `AP-F2` | `Kampus-Mahasiswa` -> `mhs-f2`; `Kampus-Staf` -> `corp-int`; `Kampus-Tamu` -> `guest-int` |
| `AG-F3` | `AP-F3` | `Kampus-Mahasiswa` -> `mhs-f3`; `Kampus-Staf` -> `corp-int`; `Kampus-Tamu` -> `guest-int` |
| `AG-F4` | `AP-F4` | `Kampus-Mahasiswa` -> `mhs-f4`; `Kampus-Staf` -> `corp-int`; `Kampus-Tamu` -> `guest-int` |
| `AG-LIB` | `AP-LIB` | `Kampus-Mahasiswa` -> `pustaka`; `Kampus-Staf` -> `corp-int`; `Kampus-Tamu` -> `guest-int` |
| `AG-SHARED` | `AP-SHARED` | `Kampus-Staf` -> `corp-int`; `Kampus-Tamu` -> `guest-int` |
| `AG-ASRAMA` | `AP-ASRAMA` | `Kampus-Asrama` -> `asrama-int`; `Kampus-Staf` -> `corp-int`; `Kampus-Tamu` -> `guest-int` |

**Cara membuat satu grup (ulangi untuk setiap baris tabel):**

1. Buka **WLANs -> Advanced -> AP Groups**.
2. Klik **Add Group**, isi **AP Group Name** dan **Description**, lalu klik **Add**.
3. Klik nama grup yang baru dibuat, lalu buka tab **WLANs**.
4. Klik **Add New**, pilih WLAN dan interface sesuai tabel, lalu klik **Add**.
5. Ulangi langkah 4 untuk setiap WLAN di baris grup itu.
6. Buka tab **APs**, pilih AP sesuai tabel, klik **Add APs**, lalu klik **Apply**.
7. Ulangi langkah 1-6 untuk semua grup. Setelah selesai, `default-group` harus kosong.

**Tabel pemetaan AP -> grup (Kampus A):**

| AP | Port switch | Grup | SSID yang dipancarkan (interface/VLAN) | Range IP yang diharapkan |
|---|---|---|---|---|
| AP-F1 | ACC-F1 F0/1 | `AG-F1` | Mahasiswa (`mhs-f1`/11); Staf (`corp-int`/90); Tamu (`guest-int`/80) | Mahasiswa `10.30.128.21+`; Staf `10.30.90.21+`; Tamu `10.30.80.21+` |
| AP-F2 | ACC-F2 F0/1 | `AG-F2` | Mahasiswa (`mhs-f2`/21); Staf (`corp-int`/90); Tamu (`guest-int`/80) | Mahasiswa `10.30.132.21+`; Staf `10.30.90.21+`; Tamu `10.30.80.21+` |
| AP-F3 | ACC-F3 F0/1 | `AG-F3` | Mahasiswa (`mhs-f3`/31); Staf (`corp-int`/90); Tamu (`guest-int`/80) | Mahasiswa `10.30.136.21+`; Staf `10.30.90.21+`; Tamu `10.30.80.21+` |
| AP-F4 | ACC-F4 F0/1 | `AG-F4` | Mahasiswa (`mhs-f4`/41); Staf (`corp-int`/90); Tamu (`guest-int`/80) | Mahasiswa `10.30.140.21+`; Staf `10.30.90.21+`; Tamu `10.30.80.21+` |
| AP-LIB | ACC-LIB F0/1 | `AG-LIB` | Mahasiswa (`pustaka`/61); Staf (`corp-int`/90); Tamu (`guest-int`/80) | Mahasiswa `10.30.144.21+`; Staf `10.30.90.21+`; Tamu `10.30.80.21+` |
| AP-SHARED | ACC-SHARED F0/5 | `AG-SHARED` | Staf (`corp-int`/90); Tamu (`guest-int`/80) | Staf `10.30.90.21+`; Tamu `10.30.80.21+` |
| AP-ASRAMA | ACC-ASRAMA F0/1 | `AG-ASRAMA` | Asrama (`asrama-int`/150); Staf (`corp-int`/90); Tamu (`guest-int`/80) | Asrama `10.30.148.21+`; Staf `10.30.90.21+`; Tamu `10.30.80.21+` |

**Uji (belum diuji di PT 9.0.1):**

1. Dekat `AP-F1`, laptop melihat SSID `Kampus-Mahasiswa`, `Kampus-Staf`, dan `Kampus-Tamu`; tidak melihat `Kampus-Asrama`. `Kampus-Mahasiswa` harus memberi IP `10.30.128.21+`.
2. Dekat `AP-F2`, `Kampus-Mahasiswa` harus memberi IP `10.30.132.21+`.
3. Dekat `AP-ASRAMA`, laptop melihat `Kampus-Asrama`, `Kampus-Staf`, dan `Kampus-Tamu`; tidak melihat `Kampus-Mahasiswa`. `Kampus-Asrama` harus memberi IP `10.30.148.21+`.

**Cadangan jika PT tidak menyaring WLAN per grup atau tidak mendukung override interface:** buat SSID per gedung `Kampus-Mahasiswa-F1`, `-F2`, `-F3`, `-F4`, dan `-Pustaka`, satu interface masing-masing dengan passphrase `3timaMhs!`; `Kampus-Staf` dan `Kampus-Tamu` tetap memakai `corp-int`/`guest-int`. Catat sebagai limitasi V23.

**Hasil yang benar:** semua AP berada di grup khusus, `default-group` kosong, setiap grup berisi `Kampus-Staf` dan `Kampus-Tamu` plus SSID khas gedung, dan tidak ada AP yang memancarkan `Kampus-Mahasiswa` lewat `mhs-f1` dari `default-group`.

### 12.6 Verifikasi akhir WLC

> **Status AP Group: rancangan, belum diuji di PT 9.0.1.** Baris AP Group di bawah adalah target verifikasi, bukan hasil uji.

| Cek | Hasil yang benar |
|---|---|
| **Controller -> Interfaces** | 10 baris (A), tanpa entri ganda; setiap interface dinamis Port = 1 |
| **WLANs** | 4 WLAN (`Kampus-Staf`, `Kampus-Tamu`, `Kampus-Mahasiswa`, `Kampus-Asrama`), semua Enabled; interface benar (BUKAN `management`); Security Policies `[WPA2][Auth(PSK)]` |
| **WLANs -> Advanced -> AP Groups** | Target: 7 grup (`AG-F1`-`AG-F4`, `AG-LIB`, `AG-SHARED`, `AG-ASRAMA`) dengan WLAN per grup; semua AP dipindah; `default-group` kosong; status belum diuji |
| **default-group** | kosong; tidak ada AP yang tersisa |
| **Wireless -> Access Points** | 7 AP Kampus A terdaftar (joined) |
| **LAP-CORP, LAP-GUEST, LAP-ASRAMA** | `ipconfig /all` mendapat IP dari pool VLAN 90, 80, 150 |

### 12.7 Troubleshooting WLC

| Gejala | Penyebab dan perbaikan |
|---|---|
| `Port Number: 0 is an invalid value. Valid range is 1 <> 4` | Isi **Port Number = 1**, lalu **Apply**. |
| Interface tidak muncul di dropdown WLAN | Interface belum dibuat atau belum di-Apply; buat dulu di 12.2. |
| Security Policies = `None` | Security belum di-Apply; buka tab Security -> Layer 2 dan klik **Apply**. |
| Klien Wi-Fi mendapat IP `10.30.99.x` | WLAN terpetakan ke `management`; ganti ke interface VLAN yang benar. |
| WLAN Guest tidak ada setelah wizard | Normal di PT 9.0.1; buat manual di 12.3. |
| AP belum masuk grup gedung | Pindahkan AP ke grupnya di 12.5; `default-group` harus kosong. |
| SSID muncul di AP yang salah | WLAN belum ditambahkan atau belum dihapus dari grup; cek tab WLANs grup di 12.5. |
| Klien dapat IP VLAN yang salah | Interface di grup salah; cek mapping WLAN -> interface di 12.5. |

---

## 13. Endpoint: PC & Laptop (GUI)

### 13.1 Ringkasan metode addressing

| Device | VLAN | Metode | Alamat |
|---|---:|---|---|
| PC-MGMT | 99 | Static | `10.30.99.30` |
| PC-PLC | 110 | Static | `10.30.110.10` |
| PC-F1…F4 | 10 / 20 / 30 / 40 | DHCP | `.21+` |
| PC-ADMIN | 50 | DHCP | `.21+` |
| PC-LIB | 60 | DHCP | `.21+` |
| PC-CYBER | 120 | DHCP | `10.30.120.21+` |
| LAP-CORP | 90 | DHCP | `10.30.90.21+` |
| LAP-GUEST | 80 | DHCP | `10.30.80.21+` |
| LAP-ASRAMA | 150 | DHCP | `10.30.148.21+` |

> VLAN 110 memang **static** dan tidak punya DHCP pool. VLAN 120 memakai **DHCP** dengan pool `CYBER_LAB` dari bagian 11.1.

### 13.2 PC-MGMT (static)

**Desktop → IP Configuration (Static)**

| Field | Nilai |
|---|---|
| IP Address | `10.30.99.30` |
| Subnet Mask | `255.255.255.0` |
| Default Gateway | `10.30.99.1` |
| DNS Server | `10.30.70.10` |

### 13.3 PC-PLC (static)

**Desktop → IP Configuration (Static)**

| Field | Nilai |
|---|---|
| IP Address | `10.30.110.10` |
| Subnet Mask | `255.255.255.0` |
| Default Gateway | `10.30.110.1` |
| DNS Server | - |

> `ACL_LAB_INDUSTRI_IN` hanya mengizinkan ICMP ke gateway `10.30.110.1`; DNS dan Internet dari PC-PLC memang diblokir.

### 13.4 Klien DHCP

Set **Desktop → IP Configuration → DHCP** pada:

| Device | Port | VLAN dan range yang diharapkan |
|---|---|---|
| PC-F1 | ACC-F1 F0/11 | VLAN 10, `10.30.10.21+` |
| PC-F2 | ACC-F2 F0/11 | VLAN 20, `10.30.20.21+` |
| PC-F3 | ACC-F3 F0/11 | VLAN 30, `10.30.30.21+` |
| PC-F4 | ACC-F4 F0/11 | VLAN 40, `10.30.40.21+` |
| PC-ADMIN | ACC-SHARED F0/3 | VLAN 50, `10.30.50.21+` |
| PC-LIB | ACC-SHARED F0/4 | VLAN 60, `10.30.60.21+` |
| PC-CYBER | ACC-F2 F0/20 | VLAN 120, `10.30.120.21+` |
| LAP-CORP | Wireless | VLAN 90, `10.30.90.21+` |
| LAP-GUEST | Wireless | VLAN 80, `10.30.80.21+` |
| LAP-ASRAMA | Wireless | VLAN 150, `10.30.148.21+` |

Setiap klien harus menerima mask yang benar, gateway = `.1` (VIP HSRP), dan DNS = `10.30.70.10`.

**Uji IPv6 (setelah bagian 5.4 dan 6.4):** di PC-F1 (VLAN 10, SLAAC dari CORE-SW1) dan PC-F2 (VLAN 20, SLAAC dari CORE-SW2) buka **Desktop → IP Configuration → IPv6 Configuration → Automatic**, lalu `ipconfig`. Alamat harus berawalan `2001:DB8:3000:10::` (PC-F1) atau `2001:DB8:3000:20::` (PC-F2). Kalau klien tidak dapat alamat otomatis, catat limitasi V5.

**Uji IPv6 VLAN 30–60 (Planned, setelah ekspansi 5.4 dan 6.4):** di keempat klien buka **Desktop → IP Configuration → IPv6 Configuration → Automatic**, lalu `ipconfig`. Access switch (ACC-F3, ACC-F4, ACC-SHARED) tidak perlu diubah karena tetap Layer 2 saja.

| Klien | VLAN | Prefix yang diharapkan | Pengirim RA | Ping gateway |
|---|---:|---|---|---|
| PC-F3 | 30 | `2001:DB8:3000:30::` | CORE-SW1 | `2001:DB8:3000:30::1` |
| PC-F4 | 40 | `2001:DB8:3000:40::` | CORE-SW2 | `2001:DB8:3000:40::2` |
| PC-ADMIN | 50 | `2001:DB8:3000:50::` | CORE-SW1 | `2001:DB8:3000:50::1` |
| PC-LIB | 60 | `2001:DB8:3000:60::` | CORE-SW2 | `2001:DB8:3000:60::2` |

**Uji efektivitas IPv6 ACL** (opsional, membuktikan filter bekerja):

1. Dari PC-F1, ping `2001:DB8:3000:20::2` → harus reply (ICMPv6 lolos).
2. Dari PC-F1, coba trafik non-ICMP ke `2001:DB8:3000:20::2` (misalnya `telnet 2001:DB8:3000:20::2` di Command Prompt PC) → harus **timeout / unreachable** karena `deny ipv6 any any` menangkap non-ICMP.
3. Di CORE-SW1, jalankan `show ipv6 access-list V6_CLIENT_IN` → hit counter baris `deny ipv6 any any` naik, membuktikan filter aktif.

Kalau langkah 2 masih berhasil, filter belum terpasang di SVI sumber klien — ulangi `ipv6 traffic-filter V6_CLIENT_IN in` di SVI VLAN 10 dan 20 (serta VLAN 30–60 setelah ekspansi) kedua core.

### 13.5 LAP-CORP, LAP-GUEST, dan LAP-ASRAMA (Laptop-PT, wireless)

1. **Matikan** laptop (tombol power di tab Physical), cabut modul NIC kabel, lalu pasang modul wireless **WPC300N**, dan nyalakan lagi.
2. **Config → Wireless0**
   - LAP-CORP: SSID `Kampus-Staf`, WPA2-PSK, passphrase `3timaCorp!`
   - LAP-GUEST: SSID `Kampus-Tamu`, WPA2-PSK, passphrase `3timaGuest!`
   - LAP-ASRAMA: SSID `Kampus-Asrama`, WPA2-PSK, passphrase `3timaAsrama!`
   - SSID `Kampus-Mahasiswa` memakai passphrase `3timaMhs!`; tidak ada laptop khusus di baseline, gunakan laptop uji bila perlu.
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
show spanning-tree root
show spanning-tree vlan 10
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

**IPv6 VLAN 30–60 (Planned, setelah ekspansi):** `show ipv6 interface brief` harus menampilkan `Vlan30` sampai `Vlan60` berstatus `[up/up]` dengan alamat `2001:DB8:3000:XX::1` di CORE-SW1 dan `::2` di CORE-SW2. `show ipv6 interface vlan XX` harus menampilkan `Inbound access list V6_CLIENT_IN` dan, di core pengirim RA saja, RA tidak ter-suppress (CORE-SW1 untuk VLAN 30 dan 50, CORE-SW2 untuk VLAN 40 dan 60).

Perintah verifikasi lengkap dan tabel status yang diharapkan per core ada di **Blok G2** (bagian 5.4 dan 6.4). Pemeriksaan cakupan: `show running-config | include ipv6 address` harus tepat enam alamat (VLAN 10–60) dan `show ipv6 interface brief` tidak boleh menampilkan alamat IPv6 di Vlan70, Vlan80, Vlan90, Vlan99.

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

Setelah Kampus B tersambung (bagian 17.2): di ISP-R1, `show ip route 203.0.113.4` harus `S` via `203.0.113.10`. Detail di bagian 17.3.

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

### Wireless (WLC 3504)

| Dari | Cek | Hasil |
|---|---|---|
| PC-MGMT | Browser ke `https://10.30.99.20` | GUI WLC terbuka, login `admin` berhasil |
| PC-ADMIN | Browser ke `https://10.30.99.20` | **Gagal** (`ACL_ADMIN_IN`, sesuai desain) |
| GUI WLC | **Wireless -> Access Points** | 7 AP Kampus A terdaftar (joined) |
| CORE-SW2 | `show ip dhcp binding` | AP mendapat `10.30.95.10-.250` dari `AP_POOL` |
| ACC-SHARED | `show interfaces trunk` | F0/2 trunk, native VLAN 99, Wi-Fi client VLANs |
| LAP-CORP / LAP-GUEST | `ipconfig /all` | VLAN 90 `10.30.90.21+` / VLAN 80 `10.30.80.21+` |
| LAP-ASRAMA | `ipconfig /all` | VLAN 150 `10.30.148.21+` |

> AP normal memakai VLAN 95 dan `AP_POOL` (`10.30.95.10-.250`). `MGMT_AP` (`10.30.99.100-.119`) hanya fallback jika AP dipindah ke VLAN 99 (V22).

### Management plane

| Dari | Perintah | Hasil |
|---|---|---|
| PC-MGMT | `ssh -l admin 10.30.99.2` | Berhasil |
| PC-F1 | `ssh -l admin 10.30.99.2` | **Gagal** (`access-class` VTY + ACL) |

---

## 15. Log Limitasi PT

Catat setiap item sebagai implemented, unsupported (+fallback), atau limitation.

| Item | Lokasi | Yang dicatat |
|---|---|---|
| SDM template `dual-ipv4-and-ipv6` | CORE-SW1/2 | Wajib untuk IPv6. `desktop default` menolak perintah IPv6 |
| `ipv6 access-list`, `ipv6 traffic-filter` | CORE-SW1/2 VLAN 10/20 (30-60 Planned) | Diterima setelah SDM dual; bukti lama VLAN 10/20 dipertahankan. Untuk VLAN 30-60, uji ulang |
| `ipv6 unicast-routing`, alamat SVI, RA suppress | CORE-SW1/2 | Diterima setelah SDM dual. Alamat SVI VLAN 10/20 punya bukti lama |
| `ipv6 dhcp pool`, `ipv6 nd prefix ... no-autoconfig`, `ipv6 dhcp relay destination` | CORE-SW1/2 VLAN 10-60 | Ditolak walau SDM dual. Semua VLAN IPv6 memakai SLAAC. Catat V5 |
| `ip dhcp snooping`, `no ip dhcp snooping information option` | ACC-* | Jika tidak didukung, FR-11 jadi limitasi |
| DAI / IP Source Guard | ACC-* | Bukan baseline; catat jika PT tidak punya |
| LACP / HSRP / routed port di 3560 | CORE-SW1/2 | Catat hasil V1, V2 |
| NAT overload | EDGE-R1 / EDGE-R1-B | Jika gagal, pakai route fallback di ISP dan catat (V12) |
| Static NAT DMZ | EDGE-R1 | Bentuk `interface` ditolak PT 9.0.1; bentuk alamat global `203.0.113.2` diterima; uji HTTPS end-to-end Pending. Catat V21 |
| HTTPS | WEB-SRV | Simulasi saja, jangan klaim TLS |
| Exclusion list DHCP | DHCP-DNS-SRV | Pakai metode Start IP `.21`; terdokumentasi |
| WLC 3504 / AP 3702i join / VLAN tagging | WLC | Catat hasil V4, V7, V8. WPA2-Enterprise hanya rekomendasi produksi |
| AP join VLAN 95 ke WLC VLAN 99 | WLC | Jika gagal, AP kembali ke VLAN 99, `MGMT_AP` diperluas ke `.100-.199`, catat V22 |
| AP Group per AP | WLC | AP Group per AP (7 A / 8 B) dengan WLAN per grup: belum diuji di PT 9.0.1 (Planned). Jika PT tidak menyaring WLAN per grup atau override interface gagal, pakai SSID per gedung dan catat. |
| FlexConnect | WLC | Hanya desain; catat V24 |
| PoE | ACC-* | 2960-24TT tidak PoE; AP diberi daya terpisah; catat V25 |
| Kapasitas WLC A | WLC A | 2.850 dari 3.000 klien; WLC HA atau model lebih besar; catat V26 |
| Uplink ACC-LAUT-B | ACC-LAUT-B | Hanya satu; catat V27 |
| Satu switch per gedung | ACC-* | PT hanya satu switch; stack di produksi; catat V28 |
| Rate limit guest/asrama | WLC | Hanya desain; catat V29 |
| WLC HA | WLC | Tidak disimulasikan; catat V30 |
| IPv6 VLAN tambahan | Semua | IPv4 only; catat V31 |
| AP outdoor dan fiber | Dokumentasi | Tidak ada di PT; catat V32 |
| Kapasitas 1.000+ pengguna | Dokumen | Dihitung, bukan ribuan klien PT; catat V33 |
| `errdisable recovery` | ACC-* | Ditolak PT 9.0.1; pulihkan port manual dengan `shutdown` lalu `no shutdown`; catat V34 |
| Po1 LACP | CORE-SW1/2 | Live 2026-12-10: `Po1(SD)`, member `I`; re-seat, reset T1, reload; `mode on` hanya fallback terakhir; catat V35 |
| Wizard WLC | WLC | Wizard WLC tidak membuat interface dinamis maupun WLAN Guest; interface dan WLAN dibuat manual setelah wizard (12.2-12.3). Catat V36 |
| Jumlah AP di PT | Topologi / WLC | PT memuat 15 AP total: 7 di Kampus A dan 8 di Kampus B, bukan 56/72 unit desain; kapasitas dan coverage tidak diuji. Catat V37 |
| `standby` group number | CORE-SW1/2 | HSRP v1 (grup 0-255), VLAN ID dipakai sebagai nomor grup |
| `switchport trunk encapsulation` di 2960 | ACC-* | Tidak tersedia, hanya 802.1Q. Ini normal |
| IPv6 antar-kampus | ISP-R1 dan ISP-R1-B | Tidak dirutekan: link `203.0.113.8/30` hanya IPv4 |
| Akses privat antar-kampus | EDGE dan ISP | Tidak ada, disengaja: alamat `10.x` kena PAT dan tidak dirutekan di ISP |

Terverifikasi live PT 9.0.1 (2026-12-10): `show ip nat statistics`, `ipv6 nd ra suppress`, `ipv6 traffic-filter`, dan `ip dhcp snooping` diterima. `errdisable recovery` dan `show errdisable recovery` tidak didukung (V34). Static NAT bentuk eksplisit diterima (V21).

---

## 16. Urutan Build (Fase A-L)

| Fase | Isi | Backup file |
|---|---|---|
| A. Physical | Pasang semua kabel (lihat tabel port), pastikan tidak ada port err-disabled | `A-physical.pkt` |
| B. Base | Blok S (SDM + reload, hanya core), lalu Blok A / A-R di semua IOS device, IP management | `B-base.pkt` |
| C. Layer 2 | VLAN, trunk, LACP Po1, Rapid PVST+, STP root, PortFast/BPDU Guard, Root Guard, DHCP snooping, port-security | `C-l2.pkt` |
| D. Layer 3 | SVI, HSRP, helper, routed port F0/24, VLAN 100 | `D-l3.pkt` |
| E. External | Default route core, edge return route, PAT, ISP, INET-SRV | `E-external.pkt` |
| F. Services | Pool DHCP dan DNS Server-PT, WEB-SRV, pool `AP_POOL` (option 150), DMZ-SRV | `F-services.pkt` |
| G. IPv6 | SDM dual di kedua core, lalu VLAN 10/20; VLAN 30-60 planned | `G-ipv6.pkt` |
| H. Wireless | WLC, dynamic interface, SSID, AP join VLAN 95, laptop wireless | `H-wlan.pkt` |
| I. Policy | Blok P dan P-6 di kedua core, Blok V di semua device, test matrix dan fault injection | `I-final.pkt` |
| J. Inter-Campus | Link ISP-R1 ↔ ISP-R1-B, verifikasi internet Kampus B | `J-intercampus.pkt` |
| K. Perluasan A | ACC-LIB, ACC-ASRAMA, VLAN 71/110/120/150, DMZ, AP per gedung | `K-expansion-A.pkt` |
| L. Perluasan B | ACC-ASRAMA-B, ACC-LAUT-B, VLAN 115/150/151, guest /23, AP per gedung | `L-expansion-B.pkt` |

> Jangan pasang ACL (Fase I) sebelum konektivitas dan layanan lulus. Kalau tidak, kegagalan sulit dipisahkan antara masalah jaringan dan masalah policy.

---

## 17. Inter-Campus Link ke Kampus B (ISP-R1 ↔ ISP-R1-B)

Kampus A dan Kampus B tersambung lewat **ISP-R1 ↔ ISP-R1-B** (`Gi0/2` di ISP-R1, `Gi0/1` di ISP-R1-B). Kampus B punya ISP dan PAT sendiri, jadi internetnya keluar lewat ISP-R1-B lalu ke INET-SRV Kampus A (`198.51.100.10`) melewati link ini. Konfigurasi final ISP-R1 dan ISP-R1-B sudah ada di CLI; tidak ada patch tambahan. Kerjakan Fase J (bagian 16).

### 17.1 Parameter link

| Link | Subnet | Alamat |
|---|---|---|
| EDGE-R1-B G0/2 ↔ ISP-R1-B G0/0 | `203.0.113.4/30` | ISP-R1-B `.5`, EDGE-R1-B `.6` |
| ISP-R1 (Kampus A) G0/2 ↔ ISP-R1-B G0/1 | `203.0.113.8/30` | ISP-R1 `.9`, ISP-R1-B `.10` |

| Item | Nilai |
|---|---|
| Kabel | Copper **cross-over** (router ke router di PT), untuk kedua link |
| PAT | Masing-masing kampus di EDGE-nya sendiri. EDGE-R1-B: `access-list 1` = `10.31.0.0/16`, outside `Gi0/2` |
| Default route EDGE-R1-B | `ip route 0.0.0.0 0.0.0.0 203.0.113.5` |
| Route ISP-R1-B | `ip route 198.51.100.0 255.255.255.0 203.0.113.9` (ke INET-SRV Kampus A) |
| Route ISP-R1 (Kampus A) | `ip route 203.0.113.4 255.255.255.252 203.0.113.10` (supaya balasan ke alamat PAT Kampus B `203.0.113.6` kembali) |
| Internet Kampus B | INET-SRV Kampus A (`198.51.100.10`). Tidak ada INET-SRV di Kampus B |
| Akses antar-kampus privat (`10.30.x.x` ↔ `10.31.x.x`) | **Tidak ada.** Alamat privat kena PAT di EDGE dan tidak dirutekan di ISP. Itu disengaja |
| IPv6 antar-kampus | **Tidak dirutekan.** Link hanya IPv4. IPv6 SLAAC hanya diuji di dalam tiap kampus |

Jumlah port per router tetap muat: EDGE-R1 dan EDGE-R1-B masing-masing memakai `Gi0/0`–`Gi0/2`, ISP-R1 memakai `Gi0/0`–`Gi0/2` (EDGE-R1, INET-SRV, ISP-R1-B), dan ISP-R1-B memakai `Gi0/0`–`Gi0/1`. Tidak perlu modul tambahan.

### 17.2 Konfigurasi final

Blok final ISP-R1 ada di `campus-cli-per-device.md` bagian 9. ISP-R1 memakai `Gi0/0` ke EDGE-R1, `Gi0/1` ke INET-SRV, dan `Gi0/2` ke ISP-R1-B. Route `203.0.113.4/30` via `203.0.113.10` sudah termasuk di blok itu. Di sisi B, ISP-R1-B memakai route `198.51.100.0/24` via `203.0.113.9`.

### 17.3 Verifikasi inter-campus dan internet

```text
! Di ISP-R1-B
show ip interface brief
show ip route
ping 203.0.113.9
ping 198.51.100.10

! Di ISP-R1 (Kampus A)
show ip interface brief
show ip route 203.0.113.4
ping 203.0.113.10

! Di EDGE-R1-B
show ip route 0.0.0.0
show ip nat translations
ping 203.0.113.5
```

Yang diharapkan:

| Pemeriksaan | Hasil |
|---|---|
| `show ip interface brief` di ISP-R1 dan ISP-R1-B | `Gi0/2` ISP-R1 = `203.0.113.9`, `Gi0/1` ISP-R1-B = `203.0.113.10`, keduanya `up/up` |
| `show ip route` di ISP-R1-B | `S 198.51.100.0/24` via `203.0.113.9` |
| `show ip route 203.0.113.4` di ISP-R1 | Route static (`S`) via `203.0.113.10` |
| `show ip route 0.0.0.0` di EDGE-R1-B | Default route static (`S*`) via `203.0.113.5` |
| `ping` antar ujung tiap link | Berhasil (paket pertama boleh timeout karena ARP) |
| Ping dari PC Kampus B ke `198.51.100.10` | Reply. `show ip nat translations` di EDGE-R1-B menampilkan inside local `10.31.x.x` dan inside global `203.0.113.6` |
| `nslookup www.internet.test` dari klien Kampus B | `198.51.100.10`, lalu `https://www.internet.test` terbuka |
| Ping dari PC Kampus A ke `198.51.100.10` (regresi) | Tetap reply. Link ISP–EDGE Kampus A tidak terganggu |
| Ping `10.31.x.x` ↔ `10.30.x.x` | **Gagal.** Memang tidak ada akses privat antar-kampus |
| Ping IPv6 antar-kampus | Gagal. Memang tidak dirutekan |

### 17.4 Jebakan saat menghubungkan dua kampus

1. **NAT di EDGE-R1-B:** `Gi0/0` dan `Gi0/1` harus `ip nat inside`, `Gi0/2` harus `ip nat outside`, dan `access-list 1` harus `10.31.0.0/16`. Tanpa itu trafik Kampus B keluar dengan alamat privat dan tidak ada balasan.
2. **Dua route kunci:** `203.0.113.4/30` di ISP-R1 dan `198.51.100.0/24` di ISP-R1-B. Kalau salah satu hilang, ping dari Kampus B ke `198.51.100.10` timeout walau link `up/up`.
3. **Kabel:** semua link router ke router memakai kabel **cross-over** (copper).
4. **Jangan menyiasati dengan route privat di ISP.** Menambah `10.30.0.0/16` atau `10.31.0.0/16` di ISP membuat ISP merutekan alamat privat dan merusak model "ISP tidak tahu jaringan kampus". Kalau akses privat antar-kampus nanti dibutuhkan, itu desain terpisah (misalnya tunnel EDGE ke EDGE), bukan bagian dokumen ini.
5. **Fallback NAT:** kalau PT menolak `ip nat inside source list 1 ... overload` di EDGE-R1-B, pakai route statis: di ISP-R1-B `ip route 10.31.0.0 255.255.0.0 203.0.113.6`, di ISP-R1 `ip route 10.31.0.0 255.255.0.0 203.0.113.10`. Catat sebagai limitasi V12.
6. **Single point of failure:** internet Kampus B bergantung pada satu link ISP-R1-B ↔ ISP-R1, satu INET-SRV, dan ISP-R1 Kampus A. Catat di SPOF register.

---

## 18. Perluasan Kampus A: ACC-LIB dan ACC-ASRAMA

**ACC-LIB** (management `10.30.99.15`):
- Uplink Gi0/1 ke CORE-SW1 F0/6, Gi0/2 ke CORE-SW2 F0/6. Trunk native 999, allowed 60,95,99.
- F0/1-F0/6 AP, access VLAN 95.
- F0/7-F0/20 PC perpustakaan, access VLAN 60.
- F0/21-F0/24 unused, VLAN 998, shutdown.

**ACC-ASRAMA** (management `10.30.99.16`):
- Uplink Gi0/1 ke CORE-SW1 F0/7, Gi0/2 ke CORE-SW2 F0/7. Trunk native 999, allowed 95,99.
- F0/1-F0/6 AP, access VLAN 95.
- F0/7-F0/24 unused, VLAN 998, shutdown.

Blok final kedua switch ada di `campus-cli-per-device.md` bagian 7A dan 7B. Jangan menambahkan VLAN Wi-Fi klien ke trunk kedua switch ini; VLAN itu hanya lewat WLC ke core.

## 19. Fase K dan L

**Fase K - Perluasan Kampus A:**
1. Tambah ACC-LIB dan ACC-ASRAMA, kabel uplink ke F0/6 dan F0/7 di kedua core.
2. Tambah VLAN 71, 110, 120, 150 dan SVI/HSRP di kedua core.
3. Tambah DMZ-SRV di ACC-SHARED F0/9, PLC di ACC-F1 F0/20 (static `10.30.110.10`), PC-Cyber di ACC-F2 F0/20 (DHCP VLAN 120). Konfigurasi endpoint ada di bagian 13.3 dan 13.4.
4. Tambah AP di setiap gedung (port AP sudah disiapkan), lalu dynamic interface dan SSID di WLC.
5. Uji AP join VLAN 95 lebih awal. Kalau gagal, pakai fallback VLAN 99 dan catat V22.
6. Uji static NAT DMZ. Bentuk eksplisit `ip nat inside source static tcp 10.30.71.10 443 203.0.113.2 443` sudah diterima live; uji HTTPS end-to-end dari INET-SRV. Jika gagal, catat V21.

**Fase L - Perluasan Kampus B:**
1. Tambah ACC-ASRAMA-B dan ACC-LAUT-B (AP dan sensor), kabel uplink ke F0/6 dan F0/7. Jumlah AP aktual ada di tabel 12.5.
2. Tambah VLAN 115, 150, 151 dan SVI/HSRP; ubah guest 80 menjadi /23.
3. Tambah AP di setiap gedung dan AP outdoor (10 port di ACC-SHARED-B).
4. Uji single uplink ACC-LAUT-B: link putus hanya mengisolasi stasiun.
5. Uji guest /23 dan asrama putra/putri.

---

## Changelog

- **1.7 - 10 Desember 2026:** Alur WLC dibuat linear (12.0-12.7); interface dinamis dan WLAN Guest dibuat manual, Port Number 1; AP Group per AP (7 grup A / 9 grup B) dengan Kampus-Staf dan Kampus-Tamu di setiap grup, default-group kosong; jumlah AP PT 15 (A 7, B 8); V36, V37.
- **1.6 - 10 Desember 2026:** VLAN 90 diselaraskan ke `/23` (SVI, wildcard ACL, pool DHCP `corp-int`); VLAN 80 Kampus B diverifikasi `/23`; tutorial WLC 3504 ditulis ulang mengikuti wizard PT 9.0.1; pool DHCP Wi-Fi (`mhs-f1`-`mhs-f4`, `pustaka`, `asrama-int`) dan LAP-ASRAMA dilengkapi; temuan audit playbook diselesaikan.
- **1.5 - 5 Desember 2026:** Baseline 1.5.

*Akhir dokumen - panduan build Kampus A.*
