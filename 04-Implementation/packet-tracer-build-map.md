# Packet Tracer Build Map — 3TIMA Campus Network

| Document Information | Value |
|---|---|
| Project | SRWE Final Project — Class A |
| Scenario | 3TIMA Campus Network |
| Document | Packet Tracer Build Map |
| Version | 1.4 |
| Date | 24 November 2026 |
| Status | Implementation Draft v1.4 — incorporates Design Improvement Pack v1.1; wireless on Cisco WLC 3504 and 3702i APs; SLAAC on VLAN 10 and 20 (V5), planned for VLAN 30–60; pending Packet Tracer model validation |
| Supersedes | Version 1.3 (23 November 2026) |
| Reference | `project-requirements.md` v1.3, `design-v1.1-improvements.md`, `logical-topology.md` v1.2, `physical-topology.md` v1.2, `network-architecture.md` v1.3, `ipv4-plan.md` v1.2, `ipv6-plan.md` v1.4, `vlan-ip-plan.md` v1.2, `campus-network-device-playbook.md` rev. 7, `campus-cli-per-device.md` rev. 7 |

---

## Revision History

| Version | Date | Summary |
|---|---|---|
| 1.0 | 18 November 2026 | Initial build map. |
| 1.2 | 19 November 2026 | Incorporates Design Improvement Pack v1.1 (CHG-01 to CHG-16 affecting the build). Adds WEB-SRV, INET-SRV, PC-MGMT; AP-1/AP-2 → LAP-PT; WLC port trunk; VLAN 100 on Po1; ISP-side LAN and INET-SRV; PAT; new connection diagram; extended validation items V7–V17; phased build order A–I; implementation notes for floating-static scope, IPv6 ACL parity, Guest ACL echo-reply, port-security scope, DHCP snooping trust, WLC trunk, RSA modulus and baseline hardening. Version 1.1 was not issued separately for this document. |
| 1.3 | 23 November 2026 | Adds SDM template `dual-ipv4-and-ipv6` for CORE-SW1/2 (phase B). VLAN 20 uses SLAAC because the local DHCPv6 pool is not accepted on CORE-SW2 (V5). Updates V5, V6, phase G and the IPv6 implementation note; adds the IPv6 first-hop dependency note. |
| 1.4 | 24 November 2026 | WLC-PT and LAP-PT replaced by Cisco WLC 3504 and Cisco 3702i Aironet Lightweight APs (V4, V7 redone on the new models). WLC trunk F0/2 native VLAN 99 because the WLC 3504 sends management untagged (V8). AP discovery by DHCP option 150 instead of option 43 (V17). V13 recorded as validated for VLAN 10/20. SLAAC and IPv6 ACL parity planned for VLAN 30, 40, 50, 60 (phase G). Updates sections 2, 3, 4, 6.5, 8 and 9. |

---

## 1. Purpose

This document defines the Packet Tracer device models, exact port assignments, cable types, connection diagram, build order and validation checklist for the 3TIMA Campus Network.

It is the implementation companion to:

- `logical-topology.md` v1.2 — logical design, VLAN/HSRP/STP roles.
- `physical-topology.md` v1.2 — building layout and port map.
- `network-architecture.md` v1.3 — architecture principles and device roles.
- `ipv4-plan.md` v1.2 / `ipv6-plan.md` / `vlan-ip-plan.md` v1.2 — addressing registers.
- `campus-network-device-playbook.md` and `campus-cli-per-device.md` (revision 4) — device configuration.
- `design-v1.1-improvements.md` — controlling change record.

A feature is not considered implemented until it is configured and verified in Packet Tracer with evidence.

**v1.1/v1.2 changes:** WEB-SRV `10.30.70.12` (HTTPS portal); INET-SRV `198.51.100.10` (external test destination); PC-MGMT `10.30.99.30` (authorized SSH source); AP-1/AP-2 are **LAP-PT**; WLC port **F0/2 becomes a trunk** (native 999, allowed 80,90,99); VLAN 100 (`10.30.100.8/30`) on Po1 only; PAT on EDGE-R1; per-group EDGE return routes; ISP-side LAN `198.51.100.0/24`; phased build order.

**v1.3 changes:** SDM template `dual-ipv4-and-ipv6` on CORE-SW1/2; VLAN 20 uses SLAAC (V5).

**v1.4 changes:** WLC is a **Cisco WLC 3504** (web GUI from PC-MGMT) and AP-1/AP-2 are **Cisco 3702i**; WLC F0/2 trunk native VLAN is **99** (was 999); `MGMT_AP` pool uses **option 150** (was option 43); SLAAC and IPv6 ACL parity planned for VLAN 30, 40, 50, 60 (not yet applied).

## 2. Validation Warning

Before building the full topology, validate the following in your Packet Tracer version and record each result as implemented, unsupported (with fallback), or a limitation:

| # | Validate | If unsupported |
|---:|---|---|
| V1 | `Cisco 3560-24PS` supports HSRP (`standby ?` on the SVI) | Record limitation; no failover claim |
| V2 | `Cisco 3560-24PS` supports `no switchport` on `F0/24` for a routed port | Use SVI-only routing variant; adjust plan |
| V3 | `Cisco 2960-24TT` supports trunking, Rapid PVST+, port security | Record limitation |
| V4 | Cisco `WLC 3504` supports the required SSID and VLAN mapping through its web GUI (replaces `WLC-PT`) | Standalone AccessPoint-PT fallback |
| V5 | `3560-24PS` supports SDM `dual-ipv4-and-ipv6`, `ipv6 unicast-routing`, IPv6 SVI addresses, `ipv6 nd ra suppress`, and a local DHCPv6 pool (`ipv6 dhcp pool`, `ipv6 nd prefix ... no-autoconfig`) | Core IPv6 unsupported: record limitation. DHCPv6 pool unsupported: VLAN 20 uses SLAAC; record limitation |
| V6 | `PC-PT` supports IPv6 Automatic (SLAAC) | Use static IPv6; record limitation |
| **V7** | **Cisco 3702i joins WLC 3504 (DHCP option 150) and obtains an address in VLAN 99** | **Standalone AccessPoint-PT; record limitation** |
| **V8** | **WLC 3504 carries VLAN 80 and 90 tagged and management VLAN 99 untagged (native 99) on the F0/2 trunk; DHCP Offers reach LAP-CORP and LAP-GUEST (F0/2 is DHCP-snooping trusted)** | **Standalone AP; record limitation** |
| **V9** | **Server-PT: HTTP off and HTTPS on independently; client browser opens `https://`** | **HTTP only; record limitation** |
| **V10** | **Server-PT DHCP selects pool by relay address (`giaddr`) and returns the DNS option** | **One pool per VLAN not feasible; document workaround** |
| **V11** | **Server-PT DNS answers A and CNAME queries** | **Use IP addresses in tests; record** |
| **V12** | **2911 supports NAT overload (`ip nat inside source list ... interface ... overload`)** | **Fallback static return route on ISP-R1; record limitation** |
| **V13** | **3560 supports named extended ACL and `ipv6 traffic-filter` on the SVI** | **Record IPv6 ACL limitation; do not claim IPv6 filtering** |
| **V14** | **2960/3560 support `spanning-tree portfast bpduguard default`, `spanning-tree guard root`, DHCP snooping, `switchport nonegotiate`; check DAI** | **Record each missing feature; do not claim** |
| **V15** | **SSH (`crypto key generate rsa`) and VTY `access-class`** | **Telnet is not acceptable; use console and record** |
| **V16** | **SVI VLAN 100 over Po1; floating statics with AD 5/10** | **Document limitation; do not claim transit-based recovery** |
| **V17** | **`ip dhcp excluded-address` and `option 150` on the 3560 (replaces `option 43`)** | **Static AP addressing; record limitation** |

If a feature is unsupported, record it as a limitation and document the production-design alternative. Do not claim a feature is implemented unless it is verified.

**V5 status (revision 4):** SDM `dual-ipv4-and-ipv6 default`, `ipv6 unicast-routing`, IPv6 SVI addresses and `ipv6 nd ra suppress` are accepted on CORE-SW2; SDM and `ipv6 unicast-routing` are accepted on CORE-SW1 (SVI addresses pending test). `ipv6 dhcp pool` and `ipv6 nd prefix ... no-autoconfig` are rejected on CORE-SW2, so VLAN 20 uses SLAAC (limitation V5). IPv6 clients are pending test.

**Wireless and V13 status (revision 7):**
- **V4 / V7:** `WLC-PT` has no proper web GUI and handles VLAN trunking poorly, so it was replaced by Cisco WLC 3504 and `LAP-PT` by Cisco 3702i. Re-run V4 and V7 on the new models and record the result.
- **V8:** the WLC 3504 sends management traffic untagged in Packet Tracer, so F0/2 uses native VLAN 99 instead of 999. This is a documented exception to the native VLAN 999 rule. On physical hardware the WLC can use tagged management.
- **V17:** the 3702i needs option 150, not option 43, to find the WLC. Option 43 is no longer used.
- **V13:** `ipv6 access-list` and `ipv6 traffic-filter` were first rejected under `desktop default` and accepted after SDM `dual-ipv4-and-ipv6` (validated for VLAN 10 and 20). For VLAN 30–60 (planned), collect new evidence after applying; if an SVI rejects the filter, record a limitation.

## 3. Device Inventory — Packet Tracer Models

| PT Device Name | Packet Tracer Model | Role |
|---|---|---|
| CORE-SW1 | Cisco 3560-24PS | L3 Core / HSRP / SVI / SVI VLAN 100 |
| CORE-SW2 | Cisco 3560-24PS | L3 Core / HSRP / SVI / SVI VLAN 100 / IOS DHCP `MGMT_AP` |
| ACC-F1 | Cisco 2960-24TT | Faculty A access |
| ACC-F2 | Cisco 2960-24TT | Faculty B access |
| ACC-F3 | Cisco 2960-24TT | Faculty C access |
| ACC-F4 | Cisco 2960-24TT | Faculty D access |
| ACC-SHARED | Cisco 2960-24TT | Admin / Library / Server / WLAN / PC-MGMT access |
| EDGE-R1 | Cisco 2911 | Campus edge + **PAT** |
| ISP-R1 | Cisco 2911 | Simulated ISP + ISP-side LAN `198.51.100.0/24` |
| DHCP-DNS-SRV | Server-PT | **DHCPv4 + active DNS** (`10.30.70.10`) |
| **WEB-SRV** | **Server-PT** | **HTTPS campus portal (`10.30.70.12`, HTTP off)** |
| **INET-SRV** | **Server-PT** | **External web server (`198.51.100.10`)** |
| WLC | Cisco WLC 3504 | Wireless controller (`10.30.99.20`, web GUI from PC-MGMT); **port mode: trunk** |
| **AP-1** | **Cisco 3702i** | **Lightweight AP** (ACC-SHARED F0/5, VLAN 99) |
| **AP-2** | **Cisco 3702i** | **Lightweight AP** (ACC-SHARED F0/6, VLAN 99) |
| **PC-MGMT** | **PC-PT** | **Authorized management host (`10.30.99.30`, F0/8)** |
| PC-F1 | PC-PT | Faculty A endpoint |
| PC-F2 | PC-PT | Faculty B endpoint |
| PC-F3 | PC-PT | Faculty C endpoint |
| PC-F4 | PC-PT | Faculty D endpoint |
| PC-ADMIN | PC-PT | Administration endpoint |
| PC-LIB | PC-PT | Library endpoint |
| LAP-CORP | Laptop-PT | Corporate WLAN client |
| LAP-GUEST | Laptop-PT | Guest WLAN client |

**New in v1.2:** WEB-SRV, INET-SRV, PC-MGMT (3 items). AP-1/AP-2 changed from `AccessPoint-PT` to `LAP-PT`. Total additions are kept to the minimum the design needs.

**Changed in v1.4:** WLC-PT → Cisco WLC 3504; AP-1/AP-2 changed from `LAP-PT` to Cisco 3702i. Device count is unchanged.

## 4. Packet Tracer Connection Diagram

```mermaid
flowchart TB
    INET["INET-SRV Server-PT<br/>198.51.100.10/24"]
    ISP["ISP-R1 2911<br/>G0/0 203.0.113.1/30<br/>G0/1 198.51.100.1/24"]
    EDGE["EDGE-R1 2911<br/>G0/0 10.30.100.2/30<br/>G0/1 10.30.100.6/30<br/>G0/2 203.0.113.2/30<br/>PAT inside G0/0,G0/1; outside G0/2"]

    C1["CORE-SW1 3560-24PS<br/>G0/1-G0/2 = Po1 LACP<br/>F0/1-F0/5 access trunks<br/>F0/24 routed to EDGE<br/>SVI 100 10.30.100.9/30"]
    C2["CORE-SW2 3560-24PS<br/>G0/1-G0/2 = Po1 LACP<br/>F0/1-F0/5 access trunks<br/>F0/24 routed to EDGE<br/>SVI 100 10.30.100.10/30<br/>IOS DHCP MGMT_AP"]

    INET ---|"Copper cross-over<br/>198.51.100.0/24"| ISP
    ISP ---|"G0/0 <-> G0/2<br/>Routed /30<br/>203.0.113.0/30"| EDGE
    C1 ---|"G0/1<->G0/1, G0/2<->G0/2<br/>LACP Po1<br/>native 999<br/>allowed 10-99, 100<br/>carries VLAN 100"| C2
    C1 ---|"F0/24 <-> G0/0<br/>Routed /30<br/>10.30.100.0/30"| EDGE
    C2 ---|"F0/24 <-> G0/1<br/>Routed /30<br/>10.30.100.4/30"| EDGE

    A1["ACC-F1 2960-24TT<br/>G0/1, G0/2 uplinks"]
    A2["ACC-F2 2960-24TT<br/>G0/1, G0/2 uplinks"]
    A3["ACC-F3 2960-24TT<br/>G0/1, G0/2 uplinks"]
    A4["ACC-F4 2960-24TT<br/>G0/1, G0/2 uplinks"]
    AS["ACC-SHARED 2960-24TT<br/>G0/1, G0/2 uplinks<br/>F0/2 WLC trunk<br/>F0/7 WEB-SRV<br/>F0/8 PC-MGMT"]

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

    AS --- SRV["DHCP-DNS-SRV Server-PT<br/>F0/1 VLAN 70<br/>10.30.70.10<br/>DHCP + DNS"]
    AS --- WEB["WEB-SRV Server-PT<br/>F0/7 VLAN 70<br/>10.30.70.12<br/>HTTPS (HTTP off)"]
    AS --- MGMT["PC-MGMT PC-PT<br/>F0/8 VLAN 99<br/>10.30.99.30"]
    AS ---|"Trunk native 99<br/>allowed 80,90,99"| WLC["WLC 3504<br/>F0/2 trunk<br/>10.30.99.20"]
    AS --- PADM["PC-ADMIN<br/>F0/3 VLAN 50"]
    AS --- PLIB["PC-LIB<br/>F0/4 VLAN 60"]
    AS --- AP1["AP-1 3702i<br/>F0/5 VLAN 99"]
    AS --- AP2["AP-2 3702i<br/>F0/6 VLAN 99"]

    WLC -.->|"CAPWAP control"| AP1
    WLC -.->|"CAPWAP control"| AP2
    AP1 -.-> LAPC["LAP-CORP<br/>SSID VLAN 90"]
    AP1 -.-> LAPG["LAP-GUEST<br/>SSID VLAN 80"]
    AP2 -.-> LAPC
    AP2 -.-> LAPG
```

## 5. Core and Edge Port Map

| Local Device | Local Port | Remote Device | Remote Port | Link Type | Notes |
|---|---|---|---|---|---|
| CORE-SW1 | G0/1 | CORE-SW2 | G0/1 | LACP member | Po1; native 999; allowed 10-99, **100** |
| CORE-SW1 | G0/2 | CORE-SW2 | G0/2 | LACP member | Po1 |
| CORE-SW1 | F0/24 | EDGE-R1 | G0/0 | Routed `/30` | CORE `10.30.100.1/30`, EDGE `.2` |
| CORE-SW2 | F0/24 | EDGE-R1 | G0/1 | Routed `/30` | CORE `10.30.100.5/30`, EDGE `.6` |
| EDGE-R1 | G0/2 | ISP-R1 | G0/0 | Routed `/30` | ISP `.1`, EDGE `.2` (`203.0.113.0/30`) |
| **ISP-R1** | **G0/1** | **INET-SRV** | **NIC** | **Copper cross-over** | **`198.51.100.0/24` (ISP `.1`, INET `.10`)** |
| CORE-SW1 | F0/1 | ACC-F1 | G0/1 | Trunk | Native 999 |
| CORE-SW1 | F0/2 | ACC-F2 | G0/1 | Trunk | Native 999 |
| CORE-SW1 | F0/3 | ACC-F3 | G0/1 | Trunk | Native 999 |
| CORE-SW1 | F0/4 | ACC-F4 | G0/1 | Trunk | Native 999 |
| CORE-SW1 | F0/5 | ACC-SHARED | G0/1 | Trunk | Native 999 |
| CORE-SW2 | F0/1 | ACC-F1 | G0/2 | Trunk | Native 999 |
| CORE-SW2 | F0/2 | ACC-F2 | G0/2 | Trunk | Native 999 |
| CORE-SW2 | F0/3 | ACC-F3 | G0/2 | Trunk | Native 999 |
| CORE-SW2 | F0/4 | ACC-F4 | G0/2 | Trunk | Native 999 |
| CORE-SW2 | F0/5 | ACC-SHARED | G0/2 | Trunk | Native 999 |

**Why `F0/24` for Edge?** The `Cisco 3560-24PS` has only two Gigabit ports, and both are used for the Core-to-Core LACP EtherChannel. Use `F0/24` as a routed port with `no switchport`.

**Po1 VLAN list (v1.2):** allowed VLANs now include **100** (`switchport trunk allowed vlan 10-99,100`). VLAN 100 is carried only on Po1 and is **not** allowed on any access trunk.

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

### 6.5 ACC-SHARED — Shared Services and WLAN (v1.2)

| Port | Connect To | Mode | VLAN / Notes |
|---|---|---|---|
| G0/1 | CORE-SW1 F0/5 | Trunk | Native 999, allowed 50,60,70,80,90,99 |
| G0/2 | CORE-SW2 F0/5 | Trunk | Native 999, allowed 50,60,70,80,90,99 |
| F0/1 | DHCP-DNS-SRV | Access | VLAN 70, **DHCP snooping trust** |
| **F0/2** | **WLC 3504** | **Trunk** | **Native 99, allowed 80,90,99** (was access VLAN 99, then native 999) — **DHCP snooping trust** |
| F0/3 | PC-ADMIN | Access | VLAN 50, port security |
| F0/4 | PC-LIB | Access | VLAN 60, port security |
| F0/5 | AP-1 (3702i) | Access | VLAN 99 |
| F0/6 | AP-2 (3702i) | Access | VLAN 99 |
| **F0/7** | **WEB-SRV** | **Access** | **VLAN 70** |
| **F0/8** | **PC-MGMT** | **Access** | **VLAN 99, port security** |
| F0/9 | OPS-SRV (reserved) | Access | VLAN 70, shutdown until used |
| F0/10–F0/12 | AP-3, PC-ADMIN2, PC-LIB2 (reserved) | — | VLAN 998, shutdown until used |
| F0/13–F0/24 | Unused | Access | VLAN 998, shutdown |

**Why the WLC port is a trunk (native 99):** The WLC 3504 sends its management interface (VLAN 99) untagged, so the native VLAN of F0/2 is 99. The dynamic interfaces for the SSIDs (`corp-int` VLAN 90, `guest-int` VLAN 80) leave the WLC tagged. Wireless client traffic is tunneled (CAPWAP) to the WLC. An access-mode port in VLAN 99 would drop VLAN 80/90 traffic. Validate in item V8. F0/2 is the one trunk that deliberately does not use native VLAN 999; on physical hardware the WLC can use tagged management.

**Port security scope (v1.2):** Applied to end-user ports only — **F0/3, F0/4, F0/8**. **F0/1** (DHCP-DNS-SRV) and **F0/7** (WEB-SRV) are servers (multi-MAC by design); **F0/2** (WLC trunk) is a trunk; AP ports are infrastructure — all excluded. Sticky, max 1, violation shutdown.

**PortFast + BPDU Guard scope (v1.2):** Applied to endpoint access ports only — on ACC-SHARED that is **F0/3, F0/4, F0/5, F0/6, F0/7, F0/8**. **F0/1** is left per-port (server; decide based on observed behavior). **F0/2 (WLC trunk) and G0/1–G0/2 (uplinks) are excluded** — PortFast or BPDU Guard on the WLC trunk risks err-disabling F0/2.

**DHCP snooping scope (v1.2):** Enabled on ACC switches with VLAN list `10,20,30,40,50,60,70,80,90,99`. On ACC-SHARED, trust **G0/1, G0/2** (uplinks), **F0/1** (DHCP server) and **F0/2** (WLC trunk). Untrusted F0/2 would drop the DHCP Offer returning from the core relay to the WLC → wireless clients never get an address. `no ip dhcp snooping information option` is required because the core relay does not accept packets carrying option 82 inserted at the access switch.

## 7. Cable Types in Packet Tracer

| Link | Cable |
|---|---|
| Switch ↔ Switch | Copper cross-over |
| Switch ↔ Router | Copper straight-through |
| Router ↔ Router | Copper cross-over |
| **Router ↔ Server (ISP-R1 ↔ INET-SRV)** | **Copper cross-over** |
| Switch ↔ PC / Server | Copper straight-through |
| AP ↔ Laptop | Wireless |

If a link does not come up in Packet Tracer, try the other copper cable type. Some PT versions behave inconsistently with auto-MDIX.

## 8. Build Order in Packet Tracer (Phased)

| Phase | Steps | Backup file |
|---|---|---|
| **A. Physical** | Core ↔ Core LACP (G0/1–G0/2); Core ↔ Edge routed (F0/24 ↔ G0/0, G0/1); Edge ↔ ISP (G0/2 ↔ G0/0); ISP G0/1 ↔ INET-SRV (copper cross-over); ACC-F1 test → remaining access switches; ACC-SHARED devices (DHCP-DNS-SRV F0/1, WLC F0/2 trunk, AP-1 F0/5, AP-2 F0/6, WEB-SRV F0/7, PC-MGMT F0/8, PC-ADMIN F0/3, PC-LIB F0/4). Verify link lights and that no port shows err-disabled before proceeding. | `v1.2-A-physical.pkt` |
| **B. Base** | On CORE-SW1/2 only: `sdm prefer dual-ipv4-and-ipv6 default`, `write memory`, `reload`. Baseline template (hostname, `no ip domain-lookup`, `ip domain-name`, `service password-encryption`, `enable secret`, `username admin secret`, `banner motd`, `ACL_VTY_MGMT`, `crypto key generate rsa modulus 1024`, `ip ssh version 2`, `line con/vty` with `login local` + `access-class`, `service timestamps debug/log`, `exec-timeout 5 0`, `vtp mode transparent`, `spanning-tree mode rapid-pvst`) on all managed devices; management IPs (VLAN 99 SVIs / static addresses). | `B-base.pkt` |
| **C. Layer 2** | VLANs (add **100** on cores only); trunks (native 999 with explicit allowed lists, except ACC-SHARED F0/2 to the WLC which uses native 99; Po1 adds 100); LACP Po1; Rapid PVST+; root per VLAN group (per `logical-topology.md` §3); hardening — PortFast + BPDU Guard on endpoint ports (section 6.5 scope); Root Guard on CORE-SW1/2 F0/1–F0/5; DTP off (`switchport nonegotiate`); DHCP snooping (VLAN list; trust list); port security scope; unused ports → VLAN 998 shutdown. | `C-l2.pkt` |
| **D. Layer 3** | SVIs on both cores; HSRP (group = VLAN ID; priority 110/100; preempt; VIP `.1`); `ip helper-address 10.30.70.10` on client SVIs (not VLAN 99 or 70); routed ports F0/24; transit VLAN 100 over Po1 (SVI `10.30.100.9`/`.10`); floating statics per `ipv4-plan.md` §7.3. | `D-l3.pkt` |
| **E. External** | CORE primary default via local EDGE link (AD 1) + floating backup via peer core SVI 100 (AD 10); EDGE-R1 per-group return routes (primary AD 1 + backup AD 5); **PAT** (ACL 1 `permit 10.30.0.0 0.0.255.255`; `ip nat inside` on G0/0, G0/1; `ip nat outside` on G0/2; `ip nat inside source list 1 interface g0/2 overload`); ISP-R1 G0/0 + G0/1; INET-SRV static config (HTTP + HTTPS on, `index.html` "Simulated Internet"). Verify `show ip nat translations` while pinging `198.51.100.10` from a campus client (V12; fallback documented). | `E-external.pkt` |
| **F. Services** | Server-PT DHCP pools (one per client VLAN, Start IP `.21`, DNS `10.30.70.10`); Server-PT DNS records (`portal.3tima.test` A `10.30.70.12`; `www.3tima.test` CNAME `portal.3tima.test`; `dns.3tima.test` A `10.30.70.10`; `www.internet.test` A `198.51.100.10`); WEB-SRV HTTPS On / HTTP Off, portal `index.html`; IOS `MGMT_AP` pool on CORE-SW2 with `excluded-address` and `option 150 ip 10.30.99.20`. | `F-services.pkt` |
| **G. IPv6** | SDM dual verified on both cores (`show sdm prefer`); `ipv6 unicast-routing`. VLAN 10 SVI `2001:db8:3000:10::1` (CORE-SW1) / `::2` (CORE-SW2); RA from CORE-SW1, suppressed on CORE-SW2. VLAN 20 SVI `2001:db8:3000:20::1` / `::2`; **SLAAC** with RA from CORE-SW2, suppressed on CORE-SW1; no DHCPv6 pool and no managed-config-flag (V5). Client test: PC-F1 and PC-F2 with IPv6 Automatic, then `ping 2001:db8:3000:20::2` from PC-F2. IPv6 ACL `V6_CLIENT_IN` applied inbound on VLAN 10 and 20 on both cores (V13 validated). **Planned extension (not yet applied):** the same SLAAC method on VLAN 30, 40, 50, 60 — SVI `2001:db8:3000:XX::1` (CORE-SW1) / `::2` (CORE-SW2); RA from CORE-SW1 for VLAN 30 and 50, from CORE-SW2 for VLAN 40 and 60, suppressed on the other core; clients PC-F3, PC-F4, PC-ADMIN, PC-LIB with IPv6 Automatic; `V6_CLIENT_IN` inbound on VLAN 30–60 on both cores (new V13 evidence). | `G-ipv6.pkt` |
| **H. Wireless** | Prerequisites: ACC-SHARED F0/2 native 99 and pool `MGMT_AP` with option 150. **WLC 3504** static `10.30.99.20` (gw `10.30.99.1`, system name `WLC-3TIMA`), GUI from PC-MGMT; dynamic interfaces `corp-int` (VLAN 90) and `guest-int` (VLAN 80); SSIDs `3TIMA-Corporate` (VLAN 90) and `3TIMA-Guest` (VLAN 80), WPA2-PSK (AES), AP group `default`; **3702i** join (DHCP `MGMT_AP` `.100–.119` with option 150, or static `.21`/`.22`); verify AP join (V7) in the WLC GUI, WLC trunk tagging (V8), and DHCP Offers reach LAP-CORP / LAP-GUEST. Fallback: standalone AccessPoint-PT with WPA2-PSK + record limitation. | `H-wlan.pkt` |
| **I. Policy** | Inter-VLAN ACLs on both cores (identical names/content; inbound on each client SVI; **Guest ACL includes `permit icmp any any echo-reply` immediately after DHCP**); VTY `access-class ACL_VTY_MGMT` on all devices; PC-MGMT is the only permitted source. Run the full test matrix (`test-matrix.xlsx`), collect evidence; then inject faults FLT-01…FLT-06. | `I-final.pkt` |

**Do not apply ACLs (phase I) before connectivity and services pass**, otherwise a failure cannot be isolated.

## 9. Implementation Notes

- Do not copy this matrix blindly. Confirm interface counts and supported features on your Packet Tracer device models (section 2).
- If a switch has only FastEthernet uplinks, adjust the uplink ports and update this document.
- Do not combine uplinks from one Access switch to two independent Core switches into one EtherChannel.
- The Core-to-Core EtherChannel is a Layer 2 trunk in the baseline design; its allowed VLAN list now includes **100** (`10-99,100`). VLAN 100 is not allowed on any access trunk.
- HSRP, SVI, DHCP relay, IPv6, WLAN, and security features must be validated before being claimed as implemented.
- AP-1 and AP-2 are **Cisco 3702i** on ACC-SHARED F0/5 and F0/6 (access VLAN 99). The WLC is a **Cisco WLC 3504**; its **F0/2 is a trunk** (native 99, allowed 80,90,99). `physical-topology.md` and `logical-topology.md` v1.2 still describe LAP-PT and native 999 and need the same update.
- **Wireless SPOF:** all wireless access depends on the single WLC 3504 (`10.30.99.20`); if it fails, wireless is lost. Record this in the SPOF register.
- HSRP/STP roles follow the per-VLAN table in `logical-topology.md` §3. Configure `standby <VLAN-ID> priority 110` on the Active switch and `100` on Standby, with `preempt`, and set `spanning-tree vlan <list> root primary/secondary` to match. **VLAN 100 has no HSRP/STP root role.**
- **Floating static scope:** with a single EDGE-R1 and ISP-R1, the floating statics (Core floating default via the peer core's SVI 100 at AD 10; EDGE per-group return routes with AD 5 backup) only demonstrate recovery from **the loss of one Core-to-Edge link or one Core switch**. They do **not** demonstrate EDGE-R1 or ISP-R1 failure and must not be claimed as such. If both Core-to-Edge links fail, the two floating defaults point at each other and packets loop to TTL expiry — documented, not a recovery path.
- IPv6 first-hop roles: CORE-SW1 sends RA on VLAN 10 (and, once applied, VLAN 30 and 50) and CORE-SW2 on VLAN 20 (and VLAN 40 and 60), with RA suppressed on the other core. All these VLANs use SLAAC; no DHCPv6 pool is configured (V5). IPv6 does not use HSRP, so each VLAN depends on its RA-sending core for IPv6 and has no IPv6 failover; IPv4 remains protected by HSRP. Record this in the SPOF register. CORE-SW1/2 require SDM `dual-ipv4-and-ipv6 default` (phase B) before any IPv6 command.
- **IPv6 ACL parity (FR-22):** `V6_CLIENT_IN` (permit ICMPv6 + DHCPv6; deny all) applied inbound on VLAN 10 and 20 on **both** cores (V13 validated), and on VLAN 30–60 once applied. If an SVI rejects `ipv6 traffic-filter`, record a limitation — do not claim IPv6 filtering is enforced on that VLAN.
- **Guest ACL echo-reply:** the Guest ACL (`ACL_GUEST_IN`) must include `permit icmp any any echo-reply` immediately after the DHCP permit and before the `deny ip ... 10.30.0.0 0.0.255.255` line. Without it, MGMT-initiated pings to Guest are dropped, contradicting the policy matrix.
- **DHCP snooping on the WLC trunk:** F0/2 must be trusted. Verify DHCP Offers reach LAP-CORP and LAP-GUEST (V8/V10) before claiming wireless DHCP works.
- **PortFast / BPDU Guard on the WLC trunk:** do not enable either on F0/2 or on the uplinks; doing so risks err-disabling a critical trunk.
- **Baseline hardening:** `service timestamps debug/log datetime msec`, `exec-timeout 5 0`, `vtp mode transparent`, `spanning-tree mode rapid-pvst` on all managed switches; `no ip dhcp snooping information option` on all DHCP-snooping switches.
- **RSA modulus:** use `crypto key generate rsa general-keys modulus 1024` in Packet Tracer (PT ceiling). Production should use ≥2048-bit RSA or ECDSA. Do not publish real passwords in the repository.
- **HTTPS is simulated** in Packet Tracer without certificates or cipher negotiation. Do not claim TLS security. Production alternative: internal CA certificate, TLS 1.2+, HSTS, HTTP→HTTPS redirect.
- **PT ACLs are not stateful.** The Guest ACL deliberately omits `established`.
- **PAT fallback** if PT NAT is unsupported on 2911 (V12): configure a static return route on ISP-R1 (`ip route 10.30.0.0 255.255.0.0 203.0.113.2`) and record the limitation.
- **Server-PT has no DHCP exclusion list.** Pool Start IP `.21` protects the reserved `.1–.20` range. IOS `MGMT_AP` on CORE-SW2 demonstrates real `ip dhcp excluded-address`.
- **Port-security scope:** end-user ports only (ACC-SHARED F0/3, F0/4, F0/8). Servers, WLC trunk, and AP ports excluded by design.
- **Physical placement:** DHCP-DNS-SRV, WEB-SRV, PC-MGMT and WLC are in **IDF Shared** beside ACC-SHARED (short local drops). The MDF holds CORE-SW1/2, EDGE-R1, ISP-R1, INET-SRV, rack/UPS/patch panels. See `physical-topology.md` v1.2 §2.
- Preserve working backups before major topology changes and fault injection (`v1.2-A-physical.pkt` through `I-final.pkt`).

---

**Document Status:** Version 1.4 — Packet Tracer Build Map incorporating Design Improvement Pack v1.1, pending Packet Tracer model validation (section 2).
