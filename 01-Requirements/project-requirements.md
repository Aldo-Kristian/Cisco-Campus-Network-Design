# 3TIMA Campus Network — Project Requirements

> **Singkatan:** WLC = Wireless LAN Controller (pengendali Wi-Fi); VLAN = Virtual Local Area Network; ACL = Access Control List (daftar kendali akses); DHCP = Dynamic Host Configuration Protocol; DNS = Domain Name System; HSRP = Hot Standby Router Protocol; DMZ = Demilitarized Zone (zona terisolasi); PoE = Power over Ethernet; PLC = Programmable Logic Controller; SSID = Service Set Identifier (nama Wi-Fi).

| Document Information | Value |
|---|---|
| Project | SRWE Final Project — Class A |
| Scenario | 3TIMA Campus Network |
| Course | Switching, Routing, and Wireless Essentials (SRWE) v7.0 |
| Lecturer | Pak Jhonny |
| Document Type | Project Requirements Specification |
| Version | 1.4 |
| Date | 5 December 2026 |
| Status | Approved Project Baseline 1.4 — two independent campuses, eight faculties, dormitories, and building-level wireless. Pending Packet Tracer validation. |

## Revision History

| Version | CHG | Summary |
|---|---|---|
| 1.0 | — | Approved project baseline. |
| 1.1 | CHG-01 | Added DNS service on `10.30.70.10`. |
| 1.1 | CHG-02 | Added HTTPS-only campus portal on `Batam-Server-Web-Portal`. |
| 1.1 | CHG-03 | Added simulated ISP LAN and external web server `Internet-Simulasi`. |
| 1.1 | CHG-04 | Added NAT/PAT on `Batam-Edge`. |
| 1.1 | CHG-05 | Added transit VLAN 100 between the two cores. |
| 1.1 | CHG-06 | Added per-HSRP-group return routes and floating backups on `Batam-Edge`. |
| 1.1 | CHG-07 | Added wireless client trunk and WLC integration. |
| 1.1 | CHG-08 | Added DHCP exclusion methods for Server-PT and IOS. |
| 1.1 | CHG-09 | Added the inter-VLAN policy matrix. |
| 1.1 | CHG-10 | Restricted VTY access to `Batam-PC-Pengelola-Jaringan` over SSH. |
| 1.1 | CHG-11 | Added Layer 2 hardening. |
| 1.1 | CHG-12 | Added IPv6 ACL parity. |
| 1.1 | CHG-13 | Added the SPOF register. |
| 1.1 | CHG-14 | Added the expansion slot register. |
| 1.1 | CHG-15 | Added optional fault scenario FLT-06. |
| 1.1 | CHG-16 | Added the complete address register and evidence requirements. |
| 1.2 | — | IPv6 client addressing by SLAAC on VLAN 10 and VLAN 20; DHCPv6 recorded as limitasi DHCPv6 tidak didukung. |
| 1.3 | — | Wireless platform changed to Cisco WLC 3504 and Cisco 3702i APs; limitations limitasi platform WLC 3504 dan AP 3702i–limitasi AP discovery butuh DHCP option 150 recorded. |
| 1.4 | CHG-17 | Capacity target raised to at least 1,000 concurrent users per campus, with dormitories on both campuses. |
| 1.4 | CHG-18 | One faculty one building; each faculty mapped to a building, switch, and VLAN. |
| 1.4 | CHG-19 | Batam special VLANs 71, 110, 120, and 150 added. |
| 1.4 | CHG-20 | Tanjungpinang special VLANs 115, 150, and 151 added, with guest subnet changed to /23. |
| 1.4 | CHG-21 | Shared services split into dedicated access switches for library and dormitory. |
| 1.4 | CHG-22 | Dormitory network added on both campuses. |
| 1.4 | CHG-23 | Building shape and inter-building cable type aligned with available land. |
| 1.4 | CHG-24 | Wireless redesigned: VLAN 95 AP management, AP per building, WLC interface and SSID mapping. |
| 1.4 | CHG-25 | VLAN 90 mask changed to /23; Tanjungpinang guest mask changed to /23. |
| 1.4 | CHG-26 | New access switches `Batam-Access-Perpustakaan`, `Batam-Access-Asrama`, `Tanjungpinang-Access-Asrama`, and `Tanjungpinang-Access-Stasiun-Laut` added. |

---

## 1. Purpose

This document defines the project scope, functional requirements, technical requirements, constraints, deliverables, and acceptance criteria for the 3TIMA Campus Network.

It is the controlling requirements document for:

- Network architecture.
- IPv4 and IPv6 addressing plans.
- VLAN and IP addressing register.
- Packet Tracer implementation.
- Requirements Traceability Matrix (RTM).
- Verification and testing.
- Troubleshooting reports.
- Final technical documentation and defense.

A feature is not considered complete merely because it has been configured. It must be verified against an expected result and supported by evidence.

## 2. Project Background and Scenario

The project designs and simulates two independent university campuses:

- **Batam — Batam** (`10.30.0.0/16`), an industrial and trade campus.
- **Tanjungpinang — Tanjungpinang** (`10.31.0.0/16`), a maritime and government campus.

Each campus serves:

- Four faculties, each in its own building.
- Administration and rectorate.
- Library (a separate building on Batam; part of the rectorate building on Tanjungpinang).
- IT and network management.
- Campus servers and a DMZ on Batam.
- Student, staff, guest, and dormitory wireless users.
- A simulated external network/Internet connection.

The network must provide segmentation, inter-VLAN communication, IPv4 and IPv6 services, routing, redundancy, secure wired and wireless access, and documented troubleshooting and recovery. Capacity is planned for more than 1,000 concurrent users per campus, with about 1,200 at Batam and 1,000 at Tanjungpinang at peak.

The campus also provides a DNS service and an HTTPS-only campus portal. A simulated ISP LAN and external web server provide a realistic external test destination. NAT/PAT on each edge router prevents private campus addresses from leaking to the simulated ISP. Batam also has a DMZ for research and industry partner access.

The implementation and verification environment is Cisco Packet Tracer. Device models, interface availability, and feature support must be confirmed before implementation is finalized. Packet Tracer cannot simulate thousands of clients; capacity is proven through calculations and sample clients, as described in `00-Foundation/02-kapasitas.md`.

## 3. Project Objectives

1. Design a structured network for two independent campuses, each with four faculties and shared services.
2. Prove capacity for more than 1,000 concurrent users per campus through calculations and tables.
3. Segment users and services using VLANs.
4. Implement hierarchical IPv4 and IPv6 addressing.
5. Implement Layer 2 switching, trunking, loop prevention, and link aggregation.
6. Provide Layer 3 inter-VLAN routing.
7. Provide first-hop gateway redundancy.
8. Implement centralized DHCPv4 and IPv6 addressing using SLAAC (DHCPv6 recorded as limitasi DHCPv6 tidak didukung).
9. Implement campus-to-external-network routing.
10. Configure secure corporate, guest, student, and dormitory wireless access, with APs in every building.
11. Apply Layer 2 and access-layer security controls.
12. Verify normal operation and redundant-path behavior.
13. Diagnose and recover from at least five intentionally introduced network faults.
14. Produce reproducible technical documentation and evidence.
15. Provide DNS resolution and an HTTPS-only campus portal.
16. Simulate an external network with a test destination and NAT/PAT.
17. Provide a redundant external return path aligned with HSRP groups.
18. Apply and verify an inter-VLAN access policy matrix.
19. Restrict management access to an authorized management host using SSH.
20. Document single points of failure and reserved expansion capacity.
21. Document campus-specific needs: industrial and cyber labs, a DMZ, a sea station, and dormitories.
22. Document land, building shape, IDF rooms, and fiber type, without configuring them in Packet Tracer.

## 4. Project Scope

### 4.1 In Scope

- Device initialization and secure management.
- Two independent campuses, each with its own core, edge, ISP connection, and WLC.
- Four faculty buildings per campus, plus shared services, library, and dormitory access.
- Layer 2 switching and MAC address learning.
- VLAN creation, access-port assignment, and trunk configuration.
- Inter-VLAN routing using Layer 3 SVIs.
- Rapid PVST+ where supported.
- LACP or PAgP EtherChannel.
- Centralized DHCPv4 and DHCP relay.
- IPv6 addressing using SLAAC on VLAN 10, 20, 30, 40, 50 and 60; new VLANs use IPv4 only.
- HSRP or another supported FHRP.
- IPv4 static, default, and floating static routing.
- WLAN architecture and secured SSID configuration.
- Student, staff, guest, and dormitory client VLAN separation.
- Access point management on VLAN 95, with APs in every building.
- Supported Layer 2 security and access-port hardening.
- Guest network access restrictions.
- Batam industrial lab isolation (VLAN 110), cyber lab (VLAN 120), and DMZ (VLAN 71).
- Tanjungpinang sea station (VLAN 115) and dormitory VLANs 150 and 151.
- Capacity calculations and a "real vs Packet Tracer" table.
- Building, land, IDF, and fiber documentation.
- Connectivity, service, security, and redundancy testing.
- Five controlled troubleshooting and recovery scenarios.
- Configuration export, evidence collection, final report, and presentation.
- DNS service and HTTPS campus portal.
- External web server and simulated ISP LAN.
- NAT/PAT for external access.
- Inter-VLAN policy matrix enforced by ACLs on both cores.
- Authorized management host and SSH-only VTY access.
- IPv6 ACL parity on every IPv6-enabled VLAN.
- Layer 2 hardening (PortFast, BPDU Guard, Root Guard, DTP disable, DHCP snooping).
- Single-point-of-failure register.
- Expansion slots for future inventory.
- Optional sixth fault scenario (services/ACL).

### 4.2 Out of Scope for the Baseline

Unless explicitly approved through a documented scope change:

- A third campus, or a branch campus outside Batam and Tanjungpinang. Tanjungpinang is an independent campus with its own network, not a branch of Batam.
- Dual-ISP production-grade architecture.
- WLC high availability (SSO), production rate limiting, FlexConnect deployment, PoE switches, outdoor AP mounting, and fiber installation. These are documented as production recommendations, not simulated.
- OSPF or BGP as required routing protocols.
- Production hardware deployment.
- Real-world Internet connectivity.
- Advanced multi-chassis EtherChannel technologies such as VSS, StackWise Virtual, or MLAG.
- Security features unsupported by the selected Packet Tracer devices.
- Real TLS certificate validation and PKI (Packet Tracer HTTPS is simulated).
- Production load balancing or server high availability.

These exclusions do not prevent production recommendations from being discussed in the final report.

## 5. Architecture Baseline

### 5.1 Selected Architecture

The project uses a **Collapsed-Core / Two-Tier Batamrchitecture** with two Layer 3 Core switches and a dedicated Access layer.

Core responsibilities include Layer 3 switching, SVI gateways, inter-VLAN routing, HSRP, and core aggregation.

Access switches provide endpoint connectivity, VLAN assignment, and redundant uplinks to the two Core switches.

### 5.2 Device Inventory Baseline

| Device | Campus | Layer / Role | Primary Responsibility |
|---|---|---|---|
| Batam-Core-1, Batam-Core-2 | Batam | Layer 3 Core | Inter-VLAN routing, SVI, HSRP, STP |
| Tanjungpinang-Core-1, Tanjungpinang-Core-2 | Tanjungpinang | Layer 3 Core | Inter-VLAN routing, SVI, HSRP, STP |
| Batam-Access-FTIM … Batam-Access-FBPI | Batam | Layer 2 Access | One faculty building each |
| Tanjungpinang-Access-FKP … Tanjungpinang-Access-FKBM | Tanjungpinang | Layer 2 Access | One faculty building each |
| Batam-Access-Rektorat-IT | Batam | Layer 2 Access | Administration, server farm, DMZ, WLAN, management |
| Tanjungpinang-Access-Rektorat-IT | Tanjungpinang | Layer 2 Access | Administration, library, server farm, WLAN, management |
| Batam-Access-Perpustakaan | Batam | Layer 2 Access | Library building and its APs |
| Batam-Access-Asrama | Batam | Layer 2 Access | International dormitory and its APs |
| Tanjungpinang-Access-Asrama | Tanjungpinang | Layer 2 Access | Male and female dormitories and their APs |
| Tanjungpinang-Access-Stasiun-Laut | Tanjungpinang | Layer 2 Access | Sea station, sensors, and local APs |
| Batam-Edge, Batam-ISP | Batam | Edge and ISP | Batam external routing, NAT/PAT, simulated ISP |
| Tanjungpinang-Edge, Tanjungpinang-ISP | Tanjungpinang | Edge and ISP | Tanjungpinang external routing, NAT/PAT, simulated ISP |
| Batam-Server-DHCP-DNS, Batam-Server-Web-Portal | Batam | Campus Services | DHCPv4, DNS, HTTPS portal |
| Batam-Server-Portal-Riset-DMZ | Batam | Campus Services | Research and partner portal in VLAN 71 |
| Tanjungpinang-Server-DHCP-DNS, Tanjungpinang-Server-Web-Portal | Tanjungpinang | Campus Services | DHCPv4, DNS, HTTPS portal |
| Internet-Simulasi | Batam | External Services | Simulated Internet web server |
| WLC | Batam | WLAN Management | Cisco WLC 3504, `10.30.99.20` |
| Tanjungpinang-WLC | Tanjungpinang | WLAN Management | Cisco WLC 3504, `10.31.99.20` |
| APs | Batam | Wireless Access | 56 Cisco 3702i APs (design capacity; installed count is 15 total across both campuses in PT [VERIFY live]) |
| APs | Tanjungpinang | Wireless Access | 72 Cisco 3702i APs (design capacity; installed count is 15 total across both campuses in PT [VERIFY live]) |
| Batam-PC-Pengelola-Jaringan | A and B | Management Endpoint | Authorized SSH source in each campus |

**AP rule:** 128 APs (56 Batam + 72 Tanjungpinang) are design capacity and the number of configured AP ports. APs actually installed in Packet Tracer = 15 [VERIFY live] (one per building, two in the Tanjungpinang dormitory).

Batam has seven access switches: `Batam-Access-FTIM` to `Batam-Access-FBPI`, `Batam-Access-Rektorat-IT`, `Batam-Access-Perpustakaan`, and `Batam-Access-Asrama`.
Tanjungpinang has seven access switches: `Tanjungpinang-Access-FKP` to `Tanjungpinang-Access-FKBM`, `Tanjungpinang-Access-Rektorat-IT`, `Tanjungpinang-Access-Asrama`, and `Tanjungpinang-Access-Stasiun-Laut`.

Guest clients use VLAN 80 through the shared access and wireless infrastructure. Student and dormitory clients use the wireless client VLANs and never appear on access-switch trunks.

Expansion slots are reserved for Batam-Server-Operasional, a second shared access switch, and additional endpoints. The detailed register is in `physical-topology.md`. These are not part of the current build and must not require renumbering when added.

Exact device models, interface counts, port assignments, and feature support must be documented after Packet Tracer validation.

### 5.3 Redundancy and Link Design Rules

1. Batam-Core-1 and Batam-Core-2 are interconnected using an LACP EtherChannel or another supported negotiated EtherChannel protocol.
2. The Core-to-Core Port-Channel operates as a Layer 2 trunk in the baseline design.
3. Each access switch on Batam and Tanjungpinang has separate trunk uplinks to both Core switches, except `Tanjungpinang-Access-Stasiun-Laut`, which has a single uplink to `Tanjungpinang-Core-1` as a documented exception.
4. Access uplinks to two independent Core switches must not be combined into one ordinary EtherChannel.
5. Rapid PVST+ manages redundant Layer 2 paths and prevents switching loops where supported.
6. HSRP provides virtual default gateways where supported.
7. STP root placement and HSRP active-gateway placement should be aligned for the same VLAN groups where practical.
8. External routing must document forward and return paths. Redundancy must be demonstrated, not assumed.
9. Transit VLAN 100 is carried only on the Core-to-Core Port-Channel and is not allowed on any access trunk.
10. The Core-to-Edge links are routed links in `10.30.100.0/30`, `10.30.100.4/30`, `10.31.100.0/30`, and `10.31.100.4/30`.

## 6. Functional Requirements

| ID | Module Area | Functional Requirement |
|---|---|---|
| konfigurasi dasar perangkat | Basic Device Configuration | Configure hostnames, secure local access, management addressing, interface descriptions, configuration saving, and secure remote management where supported. Restrict VTY access to SSH v2 and to the authorized management source `Batam-PC-Pengelola-Jaringan` (`10.30.99.30` on Batam, `10.31.99.30` on Tanjungpinang) using a standard ACL and `access-class`. |
| konsep switching | Switching Concepts | Demonstrate MAC learning and frame forwarding; explain collision and broadcast domains. |
| VLAN | VLANs | Create and use multiple VLANs, access ports, trunks, native VLAN, and dedicated management VLAN. Do not use VLAN 1 as a user VLAN. Add VLAN 100 as a routed transit VLAN carried only on the Core-to-Core Port-Channel. |
| routing antar-VLAN | Inter-VLAN Routing | Implement inter-VLAN routing using Layer 3 SVIs or another justified supported method. |
| STP | STP | Use redundant Layer 2 links; identify root bridge and port roles; verify the spanning-tree topology. Use Rapid PVST+ where supported. |
| EtherChannel | EtherChannel | Configure at least one LACP or PAgP EtherChannel, verify the Port-Channel, and demonstrate member-link failure behavior. The Core-to-Core Port-Channel carries VLAN 100. |
| DHCPv4 | DHCPv4 | Configure DHCPv4 server functionality, exclusions, pools, gateway information, verification, and DHCP relay using `ip helper-address` where required. Demonstrate exclusions with the Server-PT Start-IP method and with IOS `ip dhcp excluded-address` on Batam-Core-2. Production pool `AP-UTAMA-VLAN95` serves VLAN 95 with option 150; PT baseline pool `WIFI-FLAT-VLAN99` serves wireless clients, while APs are static VLAN 99. `AP-CADANGAN-VLAN99` is obsolete. |
| SLAAC dan DHCPv6 | SLAAC and DHCPv6 | Implement IPv6 addressing; demonstrate SLAAC on VLAN 10 and VLAN 20 (mandatory demonstration); extend the same SLAAC method to VLAN 30, 40, 50 and 60 as a planned scope item; verify client addressing and Router Advertisement behavior. A local DHCPv6 pool is not accepted on Batam-Core-2, so DHCPv6 is not demonstrated and is recorded as limitasi DHCPv6 tidak didukung. Set SDM template `dual-ipv4-and-ipv6` on both cores. |
| FHRP | FHRP | Provide first-hop gateway redundancy using HSRP or another supported FHRP; verify active/standby behavior and gateway continuity. Align Batam-Edge return routes with HSRP active groups and provide a floating backup per group. |
| konsep keamanan LAN | LAN Security Concepts | Address MAC flooding, VLAN hopping, DHCP spoofing/starvation, and ARP spoofing in the design rationale. Include the inter-VLAN policy matrix rationale. |
| keamanan switch | Switch Security | Implement port security and secure unused ports. Add PortFast, BPDU Guard, Root Guard, DTP disable, and DHCP snooping where supported. Add DAI or IPSG where supported; record unsupported features as limitations. |
| konsep WLAN | WLAN Concepts | Document AP/WLC roles, SSID design, channel considerations, WLAN threats, and security selection. Use Cisco 3702i lightweight access points and a Cisco WLC 3504 per campus. AP management uses VLAN 95; the WLC management interface is untagged on native VLAN 99 (IP in the VLAN 99 subnet; WLC GUI VLAN Identifier `0`). Document local (central switching) as the baseline and FlexConnect as a production recommendation. |
| konfigurasi WLAN | WLAN Configuration | Implement at least one secured WLAN per campus and verify client association and connectivity. Production verification: AP join via DHCP option 150, AP management in VLAN 95, WLC trunk tagging, WLC web GUI access from Batam-PC-Pengelola-Jaringan, and SSID-to-VLAN mapping. PT baseline: AP static VLAN 99, WLC management VLAN 0/untagged, all WLANs on `management`, client DHCP `WIFI-FLAT-VLAN99`. |
| konsep routing | Routing Concepts | Explain path determination, routing-table entries, longest-prefix match, next hop, and packet forwarding. |
| static routing | Static Routing | Use IPv4 static routes, a default route, and a floating static route for backup where the topology supports it. Use transit VLAN 100 for the floating default between cores. Document the TTL-expiry loop behavior if both Core-to-Edge links fail. |
| troubleshooting static/default route | Troubleshooting Static/Default Routes | Include an intentionally introduced routing fault and demonstrate isolation, correction, and verification. Optionally add a services/ACL fault (FLT-06). |
| layanan DNS | DNS Service | Provide a DNS service on `Batam-Server-DHCP-DNS` (`10.30.70.10`). Configure A and CNAME records for the campus portal, the DNS server, and the external test server. Verify name resolution from wired and wireless clients. |
| portal HTTPS kampus | HTTPS Campus Portal | Deploy `Batam-Server-Web-Portal` (`10.30.70.12`) with HTTP disabled and HTTPS enabled. Serve a campus portal page. Verify HTTPS access by name and by IP, and verify that HTTP fails. Document that Packet Tracer HTTPS is simulated without certificates or cipher negotiation. |
| simulasi jaringan eksternal dan NAT/PAT | External Network Simulation and NAT/PAT | Deploy `Internet-Simulasi` (`198.51.100.10`) behind Batam-ISP. Configure PAT on Batam-Edge and Tanjungpinang-Edge with inside interfaces toward the cores and outside interfaces toward the ISP. Verify campus-to-Internet access through PAT and collect `show ip nat translations` evidence. |
| matriks kebijakan akses antar-VLAN | Inter-VLAN Access Policy Matrix | Define and enforce an inter-VLAN access policy matrix for both campuses. Apply identical ACLs inbound on each client SVI on both cores. Permit DHCP, DNS, HTTPS, and diagnostic ICMP as specified; deny other inter-client traffic; permit Internet access. Include explicit CBT HTTPS access from student Wi-Fi VLANs to Batam-Server-Web-Portal (`10.30.70.12` / `10.31.70.12`) in VLAN 70, which is the portal and CBT exam host. Verify policy behavior from each client VLAN. |
| kontrol akses management plane | Management Plane Access Control | Deploy `Batam-PC-Pengelola-Jaringan` (`10.30.99.30` on Batam, `10.31.99.30` on Tanjungpinang) as the authorized management source. Restrict VTY access with a standard ACL and `access-class`. Use SSH v2 only. The policy matrix denies VLAN 99 from all other VLANs. |
| paritas keamanan IPv6 | IPv6 Security Parity | Apply IPv6 ACLs that mirror the IPv4 policy intent on IPv6-enabled VLANs 10, 20, 30, 40, 50 and 60. Permit ICMPv6 and DHCPv6 only; deny other IPv6 traffic. New VLANs use IPv4 only, so they have no IPv6 ACL. Record any platform limitation. `ipv6 traffic-filter` is accepted on both cores after the SDM change (limitasi IPv6 ACL awalnya ditolak template desktop default validated for VLAN 10 and VLAN 20). |
| register SPOF dan slot ekspansi | SPOF Register and Expansion Slots | Document single points of failure and their mitigations or accepted risk, including single access switches, the WLC, the edge router, the sea station uplink, and the DHCP/DNS server. Document reserved expansion slots (addresses, ports, device names) so additional inventory can be added without renumbering. |
| kapasitas | Capacity | Prove support for at least 1,000 concurrent users per campus through calculations and tables. Include registered students, peak online users, devices per user, staff, guests, dormitory residents, subnet utilization, AP count, WLC capacity, bandwidth, and uplink ratio. Keep every student and dormitory Wi-Fi subnet at or below 70% utilization at peak. |
| satu fakultas satu gedung | One Faculty One Building | Map each faculty to one building, one access switch, and its VLANs. Include the building form and inter-building cable type that follow from the available land. Show that Batam and Tanjungpinang have four different faculties each, and that library and dormitory functions have their own documented locations. |
| kebutuhan khusus kampus | Campus-Specific Requirements | Implement and document the campus-specific needs R-A1 to R-A7 and R-B1 to R-B7: industrial lab isolation, cyber lab, DMZ with static NAT, separate library on Batam, dormitory VLANs, sea station with one uplink, guest subnet growth on Tanjungpinang, and production-only recommendations. |
| desain wireless realistis | Realistic Wireless Design | Provide APs in every building, a separate AP management VLAN 95, per-building Wi-Fi client VLANs, WLC dynamic interfaces, SSID-to-VLAN mapping, AP counts per building, WLC capacity calculations, and the local/FlexConnect decision. Keep Wi-Fi client VLANs off ordinary access-switch trunks. **PT 9.0.1 fallback:** WLC cannot pass clients to dynamic VLANs; use flat VLAN 99 and `WIFI-FLAT-VLAN99`, documented in `07-Documentation/session-decisions-20261212.md`. |

All 16 module areas must be mapped to implementation or documented evidence, with verification appropriate to the requirement. The new kapasitas to desain wireless realistis cover capacity, building ownership, campus-specific needs, and wireless realism.

## 7. VLAN and Addressing Requirements

### 7.1 IPv4 VLAN Baseline

Campus IPv4 supernets: `10.30.0.0/16` for Batam (Batam) and `10.31.0.0/16` for Tanjungpinang (Tanjungpinang).

Common VLANs:

| VLAN | Name Batam | Name Tanjungpinang | Subnet Batam | Subnet Tanjungpinang | Intended Use |
|---:|---|---|---|---|---|
| 10 | KABEL-FTIM | KABEL-FKP | 10.30.10.0/24 | 10.31.10.0/24 | Wired staff and labs, faculty 1 |
| 20 | KABEL-FTDS | KABEL-FPP | 10.30.20.0/24 | 10.31.20.0/24 | Wired staff and labs, faculty 2 |
| 30 | KABEL-FMPL | KABEL-FAPP | 10.30.30.0/24 | 10.31.30.0/24 | Wired staff and labs, faculty 3 |
| 40 | KABEL-FBPI | KABEL-FKBM | 10.30.40.0/24 | 10.31.40.0/24 | Wired staff and labs, faculty 4 |
| 50 | KABEL-ADMINISTRASI | KABEL-ADMINISTRASI | 10.30.50.0/24 | 10.31.50.0/24 | Administration |
| 60 | KABEL-PERPUSTAKAAN | KABEL-PERPUSTAKAAN | 10.30.60.0/24 | 10.31.60.0/24 | Library computers |
| 70 | SERVER-INTERNAL | SERVER-INTERNAL | 10.30.70.0/24 | 10.31.70.0/24 | Campus servers |
| 80 | WIFI-TAMU | WIFI-TAMU | 10.30.80.0/24 | 10.31.80.0/23 | Guest wireless |
| 90 | WIFI-STAF | WIFI-STAF | 10.30.90.0/23 | 10.31.90.0/23 | Staff wireless |
| 95 | MANAJEMEN-AP | MANAJEMEN-AP | 10.30.95.0/24 | 10.31.95.0/24 | AP management |
| 99 | MANAJEMEN-PERANGKAT | MANAJEMEN-PERANGKAT | 10.30.99.0/24 | 10.31.99.0/24 | Network and WLAN management |
| 11 | WIFI-MAHASISWA-FTIM | WIFI-MAHASISWA-FKP | 10.30.128.0/22 | 10.31.128.0/22 | Student Wi-Fi, faculty 1 |
| 21 | WIFI-MAHASISWA-FTDS | WIFI-MAHASISWA-FPP | 10.30.132.0/22 | 10.31.132.0/22 | Student Wi-Fi, faculty 2 |
| 31 | WIFI-MAHASISWA-FMPL | WIFI-MAHASISWA-FAPP | 10.30.136.0/22 | 10.31.136.0/22 | Student Wi-Fi, faculty 3 |
| 41 | WIFI-MAHASISWA-FBPI | WIFI-MAHASISWA-FKBM | 10.30.140.0/22 | 10.31.140.0/22 | Student Wi-Fi, faculty 4 |
| 61 | WIFI-PERPUSTAKAAN | WIFI-PERPUSTAKAAN | 10.30.144.0/22 | 10.31.144.0/23 | Library Wi-Fi |

Batam only:

| VLAN | Name | Subnet | Intended Use |
|---:|---|---|---|
| 71 | SERVER-DMZ | 10.30.71.0/24 | Research and partner portal |
| 110 | LAB-INDUSTRI | 10.30.110.0/24 | PLC and robotics lab, static addressing |
| 120 | LAB-SIBER | 10.30.120.0/24 | Cyber range, Internet only |
| 150 | WIFI-ASRAMA | 10.30.148.0/23 | International dormitory Wi-Fi |

Tanjungpinang only:

| VLAN | Name | Subnet | Intended Use |
|---:|---|---|---|
| 115 | STASIUN-LAUT | 10.31.115.0/24 | Sea station sensors and local lab |
| 150 | WIFI-ASRAMA-PUTRA | 10.31.148.0/22 | Male dormitory Wi-Fi |
| 151 | WIFI-ASRAMA-PUTRI | 10.31.152.0/22 | Female dormitory Wi-Fi |

Other VLANs:

| VLAN | Name | Subnet | Intended Use |
|---:|---|---|---|
| 100 | TRANSIT-INTI | 10.30.100.8/30, 10.31.100.8/30 | Core-to-core floating-default transit |
| 998 | TIDAK-DIPAKAI | No user subnet | Unused switch ports |
| 999 | NATIVE-TRUNK | No user subnet | Native VLAN on trunks |

VLAN 1 must not be used as a user VLAN or management VLAN.

VLAN 100 is carried only on the Core-to-Core Port-Channel (Po1). It is not allowed on any access trunk.

Student and dormitory Wi-Fi VLANs (11, 21, 31, 41, 61, 150, 151) exist only on the WLC-to-core path. They are not configured on ordinary access switches and are not allowed on access trunk uplinks. Production AP ports use access VLAN 95; the PT baseline uses access VLAN 99.

### 7.2 IPv4 Address Assignment Requirements

- Every routed VLAN must have a unique, non-overlapping IPv4 subnet.
- HSRP virtual IP is the default gateway where HSRP is implemented.
- Core SVI addresses must be unique and documented.
- Infrastructure devices and servers use documented static addresses or reservations.
- DHCP pools exclude gateway and infrastructure addresses.
- DHCP clients receive the correct subnet mask, gateway, and DNS configuration where a DNS service is provided.
- The complete address assignment is documented in `vlan-ip-plan.md`.
- Routed links, Batam:
  - Batam-Core-1 F0/24 ↔ Batam-Edge G0/0: `10.30.100.0/30` (`.1` / `.2`).
  - Batam-Core-2 F0/24 ↔ Batam-Edge G0/1: `10.30.100.4/30` (`.5` / `.6`).
  - Batam-Core-1 ↔ Batam-Core-2 (VLAN 100 over Po1): `10.30.100.8/30` (`.9` / `.10`).
  - Batam-Edge G0/2 ↔ Batam-ISP G0/0: `203.0.113.0/30` (ISP `.1`, EDGE `.2`).
- Routed links, Tanjungpinang:
  - Tanjungpinang-Core-1 F0/24 ↔ Tanjungpinang-Edge G0/0: `10.31.100.0/30` (`.1` / `.2`).
  - Tanjungpinang-Core-2 F0/24 ↔ Tanjungpinang-Edge G0/1: `10.31.100.4/30` (`.5` / `.6`).
  - Tanjungpinang-Core-1 ↔ Tanjungpinang-Core-2 (VLAN 100 over Po1): `10.31.100.8/30` (`.9` / `.10`).
  - Tanjungpinang-Edge G0/2 ↔ Tanjungpinang-ISP G0/0: `203.0.113.4/30` (ISP `.5`, EDGE `.6`).
- Batam-ISP G0/1 ↔ Internet-Simulasi: `198.51.100.0/24` (ISP `.1`, Internet-Simulasi `.10`).
- `203.0.113.0/24` and `198.51.100.0/24` are documentation ranges (RFC 5737) outside the campus supernets.

### 7.3 IPv6 Addressing Requirements

Campus IPv6 documentation prefixes: `2001:db8:3000::/48` for Batam and `2001:db8:3001::/48` for Tanjungpinang.

Each routed IPv6 VLAN uses a `/64` prefix.

IPv6 applies only to the existing VLANs 10, 20, 30, 40, 50 and 60. All new VLANs in this baseline (11, 21, 31, 41, 61, 71, 80, 90, 95, 110, 115, 120, 150, 151) use IPv4 only. This is a scope boundary, not a defect.

Mandatory IPv6 demonstrations:

- SLAAC operation on VLAN 10 and VLAN 20.
- IPv6 gateway and Router Advertisement behavior.
- IPv6 routing and endpoint connectivity where required by the topology.

Planned extension (not yet applied): the same SLAAC method on VLAN 30, 40, 50 and 60. These VLANs count as implemented only after a client obtains a SLAAC address and the result is evidenced.

The IPv6 plan specifies per-VLAN prefixes, interface addresses, designated Router Advertisement sender per VLAN, and SLAAC segments. DHCPv6 is not used (limitasi DHCPv6 tidak didukung).

IPv6 does not use HSRP. On each campus, the designated Router Advertisement sender for each VLAN is its HSRP Active core: VLAN 10, 30 and 50 depend on Batam-Core-1, and VLAN 20, 40 and 60 depend on Batam-Core-2. There is no IPv6 failover, and this is recorded in the SPOF register.

IPv6 ACLs must mirror the IPv4 policy intent on VLAN 10, 20, 30, 40, 50 and 60 (see paritas keamanan IPv6). Permit ICMPv6 and DHCPv6 only; deny other IPv6 traffic. Record any platform limitation.

The `2001:db8::/32` prefix is reserved for documentation and simulation, not public production addressing.

## 8. Routing and Gateway Requirements

1. Inter-VLAN routing is performed by the Layer 3 Core switches using SVIs.
2. HSRP virtual addresses provide client default gateways where supported.
3. Core-to-Edge connectivity uses routed links: `10.30.100.0/30` and `10.30.100.4/30` on Batam, and `10.31.100.0/30` and `10.31.100.4/30` on Tanjungpinang.
4. A routed transit VLAN 100 (`10.30.100.8/30` and `10.31.100.8/30`) over Po1 carries the floating-default hop between the cores. It is not allowed on any access trunk.
5. Core default routes: primary via the local Core-to-Edge link (AD 1); floating backup via the other core's transit SVI (AD 10).
6. Each edge router has return routes for every campus subnet, grouped by HSRP Active core. Each group has a primary route (AD 1) and a floating backup via the other core (AD 5).
7. Return route groups must include the new Wi-Fi VLANs, the production AP management VLAN 95 (PT baseline uses VLAN 99), and the campus-specific VLANs. Masks must match the subnet plan: /22, /23, or /24.
8. Static and default routing must provide the intended campus-to-external path.
9. A floating static route must have a higher administrative distance than the preferred route.
10. PAT is configured on each edge router: inside interfaces toward the cores, outside interface toward the ISP, `ip nat inside source list 1 interface <outside> overload`.
11. Batam adds a static NAT port forward for the DMZ portal: HTTPS on the explicit outside address `203.0.113.2:443` is forwarded to the DMZ server `10.30.71.10:443` in VLAN 71. The DMZ cannot initiate connections to client VLANs.
12. The ISP-side LAN `198.51.100.0/24` and Internet-Simulasi provide the external test destination for both campuses.
13. The design must identify behavior when the primary external path fails. Document that if both Core-to-Edge links fail, the two floating defaults point at each other and packets loop to TTL expiry.
14. The active route and end-to-end reachability must be verified during failover.
15. OSPF and BGP are not baseline requirements.

## 9. Wireless Network Requirements

| Function | VLAN |
|---|---:|
| WLC Management | 99 |
| AP Management | 95 |
| Staff SSID Clients | 90 |
| Guest SSID Clients | 80 |
| Student SSID Clients | 11, 21, 31, 41, 61 |
| Dormitory SSID Clients | A: 150. B: 150 and 151 |

Each campus has a Cisco WLC 3504: `10.30.99.20` on Batam and `10.31.99.20` on Tanjungpinang. Each WLC is administered through its web GUI from the campus `Batam-PC-Pengelola-Jaringan`; access from other VLANs is blocked by policy.

APs are Cisco 3702i Aironet Lightweight APs. Each AP connects directly to a port on its building switch. The port is an access port in VLAN 95. The WLC trunk on `Batam-Access-Rektorat-IT` / `Tanjungpinang-Access-Rektorat-IT` uses native VLAN 99 and carries VLAN 80, 90, and all Wi-Fi client VLANs for that campus.

Production AP addresses come from the IOS DHCP pool `AP-UTAMA-VLAN95` on Batam-Core-2 (`10.30.95.10-250` or `10.31.95.10-250`) with option 150 pointing to the WLC. PT baseline APs are static VLAN 99 (`10.30.99.101-107` / `10.31.99.101-108`) with a static controller; clients use `WIFI-FLAT-VLAN99` (`.150-.199`). AP discovery in production uses option 150, not option 43 (limitasi AP discovery butuh DHCP option 150).

The wireless design must:

- Provide production SSIDs `Kampus-Mahasiswa` (mapped to per-building VLANs through AP groups), `Kampus-Staf`, `Kampus-Tamu`, `Kampus-Asrama` (Batam), and `Kampus-Asrama-Putra`/`Kampus-Asrama-Putri` (Tanjungpinang). The PT baseline uses flat VLAN 99 and one SSID per AP (`3TIMA-BTM-*`/`3TIMA-TJP-*`); the per-building `Kampus-Mahasiswa-F1`..`F4`/`Pustaka` names are compatibility names.
- Document the PT 9.0.1 limitation: the WLC cannot pass wireless clients to dynamic VLANs; the baseline uses flat VLAN 99 and one SSID per AP, while production uses AP-group interface overrides.
- Map each SSID to its designated client VLAN through WLC dynamic interfaces.
- Use local (central switching) mode as the baseline.
- Document FlexConnect as a production recommendation for busy buildings and the Tanjungpinang sea station.
- Provide 56 APs on Batam and 72 APs on Tanjungpinang, as detailed in `00-Foundation/04-wireless.md`.
- Keep Wi-Fi client VLANs off ordinary access-switch trunks.
- Verify AP join, WLC trunk tagging, client association, DHCP addressing, and gateway connectivity.
- Restrict guest access to internal campus networks.
- Record unsupported WLC/AP features and their production alternatives.

Wireless service depends on the WLC. If the WLC fails, all wireless access on that campus is lost. Batam is at about 95% of the WLC 3504 client capacity, so a second WLC or a larger model is a production recommendation. This is recorded in the SPOF register (register SPOF dan slot ekspansi).

Two risks must be tested first:

1. AP join across VLANs: production APs in VLAN 95 reach the WLC in VLAN 99 through option 150. PT 9.0.1 cannot do this reliably; the verified baseline uses AP static VLAN 99 and `WIFI-FLAT-VLAN99`, and records the limitation.
2. Static NAT for the Batam DMZ: PT 9.0.1 rejects the `interface` form of the static NAT command; the explicit global-address form `ip nat inside source static tcp 10.30.71.10 443 203.0.113.2 443` is accepted and appears in `show ip nat translations`. End-to-end HTTPS reachability from Internet-Simulasi is verified live in PT 9.0.1 (`https://203.0.113.2` returns the DMZ portal page); the `interface` form remains rejected.

## 10. Security Requirements

- Secure device administration using local credentials and SSH where supported. SSH v2 only on VTY, with `access-class` restricting access to `Batam-PC-Pengelola-Jaringan` (`10.30.99.30` on Batam, `10.31.99.30` on Tanjungpinang).
- Port security on endpoint-facing access ports, but not on AP ports or trunk ports.
- Unused ports administratively shut down.
- Unused ports assigned to VLAN 998.
- Native VLAN 999 on trunks, except the WLC trunk (`Batam-Access-Rektorat-IT` / `Tanjungpinang-Access-Rektorat-IT` F0/2), which uses native VLAN 99 as a documented exception (limitasi WLC mengirim management untagged (native VLAN 99)).
- Explicit trunk allowed-VLAN lists.
- Disable unnecessary dynamic trunk negotiation where supported.
- PortFast, BPDU Guard, and Root Guard where supported.
- DHCP snooping where supported. Record DAI/IPSG as limitations if unsupported.
- Inter-VLAN policy matrix enforced by identical ACLs inbound on each client SVI on both cores. Permit DHCP, DNS, HTTPS, and diagnostic ICMP as specified; deny other inter-client traffic; permit Internet access.
- ACLs to restrict Guest access to internal campus networks. Documented exception: Guest (VLAN 80) may reach DHCP/DNS and HTTPS to Batam-Server-Web-Portal (`10.30.70.12` / `10.31.70.12`) only; no other servers.
- ACLs for student and dormitory Wi-Fi VLANs that allow DHCP, DNS, HTTPS only to Batam-Server-Web-Portal (`10.30.70.12` / `10.31.70.12`), which is the portal and CBT exam host, and Internet, but deny other campus VLANs and VLAN 99.
- VLAN 95 ACL that allows only DHCP, CAPWAP UDP 5246 and 5247 to the WLC, and diagnostic ICMP.
- Batam VLAN 110 ACL that allows only ICMP to the gateway; no DHCP and no Internet.
- Batam VLAN 120 ACL that allows DHCP, DNS, and Internet, but denies campus VLANs and the portal.
- Batam VLAN 71 ACL that allows DHCP, DNS, specific HTTPS to VLAN 70, and Internet, but prevents the DMZ from initiating connections to client VLANs.
- Tanjungpinang VLAN 115 ACL that allows DHCP, DNS, HTTPS to the portal, HTTPS to VLAN 70, and Internet only after the campus prefixes are denied; it denies other campus VLANs.
- Management access restricted to `Batam-PC-Pengelola-Jaringan`. The policy matrix denies VLAN 99 from every other VLAN.
- IPv6 ACL parity on VLAN 10, 20, 30, 40, 50 and 60.
- IPv6 security controls considered separately from IPv4 controls.
- New VLANs use IPv4 only; they do not get an IPv6 ACL.

**Definition of LIMITED.** A zone marked LIMITED is denied general campus-to-campus IP. It may use only the named service set: DNS (UDP 53) and HTTPS (TCP 443) to the stated hosts. The server farm `10.x.70.0/24` includes the reserved Batam-Server-Operasional expansion address. For the Internet/WAN column, LIMITED means Internet is allowed only after all campus prefixes are denied; it is not a rate limit.

Unsupported features must be documented as limitations rather than claimed as implemented.

## 11. Mandatory Troubleshooting Requirements

At least five faults must be intentionally introduced, diagnosed, corrected, and verified.

The fault set must cover all of these categories:

| Required Category | Example Fault |
|---|---|
| Layer 2 | VLAN assignment, trunk mismatch, native VLAN mismatch, STP, or EtherChannel |
| Layer 3 / IPv4 Routing | Wrong gateway, missing static route, wrong next hop, or default-route issue |
| DHCP | Incorrect pool, exclusion, gateway option, or missing `ip helper-address` |
| IPv6 / WLAN | Incorrect IPv6 prefix, RA/SLAAC setting, SSID, or wireless security |
| Security / FHRP | Port-security violation, disabled port, ACL issue, or FHRP priority/standby issue |

An optional sixth fault (FLT-06) covers the services/ACL layer: for example, an HTTPS or DNS service failure, or an ACL that blocks the portal. This is recommended but not mandatory.

The official brief requires six core reporting elements. The project documentation standard expands this into eight elements:

1. Initial Condition.
2. Symptom.
3. Evidence Collected.
4. Diagnostic Procedure.
5. Diagnostic Hypothesis.
6. Root Cause.
7. Corrective Action and Verification.
8. Lesson Learned.

The eight-element format is the project reporting standard; the six official elements remain covered within it.

## 12. Required Verification Evidence

The project must collect evidence appropriate to the implemented features, including:

- `show vlan brief`.
- `show interfaces trunk`.
- `show mac address-table`.
- `show spanning-tree` and root bridge evidence.
- `show etherchannel summary` and `show etherchannel port-channel`.
- `show ip interface brief`.
- `show ip route`.
- DHCP binding and client addressing evidence.
- `show ipv6 interface` and IPv6 routing/SLAAC evidence.
- FHRP active/standby and gateway-failover evidence.
- Port-security and supported Layer 2 security evidence.
- WLAN client association and IP-address evidence.
- WLC 3504 evidence: web GUI access from Batam-PC-Pengelola-Jaringan, AP join list (Wireless -> Access Points), and either production `AP-UTAMA-VLAN95` option 150 or the PT baseline of static AP VLAN 99 plus `WIFI-FLAT-VLAN99`.
- IPv4 and IPv6 end-to-end ping tests.
- HTTPS portal access evidence (HTTPS success by name and IP; HTTP failure).
- DNS resolution evidence (`nslookup` from wired and wireless clients).
- NAT translation evidence (`show ip nat translations`).
- Inter-VLAN policy evidence (permit/deny tests from each VLAN).
- VTY access evidence (SSH from Batam-PC-Pengelola-Jaringan succeeds; SSH from a non-management VLAN fails).
- DHCP exclusion evidence (`show ip dhcp binding`, `show running-config | include excluded`).
- IPv6 ACL evidence.
- SPOF register reference.
- VLAN 95 SVI, HSRP, and ACL evidence for production; PT baseline AP static VLAN 99, `WIFI-FLAT-VLAN99`, and VLAN 99 ACL/HSRP evidence.
- AP join evidence for APs in VLAN 95, or the documented fallback.
- WLC dynamic interface list and SSID-to-VLAN mapping.
- New access switch evidence (`show vlan brief`, `show interfaces trunk`, management connectivity) for `Batam-Access-Perpustakaan`, `Batam-Access-Asrama`, `Tanjungpinang-Access-Asrama`, and `Tanjungpinang-Access-Stasiun-Laut`.
- Policy matrix evidence for VLAN 11/21/31/41/61/150/151, VLAN 95, VLAN 110, VLAN 120, VLAN 71, and VLAN 115.
- Capacity table evidence: registered students, peak online, devices per user, subnet utilization, AP count, WLC capacity, bandwidth, and uplink ratio.
- DMZ static NAT evidence, or the documented limitation.
- Tanjungpinang sea station single-uplink test, including the expected isolation when the link is down.
- Building, land, IDF, and fiber documentation evidence (document only; no CLI).

The test matrix must record expected result, actual result, pass/fail status, and evidence reference.

## 13. Documentation Deliverables

- Executive summary and business requirements.
- Foundation documents: background, capacity, campus differences, wireless design, and glossary.
- Logical topology diagram for both campuses.
- Physical topology diagram and building mapping for both campuses.
- VLAN and IP addressing tables for both campuses.
- IPv4 and IPv6 routing design.
- DHCPv4 and SLAAC design (DHCPv6 limitasi DHCPv6 tidak didukung).
- STP and EtherChannel design decisions.
- FHRP redundancy design.
- LAN/WLAN security design and threat considerations.
- Inter-VLAN policy matrix, including CBT HTTPS access.
- Device configuration files or exported configuration evidence for both campuses.
- Testing matrix.
- Five fault reports (plus optional FLT-06).
- Known limitations and production recommendations.
- Requirements Traceability Matrix.
- Weekly progress records, where required by the project workflow.
- Single-point-of-failure register.
- Complete address register (all routed links and infrastructure devices).
- Expansion slot register.
- HTTPS portal and DNS evidence.
- NAT/PAT evidence.
- DMZ, industrial lab, cyber lab, and sea station evidence.
- Capacity and "real vs Packet Tracer" table.

## 14. Presentation and Individual Defense

The official project brief specifies:

- 10–15 minute team presentation.
- 5–10 minute live demonstration.
- Every member must explain their configured area and at least one failure scenario.
- The instructor may change or disable a link/interface and ask the team to diagnose the effect.

Each team member must understand the overall design and be able to explain their assigned technical area.

## 15. Assessment Rubric

| Criterion | Weight |
|---|---:|
| Business requirements, topology and IP design | 10% |
| Switching, VLAN and inter-VLAN implementation | 15% |
| STP and EtherChannel implementation and verification | 10% |
| IPv4 DHCP, IPv6 SLAAC/DHCPv6 and routing | 15% |
| FHRP and network resilience | 10% |
| LAN/WLAN security implementation and rationale | 10% |
| Testing and troubleshooting | 15% |
| Documentation quality | 5% |
| Presentation and individual defense | 10% |
| **Total** | **100%** |

## 16. Technical and Implementation Constraints

- Cisco Packet Tracer is the target simulation environment.
- Record the actual Packet Tracer version and device models, including the Cisco WLC 3504 and Cisco 3702i APs.
- Validate feature support before finalizing configuration.
- CLI syntax may differ between simulated device models and IOS versions.
- Verify HSRP, SVI routing, EtherChannel, DHCP relay, IPv6, WLAN, and security support on selected devices. IPv6 requires SDM template `dual-ipv4-and-ipv6` on the Core switches.
- Record unsupported features and provide an alternative verification method where possible.
- Do not claim production behavior based solely on simulation. Packet Tracer HTTPS is simulated without certificates or cipher negotiation.
- Preserve working backups before major topology changes and fault injection.
- Documentation must reflect the actual tested implementation.

## 17. Acceptance Criteria

The project is ready for final review when:

- [ ] All official requirements are mapped to unique requirement IDs.
- [ ] All 16 SRWE module areas have implementation and verification mappings.
- [ ] Device inventory and Packet Tracer feature support are documented for both campuses.
- [ ] Topology and port allocation are complete and consistent.
- [ ] VLAN and IP addressing plans contain no unintended overlap.
- [ ] IPv4 and IPv6 addressing are implemented and tested.
- [ ] SLAAC demonstrations pass on VLAN 10 and VLAN 20; DHCPv6 limitasi DHCPv6 tidak didukung is recorded.
- [ ] Planned SLAAC extension to VLAN 30, 40, 50 and 60 is applied and evidenced, or explicitly deferred.
- [ ] Capacity calculations prove at least 1,000 concurrent users per campus.
- [ ] Every student and dormitory Wi-Fi subnet is at or below 70% utilization at peak.
- [ ] One faculty one building mapping is documented for both campuses.
- [ ] Batam VLAN 110, 120, 71 and 150 are implemented and verified, or their limitations are recorded.
- [ ] Tanjungpinang VLAN 115, 150 and 151 and guest /23 are implemented and verified, or their limitations are recorded.
- [ ] Layer 2 and Layer 3 functions operate as designed.
- [ ] DHCPv4, WLAN, and routing services pass their tests.
- [ ] HSRP, STP, EtherChannel, and external routing failover are demonstrated where supported and required.
- [ ] Security controls are configured and verified.
- [ ] Five fault scenarios are reproduced, diagnosed, corrected, and documented.
- [ ] Test results include actual outcomes and supporting evidence.
- [ ] Packet Tracer file, report, and presentation match the tested implementation.
- [ ] Limitations and deviations are disclosed.
- [ ] DNS and HTTPS portal services are implemented and verified.
- [ ] External test destination is reachable through PAT, with translation evidence.
- [ ] Inter-VLAN policy matrix is enforced identically on both cores and verified, including CBT HTTPS.
- [ ] Management access is restricted to `Batam-PC-Pengelola-Jaringan` over SSH.
- [ ] IPv6 ACL parity is implemented or recorded as a limitation (VLAN 10, 20, 30, 40, 50, 60).
- [ ] WLC 3504 and 3702i AP join, SSID-to-VLAN mapping and limitations limitasi platform WLC 3504 dan AP 3702i, limitasi WLC mengirim management untagged (native VLAN 99) and limitasi AP discovery butuh DHCP option 150 are documented.
- [ ] Production AP management VLAN 95 and `AP-UTAMA-VLAN95` option 150 are implemented, or the PT baseline (AP static VLAN 99, `WIFI-FLAT-VLAN99`, VLAN 99 ACL/HSRP) is implemented and the fallback is documented.
- [ ] New access switches `Batam-Access-Perpustakaan`, `Batam-Access-Asrama`, `Tanjungpinang-Access-Asrama`, and `Tanjungpinang-Access-Stasiun-Laut` are configured and verified.
- [ ] SPOF register and expansion slots are documented.
- [ ] Optional FLT-06 is completed or explicitly deferred.

## 18. Requirement Change and Traceability Control

Any change to scope, VLAN assignment, addressing, device roles, routing, redundancy, or security policy must be reflected in the relevant project artifacts.

Change procedure:

1. Record the proposed change and its reason.
2. Identify affected requirement IDs.
3. Review impact on architecture, addressing, topology, configuration, and tests.
4. Update the RTM and affected design documents.
5. Re-verify affected requirements after implementation.

The RTM is the control document linking this specification to implementation and test evidence.

The change history for this document is recorded only in the Revision History table at the top. Other documents state their version at the top and do not repeat the change history.

## 19. Source and Validation Notes

Primary source: `SRWE_Final_Project_Class_A_Final.pdf`, pages 1-6. The campus expansion follows the design brief for the 3TIMA network and the foundation documents in `00-Foundation/`.

Project-specific design decisions are documented in this specification. Where the official brief permits teams to choose an implementation, the selected baseline is a project design decision, not a claim that the instructor mandated that exact design.

The final topology, interface mapping, feature support, and capacity figures remain subject to Packet Tracer validation and evidence.

---

**Document Status:** Version 1.4 - Approved Project Baseline for two independent campuses, pending implementation validation.
