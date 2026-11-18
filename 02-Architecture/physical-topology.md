
---

## `physical-topology.md`

```markdown
# Physical Topology — 3TIMA Campus Network

| Document Information | Value |
|---|---|
| Project | SRWE Final Project — Class A |
| Scenario | 3TIMA Campus Network |
| Document | Physical Topology and Port Allocation Specification |
| Version | 1.0 |
| Date | 18 November 2026 |
| Status | Approved Design Baseline — pending Packet Tracer validation |
| Reference | `project-requirements.md`, `network-architecture.md`, `logical-topology.md` |

---

## 1. Purpose

This document defines the physical topology, building and rack layout, cabling requirements, and port allocation matrix for the 3TIMA Campus Network.

Use this document to build the Packet Tracer physical workspace and to draw the physical topology diagram.

## 2. Physical Layout Specification

| Location | Devices | Cabling / Notes |
|---|---|---|
| **Main Building — MDF / Server Room** | CORE-SW1, CORE-SW2, EDGE-R1, ISP-R1, DHCP/DNS server, WLC, network rack, UPS, patch panels | Core-to-Core LACP EtherChannel using two direct links. Core-to-Edge routed links. Server and WLC connect to ACC-SHARED or directly to Core/Shared switch as validated. |
| **Faculty A Building — IDF A** | ACC-F1, AP-1, Faculty A endpoints | Fiber backbone from MDF to IDF A. Cat6 horizontal cabling from ACC-F1 to endpoints. AP-1 connects to ACC-F1. |
| **Faculty B Building — IDF B** | ACC-F2, AP-2, Faculty B endpoints | Fiber backbone from MDF to IDF B. Cat6 horizontal to endpoints. AP-2 connects to ACC-F2. |
| **Faculty C Building — IDF C** | ACC-F3, Faculty C endpoints | Fiber backbone from MDF to IDF C. Cat6 horizontal. |
| **Faculty D Building — IDF D** | ACC-F4, Faculty D endpoints | Fiber backbone from MDF to IDF D. Cat6 horizontal. |
| **Shared Services Building — IDF Shared** | ACC-SHARED, Administration endpoints, Library endpoints, Server Farm access, WLC/AP management | Fiber backbone from MDF to IDF Shared. Cat6 horizontal. Server and WLC can connect here if not in MDF. |
| **Wireless coverage** | AP-1 in Faculty A, AP-2 in Faculty B (expand as needed) | AP management VLAN 99. Corporate SSID VLAN 90. Guest SSID VLAN 80. |

## 3. Physical Topology Diagram

```mermaid
flowchart TB
    subgraph CAMPUS["3TIMA Campus — Physical Layout"]
        subgraph MDF["Main Building — MDF / Server Room"]
            CORE1["CORE-SW1<br/>Rack U10"]
            CORE2["CORE-SW2<br/>Rack U12"]
            EDGE["EDGE-R1<br/>Rack U20"]
            ISP["ISP-R1<br/>Rack U22"]
            SRV["DHCP/DNS Server<br/>Server Rack"]
            WLC["WLC<br/>Rack U18"]
            PATCH["Patch Panel / UPS"]
        end

        subgraph F1["Faculty A Building — IDF A"]
            A1["ACC-F1<br/>IDF Rack"]
            AP1["AP-1"]
            E1["Faculty A Endpoints"]
        end

        subgraph F2["Faculty B Building — IDF B"]
            A2["ACC-F2<br/>IDF Rack"]
            AP2["AP-2"]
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
        end
    end

    MDF ---|"Fiber backbone"| F1
    MDF ---|"Fiber backbone"| F2
    MDF ---|"Fiber backbone"| F3
    MDF ---|"Fiber backbone"| F4
    MDF ---|"Fiber backbone"| SH

    A1 --- E1
    A1 --- AP1
    A2 --- E2
    A2 --- AP2
    A3 --- E3
    A4 --- E4
    AS --- ADMIN