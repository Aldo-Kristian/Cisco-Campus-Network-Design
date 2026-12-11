# Packet Tracer Build Map - 3TIMA Campus Network

> **Singkatan:** WLC = Wireless LAN Controller (pengendali Wi-Fi); VLAN = Virtual Local Area Network; ACL = Access Control List (daftar kendali akses); DHCP = Dynamic Host Configuration Protocol; DNS = Domain Name System; HSRP = Hot Standby Router Protocol; DMZ = Demilitarized Zone (zona terisolasi); PoE = Power over Ethernet; PLC = Programmable Logic Controller; SSID = Service Set Identifier (nama Wi-Fi).

| Document Information | Value |
|---|---|
| Project | SRWE Final Project - Class A |
| Scenario | 3TIMA Campus Network |
| Document | Packet Tracer Build Map |
| Version | 1.5 |
| Date | 5 December 2026 |
| Status | Build map for two campuses; pending Packet Tracer model validation |

---

## 1. Purpose

This document defines the Packet Tracer device models, port assignments, cable types, connection diagram, build order and validation checklist for the 3TIMA Campus Network.

It is the implementation companion to:

- `logical-topology.md` - logical design, VLAN/HSRP/STP roles.
- `physical-topology.md` - building layout and port map.
- `network-architecture.md` - architecture principles and device roles.
- `ipv4-plan.md` / `ipv6-plan.md` / `vlan-ip-plan.md` - addressing registers.
- `playbook-batam.md` and `cli-batam.md` - device configuration for Batam.
- `playbook-tanjungpinang.md` and `cli-tanjungpinang.md` - device configuration for Tanjungpinang.
- `00-Foundation/` - background, capacity, campus differences, wireless, and glossary.

A feature is not considered implemented until it is configured and verified in Packet Tracer with evidence.

The build map shows Batam in detail. Tanjungpinang mirrors the same model with `-B` names, `10.31.x.x` addresses, and the B-specific switches `Tanjungpinang-Access-Asrama` and `Tanjungpinang-Access-Stasiun-Laut`.

## 2. Validation Warning

Before building the full topology, validate the following in your Packet Tracer version and record each result as implemented, unsupported (with fallback), or a limitation:

| # | Validate | If unsupported |
|---:|---|---|
| V1 | `Cisco 3560-24PS` supports HSRP (`standby ?` on the SVI) | Record limitation; no failover claim |
| V2 | `Cisco 3560-24PS` supports `no switchport` on `F0/24` for a routed port | Use SVI-only routing variant; adjust plan |
| V3 | `Cisco 2960-24TT` supports trunking, Rapid PVST+, port security | Record limitation |
| V4 | Cisco `WLC 3504` supports the required SSID and VLAN mapping through its web GUI (replaces `WLC-PT`) | Standalone AccessPoint-PT fallback |
| limitasi DHCPv6 tidak didukung | `3560-24PS` supports SDM `dual-ipv4-and-ipv6`, `ipv6 unicast-routing`, IPv6 SVI addresses, `ipv6 nd ra suppress`, and a local DHCPv6 pool (`ipv6 dhcp pool`, `ipv6 nd prefix ... no-autoconfig`) | Core IPv6 unsupported: record limitation. DHCPv6 pool unsupported: VLAN 20 uses SLAAC; record limitation |
| V6 | `PC-PT` supports IPv6 Automatic (SLAAC) | Use static IPv6; record limitation |
| V7 | Cisco 3702i joins WLC 3504 (DHCP option 150) and obtains an address in VLAN 95 | Standalone AccessPoint-PT; record limitation |
| V8 | WLC 3504 carries VLAN 80, 90 and Wi-Fi client VLANs tagged, with management untagged (native VLAN 99) on the F0/2 trunk; DHCP Offers reach wireless clients (F0/2 is DHCP-snooping trusted) | Standalone AP; record limitation |
| **V9** | **Server-PT: HTTP off and HTTPS on independently; client browser opens `https://`** | **HTTP only; record limitation** |
| **V10** | **Server-PT DHCP selects pool by relay address (`giaddr`) and returns the DNS option** | **One pool per VLAN not feasible; document workaround** |
| **V11** | **Server-PT DNS answers A and CNAME queries** | **Use IP addresses in tests; record** |
| **V12** | **2911 supports NAT overload (`ip nat inside source list ... interface ... overload`)** | **Fallback static return route on Batam-ISP; record limitation** |
| **limitasi IPv6 ACL awalnya ditolak template desktop default** | **3560 supports named extended ACL and `ipv6 traffic-filter` on the SVI** | **Record IPv6 ACL limitation; do not claim IPv6 filtering** |
| **V14** | **2960/3560 support `spanning-tree portfast bpduguard default`, `spanning-tree guard root`, DHCP snooping, `switchport nonegotiate`; check DAI** | **Record each missing feature; do not claim** |
| **V15** | **SSH (`crypto key generate rsa`) and VTY `access-class`** | **Telnet is not acceptable; use console and record** |
| **V16** | **SVI VLAN 100 over Po1; floating statics with AD 5/10** | **Document limitation; do not claim transit-based recovery** |
| **V17** | **`ip dhcp excluded-address` and `option 150` on the 3560 (replaces `option 43`)** | **Static AP addressing; record limitation** |

If a feature is unsupported, record it as a limitation and document the production-design alternative. Do not claim a feature is implemented unless it is verified.

**Validation items pemeriksaan fitur Packet Tracer 1-17** are the Packet Tracer feature checks. Results are recorded in the test matrix. New items for the expanded design (VLAN 95, AP join, DMZ static NAT, new switches) are tracked as tes ekspansi in the test matrix and as limitations limitasi platform dan desain in the playbook.

Live PT 9.0.1 syntax findings (2026-12-12): the DMZ static NAT `interface` form is rejected, while `ip nat inside source static tcp 10.30.71.10 443 203.0.113.2 443` is accepted (limitasi static NAT bentuk interface ditolak PT); `errdisable recovery` is rejected on the 2960-24TT (limitasi errdisable recovery ditolak); Po1 LACP is `SU` with members `P`; `show lacp neighbor` is rejected by PT 9.0.1, so verification uses `show etherchannel summary` (limitasi show lacp neighbor ditolak PT). These are syntax/baseline findings, not end-to-end test evidence.

## 3. Device Inventory — Packet Tracer Models

| PT Device Name | Packet Tracer Model | Role |
|---|---|---|
| Batam-Core-1 | Cisco 3560-24PS | L3 Core / HSRP / SVI / SVI VLAN 100 |
| Batam-Core-2 | Cisco 3560-24PS | L3 Core / HSRP / SVI / SVI VLAN 100 / IOS DHCP `WIFI-FLAT-VLAN99` |
| Batam-Access-FTIM | Cisco 2960-24TT | FTIM access, 10 AP ports, VLAN 110 |
| Batam-Access-FTDS | Cisco 2960-24TT | FTDS access, 10 AP ports, VLAN 120 |
| Batam-Access-FMPL | Cisco 2960-24TT | FMPL access, 10 AP ports |
| Batam-Access-FBPI | Cisco 2960-24TT | FBPI access, 10 AP ports |
| Batam-Access-Rektorat-IT | Cisco 2960-24TT | Admin / server / DMZ / WLAN / Batam-PC-Pengelola-Jaringan, 4 AP ports |
| Batam-Access-Perpustakaan | Cisco 2960-24TT | Library, 6 AP ports |
| Batam-Access-Asrama | Cisco 2960-24TT | International dormitory, 6 AP ports |
| Batam-Edge | Cisco 2911 | Campus edge + PAT + DMZ static NAT |
| Batam-ISP | Cisco 2911 | Simulated ISP + ISP-side LAN `198.51.100.0/24` |
| Batam-Server-DHCP-DNS | Server-PT | DHCPv4 + DNS (`10.30.70.10`) |
| Batam-Server-Web-Portal | Server-PT | HTTPS campus portal (`10.30.70.12`, HTTP off) |
| Batam-Server-Portal-Riset-DMZ | Server-PT | Research and partner portal (`10.30.71.10`) |
| Internet-Simulasi | Server-PT | External web server (`198.51.100.10`) |
| WLC | Cisco WLC 3504 | Wireless controller (`10.30.99.20`); port mode trunk |
| APs | Cisco 3702i | 128 AP ports configured (56 A + 72 B); 15 installed in PT [VERIFY live]; PT baseline AP ports VLAN 99, production VLAN 95 |
| Batam-PC-Pengelola-Jaringan | PC-PT | Authorized management host (`10.30.99.30`, F0/8) |
| Batam-PC-FTIM, Batam-PC-FTDS, Batam-PC-FMPL, Batam-PC-FBPI | PC-PT | Faculty endpoints |
| Batam-PC-Administrasi-Kampus / Batam-PC-Perpustakaan | PC-PT | Administration / library endpoints |
| Batam-PLC-Lab-Industri / Batam-PC-Lab-Siber | PC-PT | Industrial lab (VLAN 110, static) / cyber lab (VLAN 120, DHCP) endpoints |
| Batam-Laptop-Staf / Batam-Laptop-Tamu / Batam-Laptop-Asrama | Laptop-PT | Wireless clients |

Tanjungpinang mirrors this inventory with `-B` names and the B-specific `Tanjungpinang-Access-Asrama` and `Tanjungpinang-Access-Stasiun-Laut`. The B WLC is `Tanjungpinang-WLC`. Tanjungpinang has 72 APs by design.

## 4. Packet Tracer Connection Diagram

| From | To | Ports | Link / Notes |
|---|---|---|---|
| Batam-Core-1 | Batam-Core-2 | G0/1-G0/2 | LACP Po1, native 999, VLAN 100 |
| Batam-Core-1 | Batam-Edge | F0/24 - G0/0 | Routed `10.30.100.0/30` |
| Batam-Core-2 | Batam-Edge | F0/24 - G0/1 | Routed `10.30.100.4/30` |
| Batam-Edge | Batam-ISP | G0/2 - G0/0 | Routed `203.0.113.0/30` |
| Batam-ISP | Internet-Simulasi | G0/1 - NIC | Copper cross-over, `198.51.100.0/24` |
| Batam-Core-1 | Batam-Access-FTIM, Batam-Access-FTDS, Batam-Access-FMPL, Batam-Access-FBPI, SHARED, LIB, ASRAMA | F0/1-F0/7 | Trunk native 999 |
| Batam-Core-2 | Batam-Access-FTIM, Batam-Access-FTDS, Batam-Access-FMPL, Batam-Access-FBPI, SHARED, LIB, ASRAMA | F0/1-F0/7 | Trunk native 999 |
| Batam-Access-Rektorat-IT | WLC | F0/2 | Trunk native 99, Wi-Fi VLANs |
| Batam-Access-Rektorat-IT | Batam-Server-DHCP-DNS / Batam-Server-Web-Portal / Batam-Server-Portal-Riset-DMZ | F0/1 / F0/7 / F0/9 | VLAN 70 / 70 / 71 |
| Batam-Access-Rektorat-IT | Batam-PC-Pengelola-Jaringan / Batam-PC-Administrasi-Kampus / Batam-PC-Perpustakaan | F0/8 / F0/3 / F0/4 | VLAN 99 / 50 / 60 |
| Batam-Access-Rektorat-IT | APs | F0/5, F0/6, F0/10, F0/11 | Access VLAN 95 |
| Batam-Access-FTIM, Batam-Access-FTDS, Batam-Access-FMPL, Batam-Access-FBPI | APs | F0/1-F0/10 | Access VLAN 95 |
| Batam-Access-Perpustakaan | APs | F0/1-F0/6 | Access VLAN 95 |
| Batam-Access-Asrama | APs | F0/1-F0/6 | Access VLAN 95 |

Tanjungpinang uses the same pattern with `-B` devices. `Tanjungpinang-Access-Stasiun-Laut` has only Gi0/1 to `Tanjungpinang-Core-1` F0/7.

**AP rule:** 128 APs (56 Batam + 72 Tanjungpinang) are design capacity and the number of configured AP ports. APs actually installed in Packet Tracer = 15 [VERIFY live] (one per building, two in the Tanjungpinang dormitory).

## 5. Core and Edge Port Map

| Local Device | Local Port | Remote Device | Remote Port | Link Type | Notes |
|---|---|---|---|---|---|
| Batam-Core-1 | G0/1 | Batam-Core-2 | G0/1 | LACP member | Po1; native 999; allowed 10-99,100,110,120,150 |
| Batam-Core-1 | G0/2 | Batam-Core-2 | G0/2 | LACP member | Po1 |
| Batam-Core-1 | F0/24 | Batam-Edge | G0/0 | Routed `/30` | CORE `10.30.100.1/30`, EDGE `.2` |
| Batam-Core-2 | F0/24 | Batam-Edge | G0/1 | Routed `/30` | CORE `10.30.100.5/30`, EDGE `.6` |
| Batam-Edge | G0/2 | Batam-ISP | G0/0 | Routed `/30` | ISP `.1`, EDGE `.2` (`203.0.113.0/30`) |
| Batam-ISP | G0/1 | Internet-Simulasi | NIC | Copper cross-over | `198.51.100.0/24` (ISP `.1`, INET `.10`) |
| Batam-Core-1 | F0/1 | Batam-Access-FTIM | G0/1 | Trunk | Native 999; allowed 10,95,99,110 |
| Batam-Core-1 | F0/2 | Batam-Access-FTDS | G0/1 | Trunk | Native 999; allowed 20,95,99,120 |
| Batam-Core-1 | F0/3 | Batam-Access-FMPL | G0/1 | Trunk | Native 999 |
| Batam-Core-1 | F0/4 | Batam-Access-FBPI | G0/1 | Trunk | Native 999 |
| Batam-Core-1 | F0/5 | Batam-Access-Rektorat-IT | G0/1 | Trunk | Native 999 |
| Batam-Core-1 | F0/6 | Batam-Access-Perpustakaan | G0/1 | Trunk | Native 999 |
| Batam-Core-1 | F0/7 | Batam-Access-Asrama | G0/1 | Trunk | Native 999 |
| Batam-Core-2 | F0/1 | Batam-Access-FTIM | G0/2 | Trunk | Native 999; allowed 10,95,99,110 |
| Batam-Core-2 | F0/2 | Batam-Access-FTDS | G0/2 | Trunk | Native 999; allowed 20,95,99,120 |
| Batam-Core-2 | F0/3 | Batam-Access-FMPL | G0/2 | Trunk | Native 999 |
| Batam-Core-2 | F0/4 | Batam-Access-FBPI | G0/2 | Trunk | Native 999 |
| Batam-Core-2 | F0/5 | Batam-Access-Rektorat-IT | G0/2 | Trunk | Native 999 |
| Batam-Core-2 | F0/6 | Batam-Access-Perpustakaan | G0/2 | Trunk | Native 999 |
| Batam-Core-2 | F0/7 | Batam-Access-Asrama | G0/2 | Trunk | Native 999 |

**Why `F0/24` for Edge?** The `Cisco 3560-24PS` has only two Gigabit ports, and both are used for the Core-to-Core LACP EtherChannel. Use `F0/24` as a routed port with `no switchport`.

**Po1 VLAN list:** `10-99,100,110,120,150` on Batam and `10-99,100,115,150,151` on Tanjungpinang. VLAN 100 is carried only on Po1 and is not allowed on any access trunk.

## 6. Access Switch Port Map

### 6.1 Batam-Access-FTIM - FTIM

| Port | Connect To | Mode | VLAN / Notes |
|---|---|---|---|
| G0/1 | Batam-Core-1 F0/1 | Trunk | Native 999, allowed 10,95,99,110 |
| G0/2 | Batam-Core-2 F0/1 | Trunk | Native 999, allowed 10,95,99,110 |
| F0/1-F0/10 | APs | Access | VLAN 95 |
| F0/11-F0/19 | FTIM endpoints | Access | VLAN 10, port security |
| F0/20 | PLC / Lab Industri | Access | VLAN 110, static |
| F0/21-F0/24 | Unused | Access | VLAN 998, shutdown |

### 6.2 Batam-Access-FTDS - FTDS

| Port | Connect To | Mode | VLAN / Notes |
|---|---|---|---|
| G0/1 | Batam-Core-1 F0/2 | Trunk | Native 999, allowed 20,95,99,120 |
| G0/2 | Batam-Core-2 F0/2 | Trunk | Native 999, allowed 20,95,99,120 |
| F0/1-F0/10 | APs | Access | VLAN 95 |
| F0/11-F0/19 | FTDS endpoints | Access | VLAN 20, port security |
| F0/20 | Batam-PC-Lab-Siber | Access | VLAN 120, DHCP |
| F0/21-F0/24 | Unused | Access | VLAN 998, shutdown |

### 6.3 Batam-Access-FMPL - FMPL

| Port | Connect To | Mode | VLAN / Notes |
|---|---|---|---|
| G0/1 | Batam-Core-1 F0/3 | Trunk | Native 999, allowed 30,95,99 |
| G0/2 | Batam-Core-2 F0/3 | Trunk | Native 999, allowed 30,95,99 |
| F0/1-F0/10 | APs | Access | VLAN 95 |
| F0/11-F0/20 | FMPL endpoints | Access | VLAN 30, port security |
| F0/21-F0/24 | Unused | Access | VLAN 998, shutdown |

### 6.4 Batam-Access-FBPI - FBPI

| Port | Connect To | Mode | VLAN / Notes |
|---|---|---|---|
| G0/1 | Batam-Core-1 F0/4 | Trunk | Native 999, allowed 40,95,99 |
| G0/2 | Batam-Core-2 F0/4 | Trunk | Native 999, allowed 40,95,99 |
| F0/1-F0/10 | APs | Access | VLAN 95 |
| F0/11-F0/20 | FBPI endpoints | Access | VLAN 40, port security |
| F0/21-F0/24 | Unused | Access | VLAN 998, shutdown |

### 6.5 Batam-Access-Rektorat-IT - Shared Services and WLAN

| Port | Connect To | Mode | VLAN / Notes |
|---|---|---|---|
| G0/1 | Batam-Core-1 F0/5 | Trunk | Native 999, allowed 50,60,70,71,80,90,95,99 + Wi-Fi |
| G0/2 | Batam-Core-2 F0/5 | Trunk | Native 999, allowed 50,60,70,71,80,90,95,99 + Wi-Fi |
| F0/1 | Batam-Server-DHCP-DNS | Access | VLAN 70, DHCP snooping trust |
| F0/2 | WLC 3504 | Trunk | Native 99, allowed Wi-Fi VLANs |
| F0/3 | Batam-PC-Administrasi-Kampus | Access | VLAN 50, port security |
| F0/4 | Batam-PC-Perpustakaan | Access | VLAN 60, port security |
| F0/5, F0/6, F0/10, F0/11 | APs | Access | VLAN 95 |
| F0/7 | Batam-Server-Web-Portal | Access | VLAN 70 |
| F0/8 | Batam-PC-Pengelola-Jaringan | Access | VLAN 99, port security |
| F0/9 | Batam-Server-Portal-Riset-DMZ | Access | VLAN 71 |
| F0/12 | Batam-Server-Operasional (reserved) | Access | VLAN 70, shutdown |
| F0/13-F0/24 | Unused | Access | VLAN 998, shutdown |

### 6.6 Batam-Access-Perpustakaan and Batam-Access-Asrama

| Switch | Port | Connect To | Mode | VLAN |
|---|---|---|---|---|
| Batam-Access-Perpustakaan | G0/1, G0/2 | Batam-Core-1 F0/6, Batam-Core-2 F0/6 | Trunk | Native 999, allowed 60,95,99 |
| Batam-Access-Perpustakaan | F0/1-F0/6 | APs | Access | VLAN 95 |
| Batam-Access-Perpustakaan | F0/7-F0/20 | Library PCs | Access | VLAN 60 |
| Batam-Access-Perpustakaan | F0/21-F0/24 | Unused | Access | VLAN 998, shutdown |
| Batam-Access-Asrama | G0/1, G0/2 | Batam-Core-1 F0/7, Batam-Core-2 F0/7 | Trunk | Native 999, allowed 95,99 |
| Batam-Access-Asrama | F0/1-F0/6 | APs | Access | VLAN 95 |
| Batam-Access-Asrama | F0/7-F0/24 | Unused | Access | VLAN 998, shutdown |

**WLC trunk:** native 99, carries VLAN 11, 21, 31, 41, 61, 80, 90, 99 and 150 on Batam. On Tanjungpinang it also carries 151. Wi-Fi client VLANs are not on ordinary access trunks.

**Port security:** end-user ports only. Servers, WLC trunk, and AP ports are excluded.

**DHCP snooping:** trust uplinks, the DHCP server port, and the WLC trunk. `no ip dhcp snooping information option` is required.

## 7. Cable Types in Packet Tracer

| Link | Cable |
|---|---|
| Switch ↔ Switch | Copper cross-over |
| Switch ↔ Router | Copper straight-through |
| Router ↔ Router | Copper cross-over |
| **Router ↔ Server (Batam-ISP ↔ Internet-Simulasi)** | **Copper cross-over** |
| Switch ↔ PC / Server | Copper straight-through |
| AP ↔ Laptop | Wireless |

If a link does not come up in Packet Tracer, try the other copper cable type. Some PT versions behave inconsistently with auto-MDIX.

## 8. Build Order in Packet Tracer (Phased)

| Phase | Steps | Backup file |
|---|---|---|
| A. Physical | Core-to-core LACP, core-to-edge routed links, edge-to-ISP, ISP-to-INET, access uplinks, WLC trunk, AP ports. Verify link lights and no err-disabled ports. | `01-pemasangan-kabel.pkt` |
| B. Base | SDM dual on both cores (reload), baseline hostname/SSH/VTY, management IPs, VLAN 99 SVIs. | `B-base.pkt` |
| C. Layer 2 | All VLANs (including 11/21/31/41/61/71/95/110/120/150), trunks, LACP Po1, Rapid PVST+, root placement, hardening, DHCP snooping, port security, AP ports VLAN 99 (PT baseline; production 95). | `C-l2.pkt` |
| D. Layer 3 | SVIs, HSRP for all routed VLANs, helpers, routed F0/24, VLAN 100. | `D-l3.pkt` |
| E. External | Core defaults, edge return routes for all subnets, PAT, DMZ static NAT attempt, ISP links, Internet-Simulasi. | `E-external.pkt` |
| F. Services | DHCP pools for all client VLANs, DNS, Batam-Server-Web-Portal, Batam-Server-Portal-Riset-DMZ, WIFI-FLAT-VLAN99. | `F-services.pkt` |
| G. IPv6 | SDM dual, IPv6 SVIs VLAN 10-60, ACL-IPV6-KLIEN-MASUK, SLAAC clients. VLAN 30-60 planned. | `G-ipv6.pkt` |
| H. Wireless | WLC flat VLAN 99 (management VLAN 0), one unique SSID per AP, AP static VLAN 99, wireless clients. | `H-wlan.pkt` |
| I. Policy | ACLs for all client VLANs, VTY ACL, test matrix, fault injection. | `I-final.pkt` |
| J. Inter-Campus | Batam-ISP to Tanjungpinang-ISP link, NAT, internet test from Tanjungpinang. | `J-intercampus.pkt` |
| K. Expansion A | Batam-Access-Perpustakaan, Batam-Access-Asrama, VLAN 71/110/120/150, DMZ, AP per building. | `11-perluasan-batam.pkt` |
| L. Expansion B | Tanjungpinang-Access-Asrama, Tanjungpinang-Access-Stasiun-Laut, VLAN 115/150/151, guest /23, AP per building. | `12-perluasan-tanjungpinang.pkt` |

**Do not apply ACLs (phase I) before connectivity and services pass**, otherwise a failure cannot be isolated.

## 9. Implementation Notes

- Confirm interface counts and supported features on your Packet Tracer models (section 2).
- Do not combine uplinks from one access switch to two independent core switches into one EtherChannel.
- The core-to-core EtherChannel is a Layer 2 trunk. Its allowed VLAN list is `10-99,100,110,120,150` on Batam and `10-99,100,115,150,151` on Tanjungpinang. VLAN 100 is not allowed on any access trunk.
- HSRP, SVI, DHCP relay, IPv6, WLAN, and security features must be validated before being claimed as implemented.
- APs are Cisco 3702i. In the PT baseline AP ports are access VLAN 99 and APs use static VLAN 99; production uses VLAN 95. The WLC is a Cisco WLC 3504; its F0/2 is a trunk (native 99). All PT WLANs use the `management` interface (VLAN 0).
- Wireless service depends on the single WLC per campus. Batam is near the WLC 3504 client limit. Record this in the SPOF register.
- HSRP/STP roles follow `logical-topology.md`. Configure `standby <VLAN-ID> priority 110` on the Active switch and `100` on Standby, with `preempt`, and set `spanning-tree vlan <list> root primary/secondary` to match. VLAN 100 has no HSRP/STP root role.
- Floating statics only demonstrate recovery from one core-to-edge link or one core switch. They do not demonstrate edge router or ISP failure. If both core-to-edge links fail, the two floating defaults point at each other and packets loop to TTL expiry.
- IPv6 first-hop roles: Batam-Core-1/Tanjungpinang-Core-1 send RA on VLAN 10, 30 and 50; Batam-Core-2/Tanjungpinang-Core-2 send RA on VLAN 20, 40 and 60. IPv6 has no HSRP and no failover. New VLANs are IPv4 only.
- `ACL-IPV6-KLIEN-MASUK` is applied inbound on VLAN 10-60. If an SVI rejects `ipv6 traffic-filter`, record a limitation.
- Guest ACL includes `permit icmp any any echo-reply` immediately after the DHCP permit.
- DHCP snooping trusts uplinks, the DHCP server port, and the WLC trunk. `no ip dhcp snooping information option` is required.
- Do not enable PortFast or BPDU Guard on the WLC trunk or on uplinks.
- Use `crypto key generate rsa general-keys modulus 1024` in Packet Tracer. Production should use 2048-bit RSA or ECDSA.
- HTTPS is simulated without certificates. Do not claim TLS security.
- PT ACLs are not stateful. The Guest ACL deliberately omits `established`.
- PAT fallback if PT NAT is unsupported: static return route on the ISP router and record the limitation.
- Server-PT has no DHCP exclusion list; pool Start IP `.21`. IOS `WIFI-FLAT-VLAN99` demonstrates `ip dhcp excluded-address` (clients `.150-.199`; AP static `.101-.107/.108`).
- PT baseline: AP static VLAN 99, no AP DHCP pool. Production AP pool `AP-UTAMA-VLAN95` in VLAN 95 is documented separately; `AP-CADANGAN-VLAN99` is obsolete.
- Port security applies to end-user ports only. Servers, WLC trunk, and AP ports are excluded.
- Preserve working backups before major topology changes and fault injection.

---

**Document Status:** Version 1.5 - Packet Tracer build map for two campuses, pending model validation.
