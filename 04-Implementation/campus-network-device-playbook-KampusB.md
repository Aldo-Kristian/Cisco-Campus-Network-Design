# 3TIMA Campus Network — Device Configuration Playbook (Kampus B)

**Konfigurasi CLI lengkap per device + panduan GUI untuk Cisco Packet Tracer**

| Item | Nilai |
|---|---|
| Project | SRWE Final Project — Class A |
| Skenario | 3TIMA Campus Network |
| Baseline | v1.2 (Design Improvement Pack v1.1 + double-check) |
| Tanggal | 26 November 2026 |
| Revisi | 8-B (Kampus B) — replika Kampus A revisi 8 dengan subnet `10.31.x.x`, IPv6 `2001:DB8:3001::/48`, hostname berakhiran `-B`, ISP sendiri (`ISP-R1-B`) yang tersambung ke ISP-R1 Kampus A lewat `203.0.113.8/30`, dan bagian 17 (inter-campus). Revisi 8 — **Blok G2 (baru, bagian 5.4 dan 6.4): delta IPv6 khusus VLAN 30, 40, 50, 60** (SVI SLAAC + `V6_CLIENT_IN` inbound) sebagai blok paste terpisah per core, dengan verifikasi dan status yang diharapkan. VLAN 10/20 dan VLAN 70, 80, 90, 99 tidak disentuh; status VLAN 30–60 tetap **Planned** sampai ada bukti klien. Revisi 7 — **Wireless diganti ke Cisco WLC 3504 + AP 3702i** (bagian 12): management WLC `10.31.99.20`, dynamic interface `corp-int`/`guest-int`, native VLAN ACC-SHARED-B F0/2 jadi **99**, pool `MGMT_AP` pakai **option 150**. **IPv6 SLAAC diperluas ke VLAN 30, 40, 50, 60 (status: Planned, belum diterapkan)** di bagian 3, 5.4, 6.4, Blok P-6. Revisi 6: Blok S (SDM `dual-ipv4-and-ipv6`) untuk CORE-SW1-B/CORE-SW2-B. **VLAN 10 dan 20 pakai SLAAC murni.** DHCPv6 stateful/stateless tidak mungkin: `ipv6 dhcp pool`, `ipv6 nd prefix ... no-autoconfig`, dan `ipv6 dhcp relay destination` ditolak (limitasi V5). **Blok P-6 (IPv6 ACL) berhasil dan terpasang** di kedua core, jadi filtering IPv6 aktif (V13 / FR-22 lulus) |
| Status | Siap dibangun — tetap wajib divalidasi di versi Packet Tracer (PT) kamu |

---

> **Versi Kampus B.** Dokumen ini adalah replika Kampus A (revisi 8) dengan penyesuaian berikut. Konfigurasi blok per device sudah diganti, jadi tidak perlu Find & Replace lagi.
>
> | Item | Kampus A | Kampus B |
> |---|---|---|
> | Subnet client, management, transit | `10.30.x.x` | `10.31.x.x` |
> | Prefix IPv6 | `2001:DB8:3000::/48` | `2001:DB8:3001::/48` |
> | Hostname | `CORE-SW1`, `CORE-SW2`, `ACC-F1`…`ACC-F4`, `ACC-SHARED`, `EDGE-R1`, `ISP-R1` | sama dengan akhiran `-B` (termasuk `ISP-R1-B`) |
> | WLC 3504 | `10.30.99.20` | `10.31.99.20` |
> | Internet | ISP-R1 dan INET-SRV Kampus A | ISP-R1-B sendiri, tersambung ke ISP-R1 Kampus A. INET-SRV tetap hanya di Kampus A. PAT di EDGE-R1-B |
> | Link ISP ↔ ISP `203.0.113.8/30` | ISP-R1 `Gi0/2` = `203.0.113.9` | ISP-R1-B `Gi0/1` = `203.0.113.10` |
>
> IPv6 VLAN 30, 40, 50, 60 di Kampus B memakai SLAAC dengan pola RA yang sama seperti Kampus A. Bagian inter-campus (link ISP ↔ ISP, patch ISP-R1 Kampus A, verifikasi) ada di **bagian 17**. Tidak ada akses privat `10.30.x.x` ↔ `10.31.x.x`: yang disambungkan hanya jalur internet.
>
> **Peringatan status.** Semua catatan "berhasil", "validated", "lulus", dan "diterima" di dokumen ini adalah hasil uji **Kampus A**. Di Kampus B semuanya belum diuji. Jangan klaim V13 / FR-22 lulus untuk Kampus B sebelum kamu menyimpan bukti baru dari perangkat Kampus B.

## Daftar Isi

1. [Cara Memakai Dokumen Ini](#1-cara-memakai-dokumen-ini)
2. [Peta Device: CLI vs GUI](#2-peta-device-cli-vs-gui)
3. [Ringkasan Addressing](#3-ringkasan-addressing)
4. [Blok Bersama (dipakai banyak device)](#4-blok-bersama)
5. [CORE-SW1-B](#5-core-sw1-b)
6. [CORE-SW2-B](#6-core-sw2-b)
7. [ACC-F1-B + delta ACC-F2-B/F3-B/F4-B](#7-acc-f1-b--delta-acc-f2-bf3-bf4-b)
8. [ACC-SHARED-B](#8-acc-shared-b)
9. [EDGE-R1-B](#9-edge-r1-b)
10. [ISP-R1-B](#10-isp-r1-b)
11. [Server-PT: DHCP-DNS-SRV, WEB-SRV, INET-SRV (GUI)](#11-server-pt-gui)
12. [WLC 3504 + AP 3702i (GUI)](#12-wlc-3504--ap-3702i-gui)
13. [Endpoint: PC & Laptop (GUI)](#13-endpoint-pc--laptop-gui)
14. [Verifikasi](#14-verifikasi)
15. [Log Limitasi PT](#15-log-limitasi-pt)
16. [Urutan Build (Fase A–J)](#16-urutan-build-fase-aj)
17. [Inter-Campus Link ke Kampus A](#17-inter-campus-link-ke-kampus-a-isp-r1-b--isp-r1)

---

## 1. Cara Memakai Dokumen Ini

- Buka tab **CLI** di tiap router/switch (atau **Config → CLI**), lalu paste per blok. Masuk dulu dengan `enable` → `configure terminal`.
- Setiap device punya **urutan paste** di bagian atasnya. Ikuti urutannya persis.
- **ACL dan pembatasan VTY sengaja dipisah** ke blok "Fase I" dan dipasang **paling akhir**. Kalau ACL dipasang terlalu awal, kamu tidak bisa membedakan masalah konektivitas dengan masalah policy.
- Blok per device dipaste **berurutan dalam satu sesi config mode**. Hanya Blok V yang menutup dengan `end` + `write memory`. Pengecualian: Blok S punya sesi sendiri karena butuh `reload`.
- Simpan file `.pkt` di tiap akhir fase (lihat bagian 16).
- **CORE-SW1-B/CORE-SW2-B wajib ganti template SDM dulu** (Blok S di bagian 4, butuh `reload`). Template bawaan `desktop default` menolak semua konfigurasi IPv6. Access switch 2960 tidak perlu.
- Fitur yang **ditolak PT** (misalnya DHCP snooping di sebagian image 2960) **jangan diklaim berhasil**. Catat di bagian 15. Untuk IPv6 di core, pastikan dulu SDM sudah dual sebelum menyimpulkan fitur tidak didukung.
- Password `class` hanya untuk lab. Jangan dipakai di jaringan sungguhan.
- Model yang diasumsikan: CORE-SW1-B/CORE-SW2-B = **3560-24PS**, ACC-* = **2960-24TT**, EDGE-R1-B dan ISP-R1-B = **2911**.

> Kalau PT menolak sebuah perintah, jangan langsung menyimpulkan salah ketik. Cek dulu apakah itu fitur yang tidak didukung (bagian 15), atau prasyaratnya belum aktif (contoh: SDM template untuk IPv6).

---

## 2. Peta Device: CLI vs GUI

| Device | Model PT | Cara konfigurasi |
|---|---|---|
| CORE-SW1-B, CORE-SW2-B | Cisco 3560-24PS | **CLI** |
| ACC-F1-B, ACC-F2-B, ACC-F3-B, ACC-F4-B, ACC-SHARED-B | Cisco 2960-24TT | **CLI** |
| EDGE-R1-B, ISP-R1-B | Cisco 2911 | **CLI** |
| DHCP-DNS-SRV, WEB-SRV (INET-SRV tidak dipakai di Kampus B) | Server-PT | **GUI saja** (Desktop + Services) |
| WLC | Cisco WLC 3504 | **GUI saja** (browser HTTPS dari PC-MGMT) |
| AP-1, AP-2 | Cisco 3702i Aironet Lightweight AP | **GUI saja** (join otomatis via DHCP option 150) |
| PC-F1…F4, PC-ADMIN, PC-LIB, PC-MGMT | PC-PT | **GUI saja** (Desktop) |
| LAP-CORP, LAP-GUEST | Laptop-PT | **GUI saja** (Desktop + Config) |

---

## 3. Ringkasan Addressing

### VLAN dan HSRP

| VLAN | Nama | Subnet | VIP (.1) | CORE-SW1-B | CORE-SW2-B | HSRP Active |
|---:|---|---|---|---|---|---|
| 10 | FACULTY_A | 10.31.10.0/24 | .1 | .2 | .3 | CORE-SW1-B |
| 20 | FACULTY_B | 10.31.20.0/24 | .1 | .2 | .3 | CORE-SW2-B |
| 30 | FACULTY_C | 10.31.30.0/24 | .1 | .2 | .3 | CORE-SW1-B |
| 40 | FACULTY_D | 10.31.40.0/24 | .1 | .2 | .3 | CORE-SW2-B |
| 50 | ADMIN | 10.31.50.0/24 | .1 | .2 | .3 | CORE-SW1-B |
| 60 | LIBRARY | 10.31.60.0/24 | .1 | .2 | .3 | CORE-SW2-B |
| 70 | SERVER_FARM | 10.31.70.0/24 | .1 | .2 | .3 | CORE-SW1-B |
| 80 | GUEST | 10.31.80.0/24 | .1 | .2 | .3 | CORE-SW2-B |
| 90 | WLAN_CORP | 10.31.90.0/24 | .1 | .2 | .3 | CORE-SW1-B |
| 99 | MANAGEMENT | 10.31.99.0/24 | .1 | .2 | .3 | CORE-SW2-B |
| 100 | CORE_TRANSIT | 10.31.100.8/30 | tanpa HSRP | .9 | .10 | tanpa HSRP |
| 998 | PARKING | port tidak dipakai | | | | |
| 999 | NATIVE | native VLAN trunk | | | | |

### Link routed dan alamat penting

| Link | Subnet | Alamat |
|---|---|---|
| CORE-SW1-B F0/24 ↔ EDGE-R1-B G0/0 | 10.31.100.0/30 | CORE `.1`, EDGE `.2` |
| CORE-SW2-B F0/24 ↔ EDGE-R1-B G0/1 | 10.31.100.4/30 | CORE `.5`, EDGE `.6` |
| EDGE-R1-B G0/2 ↔ ISP-R1-B G0/0 | 203.0.113.4/30 | ISP-R1-B `.5`, EDGE-R1-B `.6` |
| ISP-R1-B G0/1 ↔ ISP-R1 G0/2 (Kampus A) | 203.0.113.8/30 | ISP-R1 `.9`, ISP-R1-B `.10` |

| Device | IP management |
|---|---|
| ACC-F1-B / F2-B / F3-B / F4-B | 10.31.99.10 / .11 / .12 / .13 |
| ACC-SHARED-B | 10.31.99.14 |
| WLC | 10.31.99.20 |
| PC-MGMT | 10.31.99.30 |
| LAP (DHCP `MGMT_AP`) | 10.31.99.100 – .119 |
| DHCP-DNS-SRV / WEB-SRV | 10.31.70.10 / 10.31.70.12 |
| INET-SRV (milik Kampus A) | 198.51.100.10 |

### Prefix IPv6 (SLAAC)

Campus prefix `2001:DB8:3001::/48`, setiap VLAN memakai `/64`. DHCPv6 tidak dipakai (limitasi V5). IPv6 tidak memakai HSRP, jadi pengirim RA adalah core yang HSRP-Active untuk VLAN tersebut.

| VLAN | Nama | Prefix IPv6 | CORE-SW1-B | CORE-SW2-B | Pengirim RA | Status |
|---:|---|---|---|---|---|---|
| 10 | FACULTY_A | `2001:DB8:3001:10::/64` | `::1` | `::2` | CORE-SW1-B | Implemented (verifikasi klien tertunda) |
| 20 | FACULTY_B | `2001:DB8:3001:20::/64` | `::1` | `::2` | CORE-SW2-B | Implemented (verifikasi klien tertunda) |
| 30 | FACULTY_C | `2001:DB8:3001:30::/64` | `::1` | `::2` | CORE-SW1-B | **Planned** |
| 40 | FACULTY_D | `2001:DB8:3001:40::/64` | `::1` | `::2` | CORE-SW2-B | **Planned** |
| 50 | ADMIN | `2001:DB8:3001:50::/64` | `::1` | `::2` | CORE-SW1-B | **Planned** |
| 60 | LIBRARY | `2001:DB8:3001:60::/64` | `::1` | `::2` | CORE-SW2-B | **Planned** |

VLAN 70, 80, 90, 99 hanya prefix cadangan di `ipv6-plan.md` (belum ada konfigurasi). VLAN 100, 998, 999 tanpa IPv6. Status **Planned** diubah jadi **Implemented** hanya setelah konfigurasi diterima dan klien terbukti dapat alamat SLAAC.

---

## 4. Blok Bersama

Blok-blok ini dipakai berulang oleh beberapa device. Ganti `<DEVICE>` dengan hostname-nya.

### Blok S — SDM template (hanya CORE-SW1-B dan CORE-SW2-B, Fase B)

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

### Blok A-R — Baseline ROUTER (EDGE-R1-B)

Sama seperti Blok A, tetapi **tanpa** dua baris terakhir (`vtp mode transparent` dan `spanning-tree mode rapid-pvst`).

### Blok V — Pembatasan VTY (Fase I, dipasang paling akhir)

Hanya **PC-MGMT (10.31.99.30)** yang boleh SSH. Pasang di semua IOS device Kampus B kecuali ISP-R1-B.

```text
ip access-list standard ACL_VTY_MGMT
 permit host 10.31.99.30
line vty 0 4
 access-class ACL_VTY_MGMT in
line vty 5 15
 access-class ACL_VTY_MGMT in
end
write memory
```

### Blok P — Policy ACL di kedua core (Fase I, identik di CORE-SW1-B dan CORE-SW2-B)

Nama dan isi ACL **harus sama persis** di kedua core. Itu bagian dari requirement.

```text
ip access-list extended ACL_FACULTY_IN
 permit udp any eq 68 any eq 67
 permit icmp any any echo-reply
 permit icmp any 10.31.10.0 0.0.0.255
 permit icmp any 10.31.20.0 0.0.0.255
 permit icmp any 10.31.30.0 0.0.0.255
 permit icmp any 10.31.40.0 0.0.0.255
 permit icmp any 10.31.60.0 0.0.0.255
 permit icmp any 10.31.90.0 0.0.0.255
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
 deny   ip any 10.31.80.0 0.0.0.255
 deny   ip any 10.31.90.0 0.0.0.255
 deny   ip any 10.31.99.0 0.0.0.255
 permit ip any any

ip access-list extended ACL_ADMIN_IN
 permit udp any eq 68 any eq 67
 permit icmp any any echo-reply
 permit icmp any 10.31.10.0 0.0.0.255
 permit icmp any 10.31.20.0 0.0.0.255
 permit icmp any 10.31.30.0 0.0.0.255
 permit icmp any 10.31.40.0 0.0.0.255
 permit icmp any 10.31.60.0 0.0.0.255
 permit icmp any 10.31.90.0 0.0.0.255
 permit udp any host 10.31.70.10 eq 53
 permit tcp any host 10.31.70.12 eq 443
 permit icmp any 10.31.70.0 0.0.0.255
 deny   ip any 10.31.10.0 0.0.0.255
 deny   ip any 10.31.20.0 0.0.0.255
 deny   ip any 10.31.30.0 0.0.0.255
 deny   ip any 10.31.40.0 0.0.0.255
 deny   ip any 10.31.60.0 0.0.0.255
 deny   ip any 10.31.70.0 0.0.0.255
 deny   ip any 10.31.80.0 0.0.0.255
 deny   ip any 10.31.90.0 0.0.0.255
 deny   ip any 10.31.99.0 0.0.0.255
 permit ip any any

ip access-list extended ACL_LIBRARY_IN
 permit udp any eq 68 any eq 67
 permit icmp any any echo-reply
 permit icmp any 10.31.60.0 0.0.0.255
 permit udp any host 10.31.70.10 eq 53
 permit tcp any host 10.31.70.12 eq 443
 permit icmp any 10.31.70.0 0.0.0.255
 deny   ip any 10.31.0.0 0.0.255.255
 permit ip any any

ip access-list extended ACL_GUEST_IN
 permit udp any eq 68 any eq 67
 permit icmp any any echo-reply
 permit icmp any 10.31.80.0 0.0.0.255
 permit udp any host 10.31.70.10 eq 53
 permit tcp any host 10.31.70.12 eq 443
 deny   ip any 10.31.0.0 0.0.255.255
 permit ip any any

ip access-list extended ACL_CORP_IN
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
 deny   ip any 10.31.80.0 0.0.0.255
 deny   ip any 10.31.99.0 0.0.0.255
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
> - **Antar-VLAN client hanya ICMP yang lolos.** `ACL_FACULTY_IN`, `ACL_ADMIN_IN`, dan `ACL_CORP_IN` memuat `deny ip` ke segmen client setelah baris `permit icmp`, sehingga TCP/UDP antar-VLAN client jatuh ke `deny`, sementara internet tetap lewat `permit ip any any` terakhir. Ini mengikuti policy matrix "ICMP only". Kalau matrix proyekmu mengizinkan semua trafik antar-VLAN client, hapus baris `deny ip any 10.31.x.0 ...` itu dari ketiga ACL di **kedua core** (isi tetap harus identik).
> - **IPv6 ACL ada di Blok P-6 (validated), bukan di Blok P.** Lihat Blok P-6 di bawah.

### Blok P-6 — IPv6 ACL (validated, pasang di kedua core)

**Status: berhasil** di CORE-SW1-B dan CORE-SW2-B. `ipv6 access-list` dan `ipv6 traffic-filter` diterima setelah Blok S (SDM `dual-ipv4-and-ipv6`). Penolakan sebelumnya hanya karena template `desktop default`, bukan kurangnya dukungan ACL IPv6. Jalankan **hanya setelah** Blok S dan bagian 5.4 / 6.4 berhasil. Isi identik di kedua core. Blok ini dipaste di config mode, sesudah Blok P dan sebelum Blok V.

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
> **Bukti V13 / FR-22:** simpan output ketiga perintah di atas dari CORE-SW1-B dan CORE-SW2-B sebagai lampiran. Jangan klaim filtering aktif tanpa bukti ini.
>
> **Versi delta VLAN 30–60:** blok paste terpisah (SVI + filter, per core) ada di **Blok G2** pada bagian 5.4 (CORE-SW1-B) dan 6.4 (CORE-SW2-B).

---

## 5. CORE-SW1-B

**Urutan paste:** Blok S (SDM + `reload`) → Blok A (`hostname CORE-SW1-B`) → 5.1 → 5.2 → 5.3 → 5.4 (Fase IPv6) → Blok P → Blok P-6 → Blok V → `write memory`

### 5.1 VLAN database dan Layer 2 (Fase C)

```text
ip routing

vlan 10
 name FACULTY_A
vlan 20
 name FACULTY_B
vlan 30
 name FACULTY_C
vlan 40
 name FACULTY_D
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
 description LACP member to CORE-SW2-B
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10-99,100
 switchport nonegotiate
 channel-group 1 mode active
 no shutdown

interface Port-channel1
 description Core-to-Core EtherChannel (carries VLAN 100)
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10-99,100
 switchport nonegotiate

! ---- Trunk ke access switch (VLAN 100 TIDAK diizinkan) + Root Guard ----
interface FastEthernet0/1
 description Trunk to ACC-F1-B G0/1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
interface FastEthernet0/2
 description Trunk to ACC-F2-B G0/1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 20,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
interface FastEthernet0/3
 description Trunk to ACC-F3-B G0/1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 30,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
interface FastEthernet0/4
 description Trunk to ACC-F4-B G0/1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 40,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
interface FastEthernet0/5
 description Trunk to ACC-SHARED-B G0/1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 50,60,70,80,90,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown

! ---- Port tidak dipakai ----
interface range FastEthernet0/6 - 23
 switchport mode access
 switchport access vlan 998
 shutdown

! ---- STP root: primary untuk VLAN 10,30,50,70,90 ----
spanning-tree vlan 10,30,50,70,90 root primary
spanning-tree vlan 20,40,60,80,99 root secondary
```

> Setelah ini jalankan `show etherchannel summary`. Po1 harus berstatus **SU** dengan Gi0/1 dan Gi0/2 berstatus **P**. Kalau LACP tidak jalan di versi PT-mu, catat sebagai limitasi.

### 5.2 Layer 3: SVI, HSRP, routed port, routing (Fase D dan E)

```text
! ---- Active: VLAN 10, 30, 50, 70, 90 (priority 110) ----
interface Vlan10
 description FACULTY_A - HSRP active
 ip address 10.31.10.2 255.255.255.0
 standby 10 ip 10.31.10.1
 standby 10 priority 110
 standby 10 preempt
 ip helper-address 10.31.70.10
 no shutdown
interface Vlan30
 description FACULTY_C - HSRP active
 ip address 10.31.30.2 255.255.255.0
 standby 30 ip 10.31.30.1
 standby 30 priority 110
 standby 30 preempt
 ip helper-address 10.31.70.10
 no shutdown
interface Vlan50
 description ADMIN - HSRP active
 ip address 10.31.50.2 255.255.255.0
 standby 50 ip 10.31.50.1
 standby 50 priority 110
 standby 50 preempt
 ip helper-address 10.31.70.10
 no shutdown
interface Vlan70
 description SERVER_FARM - HSRP active (no helper)
 ip address 10.31.70.2 255.255.255.0
 standby 70 ip 10.31.70.1
 standby 70 priority 110
 standby 70 preempt
 no shutdown
interface Vlan90
 description WLAN_CORP - HSRP active
 ip address 10.31.90.2 255.255.255.0
 standby 90 ip 10.31.90.1
 standby 90 priority 110
 standby 90 preempt
 ip helper-address 10.31.70.10
 no shutdown

! ---- Standby: VLAN 20, 40, 60, 80, 99 (priority 100) ----
interface Vlan20
 description FACULTY_B - HSRP standby
 ip address 10.31.20.2 255.255.255.0
 standby 20 ip 10.31.20.1
 standby 20 priority 100
 standby 20 preempt
 ip helper-address 10.31.70.10
 no shutdown
interface Vlan40
 description FACULTY_D - HSRP standby
 ip address 10.31.40.2 255.255.255.0
 standby 40 ip 10.31.40.1
 standby 40 priority 100
 standby 40 preempt
 ip helper-address 10.31.70.10
 no shutdown
interface Vlan60
 description LIBRARY - HSRP standby
 ip address 10.31.60.2 255.255.255.0
 standby 60 ip 10.31.60.1
 standby 60 priority 100
 standby 60 preempt
 ip helper-address 10.31.70.10
 no shutdown
interface Vlan80
 description GUEST - HSRP standby
 ip address 10.31.80.2 255.255.255.0
 standby 80 ip 10.31.80.1
 standby 80 priority 100
 standby 80 preempt
 ip helper-address 10.31.70.10
 no shutdown
interface Vlan99
 description MANAGEMENT - HSRP standby (no helper)
 ip address 10.31.99.2 255.255.255.0
 standby 99 ip 10.31.99.1
 standby 99 priority 100
 standby 99 preempt
 no shutdown

! ---- VLAN 100 transit: tanpa HSRP, tanpa ACL, tanpa helper ----
interface Vlan100
 description CORE_TRANSIT - floating default next-hop (Po1 only)
 ip address 10.31.100.9 255.255.255.252
 no shutdown

! ---- Routed link ke EDGE-R1-B ----
interface FastEthernet0/24
 description Routed link to EDGE-R1-B G0/0
 no switchport
 ip address 10.31.100.1 255.255.255.252
 no shutdown

! ---- Default route: utama via EDGE, cadangan via SVI 100 CORE-SW2-B ----
ip route 0.0.0.0 0.0.0.0 10.31.100.2
ip route 0.0.0.0 0.0.0.0 10.31.100.10 10
```

### 5.3 Verifikasi cepat sebelum lanjut

```text
show standby brief
show ip interface brief
show ip route
```

### 5.4 IPv6 (Fase G)

**Prasyarat:** Blok S sudah aktif (`show sdm prefer` = `dual-ipv4-and-ipv6`). CORE-SW1-B mengirim RA untuk **VLAN 10, 30, dan 50** (SLAAC). RA untuk VLAN 20, 40, dan 60 di-suppress. VLAN 30–60 berstatus **Planned**: paste setelah VLAN 10/20 lulus uji.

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

> Kalau `ipv6 unicast-routing` ditolak, cek `show sdm prefer` dulu. Kalau `ipv6 nd ra suppress` ditolak, coba `ipv6 nd suppress-ra` (sintaks image IOS yang lebih lama). Kalau masih gagal setelah SDM dual, catat sebagai limitasi V5.
>
> **Status di lab:** SDM dual dan `ipv6 unicast-routing` sudah diterima di CORE-SW1-B. Alamat IPv6 SVI VLAN 10/20 **belum diuji ulang**. SVI VLAN 30–60 **belum diterapkan** (Planned). Cek dengan `show ipv6 interface brief`.

**Blok G2 — Delta IPv6 khusus VLAN 30, 40, 50, 60 (CORE-SW1-B, siap paste)**

Blok ini hanya menyentuh **VLAN 30, 40, 50, 60**. VLAN 10/20 (sudah terpasang) dan VLAN 70, 80, 90, 99 tidak disentuh. Tidak ada perubahan IPv4, HSRP, STP, EtherChannel, maupun ACL IPv4. Baris di bawah sama persis dengan ekspansi VLAN 30–60 di Blok 2 dan Blok 3 CORE-SW1-B, hanya dipisah supaya bisa dipaste sendiri. Kalau Blok 2/3 versi lengkap sudah dipaste, mengulang blok ini aman (alamat dan filter yang sama hanya ditimpa).

CORE-SW1-B mengirim RA untuk VLAN 30, 50. RA untuk VLAN 40, 60 di-suppress. Pola ini **sengaja kebalikan** dari CORE-SW2-B: IPv6 tidak memakai HSRP, jadi hanya satu core yang jadi pengirim RA per VLAN.

| VLAN | Alamat SVI | RA | Filter |
|---:|---|---|---|
| 30 | `2001:DB8:3001:30::1/64` | aktif (mengirim RA) | `V6_CLIENT_IN` inbound |
| 40 | `2001:DB8:3001:40::1/64` | `ipv6 nd ra suppress` | `V6_CLIENT_IN` inbound |
| 50 | `2001:DB8:3001:50::1/64` | aktif (mengirim RA) | `V6_CLIENT_IN` inbound |
| 60 | `2001:DB8:3001:60::1/64` | `ipv6 nd ra suppress` | `V6_CLIENT_IN` inbound |

*Langkah 1 — cek prasyarat (mode exec):*

```text
show sdm prefer
show ipv6 access-list V6_CLIENT_IN
show standby brief
```

Yang diharapkan: SDM `dual-ipv4-and-ipv6`. `V6_CLIENT_IN` sudah ada dengan tiga baris (`permit icmp any any`, `permit udp any eq 546 any eq 547`, `deny ipv6 any any`). Di `show standby brief`, HSRP Active untuk VLAN 30 dan 50 = CORE-SW1-B, VLAN 40 dan 60 = CORE-SW2-B. Kalau `V6_CLIENT_IN` **sudah ada**, lewati Langkah 2.

*Langkah 2 — hanya jika `V6_CLIENT_IN` belum ada* (jangan dipaste kalau ACL sudah ada, supaya baris tidak dobel):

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

! ---- Blok G2: SVI IPv6 VLAN 30/40/50/60 (CORE-SW1-B) ----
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

Status yang diharapkan di CORE-SW1-B (format teks PT bisa sedikit berbeda dari IOS asli):

| Perintah | Yang diharapkan |
|---|---|
| `show ipv6 interface brief` | `Vlan30`, `Vlan40`, `Vlan50`, `Vlan60` berstatus `[up/up]`, masing-masing dengan alamat `2001:DB8:3001:XX::1`. Tidak ada alamat IPv6 di Vlan70, Vlan80, Vlan90, Vlan99 |
| `show ipv6 interface vlan XX` | `IPv6 is enabled`, `Global unicast address(es): 2001:DB8:3001:XX::1, subnet is 2001:DB8:3001:XX::/64`, dan `Inbound access list V6_CLIENT_IN` |
| `show ipv6 interface vlan 30` dan `vlan 50` | RA **tidak** ter-suppress (muncul baris `ND router advertisements are sent every ...`) |
| `show ipv6 interface vlan 40` dan `vlan 60` | RA ter-suppress (muncul `ND RAs are suppressed`) |
| `show ipv6 access-list V6_CLIENT_IN` | Tiga baris ACL; hit counter `permit icmp` naik setelah klien ping SVI |
| `show running-config \| include ipv6 address` | Tepat **enam** alamat: VLAN 10, 20, 30, 40, 50, 60 |
| `show running-config \| include ipv6 traffic-filter` | Tepat **enam** baris `ipv6 traffic-filter V6_CLIENT_IN in` (VLAN 10–60), tidak ada di VLAN 70/80/90/99 |
| `show running-config \| include ipv6 nd` | `ipv6 nd ra suppress` untuk VLAN 40 dan 60 (ditambah VLAN 20 dari konfigurasi lama) |

Status VLAN 30–60 tetap **Planned** sampai klien (PC-F3, PC-F4, PC-ADMIN, PC-LIB) terbukti dapat alamat SLAAC dan output di atas disimpan sebagai lampiran V13 / FR-22. Setelah itu baru ubah menjadi **Implemented**.

---

## 6. CORE-SW2-B

**Urutan paste:** Blok S (SDM + `reload`) → Blok A (`hostname CORE-SW2-B`) → 6.1 → 6.2 → 6.3 → 6.4 (IPv6) → Blok P → Blok P-6 → Blok V → `write memory`

### 6.1 VLAN database dan Layer 2 (Fase C)

Isinya sama dengan CORE-SW1-B bagian 5.1. Satu-satunya beda ada di STP root di bagian akhir, jadi seluruh blok ditulis ulang supaya bisa langsung dipaste.

```text
ip routing

vlan 10
 name FACULTY_A
vlan 20
 name FACULTY_B
vlan 30
 name FACULTY_C
vlan 40
 name FACULTY_D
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
 description LACP member to CORE-SW1-B
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10-99,100
 switchport nonegotiate
 channel-group 1 mode active
 no shutdown

interface Port-channel1
 description Core-to-Core EtherChannel (carries VLAN 100)
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10-99,100
 switchport nonegotiate

interface FastEthernet0/1
 description Trunk to ACC-F1-B G0/2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
interface FastEthernet0/2
 description Trunk to ACC-F2-B G0/2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 20,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
interface FastEthernet0/3
 description Trunk to ACC-F3-B G0/2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 30,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
interface FastEthernet0/4
 description Trunk to ACC-F4-B G0/2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 40,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
interface FastEthernet0/5
 description Trunk to ACC-SHARED-B G0/2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 50,60,70,80,90,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown

interface range FastEthernet0/6 - 23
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
 description FACULTY_B - HSRP active
 ip address 10.31.20.3 255.255.255.0
 standby 20 ip 10.31.20.1
 standby 20 priority 110
 standby 20 preempt
 ip helper-address 10.31.70.10
 no shutdown
interface Vlan40
 description FACULTY_D - HSRP active
 ip address 10.31.40.3 255.255.255.0
 standby 40 ip 10.31.40.1
 standby 40 priority 110
 standby 40 preempt
 ip helper-address 10.31.70.10
 no shutdown
interface Vlan60
 description LIBRARY - HSRP active
 ip address 10.31.60.3 255.255.255.0
 standby 60 ip 10.31.60.1
 standby 60 priority 110
 standby 60 preempt
 ip helper-address 10.31.70.10
 no shutdown
interface Vlan80
 description GUEST - HSRP active
 ip address 10.31.80.3 255.255.255.0
 standby 80 ip 10.31.80.1
 standby 80 priority 110
 standby 80 preempt
 ip helper-address 10.31.70.10
 no shutdown
interface Vlan99
 description MANAGEMENT - HSRP active (no helper; local DHCP pool MGMT_AP)
 ip address 10.31.99.3 255.255.255.0
 standby 99 ip 10.31.99.1
 standby 99 priority 110
 standby 99 preempt
 no shutdown

! ---- Standby: VLAN 10, 30, 50, 70, 90 (priority 100) ----
interface Vlan10
 description FACULTY_A - HSRP standby
 ip address 10.31.10.3 255.255.255.0
 standby 10 ip 10.31.10.1
 standby 10 priority 100
 standby 10 preempt
 ip helper-address 10.31.70.10
 no shutdown
interface Vlan30
 description FACULTY_C - HSRP standby
 ip address 10.31.30.3 255.255.255.0
 standby 30 ip 10.31.30.1
 standby 30 priority 100
 standby 30 preempt
 ip helper-address 10.31.70.10
 no shutdown
interface Vlan50
 description ADMIN - HSRP standby
 ip address 10.31.50.3 255.255.255.0
 standby 50 ip 10.31.50.1
 standby 50 priority 100
 standby 50 preempt
 ip helper-address 10.31.70.10
 no shutdown
interface Vlan70
 description SERVER_FARM - HSRP standby (no helper)
 ip address 10.31.70.3 255.255.255.0
 standby 70 ip 10.31.70.1
 standby 70 priority 100
 standby 70 preempt
 no shutdown
interface Vlan90
 description WLAN_CORP - HSRP standby
 ip address 10.31.90.3 255.255.255.0
 standby 90 ip 10.31.90.1
 standby 90 priority 100
 standby 90 preempt
 ip helper-address 10.31.70.10
 no shutdown

interface Vlan100
 description CORE_TRANSIT - floating default next-hop (Po1 only)
 ip address 10.31.100.10 255.255.255.252
 no shutdown

interface FastEthernet0/24
 description Routed link to EDGE-R1-B G0/1
 no switchport
 ip address 10.31.100.5 255.255.255.252
 no shutdown

ip route 0.0.0.0 0.0.0.0 10.31.100.6
ip route 0.0.0.0 0.0.0.0 10.31.100.9 10
```

### 6.3 DHCP lokal untuk AP (Fase F)

Ini yang mendemonstrasikan `ip dhcp excluded-address` sungguhan, karena Server-PT tidak punya exclusion list. Hasilnya hanya `.100–.119` yang dibagikan.

```text
ip dhcp excluded-address 10.31.99.1 10.31.99.99
ip dhcp excluded-address 10.31.99.120 10.31.99.254

ip dhcp pool MGMT_AP
 network 10.31.99.0 255.255.255.0
 default-router 10.31.99.1
 option 150 ip 10.31.99.20
 lease 0 8
```

> **Perubahan revisi 7:** `option 43` diganti **`option 150`**. AP Cisco 3702i di PT menemukan WLC 3504 lewat option 150, bukan option 43. Cek dengan `show running-config | section dhcp pool`.

### 6.4 IPv6 (Fase G)

**Prasyarat:** Blok S sudah aktif di CORE-SW2-B (sudah berhasil di lab). CORE-SW2-B mengirim RA untuk **VLAN 20, 40, dan 60** (**SLAAC**). RA untuk VLAN 10, 30, dan 50 di-suppress. VLAN 30–60 berstatus **Planned**: paste setelah VLAN 10/20 lulus uji. DHCPv6 stateful tidak dipakai karena `ipv6 dhcp pool` dan `ipv6 nd prefix ... no-autoconfig` ditolak di PT (limitasi V5).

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
> **Catatan desain:** IPv6 tidak memakai HSRP. VLAN 10, 30, dan 50 bergantung ke CORE-SW1-B; VLAN 20, 40, dan 60 bergantung ke CORE-SW2-B untuk IPv6. Kalau salah satu core mati, IPv6 di VLAN itu tidak punya failover, sedangkan IPv4 tetap aman karena HSRP. Catat di SPOF register.
>
> **Status di lab:** SDM dual, `ipv6 unicast-routing`, alamat SVI, dan `ipv6 nd ra suppress` **berhasil** di CORE-SW2-B. Klien IPv6 **belum diuji**. SVI VLAN 30–60 **belum diterapkan** (Planned). Cek `show ipv6 interface brief` dan `show ipv6 interface vlan 20` (dan `vlan 30` sampai `vlan 60` setelah ekspansi).

**Blok G2 — Delta IPv6 khusus VLAN 30, 40, 50, 60 (CORE-SW2-B, siap paste)**

Blok ini hanya menyentuh **VLAN 30, 40, 50, 60**. VLAN 10/20 (sudah terpasang) dan VLAN 70, 80, 90, 99 tidak disentuh. Tidak ada perubahan IPv4, HSRP, STP, EtherChannel, maupun ACL IPv4. Baris di bawah sama persis dengan ekspansi VLAN 30–60 di Blok 2 dan Blok 3 CORE-SW2-B, hanya dipisah supaya bisa dipaste sendiri. Kalau Blok 2/3 versi lengkap sudah dipaste, mengulang blok ini aman (alamat dan filter yang sama hanya ditimpa).

CORE-SW2-B mengirim RA untuk VLAN 40, 60. RA untuk VLAN 30, 50 di-suppress. Pola ini **sengaja kebalikan** dari CORE-SW1-B: IPv6 tidak memakai HSRP, jadi hanya satu core yang jadi pengirim RA per VLAN.

| VLAN | Alamat SVI | RA | Filter |
|---:|---|---|---|
| 30 | `2001:DB8:3001:30::2/64` | `ipv6 nd ra suppress` | `V6_CLIENT_IN` inbound |
| 40 | `2001:DB8:3001:40::2/64` | aktif (mengirim RA) | `V6_CLIENT_IN` inbound |
| 50 | `2001:DB8:3001:50::2/64` | `ipv6 nd ra suppress` | `V6_CLIENT_IN` inbound |
| 60 | `2001:DB8:3001:60::2/64` | aktif (mengirim RA) | `V6_CLIENT_IN` inbound |

*Langkah 1 — cek prasyarat (mode exec):*

```text
show sdm prefer
show ipv6 access-list V6_CLIENT_IN
show standby brief
```

Yang diharapkan: SDM `dual-ipv4-and-ipv6`. `V6_CLIENT_IN` sudah ada dengan tiga baris (`permit icmp any any`, `permit udp any eq 546 any eq 547`, `deny ipv6 any any`). Di `show standby brief`, HSRP Active untuk VLAN 30 dan 50 = CORE-SW1-B, VLAN 40 dan 60 = CORE-SW2-B. Kalau `V6_CLIENT_IN` **sudah ada**, lewati Langkah 2.

*Langkah 2 — hanya jika `V6_CLIENT_IN` belum ada* (jangan dipaste kalau ACL sudah ada, supaya baris tidak dobel):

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

! ---- Blok G2: SVI IPv6 VLAN 30/40/50/60 (CORE-SW2-B) ----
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

Status yang diharapkan di CORE-SW2-B (format teks PT bisa sedikit berbeda dari IOS asli):

| Perintah | Yang diharapkan |
|---|---|
| `show ipv6 interface brief` | `Vlan30`, `Vlan40`, `Vlan50`, `Vlan60` berstatus `[up/up]`, masing-masing dengan alamat `2001:DB8:3001:XX::2`. Tidak ada alamat IPv6 di Vlan70, Vlan80, Vlan90, Vlan99 |
| `show ipv6 interface vlan XX` | `IPv6 is enabled`, `Global unicast address(es): 2001:DB8:3001:XX::2, subnet is 2001:DB8:3001:XX::/64`, dan `Inbound access list V6_CLIENT_IN` |
| `show ipv6 interface vlan 40` dan `vlan 60` | RA **tidak** ter-suppress (muncul baris `ND router advertisements are sent every ...`) |
| `show ipv6 interface vlan 30` dan `vlan 50` | RA ter-suppress (muncul `ND RAs are suppressed`) |
| `show ipv6 access-list V6_CLIENT_IN` | Tiga baris ACL; hit counter `permit icmp` naik setelah klien ping SVI |
| `show running-config \| include ipv6 address` | Tepat **enam** alamat: VLAN 10, 20, 30, 40, 50, 60 |
| `show running-config \| include ipv6 traffic-filter` | Tepat **enam** baris `ipv6 traffic-filter V6_CLIENT_IN in` (VLAN 10–60), tidak ada di VLAN 70/80/90/99 |
| `show running-config \| include ipv6 nd` | `ipv6 nd ra suppress` untuk VLAN 30 dan 50 (ditambah VLAN 10 dari konfigurasi lama) |

Status VLAN 30–60 tetap **Planned** sampai klien (PC-F3, PC-F4, PC-ADMIN, PC-LIB) terbukti dapat alamat SLAAC dan output di atas disimpan sebagai lampiran V13 / FR-22. Setelah itu baru ubah menjadi **Implemented**.

---

## 7. ACC-F1-B + delta ACC-F2-B/F3-B/F4-B

**Urutan paste:** Blok A (`hostname ACC-F1-B`) → 7.1 → Blok V → `write memory`

### 7.1 ACC-F1-B (VLAN 10, management 10.31.99.10)

```text
vlan 10
 name FACULTY_A
vlan 99
 name MANAGEMENT
vlan 998
 name PARKING
vlan 999
 name NATIVE
exit

interface Vlan99
 description MANAGEMENT
 ip address 10.31.99.10 255.255.255.0
 no shutdown
ip default-gateway 10.31.99.1

! ---- DHCP snooping: aktifkan global DULU, baru atur port ----
ip dhcp snooping
ip dhcp snooping vlan 10,20,30,40,50,60,70,80,90,99
no ip dhcp snooping information option

! ---- Uplink ke kedua core ----
interface range GigabitEthernet0/1 - 2
 description Trunk to CORE-SW1-B / CORE-SW2-B
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10,99
 switchport nonegotiate
 ip dhcp snooping trust
 no shutdown

! ---- Port endpoint ----
interface range FastEthernet0/1 - 20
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

! ---- Port tidak dipakai ----
interface range FastEthernet0/21 - 24
 switchport mode access
 switchport access vlan 998
 shutdown

! ---- Auto-recovery err-disable (mendukung FLT-05) ----
errdisable recovery cause bpduguard
errdisable recovery cause psecure-violation
errdisable recovery interval 300
```

> Switch 2960 tidak punya `switchport trunk encapsulation` karena hanya mendukung 802.1Q. Itu normal.

### 7.2 Delta untuk ACC-F2-B, ACC-F3-B, ACC-F4-B

Pakai template 7.1, ubah hanya item berikut:

| Item | ACC-F2-B | ACC-F3-B | ACC-F4-B |
|---|---|---|---|
| `hostname` (Blok A) | `ACC-F2-B` | `ACC-F3-B` | `ACC-F4-B` |
| Blok `vlan` pertama | `vlan 20` / `name FACULTY_B` | `vlan 30` / `name FACULTY_C` | `vlan 40` / `name FACULTY_D` |
| IP `interface Vlan99` | `10.31.99.11` | `10.31.99.12` | `10.31.99.13` |
| `allowed vlan` uplink G0/1–2 | `20,99` | `30,99` | `40,99` |
| `switchport access vlan` di F0/1–20 | `20` | `30` | `40` |
| `description` range F0/1–20 | `Faculty B endpoints` | `Faculty C endpoints` | `Faculty D endpoints` |

Sisanya identik: port-security, PortFast + BPDU Guard, DTP off, DHCP snooping, errdisable recovery, dan VTY.

---

## 8. ACC-SHARED-B

Management IP **10.31.99.14**. Switch ini menampung server, WLC, AP, PC-ADMIN, PC-LIB, dan PC-MGMT.

**Urutan paste:** Blok A (`hostname ACC-SHARED-B`) → 8.1 → Blok V → `write memory`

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
 ip address 10.31.99.14 255.255.255.0
 no shutdown
ip default-gateway 10.31.99.1

! ---- DHCP snooping: global dulu ----
ip dhcp snooping
ip dhcp snooping vlan 10,20,30,40,50,60,70,80,90,99
no ip dhcp snooping information option

! ---- Uplink ke kedua core ----
interface range GigabitEthernet0/1 - 2
 description Trunk to CORE-SW1-B / CORE-SW2-B
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 50,60,70,80,90,99
 switchport nonegotiate
 ip dhcp snooping trust
 no shutdown

! ---- F0/1 DHCP-DNS-SRV (VLAN 70, snooping trusted, tanpa port-security) ----
interface FastEthernet0/1
 description DHCP-DNS-SRV 10.31.70.10
 switchport mode access
 switchport access vlan 70
 switchport nonegotiate
 spanning-tree portfast
 ip dhcp snooping trust
 no shutdown

! ---- F0/2 WLC 3504 trunk (native 99, allowed 80,90,99) ----
! TANPA portfast dan TANPA bpduguard. Wajib snooping trust.
! Revisi 7: WLC 3504 mengirim management UNTAGGED, jadi native VLAN = 99 (sebelumnya 999).
interface FastEthernet0/2
 description WLC-3504 trunk - native 99, allowed 80,90,99
 switchport mode trunk
 switchport trunk native vlan 99
 switchport trunk allowed vlan 80,90,99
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

! ---- F0/5 dan F0/6: AP-1 / AP-2 (AP 3702i, VLAN 99, tanpa port-security) ----
interface FastEthernet0/5
 description AP-1 AP3702i
 switchport mode access
 switchport access vlan 99
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
interface FastEthernet0/6
 description AP-2 AP3702i
 switchport mode access
 switchport access vlan 99
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown

! ---- F0/7 WEB-SRV (VLAN 70, tanpa port-security) ----
interface FastEthernet0/7
 description WEB-SRV 10.31.70.12 (HTTPS portal)
 switchport mode access
 switchport access vlan 70
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown

! ---- F0/8 PC-MGMT (VLAN 99) ----
interface FastEthernet0/8
 description PC-MGMT 10.31.99.30 - authorized SSH source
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
 description OPS-SRV reserved (10.31.70.13)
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

errdisable recovery cause bpduguard
errdisable recovery cause psecure-violation
errdisable recovery interval 300
```

> **Kenapa F0/2 harus trusted dan tanpa PortFast/BPDU Guard?**
> - Jawaban DHCP (Offer) untuk klien wireless kembali lewat trunk WLC. Kalau F0/2 untrusted, snooping membuangnya dan LAP-CORP/LAP-GUEST tidak pernah dapat IP (validasi V8/V10).
> - PortFast atau BPDU Guard di trunk kritis berisiko membuat port err-disabled.
> - Port-security hanya dipasang di port end-user (F0/3, F0/4, F0/8). Server, trunk WLC, dan port AP sengaja dikecualikan.

---

## 9. EDGE-R1-B

Cisco 2911. Melakukan routing keluar, PAT, dan return route per grup HSRP. Internet lewat ISP-R1-B (bagian 10), lalu ISP-R1 Kampus A.

**Urutan paste:** Blok A-R (`hostname EDGE-R1-B`) → 9.1 → Blok V → `write memory`

### 9.1 Konfigurasi

```text
! ---- Interface ----
interface GigabitEthernet0/0
 description To CORE-SW1-B F0/24
 ip address 10.31.100.2 255.255.255.252
 ip nat inside
 no shutdown
interface GigabitEthernet0/1
 description To CORE-SW2-B F0/24
 ip address 10.31.100.6 255.255.255.252
 ip nat inside
 no shutdown
interface GigabitEthernet0/2
 description To ISP-R1-B G0/0 (PAT outside)
 ip address 203.0.113.6 255.255.255.252
 ip nat outside
 no shutdown

! ---- PAT ----
access-list 1 permit 10.31.0.0 0.0.255.255
ip nat inside source list 1 interface GigabitEthernet0/2 overload

! ---- Default route ke ISP-R1-B ----
ip route 0.0.0.0 0.0.0.0 203.0.113.5

! ---- Return route utama: grup HSRP 10,30,50,70,90 lewat CORE-SW1-B ----
ip route 10.31.10.0 255.255.255.0 10.31.100.1
ip route 10.31.30.0 255.255.255.0 10.31.100.1
ip route 10.31.50.0 255.255.255.0 10.31.100.1
ip route 10.31.70.0 255.255.255.0 10.31.100.1
ip route 10.31.90.0 255.255.255.0 10.31.100.1

! ---- Return route utama: grup HSRP 20,40,60,80,99 lewat CORE-SW2-B ----
ip route 10.31.20.0 255.255.255.0 10.31.100.5
ip route 10.31.40.0 255.255.255.0 10.31.100.5
ip route 10.31.60.0 255.255.255.0 10.31.100.5
ip route 10.31.80.0 255.255.255.0 10.31.100.5
ip route 10.31.99.0 255.255.255.0 10.31.100.5

! ---- Floating backup (AD 5): lewat core yang lain ----
ip route 10.31.10.0 255.255.255.0 10.31.100.5 5
ip route 10.31.30.0 255.255.255.0 10.31.100.5 5
ip route 10.31.50.0 255.255.255.0 10.31.100.5 5
ip route 10.31.70.0 255.255.255.0 10.31.100.5 5
ip route 10.31.90.0 255.255.255.0 10.31.100.5 5

ip route 10.31.20.0 255.255.255.0 10.31.100.1 5
ip route 10.31.40.0 255.255.255.0 10.31.100.1 5
ip route 10.31.60.0 255.255.255.0 10.31.100.1 5
ip route 10.31.80.0 255.255.255.0 10.31.100.1 5
ip route 10.31.99.0 255.255.255.0 10.31.100.1 5
```

> **Cakupan floating static (jangan di-overclaim).** Dengan satu EDGE-R1-B dan satu ISP-R1-B, route cadangan hanya membuktikan pemulihan saat **satu link Core-ke-Edge putus atau satu core mati**. Itu **tidak** membuktikan EDGE-R1-B atau ISP-R1-B mati bisa dipulihkan.
> Kalau **kedua** link Core-ke-Edge putus, default AD 10 di CORE-SW1-B dan CORE-SW2-B saling menunjuk dan paket berputar sampai TTL habis. Ini perilaku yang didokumentasikan, bukan fault. Catat di SPOF register.

---

## 10. ISP-R1-B

Cisco 2911. Simulasi ISP Kampus B yang hanya bisa diakses lewat console. Tersambung ke EDGE-R1-B (`Gi0/0`) dan ISP-R1 Kampus A (`Gi0/1`). Tidak ada INET-SRV di sini.

```text
hostname ISP-R1-B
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
 description To EDGE-R1-B G0/2
 ip address 203.0.113.5 255.255.255.252
 no shutdown

interface GigabitEthernet0/1
 description To ISP-R1 (Kampus A) G0/2
 ip address 203.0.113.10 255.255.255.252
 no shutdown

! Internet Kampus B: INET-SRV ada di Kampus A
ip route 198.51.100.0 255.255.255.0 203.0.113.9

end
write memory
```

- Tidak perlu route ke `10.31.0.0/16`. Balasan PAT selalu ditujukan ke `203.0.113.6`, yang terhubung langsung.
- Sisi ISP-R1 Kampus A (`Gi0/2` dan route `203.0.113.4/30`) ada di bagian 17.2.
- **Fallback hanya jika NAT overload ditolak PT** (catat sebagai limitasi V12):

```text
ip route 10.31.0.0 255.255.0.0 203.0.113.6
```

---

## 11. Server-PT (GUI)

Server-PT tidak punya CLI yang bisa dipakai. Semua diatur lewat tab **Desktop** dan **Services**.

### 11.1 DHCP-DNS-SRV — 10.31.70.10

**Desktop → IP Configuration (Static)**

| Field | Nilai |
|---|---|
| IP Address | `10.31.70.10` |
| Subnet Mask | `255.255.255.0` |
| Default Gateway | `10.31.70.1` |
| DNS Server | `10.31.70.10` |

**Services → DHCP → Service: On.** Buat 8 pool. Hapus atau ubah `serverPool` bawaan supaya tidak bentrok.

| Pool Name | Default Gateway | DNS Server | Start IP | Subnet Mask | Max Users |
|---|---|---|---|---|---:|
| FACULTY_A | 10.31.10.1 | 10.31.70.10 | 10.31.10.21 | 255.255.255.0 | 234 |
| FACULTY_B | 10.31.20.1 | 10.31.70.10 | 10.31.20.21 | 255.255.255.0 | 234 |
| FACULTY_C | 10.31.30.1 | 10.31.70.10 | 10.31.30.21 | 255.255.255.0 | 234 |
| FACULTY_D | 10.31.40.1 | 10.31.70.10 | 10.31.40.21 | 255.255.255.0 | 234 |
| ADMIN | 10.31.50.1 | 10.31.70.10 | 10.31.50.21 | 255.255.255.0 | 234 |
| LIBRARY | 10.31.60.1 | 10.31.70.10 | 10.31.60.21 | 255.255.255.0 | 234 |
| GUEST | 10.31.80.1 | 10.31.70.10 | 10.31.80.21 | 255.255.255.0 | 234 |
| WLAN_CORP | 10.31.90.1 | 10.31.70.10 | 10.31.90.21 | 255.255.255.0 | 234 |

> Server-PT tidak punya exclusion list. Start IP `.21` yang melindungi alamat `.1–.20` (VIP, SVI, dan cadangan). Server memilih pool berdasarkan alamat relay (`giaddr`), yaitu validasi V10.

**Services → DNS → Service: On.** Tambahkan record:

| Name | Type | Address |
|---|---|---|
| `portal.3tima.test` | A Record | `10.31.70.12` |
| `www.3tima.test` | CNAME | `portal.3tima.test` |
| `dns.3tima.test` | A Record | `10.31.70.10` |
| `www.internet.test` | A Record | `198.51.100.10` |

### 11.2 WEB-SRV — 10.31.70.12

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

### 11.3 INET-SRV — tidak dipakai di Kampus B

Kampus B memakai INET-SRV Kampus A (`198.51.100.10`) lewat ISP-R1-B dan ISP-R1. Tidak ada konfigurasi di Kampus B. Record DNS `www.internet.test` di DHCP-DNS-SRV Kampus B menunjuk ke `198.51.100.10`.

---

## 12. WLC 3504 + AP 3702i (GUI)

> **Revisi 7:** `WLC-PT` + `LAP-PT` diganti **Cisco WLC 3504** + **Cisco 3702i Aironet Lightweight AP**. WLC-PT tidak punya web GUI yang proper dan sulit menangani trunking VLAN (lihat bagian 15). Nama menu bisa sedikit berbeda antar versi PT. Prinsipnya sama.

### 12.1 WLC 3504

**Koneksi:** port WLC ke **ACC-SHARED-B F0/2** (trunk, native VLAN 99, allowed 80,90,99).

**Parameter management**

| Field | Nilai |
|---|---|
| System Name | `WLC-3TIMA` |
| Management IP | `10.31.99.20` |
| Subnet Mask | `255.255.255.0` |
| Default Gateway | `10.31.99.1` (VIP HSRP VLAN 99) |
| Management VLAN | **Untagged** (native VLAN 99 di F0/2) |
| Admin Username | `admin` |
| Admin Password | `3TimaWLC!` |

> Password ini hanya untuk lab. Jangan dipakai di jaringan sungguhan.

**Akses GUI:** dari **PC-MGMT** (`10.31.99.30`) buka **Desktop → Web Browser** → `https://10.31.99.20`, lalu login `admin` / `3TimaWLC!`. Akses dari **PC-ADMIN terblokir** oleh `ACL_ADMIN_IN`. Itu sesuai desain keamanan, bukan error.

**Controller → Interfaces → New** (dynamic interface untuk SSID)

| Interface | VLAN | IP | Gateway | DHCP Server |
|---|---:|---|---|---|
| `corp-int` | 90 | `10.31.90.20/24` | `10.31.90.1` | `10.31.70.10` |
| `guest-int` | 80 | `10.31.80.20/24` | `10.31.80.1` | `10.31.70.10` |

**WLANs → Create New**

| WLAN | SSID | Interface | Keamanan | AP Group |
|---|---|---|---|---|
| WLAN 1 | `3TIMA-Corporate` | `corp-int` (VLAN 90) | WPA2-PSK (AES), passphrase `3timaCorp!` | `default` |
| WLAN 2 | `3TIMA-Guest` | `guest-int` (VLAN 80) | WPA2-PSK (AES), passphrase `3timaGuest!` | `default` |

> Management (VLAN 99) masuk **untagged** lewat native VLAN, sedangkan interface SSID di VLAN 80/90 **tagged**. Karena itu F0/2 di ACC-SHARED-B harus **trunk** (native 99, allowed 80,90,99). Di perangkat fisik, management WLC bisa dibuat tagged. Ini dicatat di bagian 15.

### 12.2 AP 3702i (AP-1 dan AP-2)

1. Tambahkan dua **Cisco 3702i**. AP-1 ke **ACC-SHARED-B F0/5**, AP-2 ke **F0/6** (keduanya access VLAN 99).
2. Kalau tidak ada link light, cek tab **Physical** karena AP mungkin butuh sumber daya (2960-24TT bukan PoE).
3. Pastikan CORE-SW2-B sudah punya pool `MGMT_AP` dengan **option 150** (bagian 6.3). AP seharusnya dapat IP `10.31.99.100–.119` dan menemukan WLC `10.31.99.20` lewat option 150. **Bukan option 43**: 3702i tidak join dengan option 43.
4. Buka GUI WLC dari PC-MGMT, lalu cek menu **Wireless → Access Points**. AP-1 dan AP-2 harus muncul sebagai terdaftar (joined) di AP Group `default`.
5. Kalau AP tidak otomatis join, isi controller address `10.31.99.20` secara manual di Config AP (fallback yang didokumentasikan).
6. Kalau WLC 3504 tetap tidak bisa mengelola AP 3702i di versimu, pakai **AccessPoint-PT standalone** dengan WPA2-PSK dan catat limitasi V4/V7.

---

## 13. Endpoint: PC & Laptop (GUI)

### 13.1 PC-MGMT (static)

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
| PC-F1 | ACC-F1-B F0/1 | VLAN 10, `10.31.10.21+` |
| PC-F2 | ACC-F2-B F0/1 | VLAN 20, `10.31.20.21+` |
| PC-F3 | ACC-F3-B F0/1 | VLAN 30, `10.31.30.21+` |
| PC-F4 | ACC-F4-B F0/1 | VLAN 40, `10.31.40.21+` |
| PC-ADMIN | ACC-SHARED-B F0/3 | VLAN 50, `10.31.50.21+` |
| PC-LIB | ACC-SHARED-B F0/4 | VLAN 60, `10.31.60.21+` |
| LAP-CORP | Wireless | VLAN 90, `10.31.90.21+` |
| LAP-GUEST | Wireless | VLAN 80, `10.31.80.21+` |

Setiap klien harus menerima mask yang benar, gateway = `.1` (VIP HSRP), dan DNS = `10.31.70.10`.

**Uji IPv6 (setelah bagian 5.4 dan 6.4):** di PC-F1 (VLAN 10, SLAAC dari CORE-SW1-B) dan PC-F2 (VLAN 20, SLAAC dari CORE-SW2-B) buka **Desktop → IP Configuration → IPv6 Configuration → Automatic**, lalu `ipconfig`. Alamat harus berawalan `2001:DB8:3001:10::` (PC-F1) atau `2001:DB8:3001:20::` (PC-F2). Kalau klien tidak dapat alamat otomatis, catat limitasi V5.

**Uji IPv6 VLAN 30–60 (Planned, setelah ekspansi 5.4 dan 6.4):** di keempat klien buka **Desktop → IP Configuration → IPv6 Configuration → Automatic**, lalu `ipconfig`. Access switch (ACC-F3-B, ACC-F4-B, ACC-SHARED-B) tidak perlu diubah karena tetap Layer 2 saja.

| Klien | VLAN | Prefix yang diharapkan | Pengirim RA | Ping gateway |
|---|---:|---|---|---|
| PC-F3 | 30 | `2001:DB8:3001:30::` | CORE-SW1-B | `2001:DB8:3001:30::1` |
| PC-F4 | 40 | `2001:DB8:3001:40::` | CORE-SW2-B | `2001:DB8:3001:40::2` |
| PC-ADMIN | 50 | `2001:DB8:3001:50::` | CORE-SW1-B | `2001:DB8:3001:50::1` |
| PC-LIB | 60 | `2001:DB8:3001:60::` | CORE-SW2-B | `2001:DB8:3001:60::2` |

**Uji efektivitas IPv6 ACL** (opsional, membuktikan filter bekerja):

1. Dari PC-F1, ping `2001:DB8:3001:20::2` → harus reply (ICMPv6 lolos).
2. Dari PC-F1, coba trafik non-ICMP ke `2001:DB8:3001:20::2` (misalnya `telnet 2001:DB8:3001:20::2` di Command Prompt PC) → harus **timeout / unreachable** karena `deny ipv6 any any` menangkap non-ICMP.
3. Di CORE-SW1-B, jalankan `show ipv6 access-list V6_CLIENT_IN` → hit counter baris `deny ipv6 any any` naik, membuktikan filter aktif.

Kalau langkah 2 masih berhasil, filter belum terpasang di SVI sumber klien — ulangi `ipv6 traffic-filter V6_CLIENT_IN in` di SVI VLAN 10 dan 20 (serta VLAN 30–60 setelah ekspansi) kedua core.

### 13.3 LAP-CORP dan LAP-GUEST (Laptop-PT, wireless)

1. **Matikan** laptop (tombol power di tab Physical), cabut modul NIC kabel, lalu pasang modul wireless **WPC300N**, dan nyalakan lagi.
2. **Config → Wireless0**
   - LAP-CORP: SSID `3TIMA-Corporate`, WPA2-PSK, passphrase `3timaCorp!`
   - LAP-GUEST: SSID `3TIMA-Guest`, WPA2-PSK, passphrase `3timaGuest!`
3. **Desktop → IP Configuration → DHCP**.

---

## 14. Verifikasi

### Core switch

```text
show sdm prefer
show vlan brief
show interfaces trunk
show etherchannel summary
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

**IPv6 VLAN 30–60 (Planned, setelah ekspansi):** `show ipv6 interface brief` harus menampilkan `Vlan30` sampai `Vlan60` berstatus `[up/up]` dengan alamat `2001:DB8:3001:XX::1` di CORE-SW1-B dan `::2` di CORE-SW2-B. `show ipv6 interface vlan XX` harus menampilkan `Inbound access list V6_CLIENT_IN` dan, di core pengirim RA saja, RA tidak ter-suppress (CORE-SW1-B untuk VLAN 30 dan 50, CORE-SW2-B untuk VLAN 40 dan 60).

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

Yang diharapkan: `Gi0/2` EDGE-R1-B `up/up` dengan `203.0.113.6`, default route `S*` via `203.0.113.5`, dan `show ip nat translations` berisi inside local `10.31.x.x` saat klien ping `198.51.100.10`. Di ISP-R1-B: `S 198.51.100.0/24` via `203.0.113.9`.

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
| `https://www.internet.test` | Terbuka lewat PAT di EDGE-R1-B, ISP-R1-B, dan ISP-R1 (cek `show ip nat translations`) |

### Wireless (WLC 3504)

| Dari | Cek | Hasil |
|---|---|---|
| PC-MGMT | Browser ke `https://10.31.99.20` | GUI WLC terbuka, login `admin` berhasil |
| PC-ADMIN | Browser ke `https://10.31.99.20` | **Gagal** (`ACL_ADMIN_IN`, sesuai desain) |
| GUI WLC | **Wireless → Access Points** | AP-1 dan AP-2 terdaftar (joined) |
| CORE-SW2-B | `show ip dhcp binding` | AP mendapat `10.31.99.100–.119` |
| ACC-SHARED-B | `show interfaces trunk` | F0/2 trunk, native VLAN 99, allowed 80,90,99 |
| LAP-CORP / LAP-GUEST | `ipconfig /all` | VLAN 90 `10.31.90.21+` / VLAN 80 `10.31.80.21+` |

### Management plane

| Dari | Perintah | Hasil |
|---|---|---|
| PC-MGMT | `ssh -l admin 10.31.99.2` | Berhasil |
| PC-F1 | `ssh -l admin 10.31.99.2` | **Gagal** (`access-class` VTY + ACL) |

---

## 15. Log Limitasi PT

Catat setiap item ini sebagai *implemented*, *unsupported (+fallback)*, atau *limitation*.

| Item | Lokasi | Yang dicatat |
|---|---|---|
| SDM template `dual-ipv4-and-ipv6` | CORE-SW1-B/CORE-SW2-B | Wajib untuk IPv6. `desktop default` menolak perintah IPv6. Berhasil di CORE-SW1-B dan CORE-SW2-B |
| `ipv6 access-list`, `ipv6 traffic-filter` | CORE-SW1-B/CORE-SW2-B VLAN 10/20 (30–60 Planned) | **Berhasil** di kedua core setelah SDM dual (Blok P-6). Filter terpasang inbound di SVI VLAN 10 dan 20. **V13 / FR-22 lulus**. Lampirkan output `show ipv6 access-list` dan `show ipv6 interface vlan 10` / `vlan 20` |
| `ipv6 unicast-routing`, alamat SVI, RA suppress | CORE-SW1-B/CORE-SW2-B | Diterima di CORE-SW2-B setelah SDM dual. Di CORE-SW1-B `ipv6 unicast-routing` diterima, alamat SVI belum diuji ulang |
| `ipv6 dhcp pool`, `ipv6 nd prefix ... no-autoconfig`, `ipv6 dhcp relay destination` | CORE-SW1-B/CORE-SW2-B VLAN 10–60 | **Ditolak** walau SDM dual. Semua VLAN IPv6 (10 dan 20, serta 30–60 saat diterapkan) memakai SLAAC murni. Catat limitasi V5, jangan klaim DHCPv6 aktif |
| `ip dhcp snooping`, `no ip dhcp snooping information option` | ACC-* | Jika tidak didukung, FR-11 jadi limitasi |
| DAI / IP Source Guard | ACC-* | Bukan baseline; catat jika PT tidak punya |
| LACP / HSRP / routed port di 3560 | CORE-SW1-B/CORE-SW2-B | Catat hasil V1, V2 |
| NAT overload | EDGE-R1-B | Jika gagal, pakai route fallback: di ISP-R1-B `ip route 10.31.0.0 255.255.0.0 203.0.113.6` dan di ISP-R1 Kampus A `ip route 10.31.0.0 255.255.0.0 203.0.113.10`, lalu catat (V12) |
| HTTPS | WEB-SRV | Simulasi saja, jangan klaim TLS |
| Exclusion list DHCP | DHCP-DNS-SRV | Pakai metode Start IP `.21`; terdokumentasi |
| WLC 3504 / AP 3702i join / VLAN tagging | WLC | Catat hasil V4, V7, V8. WPA2-Enterprise hanya rekomendasi produksi |
| `WLC-PT` vs `WLC 3504` | WLC | `WLC-PT` tidak mendukung web GUI yang proper dan sulit menangani trunking VLAN. Solusi: diganti **Cisco WLC 3504** (web GUI penuh, manajemen terpusat). AP `LAP-PT` diganti **Cisco 3702i** |
| Native VLAN trunk WLC | ACC-SHARED-B F0/2 | WLC 3504 di PT mengirim management **untagged**, jadi native VLAN F0/2 diubah dari 999 ke **99**. Di perangkat fisik, WLC bisa memakai VLAN management tagged |
| DHCP option untuk AP discovery | CORE-SW2-B pool `MGMT_AP` | AP 3702i butuh **option 150** (bukan option 43) supaya join ke WLC 3504 |
| Status V13 (IPv6 filtering) | CORE-SW1-B/CORE-SW2-B | Awalnya ditolak karena template `desktop default`. Berhasil setelah SDM `dual-ipv4-and-ipv6`, jadi **V13 lulus untuk VLAN 10/20**. Untuk VLAN 30–60 (Planned), lampirkan bukti baru setelah diterapkan. Kalau ditolak, catat limitasi dan jangan klaim filtering aktif |
| `standby` group number | CORE-SW1-B/CORE-SW2-B | HSRP v1 (grup 0–255), VLAN ID dipakai sebagai nomor grup |
| `switchport trunk encapsulation` di 2960 | ACC-* | Tidak tersedia, hanya 802.1Q. Ini normal |
| Akses privat antar-kampus | EDGE dan ISP | Tidak ada, disengaja: alamat `10.x` kena PAT dan tidak dirutekan di ISP. Ping `10.31.x.x` ↔ `10.30.x.x` gagal. Catat |
| IPv6 antar-kampus | ISP-R1-B dan ISP-R1 | Tidak dirutekan: link `203.0.113.8/30` hanya IPv4. Uji IPv6 hanya di dalam tiap kampus |

---

## 16. Urutan Build (Fase A–J)

| Fase | Isi | Backup file |
|---|---|---|
| **A. Physical** | Pasang semua kabel (lihat tabel port), pastikan tidak ada port err-disabled | `v1.2-A-physical.pkt` |
| **B. Base** | Blok S (SDM + `reload`, hanya CORE-SW1-B/CORE-SW2-B), lalu Blok A / A-R di semua IOS device, IP management | `B-base.pkt` |
| **C. Layer 2** | VLAN, trunk, LACP Po1, Rapid PVST+, STP root, PortFast/BPDU Guard, Root Guard, DHCP snooping, port-security | `C-l2.pkt` |
| **D. Layer 3** | SVI, HSRP, `ip helper-address`, routed port F0/24, VLAN 100 | `D-l3.pkt` |
| **E. External** | Default route core, EDGE-R1-B (PAT `access-list 1`, default route ke ISP-R1-B), return route, ISP-R1-B. INET-SRV tidak dipakai di Kampus B; internet lewat ISP-R1 dan INET-SRV Kampus A (Fase J) | `E-external.pkt` |
| **F. Services** | Pool DHCP dan DNS Server-PT, WEB-SRV, pool `MGMT_AP` (dengan **option 150**) | `F-services.pkt` |
| **G. IPv6** | Pastikan SDM dual di kedua core, lalu bagian 5.4 dan 6.4 (VLAN 10/20 dulu, lalu VLAN 30–60 lewat Blok G2 — Planned) | `G-ipv6.pkt` |
| **H. Wireless** | Prasyarat: ACC-SHARED-B F0/2 native 99 dan pool `MGMT_AP` option 150. Lalu **WLC 3504** (management `10.31.99.20` via GUI dari PC-MGMT, dynamic interface `corp-int` / `guest-int`, WLAN `3TIMA-Corporate` / `3TIMA-Guest`), **AP 3702i** (join via option 150, cek di **Wireless → Access Points**), laptop wireless | `H-wlan.pkt` |
| **I. Policy** | Blok P dan Blok P-6 di kedua core (P-6 mencakup VLAN 10–60 bila parity dipakai), Blok V di semua device, lalu test matrix dan fault injection FLT-01…FLT-06 | `I-final.pkt` |
| **J. Inter-Campus** | Prasyarat: Fase A–I Kampus B lulus. Kabel cross-over ISP-R1-B `Gi0/1` ↔ ISP-R1 Kampus A `Gi0/2`, patch ISP-R1 Kampus A (interface dan route `203.0.113.4/30`), lalu uji ping antar ujung link dan ke `198.51.100.10` (bagian 17.3). Internet Kampus B baru bisa diuji di fase ini | `J-intercampus.pkt` |

> **Jangan pasang ACL (Fase I) sebelum konektivitas dan layanan lulus.** Kalau tidak, kegagalan sulit dipisahkan antara masalah jaringan dan masalah policy.

---

## 17. Inter-Campus Link ke Kampus A (ISP-R1-B ↔ ISP-R1)

Kampus B tersambung ke Kampus A lewat **ISP-R1-B ↔ ISP-R1** (`Gi0/1` di ISP-R1-B, `Gi0/2` di ISP-R1 Kampus A). Kampus B punya ISP-R1-B dan PAT sendiri di EDGE-R1-B (bagian 9 dan bagian 10), jadi tidak ada paste tambahan di sisi B. Internet Kampus B keluar lewat ISP-R1-B lalu ke INET-SRV Kampus A (`198.51.100.10`). Yang perlu ditambah ada di **ISP-R1 Kampus A** (17.2). EDGE-R1 Kampus A tidak disentuh. Kerjakan Fase J (bagian 16).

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

### 17.2 Patch di ISP-R1 Kampus A

Paste di **ISP-R1 Kampus A**. Blok ISP-R1 yang sudah ada tidak diubah.

```text
enable
configure terminal

interface GigabitEthernet0/2
 description To ISP-R1-B G0/1
 ip address 203.0.113.9 255.255.255.252
 no shutdown
exit

! Balasan PAT Kampus B (203.0.113.6) harus dikirim lewat ISP-R1-B
ip route 203.0.113.4 255.255.255.252 203.0.113.10

end
write memory
```

Tanpa route `203.0.113.4/30`, permintaan dari Kampus B sampai ke INET-SRV tetapi balasannya tidak kembali.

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
7. **Status uji:** catatan "berhasil", "validated", atau "lulus" di dokumen ini adalah hasil uji Kampus A. Hasil inter-campus **belum diuji** sampai kamu menyimpan bukti ping dan `show ip nat translations`.
8. **Sticky MAC:** kalau topologi Kampus B kamu salin dari file `.pkt` Kampus A (bukan dibangun dari nol), MAC sticky lama masih tersimpan dan PC baru bisa membuat port `err-disabled`. Bersihkan di semua access switch Kampus B dengan `clear port-security sticky` (atau `clear port-security all`) lalu `shutdown` / `no shutdown` pada port yang err-disabled. Kalau PT menolak perintah itu, hapus baris `switchport port-security mac-address sticky <MAC>` dari running-config. Kalau access switch dibangun dari paste dokumen ini, langkah ini tidak diperlukan.

---

*Akhir dokumen — 3TIMA Campus Network Device Configuration Playbook, baseline v1.2, revisi 8-B (Kampus B).*
