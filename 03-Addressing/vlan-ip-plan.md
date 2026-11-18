# VLAN and IP Addressing Plan

**Project:** 3TIMA Campus Network  
**Document ID:** NET-ADDR-001  
**Version:** 1.0  
**Architecture:** Collapsed Core / Two-Tier Enterprise Campus  
**IPv4 Supernet:** `10.30.0.0/16`  
**IPv6 Prefix:** `2001:db8:3000::/48`

---

## 1. Purpose

This document defines the Virtual LAN (VLAN) structure and IP addressing scheme for the 3TIMA Campus Network.

The addressing plan provides:

- Logical network segmentation for four faculties and shared campus services.
- Consistent IPv4 and IPv6 addressing.
- Standardized default gateway allocation.
- Centralized IPv4 DHCP addressing.
- IPv6 SLAAC and DHCPv6 implementation.
- Dedicated network management and infrastructure segments.
- Address allocation guidelines for future expansion.

All network devices and endpoints must follow this addressing plan.

## 2. Network Segmentation Overview

The campus network uses dedicated VLANs to separate users, services, wireless clients, and network infrastructure.

| VLAN ID | VLAN Name | Network Segment | Purpose |
|---:|---|---|---|
| 10 | FACULTY_A | Faculty A | Faculty A user devices |
| 20 | FACULTY_B | Faculty B | Faculty B user devices |
| 30 | FACULTY_C | Faculty C | Faculty C user devices |
| 40 | FACULTY_D | Faculty D | Faculty D user devices |
| 50 | ADMIN | Administration | Administrative staff devices |
| 60 | LIBRARY | Library | Library computers and services |
| 70 | SERVER_FARM | Server Farm | Centralized network services |
| 80 | GUEST | Guest Network | Guest wired and wireless access |
| 90 | WLAN_CORP | Corporate WLAN | Corporate wireless clients |
| 99 | MANAGEMENT | Network Management | Switch, router, WLC and AP management |
| 998 | PARKING | Unused Ports | Disabled or unused switch ports |
| 999 | NATIVE | Native VLAN | Native VLAN for trunk links |

**Security policy:**

- VLAN 1 must not be used for normal user access.
- VLAN 998 is reserved for unused switch ports.
- VLAN 999 is reserved as the native VLAN.
- VLAN 998 and VLAN 999 must not be used for ordinary client communication.
- VLAN 99 is reserved for infrastructure management.

## 3. IPv4 Addressing Plan

The campus IPv4 addressing scheme uses the private address space `10.30.0.0/16`.

Each primary user or service VLAN receives a dedicated `/24` subnet.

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

VLAN 998 and VLAN 999 do not receive IPv4 gateway addresses in this design.

### 3.1 Default Gateway and HSRP Allocation

The two Layer 3 core switches provide redundant default gateway services using HSRP, subject to Packet Tracer device support.

The following address convention applies to each routed user or service VLAN:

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

The same convention applies to other VLANs, with the corresponding third octet.

### 3.2 Server Farm Address Allocation

The Server Farm VLAN uses static IP allocation for infrastructure services.

| Device / Service | IPv4 Address | Allocation |
|---|---|---|
| HSRP Gateway | 10.30.70.1 | Virtual |
| CORE-SW1 | 10.30.70.2 | Static |
| CORE-SW2 | 10.30.70.3 | Static |
| DHCP Server | 10.30.70.10 | Static |
| DNS Server | 10.30.70.11 | Reserved |
| Additional Servers | 10.30.70.12 – 10.30.70.20 | Reserved |

The DNS address is reserved for future implementation. It must not be configured as a working DNS service until an actual DNS server has been deployed and tested.

### 3.3 DHCPv4 Allocation

IPv4 client devices obtain their network configuration through a centralized DHCP server located in VLAN 70.

| VLAN | DHCP Network | Gateway Option | Reserved Range |
|---|---|---|---|
| 10 | 10.30.10.0/24 | 10.30.10.1 | .1 – .20 |
| 20 | 10.30.20.0/24 | 10.30.20.1 | .1 – .20 |
| 30 | 10.30.30.0/24 | 10.30.30.1 | .1 – .20 |
| 40 | 10.30.40.0/24 | 10.30.40.1 | .1 – .20 |
| 50 | 10.30.50.0/24 | 10.30.50.1 | .1 – .20 |
| 60 | 10.30.60.0/24 | 10.30.60.1 | .1 – .20 |
| 80 | 10.30.80.0/24 | 10.30.80.1 | .1 – .20 |
| 90 | 10.30.90.0/24 | 10.30.90.1 | .1 – .20 |

VLAN 70 and VLAN 99 primarily use static addressing for servers and infrastructure devices.

The Layer 3 gateway interfaces must relay DHCP requests to:

`10.30.70.10`

Example configuration:

```cisco
interface vlan 10
 ip helper-address 10.30.70.10
```

The same DHCP relay configuration must be applied to other VLAN interfaces that use the centralized DHCP server.

## 4. IPv6 Addressing Plan

The campus IPv6 addressing scheme uses the documentation prefix:

`2001:db8:3000::/48`

Each designated VLAN receives a `/64` subnet.

| VLAN ID | VLAN Name | IPv6 Prefix |
|---:|---|---|
| 10 | FACULTY_A | 2001:db8:3000:10::/64 |
| 20 | FACULTY_B | 2001:db8:3000:20::/64 |
| 30 | FACULTY_C | 2001:db8:3000:30::/64 |
| 40 | FACULTY_D | 2001:db8:3000:40::/64 |
| 50 | ADMIN | 2001:db8:3000:50::/64 |
| 60 | LIBRARY | 2001:db8:3000:60::/64 |
| 70 | SERVER_FARM | 2001:db8:3000:70::/64 |
| 80 | GUEST | 2001:db8:3000:80::/64 |
| 90 | WLAN_CORP | 2001:db8:3000:90::/64 |
| 99 | MANAGEMENT | 2001:db8:3000:99::/64 |

VLAN 998 and VLAN 999 are reserved for Layer 2 functions and do not require IPv6 client addressing.

### 4.1 IPv6 Address Configuration Methods

The project demonstrates both IPv6 configuration methods required by the SRWE curriculum.

| VLAN | Segment | IPv6 Method | Prefix |
|---:|---|---|---|
| 10 | FACULTY_A | SLAAC | 2001:db8:3000:10::/64 |
| 20 | FACULTY_B | DHCPv6 | 2001:db8:3000:20::/64 |

**SLAAC – VLAN 10**

- Router Advertisement (RA) provides the network prefix.
- Clients generate their own IPv6 addresses.
- Verify address acquisition and default-router information on the client.

**DHCPv6 – VLAN 20**

- DHCPv6 provides the IPv6 configuration according to the selected DHCPv6 mode.
- The implementation must specify whether it uses stateful or stateless DHCPv6.
- Verify client address and configuration acquisition.

Other VLAN IPv6 prefixes are reserved in the addressing plan. Their implementation status must be documented separately and must not be reported as operational until configured and tested.

## 5. Network Infrastructure Addressing

The infrastructure addressing range is reserved for routed connections and network infrastructure.

### 5.1 Core-to-Edge Transit Network

The transit allocation uses:

`10.30.100.0/24`

The network is divided into `/30` point-to-point subnets.

| Link | Subnet | Endpoint A | Endpoint B |
|---|---|---|---|
| CORE-SW1 – EDGE-R1 | 10.30.100.0/30 | 10.30.100.1 | 10.30.100.2 |
| CORE-SW2 – EDGE-R1 | 10.30.100.4/30 | 10.30.100.5 | 10.30.100.6 |

These are planned address allocations. Final interface assignments must be confirmed against the actual Packet Tracer topology.

A single EDGE-R1 remains a potential single point of failure. Dual core connections alone do not provide complete edge-router redundancy.

### 5.2 Management Addressing

Management interfaces and infrastructure devices use VLAN 99.

| Device | Management Address |
|---|---|
| CORE-SW1 | 10.30.99.2 |
| CORE-SW2 | 10.30.99.3 |
| ACC-F1 | 10.30.99.11 |
| ACC-F2 | 10.30.99.12 |
| ACC-F3 | 10.30.99.13 |
| ACC-F4 | 10.30.99.14 |
| ACC-SHARED | 10.30.99.15 |
| WLC | 10.30.99.20 |
| Access Points | 10.30.99.21 onward |

The management addresses are static assignments. Final addresses should be adjusted if the selected Packet Tracer devices require different interface arrangements.

## 6. VLAN Deployment Mapping

The campus uses five access switches.

| Access Switch | Primary Deployment Area | VLANs Required |
|---|---|---|
| ACC-F1 | Faculty A | 10, 99 |
| ACC-F2 | Faculty B | 20, 99 |
| ACC-F3 | Faculty C | 30, 99 |
| ACC-F4 | Faculty D | 40, 99 |
| ACC-SHARED | Administration, Library, Server Farm, Guest and WLAN | 50, 60, 70, 80, 90, 99 |

VLAN 998 and VLAN 999 are configured where required for unused ports and trunk native VLAN settings.

The VLANs allowed on each trunk must be restricted to those required by the connected devices.

## 7. Addressing and Security Standards

The following standards apply to the entire campus network:

1. Use the assigned subnet for each VLAN.
2. Do not assign duplicate IP addresses.
3. Reserve gateway and infrastructure addresses.
4. Use static addressing for network infrastructure and servers.
5. Use centralized DHCPv4 for designated client VLANs.
6. Configure DHCP relay on the appropriate Layer 3 interfaces.
7. Use `/64` prefixes for IPv6 LAN segments.
8. Verify IPv6 RA and DHCPv6 behavior on actual clients.
9. Do not use VLAN 1 for normal user access.
10. Use VLAN 999 as the native VLAN on trunk links.
11. Place unused switch ports in VLAN 998 and administratively shut them down.
12. Restrict management access to authorized devices and users.
13. Restrict guest network access to internal campus resources through appropriate ACLs.

## 8. Verification and Validation

The addressing plan must be validated during implementation.

| Test ID | Verification | Command / Action | Expected Result |
|---|---|---|---|
| IP-01 | Verify VLAN creation | `show vlan brief` | All required VLANs exist |
| IP-02 | Verify SVI addresses | `show ip interface brief` | SVI addresses match the IPv4 plan |
| IP-03 | Verify subnet allocation | Inspect client IP configuration | Clients use the correct subnet |
| IP-04 | Verify default gateway | `ipconfig /all` | Correct gateway is assigned |
| IP-05 | Verify DHCPv4 | Renew client DHCP lease | Client receives valid IPv4 configuration |
| IP-06 | Verify DHCP relay | Inspect SVI configuration | Correct DHCP server address is configured |
| IP-07 | Verify IPv6 addressing | `show ipv6 interface brief` | Configured interfaces use the assigned prefixes |
| IP-08 | Verify SLAAC | Inspect VLAN 10 client | Client obtains an IPv6 address through SLAAC |
| IP-09 | Verify DHCPv6 | Inspect VLAN 20 client | Client obtains the required DHCPv6 configuration |
| IP-10 | Verify management connectivity | Ping management addresses | Authorized management endpoints are reachable |
| IP-11 | Verify guest isolation | Guest-to-internal access test | Restricted internal access is blocked |

## 9. Implementation Notes and Limitations

- This document defines the planned addressing scheme. It does not prove that all services are operational.
- HSRP support and behavior must be verified on the selected Packet Tracer Layer 3 devices.
- IPv6 first-hop redundancy is not assumed from IPv4 HSRP configuration.
- DHCPv6 server placement and service configuration must be finalized according to Packet Tracer capabilities.
- DNS services must only be referenced after deployment and testing.
- Final interface-to-address assignments must be recorded in the implementation configuration.
- The transit links to EDGE-R1 do not eliminate the edge router as a single point of failure.

## 10. Document Control

| Version | Date | Description |
|---|---|---|
| 1.0 | 18 November 2026 | Initial VLAN and IP addressing plan |

**End of Document**