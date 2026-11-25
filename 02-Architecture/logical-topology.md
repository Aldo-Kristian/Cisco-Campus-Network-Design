# Logical Topology — 3TIMA Campus Network

| Document Information | Value |
|---|---|
| Project | SRWE Final Project — Class A |
| Scenario | 3TIMA Campus Network |
| Document | Logical Topology Specification |
| Version | 1.4 |
| Date | 24 November 2026 |
| Status | Approved Design Baseline v1.4 — SLAAC expanded to VLAN 30–60 (planned); WLC 3504 + AP 3702i; pending Packet Tracer validation |
| Supersedes | Version 1.3 (23 November 2026) |
| Reference | `project-requirements.md`, `network-architecture.md` v1.4, `ipv4-plan.md` v1.4, `ipv6-plan.md` v1.4, `vlan-ip-plan.md` v1.4, `campus-network-device-playbook.md` revision 7, `campus-cli-per-device.md` revision 7, `design-v1.1-improvements.md` |

---

## 1. Purpose

This document defines the logical topology for the 3TIMA Campus Network. It specifies device roles, link types, VLAN and subnet labels, redundancy relationships, and the Layer 2 / Layer 3 boundary.

Use this document as the basis for the logical topology diagram and Packet Tracer logical configuration; the canonical submission figure is generated from `logical-topology.tex`.

## 2. Logical Topology Diagram

```mermaid
flowchart TB
    INET["INET-SRV<br/>198.51.100.10/24<br/>External Web Server"]
    ISP["ISP-R1 2911<br/>G0/0 203.0.113.1/30<br/>G0/1 198.51.100.1/24<br/>Simulated ISP"]
    EDGE["EDGE-R1 2911<br/>G0/0 10.30.100.2/30<br/>G0/1 10.30.100.6/30<br/>G0/2 203.0.113.2/30 (PAT outside)"]

    C1["CORE-SW1 3560<br/>F0/24 10.30.100.1/30<br/>SVI VLAN 100 10.30.100.9/30<br/>HSRP Active: VLAN 10,30,50,70,90<br/>STP Root Primary: same VLANs<br/>IPv6 RA sender: VLAN 10,30,50"]
    C2["CORE-SW2 3560<br/>F0/24 10.30.100.5/30<br/>SVI VLAN 100 10.30.100.10/30<br/>HSRP Active: VLAN 20,40,60,80,99<br/>STP Root Primary: same VLANs<br/>IPv6 RA sender: VLAN 20,40,60"]

    INET ---|"Copper cross-over<br/>198.51.100.0/24"| ISP
    ISP ---|"Routed /30<br/>203.0.113.0/30"| EDGE
    EDGE ---|"Routed /30<br/>10.30.100.0/30"| C1
    EDGE ---|"Routed /30<br/>10.30.100.4/30"| C2
    C1 <-->|"LACP EtherChannel Po1<br/>L2 Trunk<br/>Native VLAN 999<br/>Allowed 10-99, 100<br/>Carries VLAN 100 (10.30.100.8/30)"| C2

    subgraph ACCESS["Access Layer — Layer 2"]
        A1["ACC-F1<br/>Faculty A<br/>VLAN 10"]
        A2["ACC-F2<br/>Faculty B<br/>VLAN 20"]
        A3["ACC-F3<br/>Faculty C<br/>VLAN 30"]
        A4["ACC-F4<br/>Faculty D<br/>VLAN 40"]
        AS["ACC-SHARED<br/>Admin, Library, Server, WLAN, MGMT<br/>VLAN 50,60,70,80,90,99"]
    end

    C1 ---|"Trunk<br/>Native 999"| A1
    C2 ---|"Trunk"| A1
    C1 ---|"Trunk"| A2
    C2 ---|"Trunk"| A2
    C1 ---|"Trunk"| A3
    C2 ---|"Trunk"| A3
    C1 ---|"Trunk"| A4
    C2 ---|"Trunk"| A4
    C1 ---|"Trunk"| AS
    C2 ---|"Trunk"| AS

    subgraph SHARED["Shared Services — ACC-SHARED"]
        DHCP["DHCP-DNS-SRV<br/>VLAN 70 F0/1<br/>10.30.70.10<br/>DHCPv4 + DNS"]
        WEB["WEB-SRV<br/>VLAN 70 F0/7<br/>10.30.70.12<br/>HTTPS Portal"]
        MGMT["PC-MGMT<br/>VLAN 99 F0/8<br/>10.30.99.30<br/>Authorized SSH Source"]
        WLC["WLC 3504<br/>VLAN 99 untagged, F0/2 TRUNK<br/>10.30.99.20<br/>Native 99, allowed 80,90,99"]
        AP1["AP-1 3702i<br/>VLAN 99 F0/5"]
        AP2["AP-2 3702i<br/>VLAN 99 F0/6"]
        ADM["PC-ADMIN<br/>VLAN 50 F0/3"]
        LIB["PC-LIB<br/>VLAN 60 F0/4"]
        CORP["Corporate SSID<br/>VLAN 90, corp-int 10.30.90.20"]
        GUEST["Guest SSID<br/>VLAN 80, guest-int 10.30.80.20"]
    end

    AS --- DHCP
    AS --- WEB
    AS --- MGMT
    AS ---|"Trunk native 99<br/>allowed 80,90,99"| WLC
    AS ---|"Access VLAN 99"| AP1
    AS ---|"Access VLAN 99"| AP2
    AS --- ADM
    AS --- LIB
    WLC -.-|"CAPWAP control"| AP1
    WLC -.-|"CAPWAP control"| AP2
    AP1 -.-> CORP
    AP1 -.-> GUEST
    AP2 -.-> CORP
    AP2 -.-> GUEST

    subgraph ENDPOINTS["Endpoints"]
        PC1["PC-F1<br/>VLAN 10"]
        PC2["PC-F2<br/>VLAN 20"]
        PC3["PC-F3<br/>VLAN 30"]
        PC4["PC-F4<br/>VLAN 40"]
        LAP1["LAP-CORP"]
        LAP2["LAP-GUEST"]
    end

    A1 --- PC1
    A2 --- PC2
    A3 --- PC3
    A4 --- PC4
    CORP --- LAP1
    GUEST --- LAP2
```

## 3. HSRP and STP Role Allocation

This table is the single authoritative source for gateway and root-bridge roles. Other documents reference it.

| VLAN | HSRP Active (priority 110) | HSRP Standby (priority 100) | STP Root Primary | STP Root Secondary |
|---|---|---|---|---|
| 10, 30, 50, 70, 90 | CORE-SW1 | CORE-SW2 | CORE-SW1 | CORE-SW2 |
| 20, 40, 60, 80, 99 | CORE-SW2 | CORE-SW1 | CORE-SW2 | CORE-SW1 |
| **100 (CORE_TRANSIT)** | **None** | **None** | **None** | **None** |

Rules:

- HSRP group number equals the VLAN ID. Preemption is enabled on both Core switches.
- The STP root for each VLAN is the same switch as the HSRP Active router, so Layer 2 and Layer 3 forwarding paths coincide.
- The virtual IP remains `.1` in every VLAN; `.2` is CORE-SW1 and `.3` is CORE-SW2 regardless of the Active role.
- Failure of one Core switch affects the gateway role of only its five Active VLANs. Failover tests are run per VLAN group.
- **VLAN 100 is a routed transit subnet (10.30.100.8/30) with no hosts, no HSRP virtual IP, no DHCP, and no STP root role.** It is carried only on Po1 and is not allowed on any access trunk. It exists solely to provide the floating-default next-hop between cores.

### IPv6 First-Hop Roles

The designated IPv6 router (the core that sends Router Advertisements) is the HSRP Active core of the same VLAN. All IPv6-enabled VLANs use SLAAC.

| VLAN | Method | Designated IPv6 Router | DHCPv6 Server | Status |
|---:|---|---|---|---|
| 10 | SLAAC | CORE-SW1 | Not applicable | Implemented (client validation pending) |
| 20 | SLAAC | CORE-SW2 | Not applicable | Implemented (client validation pending) |
| 30 | SLAAC | CORE-SW1 | Not applicable | Planned |
| 40 | SLAAC | CORE-SW2 | Not applicable | Planned |
| 50 | SLAAC | CORE-SW1 | Not applicable | Planned |
| 60 | SLAAC | CORE-SW2 | Not applicable | Planned |
| 100 | None | — | — | — |

- The non-designated core keeps its IPv6 address on the SVI but suppresses RA on the VLAN.
- IPv6 does not use HSRP. VLAN 10, 30 and 50 depend on CORE-SW1, and VLAN 20, 40 and 60 depend on CORE-SW2, for IPv6 first-hop service. If the designated core fails, IPv6 in those VLANs has no failover; IPv4 remains protected by HSRP.
- VLAN 30–60 count as implemented only after a client obtains a SLAAC address (`ipv6-plan.md` v1.4, V6-013 to V6-016).
- This dependency is recorded in the SPOF register.
- VLAN 100 has no IPv6 configuration.

## 4. External Path and NAT

| Element | Design |
|---|---|
| Campus→ISP forward path | CORE-SW1/SW2 default routes → EDGE-R1 G0/0 or G0/1 → EDGE-R1 G0/2 → ISP-R1 G0/0 |
| EDGE-R1 return path (per HSRP group) | Prefixes for VLAN 10,30,50,70,90 via `10.30.100.1` (AD 1), backup via `10.30.100.5` (AD 5). Prefixes for VLAN 20,40,60,80,99 via `10.30.100.5` (AD 1), backup via `10.30.100.1` (AD 5) |
| PAT | EDGE-R1 inside G0/0, G0/1; outside G0/2; `ip nat inside source list 1 interface g0/2 overload` |
| External test destination | INET-SRV `198.51.100.10/24`, gateway `198.51.100.1` (ISP-R1 G0/1) |
| Known behaviour | If both Core-to-Edge links fail, the two floating defaults point at each other and packets loop to TTL expiry. Documented; not an EDGE failure recovery |

## 5. VLAN Summary

| VLAN | Name | Subnet | Gateway | Role |
|---:|---|---|---|---|
| 10 | FACULTY_A | 10.30.10.0/24 | .1 (HSRP) | Client |
| 20 | FACULTY_B | 10.30.20.0/24 | .1 (HSRP) | Client |
| 30 | FACULTY_C | 10.30.30.0/24 | .1 (HSRP) | Client |
| 40 | FACULTY_D | 10.30.40.0/24 | .1 (HSRP) | Client |
| 50 | ADMIN | 10.30.50.0/24 | .1 (HSRP) | Client |
| 60 | LIBRARY | 10.30.60.0/24 | .1 (HSRP) | Client |
| 70 | SERVER_FARM | 10.30.70.0/24 | .1 (HSRP) | Servers (DHCP+DNS .10, WEB .12) |
| 80 | GUEST | 10.30.80.0/24 | .1 (HSRP) | Guest wireless (WLC `guest-int` .20) |
| 90 | WLAN_CORP | 10.30.90.0/24 | .1 (HSRP) | Corporate wireless (WLC `corp-int` .20) |
| 99 | MANAGEMENT | 10.30.99.0/24 | .1 (HSRP) | Mgmt (WLC .20, PC-MGMT .30, APs .100-.119) |
| **100** | **CORE_TRANSIT** | **10.30.100.8/30** | **None** | **Routed transit on Po1 only** |
| 998 | PARKING | None | — | Unused ports |
| 999 | NATIVE | None | — | Trunk native |

VLAN 100 is carried only on Po1. It is not allowed on any access trunk.

## 6. Policy Matrix Reference

The inter-VLAN policy matrix (defined in `design-v1.1-improvements.md` section 8 and `project-requirements.md` FR-20) is enforced by identical ACLs applied **inbound on each client SVI on both cores**. Key properties:

- Client VLANs never initiate TCP/UDP to other client VLANs.
- Permitted cross-VLAN services: DNS (`10.30.70.10`), HTTPS (`10.30.70.12`), diagnostic ICMP.
- Guest (VLAN 80) is restricted to DNS + HTTPS to the two servers only, plus Internet.
- MGMT (VLAN 99) may reach all VLANs; all other VLANs are denied to VLAN 99.
- IPv6 ACLs mirror the IPv4 intent on VLAN 10 and 20 (V13 passed) and are planned for VLAN 30–60.
- The WLC GUI (`https://10.30.99.20`) is reachable from PC-MGMT only; PC-ADMIN is denied by design.
- Every client ACL, including Guest, permits `icmp any any echo-reply` so MGMT-initiated pings complete.

## 7. Verification Notes

The following items are validated against this topology:

| # | Validate |
|---:|---|
| V5 | PC-F1 (VLAN 10) and PC-F2 (VLAN 20) obtain IPv6 addresses by SLAAC; PC-F2 pings `2001:DB8:3000:20::2`. Planned: PC-F3, PC-F4, PC-ADMIN, PC-LIB (VLAN 30–60). DHCPv6 is not demonstrated |
| V7 | AP 3702i joins WLC 3504 (DHCP option 150); obtains address in VLAN 99; AP-1 and AP-2 shown as joined in the WLC GUI |
| V8 | WLC 3504 sends VLAN 99 untagged (native 99) and tags VLAN 80, 90 on trunk F0/2; F0/2 is DHCP-snooping trusted and DHCP Offers reach LAP-CORP / LAP-GUEST |
| V9 | WEB-SRV HTTPS On, HTTP Off |
| V10 | Server-PT DHCP chooses pool by relay address |
| V11 | Server-PT DNS answers A and CNAME |
| V12 | 2911 supports NAT overload |
| V13 | 3560 supports named extended ACL and `ipv6 traffic-filter` (passed for VLAN 10/20 after SDM `dual-ipv4-and-ipv6`; VLAN 30–60 planned) |
| V14 | 2960/3560 support hardening features (section 10 of improvement pack) |
| V15 | SSH with `access-class` |
| V16 | SVI VLAN 100 over Po1; floating statics AD 5/10 |
| V17 | IOS `ip dhcp excluded-address` and `option 150` |

---

**Document Status:** Version 1.4 — Approved Design Baseline, pending implementation validation.

---

**Canonical submission source:** `logical-topology.tex` (PDF: `logical-topology.pdf`).
