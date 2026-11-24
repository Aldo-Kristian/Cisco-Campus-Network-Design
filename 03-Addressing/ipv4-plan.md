# IPv4 Addressing Plan — 3TIMA Campus Network

| Document Information | Value |
|---|---|
| Project | SRWE Final Project — Class A |
| Document | IPv4 Addressing Plan |
| Version | 1.4 |
| Date | 24 November 2026 |
| Status | Approved Addressing Baseline v1.4 — incorporates Design Improvement Pack v1.1; aligned with `ipv6-plan.md` v1.4 and device playbook/CLI revision 7 (WLC 3504 + AP 3702i); pending interface validation |
| Supersedes | Version 1.3 (23 November 2026) |
| Reference | `project-requirements.md` v1.3, `network-architecture.md` v1.4, `logical-topology.md` v1.4, `physical-topology.md` v1.4, `design-v1.1-improvements.md` |

---

## Revision History

| Version | Date | Summary |
|---|---|---|
| 1.0 | 18 November 2026 | Initial addressing plan. |
| 1.2 | 19 November 2026 | Incorporates Design Improvement Pack v1.1 (CHG-01 to CHG-16 affecting IPv4 addressing). |
| 1.3 | 23 November 2026 | Aligned with `network-architecture.md` v1.3 and `ipv6-plan.md` v1.3 (IPv6 on VLAN 10 and VLAN 20 uses SLAAC). No IPv4 address changes. |
| 1.4 | 24 November 2026 | Aligned with `ipv6-plan.md` v1.4 (SLAAC expanded to VLAN 30–60, planned; IPv6 RA sender follows the HSRP Active core), `campus-network-device-playbook.md` revision 7 and `campus-cli-per-device.md` revision 7. WLC 3504 and AP 3702i replace WLC-PT and LAP-PT; pool `MGMT_AP` uses DHCP option 150 (was option 43) with `lease 0 8`; WLC dynamic-interface addresses `10.30.80.20` and `10.30.90.20` recorded. Aligned with `project-requirements.md` v1.3 (limitations V18–V20). No subnet changes. |

---

## 1. Purpose

This document defines the IPv4 addressing strategy for the 3TIMA Campus Network.

It covers campus address space, VLAN subnet allocation, HSRP gateway addresses, Core SVI addresses, infrastructure addressing, DHCPv4 allocation, routed transit links, the external test network, and verification requirements.

The complete per-device IP register is in `vlan-ip-plan.md` (v1.4). IPv6 addressing is in `ipv6-plan.md` (v1.4).

## 2. Addressing Strategy

### 2.1 Campus Address Space

| Parameter | Value |
|---|---|
| Campus Supernet | `10.30.0.0/16` |
| Address Type | Private IPv4 |
| VLAN Subnet Size | `/24` |
| Subnet Mask | `255.255.255.0` |
| Default Gateway Convention | `.1` |
| CORE-SW1 SVI Convention | `.2` |
| CORE-SW2 SVI Convention | `.3` |
| Routed Transit Block | `10.30.100.0/24` (subdivided into `/30`) |
| External Documentation Ranges | `203.0.113.0/24`, `198.51.100.0/24` (RFC 5737) |

Each routed VLAN receives a unique `/24` subnet. Point-to-point routed links use `/30` subnets. The external (ISP-side) addressing uses the RFC 5737 documentation ranges and is outside the campus supernet.

### 2.2 Address Allocation Principles

1. Each VLAN uses a unique, non-overlapping subnet.
2. The first usable address `.1` is reserved for the HSRP virtual gateway where HSRP is configured.
3. Core SVI addresses use `.2` and `.3`.
4. Infrastructure devices and servers use static addresses or documented reservations.
5. DHCP pools must exclude gateway and infrastructure addresses. Server-PT has no exclusion list, so the pool Start IP is set to `.21` (Start-IP method). IOS pools on CORE-SW2 use real `ip dhcp excluded-address`.
6. Routed transit links use separate `/30` subnets. VLAN 100 (`10.30.100.8/30`) is carried only on Po1.
7. PAT is configured on EDGE-R1 so the private supernet does not leak to the simulated ISP.
8. All final assignments are recorded in `vlan-ip-plan.md` v1.4.

## 3. VLAN IPv4 Subnet Allocation

| VLAN ID | VLAN Name | Network | Mask | Usable Host Range | Broadcast |
|---:|---|---|---|---|---|
| 10 | FACULTY_A | 10.30.10.0/24 | 255.255.255.0 | 10.30.10.1–10.30.10.254 | 10.30.10.255 |
| 20 | FACULTY_B | 10.30.20.0/24 | 255.255.255.0 | 10.30.20.1–10.30.20.254 | 10.30.20.255 |
| 30 | FACULTY_C | 10.30.30.0/24 | 255.255.255.0 | 10.30.30.1–10.30.30.254 | 10.30.30.255 |
| 40 | FACULTY_D | 10.30.40.0/24 | 255.255.255.0 | 10.30.40.1–10.30.40.254 | 10.30.40.255 |
| 50 | ADMIN | 10.30.50.0/24 | 255.255.255.0 | 10.30.50.1–10.30.50.254 | 10.30.50.255 |
| 60 | LIBRARY | 10.30.60.0/24 | 255.255.255.0 | 10.30.60.1–10.30.60.254 | 10.30.60.255 |
| 70 | SERVER_FARM | 10.30.70.0/24 | 255.255.255.0 | 10.30.70.1–10.30.70.254 | 10.30.70.255 |
| 80 | GUEST | 10.30.80.0/24 | 255.255.255.0 | 10.30.80.1–10.30.80.254 | 10.30.80.255 |
| 90 | WLAN_CORP | 10.30.90.0/24 | 255.255.255.0 | 10.30.90.1–10.30.90.254 | 10.30.90.255 |
| 99 | MANAGEMENT | 10.30.99.0/24 | 255.255.255.0 | 10.30.99.1–10.30.99.254 | 10.30.99.255 |

**VLAN 100 (CORE_TRANSIT) is not a `/24` user subnet.** It is a routed `/30` transit (`10.30.100.8/30`) carried only on Po1; see section 7.2. VLAN 998 (`PARKING`) and VLAN 999 (`NATIVE`) have no IPv4 subnet or SVI in the baseline.

## 4. Default Gateway and HSRP Addressing

### 4.1 Address Convention

| Address | Assignment |
|---|---|
| `10.30.X.1` | HSRP Virtual IP |
| `10.30.X.2` | CORE-SW1 SVI |
| `10.30.X.3` | CORE-SW2 SVI |

Example — VLAN 10: HSRP `.1`; CORE-SW1 `.2`; CORE-SW2 `.3`.
Example — VLAN 70: HSRP `.1`; CORE-SW1 `.2`; CORE-SW2 `.3`.

The same convention applies to every routed VLAN using HSRP.

### 4.2 HSRP Roles

| VLAN | HSRP Active (priority 110) | HSRP Standby (priority 100) | STP Root Primary | STP Root Secondary |
|---|---|---|---|---|
| 10, 30, 50, 70, 90 | CORE-SW1 | CORE-SW2 | CORE-SW1 | CORE-SW2 |
| 20, 40, 60, 80, 99 | CORE-SW2 | CORE-SW1 | CORE-SW2 | CORE-SW1 |
| 100 (CORE_TRANSIT) | None | None | None | None |

Rules:

- HSRP group number equals the VLAN ID. Preemption is enabled on both Core switches.
- The STP root for each VLAN is the same switch as the HSRP Active router, so Layer 2 and Layer 3 forwarding paths coincide.
- The virtual IP remains `.1` in every VLAN; `.2` is CORE-SW1 and `.3` is CORE-SW2 regardless of the Active role.
- **VLAN 100 has no HSRP virtual IP.** The transit subnet is point-to-point only.
- The designated IPv6 Router Advertisement sender for each VLAN is the HSRP Active core for that VLAN (CORE-SW1 for VLAN 10, 30, 50; CORE-SW2 for VLAN 20, 40, 60; see `ipv6-plan.md` v1.4 section 4.2). IPv6 does not use HSRP and does not change any IPv4 address.

HSRP must be verified using active/standby status and a gateway continuity test.

## 5. Infrastructure Addressing

### 5.1 Server Farm — VLAN 70

Network: `10.30.70.0/24`.

| Address | Assignment | Type |
|---|---|---|
| 10.30.70.1 | HSRP Virtual Gateway | Virtual |
| 10.30.70.2 | CORE-SW1 SVI | Static |
| 10.30.70.3 | CORE-SW2 SVI | Static |
| 10.30.70.10 | **DHCP-DNS-SRV** — DHCPv4 server + active DNS service | Static |
| 10.30.70.11 | Dedicated DNS server reservation | Reserved (not built) |
| 10.30.70.12 | **WEB-SRV** — HTTPS campus portal | Static |
| 10.30.70.13 | **OPS-SRV** — AAA/Syslog/NTP reservation | Reserved |
| 10.30.70.14–20 | Additional server reservations | Reserved |
| 10.30.70.21–254 | Remaining usable addresses | DHCP or documented static allocation |

- **DNS is active on `.10`** (co-located with DHCP on a Server-PT). Clients are configured with DNS `10.30.70.10`.
- **WEB-SRV `.12`** hosts the HTTPS portal (HTTP off).
- **OPS-SRV `.13`** is a reserved expansion slot (AAA/RADIUS, Syslog, NTP). Not built.
- **Dedicated DNS `.11`** remains reserved; address stays allocated for future split.
- `.14–.20` reserved infrastructure range ends at `.20` per convention.

### 5.2 Management — VLAN 99

Network: `10.30.99.0/24`.

| Address | Device / Purpose | Type |
|---|---|---|
| 10.30.99.1 | HSRP Virtual Gateway | Virtual |
| 10.30.99.2 | CORE-SW1 SVI | Static |
| 10.30.99.3 | CORE-SW2 SVI | Static |
| 10.30.99.10 | ACC-F1 | Static |
| 10.30.99.11 | ACC-F2 | Static |
| 10.30.99.12 | ACC-F3 | Static |
| 10.30.99.13 | ACC-F4 | Static |
| 10.30.99.14 | ACC-SHARED | Static |
| 10.30.99.20 | WLC 3504 (`WLC-3TIMA`) management, untagged on ACC-SHARED F0/2 (native VLAN 99) | Static |
| 10.30.99.21–29 | Additional infrastructure | Reserved |
| 10.30.99.30 | **PC-MGMT** — authorized SSH source | Static |
| 10.30.99.100–119 | **AP-1, AP-2** (Cisco 3702i) | DHCP `MGMT_AP` on CORE-SW2 (static `.21`/`.22` as fallback) |
| 10.30.99.120–254 | Future management allocation | Available |

- **PC-MGMT `.30`** is the authorized management source. The policy matrix denies VLAN 99 from all other VLANs; VTY `access-class` permits only `host 10.30.99.30`.
- AP management addresses come from the IOS DHCP pool `MGMT_AP` on CORE-SW2 (section 6.3). Pool range `.100–.119`. The pool advertises the WLC (`10.30.99.20`) with DHCP **option 150**; the 3702i does not join with option 43 (limitation V20).
- The WLC GUI (`https://10.30.99.20`) is reached from PC-MGMT. PC-ADMIN and other VLANs are denied by the policy matrix (by design, not an error).
- EDGE-R1 is managed through its transit interfaces `10.30.100.2` / `10.30.100.6` from PC-MGMT (return path is the `10.30.99.0/24` route via `10.30.100.5` per section 7.3). ISP-R1 is console-only.

### 5.3 Other Client VLANs

For VLANs 10, 20, 30, 40, 50, 60, 80, 90:

- `.1`: HSRP Virtual IP
- `.2`: CORE-SW1 SVI
- `.3`: CORE-SW2 SVI
- `.4–.20`: reserved for infrastructure or static assignments (`.20` on VLAN 80 and VLAN 90 is used by the WLC dynamic interfaces, section 5.4)
- `.21–.254`: DHCP client range

### 5.4 WLC Dynamic Interfaces — VLAN 80 and VLAN 90

The WLC 3504 carries the SSID traffic on tagged dynamic interfaces over the ACC-SHARED F0/2 trunk (allowed VLAN 80, 90, 99). Their addresses sit inside the reserved `.4–.20` range, below the DHCP Start IP `.21`, so they are never leased to clients.

| Interface | VLAN | Address | Gateway (HSRP VIP) | DHCP Server | SSID |
|---|---:|---|---|---|---|
| `corp-int` | 90 | 10.30.90.20/24 | 10.30.90.1 | 10.30.70.10 | `3TIMA-Corporate` |
| `guest-int` | 80 | 10.30.80.20/24 | 10.30.80.1 | 10.30.70.10 | `3TIMA-Guest` |

## 6. DHCPv4 Design

### 6.1 DHCP Server

| Parameter | Value |
|---|---|
| Server device | DHCP-DNS-SRV (`10.30.70.10`) |
| Server VLAN | 70 — SERVER_FARM |
| Subnet Mask | `255.255.255.0` |
| Default Gateway | `10.30.70.1` |
| Service | Centralized DHCPv4 + DNS |
| Pool method | Server-PT: **Start IP `.21`** (no exclusion list) |
| IOS pool | CORE-SW2 `MGMT_AP` (demonstrates `ip dhcp excluded-address`) |

### 6.2 Server-PT DHCP Pool Plan (Start-IP method)

Server-PT has no exclusion list. Set the pool Start IP to `.21` so gateway, SVI and infrastructure addresses are never handed out.

| Pool Name | Network | Default Gateway | DNS | Start IP | Mask | Max Users |
|---|---|---|---|---|---|---|
| FACULTY_A | 10.30.10.0/24 | 10.30.10.1 | 10.30.70.10 | 10.30.10.21 | 255.255.255.0 | 234 |
| FACULTY_B | 10.30.20.0/24 | 10.30.20.1 | 10.30.70.10 | 10.30.20.21 | 255.255.255.0 | 234 |
| FACULTY_C | 10.30.30.0/24 | 10.30.30.1 | 10.30.70.10 | 10.30.30.21 | 255.255.255.0 | 234 |
| FACULTY_D | 10.30.40.0/24 | 10.30.40.1 | 10.30.70.10 | 10.30.40.21 | 255.255.255.0 | 234 |
| ADMIN | 10.30.50.0/24 | 10.30.50.1 | 10.30.70.10 | 10.30.50.21 | 255.255.255.0 | 234 |
| LIBRARY | 10.30.60.0/24 | 10.30.60.1 | 10.30.70.10 | 10.30.60.21 | 255.255.255.0 | 234 |
| GUEST | 10.30.80.0/24 | 10.30.80.1 | 10.30.70.10 | 10.30.80.21 | 255.255.255.0 | 234 |
| WLAN_CORP | 10.30.90.0/24 | 10.30.90.1 | 10.30.70.10 | 10.30.90.21 | 255.255.255.0 | 234 |

Leave the default `serverPool` unused. If PT matches pools by relay address (`giaddr`), the pool whose network matches the SVI is chosen; confirm in validation item V10.

VLAN 70 and VLAN 99 use static addressing for servers and infrastructure in the baseline.

### 6.3 IOS DHCP Pool on CORE-SW2 — `MGMT_AP`

Demonstrates real `ip dhcp excluded-address` and AP autodiscovery via DHCP option 150 (Cisco 3702i):

```text
ip dhcp excluded-address 10.30.99.1 10.30.99.99
ip dhcp excluded-address 10.30.99.120 10.30.99.254
ip dhcp pool MGMT_AP
 network 10.30.99.0 255.255.255.0
 default-router 10.30.99.1
 option 150 ip 10.30.99.20
 lease 0 8
```

The pool is local to VLAN 99 on CORE-SW2. **No `ip helper-address` on the VLAN 99 SVI.** Pool range `.100–.119` matches section 5.2.

Evidence: `show ip dhcp binding`, `show running-config | include excluded`, `show running-config | section dhcp pool`.

Option 150 replaced option 43 in playbook/CLI revision 7 (limitation V20). If option 150 is not supported by the Packet Tracer image, use static AP addresses (`.21`/`.22`) and set the controller address `10.30.99.20` manually on each AP (documented fallback).

### 6.4 DHCP Relay

Remote client VLANs relay to the centralized server via `ip helper-address 10.30.70.10` on the SVI (both cores):

```text
interface vlan 10
 ip helper-address 10.30.70.10
```

Apply to VLAN 10, 20, 30, 40, 50, 60, 80, 90. **Do not** apply to VLAN 99 (local pool) or VLAN 70 (server subnet).

### 6.5 DHCP Verification

```text
show ip dhcp binding
show ip dhcp pool
show ip interface brief
show running-config | include excluded
```

Client:

```text
ipconfig /all
ping <default-gateway>
ping 10.30.70.10
```

Acceptance: correct subnet, mask, gateway (HSRP VIP), DNS `10.30.70.10`; reserved addresses not leased; relay works from every client VLAN; `MGMT_AP` pool leases only `.100–.119`.

## 7. Routed Links, External Network and Routing

### 7.1 Transit Block

`10.30.100.0/24` is subdivided into `/30` point-to-point subnets.

### 7.2 Routed Links

| Link | Network | Endpoint A | Endpoint B |
|---|---|---|---|
| CORE-SW1 F0/24 ↔ EDGE-R1 G0/0 | 10.30.100.0/30 | CORE-SW1: 10.30.100.1 | EDGE-R1: 10.30.100.2 |
| CORE-SW2 F0/24 ↔ EDGE-R1 G0/1 | 10.30.100.4/30 | CORE-SW2: 10.30.100.5 | EDGE-R1: 10.30.100.6 |
| CORE-SW1 SVI VLAN 100 ↔ CORE-SW2 SVI VLAN 100 (Po1) | 10.30.100.8/30 | CORE-SW1: 10.30.100.9 | CORE-SW2: 10.30.100.10 |
| EDGE-R1 G0/2 ↔ ISP-R1 G0/0 | 203.0.113.0/30 | ISP-R1: 203.0.113.1 | EDGE-R1: 203.0.113.2 |
| ISP-R1 G0/1 ↔ INET-SRV | 198.51.100.0/24 | ISP-R1: 198.51.100.1 | INET-SRV: 198.51.100.10 |

- **VLAN 100** is carried only on Po1 and is not allowed on any access trunk. No hosts.
- `203.0.113.0/24` and `198.51.100.0/24` are RFC 5737 documentation ranges outside the campus supernet.
- **INET-SRV** is the external test destination (HTTP + HTTPS on, `index.html` "Simulated Internet").

### 7.3 Routing Requirements

- **Core default routes:**
  - CORE-SW1: primary via EDGE-R1 G0/0 (`10.30.100.2`, AD 1); floating via CORE-SW2 SVI VLAN 100 (`10.30.100.10`, AD 10).
  - CORE-SW2: primary via EDGE-R1 G0/1 (`10.30.100.6`, AD 1); floating via CORE-SW1 SVI VLAN 100 (`10.30.100.9`, AD 10).
- **EDGE-R1 return routes per HSRP group** (primary AD 1, floating backup AD 5):
  - VLAN 10, 30, 50, 70, 90 → primary via `10.30.100.1`; backup via `10.30.100.5`.
  - VLAN 20, 40, 60, 80, 99 → primary via `10.30.100.5`; backup via `10.30.100.1`.
  - Default route to ISP-R1 G0/0 (`203.0.113.1`).
- **PAT** on EDGE-R1: inside G0/0, G0/1; outside G0/2; `ip nat inside source list 1 interface g0/2 overload` with ACL `permit 10.30.0.0 0.0.255.255`. Evidence: `show ip nat translations` while pinging `198.51.100.10` from a campus client.
- ISP-R1 needs no route to `10.30.0.0/16` because PAT replies go to `203.0.113.2`. Fallback if PT NAT unsupported: `ip route 10.30.0.0 255.255.0.0 203.0.113.2` on ISP-R1 and record the limitation.
- **Known behaviour:** if both Core-to-Edge links fail, the two floating defaults point at each other and packets loop to TTL expiry. Documented; not an EDGE failure recovery.

## 8. Address Reservation Policy

Documented and protected from unintended DHCP allocation:

- HSRP virtual addresses.
- Core SVI addresses.
- Router transit addresses (including VLAN 100).
- Server static addresses (DHCP-DNS-SRV `.10`, WEB-SRV `.12`).
- Reserved server slots (DNS `.11`, OPS-SRV `.13`).
- Management addresses (switches `.10–.14`, WLC `.20`, PC-MGMT `.30`, AP pool `.100–.119`).
- WLC dynamic interfaces (`10.30.90.20` for `corp-int`, `10.30.80.20` for `guest-int`).
- External addresses (ISP LAN, INET-SRV).

Every static assignment is recorded in `vlan-ip-plan.md` v1.4.

## 9. IPv4 Verification Plan

| Test ID | Verification | Expected Result |
|---|---|---|
| IP-001 | VLAN subnet allocation | Correct subnet per VLAN |
| IP-002 | HSRP gateway | Virtual IP uses `.1` |
| IP-003 | Core SVI addresses | CORE-SW1 `.2`, CORE-SW2 `.3` |
| IP-004 | DHCP allocation | Correct subnet and options (gateway, DNS `10.30.70.10`) |
| IP-005 | DHCP exclusions | Infrastructure addresses not leased; `MGMT_AP` leases only `.100–.119` |
| IP-006 | DHCP relay | Remote VLAN client obtains an address |
| IP-007 | Inter-VLAN connectivity | Authorized traffic succeeds; policy matrix enforced |
| IP-008 | Static/default routing | Core defaults (AD 1 + AD 10) and EDGE per-group return routes present |
| IP-009 | External reachability | **INET-SRV `198.51.100.10` reachable through PAT** (ping + browser) |
| IP-010 | Gateway failover | Client retains gateway reachability |
| **IP-011** | **PAT translations** | **`show ip nat translations` shows 10.30.x.x → 203.0.113.2 while pinging INET-SRV** |
| **IP-012** | **DNS by name** | **`nslookup portal.3tima.test` returns 10.30.70.12; `www.internet.test` returns 198.51.100.10** |
| **IP-013** | **VLAN 100 transit** | **Po1 carries VLAN 100; SVI `.9`/`.10` reachable; not on any access trunk** |
| **IP-014** | **AP pool** | **AP 3702i receives address `.100–.119` via `MGMT_AP`; option 150 points to WLC `.20`; AP-1 and AP-2 show as joined in the WLC GUI** |
| **IP-015** | **WLC dynamic interfaces** | **`corp-int` `10.30.90.20` and `guest-int` `10.30.80.20` reachable; wireless clients lease `.21+` in VLAN 90 / VLAN 80** |

Useful device commands:

```text
show ip interface brief
show ip route
show standby brief
show ip dhcp binding
show ip dhcp pool
show ip nat translations
show running-config | include excluded
```

## 10. Assumptions and Constraints

1. Campus IPv4 supernet is `10.30.0.0/16`.
2. Each user/service VLAN uses `/24`; routed transit links use `/30`.
3. HSRP uses `.1` as the virtual gateway where implemented. VLAN 100 has no HSRP.
4. Core SVI convention is `.2` and `.3`. VLAN 100 uses `.9` and `.10`.
5. DHCPv4 + DNS server is `10.30.70.10`; WEB-SRV is `10.30.70.12`.
6. Management devices use documented static addresses; PC-MGMT is `10.30.99.30`.
7. Core-to-edge transit uses `/30` subnets; VLAN 100 is carried only on Po1.
8. External ranges are RFC 5737 documentation ranges; PAT is configured on EDGE-R1.
9. VLAN 998 and VLAN 999 have no user SVI; VLAN 100 has no hosts.
10. Final interface assignments depend on the selected Packet Tracer devices.
11. All addresses must be checked against the final Packet Tracer topology before implementation.
12. IPv6 SLAAC on VLAN 30–60 (planned, `ipv6-plan.md` v1.4) uses the same VLAN IDs and does not change any IPv4 subnet or gateway.
13. Wireless uses Cisco WLC 3504 and AP 3702i (limitation V18); AP discovery uses DHCP option 150 (limitation V20); the WLC trunk uses native VLAN 99 (limitation V19).

## 11. Related Documents

- `project-requirements.md` v1.3
- `design-v1.1-improvements.md`
- `network-architecture.md` v1.4
- `logical-topology.md` v1.4
- `physical-topology.md` v1.4
- `ipv6-plan.md` v1.4
- `vlan-ip-plan.md` v1.4
- `campus-network-device-playbook.md` revision 7
- `campus-cli-per-device.md` revision 7
- `traceability-matrix.xlsx` (v1.1 delivered)
- `test-matrix.xlsx` (v1.1 delivered)

---

**Document Status:** Version 1.4 — Approved Addressing Baseline incorporating Design Improvement Pack v1.1, aligned with `ipv6-plan.md` v1.4 and playbook/CLI revision 7, pending implementation validation.
