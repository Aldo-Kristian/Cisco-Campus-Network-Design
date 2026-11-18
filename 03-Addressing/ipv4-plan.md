# IPv4 Addressing Plan — 3TIMA Campus Network

| Document Information | Value |
|---|---|
| Project | SRWE Final Project — Class A |
| Document | IPv4 Addressing Plan |
| Version | 1.0 |
| Date | 18 November 2026 |
| Status | Approved Addressing Baseline — pending interface validation |
| Reference | `project-requirements.md`, `network-architecture.md` |

---

## 1. Purpose

This document defines the IPv4 addressing strategy for the 3TIMA Campus Network.

It covers campus address space, VLAN subnet allocation, HSRP gateway addresses, Core SVI addresses, infrastructure addressing, DHCPv4 allocation, routed transit links, and verification requirements.

The detailed per-device IP register is maintained separately in `vlan-ip-plan.xlsx`.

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

Each routed VLAN receives a unique `/24` subnet.

### 2.2 Address Allocation Principles

1. Each VLAN uses a unique, non-overlapping subnet.
2. The first usable address `.1` is reserved for the HSRP virtual gateway where HSRP is configured.
3. Core SVI addresses use `.2` and `.3`.
4. Infrastructure devices and servers use static addresses or documented reservations.
5. DHCP pools must exclude gateway and infrastructure addresses.
6. Routed transit links use separate subnets.
7. All final assignments must be recorded in `vlan-ip-plan.xlsx`.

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

VLAN 998 (`PARKING`) and VLAN 999 (`NATIVE`) do not have user IPv4 subnets or SVIs in the baseline.

## 4. Default Gateway and HSRP Addressing

### 4.1 Address Convention

| Address | Assignment |
|---|---|
| `10.30.X.1` | HSRP Virtual IP |
| `10.30.X.2` | CORE-SW1 SVI |
| `10.30.X.3` | CORE-SW2 SVI |

Example — VLAN 10:

| Device | IPv4 Address |
|---|---|
| HSRP Virtual Gateway | `10.30.10.1` |
| CORE-SW1 | `10.30.10.2` |
| CORE-SW2 | `10.30.10.3` |

Example — VLAN 70:

| Device | IPv4 Address |
|---|---|
| HSRP Virtual Gateway | `10.30.70.1` |
| CORE-SW1 | `10.30.70.2` |
| CORE-SW2 | `10.30.70.3` |

The same convention applies to routed VLANs using HSRP.

### 4.2 HSRP Roles

| Device | Intended Role |
|---|---|
| CORE-SW1 | Active |
| CORE-SW2 | Standby |
| Virtual IP | Client default gateway |

CORE-SW1 is planned with a higher HSRP priority than CORE-SW2.

Preemption may be enabled so CORE-SW1 can resume the Active role after recovery, subject to the tested design.

HSRP must be verified using active/standby status and a gateway continuity test.

## 5. Infrastructure Addressing

### 5.1 Server Farm — VLAN 70

Network: `10.30.70.0/24`.

| Address | Assignment | Type |
|---|---|---|
| 10.30.70.1 | HSRP Virtual Gateway | Virtual |
| 10.30.70.2 | CORE-SW1 SVI | Static |
| 10.30.70.3 | CORE-SW2 SVI | Static |
| 10.30.70.10 | DHCPv4 Server | Static |
| 10.30.70.11 | DNS Server reservation | Reserved |
| 10.30.70.12–19 | Additional server reservations | Reserved |
| 10.30.70.20 | End of reserved infrastructure range | Reserved |
| 10.30.70.21–254 | Remaining usable addresses | DHCP or documented static allocation |

The DHCPv4 server address is planned as `10.30.70.10/24`, with default gateway `10.30.70.1` where HSRP is configured.

The DNS address is a reservation only. Do not configure DHCP clients to use it unless a DNS service is actually deployed and tested.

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
| 10.30.99.20 | WLC reservation | Reserved |
| 10.30.99.21–29 | Additional infrastructure | Reserved |
| 10.30.99.30–254 | Future management allocation | Available |

Actual management interface addresses depend on device support and final port/interface mapping.

### 5.3 Other VLANs

For VLANs 10, 20, 30, 40, 50, 60, 80, and 90, use the following planned convention:

- `.1`: HSRP Virtual IP.
- `.2`: CORE-SW1 SVI.
- `.3`: CORE-SW2 SVI.
- `.4–.20`: Reserved for infrastructure or static assignments.
- `.21–.254`: DHCP client range, subject to exclusions and actual requirements.

If a VLAN does not require HSRP or a Core SVI on both devices, document the actual implementation rather than assuming the convention is active.

## 6. DHCPv4 Design

### 6.1 DHCP Server

| Parameter | Value |
|---|---|
| Server VLAN | 70 — SERVER_FARM |
| Server IP | `10.30.70.10` |
| Subnet Mask | `255.255.255.0` |
| Default Gateway | `10.30.70.1` |
| Service | Centralized DHCPv4 |

### 6.2 DHCP Pool Plan

| Pool Name | Network | Default Gateway | Planned Client Range |
|---|---|---|---|
| FACULTY_A | 10.30.10.0/24 | 10.30.10.1 | 10.30.10.21–254 |
| FACULTY_B | 10.30.20.0/24 | 10.30.20.1 | 10.30.20.21–254 |
| FACULTY_C | 10.30.30.0/24 | 10.30.30.1 | 10.30.30.21–254 |
| FACULTY_D | 10.30.40.0/24 | 10.30.40.1 | 10.30.40.21–254 |
| ADMIN | 10.30.50.0/24 | 10.30.50.1 | 10.30.50.21–254 |
| LIBRARY | 10.30.60.0/24 | 10.30.60.1 | 10.30.60.21–254 |
| GUEST | 10.30.80.0/24 | 10.30.80.1 | 10.30.80.21–254 |
| WLAN_CORP | 10.30.90.0/24 | 10.30.90.1 | 10.30.90.21–254 |

These are planned pool ranges. The actual DHCP configuration must match the deployed client VLANs and infrastructure reservations.

VLAN 70 and VLAN 99 use static addressing for servers and infrastructure in the baseline.

### 6.3 DHCP Exclusions

Exclude `.1–.20` from each DHCP pool where those addresses are reserved.

Do not allocate HSRP, SVI, server, router, switch-management, WLC, or other reserved infrastructure addresses dynamically.

### 6.4 DHCP Relay

Remote VLANs must relay DHCP requests to the centralized server.

Planned SVI command:

```text
ip helper-address 10.30.70.10
```

Apply it to the relevant client VLAN SVIs on the Layer 3 gateway design. Verify relay behavior from each required client segment.

### 6.5 DHCP Verification

Useful verification:

```text
show ip dhcp binding
show ip dhcp pool
show ip interface brief
show running-config
```

Client verification:

```text
ipconfig /all
ping <default-gateway>
ping 10.30.70.10
```

Acceptance criteria:

- Client receives an address from the correct VLAN subnet.
- Subnet mask is correct.
- Default gateway is the intended HSRP Virtual IP.
- Reserved addresses are not leased to clients.
- DHCP relay works for remote VLANs.

## 7. Core-to-Edge Transit Addressing

### 7.1 Reserved Transit Block

`10.30.100.0/24`

Point-to-point routed links use `/30` subnets.

### 7.2 Planned Routed Links

| Link | Network | Endpoint A | Endpoint B |
|---|---|---|---|
| CORE-SW1 ↔ EDGE-R1 | 10.30.100.0/30 | CORE-SW1: 10.30.100.1 | EDGE-R1: 10.30.100.2 |
| CORE-SW2 ↔ EDGE-R1 | 10.30.100.4/30 | CORE-SW2: 10.30.100.5 | EDGE-R1: 10.30.100.6 |

These are planned addressing examples, not confirmed interface assignments. Final interface names and link availability must be validated against the selected Packet Tracer devices.

Two physical links to the same edge router do not automatically constitute independent end-to-end backup paths.

### 7.3 Routing Requirements

- Core devices require routes toward external destinations.
- EDGE-R1 requires return routes toward campus networks.
- ISP-R1 requires return routing where applicable.
- Default route next hops must be reachable.
- A floating static route is valid only when an alternate path exists and can carry traffic.
- NAT/PAT is configured if required by the chosen external simulation.

## 8. Address Reservation Policy

The following addresses must be documented and protected from unintended DHCP allocation:

- HSRP virtual addresses.
- Core SVI addresses.
- Router transit addresses.
- Server static addresses.
- Management addresses.
- WLC/AP management addresses.
- Other infrastructure reservations.

Every static assignment must be recorded in `vlan-ip-plan.xlsx`.

## 9. IPv4 Verification Plan

| Test ID | Verification | Expected Result |
|---|---|---|
| IP-001 | VLAN subnet allocation | Correct subnet per VLAN |
| IP-002 | HSRP gateway | Virtual IP uses `.1` |
| IP-003 | Core SVI addresses | CORE-SW1 `.2`, CORE-SW2 `.3` |
| IP-004 | DHCP allocation | Correct subnet and options |
| IP-005 | DHCP exclusions | Infrastructure addresses are not leased |
| IP-006 | DHCP relay | Remote VLAN client obtains an address |
| IP-007 | Inter-VLAN connectivity | Authorized traffic succeeds |
| IP-008 | Static/default routing | Required routes exist |
| IP-009 | External reachability | External test destination is reachable |
| IP-010 | Gateway failover | Client retains gateway reachability |

Useful device commands:

```text
show ip interface brief
show ip route
show standby brief
show ip dhcp binding
show ip dhcp pool
show running-config
```

## 10. Assumptions and Constraints

1. Campus IPv4 supernet is `10.30.0.0/16`.
2. Each user/service VLAN uses a `/24` subnet.
3. HSRP uses `.1` as the virtual gateway where implemented.
4. Core SVI convention is `.2` and `.3`.
5. DHCPv4 server uses static address `10.30.70.10`.
6. Management devices use documented static addresses.
7. Core-to-edge transit uses `/30` subnets.
8. VLAN 998 and VLAN 999 have no user SVI.
9. Final interface assignments depend on the selected devices.
10. All addresses must be checked against the final Packet Tracer topology before implementation.

## 11. Related Documents

- `project-requirements.md`
- `network-architecture.md`
- `ipv6-plan.md`
- `vlan-ip-plan.xlsx`
- `traceability-matrix.xlsx`
- `test-matrix.xlsx`

---

**Document Status:** Version 1.0 — Approved Addressing Baseline, pending implementation validation.