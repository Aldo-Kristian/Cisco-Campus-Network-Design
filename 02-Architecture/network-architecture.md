# Network Architecture - 3TIMA Campus Network

> **Singkatan:** WLC = Wireless LAN Controller (pengendali Wi-Fi); VLAN = Virtual Local Area Network; ACL = Access Control List (daftar kendali akses); DHCP = Dynamic Host Configuration Protocol; DNS = Domain Name System; HSRP = Hot Standby Router Protocol; DMZ = Demilitarized Zone (zona terisolasi); PoE = Power over Ethernet; PLC = Programmable Logic Controller; SSID = Service Set Identifier (nama Wi-Fi).

| Document Information | Value |
|---|---|
| Project | SRWE Final Project - Class A |
| Scenario | 3TIMA Campus Network |
| Document | Network Architecture Specification |
| Version | 1.5 |
| Date | 5 December 2026 |
| Status | Approved design baseline for two independent campuses; pending Packet Tracer validation |
| Requirements Reference | `project-requirements.md` 1.4 |

---

## 1. Purpose

This document defines the logical network architecture, device roles, VLAN segmentation, Layer 2 and Layer 3 design, redundancy, routing, wireless infrastructure, capacity, and security boundaries for both 3TIMA campuses.

It is the architecture reference for Packet Tracer topology, interface allocation, configuration, and verification. Batam is Batam (`10.30.0.0/16`); Tanjungpinang is Tanjungpinang (`10.31.0.0/16`).

## 2. Architecture Principles

- Requirement-driven design.
- Collapsed-Core / Two-Tier campus architecture.
- Hierarchical IPv4 and IPv6 addressing.
- VLAN-based segmentation.
- Redundant Core and Access paths.
- STP loop prevention.
- LACP EtherChannel between Core switches.
- HSRP gateway redundancy.
- Centralized DHCPv4 with DNS service.
- IPv6 client addressing by SLAAC on VLAN 10-60 (VLAN 30-60 planned); DHCPv6 recorded as limitasi DHCPv6 tidak didukung.
- Segmented student, staff, guest, and dormitory WLAN, with APs in every building and AP management on VLAN 95.
- Capacity proven by calculation for more than 1,000 concurrent users per campus.
- Security controls based on supported Packet Tracer features.
- Inter-VLAN policy matrix enforced identically on both cores.
- Evidence-based validation.

## 3. Selected Architecture

### 3.1 Collapsed-Core / Two-Tier Design

The campus uses two logical layers:

1. **Core/Distribution Layer:** Two Layer 3 switches per campus perform inter-VLAN routing, gateway services, aggregation, and redundancy.
2. **Access Layer:** Seven Layer 2 switches per campus connect faculty buildings, shared services, library, and dormitories.

The collapsed-core model combines core and distribution functions. A separate distribution layer is not part of the baseline. Each campus has its own core pair; the two campuses are not one extended Layer 2 domain.

### 3.2 Logical Topology

The full logical diagrams for both campuses are in `logical-topology.md`. This table summarizes the architecture.

| Layer | Batam | Tanjungpinang |
|---|---|---|
| Core | Batam-Core-1, Batam-Core-2 | Tanjungpinang-Core-1, Tanjungpinang-Core-2 |
| Edge | Batam-Edge | Tanjungpinang-Edge |
| ISP simulation | Batam-ISP | Tanjungpinang-ISP |
| Faculty access | Batam-Access-FTIM to Batam-Access-FBPI | Tanjungpinang-Access-FKP to Tanjungpinang-Access-FKBM |
| Shared access | Batam-Access-Rektorat-IT | Tanjungpinang-Access-Rektorat-IT |
| Library access | Batam-Access-Perpustakaan | Library is inside Tanjungpinang-Access-Rektorat-IT |
| Dormitory access | Batam-Access-Asrama | Tanjungpinang-Access-Asrama |
| Sea station | none | Tanjungpinang-Access-Stasiun-Laut |
| Wireless | Batam-WLC + 56 APs | Tanjungpinang-WLC + 72 APs |
| Server farm | Batam-Server-DHCP-DNS, Batam-Server-Web-Portal, Batam-Server-Portal-Riset-DMZ | Tanjungpinang-Server-DHCP-DNS, Tanjungpinang-Server-Web-Portal |

**Topology rules:**

- Each campus has seven Access switches.
- Guest clients use VLAN 80 through shared access and wireless infrastructure.
- Student and dormitory clients use Wi-Fi client VLANs that appear only on the WLC-to-core path.
- Each Access switch has independent trunk uplinks to both Core switches, except `Tanjungpinang-Access-Stasiun-Laut`, which has one uplink.
- The two Core switches in each campus have an LACP EtherChannel carrying VLAN 100.
- Each campus has its own edge router and ISP simulation; Internet-Simulasi is the shared external test destination.
- **VLAN 100 is carried only on Po1 and is not allowed on any access trunk.**
- APs connect to access ports in VLAN 95. Wi-Fi client VLANs are not allowed on ordinary access trunks.
- Tanjungpinang is an independent campus, not a branch of Batam. Private campus addresses are not routed between them.

## 4. Device Roles

### 4.1 Batam-Core-1

- Layer 3 switching.
- SDM template `dual-ipv4-and-ipv6 default` (reload required) for IPv6.
- IPv6 router and Router Advertisement sender for VLAN 10, 30 and 50 (VLAN 30 and 50 planned); RA suppressed on VLAN 20, 40 and 60.
- SVI configuration for routed VLANs.
- HSRP Active for VLAN 10, 11, 30, 31, 50, 70, 71, 90, 95 and 110; HSRP Standby for the other routed VLANs.
- Primary STP root for the same VLANs; secondary root for the other VLANs.
- LACP EtherChannel member toward Batam-Core-2; Po1 carries VLAN 100.
- SVI VLAN 100 `10.30.100.9/30` for floating-default next-hop.
- Primary default route via Batam-Edge G0/0 (`10.30.100.2`); floating backup via Batam-Core-2 SVI VLAN 100 (`10.30.100.10`, AD 10).
- Routed F0/24 toward Batam-Edge G0/0 (`10.30.100.0/30`).
- `spanning-tree guard root` on F0/1-F0/7.

### 4.2 Batam-Core-2

- Layer 3 switching.
- SDM template `dual-ipv4-and-ipv6 default` (reload required) for IPv6.
- IPv6 router and Router Advertisement sender for VLAN 20, 40 and 60 (VLAN 40 and 60 planned); RA suppressed on VLAN 10, 30 and 50.
- Redundant SVI and gateway services.
- HSRP Active for VLAN 20, 21, 40, 41, 60, 61, 80, 99, 120 and 150; HSRP Standby for the other routed VLANs.
- Primary STP root for the same VLANs; secondary root for the other VLANs.
- LACP EtherChannel member toward Batam-Core-1; Po1 carries VLAN 100.
- SVI VLAN 100 `10.30.100.10/30` for floating-default next-hop.
- Primary default route via Batam-Edge G0/1 (`10.30.100.6`); floating backup via Batam-Core-1 SVI VLAN 100 (`10.30.100.9`, AD 10).
- Routed F0/24 toward Batam-Edge G0/1 (`10.30.100.4/30`).
- Production IOS DHCP pool `AP-UTAMA-VLAN95` for APs in VLAN 95 (`.10-.250`) with `ip dhcp excluded-address`. PT baseline: APs are static VLAN 99; `WIFI-FLAT-VLAN99` serves wireless clients and the obsolete `AP-CADANGAN-VLAN99` is not used.
- `spanning-tree guard root` on F0/1-F0/7.

Tanjungpinang mirrors these roles with `-B` device names, `10.31.x.x` addresses, and the B-specific VLANs 115, 150 and 151.

### 4.3 Access Switches

| Device | Campus | Responsibility |
|---|---|---|
| Batam-Access-FTIM | Batam | FTIM endpoints (VLAN 10), lab 110, 10 APs |
| Batam-Access-FTDS | Batam | FTDS endpoints (VLAN 20), cyber lab 120, 10 APs |
| Batam-Access-FMPL | Batam | FMPL endpoints (VLAN 30), 10 APs |
| Batam-Access-FBPI | Batam | FBPI endpoints (VLAN 40), 10 APs |
| Batam-Access-Rektorat-IT | Batam | Administration, server farm, DMZ, WLC, APs, Batam-PC-Pengelola-Jaringan |
| Batam-Access-Perpustakaan | Batam | Library PCs (VLAN 60), 6 APs |
| Batam-Access-Asrama | Batam | Dormitory APs (6) |
| Tanjungpinang-Access-FKP to Tanjungpinang-Access-FKBM | Tanjungpinang | Four faculty buildings, 10 APs each |
| Tanjungpinang-Access-Rektorat-IT | Tanjungpinang | Administration, library, server farm, WLC, APs, Batam-PC-Pengelola-Jaringan |
| Tanjungpinang-Access-Asrama | Tanjungpinang | Dormitory APs (20) |
| Tanjungpinang-Access-Stasiun-Laut | Tanjungpinang | Sea station sensor (VLAN 115), 2 APs |

Access switch functions:

- Endpoint connectivity.
- Access VLAN assignment.
- Trunk uplinks to both Core switches (native 999, explicit allowed lists).
- STP participation.
- Port security on endpoint ports (sticky, max 1, violation shutdown). AP ports are excluded.
- PortFast + BPDU Guard on endpoint and AP ports.
- DHCP snooping (trust on uplinks and DHCP server port; rate limit 15 on endpoints).
- Unused-port shutdown and VLAN 998.
- Management through VLAN 99 (`interface vlan 99`, `ip default-gateway` = campus VLAN 99 virtual IP).
- `switchport nonegotiate` on all access and trunk ports (DTP off).
- Production AP ports are access VLAN 95; the PT baseline uses access VLAN 99.
- Ordinary access trunks carry only the local wired VLAN, VLAN 95, and VLAN 99; on Batam, Batam-Access-FTIM also carries VLAN 110 and Batam-Access-FTDS carries VLAN 120. They never carry student or dormitory Wi-Fi VLANs.

### 4.4 Edge and ISP Devices

**Batam-Edge (Batam)**
- Campus-to-external routing.
- Static/default route handling.
- **PAT configuration:** inside G0/0 (`10.30.100.2`), inside G0/1 (`10.30.100.6`), outside G0/2 (`203.0.113.2`); `ip nat inside source list 1 interface g0/2 overload` with ACL `permit 10.30.0.0 0.0.255.255`.
- **Return routes toward campus:** per HSRP group with primary (AD 1) and floating backup (AD 5). The Batam-Core-1 group includes VLAN 10, 11, 30, 31, 50, 70, 71, 90, 95 and 110. The Batam-Core-2 group includes VLAN 20, 21, 40, 41, 60, 61, 80, 99, 120 and 150.
- **DMZ static NAT:** HTTPS from outside is forwarded to `10.30.71.10` through `ip nat inside source static tcp 10.30.71.10 443 203.0.113.2 443`. PT 9.0.1 rejects the port-forwarding form; the explicit global address is accepted and appears in `show ip nat translations` as `tcp 203.0.113.2:443 10.30.71.10:443`.
- Default route toward Batam-ISP G0/0 (`203.0.113.1`).
- **Single point of failure** - documented in section 12.

**Tanjungpinang-Edge (Tanjungpinang)**
- Tanjungpinang external routing with the same pattern.
- Inside G0/0 (`10.31.100.2`) and G0/1 (`10.31.100.6`); outside G0/2 (`203.0.113.6`).
- Return routes per HSRP group: Tanjungpinang-Core-1 group includes VLAN 10, 11, 30, 31, 50, 70, 90, 95, 115 and 151. Tanjungpinang-Core-2 group includes VLAN 20, 21, 40, 41, 60, 61, 80, 99 and 150.
- Default route toward Tanjungpinang-ISP G0/0 (`203.0.113.5`).

**Batam-ISP and Tanjungpinang-ISP**
- Simulated external networks.
- Batam-ISP G0/0 `203.0.113.1/30` toward Batam-Edge G0/2; G0/1 `198.51.100.1/24` toward Internet-Simulasi; G0/2 `203.0.113.9/30` toward Tanjungpinang-ISP.
- Tanjungpinang-ISP G0/0 `203.0.113.5/30` toward Tanjungpinang-Edge G0/2; G0/1 `203.0.113.10/30` toward Batam-ISP.
- No route to the campus supernets is needed because PAT replies go to the edge public addresses.

**Internet-Simulasi**
- External web server (`198.51.100.10/24`, gateway `198.51.100.1`).
- HTTP and HTTPS on; `index.html` titled "Simulated Internet".
- Connected to Batam-ISP G0/1 via copper cross-over cable.

### 4.5 Servers, Management Host and Wireless Devices

| Device | Address | VLAN | Role |
|---|---|---|---|
| Batam-Server-DHCP-DNS / Tanjungpinang-Server-DHCP-DNS | `10.30.70.10` / `10.31.70.10` | 70 | DHCPv4 server + DNS |
| Batam-Server-Web-Portal / Tanjungpinang-Server-Web-Portal | `10.30.70.12` / `10.31.70.12` | 70 | HTTPS campus portal |
| Batam-Server-Portal-Riset-DMZ | `10.30.71.10` | 71 | Research and partner portal |
| Batam-PC-Pengelola-Jaringan | `10.30.99.30` / `10.31.99.30` | 99 | Authorized SSH source |
| Batam-WLC / Tanjungpinang-WLC | `10.30.99.20` / `10.31.99.20` | 99 | Wireless controllers |
| APs | `10.30.95.10-250` / `10.31.95.10-250` | 95 | Cisco 3702i APs, `AP-UTAMA-VLAN95` |
| DNS (dedicated) | `10.30.70.11` / `10.31.70.11` | 70 | Reserved |
| Batam-Server-Operasional | `10.30.70.13` / `10.31.70.13` | 70 | Reserved for AAA/Syslog/NTP |

- DHCP service: one pool per client VLAN on each DHCP server (Server-PT Start-IP method; Start IP `.21`). Production IOS pool `AP-UTAMA-VLAN95` on Batam-Core-2 serves APs in VLAN 95; PT baseline `WIFI-FLAT-VLAN99` serves wireless clients.
- DNS service: per campus portal and external test records.
- Batam-WLC / Tanjungpinang-WLC manage the 3702i APs. **PT baseline 2026-12-12 uses flat VLAN 99 and one unique SSID per AP** (`3TIMA-BTM-*` / `3TIMA-TJP-*`); production uses role-based SSIDs with per-building VLANs. See `07-Documentation/wlc-flat-ssid-plan.md`. Production SSIDs are `Kampus-Mahasiswa` (mapped to VLAN 11/21/31/41/61 by AP group), `Kampus-Staf` (VLAN 90), `Kampus-Tamu` (VLAN 80), `Kampus-Asrama` (Batam, VLAN 150), and `Kampus-Asrama-Putra`/`Kampus-Asrama-Putri` (Tanjungpinang, VLAN 150/151). The per-building `Kampus-Mahasiswa-F1`..`F4`/`Pustaka` names are compatibility names, not the production target. WPA2-PSK is the baseline; WPA2-Enterprise is the production recommendation.
- WLC management is **untagged on native VLAN 99**; its IP is in the VLAN 99 subnet (`10.30.99.20` / `10.31.99.20`). AP management is in VLAN 95. The WLC trunk uses native 99 and carries 80, 90, 99 and all campus Wi-Fi client VLANs. In WLC PT, set management VLAN Identifier `0`; setting it to `99` triggers the duplicate DHCP-server validation error.
- The WLC GUI is reached from Batam-PC-Pengelola-Jaringan. Batam-PC-Administrasi-Kampus is denied by the policy matrix; this is by design, not an error.
- Packet Tracer limitation: HTTPS is simulated without certificates/cipher negotiation; do not claim TLS security.

## 5. VLAN Architecture

| VLAN | Name Batam / Tanjungpinang | Subnet Batam | Subnet Tanjungpinang | Function |
|---:|---|---|---|---|
| 10 | KABEL-FTIM / KABEL-FKP | 10.30.10.0/24 | 10.31.10.0/24 | Wired faculty 1 |
| 20 | KABEL-FTDS / KABEL-FPP | 10.30.20.0/24 | 10.31.20.0/24 | Wired faculty 2 |
| 30 | KABEL-FMPL / KABEL-FAPP | 10.30.30.0/24 | 10.31.30.0/24 | Wired faculty 3 |
| 40 | KABEL-FBPI / KABEL-FKBM | 10.30.40.0/24 | 10.31.40.0/24 | Wired faculty 4 |
| 50 | KABEL-ADMINISTRASI | 10.30.50.0/24 | 10.31.50.0/24 | Administration |
| 60 | KABEL-PERPUSTAKAAN | 10.30.60.0/24 | 10.31.60.0/24 | Library |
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
| 71 | SERVER-DMZ | 10.30.71.0/24 | - | DMZ |
| 110 | LAB-INDUSTRI | 10.30.110.0/24 | - | Industrial lab |
| 120 | LAB-SIBER | 10.30.120.0/24 | - | Cyber lab |
| 150 | WIFI-ASRAMA / WIFI-ASRAMA-PUTRA | 10.30.148.0/23 | 10.31.148.0/22 | Dormitory |
| 151 | WIFI-ASRAMA-PUTRI | - | 10.31.152.0/22 | Dormitory |
| 115 | STASIUN-LAUT | - | 10.31.115.0/24 | Sea station |
| 100 | TRANSIT-INTI | 10.30.100.8/30 | 10.31.100.8/30 | Core-to-core transit |
| 998 | TIDAK-DIPAKAI | No SVI | No SVI | Unused ports |
| 999 | NATIVE-TRUNK | No SVI | No SVI | Trunk native VLAN |

VLAN naming must remain identical across requirements, architecture, addressing plans, and Packet Tracer configurations.

VLAN 1 is not used for user access or management. Wi-Fi client VLANs (11, 21, 31, 41, 61, 150, 151) are not configured on ordinary access switches; production AP ports use access VLAN 95, while the PT baseline uses VLAN 99.

**VLAN 100 is carried only on Po1 and is not allowed on any access trunk.** It has no HSRP virtual IP, no DHCP pool, and no STP root role.

## 6. Layer 2 Architecture

### 6.1 Access-to-Core Links

Each Access switch has two separate trunk uplinks:

- One toward Batam-Core-1.
- One toward Batam-Core-2.

The links carry only the VLANs required by that Access switch. Native VLAN 999 is used consistently on the Core-to-Access and Core-to-Core trunks (the WLC trunk is the documented exception, section 10). VLAN 998 is reserved for unused ports. VLAN 100 is **not** allowed on access trunks.

The allowed VLAN list must be explicit and consistent at both ends. `switchport nonegotiate` disables DTP.

### 6.2 STP

Rapid PVST+ is the target where supported.

Planned root placement:

| Device | Intended Role |
|---|---|
| Batam-Core-1 | Primary root for VLAN 10, 11, 30, 31, 50, 70, 71, 90, 95, 110; secondary root for the other VLANs |
| Batam-Core-2 | Primary root for VLAN 20, 21, 40, 41, 60, 61, 80, 99, 120, 150; secondary root for the other VLANs |
| Access switches | Non-root bridges |

`spanning-tree guard root` is configured on Batam-Core-1/SW2 F0/1-F0/7 (toward access). Tanjungpinang uses the same pattern on F0/1-F0/7, with F0/7 on Tanjungpinang-Core-1 going to `Tanjungpinang-Access-Stasiun-Laut`.

STP must be verified by examining root bridge identity, port roles, forwarding/blocking states, and behavior after link failure.

### 6.3 EtherChannel

Batam-Core-1 and Batam-Core-2 are connected using an LACP EtherChannel (Po1, G0/1-G0/2).

The Core-to-Core Port-Channel is a Layer 2 trunk. Its allowed VLAN list includes VLAN 100 and all campus VLANs: `10-99,100,110,120,150` on Batam and `10-99,100,115,150,151` on Tanjungpinang. Native VLAN 999.

EtherChannel member links must have matching parameters and be verified using `show etherchannel summary` and `show etherchannel port-channel`.

Do not bundle ordinary uplinks from one Access switch to two independent Core switches into one EtherChannel.

## 7. Layer 3 Architecture

### 7.1 Inter-VLAN Routing

Inter-VLAN routing uses SVIs on the Layer 3 Core switches.

Each routed VLAN has corresponding SVI addressing on the two Core switches. The Core switches provide routing between authorized VLANs. **Security policy (the inter-VLAN policy matrix) determines which traffic is permitted; identical ACLs are applied inbound on each client SVI on both cores.**

### 7.2 HSRP

HSRP provides virtual IPv4 default gateways.

Addressing convention:

| Address | Purpose |
|---|---|
| `10.X.VLAN.1` | HSRP Virtual IP |
| `10.X.VLAN.2` | First core SVI |
| `10.X.VLAN.3` | Second core SVI |

HSRP uses per-VLAN load-sharing between the two Core switches on each campus:

| VLAN | Batam Active | Tanjungpinang Active | STP Root |
|---:|---|---|---|
| 10, 11, 30, 31, 50, 70, 90, 95 | Batam-Core-1 | Tanjungpinang-Core-1 | Active core |
| 20, 21, 40, 41, 60, 61, 80, 99 | Batam-Core-2 | Tanjungpinang-Core-2 | Active core |
| 71, 110 | Batam-Core-1 | - | Batam-Core-1 |
| 120, 150 (Batam) | Batam-Core-2 | - | Batam-Core-2 |
| 115, 151 | - | Tanjungpinang-Core-1 | Tanjungpinang-Core-1 |
| 150 (Tanjungpinang) | - | Tanjungpinang-Core-2 | Tanjungpinang-Core-2 |

Rules:

- HSRP group number equals the VLAN ID. Preemption is enabled on all core switches.
- The STP root for each VLAN is the same switch as the HSRP Active router, so Layer 2 and Layer 3 forwarding paths coincide.
- The virtual IP remains `.1` in every VLAN; `.2` is the first core and `.3` is the second core regardless of the Active role.
- Failure of one Core switch affects only its active VLANs. Failover tests are run per VLAN group.
- `Tanjungpinang-Access-Stasiun-Laut` has HSRP on both cores but only one uplink. If the uplink fails, the sea station is isolated. This is a documented SPOF.
- **VLAN 100 has no HSRP role.**

HSRP must be verified using active/standby status and an actual gateway continuity test.

IPv6 gateway behavior must be designed and verified separately. IPv4 HSRP does not automatically provide IPv6 first-hop redundancy.

### 7.3 IPv4 Routing

The baseline uses IPv4 static routing:

- **Campus routes:** Inter-VLAN via SVIs.
- **Core default routes, Batam:**
  - Batam-Core-1: primary via Batam-Edge G0/0 (`10.30.100.2`, AD 1); floating via Batam-Core-2 SVI VLAN 100 (`10.30.100.10`, AD 10).
  - Batam-Core-2: primary via Batam-Edge G0/1 (`10.30.100.6`, AD 1); floating via Batam-Core-1 SVI VLAN 100 (`10.30.100.9`, AD 10).
- **Core default routes, Tanjungpinang:** the same pattern with `10.31.100.x` and `-B` devices.
- **Transit VLAN 100** (`10.30.100.8/30` and `10.31.100.8/30` over Po1) carries the floating-default next-hop between cores.
- **Batam-Edge return routes** per HSRP group with primary (AD 1) and floating backup (AD 5). The Batam-Core-1 group includes VLAN 10, 11, 30, 31, 50, 70, 71, 90, 95 and 110; the Batam-Core-2 group includes VLAN 20, 21, 40, 41, 60, 61, 80, 99, 120 and 150.
- **Tanjungpinang-Edge return routes** mirror the pattern with VLAN 115 and 151 in the Tanjungpinang-Core-1 group and 150 in the Tanjungpinang-Core-2 group.
- **PAT** on each edge router (inside toward the cores; outside toward the ISP).
- **DMZ static NAT** on Batam-Edge forwards HTTPS to `10.30.71.10` using the explicit outside address `203.0.113.2` (the `interface` form is rejected by PT 9.0.1).
- **Known behaviour:** if both Core-to-Edge links fail, the two floating defaults point at each other and packets loop to TTL expiry. Documented; not an edge failure recovery.

OSPF and BGP are not part of the baseline.

### 7.4 IPv6 Routing

IPv6 addressing and routing are mandatory for the SLAAC demonstration on VLAN 10 and VLAN 20, expanded to VLAN 30, 40, 50 and 60 (planned). New VLANs are IPv4 only.

Both campuses use SDM template `dual-ipv4-and-ipv6 default` (reload required) and `ipv6 unicast-routing`.

IPv6 ACLs mirror the IPv4 policy intent on VLAN 10-60 (ICMPv6 + DHCPv6 only; everything else denied). `ipv6 access-list` and `ipv6 traffic-filter` are accepted on 3560-24PS once the SDM template `dual-ipv4-and-ipv6` is active (validation item limitasi IPv6 ACL awalnya ditolak template desktop default passed for VLAN 10 and 20; `ipv6 traffic-filter` is verified live on PT 9.0.1). If any new SVI rejects it, record a limitation.

IPv6 routing and gateway behavior must be verified separately from IPv4.

## 8. DHCP and DNS Architecture

Each campus has a centralized DHCPv4 server and DNS service on `Batam-Server-DHCP-DNS` in VLAN 70: `10.30.70.10` on Batam, `10.31.70.10` on Tanjungpinang. The default gateway is the VLAN 70 virtual IP `.1`.

Remote client VLANs use DHCP relay through `ip helper-address` on the SVI (both cores). No helper is configured on VLAN 70, 95, 99, or 110.

**Server-PT DHCP pools** (one per client VLAN, Start IP `.21` because Server-PT has no exclusion list). The full pool table is in `vlan-ip-plan.md` section 3.3. Pools cover wired VLANs 10-60, guest 80, staff 90, student Wi-Fi 11-61, dormitory 150/151, and the campus-specific VLANs 71, 120, and 115. VLAN 110 is static.

**Production IOS DHCP pool on Batam-Core-2** (`AP-UTAMA-VLAN95`) serves APs in VLAN 95 and demonstrates real `ip dhcp excluded-address`. This is not used in the PT baseline, where APs are static:

```text
ip dhcp excluded-address 10.30.95.1 10.30.95.9
ip dhcp excluded-address 10.30.95.251 10.30.95.254
ip dhcp pool AP-UTAMA-VLAN95
 network 10.30.95.0 255.255.255.0
 default-router 10.30.95.1
 option 150 ip 10.30.99.20
 lease 0 8
```

The obsolete `AP-CADANGAN-VLAN99` backup pool is replaced in the PT baseline by the client pool `WIFI-FLAT-VLAN99`:

```text
ip dhcp excluded-address 10.30.99.1 10.30.99.149
ip dhcp excluded-address 10.30.99.200 10.30.99.254
ip dhcp pool WIFI-FLAT-VLAN99
 network 10.30.99.0 255.255.255.0
 default-router 10.30.99.1
 dns-server 10.30.70.10
 lease 0 8
```

PT baseline APs use static `10.30.99.101-.107` / `10.31.99.101-.108`; clients lease `.150-.199`. Tanjungpinang uses `10.31.95.x` for the production AP pool and `10.31.99.20` for the WLC.

Option 150 is used in production because the Cisco 3702i does not join the WLC 3504 with option 43. The PT baseline does not use option 150 because APs are static. No `ip helper-address` is needed on VLAN 95 or VLAN 99 because the pools are local.

**DNS service:** each campus DNS server provides portal and external test records. The exact names and values are documented in the playbook. Domain `.test` is reserved (RFC 2606).

IPv6 client addressing is SLAAC on VLAN 10-60. DHCPv6 is not used (limitasi DHCPv6 tidak didukung, section 9). Router Advertisement configuration is specified in `ipv6-plan.md`.

## 9. IPv6 Architecture

IPv6 is a mandatory project requirement.

Batam prefix: `2001:db8:3000::/48`. Tanjungpinang prefix: `2001:db8:3001::/48`.

Each routed IPv6 VLAN uses `/64`. Only VLAN 10-60 have IPv6. New VLANs are IPv4 only.

Client addressing:

| VLAN | Prefix Batam | Prefix Tanjungpinang | Method |
|---:|---|---|---|
| 10 | `2001:db8:3000:10::/64` | `2001:db8:3001:10::/64` | SLAAC |
| 20 | `2001:db8:3000:20::/64` | `2001:db8:3001:20::/64` | SLAAC (limitasi DHCPv6 tidak didukung) |
| 30 | `2001:db8:3000:30::/64` | `2001:db8:3001:30::/64` | SLAAC (planned) |
| 40 | `2001:db8:3000:40::/64` | `2001:db8:3001:40::/64` | SLAAC (planned) |
| 50 | `2001:db8:3000:50::/64` | `2001:db8:3001:50::/64` | SLAAC (planned) |
| 60 | `2001:db8:3000:60::/64` | `2001:db8:3001:60::/64` | SLAAC (planned) |

IPv6 gateway and Router Advertisement behavior must be documented. Do not claim IPv6 HSRP or first-hop redundancy unless it is actually supported and tested.

The designated IPv6 router for each VLAN is the HSRP Active core for that VLAN; the other core keeps its address but suppresses Router Advertisements (`ipv6 nd ra suppress`, verified live on PT 9.0.1). Every IPv6 VLAN uses SLAAC: `ipv6 dhcp pool`, `ipv6 nd prefix ... no-autoconfig` and `ipv6 dhcp relay destination` are not accepted on the cores (limitasi DHCPv6 tidak didukung), so no DHCPv6 pool or managed-config flag is configured.

IPv6 does not use HSRP. If the designated core fails, IPv6 on those VLANs has no failover, while IPv4 stays available through HSRP. This is recorded in the SPOF register.

VLAN 30-60 are planned. They count as implemented only after a client obtains a SLAAC address.

VLAN 100 and all new VLANs have no IPv6 configuration.

## 10. Wireless Architecture

| SSID | Client VLAN | Purpose |
|---|---|---|
| `Kampus-Mahasiswa` | 11, 21, 31, 41, 61 by AP group | Student Wi-Fi |
| `Kampus-Staf` | 90 | Staff Wi-Fi |
| `Kampus-Tamu` | 80 | Guest Wi-Fi |
| `Kampus-Asrama` (Batam) | 150 | Dormitory Wi-Fi |
| `Kampus-Asrama-Putra` / `Kampus-Asrama-Putri` (Tanjungpinang) | 150 / 151 | Dormitory Wi-Fi |

Production uses role-based SSIDs; `Kampus-Mahasiswa` maps to the per-building VLANs through AP groups. The PT baseline uses flat VLAN 99 and one unique SSID per AP (`3TIMA-BTM-*` / `3TIMA-TJP-*`); the per-building `Kampus-Mahasiswa-F1`..`F4`/`Pustaka` names are compatibility names, not the production target.

Each campus has a Cisco WLC 3504: `10.30.99.20` on Batam and `10.31.99.20` on Tanjungpinang. APs are Cisco 3702i lightweight APs. Each AP connects directly to a port on its building switch; the production port is an access port in VLAN 95, while the PT baseline uses access VLAN 99.

The WLC port on `Batam-Access-Rektorat-IT` / `Tanjungpinang-Access-Rektorat-IT` is a trunk with native VLAN 99. It carries VLAN 80, 90, 99 and every Wi-Fi client VLAN for that campus. The WLC sends management untagged, so VLAN 99 rides the native VLAN; on physical hardware management may be tagged (limitasi WLC mengirim management untagged (native VLAN 99)).

Production AP addressing: DHCP from `AP-UTAMA-VLAN95` on Batam-Core-2 in VLAN 95 (`.10-.250`). PT baseline AP addressing: static VLAN 99 (`10.30.99.101-.107` / `10.31.99.101-.108`) and static controller. WLC discovery in production uses option 150; the 3702i does not join with option 43 (limitasi AP discovery butuh DHCP option 150). The PT baseline does not use option 150.

AP counts: 56 on Batam, 72 on Tanjungpinang. Details are in `00-Foundation/04-wireless.md`. Batam is at about 95% of the WLC 3504 client capacity; a second WLC or a larger model is a production recommendation.

Mode: local (central switching) is the baseline. In local mode, client traffic is tunneled to the WLC and then placed on the client VLAN. Wi-Fi client VLANs therefore do not exist on ordinary access switches. FlexConnect is a production recommendation for busy buildings and the Tanjungpinang sea station; it is not simulated.

WPA2-PSK is the baseline target. WPA2-Enterprise with WLC/RADIUS is the production recommendation. Channel planning should consider non-overlapping 2.4 GHz channels 1, 6, and 11 where applicable.

Guest traffic is restricted from unauthorized internal campus resources by the policy matrix (section 11.2). Student and dormitory traffic is restricted in the same way.

**Packet Tracer limitation:** if WLC 3504 cannot manage AP 3702i or tag VLANs in the selected PT version, fall back to standalone AccessPoint-PT with WPA2-PSK and record the limitation. **Verified PT 9.0.1 fallback (2026-12-12):** WLC 3504 could not pass wireless clients to the dynamic per-building VLANs. Every WLAN is mapped to the `management` interface (VLAN 0/untagged, switch native VLAN 99); APs use static management IPs and a static controller; wireless clients use the local `WIFI-FLAT-VLAN99` pool on Core-2 (`10.30.99.0/24` / `10.31.99.0/24`). A client obtained `10.30.99.116`, pinged the gateway and DNS successfully. In the PT baseline, AP management is also moved to VLAN 99 so APs, WLC, and clients share the same L2; production remains AP management VLAN 95. Per-building VLANs remain the production design, not the PT baseline. See `07-Documentation/session-decisions-20261212.md`.

## 11. Security Architecture

### 11.1 Layer 2 Security

| Control | Where | Command |
|---|---|---|
| Port security | End-user ports only; servers, WLC trunk and AP ports excluded. AP ports use VLAN 95 and no port security | Sticky, max 1, violation shutdown |
| PortFast | Endpoint access ports and AP ports; never on trunks | `spanning-tree portfast` (per interface) |
| BPDU Guard | Same endpoint and AP ports; never on trunks | `spanning-tree bpduguard enable` |
| errdisable recovery | ACC switches | Not supported on the 2960-24TT in PT 9.0.1 (limitasi errdisable recovery ditolak). Recover a port manually with `shutdown` then `no shutdown`; `show errdisable recovery` gives no usable output. |
| Root Guard | CORE F0/1-F0/7 | `spanning-tree guard root` |
| DTP off | All access and trunk ports | `switchport nonegotiate` |
| Allowed VLAN lists | Trunks | Explicit, same at both ends (Po1 adds 100) |
| Unused ports | All switches | VLAN 998, shutdown |
| Native VLAN | Trunks | 999 (exception: WLC trunk F0/2 uses 99; limitasi WLC mengirim management untagged (native VLAN 99)) |
| DHCP snooping | ACC switches | `ip dhcp snooping`, VLAN list includes local wired VLANs, 95, and campus-specific VLANs; trust on uplinks, DHCP server port, and WLC trunk |
| DAI / IPSG | - | Record as limitation if PT lacks it; do not claim |

`ip dhcp snooping`, `no ip dhcp snooping information option`, and `show ip dhcp snooping` are verified live on PT 9.0.1. `no ip dhcp snooping information option` is needed because the core relay does not accept packets carrying option 82 inserted at the access switch.

The snooping VLAN list excludes VLANs 100, 998 and 999. The WLC trunk must be trusted because wireless client DHCP Offers return through it.

### 11.2 Layer 3 Security — Inter-VLAN Policy Matrix

ACLs enforce segmentation and guest/student/dormitory restrictions. Identical ACLs are applied inbound on each client SVI on both cores with identical names and content.

| Source | DHCP / DNS | Portal / CBT | Other servers | Other VLANs | Internet |
|---|---|---|---|---|---|
| Faculty wired (10-40) | Yes | Yes | Limited | ICMP only | Yes |
| Admin / Library (50, 60) | Yes | Yes | Limited | ICMP only | Yes |
| Student Wi-Fi (11-61) | Yes | Yes - Batam-Server-Web-Portal | No | No | Yes |
| Dormitory (150, 151) | Yes | Yes - Batam-Server-Web-Portal | No | No | Yes |
| Guest (80) | Yes | Yes - Batam-Server-Web-Portal (documented exception) | No | No | Yes |
| Staff Wi-Fi (90) | Yes | Yes | Limited | ICMP only | Yes |
| AP management (95) | DHCP only | No | No | CAPWAP to WLC + ICMP | No |
| Industrial lab (110) | No (static) | No | No | No | No |
| Cyber lab (120) | Yes | No | No | No | Yes |
| DMZ (71) | Yes | From outside only | Specific HTTPS to VLAN 70 | No initiate | Yes |
| Sea station (115) | Yes | Yes | HTTPS to VLAN 70 only | No | Yes - only after campus deny |
| Management (99) | Yes | Yes | Yes | Permit all | Yes |

`Limited` means DNS (UDP 53) and HTTPS (TCP 443) to the server farm `10.x.70.0/24` (reserved for Batam-Server-Operasional expansion) plus diagnostic ICMP. Batam-Server-Web-Portal (`10.30.70.12` / `10.31.70.12`) is the portal and CBT exam host; student and dormitory ACLs permit HTTPS only to that host. Guest is a documented exception: DHCP/DNS plus HTTPS to Batam-Server-Web-Portal only. For the sea station, Internet is allowed only after campus prefixes are denied.

Echo replies must pass back, so every client ACL, including `ACL-TAMU-MASUK`, has `permit icmp any any echo-reply` immediately after the DHCP permit and before any deny. DHCP discovery (`udp bootpc -> bootps`) is permitted first. The Guest ACL has no `established` line because PT ACLs are not stateful.

Batam VLAN 110 allows only ICMP to its gateway. VLAN 120 allows Internet but denies campus VLANs. VLAN 71 is reachable from outside through static NAT but cannot initiate to client VLANs. Tanjungpinang VLAN 115 allows DHCP, DNS, portal, HTTPS to VLAN 70, and Internet only after the campus prefixes are denied, but no other campus VLAN.

### 11.3 IPv6 Security Parity

VLAN 10-60 have IPv6; VLAN 30-60 are planned. Policy: ICMPv6 and DHCPv6 only; everything else denied. Applied inbound on both cores with the same ACL name and content. The DHCPv6 permit is kept for parity although every IPv6 VLAN uses SLAAC.

```text
ipv6 access-list ACL-IPV6-KLIEN-MASUK
 permit icmp any any
 permit udp any eq 546 any eq 547
 deny ipv6 any any
interface vlan 10
 ipv6 traffic-filter ACL-IPV6-KLIEN-MASUK in
interface vlan 20
 ipv6 traffic-filter ACL-IPV6-KLIEN-MASUK in
interface vlan 30
 ipv6 traffic-filter ACL-IPV6-KLIEN-MASUK in
interface vlan 40
 ipv6 traffic-filter ACL-IPV6-KLIEN-MASUK in
interface vlan 50
 ipv6 traffic-filter ACL-IPV6-KLIEN-MASUK in
interface vlan 60
 ipv6 traffic-filter ACL-IPV6-KLIEN-MASUK in
```

limitasi IPv6 ACL awalnya ditolak template desktop default passed for VLAN 10 and VLAN 20 and is verified live on PT 9.0.1: `ipv6 traffic-filter` is accepted on 3560-24PS (both cores) after SDM `dual-ipv4-and-ipv6`. For VLAN 30-60 (planned), collect new evidence after applying; if any SVI rejects it, record a limitation and do not claim IPv6 filtering as enforced on that VLAN. New VLANs are IPv4 only and get no IPv6 ACL.

### 11.4 Management Security

Network management uses VLAN 99. **Batam-PC-Pengelola-Jaringan** is the authorized management source on each campus: `10.30.99.30` on Batam, `10.31.99.30` on Tanjungpinang. VTY access is restricted by one standard ACL, `ACL-AKSES-REMOTE-ADMIN`, applied with `access-class`. No extended ACL with the same name exists. The ACL is:

```text
ip access-list standard ACL-AKSES-REMOTE-ADMIN
 permit host 10.30.99.30
```

On Tanjungpinang, permit `10.31.99.30`.

SSH v2 only on VTY; console with local login. The return path for Batam-PC-Pengelola-Jaringan to the edge router is the VLAN 99 route via the active core.

Baseline lines on every device (where supported). The final design value for `line console 0` is `exec-timeout 5 0`. During the build it is temporarily set to `exec-timeout 0 0` and restored to `5 0` as the last step (CLI doc section 15). VTY lines keep `exec-timeout 5 0`.

```text
service timestamps debug datetime msec
service timestamps log datetime msec
line vty 0 4
 exec-timeout 5 0
line console 0
 exec-timeout 5 0
vtp mode transparent        ! switches only
spanning-tree mode rapid-pvst   ! switches only
```

RSA keys use `crypto key generate rsa general-keys modulus 1024` in Packet Tracer. Production should use at least 2048-bit RSA or ECDSA. The policy matrix denies VLAN 99 from every other VLAN, providing network-level control in addition to device-level `access-class`. Edge routers are managed through their transit addresses from Batam-PC-Pengelola-Jaringan. ISP routers are console-only. The WLC GUI follows the same rule: reachable from Batam-PC-Pengelola-Jaringan, denied from other VLANs.

## 12. Redundancy and Failover

| Component | Mechanism | Verification |
|---|---|---|
| Core | Two Layer 3 Core switches per campus | Core device failure scenario |
| Core interconnection | LACP EtherChannel Po1 | Member-link failure |
| Core floating default | VLAN 100 over Po1 (AD 10 backup) | Core-to-Edge link failure |
| Access uplinks | Dual uplinks and STP | Uplink failure; Tanjungpinang-Access-Stasiun-Laut is the exception |
| IPv4 gateway | HSRP | Active/standby and gateway continuity |
| IPv6 first hop | RA sender per VLAN, no FHRP | No failover; documented SPOF |
| External forward path | Static default via the edge router | Route and end-to-end test |
| External return path | Per-group edge return routes with AD 5 floating backup | Primary path failure and alternate core recovery |
| PAT | `show ip nat translations` | Translation evidence during external ping |

**SPOF register:**

| Weak point | Production mitigation | Project status |
|---|---|---|
| One access switch per building | Stack of two members or two switches | Accepted; PT uses one switch per building |
| Tanjungpinang-Access-Stasiun-Laut single uplink | Backup LTE or second radio link | Accepted risk; station is isolated if the link fails |
| One edge router per campus | Two edge routers with HSRP/GLBP | Documented; not built |
| Single DHCP/DNS server per campus | Two servers with DHCP failover | Documented; important for CBT |
| Single WLC per campus | WLC HA (SSO) | Documented; urgent for Batam |
| One ISP per campus | Two different ISPs | Production recommendation; outside the build |
| Single DMZ server (Batam) | Two servers behind a load balancer | Documented |
| Two cores in one room (A, tight land) | Separate fire-rated rooms or floors | Documented |
| IPv6 first hop per VLAN | No IPv6 FHRP | Documented; no failover |
| WLC 3504 near client limit (Batam) | Second WLC or larger model | Documented; 2,850 of 3,000 clients |
| AP PoE | PoE switch in production | 2960-24TT is not PoE; limitasi switch 2960-24TT tidak punya PoE |

**Scope of external return-path redundancy:** recovers from the loss of one Core-to-Edge link or one Core switch. It does not recover from edge router or ISP failure (single device). Do not claim otherwise.

Wireless service depends on the single WLC per campus: if it fails, all wireless access on that campus is lost (register SPOF dan slot ekspansi).

Redundancy must be demonstrated. A second cable or route is not sufficient evidence unless traffic actually recovers through it.

## 13. Verification Plan

| Test ID | Feature | Verification |
|---|---|---|
| ARC-01 | VLANs | `show vlan brief` on both campuses |
| ARC-02 | Trunks | `show interfaces trunk` (VLAN 100 on Po1, WLC trunk, no Wi-Fi VLANs on access trunks) |
| ARC-03 | MAC learning | `show mac address-table` |
| ARC-04 | STP | `show spanning-tree` |
| ARC-05 | EtherChannel | `show etherchannel summary` + `show etherchannel port-channel` |
| ARC-06 | Inter-VLAN routing | Authorized cross-VLAN tests per matrix |
| ARC-07 | HSRP | `show standby brief` and failover on both campuses |
| ARC-08 | DHCPv4 | DHCP binding and client configuration |
| ARC-09 | SLAAC | IPv6 client address and gateway on sample clients in VLAN 10-60 |
| ARC-10 | DHCPv6 | Not demonstrated (limitasi DHCPv6 tidak didukung); IPv6 client addressing is verified under ARC-09 |
| ARC-11 | IPv6 routing | `show ipv6 route` and connectivity |
| ARC-12 | WLAN | Client association and IP configuration; APs joined in the WLC GUI; WLC trunk native 99; `AP-UTAMA-VLAN95` option 150 |
| ARC-13 | Guest isolation | Permitted and denied traffic tests |
| ARC-14 | Security | Port-security, hardening, policy matrix evidence |
| ARC-15 | External routing | Route table and end-to-end connectivity |
| ARC-16 | DNS resolution | Portal and external names resolve from wired and wireless clients |
| ARC-17 | HTTPS portal | HTTPS by name and IP; HTTP fails |
| ARC-18 | PAT | `show ip nat translations` during external ping |
| ARC-19 | External destination | External test site loads through PAT |
| ARC-20 | SSH management | SSH from Batam-PC-Pengelola-Jaringan succeeds; SSH from non-MGMT VLAN fails |
| ARC-21 | DHCP exclusion | `show ip dhcp binding` and `show running-config \| include excluded` |
| ARC-22 | IPv6 ACL | `show ipv6 access-list` and `show ipv6 interface vlan XX`; or limitation recorded |
| ARC-23 | Edge return path | Failover from primary to backup core route |
| ARC-24 | HTTPS-only policy | HTTP request fails; HTTPS succeeds |
| ARC-25 | AP management | VLAN 95 SVI, HSRP, `AP-UTAMA-VLAN95`, option 150, and `ACL-AP-MASUK` verified |
| ARC-26 | New access switches | `Batam-Access-Perpustakaan`, `Batam-Access-Asrama`, `Tanjungpinang-Access-Asrama`, `Tanjungpinang-Access-Stasiun-Laut` management and trunks verified |
| ARC-27 | Campus-specific VLANs | VLAN 71, 110, 120, 115 behave per policy |
| ARC-28 | Capacity | Student and dormitory Wi-Fi subnets at or below 70% |
| ARC-29 | DMZ | External HTTPS reaches the DMZ server; DMZ cannot initiate to clients |
| ARC-30 | Sea station | VLAN 115 reaches allowed services; single-uplink failure isolates only the station |

Actual outcomes and evidence references are recorded in the test matrix.

## 14. Troubleshooting Architecture

Five fault scenarios must cover:

1. Layer 2.
2. Layer 3 / IPv4 routing.
3. DHCP.
4. IPv6 / WLAN.
5. Security / FHRP.

**Optional sixth fault (FLT-06)** covers the services/ACL layer: for example, an HTTPS or DNS service failure, or an ACL that blocks the portal. Recommended but not mandatory.

Each report uses the eight-element project format:

1. Initial Condition.
2. Symptom.
3. Evidence Collected.
4. Diagnostic Procedure.
5. Diagnostic Hypothesis.
6. Root Cause.
7. Corrective Action and Verification.
8. Lesson Learned.

## 15. Scope and Limitations

### Included Baseline

- Two independent campuses, each with four faculty networks.
- Shared services (Admin, Library, Server Farm, WLAN, Management).
- Seven Access switches per campus.
- Two Layer 3 Core switches per campus.
- Edge router and ISP simulation per campus; Internet-Simulasi is the external test destination.
- VLAN segmentation including VLAN 100 transit and VLAN 95 AP management.
- IPv4 and IPv6 (VLAN 10-60).
- DHCPv4, DNS, and SLAAC.
- STP and EtherChannel.
- HSRP.
- Static/default/floating static routing, including VLAN 100 transit and per-group edge return routes.
- NAT/PAT on each edge router.
- HTTPS campus portal.
- DMZ, industrial lab, cyber lab, sea station, and dormitory VLANs.
- WLAN with WLC, APs in every building, and student/staff/guest/dormitory SSIDs.
- Inter-VLAN policy matrix on both cores.
- IPv6 ACL parity (VLAN 10-60).
- Layer 2 hardening (PortFast, BPDU Guard, Root Guard, DTP off, DHCP snooping).
- Authorized management host (Batam-PC-Pengelola-Jaringan) with SSH-only VTY.
- Five troubleshooting scenarios (plus optional FLT-06).
- SPOF register and expansion slots.
- Capacity calculations and the real-vs-PT table.

### Excluded Baseline

- A third campus or branch campus outside Batam and Tanjungpinang.
- OSPF and BGP.
- Dual-ISP production architecture.
- WLC HA, production rate limiting, FlexConnect deployment, and PoE switches.
- Production hardware deployment, fiber installation, and outdoor AP mounting.
- Real TLS certificate validation and PKI (PT HTTPS is simulated).
- Advanced multi-chassis EtherChannel.
- Production load balancing or server HA.

### Packet Tracer Limitations

Feature support depends on selected models and simulator behavior. Unsupported features must be recorded as limitations. A production-design description is not evidence of Packet Tracer implementation.

Recorded simulator limits: HTTPS is simulated without certificates; PT ACLs are not stateful; DAI may be absent; WLC 3504 and AP 3702i features differ from real controllers (limitasi platform WLC 3504 dan AP 3702i); the WLC sends management untagged, so the F0/2 trunk uses native VLAN 99 (limitasi WLC mengirim management untagged (native VLAN 99)); AP discovery needs DHCP option 150, not option 43 (limitasi AP discovery butuh DHCP option 150); Server-PT has no DHCP exclusion list; `ipv6 dhcp pool`, `ipv6 nd prefix ... no-autoconfig` and `ipv6 dhcp relay destination` are not accepted on the cores (limitasi DHCPv6 tidak didukung), so every IPv6 VLAN uses SLAAC; IPv6 requires SDM template `dual-ipv4-and-ipv6`. Additional limits: PT 9.0.1 rejects the static NAT interface form, while the explicit global-address form is accepted and appears in translations (limitasi static NAT bentuk interface ditolak PT); AP join from VLAN 95 to the WLC in VLAN 99 may fail (limitasi AP join VLAN 95 ke WLC VLAN 99); AP groups may not be supported (limitasi AP group mungkin tidak didukung); FlexConnect is design only (limitasi FlexConnect hanya desain); the 2960-24TT has no PoE (limitasi switch 2960-24TT tidak punya PoE); Batam is near the WLC client limit (limitasi Batam dekat batas klien WLC); Tanjungpinang-Access-Stasiun-Laut has one uplink (limitasi Stasiun Laut hanya satu uplink); one switch represents one building (limitasi satu switch mewakili satu gedung); rate limiting is design only (limitasi rate limit hanya desain); WLC HA is not simulated (limitasi WLC HA tidak disimulasikan); new VLANs are IPv4 only (limitasi VLAN baru IPv4 saja); outdoor APs and fiber are documentation only (limitasi AP outdoor dan fiber hanya dokumentasi); capacity is proven by calculation, not thousands of PT clients (limitasi kapasitas dibuktikan lewat perhitungan); `errdisable recovery` is rejected on the 2960-24TT and port recovery is manual (limitasi errdisable recovery ditolak); Po1 LACP is `SU` with members `P` in the live baseline; `show lacp neighbor` is rejected by PT 9.0.1, so LACP verification uses `show etherchannel summary` (limitasi show lacp neighbor ditolak PT).

## 16. Related Documents

- `project-requirements.md`
- `logical-topology.md`
- `physical-topology.md`
- `ipv4-plan.md`
- `ipv6-plan.md`
- `vlan-ip-plan.md`
- `packet-tracer-build-map.md`
- `playbook-batam.md`
- `cli-batam.md`
- `traceability-matrix.xlsx`
- `test-matrix.xlsx`
- `00-Foundation/01-latar-belakang.md`
- `00-Foundation/02-kapasitas.md`
- `00-Foundation/03-perbedaan-kampus.md`
- `00-Foundation/04-wireless.md`

---

**Document Status:** Version 1.5 - Approved design baseline for two independent campuses, pending implementation validation.
