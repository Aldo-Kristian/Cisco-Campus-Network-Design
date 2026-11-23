# IPv6 Addressing Plan — 3TIMA Campus Network

| Document Information | Value |
|---|---|
| Project | SRWE Final Project — Class A |
| Document | IPv6 Addressing Plan |
| Version | 1.3 |
| Date | 23 November 2026 |
| Status | Approved Addressing Baseline v1.3 — VLAN 10 and VLAN 20 use SLAAC (limitation V5); pending implementation validation |
| Supersedes | Version 1.2 (19 November 2026) |
| Reference | `project-requirements.md` v1.1, `network-architecture.md` v1.3, `logical-topology.md` v1.2, `design-v1.1-improvements.md` |

---

## Revision History

| Version | Date | Summary |
|---|---|---|
| 1.0 | 18 November 2026 | Initial IPv6 plan. |
| 1.2 | 19 November 2026 | VLAN 100 without IPv6; IPv6 ACL parity (FR-22); test V6-011. |
| 1.3 | 23 November 2026 | VLAN 20 uses SLAAC (limitation V5); SDM template `dual-ipv4-and-ipv6` required on both cores; IPv6 first-hop dependency recorded; aligned with `network-architecture.md` v1.3. |

---

## 1. Purpose

This document defines the IPv6 addressing plan and implementation requirements for the 3TIMA Campus Network.

IPv6 is a mandatory project requirement. The implementation demonstrates:

- IPv6 addressing.
- SLAAC on VLAN 10 and VLAN 20.
- Router Advertisement and IPv6 gateway behavior.
- IPv6 client address verification.
- IPv6 routing and endpoint connectivity where required by the topology.
- IPv6 ACL parity with the IPv4 policy on VLAN 10 and VLAN 20 (FR-22).

DHCPv6 is not demonstrated; this is recorded as limitation V5 (section 11).

The implementation is verified on the selected Cisco Packet Tracer device models.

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
| SLAAC Segments | VLAN 10 and VLAN 20 |
| DHCPv6 | Not used (limitation V5) |
| SDM Template | `dual-ipv4-and-ipv6 default` on CORE-SW1 and CORE-SW2 (reload required) |
| IPv6 Routing | Required for the implemented segments |
| IPv6 ACL Parity | Required on VLAN 10 and VLAN 20 (FR-22) |

## 3. IPv6 VLAN Prefix Allocation

| VLAN ID | VLAN Name | IPv6 Prefix | Purpose |
|---:|---|---|---|
| 10 | FACULTY_A | `2001:db8:3000:10::/64` | SLAAC demonstration |
| 20 | FACULTY_B | `2001:db8:3000:20::/64` | SLAAC demonstration (V5) |
| 30 | FACULTY_C | `2001:db8:3000:30::/64` | Reserved for dual-stack |
| 40 | FACULTY_D | `2001:db8:3000:40::/64` | Reserved for dual-stack |
| 50 | ADMIN | `2001:db8:3000:50::/64` | Reserved for dual-stack |
| 60 | LIBRARY | `2001:db8:3000:60::/64` | Reserved for dual-stack |
| 70 | SERVER_FARM | `2001:db8:3000:70::/64` | Reserved for dual-stack |
| 80 | GUEST | `2001:db8:3000:80::/64` | Reserved for dual-stack |
| 90 | WLAN_CORP | `2001:db8:3000:90::/64` | Reserved for dual-stack |
| 99 | MANAGEMENT | `2001:db8:3000:99::/64` | Reserved for dual-stack |

VLAN 10 and VLAN 20 are the implemented IPv6 segments. Prefixes reserved for other VLANs do not count as implemented IPv6 services until configured and verified.

**VLAN 100 (CORE_TRANSIT), VLAN 998 (PARKING) and VLAN 999 (NATIVE) have no IPv6 configuration.** VLAN 100 is a routed transit with no hosts and no IPv6 SVI.

## 4. IPv6 Interface Addressing

### 4.1 Core SVI Convention

For VLANs configured with IPv6 on both Core switches:

| Device | Planned Address |
|---|---|
| CORE-SW1 | `2001:db8:3000:XX::1/64` |
| CORE-SW2 | `2001:db8:3000:XX::2/64` |

VLAN 10 and VLAN 20 both use `::1` (CORE-SW1) and `::2` (CORE-SW2). These offsets are independent of the IPv4 HSRP convention because there is no IPv6 virtual address.

### 4.2 IPv6 Default Gateway

IPv6 clients learn their default router through Router Advertisement (RA). The designated IPv6 router for each VLAN is the HSRP Active core for that VLAN (see `logical-topology.md` section 3), keeping IPv4 and IPv6 forwarding paths of a VLAN on the same core.

| VLAN | Designated IPv6 Router (sends RA) | Other Core |
|---:|---|---|
| 10 | CORE-SW1 | CORE-SW2: addressed, RA suppressed |
| 20 | CORE-SW2 | CORE-SW1: addressed, RA suppressed |
| 100 | — | — (no IPv6) |

The non-designated core keeps its IPv6 address on the SVI for routing and reachability but suppresses RAs (`ipv6 nd ra suppress`, or `ipv6 nd suppress-ra` depending on IOS version), so clients see a single default router.

- IPv6 does not use HSRP. VLAN 10 depends on CORE-SW1 and VLAN 20 on CORE-SW2 for IPv6.
- If the designated core fails, IPv6 on that VLAN has no failover, while IPv4 stays available through HSRP. This is a documented limitation and a SPOF register item, not a tested failover.

### 4.3 Core Configuration Summary

CORE-SW1:

```text
ipv6 unicast-routing
interface vlan 10
 ipv6 address 2001:DB8:3000:10::1/64
interface vlan 20
 ipv6 address 2001:DB8:3000:20::1/64
 ipv6 nd ra suppress
```

CORE-SW2:

```text
ipv6 unicast-routing
interface vlan 10
 ipv6 address 2001:DB8:3000:10::2/64
 ipv6 nd ra suppress
interface vlan 20
 ipv6 address 2001:DB8:3000:20::2/64
```

The SDM template is set to `dual-ipv4-and-ipv6 default` on both cores before IPv6 commands are entered (`show sdm prefer` after reload).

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
- RAs sent by CORE-SW1 (designated router for VLAN 10) and suppressed on CORE-SW2.
- Client configured for automatic IPv6 addressing.
- Client receives a valid default-router indication.

### 5.4 SLAAC Verification

```text
show ipv6 interface brief
show ipv6 interface
show ipv6 neighbors
```

Client (PC-F1):

```text
ipconfig /all
ping 2001:DB8:3000:10::1
```

Acceptance: client address within `2001:db8:3000:10::/64`; valid default-router information; gateway reachable; no DAD conflict.

## 6. SLAAC Implementation — VLAN 20

### 6.1 Target Prefix

`2001:db8:3000:20::/64` — VLAN 20 (FACULTY_B).

### 6.2 Method

VLAN 20 uses SLAAC. A local DHCPv6 pool (`ipv6 dhcp pool`) and `ipv6 nd prefix ... no-autoconfig` are not accepted on CORE-SW2, so no DHCPv6 pool, managed-config flag or `ipv6 dhcp server` is configured (limitation V5).

### 6.3 Address Allocation

| Address / Range | Purpose |
|---|---|
| `2001:db8:3000:20::1/64` | CORE-SW1 (RA suppressed) |
| `2001:db8:3000:20::2/64` | CORE-SW2 (designated router: RA sender) |
| `2001:db8:3000:20::/64` remainder | SLAAC client addresses (EUI-64) |

### 6.4 Configuration Requirements

- VLAN 20 SVI has the correct `/64` prefix on both cores.
- RAs sent by CORE-SW2 (designated router for VLAN 20) and suppressed on CORE-SW1.
- Client configured for automatic IPv6 addressing.
- Client receives a valid default-router indication.

### 6.5 SLAAC Verification

```text
show ipv6 interface brief
show ipv6 interface vlan 20
show ipv6 neighbors
show running-config interface vlan 20
```

Client (PC-F2):

```text
ipconfig /all
ping 2001:DB8:3000:20::2
```

Acceptance: client address within `2001:db8:3000:20::/64`; valid default-router information; CORE-SW2 reachable; no DAD conflict; `show running-config interface vlan 20` shows no `ipv6 dhcp server` or managed-config flag.

## 7. IPv6 Routing

### 7.1 Inter-VLAN Routing

The Layer 3 Core switches support IPv6 routing, have IPv6 enabled (`ipv6 unicast-routing`), carry correctly addressed SVIs, and hold connected routes for the implemented prefixes.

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

IPv6 security is considered separately from IPv4. The design covers: IPv6 ACLs where supported; unauthorized access between IPv6 VLANs; Neighbor Discovery behavior; RA trust and security; management access restrictions; IPv6 traffic that might bypass IPv4-only filtering. IPv4 ACLs do not protect IPv6 traffic.

### 8.1 IPv6 ACL Parity (FR-22)

Only VLAN 10 and VLAN 20 have IPv6. Policy: **ICMPv6 and DHCPv6 only; everything else denied.** Applied inbound on both cores with the same ACL name and content, mirroring the IPv4 policy intent (identical on both cores survives failover). The DHCPv6 permit is kept for parity although VLAN 20 uses SLAAC.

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

- Apply on both CORE-SW1 and CORE-SW2 (same ACL, same direction).
- Validate that `ipv6 traffic-filter` exists on 3560-24PS (validation item V13). If unsupported, record as a limitation; IPv6 filtering is not claimed as enforced.
- Test: from VLAN 10 and VLAN 20 clients, IPv6 ping must work; IPv6 TCP/UDP to another VLAN must be denied (V6-011).

Unsupported IPv6 security features are recorded as simulator limitations.

## 9. Dual-Stack Design

| Feature | VLAN 10 | VLAN 20 |
|---|---|---|
| IPv4 Subnet | 10.30.10.0/24 | 10.30.20.0/24 |
| IPv6 Prefix | `2001:db8:3000:10::/64` | `2001:db8:3000:20::/64` |
| IPv4 Client Method | DHCPv4 | DHCPv4 |
| IPv6 Client Method | SLAAC | SLAAC (V5) |
| IPv6 Router (RA) | CORE-SW1 | CORE-SW2 |
| IPv6 ACL | `V6_CLIENT_IN` on both cores | `V6_CLIENT_IN` on both cores |

IPv4 remains mandatory across the campus. IPv6 is mandatory for the SLAAC demonstrations and their verification.

## 10. IPv6 Verification Matrix

| Test ID | Test Scenario | Expected Result |
|---|---|---|
| V6-001 | IPv6 interface configuration | Correct IPv6 interface addresses appear |
| V6-002 | SLAAC on VLAN 10 | PC-F1 receives address from VLAN 10 `/64` |
| V6-003 | VLAN 10 Router Advertisement | Client learns valid default router and prefix |
| V6-004 | SLAAC on VLAN 20 | PC-F2 receives address from VLAN 20 `/64` |
| V6-005 | DHCPv6 status (V5) | No DHCPv6 pool or managed-config flag configured; limitation V5 recorded |
| V6-006 | IPv6 gateway connectivity | PC-F1 reaches `2001:DB8:3000:10::1`; PC-F2 reaches `2001:DB8:3000:20::2` |
| V6-007 | IPv6 routing table | Required IPv6 routes are present |
| V6-008 | IPv6 inter-VLAN connectivity | Authorized IPv6 traffic reaches destination |
| V6-009 | IPv6 security | Restricted traffic is denied where configured |
| V6-010 | RA source per VLAN | Only the designated core sends RA (CORE-SW1 for VLAN 10, CORE-SW2 for VLAN 20); client shows one default router |
| V6-011 | IPv6 ACL parity | `V6_CLIENT_IN` applied inbound on VLAN 10 and 20 on both cores; ICMPv6 passes, other IPv6 traffic denied (or limitation recorded if unsupported) |
| V6-012 | SDM template | `show sdm prefer` shows `dual-ipv4-and-ipv6` on both cores |

## 11. Assumptions and Limitations

1. IPv6 implementation is mandatory.
2. `2001:db8:3000::/48` is the campus documentation prefix.
3. Every routed IPv6 VLAN uses `/64`.
4. VLAN 10 and VLAN 20 use SLAAC.
5. **Limitation V5:** a local DHCPv6 pool (`ipv6 dhcp pool`) and `ipv6 nd prefix ... no-autoconfig` are not accepted on CORE-SW2; DHCPv6 is therefore not demonstrated.
6. IPv6 default-router behavior is verified through RA.
7. IPv6 does not use HSRP; VLAN 10 depends on CORE-SW1 and VLAN 20 on CORE-SW2 for IPv6, with no failover (SPOF register item).
8. IPv6 routing is enabled and tested separately from IPv4.
9. IPv6 security controls are considered independently of IPv4; IPv6 ACL parity on VLAN 10 and 20 is required (FR-22).
10. Unsupported features are documented as limitations, not claimed as implemented.
11. The designated IPv6 router for each VLAN is the HSRP Active core for that VLAN.
12. VLAN 100, VLAN 998 and VLAN 999 have no IPv6 configuration.
13. IPv6 requires SDM template `dual-ipv4-and-ipv6` on both cores.

## 12. Completion Criteria

- [ ] IPv6 prefix allocation is documented.
- [ ] SDM template `dual-ipv4-and-ipv6` active on both cores.
- [ ] VLAN 10 has a working SLAAC demonstration.
- [ ] VLAN 10 client receives valid Router Advertisement information.
- [ ] VLAN 20 has a working SLAAC demonstration.
- [ ] Only the designated core sends RA on each IPv6 VLAN.
- [ ] IPv6 gateway connectivity passes.
- [ ] Required IPv6 routes are verified.
- [ ] Required IPv6 endpoint connectivity is tested.
- [ ] IPv6 ACL parity on VLAN 10 and 20 is implemented and tested, or the limitation is recorded.
- [ ] Limitation V5 is recorded.
- [ ] Evidence is collected.
- [ ] Packet Tracer limitations are recorded.

## 13. Related Documents

- `project-requirements.md` v1.1
- `design-v1.1-improvements.md`
- `network-architecture.md` v1.3
- `logical-topology.md` v1.2
- `ipv4-plan.md` v1.3
- `vlan-ip-plan.md` v1.3
- `traceability-matrix.xlsx` (v1.1 delivered)
- `test-matrix.xlsx` (v1.1 delivered)

---

**Document Status:** Version 1.3 — Approved Addressing Baseline, pending implementation validation.
