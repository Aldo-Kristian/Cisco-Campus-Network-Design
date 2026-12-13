# VLAN and IP Addressing Plan

> **Singkatan:** WLC = Wireless LAN Controller (pengendali Wi-Fi); VLAN = Virtual Local Area Network; ACL = Access Control List (daftar kendali akses); DHCP = Dynamic Host Configuration Protocol; DNS = Domain Name System; HSRP = Hot Standby Router Protocol; DMZ = Demilitarized Zone (zona terisolasi); PoE = Power over Ethernet; PLC = Programmable Logic Controller; SSID = Service Set Identifier (nama Wi-Fi).

**Project:** 3TIMA Campus Network  
**Document ID:** NET-ADDR-001  
**Version:** 1.5
**Date:** 5 December 2026
**Architecture:** Collapsed Core / Two-Tier Enterprise Campus, two independent campuses
**IPv4 Supernets:** `10.30.0.0/16` (Batam) and `10.31.0.0/16` (Tanjungpinang)
**IPv6 Prefixes:** `2001:db8:3000::/48` (Batam) and `2001:db8:3001::/48` (Tanjungpinang)
**Status:** Approved addressing baseline for two campuses; pending implementation validation
**Reference:** `project-requirements.md` 1.4, `network-architecture.md`, `logical-topology.md`, `physical-topology.md`, `00-Foundation/02-kapasitas.md`, `00-Foundation/04-wireless.md`

---

## 1. Purpose

This document defines the VLAN structure and IP addressing scheme for both 3TIMA campuses.

It provides:

- Logical network segmentation for four faculties per campus and shared campus services.
- Consistent IPv4 and IPv6 addressing.
- Standardized default gateway allocation.
- Centralized IPv4 DHCP addressing with DNS service.
- IPv6 SLAAC on VLAN 10, 20, 30, 40, 50 and 60.
- Dedicated AP management, network management, and infrastructure segments.
- Routed transit, external test network and NAT/PAT.
- Complete address register for every routed link and device.
- Address allocation guidelines for future expansion.

All network devices and endpoints must follow this addressing plan.

## 2. Network Segmentation Overview

Common VLANs:

| VLAN | Name | Batam | Tanjungpinang | Purpose |
|---:|---|---|---|---|
| 10 | KABEL-FTIM / KABEL-FKP | 10.30.10.0/24 | 10.31.10.0/24 | Wired faculty 1 |
| 20 | KABEL-FTDS / KABEL-FPP | 10.30.20.0/24 | 10.31.20.0/24 | Wired faculty 2 |
| 30 | KABEL-FMPL / KABEL-FAPP | 10.30.30.0/24 | 10.31.30.0/24 | Wired faculty 3 |
| 40 | KABEL-FBPI / KABEL-FKBM | 10.30.40.0/24 | 10.31.40.0/24 | Wired faculty 4 |
| 50 | KABEL-ADMINISTRASI | 10.30.50.0/24 | 10.31.50.0/24 | Administration |
| 60 | KABEL-PERPUSTAKAAN | 10.30.60.0/24 | 10.31.60.0/24 | Library computers |
| 70 | SERVER-INTERNAL | 10.30.70.0/24 | 10.31.70.0/24 | Campus servers |
| 80 | WIFI-TAMU | 10.30.80.0/24 | 10.31.80.0/23 | Guest wireless |
| 90 | WIFI-STAF | 10.30.90.0/23 | 10.31.90.0/23 | Staff wireless |
| 95 | MANAJEMEN-AP | 10.30.95.0/24 | 10.31.95.0/24 | AP management |
| 99 | MANAJEMEN-PERANGKAT | 10.30.99.0/24 | 10.31.99.0/24 | Network and WLAN management |
| 11 | WIFI-MAHASISWA-FTIM / WIFI-MAHASISWA-FKP | 10.30.128.0/22 | 10.31.128.0/22 | Student Wi-Fi, faculty 1 |
| 21 | WIFI-MAHASISWA-FTDS / WIFI-MAHASISWA-FPP | 10.30.132.0/22 | 10.31.132.0/22 | Student Wi-Fi, faculty 2 |
| 31 | WIFI-MAHASISWA-FMPL / WIFI-MAHASISWA-FAPP | 10.30.136.0/22 | 10.31.136.0/22 | Student Wi-Fi, faculty 3 |
| 41 | WIFI-MAHASISWA-FBPI / WIFI-MAHASISWA-FKBM | 10.30.140.0/22 | 10.31.140.0/22 | Student Wi-Fi, faculty 4 |
| 61 | WIFI-PERPUSTAKAAN | 10.30.144.0/22 | 10.31.144.0/23 | Library Wi-Fi |

Batam only:

| VLAN | Name | Subnet | Purpose |
|---:|---|---|---|
| 71 | SERVER-DMZ | 10.30.71.0/24 | Research and partner portal |
| 110 | LAB-INDUSTRI | 10.30.110.0/24 | PLC and robotics lab, static addressing |
| 120 | LAB-SIBER | 10.30.120.0/24 | Cyber range, Internet only |
| 150 | WIFI-ASRAMA | 10.30.148.0/23 | International dormitory Wi-Fi |

Tanjungpinang only:

| VLAN | Name | Subnet | Purpose |
|---:|---|---|---|
| 115 | STASIUN-LAUT | 10.31.115.0/24 | Sea station sensors and local lab |
| 150 | WIFI-ASRAMA-PUTRA | 10.31.148.0/22 | Male dormitory Wi-Fi |
| 151 | WIFI-ASRAMA-PUTRI | 10.31.152.0/22 | Female dormitory Wi-Fi |

Other VLANs:

| VLAN | Name | Subnet | Purpose |
|---:|---|---|---|
| 100 | TRANSIT-INTI | 10.30.100.8/30, 10.31.100.8/30 | Floating-default transit on Po1 |
| 998 | TIDAK-DIPAKAI | No user subnet | Unused ports |
| 999 | NATIVE-TRUNK | No user subnet | Trunk native VLAN |

**Security policy:**

- VLAN 1 must not be used for normal user access.
- VLAN 998 is reserved for unused switch ports.
- VLAN 999 is reserved as the native VLAN on trunks. **Exception:** the WLC trunk (`Batam-Access-Rektorat-IT` / `Tanjungpinang-Access-Rektorat-IT` F0/2) uses native VLAN 99 because the WLC 3504 sends management untagged (limitasi WLC mengirim management untagged (native VLAN 99)).
- VLAN 998 and VLAN 999 must not be used for ordinary client communication.
- VLAN 99 is reserved for infrastructure management.
- VLAN 95 is reserved for AP management.
- **VLAN 100 is carried only on Po1 and is not allowed on any access trunk.** No hosts, no HSRP, no DHCP, no STP root role.
- Wi-Fi client VLANs (11, 21, 31, 41, 61, 150, 151) are only on the WLC-to-core path. They are not configured on ordinary access switches and are not allowed on access trunk uplinks.

## 3. IPv4 Addressing Plan

Batam uses `10.30.0.0/16`; Tanjungpinang uses `10.31.0.0/16`. Each VLAN has a dedicated subnet. Wi-Fi client VLANs use /22 or /23; wired and service VLANs use /24.

| VLAN | Name | Subnet Batam | Subnet Tanjungpinang | Gateway | DHCP range |
|---:|---|---|---|---|---|
| 10 | KABEL-FTIM / KABEL-FKP | 10.30.10.0/24 | 10.31.10.0/24 | .1 | .21–.254 |
| 20 | KABEL-FTDS / KABEL-FPP | 10.30.20.0/24 | 10.31.20.0/24 | .1 | .21–.254 |
| 30 | KABEL-FMPL / KABEL-FAPP | 10.30.30.0/24 | 10.31.30.0/24 | .1 | .21–.254 |
| 40 | KABEL-FBPI / KABEL-FKBM | 10.30.40.0/24 | 10.31.40.0/24 | .1 | .21–.254 |
| 50 | KABEL-ADMINISTRASI | 10.30.50.0/24 | 10.31.50.0/24 | .1 | .21–.254 |
| 60 | KABEL-PERPUSTAKAAN | 10.30.60.0/24 | 10.31.60.0/24 | .1 | .21–.254 |
| 70 | SERVER-INTERNAL | 10.30.70.0/24 | 10.31.70.0/24 | .1 | Static servers |
| 80 | WIFI-TAMU | 10.30.80.0/24 | 10.31.80.0/23 | .1 | 10.30.80.21–10.30.80.254 / 10.31.80.21–10.31.81.254 |
| 90 | WIFI-STAF | 10.30.90.0/23 | 10.31.90.0/23 | .1 | 10.30.90.21–10.30.91.254 / 10.31.90.21–10.31.91.254 |
| 95 | MANAJEMEN-AP | 10.30.95.0/24 | 10.31.95.0/24 | .1 | .10–.250 |
| 99 | MANAJEMEN-PERANGKAT | 10.30.99.0/24 | 10.31.99.0/24 | .1 | Static |
| 11 | WIFI-MAHASISWA-FTIM / WIFI-MAHASISWA-FKP | 10.30.128.0/22 | 10.31.128.0/22 | .1 | 10.30.128.21–10.30.131.254 / 10.31.128.21–10.31.131.254 |
| 21 | WIFI-MAHASISWA-FTDS / WIFI-MAHASISWA-FPP | 10.30.132.0/22 | 10.31.132.0/22 | .1 | 10.30.132.21–10.30.135.254 / 10.31.132.21–10.31.135.254 |
| 31 | WIFI-MAHASISWA-FMPL / WIFI-MAHASISWA-FAPP | 10.30.136.0/22 | 10.31.136.0/22 | .1 | 10.30.136.21–10.30.139.254 / 10.31.136.21–10.31.139.254 |
| 41 | WIFI-MAHASISWA-FBPI / WIFI-MAHASISWA-FKBM | 10.30.140.0/22 | 10.31.140.0/22 | .1 | 10.30.140.21–10.30.143.254 / 10.31.140.21–10.31.143.254 |
| 61 | WIFI-PERPUSTAKAAN | 10.30.144.0/22 | 10.31.144.0/23 | .1 | 10.30.144.21–10.30.147.254 / 10.31.144.21–10.31.145.254 |

Batam only:

| VLAN | Name | Subnet | Gateway | DHCP range |
|---:|---|---|---|---|
| 71 | SERVER-DMZ | 10.30.71.0/24 | .1 | .21–.254 |
| 110 | LAB-INDUSTRI | 10.30.110.0/24 | .1 | Static .10–.200 |
| 120 | LAB-SIBER | 10.30.120.0/24 | .1 | .21–.254 |
| 150 | WIFI-ASRAMA | 10.30.148.0/23 | .1 | 10.30.148.21–10.30.149.254 |

Tanjungpinang only:

| VLAN | Name | Subnet | Gateway | DHCP range |
|---:|---|---|---|---|
| 115 | STASIUN-LAUT | 10.31.115.0/24 | .1 | .21–.254 |
| 150 | WIFI-ASRAMA-PUTRA | 10.31.148.0/22 | .1 | 10.31.148.21–10.31.151.254 |
| 151 | WIFI-ASRAMA-PUTRI | 10.31.152.0/22 | .1 | 10.31.152.21–10.31.155.254 |

VLAN 61 Kampus Tanjungpinang memakai `10.31.144.0/23` dengan mask `255.255.254.0`. HSRP VIP `10.31.144.1`, Tanjungpinang-Core-1 `.2`, Tanjungpinang-Core-2 `.3`, dan rentang DHCP `10.31.144.21–10.31.145.254`.

**VLAN 100 is a routed `/30` transit (`10.30.100.8/30` and `10.31.100.8/30`), not a `/24` user subnet**; see section 5.1. VLAN 998 and VLAN 999 have no IPv4 gateway addresses. VLAN 110 has no DHCP pool; its devices use static addresses from `.10` to `.200` and the HSRP gateway `.1`.

### 3.1 Default Gateway and HSRP Allocation

The two Layer 3 Core switches on each campus provide redundant default gateways using HSRP, subject to Packet Tracer device support.

| VLAN | Batam Active | Tanjungpinang Active |
|---:|---|---|
| 10, 30, 50, 70, 90, 95 | Batam-Core-1 | Tanjungpinang-Core-1 |
| 20, 40, 60, 80, 99 | Batam-Core-2 | Tanjungpinang-Core-2 |
| 11, 31 | Batam-Core-1 | Tanjungpinang-Core-1 |
| 21, 41, 61 | Batam-Core-2 | Tanjungpinang-Core-2 |
| 71, 110 | Batam-Core-1 | — |
| 120, 150 (Batam) | Batam-Core-2 | — |
| 115, 151 | — | Tanjungpinang-Core-1 |
| 150 (Tanjungpinang) | — | Tanjungpinang-Core-2 |

Convention per routed user/service VLAN:

| Address | Assignment |
|---|---|
| `.1` | HSRP virtual IP address |
| `.2` | Batam-Core-1 (or Tanjungpinang-Core-1) SVI address |
| `.3` | Batam-Core-2 (or Tanjungpinang-Core-2) SVI address |
| `.4 – .20` | Reserved infrastructure addresses |
| `.21 – end` | General host allocation range |

Example for VLAN 10:

| Device / Function | IPv4 Address |
|---|---|
| HSRP Virtual Gateway | 10.30.10.1 |
| Batam-Core-1 | 10.30.10.2 |
| Batam-Core-2 | 10.30.10.3 |
| Client Address Pool | 10.30.10.21 – 10.30.10.254 |

The same convention applies to other VLANs with the corresponding third octet. **VLAN 100 has no HSRP virtual address.** HSRP group numbers equal the VLAN ID. Preemption is enabled on all core switches. STP root placement follows the same active core for each VLAN.

### 3.2 Server Farm Address Allocation — VLAN 70

Batam, VLAN 70:

| Device / Service | IPv4 Address | Allocation |
|---|---|---|
| HSRP Gateway | 10.30.70.1 | Virtual |
| Batam-Core-1 | 10.30.70.2 | Static |
| Batam-Core-2 | 10.30.70.3 | Static |
| Batam-Server-DHCP-DNS (DHCPv4 + DNS) | 10.30.70.10 | Static |
| Dedicated DNS | 10.30.70.11 | Reserved (not built) |
| Batam-Server-Web-Portal (HTTPS portal) | 10.30.70.12 | Static |
| Batam-Server-Operasional (AAA/Syslog/NTP) | 10.30.70.13 | Reserved |
| Additional servers | 10.30.70.14 – 10.30.70.20 | Reserved |

Tanjungpinang, VLAN 70:

| Device / Service | IPv4 Address | Allocation |
|---|---|---|
| HSRP Gateway | 10.31.70.1 | Virtual |
| Tanjungpinang-Core-1 | 10.31.70.2 | Static |
| Tanjungpinang-Core-2 | 10.31.70.3 | Static |
| Tanjungpinang-Server-DHCP-DNS | 10.31.70.10 | Static |
| Tanjungpinang-Server-Web-Portal (HTTPS portal) | 10.31.70.12 | Static |
| Tanjungpinang-Server-Operasional | 10.31.70.13 | Reserved |

Batam, VLAN 71 DMZ:

| Device / Service | IPv4 Address | Allocation |
|---|---|---|
| HSRP Gateway | 10.30.71.1 | Virtual |
| Batam-Core-1 | 10.30.71.2 | Static |
| Batam-Core-2 | 10.30.71.3 | Static |
| Batam-Server-Portal-Riset-DMZ | 10.30.71.10 | Static |
| Reserved | 10.30.71.11 – 10.30.71.20 | Future DMZ services |

- **DNS is active on `.10`.** Clients use `10.30.70.10` or `10.31.70.10` as DNS.
- `.11` remains reserved for a future dedicated DNS server.
- `.13` is the Batam-Server-Operasional expansion slot.
- The dedicated DNS address must not be configured as a working DNS service until an actual DNS server is deployed and tested.
- The DMZ server is reachable from outside through a static NAT port forward on Batam-Edge using the explicit outside address `203.0.113.2:443` (PT 9.0.1 rejects the `interface` form). It cannot initiate connections to client VLANs.

### 3.3 DHCPv4 Allocation

IPv4 client devices obtain their configuration from the campus DHCP server in VLAN 70: `10.30.70.10` on Batam and `10.31.70.10` on Tanjungpinang.

**Server-PT Start-IP method:** Server-PT has no exclusion list, so the pool Start IP is `.21`. One pool is created per client VLAN.

| VLAN | Batam network | Tanjungpinang network | Gateway | DNS |
|---:|---|---|---|---|
| 10 | 10.30.10.0/24 | 10.31.10.0/24 | .1 | .70.10 |
| 20 | 10.30.20.0/24 | 10.31.20.0/24 | .1 | .70.10 |
| 30 | 10.30.30.0/24 | 10.31.30.0/24 | .1 | .70.10 |
| 40 | 10.30.40.0/24 | 10.31.40.0/24 | .1 | .70.10 |
| 50 | 10.30.50.0/24 | 10.31.50.0/24 | .1 | .70.10 |
| 60 | 10.30.60.0/24 | 10.31.60.0/24 | .1 | .70.10 |
| 80 | 10.30.80.0/24 | 10.31.80.0/23 | .1 | .70.10 |
| 90 | 10.30.90.0/23 | 10.31.90.0/23 | .1 | .70.10 |
| 11 | 10.30.128.0/22 | 10.31.128.0/22 | .1 | .70.10 |
| 21 | 10.30.132.0/22 | 10.31.132.0/22 | .1 | .70.10 |
| 31 | 10.30.136.0/22 | 10.31.136.0/22 | .1 | .70.10 |
| 41 | 10.30.140.0/22 | 10.31.140.0/22 | .1 | .70.10 |
| 61 | 10.30.144.0/22 | 10.31.144.0/23 | .1 | .70.10 |
| 71 | 10.30.71.0/24 | — | .1 | .70.10 |
| 120 | 10.30.120.0/24 | — | .1 | .70.10 |
| 150 | 10.30.148.0/23 | 10.31.148.0/22 | .1 | .70.10 |
| 151 | — | 10.31.152.0/22 | .1 | .70.10 |
| 115 | — | 10.31.115.0/24 | .1 | .70.10 |

VLAN 95 uses the production IOS pool `AP-UTAMA-VLAN95` on Batam-Core-2, not the Server-PT. In the PT baseline APs are static VLAN 99 and clients use `WIFI-FLAT-VLAN99`; VLAN 110 uses static addresses and has no pool. VLAN 70 uses static addresses. VLAN 99 has static infrastructure plus the PT client pool.

**Production IOS DHCP pool on Batam-Core-2 - `AP-UTAMA-VLAN95`** (AP autodiscovery via DHCP option 150; not used in the PT baseline):

```text
ip dhcp excluded-address 10.30.95.1 10.30.95.9
ip dhcp excluded-address 10.30.95.251 10.30.95.254
ip dhcp pool AP-UTAMA-VLAN95
 network 10.30.95.0 255.255.255.0
 default-router 10.30.95.1
 option 150 ip 10.30.99.20
 lease 0 8
```

On Tanjungpinang, replace `10.30.95` with `10.31.95` and the WLC address with `10.31.99.20`.

The obsolete `AP-CADANGAN-VLAN99` backup is replaced in the PT baseline by the client pool `WIFI-FLAT-VLAN99`. It leases `.150-.199`; `.1-.149` covers infrastructure and static APs, `.200-.254` is reserved:

```text
ip dhcp excluded-address 10.30.99.1 10.30.99.149
ip dhcp excluded-address 10.30.99.200 10.30.99.254
ip dhcp pool WIFI-FLAT-VLAN99
 network 10.30.99.0 255.255.255.0
 default-router 10.30.99.1
 dns-server 10.30.70.10
 lease 0 8
```

On Tanjungpinang, use `10.31.99.0`, `10.31.99.1`, and `10.31.70.10`.

**Lease policy:**

| Client type | Lease |
|---|---|
| Student Wi-Fi | 2 hours |
| Dormitory Wi-Fi | 2 hours |
| Staff Wi-Fi | 8 hours |
| Wired | 1 day |
| Guest B | 1 hour |
| AP pool | 8 hours |

Relay to the centralized server on client SVIs (both cores):

```cisco
interface vlan 10
 ip helper-address 10.30.70.10
```

Apply to VLAN 10, 20, 30, 40, 50, 60, 80, 90, 11, 21, 31, 41, 61, 71, 120, and 150/151 on Batam and B. Do **not** apply to VLAN 95 (local `AP-UTAMA-VLAN95`), VLAN 110 (static), VLAN 70, or VLAN 99.

The WLC dynamic interfaces use `10.30.70.10` or `10.31.70.10` as DHCP server (section 5.4).

## 4. IPv6 Addressing Plan

Batam uses `2001:db8:3000::/48`; Tanjungpinang uses `2001:db8:3001::/48`. Each designated VLAN receives a `/64`. IPv6 applies only to VLAN 10, 20, 30, 40, 50 and 60. All new VLANs use IPv4 only.

| VLAN | Name Batam | Name Tanjungpinang | Prefix Batam | Prefix Tanjungpinang | Status |
|---:|---|---|---|---|---|
| 10 | KABEL-FTIM | KABEL-FKP | 2001:db8:3000:10::/64 | 2001:db8:3001:10::/64 | Implemented, client validation pending |
| 20 | KABEL-FTDS | KABEL-FPP | 2001:db8:3000:20::/64 | 2001:db8:3001:20::/64 | Implemented, client validation pending |
| 30 | KABEL-FMPL | KABEL-FAPP | 2001:db8:3000:30::/64 | 2001:db8:3001:30::/64 | Planned (SLAAC) |
| 40 | KABEL-FBPI | KABEL-FKBM | 2001:db8:3000:40::/64 | 2001:db8:3001:40::/64 | Planned (SLAAC) |
| 50 | KABEL-ADMINISTRASI | KABEL-ADMINISTRASI | 2001:db8:3000:50::/64 | 2001:db8:3001:50::/64 | Planned (SLAAC) |
| 60 | KABEL-PERPUSTAKAAN | KABEL-PERPUSTAKAAN | 2001:db8:3000:60::/64 | 2001:db8:3001:60::/64 | Planned (SLAAC) |

**VLAN 100, VLAN 998 and VLAN 999 have no IPv6 configuration.** VLAN 100 is a routed transit with no hosts. VLAN 11, 21, 31, 41, 61, 71, 80, 90, 95, 110, 115, 120, 150 and 151 are IPv4 only.

### 4.1 IPv6 Address Configuration Methods

| VLAN | Segment | IPv6 Method | Prefix Batam | Prefix Tanjungpinang | Designated Router |
|---:|---|---|---|---|---|
| 10 | Faculty 1 | SLAAC | 2001:db8:3000:10::/64 | 2001:db8:3001:10::/64 | Batam-Core-1 |
| 20 | Faculty 2 | SLAAC | 2001:db8:3000:20::/64 | 2001:db8:3001:20::/64 | Batam-Core-2 |
| 30 | Faculty 3 | SLAAC, planned | 2001:db8:3000:30::/64 | 2001:db8:3001:30::/64 | Batam-Core-1 |
| 40 | Faculty 4 | SLAAC, planned | 2001:db8:3000:40::/64 | 2001:db8:3001:40::/64 | Batam-Core-2 |
| 50 | Administration | SLAAC, planned | 2001:db8:3000:50::/64 | 2001:db8:3001:50::/64 | Batam-Core-1 |
| 60 | Library | SLAAC, planned | 2001:db8:3000:60::/64 | 2001:db8:3001:60::/64 | Batam-Core-2 |

**SLAAC - VLAN 10 and 20 (implemented) and VLAN 30, 40, 50, 60 (planned):** RA provides the prefix, sent by the designated core, which is the HSRP Active core of that VLAN. Clients generate their own addresses. Verify address acquisition and default-router information on the sample clients. VLAN 30-60 count as implemented only after a client obtains a SLAAC address.

**DHCPv6 - not used (limitasi DHCPv6 tidak didukung):** a local DHCPv6 pool, `ipv6 nd prefix ... no-autoconfig` and `ipv6 dhcp relay destination` are not accepted on the cores. See `ipv6-plan.md` sections 6 and 11.

The non-designated core suppresses RA on each IPv6 VLAN. IPv6 does not use HSRP: VLAN 10, 30 and 50 depend on Batam-Core-1 and VLAN 20, 40 and 60 on Batam-Core-2 for IPv6, with no failover (SPOF register). Both cores use SDM template `dual-ipv4-and-ipv6 default`. **IPv6 ACL parity** (`ACL-IPV6-KLIEN-MASUK`: ICMPv6 + DHCPv6 only) is applied inbound on VLAN 10 and 20 on both cores (paritas keamanan IPv6, limitasi IPv6 ACL awalnya ditolak template desktop default passed) and planned for VLAN 30-60 (V6-017; see `network-architecture.md` section 11.3 and `ipv6-plan.md` section 8.1).

## 5. Network Infrastructure Addressing

### 5.1 Routed Links and Transit Networks

Batam transit block: `10.30.100.0/24`. Tanjungpinang transit block: `10.31.100.0/24`.

| Link | Subnet | Endpoint A | Endpoint B |
|---|---|---|---|
| Batam-Core-1 F0/24 ↔ Batam-Edge G0/0 | 10.30.100.0/30 | 10.30.100.1 (Batam-Core-1) | 10.30.100.2 (Batam-Edge) |
| Batam-Core-2 F0/24 ↔ Batam-Edge G0/1 | 10.30.100.4/30 | 10.30.100.5 (Batam-Core-2) | 10.30.100.6 (Batam-Edge) |
| Batam-Core-1 SVI 100 ↔ Batam-Core-2 SVI 100 (Po1) | 10.30.100.8/30 | 10.30.100.9 (Batam-Core-1) | 10.30.100.10 (Batam-Core-2) |
| Tanjungpinang-Core-1 F0/24 ↔ Tanjungpinang-Edge G0/0 | 10.31.100.0/30 | 10.31.100.1 (Tanjungpinang-Core-1) | 10.31.100.2 (Tanjungpinang-Edge) |
| Tanjungpinang-Core-2 F0/24 ↔ Tanjungpinang-Edge G0/1 | 10.31.100.4/30 | 10.31.100.5 (Tanjungpinang-Core-2) | 10.31.100.6 (Tanjungpinang-Edge) |
| Tanjungpinang-Core-1 SVI 100 ↔ Tanjungpinang-Core-2 SVI 100 (Po1) | 10.31.100.8/30 | 10.31.100.9 (Tanjungpinang-Core-1) | 10.31.100.10 (Tanjungpinang-Core-2) |
| Batam-Edge G0/2 ↔ Batam-ISP G0/0 | 203.0.113.0/30 | 203.0.113.1 (Batam-ISP) | 203.0.113.2 (Batam-Edge) |
| Batam-ISP G0/1 ↔ Internet-Simulasi | 198.51.100.0/24 | 198.51.100.1 (Batam-ISP) | 198.51.100.10 (Internet-Simulasi) |
| Tanjungpinang-Edge G0/2 ↔ Tanjungpinang-ISP G0/0 | 203.0.113.4/30 | 203.0.113.5 (Tanjungpinang-ISP) | 203.0.113.6 (Tanjungpinang-Edge) |
| Batam-ISP G0/2 ↔ Tanjungpinang-ISP G0/1 | 203.0.113.8/30 | 203.0.113.9 (Batam-ISP) | 203.0.113.10 (Tanjungpinang-ISP) |

- **VLAN 100** is carried only on Po1; not allowed on any access trunk. No hosts.
- `203.0.113.0/24` and `198.51.100.0/24` are RFC 5737 documentation ranges outside the campus supernets.
- **PAT on Batam-Edge:** inside G0/0 and G0/1, outside G0/2, `ip nat inside source list 1 interface g0/2 overload`, with `permit 10.30.0.0 0.0.255.255`.
- **PAT on Tanjungpinang-Edge:** inside G0/0 and G0/1, outside G0/2, `ip nat inside source list 1 interface g0/2 overload`, with `permit 10.31.0.0 0.0.255.255`.
- **DMZ static NAT on Batam-Edge:** HTTPS on `203.0.113.2:443` is forwarded to `10.30.71.10:443` with the explicit global-address form. PT 9.0.1 rejects the `interface` form; the explicit form is accepted and appears in `show ip nat translations`. End-to-end HTTPS testing is verified live in PT 9.0.1: `https://203.0.113.2` from Internet-Simulasi returns the DMZ portal page.
- **Batam-Edge return routes, Batam:**
  - Batam-Core-1 group: VLAN 10/24, 11/22, 30/24, 31/22, 50/24, 70/24, 71/24, 90/23, 95/24, 110/24 via `10.30.100.1`; backup via `10.30.100.5` (AD 5).
  - Batam-Core-2 group: VLAN 20/24, 21/22, 40/24, 41/22, 60/24, 61/22, 80/24, 99/24, 120/24, 150/23 via `10.30.100.5`; backup via `10.30.100.1` (AD 5).
- **Tanjungpinang-Edge return routes, Tanjungpinang:**
  - Tanjungpinang-Core-1 group: VLAN 10/24, 11/22, 30/24, 31/22, 50/24, 70/24, 90/23, 95/24, 115/24, 151/22 via `10.31.100.1`; backup via `10.31.100.5` (AD 5).
  - Tanjungpinang-Core-2 group: VLAN 20/24, 21/22, 40/24, 41/22, 60/24, 61/23, 80/23, 99/24, 150/22 via `10.31.100.5`; backup via `10.31.100.1` (AD 5).
- A single edge router per campus remains a single point of failure. Dual core connections alone do not provide edge-router redundancy. **Known behaviour:** if both Core-to-Edge links fail, the two floating defaults loop to TTL expiry.

### 5.2 Management Addressing - VLAN 99

Batam:

| Device | Management Address | Notes |
|---|---|---|
| Batam-Core-1 | 10.30.99.2 | VLAN 99 SVI |
| Batam-Core-2 | 10.30.99.3 | VLAN 99 SVI |
| Batam-Access-FTIM | 10.30.99.10 | Static |
| Batam-Access-FTDS | 10.30.99.11 | Static |
| Batam-Access-FMPL | 10.30.99.12 | Static |
| Batam-Access-FBPI | 10.30.99.13 | Static |
| Batam-Access-Rektorat-IT | 10.30.99.14 | Static |
| Batam-Access-Perpustakaan | 10.30.99.15 | Static |
| Batam-Access-Asrama | 10.30.99.16 | Static |
| WLC | 10.30.99.20 | Static; management untagged (native 99) |
| Batam-PC-Pengelola-Jaringan | 10.30.99.30 | Static; authorized SSH source |
| APs (production) | 10.30.95.10-250 | DHCP `AP-UTAMA-VLAN95` in VLAN 95, option 150 |
| APs (PT baseline) | 10.30.99.101-107 | Static VLAN 99; gateway `.99.1`, controller `.99.20` |
| Client Wi-Fi (PT baseline) | 10.30.99.150-199 | DHCP `WIFI-FLAT-VLAN99` |

Tanjungpinang:

| Device | Management Address | Notes |
|---|---|---|
| Tanjungpinang-Core-1 | 10.31.99.2 | VLAN 99 SVI |
| Tanjungpinang-Core-2 | 10.31.99.3 | VLAN 99 SVI |
| Tanjungpinang-Access-FKP | 10.31.99.10 | Static |
| Tanjungpinang-Access-FPP | 10.31.99.11 | Static |
| Tanjungpinang-Access-FAPP | 10.31.99.12 | Static |
| Tanjungpinang-Access-FKBM | 10.31.99.13 | Static |
| Tanjungpinang-Access-Rektorat-IT | 10.31.99.14 | Static |
| Tanjungpinang-Access-Asrama | 10.31.99.15 | Static |
| Tanjungpinang-Access-Stasiun-Laut | 10.31.99.16 | Static |
| Tanjungpinang-WLC | 10.31.99.20 | Static; management untagged (native 99) |
| Batam-PC-Pengelola-Jaringan | 10.31.99.30 | Static; authorized SSH source |
| APs (production) | 10.31.95.10-250 | DHCP `AP-UTAMA-VLAN95` in VLAN 95, option 150 |
| APs (PT baseline) | 10.31.99.101-108 | Static VLAN 99; gateway `.99.1`, controller `.99.20` |
| Client Wi-Fi (PT baseline) | 10.31.99.150-199 | DHCP `WIFI-FLAT-VLAN99` |

- **Batam-PC-Pengelola-Jaringan** is the only permitted VTY source (`access-class`). The policy matrix denies VLAN 99 from all other VLANs, so the WLC GUI is reachable from Batam-PC-Pengelola-Jaringan but not from Batam-PC-Administrasi-Kampus (by design).
- EDGE routers are managed through their transit addresses from Batam-PC-Pengelola-Jaringan; the return path is the VLAN 99 route via the active core. ISP routers are console-only.
- Final addresses should be adjusted if the selected Packet Tracer devices require different interface arrangements.

### 5.3 External Addressing

| Device | Address | Gateway | Notes |
|---|---|---|---|
| Batam-ISP G0/0 | 203.0.113.1/30 | - | Toward Batam-Edge G0/2 |
| Batam-ISP G0/1 | 198.51.100.1/24 | - | Toward Internet-Simulasi |
| Batam-ISP G0/2 | 203.0.113.9/30 | - | Toward Tanjungpinang-ISP G0/1 |
| Batam-Edge G0/2 | 203.0.113.2/30 | 203.0.113.1 | PAT outside |
| Tanjungpinang-Edge G0/2 | 203.0.113.6/30 | 203.0.113.5 | PAT outside |
| Tanjungpinang-ISP G0/0 | 203.0.113.5/30 | - | Toward Tanjungpinang-Edge G0/2 |
| Tanjungpinang-ISP G0/1 | 203.0.113.10/30 | - | Toward Batam-ISP G0/2 |
| Internet-Simulasi | 198.51.100.10/24 | 198.51.100.1 | External web server (HTTP + HTTPS) |

ISP routers need no route to the campus supernets because PAT replies go to the edge router public addresses.

### 5.4 WLC Dynamic Interfaces

The WLC carries SSID traffic on tagged dynamic interfaces over the `Batam-Access-Rektorat-IT` / `Tanjungpinang-Access-Rektorat-IT` F0/2 trunk (native 99). The addresses sit in the reserved `.4–.20` range, below the DHCP Start IP `.21`.

Batam:

| Interface | VLAN | Address | Gateway | DHCP Server | SSID |
|---|---:|---|---|---|---|
| `mhs-f1` | 11 | 10.30.128.20/22 | 10.30.128.1 | 10.30.70.10 | Kampus-Mahasiswa |
| `mhs-f2` | 21 | 10.30.132.20/22 | 10.30.132.1 | 10.30.70.10 | Kampus-Mahasiswa |
| `mhs-f3` | 31 | 10.30.136.20/22 | 10.30.136.1 | 10.30.70.10 | Kampus-Mahasiswa |
| `mhs-f4` | 41 | 10.30.140.20/22 | 10.30.140.1 | 10.30.70.10 | Kampus-Mahasiswa |
| `pustaka` | 61 | 10.30.144.20/22 | 10.30.144.1 | 10.30.70.10 | Kampus-Mahasiswa |
| `corp-int` | 90 | 10.30.90.20/23 | 10.30.90.1 | 10.30.70.10 | Kampus-Staf |
| `guest-int` | 80 | 10.30.80.20/24 | 10.30.80.1 | 10.30.70.10 | Kampus-Tamu |
| `asrama-int` | 150 | 10.30.148.20/23 | 10.30.148.1 | 10.30.70.10 | Kampus-Asrama |

Tanjungpinang:

| Interface | VLAN | Address | Gateway | DHCP Server | SSID |
|---|---:|---|---|---|---|
| `mhs-f1` | 11 | 10.31.128.20/22 | 10.31.128.1 | 10.31.70.10 | Kampus-Mahasiswa |
| `mhs-f2` | 21 | 10.31.132.20/22 | 10.31.132.1 | 10.31.70.10 | Kampus-Mahasiswa |
| `mhs-f3` | 31 | 10.31.136.20/22 | 10.31.136.1 | 10.31.70.10 | Kampus-Mahasiswa |
| `mhs-f4` | 41 | 10.31.140.20/22 | 10.31.140.1 | 10.31.70.10 | Kampus-Mahasiswa |
| `pustaka` | 61 | 10.31.144.20/23 | 10.31.144.1 | 10.31.70.10 | Kampus-Mahasiswa |
| `corp-int` | 90 | 10.31.90.20/23 | 10.31.90.1 | 10.31.70.10 | Kampus-Staf |
| `guest-int` | 80 | 10.31.80.20/23 | 10.31.80.1 | 10.31.70.10 | Kampus-Tamu |
| `asrama-putra` | 150 | 10.31.148.20/22 | 10.31.148.1 | 10.31.70.10 | Kampus-Asrama-Putra |
| `asrama-putri` | 151 | 10.31.152.20/22 | 10.31.152.1 | 10.31.70.10 | Kampus-Asrama-Putri |

> Produksi memakai SSID role-based: satu `Kampus-Mahasiswa` dengan override interface per AP Group, plus `Kampus-Staf`, `Kampus-Tamu`, `Kampus-Asrama`, `Kampus-Asrama-Putra`, dan `Kampus-Asrama-Putri`. Baseline PT 2026-12-12 memakai flat VLAN 99 dan SSID unik per AP (`3TIMA-BTM-*` / `3TIMA-TJP-*`); nama per gedung `Kampus-Mahasiswa-F1`..`F4`/`Pustaka` adalah nama kompatibilitas, bukan target produksi.

Production AP management addresses come from `AP-UTAMA-VLAN95`, not from the WLC dynamic interfaces. PT baseline APs are static VLAN 99 (`10.30.99.101-107` / `10.31.99.101-108`). The WLC management interface is **untagged on native VLAN 99** with IP `.20` (WLC VLAN Identifier `0`, not `99`).

> **PT 9.0.1 fallback (2026-12-12):** wireless clients use flat VLAN 99 because WLC 3504 PT cannot pass clients to dynamic per-building VLANs. All WLANs map to `management`; client DHCP is `WIFI-FLAT-VLAN99` on Core-2 (`10.30.99.x` / `10.31.99.x`). PT baseline: AP management is also static VLAN 99; production remains VLAN 95. See `07-Documentation/session-decisions-20261212.md`.

## 6. Complete Address Register

### 6.1 Routed Links

| Link | Subnet | Endpoint A | Endpoint B |
|---|---|---|---|
| Batam-Core-1 F0/24 ↔ Batam-Edge G0/0 | 10.30.100.0/30 | 10.30.100.1 | 10.30.100.2 |
| Batam-Core-2 F0/24 ↔ Batam-Edge G0/1 | 10.30.100.4/30 | 10.30.100.5 | 10.30.100.6 |
| Batam-Core-1 ↔ Batam-Core-2 (VLAN 100 over Po1) | 10.30.100.8/30 | 10.30.100.9 | 10.30.100.10 |
| Tanjungpinang-Core-1 F0/24 ↔ Tanjungpinang-Edge G0/0 | 10.31.100.0/30 | 10.31.100.1 | 10.31.100.2 |
| Tanjungpinang-Core-2 F0/24 ↔ Tanjungpinang-Edge G0/1 | 10.31.100.4/30 | 10.31.100.5 | 10.31.100.6 |
| Tanjungpinang-Core-1 ↔ Tanjungpinang-Core-2 (VLAN 100 over Po1) | 10.31.100.8/30 | 10.31.100.9 | 10.31.100.10 |
| Batam-Edge G0/2 ↔ Batam-ISP G0/0 | 203.0.113.0/30 | 203.0.113.1 (ISP) | 203.0.113.2 (EDGE) |
| Batam-ISP G0/1 ↔ Internet-Simulasi | 198.51.100.0/24 | 198.51.100.1 (ISP) | 198.51.100.10 (Internet-Simulasi) |
| Tanjungpinang-Edge G0/2 ↔ Tanjungpinang-ISP G0/0 | 203.0.113.4/30 | 203.0.113.5 (Tanjungpinang-ISP) | 203.0.113.6 (Tanjungpinang-Edge) |
| Batam-ISP G0/2 ↔ Tanjungpinang-ISP G0/1 | 203.0.113.8/30 | 203.0.113.9 (ISP) | 203.0.113.10 (Tanjungpinang-ISP) |

### 6.2 Core SVIs

| VLAN | HSRP VIP | Batam SW1 / SW2 | Tanjungpinang SW1 / SW2 | IPv6 |
|---:|---|---|---|---|
| 10 | .1 | .2 / .3 | .2 / .3 | A `3000:10::1/::2`, B `3001:10::1/::2` |
| 20 | .1 | .2 / .3 | .2 / .3 | A `3000:20::1/::2`, B `3001:20::1/::2` |
| 30 | .1 | .2 / .3 | .2 / .3 | A `3000:30`, B `3001:30` (planned) |
| 40 | .1 | .2 / .3 | .2 / .3 | A `3000:40`, B `3001:40` (planned) |
| 50 | .1 | .2 / .3 | .2 / .3 | A `3000:50`, B `3001:50` (planned) |
| 60 | .1 | .2 / .3 | .2 / .3 | A `3000:60`, B `3001:60` (planned) |
| 11 | .1 | .2 / .3 | .2 / .3 | None |
| 21 | .1 | .2 / .3 | .2 / .3 | None |
| 31 | .1 | .2 / .3 | .2 / .3 | None |
| 41 | .1 | .2 / .3 | .2 / .3 | None |
| 61 | .1 | .2 / .3 | .2 / .3 | None |
| 70 | .1 | .2 / .3 | .2 / .3 | None |
| 71 | .1 | .2 / .3 | - | None |
| 80 | .1 | .2 / .3 | .2 / .3 | None |
| 90 | .1 | .2 / .3 | .2 / .3 | None |
| 95 | .1 | .2 / .3 | .2 / .3 | None |
| 99 | .1 | .2 / .3 | .2 / .3 | None |
| 100 | none | .9 / .10 | .9 / .10 | None |
| 110 | .1 | .2 / .3 | - | None |
| 115 | .1 | - | .2 / .3 | None |
| 120 | .1 | .2 / .3 | - | None |
| 150 | .1 | .2 / .3 (A asrama) | .2 / .3 (B putra) | None |
| 151 | .1 | - | .2 / .3 (B putri) | None |

All Batam IPv4 addresses follow `10.30.<VLAN>.x`; all Tanjungpinang addresses follow `10.31.<VLAN>.x`. The HSRP VIP is always `.1`; `.2` is the first core and `.3` is the second core, regardless of which is Active.

### 6.3 Infrastructure and Endpoints

| Device | Batam | Tanjungpinang | VLAN | Allocation |
|---|---|---|---|---|
| Batam-Access-FTIM … Batam-Access-FBPI | 10.30.99.10 … .13 | 10.31.99.10 … .13 | 99 | Static |
| Batam-Access-Rektorat-IT | 10.30.99.14 | 10.31.99.14 | 99 | Static |
| Batam-Access-Perpustakaan / Batam-Access-Asrama | 10.30.99.15 / .16 | - | 99 | Static |
| Tanjungpinang-Access-Asrama / Tanjungpinang-Access-Stasiun-Laut | - | 10.31.99.15 / .16 | 99 | Static |
| WLC | 10.30.99.20 | 10.31.99.20 | 99 | Static |
| APs (production) | 10.30.95.10-250 | DHCP `AP-UTAMA-VLAN95` in VLAN 95, option 150 |
| APs (PT baseline) | 10.30.99.101-107 | Static VLAN 99; gateway `.99.1`, controller `.99.20` |
| Batam-PC-Pengelola-Jaringan | 10.30.99.30 | 10.31.99.30 | 99 | Static |
| Batam-PLC-Lab-Industri | 10.30.110.10 | - | 110 | Static |
| Batam-PC-Lab-Siber | DHCP from 10.30.120.21 | - | 120 | DHCP |
| Batam-Server-DHCP-DNS | 10.30.70.10 | 10.31.70.10 | 70 | Static |
| DNS (dedicated) | 10.30.70.11 | 10.31.70.11 | 70 | Reserved |
| Batam-Server-Web-Portal | 10.30.70.12 | 10.31.70.12 | 70 | Static |
| Batam-Server-Operasional | 10.30.70.13 | 10.31.70.13 | 70 | Reserved |
| Batam-Server-Portal-Riset-DMZ | 10.30.71.10 | - | 71 | Static |
| Sea station sensor | - | 10.31.115.10 | 115 | DHCP or static |
| Internet-Simulasi | 198.51.100.10 | - | - | Static (external) |
| EDGE routers | 10.30.100.2 / .6 | 10.31.100.2 / .6 | - | Transit addresses |
| Clients | `.21–end` of the VLAN | `.21–end` of the VLAN | per VLAN | DHCP (VLAN 110 static, `.10–.200`) |

## 7. VLAN Deployment Mapping

| Access Switch | Campus | Deployment Area | VLANs Required |
|---|---|---|---|
| Batam-Access-FTIM | Batam | FTIM | 10, 95, 110, 99 |
| Batam-Access-FTDS | Batam | FTDS | 20, 95, 120, 99 |
| Batam-Access-FMPL | Batam | FMPL | 30, 95, 99 |
| Batam-Access-FBPI | Batam | FBPI | 40, 95, 99 |
| Batam-Access-Rektorat-IT | Batam | Administration, server farm, DMZ, WLAN, management | 50, 60, 70, 71, 80, 90, 95, 99, plus Wi-Fi VLANs on the WLC trunk |
| Batam-Access-Perpustakaan | Batam | Library | 60, 95, 99 |
| Batam-Access-Asrama | Batam | International dormitory | 95, 99 |
| Tanjungpinang-Access-FKP | Tanjungpinang | FKP | 10, 95, 99 |
| Tanjungpinang-Access-FPP | Tanjungpinang | FPP | 20, 95, 99 |
| Tanjungpinang-Access-FAPP | Tanjungpinang | FAPP | 30, 95, 99 |
| Tanjungpinang-Access-FKBM | Tanjungpinang | FKBM | 40, 95, 99 |
| Tanjungpinang-Access-Rektorat-IT | Tanjungpinang | Administration, library, server farm, WLAN, management | 50, 60, 70, 80, 90, 95, 99, plus Wi-Fi VLANs on the WLC trunk |
| Tanjungpinang-Access-Asrama | Tanjungpinang | Dormitories | 95, 99 |
| Tanjungpinang-Access-Stasiun-Laut | Tanjungpinang | Sea station | 115, 95, 99 |

- VLAN 998 and VLAN 999 are configured where required for unused ports and trunk native VLAN settings.
- **VLAN 100 is carried only on Po1 and is never allowed on any access trunk.**
- The WLC trunk (`Batam-Access-Rektorat-IT` / `Tanjungpinang-Access-Rektorat-IT` F0/2) is a trunk with **native 99**. On Batam it allows 11, 21, 31, 41, 61, 80, 90, 99, 150. On Tanjungpinang it allows 11, 21, 31, 41, 61, 80, 90, 99, 150, 151.
- The `Batam-Access-Rektorat-IT` trunk to the core carries the same Wi-Fi VLANs, plus 50, 60, 70, 71 (A only), 80, 90, 95, 99. The `Tanjungpinang-Access-Rektorat-IT` trunk carries 50, 60, 70, 80, 90, 95, 99, plus the B Wi-Fi VLANs.
- Ordinary access trunks (`Batam-Access-FTIM` to `Batam-Access-FBPI`, `Batam-Access-Perpustakaan`, `Batam-Access-Asrama`, `Tanjungpinang-Access-FKP` to `Tanjungpinang-Access-FKBM`, `Tanjungpinang-Access-Asrama`, `Tanjungpinang-Access-Stasiun-Laut`) carry only their local wired VLANs, VLAN 95, and VLAN 99. On Batam, that includes VLAN 110 on `Batam-Access-FTIM` and VLAN 120 on `Batam-Access-FTDS`. They never carry Wi-Fi client VLANs.
- Production AP ports are access VLAN 95; the PT baseline uses access VLAN 99. `Tanjungpinang-Access-Stasiun-Laut` has a single uplink to `Tanjungpinang-Core-1`; all other access switches have one uplink to each core.
- The VLANs allowed on each trunk must be restricted to those required by the connected devices.

## 8. Addressing and Security Standards

1. Use the assigned subnet for each VLAN on each campus.
2. Do not assign duplicate IP addresses.
3. Reserve gateway and infrastructure addresses.
4. Use static addressing for network infrastructure and servers.
5. Use centralized DHCPv4 for designated client VLANs; Server-PT Start-IP `.21`; production IOS `AP-UTAMA-VLAN95` for APs; PT baseline `WIFI-FLAT-VLAN99` for wireless clients.
6. Configure DHCP relay on the appropriate Layer 3 interfaces (not on VLAN 70, VLAN 95, VLAN 99, or VLAN 110).
7. Use `/64` prefixes for IPv6 LAN segments. Only VLAN 10-60 have IPv6.
8. Verify IPv6 RA and SLAAC behavior on actual clients; only the designated core sends RA.
9. Do not use VLAN 1 for normal user access.
10. Use VLAN 999 as the native VLAN on trunk links (exception: WLC trunk F0/2 uses VLAN 99).
11. Place unused switch ports in VLAN 998 and administratively shut them down.
12. Restrict management access to Batam-PC-Pengelola-Jaringan (`10.30.99.30` or `10.31.99.30`); VTY `access-class`; SSH v2.
13. Restrict guest network access to internal campus resources through the inter-VLAN policy matrix (identical ACLs inbound on both cores).
14. Apply PAT on each edge router so the campus supernet does not leak to the ISP; verify with `show ip nat translations`.
15. Apply IPv6 ACL parity (`ACL-IPV6-KLIEN-MASUK`) on VLAN 10-60, or record the limitation.
16. Production: put APs in VLAN 95 and use access VLAN 95 on their switch ports. PT baseline: APs and AP ports use VLAN 99. Never put Wi-Fi client VLANs on access trunks.
17. Use /23 for VLAN 90 and for Tanjungpinang guest. Use /22 for student Wi-Fi per building and Tanjungpinang dormitory VLANs.
18. Use static addresses from `.10` to `.200` in VLAN 110; the gateway stays `.1`.
19. Apply the campus-specific ACLs for VLAN 71, 110, 120, and 115.
20. Keep the two campuses parallel unless the design intentionally differs (library, sea station, dormitory split, guest mask).

## 9. Verification and Validation

| Test ID | Verification | Command / Action | Expected Result |
|---|---|---|---|
| tes pembuatan VLAN | VLAN creation | `show vlan brief` | All required VLANs exist on each switch; VLAN 100 exists only on cores |
| tes alamat SVI | SVI addresses | `show ip interface brief` | SVI addresses match the plan on both campuses |
| tes alokasi subnet | Subnet allocation | Inspect client IP configuration | Clients use the correct subnet and mask |
| tes gateway default | Default gateway | `ipconfig /all` | Correct HSRP gateway assigned |
| tes DHCPv4 | DHCPv4 | Renew client lease | Client receives valid IPv4 configuration with DNS `10.30.70.10` (Batam) or `10.31.70.10` (Tanjungpinang) |
| tes relay DHCP | DHCP relay | Inspect SVI configuration | Correct DHCP server address configured; no helper on 70, 95, 99, 110 |
| tes alamat IPv6 | IPv6 addressing | `show ipv6 interface brief` | Interfaces use assigned prefixes; no IPv6 on new VLANs |
| tes SLAAC VLAN 10 | SLAAC (VLAN 10) | Inspect a VLAN 10 client | Client obtains an IPv6 address via SLAAC |
| tes SLAAC VLAN 20 | SLAAC (VLAN 20) | Inspect a VLAN 20 client | Client obtains an IPv6 address from the VLAN 20 /64 |
| tes konektivitas manajemen | Management connectivity | Ping management addresses | Authorized management endpoints reachable |
| tes isolasi tamu | Guest isolation | Guest-to-internal test | Restricted access blocked per matrix |
| tes transit VLAN 100 | VLAN 100 transit | `show interfaces trunk` on Po1 | VLAN 100 carried on Po1; not on any access trunk |
| tes pool AP | AP pool and VLAN 95 | `show ip dhcp binding`, `show running-config \| include excluded` | Production: APs lease from `AP-UTAMA-VLAN95` (.10-.250) in VLAN 95; option 150 points to the WLC. PT baseline: APs static VLAN 99; clients lease from `WIFI-FLAT-VLAN99` (.150-.199) |
| tes PAT | PAT | `show ip nat translations` during external ping | Translations to the campus edge public address on both campuses |
| tes tujuan eksternal | External test destination | Browser/ping `198.51.100.10` | Internet-Simulasi reachable through PAT from both campuses |
| tes SSH dari PC pengelola jaringan | Batam-PC-Pengelola-Jaringan SSH | SSH from Batam-PC-Pengelola-Jaringan; SSH from another VLAN | Succeeds from Batam-PC-Pengelola-Jaringan; fails from a non-management VLAN |
| tes SLAAC VLAN 30-60 | SLAAC (VLAN 30, 40, 50, 60) | Inspect sample clients; ping the designated core SVI | Client address within its VLAN /64; one default router |
| tes manajemen WLC dan join AP | WLC management and AP join | WLC GUI from Batam-PC-Pengelola-Jaringan; Wireless > Access Points | Opens from Batam-PC-Pengelola-Jaringan, denied from Batam-PC-Administrasi-Kampus; APs joined |
| tes manajemen switch baru | New switch management | Ping `10.30.99.15`, `.16`, `10.31.99.15`, `.16` from Batam-PC-Pengelola-Jaringan | All new access switches reachable |
| tes VLAN port AP | AP port VLAN | `show vlan brief` and `show interfaces status` on access switches | Production AP ports are access VLAN 95; PT baseline AP ports are access VLAN 99; no Wi-Fi client VLAN on access trunks |
| tes kebijakan Wi-Fi mahasiswa | Student Wi-Fi policy | Ping campus VLANs and Internet from a student client | DNS, portal, CBT HTTPS, and Internet work; other campus VLANs and VLAN 99 are denied |
| tes kebijakan asrama | Dormitory policy | Same test from a dormitory client | Internet and portal work; VLAN 50, 99, and other servers are denied |
| tes VLAN khusus Batam | Batam special VLANs | Test VLAN 110, 120, 71 | 110 only pings gateway; 120 has Internet but no campus; 71 serves portal and cannot initiate to clients |
| tes Stasiun Laut Tanjungpinang | Tanjungpinang sea station | Test VLAN 115 and the single uplink | Sensor reaches DHCP, DNS, portal, and HTTPS to VLAN 70; other campus VLANs denied |
| tes kapasitas | Capacity and utilization | Review the capacity table | Every student and dormitory Wi-Fi subnet is at or below 70% |

## 10. Implementation Notes and Limitations

- This document defines the planned addressing scheme; it does not prove services are operational.
- HSRP support and behavior must be verified on the selected Packet Tracer Layer 3 devices.
- IPv6 first-hop redundancy is not assumed from IPv4 HSRP; the IPv6 router per VLAN is a single point of failure.
- DHCPv6 is not used (limitasi DHCPv6 tidak didukung); IPv6 requires SDM template `dual-ipv4-and-ipv6` on both cores.
- DNS is active on `10.30.70.10` and `10.31.70.10`; the dedicated DNS addresses `.11` stay reserved.
- IPv6 on VLAN 30-60 is planned and must not be reported as operational until a client obtains a SLAAC address and `ACL-IPV6-KLIEN-MASUK` is evidenced on each SVI.
- IPv6 is not configured on VLAN 11, 21, 31, 41, 61, 71, 80, 90, 95, 110, 115, 120, 150 or 151.
- Wireless uses Cisco WLC 3504 and Cisco 3702i APs (limitasi platform WLC 3504 dan AP 3702i). If the WLC cannot manage the APs, fall back to standalone AccessPoint-PT with WPA2-PSK and record the limitation.
- Server-PT has no exclusion list; Start-IP `.21` is used. IOS `WIFI-FLAT-VLAN99` demonstrates `ip dhcp excluded-address` in the PT baseline.
- PT HTTPS is simulated without certificates; do not claim TLS security.
- PT ACLs are not stateful; the Guest ACL deliberately has no `established` line.
- Static NAT for the DMZ uses the explicit global-address form because PT 9.0.1 rejects the `interface` form (limitasi static NAT bentuk interface ditolak PT). The explicit form is accepted and appears in `show ip nat translations`; end-to-end HTTPS testing is verified live in PT 9.0.1 from Internet-Simulasi (`https://203.0.113.2` returns the DMZ portal page).
- AP join from VLAN 95 to the WLC in VLAN 99 does not work in PT 9.0.1 (limitasi AP join VLAN 95 ke WLC VLAN 99). The PT baseline therefore uses AP static VLAN 99 and `WIFI-FLAT-VLAN99`; production remains AP VLAN 95.
- The 2960-24TT does not provide PoE (limitasi switch 2960-24TT tidak punya PoE). APs need a separate power source in PT.
- The transit links to the edge router do not eliminate the edge router as a single point of failure. If both Core-to-Edge links fail, the floating defaults loop to TTL expiry (documented).
- Batam is at about 95% of the WLC 3504 client capacity (limitasi Batam dekat batas klien WLC). A second WLC or a larger model is a production recommendation.
- `Tanjungpinang-Access-Stasiun-Laut` has one uplink (limitasi Stasiun Laut hanya satu uplink). If that link fails, the sea station is isolated; the rest of Tanjungpinang is unaffected.
- One Packet Tracer switch represents one building (limitasi satu switch mewakili satu gedung). Real buildings use switch stacks and more ports.
- Rate limiting for guest and dormitory traffic is a design recommendation, not simulated (limitasi rate limit hanya desain).
- Final interface-to-address assignments must be recorded in the implementation configuration.

**End of Document**
