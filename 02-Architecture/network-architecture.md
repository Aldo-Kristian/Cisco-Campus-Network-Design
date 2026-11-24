# Network Architecture — 3TIMA Campus Network

| Document Information | Value |
|---|---|
| Project | SRWE Final Project — Class A |
| Scenario | 3TIMA Campus Network |
| Document | Network Architecture Specification |
| Version | 1.4 |
| Date | 24 November 2026 |
| Status | Approved Design Baseline v1.4 — incorporates Design Improvement Pack v1.1; SLAAC on VLAN 10 and 20, expanded to VLAN 30–60 (planned; V5); WLC 3504 + AP 3702i; pending Packet Tracer validation |
| Supersedes | Version 1.3 (23 November 2026) |
| Requirements Reference | `project-requirements.md` v1.3 |
| Change Record | `design-v1.1-improvements.md` (CHG-01 to CHG-16) |

---

## Revision History

| Version | Date | Summary |
|---|---|---|
| 1.2 | 19 November 2026 | Incorporates Design Improvement Pack v1.1 (VLAN 100, WEB-SRV, INET-SRV, PC-MGMT, LAP-PT, WLC trunk, DNS, PAT, per-group EDGE return routes, policy matrix, Layer 2 hardening, IPv6 ACL parity, SPOF register). |
| 1.3 | 23 November 2026 | SDM template `dual-ipv4-and-ipv6` on CORE-SW1/2; VLAN 20 uses SLAAC (limitation V5); IPv6 first-hop dependency in the SPOF register. |
| 1.4 | 24 November 2026 | Aligned with `ipv6-plan.md` v1.4: SLAAC expanded to VLAN 30, 40, 50, 60 (planned); RA sender per VLAN follows the HSRP Active core (CORE-SW1: 10, 30, 50; CORE-SW2: 20, 40, 60); IPv6 ACL parity extended to VLAN 30–60 (planned); V13 recorded as passed for VLAN 10/20. Aligned with `campus-network-device-playbook.md` and `campus-cli-per-device.md` revision 7: WLC 3504 + AP 3702i replace WLC-PT + LAP-PT; WLC trunk ACC-SHARED F0/2 native VLAN 99; `MGMT_AP` uses DHCP option 150; WLC dynamic interfaces `corp-int` / `guest-int`; PortFast and port-security scope on ACC-SHARED corrected; limitations V18, V19, V20 and `project-requirements.md` v1.3 aligned. |

## 1. Purpose

This document defines the logical network architecture, device roles, VLAN segmentation, Layer 2 and Layer 3 design, redundancy, routing, wireless infrastructure, and security boundaries for the 3TIMA Campus Network.

It is the architecture reference for Packet Tracer topology, interface allocation, configuration, and verification.

## 2. Architecture Principles

- Requirement-driven design.
- Collapsed-Core / Two-Tier campus architecture.
- Hierarchical IPv4 and IPv6 addressing.
- VLAN-based segmentation.
- Redundant Core and Access paths.
- STP loop prevention.
- LACP EtherChannel between Core switches.
- HSRP gateway redundancy.
- Centralized DHCPv4 with DNS service.
- IPv6 client addressing by SLAAC on VLAN 10 and VLAN 20, expanded to VLAN 30, 40, 50 and 60 (planned); DHCPv6 recorded as limitation V5.
- Segmented corporate and guest WLAN.
- Security controls based on supported Packet Tracer features.
- Inter-VLAN policy matrix enforced identically on both cores.
- Evidence-based validation.

## 3. Selected Architecture

### 3.1 Collapsed-Core / Two-Tier Design

The campus uses two logical layers:

1. **Core/Distribution Layer:** Two Layer 3 switches perform inter-VLAN routing, gateway services, aggregation, and redundancy.
2. **Access Layer:** Five Layer 2 switches connect faculty endpoints and shared campus services.

The collapsed-core model combines core and distribution functions. A separate distribution layer is not part of the baseline.

### 3.2 Logical Topology

```mermaid
flowchart TB
    INET["INET-SRV<br/>198.51.100.10/24"]
    ISP["ISP-R1<br/>Simulated External Network"]
    EDGE["EDGE-R1<br/>Campus Edge Router<br/>PAT inside G0/0,G0/1; outside G0/2<br/>Per-group return routes"]

    C1["CORE-SW1<br/>Layer 3 Core<br/>SVI VLAN 100 10.30.100.9/30<br/>HSRP Active: 10,30,50,70,90<br/>STP Root Primary: same<br/>IPv6 RA sender: 10,30,50"]
    C2["CORE-SW2<br/>Layer 3 Core<br/>SVI VLAN 100 10.30.100.10/30<br/>HSRP Active: 20,40,60,80,99<br/>STP Root Primary: same<br/>IPv6 RA sender: 20,40,60<br/>IOS DHCP pool MGMT_AP"]

    C1 <-->|"LACP EtherChannel Po1<br/>L2 Trunk, native 999<br/>allowed 10-99,100"| C2
    EDGE ---|"Routed /30<br/>10.30.100.0/30"| C1
    EDGE ---|"Routed /30<br/>10.30.100.4/30"| C2
    ISP ---|"Routed /30<br/>203.0.113.0/30"| EDGE
    ISP ---|"198.51.100.0/24"| INET

    A1["ACC-F1"]
    A2["ACC-F2"]
    A3["ACC-F3"]
    A4["ACC-F4"]
    AS["ACC-SHARED"]

    C1 --- A1
    C2 --- A1
    C1 --- A2
    C2 --- A2
    C1 --- A3
    C2 --- A3
    C1 --- A4
    C2 --- A4
    C1 --- AS
    C2 --- AS

    subgraph USERS["Faculty Access"]
      A1
      A2
      A3
      A4
    end

    subgraph SHARED["Shared Services Access"]
      AS
      DHCP["DHCP-DNS-SRV<br/>VLAN 70, 10.30.70.10"]
      WEB["WEB-SRV<br/>VLAN 70, 10.30.70.12 HTTPS"]
      MGMT["PC-MGMT<br/>VLAN 99, 10.30.99.30"]
      WLC["WLC 3504<br/>VLAN 99 untagged (native 99), trunk 80,90,99"]
      AP1["AP-1 3702i<br/>VLAN 99"]
      AP2["AP-2 3702i<br/>VLAN 99"]
      ADMIN["Administration<br/>VLAN 50"]
      LIB["Library<br/>VLAN 60"]
      CORP["Corporate WLAN<br/>VLAN 90"]
      GUEST["Guest WLAN<br/>VLAN 80"]
    end

    AS --- DHCP
    AS --- WEB
    AS --- MGMT
    AS --- WLC
    AS --- ADMIN
    AS --- LIB
    WLC --- CORP
    WLC --- GUEST
    AS --- AP1
    AS --- AP2
```

**Topology rules:**

- Exactly five Access switches form the baseline.
- Guest clients use VLAN 80 through shared access and wireless infrastructure.
- No separate Guest Access switch is included.
- Each Access switch has independent trunk uplinks to both Core switches.
- The two Core switches have an LACP EtherChannel carrying VLAN 100.
- EDGE-R1 and ISP-R1 provide the external network simulation; INET-SRV is the external test destination.
- **VLAN 100 is carried only on Po1 and is not allowed on any access trunk.**

## 4. Device Roles

### 4.1 CORE-SW1

- Layer 3 switching.
- SDM template `dual-ipv4-and-ipv6 default` (reload required) for IPv6.
- IPv6 router and Router Advertisement sender for VLAN 10, 30 and 50 (VLAN 30 and 50 planned); RA suppressed on VLAN 20, 40 and 60.
- SVI configuration for routed VLANs.
- HSRP Active for VLAN 10, 30, 50, 70, 90; HSRP Standby for VLAN 20, 40, 60, 80, 99.
- Primary STP root for VLAN 10, 30, 50, 70, 90; secondary root for VLAN 20, 40, 60, 80, 99.
- LACP EtherChannel member toward CORE-SW2; Po1 carries VLAN 100.
- SVI VLAN 100 `10.30.100.9/30` for floating-default next-hop.
- Primary default route via EDGE-R1 G0/0 (`10.30.100.2`); floating backup via CORE-SW2 SVI VLAN 100 (`10.30.100.10`, AD 10).
- Routed F0/24 toward EDGE-R1 G0/0 (`10.30.100.0/30`).
- `spanning-tree guard root` on F0/1–F0/5.

### 4.2 CORE-SW2

- Layer 3 switching.
- SDM template `dual-ipv4-and-ipv6 default` (reload required) for IPv6.
- IPv6 router and Router Advertisement sender for VLAN 20, 40 and 60 (VLAN 40 and 60 planned); RA suppressed on VLAN 10, 30 and 50.
- Redundant SVI and gateway services.
- HSRP Active for VLAN 20, 40, 60, 80, 99; HSRP Standby for VLAN 10, 30, 50, 70, 90.
- Primary STP root for VLAN 20, 40, 60, 80, 99; secondary root for VLAN 10, 30, 50, 70, 90.
- LACP EtherChannel member toward CORE-SW1; Po1 carries VLAN 100.
- SVI VLAN 100 `10.30.100.10/30` for floating-default next-hop.
- Primary default route via EDGE-R1 G0/1 (`10.30.100.6`); floating backup via CORE-SW1 SVI VLAN 100 (`10.30.100.9`, AD 10).
- Routed F0/24 toward EDGE-R1 G0/1 (`10.30.100.4/30`).
- Local IOS DHCP pool `MGMT_AP` for AP addressing (`10.30.99.100–119`) with `ip dhcp excluded-address`.
- `spanning-tree guard root` on F0/1–F0/5.

### 4.3 Access Switches

| Device | Responsibility |
|---|---|
| ACC-F1 | Faculty A endpoints (VLAN 10) |
| ACC-F2 | Faculty B endpoints (VLAN 20) |
| ACC-F3 | Faculty C endpoints (VLAN 30) |
| ACC-F4 | Faculty D endpoints (VLAN 40) |
| ACC-SHARED | Administration, Library, Server Farm, WLC, APs, PC-MGMT, PC-ADMIN, PC-LIB |

Access switch functions:

- Endpoint connectivity.
- Access VLAN assignment.
- Trunk uplinks to both Core switches (native 999, explicit allowed lists).
- STP participation.
- Port security on endpoint ports (sticky, max 1, violation shutdown).
- PortFast + BPDU Guard on endpoint ports.
- DHCP snooping (trust on uplinks and DHCP server port; rate limit 15 on endpoints).
- Unused-port shutdown and VLAN 998.
- Management through VLAN 99 (`interface vlan 99`, `ip default-gateway 10.30.99.1`).
- `switchport nonegotiate` on all access and trunk ports (DTP off).

### 4.4 Edge and ISP Devices

**EDGE-R1**
- Campus-to-external routing.
- Static/default route handling.
- **PAT configuration:** inside G0/0 (`10.30.100.2`), inside G0/1 (`10.30.100.6`), outside G0/2 (`203.0.113.2`); `ip nat inside source list 1 interface g0/2 overload` with ACL `permit 10.30.0.0 0.0.255.255`.
- **Return routes toward campus:** per HSRP group with primary (AD 1) and floating backup (AD 5). Groups 10/30/50/70/90 primary via `10.30.100.1`, backup `10.30.100.5`. Groups 20/40/60/80/99 primary via `10.30.100.5`, backup `10.30.100.1`.
- Default route toward ISP-R1 G0/0 (`203.0.113.1`).
- **Single point of failure** — documented in section 12.

**ISP-R1**
- Simulated external network.
- G0/0 `203.0.113.1/30` toward EDGE-R1 G0/2.
- G0/1 `198.51.100.1/24` toward INET-SRV.
- No route to `10.30.0.0/16` is needed because PAT replies go to `203.0.113.2`.

**INET-SRV**
- External web server (`198.51.100.10/24`, gateway `198.51.100.1`).
- HTTP and HTTPS on; `index.html` titled "Simulated Internet".
- Connected to ISP-R1 G0/1 via copper cross-over cable.

### 4.5 Servers, Management Host and Wireless Devices

| Device | Address | VLAN | Role |
|---|---|---|---|
| DHCP-DNS-SRV | `10.30.70.10/24` | 70 | DHCPv4 server + DNS (A + CNAME records) |
| WEB-SRV | `10.30.70.12/24` | 70 | HTTPS campus portal (HTTP off) |
| PC-MGMT | `10.30.99.30/24` | 99 | Authorized SSH source |
| WLC 3504 (`WLC-3TIMA`) | `10.30.99.20/24` | 99 | Wireless controller; ACC-SHARED F0/2 trunk (native 99, allowed 80,90,99); management untagged; dynamic interfaces `corp-int` `10.30.90.20/24` (VLAN 90) and `guest-int` `10.30.80.20/24` (VLAN 80) |
| AP-1, AP-2 | `10.30.99.100–119` | 99 | Cisco 3702i Aironet lightweight APs (ACC-SHARED F0/5, F0/6) |
| DNS (dedicated) | `10.30.70.11` | 70 | Reserved (not built) |
| OPS-SRV | `10.30.70.13` | 70 | Reserved for AAA/Syslog/NTP |

- DHCP service: one pool per client VLAN on DHCP-DNS-SRV (Server-PT Start-IP method; Start IP `.21`). IOS pool `MGMT_AP` on CORE-SW2 demonstrates `ip dhcp excluded-address`.
- DNS service: `portal.3tima.test` → A `10.30.70.12`; `www.3tima.test` → CNAME `portal.3tima.test`; `dns.3tima.test` → A `10.30.70.10`; `www.internet.test` → A `198.51.100.10`.
- WLC 3504 manages the 3702i APs; SSIDs `3TIMA-Corporate` (VLAN 90) and `3TIMA-Guest` (VLAN 80), WPA2-PSK. WPA2-Enterprise is the production recommendation (OPS-SRV slot).
- The WLC GUI (`https://10.30.99.20`) is reached from PC-MGMT. PC-ADMIN is denied by the policy matrix (`ACL_ADMIN_IN`); this is by design, not an error.
- Packet Tracer limitation: HTTPS is simulated without certificates/cipher negotiation; do not claim TLS security.

## 5. VLAN Architecture

| VLAN ID | VLAN Name | IPv4 Subnet | Function |
|---:|---|---|---|
| 10 | FACULTY_A | 10.30.10.0/24 | Faculty A |
| 20 | FACULTY_B | 10.30.20.0/24 | Faculty B |
| 30 | FACULTY_C | 10.30.30.0/24 | Faculty C |
| 40 | FACULTY_D | 10.30.40.0/24 | Faculty D |
| 50 | ADMIN | 10.30.50.0/24 | Administration |
| 60 | LIBRARY | 10.30.60.0/24 | Library |
| 70 | SERVER_FARM | 10.30.70.0/24 | Campus servers (DHCP+DNS .10, WEB .12) |
| 80 | GUEST | 10.30.80.0/24 | Guest wireless |
| 90 | WLAN_CORP | 10.30.90.0/24 | Corporate wireless |
| 99 | MANAGEMENT | 10.30.99.0/24 | Network and WLAN management |
| **100** | **CORE_TRANSIT** | **10.30.100.8/30** | **Core-to-Core floating-default transit (no hosts; Po1 only)** |
| 998 | PARKING | No SVI | Unused ports |
| 999 | NATIVE | No SVI | Trunk native VLAN |

VLAN naming must remain identical across requirements, architecture, addressing plans, and Packet Tracer configurations.

VLAN 1 is not used for user access or management.

**VLAN 100 is carried only on Po1 and is not allowed on any access trunk.** It has no HSRP virtual IP, no DHCP pool, and no STP root role.

## 6. Layer 2 Architecture

### 6.1 Access-to-Core Links

Each Access switch has two separate trunk uplinks:

- One toward CORE-SW1.
- One toward CORE-SW2.

The links carry only the VLANs required by that Access switch. Native VLAN 999 is used consistently on the Core-to-Access and Core-to-Core trunks (the WLC trunk is the documented exception, section 10). VLAN 998 is reserved for unused ports. VLAN 100 is **not** allowed on access trunks.

The allowed VLAN list must be explicit and consistent at both ends. `switchport nonegotiate` disables DTP.

### 6.2 STP

Rapid PVST+ is the target where supported.

Planned root placement:

| Device | Intended Role |
|---|---|
| CORE-SW1 | Primary root for VLAN 10, 30, 50, 70, 90; secondary root for VLAN 20, 40, 60, 80, 99 |
| CORE-SW2 | Primary root for VLAN 20, 40, 60, 80, 99; secondary root for VLAN 10, 30, 50, 70, 90 |
| Access switches | Non-root bridges |

`spanning-tree guard root` is configured on CORE-SW1/SW2 F0/1–F0/5 (toward access).

STP must be verified by examining root bridge identity, port roles, forwarding/blocking states, and behavior after link failure.

### 6.3 EtherChannel

CORE-SW1 and CORE-SW2 are connected using an LACP EtherChannel (Po1, G0/1–G0/2).

The Core-to-Core Port-Channel is a Layer 2 trunk in the baseline design. Its allowed VLAN list now includes **100** (10-99, 100). Native VLAN 999.

EtherChannel member links must have matching parameters and be verified using `show etherchannel summary`.

Do not bundle ordinary uplinks from one Access switch to two independent Core switches into one EtherChannel.

## 7. Layer 3 Architecture

### 7.1 Inter-VLAN Routing

Inter-VLAN routing uses SVIs on the Layer 3 Core switches.

Each routed VLAN has corresponding SVI addressing on the two Core switches. The Core switches provide routing between authorized VLANs. **Security policy (the inter-VLAN policy matrix) determines which traffic is permitted; identical ACLs are applied inbound on each client SVI on both cores.**

### 7.2 HSRP

HSRP provides virtual IPv4 default gateways.

Addressing convention:

| Address | Purpose |
|---|---|
| `10.30.X.1` | HSRP Virtual IP |
| `10.30.X.2` | CORE-SW1 SVI |
| `10.30.X.3` | CORE-SW2 SVI |

HSRP uses per-VLAN load-sharing between the two Core switches. Each Core switch is Active for one VLAN group and Standby for the other (see `logical-topology.md` section 3):

| VLAN | HSRP Active (priority 110) | HSRP Standby (priority 100) | STP Root Primary | STP Root Secondary |
|---|---|---|---|---|
| 10, 30, 50, 70, 90 | CORE-SW1 | CORE-SW2 | CORE-SW1 | CORE-SW2 |
| 20, 40, 60, 80, 99 | CORE-SW2 | CORE-SW1 | CORE-SW2 | CORE-SW1 |

Rules:

- HSRP group number equals the VLAN ID. Preemption is enabled on both Core switches.
- The STP root for each VLAN is the same switch as the HSRP Active router, so Layer 2 and Layer 3 forwarding paths coincide.
- The virtual IP remains `.1` in every VLAN; `.2` is CORE-SW1 and `.3` is CORE-SW2 regardless of the Active role.
- Failure of one Core switch affects the gateway role of only its five Active VLANs. Failover tests are run per VLAN group.
- **VLAN 100 has no HSRP role.**

HSRP must be verified using active/standby status and an actual gateway continuity test.

IPv6 gateway behavior must be designed and verified separately. IPv4 HSRP does not automatically provide IPv6 first-hop redundancy.

### 7.3 IPv4 Routing

The baseline uses IPv4 static routing:

- **Campus routes:** Inter-VLAN via SVIs.
- **Core default routes:**
  - CORE-SW1: primary via EDGE-R1 G0/0 (`10.30.100.2`, AD 1); floating via CORE-SW2 SVI VLAN 100 (`10.30.100.10`, AD 10).
  - CORE-SW2: primary via EDGE-R1 G0/1 (`10.30.100.6`, AD 1); floating via CORE-SW1 SVI VLAN 100 (`10.30.100.9`, AD 10).
- **Transit VLAN 100** (`10.30.100.8/30` over Po1) carries the floating-default next-hop between cores.
- **EDGE-R1 return routes** per HSRP group with primary (AD 1) and floating backup (AD 5). The static route is removed when its next-hop interface goes down, so the AD 5 route takes over.
- **PAT** on EDGE-R1 (inside G0/0, G0/1; outside G0/2).
- **Known behaviour:** if both Core-to-Edge links fail, the two floating defaults point at each other and packets loop to TTL expiry. Documented; not an EDGE failure recovery.

OSPF and BGP are not part of the baseline.

### 7.4 IPv6 Routing

IPv6 addressing and routing are mandatory for the SLAAC demonstration on VLAN 10 and VLAN 20, expanded to VLAN 30, 40, 50 and 60 (planned).

The Core devices use SDM template `dual-ipv4-and-ipv6 default` (reload required) and `ipv6 unicast-routing`.

IPv6 ACLs mirror the IPv4 policy intent on VLAN 10 and VLAN 20 (ICMPv6 + DHCPv6 only; everything else denied) and are planned for VLAN 30–60. `ipv6 access-list` and `ipv6 traffic-filter` are accepted on 3560-24PS once the SDM template `dual-ipv4-and-ipv6` is active (validation item V13 passed for VLAN 10 and 20; the earlier rejection came from the `desktop default` template). If any new SVI rejects it, record a limitation.

IPv6 routing and gateway behavior must be verified separately from IPv4.

## 8. DHCP and DNS Architecture

The centralized DHCPv4 server and DNS service reside on **DHCP-DNS-SRV** in VLAN 70 (`10.30.70.10/24`).

Default gateway: `10.30.70.1` (HSRP virtual IP).

Remote client VLANs use DHCP relay through `ip helper-address 10.30.70.10` on the SVI (both cores).

**Server-PT DHCP pools** (one per client VLAN, Start IP `.21` because Server-PT has no exclusion list):

| Pool | GW | DNS | Start IP |
|---|---|---|---|
| FACULTY_A | 10.30.10.1 | 10.30.70.10 | .21 |
| FACULTY_B | 10.30.20.1 | 10.30.70.10 | .21 |
| FACULTY_C | 10.30.30.1 | 10.30.70.10 | .21 |
| FACULTY_D | 10.30.40.1 | 10.30.70.10 | .21 |
| ADMIN | 10.30.50.1 | 10.30.70.10 | .21 |
| LIBRARY | 10.30.60.1 | 10.30.70.10 | .21 |
| GUEST | 10.30.80.1 | 10.30.70.10 | .21 |
| WLAN_CORP | 10.30.90.1 | 10.30.70.10 | .21 |

**IOS DHCP pool on CORE-SW2** (`MGMT_AP`) demonstrates real `ip dhcp excluded-address` for AP management:

```text
ip dhcp excluded-address 10.30.99.1 10.30.99.99
ip dhcp excluded-address 10.30.99.120 10.30.99.254
ip dhcp pool MGMT_AP
 network 10.30.99.0 255.255.255.0
 default-router 10.30.99.1
 option 150 ip 10.30.99.20
 lease 0 8
```

Option 150 replaced option 43 in playbook/CLI revision 7 because the Cisco 3702i does not join the WLC 3504 with option 43. No `ip helper-address` on VLAN 99 SVI (pool is local). The WLC dynamic interfaces `corp-int` and `guest-int` use `10.30.70.10` as DHCP server.

**DNS service** on `10.30.70.10`:

| Name | Type | Value |
|---|---|---|
| `portal.3tima.test` | A | 10.30.70.12 |
| `www.3tima.test` | CNAME | `portal.3tima.test` |
| `dns.3tima.test` | A | 10.30.70.10 |
| `www.internet.test` | A | 198.51.100.10 |

Domain `.test` is reserved (RFC 2606).

IPv6 client addressing is SLAAC on VLAN 10 and VLAN 20, and on VLAN 30–60 once applied (planned). DHCPv6 is not used (limitation V5, section 9). Router Advertisement configuration is specified in `ipv6-plan.md`.

## 9. IPv6 Architecture

IPv6 is a mandatory project requirement.

Campus documentation prefix: `2001:db8:3000::/48`.

Each routed IPv6 VLAN uses `/64`.

Client addressing:

| VLAN | Prefix | Method |
|---:|---|---|
| 10 | `2001:db8:3000:10::/64` | SLAAC |
| 20 | `2001:db8:3000:20::/64` | SLAAC (local DHCPv6 pool not accepted on CORE-SW2; V5) |
| 30 | `2001:db8:3000:30::/64` | SLAAC (planned) |
| 40 | `2001:db8:3000:40::/64` | SLAAC (planned) |
| 50 | `2001:db8:3000:50::/64` | SLAAC (planned) |
| 60 | `2001:db8:3000:60::/64` | SLAAC (planned) |

IPv6 gateway and Router Advertisement behavior must be documented. Do not claim IPv6 HSRP or first-hop redundancy unless it is actually supported and tested.

The designated IPv6 router for each VLAN is the HSRP Active core for that VLAN (CORE-SW1 for VLAN 10, 30, 50; CORE-SW2 for VLAN 20, 40, 60); the other core keeps its address but suppresses Router Advertisements (`ipv6 nd ra suppress`). Every IPv6 VLAN uses SLAAC: `ipv6 dhcp pool`, `ipv6 nd prefix ... no-autoconfig` and `ipv6 dhcp relay destination` are not accepted on the cores (limitation V5), so no DHCPv6 pool or managed-config flag is configured.

IPv6 does not use HSRP. VLAN 10, 30 and 50 depend on CORE-SW1 and VLAN 20, 40 and 60 on CORE-SW2 for IPv6; if that core fails, IPv6 on those VLANs has no failover, while IPv4 stays available through HSRP. This is recorded in the SPOF register.

VLAN 30–60 are planned. They count as implemented only after a client obtains a SLAAC address (V6-013 to V6-016); prefixes reserved for VLAN 70, 80, 90 and 99 do not count until configured and verified.

VLAN 100 has no IPv6 configuration.

## 10. Wireless Architecture

| SSID | Client VLAN | WLC Interface | Purpose |
|---|---:|---|---|
| 3TIMA-Corporate | 90 | `corp-int` `10.30.90.20/24` | Corporate wireless users |
| 3TIMA-Guest | 80 | `guest-int` `10.30.80.20/24` | Guest wireless users |

APs are **Cisco 3702i Aironet lightweight APs** managed by a **Cisco WLC 3504** (`WLC-3TIMA`, management `10.30.99.20`, gateway `10.30.99.1`). They replaced WLC-PT and LAP-PT in playbook/CLI revision 7 (limitation V18) because WLC-PT has no proper web GUI and handles VLAN trunking poorly. AP management belongs to VLAN 99. **WLC port F0/2 on ACC-SHARED is a trunk** (**native 99**, allowed 80,90,99): the WLC 3504 sends management untagged, so VLAN 99 rides the native VLAN, while the dynamic interfaces for the SSIDs (VLAN 80 and 90) are tagged. An access-mode port would drop VLAN 80/90 traffic. This is the only trunk that does not use native VLAN 999; on physical hardware WLC management may be tagged (limitation V19).

AP addressing: DHCP from IOS pool `MGMT_AP` on CORE-SW2 (`10.30.99.100–119`); if static addressing is required, use `.21` and `.22`.

WLC discovery: DHCP **option 150** (`option 150 ip 10.30.99.20` in `MGMT_AP`); the 3702i does not join with option 43 (limitation V20). If option 150 is not supported, set the controller address `10.30.99.20` manually on each AP. Join is verified in the WLC GUI under Wireless → Access Points.

WPA2-PSK is the baseline target for both SSIDs. WPA2-Enterprise with WLC/RADIUS is the production recommendation (OPS-SRV slot reserved). Channel planning should consider non-overlapping 2.4 GHz channels 1, 6, and 11 where applicable.

Guest traffic must be restricted from unauthorized internal campus resources (policy matrix section 11.2).

**Packet Tracer limitation:** if WLC 3504 cannot manage AP 3702i or tag VLANs in the selected PT version, fall back to standalone AccessPoint-PT with WPA2-PSK and record the WLC limitation (V4/V7). Document unsupported WLC/AP features and their production-design alternatives.

## 11. Security Architecture

### 11.1 Layer 2 Security

| Control | Where | Command |
|---|---|---|
| Port security | End-user ports only (servers, DHCP server, WLC trunk and AP ports excluded by design; on ACC-SHARED only F0/3, F0/4 and F0/8) | Sticky, max 1, violation shutdown |
| PortFast | **Endpoint access ports only** on ACC switches (F0/1–F0/20 on ACC-F1…F4). On ACC-SHARED: F0/3–F0/8 (PortFast + BPDU Guard) and F0/1 (DHCP-DNS-SRV: PortFast only, snooping trusted); **exclude F0/2 (WLC trunk) and G0/1–G0/2 (uplinks)** | `spanning-tree portfast` (per interface) |
| BPDU Guard | Same endpoint ports; never on trunks (WLC trunk F0/2, uplinks) | `spanning-tree bpduguard enable` (per interface) or `spanning-tree portfast bpduguard default` applied only where PortFast is set |
| errdisable recovery (demo) | ACC switches | `errdisable recovery cause bpduguard` / `psecure-violation`, `errdisable recovery interval 300` |
| Root Guard | CORE-SW1/2 F0/1–F0/5 | `spanning-tree guard root` |
| DTP off | All access and trunk ports | `switchport nonegotiate` |
| Allowed VLAN lists | Trunks | Explicit, same at both ends (Po1 adds 100) |
| Unused ports | All switches | VLAN 998, shutdown |
| Native VLAN | Trunks | 999 (exception: WLC trunk ACC-SHARED F0/2 uses 99; limitation V19) |
| DHCP snooping | ACC switches | `ip dhcp snooping`, `ip dhcp snooping vlan 10,20,30,40,50,60,70,80,90,99`, `no ip dhcp snooping information option`, **trust on uplinks (G0/1, G0/2), and on ACC-SHARED F0/1 (DHCP-DNS-SRV) and F0/2 (WLC trunk)**, `ip dhcp snooping limit rate 15` on endpoints |
| DAI / IPSG | — | Record as limitation if PT lacks it; do not claim |

`no ip dhcp snooping information option` is needed because the core relay does not accept packets carrying option 82 inserted at the access switch.

The snooping VLAN list excludes VLANs 100, 998 and 999. F0/2 must be trusted because wireless client DHCP Offers return through the WLC trunk; an untrusted F0/2 would drop them (validate that the Offer reaches LAP-CORP and LAP-GUEST, V8/V10).

### 11.2 Layer 3 Security — Inter-VLAN Policy Matrix

ACLs enforce segmentation and Guest restrictions. **Identical ACLs are applied inbound on each client SVI on both cores** with identical names and content.

Principle: client VLANs never initiate TCP/UDP to other client VLANs. They may use DNS and HTTPS on the server farm and may ping other segments for diagnostics.

| Source ↓ / Destination → | Faculty 10–40 | ADMIN 50 | LIBRARY 60 | SERVER 70 | GUEST 80 | CORP 90 | MGMT 99 | Internet |
|---|---|---|---|---|---|---|---|---|
| Faculty (10–40) | I | D | I | S | D | I | D | P |
| ADMIN (50) | I | — | I | S | D | I | D | P |
| LIBRARY (60) | D | D | — | S | D | D | D | P |
| GUEST (80) | D | D | D | DNS + HTTPS to the two servers only | — | D | D | P |
| CORP (90) | I | D | I | S | D | — | D | P |
| MGMT (99) | P | P | P | P | P | P | — | P |

`P` = permit all, `I` = ICMP only, `S` = DNS (`10.30.70.10`) and HTTPS (`10.30.70.12`) plus ICMP, `D` = deny.

Echo replies must pass back, so **every client ACL, including `ACL_GUEST_IN`**, has `permit icmp any any echo-reply` immediately after the DHCP permit and before any deny. Without it, MGMT-initiated pings to Guest would be dropped by the Guest `deny` toward `10.30.0.0/16`, contradicting the matrix. The echo-reply permit precedes the MGMT deny so MGMT-initiated pings complete even though client-initiated pings to MGMT are denied (asymmetric by design). DHCP discovery (`udp bootpc → bootps`) is permitted first. The Guest ACL has no `established` line on purpose: PT ACLs are not stateful, and `established` would let ACK-flagged packets bypass the deny.

### 11.3 IPv6 Security Parity

VLAN 10 and VLAN 20 have IPv6 implemented; VLAN 30, 40, 50 and 60 are planned. Policy: ICMPv6 and DHCPv6 only; everything else denied. Applied inbound on both cores with the same ACL name and content. The DHCPv6 permit is kept for parity although every IPv6 VLAN uses SLAAC.

```text
ipv6 access-list V6_CLIENT_IN
 permit icmp any any
 permit udp any eq 546 any eq 547
 deny ipv6 any any
interface vlan 10
 ipv6 traffic-filter V6_CLIENT_IN in
interface vlan 20
 ipv6 traffic-filter V6_CLIENT_IN in
interface vlan 30
 ipv6 traffic-filter V6_CLIENT_IN in
interface vlan 40
 ipv6 traffic-filter V6_CLIENT_IN in
interface vlan 50
 ipv6 traffic-filter V6_CLIENT_IN in
interface vlan 60
 ipv6 traffic-filter V6_CLIENT_IN in
```

V13 passed for VLAN 10 and VLAN 20: `ipv6 traffic-filter` is accepted on 3560-24PS (CORE-SW1 and CORE-SW2) after SDM `dual-ipv4-and-ipv6`. For VLAN 30–60 (planned), collect new evidence after applying (`show ipv6 access-list`, `show ipv6 interface vlan XX`); if any SVI rejects it, record a limitation and do not claim IPv6 filtering as enforced on that VLAN (V6-017).

### 11.4 Management Security

Network management uses VLAN 99. **PC-MGMT `10.30.99.30` is the authorized management source.** VTY access is restricted by a standard ACL applied with `access-class`:

```text
ip access-list standard ACL_VTY_MGMT
 permit host 10.30.99.30
```

SSH v2 only on VTY; console with local login. The return path for PC-MGMT → EDGE-R1 is the `10.30.99.0/24` route via `10.30.100.5` (section 7.3, group 20/40/60/80/99).

Baseline lines on every device (where supported):

```text
service timestamps debug datetime msec
service timestamps log datetime msec
line vty 0 4
 exec-timeout 5 0
line console 0
 exec-timeout 5 0
vtp mode transparent        ! switches only
spanning-tree mode rapid-pvst   ! switches only
```

RSA keys use `crypto key generate rsa general-keys modulus 1024` in Packet Tracer. Production should use at least 2048-bit RSA or ECDSA. The policy matrix denies VLAN 99 from every other VLAN, providing network-level control in addition to device-level `access-class`. EDGE-R1 is managed through `10.30.100.2` or `.6` from PC-MGMT. ISP-R1 is console-only (simulated provider). The WLC 3504 GUI (`https://10.30.99.20`) follows the same rule: reachable from PC-MGMT, denied from other VLANs.

## 12. Redundancy and Failover

| Component | Mechanism | Verification |
|---|---|---|
| Core | Two Layer 3 Core switches | Core device failure scenario |
| Core interconnection | LACP EtherChannel Po1 | Member-link failure |
| Core floating default | VLAN 100 over Po1 (AD 10 backup) | Core-to-Edge link failure |
| Access uplinks | Dual uplinks and STP | Uplink failure |
| IPv4 gateway | HSRP | Active/standby and gateway continuity |
| IPv6 first hop | RA sender per VLAN, no FHRP | No failover; documented SPOF |
| External forward path | Static default via EDGE-R1 | Route and end-to-end test |
| External return path | Per-group EDGE-R1 return routes with AD 5 floating backup | Primary path failure and alternate core recovery |
| PAT | `show ip nat translations` | Translation evidence during external ping |

**SPOF register** (full version in `design-v1.1-improvements.md` section 13): EDGE-R1, ISP-R1/INET-SRV, DHCP-DNS-SRV, WEB-SRV, ACC-SHARED, WLC, ACC-F1…F4, IPv6 first hop (per-VLAN RA sender, no failover), both Core-to-Edge links, VLAN 99 DHCP pool. Mitigations and production recommendations are recorded per item.

**Scope of external return-path redundancy:** recovers from the loss of one Core-to-Edge link or one Core switch. Does not recover from EDGE-R1 or ISP-R1 failure (single device). Do not claim otherwise.

Wireless service depends entirely on the single WLC 3504: if it fails, all wireless access is lost (SPOF register, FR-23).

Redundancy must be demonstrated. A second cable or route is not sufficient evidence unless traffic actually recovers through it.

## 13. Verification Plan

| Test ID | Feature | Verification |
|---|---|---|
| ARC-01 | VLANs | `show vlan brief` |
| ARC-02 | Trunks | `show interfaces trunk` (including VLAN 100 on Po1, WLC trunk) |
| ARC-03 | MAC learning | `show mac address-table` |
| ARC-04 | STP | `show spanning-tree` |
| ARC-05 | EtherChannel | `show etherchannel summary` |
| ARC-06 | Inter-VLAN routing | Authorized cross-VLAN tests (per matrix) |
| ARC-07 | HSRP | `show standby brief` and failover |
| ARC-08 | DHCPv4 | DHCP binding and client configuration |
| ARC-09 | SLAAC | IPv6 client address and gateway on PC-F1 (VLAN 10) and PC-F2 (VLAN 20); `ping 2001:DB8:3000:20::2` from PC-F2. VLAN 30–60 (planned): PC-F3, PC-F4, PC-ADMIN, PC-LIB (V6-013 to V6-016) |
| ARC-10 | DHCPv6 | Not demonstrated (limitation V5); IPv6 client addressing on every VLAN is verified under ARC-09 |
| ARC-11 | IPv6 routing | `show ipv6 route` and connectivity |
| ARC-12 | WLAN | Client association and IP configuration; AP-1/AP-2 joined in the WLC GUI (opened from PC-MGMT, denied from PC-ADMIN); WLC trunk native 99; `MGMT_AP` option 150 |
| ARC-13 | Guest isolation | Permitted and denied traffic tests |
| ARC-14 | Security | Port-security, hardening, policy matrix evidence |
| ARC-15 | External routing | Route table and end-to-end connectivity |
| **ARC-16** | **DNS resolution** | **`nslookup portal.3tima.test` from wired + wireless** |
| **ARC-17** | **HTTPS portal** | **`https://portal.3tima.test` by name and IP; `http://` fails** |
| **ARC-18** | **PAT** | **`show ip nat translations` during external ping** |
| **ARC-19** | **External test destination** | **`https://www.internet.test` loads through PAT** |
| **ARC-20** | **SSH management** | **SSH from PC-MGMT succeeds; SSH from non-MGMT VLAN fails** |
| **ARC-21** | **DHCP exclusion** | **`show ip dhcp binding` and `show running-config \| include excluded`** |
| **ARC-22** | **IPv6 ACL** | **`show ipv6 access-list` and `show ipv6 interface vlan XX` evidence: VLAN 10/20 validated (V6-011); VLAN 30–60 planned (V6-017); or limitation recorded** |
| **ARC-23** | **EDGE return path** | **Failover from primary to backup core route** |
| **ARC-24** | **HTTPS-only policy** | **HTTP request fails; HTTPS succeeds** |

Actual outcomes and evidence references are recorded in the test matrix.

## 14. Troubleshooting Architecture

Five fault scenarios must cover:

1. Layer 2.
2. Layer 3 / IPv4 routing.
3. DHCP.
4. IPv6 / WLAN.
5. Security / FHRP.

**Optional sixth fault (FLT-06)** covers the services/ACL layer: for example, an HTTPS or DNS service failure, or an ACL that blocks the portal. Recommended but not mandatory.

Each report uses the eight-element project format:

1. Initial Condition.
2. Symptom.
3. Evidence Collected.
4. Diagnostic Procedure.
5. Diagnostic Hypothesis.
6. Root Cause.
7. Corrective Action and Verification.
8. Lesson Learned.

## 15. Scope and Limitations

### Included Baseline

- Four faculty networks.
- Shared services (Admin, Library, Server Farm, WLAN, Management).
- Five Access switches.
- Two Layer 3 Core switches.
- Edge router and ISP simulation with external web server (INET-SRV).
- VLAN segmentation including VLAN 100 transit.
- IPv4 and IPv6.
- DHCPv4, DNS, and SLAAC (VLAN 10 and VLAN 20; VLAN 30–60 planned).
- STP and EtherChannel.
- HSRP.
- Static/default/floating static routing (including VLAN 100 transit and per-group EDGE return routes).
- NAT/PAT on EDGE-R1.
- HTTPS campus portal on WEB-SRV.
- WLAN (WLC 3504 + AP 3702i, WLC trunk) and security.
- Inter-VLAN policy matrix on both cores.
- IPv6 ACL parity (VLAN 10 and 20; VLAN 30–60 planned).
- Layer 2 hardening (PortFast, BPDU Guard, Root Guard, DTP off, DHCP snooping).
- Authorized management host (PC-MGMT) with SSH-only VTY.
- Five troubleshooting scenarios (plus optional FLT-06).
- SPOF register and expansion slots.

### Excluded Baseline

- Branch campus.
- OSPF and BGP.
- Dual-ISP production architecture.
- Production hardware deployment.
- Real TLS certificate validation and PKI (PT HTTPS is simulated).
- Advanced multi-chassis EtherChannel.
- Production load balancing or server HA.

### Packet Tracer Limitations

Feature support depends on selected models and simulator behavior. Unsupported features must be recorded as limitations. A production-design description is not evidence of Packet Tracer implementation.

Recorded simulator limits: HTTPS is simulated without certificates; PT ACLs are not stateful; DAI may be absent; WLC 3504 and AP 3702i features differ from real controllers (V18); the WLC sends management untagged, so the F0/2 trunk uses native VLAN 99 (V19); AP discovery needs DHCP option 150, not option 43 (V20); Server-PT has no DHCP exclusion list; `ipv6 dhcp pool`, `ipv6 nd prefix ... no-autoconfig` and `ipv6 dhcp relay destination` are not accepted on the cores (V5), so every IPv6 VLAN uses SLAAC; IPv6 requires SDM template `dual-ipv4-and-ipv6` (template `desktop default` rejects all IPv6 configuration).

## 16. Related Documents

- `project-requirements.md` v1.3
- `design-v1.1-improvements.md`
- `logical-topology.md` v1.4
- `physical-topology.md` v1.4
- `ipv4-plan.md` v1.4
- `ipv6-plan.md` v1.4
- `vlan-ip-plan.md` v1.4
- `packet-tracer-build-map.md` v1.3
- `campus-network-device-playbook.md` revision 7
- `campus-cli-per-device.md` revision 7
- `traceability-matrix.xlsx` (v1.1 delivered)
- `logical-topology.drawio`
- `physical-topology.drawio`
- `test-matrix.xlsx` (v1.1 delivered)
- `fault-reports/`

---

**Document Status:** Version 1.4 — Approved Design Baseline incorporating Design Improvement Pack v1.1, aligned with `ipv6-plan.md` v1.4 and playbook/CLI revision 7, pending implementation validation.
