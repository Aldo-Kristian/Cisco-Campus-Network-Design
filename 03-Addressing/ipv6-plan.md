# IPv6 Addressing Plan — 3TIMA Campus Network

| Document Information | Value |
|---|---|
| Project | SRWE Final Project — Class A |
| Document | IPv6 Addressing Plan |
| Version | 1.2 |
| Date | 19 November 2026 |
| Status | Mandatory Project Requirement — v1.2 incorporates Design Improvement Pack v1.1 and double-check review corrections; pending implementation validation |
| Supersedes | Version 1.0 (18 November 2026) |
| Reference | `project-requirements.md` v1.1, `network-architecture.md` v1.2, `logical-topology.md` v1.2, `design-v1.1-improvements.md` |

---

## Revision History

| Version | Date | Summary |
|---|---|---|
| 1.0 | 18 November 2026 | Initial IPv6 plan. |
| 1.2 | 19 November 2026 | Aligns with Design Improvement Pack v1.1 and `network-architecture.md` v1.2: VLAN 100 has no IPv6; IPv6 ACL parity (FR-22) reference added; V6-011 ACL test added. Version 1.1 was not issued separately for this document. |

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
- **IPv6 ACL parity with the IPv4 policy on VLAN 10 and VLAN 20 (FR-22).**

The implementation must be verified on the selected Cisco Packet Tracer device models.

## 2. IPv6 Addressing Strategy

### 2.1 Campus Prefix

`2001:db8:3000::/48` — IPv6 documentation prefix. Intended for examples, documentation, and simulation, not public Internet production deployment.

### 2.2 Subnet Allocation

Each routed IPv6 VLAN uses a `/64` subnet. The VLAN identifier is reflected in the subnet identifier.

| Parameter | Value |
|---|---|
| Campus Prefix | `2001:db8:3000::/48` |
| VLAN Prefix Length | `/64` |
| Address Type | Documentation prefix |
| SLAAC Segment | VLAN 10 |
| DHCPv6 Segment | VLAN 20 |
| IPv6 Routing | Required for the implemented segments |
| IPv6 ACL Parity | Required on VLAN 10 and VLAN 20 (FR-22) |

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

VLAN 10 and VLAN 20 are the mandatory demonstration segments. Prefixes reserved for other VLANs do not count as implemented IPv6 services until configured and verified.

**VLAN 100 (CORE_TRANSIT), VLAN 998 (PARKING) and VLAN 999 (NATIVE) have no IPv6 configuration.** VLAN 100 is a routed transit with no hosts and no IPv6 SVI.

## 4. IPv6 Interface Addressing

### 4.1 Core SVI Convention

For VLANs configured with IPv6 on both Core switches:

| Device | Planned Address |
|---|---|
| CORE-SW1 | `2001:db8:3000:XX::1/64` |
| CORE-SW2 | `2001:db8:3000:XX::2/64` |

Examples: VLAN 10 — `::1` / `::2`; VLAN 20 — `::1` / `::2`. These offsets are intentionally independent of the IPv4 HSRP convention because there is no IPv6 virtual address. Only the designated router in section 4.2 sends RAs.

### 4.2 IPv6 Default Gateway

IPv6 clients learn their default router through Router Advertisement (RA). The designated IPv6 router for each VLAN is the HSRP Active core for that VLAN (see `logical-topology.md` section 3), keeping IPv4 and IPv6 forwarding paths of a VLAN on the same core.

| VLAN | Designated IPv6 Router (sends RA) | Other Core |
|---:|---|---|
| 10 | CORE-SW1 | CORE-SW2: addressed, RA suppressed |
| 20 | CORE-SW2 | CORE-SW1: addressed, RA suppressed |
| 100 | — | — (no IPv6) |

The non-designated core keeps its IPv6 address on the SVI for routing and reachability but suppresses RAs (`ipv6 nd ra suppress`, or `ipv6 nd suppress-ra` depending on IOS version). Otherwise clients receive two default routers with no defined preference.

- IPv6 first-hop redundancy is not assumed. If the designated core fails, IPv6 clients of that VLAN lose their default router even though IPv4 HSRP continues to work. Documented limitation, not a tested failover.
- IPv4 HSRP does not automatically provide IPv6 gateway redundancy.

## 5. SLAAC Implementation — VLAN 10

### 5.1 Target Prefix

`2001:db8:3000:10::/64` — VLAN 10 (FACULTY_A).

### 5.2 SLAAC Requirement

1. IPv6 client joins VLAN 10.
2. Client performs IPv6 Neighbor Discovery.
3. Router sends Router Advertisement.
4. Client receives the advertised `/64` prefix.
5. Client generates an interface identifier.
6. Client configures its IPv6 address.
7. Client performs Duplicate Address Detection.

### 5.3 Configuration Requirements

- IPv6 enabled on the Layer 3 device.
- VLAN 10 SVI has the correct `/64` prefix.
- RAs sent by **CORE-SW1** (designated router for VLAN 10) and suppressed on CORE-SW2.
- Client configured for automatic IPv6 addressing.
- Client receives a valid default-router indication.

### 5.4 SLAAC Verification

```text
show ipv6 interface brief
show ipv6 interface
show ipv6 neighbors
```

Client:

```text
ipconfig /all
ping <ipv6-gateway-address>
```

Acceptance: client address within `2001:db8:3000:10::/64`; valid default-router information; gateway reachable; no DAD conflict.

## 6. DHCPv6 Implementation — VLAN 20

### 6.1 Target Prefix

`2001:db8:3000:20::/64` — VLAN 20 (FACULTY_B).

### 6.2 DHCPv6 Requirement

VLAN 20 must demonstrate DHCPv6 address configuration. The official brief permits stateful or stateless DHCPv6 where supported. The selected method must be documented, configured, and verified. Do not describe a client as using stateful DHCPv6 if it only receives supplementary information through stateless DHCPv6.

### 6.3 Planned Address Allocation

| Address / Range | Purpose |
|---|---|
| `2001:db8:3000:20::1/64` | CORE-SW1 (RA suppressed) |
| `2001:db8:3000:20::2/64` | CORE-SW2 (designated router: RA and DHCPv6 server) |
| `2001:db8:3000:20::10–::ff` | Reserved infrastructure |
| `2001:db8:3000:20::100–::ffff` | Planned DHCPv6 client allocation range |

Exact pool syntax and range must be validated against the selected Packet Tracer device capabilities.

### 6.4 DHCPv6 Server and Relay Placement

**Planned decision (subject to Packet Tracer validation):**

| Item | Decision |
|---|---|
| DHCPv6 server device | CORE-SW2 (local pool on the VLAN 20 designated router) |
| Server address | `2001:db8:3000:20::2` |
| Pool prefix | `2001:db8:3000:20::/64` |
| Mode | Stateful: RA Managed flag set, autoconfiguration flag cleared so the address comes from DHCPv6 |
| Relay | None. Server and clients are on the same segment |
| Client | PC-F2 in VLAN 20, IPv6 set to DHCPv6 |
| Alternative not selected | DHCPv6 on `DHCP-DNS-SRV` (VLAN 70). Would require IPv6 on VLAN 70 and a relay on the VLAN 20 SVI |
| Fallback | If stateful DHCPv6 is unsupported, use stateless DHCPv6 (RA Other flag, SLAAC address) and document it as stateless per section 6.2 |

Planned configuration sketch on CORE-SW2 (syntax to be validated):

```text
ipv6 dhcp pool V20_DHCPV6
 address prefix 2001:DB8:3000:20::/64
interface vlan 20
 ipv6 address 2001:DB8:3000:20::2/64
 ipv6 nd managed-config-flag
 ipv6 nd prefix 2001:DB8:3000:20::/64 no-autoconfig
 ipv6 dhcp server V20_DHCPV6
```

An IOS DHCPv6 pool may not enforce the `::100`–`::ffff` client range. After the client leases an address, verify that it does not collide with `::1` or `::2` and record the actual result.

### 6.5 DHCPv6 Verification

```text
show ipv6 dhcp pool
show ipv6 dhcp binding
show ipv6 interface brief
show ipv6 neighbors
```

Client:

```text
ipconfig /all
ping <ipv6-gateway-address>
```

Acceptance: client receives the expected configuration; address belongs to `2001:db8:3000:20::/64` where stateful; required additional configuration for the selected mode; gateway reachable; no conflict with reserved addresses.

## 7. IPv6 Routing

### 7.1 Inter-VLAN Routing

The Layer 3 Core switches must: support IPv6 routing; have IPv6 enabled; have correctly addressed SVIs; have required IPv6 routes; advertise the intended client prefixes.

### 7.2 Routing Verification

```text
show ipv6 interface brief
show ipv6 route
show ipv6 neighbors
```

Client:

```text
ping <ipv6-address>
tracert -6 <ipv6-address>
```

Acceptance: required prefixes in the routing table; clients reach their default router; authorized IPv6 communication works; IPv6 failures distinguishable from IPv4 failures.

IPv6 static routing may be added where an external IPv6 destination is included. OSPFv3 is not in the baseline.

## 8. IPv6 Security Considerations

IPv6 security must be considered separately from IPv4. The design considers: IPv6 ACLs where supported; unauthorized access between IPv6 VLANs; Neighbor Discovery behavior; RA trust and security; management access restrictions; IPv6 traffic that might bypass IPv4-only filtering. Do not claim that IPv4 ACLs automatically protect IPv6 traffic.

### 8.1 IPv6 ACL Parity (FR-22)

Only VLAN 10 and VLAN 20 have IPv6. Policy: **ICMPv6 and DHCPv6 only; everything else denied.** Applied inbound on both cores with the same ACL name and content, mirroring the IPv4 policy intent (identical on both cores survives failover):

```text
ipv6 access-list V6_CLIENT_IN
 permit icmp any any
 permit udp any eq 546 any eq 547
 deny ipv6 any any
interface vlan 10
 ipv6 traffic-filter V6_CLIENT_IN in
interface vlan 20
 ipv6 traffic-filter V6_CLIENT_IN in
```

- Apply on **both** CORE-SW1 and CORE-SW2 (same ACL, same direction).
- Validate that `ipv6 traffic-filter` exists on 3560-24PS (validation item V13). If unsupported, record as a limitation — do not claim IPv6 filtering is enforced.
- Test: from VLAN 10 and VLAN 20 clients, IPv6 ping and DHCPv6 must work; IPv6 TCP/UDP to another VLAN must be denied (V6-011).

Unsupported IPv6 security features must be recorded as simulator limitations.

## 9. Dual-Stack Design

| Feature | VLAN 10 | VLAN 20 |
|---|---|---|
| IPv4 Subnet | 10.30.10.0/24 | 10.30.20.0/24 |
| IPv6 Prefix | `2001:db8:3000:10::/64` | `2001:db8:3000:20::/64` |
| IPv4 Client Method | DHCPv4 | DHCPv4 |
| IPv6 Client Method | SLAAC | DHCPv6 |
| IPv6 ACL | `V6_CLIENT_IN` on both cores | `V6_CLIENT_IN` on both cores |

IPv4 remains mandatory across the campus. IPv6 is mandatory for the two required demonstrations and their verification.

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
| V6-010 | RA source per VLAN | Only the designated core sends RA (CORE-SW1 for VLAN 10, CORE-SW2 for VLAN 20); client shows one default router |
| **V6-011** | **IPv6 ACL parity** | **`V6_CLIENT_IN` applied inbound on VLAN 10 and 20 on both cores; ICMPv6 + DHCPv6 pass, other IPv6 traffic denied (or limitation recorded if unsupported)** |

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
11. IPv6 security controls must be considered independently of IPv4; IPv6 ACL parity on VLAN 10 and 20 is required (FR-22).
12. Unsupported features must be documented as limitations, not claimed as implemented.
13. The designated IPv6 router for each VLAN is the HSRP Active core for that VLAN.
14. DHCPv6 for VLAN 20 is planned as a stateful local pool on CORE-SW2 with no relay.
15. **VLAN 100, VLAN 998 and VLAN 999 have no IPv6 configuration.**

## 12. Completion Criteria

- [ ] IPv6 prefix allocation is documented.
- [ ] VLAN 10 has a working SLAAC demonstration.
- [ ] VLAN 10 client receives valid Router Advertisement information.
- [ ] VLAN 20 has a working DHCPv6 demonstration.
- [ ] DHCPv6 mode is identified and verified.
- [ ] Only the designated core sends RA on each IPv6 VLAN.
- [ ] IPv6 gateway connectivity passes.
- [ ] Required IPv6 routes are verified.
- [ ] Required IPv6 endpoint connectivity is tested.
- [ ] IPv6 ACL parity on VLAN 10 and 20 is implemented and tested, or the limitation is recorded.
- [ ] Evidence is collected.
- [ ] Packet Tracer limitations are recorded.

## 13. Related Documents

- `project-requirements.md` v1.1
- `design-v1.1-improvements.md`
- `network-architecture.md` v1.2
- `logical-topology.md` v1.2
- `ipv4-plan.md` v1.2
- `vlan-ip-plan.md` v1.2
- `traceability-matrix.xlsx` (v1.1 delivered)
- `test-matrix.xlsx` (v1.1 delivered)

---

**Document Status:** Version 1.2 — Mandatory Project Requirement incorporating Design Improvement Pack v1.1 and double-check review corrections, pending implementation validation.
