# 3TIMA Campus Network — Project Requirements

| Document Information | Value |
|---|---|
| Project | SRWE Final Project — Class A |
| Scenario | 3TIMA Campus Network |
| Course | Switching, Routing, and Wireless Essentials (SRWE) v7.0 |
| Lecturer | Pak Jhonny |
| Document Type | Project Requirements Specification |
| Version | 1.3 |
| Date | 24 November 2026 |
| Status | Approved Project Baseline v1.3 — incorporates Design Improvement Pack v1.1; IPv6 client addressing by SLAAC on VLAN 10 and VLAN 20 (limitation V5), planned extension to VLAN 30, 40, 50 and 60; wireless on Cisco WLC 3504 and 3702i APs; subject to Packet Tracer validation |
| Supersedes | Version 1.2 (23 November 2026) |

## Revision History

| Version | Date | Summary of Changes |
|---|---|---|
| 1.0 | 18 November 2026 | Approved project baseline. |
| 1.1 | 19 November 2026 | Incorporated Design Improvement Pack v1.1 (CHG-01 to CHG-16): DNS and HTTPS portal; external web server and NAT/PAT; transit VLAN 100; EDGE-R1 per-group return routes; LAP-PT and WLC trunk; DHCP exclusion methods; inter-VLAN policy matrix; PC-MGMT and SSH VTY restriction; Layer 2 hardening; IPv6 ACL parity; SPOF register; expansion slots; optional FLT-06. Added FR-17 to FR-23. |
| 1.2 | 23 November 2026 | IPv6 client addressing by SLAAC on VLAN 10 and VLAN 20 (DHCPv6 recorded as limitation V5); SDM template `dual-ipv4-and-ipv6` on the Core switches; IPv6 first-hop dependency recorded. Updates FR-08 and related sections. |
| 1.3 | 24 November 2026 | Wireless platform changed from WLC-PT and LAP-PT to Cisco WLC 3504 and Cisco 3702i Aironet Lightweight APs (limitation V18): WLC trunk native VLAN 99 (V19), AP discovery by DHCP option 150 (V20). SLAAC extended as a planned (not yet applied) scope item to VLAN 30, 40, 50 and 60, with IPv6 ACL parity (FR-22) extended to match now that V13 is validated. IPv6 SPOF note and wireless SPOF note updated. Updates FR-07, FR-08, FR-12, FR-13, FR-22 and sections 4.1, 5.2, 7.3, 9, 10, 12, 16, 17. Wireless limitations are numbered V18–V20 so they do not clash with validation items V14–V17 in `logical-topology.md`. |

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

The project designs and simulates a university campus network serving:

- Four faculties.
- Administration.
- Library.
- IT and network management.
- Campus servers.
- Corporate wireless users.
- Guest wireless users.
- An external network/Internet simulation.

The network must provide segmentation, inter-VLAN communication, IPv4 and IPv6 services, routing, redundancy, secure wired and wireless access, and documented troubleshooting and recovery.

The campus also provides a DNS service and an HTTPS-only campus portal. A simulated ISP LAN and external web server provide a realistic external test destination. NAT/PAT on EDGE-R1 prevents private campus addresses from leaking to the simulated ISP.

The implementation and verification environment is Cisco Packet Tracer. Device models, interface availability, and feature support must be confirmed before implementation is finalized.

## 3. Project Objectives

1. Design a structured campus network for four faculties and shared services.
2. Segment users and services using VLANs.
3. Implement hierarchical IPv4 and IPv6 addressing.
4. Implement Layer 2 switching, trunking, loop prevention, and link aggregation.
5. Provide Layer 3 inter-VLAN routing.
6. Provide first-hop gateway redundancy.
7. Implement centralized DHCPv4 and IPv6 addressing using SLAAC (DHCPv6 recorded as limitation V5).
8. Implement campus-to-external-network routing.
9. Configure secure corporate and guest wireless access.
10. Apply Layer 2 and access-layer security controls.
11. Verify normal operation and redundant-path behavior.
12. Diagnose and recover from at least five intentionally introduced network faults.
13. Produce reproducible technical documentation and evidence.
14. Provide DNS resolution and an HTTPS-only campus portal.
15. Simulate an external network with a test destination and NAT/PAT.
16. Provide a redundant external return path aligned with HSRP groups.
17. Apply and verify an inter-VLAN access policy matrix.
18. Restrict management access to an authorized management host using SSH.
19. Document single points of failure and reserved expansion capacity.

## 4. Project Scope

### 4.1 In Scope

- Device initialization and secure management.
- Layer 2 switching and MAC address learning.
- VLAN creation, access-port assignment, and trunk configuration.
- Inter-VLAN routing using Layer 3 SVIs.
- Rapid PVST+ where supported.
- LACP or PAgP EtherChannel.
- Centralized DHCPv4 and DHCP relay.
- IPv6 addressing using SLAAC on VLAN 10 and VLAN 20; planned extension to VLAN 30, 40, 50 and 60; DHCPv6 recorded as limitation V5.
- HSRP or another supported FHRP.
- IPv4 static, default, and floating static routing.
- WLAN architecture and secured SSID configuration.
- Corporate and guest client VLAN separation.
- Supported Layer 2 security and access-port hardening.
- Guest network access restrictions.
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

- A physically separate branch campus.
- Dual-ISP production-grade architecture.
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

The project uses a **Collapsed-Core / Two-Tier Campus Architecture** with two Layer 3 Core switches and a dedicated Access layer.

Core responsibilities include Layer 3 switching, SVI gateways, inter-VLAN routing, HSRP, and core aggregation.

Access switches provide endpoint connectivity, VLAN assignment, and redundant uplinks to the two Core switches.

### 5.2 Device Inventory Baseline

| Device | Layer / Role | Primary Responsibility |
|---|---|---|
| CORE-SW1 | Layer 3 Core | Inter-VLAN routing, SVI, HSRP, STP |
| CORE-SW2 | Layer 3 Core | Redundant routing, SVI, HSRP, STP, IOS DHCP pool for APs |
| ACC-F1 | Layer 2 Access | Faculty A connectivity |
| ACC-F2 | Layer 2 Access | Faculty B connectivity |
| ACC-F3 | Layer 2 Access | Faculty C connectivity |
| ACC-F4 | Layer 2 Access | Faculty D connectivity |
| ACC-SHARED | Layer 2 Access | Administration, Library, Server Farm, WLAN, management |
| EDGE-R1 | Edge Router | Campus external routing, NAT/PAT |
| ISP-R1 | ISP Simulation | Simulated external network, ISP-side LAN |
| DHCP-DNS-SRV | Campus Services | DHCPv4 and DNS |
| WEB-SRV | Campus Services | HTTPS campus portal |
| INET-SRV | External Services | Simulated Internet web server (external test destination) |
| WLC | WLAN Management | Cisco WLC 3504 (`WLC-3TIMA`, `10.30.99.20`): web GUI wireless LAN management (trunk port to ACC-SHARED) |
| AP-1, AP-2 | Wireless Access | Cisco 3702i Aironet Lightweight APs managed by the WLC |
| PC-MGMT | Management Endpoint | Authorized management host (SSH source) |
| PCs/Laptops | Endpoints | Wired and wireless testing |

The five access switches are the approved baseline. A separate Guest Access switch is not included.

Guest clients use VLAN 80 through the shared access and wireless infrastructure.

Expansion slots are reserved (addresses, ports, device names) for OPS-SRV (AAA/Syslog/NTP), AP-3, additional PCs, and a second shared access switch. These are not part of the current build and must not require renumbering when added.

Exact device models, interface counts, port assignments, and feature support must be documented after Packet Tracer validation.

### 5.3 Redundancy and Link Design Rules

1. CORE-SW1 and CORE-SW2 are interconnected using an LACP EtherChannel or another supported negotiated EtherChannel protocol.
2. The Core-to-Core Port-Channel operates as a Layer 2 trunk in the baseline design.
3. Each of the five access switches has separate trunk uplinks to CORE-SW1 and CORE-SW2.
4. Access uplinks to two independent Core switches must not be combined into one ordinary EtherChannel.
5. Rapid PVST+ manages redundant Layer 2 paths and prevents switching loops where supported.
6. HSRP provides virtual default gateways where supported.
7. STP root placement and HSRP active-gateway placement should be aligned for the same VLAN groups where practical.
8. External routing must document forward and return paths. Redundancy must be demonstrated, not assumed.
9. Transit VLAN 100 is carried only on the Core-to-Core Port-Channel and is not allowed on any access trunk.
10. The Core-to-Edge links are routed links in `10.30.100.0/30` and `10.30.100.4/30`.

## 6. Functional Requirements

| ID | Module Area | Functional Requirement |
|---|---|---|
| FR-01 | Basic Device Configuration | Configure hostnames, secure local access, management addressing, interface descriptions, configuration saving, and secure remote management where supported. Restrict VTY access to SSH v2 and to the authorized management source `10.30.99.30` using a standard ACL and `access-class`. |
| FR-02 | Switching Concepts | Demonstrate MAC learning and frame forwarding; explain collision and broadcast domains. |
| FR-03 | VLANs | Create and use multiple VLANs, access ports, trunks, native VLAN, and dedicated management VLAN. Do not use VLAN 1 as a user VLAN. Add VLAN 100 as a routed transit VLAN carried only on the Core-to-Core Port-Channel. |
| FR-04 | Inter-VLAN Routing | Implement inter-VLAN routing using Layer 3 SVIs or another justified supported method. |
| FR-05 | STP | Use redundant Layer 2 links; identify root bridge and port roles; verify the spanning-tree topology. Use Rapid PVST+ where supported. |
| FR-06 | EtherChannel | Configure at least one LACP or PAgP EtherChannel, verify the Port-Channel, and demonstrate member-link failure behavior. The Core-to-Core Port-Channel carries VLAN 100. |
| FR-07 | DHCPv4 | Configure DHCPv4 server functionality, exclusions, pools, gateway information, verification, and DHCP relay using `ip helper-address` where required. Demonstrate exclusions with the Server-PT Start-IP method and with IOS `ip dhcp excluded-address` on CORE-SW2 (pool `MGMT_AP`, which also carries DHCP option 150 so the 3702i APs find the WLC). |
| FR-08 | SLAAC and DHCPv6 | Implement IPv6 addressing; demonstrate SLAAC on VLAN 10 and VLAN 20 (mandatory demonstration); extend the same SLAAC method to VLAN 30, 40, 50 and 60 as a planned scope item; verify client addressing and Router Advertisement behavior. A local DHCPv6 pool is not accepted on CORE-SW2, so DHCPv6 is not demonstrated and is recorded as limitation V5. Set SDM template `dual-ipv4-and-ipv6` on both cores. |
| FR-09 | FHRP | Provide first-hop gateway redundancy using HSRP or another supported FHRP; verify active/standby behavior and gateway continuity. Align EDGE-R1 return routes with HSRP active groups and provide a floating backup per group. |
| FR-10 | LAN Security Concepts | Address MAC flooding, VLAN hopping, DHCP spoofing/starvation, and ARP spoofing in the design rationale. Include the inter-VLAN policy matrix rationale. |
| FR-11 | Switch Security | Implement port security and secure unused ports. Add PortFast, BPDU Guard, Root Guard, DTP disable, and DHCP snooping where supported. Add DAI or IPSG where supported; record unsupported features as limitations. |
| FR-12 | WLAN Concepts | Document AP/WLC roles, SSID design, channel considerations, WLAN threats, and security selection. Use Cisco 3702i lightweight access points and a Cisco WLC 3504 on a trunk port (native VLAN 99, allowed 80, 90 and 99). |
| FR-13 | WLAN Configuration | Implement at least one secured WLAN and verify client association and connectivity. Verify AP join (DHCP option 150), WLC trunk tagging, WLC web GUI access from PC-MGMT, and SSID-to-VLAN mapping. |
| FR-14 | Routing Concepts | Explain path determination, routing-table entries, longest-prefix match, next hop, and packet forwarding. |
| FR-15 | Static Routing | Use IPv4 static routes, a default route, and a floating static route for backup where the topology supports it. Use transit VLAN 100 for the floating default between cores. Document the TTL-expiry loop behavior if both Core-to-Edge links fail. |
| FR-16 | Troubleshooting Static/Default Routes | Include an intentionally introduced routing fault and demonstrate isolation, correction, and verification. Optionally add a services/ACL fault (FLT-06). |
| FR-17 | DNS Service | Provide a DNS service on `DHCP-DNS-SRV` (`10.30.70.10`). Configure A and CNAME records for the campus portal, the DNS server, and the external test server. Verify name resolution from wired and wireless clients. |
| FR-18 | HTTPS Campus Portal | Deploy `WEB-SRV` (`10.30.70.12`) with HTTP disabled and HTTPS enabled. Serve a campus portal page. Verify HTTPS access by name and by IP, and verify that HTTP fails. Document that Packet Tracer HTTPS is simulated without certificates or cipher negotiation. |
| FR-19 | External Network Simulation and NAT/PAT | Deploy `INET-SRV` (`198.51.100.10`) behind ISP-R1. Configure PAT on EDGE-R1 with inside interfaces G0/0 and G0/1 and outside interface G0/2. Verify campus-to-Internet access through PAT and collect `show ip nat translations` evidence. |
| FR-20 | Inter-VLAN Access Policy Matrix | Define and enforce an inter-VLAN access policy matrix. Apply identical ACLs inbound on each client SVI on both cores. Permit DHCP, DNS, HTTPS, and diagnostic ICMP as specified; deny other inter-client traffic; permit Internet access. Verify policy behavior from each client VLAN. |
| FR-21 | Management Plane Access Control | Deploy `PC-MGMT` (`10.30.99.30`) as the authorized management source. Restrict VTY access with a standard ACL and `access-class`. Use SSH v2 only. The policy matrix denies VLAN 99 from all other VLANs. |
| FR-22 | IPv6 Security Parity | Apply IPv6 ACLs that mirror the IPv4 policy intent on IPv6-enabled VLANs (10 and 20, and 30, 40, 50 and 60 once applied). Permit ICMPv6 and DHCPv6 only; deny other IPv6 traffic. Record any platform limitation. `ipv6 traffic-filter` is accepted on both cores after the SDM change (V13 validated for VLAN 10 and VLAN 20). |
| FR-23 | SPOF Register and Expansion Slots | Document single points of failure and their mitigations or accepted risk. Document reserved expansion slots (addresses, ports, device names) so additional inventory can be added without renumbering. |

All 16 module areas must be mapped to implementation or documented evidence, with verification appropriate to the requirement.

**Mapping to Design Improvement Pack v1.1**

| New FR | Change Pack Reference |
|---|---|
| FR-17 | CHG-01 (DNS part) |
| FR-18 | CHG-01 (HTTPS part), AR-16 |
| FR-19 | CHG-02, CHG-03, AR-18 |
| FR-20 | CHG-08, AR-17 |
| FR-21 | CHG-09, AR-09, AR-19 |
| FR-22 | CHG-11, SRWE-10 |
| FR-23 | CHG-12, CHG-16, AR-21, AR-22 |

## 7. VLAN and Addressing Requirements

### 7.1 IPv4 VLAN Baseline

Campus IPv4 supernet: `10.30.0.0/16`.

| VLAN ID | VLAN Name | IPv4 Subnet | Intended Use |
|---:|---|---|---|
| 10 | FACULTY_A | 10.30.10.0/24 | Faculty A |
| 20 | FACULTY_B | 10.30.20.0/24 | Faculty B |
| 30 | FACULTY_C | 10.30.30.0/24 | Faculty C |
| 40 | FACULTY_D | 10.30.40.0/24 | Faculty D |
| 50 | ADMIN | 10.30.50.0/24 | Administration |
| 60 | LIBRARY | 10.30.60.0/24 | Library |
| 70 | SERVER_FARM | 10.30.70.0/24 | Campus servers |
| 80 | GUEST | 10.30.80.0/24 | Guest wireless clients |
| 90 | WLAN_CORP | 10.30.90.0/24 | Corporate wireless clients |
| 99 | MANAGEMENT | 10.30.99.0/24 | Network and WLAN management |
| 100 | CORE_TRANSIT | 10.30.100.8/30 | Core-to-Core floating-default transit (no hosts) |
| 998 | PARKING | No user subnet | Unused switch ports |
| 999 | NATIVE | No user subnet | Native VLAN on trunks |

VLAN 1 must not be used as a user VLAN or management VLAN.

VLAN 100 is carried only on the Core-to-Core Port-Channel (Po1). It is not allowed on any access trunk.

### 7.2 IPv4 Address Assignment Requirements

- Every routed VLAN must have a unique, non-overlapping IPv4 subnet.
- HSRP virtual IP is the default gateway where HSRP is implemented.
- Core SVI addresses must be unique and documented.
- Infrastructure devices and servers use documented static addresses or reservations.
- DHCP pools exclude gateway and infrastructure addresses.
- DHCP clients receive the correct subnet mask, gateway, and DNS configuration where a DNS service is provided.
- The complete address assignment is documented in `vlan-ip-plan.md` (v1.4).
- Routed links:
  - CORE-SW1 F0/24 ↔ EDGE-R1 G0/0: `10.30.100.0/30` (`.1` / `.2`).
  - CORE-SW2 F0/24 ↔ EDGE-R1 G0/1: `10.30.100.4/30` (`.5` / `.6`).
  - CORE-SW1 ↔ CORE-SW2 (VLAN 100 over Po1): `10.30.100.8/30` (`.9` / `.10`).
  - EDGE-R1 G0/2 ↔ ISP-R1 G0/0: `203.0.113.0/30` (ISP `.1`, EDGE `.2`).
  - ISP-R1 G0/1 ↔ INET-SRV: `198.51.100.0/24` (ISP `.1`, INET-SRV `.10`).
- `203.0.113.0/24` and `198.51.100.0/24` are documentation ranges (RFC 5737) outside the campus supernet.

### 7.3 IPv6 Addressing Requirements

Campus IPv6 documentation prefix: `2001:db8:3000::/48`.

Each routed IPv6 VLAN uses a `/64` prefix.

Mandatory IPv6 demonstrations:

- SLAAC operation on VLAN 10 and VLAN 20.

Planned extension (not yet applied): the same SLAAC method on VLAN 30, 40, 50 and 60. These VLANs count as implemented only after a client obtains a SLAAC address and the result is evidenced.

Other mandatory demonstrations:

- IPv6 gateway and Router Advertisement behavior.
- IPv6 routing and endpoint connectivity where required by the topology.

The IPv6 plan specifies per-VLAN prefixes, interface addresses, designated Router Advertisement sender per VLAN, and SLAAC segments. DHCPv6 is not used (limitation V5).

IPv6 does not use HSRP. The designated Router Advertisement sender for each VLAN is its HSRP Active core: VLAN 10, 30 and 50 depend on CORE-SW1, and VLAN 20, 40 and 60 depend on CORE-SW2. There is no IPv6 failover, and this is recorded in the SPOF register.

IPv6 ACLs must mirror the IPv4 policy intent on VLAN 10 and VLAN 20, and on VLAN 30, 40, 50 and 60 once applied (see FR-22). Permit ICMPv6 and DHCPv6 only; deny other IPv6 traffic. Record any platform limitation.

The `2001:db8::/32` prefix is reserved for documentation and simulation, not public production addressing.

## 8. Routing and Gateway Requirements

1. Inter-VLAN routing is performed by the Layer 3 Core switches using SVIs.
2. HSRP virtual addresses provide client default gateways where supported.
3. Core-to-Edge connectivity uses routed links: `10.30.100.0/30` (CORE-SW1 to EDGE-R1) and `10.30.100.4/30` (CORE-SW2 to EDGE-R1).
4. A routed transit VLAN 100 (`10.30.100.8/30`) over Po1 carries the floating-default hop between the cores. It is not allowed on any access trunk.
5. Core default routes: primary via the local Core-to-Edge link (AD 1); floating backup via the other core's transit SVI (AD 10).
6. EDGE-R1 return routes are configured per HSRP group with a primary (AD 1) and a floating backup (AD 5). This makes the return path symmetric with the active HSRP gateway and redundant across cores.
7. Static and default routing must provide the intended campus-to-external path.
8. A floating static route must have a higher administrative distance than the preferred route.
9. PAT is configured on EDGE-R1: inside G0/0 and G0/1, outside G0/2, `ip nat inside source list 1 interface g0/2 overload`.
10. The ISP-side LAN `198.51.100.0/24` and INET-SRV provide the external test destination.
11. The design must identify behavior when the primary external path fails. Document that if both Core-to-Edge links fail, the two floating defaults point at each other and packets loop to TTL expiry.
12. The active route and end-to-end reachability must be verified during failover.
13. OSPF and BGP are not baseline requirements.

## 9. Wireless Network Requirements

| Function | VLAN |
|---|---:|
| WLC Management | 99 |
| AP Management | 99 |
| Corporate SSID Clients | 90 |
| Guest SSID Clients | 80 |

The WLC is a Cisco WLC 3504 (`WLC-3TIMA`, `10.30.99.20`, administered through its web GUI from PC-MGMT; access from other VLANs is blocked by policy). APs are Cisco 3702i Aironet Lightweight APs managed by the WLC. The WLC port on ACC-SHARED F0/2 is a trunk carrying VLANs 80, 90, and 99 with native VLAN 99, because the WLC 3504 sends management traffic untagged in Packet Tracer (limitation V19). AP management addresses come from the IOS DHCP pool `MGMT_AP` on CORE-SW2 (`10.30.99.100–119`), and the pool carries DHCP option 150 (`10.30.99.20`) so APs discover the WLC; option 43 is not used (limitation V20). Static addresses `.21`/`.22` remain the fallback if an AP needs static.

Wireless service depends entirely on the WLC 3504: if the WLC fails, all wireless access is lost. This is recorded in the SPOF register (FR-23).

The implementation must, subject to Packet Tracer support:

- Provide a Corporate SSID and Guest SSID.
- Apply supported wireless security, with WPA2 as the baseline target.
- Map each SSID to its designated client VLAN.
- Verify client association and authentication.
- Verify DHCP addressing and gateway connectivity for both wireless client types.
- Restrict Guest access to internal campus networks.
- Use Cisco 3702i access points and a WLC 3504 on a trunk port.
- Create dynamic interfaces `corp-int` (VLAN 90) and `guest-int` (VLAN 80) and map each SSID to its interface.
- Verify AP join and WLC trunk tagging.
- Document why WLC-PT and LAP-PT were replaced (limitation V18) and the standalone AP fallback.
- Document unsupported WLC/AP features and their production-design alternatives.

## 10. Security Requirements

- Secure device administration using local credentials and SSH where supported. SSH v2 only on VTY, with `access-class` restricting access to `10.30.99.30`.
- Port security on endpoint-facing access ports.
- Unused ports administratively shut down.
- Unused ports assigned to VLAN 998.
- Native VLAN 999 on trunks, except ACC-SHARED F0/2 (WLC 3504), which uses native VLAN 99 as a documented exception (limitation V19).
- Explicit trunk allowed-VLAN lists.
- Disable unnecessary dynamic trunk negotiation where supported.
- PortFast, BPDU Guard, and Root Guard where supported.
- DHCP snooping where supported. Record DAI/IPSG as limitations if unsupported.
- Inter-VLAN policy matrix enforced by identical ACLs inbound on each client SVI on both cores. Permit DHCP, DNS, HTTPS, and diagnostic ICMP as specified; deny other inter-client traffic; permit Internet access.
- ACLs to restrict Guest access to internal campus networks.
- Management access restricted to `PC-MGMT` (`10.30.99.30`). The policy matrix denies VLAN 99 from every other VLAN.
- IPv6 ACL parity on VLAN 10 and VLAN 20, and on VLAN 30, 40, 50 and 60 once applied.
- IPv6 security controls considered separately from IPv4 controls.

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
- `show etherchannel summary`.
- `show ip interface brief`.
- `show ip route`.
- DHCP binding and client addressing evidence.
- `show ipv6 interface` and IPv6 routing/SLAAC evidence.
- FHRP active/standby and gateway-failover evidence.
- Port-security and supported Layer 2 security evidence.
- WLAN client association and IP-address evidence.
- WLC 3504 evidence: web GUI access from PC-MGMT, AP join list (Wireless → Access Points), and `MGMT_AP` pool showing option 150.
- IPv4 and IPv6 end-to-end ping tests.
- HTTPS portal access evidence (HTTPS success by name and IP; HTTP failure).
- DNS resolution evidence (`nslookup` from wired and wireless clients).
- NAT translation evidence (`show ip nat translations`).
- Inter-VLAN policy evidence (permit/deny tests from each VLAN).
- VTY access evidence (SSH from PC-MGMT succeeds; SSH from a non-management VLAN fails).
- DHCP exclusion evidence (`show ip dhcp binding`, `show running-config | include excluded`).
- IPv6 ACL evidence.
- SPOF register reference.

The test matrix must record expected result, actual result, pass/fail status, and evidence reference.

## 13. Documentation Deliverables

- Executive summary and business requirements.
- Logical topology diagram.
- Physical topology diagram.
- VLAN and IP addressing tables.
- IPv4 and IPv6 routing design.
- DHCPv4 and SLAAC design (DHCPv6 limitation V5).
- STP and EtherChannel design decisions.
- FHRP redundancy design.
- LAN/WLAN security design and threat considerations.
- Inter-VLAN policy matrix.
- Device configuration files or exported configuration evidence.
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
- [ ] Device inventory and Packet Tracer feature support are documented.
- [ ] Topology and port allocation are complete and consistent.
- [ ] VLAN and IP addressing plans contain no unintended overlap.
- [ ] IPv4 and IPv6 addressing are implemented and tested.
- [ ] SLAAC demonstrations pass on VLAN 10 and VLAN 20; DHCPv6 limitation V5 is recorded.
- [ ] Planned SLAAC extension to VLAN 30, 40, 50 and 60 is applied and evidenced, or explicitly deferred.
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
- [ ] Inter-VLAN policy matrix is enforced identically on both cores and verified.
- [ ] Management access is restricted to `PC-MGMT` over SSH.
- [ ] IPv6 ACL parity is implemented or recorded as a limitation (VLAN 10 and 20; VLAN 30–60 once applied).
- [ ] WLC 3504 and 3702i AP join, SSID-to-VLAN mapping and limitations V18, V19 and V20 are documented.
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

Design Improvement Pack v1.1 is the approved change set that updates this baseline. It records the changes (CHG-01 to CHG-16), reasons, and requirement IDs. This document and the affected design artifacts are updated accordingly.

## 19. Source and Validation Notes

Primary source: `SRWE_Final_Project_Class_A_Final.pdf`, pages 1–6.

Project-specific design decisions are documented in this specification. Where the official brief permits teams to choose an implementation, the selected baseline is a project design decision, not a claim that the instructor mandated that exact design.

The final topology, interface mapping, and feature support remain subject to Packet Tracer validation.

---

**Document Status:** Version 1.3 — Approved Project Baseline incorporating Design Improvement Pack v1.1, pending implementation validation.