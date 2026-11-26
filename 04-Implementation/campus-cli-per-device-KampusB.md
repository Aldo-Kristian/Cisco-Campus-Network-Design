# 3TIMA Campus Network — Full CLI Configuration per Device (Kampus B)

**Copy-paste ready · Cisco Packet Tracer · Baseline v1.2 · fokus CLI saja**

| Item | Nilai |
|---|---|
| Project | SRWE Final Project — Class A |
| Tanggal | 26 November 2026 |
| Model PT | CORE-SW1-B/CORE-SW2-B = **3560-24PS** · ACC-* = **2960-24TT** · EDGE-R1-B/ISP-R1-B = **2911** |
| Revisi | 8-B (Kampus B) — replika Kampus A revisi 8 dengan subnet `10.31.x.x`, IPv6 `2001:DB8:3001::/48`, hostname berakhiran `-B`, ISP sendiri (`ISP-R1-B`) yang tersambung ke ISP-R1 Kampus A lewat `203.0.113.8/30`, dan bagian 14 (inter-campus). Revisi 8 — **Blok 2B (baru, CORE-SW1-B dan CORE-SW2-B): delta IPv6 khusus VLAN 30, 40, 50, 60** (SVI SLAAC + `V6_CLIENT_IN` inbound) sebagai blok paste terpisah, lengkap dengan perintah verifikasi dan status yang diharapkan. Isi baris sama dengan ekspansi di Blok 2 dan Blok 3; VLAN 10/20 dan VLAN 70, 80, 90, 99 tidak disentuh. Status VLAN 30–60 tetap **Planned** sampai ada bukti klien. Revisi 7 — **ACC-SHARED-B F0/2 (WLC 3504): native VLAN 99** (sebelumnya 999). **CORE-SW2-B pool `MGMT_AP`: `option 150`** (sebelumnya `option 43`). **IPv6 SLAAC diperluas ke VLAN 30, 40, 50, 60 (Planned, belum diterapkan)** di Blok 2 dan Blok 3 kedua core. Revisi 6: Blok 0 (SDM `dual-ipv4-and-ipv6`) untuk CORE-SW1-B/CORE-SW2-B. **VLAN 10 dan 20 pakai SLAAC murni.** DHCPv6 stateful/stateless tidak mungkin: `ipv6 dhcp pool`, `ipv6 nd prefix ... no-autoconfig`, dan `ipv6 dhcp relay destination` ditolak (limitasi V5). **Blok 3 (IPv6 ACL) berhasil dan terpasang** di kedua core, jadi filtering IPv6 aktif (V13 / FR-22 lulus). Revisi 5: Perbaikan EtherChannel (Port-channel dibuat dulu, member `shutdown` dulu), tabel kabel, dan troubleshooting Po1 `SD` / native VLAN mismatch / Root Guard / HSRP flapping (bagian 13) |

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
> IPv6 VLAN 30, 40, 50, 60 di Kampus B memakai SLAAC dengan pola RA yang sama seperti Kampus A. Bagian inter-campus (link ISP ↔ ISP, patch ISP-R1 Kampus A, verifikasi) ada di **bagian 14**. Tidak ada akses privat `10.30.x.x` ↔ `10.31.x.x`: yang disambungkan hanya jalur internet.
>
> **Peringatan status.** Semua catatan "berhasil", "validated", "lulus", dan "diterima" di dokumen ini adalah hasil uji **Kampus A**. Di Kampus B semuanya belum diuji. Jangan klaim V13 / FR-22 lulus untuk Kampus B sebelum kamu menyimpan bukti baru dari perangkat Kampus B.

## Cara Pakai

1. Klik device, buka tab **CLI**, tekan Enter.
2. **Khusus CORE-SW1-B dan CORE-SW2-B:** jalankan **Blok 0 (SDM template)** dulu, lalu `reload`. Cukup sekali per switch, dan wajib sebelum Blok 2 (IPv6).
3. Paste **seluruh blok** device itu (dari `enable` sampai `write memory`). Kalau PT memotong paste yang panjang, paste per bagian. Tiap bagian dipisah komentar `! =====` dan selalu berakhir di mode global config.
4. Jalankan perintah verifikasi di bagian 10.
5. Kalau muncul `Po1(SD)`, log `NATIVE_VLAN_MISMATCH`, port `root-inconsistent`, atau HSRP flapping, lihat bagian 13.

Semua perintah global (`errdisable recovery`, `ip dhcp snooping`, `ip route`, `spanning-tree vlan ... root ...`, ACL) sudah ada di **global config**. Setiap sub-mode ditutup dengan `exit`.

IPv6 dipisah ke Blok 2 supaya konektivitas IPv4 bisa diuji lebih dulu.

| # | Device | Model | Bagian |
|---:|---|---|---|
| 1 | CORE-SW1-B | 3560-24PS | [1](#1-core-sw1-b) |
| 2 | CORE-SW2-B | 3560-24PS | [2](#2-core-sw2-b) |
| 3 | ACC-F1-B | 2960-24TT | [3](#3-acc-f1-b) |
| 4 | ACC-F2-B | 2960-24TT | [4](#4-acc-f2-b) |
| 5 | ACC-F3-B | 2960-24TT | [5](#5-acc-f3-b) |
| 6 | ACC-F4-B | 2960-24TT | [6](#6-acc-f4-b) |
| 7 | ACC-SHARED-B | 2960-24TT | [7](#7-acc-shared-b) |
| 8 | EDGE-R1-B | 2911 | [8](#8-edge-r1-b) |
| 9 | ISP-R1-B | 2911 | [9](#9-isp-r1-b) |

Urutan paste yang disarankan: **ISP-R1-B → EDGE-R1-B → CORE-SW1-B (Blok 0 + reload, Blok 1) → CORE-SW2-B (Blok 0 + reload, Blok 1) → ACC-F1-B…ACC-F4-B → ACC-SHARED-B → Blok 2 (IPv6) di kedua core**. Pastikan semua kabel sudah terpasang dulu dan **cocok dengan tabel kabel** di bawah. Po1, Root Guard, dan HSRP baru bisa dinilai setelah **kedua core dan kelima access switch** dipaste. Access switch 2960 tidak butuh Blok 0 karena tidak menjalankan IPv6 routing.

Device GUI-only (Server-PT, WLC 3504, AP 3702i, PC, Laptop) tidak punya CLI konfigurasi, jadi tidak dimasukkan di file ini.

## Catatan Sebelum Paste

- Password lab `class` hanya untuk latihan. Jangan dipakai di jaringan sungguhan.
- **Asumsi ACL:** `ACL_FACULTY_IN`, `ACL_ADMIN_IN`, dan `ACL_CORP_IN` memuat `deny ip` antar-segmen client setelah baris `permit icmp`. Efeknya antar-VLAN client hanya ICMP yang lolos, sementara internet tetap lewat `permit ip any any` terakhir. Ini mengikuti policy matrix "ICMP only" antar-VLAN client. Kalau matrix proyekmu mengizinkan semua trafik antar-VLAN client, hapus baris `deny ip any 10.31.x.0 ...` itu dari ketiga ACL di **kedua core**. Isi ACL harus tetap identik di CORE-SW1-B dan CORE-SW2-B.
- ACL dan `access-class` VTY ikut terpasang di paste ini. Kalau konektivitas bermasalah dan kamu perlu mengisolasi penyebabnya, lihat bagian 12 untuk melepas policy sementara.
- **SDM template (Blok 0).** 3560-24PS di PT memakai template `desktop default` secara bawaan, yang tidak mengalokasikan sumber daya IPv6. Ganti ke `dual-ipv4-and-ipv6 default` lalu `reload` sebelum Blok 2.
- **IPv6 ACL ada di Blok 3 tiap core (validated).** Setelah SDM diganti ke `dual-ipv4-and-ipv6`, `ipv6 access-list` dan `ipv6 traffic-filter` **diterima** di CORE-SW1-B dan CORE-SW2-B, dan filter terpasang inbound di SVI VLAN 10 dan 20. V13 / FR-22 **lulus**. Blok 3 diperluas ke VLAN 30–60 (**Planned**, harus dibuktikan ulang setelah diterapkan). Jalankan Blok 3 hanya setelah Blok 2 berhasil, dan paste isi identik di kedua core.
- **IPv6 ada di Blok 2** tiap core. Paste setelah Blok 0 (+ reload) dan Blok 1 selesai, dan konektivitas IPv4 lulus.
- Fitur yang tidak didukung PT dicatat sebagai limitasi. Fallback ada di bagian 11.

### Tabel kabel (wajib cocok)

Salah colok adalah penyebab umum log `NATIVE_VLAN_MISMATCH` dan port `root-inconsistent`. Uplink access switch **harus** masuk ke port **GigabitEthernet** (Gi0/1 ke CORE-SW1-B, Gi0/2 ke CORE-SW2-B). Port FastEthernet access switch adalah port endpoint (access VLAN, PortFast, BPDU Guard), jadi kalau uplink tercolok ke sana, port bisa err-disabled.

| Dari | Port | Ke | Port |
|---|---|---|---|
| CORE-SW1-B | Gi0/1 | CORE-SW2-B | Gi0/1 |
| CORE-SW1-B | Gi0/2 | CORE-SW2-B | Gi0/2 |
| CORE-SW1-B | F0/1 | ACC-F1-B | **Gi0/1** |
| CORE-SW1-B | F0/2 | ACC-F2-B | **Gi0/1** |
| CORE-SW1-B | F0/3 | ACC-F3-B | **Gi0/1** |
| CORE-SW1-B | F0/4 | ACC-F4-B | **Gi0/1** |
| CORE-SW1-B | F0/5 | ACC-SHARED-B | **Gi0/1** |
| CORE-SW2-B | F0/1 | ACC-F1-B | **Gi0/2** |
| CORE-SW2-B | F0/2 | ACC-F2-B | **Gi0/2** |
| CORE-SW2-B | F0/3 | ACC-F3-B | **Gi0/2** |
| CORE-SW2-B | F0/4 | ACC-F4-B | **Gi0/2** |
| CORE-SW2-B | F0/5 | ACC-SHARED-B | **Gi0/2** |
| CORE-SW1-B | F0/24 | EDGE-R1-B | G0/0 |
| CORE-SW2-B | F0/24 | EDGE-R1-B | G0/1 |
| EDGE-R1-B | G0/2 | ISP-R1-B | G0/0 |
| ISP-R1-B | G0/1 | ISP-R1 (Kampus A) | G0/2 (cross-over) |
| ACC-F1-B / F2-B / F3-B / F4-B | F0/1 | PC-F1 / F2 / F3 / F4 | NIC |
| ACC-SHARED-B | F0/1 | DHCP-DNS-SRV | NIC |
| ACC-SHARED-B | F0/2 | WLC 3504 | trunk (native 99) |
| ACC-SHARED-B | F0/3 / F0/4 | PC-ADMIN / PC-LIB | NIC |
| ACC-SHARED-B | F0/5 / F0/6 | AP-1 / AP-2 | NIC |
| ACC-SHARED-B | F0/7 / F0/8 | WEB-SRV / PC-MGMT | NIC |

Cek cepat di tiap core dengan `show cdp neighbors`: kolom *Local Intrfce* dan *Port ID* harus sama dengan tabel ini.

### Status pengujian IPv6 (per revisi 6)

| Item | Status |
|---|---|
| SDM `dual-ipv4-and-ipv6` di CORE-SW1-B | **Berhasil.** `ipv6 unicast-routing` diterima |
| SDM `dual-ipv4-and-ipv6` di CORE-SW2-B | **Berhasil.** `ipv6 unicast-routing` diterima |
| Alamat IPv6 SVI VLAN 10 dan 20 di CORE-SW2-B | **Berhasil.** `ipv6 address` dan `ipv6 nd ra suppress` diterima |
| Alamat IPv6 SVI VLAN 10 dan 20 di CORE-SW1-B | **Belum diuji ulang** |
| `ipv6 dhcp pool` | **Ditolak** di CORE-SW2-B |
| `ipv6 nd prefix 2001:DB8:3001:20::/64 no-autoconfig` | **Ditolak** di CORE-SW2-B |
| DHCPv6 stateful VLAN 20 | **Tidak dipakai.** Fallback: SLAAC. Catat sebagai limitasi V5 |
| Klien IPv6 (PC-F1 dan PC-F2 dapat alamat otomatis) | **Belum diuji** |
| `ipv6 access-list V6_CLIENT_IN` | **Berhasil** di CORE-SW1-B dan CORE-SW2-B |
| `ipv6 traffic-filter V6_CLIENT_IN in` di SVI VLAN 10 dan 20 | **Berhasil** di kedua core. Filter terpasang inbound |
| `show ipv6 access-list` | **Menampilkan** `V6_CLIENT_IN` beserta hit counter |
| `show ipv6 interface vlan 10` / `vlan 20` | **Menampilkan** `Inbound access list V6_CLIENT_IN` |
| Filtering IPv6 antar-VLAN | **Aktif**: hanya ICMPv6 dan DHCPv6 yang lolos dari klien; trafik IPv6 lain ditolak |
| Alamat IPv6 SVI VLAN 30, 40, 50, 60 di CORE-SW1-B dan CORE-SW2-B | **Planned** — Blok 2B siap paste; belum diuji |
| `ipv6 traffic-filter V6_CLIENT_IN in` di SVI VLAN 30–60 | **Planned** — Blok 2B siap paste; belum diuji |
| Klien IPv6 PC-F3, PC-F4, PC-ADMIN, PC-LIB (SLAAC) | **Planned** — belum diuji |
| Verdict V13 / FR-22 | **Lulus** — IPv6 filtering aktif dan terbukti di kedua core |

---

## 1. CORE-SW1-B

3560-24PS · HSRP active VLAN 10,30,50,70,90 · STP root primary 10,30,50,70,90 · F0/24 ke EDGE-R1-B G0/0

**Blok 0 — SDM template (wajib untuk IPv6, sekali saja, butuh reload)**

Template SDM `desktop default` tidak mengalokasikan sumber daya IPv6, jadi core memakai `dual-ipv4-and-ipv6` sebelum konfigurasi IPv6. Lewati blok ini kalau `show sdm prefer` sudah menampilkan `dual-ipv4-and-ipv6`.

1. Cek template aktif (prompt `#`). Kalau tidak tertulis `dual-ipv4-and-ipv6`, lanjut ke langkah 2. Lihat juga pilihan yang tersedia:

   ```text
   show sdm prefer
   sdm prefer ?
   ```

2. Ubah template dan simpan:

   ```text
   enable
   configure terminal
   sdm prefer dual-ipv4-and-ipv6 default
   end
   write memory
   ```

3. Reload. Ketik `reload`, lalu Enter untuk konfirmasi. Konfigurasi aman karena sudah `write memory` di langkah 2.

   ```text
   reload
   ```

4. Setelah booting, verifikasi. Yang diharapkan: template `dual-ipv4-and-ipv6 default`.

   ```text
   show sdm prefer
   ```

5. Tes cepat bahwa IPv6 routing sekarang diterima (tidak boleh ada `% Invalid input`):

   ```text
   configure terminal
   ipv6 unicast-routing
   end
   ```

Di device baru, lakukan Blok 0 **sebelum** Blok 1 supaya reload tidak mengganggu apa pun. Kalau Blok 1 sudah terpasang dan tersimpan, reload tetap aman.

**Blok 1 — Konfigurasi utama (wajib)**

```text
enable
configure terminal

! ================= BASE =================
hostname CORE-SW1-B
no ip domain-lookup
ip domain-name 3tima.test
service password-encryption
service timestamps debug datetime msec
service timestamps log datetime msec
enable secret class
username admin privilege 15 secret class
banner motd # 3TIMA Campus - Authorized Access Only #
vtp mode transparent
spanning-tree mode rapid-pvst
ip routing

! ================= SSH + LINES =================
crypto key generate rsa general-keys modulus 1024
ip ssh version 2

line con 0
 exec-timeout 5 0
 logging synchronous
 login local
exit
line vty 0 4
 exec-timeout 5 0
 login local
 transport input ssh
exit
line vty 5 15
 exec-timeout 5 0
 login local
 transport input ssh
exit

! ================= VLAN =================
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

! ================= STP ROOT (GLOBAL) =================
spanning-tree vlan 10,30,50,70,90 root primary
spanning-tree vlan 20,40,60,80,99 root secondary

! ================= ACL (GLOBAL) =================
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
exit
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
exit
ip access-list extended ACL_LIBRARY_IN
 permit udp any eq 68 any eq 67
 permit icmp any any echo-reply
 permit icmp any 10.31.60.0 0.0.0.255
 permit udp any host 10.31.70.10 eq 53
 permit tcp any host 10.31.70.12 eq 443
 permit icmp any 10.31.70.0 0.0.0.255
 deny   ip any 10.31.0.0 0.0.255.255
 permit ip any any
exit
ip access-list extended ACL_GUEST_IN
 permit udp any eq 68 any eq 67
 permit icmp any any echo-reply
 permit icmp any 10.31.80.0 0.0.0.255
 permit udp any host 10.31.70.10 eq 53
 permit tcp any host 10.31.70.12 eq 443
 deny   ip any 10.31.0.0 0.0.255.255
 permit ip any any
exit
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
exit
ip access-list extended ACL_MGMT_IN
 permit ip any any
exit
ip access-list standard ACL_VTY_MGMT
 permit host 10.31.99.30
exit

! ================= LACP ETHERCHANNEL (Po1 dulu, baru member) =================
interface Port-channel1
 description Core-to-Core EtherChannel (carries VLAN 100)
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10-99,100
 switchport nonegotiate
exit
interface range GigabitEthernet0/1 - 2
 description LACP member to CORE-SW2-B
 shutdown
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10-99,100
 switchport nonegotiate
 channel-group 1 mode active
 no shutdown
exit

! ================= UPLINK KE ACCESS (Root Guard) =================
interface FastEthernet0/1
 description Trunk to ACC-F1-B G0/1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
exit
interface FastEthernet0/2
 description Trunk to ACC-F2-B G0/1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 20,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
exit
interface FastEthernet0/3
 description Trunk to ACC-F3-B G0/1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 30,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
exit
interface FastEthernet0/4
 description Trunk to ACC-F4-B G0/1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 40,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
exit
interface FastEthernet0/5
 description Trunk to ACC-SHARED-B G0/1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 50,60,70,80,90,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
exit

! ================= UNUSED =================
interface range FastEthernet0/6 - 23
 switchport mode access
 switchport access vlan 998
 shutdown
exit

! ================= ROUTED KE EDGE =================
interface FastEthernet0/24
 description Routed link to EDGE-R1-B G0/0
 no switchport
 ip address 10.31.100.1 255.255.255.252
 no shutdown
exit

! ================= SVI + HSRP + ACL =================
interface Vlan10
 description FACULTY_A - HSRP active
 ip address 10.31.10.2 255.255.255.0
 standby 10 ip 10.31.10.1
 standby 10 priority 110
 standby 10 preempt
 ip helper-address 10.31.70.10
 ip access-group ACL_FACULTY_IN in
 no shutdown
exit
interface Vlan20
 description FACULTY_B - HSRP standby
 ip address 10.31.20.2 255.255.255.0
 standby 20 ip 10.31.20.1
 standby 20 priority 100
 standby 20 preempt
 ip helper-address 10.31.70.10
 ip access-group ACL_FACULTY_IN in
 no shutdown
exit
interface Vlan30
 description FACULTY_C - HSRP active
 ip address 10.31.30.2 255.255.255.0
 standby 30 ip 10.31.30.1
 standby 30 priority 110
 standby 30 preempt
 ip helper-address 10.31.70.10
 ip access-group ACL_FACULTY_IN in
 no shutdown
exit
interface Vlan40
 description FACULTY_D - HSRP standby
 ip address 10.31.40.2 255.255.255.0
 standby 40 ip 10.31.40.1
 standby 40 priority 100
 standby 40 preempt
 ip helper-address 10.31.70.10
 ip access-group ACL_FACULTY_IN in
 no shutdown
exit
interface Vlan50
 description ADMIN - HSRP active
 ip address 10.31.50.2 255.255.255.0
 standby 50 ip 10.31.50.1
 standby 50 priority 110
 standby 50 preempt
 ip helper-address 10.31.70.10
 ip access-group ACL_ADMIN_IN in
 no shutdown
exit
interface Vlan60
 description LIBRARY - HSRP standby
 ip address 10.31.60.2 255.255.255.0
 standby 60 ip 10.31.60.1
 standby 60 priority 100
 standby 60 preempt
 ip helper-address 10.31.70.10
 ip access-group ACL_LIBRARY_IN in
 no shutdown
exit
interface Vlan70
 description SERVER_FARM - HSRP active (no helper)
 ip address 10.31.70.2 255.255.255.0
 standby 70 ip 10.31.70.1
 standby 70 priority 110
 standby 70 preempt
 no shutdown
exit
interface Vlan80
 description GUEST - HSRP standby
 ip address 10.31.80.2 255.255.255.0
 standby 80 ip 10.31.80.1
 standby 80 priority 100
 standby 80 preempt
 ip helper-address 10.31.70.10
 ip access-group ACL_GUEST_IN in
 no shutdown
exit
interface Vlan90
 description WLAN_CORP - HSRP active
 ip address 10.31.90.2 255.255.255.0
 standby 90 ip 10.31.90.1
 standby 90 priority 110
 standby 90 preempt
 ip helper-address 10.31.70.10
 ip access-group ACL_CORP_IN in
 no shutdown
exit
interface Vlan99
 description MANAGEMENT - HSRP standby (no helper)
 ip address 10.31.99.2 255.255.255.0
 standby 99 ip 10.31.99.1
 standby 99 priority 100
 standby 99 preempt
 ip access-group ACL_MGMT_IN in
 no shutdown
exit
interface Vlan100
 description CORE_TRANSIT - floating default next-hop (Po1 only)
 ip address 10.31.100.9 255.255.255.252
 no shutdown
exit

! ================= ROUTES =================
ip route 0.0.0.0 0.0.0.0 10.31.100.2
ip route 0.0.0.0 0.0.0.0 10.31.100.10 10

! ================= VTY ACL APPLY =================
line vty 0 4
 access-class ACL_VTY_MGMT in
exit
line vty 5 15
 access-class ACL_VTY_MGMT in
exit

end
write memory
```

**Blok 2 — IPv6 (paste terpisah setelah Blok 0 + reload dan Blok 1)**

Prasyarat: `show sdm prefer` menampilkan `dual-ipv4-and-ipv6`.

CORE-SW1-B mengirim RA untuk VLAN 10, 30, dan 50 (SLAAC). RA untuk VLAN 20, 40, dan 60 di-suppress. VLAN 30–60 berstatus **Planned**: paste setelah VLAN 10/20 lulus uji.

```text
enable
configure terminal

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

end
write memory
```

> **Status:** `ipv6 unicast-routing` diterima. Alamat IPv6 SVI VLAN 10/20 menunggu pengujian. SVI VLAN 30–60 belum diterapkan (Planned). Cek dengan `show ipv6 interface brief`.

**Blok 3 — IPv6 ACL (validated, pasang di kedua core)**

> **Status: berhasil** di CORE-SW1-B dan CORE-SW2-B. `ipv6 access-list` dan `ipv6 traffic-filter` diterima setelah SDM `dual-ipv4-and-ipv6`. Paste di **kedua core** dengan isi identik. Bukti berhasil berlaku untuk VLAN 10/20. Baris VLAN 30–60 berstatus **Planned** (keputusan parity FR-22) dan harus dibuktikan ulang setelah diterapkan. Kalau memutuskan menunda parity, hapus empat blok `interface Vlan30`–`Vlan60` dan catat penundaan.

```text
enable
configure terminal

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

! ---- Ekspansi VLAN 30/40/50/60 (Planned, pasang hanya jika Blok 2 sudah diperluas) ----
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

> **Verifikasi setelah paste (kedua core):**

```text
show ipv6 access-list
show ipv6 interface vlan 10
show ipv6 interface vlan 20
show ipv6 interface vlan 30
show ipv6 interface vlan 40
show ipv6 interface vlan 50
show ipv6 interface vlan 60
```

> `show ipv6 access-list` harus menampilkan `V6_CLIENT_IN` beserta tiga baris (`permit icmp`, `permit udp eq 546 ... eq 547`, `deny ipv6`). `show ipv6 interface vlan 10` dan `vlan 20` (serta `vlan 30` sampai `vlan 60` setelah ekspansi) harus menampilkan `Inbound access list V6_CLIENT_IN`. Kalau salah satu core tidak menampilkan filter di salah satu SVI, ulangi `ipv6 traffic-filter V6_CLIENT_IN in` di SVI tersebut.
>
> **Efek ACL:** klien hanya diizinkan ICMPv6 (termasuk ND, RS/RA, echo) dan DHCPv6. Trafik IPv6 lain (TCP/UDP ke server, DNS over IPv6) ditolak. Ini konsisten dengan desain: jalur data IPv6 hanya untuk addressing (SLAAC) dan uji reachability, sementara DNS/aplikasi tetap via IPv4. Baris `permit udp any eq 546 any eq 547` tetap dipertahankan sebagai placeholder bila suatu saat DHCPv6 didukung image PT — sekarang tidak terpakai karena relay juga ditolak.
>
> **Bukti V13 / FR-22:** simpan output `show ipv6 access-list` dan `show ipv6 interface vlan 10` / `vlan 20` dari CORE-SW1-B dan CORE-SW2-B sebagai lampiran. Jangan klaim filtering aktif tanpa bukti ini.

**Blok 2B — Delta IPv6 khusus VLAN 30, 40, 50, 60 (CORE-SW1-B, siap paste)**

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

! ---- Blok 2B: SVI IPv6 VLAN 30/40/50/60 (CORE-SW1-B) ----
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

! ---- Blok 2B: ACL V6_CLIENT_IN inbound VLAN 30/40/50/60 ----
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

## 2. CORE-SW2-B

3560-24PS · HSRP active VLAN 20,40,60,80,99 · STP root primary 20,40,60,80,99 · F0/24 ke EDGE-R1-B G0/1 · DHCP lokal `MGMT_AP`

**Blok 0 — SDM template (wajib untuk IPv6, sekali saja, butuh reload)**

Template SDM `desktop default` tidak mengalokasikan sumber daya IPv6, jadi core memakai `dual-ipv4-and-ipv6` sebelum konfigurasi IPv6. Lewati blok ini kalau `show sdm prefer` sudah menampilkan `dual-ipv4-and-ipv6`.

1. Cek template aktif (prompt `#`). Kalau tidak tertulis `dual-ipv4-and-ipv6`, lanjut ke langkah 2. Lihat juga pilihan yang tersedia:

   ```text
   show sdm prefer
   sdm prefer ?
   ```

2. Ubah template dan simpan:

   ```text
   enable
   configure terminal
   sdm prefer dual-ipv4-and-ipv6 default
   end
   write memory
   ```

3. Reload. Ketik `reload`, lalu Enter untuk konfirmasi. Konfigurasi aman karena sudah `write memory` di langkah 2.

   ```text
   reload
   ```

4. Setelah booting, verifikasi. Yang diharapkan: template `dual-ipv4-and-ipv6 default`.

   ```text
   show sdm prefer
   ```

5. Tes cepat bahwa IPv6 routing sekarang diterima (tidak boleh ada `% Invalid input`):

   ```text
   configure terminal
   ipv6 unicast-routing
   end
   ```

Di device baru, lakukan Blok 0 **sebelum** Blok 1 supaya reload tidak mengganggu apa pun. Kalau Blok 1 sudah terpasang dan tersimpan, reload tetap aman.

**Blok 1 — Konfigurasi utama (wajib)**

```text
enable
configure terminal

! ================= BASE =================
hostname CORE-SW2-B
no ip domain-lookup
ip domain-name 3tima.test
service password-encryption
service timestamps debug datetime msec
service timestamps log datetime msec
enable secret class
username admin privilege 15 secret class
banner motd # 3TIMA Campus - Authorized Access Only #
vtp mode transparent
spanning-tree mode rapid-pvst
ip routing

! ================= SSH + LINES =================
crypto key generate rsa general-keys modulus 1024
ip ssh version 2

line con 0
 exec-timeout 5 0
 logging synchronous
 login local
exit
line vty 0 4
 exec-timeout 5 0
 login local
 transport input ssh
exit
line vty 5 15
 exec-timeout 5 0
 login local
 transport input ssh
exit

! ================= VLAN =================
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

! ================= STP ROOT (GLOBAL) =================
spanning-tree vlan 20,40,60,80,99 root primary
spanning-tree vlan 10,30,50,70,90 root secondary

! ================= DHCP POOL MGMT_AP (GLOBAL) =================
ip dhcp excluded-address 10.31.99.1 10.31.99.99
ip dhcp excluded-address 10.31.99.120 10.31.99.254
ip dhcp pool MGMT_AP
 network 10.31.99.0 255.255.255.0
 default-router 10.31.99.1
 option 150 ip 10.31.99.20
 lease 0 8
exit

! ================= ACL (GLOBAL) =================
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
exit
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
exit
ip access-list extended ACL_LIBRARY_IN
 permit udp any eq 68 any eq 67
 permit icmp any any echo-reply
 permit icmp any 10.31.60.0 0.0.0.255
 permit udp any host 10.31.70.10 eq 53
 permit tcp any host 10.31.70.12 eq 443
 permit icmp any 10.31.70.0 0.0.0.255
 deny   ip any 10.31.0.0 0.0.255.255
 permit ip any any
exit
ip access-list extended ACL_GUEST_IN
 permit udp any eq 68 any eq 67
 permit icmp any any echo-reply
 permit icmp any 10.31.80.0 0.0.0.255
 permit udp any host 10.31.70.10 eq 53
 permit tcp any host 10.31.70.12 eq 443
 deny   ip any 10.31.0.0 0.0.255.255
 permit ip any any
exit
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
exit
ip access-list extended ACL_MGMT_IN
 permit ip any any
exit
ip access-list standard ACL_VTY_MGMT
 permit host 10.31.99.30
exit

! ================= LACP ETHERCHANNEL (Po1 dulu, baru member) =================
interface Port-channel1
 description Core-to-Core EtherChannel (carries VLAN 100)
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10-99,100
 switchport nonegotiate
exit
interface range GigabitEthernet0/1 - 2
 description LACP member to CORE-SW1-B
 shutdown
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10-99,100
 switchport nonegotiate
 channel-group 1 mode active
 no shutdown
exit

! ================= UPLINK KE ACCESS (Root Guard) =================
interface FastEthernet0/1
 description Trunk to ACC-F1-B G0/2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
exit
interface FastEthernet0/2
 description Trunk to ACC-F2-B G0/2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 20,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
exit
interface FastEthernet0/3
 description Trunk to ACC-F3-B G0/2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 30,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
exit
interface FastEthernet0/4
 description Trunk to ACC-F4-B G0/2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 40,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
exit
interface FastEthernet0/5
 description Trunk to ACC-SHARED-B G0/2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 50,60,70,80,90,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
exit

! ================= UNUSED =================
interface range FastEthernet0/6 - 23
 switchport mode access
 switchport access vlan 998
 shutdown
exit

! ================= ROUTED KE EDGE =================
interface FastEthernet0/24
 description Routed link to EDGE-R1-B G0/1
 no switchport
 ip address 10.31.100.5 255.255.255.252
 no shutdown
exit

! ================= SVI + HSRP + ACL =================
interface Vlan10
 description FACULTY_A - HSRP standby
 ip address 10.31.10.3 255.255.255.0
 standby 10 ip 10.31.10.1
 standby 10 priority 100
 standby 10 preempt
 ip helper-address 10.31.70.10
 ip access-group ACL_FACULTY_IN in
 no shutdown
exit
interface Vlan20
 description FACULTY_B - HSRP active
 ip address 10.31.20.3 255.255.255.0
 standby 20 ip 10.31.20.1
 standby 20 priority 110
 standby 20 preempt
 ip helper-address 10.31.70.10
 ip access-group ACL_FACULTY_IN in
 no shutdown
exit
interface Vlan30
 description FACULTY_C - HSRP standby
 ip address 10.31.30.3 255.255.255.0
 standby 30 ip 10.31.30.1
 standby 30 priority 100
 standby 30 preempt
 ip helper-address 10.31.70.10
 ip access-group ACL_FACULTY_IN in
 no shutdown
exit
interface Vlan40
 description FACULTY_D - HSRP active
 ip address 10.31.40.3 255.255.255.0
 standby 40 ip 10.31.40.1
 standby 40 priority 110
 standby 40 preempt
 ip helper-address 10.31.70.10
 ip access-group ACL_FACULTY_IN in
 no shutdown
exit
interface Vlan50
 description ADMIN - HSRP standby
 ip address 10.31.50.3 255.255.255.0
 standby 50 ip 10.31.50.1
 standby 50 priority 100
 standby 50 preempt
 ip helper-address 10.31.70.10
 ip access-group ACL_ADMIN_IN in
 no shutdown
exit
interface Vlan60
 description LIBRARY - HSRP active
 ip address 10.31.60.3 255.255.255.0
 standby 60 ip 10.31.60.1
 standby 60 priority 110
 standby 60 preempt
 ip helper-address 10.31.70.10
 ip access-group ACL_LIBRARY_IN in
 no shutdown
exit
interface Vlan70
 description SERVER_FARM - HSRP standby (no helper)
 ip address 10.31.70.3 255.255.255.0
 standby 70 ip 10.31.70.1
 standby 70 priority 100
 standby 70 preempt
 no shutdown
exit
interface Vlan80
 description GUEST - HSRP active
 ip address 10.31.80.3 255.255.255.0
 standby 80 ip 10.31.80.1
 standby 80 priority 110
 standby 80 preempt
 ip helper-address 10.31.70.10
 ip access-group ACL_GUEST_IN in
 no shutdown
exit
interface Vlan90
 description WLAN_CORP - HSRP standby
 ip address 10.31.90.3 255.255.255.0
 standby 90 ip 10.31.90.1
 standby 90 priority 100
 standby 90 preempt
 ip helper-address 10.31.70.10
 ip access-group ACL_CORP_IN in
 no shutdown
exit
interface Vlan99
 description MANAGEMENT - HSRP active (no helper; local DHCP pool MGMT_AP)
 ip address 10.31.99.3 255.255.255.0
 standby 99 ip 10.31.99.1
 standby 99 priority 110
 standby 99 preempt
 ip access-group ACL_MGMT_IN in
 no shutdown
exit
interface Vlan100
 description CORE_TRANSIT - floating default next-hop (Po1 only)
 ip address 10.31.100.10 255.255.255.252
 no shutdown
exit

! ================= ROUTES =================
ip route 0.0.0.0 0.0.0.0 10.31.100.6
ip route 0.0.0.0 0.0.0.0 10.31.100.9 10

! ================= VTY ACL APPLY =================
line vty 0 4
 access-class ACL_VTY_MGMT in
exit
line vty 5 15
 access-class ACL_VTY_MGMT in
exit

end
write memory
```

**Blok 2 — IPv6 (paste terpisah setelah Blok 0 + reload dan Blok 1)**

Prasyarat: `show sdm prefer` menampilkan `dual-ipv4-and-ipv6`.

CORE-SW2-B mengirim RA untuk VLAN 20, 40, dan 60 (**SLAAC**). RA untuk VLAN 10, 30, dan 50 di-suppress. VLAN 30–60 berstatus **Planned**: paste setelah VLAN 10/20 lulus uji. DHCPv6 stateful tidak dipakai karena `ipv6 dhcp pool` dan `ipv6 nd prefix ... no-autoconfig` ditolak di PT-mu (limitasi V5).

```text
enable
configure terminal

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

end
write memory
```

> Prefix `/64` dari `ipv6 address` otomatis diiklankan RA, jadi VLAN 20 memakai SLAAC tanpa `ipv6 nd prefix` dan tanpa `ipv6 nd managed-config-flag`.
>
> **Catatan desain:** IPv6 tidak memakai HSRP. Klien memakai link-local router pengirim RA. VLAN 10, 30, dan 50 bergantung ke CORE-SW1-B; VLAN 20, 40, dan 60 bergantung ke CORE-SW2-B untuk IPv6. Kalau salah satu core mati, IPv6 di VLAN itu tidak punya failover, sedangkan IPv4 tetap aman karena HSRP. Catat di SPOF register.
>
> **Bukti limitasi V5 (opsional):** jalankan `ipv6 dhcp ?` dan, di `interface Vlan20`, `ipv6 nd ?`. Kalau tidak ada `pool` dan `prefix`, catat "tidak didukung di image PT". Sampai bukti ada, dicatat "ditolak".
>
> **Status:** alamat IPv6 SVI di CORE-SW2-B berhasil. Klien IPv6 menunggu pengujian. SVI VLAN 30–60 belum diterapkan (Planned). Cek `show ipv6 interface brief` dan `show ipv6 interface vlan 20`, lalu uji dari PC-F1 dan PC-F2 (IPv6 Configuration → Automatic).

**Blok 3 — IPv6 ACL (validated, pasang di kedua core)**

> **Status: berhasil** di CORE-SW1-B dan CORE-SW2-B. `ipv6 access-list` dan `ipv6 traffic-filter` diterima setelah SDM `dual-ipv4-and-ipv6`. Paste di **kedua core** dengan isi identik. Bukti berhasil berlaku untuk VLAN 10/20. Baris VLAN 30–60 berstatus **Planned** (keputusan parity FR-22) dan harus dibuktikan ulang setelah diterapkan. Kalau memutuskan menunda parity, hapus empat blok `interface Vlan30`–`Vlan60` dan catat penundaan.

```text
enable
configure terminal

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

! ---- Ekspansi VLAN 30/40/50/60 (Planned, pasang hanya jika Blok 2 sudah diperluas) ----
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

> **Verifikasi setelah paste (kedua core):**

```text
show ipv6 access-list
show ipv6 interface vlan 10
show ipv6 interface vlan 20
show ipv6 interface vlan 30
show ipv6 interface vlan 40
show ipv6 interface vlan 50
show ipv6 interface vlan 60
```

> `show ipv6 access-list` harus menampilkan `V6_CLIENT_IN` beserta tiga baris (`permit icmp`, `permit udp eq 546 ... eq 547`, `deny ipv6`). `show ipv6 interface vlan 10` dan `vlan 20` (serta `vlan 30` sampai `vlan 60` setelah ekspansi) harus menampilkan `Inbound access list V6_CLIENT_IN`. Kalau salah satu core tidak menampilkan filter di salah satu SVI, ulangi `ipv6 traffic-filter V6_CLIENT_IN in` di SVI tersebut.
>
> **Efek ACL:** klien hanya diizinkan ICMPv6 (termasuk ND, RS/RA, echo) dan DHCPv6. Trafik IPv6 lain (TCP/UDP ke server, DNS over IPv6) ditolak. Ini konsisten dengan desain: jalur data IPv6 hanya untuk addressing (SLAAC) dan uji reachability, sementara DNS/aplikasi tetap via IPv4. Baris `permit udp any eq 546 any eq 547` tetap dipertahankan sebagai placeholder bila suatu saat DHCPv6 didukung image PT — sekarang tidak terpakai karena relay juga ditolak.
>
> **Bukti V13 / FR-22:** simpan output `show ipv6 access-list` dan `show ipv6 interface vlan 10` / `vlan 20` dari CORE-SW1-B dan CORE-SW2-B sebagai lampiran. Jangan klaim filtering aktif tanpa bukti ini.

**Blok 2B — Delta IPv6 khusus VLAN 30, 40, 50, 60 (CORE-SW2-B, siap paste)**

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

! ---- Blok 2B: SVI IPv6 VLAN 30/40/50/60 (CORE-SW2-B) ----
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

! ---- Blok 2B: ACL V6_CLIENT_IN inbound VLAN 30/40/50/60 ----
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

## 3. ACC-F1-B

2960-24TT · VLAN 10 · management `10.31.99.10`

```text
enable
configure terminal

! ================= BASE =================
hostname ACC-F1-B
no ip domain-lookup
ip domain-name 3tima.test
service password-encryption
service timestamps debug datetime msec
service timestamps log datetime msec
enable secret class
username admin privilege 15 secret class
banner motd # 3TIMA Campus - Authorized Access Only #
vtp mode transparent
spanning-tree mode rapid-pvst

! ================= SSH + LINES =================
crypto key generate rsa general-keys modulus 1024
ip ssh version 2

line con 0
 exec-timeout 5 0
 logging synchronous
 login local
exit
line vty 0 4
 exec-timeout 5 0
 login local
 transport input ssh
exit
line vty 5 15
 exec-timeout 5 0
 login local
 transport input ssh
exit

! ================= VLAN =================
vlan 10
 name FACULTY_A
vlan 99
 name MANAGEMENT
vlan 998
 name PARKING
vlan 999
 name NATIVE
exit

! ================= GLOBAL L2 SECURITY =================
ip dhcp snooping
ip dhcp snooping vlan 10,20,30,40,50,60,70,80,90,99
no ip dhcp snooping information option
errdisable recovery cause bpduguard
errdisable recovery cause psecure-violation
errdisable recovery interval 300

! ================= MANAGEMENT =================
interface Vlan99
 description MANAGEMENT
 ip address 10.31.99.10 255.255.255.0
 no shutdown
exit
ip default-gateway 10.31.99.1

! ================= UPLINK KE CORE =================
interface range GigabitEthernet0/1 - 2
 description Trunk to CORE-SW1-B / CORE-SW2-B
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10,99
 switchport nonegotiate
 ip dhcp snooping trust
 no shutdown
exit

! ================= PORT ENDPOINT =================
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
exit

! ================= UNUSED =================
interface range FastEthernet0/21 - 24
 switchport mode access
 switchport access vlan 998
 shutdown
exit

! ================= VTY ACL =================
ip access-list standard ACL_VTY_MGMT
 permit host 10.31.99.30
exit
line vty 0 4
 access-class ACL_VTY_MGMT in
exit
line vty 5 15
 access-class ACL_VTY_MGMT in
exit

end
write memory
```

---

## 4. ACC-F2-B

2960-24TT · VLAN 20 · management `10.31.99.11`

```text
enable
configure terminal

! ================= BASE =================
hostname ACC-F2-B
no ip domain-lookup
ip domain-name 3tima.test
service password-encryption
service timestamps debug datetime msec
service timestamps log datetime msec
enable secret class
username admin privilege 15 secret class
banner motd # 3TIMA Campus - Authorized Access Only #
vtp mode transparent
spanning-tree mode rapid-pvst

! ================= SSH + LINES =================
crypto key generate rsa general-keys modulus 1024
ip ssh version 2

line con 0
 exec-timeout 5 0
 logging synchronous
 login local
exit
line vty 0 4
 exec-timeout 5 0
 login local
 transport input ssh
exit
line vty 5 15
 exec-timeout 5 0
 login local
 transport input ssh
exit

! ================= VLAN =================
vlan 20
 name FACULTY_B
vlan 99
 name MANAGEMENT
vlan 998
 name PARKING
vlan 999
 name NATIVE
exit

! ================= GLOBAL L2 SECURITY =================
ip dhcp snooping
ip dhcp snooping vlan 10,20,30,40,50,60,70,80,90,99
no ip dhcp snooping information option
errdisable recovery cause bpduguard
errdisable recovery cause psecure-violation
errdisable recovery interval 300

! ================= MANAGEMENT =================
interface Vlan99
 description MANAGEMENT
 ip address 10.31.99.11 255.255.255.0
 no shutdown
exit
ip default-gateway 10.31.99.1

! ================= UPLINK KE CORE =================
interface range GigabitEthernet0/1 - 2
 description Trunk to CORE-SW1-B / CORE-SW2-B
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 20,99
 switchport nonegotiate
 ip dhcp snooping trust
 no shutdown
exit

! ================= PORT ENDPOINT =================
interface range FastEthernet0/1 - 20
 description Faculty B endpoints
 switchport mode access
 switchport access vlan 20
 switchport nonegotiate
 switchport port-security
 switchport port-security maximum 1
 switchport port-security mac-address sticky
 switchport port-security violation shutdown
 spanning-tree portfast
 spanning-tree bpduguard enable
 ip dhcp snooping limit rate 15
exit

! ================= UNUSED =================
interface range FastEthernet0/21 - 24
 switchport mode access
 switchport access vlan 998
 shutdown
exit

! ================= VTY ACL =================
ip access-list standard ACL_VTY_MGMT
 permit host 10.31.99.30
exit
line vty 0 4
 access-class ACL_VTY_MGMT in
exit
line vty 5 15
 access-class ACL_VTY_MGMT in
exit

end
write memory
```

---

## 5. ACC-F3-B

2960-24TT · VLAN 30 · management `10.31.99.12`

```text
enable
configure terminal

! ================= BASE =================
hostname ACC-F3-B
no ip domain-lookup
ip domain-name 3tima.test
service password-encryption
service timestamps debug datetime msec
service timestamps log datetime msec
enable secret class
username admin privilege 15 secret class
banner motd # 3TIMA Campus - Authorized Access Only #
vtp mode transparent
spanning-tree mode rapid-pvst

! ================= SSH + LINES =================
crypto key generate rsa general-keys modulus 1024
ip ssh version 2

line con 0
 exec-timeout 5 0
 logging synchronous
 login local
exit
line vty 0 4
 exec-timeout 5 0
 login local
 transport input ssh
exit
line vty 5 15
 exec-timeout 5 0
 login local
 transport input ssh
exit

! ================= VLAN =================
vlan 30
 name FACULTY_C
vlan 99
 name MANAGEMENT
vlan 998
 name PARKING
vlan 999
 name NATIVE
exit

! ================= GLOBAL L2 SECURITY =================
ip dhcp snooping
ip dhcp snooping vlan 10,20,30,40,50,60,70,80,90,99
no ip dhcp snooping information option
errdisable recovery cause bpduguard
errdisable recovery cause psecure-violation
errdisable recovery interval 300

! ================= MANAGEMENT =================
interface Vlan99
 description MANAGEMENT
 ip address 10.31.99.12 255.255.255.0
 no shutdown
exit
ip default-gateway 10.31.99.1

! ================= UPLINK KE CORE =================
interface range GigabitEthernet0/1 - 2
 description Trunk to CORE-SW1-B / CORE-SW2-B
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 30,99
 switchport nonegotiate
 ip dhcp snooping trust
 no shutdown
exit

! ================= PORT ENDPOINT =================
interface range FastEthernet0/1 - 20
 description Faculty C endpoints
 switchport mode access
 switchport access vlan 30
 switchport nonegotiate
 switchport port-security
 switchport port-security maximum 1
 switchport port-security mac-address sticky
 switchport port-security violation shutdown
 spanning-tree portfast
 spanning-tree bpduguard enable
 ip dhcp snooping limit rate 15
exit

! ================= UNUSED =================
interface range FastEthernet0/21 - 24
 switchport mode access
 switchport access vlan 998
 shutdown
exit

! ================= VTY ACL =================
ip access-list standard ACL_VTY_MGMT
 permit host 10.31.99.30
exit
line vty 0 4
 access-class ACL_VTY_MGMT in
exit
line vty 5 15
 access-class ACL_VTY_MGMT in
exit

end
write memory
```

---

## 6. ACC-F4-B

2960-24TT · VLAN 40 · management `10.31.99.13`

```text
enable
configure terminal

! ================= BASE =================
hostname ACC-F4-B
no ip domain-lookup
ip domain-name 3tima.test
service password-encryption
service timestamps debug datetime msec
service timestamps log datetime msec
enable secret class
username admin privilege 15 secret class
banner motd # 3TIMA Campus - Authorized Access Only #
vtp mode transparent
spanning-tree mode rapid-pvst

! ================= SSH + LINES =================
crypto key generate rsa general-keys modulus 1024
ip ssh version 2

line con 0
 exec-timeout 5 0
 logging synchronous
 login local
exit
line vty 0 4
 exec-timeout 5 0
 login local
 transport input ssh
exit
line vty 5 15
 exec-timeout 5 0
 login local
 transport input ssh
exit

! ================= VLAN =================
vlan 40
 name FACULTY_D
vlan 99
 name MANAGEMENT
vlan 998
 name PARKING
vlan 999
 name NATIVE
exit

! ================= GLOBAL L2 SECURITY =================
ip dhcp snooping
ip dhcp snooping vlan 10,20,30,40,50,60,70,80,90,99
no ip dhcp snooping information option
errdisable recovery cause bpduguard
errdisable recovery cause psecure-violation
errdisable recovery interval 300

! ================= MANAGEMENT =================
interface Vlan99
 description MANAGEMENT
 ip address 10.31.99.13 255.255.255.0
 no shutdown
exit
ip default-gateway 10.31.99.1

! ================= UPLINK KE CORE =================
interface range GigabitEthernet0/1 - 2
 description Trunk to CORE-SW1-B / CORE-SW2-B
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 40,99
 switchport nonegotiate
 ip dhcp snooping trust
 no shutdown
exit

! ================= PORT ENDPOINT =================
interface range FastEthernet0/1 - 20
 description Faculty D endpoints
 switchport mode access
 switchport access vlan 40
 switchport nonegotiate
 switchport port-security
 switchport port-security maximum 1
 switchport port-security mac-address sticky
 switchport port-security violation shutdown
 spanning-tree portfast
 spanning-tree bpduguard enable
 ip dhcp snooping limit rate 15
exit

! ================= UNUSED =================
interface range FastEthernet0/21 - 24
 switchport mode access
 switchport access vlan 998
 shutdown
exit

! ================= VTY ACL =================
ip access-list standard ACL_VTY_MGMT
 permit host 10.31.99.30
exit
line vty 0 4
 access-class ACL_VTY_MGMT in
exit
line vty 5 15
 access-class ACL_VTY_MGMT in
exit

end
write memory
```

---

## 7. ACC-SHARED-B

2960-24TT · management `10.31.99.14` · F0/1 DHCP-DNS-SRV · F0/2 WLC (trunk) · F0/3 PC-ADMIN · F0/4 PC-LIB · F0/5-6 AP-1/AP-2 · F0/7 WEB-SRV · F0/8 PC-MGMT

```text
enable
configure terminal

! ================= BASE =================
hostname ACC-SHARED-B
no ip domain-lookup
ip domain-name 3tima.test
service password-encryption
service timestamps debug datetime msec
service timestamps log datetime msec
enable secret class
username admin privilege 15 secret class
banner motd # 3TIMA Campus - Authorized Access Only #
vtp mode transparent
spanning-tree mode rapid-pvst

! ================= SSH + LINES =================
crypto key generate rsa general-keys modulus 1024
ip ssh version 2

line con 0
 exec-timeout 5 0
 logging synchronous
 login local
exit
line vty 0 4
 exec-timeout 5 0
 login local
 transport input ssh
exit
line vty 5 15
 exec-timeout 5 0
 login local
 transport input ssh
exit

! ================= VLAN =================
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

! ================= GLOBAL L2 SECURITY =================
ip dhcp snooping
ip dhcp snooping vlan 10,20,30,40,50,60,70,80,90,99
no ip dhcp snooping information option
errdisable recovery cause bpduguard
errdisable recovery cause psecure-violation
errdisable recovery interval 300

! ================= MANAGEMENT =================
interface Vlan99
 description MANAGEMENT
 ip address 10.31.99.14 255.255.255.0
 no shutdown
exit
ip default-gateway 10.31.99.1

! ================= UPLINK KE CORE =================
interface range GigabitEthernet0/1 - 2
 description Trunk to CORE-SW1-B / CORE-SW2-B
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 50,60,70,80,90,99
 switchport nonegotiate
 ip dhcp snooping trust
 no shutdown
exit

! ================= F0/1 DHCP-DNS-SRV (VLAN 70, trusted) =================
interface FastEthernet0/1
 description DHCP-DNS-SRV 10.31.70.10
 switchport mode access
 switchport access vlan 70
 switchport nonegotiate
 spanning-tree portfast
 ip dhcp snooping trust
 no shutdown
exit

! ================= F0/2 WLC 3504 TRUNK =================
! TANPA portfast, TANPA bpduguard, TANPA port-security.
! Wajib trusted supaya DHCP Offer untuk klien wireless lolos.
! Revisi 7: WLC 3504 mengirim management UNTAGGED, jadi native VLAN = 99 (sebelumnya 999).
interface FastEthernet0/2
 description WLC-3504 trunk - native 99, allowed 80,90,99
 switchport mode trunk
 switchport trunk native vlan 99
 switchport trunk allowed vlan 80,90,99
 switchport nonegotiate
 ip dhcp snooping trust
 no shutdown
exit

! ================= F0/3 PC-ADMIN (VLAN 50) =================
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
exit

! ================= F0/4 PC-LIB (VLAN 60) =================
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
exit

! ================= F0/5 AP-1 (AP 3702i, VLAN 99) =================
interface FastEthernet0/5
 description AP-1 AP3702i
 switchport mode access
 switchport access vlan 99
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit

! ================= F0/6 AP-2 (AP 3702i, VLAN 99) =================
interface FastEthernet0/6
 description AP-2 AP3702i
 switchport mode access
 switchport access vlan 99
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit

! ================= F0/7 WEB-SRV (VLAN 70) =================
interface FastEthernet0/7
 description WEB-SRV 10.31.70.12 (HTTPS portal)
 switchport mode access
 switchport access vlan 70
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit

! ================= F0/8 PC-MGMT (VLAN 99) =================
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
exit

! ================= SLOT CADANGAN + UNUSED =================
interface FastEthernet0/9
 description OPS-SRV reserved (10.31.70.13)
 switchport mode access
 switchport access vlan 70
 shutdown
exit
interface range FastEthernet0/10 - 12
 description AP-3 / PC-ADMIN2 / PC-LIB2 reserved
 switchport mode access
 switchport access vlan 998
 shutdown
exit
interface range FastEthernet0/13 - 24
 description Unused
 switchport mode access
 switchport access vlan 998
 shutdown
exit

! ================= VTY ACL =================
ip access-list standard ACL_VTY_MGMT
 permit host 10.31.99.30
exit
line vty 0 4
 access-class ACL_VTY_MGMT in
exit
line vty 5 15
 access-class ACL_VTY_MGMT in
exit

end
write memory
```

---

## 8. EDGE-R1-B

2911 · G0/0 ke CORE-SW1-B · G0/1 ke CORE-SW2-B · G0/2 ke ISP-R1-B · PAT outside di G0/2

```text
enable
configure terminal

! ================= BASE =================
hostname EDGE-R1-B
no ip domain-lookup
ip domain-name 3tima.test
service password-encryption
service timestamps debug datetime msec
service timestamps log datetime msec
enable secret class
username admin privilege 15 secret class
banner motd # 3TIMA Campus - Authorized Access Only #

! ================= SSH + LINES =================
crypto key generate rsa general-keys modulus 1024
ip ssh version 2

line con 0
 exec-timeout 5 0
 logging synchronous
 login local
exit
line vty 0 4
 exec-timeout 5 0
 login local
 transport input ssh
exit
line vty 5 15
 exec-timeout 5 0
 login local
 transport input ssh
exit

! ================= INTERFACE =================
interface GigabitEthernet0/0
 description To CORE-SW1-B F0/24
 ip address 10.31.100.2 255.255.255.252
 ip nat inside
 no shutdown
exit
interface GigabitEthernet0/1
 description To CORE-SW2-B F0/24
 ip address 10.31.100.6 255.255.255.252
 ip nat inside
 no shutdown
exit
interface GigabitEthernet0/2
 description To ISP-R1-B G0/0 (PAT outside)
 ip address 203.0.113.6 255.255.255.252
 ip nat outside
 no shutdown
exit

! ================= NAT / PAT =================
access-list 1 permit 10.31.0.0 0.0.255.255
ip nat inside source list 1 interface GigabitEthernet0/2 overload

! ================= DEFAULT ROUTE KE ISP-R1-B =================
ip route 0.0.0.0 0.0.0.0 203.0.113.5

! ================= RETURN ROUTE UTAMA (AD 1) =================
! Grup HSRP 10,30,50,70,90 -> CORE-SW1-B
ip route 10.31.10.0 255.255.255.0 10.31.100.1
ip route 10.31.30.0 255.255.255.0 10.31.100.1
ip route 10.31.50.0 255.255.255.0 10.31.100.1
ip route 10.31.70.0 255.255.255.0 10.31.100.1
ip route 10.31.90.0 255.255.255.0 10.31.100.1
! Grup HSRP 20,40,60,80,99 -> CORE-SW2-B
ip route 10.31.20.0 255.255.255.0 10.31.100.5
ip route 10.31.40.0 255.255.255.0 10.31.100.5
ip route 10.31.60.0 255.255.255.0 10.31.100.5
ip route 10.31.80.0 255.255.255.0 10.31.100.5
ip route 10.31.99.0 255.255.255.0 10.31.100.5

! ================= RETURN ROUTE FLOATING (AD 5) =================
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

! ================= VTY ACL =================
ip access-list standard ACL_VTY_MGMT
 permit host 10.31.99.30
exit
line vty 0 4
 access-class ACL_VTY_MGMT in
exit
line vty 5 15
 access-class ACL_VTY_MGMT in
exit

end
write memory
```

> **Cakupan floating static:** route cadangan hanya membuktikan pemulihan saat **satu link Core-ke-Edge putus atau satu core mati**. Itu tidak membuktikan EDGE-R1-B atau ISP-R1-B mati bisa dipulihkan. Kalau kedua link Core-ke-Edge putus, default AD 10 di kedua core saling menunjuk dan paket berputar sampai TTL habis. Ini perilaku yang didokumentasikan, bukan fault.

---

## 9. ISP-R1-B

2911 · console-only · G0/0 ke EDGE-R1-B · G0/1 ke ISP-R1 (Kampus A)

```text
enable
configure terminal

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
exit
interface GigabitEthernet0/1
 description To ISP-R1 (Kampus A) G0/2
 ip address 203.0.113.10 255.255.255.252
 no shutdown
exit

! Internet Kampus B: INET-SRV ada di Kampus A
ip route 198.51.100.0 255.255.255.0 203.0.113.9

end
write memory
```

> Tidak ada route ke `10.31.0.0/16` di ISP-R1-B, karena balasan PAT selalu ke `203.0.113.6` (terhubung langsung). Sisi ISP-R1 Kampus A (`Gi0/2` dan route `203.0.113.4/30`) ada di bagian 14.2.

---

## 10. Verifikasi

**Core (CORE-SW1-B dan CORE-SW2-B)**

```text
show etherchannel summary
show cdp neighbors
show standby brief
show ip interface brief
show ip route
show interfaces trunk
show spanning-tree root
show spanning-tree inconsistentports
show ip access-lists
show ip dhcp pool
```

Setelah Blok 0: `show sdm prefer` (harus `dual-ipv4-and-ipv6`).

Setelah Blok 2: `show ipv6 interface brief` dan `show ipv6 interface vlan 20` (dan `vlan 30` sampai `vlan 60` untuk ekspansi, Planned). Setelah Blok 3 (validated, kedua core): `show ipv6 access-list` dan `show ipv6 interface vlan 10` / `vlan 20` (filter terpasang inbound). Simpan output untuk lampiran V13 / FR-22.

Uji klien IPv6 (hanya setelah Blok 2): di PC-F1 (VLAN 10, SLAAC dari CORE-SW1-B) dan PC-F2 (VLAN 20, SLAAC dari CORE-SW2-B) buka **Desktop → IP Configuration → IPv6 Configuration → Automatic**, lalu `ipconfig`. Alamat harus berawalan `2001:DB8:3001:10::` (PC-F1) atau `2001:DB8:3001:20::` (PC-F2). Setelah itu `ping 2001:DB8:3001:20::2` dari PC-F2 (SVI CORE-SW2-B, pengirim RA untuk VLAN 20). Kalau klien tidak dapat alamat otomatis, catat limitasi V5.

**Uji klien IPv6 VLAN 30–60 (Planned, hanya setelah Blok 2 diperluas):** buka **Desktop → IP Configuration → IPv6 Configuration → Automatic**, lalu `ipconfig`. PC-F3 (VLAN 30) harus berawalan `2001:DB8:3001:30::` dan ping `2001:DB8:3001:30::1` (CORE-SW1-B). PC-F4 (VLAN 40) berawalan `2001:DB8:3001:40::` dan ping `2001:DB8:3001:40::2` (CORE-SW2-B). PC-ADMIN (VLAN 50) berawalan `2001:DB8:3001:50::` dan ping `2001:DB8:3001:50::1` (CORE-SW1-B). PC-LIB (VLAN 60) berawalan `2001:DB8:3001:60::` dan ping `2001:DB8:3001:60::2` (CORE-SW2-B). Access switch tidak diubah.

Untuk core, pakai perintah verifikasi dan tabel status yang diharapkan di **Blok 2B** (bagian 1 untuk CORE-SW1-B, bagian 2 untuk CORE-SW2-B).

**Uji efektivitas IPv6 ACL** (opsional, membuktikan filter bekerja):

1. Dari PC-F1, ping `2001:DB8:3001:20::2` → harus reply (ICMPv6 lolos).
2. Dari PC-F1, coba trafik non-ICMP ke `2001:DB8:3001:20::2` (misalnya `telnet 2001:DB8:3001:20::2` di Command Prompt PC) → harus **timeout / unreachable** karena `deny ipv6 any any` menangkap non-ICMP.
3. Di CORE-SW1-B, jalankan `show ipv6 access-list V6_CLIENT_IN` → hit counter baris `deny ipv6 any any` naik, membuktikan filter aktif.

Kalau langkah 2 masih berhasil, filter belum terpasang di SVI sumber klien — ulangi `ipv6 traffic-filter V6_CLIENT_IN in` di SVI VLAN 10 dan 20 (serta VLAN 30–60 setelah ekspansi) kedua core.

Yang diharapkan: Po1 berstatus `SU` dengan Gi0/1 dan Gi0/2 berstatus `P` (bukan `SD` dan `s`). Native VLAN **999** di Po1, F0/1–5 core, dan Gi0/1–2 access switch. `show cdp neighbors` menampilkan uplink di port **Gig** access switch. `show spanning-tree inconsistentports` kosong. Tidak ada log `NATIVE_VLAN_MISMATCH` atau Root Guard. HSRP Active/Standby sesuai tabel VLAN. Default route AD 1 via EDGE dan AD 10 via peer core.

**Access switch (ACC-F1-B…ACC-F4-B, ACC-SHARED-B)**

```text
show vlan brief
show interfaces trunk
show cdp neighbors
show ip dhcp snooping
show ip dhcp snooping binding
show port-security
show errdisable recovery
show spanning-tree summary
```

**EDGE-R1-B dan ISP-R1-B**

```text
show ip interface brief
show ip route
show ip nat translations
show ip nat statistics
```

Yang diharapkan: `Gi0/2` EDGE-R1-B `up/up` dengan `203.0.113.6`, default route `S*` via `203.0.113.5`. Jalankan `show ip nat translations` sambil ping `198.51.100.10` dari klien Kampus B: inside local `10.31.x.x`. Di ISP-R1-B: `S 198.51.100.0/24` via `203.0.113.9`.

**Tes SSH**

Dari **PC-MGMT** (harus berhasil):

```text
ssh -l admin 10.31.99.2
ssh -l admin 10.31.100.2
```

Dari **PC-F1** (harus gagal):

```text
ssh -l admin 10.31.99.2
ssh -l admin 10.31.100.2
```

Kalau tes dari PC-F1 masih berhasil, `access-class` VTY belum aktif di device itu.

---

## 11. Limitasi dan Fallback Fitur

| Fitur | Kondisi | Fallback |
|---|---|---|
| `ipv6 dhcp pool`, `ipv6 nd prefix ... no-autoconfig` | Ditolak di CORE-SW2-B walau SDM sudah dual | VLAN 20 memakai SLAAC. Catat V5 |
| `ipv6 access-list` dan `ipv6 traffic-filter` | **Berhasil** setelah SDM `dual-ipv4-and-ipv6` di CORE-SW1-B dan CORE-SW2-B | Blok 3 sudah validated. Kalau ditolak di device lain, cek `show sdm prefer` dan ulangi Blok 0 + reload |
| `ipv6 unicast-routing` setelah Blok 0 + reload | Image PT tidak mendukung | Lewati semua baris `ipv6` dan catat limitasi |
| `channel-group 1 mode active` | LACP tidak didukung, atau Po1 tetap `SD` setelah reset (bagian 13, T1) | `mode on` di kedua sisi. Catat bahwa itu bukan LACP |
| `ip dhcp snooping ...` | Tidak didukung sebagian 2960 PT | Hapus baris snooping dan catat limitasi |
| `spanning-tree guard root` | Tidak tersedia di beberapa model | Hapus dan catat |
| `errdisable recovery ...` | Tidak tersedia di image 2960 tertentu | Hapus. Pulihkan port manual dengan `shutdown` lalu `no shutdown` |
| `ip nat inside source list 1 ... overload` | NAT tidak didukung | Di ISP-R1-B: `ip route 10.31.0.0 255.255.0.0 203.0.113.6`. Di ISP-R1 Kampus A: `ip route 10.31.0.0 255.255.0.0 203.0.113.10`. Lalu catat |
| `option 150 ip 10.31.99.20` | Tidak didukung | IP statis untuk LAP dan controller address manual |
| `crypto key generate ...` | Meminta ukuran modulus | Ketik `1024` lalu Enter |
| Akses privat antar-kampus | Tidak ada, disengaja: alamat `10.x` kena PAT dan tidak dirutekan di ISP | Ping `10.31.x.x` ↔ `10.30.x.x` gagal. Catat |
| IPv6 antar-kampus | Tidak dirutekan: link `203.0.113.8/30` hanya IPv4 | Uji IPv6 hanya di dalam tiap kampus. Catat |

---

## 12. Melepas Policy Sementara (untuk Troubleshooting)

Jalankan di **kedua core**. Ini hanya melepas ACL dari SVI. Definisi ACL tetap ada.

```text
configure terminal
interface Vlan10
 no ip access-group ACL_FACULTY_IN in
exit
interface Vlan20
 no ip access-group ACL_FACULTY_IN in
exit
interface Vlan30
 no ip access-group ACL_FACULTY_IN in
exit
interface Vlan40
 no ip access-group ACL_FACULTY_IN in
exit
interface Vlan50
 no ip access-group ACL_ADMIN_IN in
exit
interface Vlan60
 no ip access-group ACL_LIBRARY_IN in
exit
interface Vlan80
 no ip access-group ACL_GUEST_IN in
exit
interface Vlan90
 no ip access-group ACL_CORP_IN in
exit
interface Vlan99
 no ip access-group ACL_MGMT_IN in
exit
end
```

Setelah konektivitas lulus, pasang lagi (kedua core):

```text
configure terminal
interface Vlan10
 ip access-group ACL_FACULTY_IN in
exit
interface Vlan20
 ip access-group ACL_FACULTY_IN in
exit
interface Vlan30
 ip access-group ACL_FACULTY_IN in
exit
interface Vlan40
 ip access-group ACL_FACULTY_IN in
exit
interface Vlan50
 ip access-group ACL_ADMIN_IN in
exit
interface Vlan60
 ip access-group ACL_LIBRARY_IN in
exit
interface Vlan80
 ip access-group ACL_GUEST_IN in
exit
interface Vlan90
 ip access-group ACL_CORP_IN in
exit
interface Vlan99
 ip access-group ACL_MGMT_IN in
exit
end
write memory
```

Untuk melepas pembatasan SSH (semua IOS device Kampus B kecuali ISP-R1-B):

```text
configure terminal
line vty 0 4
 no access-class ACL_VTY_MGMT in
exit
line vty 5 15
 no access-class ACL_VTY_MGMT in
exit
end
```

Untuk memasangnya lagi, ganti `no access-class ACL_VTY_MGMT in` dengan `access-class ACL_VTY_MGMT in`.

---

## 13. Troubleshooting: Po1 SD, Native VLAN Mismatch, Root Guard, HSRP Flapping

Tiga gejala di bawah ini biasanya muncul bersamaan dan saling memicu. Perbaiki **berurutan**: T1, lalu T2, lalu T3.

### T1. `Po1(SD)` dan Gi0/1–2 berstatus `s` (suspended)

`show etherchannel summary` seharusnya menampilkan `Po1(SU)` dengan Gi0/1 dan Gi0/2 berstatus `(P)`. Status `SD` berarti Po1 down dan port anggotanya di-suspend.

Cek dulu, berurutan:

1. **Kedua core sudah dipaste** dan kabel cocok dengan tabel kabel (Gi0/1 ke Gi0/1, Gi0/2 ke Gi0/2). Po1 tidak akan naik kalau sisi lawan belum dikonfigurasi.
2. **Konfigurasi identik** di Po1 dan port fisik, serta identik antar kedua core. Bandingkan `show running-config interface Port-channel1` dan `show running-config interface GigabitEthernet0/1`. Encapsulation, mode, native VLAN (999), dan allowed VLAN (`10-99,100`) harus sama persis.
3. **Urutan konfigurasi.** Blok LACP sekarang membuat `Port-channel1` lebih dulu, lalu port anggota (dalam keadaan `shutdown`), lalu `channel-group 1 mode active` dan `no shutdown`. Kalau Po1 sudah terlanjur `SD` dengan urutan lama, jalankan reset di bawah.

Reset di **CORE-SW1-B dan CORE-SW2-B** (isi `description` port anggota tidak ikut diulang, tidak masalah):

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

1. **Access switch belum dipaste.** Paste ACC-F1-B, ACC-F2-B, ACC-F3-B, ACC-F4-B, dan ACC-SHARED-B lengkap (Blok A + konfigurasi uplink). Setelah itu `show interfaces trunk` di access switch harus menampilkan native VLAN **999** di Gi0/1 dan Gi0/2.
2. **Salah colok.** Lihat `show cdp neighbors` di core. Kalau tetangganya muncul sebagai `Fas 0/x` dan bukan `Gig 0/1` atau `Gig 0/2`, pindahkan kabel sesuai tabel kabel.

### T3. Root Guard `root-inconsistent` dan HSRP flapping

Ini biasanya **akibat** T1 dan T2, bukan masalah terpisah. Access switch yang belum dikonfigurasi dan jalur core-ke-core yang putus membuat STP tidak stabil. Root Guard di F0/1–F0/5 bisa memblokir port, dan paket hello HSRP antar-core terganggu sehingga status Active/Standby berganti-ganti.

1. Selesaikan T1 dan T2 dulu.
2. Cek port yang diblokir:

   ```text
   show spanning-tree inconsistentports
   ```

3. Root Guard biasanya pulih sendiri setelah BPDU yang memicu berhenti. Kalau port masih `root-inconsistent` setelah T1 dan T2 selesai, bounce di **CORE-SW1-B dan CORE-SW2-B**:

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

## 14. Inter-Campus Link ke Kampus A (ISP-R1-B ↔ ISP-R1)

Kampus B tersambung ke Kampus A lewat **ISP-R1-B ↔ ISP-R1** (`Gi0/1` di ISP-R1-B, `Gi0/2` di ISP-R1 Kampus A). Kampus B punya ISP-R1-B dan PAT sendiri di EDGE-R1-B (bagian 8 dan bagian 9), jadi tidak ada paste tambahan di sisi B. Internet Kampus B keluar lewat ISP-R1-B lalu ke INET-SRV Kampus A (`198.51.100.10`). Yang perlu ditambah ada di **ISP-R1 Kampus A** (14.2). EDGE-R1 Kampus A tidak disentuh. Kerjakan setelah semua device kampus ini lulus verifikasi.

### 14.1 Parameter link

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

### 14.2 Patch di ISP-R1 Kampus A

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

### 14.3 Verifikasi inter-campus dan internet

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

### 14.4 Jebakan saat menghubungkan dua kampus

1. **NAT di EDGE-R1-B:** `Gi0/0` dan `Gi0/1` harus `ip nat inside`, `Gi0/2` harus `ip nat outside`, dan `access-list 1` harus `10.31.0.0/16`. Tanpa itu trafik Kampus B keluar dengan alamat privat dan tidak ada balasan.
2. **Dua route kunci:** `203.0.113.4/30` di ISP-R1 dan `198.51.100.0/24` di ISP-R1-B. Kalau salah satu hilang, ping dari Kampus B ke `198.51.100.10` timeout walau link `up/up`.
3. **Kabel:** semua link router ke router memakai kabel **cross-over** (copper).
4. **Jangan menyiasati dengan route privat di ISP.** Menambah `10.30.0.0/16` atau `10.31.0.0/16` di ISP membuat ISP merutekan alamat privat dan merusak model "ISP tidak tahu jaringan kampus". Kalau akses privat antar-kampus nanti dibutuhkan, itu desain terpisah (misalnya tunnel EDGE ke EDGE), bukan bagian dokumen ini.
5. **Fallback NAT:** kalau PT menolak `ip nat inside source list 1 ... overload` di EDGE-R1-B, pakai route statis: di ISP-R1-B `ip route 10.31.0.0 255.255.0.0 203.0.113.6`, di ISP-R1 `ip route 10.31.0.0 255.255.0.0 203.0.113.10`. Catat sebagai limitasi V12.
6. **Single point of failure:** internet Kampus B bergantung pada satu link ISP-R1-B ↔ ISP-R1, satu INET-SRV, dan ISP-R1 Kampus A. Catat di SPOF register.
7. **Status uji:** catatan "berhasil", "validated", atau "lulus" di dokumen ini adalah hasil uji Kampus A. Hasil inter-campus **belum diuji** sampai kamu menyimpan bukti ping dan `show ip nat translations`.
8. **Sticky MAC:** kalau topologi Kampus B kamu salin dari file `.pkt` Kampus A (bukan dibangun dari nol), MAC sticky lama masih tersimpan dan PC baru bisa membuat port `err-disabled`. Bersihkan di semua access switch Kampus B dengan `clear port-security sticky` (atau `clear port-security all`) lalu `shutdown` / `no shutdown` pada port yang err-disabled. Kalau PT menolak perintah itu, hapus baris `switchport port-security mac-address sticky <MAC>` dari running-config. Kalau access switch dibangun dari paste dokumen ini, langkah ini tidak diperlukan.

---

*Akhir dokumen — 3TIMA Campus Network Full CLI per Device, baseline v1.2, revisi 8-B (Kampus B).*
