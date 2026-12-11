# Logical Topology - 3TIMA Campus Network

> **Singkatan:** WLC = Wireless LAN Controller (pengendali Wi-Fi); VLAN = Virtual Local Area Network; ACL = Access Control List (daftar kendali akses); DHCP = Dynamic Host Configuration Protocol; DNS = Domain Name System; HSRP = Hot Standby Router Protocol; DMZ = Demilitarized Zone (zona terisolasi); PoE = Power over Ethernet; PLC = Programmable Logic Controller; SSID = Service Set Identifier (nama Wi-Fi).

| Document Information | Value |
|---|---|
| Project | SRWE Final Project - Class A |
| Scenario | 3TIMA Campus Network |
| Document | Logical Topology Specification |
| Version | 1.5 |
| Date | 5 December 2026 |
| Status | Approved design baseline for two campuses; pending Packet Tracer validation |
| Reference | `project-requirements.md` 1.4, `network-architecture.md`, `ipv4-plan.md`, `ipv6-plan.md`, `vlan-ip-plan.md`, `00-Foundation/04-wireless.md` |

Formatted master: `logical-topology.tex`

---

## 1. Purpose

This document defines the logical topology for both 3TIMA campuses. It specifies device roles, link types, VLAN and subnet labels, redundancy relationships, and the Layer 2 / Layer 3 boundary.

Use this document as the basis for the logical topology diagram and Packet Tracer logical configuration. Batam and Tanjungpinang are independent networks; they are not a single extended Layer 2 domain.

## 2. Logical Topology Diagram

```mermaid
flowchart TB
    INET["Internet-Simulasi<br/>198.51.100.10/24<br/>External Web Server"]
    ISP["Batam-ISP 2911<br/>G0/0 203.0.113.1/30<br/>G0/1 198.51.100.1/24<br/>Simulated ISP"]
    EDGE["Batam-Edge 2911<br/>G0/0 10.30.100.2/30<br/>G0/1 10.30.100.6/30<br/>G0/2 203.0.113.2/30 (PAT outside)"]

    C1["Batam-Core-1 3560<br/>SVI 100 10.30.100.9/30<br/>HSRP Active: 10,11,30,31,50,70,71,90,95,110<br/>STP Root: same VLANs"]
    C2["Batam-Core-2 3560<br/>SVI 100 10.30.100.10/30<br/>HSRP Active: 20,21,40,41,60,61,80,99,120,150<br/>STP Root: same VLANs"]

    INET ---|"Copper cross-over<br/>198.51.100.0/24"| ISP
    ISP ---|"Routed /30<br/>203.0.113.0/30"| EDGE
    EDGE ---|"Routed /30<br/>10.30.100.0/30"| C1
    EDGE ---|"Routed /30<br/>10.30.100.4/30"| C2
    C1 <-->|"LACP Po1<br/>Trunk native 999<br/>VLAN 100"| C2

    subgraph ACCESS["Batam Access Layer - Layer 2"]
        A1["Batam-Access-FTIM<br/>FTIM<br/>VLAN 10,110 + AP 95"]
        A2["Batam-Access-FTDS<br/>FTDS<br/>VLAN 20,120 + AP 95"]
        A3["Batam-Access-FMPL<br/>FMPL<br/>VLAN 30 + AP 95"]
        A4["Batam-Access-FBPI<br/>FBPI<br/>VLAN 40 + AP 95"]
        AS["Batam-Access-Rektorat-IT<br/>Admin, server, DMZ, WLAN<br/>50,60,70,71,80,90,95,99 + Wi-Fi"]
        AL["Batam-Access-Perpustakaan<br/>Library<br/>60,95,99"]
        AA["Batam-Access-Asrama<br/>Dormitory<br/>95,99"]
    end

    C1 ---|"Trunk native 999"| A1
    C2 ---|"Trunk native 999"| A1
    C1 ---|"Trunk native 999"| A2
    C2 ---|"Trunk native 999"| A2
    C1 ---|"Trunk native 999"| A3
    C2 ---|"Trunk native 999"| A3
    C1 ---|"Trunk native 999"| A4
    C2 ---|"Trunk native 999"| A4
    C1 ---|"Trunk native 999"| AS
    C2 ---|"Trunk native 999"| AS
    C1 ---|"Trunk native 999"| AL
    C2 ---|"Trunk native 999"| AL
    C1 ---|"Trunk native 999"| AA
    C2 ---|"Trunk native 999"| AA

    subgraph SHARED["Batam Shared Services"]
        DHCP["Batam-Server-DHCP-DNS<br/>10.30.70.10"]
        WEB["Batam-Server-Web-Portal<br/>10.30.70.12"]
        DMZ["Batam-Server-Portal-Riset-DMZ<br/>10.30.71.10"]
        MGMT["Batam-PC-Pengelola-Jaringan<br/>10.30.99.30"]
        WLC["WLC 3504<br/>10.30.99.20<br/>Trunk native 99"]
        AP["APs in every building<br/>VLAN 95 management<br/>SSID to Wi-Fi VLAN"]
    end

    AS --- DHCP
    AS --- WEB
    AS --- DMZ
    AS --- MGMT
    AS ---|"Trunk native 99<br/>80,90,99 + Wi-Fi VLANs"| WLC
    WLC -.->|"CAPWAP"| AP
```

Tanjungpinang is a separate topology with its own core, edge, ISP, and WLC.

```mermaid
flowchart TB
    ISP["Batam-ISP 2911<br/>G0/0 203.0.113.1/30<br/>G0/1 198.51.100.1/24<br/>G0/2 203.0.113.9/30"]
    ISPB["Tanjungpinang-ISP 2911<br/>G0/0 203.0.113.5/30<br/>G0/1 203.0.113.10/30"]
    EDGE["Tanjungpinang-Edge 2911<br/>G0/0 10.31.100.2/30<br/>G0/1 10.31.100.6/30<br/>G0/2 203.0.113.6/30 (PAT outside)"]

    C1["Tanjungpinang-Core-1 3560<br/>SVI 100 10.31.100.9/30<br/>HSRP Active: 10,11,30,31,50,70,90,95,115,151"]
    C2["Tanjungpinang-Core-2 3560<br/>SVI 100 10.31.100.10/30<br/>HSRP Active: 20,21,40,41,60,61,80,99,150"]

    ISP ---|"Routed /30<br/>203.0.113.8/30"| ISPB
    ISPB ---|"Routed /30<br/>203.0.113.4/30"| EDGE
    EDGE ---|"Routed /30<br/>10.31.100.0/30"| C1
    EDGE ---|"Routed /30<br/>10.31.100.4/30"| C2
    C1 <-->|"LACP Po1<br/>Trunk native 999<br/>VLAN 100"| C2

    subgraph ACCESS["Tanjungpinang Access Layer - Layer 2"]
        B1["Tanjungpinang-Access-FKP<br/>FKP<br/>VLAN 10 + AP 95"]
        B2["Tanjungpinang-Access-FPP<br/>FPP<br/>VLAN 20 + AP 95"]
        B3["Tanjungpinang-Access-FAPP<br/>FAPP<br/>VLAN 30 + AP 95"]
        B4["Tanjungpinang-Access-FKBM<br/>FKBM<br/>VLAN 40 + AP 95"]
        BS["Tanjungpinang-Access-Rektorat-IT<br/>Admin, library, server, WLAN<br/>50,60,70,80,90,95,99 + Wi-Fi"]
        BA["Tanjungpinang-Access-Asrama<br/>Dormitory<br/>95,99"]
        BL["Tanjungpinang-Access-Stasiun-Laut<br/>Sea station<br/>115,95,99"]
    end

    C1 ---|"Trunk native 999"| B1
    C2 ---|"Trunk native 999"| B1
    C1 ---|"Trunk native 999"| B2
    C2 ---|"Trunk native 999"| B2
    C1 ---|"Trunk native 999"| B3
    C2 ---|"Trunk native 999"| B3
    C1 ---|"Trunk native 999"| B4
    C2 ---|"Trunk native 999"| B4
    C1 ---|"Trunk native 999"| BS
    C2 ---|"Trunk native 999"| BS
    C1 ---|"Trunk native 999"| BA
    C2 ---|"Trunk native 999"| BA
    C1 ---|"Single trunk native 999"| BL

    subgraph SHARED["Tanjungpinang Shared Services"]
        DHCP["Tanjungpinang-Server-DHCP-DNS<br/>10.31.70.10"]
        WEB["Tanjungpinang-Server-Web-Portal<br/>10.31.70.12"]
        MGMT["Batam-PC-Pengelola-Jaringan<br/>10.31.99.30"]
        WLC["Tanjungpinang-WLC<br/>10.31.99.20<br/>Trunk native 99"]
        AP["APs in every building<br/>VLAN 95 management<br/>SSID to Wi-Fi VLAN"]
    end

    BS --- DHCP
    BS --- WEB
    BS --- MGMT
    BS ---|"Trunk native 99<br/>80,90,99 + Wi-Fi VLANs"| WLC
    WLC -.->|"CAPWAP"| AP
```

## 3. HSRP and STP Role Allocation

This table is the single authoritative source for gateway and root-bridge roles. Other documents reference it.

| VLAN | Batam Active | Tanjungpinang Active | STP Root Primary |
|---|---|---|---|
| 10, 11, 30, 31, 50, 70, 90, 95 | Batam-Core-1 | Tanjungpinang-Core-1 | Active core |
| 20, 21, 40, 41, 60, 61, 80, 99 | Batam-Core-2 | Tanjungpinang-Core-2 | Active core |
| 71, 110 | Batam-Core-1 | - | Batam-Core-1 |
| 120, 150 (Batam) | Batam-Core-2 | - | Batam-Core-2 |
| 115, 151 | - | Tanjungpinang-Core-1 | Tanjungpinang-Core-1 |
| 150 (Tanjungpinang) | - | Tanjungpinang-Core-2 | Tanjungpinang-Core-2 |
| 100 (TRANSIT-INTI) | None | None | None |

Rules:

- HSRP group number equals the VLAN ID. Preemption is enabled on all core switches.
- The STP root for each VLAN is the same switch as the HSRP Active router, so Layer 2 and Layer 3 forwarding paths coincide.
- The virtual IP remains `.1` in every VLAN; `.2` is the first core and `.3` is the second core regardless of the Active role.
- Failure of one core affects only its active VLANs. Failover tests are run per VLAN group.
- **VLAN 100 is a routed transit subnet (`10.30.100.8/30` and `10.31.100.8/30`) with no hosts, no HSRP virtual IP, no DHCP, and no STP root role.** It is carried only on Po1 and is not allowed on any access trunk.
- `Tanjungpinang-Access-Stasiun-Laut` has one uplink to `Tanjungpinang-Core-1`. HSRP exists on both cores, but the access switch is isolated if its uplink fails. This is the documented exception.

### IPv6 First-Hop Roles

The designated IPv6 router (the core that sends Router Advertisements) is the HSRP Active core of the same VLAN. All IPv6-enabled VLANs use SLAAC.

| VLAN | Method | Batam RA Router | Tanjungpinang RA Router | Status |
|---:|---|---|---|---|
| 10 | SLAAC | Batam-Core-1 | Tanjungpinang-Core-1 | Implemented, client validation pending |
| 20 | SLAAC | Batam-Core-2 | Tanjungpinang-Core-2 | Implemented, client validation pending |
| 30 | SLAAC | Batam-Core-1 | Tanjungpinang-Core-1 | Planned |
| 40 | SLAAC | Batam-Core-2 | Tanjungpinang-Core-2 | Planned |
| 50 | SLAAC | Batam-Core-1 | Tanjungpinang-Core-1 | Planned |
| 60 | SLAAC | Batam-Core-2 | Tanjungpinang-Core-2 | Planned |
| 100 | None | - | - | - |

- The non-designated core keeps its IPv6 address on the SVI but suppresses RA on the VLAN.
- IPv6 does not use HSRP. If the designated core fails, IPv6 in those VLANs has no failover; IPv4 remains protected by HSRP.
- New VLANs 11, 21, 31, 41, 61, 71, 80, 90, 95, 110, 115, 120, 150 and 151 are IPv4 only.
- VLAN 30-60 count as implemented only after a client obtains a SLAAC address.
- This dependency is recorded in the SPOF register.
- VLAN 100 has no IPv6 configuration.

## 4. External Path and NAT

| Element | Design |
|---|---|
| Campus to ISP forward path (Batam) | Batam-Core-1/SW2 default routes to Batam-Edge G0/0 or G0/1, then Batam-Edge G0/2 to Batam-ISP G0/0 |
| Campus to ISP forward path (Tanjungpinang) | Tanjungpinang-Core-1/Tanjungpinang-Core-2 default routes to Tanjungpinang-Edge G0/0 or G0/1, then Tanjungpinang-Edge G0/2 to Tanjungpinang-ISP G0/0, then Tanjungpinang-ISP G0/1 to Batam-ISP G0/2 |
| Batam-Edge return path | Batam-Core-1 group via `10.30.100.1` (AD 1), backup `10.30.100.5` (AD 5); Batam-Core-2 group via `10.30.100.5` (AD 1), backup `10.30.100.1` (AD 5) |
| Tanjungpinang-Edge return path | Tanjungpinang-Core-1 group via `10.31.100.1` (AD 1), backup `10.31.100.5` (AD 5); Tanjungpinang-Core-2 group via `10.31.100.5` (AD 1), backup `10.31.100.1` (AD 5) |
| PAT | Each edge router translates its campus supernet to its outside interface |
| DMZ | Batam static NAT forwards HTTPS from `203.0.113.2:443` to `10.30.71.10:443` (explicit address; PT 9.0.1 rejects the interface form); the DMZ cannot initiate to client VLANs |
| External test destination | Internet-Simulasi `198.51.100.10/24` at Batam-ISP G0/1 |
| Inter-campus | Private `10.30.x.x` and `10.31.x.x` are not routed between campuses; each campus uses PAT |
| Known behaviour | If both Core-to-Edge links fail, the two floating defaults point at each other and packets loop to TTL expiry. Documented; not an edge failure recovery |

## 5. VLAN Summary

| VLAN | Name Batam / Tanjungpinang | Subnet Batam | Subnet Tanjungpinang | Gateway | Role |
|---:|---|---|---|---|---|
| 10 | KABEL-FTIM / KABEL-FKP | 10.30.10.0/24 | 10.31.10.0/24 | .1 | Wired faculty |
| 20 | KABEL-FTDS / KABEL-FPP | 10.30.20.0/24 | 10.31.20.0/24 | .1 | Wired faculty |
| 30 | KABEL-FMPL / KABEL-FAPP | 10.30.30.0/24 | 10.31.30.0/24 | .1 | Wired faculty |
| 40 | KABEL-FBPI / KABEL-FKBM | 10.30.40.0/24 | 10.31.40.0/24 | .1 | Wired faculty |
| 50 | KABEL-ADMINISTRASI | 10.30.50.0/24 | 10.31.50.0/24 | .1 | Administration |
| 60 | KABEL-PERPUSTAKAAN | 10.30.60.0/24 | 10.31.60.0/24 | .1 | Library |
| 70 | SERVER-INTERNAL | 10.30.70.0/24 | 10.31.70.0/24 | .1 | Servers |
| 80 | WIFI-TAMU | 10.30.80.0/24 | 10.31.80.0/23 | .1 | Guest wireless |
| 90 | WIFI-STAF | 10.30.90.0/23 | 10.31.90.0/23 | .1 | Staff wireless |
| 95 | MANAJEMEN-AP | 10.30.95.0/24 | 10.31.95.0/24 | .1 | AP management |
| 99 | MANAJEMEN-PERANGKAT | 10.30.99.0/24 | 10.31.99.0/24 | .1 | Network management |
| 11 | WIFI-MAHASISWA-FTIM / WIFI-MAHASISWA-FKP | 10.30.128.0/22 | 10.31.128.0/22 | .1 | Student Wi-Fi |
| 21 | WIFI-MAHASISWA-FTDS / WIFI-MAHASISWA-FPP | 10.30.132.0/22 | 10.31.132.0/22 | .1 | Student Wi-Fi |
| 31 | WIFI-MAHASISWA-FMPL / WIFI-MAHASISWA-FAPP | 10.30.136.0/22 | 10.31.136.0/22 | .1 | Student Wi-Fi |
| 41 | WIFI-MAHASISWA-FBPI / WIFI-MAHASISWA-FKBM | 10.30.140.0/22 | 10.31.140.0/22 | .1 | Student Wi-Fi |
| 61 | WIFI-PERPUSTAKAAN | 10.30.144.0/22 | 10.31.144.0/23 | .1 | Library Wi-Fi |
| 71 | SERVER-DMZ | 10.30.71.0/24 | - | .1 | DMZ |
| 110 | LAB-INDUSTRI | 10.30.110.0/24 | - | .1 | Industrial lab |
| 120 | LAB-SIBER | 10.30.120.0/24 | - | .1 | Cyber lab |
| 150 | WIFI-ASRAMA / WIFI-ASRAMA-PUTRA | 10.30.148.0/23 | 10.31.148.0/22 | .1 | Dormitory |
| 151 | WIFI-ASRAMA-PUTRI | - | 10.31.152.0/22 | .1 | Dormitory |
| 115 | STASIUN-LAUT | - | 10.31.115.0/24 | .1 | Sea station |
| 100 | TRANSIT-INTI | 10.30.100.8/30 | 10.31.100.8/30 | None | Routed transit on Po1 |
| 998 | TIDAK-DIPAKAI | None | None | - | Unused ports |
| 999 | NATIVE-TRUNK | None | None | - | Trunk native |

VLAN 100 is carried only on Po1. It is not allowed on any access trunk. Wi-Fi client VLANs are only on the WLC-to-core path and are not configured on ordinary access switches.

## 6. Policy Matrix Reference

The inter-VLAN policy matrix is defined in `project-requirements.md` (matriks kebijakan akses antar-VLAN) and applied by identical ACLs inbound on each client SVI on both cores. Key properties:

- Client VLANs never initiate TCP/UDP to other client VLANs.
- Permitted cross-VLAN services: DNS, HTTPS to Batam-Server-Web-Portal (`10.30.70.12` / `10.31.70.12`), which is the portal and CBT exam host, and diagnostic ICMP.
- Student Wi-Fi VLANs (11, 21, 31, 41, 61) and dormitory VLANs (150, 151) get Internet and Batam-Server-Web-Portal portal/CBT access only, but are denied other campus VLANs and VLAN 99.
- Guest (VLAN 80) is restricted to DNS plus HTTPS to Batam-Server-Web-Portal (`10.30.70.12` / `10.31.70.12`) only, plus Internet; this is a documented exception to the general guest no-portal rule.
- MGMT (VLAN 99) may reach all VLANs; all other VLANs are denied to VLAN 99.
- AP management (VLAN 95) allows only DHCP, CAPWAP to the WLC, and ICMP.
- Batam VLAN 110 allows only ICMP to its gateway; VLAN 120 allows Internet but no campus VLAN; VLAN 71 serves the portal and cannot initiate to client VLANs.
- Tanjungpinang VLAN 115 allows DHCP, DNS, portal, HTTPS to VLAN 70, and Internet only after campus prefixes are denied, but no other campus VLAN.
- IPv6 ACLs mirror the IPv4 intent on VLAN 10-60.
- The WLC GUI is reachable from Batam-PC-Pengelola-Jaringan only; Batam-PC-Administrasi-Kampus is denied by design.
- Every client ACL, including Guest, permits `icmp any any echo-reply` so MGMT-initiated pings complete.

## 7. Verification Notes

| # | Validate |
|---:|---|
| limitasi DHCPv6 tidak didukung | VLAN 10 and VLAN 20 clients obtain IPv6 addresses by SLAAC. Planned: VLAN 30-60. DHCPv6 is not demonstrated |
| V7 | AP 3702i joins WLC 3504 through DHCP option 150 and obtains an address in VLAN 95 |
| V8 | WLC sends VLAN 99 untagged (native 99) and tags the Wi-Fi client VLANs on trunk F0/2; F0/2 is DHCP-snooping trusted |
| V9 | Batam-Server-Web-Portal HTTPS On, HTTP Off |
| V10 | Server-PT DHCP chooses pool by relay address |
| V11 | Server-PT DNS answers A and CNAME |
| V12 | 2911 supports NAT overload |
| limitasi IPv6 ACL awalnya ditolak template desktop default | 3560 supports named extended ACL and `ipv6 traffic-filter` (passed for VLAN 10/20; VLAN 30-60 planned) |
| V14 | 2960/3560 support hardening features |
| V15 | SSH with `access-class` |
| V16 | SVI VLAN 100 over Po1; floating statics AD 5/10 |
| V17 | IOS `ip dhcp excluded-address` and `option 150` |

---

**Document Status:** Version 1.5 - Approved design baseline for two campuses, pending implementation validation.
