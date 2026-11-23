# 3TIMA Campus Network — Device Configuration Playbook

**Konfigurasi CLI lengkap per device + panduan GUI untuk Cisco Packet Tracer**

| Item | Nilai |
|---|---|
| Project | SRWE Final Project — Class A |
| Skenario | 3TIMA Campus Network |
| Baseline | v1.2 (Design Improvement Pack v1.1 + double-check) |
| Tanggal | 24 November 2026 |
| Revisi | 5 — Perbaikan EtherChannel (Port-channel dibuat dulu, member `shutdown` dulu), tabel kabel (bagian 3), dan troubleshooting Po1 `SD` / native VLAN mismatch / Root Guard / HSRP flapping (bagian 17). Revisi 4: Blok S (SDM `dual-ipv4-and-ipv6`) untuk CORE-SW1/2. VLAN 20 memakai SLAAC (limitasi V5: `ipv6 dhcp pool` dan `ipv6 nd prefix ... no-autoconfig` ditolak di CORE-SW2) |
| Status | Siap dibangun — tetap wajib divalidasi di versi Packet Tracer (PT) kamu |

---

## Daftar Isi

1. [Cara Memakai Dokumen Ini](#1-cara-memakai-dokumen-ini)
2. [Peta Device: CLI vs GUI](#2-peta-device-cli-vs-gui)
3. [Ringkasan Addressing](#3-ringkasan-addressing)
4. [Blok Bersama (dipakai banyak device)](#4-blok-bersama)
5. [CORE-SW1](#5-core-sw1)
6. [CORE-SW2](#6-core-sw2)
7. [ACC-F1 + delta ACC-F2/F3/F4](#7-acc-f1--delta-acc-f2f3f4)
8. [ACC-SHARED](#8-acc-shared)
9. [EDGE-R1](#9-edge-r1)
10. [ISP-R1](#10-isp-r1)
11. [Server-PT: DHCP-DNS-SRV, WEB-SRV, INET-SRV (GUI)](#11-server-pt-gui)
12. [WLC-PT + LAP-PT (GUI)](#12-wlc-pt--lap-pt-gui)
13. [Endpoint: PC & Laptop (GUI)](#13-endpoint-pc--laptop-gui)
14. [Verifikasi](#14-verifikasi)
15. [Log Limitasi PT](#15-log-limitasi-pt)
16. [Urutan Build (Fase A–I)](#16-urutan-build-fase-ai)
17. [Troubleshooting: Po1 SD, Native VLAN Mismatch, Root Guard, HSRP Flapping](#17-troubleshooting)

---

## 1. Cara Memakai Dokumen Ini

- Buka tab **CLI** di tiap router/switch (atau **Config → CLI**), lalu paste per blok. Masuk dulu dengan `enable` → `configure terminal`.
- Setiap device punya **urutan paste** di bagian atasnya. Ikuti urutannya persis.
- **ACL dan pembatasan VTY sengaja dipisah** ke blok "Fase I" dan dipasang **paling akhir**. Kalau ACL dipasang terlalu awal, kamu tidak bisa membedakan masalah konektivitas dengan masalah policy.
- Blok per device dipaste **berurutan dalam satu sesi config mode**. Hanya Blok V yang menutup dengan `end` + `write memory`. Pengecualian: Blok S punya sesi sendiri karena butuh `reload`.
- Simpan file `.pkt` di tiap akhir fase (lihat bagian 16).
- **Cocokkan kabel dengan tabel kabel di bagian 3 sebelum paste.** Uplink access switch harus di port Gi0/1 dan Gi0/2, bukan FastEthernet.
- **Paste semua device Layer 2 (kedua core dan kelima access switch) sebelum menilai Po1, Root Guard, atau HSRP.** Kalau ada access switch yang belum dipaste, log native VLAN mismatch, port `root-inconsistent`, dan HSRP flapping akan muncul. Lihat bagian 17.
- **CORE-SW1/2 wajib ganti template SDM dulu** (Blok S di bagian 4, butuh `reload`). Template bawaan `desktop default` menolak semua konfigurasi IPv6. Access switch 2960 tidak perlu.
- Fitur yang **ditolak PT** (misalnya DHCP snooping di sebagian image 2960) **jangan diklaim berhasil**. Catat di bagian 15. Untuk IPv6 di core, pastikan SDM sudah dual sebelum menilai dukungan fitur.
- Password `class` hanya untuk lab. Jangan dipakai di jaringan sungguhan.
- Model yang diasumsikan: CORE-SW1/2 = **3560-24PS**, ACC-* = **2960-24TT**, EDGE-R1/ISP-R1 = **2911**.

---

## 2. Peta Device: CLI vs GUI

| Device | Model PT | Cara konfigurasi |
|---|---|---|
| CORE-SW1, CORE-SW2 | Cisco 3560-24PS | **CLI** |
| ACC-F1, ACC-F2, ACC-F3, ACC-F4, ACC-SHARED | Cisco 2960-24TT | **CLI** |
| EDGE-R1, ISP-R1 | Cisco 2911 | **CLI** |
| DHCP-DNS-SRV, WEB-SRV, INET-SRV | Server-PT | **GUI saja** (Desktop + Services) |
| WLC | WLC-PT | **GUI saja** |
| AP-1, AP-2 | LAP-PT | **GUI saja** |
| PC-F1…F4, PC-ADMIN, PC-LIB, PC-MGMT | PC-PT | **GUI saja** (Desktop) |
| LAP-CORP, LAP-GUEST | Laptop-PT | **GUI saja** (Desktop + Config) |

---

## 3. Ringkasan Addressing

### VLAN dan HSRP

| VLAN | Nama | Subnet | VIP (.1) | CORE-SW1 | CORE-SW2 | HSRP Active |
|---:|---|---|---|---|---|---|
| 10 | FACULTY_A | 10.30.10.0/24 | .1 | .2 | .3 | CORE-SW1 |
| 20 | FACULTY_B | 10.30.20.0/24 | .1 | .2 | .3 | CORE-SW2 |
| 30 | FACULTY_C | 10.30.30.0/24 | .1 | .2 | .3 | CORE-SW1 |
| 40 | FACULTY_D | 10.30.40.0/24 | .1 | .2 | .3 | CORE-SW2 |
| 50 | ADMIN | 10.30.50.0/24 | .1 | .2 | .3 | CORE-SW1 |
| 60 | LIBRARY | 10.30.60.0/24 | .1 | .2 | .3 | CORE-SW2 |
| 70 | SERVER_FARM | 10.30.70.0/24 | .1 | .2 | .3 | CORE-SW1 |
| 80 | GUEST | 10.30.80.0/24 | .1 | .2 | .3 | CORE-SW2 |
| 90 | WLAN_CORP | 10.30.90.0/24 | .1 | .2 | .3 | CORE-SW1 |
| 99 | MANAGEMENT | 10.30.99.0/24 | .1 | .2 | .3 | CORE-SW2 |
| 100 | CORE_TRANSIT | 10.30.100.8/30 | tanpa HSRP | .9 | .10 | tanpa HSRP |
| 998 | PARKING | port tidak dipakai | | | | |
| 999 | NATIVE | native VLAN trunk | | | | |

### Link routed dan alamat penting

| Link | Subnet | Alamat |
|---|---|---|
| CORE-SW1 F0/24 ↔ EDGE-R1 G0/0 | 10.30.100.0/30 | CORE `.1`, EDGE `.2` |
| CORE-SW2 F0/24 ↔ EDGE-R1 G0/1 | 10.30.100.4/30 | CORE `.5`, EDGE `.6` |
| EDGE-R1 G0/2 ↔ ISP-R1 G0/0 | 203.0.113.0/30 | ISP `.1`, EDGE `.2` |
| ISP-R1 G0/1 ↔ INET-SRV | 198.51.100.0/24 | ISP `.1`, INET-SRV `.10` |

| Device | IP management |
|---|---|
| ACC-F1 / F2 / F3 / F4 | 10.30.99.10 / .11 / .12 / .13 |
| ACC-SHARED | 10.30.99.14 |
| WLC | 10.30.99.20 |
| PC-MGMT | 10.30.99.30 |
| LAP (DHCP `MGMT_AP`) | 10.30.99.100 – .119 |
| DHCP-DNS-SRV / WEB-SRV | 10.30.70.10 / 10.30.70.12 |
| INET-SRV | 198.51.100.10 |

### Tabel kabel (wajib cocok, Fase A)

Salah colok adalah penyebab umum log `NATIVE_VLAN_MISMATCH` dan port `root-inconsistent`. Uplink access switch **harus** masuk ke port **GigabitEthernet** (Gi0/1 ke CORE-SW1, Gi0/2 ke CORE-SW2). Port FastEthernet access switch adalah port endpoint (access VLAN, PortFast, BPDU Guard), jadi kalau uplink tercolok ke sana, port bisa err-disabled.

| Dari | Port | Ke | Port |
|---|---|---|---|
| CORE-SW1 | Gi0/1 | CORE-SW2 | Gi0/1 |
| CORE-SW1 | Gi0/2 | CORE-SW2 | Gi0/2 |
| CORE-SW1 | F0/1 | ACC-F1 | **Gi0/1** |
| CORE-SW1 | F0/2 | ACC-F2 | **Gi0/1** |
| CORE-SW1 | F0/3 | ACC-F3 | **Gi0/1** |
| CORE-SW1 | F0/4 | ACC-F4 | **Gi0/1** |
| CORE-SW1 | F0/5 | ACC-SHARED | **Gi0/1** |
| CORE-SW2 | F0/1 | ACC-F1 | **Gi0/2** |
| CORE-SW2 | F0/2 | ACC-F2 | **Gi0/2** |
| CORE-SW2 | F0/3 | ACC-F3 | **Gi0/2** |
| CORE-SW2 | F0/4 | ACC-F4 | **Gi0/2** |
| CORE-SW2 | F0/5 | ACC-SHARED | **Gi0/2** |
| CORE-SW1 | F0/24 | EDGE-R1 | G0/0 |
| CORE-SW2 | F0/24 | EDGE-R1 | G0/1 |
| EDGE-R1 | G0/2 | ISP-R1 | G0/0 |
| ISP-R1 | G0/1 | INET-SRV | NIC |
| ACC-F1 / F2 / F3 / F4 | F0/1 | PC-F1 / F2 / F3 / F4 | NIC |
| ACC-SHARED | F0/1 | DHCP-DNS-SRV | NIC |
| ACC-SHARED | F0/2 | WLC-PT | trunk |
| ACC-SHARED | F0/3 / F0/4 | PC-ADMIN / PC-LIB | NIC |
| ACC-SHARED | F0/5 / F0/6 | AP-1 / AP-2 | NIC |
| ACC-SHARED | F0/7 / F0/8 | WEB-SRV / PC-MGMT | NIC |

Cek cepat di tiap core dengan `show cdp neighbors`: kolom *Local Intrfce* dan *Port ID* harus sama dengan tabel ini.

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

> Core yang sudah punya konfigurasi dan sudah `write memory` aman di-reload. Kalau belum disimpan, simpan dulu. Jika `ipv6 unicast-routing` tetap tidak diterima setelah reload, catat sebagai limitasi (bagian 15).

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
 permit icmp any 10.30.90.0 0.0.0.255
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
 deny   ip any 10.30.90.0 0.0.0.255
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
 permit icmp any 10.30.90.0 0.0.0.255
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
 deny   ip any 10.30.90.0 0.0.0.255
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
> - **IPv6 ACL tidak ada di Blok P.** Lihat Blok P-6 di bawah.

### Blok P-6 — IPv6 ACL (opsional, uji ulang setelah SDM)

Belum diuji dengan template dual. Jalankan **hanya setelah** Blok S dan bagian 5.4 / 6.4 berhasil. Isi harus identik di kedua core. Blok ini dipaste di config mode, sesudah Blok P dan sebelum Blok V.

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
```

> Catat hasilnya untuk FR-22 / V13. Jangan klaim IPv6 filtering aktif sebelum `show ipv6 access-list` menampilkan ACL-nya.

---

## 5. CORE-SW1

**Urutan paste:** Blok S (SDM + `reload`) → Blok A (`hostname CORE-SW1`) → 5.1 → 5.2 → 5.3 → 5.4 (Fase IPv6) → Blok P → Blok P-6 (opsional) → Blok V → `write memory`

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

! ---- Core-to-Core LACP (satu-satunya link yang membawa VLAN 100): Port-channel DIBUAT DULU, baru member (shutdown dulu supaya tidak suspended) ----
interface Port-channel1
 description Core-to-Core EtherChannel (carries VLAN 100)
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10-99,100
 switchport nonegotiate

interface range GigabitEthernet0/1 - 2
 description LACP member to CORE-SW2
 shutdown
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10-99,100
 switchport nonegotiate
 channel-group 1 mode active
 no shutdown

! ---- Trunk ke access switch (VLAN 100 TIDAK diizinkan) + Root Guard ----
interface FastEthernet0/1
 description Trunk to ACC-F1 G0/1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
interface FastEthernet0/2
 description Trunk to ACC-F2 G0/1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 20,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
interface FastEthernet0/3
 description Trunk to ACC-F3 G0/1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 30,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
interface FastEthernet0/4
 description Trunk to ACC-F4 G0/1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 40,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
interface FastEthernet0/5
 description Trunk to ACC-SHARED G0/1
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

> Setelah **kedua** core dipaste, jalankan `show etherchannel summary`. Po1 harus berstatus **SU** dengan Gi0/1 dan Gi0/2 berstatus **P**. Status `SD` dan port `s` berarti suspended, lihat T1 di bagian 17. Kalau LACP tetap tidak jalan di versi PT-mu, pakai fallback `mode on` dan catat sebagai limitasi.
> Port anggota dibuat `shutdown` dulu, lalu `no shutdown` setelah `channel-group`, supaya tidak terjadi negosiasi setengah jadi saat konfigurasi masih dipaste.

### 5.2 Layer 3: SVI, HSRP, routed port, routing (Fase D dan E)

```text
! ---- Active: VLAN 10, 30, 50, 70, 90 (priority 110) ----
interface Vlan10
 description FACULTY_A - HSRP active
 ip address 10.30.10.2 255.255.255.0
 standby 10 ip 10.30.10.1
 standby 10 priority 110
 standby 10 preempt
 ip helper-address 10.30.70.10
 no shutdown
interface Vlan30
 description FACULTY_C - HSRP active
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
 ip address 10.30.90.2 255.255.255.0
 standby 90 ip 10.30.90.1
 standby 90 priority 110
 standby 90 preempt
 ip helper-address 10.30.70.10
 no shutdown

! ---- Standby: VLAN 20, 40, 60, 80, 99 (priority 100) ----
interface Vlan20
 description FACULTY_B - HSRP standby
 ip address 10.30.20.2 255.255.255.0
 standby 20 ip 10.30.20.1
 standby 20 priority 100
 standby 20 preempt
 ip helper-address 10.30.70.10
 no shutdown
interface Vlan40
 description FACULTY_D - HSRP standby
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

### 5.3 Verifikasi cepat sebelum lanjut

```text
show standby brief
show ip interface brief
show ip route
```

### 5.4 IPv6 (Fase G)

**Prasyarat:** Blok S sudah aktif (`show sdm prefer` = `dual-ipv4-and-ipv6`). CORE-SW1 mengirim RA untuk **VLAN 10** (SLAAC). RA untuk VLAN 20 di-suppress.

```text
ipv6 unicast-routing

interface Vlan10
 ipv6 address 2001:DB8:3000:10::1/64
exit
interface Vlan20
 ipv6 address 2001:DB8:3000:20::1/64
 ipv6 nd ra suppress
exit
```

> **Status:** SDM dual dan `ipv6 unicast-routing` diterima di CORE-SW1. Alamat IPv6 SVI VLAN 10/20 menunggu pengujian. Cek dengan `show ipv6 interface brief`.

---

## 6. CORE-SW2

**Urutan paste:** Blok S (SDM + `reload`) → Blok A (`hostname CORE-SW2`) → 6.1 → 6.2 → 6.3 → 6.4 (IPv6) → Blok P → Blok P-6 (opsional) → Blok V → `write memory`

### 6.1 VLAN database dan Layer 2 (Fase C)

Isinya sama dengan CORE-SW1 bagian 5.1. Satu-satunya beda ada di STP root di bagian akhir, jadi seluruh blok ditulis ulang supaya bisa langsung dipaste.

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

! ---- Core-to-Core LACP: Port-channel DIBUAT DULU, baru member (shutdown dulu supaya tidak suspended) ----
interface Port-channel1
 description Core-to-Core EtherChannel (carries VLAN 100)
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10-99,100
 switchport nonegotiate

interface range GigabitEthernet0/1 - 2
 description LACP member to CORE-SW1
 shutdown
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10-99,100
 switchport nonegotiate
 channel-group 1 mode active
 no shutdown

interface FastEthernet0/1
 description Trunk to ACC-F1 G0/2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
interface FastEthernet0/2
 description Trunk to ACC-F2 G0/2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 20,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
interface FastEthernet0/3
 description Trunk to ACC-F3 G0/2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 30,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
interface FastEthernet0/4
 description Trunk to ACC-F4 G0/2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 40,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
interface FastEthernet0/5
 description Trunk to ACC-SHARED G0/2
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
 ip address 10.30.20.3 255.255.255.0
 standby 20 ip 10.30.20.1
 standby 20 priority 110
 standby 20 preempt
 ip helper-address 10.30.70.10
 no shutdown
interface Vlan40
 description FACULTY_D - HSRP active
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
 description FACULTY_A - HSRP standby
 ip address 10.30.10.3 255.255.255.0
 standby 10 ip 10.30.10.1
 standby 10 priority 100
 standby 10 preempt
 ip helper-address 10.30.70.10
 no shutdown
interface Vlan30
 description FACULTY_C - HSRP standby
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
 ip address 10.30.90.3 255.255.255.0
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

### 6.3 DHCP lokal untuk AP (Fase F)

Ini yang mendemonstrasikan `ip dhcp excluded-address` sungguhan, karena Server-PT tidak punya exclusion list. Hasilnya hanya `.100–.119` yang dibagikan.

```text
ip dhcp excluded-address 10.30.99.1 10.30.99.99
ip dhcp excluded-address 10.30.99.120 10.30.99.254

ip dhcp pool MGMT_AP
 network 10.30.99.0 255.255.255.0
 default-router 10.30.99.1
 option 43 ip 10.30.99.20
 lease 0 8
```

### 6.4 IPv6 (Fase G)

**Prasyarat:** Blok S sudah aktif di CORE-SW2. CORE-SW2 mengirim RA untuk **VLAN 20** (**SLAAC**). RA untuk VLAN 10 di-suppress. DHCPv6 stateful tidak dipakai karena `ipv6 dhcp pool` dan `ipv6 nd prefix ... no-autoconfig` ditolak di CORE-SW2 (limitasi V5).

```text
ipv6 unicast-routing

interface Vlan10
 ipv6 address 2001:DB8:3000:10::2/64
 ipv6 nd ra suppress
exit
interface Vlan20
 ipv6 address 2001:DB8:3000:20::2/64
exit
```

> Prefix `/64` dari `ipv6 address` otomatis diiklankan RA, jadi VLAN 20 memakai SLAAC tanpa `ipv6 nd prefix` dan tanpa `ipv6 nd managed-config-flag`.
>
> **Catatan desain:** IPv6 tidak memakai HSRP. VLAN 10 bergantung ke CORE-SW1 dan VLAN 20 ke CORE-SW2 untuk IPv6. Kalau salah satu core mati, IPv6 di VLAN itu tidak punya failover, sedangkan IPv4 tetap aman karena HSRP. Catat di SPOF register.
>
> **Bukti limitasi V5 (opsional):** jalankan `ipv6 dhcp ?` dan, di `interface Vlan20`, `ipv6 nd ?`. Kalau tidak ada `pool` dan `prefix`, catat "tidak didukung di image PT". Sampai bukti ada, dicatat "ditolak".
>
> **Status:** SDM dual, `ipv6 unicast-routing`, alamat SVI, dan `ipv6 nd ra suppress` berhasil di CORE-SW2. Klien IPv6 menunggu pengujian. Cek `show ipv6 interface brief` dan `show ipv6 interface vlan 20`.

---

## 7. ACC-F1 + delta ACC-F2/F3/F4

**Urutan paste:** Blok A (`hostname ACC-F1`) → 7.1 → Blok V → `write memory`

### 7.1 ACC-F1 (VLAN 10, management 10.30.99.10)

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
 ip address 10.30.99.10 255.255.255.0
 no shutdown
ip default-gateway 10.30.99.1

! ---- DHCP snooping: aktifkan global DULU, baru atur port ----
ip dhcp snooping
ip dhcp snooping vlan 10,20,30,40,50,60,70,80,90,99
no ip dhcp snooping information option

! ---- Uplink ke kedua core ----
interface range GigabitEthernet0/1 - 2
 description Trunk to CORE-SW1 / CORE-SW2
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

### 7.2 Delta untuk ACC-F2, ACC-F3, ACC-F4

Pakai template 7.1, ubah hanya item berikut:

| Item | ACC-F2 | ACC-F3 | ACC-F4 |
|---|---|---|---|
| `hostname` (Blok A) | `ACC-F2` | `ACC-F3` | `ACC-F4` |
| Blok `vlan` pertama | `vlan 20` / `name FACULTY_B` | `vlan 30` / `name FACULTY_C` | `vlan 40` / `name FACULTY_D` |
| IP `interface Vlan99` | `10.30.99.11` | `10.30.99.12` | `10.30.99.13` |
| `allowed vlan` uplink G0/1–2 | `20,99` | `30,99` | `40,99` |
| `switchport access vlan` di F0/1–20 | `20` | `30` | `40` |
| `description` range F0/1–20 | `Faculty B endpoints` | `Faculty C endpoints` | `Faculty D endpoints` |

Sisanya identik: port-security, PortFast + BPDU Guard, DTP off, DHCP snooping, errdisable recovery, dan VTY.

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
ip dhcp snooping vlan 10,20,30,40,50,60,70,80,90,99
no ip dhcp snooping information option

! ---- Uplink ke kedua core ----
interface range GigabitEthernet0/1 - 2
 description Trunk to CORE-SW1 / CORE-SW2
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 50,60,70,80,90,99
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

! ---- F0/2 WLC trunk (native 999, allowed 80,90,99) ----
! TANPA portfast dan TANPA bpduguard. Wajib snooping trust.
interface FastEthernet0/2
 description WLC-PT trunk - native 999, allowed 80,90,99
 switchport mode trunk
 switchport trunk native vlan 999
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

! ---- F0/5 dan F0/6: AP-1 / AP-2 (LAP-PT, VLAN 99, tanpa port-security) ----
interface FastEthernet0/5
 description AP-1 LAP-PT
 switchport mode access
 switchport access vlan 99
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
interface FastEthernet0/6
 description AP-2 LAP-PT
 switchport mode access
 switchport access vlan 99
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

errdisable recovery cause bpduguard
errdisable recovery cause psecure-violation
errdisable recovery interval 300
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

! ---- Return route utama: grup HSRP 10,30,50,70,90 lewat CORE-SW1 ----
ip route 10.30.10.0 255.255.255.0 10.30.100.1
ip route 10.30.30.0 255.255.255.0 10.30.100.1
ip route 10.30.50.0 255.255.255.0 10.30.100.1
ip route 10.30.70.0 255.255.255.0 10.30.100.1
ip route 10.30.90.0 255.255.255.0 10.30.100.1

! ---- Return route utama: grup HSRP 20,40,60,80,99 lewat CORE-SW2 ----
ip route 10.30.20.0 255.255.255.0 10.30.100.5
ip route 10.30.40.0 255.255.255.0 10.30.100.5
ip route 10.30.60.0 255.255.255.0 10.30.100.5
ip route 10.30.80.0 255.255.255.0 10.30.100.5
ip route 10.30.99.0 255.255.255.0 10.30.100.5

! ---- Floating backup (AD 5): lewat core yang lain ----
ip route 10.30.10.0 255.255.255.0 10.30.100.5 5
ip route 10.30.30.0 255.255.255.0 10.30.100.5 5
ip route 10.30.50.0 255.255.255.0 10.30.100.5 5
ip route 10.30.70.0 255.255.255.0 10.30.100.5 5
ip route 10.30.90.0 255.255.255.0 10.30.100.5 5

ip route 10.30.20.0 255.255.255.0 10.30.100.1 5
ip route 10.30.40.0 255.255.255.0 10.30.100.1 5
ip route 10.30.60.0 255.255.255.0 10.30.100.1 5
ip route 10.30.80.0 255.255.255.0 10.30.100.1 5
ip route 10.30.99.0 255.255.255.0 10.30.100.1 5
```

> **Cakupan floating static (jangan di-overclaim).** Dengan satu EDGE-R1 dan satu ISP-R1, route cadangan hanya membuktikan pemulihan saat **satu link Core-ke-Edge putus atau satu core mati**. Itu **tidak** membuktikan EDGE-R1 atau ISP-R1 mati bisa dipulihkan.
> Kalau **kedua** link Core-ke-Edge putus, default AD 10 di CORE-SW1 dan CORE-SW2 saling menunjuk dan paket berputar sampai TTL habis. Ini perilaku yang didokumentasikan, bukan fault. Catat di SPOF register.

---

## 10. ISP-R1

Cisco 2911. Simulasi ISP yang hanya bisa diakses lewat console.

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

**Services → DHCP → Service: On.** Buat 8 pool. Hapus atau ubah `serverPool` bawaan supaya tidak bentrok.

| Pool Name | Default Gateway | DNS Server | Start IP | Subnet Mask | Max Users |
|---|---|---|---|---|---:|
| FACULTY_A | 10.30.10.1 | 10.30.70.10 | 10.30.10.21 | 255.255.255.0 | 234 |
| FACULTY_B | 10.30.20.1 | 10.30.70.10 | 10.30.20.21 | 255.255.255.0 | 234 |
| FACULTY_C | 10.30.30.1 | 10.30.70.10 | 10.30.30.21 | 255.255.255.0 | 234 |
| FACULTY_D | 10.30.40.1 | 10.30.70.10 | 10.30.40.21 | 255.255.255.0 | 234 |
| ADMIN | 10.30.50.1 | 10.30.70.10 | 10.30.50.21 | 255.255.255.0 | 234 |
| LIBRARY | 10.30.60.1 | 10.30.70.10 | 10.30.60.21 | 255.255.255.0 | 234 |
| GUEST | 10.30.80.1 | 10.30.70.10 | 10.30.80.21 | 255.255.255.0 | 234 |
| WLAN_CORP | 10.30.90.1 | 10.30.70.10 | 10.30.90.21 | 255.255.255.0 | 234 |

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

## 12. WLC-PT + LAP-PT (GUI)

> Nama menu bisa sedikit berbeda antar versi PT. Prinsipnya sama.

### 12.1 WLC-PT

**Koneksi:** port WLC ke **ACC-SHARED F0/2** (trunk).

**Management**

| Field | Nilai |
|---|---|
| Management IP | `10.30.99.20` |
| Subnet Mask | `255.255.255.0` |
| Default Gateway | `10.30.99.1` |
| VLAN ID management | **99 (tagged)** |

Kalau PT meminta wizard pembuatan akun admin saat pertama kali masuk GUI, buat akun sendiri dan jangan memakai password yang sama dengan lab lain.

**Controller → Interfaces → New** (dynamic interface untuk SSID)

| Interface | VLAN | IP | Gateway |
|---|---:|---|---|
| `corp-int` | 90 | `10.30.90.20/24` | `10.30.90.1` |
| `guest-int` | 80 | `10.30.80.20/24` | `10.30.80.1` |

**WLANs → Create New**

| WLAN | SSID | Interface | Keamanan |
|---|---|---|---|
| WLAN 1 | `3TIMA-Corporate` | `corp-int` (VLAN 90) | WPA2-PSK, contoh passphrase `3timaCorp!` |
| WLAN 2 | `3TIMA-Guest` | `guest-int` (VLAN 80) | WPA2-PSK, contoh passphrase `3timaGuest!` |

> Management ada di VLAN 99 tetapi interface SSID di VLAN 80/90. Karena itu F0/2 di ACC-SHARED harus **trunk** (native 999, allowed 80,90,99).

### 12.2 LAP-PT (AP-1 dan AP-2)

1. Tambahkan dua **LAP-PT**. AP-1 ke **ACC-SHARED F0/5**, AP-2 ke **F0/6** (keduanya access VLAN 99).
2. Kalau tidak ada link light, cek tab **Physical** karena LAP mungkin butuh sumber daya (2960-24TT bukan PoE).
3. Pastikan CORE-SW2 sudah punya pool `MGMT_AP` (bagian 6.3). LAP seharusnya dapat IP `10.30.99.100–.119` dan menemukan WLC lewat **option 43** (`10.30.99.20`).
4. Kalau LAP tidak otomatis join, isi controller address `10.30.99.20` secara manual di Config LAP (fallback yang didokumentasikan).
5. Kalau WLC-PT tetap tidak bisa mengelola LAP-PT di versimu, pakai **AccessPoint-PT standalone** dengan WPA2-PSK dan catat limitasi V4/V7.

---

## 13. Endpoint: PC & Laptop (GUI)

### 13.1 PC-MGMT (static)

**Desktop → IP Configuration (Static)**

| Field | Nilai |
|---|---|
| IP Address | `10.30.99.30` |
| Subnet Mask | `255.255.255.0` |
| Default Gateway | `10.30.99.1` |
| DNS Server | `10.30.70.10` |

### 13.2 Klien DHCP

Set **Desktop → IP Configuration → DHCP** pada:

| Device | Port | VLAN dan range yang diharapkan |
|---|---|---|
| PC-F1 | ACC-F1 F0/1 | VLAN 10, `10.30.10.21+` |
| PC-F2 | ACC-F2 F0/1 | VLAN 20, `10.30.20.21+` |
| PC-F3 | ACC-F3 F0/1 | VLAN 30, `10.30.30.21+` |
| PC-F4 | ACC-F4 F0/1 | VLAN 40, `10.30.40.21+` |
| PC-ADMIN | ACC-SHARED F0/3 | VLAN 50, `10.30.50.21+` |
| PC-LIB | ACC-SHARED F0/4 | VLAN 60, `10.30.60.21+` |
| LAP-CORP | Wireless | VLAN 90, `10.30.90.21+` |
| LAP-GUEST | Wireless | VLAN 80, `10.30.80.21+` |

Setiap klien harus menerima mask yang benar, gateway = `.1` (VIP HSRP), dan DNS = `10.30.70.10`.

**Uji IPv6 (setelah bagian 5.4 dan 6.4):** di PC-F1 (VLAN 10, SLAAC dari CORE-SW1) dan PC-F2 (VLAN 20, SLAAC dari CORE-SW2) buka **Desktop → IP Configuration → IPv6 Configuration → Automatic**, lalu `ipconfig`. Alamat harus berawalan `2001:DB8:3000:10::` (PC-F1) atau `2001:DB8:3000:20::` (PC-F2). Kalau klien mendapat alamat, jalankan `ping 2001:DB8:3000:20::2` dari PC-F2 (SVI CORE-SW2). Kalau klien tidak dapat alamat otomatis, catat limitasi V5.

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
show cdp neighbors
show spanning-tree root
show spanning-tree vlan 10
show spanning-tree inconsistentports
show standby brief
show ip interface brief
show ip route
show ipv6 interface brief
show ipv6 interface vlan 20
show ipv6 route
show ip dhcp binding
show ip dhcp pool
show running-config | include excluded
show ip access-lists
show ipv6 access-list
```

### Access switch

```text
show vlan brief
show interfaces trunk
show cdp neighbors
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

Yang diharapkan di core: Po1 `SU` dengan Gi0/1 dan Gi0/2 `P`; `show interfaces trunk` menampilkan native VLAN **999** di Po1 dan F0/1–5; `show cdp neighbors` menampilkan tetangga di port **Gig** 0/1 atau 0/2 pada access switch; `show spanning-tree inconsistentports` kosong; tidak ada log `NATIVE_VLAN_MISMATCH` atau Root Guard; `show standby brief` stabil. Di access switch, `show interfaces trunk` menampilkan native VLAN **999** di Gi0/1 dan Gi0/2.

### Dari klien

```text
ipconfig /all
ping 10.30.70.10
ping 198.51.100.10
nslookup portal.3tima.test
nslookup www.internet.test
```

IPv6 (PC-F1 dan PC-F2 dengan IPv6 Automatic): `ipconfig`, lalu `ping 2001:DB8:3000:20::2` dari PC-F2.

| Browser | Hasil yang benar |
|---|---|
| `https://portal.3tima.test` | Terbuka |
| `http://portal.3tima.test` | **Gagal** (HTTP off) |
| `https://www.internet.test` | Terbuka lewat PAT (cek `show ip nat translations`) |

### Management plane

| Dari | Perintah | Hasil |
|---|---|---|
| PC-MGMT | `ssh -l admin 10.30.99.2` | Berhasil |
| PC-F1 | `ssh -l admin 10.30.99.2` | **Gagal** (`access-class` VTY + ACL) |

---

## 15. Log Limitasi PT

Catat setiap item ini sebagai *implemented*, *unsupported (+fallback)*, atau *limitation*.

| Item | Lokasi | Yang dicatat |
|---|---|---|
| SDM template `dual-ipv4-and-ipv6` | CORE-SW1/2 | Wajib untuk IPv6. Diterima di CORE-SW1 dan CORE-SW2 |
| `ipv6 access-list`, `ipv6 traffic-filter` | CORE-SW1/2 VLAN 10/20 | Belum diuji dengan SDM dual (Blok P-6). Jika tidak diterima, FR-22 jadi limitasi (V13) |
| `ipv6 unicast-routing`, alamat SVI, RA suppress | CORE-SW1/2 | Diterima di CORE-SW2. Di CORE-SW1 `ipv6 unicast-routing` diterima, alamat SVI menunggu pengujian |
| `ipv6 dhcp pool`, `ipv6 nd prefix ... no-autoconfig` | CORE-SW2 VLAN 20 | **Ditolak** walau SDM dual. VLAN 20 memakai SLAAC sebagai fallback. Catat limitasi V5, jangan klaim DHCPv6 aktif. Dicatat "ditolak" sampai `ipv6 dhcp ?` dan `ipv6 nd ?` menunjukkan tanpa `pool` dan `prefix`, lalu diubah jadi "tidak didukung di image PT" |
| Klien IPv6 (SLAAC) | PC-F1, PC-F2 | Menunggu pengujian |
| IPv6 tanpa HSRP | CORE-SW1/2 | VLAN 10 bergantung ke CORE-SW1, VLAN 20 ke CORE-SW2. Tidak ada failover IPv6. Catat di SPOF register |
| `ip dhcp snooping`, `no ip dhcp snooping information option` | ACC-* | Jika tidak didukung, FR-11 jadi limitasi |
| DAI / IP Source Guard | ACC-* | Bukan baseline; catat jika PT tidak punya |
| LACP / HSRP / routed port di 3560 | CORE-SW1/2 | Catat hasil V1, V2. Po1 harus dibuat sebelum port anggota. Kalau tetap `SD`, fallback `channel-group 1 mode on` di kedua core dan catat bahwa itu bukan LACP (bagian 17, T1) |
| NAT overload | EDGE-R1 | Jika gagal, pakai route fallback di ISP-R1 dan catat (V12) |
| HTTPS | WEB-SRV | Simulasi saja, jangan klaim TLS |
| Exclusion list DHCP | DHCP-DNS-SRV | Pakai metode Start IP `.21`; terdokumentasi |
| WLC / LAP join / VLAN tagging | WLC | Catat hasil V4, V7, V8. WPA2-Enterprise hanya rekomendasi produksi |
| `standby` group number | CORE-SW1/2 | HSRP v1 (grup 0–255), VLAN ID dipakai sebagai nomor grup |
| `switchport trunk encapsulation` di 2960 | ACC-* | Tidak tersedia, hanya 802.1Q. Ini normal |

---

## 16. Urutan Build (Fase A–I)

| Fase | Isi | Backup file |
|---|---|---|
| **A. Physical** | Pasang semua kabel (lihat tabel kabel di bagian 3), pastikan uplink access switch di Gi0/1 dan Gi0/2, dan tidak ada port err-disabled | `v1.2-A-physical.pkt` |
| **B. Base** | Blok S (SDM + `reload`, hanya CORE-SW1/2), lalu Blok A / A-R di semua IOS device, IP management | `B-base.pkt` |
| **C. Layer 2** | Kedua core dan semua access switch dipaste sebelum dinilai: VLAN, trunk, LACP Po1 (Po1 dibuat dulu), Rapid PVST+, STP root, PortFast/BPDU Guard, Root Guard, DHCP snooping, port-security | `C-l2.pkt` |
| **D. Layer 3** | SVI, HSRP, `ip helper-address`, routed port F0/24, VLAN 100 | `D-l3.pkt` |
| **E. External** | Default route core, EDGE return route, PAT, ISP-R1, INET-SRV | `E-external.pkt` |
| **F. Services** | Pool DHCP dan DNS Server-PT, WEB-SRV, pool `MGMT_AP` | `F-services.pkt` |
| **G. IPv6** | Pastikan SDM dual di kedua core, lalu bagian 5.4 dan 6.4 | `G-ipv6.pkt` |
| **H. Wireless** | WLC, LAP, SSID, laptop wireless | `H-wlan.pkt` |
| **I. Policy** | Blok P di kedua core (Blok P-6 opsional), Blok V di semua device, lalu test matrix dan fault injection FLT-01…FLT-06 | `I-final.pkt` |

> **Jangan pasang ACL (Fase I) sebelum konektivitas dan layanan lulus.** Kalau tidak, kegagalan sulit dipisahkan antara masalah jaringan dan masalah policy.

---

## 17. Troubleshooting

Tiga gejala di bawah ini biasanya muncul bersamaan dan saling memicu. Perbaiki **berurutan**: T1, lalu T2, lalu T3.

### T1. `Po1(SD)` dan Gi0/1–2 berstatus `s` (suspended)

`show etherchannel summary` seharusnya menampilkan `Po1(SU)` dengan Gi0/1 dan Gi0/2 berstatus `(P)`. Status `SD` berarti Po1 down dan port anggotanya di-suspend.

Cek dulu, berurutan:

1. **Kedua core sudah dipaste** dan kabel cocok dengan tabel kabel (Gi0/1 ke Gi0/1, Gi0/2 ke Gi0/2). Po1 tidak akan naik kalau sisi lawan belum dikonfigurasi.
2. **Konfigurasi identik** di Po1 dan port fisik, serta identik antar kedua core. Bandingkan `show running-config interface Port-channel1` dan `show running-config interface GigabitEthernet0/1`. Encapsulation, mode, native VLAN (999), dan allowed VLAN (`10-99,100`) harus sama persis.
3. **Urutan konfigurasi.** Blok LACP sekarang membuat `Port-channel1` lebih dulu, lalu port anggota (dalam keadaan `shutdown`), lalu `channel-group 1 mode active` dan `no shutdown`. Kalau Po1 sudah terlanjur `SD` dengan urutan lama, jalankan reset di bawah.

Reset di **CORE-SW1 dan CORE-SW2** (isi `description` port anggota tidak ikut diulang, tidak masalah):

```text
enable
configure terminal

interface range GigabitEthernet0/1 - 2
 shutdown
 no channel-group 1
exit
no interface Port-channel1

interface Port-channel1
 description Core-to-Core EtherChannel (carries VLAN 100)
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10-99,100
 switchport nonegotiate
exit

interface range GigabitEthernet0/1 - 2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10-99,100
 switchport nonegotiate
 channel-group 1 mode active
 no shutdown
exit
end
```

> Jangan tambahkan `no switchport` pada port anggota. Perintah itu menjadikannya routed port, sehingga semua perintah `switchport` di atasnya ditolak.

Kalau `no interface Port-channel1` ditolak, lewati barisnya. Kalau Po1 masih `SD` setelah reset dan kabel sudah benar, pakai fallback `channel-group 1 mode on` di **kedua** core (lihat tabel limitasi) dan catat bahwa itu bukan LACP.

### T2. `%CDP-4-NATIVE_VLAN_MISMATCH` pada F0/1 sampai F0/5

Contoh log: `Native VLAN mismatch discovered on FastEthernet0/5 (999), with Switch GigabitEthernet0/1 (1)`. Artinya sisi core memakai native VLAN 999, sedangkan perangkat di seberang memakai native VLAN 1 (bawaan, belum dikonfigurasi). Dua kemungkinan penyebab:

1. **Access switch belum dipaste.** Paste ACC-F1, ACC-F2, ACC-F3, ACC-F4, dan ACC-SHARED lengkap (Blok A + konfigurasi uplink). Setelah itu `show interfaces trunk` di access switch harus menampilkan native VLAN **999** di Gi0/1 dan Gi0/2.
2. **Salah colok.** Lihat `show cdp neighbors` di core. Kalau tetangganya muncul sebagai `Fas 0/x` dan bukan `Gig 0/1` atau `Gig 0/2`, pindahkan kabel sesuai tabel kabel.

### T3. Root Guard `root-inconsistent` dan HSRP flapping

Ini biasanya **akibat** T1 dan T2, bukan masalah terpisah. Access switch yang belum dikonfigurasi dan jalur core-ke-core yang putus membuat STP tidak stabil. Root Guard di F0/1–F0/5 bisa memblokir port, dan paket hello HSRP antar-core terganggu sehingga status Active/Standby berganti-ganti.

1. Selesaikan T1 dan T2 dulu.
2. Cek port yang diblokir:

   ```text
   show spanning-tree inconsistentports
   ```

3. Root Guard biasanya pulih sendiri setelah BPDU yang memicu berhenti. Kalau port masih `root-inconsistent` setelah T1 dan T2 selesai, bounce di **CORE-SW1 dan CORE-SW2**:

   ```text
   configure terminal
   interface range FastEthernet0/1 - 5
    shutdown
    no shutdown
   exit
   end
   ```

4. Tunggu sekitar 30–50 detik untuk konvergensi STP. Pastikan tidak ada lagi log Root Guard, lalu `show standby brief` harus stabil: satu Active dan satu Standby per VLAN sesuai tabel HSRP.

**Urutan pulih ringkas:** kabel sesuai tabel → kedua core (Po1 `SU`) → semua access switch dipaste (native 999 di kedua sisi, tanpa log mismatch) → bounce F0/1–5 hanya jika perlu → `show standby brief` stabil.

---

*Akhir dokumen — 3TIMA Campus Network Device Configuration Playbook, baseline v1.2, revisi 5.*
