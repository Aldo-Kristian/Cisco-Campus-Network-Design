# Physical Topology — 3TIMA Campus Network

| Document Information | Value |
|---|---|
| Project | SRWE Final Project — Class A |
| Scenario | 3TIMA Campus Network |
| Document | Physical Topology and Port Allocation Specification |
| Version | 1.4 |
| Date | 24 November 2026 |
| Status | Approved Design Baseline v1.4 — WLC 3504 + AP 3702i, WLC trunk native VLAN 99; pending Packet Tracer validation |
| Supersedes | Version 1.3 (23 November 2026) |
| Reference | `project-requirements.md`, `network-architecture.md` v1.4, `logical-topology.md` v1.4, `campus-network-device-playbook.md` revision 7, `campus-cli-per-device.md` revision 7, `design-v1.1-improvements.md` |

---

## 1. Purpose

This document defines the physical topology, building and rack layout, cabling requirements, and port allocation matrix for the 3TIMA Campus Network.

Use this document to build the Packet Tracer physical workspace and to draw the physical topology diagram.

## 2. Physical Layout Specification

| Location | Devices | Cabling / Notes |
|---|---|---|
| **Main Building — MDF / Server Room** | CORE-SW1, CORE-SW2, EDGE-R1, ISP-R1, INET-SRV, network rack, UPS, patch panels | Core-to-Core LACP EtherChannel using two direct links. Core-to-Edge routed links. Router↔Server copper cross-over from ISP-R1 G0/1 to INET-SRV. Campus servers, WLC and PC-MGMT are not in the MDF; they are in IDF Shared. |
| **Faculty A Building — IDF A** | ACC-F1, Faculty A endpoints | Fiber backbone from MDF to IDF A. Cat6 horizontal cabling from ACC-F1 to endpoints. |
| **Faculty B Building — IDF B** | ACC-F2, Faculty B endpoints | Fiber backbone from MDF to IDF B. Cat6 horizontal to endpoints. |
| **Faculty C Building — IDF C** | ACC-F3, Faculty C endpoints | Fiber backbone from MDF to IDF C. Cat6 horizontal. |
| **Faculty D Building — IDF D** | ACC-F4, Faculty D endpoints | Fiber backbone from MDF to IDF D. Cat6 horizontal. |
| **Shared Services Building — IDF Shared** | ACC-SHARED, DHCP-DNS-SRV, WEB-SRV, PC-MGMT, WLC 3504, AP-1 (Cisco 3702i), AP-2 (Cisco 3702i), Administration endpoints, Library endpoints | Fiber backbone from MDF to IDF Shared (switch uplinks only). Cat6 short drops within the IDF: DHCP-DNS-SRV F0/1, WLC 3504 F0/2 (trunk, native 99), AP-1 F0/5, AP-2 F0/6 (access VLAN 99), WEB-SRV F0/7, PC-MGMT F0/8. The 2960-24TT is not PoE: if an AP shows no link light, check its power source on the Physical tab. |
| **Wireless coverage** | AP-1 and AP-2 (Cisco 3702i) in the Shared Services Building, connected to ACC-SHARED F0/5 and F0/6. Coverage of Faculty A/B buildings is a future expansion requiring additional AP uplinks on ACC-F1/ACC-F2 and an updated trunk/VLAN list. | AP management VLAN 99. Corporate SSID VLAN 90. Guest SSID VLAN 80. |

## 3. Physical Topology Diagram

```mermaid
flowchart TB
    subgraph CAMPUS["3TIMA Campus — Physical Layout"]
        subgraph MDF["Main Building — MDF / Server Room"]
            CORE1["CORE-SW1<br/>Rack U10"]
            CORE2["CORE-SW2<br/>Rack U12"]
            EDGE["EDGE-R1<br/>Rack U20"]
            ISP["ISP-R1<br/>Rack U22"]
            INET["INET-SRV<br/>Server Rack"]
            PATCH["Patch Panel / UPS"]
        end

        subgraph F1["Faculty A Building — IDF A"]
            A1["ACC-F1<br/>IDF Rack"]
            E1["Faculty A Endpoints"]
        end

        subgraph F2["Faculty B Building — IDF B"]
            A2["ACC-F2<br/>IDF Rack"]
            E2["Faculty B Endpoints"]
        end

        subgraph F3["Faculty C Building — IDF C"]
            A3["ACC-F3<br/>IDF Rack"]
            E3["Faculty C Endpoints"]
        end

        subgraph F4["Faculty D Building — IDF D"]
            A4["ACC-F4<br/>IDF Rack"]
            E4["Faculty D Endpoints"]
        end

        subgraph SH["Shared Services Building — IDF Shared"]
            AS["ACC-SHARED<br/>IDF Rack"]
            ADMIN["Admin / Library Endpoints"]
            SRV["DHCP-DNS-SRV<br/>F0/1"]
            WLC["WLC 3504<br/>F0/2 trunk, native 99"]
            WEB["WEB-SRV<br/>F0/7"]
            MGMT["PC-MGMT<br/>F0/8"]
            AP1["AP-1 (3702i) F0/5"]
            AP2["AP-2 (3702i) F0/6"]
        end
    end

    INET ---|"Cross-over 198.51.100.0/24"| ISP
    EDGE --- ISP
    CORE1 --- EDGE
    CORE2 --- EDGE
    CORE1 ---|"Po1"| CORE2
    MDF ---|"Fiber backbone"| F1
    MDF ---|"Fiber backbone"| F2
    MDF ---|"Fiber backbone"| F3
    MDF ---|"Fiber backbone"| F4
    MDF ---|"Fiber backbone"| SH

    A1 --- E1
    A2 --- E2
    A3 --- E3
    A4 --- E4
    AS --- ADMIN
    AS --- SRV
    AS --- WLC
    AS --- WEB
    AS --- MGMT
    AS --- AP1
    AS --- AP2
```

## 4. Cable Table

| Local | Port | Remote | Port | Cable Type | Notes |
|---|---|---|---|---|---|
| CORE-SW1 | G0/1–G0/2 | CORE-SW2 | G0/1–G0/2 | Copper straight-through (EtherChannel) | LACP Po1, carries VLAN 100 |
| CORE-SW1 | F0/24 | EDGE-R1 | G0/0 | Copper straight-through | Routed `10.30.100.0/30` |
| CORE-SW2 | F0/24 | EDGE-R1 | G0/1 | Copper straight-through | Routed `10.30.100.4/30` |
| EDGE-R1 | G0/2 | ISP-R1 | G0/0 | Copper straight-through | Routed `203.0.113.0/30` |
| ISP-R1 | G0/1 | INET-SRV | NIC | **Copper cross-over** | `198.51.100.0/24` |
| ACC-SHARED | F0/1 | DHCP-DNS-SRV | NIC | Copper straight-through | VLAN 70 (same IDF, short drop) |
| ACC-SHARED | F0/2 | WLC 3504 | NIC | Copper straight-through | **Trunk native 99, allowed 80,90,99** (only trunk not on native 999) |
| ACC-SHARED | F0/5 | AP-1 (3702i) | NIC | Copper straight-through | Access VLAN 99 |
| ACC-SHARED | F0/6 | AP-2 (3702i) | NIC | Copper straight-through | Access VLAN 99 |
| ACC-SHARED | F0/7 | WEB-SRV | NIC | Copper straight-through | VLAN 70 |
| ACC-SHARED | F0/8 | PC-MGMT | NIC | Copper straight-through | VLAN 99 |
| ACC-F1…F4 | G0/1 | CORE-SW1 | F0/1–F0/4 | Fiber (backbone) | Trunk, native 999 |
| ACC-F1…F4 | G0/2 | CORE-SW2 | F0/1–F0/4 | Fiber (backbone) | Trunk, native 999 |
| ACC-SHARED | G0/1 | CORE-SW1 | F0/5 | Fiber (backbone) | Trunk, native 999 |
| ACC-SHARED | G0/2 | CORE-SW2 | F0/5 | Fiber (backbone) | Trunk, native 999 |

## 5. ACC-SHARED Port Map

| Port | Connect To | Mode | VLAN / Notes |
|---|---|---|---|
| G0/1, G0/2 | CORE-SW1 F0/5, CORE-SW2 F0/5 | Trunk | Native 999, allowed 50,60,70,80,90,99 |
| F0/1 | DHCP-DNS-SRV | Access | VLAN 70, DHCP snooping trust, PortFast (no BPDU Guard) |
| F0/2 | WLC 3504 | Trunk | **Native 99**, allowed 80,90,99; DHCP snooping trust; no PortFast / BPDU Guard |
| F0/3 | PC-ADMIN | Access | VLAN 50, port security |
| F0/4 | PC-LIB | Access | VLAN 60, port security |
| F0/5 | AP-1 (3702i) | Access | VLAN 99, PortFast + BPDU Guard |
| F0/6 | AP-2 (3702i) | Access | VLAN 99, PortFast + BPDU Guard |
| F0/7 | WEB-SRV | Access | VLAN 70, PortFast + BPDU Guard |
| F0/8 | PC-MGMT | Access | VLAN 99, port security |
| F0/9 | OPS-SRV (reserved) | Access | VLAN 70, shutdown until used |
| F0/10–F0/12 | AP-3, PC-ADMIN2, PC-LIB2 (reserved) | — | VLAN 998, shutdown until used |
| F0/13–F0/24 | Unused | Access | VLAN 998, shutdown |

Port security is applied to end-user ports only (F0/3, F0/4, F0/8); F0/1 and F0/7 (servers), F0/2 (WLC trunk) and AP ports are excluded by design. PortFast and BPDU Guard are applied to F0/3–F0/8 (F0/1 PortFast only), never to F0/2 or the uplinks. The WLC 3504 sends management untagged, so F0/2 uses native VLAN 99 instead of 999; the SSID dynamic interfaces (VLAN 80, 90) are tagged.

## 6. Core and Edge Port Notes

| Local | Port | Remote | Port | Notes |
|---|---|---|---|---|
| CORE-SW1/SW2 | Po1 (G0/1–G0/2) | each other | Po1 | Allowed VLANs include **100** |
| ISP-R1 | G0/1 | INET-SRV | NIC | `198.51.100.1/24`, copper cross-over |
| CORE-SW1/SW2 | F0/1–F0/5 | Access | G0/1, G0/2 | Add `spanning-tree guard root` |

## 7. Expansion Slots (Reserved)

| Slot | Reserved for | Where | Notes |
|---|---|---|---|
| OPS-SRV | AAA/RADIUS, Syslog, NTP | `10.30.70.13`, ACC-SHARED F0/9 | Future 4th Server-PT |
| AP-3 | Third Cisco 3702i | ACC-SHARED F0/10, DHCP pool `MGMT_AP` | Faculty-building coverage needs uplinks on ACC-F1/F2 instead |
| PC-ADMIN2, PC-LIB2 | More endpoints | ACC-SHARED F0/11, F0/12 | Port-security sticky max 1 |
| Faculty endpoints | More PCs | ACC-F1…F4 F0/2–F0/20 | Already provisioned (VLAN + port security) |
| DNS-SRV | Dedicated DNS | `10.30.70.11` | Address stays reserved |
| ACC-SHARED2 | Second shared access switch | New trunks on CORE F0/6 | Removes the ACC-SHARED single point of failure |
| Core spare ports | CORE-SW1/2 F0/6–F0/23 | Unused | Placed in VLAN 998, shutdown |

---

**Document Status:** Version 1.4 — Approved Design Baseline, pending implementation validation.

---

**Canonical submission source:** `physical-topology.tex` (PDF: `physical-topology.pdf`).
