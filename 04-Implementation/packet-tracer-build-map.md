# Packet Tracer Build Map — 3TIMA Campus Network

| Document Information | Value |
|---|---|
| Project | SRWE Final Project — Class A |
| Scenario | 3TIMA Campus Network |
| Document | Packet Tracer Build Map |
| Version | 1.0 |
| Date | 18 November 2026 |
| Status | Implementation Draft — pending Packet Tracer model validation |
| Reference | `logical-topology.md`, `physical-topology.md`, `network-architecture.md`, `project-requirements.md` |

---

## 1. Purpose

This document defines the Packet Tracer device models, exact port assignments, cable types, connection diagram, and build order for the 3TIMA Campus Network.

It is the implementation companion to:

- `logical-topology.md` — logical design, VLAN/HSRP/STP roles.
- `physical-topology.md` — building layout and placeholder port allocation.
- `network-architecture.md` — architecture principles and device roles.

A feature is not considered implemented until it is configured and verified in Packet Tracer with evidence.

## 2. Validation Warning

Before building the full topology, validate the following in your Packet Tracer version:

1. `Cisco 3560-24PS` supports HSRP (`standby ?` in interface configuration).
2. `Cisco 3560-24PS` supports `no switchport` on `F0/24` to create a routed port.
3. `Cisco 2960-24TT` supports trunking, Rapid PVST+, port security, and the required STP behavior.
4. `WLC-PT` supports the required SSID and VLAN mapping in your PT version.

If a feature is unsupported, record it as a limitation and document the production-design alternative. Do not claim a feature is implemented unless it is verified.

## 3. Device Inventory — Packet Tracer Models

| PT Device Name | Packet Tracer Model | Role |
|---|---|---|
| CORE-SW1 | Cisco 3560-24PS | Layer 3 Core / HSRP / SVI |
| CORE-SW2 | Cisco 3560-24PS | Layer 3 Core / HSRP / SVI |
| ACC-F1 | Cisco 2960-24TT | Faculty A access |
| ACC-F2 | Cisco 2960-24TT | Faculty B access |
| ACC-F3 | Cisco 2960-24TT | Faculty C access |
| ACC-F4 | Cisco 2960-24TT | Faculty D access |
| ACC-SHARED | Cisco 2960-24TT | Admin / Library / Server / WLAN access |
| EDGE-R1 | Cisco 2911 | Campus edge router |
| ISP-R1 | Cisco 2911 | Simulated ISP |
| DHCP-DNS-SRV | Server-PT | DHCPv4 server / DNS reservation |
| WLC | WLC-PT | Wireless LAN Controller |
| AP-1 | AccessPoint-PT | Faculty A wireless |
| AP-2 | AccessPoint-PT | Faculty B wireless |
| PC-F1 | PC-PT | Faculty A endpoint |
| PC-F2 | PC-PT | Faculty B endpoint |
| PC-F3 | PC-PT | Faculty C endpoint |
| PC-F4 | PC-PT | Faculty D endpoint |
| PC-ADMIN | PC-PT | Administration endpoint |
| PC-LIB | PC-PT | Library endpoint |
| LAP-CORP | Laptop-PT | Corporate WLAN client |
| LAP-GUEST | Laptop-PT | Guest WLAN client |

## 4. Packet Tracer Connection Diagram

```mermaid
flowchart TB
    ISP["ISP-R1 2911<br/>G0/0"]
    EDGE["EDGE-R1 2911<br/>G0/0<br/>G0/1<br/>G0/2"]

    C1["CORE-SW1 3560-24PS<br/>G0/1-G0/2 = Po1 LACP<br/>F0/1-F0/5 = access trunks<br/>F0/24 = routed to EDGE"]
    C2["CORE-SW2 3560-24PS<br/>G0/1-G0/2 = Po1 LACP<br/>F0/1-F0/5 = access trunks<br/>F0/24 = routed to EDGE"]

    C1 ---|"G0/1 <-> G0/1<br/>LACP member"| C2
    C1 ---|"G0/2 <-> G0/2<br/>LACP member"| C2

    C1 ---|"F0/24 <-> G0/0<br/>Routed /30<br/>10.30.100.0/30"| EDGE
    C2 ---|"F0/24 <-> G0/1<br/>Routed /30<br/>10.30.100.4/30"| EDGE
    EDGE ---|"G0/2 <-> G0/0<br/>10.30.200.0/30"| ISP

    A1["ACC-F1 2960-24TT<br/>G0/1,G0/2 uplinks"]
    A2["ACC-F2 2960-24TT<br/>G0/1,G0/2 uplinks"]
    A3["ACC-F3 2960-24TT<br/>G0/1,G0/2 uplinks"]
    A4["ACC-F4 2960-24TT<br/>G0/1,G0/2 uplinks"]
    AS["ACC-SHARED 2960-24TT<br/>G0/1,G0/2 uplinks"]

    C1 ---|"F0/1"| A1
    C2 ---|"F0/1"| A1
    C1 ---|"F0/2"| A2
    C2 ---|"F0/2"| A2
    C1 ---|"F0/3"| A3
    C2 ---|"F0/3"| A3
    C1 ---|"F0/4"| A4
    C2 ---|"F0/4"| A4
    C1 ---|"F0/5"| AS
    C2 ---|"F0/5"| AS

    A1 --- PC1["PC-F1<br/>F0/1 VLAN 10"]
    A2 --- PC2["PC-F2<br/>F0/1 VLAN 20"]
    A3 --- PC3["PC-F3<br/>F0/1 VLAN 30"]
    A4 --- PC4["PC-F4<br/>F0/1 VLAN 40"]

    AS --- SRV["DHCP-DNS-SRV<br/>F0/1 VLAN 70"]
    AS --- WLC["WLC<br/>Port VLAN 99"]
    AS --- PADM["PC-ADMIN<br/>F0/3 VLAN 50"]
    AS --- PLIB["PC-LIB<br/>F0/4 VLAN 60"]
    AS --- AP1["AP-1<br/>F0/5 VLAN 99"]
    AS --- AP2["AP-2<br/>F0/6 VLAN 99"]

    AP1 -.-> LAPC["LAP-CORP<br/>SSID VLAN 90"]
    AP1 -.-> LAPG["LAP-GUEST<br/>SSID VLAN 80"]
    AP2 -.-> LAPC
    AP2 -.-> LAPG
```

## 5. Core and Edge Port Map

| Local Device | Local Port | Remote Device | Remote Port | Link Type | Notes |
|---|---|---|---|---|---|
| CORE-SW1 | G0/1 | CORE-SW2 | G0/1 | LACP member | Port-Channel 1 |
| CORE-SW1 | G0/2 | CORE-SW2 | G0/2 | LACP member | Port-Channel 1 |
| CORE-SW1 | F0/24 | EDGE-R1 | G0/0 | Routed `/30` | CORE `10.30.100.1/30`, EDGE `.2` |
| CORE-SW2 | F0/24 | EDGE-R1 | G0/1 | Routed `/30` | CORE `10.30.100.5/30`, EDGE `.6` |
| EDGE-R1 | G0/2 | ISP-R1 | G0/0 | Routed | Example `10.30.200.0/30` |
| CORE-SW1 | F0/1 | ACC-F1 | G0/1 | Trunk | Native VLAN 999 |
| CORE-SW1 | F0/2 | ACC-F2 | G0/1 | Trunk | Native VLAN 999 |
| CORE-SW1 | F0/3 | ACC-F3 | G0/1 | Trunk | Native VLAN 999 |
| CORE-SW1 | F0/4 | ACC-F4 | G0/1 | Trunk | Native VLAN 999 |
| CORE-SW1 | F0/5 | ACC-SHARED | G0/1 | Trunk | Native VLAN 999 |
| CORE-SW2 | F0/1 | ACC-F1 | G0/2 | Trunk | Native VLAN 999 |
| CORE-SW2 | F0/2 | ACC-F2 | G0/2 | Trunk | Native VLAN 999 |
| CORE-SW2 | F0/3 | ACC-F3 | G0/2 | Trunk | Native VLAN 999 |
| CORE-SW2 | F0/4 | ACC-F4 | G0/2 | Trunk | Native VLAN 999 |
| CORE-SW2 | F0/5 | ACC-SHARED | G0/2 | Trunk | Native VLAN 999 |

**Why `F0/24` for Edge?**  
The `Cisco 3560-24PS` has only two Gigabit ports, and both are used for the Core-to-Core LACP EtherChannel. Use `F0/24` as a routed port with `no switchport`.

## 6. Access Switch Port Map

### 6.1 ACC-F1 — Faculty A

| Port | Connect To | Mode | VLAN / Notes |
|---|---|---|---|
| G0/1 | CORE-SW1 F0/1 | Trunk | Native 999 |
| G0/2 | CORE-SW2 F0/1 | Trunk | Native 999 |
| F0/1 | PC-F1 | Access | VLAN 10 |
| F0/2–F0/20 | Faculty A endpoints | Access | VLAN 10, port security |
| F0/21–F0/24 | Unused | Access | VLAN 998, shutdown |

### 6.2 ACC-F2 — Faculty B

| Port | Connect To | Mode | VLAN / Notes |
|---|---|---|---|
| G0/1 | CORE-SW1 F0/2 | Trunk | Native 999 |
| G0/2 | CORE-SW2 F0/2 | Trunk | Native 999 |
| F0/1 | PC-F2 | Access | VLAN 20 |
| F0/2–F0/20 | Faculty B endpoints | Access | VLAN 20, port security |
| F0/21–F0/24 | Unused | Access | VLAN 998, shutdown |

### 6.3 ACC-F3 — Faculty C

| Port | Connect To | Mode | VLAN / Notes |
|---|---|---|---|
| G0/1 | CORE-SW1 F0/3 | Trunk | Native 999 |
| G0/2 | CORE-SW2 F0/3 | Trunk | Native 999 |
| F0/1 | PC-F3 | Access | VLAN 30 |
| F0/2–F0/20 | Faculty C endpoints | Access | VLAN 30, port security |
| F0/21–F0/24 | Unused | Access | VLAN 998, shutdown |

### 6.4 ACC-F4 — Faculty D

| Port | Connect To | Mode | VLAN / Notes |
|---|---|---|---|
| G0/1 | CORE-SW1 F0/4 | Trunk | Native 999 |
| G0/2 | CORE-SW2 F0/4 | Trunk | Native 999 |
| F0/1 | PC-F4 | Access | VLAN 40 |
| F0/2–F0/20 | Faculty D endpoints | Access | VLAN 40, port security |
| F0/21–F0/24 | Unused | Access | VLAN 998, shutdown |

### 6.5 ACC-SHARED — Shared Services and WLAN

| Port | Connect To | Mode | VLAN / Notes |
|---|---|---|---|
| G0/1 | CORE-SW1 F0/5 | Trunk | Native 999 |
| G0/2 | CORE-SW2 F0/5 | Trunk | Native 999 |
| F0/1 | DHCP-DNS-SRV | Access | VLAN 70 |
| F0/2 | WLC management port | Access | VLAN 99 |
| F0/3 | PC-ADMIN | Access | VLAN 50 |
| F0/4 | PC-LIB | Access | VLAN 60 |
| F0/5 | AP-1 Ethernet port | Access | VLAN 99 |
| F0/6 | AP-2 Ethernet port | Access | VLAN 99 |
| F0/7–F0/24 | Unused / future | Access | VLAN 998, shutdown |

## 7. Cable Types in Packet Tracer

| Link | Cable |
|---|---|
| Switch ↔ Switch | Copper cross-over |
| Switch ↔ Router | Copper straight-through |
| Router ↔ Router | Copper cross-over |
| Switch ↔ PC / Server | Copper straight-through |
| AP ↔ Laptop | Wireless |

If a link does not come up in Packet Tracer, try the other copper cable type. Some PT versions behave inconsistently with auto-MDIX.

## 8. Build Order in Packet Tracer

1. Place **CORE-SW1**, **CORE-SW2**, **EDGE-R1**, **ISP-R1**.
2. Connect Core-to-Core LACP:
   - `CORE-SW1 G0/1 ↔ CORE-SW2 G0/1`
   - `CORE-SW1 G0/2 ↔ CORE-SW2 G0/2`
3. Connect Core-to-Edge routed links:
   - `CORE-SW1 F0/24 ↔ EDGE-R1 G0/0`
   - `CORE-SW2 F0/24 ↔ EDGE-R1 G0/1`
4. Connect `EDGE-R1 G0/2 ↔ ISP-R1 G0/0`.
5. Add **ACC-F1**:
   - `ACC-F1 G0/1 ↔ CORE-SW1 F0/1`
   - `ACC-F1 G0/2 ↔ CORE-SW2 F0/1`
6. Add **PC-F1** to `ACC-F1 F0/1`.
7. Verify link lights and basic reachability before adding the remaining access switches.
8. Add **ACC-F2–F4**, **ACC-SHARED**, server, WLC, APs, and remaining endpoints using the tables above.

Do not configure VLANs, HSRP, DHCP, or security until all physical links are connected and the port map matches this document.

## 9. Implementation Notes

- Do not copy this matrix blindly. Confirm interface counts and supported features on your Packet Tracer device models.
- If a switch has only FastEthernet uplinks, adjust the uplink ports and update this document.
- Do not combine uplinks from one Access switch to two independent Core switches into one EtherChannel.
- The Core-to-Core EtherChannel is a Layer 2 trunk in the baseline design.
- HSRP, SVI, DHCP relay, IPv6, WLAN, and security features must be validated before being claimed as implemented.
- Preserve working backups before major topology changes and fault injection.

---

**Document Status:** Version 1.0 — Packet Tracer Build Map, pending Packet Tracer model validation.