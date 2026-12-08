# IPv6 Addressing Plan - 3TIMA Campus Network

| Document Information | Value |
|---|---|
| Project | SRWE Final Project - Class A |
| Document | IPv6 Addressing Plan |
| Version | 1.5 |
| Date | 5 December 2026 |
| Status | Approved IPv6 baseline for VLAN 10-60 on both campuses; VLAN 10/20 pending client validation, VLAN 30-60 planned |
| Reference | `project-requirements.md` 1.4, `network-architecture.md`, `logical-topology.md`, `vlan-ip-plan.md`, `00-Foundation/04-wireless.md` |

---

## 1. Purpose

This document defines the IPv6 addressing plan and implementation requirements for both 3TIMA campuses.

IPv6 is a mandatory project requirement. The implementation demonstrates:

- IPv6 addressing on VLAN 10, 20, 30, 40, 50 and 60.
- SLAAC on VLAN 10 and VLAN 20, expanded to VLAN 30, 40, 50 and 60 (planned).
- Router Advertisement and IPv6 gateway behavior.
- IPv6 client address verification.
- IPv6 routing and endpoint connectivity where required by the topology.
- IPv6 ACL parity with the IPv4 policy on VLAN 10, 20, 30, 40, 50 and 60 (FR-22).

DHCPv6 is not demonstrated; this is recorded as limitation V5 (section 11).

New VLANs (11, 21, 31, 41, 61, 71, 80, 90, 95, 110, 115, 120, 150, 151) are IPv4 only. This is a scope boundary, not a defect.

The implementation is verified on the selected Cisco Packet Tracer device models.

## 2. IPv6 Addressing Strategy

### 2.1 Campus Prefix

Campus A uses `2001:db8:3000::/48`; Campus B uses `2001:db8:3001::/48`. Both are IPv6 documentation prefixes, intended for examples, documentation, and simulation, not public Internet production deployment.

### 2.2 Subnet Allocation

Each routed IPv6 VLAN uses a `/64` subnet. The VLAN identifier is reflected in the subnet identifier.

| Parameter | Campus A | Campus B |
|---|---|---|
| Campus Prefix | `2001:db8:3000::/48` | `2001:db8:3001::/48` |
| VLAN Prefix Length | `/64` | `/64` |
| Address Type | Documentation prefix | Documentation prefix |
| SLAAC Segments | VLAN 10, 20, 30, 40, 50, 60 | VLAN 10, 20, 30, 40, 50, 60 |
| DHCPv6 | Not used (V5) | Not used (V5) |
| SDM Template | `dual-ipv4-and-ipv6 default` on both cores | `dual-ipv4-and-ipv6 default` on both cores |
| IPv6 ACL Parity | VLAN 10-60 (FR-22) | VLAN 10-60 (FR-22) |

## 3. IPv6 VLAN Prefix Allocation

| VLAN | Name A | Name B | Prefix A | Prefix B | Purpose |
|---:|---|---|---|---|---|
| 10 | FTIM | FKP | `2001:db8:3000:10::/64` | `2001:db8:3001:10::/64` | SLAAC demonstration |
| 20 | FTDS | FPP | `2001:db8:3000:20::/64` | `2001:db8:3001:20::/64` | SLAAC demonstration (V5) |
| 30 | FMPL | FAPP | `2001:db8:3000:30::/64` | `2001:db8:3001:30::/64` | SLAAC, planned |
| 40 | FBPI | FKBM | `2001:db8:3000:40::/64` | `2001:db8:3001:40::/64` | SLAAC, planned |
| 50 | ADMIN | ADMIN | `2001:db8:3000:50::/64` | `2001:db8:3001:50::/64` | SLAAC, planned |
| 60 | LIBRARY | LIBRARY | `2001:db8:3000:60::/64` | `2001:db8:3001:60::/64` | SLAAC, planned |

VLAN 10 and VLAN 20 are the implemented IPv6 segments on both campuses. VLAN 30, 40, 50 and 60 are in the baseline as SLAAC segments but remain **planned** and do not count as implemented IPv6 services until configured and verified. Their status changes to implemented only after a client obtains a SLAAC address.

**VLAN 100 (CORE_TRANSIT), VLAN 998 (PARKING) and VLAN 999 (NATIVE) have no IPv6 configuration.** VLAN 100 is a routed transit with no hosts and no IPv6 SVI. New VLANs 11, 21, 31, 41, 61, 71, 80, 90, 95, 110, 115, 120, 150 and 151 are IPv4 only.

## 4. IPv6 Interface Addressing

### 4.1 Core SVI Convention

For VLANs configured with IPv6 on both Core switches:

| Device | Campus A Address | Campus B Address |
|---|---|---|
| First core | `2001:db8:3000:XX::1/64` | `2001:db8:3001:XX::1/64` |
| Second core | `2001:db8:3000:XX::2/64` | `2001:db8:3001:XX::2/64` |

VLAN 10, 20, 30, 40, 50 and 60 all use `::1` (first core) and `::2` (second core). These offsets are independent of the IPv4 HSRP convention because there is no IPv6 virtual address.

### 4.2 IPv6 Default Gateway

IPv6 clients learn their default router through Router Advertisement (RA). The designated IPv6 router for each VLAN is the HSRP Active core for that VLAN (see `logical-topology.md` section 3), keeping IPv4 and IPv6 forwarding paths of a VLAN on the same core.

| VLAN | Campus A RA Sender | Campus B RA Sender | Other Core |
|---:|---|---|---|
| 10 | CORE-SW1 | CORE-SW1-B | Addressed, RA suppressed |
| 20 | CORE-SW2 | CORE-SW2-B | Addressed, RA suppressed |
| 30 | CORE-SW1 | CORE-SW1-B | Addressed, RA suppressed |
| 40 | CORE-SW2 | CORE-SW2-B | Addressed, RA suppressed |
| 50 | CORE-SW1 | CORE-SW1-B | Addressed, RA suppressed |
| 60 | CORE-SW2 | CORE-SW2-B | Addressed, RA suppressed |
| 100 | - | - | No IPv6 |

The non-designated core keeps its IPv6 address on the SVI for routing and reachability but suppresses RAs (`ipv6 nd ra suppress`, or `ipv6 nd suppress-ra` depending on IOS version), so clients see a single default router.

- IPv6 does not use HSRP. VLAN 10, 30 and 50 depend on the first core; VLAN 20, 40 and 60 depend on the second core for IPv6.
- If the designated core fails, IPv6 on that VLAN has no failover, while IPv4 stays available through HSRP. This is a documented limitation and a SPOF register item, not a tested failover.
- Campus B mirrors the same pattern with `2001:db8:3001::/48` and `-B` device names.

### 4.3 Core Configuration Summary

CORE-SW1:

```text
ipv6 unicast-routing
interface vlan 10
 ipv6 address 2001:DB8:3000:10::1/64
interface vlan 20
 ipv6 address 2001:DB8:3000:20::1/64
 ipv6 nd ra suppress
interface vlan 30
 ipv6 address 2001:DB8:3000:30::1/64
interface vlan 40
 ipv6 address 2001:DB8:3000:40::1/64
 ipv6 nd ra suppress
interface vlan 50
 ipv6 address 2001:DB8:3000:50::1/64
interface vlan 60
 ipv6 address 2001:DB8:3000:60::1/64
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
interface vlan 30
 ipv6 address 2001:DB8:3000:30::2/64
 ipv6 nd ra suppress
interface vlan 40
 ipv6 address 2001:DB8:3000:40::2/64
interface vlan 50
 ipv6 address 2001:DB8:3000:50::2/64
 ipv6 nd ra suppress
interface vlan 60
 ipv6 address 2001:DB8:3000:60::2/64
```

The SDM template is set to `dual-ipv4-and-ipv6 default` on both cores before IPv6 commands are entered (`show sdm prefer` after reload).

Campus B uses the same pattern with `2001:DB8:3001:XX::1/64` on CORE-SW1-B, `2001:DB8:3001:XX::2/64` on CORE-SW2-B, and the same RA suppression. Device names end in `-B`.

## 5. SLAAC Implementation - VLAN 10

The procedure below is written for Campus A. Campus B uses the same steps with `2001:db8:3001:10::/64`, CORE-SW1-B, and CORE-SW2-B.

### 5.1 Target Prefix

`2001:db8:3000:10::/64` - VLAN 10 (FTIM).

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

## 6. SLAAC Implementation - VLAN 20

### 6.1 Target Prefix

`2001:db8:3000:20::/64` - VLAN 20 (FTDS).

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

## 6A. SLAAC Implementation - VLAN 30, 40, 50 and 60

**Status: planned, not yet applied.** This section is executed in the next phase, after VLAN 10 and VLAN 20 pass client validation. DHCPv6 is not used (limitation V5).

### 6A.1 Target Prefixes and Clients

| VLAN | Name | Prefix | Test Client | Designated RA Router | Other Core (RA suppressed) |
|---:|---|---|---|---|---|
| 30 | FMPL | `2001:db8:3000:30::/64` | PC-F3 | CORE-SW1 | CORE-SW2 |
| 40 | FBPI | `2001:db8:3000:40::/64` | PC-F4 | CORE-SW2 | CORE-SW1 |
| 50 | ADMIN | `2001:db8:3000:50::/64` | PC-ADMIN | CORE-SW1 | CORE-SW2 |
| 60 | LIBRARY | `2001:db8:3000:60::/64` | PC-LIB | CORE-SW2 | CORE-SW1 |

Campus B mirrors this table with `2001:db8:3001:X::/64` and the `-B` devices. New VLANs in either campus do not get IPv6.

### 6A.2 Method

Same method as VLAN 10 and VLAN 20: both cores carry the `/64` SVI address (`::1` on CORE-SW1, `::2` on CORE-SW2), only the designated core sends RA, and clients are set to automatic IPv6 (SLAAC, EUI-64). Access switches (ACC-F3, ACC-F4, ACC-SHARED) stay Layer 2 only and need no change. Core configuration is in section 4.3.

### 6A.3 Verification

Core:

```text
show ipv6 interface brief
show ipv6 interface vlan 30
show ipv6 interface vlan 40
show ipv6 interface vlan 50
show ipv6 interface vlan 60
show ipv6 neighbors
```

Clients (`ipconfig /all`, then ping the SVI of the designated router):

| Client | Ping target |
|---|---|
| PC-F3 | `2001:DB8:3000:30::1` |
| PC-F4 | `2001:DB8:3000:40::2` |
| PC-ADMIN | `2001:DB8:3000:50::1` |
| PC-LIB | `2001:DB8:3000:60::2` |

Acceptance: client address within its VLAN `/64`; valid default-router information; designated core reachable; no DAD conflict; `show running-config interface vlan XX` shows no `ipv6 dhcp server` or managed-config flag.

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

VLAN 10, 20, 30, 40, 50 and 60 have IPv6. Policy: **ICMPv6 and DHCPv6 only; everything else denied.** Applied inbound on both cores with the same ACL name and content, mirroring the IPv4 policy intent (identical on both cores survives failover). The DHCPv6 permit is kept for parity although every IPv6 VLAN uses SLAAC.

**Decision:** `V6_CLIENT_IN` is applied to VLAN 30, 40, 50 and 60 as well (parity). Rationale: V13 is validated (`ipv6 access-list` and `ipv6 traffic-filter` are accepted on CORE-SW1 and CORE-SW2 once SDM `dual-ipv4-and-ipv6` is active; the earlier rejection was caused by the `desktop default` template), so FR-22 requires the new IPv6 SVIs to be filtered like VLAN 10 and 20. VLAN 30-60 filtering remains planned until applied and evidenced.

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

- Apply on both CORE-SW1 and CORE-SW2 (same ACL, same direction).
- Validation item V13: `ipv6 traffic-filter` is accepted on 3560-24PS (CORE-SW1 and CORE-SW2) after SDM `dual-ipv4-and-ipv6`; V13 passed for VLAN 10 and VLAN 20. For VLAN 30-60, collect new evidence after applying; if any SVI rejects it, record a limitation and do not claim IPv6 filtering as enforced on that VLAN.
- Test: from VLAN 10, 20, 30, 40, 50 and 60 clients, IPv6 ping must work; IPv6 TCP/UDP to another VLAN must be denied (V6-011, V6-017).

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

Planned expansion:

| Feature | VLAN 30 | VLAN 40 | VLAN 50 | VLAN 60 |
|---|---|---|---|---|
| IPv4 Subnet | 10.30.30.0/24 | 10.30.40.0/24 | 10.30.50.0/24 | 10.30.60.0/24 |
| IPv6 Prefix | `2001:db8:3000:30::/64` | `2001:db8:3000:40::/64` | `2001:db8:3000:50::/64` | `2001:db8:3000:60::/64` |
| IPv4 Client Method | DHCPv4 | DHCPv4 | DHCPv4 | DHCPv4 |
| IPv6 Client Method | SLAAC | SLAAC | SLAAC | SLAAC |
| IPv6 Router (RA) | CORE-SW1 | CORE-SW2 | CORE-SW1 | CORE-SW2 |
| IPv6 ACL | `V6_CLIENT_IN` on both cores | `V6_CLIENT_IN` on both cores | `V6_CLIENT_IN` on both cores | `V6_CLIENT_IN` on both cores |

IPv4 remains mandatory across the campus. IPv6 is mandatory for the SLAAC demonstrations and their verification. Campus B uses the same dual-stack pattern with `10.31.x.x` and `2001:db8:3001::/48`. New VLANs are IPv4 only and have no dual-stack entry.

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
| V6-010 | RA source per VLAN | Only the designated core sends RA (CORE-SW1 for VLAN 10, 30, 50; CORE-SW2 for VLAN 20, 40, 60); client shows one default router |
| V6-011 | IPv6 ACL parity (VLAN 10, 20) | `V6_CLIENT_IN` applied inbound on VLAN 10 and 20 on both cores; ICMPv6 passes, other IPv6 traffic denied (or limitation recorded if unsupported) |
| V6-012 | SDM template | `show sdm prefer` shows `dual-ipv4-and-ipv6` on both cores |
| V6-013 | SLAAC on VLAN 30 (planned) | PC-F3 receives address from VLAN 30 `/64`; learns CORE-SW1 as the only default router; reaches `2001:DB8:3000:30::1` |
| V6-014 | SLAAC on VLAN 40 (planned) | PC-F4 receives address from VLAN 40 `/64`; learns CORE-SW2 as the only default router; reaches `2001:DB8:3000:40::2` |
| V6-015 | SLAAC on VLAN 50 (planned) | PC-ADMIN receives address from VLAN 50 `/64`; learns CORE-SW1 as the only default router; reaches `2001:DB8:3000:50::1` |
| V6-016 | SLAAC on VLAN 60 (planned) | PC-LIB receives address from VLAN 60 `/64`; learns CORE-SW2 as the only default router; reaches `2001:DB8:3000:60::2` |
| V6-017 | IPv6 ACL parity (VLAN 30-60, planned) | `V6_CLIENT_IN` applied inbound on VLAN 30, 40, 50 and 60 on both cores; ICMPv6 passes, other IPv6 traffic denied (or limitation recorded if an SVI rejects it) |

## 11. Assumptions and Limitations

1. IPv6 implementation is mandatory.
2. Campus A uses `2001:db8:3000::/48`; Campus B uses `2001:db8:3001::/48`. Both are documentation prefixes.
3. Every routed IPv6 VLAN uses `/64`.
4. VLAN 10, 20, 30, 40, 50 and 60 use SLAAC (VLAN 30-60 planned until validated).
5. **Limitation V5:** a local DHCPv6 pool (`ipv6 dhcp pool`) and `ipv6 nd prefix ... no-autoconfig` are not accepted on CORE-SW2; DHCPv6 is therefore not demonstrated.
6. IPv6 default-router behavior is verified through RA.
7. IPv6 does not use HSRP; VLAN 10, 30 and 50 depend on the first core and VLAN 20, 40 and 60 on the second core for IPv6, with no failover (SPOF register item). IPv4 stays available through HSRP.
8. IPv6 routing is enabled and tested separately from IPv4.
9. IPv6 security controls are considered independently of IPv4; IPv6 ACL parity on VLAN 10, 20, 30, 40, 50 and 60 is required (FR-22).
10. Unsupported features are documented as limitations, not claimed as implemented.
11. The designated IPv6 router for each VLAN is the HSRP Active core for that VLAN.
12. VLAN 100, VLAN 998 and VLAN 999 have no IPv6 configuration.
13. New VLANs 11, 21, 31, 41, 61, 71, 80, 90, 95, 110, 115, 120, 150 and 151 are IPv4 only.
14. IPv6 requires SDM template `dual-ipv4-and-ipv6` on both cores.

## 12. Completion Criteria

- [ ] IPv6 prefix allocation is documented for both campuses.
- [ ] SDM template `dual-ipv4-and-ipv6` active on both cores of each campus.
- [ ] VLAN 10 has a working SLAAC demonstration on both campuses.
- [ ] VLAN 10 client receives valid Router Advertisement information.
- [ ] VLAN 20 has a working SLAAC demonstration on both campuses.
- [ ] VLAN 30, 40, 50 and 60 each have a working SLAAC demonstration (V6-013 to V6-016), or are explicitly deferred.
- [ ] Only the designated core sends RA on each IPv6 VLAN.
- [ ] IPv6 gateway connectivity passes.
- [ ] Required IPv6 routes are verified.
- [ ] Required IPv6 endpoint connectivity is tested.
- [ ] IPv6 ACL parity on VLAN 10 and 20 is implemented and tested, or the limitation is recorded.
- [ ] IPv6 ACL parity on VLAN 30, 40, 50 and 60 is implemented and tested (V6-017), or the limitation is recorded.
- [ ] Limitation V5 is recorded.
- [ ] Evidence is collected.
- [ ] Packet Tracer limitations are recorded.

## 13. Related Documents

- `project-requirements.md`
- `network-architecture.md`
- `logical-topology.md`
- `ipv4-plan.md`
- `vlan-ip-plan.md`
- `00-Foundation/02-kapasitas.md`
- `traceability-matrix.xlsx`
- `test-matrix.xlsx`

---

**Document Status:** Version 1.5 - Approved IPv6 baseline for VLAN 10-60 on both campuses; VLAN 10/20 pending client validation, VLAN 30-60 planned.
