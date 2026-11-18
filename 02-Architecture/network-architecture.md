# Network Architecture — 3TIMA Campus Network

| Document Information | Value |
|---|---|
| Project | SRWE Final Project — Class A |
| Scenario | 3TIMA Campus Network |
| Document | Network Architecture Specification |
| Version | 1.0 |
| Date | 18 November 2026 |
| Status | Approved Design Baseline — pending Packet Tracer validation |
| Requirements Reference | `project-requirements.md` |

---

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
- Centralized DHCPv4.
- Mandatory SLAAC and DHCPv6 demonstrations.
- Segmented corporate and guest WLAN.
- Security controls based on supported Packet Tracer features.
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
    ISP["ISP-R1<br/>External Network Simulation"]
    EDGE["EDGE-R1<br/>Campus Edge Router"]

    C1["CORE-SW1<br/>Layer 3 Core"]
    C2["CORE-SW2<br/>Layer 3 Core"]

    C1 <-->|"LACP EtherChannel<br/>Layer 2 Trunk"| C2
    EDGE --- C1
    EDGE --- C2
    ISP --- EDGE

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
      DHCP["DHCPv4 Server<br/>VLAN 70"]
      WLAN["WLC / APs<br/>if supported"]
      ADMIN["Administration<br/>VLAN 50"]
      LIB["Library<br/>VLAN 60"]
      SERVER["Server Farm<br/>VLAN 70"]
      CORP["Corporate WLAN<br/>VLAN 90"]
      GUEST["Guest WLAN<br/>VLAN 80"]
    end

    AS --- DHCP
    AS --- WLAN
    AS --- ADMIN
    AS --- LIB
    AS --- SERVER
    WLAN --- CORP
    WLAN --- GUEST
```

**Topology rules:**

- Exactly five Access switches form the baseline.
- Guest clients use VLAN 80 through shared access and wireless infrastructure.
- No separate Guest Access switch is included.
- Each Access switch has independent trunk uplinks to both Core switches.
- The two Core switches have an LACP EtherChannel.
- EDGE-R1 and ISP-R1 provide the external network simulation.
- Final edge-to-core physical and routed connections must be validated and documented.

## 4. Device Roles

### 4.1 CORE-SW1

- Layer 3 switching.
- SVI configuration for routed VLANs.
- HSRP Active role for the assigned VLAN groups.
- Primary STP root for assigned VLAN groups.
- LACP EtherChannel member toward CORE-SW2.
- Routed connectivity toward EDGE-R1 according to the final interface design.

### 4.2 CORE-SW2

- Layer 3 switching.
- Redundant SVI and gateway services.
- HSRP Standby role for the assigned VLAN groups.
- Secondary STP root for assigned VLAN groups.
- LACP EtherChannel member toward CORE-SW1.
- Redundant routed connectivity where the topology supports it.

### 4.3 Access Switches

| Device | Responsibility |
|---|---|
| ACC-F1 | Faculty A endpoints |
| ACC-F2 | Faculty B endpoints |
| ACC-F3 | Faculty C endpoints |
| ACC-F4 | Faculty D endpoints |
| ACC-SHARED | Administration, Library, Server Farm, WLC/AP and shared services |

Access switch functions:

- Endpoint connectivity.
- Access VLAN assignment.
- Trunk uplinks to both Core switches.
- STP participation.
- Port security.
- Unused-port shutdown and parking VLAN.
- Management through VLAN 99 where supported.

### 4.4 Edge and ISP Devices

**EDGE-R1**
- Campus-to-external routing.
- Static/default route handling as designed.
- Return routes toward campus networks.
- NAT/PAT if required by the simulated external connectivity.

**ISP-R1**
- Simulated external network.
- Provides external test destinations and return-path routing as required.

The external routing topology must be documented before a floating static route is claimed as functional. A backup route requires a genuinely independent alternate path.

### 4.5 Servers and Wireless Devices

- DHCPv4 Server: VLAN 70.
- WLC management: VLAN 99 where supported.
- AP management: VLAN 99 where supported.
- Corporate WLAN clients: VLAN 90.
- Guest WLAN clients: VLAN 80.
- At least one secured WLAN must be implemented.
- WLC-based WLAN is preferred where Packet Tracer supports it.

## 5. VLAN Architecture

| VLAN ID | VLAN Name | IPv4 Subnet | Function |
|---:|---|---|---|
| 10 | FACULTY_A | 10.30.10.0/24 | Faculty A |
| 20 | FACULTY_B | 10.30.20.0/24 | Faculty B |
| 30 | FACULTY_C | 10.30.30.0/24 | Faculty C |
| 40 | FACULTY_D | 10.30.40.0/24 | Faculty D |
| 50 | ADMIN | 10.30.50.0/24 | Administration |
| 60 | LIBRARY | 10.30.60.0/24 | Library |
| 70 | SERVER_FARM | 10.30.70.0/24 | Campus servers |
| 80 | GUEST | 10.30.80.0/24 | Guest wireless |
| 90 | WLAN_CORP | 10.30.90.0/24 | Corporate wireless |
| 99 | MANAGEMENT | 10.30.99.0/24 | Network and WLAN management |
| 998 | PARKING | No SVI | Unused ports |
| 999 | NATIVE | No SVI | Trunk native VLAN |

VLAN naming must remain identical across requirements, architecture, addressing plans, and Packet Tracer configurations.

VLAN 1 is not used for user access or management.

## 6. Layer 2 Architecture

### 6.1 Access-to-Core Links

Each Access switch has two separate trunk uplinks:

- One toward CORE-SW1.
- One toward CORE-SW2.

The links carry only the VLANs required by that Access switch. Native VLAN 999 is used consistently. VLAN 998 is reserved for unused ports.

The allowed VLAN list must be explicit and consistent at both ends.

### 6.2 STP

Rapid PVST+ is the target where supported.

Planned root placement:

| Device | Intended Role |
|---|---|
| CORE-SW1 | Primary STP root for assigned VLAN groups |
| CORE-SW2 | Secondary STP root for assigned VLAN groups |
| Access switches | Non-root bridges |

STP must be verified by examining root bridge identity, port roles, forwarding/blocking states, and behavior after link failure.

### 6.3 EtherChannel

CORE-SW1 and CORE-SW2 are connected using an LACP EtherChannel.

The Core-to-Core Port-Channel is a Layer 2 trunk in the baseline design.

EtherChannel member links must have matching parameters and be verified using `show etherchannel summary`.

Do not bundle ordinary uplinks from one Access switch to two independent Core switches into one EtherChannel.

## 7. Layer 3 Architecture

### 7.1 Inter-VLAN Routing

Inter-VLAN routing uses SVIs on the Layer 3 Core switches.

Each routed VLAN has corresponding SVI addressing on the two Core switches where the selected device models support the design.

The Core switches provide routing between authorized VLANs. Security policy determines which traffic is permitted.

### 7.2 HSRP

HSRP provides virtual IPv4 default gateways.

Addressing convention:

| Address | Purpose |
|---|---|
| `10.30.X.1` | HSRP Virtual IP |
| `10.30.X.2` | CORE-SW1 SVI |
| `10.30.X.3` | CORE-SW2 SVI |

CORE-SW1 is the planned Active router and CORE-SW2 the planned Standby router for the relevant VLAN groups.

HSRP must be verified using active/standby status and an actual gateway continuity test.

IPv6 gateway behavior must be designed and verified separately. IPv4 HSRP does not automatically provide IPv6 first-hop redundancy.

### 7.3 IPv4 Routing

The baseline uses IPv4 static routing:

- Campus routes.
- Default route toward the external network.
- Return routes on EDGE-R1 and ISP-R1 as required.
- Floating static route for backup where an independent alternate path exists.

OSPF and BGP are not part of the baseline.

### 7.4 IPv6 Routing

IPv6 addressing and routing are mandatory for the SLAAC and DHCPv6 demonstrations.

The Core devices must support IPv6 routing and the selected IPv6 SVI behavior.

IPv6 routing and gateway behavior must be verified separately from IPv4.

## 8. DHCP Architecture

The centralized DHCPv4 server resides in VLAN 70.

Planned server address: `10.30.70.10/24`.

Default gateway: `10.30.70.1`, subject to HSRP implementation.

Remote client VLANs use DHCP relay through `ip helper-address` pointing to the DHCP server.

The design must include DHCP pools, exclusions, subnet masks, gateway information, and DNS information where DNS is provided.

IPv6 client addressing is demonstrated separately:

- SLAAC on VLAN 10.
- DHCPv6 on VLAN 20.

The selected DHCPv6 server/relay placement and Router Advertisement configuration must be specified in `ipv6-plan.md`.

## 9. IPv6 Architecture

IPv6 is a mandatory project requirement.

Campus documentation prefix: `2001:db8:3000::/48`.

Each routed IPv6 VLAN uses `/64`.

Required demonstrations:

| VLAN | Prefix | Method |
|---:|---|---|
| 10 | `2001:db8:3000:10::/64` | SLAAC |
| 20 | `2001:db8:3000:20::/64` | DHCPv6 |

Other VLAN prefixes may be reserved in the IPv6 plan, but the two required demonstrations must be implemented and verified.

IPv6 gateway and Router Advertisement behavior must be documented. Do not claim IPv6 HSRP or first-hop redundancy unless it is actually supported and tested.

## 10. Wireless Architecture

| SSID | Client VLAN | Purpose |
|---|---:|---|
| 3TIMA-Corporate | 90 | Corporate wireless users |
| 3TIMA-Guest | 80 | Guest wireless users |

WLC/AP management belongs to VLAN 99 where supported.

WPA2 is the baseline wireless security target. WPA2-Enterprise with WLC/RADIUS is preferred where supported; otherwise implement the closest supported secured WLAN and document the production design.

Channel planning should consider non-overlapping 2.4 GHz channels 1, 6, and 11 where applicable.

Guest traffic must be restricted from unauthorized internal campus resources.

## 11. Security Architecture

### 11.1 Layer 2 Security

- Port security on endpoint-facing access ports.
- Shutdown unused ports.
- Assign unused ports to VLAN 998.
- Native VLAN 999.
- Explicit allowed VLAN lists.
- Disable unnecessary dynamic trunk negotiation where supported.
- DHCP snooping, DAI, and IPSG where supported.

### 11.2 Layer 3 Security

ACLs enforce segmentation and Guest restrictions.

Minimum Guest policy:

- Deny access to internal campus networks not explicitly permitted.
- Permit required external access where the simulated topology supports it.
- Permit only required network services.

IPv6 access policy must be considered separately from IPv4 ACL policy.

### 11.3 Management Security

Network management uses VLAN 99. SSH and secure local authentication are used where supported.

## 12. Redundancy and Failover

| Component | Mechanism | Verification |
|---|---|---|
| Core | Two Layer 3 Core switches | Core device failure scenario |
| Core interconnection | LACP EtherChannel | Member-link failure |
| Access uplinks | Dual uplinks and STP | Uplink failure |
| IPv4 gateway | HSRP | Active/standby and gateway continuity |
| External route | Static/default routing | Route and end-to-end test |
| Backup route | Floating static, if supported by topology | Primary path failure and alternate path recovery |

Redundancy must be demonstrated. A second cable or route is not sufficient evidence unless traffic actually recovers through it.

## 13. Verification Plan

| Test ID | Feature | Verification |
|---|---|---|
| ARC-01 | VLANs | `show vlan brief` |
| ARC-02 | Trunks | `show interfaces trunk` |
| ARC-03 | MAC learning | `show mac address-table` |
| ARC-04 | STP | `show spanning-tree` |
| ARC-05 | EtherChannel | `show etherchannel summary` |
| ARC-06 | Inter-VLAN routing | Authorized cross-VLAN tests |
| ARC-07 | HSRP | `show standby brief` and failover |
| ARC-08 | DHCPv4 | DHCP binding and client configuration |
| ARC-09 | SLAAC | IPv6 client address and gateway |
| ARC-10 | DHCPv6 | DHCPv6 client address and binding |
| ARC-11 | IPv6 routing | `show ipv6 route` and connectivity |
| ARC-12 | WLAN | Client association and IP configuration |
| ARC-13 | Guest isolation | Permitted and denied traffic tests |
| ARC-14 | Security | Port-security and supported feature evidence |
| ARC-15 | External routing | Route table and end-to-end connectivity |

Actual outcomes and evidence references are recorded in the test matrix.

## 14. Troubleshooting Architecture

Five fault scenarios must cover:

1. Layer 2.
2. Layer 3 / IPv4 routing.
3. DHCP.
4. IPv6 / WLAN.
5. Security / FHRP.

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
- Shared services.
- Five Access switches.
- Two Layer 3 Core switches.
- Edge router and ISP simulation.
- VLAN segmentation.
- IPv4 and IPv6.
- DHCPv4, SLAAC, and DHCPv6.
- STP and EtherChannel.
- HSRP.
- Static/default/floating static routing where supported by topology.
- WLAN and security.
- Five troubleshooting scenarios.

### Excluded Baseline

- Branch campus.
- OSPF and BGP.
- Dual-ISP production architecture.
- Production hardware deployment.
- Advanced multi-chassis EtherChannel.

### Packet Tracer Limitations

Feature support depends on selected models and simulator behavior. Unsupported features must be recorded as limitations. A production-design description is not evidence of Packet Tracer implementation.

## 16. Related Documents

- `project-requirements.md`
- `network-architecture.md`
- `ipv4-plan.md`
- `ipv6-plan.md`
- `vlan-ip-plan.xlsx`
- `traceability-matrix.xlsx`
- `logical-topology.drawio`
- `physical-topology.drawio`
- `test-matrix.xlsx`
- `fault-reports/`

---

**Document Status:** Version 1.0 — Approved Design Baseline, pending implementation validation.