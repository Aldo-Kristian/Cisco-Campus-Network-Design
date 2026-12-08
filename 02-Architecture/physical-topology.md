# Physical Topology - 3TIMA Campus Network

| Document Information | Value |
|---|---|
| Project | SRWE Final Project - Class A |
| Scenario | 3TIMA Campus Network |
| Document | Physical Topology and Port Allocation Specification |
| Version | 1.5 |
| Date | 5 December 2026 |
| Status | Approved physical baseline for two campuses; pending Packet Tracer validation |
| Reference | `project-requirements.md` 1.4, `network-architecture.md`, `logical-topology.md`, `vlan-ip-plan.md`, `00-Foundation/03-perbedaan-kampus.md`, `00-Foundation/04-wireless.md` |

---

## 1. Purpose

This document defines the physical topology, building and rack layout, cabling requirements, AP placement, and port allocation matrix for both 3TIMA campuses.

Use this document to build the Packet Tracer physical workspace and to draw the physical topology diagram. Fiber, floors, IDF rooms, and outdoor APs are documented only; they are not configured in Packet Tracer.

## 2. Land and Building Form

The land figures are planning assumptions, not official data.

| Aspect | Batam (A) | Tanjungpinang (B) |
|---|---|---|
| Land (assumption) | About 10 hectares, tight | About 25 hectares, open |
| Building form | 5 floors, close together | 2-3 floors, spread out |
| Distance between buildings | Up to about 300 m | About 300-900 m |
| Inter-building cable | Multimode fiber | Single-mode fiber |
| Core rooms | Two rooms on different floors in one building | Two rooms in two different buildings |
| Wi-Fi | Dense APs per floor | APs plus outdoor APs for plaza and events |

Copper UTP is limited to 100 m, so a tall building needs a switch on each floor in an IDF room. Inter-building links use fiber. The type of fiber follows the distance: multimode for Batam, single-mode for Tanjungpinang. These details are documented only; Packet Tracer uses one switch per building.

## 3. Physical Layout Specification

| Location | Devices | Cabling / Notes |
|---|---|---|
| **Campus A - Main Building MDF / Server Room** | CORE-SW1, CORE-SW2, EDGE-R1, ISP-R1, INET-SRV, racks, UPS, patch panels | Core-to-core LACP EtherChannel, core-to-edge routed links, ISP link |
| **Campus A - Faculty Buildings IDF** | ACC-F1 (FTIM), ACC-F2 (FTDS), ACC-F3 (FMPL), ACC-F4 (FBPI) | Fiber backbone from MDF; Cat6 to endpoints; 10 APs per building on VLAN 95 |
| **Campus A - Shared Services IDF** | ACC-SHARED, DHCP-DNS-SRV, WEB-SRV, DMZ-SRV, PC-MGMT, WLC, APs | Fiber backbone; WLC trunk native 99; servers and APs on short drops |
| **Campus A - Library IDF** | ACC-LIB, library PCs, 6 APs | Fiber backbone; VLAN 60, 95, 99 |
| **Campus A - Dormitory IDF** | ACC-ASRAMA, 6 APs | Fiber backbone; VLAN 95, 99 |
| **Campus B - Main Building MDF / Server Room** | CORE-SW1-B, CORE-SW2-B, EDGE-R1-B, ISP-R1-B, racks, UPS, patch panels | Core-to-core LACP EtherChannel, core-to-edge routed links, ISP link |
| **Campus B - Faculty Buildings IDF** | ACC-F1-B (FKP), ACC-F2-B (FPP), ACC-F3-B (FAPP), ACC-F4-B (FKBM) | Single-mode fiber backbone; 10 APs per building on VLAN 95 |
| **Campus B - Shared Services IDF** | ACC-SHARED-B, DHCP-DNS-SRV-B, WEB-SRV-B, PC-MGMT, WLC-B, APs | Single-mode fiber; WLC trunk native 99; 10 APs (6 building + 4 outdoor) |
| **Campus B - Dormitory IDF** | ACC-ASRAMA-B, 20 APs | Single-mode fiber; VLAN 95, 99 |
| **Campus B - Sea Station IDF** | ACC-LAUT-B, sensor, 2 APs | Single link to CORE-SW1-B; VLAN 115, 95, 99 |
| **Wireless** | APs in every building | 2960-24TT is not PoE; AP power is a documented limitation |

## 4. Physical Topology Diagram

```mermaid
flowchart TB
    subgraph CAMPUS_A["Campus A - Batam"]
        subgraph MDF_A["Main Building - MDF"]
            CORE1["CORE-SW1"]
            CORE2["CORE-SW2"]
            EDGE["EDGE-R1"]
            ISP["ISP-R1"]
            INET["INET-SRV"]
        end
        subgraph F_A["Faculty Buildings"]
            F1["ACC-F1 FTIM<br/>10 APs"]
            F2["ACC-F2 FTDS<br/>10 APs"]
            F3["ACC-F3 FMPL<br/>10 APs"]
            F4["ACC-F4 FBPI<br/>10 APs"]
        end
        subgraph SH_A["Shared Services"]
            AS["ACC-SHARED<br/>4 APs"]
            AL["ACC-LIB<br/>6 APs"]
            AA["ACC-ASRAMA<br/>6 APs"]
        end
    end

    subgraph CAMPUS_B["Campus B - Tanjungpinang"]
        subgraph MDF_B["Main Building - MDF"]
            CORE1B["CORE-SW1-B"]
            CORE2B["CORE-SW2-B"]
            EDGEB["EDGE-R1-B"]
            ISPB["ISP-R1-B"]
        end
        subgraph F_B["Faculty Buildings"]
            F1B["ACC-F1-B FKP<br/>10 APs"]
            F2B["ACC-F2-B FPP<br/>10 APs"]
            F3B["ACC-F3-B FAPP<br/>10 APs"]
            F4B["ACC-F4-B FKBM<br/>10 APs"]
        end
        subgraph SH_B["Shared Services"]
            ASB["ACC-SHARED-B<br/>10 APs"]
            BAB["ACC-ASRAMA-B<br/>20 APs"]
            BLB["ACC-LAUT-B<br/>2 APs"]
        end
    end

    INET --- ISP
    ISP --- EDGE
    EDGE --- CORE1
    EDGE --- CORE2
    CORE1 --- CORE2
    CORE1 --- F1
    CORE2 --- F1
    CORE1 --- F2
    CORE2 --- F2
    CORE1 --- F3
    CORE2 --- F3
    CORE1 --- F4
    CORE2 --- F4
    CORE1 --- AS
    CORE2 --- AS
    CORE1 --- AL
    CORE2 --- AL
    CORE1 --- AA
    CORE2 --- AA

    ISP ---|"203.0.113.8/30"| ISPB
    ISPB --- EDGEB
    EDGEB --- CORE1B
    EDGEB --- CORE2B
    CORE1B --- CORE2B
    CORE1B --- F1B
    CORE2B --- F1B
    CORE1B --- F2B
    CORE2B --- F2B
    CORE1B --- F3B
    CORE2B --- F3B
    CORE1B --- F4B
    CORE2B --- F4B
    CORE1B --- ASB
    CORE2B --- ASB
    CORE1B --- BAB
    CORE2B --- BAB
    CORE1B ---|"single uplink"| BLB
```

## 5. Cable Table

| Local | Port | Remote | Port | Cable Type | Notes |
|---|---|---|---|---|---|
| CORE-SW1 | G0/1-G0/2 | CORE-SW2 | G0/1-G0/2 | Copper cross-over | LACP Po1, carries VLAN 100 |
| CORE-SW1-B | G0/1-G0/2 | CORE-SW2-B | G0/1-G0/2 | Copper cross-over | LACP Po1, carries VLAN 100 |
| CORE-SW1 | F0/24 | EDGE-R1 | G0/0 | Copper straight-through | Routed `10.30.100.0/30` |
| CORE-SW2 | F0/24 | EDGE-R1 | G0/1 | Copper straight-through | Routed `10.30.100.4/30` |
| CORE-SW1-B | F0/24 | EDGE-R1-B | G0/0 | Copper straight-through | Routed `10.31.100.0/30` |
| CORE-SW2-B | F0/24 | EDGE-R1-B | G0/1 | Copper straight-through | Routed `10.31.100.4/30` |
| EDGE-R1 | G0/2 | ISP-R1 | G0/0 | Copper cross-over | Routed `203.0.113.0/30` |
| EDGE-R1-B | G0/2 | ISP-R1-B | G0/0 | Copper cross-over | Routed `203.0.113.4/30` |
| ISP-R1 | G0/2 | ISP-R1-B | G0/1 | Copper cross-over | Routed `203.0.113.8/30` |
| ISP-R1 | G0/1 | INET-SRV | NIC | Copper cross-over | `198.51.100.0/24` |
| ACC-F1-F4 | G0/1 | CORE-SW1 | F0/1-F0/4 | Fiber | Trunk native 999 |
| ACC-F1-F4 | G0/2 | CORE-SW2 | F0/1-F0/4 | Fiber | Trunk native 999 |
| ACC-SHARED | G0/1 | CORE-SW1 | F0/5 | Fiber | Trunk native 999 |
| ACC-SHARED | G0/2 | CORE-SW2 | F0/5 | Fiber | Trunk native 999 |
| ACC-LIB | G0/1 | CORE-SW1 | F0/6 | Fiber | Trunk native 999 |
| ACC-LIB | G0/2 | CORE-SW2 | F0/6 | Fiber | Trunk native 999 |
| ACC-ASRAMA | G0/1 | CORE-SW1 | F0/7 | Fiber | Trunk native 999 |
| ACC-ASRAMA | G0/2 | CORE-SW2 | F0/7 | Fiber | Trunk native 999 |
| ACC-F1-B-F4-B | G0/1 | CORE-SW1-B | F0/1-F0/4 | Single-mode fiber | Trunk native 999 |
| ACC-F1-B-F4-B | G0/2 | CORE-SW2-B | F0/1-F0/4 | Single-mode fiber | Trunk native 999 |
| ACC-SHARED-B | G0/1 | CORE-SW1-B | F0/5 | Single-mode fiber | Trunk native 999 |
| ACC-SHARED-B | G0/2 | CORE-SW2-B | F0/5 | Single-mode fiber | Trunk native 999 |
| ACC-ASRAMA-B | G0/1 | CORE-SW1-B | F0/6 | Single-mode fiber | Trunk native 999 |
| ACC-ASRAMA-B | G0/2 | CORE-SW2-B | F0/6 | Single-mode fiber | Trunk native 999 |
| ACC-LAUT-B | G0/1 | CORE-SW1-B | F0/7 | Single-mode fiber | Single uplink, trunk native 999 |

## 6. Access Switch Port Maps

### 6.1 ACC-SHARED (Campus A)

| Port | Connect To | Mode | VLAN / Notes |
|---|---|---|---|
| G0/1, G0/2 | CORE-SW1 F0/5, CORE-SW2 F0/5 | Trunk | Native 999, allowed 50,60,70,71,80,90,95,99 + Wi-Fi VLANs |
| F0/1 | DHCP-DNS-SRV | Access | VLAN 70, DHCP snooping trust |
| F0/2 | WLC | Trunk | Native 99, allowed 11,21,31,41,61,80,90,99,150; DHCP snooping trust |
| F0/3 | PC-ADMIN | Access | VLAN 50, port security |
| F0/4 | PC-LIB | Access | VLAN 60, port security |
| F0/5, F0/6, F0/10, F0/11 | APs (rektorat/IT) | Access | VLAN 95, PortFast + BPDU Guard |
| F0/7 | WEB-SRV | Access | VLAN 70 |
| F0/8 | PC-MGMT | Access | VLAN 99, port security |
| F0/9 | DMZ-SRV | Access | VLAN 71 |
| F0/12 | OPS-SRV (reserved) | Access | VLAN 70, shutdown |
| F0/13-F0/24 | Unused | Access | VLAN 998, shutdown |

### 6.2 ACC-LIB (Campus A)

| Port | Connect To | Mode | VLAN |
|---|---|---|---|
| G0/1, G0/2 | CORE-SW1 F0/6, CORE-SW2 F0/6 | Trunk | Native 999, allowed 60,95,99 |
| F0/1-F0/6 | Library APs | Access | VLAN 95 |
| F0/7-F0/20 | Library PCs | Access | VLAN 60 |
| F0/21-F0/24 | Unused | Access | VLAN 998, shutdown |

### 6.3 ACC-ASRAMA (Campus A)

| Port | Connect To | Mode | VLAN |
|---|---|---|---|
| G0/1, G0/2 | CORE-SW1 F0/7, CORE-SW2 F0/7 | Trunk | Native 999, allowed 95,99 |
| F0/1-F0/6 | Dormitory APs | Access | VLAN 95 |
| F0/7-F0/24 | Unused | Access | VLAN 998, shutdown |

### 6.4 Faculty Switches (both campuses)

| Port | Connect To | Mode | VLAN |
|---|---|---|---|
| G0/1 | First core | Trunk | Native 999, allowed local VLAN + 95,99; on Campus A, ACC-F1 adds 110 and ACC-F2 adds 120 |
| G0/2 | Second core | Trunk | Native 999, allowed local VLAN + 95,99; on Campus A, ACC-F1 adds 110 and ACC-F2 adds 120 |
| F0/1-F0/10 | Faculty APs | Access | VLAN 95 |
| F0/11-F0/19 | Staff and lab PCs | Access | Local faculty VLAN (10, 20, 30, or 40) |
| F0/20 | Special lab | Access | VLAN 110 (FTIM) or 120 (FTDS); otherwise local VLAN |
| F0/21-F0/24 | Unused | Access | VLAN 998, shutdown |

### 6.5 ACC-SHARED-B (Campus B)

| Port | Connect To | Mode | VLAN |
|---|---|---|---|
| G0/1, G0/2 | CORE-SW1-B F0/5, CORE-SW2-B F0/5 | Trunk | Native 999, allowed 50,60,70,80,90,95,99 + Wi-Fi VLANs |
| F0/1 | DHCP-DNS-SRV-B | Access | VLAN 70 |
| F0/2 | WLC-B | Trunk | Native 99, allowed 11,21,31,41,61,80,90,99,150,151 |
| F0/3 | PC-ADMIN | Access | VLAN 50 |
| F0/4 | PC-LIB | Access | VLAN 60 |
| F0/5, F0/6, F0/10-F0/17 | APs (building + outdoor) | Access | VLAN 95 |
| F0/7 | WEB-SRV-B | Access | VLAN 70 |
| F0/8 | PC-MGMT | Access | VLAN 99 |
| F0/9 | OPS-SRV-B (reserved) | Access | VLAN 70, shutdown |
| F0/18-F0/24 | Unused | Access | VLAN 998, shutdown |

### 6.6 ACC-ASRAMA-B and ACC-LAUT-B (Campus B)

| Switch | Port | Connect To | Mode | VLAN |
|---|---|---|---|---|
| ACC-ASRAMA-B | G0/1, G0/2 | CORE-SW1-B F0/6, CORE-SW2-B F0/6 | Trunk | Native 999, allowed 95,99 |
| ACC-ASRAMA-B | F0/1-F0/20 | Dormitory APs | Access | VLAN 95 |
| ACC-ASRAMA-B | F0/21-F0/24 | Unused | Access | VLAN 998, shutdown |
| ACC-LAUT-B | G0/1 | CORE-SW1-B F0/7 | Trunk | Native 999, allowed 115,95,99 |
| ACC-LAUT-B | F0/1 | Sea sensor | Access | VLAN 115 |
| ACC-LAUT-B | F0/2, F0/3 | Sea station APs | Access | VLAN 95 |
| ACC-LAUT-B | F0/4-F0/24 | Unused | Access | VLAN 998, shutdown |

## 7. Core and Edge Port Notes

| Local | Port | Remote | Port | Notes |
|---|---|---|---|---|
| CORE-SW1/SW2 | Po1 (G0/1-G0/2) | each other | Po1 | Allowed VLANs include 100 |
| CORE-SW1/SW2 | F0/1-F0/7 | Access switches | G0/1, G0/2 | Add `spanning-tree guard root` |
| CORE-SW1-B/SW2-B | F0/1-F0/6 | Access switches | G0/1, G0/2 | Add `spanning-tree guard root` |
| CORE-SW1-B | F0/7 | ACC-LAUT-B | G0/1 | Single uplink; still guarded |
| CORE-SW1/SW2 | F0/8-F0/23 | Spare | - | VLAN 998, shutdown |
| ISP-R1 | G0/1 | INET-SRV | NIC | `198.51.100.1/24`, copper cross-over |

## 8. Expansion Slots (Reserved)

| Slot | Reserved for | Where | Notes |
|---|---|---|---|
| OPS-SRV | AAA/RADIUS, Syslog, NTP | `10.30.70.13` / `10.31.70.13`, shared switch F0/12 / F0/9 | Future server |
| DNS-SRV | Dedicated DNS | `10.30.70.11` / `10.31.70.11` | Address stays reserved |
| ACC-SHARED2 | Second shared access switch | CORE F0/8 | Removes the shared-switch SPOF. [VERIFY] the port move from F0/6 to F0/8 |
| Additional APs | Capacity growth | Building stacks | Port count grows with the stack, not with a child switch |
| Core spare ports | Future links | CORE F0/9-F0/23 | VLAN 998, shutdown |

---

**Document Status:** Version 1.5 - Approved physical baseline for two campuses, pending implementation validation.
