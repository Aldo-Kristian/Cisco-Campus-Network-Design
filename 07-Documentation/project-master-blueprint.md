# Project Master Blueprint

> **Singkatan:** WLC = Wireless LAN Controller (pengendali Wi-Fi); VLAN = Virtual Local Area Network; ACL = Access Control List (daftar kendali akses); DHCP = Dynamic Host Configuration Protocol; DNS = Domain Name System; HSRP = Hot Standby Router Protocol; DMZ = Demilitarized Zone (zona terisolasi); PoE = Power over Ethernet; PLC = Programmable Logic Controller; SSID = Service Set Identifier (nama Wi-Fi).

| Document Information | Value |
|---|---|
| Organization | Universitas Internasional Batam |
| Project | 3TIMA Campus Network |
| Document | Project Master Blueprint |
| Version | 1.0 |
| Document date | 6 December 2026 |
| Baseline date | 5 December 2026 |
| Scope | IPv4 campus design for Batam and Tanjungpinang |
| Status | Draft for review; evidence is partial |

> **Design-exercise statement.** This document is a design exercise. The SLA, growth, and operating-hour figures are design assumptions, not the institution's actual data. The organization name is used for the academic project only. The source design is the project documentation dated 5 December 2026.

Design-level documentation; Packet Tracer verification pending.

## Document Header Policy

| Policy item | How this document applies it |
|---|---|
| Baseline only | The chapters contain the minimum baseline needed to satisfy the required framework. IPv6 and production-only recommendations are kept outside the chapter tables. |
| Unique organization identity | The document uses **Universitas Internasional Batam** as the organization and **3TIMA Campus Network** as the project name. |
| 100% requirements-driven | Every zone, VLAN, subnet, HSRP pair, Po1, routing rule, ACL, and security control is mapped to konfigurasi dasar perangkat to desain wireless realistis in Section 1.4. konsep switching, konsep keamanan LAN, and konsep routing have concept narratives in Appendix A; troubleshooting static/default route has a planned FLT-02 with evidence pending. |
| IPv4-only scope | Chapters 1 and 2 use IPv4 only. IPv6 is mentioned only in Scope notes at the end. |

## CHAPTER 1: BUSINESS & END-USER REQUIREMENTS SPECIFICATION

### 1.1 Organizational Profile & Operational Context

#### A. Organization Identity & Industry Sector

**Organization identity.** The organization is **Universitas Internasional Batam**. **3TIMA Campus Network** is the project name used in the existing documents (`README.md:1`; `01-Requirements/project-requirements.md:1,52`; `00-Foundation/01-latar-belakang.md:1`). The organization operates two campuses: Batam in Batam and Tanjungpinang in Tanjungpinang (`01-Requirements/project-requirements.md:69-72`).

**Industry sector and core operations.** The sector is higher education. The network supports teaching, computer-based examinations, student administration, library services, dormitory life, industrial and cyber laboratories, and the Tanjungpinang sea station. The documents describe these operations in `00-Foundation/01-latar-belakang.md:4-24,32-34` and `01-Requirements/project-requirements.md:74-86`.

**Operating hours (design assumption).** Academic services operate 07:00-22:00, Monday to Saturday. Dormitories, the sea station, Wi-Fi, and Internet access operate 24/7. The maintenance window is Sunday 01:00-05:00. This is a design assumption from the project review, not an institution statement.

**Downtime tolerance (design target, not a measured result).** The CBT examination network must not exceed a 5-minute outage during an examination. The general campus network must not exceed a 30-minute outage within operating hours. These are targets, not measured outcomes. No HSRP failover time or other unmeasured result is claimed.

#### B. Geographical Structure & Capacity Planning (3-Year Growth)

**Primary site.** Batam is the primary site. Its main building MDF/server room contains Batam-Core-1, Batam-Core-2, Batam-Edge, Batam-ISP, and Internet-Simulasi (`02-Architecture/physical-topology.md:38-42`).

**Distributed sites.** Batam has four faculty buildings, a shared-services building, a library building, and a dormitory. Tanjungpinang has four faculty buildings, a shared-services building, a dormitory, and the sea station. Tanjungpinang is a second campus linked through the ISP, not a branch of Batam (`01-Requirements/project-requirements.md:158`; `02-Architecture/network-architecture.md:162-163`; `02-Architecture/physical-topology.md:41-49`; `00-Foundation/03-perbedaan-kampus.md:50-67`).

**Current user scale.** The documented planning figures are:

| Population | Batam | Tanjungpinang | Source |
|---|---:|---:|---|
| Registered students | 4,000 | 3,000 | `00-Foundation/02-kapasitas.md:10` |
| Peak online students, daytime | 1,200 | 1,000 | `00-Foundation/02-kapasitas.md:11` |
| Dormitory residents, night | 150 | 400 | `00-Foundation/02-kapasitas.md:11` |
| Lecturers and staff online | 150 people / 300 devices | 120 people / 240 devices | `00-Foundation/02-kapasitas.md:14` |
| Guest devices at peak | 150 | 250 | `00-Foundation/02-kapasitas.md:15` |
| Devices per student | 2 | 2 daytime; 2.5 dormitory | `00-Foundation/02-kapasitas.md:12` |

The categories overlap and are not additive. The per-zone figures in Section 2.3 are the sizing input.

**3-year growth assumption.** A uniform growth assumption is applied to every segment: Year 1 +8%, Year 2 +16%, Year 3 +25%. The Year 3 host count is `ceil(current population × 1.25)`. This is a design assumption from the project review, not an institution forecast. The forecast does not resize, renumber, or change any existing subnet.

| Population | Current | Year 1 (+8%) | Year 2 (+16%) | Year 3 (+25%) |
|---|---:|---:|---:|---:|
| Batam registered students | 4,000 | 4,320 | 4,640 | 5,000 |
| Batam peak online students | 1,200 | 1,296 | 1,392 | 1,500 |
| Batam dormitory residents | 150 | 162 | 174 | 188 |
| Batam lecturers and staff | 150 | 162 | 174 | 188 |
| Batam guest devices | 150 | 162 | 174 | 188 |
| Tanjungpinang registered students | 3,000 | 3,240 | 3,480 | 3,750 |
| Tanjungpinang peak online students | 1,000 | 1,080 | 1,160 | 1,250 |
| Tanjungpinang dormitory residents | 400 | 432 | 464 | 500 |
| Tanjungpinang lecturers and staff | 120 | 130 | 140 | 150 |
| Tanjungpinang guest devices | 250 | 270 | 290 | 313 |

### 1.2 End-User Requirements & Security Zone Breakdown

#### Part A: End-User Groups

The groups below are the documented users and non-human network consumers. Daily work and separation reasons come from `00-Foundation/01-latar-belakang.md:42-53` unless another source is shown.

| User group | Who they are | Daily work | Why separation is required |
|---|---|---|---|
| Students | Registered students on both campuses | Attend classes, use SIAKAD/e-learning, sit CBT examinations, use library and dormitory Wi-Fi | Large untrusted population; must not reach staff, finance, or management resources (`00-Foundation/01-latar-belakang.md:46`) |
| Lecturers and academic staff | Teaching staff and faculty employees | Teach, prepare materials, enter grades, use wired and wireless faculty services | Need faculty data and lab access without exposure to student Wi-Fi (`00-Foundation/01-latar-belakang.md:47`) |
| Faculty deans and laboratory managers | Faculty leadership and lab owners | Run faculty laboratories and protect special equipment | One faculty must not disrupt another; special labs need their own VLAN (`00-Foundation/01-latar-belakang.md:48`) |
| Rectorate, finance, and administration | University management and administrative staff | Process student records, finance, and correspondence | Student and financial data are sensitive and must not be reachable from guest or student Wi-Fi (`00-Foundation/01-latar-belakang.md:34,49`) |
| Library staff and visitors | Library employees and library PC users | Use library PCs and Wi-Fi; assist visitors | Library services need controlled access without exposing management (`00-Foundation/01-latar-belakang.md:46-47`; `00-Foundation/04-wireless.md:32`) |
| Guests and industry partners | Visitors, event guests, industry partners | Use Internet and, where the CLI permits, the public portal; no general campus access | Unknown devices must stay outside campus resources (`00-Foundation/01-latar-belakang.md:50`) |
| IT network administrators | Network and WLC administrators | Manage switches, routers, WLC, monitoring, and SSH access | Management must be restricted to Batam-PC-Pengelola-Jaringan and must not be reachable from user VLANs (`00-Foundation/01-latar-belakang.md:51`; `01-Requirements/project-requirements.md:253`) |
| Dormitory residents | Students living in campus dormitories | Study, entertainment, and communication in the evening and at night | Dormitory traffic peaks at night and must not reach campus servers or management (`00-Foundation/01-latar-belakang.md:52`) |
| Industrial laboratory users | FTIM lecturers, technicians, and students | Operate PLC and robotics equipment | Dangerous equipment must not be reachable from campus or Internet (`00-Foundation/01-latar-belakang.md:53`; `00-Foundation/03-perbedaan-kampus.md:30`) |
| Cyber laboratory users | FTDS lecturers and students | Run attack/defence exercises and isolated tests | Test tools must not reach the real campus network (`00-Foundation/01-latar-belakang.md:53`; `00-Foundation/03-perbedaan-kampus.md:31`) |
| Sea-station users and sensors | Tanjungpinang sea-station staff, sensor, and local APs | Collect sensor data and provide local wireless service | Remote site has one uplink and must be isolated from other campus VLANs (`00-Foundation/03-perbedaan-kampus.md:42,48`) |
| Network hardware | APs, WLC, switches, and servers | Provide access, management, DHCP/DNS, portal, and AP control | Infrastructure needs its own VLANs and must not share user VLANs (`00-Foundation/04-wireless.md:67-75`; `01-Requirements/project-requirements.md:387-400`) |

#### Part B: Formal Security Zones (Master Matrix)

The zones group business functions, not individual VLANs. A zone may contain one or more VLANs on one or both campuses. The mapping is in the zone-to-VLAN table below.

| Zone ID | User group | Location | Users / managed devices now -> Year 3 | Sensitivity | Required technical controls |
|---|---|---|---|---:|---|
| Z01 | Academic staff/labs, wired | Batam and B faculty buildings | 78 -> 98 | High | `ACL-FAKULTAS-MASUK`, port security, DHCP snooping, native 999, static trunks |
| Z02 | Student Wi-Fi | Batam and B faculty buildings | 2,000 -> 2,500 | Medium | `ACL-WIFI-MAHASISWA-MASUK`, WLC local mode, no client-VLAN reach, HTTPS only to Batam-Server-Web-Portal `.12` |
| Z03 | Library wired | Batam library; Tanjungpinang shared building | 15 -> 19 | Medium | `ACL-PERPUSTAKAAN-MASUK`, port security, native 999 |
| Z04 | Library Wi-Fi | Batam library; Tanjungpinang shared building | 350 -> 438 | Medium | `ACL-WIFI-MAHASISWA-MASUK`, WLC local mode, HTTPS only to Batam-Server-Web-Portal `.12` |
| Z05 | Administration and finance | Batam and B shared-services buildings | 2 -> 3 | High | `ACL-ADMINISTRASI-MASUK`, port security, no VLAN 99 reach |
| Z06 | Server farm | Batam and B shared-services buildings | 4 baseline servers -> 5 | High | Static server addresses, client ACLs, PAT boundary; no inbound server-farm ACL in CLI |
| Z07 | DMZ | Batam shared-services building | 1 server -> 2 | High | `ACL-DMZ-MASUK`, static NAT, DMZ cannot initiate to client VLANs |
| Z08 | Guest Wi-Fi | Batam and B | 400 -> 500 | Low | `ACL-TAMU-MASUK`, no client-VLAN or VLAN 99 reach; DNS/portal and Internet only |
| Z09 | Staff Wi-Fi | Batam and B | 270 -> 338 | High | `ACL-STAF-MASUK`, WLC local mode |
| Z10 | AP management | Batam and B | 128 APs -> 160 | Medium | `ACL-AP-MASUK`, `AP-UTAMA-VLAN95`, option 150, WLC trunk |
| Z11 | Infrastructure management | Batam and B | 22 managed devices -> 28 | High | `ACL-MANAJEMEN-MASUK`, `ACL-AKSES-REMOTE-ADMIN`, SSH v2, Batam-PC-Pengelola-Jaringan only |
| Z12 | Industrial laboratory | Batam Batam-Access-FTIM | 1 -> 2 | High | `ACL-LAB-INDUSTRI-MASUK`, static addressing, gateway-only ICMP |
| Z13 | Cyber laboratory | Batam Batam-Access-FTDS | 1 -> 2 | High | `ACL-LAB-SIBER-MASUK`, no client-VLAN or VLAN 99 reach; Internet only |
| Z14 | Dormitory | Batam Batam-Access-Asrama; Tanjungpinang Tanjungpinang-Access-Asrama | 550 -> 688 | Medium | `ACL-ASRAMA-MASUK`, WLC local mode, no client-VLAN or VLAN 99 reach; HTTPS only to Batam-Server-Web-Portal `.12` |
| Z15 | Sea station | Tanjungpinang Tanjungpinang-Access-Stasiun-Laut | 1 -> 2 | Medium | `ACL-STASIUN-LAUT-MASUK`, single uplink, no client-VLAN or VLAN 99 reach; HTTPS only to Batam-Server-Web-Portal `.12` |

For human zones, the population is users where a project count exists. For Z01, Z03, Z05, Z12, Z13, and Z15 it is the documented access-port lower bound (one device per port), not an actual user count. For Z06, Z07, Z10, and Z11 the population is documented servers, the DMZ server, managed APs, and managed infrastructure devices.

**Zone-to-VLAN map.**

| Zone | VLANs | Subnets |
|---|---|---|
| Z01 | 10, 20, 30, 40 (A and B) | `10.30.10.0/24`, `.20.0/24`, `.30.0/24`, `.40.0/24`; `10.31.10.0/24`, `.20.0/24`, `.30.0/24`, `.40.0/24` |
| Z02 | 11, 21, 31, 41 (A and B) | `10.30.128.0/22`, `.132.0/22`, `.136.0/22`, `.140.0/22`; `10.31.128.0/22`, `.132.0/22`, `.136.0/22`, `.140.0/22` |
| Z03 | 60 (A and B) | `10.30.60.0/24`; `10.31.60.0/24` |
| Z04 | 61 (A and B) | `10.30.144.0/22`; `10.31.144.0/23` |
| Z05 | 50 (A and B) | `10.30.50.0/24`; `10.31.50.0/24` |
| Z06 | 70 (A and B) | `10.30.70.0/24`; `10.31.70.0/24` |
| Z07 | 71 (A only) | `10.30.71.0/24` |
| Z08 | 80 (A and B) | `10.30.80.0/24`; `10.31.80.0/23` |
| Z09 | 90 (A and B) | `10.30.90.0/23`; `10.31.90.0/23` |
| Z10 | 95 (A and B) | `10.30.95.0/24`; `10.31.95.0/24` |
| Z11 | 99 (A and B) | `10.30.99.0/24`; `10.31.99.0/24` |
| Z12 | 110 (A only) | `10.30.110.0/24` |
| Z13 | 120 (A only) | `10.30.120.0/24` |
| Z14 | 150 (Batam), 150 and 151 (Tanjungpinang) | `10.30.148.0/23`; `10.31.148.0/22`; `10.31.152.0/22` |
| Z15 | 115 (B only) | `10.31.115.0/24` |

**Sensitivity rationale.**

| Zone | Label | Basis in documented controls and data |
|---|---|---|
| Z01 | High | `ACL-FAKULTAS-MASUK` restricts other campus VLANs and denies VLAN 99; faculty grades and lab data are sensitive (`00-Foundation/01-latar-belakang.md:34,47-48`) |
| Z02 | Medium | Student Wi-Fi is a large untrusted population, but `ACL-WIFI-MAHASISWA-MASUK` denies campus client VLANs and VLAN 99 and permits Internet and HTTPS only to Batam-Server-Web-Portal `.12` |
| Z03 | Medium | Library wired access is restricted by `ACL-PERPUSTAKAAN-MASUK`; library data is less sensitive than finance |
| Z04 | Medium | Library Wi-Fi uses `ACL-WIFI-MAHASISWA-MASUK`; same untrusted-device model as student Wi-Fi |
| Z05 | High | Administration and finance data are explicitly sensitive (`00-Foundation/01-latar-belakang.md:34`); `ACL-ADMINISTRASI-MASUK` denies VLAN 99 and limits other campus traffic |
| Z06 | High | Server farm hosts DHCP/DNS and the HTTPS portal (`01-Requirements/project-requirements.md:197-200`); the CLI has no inbound server-farm ACL, so client ACLs and the edge boundary carry the control |
| Z07 | High | DMZ is exposed through static NAT; `ACL-DMZ-MASUK` permits DHCP, DNS, HTTPS to the server farm, and Internet, and denies campus client VLANs |
| Z08 | Low | Guest is Internet-oriented; `ACL-TAMU-MASUK` denies campus client VLANs and VLAN 99, with DNS and portal exceptions |
| Z09 | High | Staff Wi-Fi carries staff data; `ACL-STAF-MASUK` denies VLAN 99 and restricts other campus traffic |
| Z10 | Medium | AP management is infrastructure-only; `ACL-AP-MASUK` allows DHCP, CAPWAP to the WLC, and diagnostic ICMP only |
| Z11 | High | Management uses `ACL-MANAJEMEN-MASUK` (permit all) and `ACL-AKSES-REMOTE-ADMIN`; SSH is restricted to Batam-PC-Pengelola-Jaringan |
| Z12 | High | Industrial lab is isolated by `ACL-LAB-INDUSTRI-MASUK`; only ICMP to the gateway is allowed |
| Z13 | High | Cyber lab is isolated by `ACL-LAB-SIBER-MASUK`; campus client VLANs are denied and only Internet is allowed |
| Z14 | Medium | Dormitory uses `ACL-ASRAMA-MASUK`; campus client VLANs and VLAN 99 are denied, while Internet and HTTPS only to Batam-Server-Web-Portal `.12` are allowed |
| Z15 | Medium | Sea station uses `ACL-STASIUN-LAUT-MASUK`; campus client VLANs are denied, HTTPS only to Batam-Server-Web-Portal `.12` is allowed, and the site has a single uplink |

#### Part C: Inter-Zone Communication Rules

Legend: **P = PERMIT**, **L = LIMITED**, **D = DENY**, **D\* = denied as a general campus service; see footnote**. D\* means only ICMP survives, except Guest (Z08 → Z06), where D\* means DHCP/DNS and portal HTTPS only. L is kept only where a named service survives (DNS, HTTPS, or CAPWAP). The matrix is derived from the CLI ACLs in `04-Implementation/cli-batam.md:173-266` and `04-Implementation/cli-tanjungpinang.md:160-250`. The diagonal means same-VLAN traffic. For a multi-VLAN zone, cross-VLAN traffic follows the source ACL: Z01 and Z09 are D\* (ICMP only); Z02 and Z14 are D. All Batam to Tanjungpinang private traffic is D because no private route exists; the matrix describes same-campus zone pairs. Internet/WAN is the last column.

| Source \ Destination | Z01 | Z02 | Z03 | Z04 | Z05 | Z06 | Z07 | Z08 | Z09 | Z10 | Z11 | Z12 | Z13 | Z14 | Z15 | Internet/WAN |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Z01 | D* | D* | D* | D* | D* | L | D* | D* | D* | D* | D | D* | D* | D* | D | P |
| Z02 | D | D | D | D | D | L | D | D | D | D | D | D | D | D | D | P |
| Z03 | D* | D* | P | D* | D* | L | D* | D* | D* | D* | D | D* | D* | D* | D | P |
| Z04 | D | D | D | P | D | L | D | D | D | D | D | D | D | D | D | P |
| Z05 | D* | D* | D* | D* | P | L | D* | D* | D* | D* | D | D* | D* | D* | D | P |
| Z06 | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P |
| Z07 | D | D | D | D | D | L | P | D | D | D | D | D | D | D | D | P |
| Z08 | D | D | D | D | D | D* | D | P | D | D | D | D | D | D | D | P |
| Z09 | D* | D* | D* | D* | D* | L | D* | D* | P | D* | D | D* | D* | D* | D | P |
| Z10 | D* | D* | D* | D* | D* | D* | D* | D* | D* | P | L | D* | D* | D* | D | D* |
| Z11 | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P | P |
| Z12 | D | D | D | D | D | D | D | D | D | D | D | P | D | D | D | D |
| Z13 | D | D | D | D | D | D | D | D | D | D | D | D | P | D | D | P |
| Z14 | D | D | D | D | D | L | D | D | D | D | D | D | D | D | D | P |
| Z15 | D | D | D | D | D | L | D | D | D | D | D | D | D | D | P | P |

**Known deviations and documented exceptions.** After the ACL and requirement edits, only the following remain.

| Item | Documented position | CLI position | Citation |
|---|---|---|---|
| Guest VLAN 80, Portal/CBT | Documented exception: DHCP/DNS plus HTTPS to Batam-Server-Web-Portal only; no other servers | `ACL-TAMU-MASUK` permits DNS and HTTPS to `10.30.70.12`; no other server | `01-Requirements/project-requirements.md:433`; `02-Architecture/network-architecture.md:452`; `04-Implementation/cli-batam.md:207` |
| Faculty/Admin/Library/Corp, Other servers | LIMITED = DNS plus HTTPS to the server farm `10.x.70.0/24`; Batam-Server-Operasional reserved | ACLs permit HTTPS to `10.x.70.0/24`; no Batam-Server-Operasional is configured | `01-Requirements/project-requirements.md` LIMITED definition; `04-Implementation/cli-batam.md:177,187,197,215` |
| Sea station VLAN 115, Internet | Internet only after all campus prefixes are denied | `ACL-STASIUN-LAUT-MASUK` denies `10.31.0.0/16` and then permits Internet | `01-Requirements/project-requirements.md:439`; `02-Architecture/network-architecture.md:458`; `04-Implementation/cli-tanjungpinang.md:249` |
| VLAN 70 server farm, Servers → Management | Hardening gap: Servers can initiate traffic to every zone, including management, because VLAN 70 has no inbound ACL. | VLAN 70 has no inbound ACL; Z06 → every zone is PERMIT by absence of an ACL. | `04-Implementation/cli-batam.md:1048-1055`; `02-Architecture/network-architecture.md:446-459` |

### 1.3 Hardware Selection & Architectural Rationale

| Architectural role | Device model | Design quantity | Packet Tracer build quantity | Engineering selection rationale |
|---|---|---:|---:|---|
| Core/distribution | Cisco 3560-24PS | 4 (2 per campus) | 4 | Layer 3 SVIs, HSRP, 24 FastEthernet ports, and 2 Gigabit ports for Po1 and the routed edge link. Port names are documented in `_opencode-build/MODEL-CHECK.md:14`. |
| Edge router | Cisco 2911 | 2 (Batam-Edge, Tanjungpinang-Edge) | 2 | Three Gigabit ports support two core links and the ISP link; the platform is the documented NAT/PAT edge (`04-Implementation/packet-tracer-build-map.md:73-74,135`). |
| ISP simulation router | Cisco 2911 | 2 (Batam-ISP, Tanjungpinang-ISP) | 2 | Provides the simulated ISP LAN, the inter-campus link, and the external test destination (`01-Requirements/project-requirements.md:195-196`; `04-Implementation/packet-tracer-build-map.md:73-74`). |
| Access switch | Cisco 2960-24TT | 14 (7 per campus) | 14 | 24 FastEthernet ports plus 2 Gigabit uplinks match the 10 AP ports and endpoint count per faculty building. The model has no PoE, documented as limitasi switch 2960-24TT tidak punya PoE (`00-Foundation/04-wireless.md:39`). |
| Wireless controller | Cisco WLC 3504 | 2 (one per campus) | 2 | One controller per campus manages the 3702i APs and the SSID-to-VLAN mapping (`01-Requirements/project-requirements.md:201-204`; `00-Foundation/04-wireless.md:71`). |
| Wireless access point | Cisco 3702i | 128 (56 A + 72 B) | 15 installed [VERIFY live] (one per building; two in the Tanjungpinang dormitory) | Building-level coverage with 10 APs per faculty building; the design count is 56/72, while the PT build uses one AP per building (two in the Tanjungpinang dormitory) to prove the logic (`00-Foundation/04-wireless.md:27-37`; `OPENCODE-BUILD-PKT.md:67`; `_opencode-build/CABLE-CHECK.md:59-97`). |

The models are the ones checked in Packet Tracer 9.0.1 (`_opencode-build/MODEL-CHECK.md:4-21`). The document does not claim a capability that is not in the project record. The core layer is collapsed-core; there is no separate distribution chassis.

**AP rule:** 128 APs (56 Batam + 72 Tanjungpinang) are design capacity and the number of configured AP ports. APs actually installed in Packet Tracer = 15 [VERIFY live] (one per building, two in the Tanjungpinang dormitory).

### 1.4 Requirements-Driven Topology Design & Alignment

**Logical flow.** Access VLANs terminate on 802.1Q trunks to Batam-Core-1 and Batam-Core-2. The cores provide SVIs, HSRP virtual gateways, and the inter-VLAN policy. Po1 carries VLAN 100 for the floating default. The routed F0/24 links reach Batam-Edge, which applies PAT toward Batam-ISP and Internet-Simulasi. The WLC trunk on Batam-Access-Rektorat-IT F0/2 uses native VLAN 99 and carries the Wi-Fi client VLANs; Production APs use access VLAN 95; the PT baseline uses VLAN 99. Tanjungpinang repeats the pattern with its own core, edge, ISP, and WLC, and reaches Batam's Internet-Simulasi through the ISP link. The DMZ on Batam is reached through static NAT on Batam-Edge. The flow is documented in `02-Architecture/logical-topology.md:23-134` and `02-Architecture/network-architecture.md:54-77,162-163`.

**Zero unjustified components.** The baseline components map to the applicable baseline FRs; SLAAC dan DHCPv6 and paritas keamanan IPv6 are outside the IPv4 baseline. Batam-Server-Operasional, DNS-SRV, and Batam-Access-Rektorat-IT-2 are reserved expansion items and are excluded from the baseline tables; they appear only in the expansion note at the end. Scope-only controls appear only in Scope notes.

**Traceability matrix.** Requirement IDs konfigurasi dasar perangkat to desain wireless realistis are retained. SLAAC dan DHCPv6 and paritas keamanan IPv6 are outside the IPv4 baseline and are handled in Scope notes. The operational-proof column uses only the current Batam-Access-FTIM read-back evidence; Batam-Core-1 evidence is superseded and is not used as current proof. Every other row says "not yet tested"; troubleshooting static/default route says "not yet tested; planned, evidence pending".

| Requirement Source (Sec 1.1 and 1.2) | Topology Design Element Implemented | Logical Flow and Operational Proof in Packet Tracer |
|---|---|---|
| konfigurasi dasar perangkat; Sec 1.1A, 1.2A | Device hostnames, management SVIs, local login, SSH v2, VTY ACL | not yet tested |
| konsep switching; Sec 1.2A | Access-layer switching and MAC learning (Appendix A) | Appendix A concept narrative; not yet tested |
| VLAN; Sec 1.2B | VLANs, access ports, static trunks, native 999, VLAN 100 on Po1 | Batam-Access-FTIM: `A-Batam-Access-FTIM-verify-20261206-show-vlan-brief.txt`, `A-Batam-Access-FTIM-verify-20261206-show-interfaces-trunk.txt`; other devices not yet tested |
| routing antar-VLAN; Sec 1.2B, 1.2C | Inter-VLAN routing on core SVIs | not yet tested |
| STP; Sec 1.2B | Rapid PVST+ and root placement | Batam-Access-FTIM: `A-Batam-Access-FTIM-verify-20261206-show-spanning-tree-summary.txt`; live 2026-12-12: all four cores verified for VLAN 11/60 root placement; other VLANs not re-tested |
| EtherChannel; Sec 1.2B | LACP Po1 between Batam-Core-1 and Batam-Core-2 | Live 2026-12-12: `Po1(SU)`, members `P` on Batam and Tanjungpinang cores; `show lacp neighbor` rejected, verified with `show etherchannel summary` |
| DHCPv4; Sec 1.2B | DHCPv4 pools, relay, production AP-UTAMA-VLAN95, PT client WIFI-FLAT-VLAN99 | not yet tested |
| FHRP; Sec 1.2B, 1.2C | HSRP gateways and edge return routes | Live 2026-12-12: Batam VLAN 95/110 and Tanjungpinang VLAN 95 verified Active/Standby; other groups not re-tested |
| konsep keamanan LAN; Sec 1.2B, 1.2C | ACL policy matrix and Layer 2 controls; threat rationale in Appendix A | Appendix A concept narrative; not yet tested |
| keamanan switch; Sec 1.2B | Port security, DHCP snooping, PortFast, BPDU Guard, Root Guard, DTP disable | Batam-Access-FTIM: `A-Batam-Access-FTIM-verify-20261206-show-port-security.txt`, `A-Batam-Access-FTIM-verify-20261206-show-ip-dhcp-snooping.txt`; other devices not yet tested |
| konsep WLAN; Sec 1.2A, 1.2B | WLC 3504 and 3702i roles, SSID design, local mode | not yet tested |
| konfigurasi WLAN; Sec 1.2A, 1.2B | WLC trunk, SSIDs, AP-UTAMA-VLAN95 option 150, AP join | not yet tested |
| konsep routing; Sec 1.4 | Static/default/floating routing and path selection (Appendix A) | Appendix A concept narrative; not yet tested |
| static routing; Sec 1.2C | Static routes, default route, floating static, VLAN 100 transit | not yet tested |
| troubleshooting static/default route; Sec 1.4 | Routing fault scenario FLT-02 (Appendix A) | not yet tested; planned, evidence pending |
| layanan DNS; Sec 1.2B, 1.2C | Batam-Server-DHCP-DNS and DNS records | not yet tested |
| portal HTTPS kampus; Sec 1.2B, 1.2C | Batam-Server-Web-Portal HTTPS-only portal | not yet tested |
| simulasi jaringan eksternal dan NAT/PAT; Sec 1.2C | EDGE PAT, Batam-ISP, Internet-Simulasi | not yet tested |
| matriks kebijakan akses antar-VLAN; Sec 1.2C | Identical ACLs inbound on client SVIs on both cores | not yet tested |
| kontrol akses management plane; Sec 1.1A, 1.2A | Batam-PC-Pengelola-Jaringan, standard `ACL-AKSES-REMOTE-ADMIN`, SSH-only VTY | not yet tested |
| register SPOF dan slot ekspansi; Sec 1.1B, 1.4 | SPOF register and reserved expansion slots | not yet tested |
| kapasitas; Sec 1.1B | Capacity calculation and 3-year headroom table | not yet tested |
| satu fakultas satu gedung; Sec 1.1B, 1.2A | One faculty, one building, one access switch, one VLAN set | not yet tested |
| kebutuhan khusus kampus; Sec 1.1B, 1.2A | VLAN 71/110/120/150/115/151, DMZ, labs, sea station | not yet tested |
| desain wireless realistis; Sec 1.2A, 1.2B | APs in every building, VLAN 95, WLC interfaces, SSID mapping | not yet tested |

## CHAPTER 2: VLAN DESIGN & IPv4 VLSM ADDRESSING PLAN

### 2.1 Logical & Physical Topology Diagrams

The logical and physical source diagrams are in `02-Architecture/logical-topology.md:23-134` and `02-Architecture/physical-topology.md:54-135`. The screenshots below are the required Packet Tracer captures. No image is fabricated in this document.

[INSERT SCREENSHOT: Packet Tracer logical workspace for Batam, showing Batam-Core-1, Batam-Core-2, Batam-Edge, Batam-ISP, Batam-Access-FTIM to Batam-Access-FBPI, Batam-Access-Rektorat-IT, Batam-Access-Perpustakaan, Batam-Access-Asrama, the VLAN/trunk labels, and the WLC/AP links.]

[INSERT SCREENSHOT: Packet Tracer logical workspace for Tanjungpinang, showing Tanjungpinang-Core-1, Tanjungpinang-Core-2, Tanjungpinang-Edge, Tanjungpinang-ISP, Tanjungpinang-Access-FKP to Tanjungpinang-Access-FKBM, Tanjungpinang-Access-Rektorat-IT, Tanjungpinang-Access-Asrama, Tanjungpinang-Access-Stasiun-Laut, the VLAN/trunk labels, and the Tanjungpinang-WLC/AP links.]

[INSERT SCREENSHOT: Packet Tracer inter-campus overview, showing Batam-ISP G0/2 to Tanjungpinang-ISP G0/1, Tanjungpinang-Edge to Tanjungpinang-ISP, both campuses, and the shared Internet-Simulasi at 198.51.100.10.]

[INSERT SCREENSHOT: Packet Tracer physical workspace for Batam, showing the main building MDF/server room and the faculty, shared-services, library, and dormitory IDFs with device placement and cable paths.]

[INSERT SCREENSHOT: Packet Tracer physical workspace for Tanjungpinang, showing the main building MDF/server room and the faculty, shared-services, dormitory, and sea-station IDFs with device placement and cable paths.]

### 2.2 VLAN Allocation & Trunking Plan

**Policy statements.**

- VLAN 1 is never used for user traffic or management (`01-Requirements/project-requirements.md:315`).
- Inter-switch links are static trunks. DTP is disabled with `switchport nonegotiate`; the CLI uses `switchport mode trunk` on every uplink.
- Only the VLANs active on a switch are allowed on its trunks. Every trunk uses an explicit allowed list (`01-Requirements/project-requirements.md:428`; `03-Addressing/vlan-ip-plan.md:540`).
- The unused native VLAN is 999 on all trunks. The only exception is the WLC trunk on Batam-Access-Rektorat-IT/Tanjungpinang-Access-Rektorat-IT F0/2, which uses native VLAN 99 because the WLC sends management untagged (`01-Requirements/project-requirements.md:427`; `03-Addressing/vlan-ip-plan.md:85`).
- Wi-Fi client VLANs 11, 21, 31, 41, 61, 150, and 151 are only on the WLC-to-core path. They are not access VLANs on ordinary access switches (`01-Requirements/project-requirements.md:319`; `03-Addressing/vlan-ip-plan.md:90`).

| VLAN | VLAN name | Mapped zone | Assigned access ports | Trunking and native policy |
|---:|---|---|---|---|
| 10 | KABEL-FTIM/KABEL-FKP | Z01 | A: Batam-Access-KABEL-FTIM F0/11-19; B: Tanjungpinang-Access-KABEL-FKP F0/11-20 | Allowed on local access trunk; native 999 |
| 20 | KABEL-FTDS/KABEL-FPP | Z01 | A: Batam-Access-KABEL-FTDS F0/11-19; B: Tanjungpinang-Access-KABEL-FPP F0/11-20 | Allowed on local access trunk; native 999 |
| 30 | KABEL-FMPL/KABEL-FAPP | Z01 | A: Batam-Access-KABEL-FMPL F0/11-20; B: Tanjungpinang-Access-KABEL-FAPP F0/11-20 | Allowed on local access trunk; native 999 |
| 40 | KABEL-FBPI/KABEL-FKBM | Z01 | A: Batam-Access-KABEL-FBPI F0/11-20; B: Tanjungpinang-Access-KABEL-FKBM F0/11-20 | Allowed on local access trunk; native 999 |
| 50 | KABEL-ADMINISTRASI | Z05 | A/B: Batam-Access-Rektorat-IT F0/3 | Allowed on Batam-Access-Rektorat-IT trunk; native 999 |
| 60 | KABEL-PERPUSTAKAAN | Z03 | A: Batam-Access-Perpustakaan F0/7-20; B: Tanjungpinang-Access-Rektorat-IT F0/4 | Allowed on local access trunk; native 999 |
| 70 | SERVER-INTERNAL | Z06 | A/B: Batam-Access-Rektorat-IT F0/1, F0/7 | Allowed on Batam-Access-Rektorat-IT trunk; native 999 |
| 80 | WIFI-TAMU | Z08 | No access ports; WLC dynamic interface | WLC trunk only; native 99 on F0/2 |
| 90 | WIFI-STAF | Z09 | No access ports; WLC dynamic interface | WLC trunk only; native 99 on F0/2 |
| 95 | MANAJEMEN-AP | Z10 | A: Batam-Access-FTIM-F4 F0/1-10; Batam-Access-Rektorat-IT F0/5,6,10,11; Batam-Access-Perpustakaan F0/1-6; Batam-Access-Asrama F0/1-6. B: Tanjungpinang-Access-FKP-Tanjungpinang-Access-FKBM F0/1-10; Tanjungpinang-Access-Rektorat-IT F0/5,6,10-17; Tanjungpinang-Access-Asrama F0/1-20; Tanjungpinang-Access-Stasiun-Laut F0/2-3 | Allowed on all access-to-core trunks; native 999 |
| 99 | MANAJEMEN-PERANGKAT | Z11 | Batam-PC-Pengelola-Jaringan on Batam-Access-Rektorat-IT/Tanjungpinang-Access-Rektorat-IT F0/8; management SVIs | Allowed on all access-to-core trunks; native 999; WLC F0/2 native 99 |
| 11, 21, 31, 41 | WIFI_MHS_F1-F4 | Z02 | No access ports; WLC dynamic interfaces | WLC trunk only; native 99 on F0/2 |
| 61 | WIFI-PERPUSTAKAAN | Z04 | No access ports; WLC dynamic interface | WLC trunk only; native 99 on F0/2 |
| 71 | SERVER-DMZ | Z07 | Batam-Access-Rektorat-IT F0/9 | Allowed on Batam-Access-Rektorat-IT trunk; native 999 |
| 110 | LAB-INDUSTRI | Z12 | Batam-Access-FTIM F0/20 | Allowed on Batam-Access-FTIM uplink; native 999 |
| 120 | LAB-SIBER | Z13 | Batam-Access-FTDS F0/20 | Allowed on Batam-Access-FTDS uplink; native 999 |
| 150 | WIFI-ASRAMA / WIFI-ASRAMA-PUTRA | Z14 | No access ports; WLC dynamic interfaces | WLC trunk only; native 99 on F0/2 |
| 151 | WIFI-ASRAMA-PUTRI | Z14 | No access ports; WLC dynamic interface | WLC trunk only; native 99 on F0/2 |
| 115 | STASIUN-LAUT | Z15 | Tanjungpinang-Access-Stasiun-Laut F0/1 sensor; F0/2-3 APs | Allowed on Tanjungpinang-Access-Stasiun-Laut uplink; native 999 |
| 100 | TRANSIT-INTI | Core transit | No access ports | Po1 only; not allowed on access trunks |
| 998 | TIDAK-DIPAKAI | Unused ports | All unused access ports | No user traffic; native 999 on trunks |
| 999 | NATIVE-TRUNK | Trunk native | No access ports | Native VLAN on all trunks except WLC F0/2 native 99 |

### 2.3 Master IPv4 VLSM Addressing Table

**Method.** Usable hosts use `2^(32-prefix) - 2` (a `/24` has 254, a `/23` has 510, a `/22` has 1,022, a `/30` has 2). Year 3 hosts use `ceil(current population × 1.25)`. No subnet is resized, renumbered, or changed. The current-population source is shown in each row. For wired, laboratory, and sea-station rows the current population is a physical lower bound: documented access ports × one device per port. Port security max 1 supports one device per port on endpoint ports; the lab, cyber, and sensor rows have one documented endpoint per port. This is not an actual user count. Rows marked **N/A** are infrastructure or non-user subnets.

#### Batam

| VLAN | Name | Subnet / prefix | Usable hosts | Current population (source) | Year 3 hosts | Headroom | Gateway (HSRP VIP) | DHCP / static exclusions | Status |
|---:|---|---|---:|---|---:|---:|---|---|---|
| 10 | KABEL-FTIM | `10.30.10.0/24` | 254 | 9 ports × 1 device (`04-Implementation/cli-batam.md:1455-1580`) | 12 | 242 | `.1` | DHCP `.21-.254`; reserve `.1-.20` | SUFFICIENT |
| 20 | KABEL-FTDS | `10.30.20.0/24` | 254 | 9 ports × 1 device (`04-Implementation/cli-batam.md:1802-1928`) | 12 | 242 | `.1` | DHCP `.21-.254`; reserve `.1-.20` | SUFFICIENT |
| 30 | KABEL-FMPL | `10.30.30.0/24` | 254 | 10 ports × 1 device (`04-Implementation/packet-tracer-build-map.md:170`) | 13 | 241 | `.1` | DHCP `.21-.254`; reserve `.1-.20` | SUFFICIENT |
| 40 | KABEL-FBPI | `10.30.40.0/24` | 254 | 10 ports × 1 device (`04-Implementation/packet-tracer-build-map.md:180`) | 13 | 241 | `.1` | DHCP `.21-.254`; reserve `.1-.20` | SUFFICIENT |
| 50 | KABEL-ADMINISTRASI | `10.30.50.0/24` | 254 | 1 port × 1 device (`04-Implementation/cli-batam.md:2831-2844`) | 2 | 252 | `.1` | DHCP `.21-.254`; reserve `.1-.20` | SUFFICIENT |
| 60 | KABEL-PERPUSTAKAAN | `10.30.60.0/24` | 254 | 14 ports × 1 device (`04-Implementation/cli-batam.md:3063-3258`) | 18 | 236 | `.1` | DHCP `.21-.254`; reserve `.1-.20` | SUFFICIENT |
| 70 | SERVER-INTERNAL | `10.30.70.0/24` | 254 | n/a (baseline servers) | n/a | n/a | `.1` | Static `.10`, `.12`; no DHCP | N/A |
| 80 | WIFI-TAMU | `10.30.80.0/24` | 254 | 150 (`00-Foundation/02-kapasitas.md:42`) | 188 | 66 | `.1` | DHCP `.21-.254`; reserve `.1-.20` | SUFFICIENT |
| 90 | WIFI-STAF | `10.30.90.0/23` | 510 | 150 (`00-Foundation/02-kapasitas.md:44`) | 188 | 322 | `.1` | DHCP `10.30.90.21-10.30.91.254`; reserve `.1-.20` | SUFFICIENT |
| 95 | MANAJEMEN-AP | `10.30.95.0/24` | 254 | 56 APs (`00-Foundation/04-wireless.md:37`) | 70 | 184 | `.1` | DHCP `.10-.250`; exclude `.1-.9`, `.251-.254` | SUFFICIENT |
| 99 | MANAJEMEN-PERANGKAT | `10.30.99.0/24` | 254 | 11 managed devices (`03-Addressing/vlan-ip-plan.md:361-373`) | 14 | 240 | `.1` | Static `.2-.30`; PT AP static `.101-.107`; client `WIFI-FLAT-VLAN99` `.150-.199`; exclude `.1-.149`, `.200-.254` | SUFFICIENT |
| 11 | WIFI-MAHASISWA-FTIM | `10.30.128.0/22` | 1,022 | 250 (`00-Foundation/02-kapasitas.md:35`) | 313 | 709 | `.1` | DHCP `10.30.128.21-10.30.131.254`; reserve `.1-.20` | SUFFICIENT |
| 21 | WIFI-MAHASISWA-FTDS | `10.30.132.0/22` | 1,022 | 250 (`00-Foundation/02-kapasitas.md:35`) | 313 | 709 | `.1` | DHCP `10.30.132.21-10.30.135.254`; reserve `.1-.20` | SUFFICIENT |
| 31 | WIFI-MAHASISWA-FMPL | `10.30.136.0/22` | 1,022 | 250 (`00-Foundation/02-kapasitas.md:35`) | 313 | 709 | `.1` | DHCP `10.30.136.21-10.30.139.254`; reserve `.1-.20` | SUFFICIENT |
| 41 | WIFI-MAHASISWA-FBPI | `10.30.140.0/22` | 1,022 | 250 (`00-Foundation/02-kapasitas.md:35`) | 313 | 709 | `.1` | DHCP `10.30.140.21-10.30.143.254`; reserve `.1-.20` | SUFFICIENT |
| 61 | WIFI-PERPUSTAKAAN | `10.30.144.0/22` | 1,022 | 250 (`00-Foundation/02-kapasitas.md:37`) | 313 | 709 | `.1` | DHCP `10.30.144.21-10.30.147.254`; reserve `.1-.20` | SUFFICIENT |
| 71 | SERVER-DMZ | `10.30.71.0/24` | 254 | n/a (one SERVER-DMZ server) | n/a | n/a | `.1` | DHCP `.21-.254`; Batam-Server-Portal-Riset-SERVER-DMZ `.10` static | N/A |
| 110 | LAB-INDUSTRI | `10.30.110.0/24` | 254 | 1 port × 1 device (`04-Implementation/cli-batam.md:1583-1591`) | 2 | 252 | `.1` | Static `.10-.200`; no DHCP | SUFFICIENT |
| 120 | LAB-SIBER | `10.30.120.0/24` | 254 | 1 port × 1 device (`04-Implementation/cli-batam.md:1930-1939`) | 2 | 252 | `.1` | DHCP `.21-.254`; reserve `.1-.20` | SUFFICIENT |
| 150 | WIFI-ASRAMA | `10.30.148.0/23` | 510 | 150 (`00-Foundation/02-kapasitas.md:39`) | 188 | 322 | `.1` | DHCP `10.30.148.21-10.30.149.254`; reserve `.1-.20` | SUFFICIENT |
| 100 | TRANSIT-INTI | `10.30.100.8/30` | 2 | n/a (routed transit) | n/a | n/a | none | No DHCP; `.9` and `.10` are core addresses | N/A |
| 998 | TIDAK-DIPAKAI | No user subnet | 0 | n/a (unused ports) | n/a | n/a | none | No DHCP | N/A |
| 999 | NATIVE-TRUNK | No user subnet | 0 | n/a (native VLAN) | n/a | n/a | none | No DHCP | N/A |

#### Tanjungpinang

| VLAN | Name | Subnet / prefix | Usable hosts | Current population (source) | Year 3 hosts | Headroom | Gateway (HSRP VIP) | DHCP / static exclusions | Status |
|---:|---|---|---:|---|---:|---:|---|---|---|
| 10 | KABEL-FKP | `10.31.10.0/24` | 254 | 10 ports × 1 device (`04-Implementation/cli-tanjungpinang.md:1400-1535`) | 13 | 241 | `.1` | DHCP `.21-.254`; reserve `.1-.20` | SUFFICIENT |
| 20 | KABEL-FPP | `10.31.20.0/24` | 254 | 10 ports × 1 device (`04-Implementation/cli-tanjungpinang.md:1802-1900`) | 13 | 241 | `.1` | DHCP `.21-.254`; reserve `.1-.20` | SUFFICIENT |
| 30 | KABEL-FAPP | `10.31.30.0/24` | 254 | 10 ports × 1 device (`04-Implementation/cli-tanjungpinang.md:2170-2259`) | 13 | 241 | `.1` | DHCP `.21-.254`; reserve `.1-.20` | SUFFICIENT |
| 40 | KABEL-FKBM | `10.31.40.0/24` | 254 | 10 ports × 1 device (`04-Implementation/cli-tanjungpinang.md:2515-2607`) | 13 | 241 | `.1` | DHCP `.21-.254`; reserve `.1-.20` | SUFFICIENT |
| 50 | KABEL-ADMINISTRASI | `10.31.50.0/24` | 254 | 1 port × 1 device (`04-Implementation/cli-tanjungpinang.md:2834-2846`) | 2 | 252 | `.1` | DHCP `.21-.254`; reserve `.1-.20` | SUFFICIENT |
| 60 | KABEL-PERPUSTAKAAN | `10.31.60.0/24` | 254 | 1 port × 1 device (`04-Implementation/cli-tanjungpinang.md:2848-2860`) | 2 | 252 | `.1` | DHCP `.21-.254`; reserve `.1-.20` | SUFFICIENT |
| 70 | SERVER-INTERNAL | `10.31.70.0/24` | 254 | n/a (baseline servers) | n/a | n/a | `.1` | Static `.10`, `.12`; no DHCP | N/A |
| 80 | WIFI-TAMU | `10.31.80.0/23` | 510 | 250 (`00-Foundation/02-kapasitas.md:43`) | 313 | 197 | `.1` | DHCP `10.31.80.21-10.31.81.254`; reserve `.1-.20` | SUFFICIENT |
| 90 | WIFI-STAF | `10.31.90.0/23` | 510 | 120 (`00-Foundation/02-kapasitas.md:45`) | 150 | 360 | `.1` | DHCP `10.31.90.21-10.31.91.254`; reserve `.1-.20` | SUFFICIENT |
| 95 | MANAJEMEN-AP | `10.31.95.0/24` | 254 | 72 APs (`00-Foundation/04-wireless.md:37`) | 90 | 164 | `.1` | DHCP `.10-.250`; exclude `.1-.9`, `.251-.254` | SUFFICIENT |
| 99 | MANAJEMEN-PERANGKAT | `10.31.99.0/24` | 254 | 11 managed devices (`03-Addressing/vlan-ip-plan.md:379-391`) | 14 | 240 | `.1` | Static `.2-.30`; PT AP static `.101-.108`; client `WIFI-FLAT-VLAN99` `.150-.199`; exclude `.1-.149`, `.200-.254` | SUFFICIENT |
| 11 | WIFI-MAHASISWA-FTIM | `10.31.128.0/22` | 1,022 | 250 (`00-Foundation/02-kapasitas.md:36`) | 313 | 709 | `.1` | DHCP `10.31.128.21-10.31.131.254`; reserve `.1-.20` | SUFFICIENT |
| 21 | WIFI-MAHASISWA-FTDS | `10.31.132.0/22` | 1,022 | 250 (`00-Foundation/02-kapasitas.md:36`) | 313 | 709 | `.1` | DHCP `10.31.132.21-10.31.135.254`; reserve `.1-.20` | SUFFICIENT |
| 31 | WIFI-MAHASISWA-FMPL | `10.31.136.0/22` | 1,022 | 250 (`00-Foundation/02-kapasitas.md:36`) | 313 | 709 | `.1` | DHCP `10.31.136.21-10.31.139.254`; reserve `.1-.20` | SUFFICIENT |
| 41 | WIFI-MAHASISWA-FBPI | `10.31.140.0/22` | 1,022 | 250 (`00-Foundation/02-kapasitas.md:36`) | 313 | 709 | `.1` | DHCP `10.31.140.21-10.31.143.254`; reserve `.1-.20` | SUFFICIENT |
| 61 | WIFI-PERPUSTAKAAN | `10.31.144.0/23` | 510 | 100 (`00-Foundation/02-kapasitas.md:38`) | 125 | 385 | `.1` | DHCP `10.31.144.21-10.31.145.254`; reserve `.1-.20` | SUFFICIENT |
| 115 | STASIUN-LAUT | `10.31.115.0/24` | 254 | 1 sensor port × 1 device (`04-Implementation/cli-tanjungpinang.md:3319-3327`) | 2 | 252 | `.1` | DHCP `.21-.254`; reserve `.1-.20` | SUFFICIENT |
| 150 | WIFI-ASRAMA-PUTRA | `10.31.148.0/22` | 1,022 | 200 (`00-Foundation/02-kapasitas.md:40`) | 250 | 772 | `.1` | DHCP `10.31.148.21-10.31.151.254`; reserve `.1-.20` | SUFFICIENT |
| 151 | WIFI-ASRAMA-PUTRI | `10.31.152.0/22` | 1,022 | 200 (`00-Foundation/02-kapasitas.md:41`) | 250 | 772 | `.1` | DHCP `10.31.152.21-10.31.155.254`; reserve `.1-.20` | SUFFICIENT |
| 100 | TRANSIT-INTI | `10.31.100.8/30` | 2 | n/a (routed transit) | n/a | n/a | none | No DHCP; `.9` and `.10` are core addresses | N/A |
| 998 | TIDAK-DIPAKAI | No user subnet | 0 | n/a (unused ports) | n/a | n/a | none | No DHCP | N/A |
| 999 | NATIVE-TRUNK | No user subnet | 0 | n/a (native VLAN) | n/a | n/a | none | No DHCP | N/A |

**Headroom finding.** All 36 assessed segments fit under the +25% assumption. No subnet is **INSUFFICIENT**. VLAN 80 on Batam has the smallest headroom: 254 usable - 188 Year 3 = **66 addresses**. The unused-address percentage across the 36 assessed rows is **74.62%** (14,083 unused of 18,872 usable addresses). Batam is 74.37%; Tanjungpinang is 74.85%.

**Sizing rationale.** Wired and service VLANs use a uniform `/24`; Wi-Fi VLANs use `/22` or `/23` because each building carries the documented 250-user load; VLAN 100 is a `/30` transit. The HSRP VIP is always `.1`, with `.2` and `.3` on the two cores. The wired populations are small physical port counts, so their `/24` subnets have large headroom: VLAN 10 and 20 have 242 addresses free each, VLAN 30 and 40 have 241, VLAN 50 and 110 have 252, VLAN 60 has 236, and VLAN 120 has 252. The real address pressure is on the Wi-Fi VLANs, not the wired VLANs. The 74.62% overall unused figure is intentional room for the 3-year forecast and the 70% peak-utilization target; no subnet is resized or renumbered.

**Routed point-to-point and external links.**

| Link | Subnet | Endpoint A | Endpoint B | Gateway / HSRP |
|---|---|---|---|---|
| Batam-Core-1 F0/24 - Batam-Edge G0/0 | `10.30.100.0/30` | `10.30.100.1` | `10.30.100.2` | none |
| Batam-Core-2 F0/24 - Batam-Edge G0/1 | `10.30.100.4/30` | `10.30.100.5` | `10.30.100.6` | none |
| Batam-Core-1 SVI 100 - Batam-Core-2 SVI 100 over Po1 | `10.30.100.8/30` | `10.30.100.9` | `10.30.100.10` | none |
| Tanjungpinang-Core-1 F0/24 - Tanjungpinang-Edge G0/0 | `10.31.100.0/30` | `10.31.100.1` | `10.31.100.2` | none |
| Tanjungpinang-Core-2 F0/24 - Tanjungpinang-Edge G0/1 | `10.31.100.4/30` | `10.31.100.5` | `10.31.100.6` | none |
| Tanjungpinang-Core-1 SVI 100 - Tanjungpinang-Core-2 SVI 100 over Po1 | `10.31.100.8/30` | `10.31.100.9` | `10.31.100.10` | none |
| Batam-Edge G0/2 - Batam-ISP G0/0 | `203.0.113.0/30` | `203.0.113.2` | `203.0.113.1` | none |
| Tanjungpinang-Edge G0/2 - Tanjungpinang-ISP G0/0 | `203.0.113.4/30` | `203.0.113.6` | `203.0.113.5` | none |
| Batam-ISP G0/2 - Tanjungpinang-ISP G0/1 | `203.0.113.8/30` | `203.0.113.9` | `203.0.113.10` | none |
| Batam-ISP G0/1 - Internet-Simulasi | `198.51.100.0/24` | `198.51.100.1` | `198.51.100.10` | none |

The source for the routed links is `03-Addressing/vlan-ip-plan.md:331-342`; the VLAN 100 transit rule is in `01-Requirements/project-requirements.md:226,317`.

**HSRP rule.** Every routed user/service VLAN uses `.1` as the HSRP VIP, `.2` on the first core, and `.3` on the second core (`03-Addressing/vlan-ip-plan.md:151-170`). VLAN 100 has no HSRP VIP (`03-Addressing/vlan-ip-plan.md:170`). The active-core split is the logical-topology table at `02-Architecture/logical-topology.md:140-148`.

## Scope notes

**IPv6 outside the IPv4 baseline.** IPv6 is not part of the chapter tables. The project documents include IPv6 SLAAC on VLAN 10-60, the `ACL-IPV6-KLIEN-MASUK` ACL, and the dual-stack SDM profile (`01-Requirements/project-requirements.md:240,254,343-365`; `03-Addressing/ipv6-plan.md`; `04-Implementation/cli-batam.md:597-653`). These are additional controls outside the IPv4-only baseline. They are not counted in the zone, VLAN, VLSM, or traceability tables.

**Reserved expansion.** Batam-Server-Operasional (`10.30.70.13` / `10.31.70.13`), dedicated DNS-SRV (`.11`), and Batam-Access-Rektorat-IT-2 are not baseline components. They remain expansion notes in `02-Architecture/physical-topology.md:251-259` and are excluded from the hardware, zone, and VLAN tables.

**Design assumptions.** The operating hours, SLA targets, growth rate, and organization-wide planning figures are design assumptions from the project review, not the institution's actual data. The baseline design date remains 5 December 2026; this document is dated 6 December 2026.

**Evidence boundary.** The only current read-back evidence is for Batam-Access-FTIM: `A-Batam-Access-FTIM-verify-20261206-show-running-config.txt`, `...show-vlan-brief.txt`, `...show-interfaces-trunk.txt`, `...show-port-security.txt`, and `...show-ip-dhcp-snooping.txt` (`_opencode-build/evidence/INDEX.md:77-86`). The Batam-Core-1 files are superseded and are not current proof (`_opencode-build/evidence/INDEX.md:51-66`). Every other operational-proof cell says "not yet tested."

**Live syntax findings (PT 9.0.1).** The DMZ static NAT must use the explicit global address `203.0.113.2`; the `interface` form is rejected. The explicit form is accepted and appears in `show ip nat translations`; end-to-end HTTPS from Internet-Simulasi is verified live in PT 9.0.1 (DMZ portal page returned). The `interface` form remains rejected. `errdisable recovery` is rejected on the 2960-24TT, so err-disabled ports are recovered manually (limitasi errdisable recovery ditolak). The live baseline shows `Po1(SU)` with members `P` using LACP (`channel-group 1 mode active`); `show lacp neighbor` is rejected by PT 9.0.1, so verification uses `show etherchannel summary` (limitasi show lacp neighbor ditolak PT).

**CBT host.** Batam-Server-Web-Portal (`10.30.70.12` / `10.31.70.12`) is the portal and CBT exam host. No separate CBT server exists in the documents.

**Open items.** Known deviations and documented exceptions, the VLAN 70 server-farm finding, the troubleshooting static/default route plan, and the evidence gap are tracked in `_opencode-build/DRAFT-OPEN-ITEMS.md`. The default decisions are recorded in `_opencode-build/DECISIONS-DEFAULTED.md`.

## Appendix A: Concept Narratives

These narratives explain the concepts behind konsep switching, konsep keamanan LAN, and konsep routing, and record the FLT-02 plan for troubleshooting static/default route. They are conceptual descriptions of the project's actual design. They do not claim tested behavior.

### A.1 MAC Learning and Frame Forwarding (konsep switching)

An access switch learns a source MAC address when a frame arrives on a port, and stores the MAC-to-port mapping in its MAC address table for that VLAN. A known unicast frame is forwarded only to the port associated with the destination MAC. An unknown unicast, broadcast, or multicast frame is flooded within the VLAN. Each switch port is its own collision domain; each VLAN is a broadcast domain. On this project, the 2960-24TT access switches place endpoint ports in their access VLAN and use 802.1Q trunks toward the two cores. `show mac address-table` is the planned verification command for ARC-03, but the test is not yet run. The concept is documented here; no frame-forwarding result is claimed.

### A.2 LAN Security Threats and Controls (konsep keamanan LAN)

The project separates four threats:

- **MAC flooding.** A flood can fill the MAC table and force unknown-unicast flooding. The access switches use port security with sticky MAC addresses, maximum 1, and violation shutdown on endpoint ports (`04-Implementation/cli-batam.md:1458-1461` and the equivalent B blocks).
- **VLAN hopping.** Access ports are explicitly access ports, not dynamic trunks; DTP is disabled with `switchport nonegotiate`; native VLAN 999 is used on trunks and the WLC trunk is the documented native-99 exception. These controls reduce trunk-negotiation and native-VLAN abuse paths (`01-Requirements/project-requirements.md:427-429`; CLI trunk blocks).
- **DHCP spoofing and starvation.** DHCP snooping is enabled on the access switches, uplinks are trusted, and endpoint ports use a rate limit. `no ip dhcp snooping information option` is configured (`04-Implementation/cli-batam.md:1325-1327,1349,1358,1464`).
- **ARP spoofing.** Dynamic ARP Inspection and IP Source Guard are not part of the supported Packet Tracer baseline; the project records this as a limitation rather than claiming the control (`02-Architecture/network-architecture.md:658`). VLAN separation and the inter-VLAN ACLs limit the blast radius.

The inter-VLAN policy matrix is the other half of the rationale: client VLANs do not initiate general TCP/UDP to other client VLANs, and the ACLs are applied inbound on each client SVI on both cores (`01-Requirements/project-requirements.md:432-443`).

### A.3 Routing and Path Selection (konsep routing)

The core switches route between VLANs using their SVIs. A router chooses the longest matching prefix first; if two routes have the same prefix, the lower administrative distance wins. A static route points to a next hop, and the next hop must be reachable through a connected or resolved route. The default route is the least-specific route and is used only when no longer prefix matches. The floating static route has a higher administrative distance than the primary route, so it is installed only when the primary route disappears. HSRP supplies the virtual gateway `.1`; the physical SVI addresses are `.2` and `.3`. VLAN 100 carries the floating-default next hop between the cores, and the routed F0/24 links carry traffic to Batam-Edge. These are design rules; `show ip route` and failover behavior are not yet tested.

### A.4 FLT-02 Plan: Routing Fault (troubleshooting static/default route)

**Status: planned, evidence pending.**

1. **Fault injection.** On a lab copy, remove or misconfigure one static route on a core or edge router, or change a next hop to an unreachable address. The exact device and route will be recorded before injection.
2. **Isolation.** Capture `show ip route`, `show ip interface brief`, and a ping/traceroute from the affected client. Compare the expected next hop with the installed route.
3. **Correction.** Restore the correct static route or next hop, then confirm the route table entry and the forwarding path.
4. **Verification.** Repeat the client ping/traceroute, confirm the intended path, and save the before/after evidence. Do not claim the fault has been demonstrated until that evidence exists.

The tutorial is available at `06-Troubleshooting/fault-02-routing.md`; evidence has not been collected.
