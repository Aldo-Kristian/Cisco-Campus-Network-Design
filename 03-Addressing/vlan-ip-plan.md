# VLAN and IP Addressing Plan

**Project:** 3TIMA Campus Network  
**Document ID:** NET-ADDR-001  
**Version:** 1.5
**Date:** 5 December 2026
**Architecture:** Collapsed Core / Two-Tier Enterprise Campus, two independent campuses
**IPv4 Supernets:** `10.30.0.0/16` (Batam) and `10.31.0.0/16` (Tanjungpinang)
**IPv6 Prefixes:** `2001:db8:3000::/48` (Batam) and `2001:db8:3001::/48` (Tanjungpinang)
**Status:** Approved addressing baseline for two campuses; pending implementation validation
**Reference:** `project-requirements.md` 1.4, `network-architecture.md`, `logical-topology.md`, `physical-topology.md`, `00-Foundation/02-kapasitas.md`, `00-Foundation/04-wireless.md`

---

## 1. Purpose

This document defines the VLAN structure and IP addressing scheme for both 3TIMA campuses.

It provides:

- Logical network segmentation for four faculties per campus and shared campus services.
- Consistent IPv4 and IPv6 addressing.
- Standardized default gateway allocation.
- Centralized IPv4 DHCP addressing with DNS service.
- IPv6 SLAAC on VLAN 10, 20, 30, 40, 50 and 60.
- Dedicated AP management, network management, and infrastructure segments.
- Routed transit, external test network and NAT/PAT.
- Complete address register for every routed link and device.
- Address allocation guidelines for future expansion.

All network devices and endpoints must follow this addressing plan.

## 2. Network Segmentation Overview

Common VLANs:

| VLAN | Name | Campus A | Campus B | Purpose |
|---:|---|---|---|---|
| 10 | FTIM / FKP | 10.30.10.0/24 | 10.31.10.0/24 | Wired faculty 1 |
| 20 | FTDS / FPP | 10.30.20.0/24 | 10.31.20.0/24 | Wired faculty 2 |
| 30 | FMPL / FAPP | 10.30.30.0/24 | 10.31.30.0/24 | Wired faculty 3 |
| 40 | FBPI / FKBM | 10.30.40.0/24 | 10.31.40.0/24 | Wired faculty 4 |
| 50 | ADMIN | 10.30.50.0/24 | 10.31.50.0/24 | Administration |
| 60 | LIBRARY | 10.30.60.0/24 | 10.31.60.0/24 | Library computers |
| 70 | SERVER_FARM | 10.30.70.0/24 | 10.31.70.0/24 | Campus servers |
| 80 | GUEST | 10.30.80.0/24 | 10.31.80.0/23 | Guest wireless |
| 90 | WLAN_CORP | 10.30.90.0/23 | 10.31.90.0/23 | Staff wireless |
| 95 | AP_MGMT | 10.30.95.0/24 | 10.31.95.0/24 | AP management |
| 99 | MANAGEMENT | 10.30.99.0/24 | 10.31.99.0/24 | Network and WLAN management |
| 11 | WIFI_MHS_F1 | 10.30.128.0/22 | 10.31.128.0/22 | Student Wi-Fi, faculty 1 |
| 21 | WIFI_MHS_F2 | 10.30.132.0/22 | 10.31.132.0/22 | Student Wi-Fi, faculty 2 |
| 31 | WIFI_MHS_F3 | 10.30.136.0/22 | 10.31.136.0/22 | Student Wi-Fi, faculty 3 |
| 41 | WIFI_MHS_F4 | 10.30.140.0/22 | 10.31.140.0/22 | Student Wi-Fi, faculty 4 |
| 61 | WIFI_PUSTAKA | 10.30.144.0/22 | 10.31.144.0/23 | Library Wi-Fi |

Campus A only:

| VLAN | Name | Subnet | Purpose |
|---:|---|---|---|
| 71 | DMZ | 10.30.71.0/24 | Research and partner portal |
| 110 | LAB_INDUSTRI | 10.30.110.0/24 | PLC and robotics lab, static addressing |
| 120 | CYBER_LAB | 10.30.120.0/24 | Cyber range, Internet only |
| 150 | ASRAMA_INTL | 10.30.148.0/23 | International dormitory Wi-Fi |

Campus B only:

| VLAN | Name | Subnet | Purpose |
|---:|---|---|---|
| 115 | STASIUN_LAUT | 10.31.115.0/24 | Sea station sensors and local lab |
| 150 | ASRAMA_PUTRA | 10.31.148.0/22 | Male dormitory Wi-Fi |
| 151 | ASRAMA_PUTRI | 10.31.152.0/22 | Female dormitory Wi-Fi |

Other VLANs:

| VLAN | Name | Subnet | Purpose |
|---:|---|---|---|
| 100 | CORE_TRANSIT | 10.30.100.8/30, 10.31.100.8/30 | Floating-default transit on Po1 |
| 998 | PARKING | No user subnet | Unused ports |
| 999 | NATIVE | No user subnet | Trunk native VLAN |

**Security policy:**

- VLAN 1 must not be used for normal user access.
- VLAN 998 is reserved for unused switch ports.
- VLAN 999 is reserved as the native VLAN on trunks. **Exception:** the WLC trunk (`ACC-SHARED` / `ACC-SHARED-B` F0/2) uses native VLAN 99 because the WLC 3504 sends management untagged (limitation V19).
- VLAN 998 and VLAN 999 must not be used for ordinary client communication.
- VLAN 99 is reserved for infrastructure management.
- VLAN 95 is reserved for AP management.
- **VLAN 100 is carried only on Po1 and is not allowed on any access trunk.** No hosts, no HSRP, no DHCP, no STP root role.
- Wi-Fi client VLANs (11, 21, 31, 41, 61, 150, 151) are only on the WLC-to-core path. They are not configured on ordinary access switches and are not allowed on access trunk uplinks.

## 3. IPv4 Addressing Plan

Campus A uses `10.30.0.0/16`; Campus B uses `10.31.0.0/16`. Each VLAN has a dedicated subnet. Wi-Fi client VLANs use /22 or /23; wired and service VLANs use /24.

| VLAN | Name | Subnet A | Subnet B | Gateway | DHCP range |
|---:|---|---|---|---|---|
| 10 | FTIM / FKP | 10.30.10.0/24 | 10.31.10.0/24 | .1 | .21–.254 |
| 20 | FTDS / FPP | 10.30.20.0/24 | 10.31.20.0/24 | .1 | .21–.254 |
| 30 | FMPL / FAPP | 10.30.30.0/24 | 10.31.30.0/24 | .1 | .21–.254 |
| 40 | FBPI / FKBM | 10.30.40.0/24 | 10.31.40.0/24 | .1 | .21–.254 |
| 50 | ADMIN | 10.30.50.0/24 | 10.31.50.0/24 | .1 | .21–.254 |
| 60 | LIBRARY | 10.30.60.0/24 | 10.31.60.0/24 | .1 | .21–.254 |
| 70 | SERVER_FARM | 10.30.70.0/24 | 10.31.70.0/24 | .1 | Static servers |
| 80 | GUEST | 10.30.80.0/24 | 10.31.80.0/23 | .1 | 10.30.80.21–10.30.80.254 / 10.31.80.21–10.31.81.254 |
| 90 | WLAN_CORP | 10.30.90.0/23 | 10.31.90.0/23 | .1 | 10.30.90.21–10.30.91.254 / 10.31.90.21–10.31.91.254 |
| 95 | AP_MGMT | 10.30.95.0/24 | 10.31.95.0/24 | .1 | .10–.250 |
| 99 | MANAGEMENT | 10.30.99.0/24 | 10.31.99.0/24 | .1 | Static |
| 11 | WIFI_MHS_F1 | 10.30.128.0/22 | 10.31.128.0/22 | .1 | 10.30.128.21–10.30.131.254 / 10.31.128.21–10.31.131.254 |
| 21 | WIFI_MHS_F2 | 10.30.132.0/22 | 10.31.132.0/22 | .1 | 10.30.132.21–10.30.135.254 / 10.31.132.21–10.31.135.254 |
| 31 | WIFI_MHS_F3 | 10.30.136.0/22 | 10.31.136.0/22 | .1 | 10.30.136.21–10.30.139.254 / 10.31.136.21–10.31.139.254 |
| 41 | WIFI_MHS_F4 | 10.30.140.0/22 | 10.31.140.0/22 | .1 | 10.30.140.21–10.30.143.254 / 10.31.140.21–10.31.143.254 |
| 61 | WIFI_PUSTAKA | 10.30.144.0/22 | 10.31.144.0/23 | .1 | 10.30.144.21–10.30.147.254 / 10.31.144.21–10.31.145.254 |

Campus A only:

| VLAN | Name | Subnet | Gateway | DHCP range |
|---:|---|---|---|---|
| 71 | DMZ | 10.30.71.0/24 | .1 | .21–.254 |
| 110 | LAB_INDUSTRI | 10.30.110.0/24 | .1 | Static .10–.200 |
| 120 | CYBER_LAB | 10.30.120.0/24 | .1 | .21–.254 |
| 150 | ASRAMA_INTL | 10.30.148.0/23 | .1 | 10.30.148.21–10.30.149.254 |

Campus B only:

| VLAN | Name | Subnet | Gateway | DHCP range |
|---:|---|---|---|---|
| 115 | STASIUN_LAUT | 10.31.115.0/24 | .1 | .21–.254 |
| 150 | ASRAMA_PUTRA | 10.31.148.0/22 | .1 | 10.31.148.21–10.31.151.254 |
| 151 | ASRAMA_PUTRI | 10.31.152.0/22 | .1 | 10.31.152.21–10.31.155.254 |

VLAN 61 Kampus B memakai `10.31.144.0/23` dengan mask `255.255.254.0`. HSRP VIP `10.31.144.1`, CORE-SW1-B `.2`, CORE-SW2-B `.3`, dan rentang DHCP `10.31.144.21–10.31.145.254`.

**VLAN 100 is a routed `/30` transit (`10.30.100.8/30` and `10.31.100.8/30`), not a `/24` user subnet**; see section 5.1. VLAN 998 and VLAN 999 have no IPv4 gateway addresses. VLAN 110 has no DHCP pool; its devices use static addresses from `.10` to `.200` and the HSRP gateway `.1`.

### 3.1 Default Gateway and HSRP Allocation

The two Layer 3 Core switches on each campus provide redundant default gateways using HSRP, subject to Packet Tracer device support.

| VLAN | Campus A Active | Campus B Active |
|---:|---|---|
| 10, 30, 50, 70, 90, 95 | CORE-SW1 | CORE-SW1-B |
| 20, 40, 60, 80, 99 | CORE-SW2 | CORE-SW2-B |
| 11, 31 | CORE-SW1 | CORE-SW1-B |
| 21, 41, 61 | CORE-SW2 | CORE-SW2-B |
| 71, 110 | CORE-SW1 | — |
| 120, 150 (A) | CORE-SW2 | — |
| 115, 151 | — | CORE-SW1-B |
| 150 (B) | — | CORE-SW2-B |

Convention per routed user/service VLAN:

| Address | Assignment |
|---|---|
| `.1` | HSRP virtual IP address |
| `.2` | CORE-SW1 (or CORE-SW1-B) SVI address |
| `.3` | CORE-SW2 (or CORE-SW2-B) SVI address |
| `.4 – .20` | Reserved infrastructure addresses |
| `.21 – end` | General host allocation range |

Example for VLAN 10:

| Device / Function | IPv4 Address |
|---|---|
| HSRP Virtual Gateway | 10.30.10.1 |
| CORE-SW1 | 10.30.10.2 |
| CORE-SW2 | 10.30.10.3 |
| Client Address Pool | 10.30.10.21 – 10.30.10.254 |

The same convention applies to other VLANs with the corresponding third octet. **VLAN 100 has no HSRP virtual address.** HSRP group numbers equal the VLAN ID. Preemption is enabled on all core switches. STP root placement follows the same active core for each VLAN.

### 3.2 Server Farm Address Allocation — VLAN 70

Campus A, VLAN 70:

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

Campus B, VLAN 70:

| Device / Service | IPv4 Address | Allocation |
|---|---|---|
| HSRP Gateway | 10.31.70.1 | Virtual |
| CORE-SW1-B | 10.31.70.2 | Static |
| CORE-SW2-B | 10.31.70.3 | Static |
| DHCP-DNS-SRV-B | 10.31.70.10 | Static |
| WEB-SRV-B (HTTPS portal) | 10.31.70.12 | Static |
| OPS-SRV-B | 10.31.70.13 | Reserved |

Campus A, VLAN 71 DMZ:

| Device / Service | IPv4 Address | Allocation |
|---|---|---|
| HSRP Gateway | 10.30.71.1 | Virtual |
| CORE-SW1 | 10.30.71.2 | Static |
| CORE-SW2 | 10.30.71.3 | Static |
| DMZ-SRV | 10.30.71.10 | Static |
| Reserved | 10.30.71.11 – 10.30.71.20 | Future DMZ services |

- **DNS is active on `.10`.** Clients use `10.30.70.10` or `10.31.70.10` as DNS.
- `.11` remains reserved for a future dedicated DNS server.
- `.13` is the OPS-SRV expansion slot.
- The dedicated DNS address must not be configured as a working DNS service until an actual DNS server is deployed and tested.
- The DMZ server is reachable from outside through a static NAT port forward on EDGE-R1 using the explicit outside address `203.0.113.2:443` (PT 9.0.1 rejects the `interface` form). It cannot initiate connections to client VLANs.

### 3.3 DHCPv4 Allocation

IPv4 client devices obtain their configuration from the campus DHCP server in VLAN 70: `10.30.70.10` on Campus A and `10.31.70.10` on Campus B.

**Server-PT Start-IP method:** Server-PT has no exclusion list, so the pool Start IP is `.21`. One pool is created per client VLAN.

| VLAN | Campus A network | Campus B network | Gateway | DNS |
|---:|---|---|---|---|
| 10 | 10.30.10.0/24 | 10.31.10.0/24 | .1 | .70.10 |
| 20 | 10.30.20.0/24 | 10.31.20.0/24 | .1 | .70.10 |
| 30 | 10.30.30.0/24 | 10.31.30.0/24 | .1 | .70.10 |
| 40 | 10.30.40.0/24 | 10.31.40.0/24 | .1 | .70.10 |
| 50 | 10.30.50.0/24 | 10.31.50.0/24 | .1 | .70.10 |
| 60 | 10.30.60.0/24 | 10.31.60.0/24 | .1 | .70.10 |
| 80 | 10.30.80.0/24 | 10.31.80.0/23 | .1 | .70.10 |
| 90 | 10.30.90.0/23 | 10.31.90.0/23 | .1 | .70.10 |
| 11 | 10.30.128.0/22 | 10.31.128.0/22 | .1 | .70.10 |
| 21 | 10.30.132.0/22 | 10.31.132.0/22 | .1 | .70.10 |
| 31 | 10.30.136.0/22 | 10.31.136.0/22 | .1 | .70.10 |
| 41 | 10.30.140.0/22 | 10.31.140.0/22 | .1 | .70.10 |
| 61 | 10.30.144.0/22 | 10.31.144.0/23 | .1 | .70.10 |
| 71 | 10.30.71.0/24 | — | .1 | .70.10 |
| 120 | 10.30.120.0/24 | — | .1 | .70.10 |
| 150 | 10.30.148.0/23 | 10.31.148.0/22 | .1 | .70.10 |
| 151 | — | 10.31.152.0/22 | .1 | .70.10 |
| 115 | — | 10.31.115.0/24 | .1 | .70.10 |

VLAN 95 uses the IOS pool `AP_POOL` on CORE-SW2, not the Server-PT. VLAN 110 uses static addresses and has no pool. VLAN 70 and VLAN 99 use static addresses.

**IOS DHCP pool on CORE-SW2 — `AP_POOL`** (AP autodiscovery via DHCP option 150):

```text
ip dhcp excluded-address 10.30.95.1 10.30.95.9
ip dhcp excluded-address 10.30.95.251 10.30.95.254
ip dhcp pool AP_POOL
 network 10.30.95.0 255.255.255.0
 default-router 10.30.95.1
 option 150 ip 10.30.99.20
 lease 0 8
```

On Campus B, replace `10.30.95` with `10.31.95` and the WLC address with `10.31.99.20`.

The `MGMT_AP` pool on VLAN 99 is retained as a backup. It leases `.100–.119` and keeps option 150:

```text
ip dhcp excluded-address 10.30.99.1 10.30.99.99
ip dhcp excluded-address 10.30.99.120 10.30.99.254
ip dhcp pool MGMT_AP
 network 10.30.99.0 255.255.255.0
 default-router 10.30.99.1
 option 150 ip 10.30.99.20
 lease 0 8
```

On Campus B, use `10.31.99.0`, `10.31.99.1`, and `10.31.99.20`.

**Lease policy:**

| Client type | Lease |
|---|---|
| Student Wi-Fi | 2 hours |
| Dormitory Wi-Fi | 2 hours |
| Staff Wi-Fi | 8 hours |
| Wired | 1 day |
| Guest B | 1 hour |
| AP pool | 8 hours |

Relay to the centralized server on client SVIs (both cores):

```cisco
interface vlan 10
 ip helper-address 10.30.70.10
```

Apply to VLAN 10, 20, 30, 40, 50, 60, 80, 90, 11, 21, 31, 41, 61, 71, 120, and 150/151 on Campus A and B. Do **not** apply to VLAN 95 (local `AP_POOL`), VLAN 110 (static), VLAN 70, or VLAN 99.

The WLC dynamic interfaces use `10.30.70.10` or `10.31.70.10` as DHCP server (section 5.4).

## 4. IPv6 Addressing Plan

Campus A uses `2001:db8:3000::/48`; Campus B uses `2001:db8:3001::/48`. Each designated VLAN receives a `/64`. IPv6 applies only to VLAN 10, 20, 30, 40, 50 and 60. All new VLANs use IPv4 only.

| VLAN | Name A | Name B | Prefix A | Prefix B | Status |
|---:|---|---|---|---|---|
| 10 | FTIM | FKP | 2001:db8:3000:10::/64 | 2001:db8:3001:10::/64 | Implemented, client validation pending |
| 20 | FTDS | FPP | 2001:db8:3000:20::/64 | 2001:db8:3001:20::/64 | Implemented, client validation pending |
| 30 | FMPL | FAPP | 2001:db8:3000:30::/64 | 2001:db8:3001:30::/64 | Planned (SLAAC) |
| 40 | FBPI | FKBM | 2001:db8:3000:40::/64 | 2001:db8:3001:40::/64 | Planned (SLAAC) |
| 50 | ADMIN | ADMIN | 2001:db8:3000:50::/64 | 2001:db8:3001:50::/64 | Planned (SLAAC) |
| 60 | LIBRARY | LIBRARY | 2001:db8:3000:60::/64 | 2001:db8:3001:60::/64 | Planned (SLAAC) |

**VLAN 100, VLAN 998 and VLAN 999 have no IPv6 configuration.** VLAN 100 is a routed transit with no hosts. VLAN 11, 21, 31, 41, 61, 71, 80, 90, 95, 110, 115, 120, 150 and 151 are IPv4 only.

### 4.1 IPv6 Address Configuration Methods

| VLAN | Segment | IPv6 Method | Prefix A | Prefix B | Designated Router |
|---:|---|---|---|---|---|
| 10 | Faculty 1 | SLAAC | 2001:db8:3000:10::/64 | 2001:db8:3001:10::/64 | CORE-SW1 |
| 20 | Faculty 2 | SLAAC | 2001:db8:3000:20::/64 | 2001:db8:3001:20::/64 | CORE-SW2 |
| 30 | Faculty 3 | SLAAC, planned | 2001:db8:3000:30::/64 | 2001:db8:3001:30::/64 | CORE-SW1 |
| 40 | Faculty 4 | SLAAC, planned | 2001:db8:3000:40::/64 | 2001:db8:3001:40::/64 | CORE-SW2 |
| 50 | Administration | SLAAC, planned | 2001:db8:3000:50::/64 | 2001:db8:3001:50::/64 | CORE-SW1 |
| 60 | Library | SLAAC, planned | 2001:db8:3000:60::/64 | 2001:db8:3001:60::/64 | CORE-SW2 |

**SLAAC - VLAN 10 and 20 (implemented) and VLAN 30, 40, 50, 60 (planned):** RA provides the prefix, sent by the designated core, which is the HSRP Active core of that VLAN. Clients generate their own addresses. Verify address acquisition and default-router information on the sample clients. VLAN 30-60 count as implemented only after a client obtains a SLAAC address.

**DHCPv6 - not used (limitation V5):** a local DHCPv6 pool, `ipv6 nd prefix ... no-autoconfig` and `ipv6 dhcp relay destination` are not accepted on the cores. See `ipv6-plan.md` sections 6 and 11.

The non-designated core suppresses RA on each IPv6 VLAN. IPv6 does not use HSRP: VLAN 10, 30 and 50 depend on CORE-SW1 and VLAN 20, 40 and 60 on CORE-SW2 for IPv6, with no failover (SPOF register). Both cores use SDM template `dual-ipv4-and-ipv6 default`. **IPv6 ACL parity** (`V6_CLIENT_IN`: ICMPv6 + DHCPv6 only) is applied inbound on VLAN 10 and 20 on both cores (FR-22, V13 passed) and planned for VLAN 30-60 (V6-017; see `network-architecture.md` section 11.3 and `ipv6-plan.md` section 8.1).

## 5. Network Infrastructure Addressing

### 5.1 Routed Links and Transit Networks

Campus A transit block: `10.30.100.0/24`. Campus B transit block: `10.31.100.0/24`.

| Link | Subnet | Endpoint A | Endpoint B |
|---|---|---|---|
| CORE-SW1 F0/24 ↔ EDGE-R1 G0/0 | 10.30.100.0/30 | 10.30.100.1 (CORE-SW1) | 10.30.100.2 (EDGE-R1) |
| CORE-SW2 F0/24 ↔ EDGE-R1 G0/1 | 10.30.100.4/30 | 10.30.100.5 (CORE-SW2) | 10.30.100.6 (EDGE-R1) |
| CORE-SW1 SVI 100 ↔ CORE-SW2 SVI 100 (Po1) | 10.30.100.8/30 | 10.30.100.9 (CORE-SW1) | 10.30.100.10 (CORE-SW2) |
| CORE-SW1-B F0/24 ↔ EDGE-R1-B G0/0 | 10.31.100.0/30 | 10.31.100.1 (CORE-SW1-B) | 10.31.100.2 (EDGE-R1-B) |
| CORE-SW2-B F0/24 ↔ EDGE-R1-B G0/1 | 10.31.100.4/30 | 10.31.100.5 (CORE-SW2-B) | 10.31.100.6 (EDGE-R1-B) |
| CORE-SW1-B SVI 100 ↔ CORE-SW2-B SVI 100 (Po1) | 10.31.100.8/30 | 10.31.100.9 (CORE-SW1-B) | 10.31.100.10 (CORE-SW2-B) |
| EDGE-R1 G0/2 ↔ ISP-R1 G0/0 | 203.0.113.0/30 | 203.0.113.1 (ISP-R1) | 203.0.113.2 (EDGE-R1) |
| ISP-R1 G0/1 ↔ INET-SRV | 198.51.100.0/24 | 198.51.100.1 (ISP-R1) | 198.51.100.10 (INET-SRV) |
| EDGE-R1-B G0/2 ↔ ISP-R1-B G0/0 | 203.0.113.4/30 | 203.0.113.5 (ISP-R1-B) | 203.0.113.6 (EDGE-R1-B) |
| ISP-R1 G0/2 ↔ ISP-R1-B G0/1 | 203.0.113.8/30 | 203.0.113.9 (ISP-R1) | 203.0.113.10 (ISP-R1-B) |

- **VLAN 100** is carried only on Po1; not allowed on any access trunk. No hosts.
- `203.0.113.0/24` and `198.51.100.0/24` are RFC 5737 documentation ranges outside the campus supernets.
- **PAT on EDGE-R1:** inside G0/0 and G0/1, outside G0/2, `ip nat inside source list 1 interface g0/2 overload`, with `permit 10.30.0.0 0.0.255.255`.
- **PAT on EDGE-R1-B:** inside G0/0 and G0/1, outside G0/2, `ip nat inside source list 1 interface g0/2 overload`, with `permit 10.31.0.0 0.0.255.255`.
- **DMZ static NAT on EDGE-R1:** HTTPS on `203.0.113.2:443` is forwarded to `10.30.71.10:443` with the explicit global-address form. PT 9.0.1 rejects the `interface` form; the explicit form is accepted and appears in `show ip nat translations`. End-to-end HTTPS testing remains Pending (V21, EXP-08).
- **EDGE-R1 return routes, Campus A:**
  - CORE-SW1 group: VLAN 10/24, 11/22, 30/24, 31/22, 50/24, 70/24, 71/24, 90/23, 95/24, 110/24 via `10.30.100.1`; backup via `10.30.100.5` (AD 5).
  - CORE-SW2 group: VLAN 20/24, 21/22, 40/24, 41/22, 60/24, 61/22, 80/24, 99/24, 120/24, 150/23 via `10.30.100.5`; backup via `10.30.100.1` (AD 5).
- **EDGE-R1-B return routes, Campus B:**
  - CORE-SW1-B group: VLAN 10/24, 11/22, 30/24, 31/22, 50/24, 70/24, 90/23, 95/24, 115/24, 151/22 via `10.31.100.1`; backup via `10.31.100.5` (AD 5).
  - CORE-SW2-B group: VLAN 20/24, 21/22, 40/24, 41/22, 60/24, 61/23, 80/23, 99/24, 150/22 via `10.31.100.5`; backup via `10.31.100.1` (AD 5).
- A single edge router per campus remains a single point of failure. Dual core connections alone do not provide edge-router redundancy. **Known behaviour:** if both Core-to-Edge links fail, the two floating defaults loop to TTL expiry.

### 5.2 Management Addressing - VLAN 99

Campus A:

| Device | Management Address | Notes |
|---|---|---|
| CORE-SW1 | 10.30.99.2 | VLAN 99 SVI |
| CORE-SW2 | 10.30.99.3 | VLAN 99 SVI |
| ACC-F1 | 10.30.99.10 | Static |
| ACC-F2 | 10.30.99.11 | Static |
| ACC-F3 | 10.30.99.12 | Static |
| ACC-F4 | 10.30.99.13 | Static |
| ACC-SHARED | 10.30.99.14 | Static |
| ACC-LIB | 10.30.99.15 | Static |
| ACC-ASRAMA | 10.30.99.16 | Static |
| WLC | 10.30.99.20 | Static; management untagged (native 99) |
| PC-MGMT | 10.30.99.30 | Static; authorized SSH source |
| APs | 10.30.95.10–250 | DHCP `AP_POOL` in VLAN 95, option 150 |
| AP fallback | 10.30.99.100–119 | DHCP `MGMT_AP` backup |

Campus B:

| Device | Management Address | Notes |
|---|---|---|
| CORE-SW1-B | 10.31.99.2 | VLAN 99 SVI |
| CORE-SW2-B | 10.31.99.3 | VLAN 99 SVI |
| ACC-F1-B | 10.31.99.10 | Static |
| ACC-F2-B | 10.31.99.11 | Static |
| ACC-F3-B | 10.31.99.12 | Static |
| ACC-F4-B | 10.31.99.13 | Static |
| ACC-SHARED-B | 10.31.99.14 | Static |
| ACC-ASRAMA-B | 10.31.99.15 | Static |
| ACC-LAUT-B | 10.31.99.16 | Static |
| WLC-B | 10.31.99.20 | Static; management untagged (native 99) |
| PC-MGMT | 10.31.99.30 | Static; authorized SSH source |
| APs | 10.31.95.10–250 | DHCP `AP_POOL` in VLAN 95, option 150 |
| AP fallback | 10.31.99.100–119 | DHCP `MGMT_AP` backup |

- **PC-MGMT** is the only permitted VTY source (`access-class`). The policy matrix denies VLAN 99 from all other VLANs, so the WLC GUI is reachable from PC-MGMT but not from PC-ADMIN (by design).
- EDGE routers are managed through their transit addresses from PC-MGMT; the return path is the VLAN 99 route via the active core. ISP routers are console-only.
- Final addresses should be adjusted if the selected Packet Tracer devices require different interface arrangements.

### 5.3 External Addressing

| Device | Address | Gateway | Notes |
|---|---|---|---|
| ISP-R1 G0/0 | 203.0.113.1/30 | - | Toward EDGE-R1 G0/2 |
| ISP-R1 G0/1 | 198.51.100.1/24 | - | Toward INET-SRV |
| ISP-R1 G0/2 | 203.0.113.9/30 | - | Toward ISP-R1-B G0/1 |
| EDGE-R1 G0/2 | 203.0.113.2/30 | 203.0.113.1 | PAT outside |
| EDGE-R1-B G0/2 | 203.0.113.6/30 | 203.0.113.5 | PAT outside |
| ISP-R1-B G0/0 | 203.0.113.5/30 | - | Toward EDGE-R1-B G0/2 |
| ISP-R1-B G0/1 | 203.0.113.10/30 | - | Toward ISP-R1 G0/2 |
| INET-SRV | 198.51.100.10/24 | 198.51.100.1 | External web server (HTTP + HTTPS) |

ISP routers need no route to the campus supernets because PAT replies go to the edge router public addresses.

### 5.4 WLC Dynamic Interfaces

The WLC carries SSID traffic on tagged dynamic interfaces over the `ACC-SHARED` / `ACC-SHARED-B` F0/2 trunk (native 99). The addresses sit in the reserved `.4–.20` range, below the DHCP Start IP `.21`.

Campus A:

| Interface | VLAN | Address | Gateway | DHCP Server | SSID |
|---|---:|---|---|---|---|
| `mhs-f1` | 11 | 10.30.128.20/22 | 10.30.128.1 | 10.30.70.10 | Kampus-Mahasiswa |
| `mhs-f2` | 21 | 10.30.132.20/22 | 10.30.132.1 | 10.30.70.10 | Kampus-Mahasiswa |
| `mhs-f3` | 31 | 10.30.136.20/22 | 10.30.136.1 | 10.30.70.10 | Kampus-Mahasiswa |
| `mhs-f4` | 41 | 10.30.140.20/22 | 10.30.140.1 | 10.30.70.10 | Kampus-Mahasiswa |
| `pustaka` | 61 | 10.30.144.20/22 | 10.30.144.1 | 10.30.70.10 | Kampus-Mahasiswa |
| `corp-int` | 90 | 10.30.90.20/23 | 10.30.90.1 | 10.30.70.10 | Kampus-Staf |
| `guest-int` | 80 | 10.30.80.20/24 | 10.30.80.1 | 10.30.70.10 | Kampus-Tamu |
| `asrama-int` | 150 | 10.30.148.20/23 | 10.30.148.1 | 10.30.70.10 | Kampus-Asrama |

Campus B:

| Interface | VLAN | Address | Gateway | DHCP Server | SSID |
|---|---:|---|---|---|---|
| `mhs-f1` | 11 | 10.31.128.20/22 | 10.31.128.1 | 10.31.70.10 | Kampus-Mahasiswa |
| `mhs-f2` | 21 | 10.31.132.20/22 | 10.31.132.1 | 10.31.70.10 | Kampus-Mahasiswa |
| `mhs-f3` | 31 | 10.31.136.20/22 | 10.31.136.1 | 10.31.70.10 | Kampus-Mahasiswa |
| `mhs-f4` | 41 | 10.31.140.20/22 | 10.31.140.1 | 10.31.70.10 | Kampus-Mahasiswa |
| `pustaka` | 61 | 10.31.144.20/23 | 10.31.144.1 | 10.31.70.10 | Kampus-Mahasiswa |
| `corp-int` | 90 | 10.31.90.20/23 | 10.31.90.1 | 10.31.70.10 | Kampus-Staf |
| `guest-int` | 80 | 10.31.80.20/23 | 10.31.80.1 | 10.31.70.10 | Kampus-Tamu |
| `asrama-putra` | 150 | 10.31.148.20/22 | 10.31.148.1 | 10.31.70.10 | Kampus-Asrama |
| `asrama-putri` | 151 | 10.31.152.20/22 | 10.31.152.1 | 10.31.70.10 | Kampus-Asrama |

AP management addresses come from `AP_POOL`, not from the WLC dynamic interfaces. The WLC itself stays in VLAN 99 at `.20`.

## 6. Complete Address Register

### 6.1 Routed Links

| Link | Subnet | Endpoint A | Endpoint B |
|---|---|---|---|
| CORE-SW1 F0/24 ↔ EDGE-R1 G0/0 | 10.30.100.0/30 | 10.30.100.1 | 10.30.100.2 |
| CORE-SW2 F0/24 ↔ EDGE-R1 G0/1 | 10.30.100.4/30 | 10.30.100.5 | 10.30.100.6 |
| CORE-SW1 ↔ CORE-SW2 (VLAN 100 over Po1) | 10.30.100.8/30 | 10.30.100.9 | 10.30.100.10 |
| CORE-SW1-B F0/24 ↔ EDGE-R1-B G0/0 | 10.31.100.0/30 | 10.31.100.1 | 10.31.100.2 |
| CORE-SW2-B F0/24 ↔ EDGE-R1-B G0/1 | 10.31.100.4/30 | 10.31.100.5 | 10.31.100.6 |
| CORE-SW1-B ↔ CORE-SW2-B (VLAN 100 over Po1) | 10.31.100.8/30 | 10.31.100.9 | 10.31.100.10 |
| EDGE-R1 G0/2 ↔ ISP-R1 G0/0 | 203.0.113.0/30 | 203.0.113.1 (ISP) | 203.0.113.2 (EDGE) |
| ISP-R1 G0/1 ↔ INET-SRV | 198.51.100.0/24 | 198.51.100.1 (ISP) | 198.51.100.10 (INET-SRV) |
| EDGE-R1-B G0/2 ↔ ISP-R1-B G0/0 | 203.0.113.4/30 | 203.0.113.5 (ISP-B) | 203.0.113.6 (EDGE-B) |
| ISP-R1 G0/2 ↔ ISP-R1-B G0/1 | 203.0.113.8/30 | 203.0.113.9 (ISP) | 203.0.113.10 (ISP-B) |

### 6.2 Core SVIs

| VLAN | HSRP VIP | Campus A SW1 / SW2 | Campus B SW1 / SW2 | IPv6 |
|---:|---|---|---|---|
| 10 | .1 | .2 / .3 | .2 / .3 | A `3000:10::1/::2`, B `3001:10::1/::2` |
| 20 | .1 | .2 / .3 | .2 / .3 | A `3000:20::1/::2`, B `3001:20::1/::2` |
| 30 | .1 | .2 / .3 | .2 / .3 | A `3000:30`, B `3001:30` (planned) |
| 40 | .1 | .2 / .3 | .2 / .3 | A `3000:40`, B `3001:40` (planned) |
| 50 | .1 | .2 / .3 | .2 / .3 | A `3000:50`, B `3001:50` (planned) |
| 60 | .1 | .2 / .3 | .2 / .3 | A `3000:60`, B `3001:60` (planned) |
| 11 | .1 | .2 / .3 | .2 / .3 | None |
| 21 | .1 | .2 / .3 | .2 / .3 | None |
| 31 | .1 | .2 / .3 | .2 / .3 | None |
| 41 | .1 | .2 / .3 | .2 / .3 | None |
| 61 | .1 | .2 / .3 | .2 / .3 | None |
| 70 | .1 | .2 / .3 | .2 / .3 | None |
| 71 | .1 | .2 / .3 | - | None |
| 80 | .1 | .2 / .3 | .2 / .3 | None |
| 90 | .1 | .2 / .3 | .2 / .3 | None |
| 95 | .1 | .2 / .3 | .2 / .3 | None |
| 99 | .1 | .2 / .3 | .2 / .3 | None |
| 100 | none | .9 / .10 | .9 / .10 | None |
| 110 | .1 | .2 / .3 | - | None |
| 115 | .1 | - | .2 / .3 | None |
| 120 | .1 | .2 / .3 | - | None |
| 150 | .1 | .2 / .3 (A asrama) | .2 / .3 (B putra) | None |
| 151 | .1 | - | .2 / .3 (B putri) | None |

All Campus A IPv4 addresses follow `10.30.<VLAN>.x`; all Campus B addresses follow `10.31.<VLAN>.x`. The HSRP VIP is always `.1`; `.2` is the first core and `.3` is the second core, regardless of which is Active.

### 6.3 Infrastructure and Endpoints

| Device | Campus A | Campus B | VLAN | Allocation |
|---|---|---|---|---|
| ACC-F1 … ACC-F4 | 10.30.99.10 … .13 | 10.31.99.10 … .13 | 99 | Static |
| ACC-SHARED | 10.30.99.14 | 10.31.99.14 | 99 | Static |
| ACC-LIB / ACC-ASRAMA | 10.30.99.15 / .16 | - | 99 | Static |
| ACC-ASRAMA-B / ACC-LAUT-B | - | 10.31.99.15 / .16 | 99 | Static |
| WLC | 10.30.99.20 | 10.31.99.20 | 99 | Static |
| APs | 10.30.95.10–250 | 10.31.95.10–250 | 95 | DHCP `AP_POOL`, option 150 |
| PC-MGMT | 10.30.99.30 | 10.31.99.30 | 99 | Static |
| PC-PLC | 10.30.110.10 | - | 110 | Static |
| PC-CYBER | DHCP from 10.30.120.21 | - | 120 | DHCP |
| DHCP-DNS-SRV | 10.30.70.10 | 10.31.70.10 | 70 | Static |
| DNS (dedicated) | 10.30.70.11 | 10.31.70.11 | 70 | Reserved |
| WEB-SRV | 10.30.70.12 | 10.31.70.12 | 70 | Static |
| OPS-SRV | 10.30.70.13 | 10.31.70.13 | 70 | Reserved |
| DMZ-SRV | 10.30.71.10 | - | 71 | Static |
| Sea station sensor | - | 10.31.115.10 | 115 | DHCP or static |
| INET-SRV | 198.51.100.10 | - | - | Static (external) |
| EDGE routers | 10.30.100.2 / .6 | 10.31.100.2 / .6 | - | Transit addresses |
| Clients | `.21–end` of the VLAN | `.21–end` of the VLAN | per VLAN | DHCP (VLAN 110 static, `.10–.200`) |

## 7. VLAN Deployment Mapping

| Access Switch | Campus | Deployment Area | VLANs Required |
|---|---|---|---|
| ACC-F1 | A | FTIM | 10, 95, 110, 99 |
| ACC-F2 | A | FTDS | 20, 95, 120, 99 |
| ACC-F3 | A | FMPL | 30, 95, 99 |
| ACC-F4 | A | FBPI | 40, 95, 99 |
| ACC-SHARED | A | Administration, server farm, DMZ, WLAN, management | 50, 60, 70, 71, 80, 90, 95, 99, plus Wi-Fi VLANs on the WLC trunk |
| ACC-LIB | A | Library | 60, 95, 99 |
| ACC-ASRAMA | A | International dormitory | 95, 99 |
| ACC-F1-B | B | FKP | 10, 95, 99 |
| ACC-F2-B | B | FPP | 20, 95, 99 |
| ACC-F3-B | B | FAPP | 30, 95, 99 |
| ACC-F4-B | B | FKBM | 40, 95, 99 |
| ACC-SHARED-B | B | Administration, library, server farm, WLAN, management | 50, 60, 70, 80, 90, 95, 99, plus Wi-Fi VLANs on the WLC trunk |
| ACC-ASRAMA-B | B | Dormitories | 95, 99 |
| ACC-LAUT-B | B | Sea station | 115, 95, 99 |

- VLAN 998 and VLAN 999 are configured where required for unused ports and trunk native VLAN settings.
- **VLAN 100 is carried only on Po1 and is never allowed on any access trunk.**
- The WLC trunk (`ACC-SHARED` / `ACC-SHARED-B` F0/2) is a trunk with **native 99**. On Campus A it allows 11, 21, 31, 41, 61, 80, 90, 99, 150. On Campus B it allows 11, 21, 31, 41, 61, 80, 90, 99, 150, 151.
- The `ACC-SHARED` trunk to the core carries the same Wi-Fi VLANs, plus 50, 60, 70, 71 (A only), 80, 90, 95, 99. The `ACC-SHARED-B` trunk carries 50, 60, 70, 80, 90, 95, 99, plus the B Wi-Fi VLANs.
- Ordinary access trunks (`ACC-F1` to `ACC-F4`, `ACC-LIB`, `ACC-ASRAMA`, `ACC-F1-B` to `ACC-F4-B`, `ACC-ASRAMA-B`, `ACC-LAUT-B`) carry only their local wired VLANs, VLAN 95, and VLAN 99. On Campus A, that includes VLAN 110 on `ACC-F1` and VLAN 120 on `ACC-F2`. They never carry Wi-Fi client VLANs.
- AP ports are access VLAN 95. `ACC-LAUT-B` has a single uplink to `CORE-SW1-B`; all other access switches have one uplink to each core.
- The VLANs allowed on each trunk must be restricted to those required by the connected devices.

## 8. Addressing and Security Standards

1. Use the assigned subnet for each VLAN on each campus.
2. Do not assign duplicate IP addresses.
3. Reserve gateway and infrastructure addresses.
4. Use static addressing for network infrastructure and servers.
5. Use centralized DHCPv4 for designated client VLANs; Server-PT Start-IP `.21`; IOS `AP_POOL` for APs, with `MGMT_AP` as backup.
6. Configure DHCP relay on the appropriate Layer 3 interfaces (not on VLAN 70, VLAN 95, VLAN 99, or VLAN 110).
7. Use `/64` prefixes for IPv6 LAN segments. Only VLAN 10-60 have IPv6.
8. Verify IPv6 RA and SLAAC behavior on actual clients; only the designated core sends RA.
9. Do not use VLAN 1 for normal user access.
10. Use VLAN 999 as the native VLAN on trunk links (exception: WLC trunk F0/2 uses VLAN 99).
11. Place unused switch ports in VLAN 998 and administratively shut them down.
12. Restrict management access to PC-MGMT (`10.30.99.30` or `10.31.99.30`); VTY `access-class`; SSH v2.
13. Restrict guest network access to internal campus resources through the inter-VLAN policy matrix (identical ACLs inbound on both cores).
14. Apply PAT on each edge router so the campus supernet does not leak to the ISP; verify with `show ip nat translations`.
15. Apply IPv6 ACL parity (`V6_CLIENT_IN`) on VLAN 10-60, or record the limitation.
16. Put APs in VLAN 95 and use access VLAN 95 on their switch ports. Never put Wi-Fi client VLANs on access trunks.
17. Use /23 for VLAN 90 and for Campus B guest. Use /22 for student Wi-Fi per building and Campus B dormitory VLANs.
18. Use static addresses from `.10` to `.200` in VLAN 110; the gateway stays `.1`.
19. Apply the campus-specific ACLs for VLAN 71, 110, 120, and 115.
20. Keep the two campuses parallel unless the design intentionally differs (library, sea station, dormitory split, guest mask).

## 9. Verification and Validation

| Test ID | Verification | Command / Action | Expected Result |
|---|---|---|---|
| IP-01 | VLAN creation | `show vlan brief` | All required VLANs exist on each switch; VLAN 100 exists only on cores |
| IP-02 | SVI addresses | `show ip interface brief` | SVI addresses match the plan on both campuses |
| IP-03 | Subnet allocation | Inspect client IP configuration | Clients use the correct subnet and mask |
| IP-04 | Default gateway | `ipconfig /all` | Correct HSRP gateway assigned |
| IP-05 | DHCPv4 | Renew client lease | Client receives valid IPv4 configuration with DNS `10.30.70.10` (A) or `10.31.70.10` (B) |
| IP-06 | DHCP relay | Inspect SVI configuration | Correct DHCP server address configured; no helper on 70, 95, 99, 110 |
| IP-07 | IPv6 addressing | `show ipv6 interface brief` | Interfaces use assigned prefixes; no IPv6 on new VLANs |
| IP-08 | SLAAC (VLAN 10) | Inspect a VLAN 10 client | Client obtains an IPv6 address via SLAAC |
| IP-09 | SLAAC (VLAN 20) | Inspect a VLAN 20 client | Client obtains an IPv6 address from the VLAN 20 /64 |
| IP-10 | Management connectivity | Ping management addresses | Authorized management endpoints reachable |
| IP-11 | Guest isolation | Guest-to-internal test | Restricted access blocked per matrix |
| IP-12 | VLAN 100 transit | `show interfaces trunk` on Po1 | VLAN 100 carried on Po1; not on any access trunk |
| IP-13 | AP pool and VLAN 95 | `show ip dhcp binding`, `show running-config \| include excluded` | APs lease from `AP_POOL` (.10-.250) in VLAN 95; option 150 points to the WLC |
| IP-14 | PAT | `show ip nat translations` during external ping | Translations to the campus edge public address on both campuses |
| IP-15 | External test destination | Browser/ping `198.51.100.10` | INET-SRV reachable through PAT from both campuses |
| IP-16 | PC-MGMT SSH | SSH from PC-MGMT; SSH from another VLAN | Succeeds from PC-MGMT; fails from a non-management VLAN |
| IP-17 | SLAAC (VLAN 30, 40, 50, 60) | Inspect sample clients; ping the designated core SVI | Client address within its VLAN /64; one default router |
| IP-18 | WLC management and AP join | WLC GUI from PC-MGMT; Wireless > Access Points | Opens from PC-MGMT, denied from PC-ADMIN; APs joined |
| IP-19 | New switch management | Ping `10.30.99.15`, `.16`, `10.31.99.15`, `.16` from PC-MGMT | All new access switches reachable |
| IP-20 | AP port VLAN | `show vlan brief` and `show interfaces status` on access switches | AP ports are access VLAN 95; no Wi-Fi client VLAN on access trunks |
| IP-21 | Student Wi-Fi policy | Ping campus VLANs and Internet from a student client | DNS, portal, CBT HTTPS, and Internet work; other campus VLANs and VLAN 99 are denied |
| IP-22 | Dormitory policy | Same test from a dormitory client | Internet and portal work; VLAN 50, 99, and other servers are denied |
| IP-23 | Campus A special VLANs | Test VLAN 110, 120, 71 | 110 only pings gateway; 120 has Internet but no campus; 71 serves portal and cannot initiate to clients |
| IP-24 | Campus B sea station | Test VLAN 115 and the single uplink | Sensor reaches DHCP, DNS, portal, and HTTPS to VLAN 70; other campus VLANs denied |
| IP-25 | Capacity and utilization | Review the capacity table | Every student and dormitory Wi-Fi subnet is at or below 70% |

## 10. Implementation Notes and Limitations

- This document defines the planned addressing scheme; it does not prove services are operational.
- HSRP support and behavior must be verified on the selected Packet Tracer Layer 3 devices.
- IPv6 first-hop redundancy is not assumed from IPv4 HSRP; the IPv6 router per VLAN is a single point of failure.
- DHCPv6 is not used (limitation V5); IPv6 requires SDM template `dual-ipv4-and-ipv6` on both cores.
- DNS is active on `10.30.70.10` and `10.31.70.10`; the dedicated DNS addresses `.11` stay reserved.
- IPv6 on VLAN 30-60 is planned and must not be reported as operational until a client obtains a SLAAC address and `V6_CLIENT_IN` is evidenced on each SVI.
- IPv6 is not configured on VLAN 11, 21, 31, 41, 61, 71, 80, 90, 95, 110, 115, 120, 150 or 151.
- Wireless uses Cisco WLC 3504 and Cisco 3702i APs (limitation V18). If the WLC cannot manage the APs, fall back to standalone AccessPoint-PT with WPA2-PSK and record the limitation.
- Server-PT has no exclusion list; Start-IP `.21` is used. IOS `AP_POOL` and `MGMT_AP` demonstrate `ip dhcp excluded-address`.
- PT HTTPS is simulated without certificates; do not claim TLS security.
- PT ACLs are not stateful; the Guest ACL deliberately has no `established` line.
- Static NAT for the DMZ uses the explicit global-address form because PT 9.0.1 rejects the `interface` form (limitation V21). The explicit form is accepted and appears in `show ip nat translations`; end-to-end HTTPS testing remains Pending (EXP-08).
- AP join from VLAN 95 to the WLC in VLAN 99 may not work in PT (limitation V22). If it fails, APs return to VLAN 99 and `MGMT_AP` is expanded to `.100`-`.199`. [VERIFY]
- The 2960-24TT does not provide PoE (limitation V25). APs need a separate power source in PT.
- The transit links to the edge router do not eliminate the edge router as a single point of failure. If both Core-to-Edge links fail, the floating defaults loop to TTL expiry (documented).
- Campus A is at about 95% of the WLC 3504 client capacity (limitation V26). A second WLC or a larger model is a production recommendation.
- `ACC-LAUT-B` has one uplink (limitation V27). If that link fails, the sea station is isolated; the rest of Campus B is unaffected.
- One Packet Tracer switch represents one building (limitation V28). Real buildings use switch stacks and more ports.
- Rate limiting for guest and dormitory traffic is a design recommendation, not simulated (limitation V29).
- Final interface-to-address assignments must be recorded in the implementation configuration.

**End of Document**
