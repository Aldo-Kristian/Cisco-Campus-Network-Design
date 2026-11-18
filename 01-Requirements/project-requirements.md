# 3TIMA Campus Network — Project Requirements

| Document Information | Value |
|---|---|
| Project | SRWE Final Project — Class A |
| Scenario | 3TIMA Campus Network |
| Course | Switching, Routing, and Wireless Essentials (SRWE) v7.0 |
| Lecturer | Pak Jhonny |
| Document Type | Project Requirements Specification |
| Version | 1.0 |
| Date | 18 November 2026 |
| Status | Approved Project Baseline — subject to Packet Tracer validation |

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

The implementation and verification environment is Cisco Packet Tracer. Device models, interface availability, and feature support must be confirmed before implementation is finalized.

## 3. Project Objectives

1. Design a structured campus network for four faculties and shared services.
2. Segment users and services using VLANs.
3. Implement hierarchical IPv4 and IPv6 addressing.
4. Implement Layer 2 switching, trunking, loop prevention, and link aggregation.
5. Provide Layer 3 inter-VLAN routing.
6. Provide first-hop gateway redundancy.
7. Implement centralized DHCPv4 and IPv6 addressing using SLAAC and DHCPv6.
8. Implement campus-to-external-network routing.
9. Configure secure corporate and guest wireless access.
10. Apply Layer 2 and access-layer security controls.
11. Verify normal operation and redundant-path behavior.
12. Diagnose and recover from at least five intentionally introduced network faults.
13. Produce reproducible technical documentation and evidence.

## 4. Project Scope

### 4.1 In Scope

- Device initialization and secure management.
- Layer 2 switching and MAC address learning.
- VLAN creation, access-port assignment, and trunk configuration.
- Inter-VLAN routing using Layer 3 SVIs.
- Rapid PVST+ where supported.
- LACP or PAgP EtherChannel.
- Centralized DHCPv4 and DHCP relay.
- IPv6 addressing using SLAAC and DHCPv6.
- HSRP or another supported FHRP.
- IPv4 static, default, and floating static routing.
- WLAN architecture and secured SSID configuration.
- Corporate and guest client VLAN separation.
- Supported Layer 2 security and access-port hardening.
- Guest network access restrictions.
- Connectivity, service, security, and redundancy testing.
- Five controlled troubleshooting and recovery scenarios.
- Configuration export, evidence collection, final report, and presentation.

### 4.2 Out of Scope for the Baseline

Unless explicitly approved through a documented scope change:

- A physically separate branch campus.
- Dual-ISP production-grade architecture.
- OSPF or BGP as required routing protocols.
- Production hardware deployment.
- Real-world Internet connectivity.
- Advanced multi-chassis EtherChannel technologies such as VSS, StackWise Virtual, or MLAG.
- Security features unsupported by the selected Packet Tracer devices.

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
| CORE-SW2 | Layer 3 Core | Redundant routing, SVI, HSRP, STP |
| ACC-F1 | Layer 2 Access | Faculty A connectivity |
| ACC-F2 | Layer 2 Access | Faculty B connectivity |
| ACC-F3 | Layer 2 Access | Faculty C connectivity |
| ACC-F4 | Layer 2 Access | Faculty D connectivity |
| ACC-SHARED | Layer 2 Access | Administration, Library, Server Farm, WLAN |
| EDGE-R1 | Edge Router | Campus external routing |
| ISP-R1 | ISP Simulation | Simulated external network |
| Server(s) | Campus Services | DHCPv4 and additional supported services |
| WLC | WLAN Management | Wireless LAN management, if supported |
| AP-1, AP-2 | Wireless Access | Wireless client connectivity |
| PCs/Laptops | Endpoints | Wired and wireless testing |

The five access switches are the approved baseline. A separate Guest Access switch is not included.

Guest clients use VLAN 80 through the shared access and wireless infrastructure.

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

## 6. Functional Requirements

| ID | Module Area | Functional Requirement |
|---|---|---|
| FR-01 | Basic Device Configuration | Configure hostnames, secure local access, management addressing, interface descriptions, configuration saving, and secure remote management where supported. |
| FR-02 | Switching Concepts | Demonstrate MAC learning and frame forwarding; explain collision and broadcast domains. |
| FR-03 | VLANs | Create and use multiple VLANs, access ports, trunks, native VLAN, and dedicated management VLAN. Do not use VLAN 1 as a user VLAN. |
| FR-04 | Inter-VLAN Routing | Implement inter-VLAN routing using Layer 3 SVIs or another justified supported method. |
| FR-05 | STP | Use redundant Layer 2 links; identify root bridge and port roles; verify the spanning-tree topology. Use Rapid PVST+ where supported. |
| FR-06 | EtherChannel | Configure at least one LACP or PAgP EtherChannel, verify the Port-Channel, and demonstrate member-link failure behavior. |
| FR-07 | DHCPv4 | Configure DHCPv4 server functionality, exclusions, pools, gateway information, verification, and DHCP relay using `ip helper-address` where required. |
| FR-08 | SLAAC and DHCPv6 | Implement IPv6 addressing; demonstrate SLAAC on one segment and DHCPv6 on another; verify client addressing. |
| FR-09 | FHRP | Provide first-hop gateway redundancy using HSRP or another supported FHRP; verify active/standby behavior and gateway continuity. |
| FR-10 | LAN Security Concepts | Address MAC flooding, VLAN hopping, DHCP spoofing/starvation, and ARP spoofing in the design rationale. |
| FR-11 | Switch Security | Implement port security and secure unused ports. Add DHCP snooping, DAI, or IPSG where supported. |
| FR-12 | WLAN Concepts | Document AP/WLC roles, SSID design, channel considerations, WLAN threats, and security selection. |
| FR-13 | WLAN Configuration | Implement at least one secured WLAN and verify client association and connectivity. |
| FR-14 | Routing Concepts | Explain path determination, routing-table entries, longest-prefix match, next hop, and packet forwarding. |
| FR-15 | Static Routing | Use IPv4 static routes, a default route, and a floating static route for backup where the topology supports it. |
| FR-16 | Troubleshooting Static/Default Routes | Include an intentionally introduced routing fault and demonstrate isolation, correction, and verification. |

All 16 module areas must be mapped to implementation or documented evidence, with verification appropriate to the requirement.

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
| 998 | PARKING | No user subnet | Unused switch ports |
| 999 | NATIVE | No user subnet | Native VLAN on trunks |

VLAN 1 must not be used as a user VLAN or management VLAN.

### 7.2 IPv4 Address Assignment Requirements

- Every routed VLAN must have a unique, non-overlapping IPv4 subnet.
- HSRP virtual IP is the default gateway where HSRP is implemented.
- Core SVI addresses must be unique and documented.
- Infrastructure devices and servers use documented static addresses or reservations.
- DHCP pools exclude gateway and infrastructure addresses.
- DHCP clients receive the correct subnet mask, gateway, and DNS configuration where a DNS service is provided.
- The complete address assignment is documented in `vlan-ip-plan.xlsx`.

### 7.3 IPv6 Addressing Requirements

Campus IPv6 documentation prefix: `2001:db8:3000::/48`.

Each routed IPv6 VLAN uses a `/64` prefix.

Mandatory IPv6 demonstrations:

- SLAAC operation on at least one designated client segment.
- DHCPv6 operation on another designated client segment.
- IPv6 gateway and Router Advertisement behavior.
- IPv6 routing and endpoint connectivity where required by the topology.

The IPv6 plan must specify per-VLAN prefixes, interface addresses, gateway behavior, SLAAC segment, DHCPv6 segment, and DHCPv6 server or relay placement.

The `2001:db8::/32` prefix is reserved for documentation and simulation, not public production addressing.

## 8. Routing and Gateway Requirements

1. Inter-VLAN routing is performed by the Layer 3 Core switches using SVIs.
2. HSRP virtual addresses provide client default gateways where supported.
3. Core-to-Edge connectivity must use explicitly documented routed links or another validated design.
4. Static and default routing must provide the intended campus-to-external path.
5. A floating static route must have a higher administrative distance than the preferred route.
6. ISP-side return routing must provide reachability to campus networks.
7. NAT/PAT is included if required by the selected external-network simulation.
8. The design must identify behavior when the primary external path fails.
9. The active route and end-to-end reachability must be verified during failover.

OSPF and BGP are not baseline requirements.

## 9. Wireless Network Requirements

| Function | VLAN |
|---|---:|
| WLC Management | 99 |
| AP Management | 99 |
| Corporate SSID Clients | 90 |
| Guest SSID Clients | 80 |

The implementation must, subject to Packet Tracer support:

- Provide a Corporate SSID and Guest SSID.
- Apply supported wireless security, with WPA2 as the baseline target.
- Map each SSID to its designated client VLAN.
- Verify client association and authentication.
- Verify DHCP addressing and gateway connectivity for both wireless client types.
- Restrict Guest access to internal campus networks.
- Document unsupported WLC/AP features and their production-design alternatives.

## 10. Security Requirements

- Secure device administration using local credentials and SSH where supported.
- Port security on endpoint-facing access ports.
- Unused ports administratively shut down.
- Unused ports assigned to VLAN 998.
- Native VLAN 999 on trunks.
- Explicit trunk allowed-VLAN lists.
- Disable unnecessary dynamic trunk negotiation where supported.
- DHCP snooping, DAI, or IPSG where supported.
- ACLs to restrict Guest access to internal campus networks.
- Management access restricted to authorized management sources where feasible.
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
| IPv6 / WLAN | Incorrect IPv6 prefix, RA/DHCPv6 setting, relay issue, SSID, or wireless security |
| Security / FHRP | Port-security violation, disabled port, ACL issue, or FHRP priority/standby issue |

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
- `show ipv6 interface` and IPv6 routing/DHCPv6 evidence.
- FHRP active/standby and gateway-failover evidence.
- Port-security and supported Layer 2 security evidence.
- WLAN client association and IP-address evidence.
- IPv4 and IPv6 end-to-end ping tests.

The test matrix must record expected result, actual result, pass/fail status, and evidence reference.

## 13. Documentation Deliverables

- Executive summary and business requirements.
- Logical topology diagram.
- Physical topology diagram.
- VLAN and IP addressing tables.
- IPv4 and IPv6 routing design.
- DHCPv4, DHCPv6, and SLAAC design.
- STP and EtherChannel design decisions.
- FHRP redundancy design.
- LAN/WLAN security design and threat considerations.
- Device configuration files or exported configuration evidence.
- Testing matrix.
- Five fault reports.
- Known limitations and production recommendations.
- Requirements Traceability Matrix.
- Weekly progress records, where required by the project workflow.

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
- Record the actual Packet Tracer version and device models.
- Validate feature support before finalizing configuration.
- CLI syntax may differ between simulated device models and IOS versions.
- Verify HSRP, SVI routing, EtherChannel, DHCP relay, IPv6, WLAN, and security support on selected devices.
- Record unsupported features and provide an alternative verification method where possible.
- Do not claim production behavior based solely on simulation.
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
- [ ] SLAAC and DHCPv6 demonstrations pass.
- [ ] Layer 2 and Layer 3 functions operate as designed.
- [ ] DHCPv4, WLAN, and routing services pass their tests.
- [ ] HSRP, STP, EtherChannel, and external routing failover are demonstrated where supported and required.
- [ ] Security controls are configured and verified.
- [ ] Five fault scenarios are reproduced, diagnosed, corrected, and documented.
- [ ] Test results include actual outcomes and supporting evidence.
- [ ] Packet Tracer file, report, and presentation match the tested implementation.
- [ ] Limitations and deviations are disclosed.

## 18. Requirement Change and Traceability Control

Any change to scope, VLAN assignment, addressing, device roles, routing, redundancy, or security policy must be reflected in the relevant project artifacts.

Change procedure:

1. Record the proposed change and its reason.
2. Identify affected requirement IDs.
3. Review impact on architecture, addressing, topology, configuration, and tests.
4. Update the RTM and affected design documents.
5. Re-verify affected requirements after implementation.

The RTM is the control document linking this specification to implementation and test evidence.

## 19. Source and Validation Notes

Primary source: `SRWE_Final_Project_Class_A_Final.pdf`, pages 1–6.

Project-specific design decisions are documented in this specification. Where the official brief permits teams to choose an implementation, the selected baseline is a project design decision, not a claim that the instructor mandated that exact design.

The final topology, interface mapping, and feature support remain subject to Packet Tracer validation.

---

**Document Status:** Version 1.0 — Approved Project Baseline, pending implementation validation.