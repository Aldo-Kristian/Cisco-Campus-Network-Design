# IPv6 Addressing Plan — 3TIMA Campus Network

| Document Information | Value |
|---|---|
| Project | SRWE Final Project — Class A |
| Document | IPv6 Addressing Plan |
| Version | 1.0 |
| Date | 18 November 2026 |
| Status | Mandatory Project Requirement — pending implementation validation |
| Reference | `project-requirements.md`, `network-architecture.md` |

---

## 1. Purpose

This document defines the IPv6 addressing plan and implementation requirements for the 3TIMA Campus Network.

IPv6 is a mandatory project requirement. The implementation must demonstrate:

- IPv6 addressing.
- SLAAC on at least one client segment.
- DHCPv6 on another client segment.
- Router Advertisement and IPv6 gateway behavior.
- IPv6 client address verification.
- IPv6 routing and endpoint connectivity where required by the topology.

The implementation must be verified on the selected Cisco Packet Tracer device models.

## 2. IPv6 Addressing Strategy

### 2.1 Campus Prefix

Campus documentation prefix:

`2001:db8:3000::/48`

This prefix is part of the IPv6 documentation address space. It is intended for examples, documentation, and simulation, not public Internet production deployment.

### 2.2 Subnet Allocation

Each routed IPv6 VLAN uses a `/64` subnet.

The VLAN identifier is reflected in the subnet identifier to make addressing consistent and easier to troubleshoot.

| Parameter | Value |
|---|---|
| Campus Prefix | `2001:db8:3000::/48` |
| VLAN Prefix Length | `/64` |
| Address Type | Documentation prefix |
| SLAAC Segment | VLAN 10 |
| DHCPv6 Segment | VLAN 20 |
| IPv6 Routing | Required where inter-VLAN connectivity is part of the topology |

## 3. IPv6 VLAN Prefix Allocation

| VLAN ID | VLAN Name | IPv6 Prefix | Purpose |
|---:|---|---|---|
| 10 | FACULTY_A | `2001:db8:3000:10::/64` | SLAAC demonstration |
| 20 | FACULTY_B | `2001:db8:3000:20::/64` | DHCPv6 demonstration |
| 30 | FACULTY_C | `2001:db8:3000:30::/64` | Reserved for dual-stack |
| 40 | FACULTY_D | `2001:db8:3000:40::/64` | Reserved for dual-stack |
| 50 | ADMIN | `2001:db8:3000:50::/64` | Reserved for dual-stack |
| 60 | LIBRARY | `2001:db8:3000:60::/64` | Reserved for dual-stack |
| 70 | SERVER_FARM | `2001:db8:3000:70::/64` | Reserved for dual-stack |
| 80 | GUEST | `2001:db8:3000:80::/64` | Reserved for dual-stack |
| 90 | WLAN_CORP | `2001:db8:3000:90::/64` | Reserved for dual-stack |
| 99 | MANAGEMENT | `2001:db8:3000:99::/64` | Reserved for dual-stack |

VLAN 10 and VLAN 20 are the mandatory demonstration segments.

Prefixes reserved for other VLANs do not count as implemented IPv6 services until they are configured and verified.

VLAN 998 (`PARKING`) and VLAN 999 (`NATIVE`) do not have IPv6 user subnets or SVIs in the baseline.

## 4. IPv6 Interface Addressing

### 4.1 Planned Core SVI Convention

For VLANs configured with IPv6 on both Core switches:

| Device | Planned Address |
|---|---|
| CORE-SW1 | `2001:db8:3000:XX::1/64` |
| CORE-SW2 | `2001:db8:3000:XX::2/64` |

Example — VLAN 10:

| Device | IPv6 Address |
|---|---|
| CORE-SW1 | `2001:db8:3000:10::1/64` |
| CORE-SW2 | `2001:db8:3000:10::2/64` |

Example — VLAN 20:

| Device | IPv6 Address |
|---|---|
| CORE-SW1 | `2001:db8:3000:20::1/64` |
| CORE-SW2 | `2001:db8:3000:20::2/64` |

These addresses are the planned interface assignments. Actual assignments must be recorded in the VLAN/IP register after device and interface validation.

### 4.2 IPv6 Default Gateway

IPv6 clients learn their default router through Router Advertisement (RA) behavior.

For the initial demonstration:

- CORE-SW1 is the planned IPv6 router advertising the required prefix.
- CORE-SW2 may participate in IPv6 routing if supported and configured.
- IPv6 first-hop redundancy is not assumed.
- IPv4 HSRP does not automatically provide IPv6 gateway redundancy.

The actual default router and RA behavior must be verified on the client.

## 5. SLAAC Implementation — VLAN 10

### 5.1 Target Prefix

`2001:db8:3000:10::/64`

VLAN: `10 — FACULTY_A`.

### 5.2 SLAAC Requirement

SLAAC allows an IPv6 host to generate an IPv6 address using prefix information received through Router Advertisement messages.

Required operation:

1. IPv6 client joins VLAN 10.
2. Client performs IPv6 Neighbor Discovery.
3. Router sends Router Advertisement.
4. Client receives the advertised `/64` prefix.
5. Client generates an interface identifier.
6. Client configures its IPv6 address.
7. Client performs Duplicate Address Detection.

### 5.3 Configuration Requirements

- IPv6 must be enabled on the Layer 3 device.
- The VLAN 10 SVI must have the correct `/64` prefix.
- Router Advertisement must be available.
- The client must be configured for automatic IPv6 addressing.
- The client must receive a valid default-router indication.

### 5.4 SLAAC Verification

Device commands:

```text
show ipv6 interface brief
show ipv6 interface
show ipv6 neighbors
```

Client verification:

```text
ipconfig /all
ping <ipv6-gateway-address>
```

Acceptance criteria:

- Client has an IPv6 address within `2001:db8:3000:10::/64`.
- Client has valid IPv6 default-router information.
- Client can reach the IPv6 gateway.
- No duplicate-address issue prevents connectivity.

## 6. DHCPv6 Implementation — VLAN 20

### 6.1 Target Prefix

`2001:db8:3000:20::/64`

VLAN: `20 — FACULTY_B`.

### 6.2 DHCPv6 Requirement

VLAN 20 must demonstrate DHCPv6 address configuration.

The official brief permits stateful or stateless DHCPv6 where supported.

The selected method must be documented, configured, and verified. Do not describe a client as using stateful DHCPv6 if it only receives supplementary information through stateless DHCPv6.

### 6.3 Planned Address Allocation

| Address / Range | Purpose |
|---|---|
| `2001:db8:3000:20::1/64` | CORE-SW1 |
| `2001:db8:3000:20::2/64` | CORE-SW2 |
| `2001:db8:3000:20::10–::ff` | Reserved infrastructure |
| `2001:db8:3000:20::100–::ffff` | Planned DHCPv6 client allocation range |

The exact DHCPv6 pool syntax and allocation range must be validated against the selected Packet Tracer server/device capabilities.

### 6.4 DHCPv6 Server and Relay Placement

The DHCPv6 service location must be recorded before configuration.

The implementation must identify:

- DHCPv6 server device.
- Server IPv6 address.
- DHCPv6 pool prefix.
- Address assignment mode.
- Router Advertisement flags and behavior.
- Relay configuration if the server is on another segment.
- Client VLAN and expected client configuration.

Do not assume that the IPv4 DHCP server automatically provides DHCPv6 service. IPv4 DHCP and DHCPv6 are separate services and require separate configuration and verification.

### 6.5 DHCPv6 Verification

Useful commands, where supported:

```text
show ipv6 dhcp pool
show ipv6 dhcp binding
show ipv6 interface brief
show ipv6 neighbors
```

Client verification:

```text
ipconfig /all
ping <ipv6-gateway-address>
```

Acceptance criteria:

- Client receives the expected IPv6 configuration.
- The assigned address belongs to `2001:db8:3000:20::/64` where stateful address assignment is used.
- The client receives the required additional configuration for the selected DHCPv6 mode.
- The client can reach its IPv6 gateway.
- Address allocation does not conflict with reserved infrastructure addresses.

## 7. IPv6 Routing

### 7.1 Inter-VLAN Routing

IPv6 inter-VLAN routing is required where communication between IPv6 VLANs is part of the implemented topology.

The Layer 3 Core switches must:

- Support IPv6 routing.
- Have IPv6 enabled.
- Have correctly addressed SVIs.
- Have required IPv6 routes.
- Advertise the intended client prefixes.

### 7.2 Routing Verification

Useful commands:

```text
show ipv6 interface brief
show ipv6 route
show ipv6 neighbors
```

Client connectivity:

```text
ping <ipv6-address>
tracert -6 <ipv6-address>
```

Acceptance criteria:

- Required IPv6 prefixes appear in the routing table.
- Clients reach their default router.
- Authorized IPv6 communication works between required segments.
- IPv6 routing failures can be distinguished from IPv4 routing failures.

IPv6 static routing may be added where an external IPv6 destination is included in the topology. OSPFv3 is not part of the baseline.

## 8. IPv6 Security Considerations

IPv6 security must be considered separately from IPv4.

The design must consider:

- IPv6 ACLs where supported.
- Unauthorized access between IPv6 VLANs.
- Neighbor Discovery behavior.
- Router Advertisement trust and security.
- Management access restrictions.
- IPv6 traffic that might bypass IPv4-only filtering.

Do not claim that IPv4 ACLs automatically protect IPv6 traffic.

Unsupported IPv6 security features must be recorded as simulator limitations.

## 9. Dual-Stack Design

Dual-stack means IPv4 and IPv6 operate on the same network infrastructure.

The mandatory demonstration segments are:

| Feature | VLAN 10 | VLAN 20 |
|---|---|---|
| IPv4 Subnet | 10.30.10.0/24 | 10.30.20.0/24 |
| IPv6 Prefix | `2001:db8:3000:10::/64` | `2001:db8:3000:20::/64` |
| IPv4 Client Method | DHCPv4 | DHCPv4 |
| IPv6 Client Method | SLAAC | DHCPv6 |
| IPv6 Verification | RA and client address | DHCPv6 client configuration |

IPv4 remains mandatory across the campus. IPv6 is also mandatory for the two required demonstrations and their associated verification.

## 10. IPv6 Verification Matrix

| Test ID | Test Scenario | Expected Result |
|---|---|---|
| V6-001 | IPv6 interface configuration | Correct IPv6 interface addresses appear |
| V6-002 | SLAAC on VLAN 10 | Client receives address from VLAN 10 `/64` |
| V6-003 | VLAN 10 Router Advertisement | Client learns valid default router and prefix |
| V6-004 | DHCPv6 on VLAN 20 | Client receives the expected DHCPv6 configuration |
| V6-005 | DHCPv6 mode verification | Stateful/stateless mode matches the design |
| V6-006 | IPv6 gateway connectivity | Client can reach its IPv6 gateway |
| V6-007 | IPv6 routing table | Required IPv6 routes are present |
| V6-008 | IPv6 inter-VLAN connectivity | Authorized IPv6 traffic reaches destination |
| V6-009 | IPv6 security | Restricted traffic is denied where configured |

## 11. Assumptions and Limitations

1. IPv6 implementation is mandatory.
2. `2001:db8:3000::/48` is the campus documentation prefix.
3. Every routed IPv6 VLAN uses `/64`.
4. VLAN 10 demonstrates SLAAC.
5. VLAN 20 demonstrates DHCPv6.
6. The official brief allows stateful or stateless DHCPv6 where supported.
7. DHCPv6 service placement must be explicitly documented.
8. IPv6 default-router behavior is verified through RA.
9. IPv6 gateway redundancy is not assumed to match IPv4 HSRP.
10. IPv6 routing must be enabled and tested separately.
11. IPv6 security controls must be considered independently of IPv4.
12. Unsupported features must be documented as limitations, not claimed as implemented.

## 12. Completion Criteria

The mandatory IPv6 work is complete when:

- [ ] IPv6 prefix allocation is documented.
- [ ] VLAN 10 has a working SLAAC demonstration.
- [ ] VLAN 10 client receives valid Router Advertisement information.
- [ ] VLAN 20 has a working DHCPv6 demonstration.
- [ ] DHCPv6 mode is identified and verified.
- [ ] IPv6 gateway connectivity passes.
- [ ] Required IPv6 routes are verified.
- [ ] Required IPv6 endpoint connectivity is tested.
- [ ] Evidence is collected.
- [ ] Packet Tracer limitations are recorded.

## 13. Related Documents

- `project-requirements.md`
- `network-architecture.md`
- `ipv4-plan.md`
- `vlan-ip-plan.xlsx`
- `traceability-matrix.xlsx`
- `test-matrix.xlsx`

---

**Document Status:** Version 1.0 — Mandatory Project Requirement, pending implementation validation.