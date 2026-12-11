# Physical Topology - 3TIMA Campus Network

> **Singkatan:** WLC = Wireless LAN Controller (pengendali Wi-Fi); VLAN = Virtual Local Area Network; ACL = Access Control List (daftar kendali akses); DHCP = Dynamic Host Configuration Protocol; DNS = Domain Name System; HSRP = Hot Standby Router Protocol; DMZ = Demilitarized Zone (zona terisolasi); PoE = Power over Ethernet; PLC = Programmable Logic Controller; SSID = Service Set Identifier (nama Wi-Fi).

| Document Information | Value |
|---|---|
| Project | SRWE Final Project - Class A |
| Scenario | 3TIMA Campus Network |
| Document | Physical Topology and Port Allocation Specification |
| Version | 1.5 |
| Date | 5 December 2026 |
| Status | Approved physical baseline for two campuses; pending Packet Tracer validation |
| Reference | `project-requirements.md` 1.4, `network-architecture.md`, `logical-topology.md`, `vlan-ip-plan.md`, `00-Foundation/03-perbedaan-kampus.md`, `00-Foundation/04-wireless.md` |

Formatted master: `physical-topology.tex`

---

## 1. Purpose

This document defines the physical topology, building and rack layout, cabling requirements, AP placement, and port allocation matrix for both 3TIMA campuses.

Use this document to build the Packet Tracer physical workspace and to draw the physical topology diagram. Fiber, floors, IDF rooms, and outdoor APs are documented only; they are not configured in Packet Tracer.

## 2. Land and Building Form

The land figures are planning assumptions, not official data.

| Aspect | Batam (Batam) | Tanjungpinang (Tanjungpinang) |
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
| **Batam - Main Building MDF / Server Room** | Batam-Core-1, Batam-Core-2, Batam-Edge, Batam-ISP, Internet-Simulasi, racks, UPS, patch panels | Core-to-core LACP EtherChannel, core-to-edge routed links, ISP link |
| **Batam - Faculty Buildings IDF** | Batam-Access-FTIM (FTIM), Batam-Access-FTDS (FTDS), Batam-Access-FMPL (FMPL), Batam-Access-FBPI (FBPI) | Fiber backbone from MDF; Cat6 to endpoints; 10 APs per building on VLAN 95 |
| **Batam - Shared Services IDF** | Batam-Access-Rektorat-IT, Batam-Server-DHCP-DNS, Batam-Server-Web-Portal, Batam-Server-Portal-Riset-DMZ, Batam-PC-Pengelola-Jaringan, WLC, APs | Fiber backbone; WLC trunk native 99; servers and APs on short drops |
| **Batam - Library IDF** | Batam-Access-Perpustakaan, library PCs, 6 APs | Fiber backbone; VLAN 60, 95, 99 |
| **Batam - Dormitory IDF** | Batam-Access-Asrama, 6 APs | Fiber backbone; VLAN 95, 99 |
| **Tanjungpinang - Main Building MDF / Server Room** | Tanjungpinang-Core-1, Tanjungpinang-Core-2, Tanjungpinang-Edge, Tanjungpinang-ISP, racks, UPS, patch panels | Core-to-core LACP EtherChannel, core-to-edge routed links, ISP link |
| **Tanjungpinang - Faculty Buildings IDF** | Tanjungpinang-Access-FKP (FKP), Tanjungpinang-Access-FPP (FPP), Tanjungpinang-Access-FAPP (FAPP), Tanjungpinang-Access-FKBM (FKBM) | Single-mode fiber backbone; 10 APs per building on VLAN 95 |
| **Tanjungpinang - Shared Services IDF** | Tanjungpinang-Access-Rektorat-IT, Tanjungpinang-Server-DHCP-DNS, Tanjungpinang-Server-Web-Portal, Batam-PC-Pengelola-Jaringan, Tanjungpinang-WLC, APs | Single-mode fiber; WLC trunk native 99; 10 APs (6 building + 4 outdoor) |
| **Tanjungpinang - Dormitory IDF** | Tanjungpinang-Access-Asrama, 20 APs | Single-mode fiber; VLAN 95, 99 |
| **Tanjungpinang - Sea Station IDF** | Tanjungpinang-Access-Stasiun-Laut, sensor, 2 APs | Single link to Tanjungpinang-Core-1; VLAN 115, 95, 99 |
| **Wireless** | APs in every building | 2960-24TT is not PoE; AP power is a documented limitation |

## 4. Physical Topology Diagram

```mermaid
flowchart TB
    subgraph CAMPUS_A["Batam - Batam"]
        subgraph MDF_A["Main Building - MDF"]
            CORE1["Batam-Core-1"]
            CORE2["Batam-Core-2"]
            EDGE["Batam-Edge"]
            ISP["Batam-ISP"]
            INET["Internet-Simulasi"]
        end
        subgraph F_A["Faculty Buildings"]
            FTIM["Batam-Access-FTIM FTIM<br/>10 APs"]
            FTDS["Batam-Access-FTDS FTDS<br/>10 APs"]
            FMPL["Batam-Access-FMPL FMPL<br/>10 APs"]
            FBPI["Batam-Access-FBPI FBPI<br/>10 APs"]
        end
        subgraph SH_A["Shared Services"]
            AS["Batam-Access-Rektorat-IT<br/>4 APs"]
            AL["Batam-Access-Perpustakaan<br/>6 APs"]
            AA["Batam-Access-Asrama<br/>6 APs"]
        end
    end

    subgraph CAMPUS_B["Tanjungpinang - Tanjungpinang"]
        subgraph MDF_B["Main Building - MDF"]
            CORE1B["Tanjungpinang-Core-1"]
            CORE2B["Tanjungpinang-Core-2"]
            EDGEB["Tanjungpinang-Edge"]
            ISPB["Tanjungpinang-ISP"]
        end
        subgraph F_B["Faculty Buildings"]
            F1B["Tanjungpinang-Access-FKP FKP<br/>10 APs"]
            F2B["Tanjungpinang-Access-FPP FPP<br/>10 APs"]
            F3B["Tanjungpinang-Access-FAPP FAPP<br/>10 APs"]
            F4B["Tanjungpinang-Access-FKBM FKBM<br/>10 APs"]
        end
        subgraph SH_B["Shared Services"]
            ASB["Tanjungpinang-Access-Rektorat-IT<br/>10 APs"]
            BAB["Tanjungpinang-Access-Asrama<br/>20 APs"]
            BLB["Tanjungpinang-Access-Stasiun-Laut<br/>2 APs"]
        end
    end

    INET --- ISP
    ISP --- EDGE
    EDGE --- CORE1
    EDGE --- CORE2
    CORE1 --- CORE2
    CORE1 --- FTIM
    CORE2 --- FTIM
    CORE1 --- FTDS
    CORE2 --- FTDS
    CORE1 --- FMPL
    CORE2 --- FMPL
    CORE1 --- FBPI
    CORE2 --- FBPI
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
    CORE1B --- FTIMB
    CORE2B --- FTIMB
    CORE1B --- FTDSB
    CORE2B --- FTDSB
    CORE1B --- FMPLB
    CORE2B --- FMPLB
    CORE1B --- FBPIB
    CORE2B --- FBPIB
    CORE1B --- ASB
    CORE2B --- ASB
    CORE1B --- BAB
    CORE2B --- BAB
    CORE1B ---|"single uplink"| BLB
```

## 5. Cable Table

| Local | Port | Remote | Port | Cable Type | Notes |
|---|---|---|---|---|---|
| Batam-Core-1 | G0/1-G0/2 | Batam-Core-2 | G0/1-G0/2 | Copper cross-over | LACP Po1, carries VLAN 100 |
| Tanjungpinang-Core-1 | G0/1-G0/2 | Tanjungpinang-Core-2 | G0/1-G0/2 | Copper cross-over | LACP Po1, carries VLAN 100 |
| Batam-Core-1 | F0/24 | Batam-Edge | G0/0 | Copper straight-through | Routed `10.30.100.0/30` |
| Batam-Core-2 | F0/24 | Batam-Edge | G0/1 | Copper straight-through | Routed `10.30.100.4/30` |
| Tanjungpinang-Core-1 | F0/24 | Tanjungpinang-Edge | G0/0 | Copper straight-through | Routed `10.31.100.0/30` |
| Tanjungpinang-Core-2 | F0/24 | Tanjungpinang-Edge | G0/1 | Copper straight-through | Routed `10.31.100.4/30` |
| Batam-Edge | G0/2 | Batam-ISP | G0/0 | Copper cross-over | Routed `203.0.113.0/30` |
| Tanjungpinang-Edge | G0/2 | Tanjungpinang-ISP | G0/0 | Copper cross-over | Routed `203.0.113.4/30` |
| Batam-ISP | G0/2 | Tanjungpinang-ISP | G0/1 | Copper cross-over | Routed `203.0.113.8/30` |
| Batam-ISP | G0/1 | Internet-Simulasi | NIC | Copper cross-over | `198.51.100.0/24` |
| Batam-Access-FTIM-F4 | G0/1 | Batam-Core-1 | F0/1-F0/4 | Fiber | Trunk native 999 |
| Batam-Access-FTIM-F4 | G0/2 | Batam-Core-2 | F0/1-F0/4 | Fiber | Trunk native 999 |
| Batam-Access-Rektorat-IT | G0/1 | Batam-Core-1 | F0/5 | Fiber | Trunk native 999 |
| Batam-Access-Rektorat-IT | G0/2 | Batam-Core-2 | F0/5 | Fiber | Trunk native 999 |
| Batam-Access-Perpustakaan | G0/1 | Batam-Core-1 | F0/6 | Fiber | Trunk native 999 |
| Batam-Access-Perpustakaan | G0/2 | Batam-Core-2 | F0/6 | Fiber | Trunk native 999 |
| Batam-Access-Asrama | G0/1 | Batam-Core-1 | F0/7 | Fiber | Trunk native 999 |
| Batam-Access-Asrama | G0/2 | Batam-Core-2 | F0/7 | Fiber | Trunk native 999 |
| Tanjungpinang-Access-FKP-Tanjungpinang-Access-FKBM | G0/1 | Tanjungpinang-Core-1 | F0/1-F0/4 | Single-mode fiber | Trunk native 999 |
| Tanjungpinang-Access-FKP-Tanjungpinang-Access-FKBM | G0/2 | Tanjungpinang-Core-2 | F0/1-F0/4 | Single-mode fiber | Trunk native 999 |
| Tanjungpinang-Access-Rektorat-IT | G0/1 | Tanjungpinang-Core-1 | F0/5 | Single-mode fiber | Trunk native 999 |
| Tanjungpinang-Access-Rektorat-IT | G0/2 | Tanjungpinang-Core-2 | F0/5 | Single-mode fiber | Trunk native 999 |
| Tanjungpinang-Access-Asrama | G0/1 | Tanjungpinang-Core-1 | F0/6 | Single-mode fiber | Trunk native 999 |
| Tanjungpinang-Access-Asrama | G0/2 | Tanjungpinang-Core-2 | F0/6 | Single-mode fiber | Trunk native 999 |
| Tanjungpinang-Access-Stasiun-Laut | G0/1 | Tanjungpinang-Core-1 | F0/7 | Single-mode fiber | Single uplink, trunk native 999 |

## 6. Access Switch Port Maps

### 6.1 Batam-Access-Rektorat-IT (Batam)

| Port | Connect To | Mode | VLAN / Notes |
|---|---|---|---|
| G0/1, G0/2 | Batam-Core-1 F0/5, Batam-Core-2 F0/5 | Trunk | Native 999, allowed 50,60,70,71,80,90,95,99 + Wi-Fi VLANs |
| F0/1 | Batam-Server-DHCP-DNS | Access | VLAN 70, DHCP snooping trust |
| F0/2 | WLC | Trunk | Native 99, allowed 11,21,31,41,61,80,90,99,150; DHCP snooping trust |
| F0/3 | Batam-PC-Administrasi-Kampus | Access | VLAN 50, port security |
| F0/4 | Batam-PC-Perpustakaan | Access | VLAN 60, port security |
| F0/5, F0/6, F0/10, F0/11 | APs (rektorat/IT) | Access | VLAN 95, PortFast + BPDU Guard |
| F0/7 | Batam-Server-Web-Portal | Access | VLAN 70 |
| F0/8 | Batam-PC-Pengelola-Jaringan | Access | VLAN 99, port security |
| F0/9 | Batam-Server-Portal-Riset-DMZ | Access | VLAN 71 |
| F0/12 | Batam-Server-Operasional (reserved) | Access | VLAN 70, shutdown |
| F0/13-F0/24 | Unused | Access | VLAN 998, shutdown |

### 6.2 Batam-Access-Perpustakaan (Batam)

| Port | Connect To | Mode | VLAN |
|---|---|---|---|
| G0/1, G0/2 | Batam-Core-1 F0/6, Batam-Core-2 F0/6 | Trunk | Native 999, allowed 60,95,99 |
| F0/1-F0/6 | Library APs | Access | VLAN 95 |
| F0/7-F0/20 | Library PCs | Access | VLAN 60 |
| F0/21-F0/24 | Unused | Access | VLAN 998, shutdown |

### 6.3 Batam-Access-Asrama (Batam)

| Port | Connect To | Mode | VLAN |
|---|---|---|---|
| G0/1, G0/2 | Batam-Core-1 F0/7, Batam-Core-2 F0/7 | Trunk | Native 999, allowed 95,99 |
| F0/1-F0/6 | Dormitory APs | Access | VLAN 95 |
| F0/7-F0/24 | Unused | Access | VLAN 998, shutdown |

### 6.4 Faculty Switches (both campuses)

| Port | Connect To | Mode | VLAN |
|---|---|---|---|
| G0/1 | First core | Trunk | Native 999, allowed local VLAN + 95,99; on Batam, Batam-Access-FTIM adds 110 and Batam-Access-FTDS adds 120 |
| G0/2 | Second core | Trunk | Native 999, allowed local VLAN + 95,99; on Batam, Batam-Access-FTIM adds 110 and Batam-Access-FTDS adds 120 |
| F0/1-F0/10 | Faculty APs | Access | VLAN 95 |
| F0/11-F0/19 | Staff and lab PCs | Access | Local faculty VLAN (10, 20, 30, or 40) |
| F0/20 | Special lab | Access | VLAN 110 (FTIM) or 120 (FTDS); otherwise local VLAN |
| F0/21-F0/24 | Unused | Access | VLAN 998, shutdown |

### 6.5 Tanjungpinang-Access-Rektorat-IT (Tanjungpinang)

| Port | Connect To | Mode | VLAN |
|---|---|---|---|
| G0/1, G0/2 | Tanjungpinang-Core-1 F0/5, Tanjungpinang-Core-2 F0/5 | Trunk | Native 999, allowed 50,60,70,80,90,95,99 + Wi-Fi VLANs |
| F0/1 | Tanjungpinang-Server-DHCP-DNS | Access | VLAN 70 |
| F0/2 | Tanjungpinang-WLC | Trunk | Native 99, allowed 11,21,31,41,61,80,90,99,150,151 |
| F0/3 | Batam-PC-Administrasi-Kampus | Access | VLAN 50 |
| F0/4 | Batam-PC-Perpustakaan | Access | VLAN 60 |
| F0/5, F0/6, F0/10-F0/17 | APs (building + outdoor) | Access | VLAN 95 |
| F0/7 | Tanjungpinang-Server-Web-Portal | Access | VLAN 70 |
| F0/8 | Batam-PC-Pengelola-Jaringan | Access | VLAN 99 |
| F0/9 | Tanjungpinang-Server-Operasional (reserved) | Access | VLAN 70, shutdown |
| F0/18-F0/24 | Unused | Access | VLAN 998, shutdown |

### 6.6 Tanjungpinang-Access-Asrama and Tanjungpinang-Access-Stasiun-Laut (Tanjungpinang)

| Switch | Port | Connect To | Mode | VLAN |
|---|---|---|---|---|
| Tanjungpinang-Access-Asrama | G0/1, G0/2 | Tanjungpinang-Core-1 F0/6, Tanjungpinang-Core-2 F0/6 | Trunk | Native 999, allowed 95,99 |
| Tanjungpinang-Access-Asrama | F0/1-F0/20 | Dormitory APs | Access | VLAN 95 |
| Tanjungpinang-Access-Asrama | F0/21-F0/24 | Unused | Access | VLAN 998, shutdown |
| Tanjungpinang-Access-Stasiun-Laut | G0/1 | Tanjungpinang-Core-1 F0/7 | Trunk | Native 999, allowed 115,95,99 |
| Tanjungpinang-Access-Stasiun-Laut | F0/1 | Sea sensor | Access | VLAN 115 |
| Tanjungpinang-Access-Stasiun-Laut | F0/2, F0/3 | Sea station APs | Access | VLAN 95 |
| Tanjungpinang-Access-Stasiun-Laut | F0/4-F0/24 | Unused | Access | VLAN 998, shutdown |

## 7. Core and Edge Port Notes

| Local | Port | Remote | Port | Notes |
|---|---|---|---|---|
| Batam-Core-1/SW2 | Po1 (G0/1-G0/2) | each other | Po1 | Allowed VLANs include 100 |
| Batam-Core-1/SW2 | F0/1-F0/7 | Access switches | G0/1, G0/2 | Add `spanning-tree guard root` |
| Tanjungpinang-Core-1/Tanjungpinang-Core-2 | F0/1-F0/6 | Access switches | G0/1, G0/2 | Add `spanning-tree guard root` |
| Tanjungpinang-Core-1 | F0/7 | Tanjungpinang-Access-Stasiun-Laut | G0/1 | Single uplink; still guarded |
| Batam-Core-1/SW2 | F0/8-F0/23 | Spare | - | VLAN 998, shutdown |
| Batam-ISP | G0/1 | Internet-Simulasi | NIC | `198.51.100.1/24`, copper cross-over |

## 8. Expansion Slots (Reserved)

| Slot | Reserved for | Where | Notes |
|---|---|---|---|
| Batam-Server-Operasional | AAA/RADIUS, Syslog, NTP | `10.30.70.13` / `10.31.70.13`, shared switch F0/12 / F0/9 | Future server |
| DNS-SRV | Dedicated DNS | `10.30.70.11` / `10.31.70.11` | Address stays reserved |
| Batam-Access-Rektorat-IT-2 | Second shared access switch | CORE F0/8 | Removes the shared-switch SPOF. [VERIFY] the port move from F0/6 to F0/8 |
| Additional APs | Capacity growth | Building stacks | Port count grows with the stack, not with a child switch |
| Core spare ports | Future links | CORE F0/9-F0/23 | VLAN 998, shutdown |

---

**Document Status:** Version 1.5 - Approved physical baseline for two campuses, pending implementation validation.
