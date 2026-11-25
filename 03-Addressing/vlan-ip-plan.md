# VLAN and IP Addressing Plan

**Project:** 3TIMA Campus Network  
**Document ID:** NET-ADDR-001  
**Version:** 1.4  
**Date:** 24 November 2026  
**Architecture:** Collapsed Core / Two-Tier Enterprise Campus  
**IPv4 Supernet:** `10.30.0.0/16`  
**IPv6 Prefix:** `2001:db8:3000::/48`  
**Status:** Approved Addressing Baseline v1.4 — incorporates Design Improvement Pack v1.1; IPv6 SLAAC on VLAN 10 and 20, expanded to VLAN 30–60 (planned); aligned with device playbook/CLI revision 7 (WLC 3504 + AP 3702i); pending implementation validation  
**Reference:** `project-requirements.md` v1.3, `network-architecture.md` v1.4, `logical-topology.md` v1.4, `physical-topology.md` v1.4, `design-v1.1-improvements.md`

---

## Revision History

| Version | Date | Description |
|---|---|---|
| 1.0 | 18 November 2026 | Initial VLAN and IP addressing plan |
| 1.2 | 19 November 2026 | Incorporates Design Improvement Pack v1.1 (CHG-01 to CHG-16); adds VLAN 100, complete address register, external addressing and PAT. |
| 1.3 | 23 November 2026 | Aligned with `network-architecture.md` v1.3: IPv6 on VLAN 10 and VLAN 20 uses SLAAC (limitation V5); SDM template `dual-ipv4-and-ipv6`; IPv6 first-hop dependency recorded. No IPv4 address changes. |
| 1.4 | 24 November 2026 | Aligned with `ipv6-plan.md` v1.4: SLAAC expanded to VLAN 30, 40, 50, 60 (planned), designated RA router per VLAN follows the HSRP Active core, IPv6 ACL parity extended to VLAN 30–60. Aligned with `campus-network-device-playbook.md` and `campus-cli-per-device.md` revision 7: WLC 3504 + AP 3702i replace WLC-PT + LAP-PT; ACC-SHARED F0/2 (WLC trunk) native VLAN 99 (was 999); pool `MGMT_AP` uses DHCP option 150 (was option 43), `lease 0 8`; WLC dynamic interfaces `10.30.90.20` / `10.30.80.20` recorded. No subnet changes. |

---

## 1. Purpose

This document defines the VLAN structure and IP addressing scheme for the 3TIMA Campus Network.

It provides:

- Logical network segmentation for four faculties and shared campus services.
- Consistent IPv4 and IPv6 addressing.
- Standardized default gateway allocation.
- Centralized IPv4 DHCP addressing with DNS service.
- IPv6 SLAAC on VLAN 10 and VLAN 20, expanded to VLAN 30, 40, 50 and 60 (planned).
- Dedicated network management and infrastructure segments.
- Routed transit, external test network and NAT/PAT.
- Complete address register (every routed link and device).
- Address allocation guidelines for future expansion.

All network devices and endpoints must follow this addressing plan.

## 2. Network Segmentation Overview

| VLAN ID | VLAN Name | Network Segment | Purpose |
|---:|---|---|---|
| 10 | FACULTY_A | Faculty A | Faculty A user devices |
| 20 | FACULTY_B | Faculty B | Faculty B user devices |
| 30 | FACULTY_C | Faculty C | Faculty C user devices |
| 40 | FACULTY_D | Faculty D | Faculty D user devices |
| 50 | ADMIN | Administration | Administrative staff devices |
| 60 | LIBRARY | Library | Library computers and services |
| 70 | SERVER_FARM | Server Farm | Centralized network services (DHCP+DNS `.10`, WEB `.12`) |
| 80 | GUEST | Guest Network | Guest wired and wireless access |
| 90 | WLAN_CORP | Corporate WLAN | Corporate wireless clients |
| 99 | MANAGEMENT | Network Management | Switch, router, WLC, AP and PC-MGMT management |
| **100** | **CORE_TRANSIT** | **Core-to-Core transit** | **Floating-default next-hop between cores (Po1 only, no hosts)** |
| 998 | PARKING | Unused Ports | Disabled or unused switch ports |
| 999 | NATIVE | Native VLAN | Native VLAN for trunk links |

**Security policy:**

- VLAN 1 must not be used for normal user access.
- VLAN 998 is reserved for unused switch ports.
- VLAN 999 is reserved as the native VLAN on trunks. **Exception:** the WLC trunk (ACC-SHARED F0/2) uses native VLAN 99 because the WLC 3504 sends management untagged (limitation V19).
- VLAN 998 and VLAN 999 must not be used for ordinary client communication.
- VLAN 99 is reserved for infrastructure management.
- **VLAN 100 is carried only on Po1 and is not allowed on any access trunk.** No hosts, no HSRP, no DHCP, no STP root role.

## 3. IPv4 Addressing Plan

The campus IPv4 addressing uses `10.30.0.0/16`. Each primary user or service VLAN receives a dedicated `/24` subnet.

| VLAN ID | VLAN Name | IPv4 Network | Subnet Mask | Default Gateway |
|---:|---|---|---|---|
| 10 | FACULTY_A | 10.30.10.0/24 | 255.255.255.0 | 10.30.10.1 |
| 20 | FACULTY_B | 10.30.20.0/24 | 255.255.255.0 | 10.30.20.1 |
| 30 | FACULTY_C | 10.30.30.0/24 | 255.255.255.0 | 10.30.30.1 |
| 40 | FACULTY_D | 10.30.40.0/24 | 255.255.255.0 | 10.30.40.1 |
| 50 | ADMIN | 10.30.50.0/24 | 255.255.255.0 | 10.30.50.1 |
| 60 | LIBRARY | 10.30.60.0/24 | 255.255.255.0 | 10.30.60.1 |
| 70 | SERVER_FARM | 10.30.70.0/24 | 255.255.255.0 | 10.30.70.1 |
| 80 | GUEST | 10.30.80.0/24 | 255.255.255.0 | 10.30.80.1 |
| 90 | WLAN_CORP | 10.30.90.0/24 | 255.255.255.0 | 10.30.90.1 |
| 99 | MANAGEMENT | 10.30.99.0/24 | 255.255.255.0 | 10.30.99.1 |

**VLAN 100 is a routed `/30` transit (`10.30.100.8/30`), not a `/24` user subnet** — see section 5.1. VLAN 998 and VLAN 999 have no IPv4 gateway addresses.

### 3.1 Default Gateway and HSRP Allocation

The two Layer 3 Core switches provide redundant default gateways using HSRP, subject to Packet Tracer device support.

HSRP uses per-VLAN load-sharing: CORE-SW1 is Active for VLAN 10, 30, 50, 70, 90 and CORE-SW2 is Active for VLAN 20, 40, 60, 80, 99, each acting as Standby for the other group. Full role and priority table in `logical-topology.tex` section 3.

Convention per routed user/service VLAN:

| Address | Assignment |
|---|---|
| `.1` | HSRP virtual IP address |
| `.2` | CORE-SW1 SVI address |
| `.3` | CORE-SW2 SVI address |
| `.4 – .20` | Reserved infrastructure addresses |
| `.21 – .254` | General host allocation range |

Example for VLAN 10:

| Device / Function | IPv4 Address |
|---|---|
| HSRP Virtual Gateway | 10.30.10.1 |
| CORE-SW1 | 10.30.10.2 |
| CORE-SW2 | 10.30.10.3 |
| Client Address Pool | 10.30.10.21 – 10.30.10.254 |

The same convention applies to other VLANs with the corresponding third octet. **VLAN 100 has no HSRP virtual address.**

### 3.2 Server Farm Address Allocation — VLAN 70

| Device / Service | IPv4 Address | Allocation |
|---|---|---|
| HSRP Gateway | 10.30.70.1 | Virtual |
| CORE-SW1 | 10.30.70.2 | Static |
| CORE-SW2 | 10.30.70.3 | Static |
| DHCP-DNS-SRV (DHCPv4 + DNS) | 10.30.70.10 | Static |
| Dedicated DNS | 10.30.70.11 | Reserved (not built) |
| WEB-SRV (HTTPS portal) | 10.30.70.12 | Static |
| OPS-SRV (AAA/Syslog/NTP) | 10.30.70.13 | Reserved |
| Additional servers | 10.30.70.14 – 10.30.70.20 | Reserved |

- **DNS is active on `.10`.** Clients use `10.30.70.10` as DNS.
- `.11` remains reserved for a future dedicated DNS server.
- `.13` is the OPS-SRV expansion slot.
- The dedicated DNS address must not be configured as a working DNS service until an actual DNS server is deployed and tested.

### 3.3 DHCPv4 Allocation

IPv4 client devices obtain their configuration from the centralized DHCP server in VLAN 70 (`10.30.70.10`).

**Server-PT Start-IP method:** Server-PT has no exclusion list, so the pool Start IP is `.21`.

| VLAN | DHCP Network | Gateway Option | DNS Option | Start IP | Reserved |
|---|---|---|---|---|---|
| 10 | 10.30.10.0/24 | 10.30.10.1 | 10.30.70.10 | .21 | .1 – .20 |
| 20 | 10.30.20.0/24 | 10.30.20.1 | 10.30.70.10 | .21 | .1 – .20 |
| 30 | 10.30.30.0/24 | 10.30.30.1 | 10.30.70.10 | .21 | .1 – .20 |
| 40 | 10.30.40.0/24 | 10.30.40.1 | 10.30.70.10 | .21 | .1 – .20 |
| 50 | 10.30.50.0/24 | 10.30.50.1 | 10.30.70.10 | .21 | .1 – .20 |
| 60 | 10.30.60.0/24 | 10.30.60.1 | 10.30.70.10 | .21 | .1 – .20 |
| 80 | 10.30.80.0/24 | 10.30.80.1 | 10.30.70.10 | .21 | .1 – .20 |
| 90 | 10.30.90.0/24 | 10.30.90.1 | 10.30.70.10 | .21 | .1 – .20 |

**IOS DHCP pool on CORE-SW2 — `MGMT_AP`** (demonstrates real `ip dhcp excluded-address` and AP autodiscovery via DHCP option 150):

```text
ip dhcp excluded-address 10.30.99.1 10.30.99.99
ip dhcp excluded-address 10.30.99.120 10.30.99.254
ip dhcp pool MGMT_AP
 network 10.30.99.0 255.255.255.0
 default-router 10.30.99.1
 option 150 ip 10.30.99.20
 lease 0 8
```

Pool range `.100–.119`. Option 150 replaced option 43 because the Cisco 3702i does not join the WLC 3504 with option 43 (limitation V20). **No `ip helper-address` on the VLAN 99 SVI** (pool is local). VLAN 70 and VLAN 99 use static addressing for servers and infrastructure.

Relay to the centralized server on client SVIs (both cores):

```cisco
interface vlan 10
 ip helper-address 10.30.70.10
```

Apply to VLAN 10, 20, 30, 40, 50, 60, 80, 90. Do **not** apply to VLAN 99 or VLAN 70.

The WLC dynamic interfaces `corp-int` (VLAN 90) and `guest-int` (VLAN 80) use `10.30.70.10` as DHCP server (section 5.4).

## 4. IPv6 Addressing Plan

Campus IPv6 uses `2001:db8:3000::/48`. Each designated VLAN receives a `/64`.

| VLAN ID | VLAN Name | IPv6 Prefix | Status |
|---:|---|---|---|
| 10 | FACULTY_A | 2001:db8:3000:10::/64 | Implemented (client validation pending) |
| 20 | FACULTY_B | 2001:db8:3000:20::/64 | Implemented (client validation pending) |
| 30 | FACULTY_C | 2001:db8:3000:30::/64 | Planned (SLAAC, not yet applied) |
| 40 | FACULTY_D | 2001:db8:3000:40::/64 | Planned (SLAAC, not yet applied) |
| 50 | ADMIN | 2001:db8:3000:50::/64 | Planned (SLAAC, not yet applied) |
| 60 | LIBRARY | 2001:db8:3000:60::/64 | Planned (SLAAC, not yet applied) |
| 70 | SERVER_FARM | 2001:db8:3000:70::/64 | Reserved |
| 80 | GUEST | 2001:db8:3000:80::/64 | Reserved |
| 90 | WLAN_CORP | 2001:db8:3000:90::/64 | Reserved |
| 99 | MANAGEMENT | 2001:db8:3000:99::/64 | Reserved |

**VLAN 100, VLAN 998 and VLAN 999 have no IPv6 configuration.** VLAN 100 is a routed transit with no hosts.

### 4.1 IPv6 Address Configuration Methods

| VLAN | Segment | IPv6 Method | Prefix | Designated Router (RA) |
|---:|---|---|---|---|
| 10 | FACULTY_A | SLAAC | 2001:db8:3000:10::/64 | CORE-SW1 |
| 20 | FACULTY_B | SLAAC (V5) | 2001:db8:3000:20::/64 | CORE-SW2 |
| 30 | FACULTY_C | SLAAC (planned) | 2001:db8:3000:30::/64 | CORE-SW1 |
| 40 | FACULTY_D | SLAAC (planned) | 2001:db8:3000:40::/64 | CORE-SW2 |
| 50 | ADMIN | SLAAC (planned) | 2001:db8:3000:50::/64 | CORE-SW1 |
| 60 | LIBRARY | SLAAC (planned) | 2001:db8:3000:60::/64 | CORE-SW2 |

**SLAAC — VLAN 10, 20 (implemented) and VLAN 30, 40, 50, 60 (planned):** RA provides the prefix, sent by the designated core, which is the HSRP Active core of that VLAN (CORE-SW1 for VLAN 10, 30, 50; CORE-SW2 for VLAN 20, 40, 60). Clients generate their own addresses. Verify address acquisition and default-router information on PC-F1 and PC-F2, and on PC-F3, PC-F4, PC-ADMIN and PC-LIB after the expansion is applied (`ipv6-plan.md` v1.4 section 6A). VLAN 30–60 count as implemented only after a client obtains a SLAAC address.

**DHCPv6 — not used (limitation V5):** a local DHCPv6 pool, `ipv6 nd prefix ... no-autoconfig` and `ipv6 dhcp relay destination` are not accepted on the cores. See `ipv6-plan.md` v1.4 sections 6 and 11.

The non-designated core suppresses RA on each IPv6 VLAN. IPv6 does not use HSRP: VLAN 10, 30 and 50 depend on CORE-SW1 and VLAN 20, 40 and 60 on CORE-SW2 for IPv6, with no failover (SPOF register). Both cores use SDM template `dual-ipv4-and-ipv6 default`. **IPv6 ACL parity** (`V6_CLIENT_IN`: ICMPv6 + DHCPv6 only) is applied inbound on VLAN 10 and 20 on both cores (FR-22, V13 passed) and planned for VLAN 30–60 (V6-017; see `network-architecture.md` §11.3 and `ipv6-plan.md` §8.1).

The prefixes for VLAN 70, 80, 90 and 99 are reserved. Their implementation status must be documented separately and must not be reported as operational until configured and tested.

## 5. Network Infrastructure Addressing

### 5.1 Routed Links and Transit Networks

Transit block: `10.30.100.0/24`, subdivided into `/30` subnets.

| Link | Subnet | Endpoint A | Endpoint B |
|---|---|---|---|
| CORE-SW1 F0/24 ↔ EDGE-R1 G0/0 | 10.30.100.0/30 | 10.30.100.1 (CORE-SW1) | 10.30.100.2 (EDGE-R1) |
| CORE-SW2 F0/24 ↔ EDGE-R1 G0/1 | 10.30.100.4/30 | 10.30.100.5 (CORE-SW2) | 10.30.100.6 (EDGE-R1) |
| **CORE-SW1 SVI 100 ↔ CORE-SW2 SVI 100 (Po1)** | **10.30.100.8/30** | **10.30.100.9 (CORE-SW1)** | **10.30.100.10 (CORE-SW2)** |
| EDGE-R1 G0/2 ↔ ISP-R1 G0/0 | 203.0.113.0/30 | 203.0.113.1 (ISP-R1) | 203.0.113.2 (EDGE-R1) |
| ISP-R1 G0/1 ↔ INET-SRV | 198.51.100.0/24 | 198.51.100.1 (ISP-R1) | 198.51.100.10 (INET-SRV) |

- **VLAN 100** is carried only on Po1; not allowed on any access trunk. No hosts.
- `203.0.113.0/24` and `198.51.100.0/24` are RFC 5737 documentation ranges outside the campus supernet.
- **PAT on EDGE-R1:** inside G0/0, G0/1; outside G0/2; `ip nat inside source list 1 interface g0/2 overload` with `permit 10.30.0.0 0.0.255.255`.
- **EDGE-R1 return routes per HSRP group:** VLAN 10/30/50/70/90 primary via `10.30.100.1`, backup `10.30.100.5` (AD 5); VLAN 20/40/60/80/99 primary via `10.30.100.5`, backup `10.30.100.1` (AD 5).
- A single EDGE-R1 remains a single point of failure. Dual core connections alone do not provide edge-router redundancy. **Known behaviour:** if both Core-to-Edge links fail, the two floating defaults loop to TTL expiry.

### 5.2 Management Addressing — VLAN 99

| Device | Management Address | Notes |
|---|---|---|
| CORE-SW1 | 10.30.99.2 | VLAN 99 SVI |
| CORE-SW2 | 10.30.99.3 | VLAN 99 SVI |
| ACC-F1 | 10.30.99.10 | Static |
| ACC-F2 | 10.30.99.11 | Static |
| ACC-F3 | 10.30.99.12 | Static |
| ACC-F4 | 10.30.99.13 | Static |
| ACC-SHARED | 10.30.99.14 | Static |
| WLC 3504 (`WLC-3TIMA`) | 10.30.99.20 | Static; management untagged (native VLAN 99 on ACC-SHARED F0/2) |
| AP-1, AP-2 (Cisco 3702i) | 10.30.99.100–119 (or .21/.22 static) | DHCP `MGMT_AP` on CORE-SW2, option 150 |
| **PC-MGMT** | **10.30.99.30** | **Static; authorized SSH source** |
| Reserved | 10.30.99.21–29, .120–254 | Future management allocation |

- **PC-MGMT `.30`** is the only permitted VTY source (`access-class`). The policy matrix denies VLAN 99 from all other VLANs, so the WLC GUI (`https://10.30.99.20`) is reachable from PC-MGMT but not from PC-ADMIN (by design).
- EDGE-R1 is managed through `10.30.100.2` / `.6` from PC-MGMT; return path is the `10.30.99.0/24` route via `10.30.100.5` (section 5.1). ISP-R1 is console-only.
- Final addresses should be adjusted if the selected Packet Tracer devices require different interface arrangements.

### 5.3 External Addressing

| Device | Address | Gateway | Notes |
|---|---|---|---|
| ISP-R1 G0/0 | 203.0.113.1/30 | — | Toward EDGE-R1 G0/2 |
| ISP-R1 G0/1 | 198.51.100.1/24 | — | Toward INET-SRV |
| EDGE-R1 G0/2 | 203.0.113.2/30 | 203.0.113.1 | PAT outside |
| INET-SRV | 198.51.100.10/24 | 198.51.100.1 | External web server (HTTP + HTTPS) |

ISP-R1 needs no route to `10.30.0.0/16` because PAT replies go to `203.0.113.2`.

### 5.4 WLC Dynamic Interfaces

The WLC 3504 carries SSID traffic on tagged dynamic interfaces over the ACC-SHARED F0/2 trunk (native 99, allowed 80, 90, 99). The addresses sit in the reserved `.4–.20` range, below the DHCP Start IP `.21`.

| Interface | VLAN | Address | Gateway | DHCP Server | SSID |
|---|---:|---|---|---|---|
| `corp-int` | 90 | 10.30.90.20/24 | 10.30.90.1 | 10.30.70.10 | `3TIMA-Corporate` |
| `guest-int` | 80 | 10.30.80.20/24 | 10.30.80.1 | 10.30.70.10 | `3TIMA-Guest` |

## 6. Complete Address Register

### 6.1 Routed Links

| Link | Subnet | Endpoint A | Endpoint B |
|---|---|---|---|
| CORE-SW1 F0/24 ↔ EDGE-R1 G0/0 | 10.30.100.0/30 | 10.30.100.1 | 10.30.100.2 |
| CORE-SW2 F0/24 ↔ EDGE-R1 G0/1 | 10.30.100.4/30 | 10.30.100.5 | 10.30.100.6 |
| CORE-SW1 ↔ CORE-SW2 (VLAN 100 over Po1) | 10.30.100.8/30 | 10.30.100.9 | 10.30.100.10 |
| EDGE-R1 G0/2 ↔ ISP-R1 G0/0 | 203.0.113.0/30 | 203.0.113.1 (ISP) | 203.0.113.2 (EDGE) |
| ISP-R1 G0/1 ↔ INET-SRV | 198.51.100.0/24 | 198.51.100.1 (ISP) | 198.51.100.10 (INET-SRV) |

### 6.2 Core SVIs

| VLAN | Name | HSRP VIP | CORE-SW1 | CORE-SW2 | IPv6 SW1 / SW2 |
|---:|---|---|---|---|---|
| 10 | FACULTY_A | .1 | .2 | .3 | `2001:db8:3000:10::1` / `::2` (RA from SW1) |
| 20 | FACULTY_B | .1 | .2 | .3 | `2001:db8:3000:20::1` / `::2` (RA from SW2, SLAAC) |
| 30 | FACULTY_C | .1 | .2 | .3 | `2001:db8:3000:30::1` / `::2` (RA from SW1, SLAAC, planned) |
| 40 | FACULTY_D | .1 | .2 | .3 | `2001:db8:3000:40::1` / `::2` (RA from SW2, SLAAC, planned) |
| 50 | ADMIN | .1 | .2 | .3 | `2001:db8:3000:50::1` / `::2` (RA from SW1, SLAAC, planned) |
| 60 | LIBRARY | .1 | .2 | .3 | `2001:db8:3000:60::1` / `::2` (RA from SW2, SLAAC, planned) |
| 70, 80, 90, 99 | per section 3 | .1 | .2 | .3 | Reserved, not configured |
| 100 | CORE_TRANSIT | none | 10.30.100.9 | 10.30.100.10 | None |

All IPv4 addresses follow `10.30.<VLAN>.x`.

### 6.3 Infrastructure and Endpoints

| Device | Address | VLAN | Allocation |
|---|---|---|---|
| ACC-F1 … ACC-F4 | 10.30.99.10 … .13 | 99 | Static |
| ACC-SHARED | 10.30.99.14 | 99 | Static |
| WLC 3504 | 10.30.99.20 | 99 | Static (untagged, native VLAN 99) |
| WLC `corp-int` | 10.30.90.20 | 90 | Static (dynamic interface) |
| WLC `guest-int` | 10.30.80.20 | 80 | Static (dynamic interface) |
| AP-1, AP-2 (Cisco 3702i) | 10.30.99.100–.119 (or .21, .22) | 99 | DHCP `MGMT_AP` (CORE-SW2, option 150) or static |
| PC-MGMT | 10.30.99.30 | 99 | Static |
| DHCP-DNS-SRV | 10.30.70.10 | 70 | Static |
| DNS (dedicated) | 10.30.70.11 | 70 | Reserved |
| WEB-SRV | 10.30.70.12 | 70 | Static |
| OPS-SRV | 10.30.70.13 | 70 | Reserved |
| INET-SRV | 198.51.100.10 | — | Static (external) |
| EDGE-R1 management | 10.30.100.2 / .6 | — | Transit addresses |
| Clients | `.21–.254` of the VLAN | per VLAN | DHCP |

## 7. VLAN Deployment Mapping

| Access Switch | Primary Deployment Area | VLANs Required |
|---|---|---|
| ACC-F1 | Faculty A | 10, 99 |
| ACC-F2 | Faculty B | 20, 99 |
| ACC-F3 | Faculty C | 30, 99 |
| ACC-F4 | Faculty D | 40, 99 |
| ACC-SHARED | Administration, Library, Server Farm, Guest, WLAN, Management | 50, 60, 70, 80, 90, 99 |

- VLAN 998 and VLAN 999 are configured where required for unused ports and trunk native VLAN settings.
- **VLAN 100 is carried only on Po1 and is never allowed on any access trunk.**
- ACC-SHARED F0/2 is a trunk to the WLC 3504 (**native 99**, allowed 80, 90, 99). This is the only trunk that does not use native VLAN 999; the WLC sends management untagged. On physical hardware, WLC management may be tagged (limitation V19).
- AP-1 and AP-2 (Cisco 3702i) connect to ACC-SHARED F0/5 and F0/6 (access VLAN 99). ACC-F1 to ACC-F4 carry no AP-related VLANs.
- The VLANs allowed on each trunk must be restricted to those required by the connected devices.

## 8. Addressing and Security Standards

1. Use the assigned subnet for each VLAN.
2. Do not assign duplicate IP addresses.
3. Reserve gateway and infrastructure addresses.
4. Use static addressing for network infrastructure and servers.
5. Use centralized DHCPv4 for designated client VLANs; Server-PT Start-IP `.21`; IOS `MGMT_AP` pool for APs.
6. Configure DHCP relay on the appropriate Layer 3 interfaces (not on VLAN 70 or VLAN 99).
7. Use `/64` prefixes for IPv6 LAN segments.
8. Verify IPv6 RA and SLAAC behavior on actual clients; only the designated core sends RA.
9. Do not use VLAN 1 for normal user access.
10. Use VLAN 999 as the native VLAN on trunk links (exception: WLC trunk ACC-SHARED F0/2 uses VLAN 99).
11. Place unused switch ports in VLAN 998 and administratively shut them down.
12. Restrict management access to PC-MGMT `10.30.99.30`; VTY `access-class`; SSH v2.
13. Restrict guest network access to internal campus resources through the inter-VLAN policy matrix (identical ACLs inbound on both cores).
14. Apply PAT on EDGE-R1 so `10.30.0.0/16` does not leak to the ISP; verify with `show ip nat translations`.
15. Apply IPv6 ACL parity (`V6_CLIENT_IN`) on VLAN 10 and 20 (validated) and on VLAN 30, 40, 50 and 60 (planned), or record the limitation.

## 9. Verification and Validation

| Test ID | Verification | Command / Action | Expected Result |
|---|---|---|---|
| IP-01 | VLAN creation | `show vlan brief` | All required VLANs exist (including 100 on cores) |
| IP-02 | SVI addresses | `show ip interface brief` | SVI addresses match the plan |
| IP-03 | Subnet allocation | Inspect client IP configuration | Clients use the correct subnet |
| IP-04 | Default gateway | `ipconfig /all` | Correct HSRP gateway assigned |
| IP-05 | DHCPv4 | Renew client lease | Client receives valid IPv4 configuration with DNS `10.30.70.10` |
| IP-06 | DHCP relay | Inspect SVI configuration | Correct DHCP server address configured |
| IP-07 | IPv6 addressing | `show ipv6 interface brief` | Interfaces use assigned prefixes |
| IP-08 | SLAAC (VLAN 10) | Inspect PC-F1 client | Client obtains IPv6 address via SLAAC |
| IP-09 | SLAAC (VLAN 20) | Inspect PC-F2; `ping 2001:DB8:3000:20::2` | Client obtains IPv6 address via SLAAC from `2001:db8:3000:20::/64` |
| IP-10 | Management connectivity | Ping management addresses | Authorized management endpoints reachable |
| IP-11 | Guest isolation | Guest-to-internal test | Restricted access blocked per matrix |
| **IP-12** | **VLAN 100 transit** | **`show interfaces trunk` on Po1** | **VLAN 100 carried on Po1; not on any access trunk** |
| **IP-13** | **AP pool** | **`show ip dhcp binding`, `show running-config \| include excluded`** | **APs lease `.100–.119`; exclusions present; pool advertises option 150** |
| **IP-14** | **PAT** | **`show ip nat translations` during external ping** | **Translations 10.30.x.x → 203.0.113.2** |
| **IP-15** | **External test destination** | **Browser/ping `198.51.100.10`** | **INET-SRV reachable through PAT** |
| **IP-16** | **PC-MGMT SSH** | **SSH from PC-MGMT; SSH from other VLAN** | **Succeeds from `.30`; fails from non-MGMT VLAN** |
| **IP-17** | **SLAAC (VLAN 30, 40, 50, 60 — planned)** | **Inspect PC-F3, PC-F4, PC-ADMIN, PC-LIB; ping the designated core SVI (`::1` on VLAN 30 and 50, `::2` on VLAN 40 and 60)** | **Client address within its VLAN `/64`; one default router; see V6-013 to V6-016** |
| **IP-18** | **WLC management and AP join** | **`https://10.30.99.20` from PC-MGMT and from PC-ADMIN; WLC GUI Wireless → Access Points** | **Opens from PC-MGMT, denied from PC-ADMIN; AP-1 and AP-2 joined** |

## 10. Implementation Notes and Limitations

- This document defines the planned addressing scheme; it does not prove services are operational.
- HSRP support and behavior must be verified on the selected Packet Tracer Layer 3 devices.
- IPv6 first-hop redundancy is not assumed from IPv4 HSRP; the IPv6 router per VLAN is a single point of failure.
- DHCPv6 is not used (limitation V5); IPv6 requires SDM template `dual-ipv4-and-ipv6` on both cores.
- DNS is active on `10.30.70.10`; the dedicated DNS address `.11` stays reserved.
- IPv6 on VLAN 30–60 is planned and must not be reported as operational until a client obtains a SLAAC address and `V6_CLIENT_IN` is evidenced on each SVI.
- Wireless uses a Cisco WLC 3504 and Cisco 3702i APs (WLC-PT and LAP-PT were replaced in playbook/CLI revision 7; limitation V18). If the WLC cannot manage the APs, fall back to standalone AccessPoint-PT with WPA2-PSK and record limitation V4/V7.
- Server-PT has no exclusion list — Start-IP `.21` is used; IOS `MGMT_AP` demonstrates `ip dhcp excluded-address`.
- PT HTTPS is simulated without certificates; do not claim TLS security.
- PT ACLs are not stateful; the Guest ACL deliberately has no `established` line.
- The transit links to EDGE-R1 do not eliminate the edge router as a single point of failure. If both Core-to-Edge links fail, the floating defaults loop to TTL expiry (documented).
- Final interface-to-address assignments must be recorded in the implementation configuration.

## 11. Document Control

| Version | Date | Description |
|---|---|---|
| 1.0 | 18 November 2026 | Initial VLAN and IP addressing plan |
| 1.2 | 19 November 2026 | Incorporates Design Improvement Pack v1.1; adds VLAN 100, complete address register, external addressing and PAT. |
| 1.3 | 23 November 2026 | Aligned with `network-architecture.md` v1.3: VLAN 20 uses SLAAC (V5); SDM template; IPv6 first-hop dependency. |
| 1.4 | 24 November 2026 | Aligned with `ipv6-plan.md` v1.4, `project-requirements.md` v1.3 and playbook/CLI revision 7 (see revision history above). |

**End of Document**
