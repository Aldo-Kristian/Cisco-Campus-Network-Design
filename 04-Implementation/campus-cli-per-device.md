# 3TIMA Campus Network — Full CLI Configuration per Device

**Copy-paste ready · Cisco Packet Tracer · Baseline v1.2 · fokus CLI saja**

| Item | Nilai |
|---|---|
| Project | SRWE Final Project — Class A |
| Tanggal | 23 November 2026 |
| Model PT | CORE-SW1/2 = **3560-24PS** · ACC-* = **2960-24TT** · EDGE-R1/ISP-R1 = **2911** |
| Revisi | 3 — Tambah **Blok 0 (SDM `dual-ipv4-and-ipv6`)** untuk CORE-SW1/2. Penolakan perintah IPv6 di 3560-24PS ternyata disebabkan template SDM `desktop default`, bukan fitur yang tidak didukung |

---

## Cara Pakai

1. Klik device, buka tab **CLI**, tekan Enter.
2. **Khusus CORE-SW1 dan CORE-SW2:** jalankan **Blok 0 (SDM template)** dulu, lalu `reload`. Cukup sekali per switch, dan wajib sebelum Blok 2 (IPv6).
3. Paste **seluruh blok** device itu (dari `enable` sampai `write memory`). Kalau PT memotong paste yang panjang, paste per bagian. Tiap bagian dipisah komentar `! =====` dan selalu berakhir di mode global config.
4. Jalankan perintah verifikasi di bagian 10.

Semua perintah global (`errdisable recovery`, `ip dhcp snooping`, `ip route`, `spanning-tree vlan ... root ...`, ACL) sudah ada di **global config**. Setiap sub-mode ditutup dengan `exit`.

> **Aturan darurat:** kalau perintah **pembuka sub-mode** ditolak (contoh: `ipv6 access-list ...`, `ip dhcp pool ...`), `exit` sesudahnya akan membawamu keluar dari config mode, dan semua baris berikutnya dijalankan di mode yang salah. **Berhenti paste**, ketik `end`, lalu `configure terminal` dan lanjutkan dari baris setelah blok yang gagal. Karena itu fitur yang berisiko (IPv6) sengaja dipisah ke Blok 2.

| # | Device | Model | Bagian |
|---:|---|---|---|
| 1 | CORE-SW1 | 3560-24PS | [1](#1-core-sw1) |
| 2 | CORE-SW2 | 3560-24PS | [2](#2-core-sw2) |
| 3 | ACC-F1 | 2960-24TT | [3](#3-acc-f1) |
| 4 | ACC-F2 | 2960-24TT | [4](#4-acc-f2) |
| 5 | ACC-F3 | 2960-24TT | [5](#5-acc-f3) |
| 6 | ACC-F4 | 2960-24TT | [6](#6-acc-f4) |
| 7 | ACC-SHARED | 2960-24TT | [7](#7-acc-shared) |
| 8 | EDGE-R1 | 2911 | [8](#8-edge-r1) |
| 9 | ISP-R1 | 2911 | [9](#9-isp-r1) |

Urutan paste yang disarankan: **ISP-R1 → EDGE-R1 → CORE-SW1 (Blok 0 + reload, Blok 1) → CORE-SW2 (Blok 0 + reload, Blok 1) → ACC-F1…F4 → ACC-SHARED → Blok 2 (IPv6) di kedua core**. Pastikan semua kabel sudah terpasang dulu. Access switch 2960 tidak butuh Blok 0 karena tidak menjalankan IPv6 routing.

Kalau kamu sudah terlanjur paste versi lama dan kena error `ipv6 access-list`, lihat [Pemulihan](#pemulihan-sudah-terlanjur-paste-versi-lama) di bawah.

Device GUI-only (Server-PT, WLC-PT, LAP-PT, PC, Laptop) tidak punya CLI konfigurasi, jadi tidak dimasukkan di file ini.

## Catatan Sebelum Paste

- Password lab `class` hanya untuk latihan. Jangan dipakai di jaringan sungguhan.
- **Asumsi ACL:** `ACL_FACULTY_IN`, `ACL_ADMIN_IN`, dan `ACL_CORP_IN` memuat `deny ip` antar-segmen client setelah baris `permit icmp`. Efeknya antar-VLAN client hanya ICMP yang lolos, sementara internet tetap lewat `permit ip any any` terakhir. Ini mengikuti policy matrix "ICMP only" antar-VLAN client. Kalau matrix proyekmu mengizinkan semua trafik antar-VLAN client, hapus baris `deny ip any 10.30.x.0 ...` itu dari ketiga ACL di **kedua core**. Isi ACL harus tetap identik di CORE-SW1 dan CORE-SW2.
- ACL dan `access-class` VTY ikut terpasang di paste ini. Kalau konektivitas bermasalah dan kamu perlu mengisolasi penyebabnya, lihat bagian 12 untuk melepas policy sementara.
- **SDM template (Blok 0).** 3560-24PS di PT memakai template `desktop default` secara bawaan, dan template itu menolak konfigurasi IPv6. Ganti ke `dual-ipv4-and-ipv6 default` lalu `reload`. Tanpa ini Blok 2 pasti gagal.
- **IPv6 ACL tidak ada di Blok 1.** `ipv6 access-list` ditolak saat template masih `desktop default`. Itu **belum diuji ulang** setelah SDM diganti. Uji lewat Blok 3 (opsional). Sebelum lulus, jangan klaim IPv6 filtering aktif (limitasi V13 / FR-22).
- **IPv6 ada di Blok 2** tiap core. Paste setelah Blok 0 (+ reload) dan Blok 1 selesai, dan konektivitas IPv4 lulus.
- Perintah lain yang ditolak PT biasanya berarti fiturnya tidak didukung di versimu. Lihat bagian 11 untuk fallback, dan catat sebagai limitasi.

### Status pengujian IPv6 (per revisi 3)

| Item | Status |
|---|---|
| SDM `dual-ipv4-and-ipv6` di CORE-SW1 | **Berhasil.** `ipv6 unicast-routing` diterima |
| SDM `dual-ipv4-and-ipv6` di CORE-SW2 | **Belum.** Jalankan Blok 0 di bagian 2 |
| Alamat IPv6 SVI VLAN 10 dan 20 (Blok 2) | **Belum diuji ulang** |
| DHCPv6 VLAN 20 (pool `V20_DHCPV6` di CORE-SW2) | **Belum diuji ulang** |
| `ipv6 access-list` / `ipv6 traffic-filter` (Blok 3) | Ditolak saat `desktop default`. **Belum diuji ulang** dengan template dual |

---

## Pemulihan (sudah terlanjur paste versi lama)

**Penyebab error `ipv6 access-list`:** CORE-SW1 masih memakai template SDM `desktop default`, yang menolak konfigurasi IPv6 (lihat Blok 0 di bagian 1). Karena baris pembukanya ditolak, `exit` sesudahnya mengeluarkanmu dari config mode, sehingga `ip access-list standard ...` dan semua baris sesudahnya dijalankan di mode exec dan **tidak ada yang terpasang**. Bagian sebelum IPv6 ACL (base, VLAN, STP, lima ACL IPv4) kemungkinan besar sudah masuk.

**Opsi A — reset bersih (paling aman, disarankan):**

```text
enable
erase startup-config
```

Tekan Enter untuk konfirmasi, lalu:

```text
reload
```

Kalau ditanya *Save?* jawab `no`, lalu Enter untuk konfirmasi reload. Setelah booting, jalankan `show sdm prefer`. Kalau yang tampil bukan `dual-ipv4-and-ipv6`, jalankan **Blok 0** dulu (lalu `reload` lagi). Sesudah itu paste **Blok 1** device itu dari bagian 1 atau 2.

**Opsi B — lanjutkan dari titik gagal (khusus CORE-SW1):**

1. Cek dulu bagian awal sudah masuk. `show ip access-lists` harus menampilkan 6 ACL: `ACL_FACULTY_IN`, `ACL_ADMIN_IN`, `ACL_LIBRARY_IN`, `ACL_GUEST_IN`, `ACL_CORP_IN`, `ACL_MGMT_IN`. Kalau tidak lengkap, pakai Opsi A.
2. Paste blok di bawah ini. Ini lanjutan Blok 1 mulai dari VTY ACL sampai akhir, **tanpa** `crypto key generate` (kalau diulang, IOS bertanya yes/no dan menelan baris berikutnya).

```text
enable
configure terminal

ip access-list standard ACL_VTY_MGMT
 permit host 10.30.99.30
exit

! ================= LACP ETHERCHANNEL + UPLINK KE ACCESS =================
interface range GigabitEthernet0/1 - 2
 description LACP member to CORE-SW2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10-99,100
 switchport nonegotiate
 channel-group 1 mode active
 no shutdown
exit
interface Port-channel1
 description Core-to-Core EtherChannel (carries VLAN 100)
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10-99,100
 switchport nonegotiate
exit
interface FastEthernet0/1
 description Trunk to ACC-F1 G0/1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
exit
interface FastEthernet0/2
 description Trunk to ACC-F2 G0/1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 20,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
exit
interface FastEthernet0/3
 description Trunk to ACC-F3 G0/1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 30,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
exit
interface FastEthernet0/4
 description Trunk to ACC-F4 G0/1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 40,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
exit
interface FastEthernet0/5
 description Trunk to ACC-SHARED G0/1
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
 description Routed link to EDGE-R1 G0/0
 no switchport
 ip address 10.30.100.1 255.255.255.252
 no shutdown
exit

! ================= SVI + HSRP + ACL =================
interface Vlan10
 description FACULTY_A - HSRP active
 ip address 10.30.10.2 255.255.255.0
 standby 10 ip 10.30.10.1
 standby 10 priority 110
 standby 10 preempt
 ip helper-address 10.30.70.10
 ip access-group ACL_FACULTY_IN in
 no shutdown
exit
interface Vlan20
 description FACULTY_B - HSRP standby
 ip address 10.30.20.2 255.255.255.0
 standby 20 ip 10.30.20.1
 standby 20 priority 100
 standby 20 preempt
 ip helper-address 10.30.70.10
 ip access-group ACL_FACULTY_IN in
 no shutdown
exit
interface Vlan30
 description FACULTY_C - HSRP active
 ip address 10.30.30.2 255.255.255.0
 standby 30 ip 10.30.30.1
 standby 30 priority 110
 standby 30 preempt
 ip helper-address 10.30.70.10
 ip access-group ACL_FACULTY_IN in
 no shutdown
exit
interface Vlan40
 description FACULTY_D - HSRP standby
 ip address 10.30.40.2 255.255.255.0
 standby 40 ip 10.30.40.1
 standby 40 priority 100
 standby 40 preempt
 ip helper-address 10.30.70.10
 ip access-group ACL_FACULTY_IN in
 no shutdown
exit
interface Vlan50
 description ADMIN - HSRP active
 ip address 10.30.50.2 255.255.255.0
 standby 50 ip 10.30.50.1
 standby 50 priority 110
 standby 50 preempt
 ip helper-address 10.30.70.10
 ip access-group ACL_ADMIN_IN in
 no shutdown
exit
interface Vlan60
 description LIBRARY - HSRP standby
 ip address 10.30.60.2 255.255.255.0
 standby 60 ip 10.30.60.1
 standby 60 priority 100
 standby 60 preempt
 ip helper-address 10.30.70.10
 ip access-group ACL_LIBRARY_IN in
 no shutdown
exit
interface Vlan70
 description SERVER_FARM - HSRP active (no helper)
 ip address 10.30.70.2 255.255.255.0
 standby 70 ip 10.30.70.1
 standby 70 priority 110
 standby 70 preempt
 no shutdown
exit
interface Vlan80
 description GUEST - HSRP standby
 ip address 10.30.80.2 255.255.255.0
 standby 80 ip 10.30.80.1
 standby 80 priority 100
 standby 80 preempt
 ip helper-address 10.30.70.10
 ip access-group ACL_GUEST_IN in
 no shutdown
exit
interface Vlan90
 description WLAN_CORP - HSRP active
 ip address 10.30.90.2 255.255.255.0
 standby 90 ip 10.30.90.1
 standby 90 priority 110
 standby 90 preempt
 ip helper-address 10.30.70.10
 ip access-group ACL_CORP_IN in
 no shutdown
exit
interface Vlan99
 description MANAGEMENT - HSRP standby (no helper)
 ip address 10.30.99.2 255.255.255.0
 standby 99 ip 10.30.99.1
 standby 99 priority 100
 standby 99 preempt
 ip access-group ACL_MGMT_IN in
 no shutdown
exit
interface Vlan100
 description CORE_TRANSIT - floating default next-hop (Po1 only)
 ip address 10.30.100.9 255.255.255.252
 no shutdown
exit

! ================= ROUTES =================
ip route 0.0.0.0 0.0.0.0 10.30.100.2
ip route 0.0.0.0 0.0.0.0 10.30.100.10 10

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

3. Pastikan SDM sudah `dual-ipv4-and-ipv6` (`show sdm prefer`, Blok 0). Setelah itu lanjut ke Blok 2 (IPv6) di bagian 1.

Kalau CORE-SW2 juga sudah dipaste dengan versi lama, pakai Opsi A.

---

## 1. CORE-SW1

3560-24PS · HSRP active VLAN 10,30,50,70,90 · STP root primary 10,30,50,70,90 · F0/24 ke EDGE-R1 G0/0

**Blok 0 — SDM template (wajib untuk IPv6, sekali saja, butuh reload)**

> **Status CORE-SW1: sudah selesai.** SDM `dual-ipv4-and-ipv6` aktif dan `ipv6 unicast-routing` diterima. Lewati Blok 0 ini kalau `show sdm prefer` sudah benar, dan lanjut ke Blok 2.
>
> **Penyebab:** template SDM `desktop default` tidak mengalokasikan sumber daya untuk IPv6, sehingga perintah `ipv6 ...` ditolak.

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

   Kalau `default` ditolak, pilih varian lain berawalan `dual-ipv4-and-ipv6` dari output `sdm prefer ?`.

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
hostname CORE-SW1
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
exit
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
exit
ip access-list extended ACL_LIBRARY_IN
 permit udp any eq 68 any eq 67
 permit icmp any any echo-reply
 permit icmp any 10.30.60.0 0.0.0.255
 permit udp any host 10.30.70.10 eq 53
 permit tcp any host 10.30.70.12 eq 443
 permit icmp any 10.30.70.0 0.0.0.255
 deny   ip any 10.30.0.0 0.0.255.255
 permit ip any any
exit
ip access-list extended ACL_GUEST_IN
 permit udp any eq 68 any eq 67
 permit icmp any any echo-reply
 permit icmp any 10.30.80.0 0.0.0.255
 permit udp any host 10.30.70.10 eq 53
 permit tcp any host 10.30.70.12 eq 443
 deny   ip any 10.30.0.0 0.0.255.255
 permit ip any any
exit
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
exit
ip access-list extended ACL_MGMT_IN
 permit ip any any
exit
ip access-list standard ACL_VTY_MGMT
 permit host 10.30.99.30
exit

! ================= LACP ETHERCHANNEL + UPLINK KE ACCESS =================
interface range GigabitEthernet0/1 - 2
 description LACP member to CORE-SW2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10-99,100
 switchport nonegotiate
 channel-group 1 mode active
 no shutdown
exit
interface Port-channel1
 description Core-to-Core EtherChannel (carries VLAN 100)
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10-99,100
 switchport nonegotiate
exit
interface FastEthernet0/1
 description Trunk to ACC-F1 G0/1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
exit
interface FastEthernet0/2
 description Trunk to ACC-F2 G0/1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 20,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
exit
interface FastEthernet0/3
 description Trunk to ACC-F3 G0/1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 30,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
exit
interface FastEthernet0/4
 description Trunk to ACC-F4 G0/1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 40,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
exit
interface FastEthernet0/5
 description Trunk to ACC-SHARED G0/1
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
 description Routed link to EDGE-R1 G0/0
 no switchport
 ip address 10.30.100.1 255.255.255.252
 no shutdown
exit

! ================= SVI + HSRP + ACL =================
interface Vlan10
 description FACULTY_A - HSRP active
 ip address 10.30.10.2 255.255.255.0
 standby 10 ip 10.30.10.1
 standby 10 priority 110
 standby 10 preempt
 ip helper-address 10.30.70.10
 ip access-group ACL_FACULTY_IN in
 no shutdown
exit
interface Vlan20
 description FACULTY_B - HSRP standby
 ip address 10.30.20.2 255.255.255.0
 standby 20 ip 10.30.20.1
 standby 20 priority 100
 standby 20 preempt
 ip helper-address 10.30.70.10
 ip access-group ACL_FACULTY_IN in
 no shutdown
exit
interface Vlan30
 description FACULTY_C - HSRP active
 ip address 10.30.30.2 255.255.255.0
 standby 30 ip 10.30.30.1
 standby 30 priority 110
 standby 30 preempt
 ip helper-address 10.30.70.10
 ip access-group ACL_FACULTY_IN in
 no shutdown
exit
interface Vlan40
 description FACULTY_D - HSRP standby
 ip address 10.30.40.2 255.255.255.0
 standby 40 ip 10.30.40.1
 standby 40 priority 100
 standby 40 preempt
 ip helper-address 10.30.70.10
 ip access-group ACL_FACULTY_IN in
 no shutdown
exit
interface Vlan50
 description ADMIN - HSRP active
 ip address 10.30.50.2 255.255.255.0
 standby 50 ip 10.30.50.1
 standby 50 priority 110
 standby 50 preempt
 ip helper-address 10.30.70.10
 ip access-group ACL_ADMIN_IN in
 no shutdown
exit
interface Vlan60
 description LIBRARY - HSRP standby
 ip address 10.30.60.2 255.255.255.0
 standby 60 ip 10.30.60.1
 standby 60 priority 100
 standby 60 preempt
 ip helper-address 10.30.70.10
 ip access-group ACL_LIBRARY_IN in
 no shutdown
exit
interface Vlan70
 description SERVER_FARM - HSRP active (no helper)
 ip address 10.30.70.2 255.255.255.0
 standby 70 ip 10.30.70.1
 standby 70 priority 110
 standby 70 preempt
 no shutdown
exit
interface Vlan80
 description GUEST - HSRP standby
 ip address 10.30.80.2 255.255.255.0
 standby 80 ip 10.30.80.1
 standby 80 priority 100
 standby 80 preempt
 ip helper-address 10.30.70.10
 ip access-group ACL_GUEST_IN in
 no shutdown
exit
interface Vlan90
 description WLAN_CORP - HSRP active
 ip address 10.30.90.2 255.255.255.0
 standby 90 ip 10.30.90.1
 standby 90 priority 110
 standby 90 preempt
 ip helper-address 10.30.70.10
 ip access-group ACL_CORP_IN in
 no shutdown
exit
interface Vlan99
 description MANAGEMENT - HSRP standby (no helper)
 ip address 10.30.99.2 255.255.255.0
 standby 99 ip 10.30.99.1
 standby 99 priority 100
 standby 99 preempt
 ip access-group ACL_MGMT_IN in
 no shutdown
exit
interface Vlan100
 description CORE_TRANSIT - floating default next-hop (Po1 only)
 ip address 10.30.100.9 255.255.255.252
 no shutdown
exit

! ================= ROUTES =================
ip route 0.0.0.0 0.0.0.0 10.30.100.2
ip route 0.0.0.0 0.0.0.0 10.30.100.10 10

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

CORE-SW1 mengirim RA untuk VLAN 10 (SLAAC). RA untuk VLAN 20 di-suppress.

```text
enable
configure terminal

ipv6 unicast-routing

interface Vlan10
 ipv6 address 2001:DB8:3000:10::1/64
exit
interface Vlan20
 ipv6 address 2001:DB8:3000:20::1/64
 ipv6 nd ra suppress
exit

end
write memory
```

> Kalau `ipv6 unicast-routing` ditolak, cek `show sdm prefer` (Blok 0). Kalau `ipv6 nd ra suppress` ditolak, lihat bagian 11.
>
> **Status:** `ipv6 unicast-routing` sudah diterima. Alamat IPv6 SVI VLAN 10/20 **belum diuji ulang**. Setelah paste, cek `show ipv6 interface brief`.

**Blok 3 — IPv6 ACL (opsional, uji ulang setelah SDM)**

Sebelumnya `ipv6 access-list` ditolak karena template `desktop default`. Coba lagi **hanya setelah** Blok 0 dan Blok 2 berhasil. Paste di **kedua core** dengan isi identik.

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

end
write memory
```

> Kalau baris `ipv6 access-list` ditolak, **berhenti paste** dan ketik `end` (lihat aturan darurat di atas). Lalu catat limitasi V13 / FR-22. Kalau hanya `ipv6 traffic-filter` yang ditolak, hapus baris itu dan catat hal yang sama. Jangan klaim IPv6 filtering aktif sebelum `show ipv6 access-list` menampilkan ACL-nya dan `show ipv6 interface vlan 10` menunjukkan filter terpasang.

---

## 2. CORE-SW2

3560-24PS · HSRP active VLAN 20,40,60,80,99 · STP root primary 20,40,60,80,99 · F0/24 ke EDGE-R1 G0/1 · DHCP lokal `MGMT_AP`

**Blok 0 — SDM template (wajib untuk IPv6, sekali saja, butuh reload)**

> **Status CORE-SW2: belum dikerjakan.** Jalankan seluruh langkah di bawah dengan prosedur yang sama seperti CORE-SW1.
>
> **Penyebab:** template SDM `desktop default` tidak mengalokasikan sumber daya untuk IPv6, sehingga perintah `ipv6 ...` ditolak.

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

   Kalau `default` ditolak, pilih varian lain berawalan `dual-ipv4-and-ipv6` dari output `sdm prefer ?`.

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
hostname CORE-SW2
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
ip dhcp excluded-address 10.30.99.1 10.30.99.99
ip dhcp excluded-address 10.30.99.120 10.30.99.254
ip dhcp pool MGMT_AP
 network 10.30.99.0 255.255.255.0
 default-router 10.30.99.1
 option 43 ip 10.30.99.20
 lease 0 8
exit

! ================= ACL (GLOBAL) =================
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
exit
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
exit
ip access-list extended ACL_LIBRARY_IN
 permit udp any eq 68 any eq 67
 permit icmp any any echo-reply
 permit icmp any 10.30.60.0 0.0.0.255
 permit udp any host 10.30.70.10 eq 53
 permit tcp any host 10.30.70.12 eq 443
 permit icmp any 10.30.70.0 0.0.0.255
 deny   ip any 10.30.0.0 0.0.255.255
 permit ip any any
exit
ip access-list extended ACL_GUEST_IN
 permit udp any eq 68 any eq 67
 permit icmp any any echo-reply
 permit icmp any 10.30.80.0 0.0.0.255
 permit udp any host 10.30.70.10 eq 53
 permit tcp any host 10.30.70.12 eq 443
 deny   ip any 10.30.0.0 0.0.255.255
 permit ip any any
exit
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
exit
ip access-list extended ACL_MGMT_IN
 permit ip any any
exit
ip access-list standard ACL_VTY_MGMT
 permit host 10.30.99.30
exit

! ================= LACP ETHERCHANNEL + UPLINK KE ACCESS =================
interface range GigabitEthernet0/1 - 2
 description LACP member to CORE-SW1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10-99,100
 switchport nonegotiate
 channel-group 1 mode active
 no shutdown
exit
interface Port-channel1
 description Core-to-Core EtherChannel (carries VLAN 100)
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10-99,100
 switchport nonegotiate
exit
interface FastEthernet0/1
 description Trunk to ACC-F1 G0/2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
exit
interface FastEthernet0/2
 description Trunk to ACC-F2 G0/2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 20,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
exit
interface FastEthernet0/3
 description Trunk to ACC-F3 G0/2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 30,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
exit
interface FastEthernet0/4
 description Trunk to ACC-F4 G0/2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 40,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
exit
interface FastEthernet0/5
 description Trunk to ACC-SHARED G0/2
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
 description Routed link to EDGE-R1 G0/1
 no switchport
 ip address 10.30.100.5 255.255.255.252
 no shutdown
exit

! ================= SVI + HSRP + ACL =================
interface Vlan10
 description FACULTY_A - HSRP standby
 ip address 10.30.10.3 255.255.255.0
 standby 10 ip 10.30.10.1
 standby 10 priority 100
 standby 10 preempt
 ip helper-address 10.30.70.10
 ip access-group ACL_FACULTY_IN in
 no shutdown
exit
interface Vlan20
 description FACULTY_B - HSRP active
 ip address 10.30.20.3 255.255.255.0
 standby 20 ip 10.30.20.1
 standby 20 priority 110
 standby 20 preempt
 ip helper-address 10.30.70.10
 ip access-group ACL_FACULTY_IN in
 no shutdown
exit
interface Vlan30
 description FACULTY_C - HSRP standby
 ip address 10.30.30.3 255.255.255.0
 standby 30 ip 10.30.30.1
 standby 30 priority 100
 standby 30 preempt
 ip helper-address 10.30.70.10
 ip access-group ACL_FACULTY_IN in
 no shutdown
exit
interface Vlan40
 description FACULTY_D - HSRP active
 ip address 10.30.40.3 255.255.255.0
 standby 40 ip 10.30.40.1
 standby 40 priority 110
 standby 40 preempt
 ip helper-address 10.30.70.10
 ip access-group ACL_FACULTY_IN in
 no shutdown
exit
interface Vlan50
 description ADMIN - HSRP standby
 ip address 10.30.50.3 255.255.255.0
 standby 50 ip 10.30.50.1
 standby 50 priority 100
 standby 50 preempt
 ip helper-address 10.30.70.10
 ip access-group ACL_ADMIN_IN in
 no shutdown
exit
interface Vlan60
 description LIBRARY - HSRP active
 ip address 10.30.60.3 255.255.255.0
 standby 60 ip 10.30.60.1
 standby 60 priority 110
 standby 60 preempt
 ip helper-address 10.30.70.10
 ip access-group ACL_LIBRARY_IN in
 no shutdown
exit
interface Vlan70
 description SERVER_FARM - HSRP standby (no helper)
 ip address 10.30.70.3 255.255.255.0
 standby 70 ip 10.30.70.1
 standby 70 priority 100
 standby 70 preempt
 no shutdown
exit
interface Vlan80
 description GUEST - HSRP active
 ip address 10.30.80.3 255.255.255.0
 standby 80 ip 10.30.80.1
 standby 80 priority 110
 standby 80 preempt
 ip helper-address 10.30.70.10
 ip access-group ACL_GUEST_IN in
 no shutdown
exit
interface Vlan90
 description WLAN_CORP - HSRP standby
 ip address 10.30.90.3 255.255.255.0
 standby 90 ip 10.30.90.1
 standby 90 priority 100
 standby 90 preempt
 ip helper-address 10.30.70.10
 ip access-group ACL_CORP_IN in
 no shutdown
exit
interface Vlan99
 description MANAGEMENT - HSRP active (no helper; local DHCP pool MGMT_AP)
 ip address 10.30.99.3 255.255.255.0
 standby 99 ip 10.30.99.1
 standby 99 priority 110
 standby 99 preempt
 ip access-group ACL_MGMT_IN in
 no shutdown
exit
interface Vlan100
 description CORE_TRANSIT - floating default next-hop (Po1 only)
 ip address 10.30.100.10 255.255.255.252
 no shutdown
exit

! ================= ROUTES =================
ip route 0.0.0.0 0.0.0.0 10.30.100.6
ip route 0.0.0.0 0.0.0.0 10.30.100.9 10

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

CORE-SW2 mengirim RA untuk VLAN 20 (DHCPv6 stateful, pool lokal tanpa relay). RA untuk VLAN 10 di-suppress.

```text
enable
configure terminal

ipv6 unicast-routing

interface Vlan10
 ipv6 address 2001:DB8:3000:10::2/64
 ipv6 nd ra suppress
exit
interface Vlan20
 ipv6 address 2001:DB8:3000:20::2/64
 ipv6 nd managed-config-flag
 ipv6 nd prefix 2001:DB8:3000:20::/64 no-autoconfig
exit

! Pool DHCPv6 sengaja PALING AKHIR. Kalau 'ipv6 dhcp pool' ditolak, abaikan sisa baris
! di bawah ini (cukup ketik: end) dan catat limitasi V5.
ipv6 dhcp pool V20_DHCPV6
 address prefix 2001:DB8:3000:20::/64
exit
interface Vlan20
 ipv6 dhcp server V20_DHCPV6
exit

end
write memory
```

> Kalau `ipv6 dhcp pool` ditolak, VLAN 20 tidak bisa DHCPv6. Pakai fallback stateless/SLAAC atau catat limitasi V5.

> **Status:** DHCPv6 VLAN 20 dan alamat IPv6 SVI **belum diuji ulang**. Setelah Blok 0 (+ reload) dan Blok 2, cek `show ipv6 interface brief`, `show ipv6 dhcp pool`, lalu uji dari PC-F2 (IPv6 Configuration → Automatic).

**Blok 3 — IPv6 ACL (opsional, uji ulang setelah SDM)**

Sebelumnya `ipv6 access-list` ditolak karena template `desktop default`. Coba lagi **hanya setelah** Blok 0 dan Blok 2 berhasil. Isi harus identik dengan CORE-SW1.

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

end
write memory
```

> Kalau baris `ipv6 access-list` ditolak, **berhenti paste** dan ketik `end` (lihat aturan darurat di atas). Lalu catat limitasi V13 / FR-22. Kalau hanya `ipv6 traffic-filter` yang ditolak, hapus baris itu dan catat hal yang sama. Jangan klaim IPv6 filtering aktif sebelum `show ipv6 access-list` menampilkan ACL-nya dan `show ipv6 interface vlan 10` menunjukkan filter terpasang.

---

## 3. ACC-F1

2960-24TT · VLAN 10 · management `10.30.99.10`

```text
enable
configure terminal

! ================= BASE =================
hostname ACC-F1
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
 ip address 10.30.99.10 255.255.255.0
 no shutdown
exit
ip default-gateway 10.30.99.1

! ================= UPLINK KE CORE =================
interface range GigabitEthernet0/1 - 2
 description Trunk to CORE-SW1 / CORE-SW2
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
 permit host 10.30.99.30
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

## 4. ACC-F2

2960-24TT · VLAN 20 · management `10.30.99.11`

```text
enable
configure terminal

! ================= BASE =================
hostname ACC-F2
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
 ip address 10.30.99.11 255.255.255.0
 no shutdown
exit
ip default-gateway 10.30.99.1

! ================= UPLINK KE CORE =================
interface range GigabitEthernet0/1 - 2
 description Trunk to CORE-SW1 / CORE-SW2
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
 permit host 10.30.99.30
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

## 5. ACC-F3

2960-24TT · VLAN 30 · management `10.30.99.12`

```text
enable
configure terminal

! ================= BASE =================
hostname ACC-F3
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
 ip address 10.30.99.12 255.255.255.0
 no shutdown
exit
ip default-gateway 10.30.99.1

! ================= UPLINK KE CORE =================
interface range GigabitEthernet0/1 - 2
 description Trunk to CORE-SW1 / CORE-SW2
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
 permit host 10.30.99.30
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

## 6. ACC-F4

2960-24TT · VLAN 40 · management `10.30.99.13`

```text
enable
configure terminal

! ================= BASE =================
hostname ACC-F4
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
 ip address 10.30.99.13 255.255.255.0
 no shutdown
exit
ip default-gateway 10.30.99.1

! ================= UPLINK KE CORE =================
interface range GigabitEthernet0/1 - 2
 description Trunk to CORE-SW1 / CORE-SW2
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
 permit host 10.30.99.30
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

## 7. ACC-SHARED

2960-24TT · management `10.30.99.14` · F0/1 DHCP-DNS-SRV · F0/2 WLC (trunk) · F0/3 PC-ADMIN · F0/4 PC-LIB · F0/5-6 AP-1/AP-2 · F0/7 WEB-SRV · F0/8 PC-MGMT

```text
enable
configure terminal

! ================= BASE =================
hostname ACC-SHARED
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
 ip address 10.30.99.14 255.255.255.0
 no shutdown
exit
ip default-gateway 10.30.99.1

! ================= UPLINK KE CORE =================
interface range GigabitEthernet0/1 - 2
 description Trunk to CORE-SW1 / CORE-SW2
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 50,60,70,80,90,99
 switchport nonegotiate
 ip dhcp snooping trust
 no shutdown
exit

! ================= F0/1 DHCP-DNS-SRV (VLAN 70, trusted) =================
interface FastEthernet0/1
 description DHCP-DNS-SRV 10.30.70.10
 switchport mode access
 switchport access vlan 70
 switchport nonegotiate
 spanning-tree portfast
 ip dhcp snooping trust
 no shutdown
exit

! ================= F0/2 WLC TRUNK =================
! TANPA portfast, TANPA bpduguard, TANPA port-security.
! Wajib trusted supaya DHCP Offer untuk klien wireless lolos.
interface FastEthernet0/2
 description WLC-PT trunk - native 999, allowed 80,90,99
 switchport mode trunk
 switchport trunk native vlan 999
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

! ================= F0/5 AP-1 (LAP-PT, VLAN 99) =================
interface FastEthernet0/5
 description AP-1 LAP-PT
 switchport mode access
 switchport access vlan 99
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit

! ================= F0/6 AP-2 (LAP-PT, VLAN 99) =================
interface FastEthernet0/6
 description AP-2 LAP-PT
 switchport mode access
 switchport access vlan 99
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit

! ================= F0/7 WEB-SRV (VLAN 70) =================
interface FastEthernet0/7
 description WEB-SRV 10.30.70.12 (HTTPS portal)
 switchport mode access
 switchport access vlan 70
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit

! ================= F0/8 PC-MGMT (VLAN 99) =================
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
exit

! ================= SLOT CADANGAN + UNUSED =================
interface FastEthernet0/9
 description OPS-SRV reserved (10.30.70.13)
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
 permit host 10.30.99.30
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

## 8. EDGE-R1

2911 · G0/0 ke CORE-SW1 · G0/1 ke CORE-SW2 · G0/2 ke ISP-R1 · PAT outside di G0/2

```text
enable
configure terminal

! ================= BASE =================
hostname EDGE-R1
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
 description To CORE-SW1 F0/24
 ip address 10.30.100.2 255.255.255.252
 ip nat inside
 no shutdown
exit
interface GigabitEthernet0/1
 description To CORE-SW2 F0/24
 ip address 10.30.100.6 255.255.255.252
 ip nat inside
 no shutdown
exit
interface GigabitEthernet0/2
 description To ISP-R1 G0/0 (PAT outside)
 ip address 203.0.113.2 255.255.255.252
 ip nat outside
 no shutdown
exit

! ================= NAT / PAT =================
access-list 1 permit 10.30.0.0 0.0.255.255
ip nat inside source list 1 interface GigabitEthernet0/2 overload

! ================= DEFAULT ROUTE KE ISP =================
ip route 0.0.0.0 0.0.0.0 203.0.113.1

! ================= RETURN ROUTE UTAMA (AD 1) =================
! Grup HSRP 10,30,50,70,90 -> CORE-SW1
ip route 10.30.10.0 255.255.255.0 10.30.100.1
ip route 10.30.30.0 255.255.255.0 10.30.100.1
ip route 10.30.50.0 255.255.255.0 10.30.100.1
ip route 10.30.70.0 255.255.255.0 10.30.100.1
ip route 10.30.90.0 255.255.255.0 10.30.100.1
! Grup HSRP 20,40,60,80,99 -> CORE-SW2
ip route 10.30.20.0 255.255.255.0 10.30.100.5
ip route 10.30.40.0 255.255.255.0 10.30.100.5
ip route 10.30.60.0 255.255.255.0 10.30.100.5
ip route 10.30.80.0 255.255.255.0 10.30.100.5
ip route 10.30.99.0 255.255.255.0 10.30.100.5

! ================= RETURN ROUTE FLOATING (AD 5) =================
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

! ================= VTY ACL =================
ip access-list standard ACL_VTY_MGMT
 permit host 10.30.99.30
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

> **Cakupan floating static:** route cadangan hanya membuktikan pemulihan saat **satu link Core-ke-Edge putus atau satu core mati**. Itu tidak membuktikan EDGE-R1 atau ISP-R1 mati bisa dipulihkan. Kalau kedua link Core-ke-Edge putus, default AD 10 di kedua core saling menunjuk dan paket berputar sampai TTL habis. Ini perilaku yang didokumentasikan, bukan fault.

---

## 9. ISP-R1

2911 · console-only · G0/0 ke EDGE-R1 · G0/1 ke INET-SRV

```text
enable
configure terminal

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
exit
interface GigabitEthernet0/1
 description To INET-SRV
 ip address 198.51.100.1 255.255.255.0
 no shutdown
exit

end
write memory
```

> Tidak ada route ke `10.30.0.0/16` di ISP-R1, karena balasan PAT selalu ke `203.0.113.2` (terhubung langsung).

---

## 10. Verifikasi

**Core (CORE-SW1 dan CORE-SW2)**

```text
show etherchannel summary
show standby brief
show ip interface brief
show ip route
show interfaces trunk
show spanning-tree root
show ip access-lists
show ip dhcp pool
```

Setelah Blok 0: `show sdm prefer` (harus `dual-ipv4-and-ipv6`).

Setelah Blok 2: `show ipv6 interface brief`. Di CORE-SW2 tambah `show ipv6 dhcp pool`. Setelah Blok 3 (kalau dipakai): `show ipv6 access-list`.

Uji klien IPv6 (hanya setelah Blok 2): di PC-F1 (VLAN 10, SLAAC) dan PC-F2 (VLAN 20, DHCPv6) buka **Desktop → IP Configuration → IPv6 Configuration → Automatic**, lalu `ipconfig`. Alamat harus berawalan `2001:DB8:3000:10::` (PC-F1) atau `2001:DB8:3000:20::` (PC-F2). Opsi DHCPv6 di PC-PT tergantung versi PT. Kalau tidak ada atau tidak jalan, catat limitasi V5.

Yang diharapkan: Po1 berstatus `SU` dengan Gi0/1 dan Gi0/2 berstatus `P`. HSRP Active/Standby sesuai tabel VLAN. Default route AD 1 via EDGE dan AD 10 via peer core.

**Access switch (ACC-F1…F4, ACC-SHARED)**

```text
show vlan brief
show interfaces trunk
show ip dhcp snooping
show ip dhcp snooping binding
show port-security
show errdisable recovery
show spanning-tree summary
```

**EDGE-R1**

```text
show ip interface brief
show ip route
show ip nat translations
show ip nat statistics
```

Jalankan `show ip nat translations` sambil ping `198.51.100.10` dari klien kampus.

**Tes SSH**

Dari **PC-MGMT** (harus berhasil):

```text
ssh -l admin 10.30.99.2
ssh -l admin 10.30.100.2
```

Dari **PC-F1** (harus gagal):

```text
ssh -l admin 10.30.99.2
ssh -l admin 10.30.100.2
```

Kalau tes dari PC-F1 masih berhasil, `access-class` VTY belum aktif di device itu.

---

## 11. Perintah Ditolak? Fallback CLI

| Perintah | Kemungkinan masalah | Tindakan |
|---|---|---|
| `ipv6 ...` apa pun ditolak di CORE (termasuk `ipv6 unicast-routing`) | Template SDM masih `desktop default` | Jalankan Blok 0, `reload`, cek `show sdm prefer`, lalu ulangi Blok 2. Catat limitasi hanya kalau tetap ditolak |
| `ipv6 nd ra suppress` | Sintaks beda antar image | Coba `ipv6 nd suppress-ra`. Kalau dua-duanya gagal, catat limitasi |
| `ipv6 access-list` dan `ipv6 traffic-filter` | Ditolak saat SDM `desktop default`. **Belum diuji ulang** dengan template dual | Dikeluarkan dari Blok 1. Coba Blok 3 (opsional). Kalau tetap ditolak, catat limitasi V13 / FR-22 dan jangan klaim IPv6 filtering |
| `ipv6 dhcp pool` | Template SDM belum dual, atau tidak didukung image | Pastikan Blok 0 sudah aktif dulu. Kalau tetap ditolak, lewati sisa Blok 2 CORE-SW2, pakai stateless/SLAAC dan catat V5 |
| `ipv6 unicast-routing` masih ditolak setelah Blok 0 + reload | Image PT tidak mendukung | Lewati semua baris `ipv6` dan catat limitasi |
| `channel-group 1 mode active` | LACP tidak didukung | Coba `mode on` di kedua sisi dan catat bahwa itu bukan LACP |
| `ip dhcp snooping ...` | Tidak didukung sebagian 2960 PT | Hapus baris snooping dan catat limitasi |
| `spanning-tree guard root` | Ditolak beberapa model | Hapus dan catat |
| `errdisable recovery ...` | Ditolak image 2960 tertentu | Hapus. Pulihkan port manual dengan `shutdown` lalu `no shutdown` |
| `ip nat inside source list 1 ... overload` | NAT tidak didukung | Di ISP-R1: `ip route 10.30.0.0 255.255.0.0 203.0.113.2` dan catat |
| `option 43 ip 10.30.99.20` | Tidak didukung | Beri IP statis ke LAP dan isi controller address manual |
| `crypto key generate ...` minta ukuran | Prompt muncul | Ketik `1024` lalu Enter |

Kalau `% Invalid input` muncul di prompt global config `(config)#`, berarti perintahnya memang tidak dikenali image itu. Itu bukan salah mode.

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

Untuk melepas pembatasan SSH (semua IOS device kecuali ISP-R1):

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

*Akhir dokumen — 3TIMA Campus Network Full CLI per Device, baseline v1.2, revisi 3.*
