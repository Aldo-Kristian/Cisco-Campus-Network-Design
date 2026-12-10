# 3TIMA Campus Network - Full CLI Configuration per Device (Kampus A)

**Konfigurasi final per device · Cisco Packet Tracer · dua kampus**

| Item | Nilai |
|---|---|
| Project | SRWE Final Project - Class A |
| Tanggal | 5 Desember 2026 |
| Model PT | CORE = 3560-24PS · ACC = 2960-24TT · EDGE/ISP = 2911 · WLC = 3504 · AP = 3702i |
| Status | Konfigurasi final per device. Bagian yang belum diuji berstatus Planned; fitur yang sudah punya bukti tetap Validated |

## Cara Pakai

1. Klik device, buka tab **CLI**, tekan Enter.
2. **Khusus core:** jalankan **Blok 0 (SDM template)** di bagian 1 atau 2, lalu `reload`. Ini wajib sebelum konfigurasi IPv6.
3. Paste seluruh blok device dari `enable` sampai `write memory`. Kalau PT memotong paste, paste per bagian.
4. Jalankan verifikasi di bagian 10.
5. Untuk WLC dan AP, gunakan GUI; langkahnya ada di playbook bagian 12.

Semua perintah global (ACL, route, DHCP pool, `spanning-tree vlan`) ada di global config. Setiap sub-mode ditutup dengan `exit`.

## Catatan Sebelum Paste

- Password lab `class` hanya untuk latihan. Jangan dipakai di jaringan sungguhan.
- **ACL:** ACL client memakai pola yang sama di CORE-SW1 dan CORE-SW2. Jangan mengubah isi ACL di salah satu core saja.
- **SDM:** 3560-24PS memakai `desktop default` secara bawaan. Ganti ke `dual-ipv4-and-ipv6 default` lalu reload sebelum konfigurasi IPv6.
- **VLAN 95:** AP masuk ke access VLAN 95. VLAN Wi-Fi klien tidak ada di switch access biasa; VLAN itu hanya lewat trunk WLC ke core.
- **AP join:** AP di VLAN 95 harus bergabung ke WLC di VLAN 99 lewat option 150. Ini risiko utama di PT; uji paling awal.
- **Static NAT DMZ:** EDGE-R1 memakai `ip nat inside source static tcp 10.30.71.10 443 203.0.113.2 443`. PT 9.0.1 menolak bentuk port-forwarding; bentuk alamat global eksplisit diterima dan tampil di `show ip nat translations`. Uji HTTPS end-to-end tetap Pending.

### Tabel kabel (wajib cocok)

| Dari | Port | Ke | Port |
|---|---|---|---|
| CORE-SW1 | Gi0/1 | CORE-SW2 | Gi0/1 |
| CORE-SW1 | Gi0/2 | CORE-SW2 | Gi0/2 |
| CORE-SW1 | F0/1-F0/7 | ACC-F1, F2, F3, F4, SHARED, LIB, ASRAMA | Gi0/1 |
| CORE-SW2 | F0/1-F0/7 | ACC-F1, F2, F3, F4, SHARED, LIB, ASRAMA | Gi0/2 |
| CORE-SW1 | F0/24 | EDGE-R1 | G0/0 |
| CORE-SW2 | F0/24 | EDGE-R1 | G0/1 |
| EDGE-R1 | G0/2 | ISP-R1 | G0/0 |
| ISP-R1 | G0/1 | INET-SRV | NIC |
| ISP-R1 | G0/2 | ISP-R1-B | G0/1 |
| ACC-F1/F2/F3/F4 | F0/1-F0/10 | AP | NIC |
| ACC-LIB | F0/1-F0/6 | AP | NIC |
| ACC-ASRAMA | F0/1-F0/6 | AP | NIC |
| ACC-SHARED | F0/2 | WLC 3504 | trunk native 99 |
| ACC-SHARED | F0/5, F0/6, F0/10, F0/11 | AP | NIC |
| ACC-SHARED | F0/9 | DMZ-SRV | NIC |

### Status pengujian

| Item | Status |
|---|---|
| VLAN 10-99, HSRP, dan DHCP relay yang tidak berubah | Validated dari pengujian Kampus A |
| VLAN 11, 21, 31, 41, 61, 90 /23, 95, 71, 110, 120, 150 | Planned; belum diuji |
| `AP_POOL` dan AP join VLAN 95 | Planned; uji paling awal |
| ACL VLAN tambahan dan ACL VLAN 95 | Planned; belum diuji |
| ACC-LIB dan ACC-ASRAMA | Planned; belum diuji |
| Static NAT DMZ | Sintaks terverifikasi live PT 9.0.1 (translasi tampil); HTTPS end-to-end Pending |

---

## 1. CORE-SW1

3560-24PS · HSRP active VLAN 10,11,30,31,50,70,71,90,95,110 · F0/1-F0/7 access · F0/24 ke EDGE-R1

**Blok 0 - SDM template (sekali saja, butuh reload)**

```text
enable
configure terminal
sdm prefer dual-ipv4-and-ipv6 default
end
write memory
reload
```

Setelah reload, buka lagi CLI dan jalankan `show sdm prefer`. Kalau sudah `dual-ipv4-and-ipv6 default`, paste konfigurasi utama di bawah.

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
banner motd # 3TIMA Kampus A - Authorized Access Only #
vtp mode transparent
spanning-tree mode rapid-pvst
ip routing

! ================= SSH + LINES =================
crypto key generate rsa general-keys modulus 1024
ip ssh version 2

line con 0
 exec-timeout 0 0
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
vlan 95
 name AP_MGMT
vlan 99
 name MANAGEMENT
vlan 11
 name WIFI_MHS_F1
vlan 21
 name WIFI_MHS_F2
vlan 31
 name WIFI_MHS_F3
vlan 41
 name WIFI_MHS_F4
vlan 61
 name WIFI_PUSTAKA
vlan 71
 name DMZ
vlan 110
 name LAB_INDUSTRI
vlan 120
 name CYBER_LAB
vlan 150
 name ASRAMA_INTL
vlan 100
 name CORE_TRANSIT
vlan 998
 name PARKING
vlan 999
 name NATIVE
exit

! ================= STP ROOT (GLOBAL) =================
spanning-tree vlan 10,11,30,31,50,70,71,90,95,110 root primary
spanning-tree vlan 20,21,40,41,60,61,80,99,120,150 root secondary

! ================= ACL (GLOBAL) =================
ip access-list extended ACL_FACULTY_IN
 permit udp any eq 68 any eq 67
 permit icmp any any echo-reply
 permit udp any host 10.30.70.10 eq 53
 permit tcp any 10.30.70.0 0.0.0.255 eq 443
 deny   ip any 10.30.99.0 0.0.0.255
 permit icmp any 10.30.0.0 0.0.255.255
 deny   ip any 10.30.0.0 0.0.255.255
 permit ip any any
exit
ip access-list extended ACL_ADMIN_IN
 permit udp any eq 68 any eq 67
 permit icmp any any echo-reply
 permit udp any host 10.30.70.10 eq 53
 permit tcp any 10.30.70.0 0.0.0.255 eq 443
 deny   ip any 10.30.99.0 0.0.0.255
 permit icmp any 10.30.0.0 0.0.255.255
 deny   ip any 10.30.0.0 0.0.255.255
 permit ip any any
exit
ip access-list extended ACL_LIBRARY_IN
 permit udp any eq 68 any eq 67
 permit icmp any any echo-reply
 permit udp any host 10.30.70.10 eq 53
 permit tcp any 10.30.70.0 0.0.0.255 eq 443
 deny   ip any 10.30.99.0 0.0.0.255
 permit icmp any 10.30.0.0 0.0.255.255
 deny   ip any 10.30.0.0 0.0.255.255
 permit ip any any
exit
ip access-list extended ACL_GUEST_IN
 permit udp any eq 68 any eq 67
 permit icmp any any echo-reply
 permit udp any host 10.30.70.10 eq 53
 permit tcp any host 10.30.70.12 eq 443
 deny   ip any 10.30.0.0 0.0.255.255
 permit ip any any
exit
ip access-list extended ACL_CORP_IN
 permit udp any eq 68 any eq 67
 permit icmp any any echo-reply
 permit udp any host 10.30.70.10 eq 53
 permit tcp any 10.30.70.0 0.0.0.255 eq 443
 deny   ip any 10.30.99.0 0.0.0.255
 permit icmp any 10.30.0.0 0.0.255.255
 deny   ip any 10.30.0.0 0.0.255.255
 permit ip any any
exit
ip access-list extended ACL_MGMT_IN
 permit ip any any
exit
ip access-list extended ACL_WIFI_MHS_IN
 permit udp any eq 68 any eq 67
 permit icmp any any echo-reply
 permit udp any host 10.30.70.10 eq 53
 permit tcp any host 10.30.70.12 eq 443
 deny   ip any 10.30.0.0 0.0.255.255
 permit ip any any
exit
ip access-list extended ACL_ASRAMA_IN
 permit udp any eq 68 any eq 67
 permit icmp any any echo-reply
 permit udp any host 10.30.70.10 eq 53
 permit tcp any host 10.30.70.12 eq 443
 deny   ip any 10.30.0.0 0.0.255.255
 permit ip any any
exit
ip access-list extended ACL_AP_IN
 permit udp any eq 68 any eq 67
 permit udp any host 10.30.99.20 eq 5246
 permit udp any host 10.30.99.20 eq 5247
 permit icmp any any
 deny ip any any
exit
ip access-list extended ACL_DMZ_IN
 permit udp any eq 68 any eq 67
 permit icmp any any echo-reply
 permit udp any host 10.30.70.10 eq 53
 permit tcp any host 10.30.70.12 eq 443
 deny   ip any 10.30.0.0 0.0.255.255
 permit ip any any
exit
ip access-list extended ACL_LAB_INDUSTRI_IN
 permit icmp any host 10.30.110.1
 deny ip any any
exit
ip access-list extended ACL_CYBER_IN
 permit udp any eq 68 any eq 67
 permit icmp any any echo-reply
 permit udp any host 10.30.70.10 eq 53
 deny   ip any 10.30.0.0 0.0.255.255
 permit ip any any
exit
ip access-list standard ACL_VTY_MGMT
 permit host 10.30.99.30
exit

! ================= LACP ETHERCHANNEL (Po1 dulu, lalu member) =================
interface Port-channel1
 description Core-to-Core EtherChannel (carries VLAN 100)
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10-99,100,110,120,150
 switchport nonegotiate
exit
interface range GigabitEthernet0/1 - 2
 description LACP member to CORE-SW2
 shutdown
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10-99,100,110,120,150
 switchport nonegotiate
 channel-group 1 mode active
 no shutdown
exit

! ================= UPLINK KE ACCESS (Root Guard) =================
interface FastEthernet0/1
 description Trunk to ACC-F1 GigabitEthernet0/1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10,95,99,110
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
exit
interface FastEthernet0/2
 description Trunk to ACC-F2 GigabitEthernet0/1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 20,95,99,120
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
exit
interface FastEthernet0/3
 description Trunk to ACC-F3 GigabitEthernet0/1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 30,95,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
exit
interface FastEthernet0/4
 description Trunk to ACC-F4 GigabitEthernet0/1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 40,95,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
exit
interface FastEthernet0/5
 description Trunk to ACC-SHARED GigabitEthernet0/1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 50,60,70,71,80,90,95,99,11,21,31,41,61,150
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
exit
interface FastEthernet0/6
 description Trunk to ACC-LIB GigabitEthernet0/1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 60,95,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
exit
interface FastEthernet0/7
 description Trunk to ACC-ASRAMA GigabitEthernet0/1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 95,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
exit
interface range FastEthernet0/8 - 23
 switchport mode access
 switchport access vlan 998
 shutdown
exit

! ================= ROUTED KE EDGE =================
interface FastEthernet0/24
 description Routed link to EDGE-R1 GigabitEthernet0/0
 no switchport
 ip address 10.30.100.1 255.255.255.252
 no shutdown
exit

! ================= SVI + HSRP + ACL =================
interface Vlan10
 description FTIM - HSRP active
 ip address 10.30.10.2 255.255.255.0
 standby 10 ip 10.30.10.1
 standby 10 priority 110
 standby 10 preempt
 ip helper-address 10.30.70.10
 ip access-group ACL_FACULTY_IN in
 no shutdown
exit
interface Vlan20
 description FTDS - HSRP standby
 ip address 10.30.20.2 255.255.255.0
 standby 20 ip 10.30.20.1
 standby 20 priority 100
 standby 20 preempt
 ip helper-address 10.30.70.10
 ip access-group ACL_FACULTY_IN in
 no shutdown
exit
interface Vlan30
 description FMPL - HSRP active
 ip address 10.30.30.2 255.255.255.0
 standby 30 ip 10.30.30.1
 standby 30 priority 110
 standby 30 preempt
 ip helper-address 10.30.70.10
 ip access-group ACL_FACULTY_IN in
 no shutdown
exit
interface Vlan40
 description FBPI - HSRP standby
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
 description SERVER_FARM - HSRP active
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
 ip address 10.30.90.2 255.255.254.0
 standby 90 ip 10.30.90.1
 standby 90 priority 110
 standby 90 preempt
 ip helper-address 10.30.70.10
 ip access-group ACL_CORP_IN in
 no shutdown
exit
interface Vlan95
 description AP_MGMT - HSRP active
 ip address 10.30.95.2 255.255.255.0
 standby 95 ip 10.30.95.1
 standby 95 priority 110
 standby 95 preempt
 ip access-group ACL_AP_IN in
 no shutdown
exit
interface Vlan99
 description MANAGEMENT - HSRP standby
 ip address 10.30.99.2 255.255.255.0
 standby 99 ip 10.30.99.1
 standby 99 priority 100
 standby 99 preempt
 ip access-group ACL_MGMT_IN in
 no shutdown
exit
interface Vlan11
 description WIFI_MHS_F1 - HSRP active
 ip address 10.30.128.2 255.255.252.0
 standby 11 ip 10.30.128.1
 standby 11 priority 110
 standby 11 preempt
 ip helper-address 10.30.70.10
 ip access-group ACL_WIFI_MHS_IN in
 no shutdown
exit
interface Vlan21
 description WIFI_MHS_F2 - HSRP standby
 ip address 10.30.132.2 255.255.252.0
 standby 21 ip 10.30.132.1
 standby 21 priority 100
 standby 21 preempt
 ip helper-address 10.30.70.10
 ip access-group ACL_WIFI_MHS_IN in
 no shutdown
exit
interface Vlan31
 description WIFI_MHS_F3 - HSRP active
 ip address 10.30.136.2 255.255.252.0
 standby 31 ip 10.30.136.1
 standby 31 priority 110
 standby 31 preempt
 ip helper-address 10.30.70.10
 ip access-group ACL_WIFI_MHS_IN in
 no shutdown
exit
interface Vlan41
 description WIFI_MHS_F4 - HSRP standby
 ip address 10.30.140.2 255.255.252.0
 standby 41 ip 10.30.140.1
 standby 41 priority 100
 standby 41 preempt
 ip helper-address 10.30.70.10
 ip access-group ACL_WIFI_MHS_IN in
 no shutdown
exit
interface Vlan61
 description WIFI_PUSTAKA - HSRP standby
 ip address 10.30.144.2 255.255.252.0
 standby 61 ip 10.30.144.1
 standby 61 priority 100
 standby 61 preempt
 ip helper-address 10.30.70.10
 ip access-group ACL_WIFI_MHS_IN in
 no shutdown
exit
interface Vlan71
 description DMZ - HSRP active
 ip address 10.30.71.2 255.255.255.0
 standby 71 ip 10.30.71.1
 standby 71 priority 110
 standby 71 preempt
 ip helper-address 10.30.70.10
 ip access-group ACL_DMZ_IN in
 no shutdown
exit
interface Vlan110
 description LAB_INDUSTRI - HSRP active
 ip address 10.30.110.2 255.255.255.0
 standby 110 ip 10.30.110.1
 standby 110 priority 110
 standby 110 preempt
 ip access-group ACL_LAB_INDUSTRI_IN in
 no shutdown
exit
interface Vlan120
 description CYBER_LAB - HSRP standby
 ip address 10.30.120.2 255.255.255.0
 standby 120 ip 10.30.120.1
 standby 120 priority 100
 standby 120 preempt
 ip helper-address 10.30.70.10
 ip access-group ACL_CYBER_IN in
 no shutdown
exit
interface Vlan150
 description ASRAMA_INTL - HSRP standby
 ip address 10.30.148.2 255.255.254.0
 standby 150 ip 10.30.148.1
 standby 150 priority 100
 standby 150 preempt
 ip helper-address 10.30.70.10
 ip access-group ACL_ASRAMA_IN in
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

---

**Blok 2 - IPv6 (paste setelah konfigurasi utama)**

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

---


## 2. CORE-SW2

3560-24PS · HSRP active VLAN 20,21,40,41,60,61,80,99,120,150 · AP_POOL di VLAN 95 · F0/24 ke EDGE-R1

**Blok 0 - SDM template (sekali saja, butuh reload)**

```text
enable
configure terminal
sdm prefer dual-ipv4-and-ipv6 default
end
write memory
reload
```

Setelah reload, buka lagi CLI dan jalankan `show sdm prefer`. Kalau sudah `dual-ipv4-and-ipv6 default`, paste konfigurasi utama di bawah.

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
banner motd # 3TIMA Kampus A - Authorized Access Only #
vtp mode transparent
spanning-tree mode rapid-pvst
ip routing

! ================= SSH + LINES =================
crypto key generate rsa general-keys modulus 1024
ip ssh version 2

line con 0
 exec-timeout 0 0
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
vlan 95
 name AP_MGMT
vlan 99
 name MANAGEMENT
vlan 11
 name WIFI_MHS_F1
vlan 21
 name WIFI_MHS_F2
vlan 31
 name WIFI_MHS_F3
vlan 41
 name WIFI_MHS_F4
vlan 61
 name WIFI_PUSTAKA
vlan 71
 name DMZ
vlan 110
 name LAB_INDUSTRI
vlan 120
 name CYBER_LAB
vlan 150
 name ASRAMA_INTL
vlan 100
 name CORE_TRANSIT
vlan 998
 name PARKING
vlan 999
 name NATIVE
exit

! ================= STP ROOT (GLOBAL) =================
spanning-tree vlan 20,21,40,41,60,61,80,99,120,150 root primary
spanning-tree vlan 10,11,30,31,50,70,71,90,95,110 root secondary

! ================= DHCP AP POOL (GLOBAL) =================
ip dhcp excluded-address 10.30.95.1 10.30.95.9
ip dhcp excluded-address 10.30.95.251 10.30.95.254
ip dhcp pool AP_POOL
 network 10.30.95.0 255.255.255.0
 default-router 10.30.95.1
 option 150 ip 10.30.99.20
 lease 0 8
exit
ip dhcp excluded-address 10.30.99.1 10.30.99.99
ip dhcp excluded-address 10.30.99.120 10.30.99.254
ip dhcp pool MGMT_AP
 network 10.30.99.0 255.255.255.0
 default-router 10.30.99.1
 option 150 ip 10.30.99.20
 lease 0 8
exit

! ================= ACL (GLOBAL) =================
ip access-list extended ACL_FACULTY_IN
 permit udp any eq 68 any eq 67
 permit icmp any any echo-reply
 permit udp any host 10.30.70.10 eq 53
 permit tcp any 10.30.70.0 0.0.0.255 eq 443
 deny   ip any 10.30.99.0 0.0.0.255
 permit icmp any 10.30.0.0 0.0.255.255
 deny   ip any 10.30.0.0 0.0.255.255
 permit ip any any
exit
ip access-list extended ACL_ADMIN_IN
 permit udp any eq 68 any eq 67
 permit icmp any any echo-reply
 permit udp any host 10.30.70.10 eq 53
 permit tcp any 10.30.70.0 0.0.0.255 eq 443
 deny   ip any 10.30.99.0 0.0.0.255
 permit icmp any 10.30.0.0 0.0.255.255
 deny   ip any 10.30.0.0 0.0.255.255
 permit ip any any
exit
ip access-list extended ACL_LIBRARY_IN
 permit udp any eq 68 any eq 67
 permit icmp any any echo-reply
 permit udp any host 10.30.70.10 eq 53
 permit tcp any 10.30.70.0 0.0.0.255 eq 443
 deny   ip any 10.30.99.0 0.0.0.255
 permit icmp any 10.30.0.0 0.0.255.255
 deny   ip any 10.30.0.0 0.0.255.255
 permit ip any any
exit
ip access-list extended ACL_GUEST_IN
 permit udp any eq 68 any eq 67
 permit icmp any any echo-reply
 permit udp any host 10.30.70.10 eq 53
 permit tcp any host 10.30.70.12 eq 443
 deny   ip any 10.30.0.0 0.0.255.255
 permit ip any any
exit
ip access-list extended ACL_CORP_IN
 permit udp any eq 68 any eq 67
 permit icmp any any echo-reply
 permit udp any host 10.30.70.10 eq 53
 permit tcp any 10.30.70.0 0.0.0.255 eq 443
 deny   ip any 10.30.99.0 0.0.0.255
 permit icmp any 10.30.0.0 0.0.255.255
 deny   ip any 10.30.0.0 0.0.255.255
 permit ip any any
exit
ip access-list extended ACL_MGMT_IN
 permit ip any any
exit
ip access-list extended ACL_WIFI_MHS_IN
 permit udp any eq 68 any eq 67
 permit icmp any any echo-reply
 permit udp any host 10.30.70.10 eq 53
 permit tcp any host 10.30.70.12 eq 443
 deny   ip any 10.30.0.0 0.0.255.255
 permit ip any any
exit
ip access-list extended ACL_ASRAMA_IN
 permit udp any eq 68 any eq 67
 permit icmp any any echo-reply
 permit udp any host 10.30.70.10 eq 53
 permit tcp any host 10.30.70.12 eq 443
 deny   ip any 10.30.0.0 0.0.255.255
 permit ip any any
exit
ip access-list extended ACL_AP_IN
 permit udp any eq 68 any eq 67
 permit udp any host 10.30.99.20 eq 5246
 permit udp any host 10.30.99.20 eq 5247
 permit icmp any any
 deny ip any any
exit
ip access-list extended ACL_DMZ_IN
 permit udp any eq 68 any eq 67
 permit icmp any any echo-reply
 permit udp any host 10.30.70.10 eq 53
 permit tcp any host 10.30.70.12 eq 443
 deny   ip any 10.30.0.0 0.0.255.255
 permit ip any any
exit
ip access-list extended ACL_LAB_INDUSTRI_IN
 permit icmp any host 10.30.110.1
 deny ip any any
exit
ip access-list extended ACL_CYBER_IN
 permit udp any eq 68 any eq 67
 permit icmp any any echo-reply
 permit udp any host 10.30.70.10 eq 53
 deny   ip any 10.30.0.0 0.0.255.255
 permit ip any any
exit
ip access-list standard ACL_VTY_MGMT
 permit host 10.30.99.30
exit

! ================= LACP ETHERCHANNEL (Po1 dulu, lalu member) =================
interface Port-channel1
 description Core-to-Core EtherChannel (carries VLAN 100)
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10-99,100,110,120,150
 switchport nonegotiate
exit
interface range GigabitEthernet0/1 - 2
 description LACP member to CORE-SW1
 shutdown
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10-99,100,110,120,150
 switchport nonegotiate
 channel-group 1 mode active
 no shutdown
exit

! ================= UPLINK KE ACCESS (Root Guard) =================
interface FastEthernet0/1
 description Trunk to ACC-F1 GigabitEthernet0/2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10,95,99,110
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
exit
interface FastEthernet0/2
 description Trunk to ACC-F2 GigabitEthernet0/2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 20,95,99,120
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
exit
interface FastEthernet0/3
 description Trunk to ACC-F3 GigabitEthernet0/2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 30,95,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
exit
interface FastEthernet0/4
 description Trunk to ACC-F4 GigabitEthernet0/2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 40,95,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
exit
interface FastEthernet0/5
 description Trunk to ACC-SHARED GigabitEthernet0/2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 50,60,70,71,80,90,95,99,11,21,31,41,61,150
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
exit
interface FastEthernet0/6
 description Trunk to ACC-LIB GigabitEthernet0/2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 60,95,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
exit
interface FastEthernet0/7
 description Trunk to ACC-ASRAMA GigabitEthernet0/2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 95,99
 switchport nonegotiate
 spanning-tree guard root
 no shutdown
exit
interface range FastEthernet0/8 - 23
 switchport mode access
 switchport access vlan 998
 shutdown
exit

! ================= ROUTED KE EDGE =================
interface FastEthernet0/24
 description Routed link to EDGE-R1 GigabitEthernet0/1
 no switchport
 ip address 10.30.100.5 255.255.255.252
 no shutdown
exit

! ================= SVI + HSRP + ACL =================
interface Vlan10
 description FTIM - HSRP standby
 ip address 10.30.10.3 255.255.255.0
 standby 10 ip 10.30.10.1
 standby 10 priority 100
 standby 10 preempt
 ip helper-address 10.30.70.10
 ip access-group ACL_FACULTY_IN in
 no shutdown
exit
interface Vlan20
 description FTDS - HSRP active
 ip address 10.30.20.3 255.255.255.0
 standby 20 ip 10.30.20.1
 standby 20 priority 110
 standby 20 preempt
 ip helper-address 10.30.70.10
 ip access-group ACL_FACULTY_IN in
 no shutdown
exit
interface Vlan30
 description FMPL - HSRP standby
 ip address 10.30.30.3 255.255.255.0
 standby 30 ip 10.30.30.1
 standby 30 priority 100
 standby 30 preempt
 ip helper-address 10.30.70.10
 ip access-group ACL_FACULTY_IN in
 no shutdown
exit
interface Vlan40
 description FBPI - HSRP active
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
 description SERVER_FARM - HSRP standby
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
 ip address 10.30.90.3 255.255.254.0
 standby 90 ip 10.30.90.1
 standby 90 priority 100
 standby 90 preempt
 ip helper-address 10.30.70.10
 ip access-group ACL_CORP_IN in
 no shutdown
exit
interface Vlan95
 description AP_MGMT - HSRP standby
 ip address 10.30.95.3 255.255.255.0
 standby 95 ip 10.30.95.1
 standby 95 priority 100
 standby 95 preempt
 ip access-group ACL_AP_IN in
 no shutdown
exit
interface Vlan99
 description MANAGEMENT - HSRP active
 ip address 10.30.99.3 255.255.255.0
 standby 99 ip 10.30.99.1
 standby 99 priority 110
 standby 99 preempt
 ip access-group ACL_MGMT_IN in
 no shutdown
exit
interface Vlan11
 description WIFI_MHS_F1 - HSRP standby
 ip address 10.30.128.3 255.255.252.0
 standby 11 ip 10.30.128.1
 standby 11 priority 100
 standby 11 preempt
 ip helper-address 10.30.70.10
 ip access-group ACL_WIFI_MHS_IN in
 no shutdown
exit
interface Vlan21
 description WIFI_MHS_F2 - HSRP active
 ip address 10.30.132.3 255.255.252.0
 standby 21 ip 10.30.132.1
 standby 21 priority 110
 standby 21 preempt
 ip helper-address 10.30.70.10
 ip access-group ACL_WIFI_MHS_IN in
 no shutdown
exit
interface Vlan31
 description WIFI_MHS_F3 - HSRP standby
 ip address 10.30.136.3 255.255.252.0
 standby 31 ip 10.30.136.1
 standby 31 priority 100
 standby 31 preempt
 ip helper-address 10.30.70.10
 ip access-group ACL_WIFI_MHS_IN in
 no shutdown
exit
interface Vlan41
 description WIFI_MHS_F4 - HSRP active
 ip address 10.30.140.3 255.255.252.0
 standby 41 ip 10.30.140.1
 standby 41 priority 110
 standby 41 preempt
 ip helper-address 10.30.70.10
 ip access-group ACL_WIFI_MHS_IN in
 no shutdown
exit
interface Vlan61
 description WIFI_PUSTAKA - HSRP active
 ip address 10.30.144.3 255.255.252.0
 standby 61 ip 10.30.144.1
 standby 61 priority 110
 standby 61 preempt
 ip helper-address 10.30.70.10
 ip access-group ACL_WIFI_MHS_IN in
 no shutdown
exit
interface Vlan71
 description DMZ - HSRP standby
 ip address 10.30.71.3 255.255.255.0
 standby 71 ip 10.30.71.1
 standby 71 priority 100
 standby 71 preempt
 ip helper-address 10.30.70.10
 ip access-group ACL_DMZ_IN in
 no shutdown
exit
interface Vlan110
 description LAB_INDUSTRI - HSRP standby
 ip address 10.30.110.3 255.255.255.0
 standby 110 ip 10.30.110.1
 standby 110 priority 100
 standby 110 preempt
 ip access-group ACL_LAB_INDUSTRI_IN in
 no shutdown
exit
interface Vlan120
 description CYBER_LAB - HSRP active
 ip address 10.30.120.3 255.255.255.0
 standby 120 ip 10.30.120.1
 standby 120 priority 110
 standby 120 preempt
 ip helper-address 10.30.70.10
 ip access-group ACL_CYBER_IN in
 no shutdown
exit
interface Vlan150
 description ASRAMA_INTL - HSRP active
 ip address 10.30.148.3 255.255.254.0
 standby 150 ip 10.30.148.1
 standby 150 priority 110
 standby 150 preempt
 ip helper-address 10.30.70.10
 ip access-group ACL_ASRAMA_IN in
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

---

**Blok 2 - IPv6 (paste setelah konfigurasi utama)**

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
exit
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

---


## 3. ACC-F1

2960-24TT · FTIM · VLAN 10, 95, 110 · 10 AP · PLC Lab Industri di F0/20 (static)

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
banner motd # 3TIMA Kampus A - Authorized Access Only #
vtp mode transparent
spanning-tree mode rapid-pvst

! ================= SSH + LINES =================
crypto key generate rsa general-keys modulus 1024
ip ssh version 2

line con 0
 exec-timeout 0 0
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
 name FTIM
vlan 95
 name AP_MGMT
vlan 110
 name LAB_INDUSTRI
vlan 99
 name MANAGEMENT
vlan 998
 name PARKING
vlan 999
 name NATIVE
exit

! ================= GLOBAL L2 SECURITY =================
ip dhcp snooping
ip dhcp snooping vlan 10,95,110
no ip dhcp snooping information option

! ================= MANAGEMENT =================
interface Vlan99
 description MANAGEMENT
 ip address 10.30.99.10 255.255.255.0
 no shutdown
exit
ip default-gateway 10.30.99.1

! ================= UPLINK KE CORE =================
interface GigabitEthernet0/1
 description Trunk to CORE-SW1
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10,95,99,110
 switchport nonegotiate
 ip dhcp snooping trust
 no shutdown
exit
interface GigabitEthernet0/2
 description Trunk to CORE-SW2
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10,95,99,110
 switchport nonegotiate
 ip dhcp snooping trust
 no shutdown
exit

! ================= PORT AP (VLAN 95) =================
interface FastEthernet0/1
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit
interface FastEthernet0/2
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit
interface FastEthernet0/3
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit
interface FastEthernet0/4
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit
interface FastEthernet0/5
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit
interface FastEthernet0/6
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit
interface FastEthernet0/7
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit
interface FastEthernet0/8
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit
interface FastEthernet0/9
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit
interface FastEthernet0/10
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit

! ================= PORT ENDPOINT =================
interface FastEthernet0/11
 description Endpoint - VLAN 10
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
exit
interface FastEthernet0/12
 description Endpoint - VLAN 10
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
exit
interface FastEthernet0/13
 description Endpoint - VLAN 10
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
exit
interface FastEthernet0/14
 description Endpoint - VLAN 10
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
exit
interface FastEthernet0/15
 description Endpoint - VLAN 10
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
exit
interface FastEthernet0/16
 description Endpoint - VLAN 10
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
exit
interface FastEthernet0/17
 description Endpoint - VLAN 10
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
exit
interface FastEthernet0/18
 description Endpoint - VLAN 10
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
exit
interface FastEthernet0/19
 description Endpoint - VLAN 10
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
exit

! ================= PORT KHUSUS =================
interface FastEthernet0/20
 description PLC / Lab Industri - static
 switchport mode access
 switchport access vlan 110
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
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

2960-24TT · FTDS · VLAN 20, 95, 120 · 10 AP · Cyber Lab di F0/20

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
banner motd # 3TIMA Kampus A - Authorized Access Only #
vtp mode transparent
spanning-tree mode rapid-pvst

! ================= SSH + LINES =================
crypto key generate rsa general-keys modulus 1024
ip ssh version 2

line con 0
 exec-timeout 0 0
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
 name FTDS
vlan 95
 name AP_MGMT
vlan 120
 name CYBER_LAB
vlan 99
 name MANAGEMENT
vlan 998
 name PARKING
vlan 999
 name NATIVE
exit

! ================= GLOBAL L2 SECURITY =================
ip dhcp snooping
ip dhcp snooping vlan 20,95,120
no ip dhcp snooping information option

! ================= MANAGEMENT =================
interface Vlan99
 description MANAGEMENT
 ip address 10.30.99.11 255.255.255.0
 no shutdown
exit
ip default-gateway 10.30.99.1

! ================= UPLINK KE CORE =================
interface GigabitEthernet0/1
 description Trunk to CORE-SW1
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 20,95,99,120
 switchport nonegotiate
 ip dhcp snooping trust
 no shutdown
exit
interface GigabitEthernet0/2
 description Trunk to CORE-SW2
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 20,95,99,120
 switchport nonegotiate
 ip dhcp snooping trust
 no shutdown
exit

! ================= PORT AP (VLAN 95) =================
interface FastEthernet0/1
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit
interface FastEthernet0/2
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit
interface FastEthernet0/3
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit
interface FastEthernet0/4
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit
interface FastEthernet0/5
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit
interface FastEthernet0/6
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit
interface FastEthernet0/7
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit
interface FastEthernet0/8
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit
interface FastEthernet0/9
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit
interface FastEthernet0/10
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit

! ================= PORT ENDPOINT =================
interface FastEthernet0/11
 description Endpoint - VLAN 20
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
 no shutdown
exit
interface FastEthernet0/12
 description Endpoint - VLAN 20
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
 no shutdown
exit
interface FastEthernet0/13
 description Endpoint - VLAN 20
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
 no shutdown
exit
interface FastEthernet0/14
 description Endpoint - VLAN 20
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
 no shutdown
exit
interface FastEthernet0/15
 description Endpoint - VLAN 20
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
 no shutdown
exit
interface FastEthernet0/16
 description Endpoint - VLAN 20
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
 no shutdown
exit
interface FastEthernet0/17
 description Endpoint - VLAN 20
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
 no shutdown
exit
interface FastEthernet0/18
 description Endpoint - VLAN 20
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
 no shutdown
exit
interface FastEthernet0/19
 description Endpoint - VLAN 20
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
 no shutdown
exit

! ================= PORT KHUSUS =================
interface FastEthernet0/20
 description Cyber Lab - Internet only
 switchport mode access
 switchport access vlan 120
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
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

2960-24TT · FMPL · VLAN 30, 95 · 10 AP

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
banner motd # 3TIMA Kampus A - Authorized Access Only #
vtp mode transparent
spanning-tree mode rapid-pvst

! ================= SSH + LINES =================
crypto key generate rsa general-keys modulus 1024
ip ssh version 2

line con 0
 exec-timeout 0 0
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
 name FMPL
vlan 95
 name AP_MGMT
vlan 99
 name MANAGEMENT
vlan 998
 name PARKING
vlan 999
 name NATIVE
exit

! ================= GLOBAL L2 SECURITY =================
ip dhcp snooping
ip dhcp snooping vlan 30,95
no ip dhcp snooping information option

! ================= MANAGEMENT =================
interface Vlan99
 description MANAGEMENT
 ip address 10.30.99.12 255.255.255.0
 no shutdown
exit
ip default-gateway 10.30.99.1

! ================= UPLINK KE CORE =================
interface GigabitEthernet0/1
 description Trunk to CORE-SW1
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 30,95,99
 switchport nonegotiate
 ip dhcp snooping trust
 no shutdown
exit
interface GigabitEthernet0/2
 description Trunk to CORE-SW2
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 30,95,99
 switchport nonegotiate
 ip dhcp snooping trust
 no shutdown
exit

! ================= PORT AP (VLAN 95) =================
interface FastEthernet0/1
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit
interface FastEthernet0/2
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit
interface FastEthernet0/3
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit
interface FastEthernet0/4
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit
interface FastEthernet0/5
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit
interface FastEthernet0/6
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit
interface FastEthernet0/7
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit
interface FastEthernet0/8
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit
interface FastEthernet0/9
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit
interface FastEthernet0/10
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit

! ================= PORT ENDPOINT =================
interface FastEthernet0/11
 description Endpoint - VLAN 30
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
 no shutdown
exit
interface FastEthernet0/12
 description Endpoint - VLAN 30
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
 no shutdown
exit
interface FastEthernet0/13
 description Endpoint - VLAN 30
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
 no shutdown
exit
interface FastEthernet0/14
 description Endpoint - VLAN 30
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
 no shutdown
exit
interface FastEthernet0/15
 description Endpoint - VLAN 30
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
 no shutdown
exit
interface FastEthernet0/16
 description Endpoint - VLAN 30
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
 no shutdown
exit
interface FastEthernet0/17
 description Endpoint - VLAN 30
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
 no shutdown
exit
interface FastEthernet0/18
 description Endpoint - VLAN 30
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
 no shutdown
exit
interface FastEthernet0/19
 description Endpoint - VLAN 30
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
 no shutdown
exit
interface FastEthernet0/20
 description Endpoint - VLAN 30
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
 no shutdown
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

2960-24TT · FBPI · VLAN 40, 95 · 10 AP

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
banner motd # 3TIMA Kampus A - Authorized Access Only #
vtp mode transparent
spanning-tree mode rapid-pvst

! ================= SSH + LINES =================
crypto key generate rsa general-keys modulus 1024
ip ssh version 2

line con 0
 exec-timeout 0 0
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
 name FBPI
vlan 95
 name AP_MGMT
vlan 99
 name MANAGEMENT
vlan 998
 name PARKING
vlan 999
 name NATIVE
exit

! ================= GLOBAL L2 SECURITY =================
ip dhcp snooping
ip dhcp snooping vlan 40,95
no ip dhcp snooping information option

! ================= MANAGEMENT =================
interface Vlan99
 description MANAGEMENT
 ip address 10.30.99.13 255.255.255.0
 no shutdown
exit
ip default-gateway 10.30.99.1

! ================= UPLINK KE CORE =================
interface GigabitEthernet0/1
 description Trunk to CORE-SW1
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 40,95,99
 switchport nonegotiate
 ip dhcp snooping trust
 no shutdown
exit
interface GigabitEthernet0/2
 description Trunk to CORE-SW2
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 40,95,99
 switchport nonegotiate
 ip dhcp snooping trust
 no shutdown
exit

! ================= PORT AP (VLAN 95) =================
interface FastEthernet0/1
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit
interface FastEthernet0/2
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit
interface FastEthernet0/3
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit
interface FastEthernet0/4
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit
interface FastEthernet0/5
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit
interface FastEthernet0/6
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit
interface FastEthernet0/7
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit
interface FastEthernet0/8
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit
interface FastEthernet0/9
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit
interface FastEthernet0/10
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit

! ================= PORT ENDPOINT =================
interface FastEthernet0/11
 description Endpoint - VLAN 40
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
 no shutdown
exit
interface FastEthernet0/12
 description Endpoint - VLAN 40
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
 no shutdown
exit
interface FastEthernet0/13
 description Endpoint - VLAN 40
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
 no shutdown
exit
interface FastEthernet0/14
 description Endpoint - VLAN 40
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
 no shutdown
exit
interface FastEthernet0/15
 description Endpoint - VLAN 40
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
 no shutdown
exit
interface FastEthernet0/16
 description Endpoint - VLAN 40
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
 no shutdown
exit
interface FastEthernet0/17
 description Endpoint - VLAN 40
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
 no shutdown
exit
interface FastEthernet0/18
 description Endpoint - VLAN 40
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
 no shutdown
exit
interface FastEthernet0/19
 description Endpoint - VLAN 40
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
 no shutdown
exit
interface FastEthernet0/20
 description Endpoint - VLAN 40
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
 no shutdown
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

2960-24TT · admin, server, DMZ, WLC, 4 AP · F0/2 trunk WLC native 99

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
banner motd # 3TIMA Kampus A - Authorized Access Only #
vtp mode transparent
spanning-tree mode rapid-pvst

! ================= SSH + LINES =================
crypto key generate rsa general-keys modulus 1024
ip ssh version 2

line con 0
 exec-timeout 0 0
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
vlan 71
 name DMZ
vlan 80
 name GUEST
vlan 90
 name WLAN_CORP
vlan 95
 name AP_MGMT
vlan 99
 name MANAGEMENT
vlan 11
 name WIFI_MHS_F1
vlan 21
 name WIFI_MHS_F2
vlan 31
 name WIFI_MHS_F3
vlan 41
 name WIFI_MHS_F4
vlan 61
 name WIFI_PUSTAKA
vlan 150
 name ASRAMA_INTL
vlan 998
 name PARKING
vlan 999
 name NATIVE
exit

! ================= GLOBAL L2 SECURITY =================
ip dhcp snooping
ip dhcp snooping vlan 50,60,70,71,80,90,95,99,11,21,31,41,61,150
no ip dhcp snooping information option

! ================= MANAGEMENT =================
interface Vlan99
 description MANAGEMENT
 ip address 10.30.99.14 255.255.255.0
 no shutdown
exit
ip default-gateway 10.30.99.1

! ================= UPLINK KE CORE =================
interface GigabitEthernet0/1
 description Trunk to CORE-SW1
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 50,60,70,71,80,90,95,99,11,21,31,41,61,150
 switchport nonegotiate
 ip dhcp snooping trust
 no shutdown
exit
interface GigabitEthernet0/2
 description Trunk to CORE-SW2
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 50,60,70,71,80,90,95,99,11,21,31,41,61,150
 switchport nonegotiate
 ip dhcp snooping trust
 no shutdown
exit

! ================= PORT TRUNK KHUSUS =================
interface FastEthernet0/2
 description WLC 10.30.99.20 - trunk native 99
 switchport mode trunk
 switchport trunk native vlan 99
 switchport trunk allowed vlan 11,21,31,41,61,80,90,99,150
 switchport nonegotiate
 ip dhcp snooping trust
 no shutdown
exit

! ================= PORT AP (VLAN 95) =================
interface FastEthernet0/5
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit
interface FastEthernet0/6
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit
interface FastEthernet0/10
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit
interface FastEthernet0/11
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit

! ================= PORT KHUSUS =================
interface FastEthernet0/1
 description DHCP-DNS-SRV 10.30.70.10
 switchport mode access
 switchport access vlan 70
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 ip dhcp snooping trust
 no shutdown
exit
interface FastEthernet0/3
 description PC-ADMIN
 switchport mode access
 switchport access vlan 50
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 switchport port-security
 switchport port-security maximum 1
 switchport port-security mac-address sticky
 switchport port-security violation shutdown
 ip dhcp snooping limit rate 15
 no shutdown
exit
interface FastEthernet0/4
 description PC-LIB
 switchport mode access
 switchport access vlan 60
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 switchport port-security
 switchport port-security maximum 1
 switchport port-security mac-address sticky
 switchport port-security violation shutdown
 ip dhcp snooping limit rate 15
 no shutdown
exit
interface FastEthernet0/7
 description WEB-SRV 10.30.70.12
 switchport mode access
 switchport access vlan 70
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit
interface FastEthernet0/8
 description PC-MGMT 10.30.99.30
 switchport mode access
 switchport access vlan 99
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 switchport port-security
 switchport port-security maximum 1
 switchport port-security mac-address sticky
 switchport port-security violation shutdown
 ip dhcp snooping limit rate 15
 no shutdown
exit
interface FastEthernet0/9
 description DMZ-SRV 10.30.71.10
 switchport mode access
 switchport access vlan 71
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit

! ================= UNUSED =================
interface range FastEthernet0/12 - 24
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

## 7A. ACC-LIB

2960-24TT · perpustakaan · VLAN 60, 95 · 6 AP · F0/1-F0/6 AP

```text
enable
configure terminal

! ================= BASE =================
hostname ACC-LIB
no ip domain-lookup
ip domain-name 3tima.test
service password-encryption
service timestamps debug datetime msec
service timestamps log datetime msec
enable secret class
username admin privilege 15 secret class
banner motd # 3TIMA Kampus A - Authorized Access Only #
vtp mode transparent
spanning-tree mode rapid-pvst

! ================= SSH + LINES =================
crypto key generate rsa general-keys modulus 1024
ip ssh version 2

line con 0
 exec-timeout 0 0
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
vlan 60
 name LIBRARY
vlan 95
 name AP_MGMT
vlan 99
 name MANAGEMENT
vlan 998
 name PARKING
vlan 999
 name NATIVE
exit

! ================= GLOBAL L2 SECURITY =================
ip dhcp snooping
ip dhcp snooping vlan 60,95
no ip dhcp snooping information option

! ================= MANAGEMENT =================
interface Vlan99
 description MANAGEMENT
 ip address 10.30.99.15 255.255.255.0
 no shutdown
exit
ip default-gateway 10.30.99.1

! ================= UPLINK KE CORE =================
interface GigabitEthernet0/1
 description Trunk to CORE-SW1
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 60,95,99
 switchport nonegotiate
 ip dhcp snooping trust
 no shutdown
exit
interface GigabitEthernet0/2
 description Trunk to CORE-SW2
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 60,95,99
 switchport nonegotiate
 ip dhcp snooping trust
 no shutdown
exit

! ================= PORT AP (VLAN 95) =================
interface FastEthernet0/1
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit
interface FastEthernet0/2
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit
interface FastEthernet0/3
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit
interface FastEthernet0/4
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit
interface FastEthernet0/5
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit
interface FastEthernet0/6
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit

! ================= PORT ENDPOINT =================
interface FastEthernet0/7
 description Endpoint - VLAN 60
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
interface FastEthernet0/8
 description Endpoint - VLAN 60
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
interface FastEthernet0/9
 description Endpoint - VLAN 60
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
interface FastEthernet0/10
 description Endpoint - VLAN 60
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
interface FastEthernet0/11
 description Endpoint - VLAN 60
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
interface FastEthernet0/12
 description Endpoint - VLAN 60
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
interface FastEthernet0/13
 description Endpoint - VLAN 60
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
interface FastEthernet0/14
 description Endpoint - VLAN 60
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
interface FastEthernet0/15
 description Endpoint - VLAN 60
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
interface FastEthernet0/16
 description Endpoint - VLAN 60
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
interface FastEthernet0/17
 description Endpoint - VLAN 60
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
interface FastEthernet0/18
 description Endpoint - VLAN 60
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
interface FastEthernet0/19
 description Endpoint - VLAN 60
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
interface FastEthernet0/20
 description Endpoint - VLAN 60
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

## 7B. ACC-ASRAMA

2960-24TT · asrama internasional · VLAN 95 · 6 AP

```text
enable
configure terminal

! ================= BASE =================
hostname ACC-ASRAMA
no ip domain-lookup
ip domain-name 3tima.test
service password-encryption
service timestamps debug datetime msec
service timestamps log datetime msec
enable secret class
username admin privilege 15 secret class
banner motd # 3TIMA Kampus A - Authorized Access Only #
vtp mode transparent
spanning-tree mode rapid-pvst

! ================= SSH + LINES =================
crypto key generate rsa general-keys modulus 1024
ip ssh version 2

line con 0
 exec-timeout 0 0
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
vlan 95
 name AP_MGMT
vlan 99
 name MANAGEMENT
vlan 998
 name PARKING
vlan 999
 name NATIVE
exit

! ================= GLOBAL L2 SECURITY =================
ip dhcp snooping
ip dhcp snooping vlan 95
no ip dhcp snooping information option

! ================= MANAGEMENT =================
interface Vlan99
 description MANAGEMENT
 ip address 10.30.99.16 255.255.255.0
 no shutdown
exit
ip default-gateway 10.30.99.1

! ================= UPLINK KE CORE =================
interface GigabitEthernet0/1
 description Trunk to CORE-SW1
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 95,99
 switchport nonegotiate
 ip dhcp snooping trust
 no shutdown
exit
interface GigabitEthernet0/2
 description Trunk to CORE-SW2
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 95,99
 switchport nonegotiate
 ip dhcp snooping trust
 no shutdown
exit

! ================= PORT AP (VLAN 95) =================
interface FastEthernet0/1
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit
interface FastEthernet0/2
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit
interface FastEthernet0/3
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit
interface FastEthernet0/4
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit
interface FastEthernet0/5
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit
interface FastEthernet0/6
 description AP - access VLAN 95
 switchport mode access
 switchport access vlan 95
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
exit

! ================= UNUSED =================
interface range FastEthernet0/7 - 24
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

2911 · PAT outside G0/2 · static NAT DMZ · return route per HSRP group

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
banner motd # 3TIMA Kampus A Edge - Authorized Access Only #

! ================= SSH + LINES =================
crypto key generate rsa general-keys modulus 1024
ip ssh version 2

line con 0
 exec-timeout 0 0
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
! Static NAT for DMZ HTTPS (PT 9.0.1 rejects interface form; explicit global address accepted)
ip nat inside source static tcp 10.30.71.10 443 203.0.113.2 443

! ================= DEFAULT ROUTE KE ISP =================
ip route 0.0.0.0 0.0.0.0 203.0.113.1

! ================= RETURN ROUTE UTAMA (AD 1) =================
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

! ================= RETURN ROUTE FLOATING (AD 5) =================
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

## 9. ISP-R1

2911 · console-only · link ke ISP-R1-B dan INET-SRV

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
 exec-timeout 0 0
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
interface GigabitEthernet0/2
 description To ISP-R1-B G0/1
 ip address 203.0.113.9 255.255.255.252
 no shutdown
exit

ip route 203.0.113.4 255.255.255.252 203.0.113.10

end
write memory
```

---

## 10. Verifikasi

**Core (CORE-SW1 dan CORE-SW2)**

```text
show etherchannel summary
show etherchannel port-channel
show cdp neighbors
show standby brief
show ip interface brief
show ip route
show interfaces trunk
show spanning-tree root
show spanning-tree inconsistentports
show ip access-lists
show ip dhcp pool
show ip dhcp binding
show sdm prefer
```

Yang diharapkan: Po1 `SU` dengan Gi0/1 dan Gi0/2 `P`; native VLAN 999 di Po1, F0/1-F0/7 core, dan Gi0/1-Gi0/2 access switch. `show etherchannel port-channel` harus menampilkan Po1 dan member yang sama. Status live 2026-12-10: Po1 masih `SD` (member `I`); selesaikan V35 sebelum klaim baseline lulus. `show cdp neighbors` menampilkan uplink di port Gig access switch. `show spanning-tree inconsistentports` kosong. HSRP Active/Standby sesuai tabel: CORE-SW1 aktif untuk 10, 11, 30, 31, 50, 70, 71, 90, 95, 110; CORE-SW2 aktif untuk 20, 21, 40, 41, 60, 61, 80, 99, 120, 150. Default route AD 1 via EDGE dan AD 10 via peer core.

**IPv6 (setelah SDM dual dan reload)**

```text
show ipv6 interface brief
show ipv6 interface vlan 10
show ipv6 interface vlan 20
show ipv6 access-list
```

VLAN 10 dan 20 sudah punya bukti lama. VLAN 30-60 berstatus Planned; uji setelah diterapkan. Kalau klien tidak dapat alamat otomatis, catat limitasi V5. Jangan klaim IPv6 VLAN 30-60 aktif tanpa bukti klien. `ipv6 nd ra suppress` dan `ipv6 traffic-filter` terverifikasi live PT 9.0.1 pada CORE-SW1/CORE-SW2.

**Access switch (semua switch Kampus A)**

```text
show vlan brief
show interfaces trunk
show cdp neighbors
show ip dhcp snooping
show ip dhcp snooping binding
show port-security
show spanning-tree summary
```

Periksa khusus:
- Port AP harus access VLAN 95 dan tidak punya port-security.
- Trunk access biasa tidak boleh membawa VLAN 11, 21, 31, 41, 61, 150.
- ACC-LIB dan ACC-ASRAMA harus reachable di `10.30.99.15` dan `10.30.99.16`.
- `ip dhcp snooping`, `no ip dhcp snooping information option`, dan `show ip dhcp snooping` terverifikasi live PT 9.0.1.
- PT 9.0.1 tidak mendukung `errdisable recovery` maupun `show errdisable recovery`; pulihkan port dengan `shutdown` lalu `no shutdown` (V34).

**WLC dan AP**

1. Dari PC-MGMT, buka `https://10.30.99.20`.
2. Cek Wireless > Access Points: AP harus joined.
3. Cek dynamic interface untuk VLAN 11, 21, 31, 41, 61, 80, 90, 150.
4. Dari klien Wi-Fi, cek `ipconfig`: alamat harus dari VLAN sesuai gedung, gateway `.1`.
5. Kalau AP tidak joined, cek `AP_POOL`, option 150, dan trunk WLC. Catat limitasi V22 bila AP join lintas VLAN gagal.

**EDGE-R1 dan ISP-R1**

```text
show ip interface brief
show ip route
show ip nat translations
show ip nat statistics
```

Jalankan `show ip nat translations` sambil ping `198.51.100.10` dari klien kampus. `show ip nat statistics` terverifikasi live PT 9.0.1. Untuk DMZ, bentuk eksplisit `ip nat inside source static tcp 10.30.71.10 443 203.0.113.2 443` diterima dan tampil sebagai `tcp 203.0.113.2:443 10.30.71.10:443`; uji HTTPS end-to-end dari INET-SRV masih Pending (EXP-08).

**Tes SSH**

Dari PC-MGMT (harus berhasil):

```text
ssh -l admin 10.30.99.2
ssh -l admin 10.30.100.2
```

Dari PC-F1 (harus gagal):

```text
ssh -l admin 10.30.99.2
ssh -l admin 10.30.100.2
```

Kalau tes dari PC-F1 masih berhasil, `access-class` VTY belum aktif.

---

## 11. Limitasi dan Fallback Fitur

| Fitur | Kondisi | Fallback |
|---|---|---|
| `ipv6 dhcp pool`, `ipv6 nd prefix ... no-autoconfig` | Ditolak di core walau SDM dual | VLAN IPv6 memakai SLAAC. Catat V5 |
| `ipv6 access-list` dan `ipv6 traffic-filter` | Diterima setelah SDM `dual-ipv4-and-ipv6`; terverifikasi live PT 9.0.1 untuk VLAN 10/20 | Untuk VLAN 30-60, uji ulang. Kalau ditolak, catat limitasi |
| `ipv6 unicast-routing` setelah reload | Image PT tidak mendukung | Lewati baris IPv6 dan catat limitasi |
| `channel-group 1 mode active` | Live 2026-12-10: Po1 tetap `SD` dengan member `I` walau config kedua core identik; dicurigai bug LACP PT 9.0.1 atau kabel/port | Re-seat Gi0/1-2, reset T1, reload kedua core. Jika tetap `SD`, `mode on` hanya fallback terakhir (bukan LACP); catat V35 |
| `ip dhcp snooping ...` | Terverifikasi live PT 9.0.1 pada ACC-F1 (2960-24TT) | Jangan hapus; jika model lain menolak, catat limitasi |
| `spanning-tree guard root` | Tidak tersedia di beberapa model | Hapus dan catat |
| `errdisable recovery ...` | Ditolak PT 9.0.1 pada 2960-24TT; `show errdisable recovery` tidak memberi output | Pulihkan port manual dengan `shutdown` lalu `no shutdown`; catat V34 |
| `ip nat inside source list 1 ... overload` | NAT tidak didukung | Route statis di ISP-R1 dan catat |
| `option 150 ip 10.30.99.20` | Tidak didukung | IP statis AP dan controller address manual |
| `crypto key generate ...` | Meminta ukuran modulus | Ketik `1024` lalu Enter |
| Static NAT DMZ | Bentuk `interface` ditolak PT 9.0.1; bentuk alamat global `203.0.113.2` diterima | Pertahankan bentuk eksplisit; uji HTTPS end-to-end; catat V21 |
| AP join VLAN 95 ke WLC VLAN 99 | PT bisa menolak lintas VLAN | Kembalikan AP ke VLAN 99, perluas `MGMT_AP` ke `.100-.199`, catat V22 |
| AP group | PT bisa tidak mendukung | SSID per gedung hanya untuk demo; catat V23 |
| FlexConnect | Hanya desain | Tidak disimulasikan; catat V24 |
| PoE di 2960-24TT | Tidak ada | AP diberi daya terpisah; catat V25 |
| Kapasitas WLC A | 2.850 dari 3.000 klien | WLC HA atau model lebih besar; catat V26 |
| Uplink ACC-LAUT-B | Hanya satu | Link cadangan di produksi; catat V27 |
| Satu switch per gedung | PT hanya satu switch | Stack di produksi; catat V28 |
| Rate limit guest/asrama | Tidak disimulasikan | Desain QoS di WLC; catat V29 |
| WLC HA | Tidak disimulasikan | Catat V30 |
| VLAN IPv6 di luar 10-60 | IPv4 only | Catat V31 |
| AP outdoor dan fiber | Dokumentasi saja | Catat V32 |
| Kapasitas 1.000+ pengguna | Dihitung, bukan ribuan klien PT | Catat V33 |

---

## 12. Melepas Policy Sementara (untuk Troubleshooting)

Jalankan di **kedua core**. Ini hanya melepas ACL dari SVI. Definisi ACL tetap ada.

```text
configure terminal
interface Vlan10
 no ip access-group ACL_FACULTY_IN in
exit
interface Vlan11
 no ip access-group ACL_WIFI_MHS_IN in
exit
interface Vlan20
 no ip access-group ACL_FACULTY_IN in
exit
interface Vlan21
 no ip access-group ACL_WIFI_MHS_IN in
exit
interface Vlan30
 no ip access-group ACL_FACULTY_IN in
exit
interface Vlan31
 no ip access-group ACL_WIFI_MHS_IN in
exit
interface Vlan40
 no ip access-group ACL_FACULTY_IN in
exit
interface Vlan41
 no ip access-group ACL_WIFI_MHS_IN in
exit
interface Vlan50
 no ip access-group ACL_ADMIN_IN in
exit
interface Vlan60
 no ip access-group ACL_LIBRARY_IN in
exit
interface Vlan61
 no ip access-group ACL_WIFI_MHS_IN in
exit
interface Vlan71
 no ip access-group ACL_DMZ_IN in
exit
interface Vlan80
 no ip access-group ACL_GUEST_IN in
exit
interface Vlan90
 no ip access-group ACL_CORP_IN in
exit
interface Vlan95
 no ip access-group ACL_AP_IN in
exit
interface Vlan99
 no ip access-group ACL_MGMT_IN in
exit
interface Vlan110
 no ip access-group ACL_LAB_INDUSTRI_IN in
exit
interface Vlan120
 no ip access-group ACL_CYBER_IN in
exit
interface Vlan150
 no ip access-group ACL_ASRAMA_IN in
exit
end
```

Setelah konektivitas normal, pasang lagi dengan urutan yang sama, ganti `no ip access-group` menjadi `ip access-group ... in`, lalu `write memory`.

Untuk melepas pembatasan SSH:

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

Untuk memasangnya lagi, ganti `no access-class` dengan `access-class`.

---

## 13. Troubleshooting: Po1 SD, Native VLAN Mismatch, Root Guard, HSRP Flapping

Tiga gejala ini biasanya muncul bersamaan. Perbaiki berurutan: T1, T2, T3.

### T1. `Po1(SD)` dan Gi0/1-2 berstatus `s`

`show etherchannel summary` harus menampilkan `Po1(SU)` dengan Gi0/1 dan Gi0/2 `(P)`; `show etherchannel port-channel` harus menampilkan Po1 dan member yang sama. `SD` berarti Po1 down dan member di-suspend.

1. Pastikan kedua core sudah dipaste dan kabel cocok (Gi0/1 ke Gi0/1, Gi0/2 ke Gi0/2).
2. Pastikan konfigurasi Po1 dan member identik: encapsulation, mode, native VLAN 999, allowed VLAN `10-99,100,110,120,150`.
3. Reset bila perlu:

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
 switchport trunk allowed vlan 10-99,100,110,120,150
 switchport nonegotiate
exit
interface range GigabitEthernet0/1 - 2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10-99,100,110,120,150
 switchport nonegotiate
 channel-group 1 mode active
 no shutdown
exit
end
```

Kalau `no interface Port-channel1` ditolak, lewati. Kalau masih `SD`, gunakan `channel-group 1 mode on` di kedua core dan catat bahwa itu bukan LACP.

### T2. `%CDP-4-NATIVE_VLAN_MISMATCH` pada F0/1 sampai F0/7

Log ini berarti sisi core memakai native VLAN 999, sedangkan perangkat seberang masih native VLAN 1. Paste access switch lengkap, lalu cek `show interfaces trunk` di access switch: native VLAN harus 999 di Gi0/1 dan Gi0/2. Kalau tetangga muncul di `Fas 0/x`, pindahkan kabel ke port Gig sesuai tabel.

### T3. Root Guard `root-inconsistent` dan HSRP flapping

Biasanya akibat T1 dan T2. Selesaikan keduanya dulu. Cek `show spanning-tree inconsistentports`; kalau port masih root-inconsistent, bounce F0/1-F0/7 di kedua core:

```text
configure terminal
interface range FastEthernet0/1 - 7
 shutdown
 no shutdown
exit
end
```

Tunggu 30-50 detik, lalu `show standby brief` harus stabil.

---

## 14. Inter-Campus Link ke Kampus B (ISP-R1 ↔ ISP-R1-B)

Kampus A dan Kampus B tersambung lewat ISP-R1 Gi0/2 dan ISP-R1-B Gi0/1. Konfigurasi final kedua router sudah ada di bagian 9 dokumen ini dan di CLI Kampus B. Tidak ada patch tambahan.

### 14.1 Parameter link

| Link | Subnet | Alamat |
|---|---|---|
| EDGE-R1-B G0/2 ↔ ISP-R1-B G0/0 | `203.0.113.4/30` | ISP-R1-B `.5`, EDGE-R1-B `.6` |
| ISP-R1 G0/2 ↔ ISP-R1-B G0/1 | `203.0.113.8/30` | ISP-R1 `.9`, ISP-R1-B `.10` |

Kedua link memakai kabel copper cross-over. Masing-masing kampus melakukan PAT di edge-nya sendiri. ISP-R1 punya route `203.0.113.4/30` via `203.0.113.10`; ISP-R1-B punya route `198.51.100.0/24` via `203.0.113.9`. Tidak ada akses privat `10.30.x.x` ↔ `10.31.x.x`; itu disengaja. IPv6 tidak dirutekan antar-kampus.

### 14.2 Verifikasi

```text
! Di ISP-R1-B
show ip interface brief
show ip route
ping 203.0.113.9
ping 198.51.100.10

! Di ISP-R1
show ip interface brief
show ip route 203.0.113.4
ping 203.0.113.10

! Di EDGE-R1-B
show ip route 0.0.0.0
show ip nat translations
ping 203.0.113.5
```

Yang diharapkan: kedua ujung link `up/up`; ISP-R1-B punya route ke `198.51.100.0/24`; ISP-R1 punya route ke `203.0.113.4/30`; EDGE-R1-B punya default via `203.0.113.5`; ping dari klien Kampus B ke `198.51.100.10` berhasil dan NAT menampilkan `10.31.x.x` ke `203.0.113.6`; ping privat antar-kampus gagal.

### 14.3 Jebakan

1. `Gi0/0` dan `Gi0/1` di edge harus `ip nat inside`; `Gi0/2` harus `ip nat outside`.
2. Dua route kunci harus ada: `203.0.113.4/30` di ISP-R1 dan `198.51.100.0/24` di ISP-R1-B.
3. Jangan menambah route privat kampus di ISP. Itu merusak model ISP.
4. Kalau NAT overload ditolak, gunakan route statis dan catat sebagai limitasi.
5. Internet Kampus B bergantung pada satu link ISP-R1-B ↔ ISP-R1, satu INET-SRV, dan ISP-R1 Kampus A. Catat di SPOF register.

## 15. Pengerasan Akhir: Mengembalikan Timeout Console

Selama build dan pengujian, `line con 0` di semua device IOS memakai `exec-timeout 0 0` (tanpa batas). Alasannya: dengan `exec-timeout 5 0` console logout setelah 5 menit idle dan kembali ke `Username:`, sehingga tool otomasi gagal dengan `gagal_precondition` dan kamu harus login ulang tiap kali troubleshooting. Nilai akhir yang dipakai sebagai hardening adalah `exec-timeout 5 0` (VTY tidak berubah, tetap `5 0`).

Pasang blok ini di SEMUA device IOS (22 device kedua kampus) hanya setelah semua verifikasi selesai dan tidak ada troubleshooting lagi:

```text
line con 0
 exec-timeout 5 0
exit
write memory
```

Setelah blok ini dipasang, console kembali logout setelah 5 menit idle. Simpan checkpoint akhir setelah langkah ini dan catat di log build bahwa nilai akhir adalah `5 0`.


---

*Akhir dokumen - konfigurasi final per device Kampus A.*
