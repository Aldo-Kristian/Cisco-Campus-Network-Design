# Logical Topology — 3TIMA Campus Network

| Document Information | Value |
|---|---|
| Project | SRWE Final Project — Class A |
| Scenario | 3TIMA Campus Network |
| Document | Logical Topology Specification |
| Version | 1.0 |
| Date | 18 November 2026 |
| Status | Approved Design Baseline — pending Packet Tracer validation |
| Reference | `project-requirements.md`, `network-architecture.md`, `ipv4-plan.md`, `ipv6-plan.md` |

---

## 1. Purpose

This document defines the logical topology for the 3TIMA Campus Network. It specifies device roles, link types, VLAN and subnet labels, redundancy relationships, and the Layer 2 / Layer 3 boundary.

Use this document as the basis for the draw.io logical diagram and for Packet Tracer logical configuration.

## 2. Logical Topology Diagram

```mermaid
flowchart TB
    ISP["ISP-R1<br/>Simulated Internet"]
    EDGE["EDGE-R1<br/>Campus Edge Router<br/>Static / Default / Floating Static"]

    C1["CORE-SW1<br/>Layer 3 Core<br/>HSRP Active: VLAN 10,30,50,70,90<br/>STP Root Primary: same VLANs"]
    C2["CORE-SW2<br/>Layer 3 Core<br/>HSRP Active: VLAN 20,40,60,80,99<br/>STP Root Primary: same VLANs"]

    C1 <-->|"LACP EtherChannel Po1<br/>Layer 2 Trunk<br/>Native VLAN 999"| C2

    EDGE ---|"Routed /30<br/>10.30.100.0/30<br/>CORE-SW1: .1 / EDGE: .2"| C1
    EDGE ---|"Routed /30<br/>10.30.100.4/30<br/>CORE-SW2: .5 / EDGE: .6"| C2
    ISP ---|"Routed link /30 or /24"| EDGE

    subgraph ACCESS["Access Layer — Layer 2"]
        A1["ACC-F1<br/>Faculty A<br/>VLAN 10<br/>10.30.10.0/24"]
        A2["ACC-F2<br/>Faculty B<br/>VLAN 20<br/>10.30.20.0/24"]
        A3["ACC-F3<br/>Faculty C<br/>VLAN 30<br/>10.30.30.0/24"]
        A4["ACC-F4<br/>Faculty D<br/>VLAN 40<br/>10.30.40.0/24"]
        AS["ACC-SHARED<br/>Admin, Library, Server, WLAN<br/>VLAN 50,60,70,80,90,99"]
    end

    C1 ---|"Trunk<br/>Native VLAN 999"| A1
    C2 ---|"Trunk<br/>Native VLAN 999"| A1
    C1 ---|"Trunk"| A2
    C2 ---|"Trunk"| A2
    C1 ---|"Trunk"| A3
    C2 ---|"Trunk"| A3
    C1 ---|"Trunk"| A4
    C2 ---|"Trunk"| A4
    C1 ---|"Trunk"| AS
    C2 ---|"Trunk"| AS

    subgraph SHARED["Shared Services — VLANs"]
        DHCP["DHCPv4 Server<br/>VLAN 70<br/>10.30.70.10/24"]
        DNS["DNS Reserved<br/>10.30.70.11"]
        WLC["WLC<br/>Management VLAN 99<br/>10.30.99.20"]
        AP1["AP-1<br/>Management VLAN 99"]
        AP2["AP-2<br/>Management VLAN 99"]
        CORP["Corporate SSID<br/>VLAN 90<br/>10.30.90.0/24"]
        GUEST["Guest SSID<br/>VLAN 80<br/>10.30.80.0/24"]
        ADMIN["Administration<br/>VLAN 50<br/>10.30.50.0/24"]
        LIB["Library<br/>VLAN 60<br/>10.30.60.0/24"]
    end

    AS --- DHCP
    AS --- DNS
    AS --- WLC
    AS --- ADMIN
    AS --- LIB
    WLC --- AP1
    WLC --- AP2
    AP1 --- CORP
    AP1 --- GUEST
    AP2 --- CORP
    AP2 --- GUEST

    subgraph ENDPOINTS["Endpoints"]
        PC1["Faculty A PC"]
        PC2["Faculty B PC"]
        PC3["Faculty C PC"]
        PC4["Faculty D PC"]
        PC5["Admin PC"]
        PC6["Library PC"]
        LAP1["Corporate Laptop"]
        LAP2["Guest Laptop"]
    end

    A1 --- PC1
    A2 --- PC2
    A3 --- PC3
    A4 --- PC4
    AS --- PC5
    AS --- PC6
    CORP --- LAP1
    GUEST --- LAP2