#!/usr/bin/env python3
"""Generate the canonical requirement and verification matrices."""

from __future__ import annotations

import argparse
import re
import sys
import zipfile
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TRACEABILITY_PATH = ROOT / "01-Requirements" / "traceability-matrix.xlsx"
TEST_MATRIX_PATH = ROOT / "05-Verification" / "test-matrix.xlsx"

SHEET_NAME = "Traceability Matrix"
HEADERS = [
    "Requirement ID",
    "Source",
    "Requirement",
    "Design Mapping",
    "Implementation",
    "Verification Method",
    "Expected Result",
    "Evidence Reference",
    "Status",
]
COLUMN_WIDTHS = {
    "A": 16,
    "B": 34,
    "C": 52,
    "D": 46,
    "E": 40,
    "F": 30,
    "G": 52,
    "H": 30,
    "I": 12,
}
HEADER_FILL = "1F6FEB"
HEADER_FONT = "FFFFFF"
BORDER_COLOR = "D9E2EC"
FIXED_TIMESTAMP = datetime(2026, 11, 28, 0, 0, 0)

SCOPE = "00-Project/scope.tex"
NAMING = "00-Project/naming-conventions.tex"
ARCH = "02-Architecture/network-architecture.tex"
LOGICAL = "02-Architecture/logical-topology.tex"
PHYSICAL = "02-Architecture/physical-topology.tex"
ADDRESSING = "03-Addressing/addressing.tex"
REGISTER = "03-Addressing/address-register.csv"
PLAYBOOK = "04-Implementation/playbook.tex"
INTERCAMPUS = "04-Implementation/inter-campus.tex"
FAULTS = "06-Troubleshooting/faults.tex"
MATRIX = "05-Verification/test-matrix.xlsx"
WORKBOOK = "01-Requirements/traceability-matrix.xlsx"

ALL_DEVICES = "All managed devices at both campuses"
CORES = "A-CORE-SW1, A-CORE-SW2; B-CORE-SW1, B-CORE-SW2"
ACCESS = "A-ACC-F1 to A-ACC-SHARED; B-ACC-F1 to B-ACC-SHARED"
FABRIC = f"{CORES}; {ACCESS}"
EDGE = "A-EDGE-R1; B-EDGE-R1"
EDGE_ISP = "A-EDGE-R1, A-ISP-R1; B-EDGE-R1, B-ISP-R1"
DHCP_SERVERS = "A-DHCP-DNS-SRV; B-DHCP-DNS-SRV"
WLAN = "A-WLC, A-AP-1, A-AP-2; B-WLC, B-AP-1, B-AP-2"
PORTAL = "A-WEB-SRV; B-WEB-SRV"
MGMT_HOSTS = "A-PC-MGMT; B-PC-MGMT"
INTERCAMPUS_DEVICES = "A-ISP-R1, B-ISP-R1; B-EDGE-R1; A-EDGE-R1"


@dataclass(frozen=True)
class Row:
    requirement_id: str
    source: str
    requirement: str
    design_mapping: str
    implementation: str
    verification_method: str
    expected_result: str
    evidence_reference: str
    status: str = "Not Run"


def design(*documents: str) -> str:
    return "; ".join(documents)


def source(identifier: str, section: str) -> str:
    return f"01-Requirements/project-requirements.tex {section} ({identifier})"


FUNCTIONAL_ROWS = [
    Row(
        "FR-01",
        source("FR-01", "§7"),
        "Configure every device with its site-prefixed hostname, local console authentication, an enable-secret placeholder, management addressing in VLAN 99, interface descriptions, a neutral login banner, and saved configuration.",
        design(NAMING, ARCH, PLAYBOOK),
        ALL_DEVICES,
        "MGMT — MGMT-001",
        "Each device shows the correct A- or B- hostname, management address, local authentication, and saved configuration.",
        "EV-MGMT-001-01.<ext>",
    ),
    Row(
        "FR-02",
        source("FR-02", "§7"),
        "Demonstrate MAC address learning, frame forwarding, and the separation of collision and broadcast domains on the access and core switches.",
        design(ARCH, LOGICAL, PLAYBOOK),
        FABRIC,
        "L2 — L2-003",
        "The MAC address table shows learned addresses in the correct VLAN and port; flooding, filtering, and forwarding match the topology.",
        "EV-L2-003-01.<ext>",
    ),
    Row(
        "FR-03",
        source("FR-03", "§7"),
        "Create and use VLANs 10 through 100 plus VLAN 998 and VLAN 999, with access ports, 802.1Q trunks, explicit allowed-VLAN lists, native VLAN 999, and a dedicated management VLAN.",
        design(ADDRESSING, LOGICAL, PLAYBOOK),
        FABRIC,
        "L2 — L2-001, L2-002",
        "Every required VLAN exists with the documented name, access ports are correct, trunks carry only their allowed VLANs, and VLAN 1 is unused for users and management.",
        "EV-L2-001-01.<ext>; EV-L2-002-01.<ext>",
    ),
    Row(
        "FR-04",
        source("FR-04", "§7"),
        "Implement inter-VLAN routing on Layer 3 SVIs on both cores of each campus and apply the inter-VLAN policy on every client SVI.",
        design(ARCH, ADDRESSING, PLAYBOOK),
        CORES,
        "L3 — L3-001, L3-005; SEC — SEC-007",
        "Permitted inter-VLAN traffic is routed and denied inter-VLAN traffic is blocked from every client VLAN.",
        "EV-L3-001-01.<ext>; EV-SEC-007-01.<ext>",
    ),
    Row(
        "FR-05",
        source("FR-05", "§7"),
        "Use redundant Layer 2 links, Rapid PVST+ where supported, HSRP-aligned root placement, and root guard on core downlinks toward access switches.",
        design(ARCH, LOGICAL, PLAYBOOK),
        FABRIC,
        "L2 — L2-004",
        "Rapid PVST+ is active, each VLAN root matches its HSRP Active router, and root guard protects the core downlinks.",
        "EV-L2-004-01.<ext>",
    ),
    Row(
        "FR-06",
        source("FR-06", "§7"),
        "Configure an LACP EtherChannel between the two cores, carry VLAN 100 on Port-Channel 1, and verify member-link failure behavior.",
        design(ARCH, LOGICAL, PLAYBOOK),
        CORES,
        "L2 — L2-005, L2-006",
        "Port-Channel 1 is an LACP trunk in use, and a member-link failure leaves the channel operational.",
        "EV-L2-005-01.<ext>; EV-L2-006-01.<ext>",
    ),
    Row(
        "FR-07",
        source("FR-07", "§7"),
        "Configure DHCPv4 service, exclusions, pools, gateway and DNS options, relay with ip helper-address, and the MGMT_AP pool with option 150 pointing at the WLC.",
        design(ARCH, ADDRESSING, PLAYBOOK),
        f"{DHCP_SERVERS}; {CORES}",
        "DHCP — DHCP-001 to DHCP-005",
        "Clients receive correct leases, relayed requests reach the server, exclusions hold, and access points discover the WLC through option 150.",
        "EV-DHCP-001-01.<ext>; EV-DHCP-005-01.<ext>",
    ),
    Row(
        "FR-08",
        source("FR-08", "§7"),
        "Implement IPv6 addressing and SLAAC on VLAN 10 and VLAN 20 at both campuses, extend the method to VLAN 30 through VLAN 60 when applied, and record DHCPv6 as limitation V5.",
        design(ARCH, ADDRESSING, PLAYBOOK),
        CORES,
        "V6 — V6-001 to V6-014",
        "Clients on VLAN 10 and VLAN 20 obtain a SLAAC address per campus; VLAN 30 through VLAN 60 remain Not Run until applied and evidenced; DHCPv6 remains limitation V5.",
        "EV-V6-002-01.<ext>; EV-V6-004-01.<ext>",
    ),
    Row(
        "FR-09",
        source("FR-09", "§7"),
        "Provide HSRP first-hop redundancy with group number equal to the VLAN ID, priority 110 and 100, preemption, virtual gateway .1, and edge return routes with floating backups.",
        design(ARCH, LOGICAL, ADDRESSING, PLAYBOOK),
        f"{CORES}; {EDGE}",
        "FHRP — FHRP-001 to FHRP-005",
        "Active and standby roles match the documented split, the virtual gateway answers, and gateway continuity survives a core or core-to-edge link failure.",
        "EV-FHRP-001-01.<ext>; EV-FHRP-003-01.<ext>",
    ),
    Row(
        "FR-10",
        source("FR-10", "§7"),
        "Address MAC flooding, VLAN hopping, DHCP spoofing and starvation, and ARP spoofing in the design rationale, including the policy-matrix and least-privilege rationale.",
        design(ARCH, NAMING),
        f"{ARCH}; {PLAYBOOK}",
        "SEC — SEC-002, SEC-007; document review",
        "The architecture records each threat with its design response, and the policy matrix shows the intended least-privilege separation.",
        "02-Architecture/network-architecture.tex",
    ),
    Row(
        "FR-11",
        source("FR-11", "§7"),
        "Apply port security, unused-port shutdown in VLAN 998, native VLAN 999, PortFast and BPDU Guard, root guard, DTP disablement, and DHCP snooping with trusted uplinks and WLC trunk.",
        design(ARCH, PLAYBOOK),
        FABRIC,
        "SEC — SEC-002",
        "Endpoint ports enforce the documented port-security policy, unused ports are shut in VLAN 998, trunks use native VLAN 999 except the WLC trunk, and DHCP snooping trusts only the documented ports.",
        "EV-SEC-002-01.<ext>",
    ),
    Row(
        "FR-12",
        source("FR-12", "§7"),
        "Document access-point and controller roles, SSID design, channel and coverage considerations, WLAN threats, and security selection using Cisco WLC 3504 and Cisco 3702i access points.",
        design(ARCH, PHYSICAL, PLAYBOOK),
        WLAN,
        "WLAN — WLAN-002",
        "The design documents the two SSIDs, their VLANs, WPA2-PSK with AES, and the WLC 3504 and 3702i roles without claiming enterprise authentication.",
        "EV-WLAN-002-01.<ext>",
    ),
    Row(
        "FR-13",
        source("FR-13", "§7"),
        "Implement Campus-Corporate on VLAN 90 and Campus-Guest on VLAN 80, verify access-point join through option 150, WLC trunk tagging, WLC web GUI access, and SSID-to-VLAN mapping.",
        design(ARCH, PHYSICAL, PLAYBOOK),
        f"{WLAN}; {ACCESS}",
        "WLAN — WLAN-001, WLAN-003 to WLAN-007",
        "Both client types associate, authenticate, receive DHCP addressing, and reach their gateway on each campus.",
        "EV-WLAN-001-01.<ext>; EV-WLAN-003-01.<ext>",
    ),
    Row(
        "FR-14",
        source("FR-14", "§7"),
        "Explain path determination, routing-table entries, longest-prefix match, next hop, administrative distance, and the interaction between primary and floating defaults and the HSRP group.",
        design(ARCH, ADDRESSING, PLAYBOOK),
        f"{CORES}; {EDGE}",
        "L3 — L3-006",
        "The routing explanation matches the configured table, and the return path is symmetric with each HSRP group.",
        "EV-L3-006-01.<ext>",
    ),
    Row(
        "FR-15",
        source("FR-15", "§7"),
        "Use IPv4 static, default, and floating static routes, transit VLAN 100 for the floating default, PAT at each campus edge, and documented time-to-live loop behavior.",
        design(ARCH, ADDRESSING, PLAYBOOK),
        f"{CORES}; {EDGE}",
        "L3 — L3-002, L3-006, L3-008, L3-009, L3-010",
        "The primary and floating defaults behave as designed, VLAN 100 carries the floating hop, PAT translates campus traffic, and the loop behavior is documented.",
        "EV-L3-006-01.<ext>; EV-L3-009-01.<ext>",
    ),
    Row(
        "FR-16",
        source("FR-16", "§7"),
        "Introduce a static or default routing fault and demonstrate isolation, correction, verification, and the eight-element report as FLT-02.",
        design(ARCH, ADDRESSING, PLAYBOOK, FAULTS),
        EDGE,
        "L3 — FLT-02; 06-Troubleshooting/faults.tex",
        "FLT-02 is reproduced, diagnosed, corrected, and recorded with all eight elements and supporting evidence.",
        "EV-FLT-02-01.<ext>",
    ),
    Row(
        "FR-17",
        source("FR-17", "§7"),
        "Provide DNS service on the campus DHCP and DNS server with A and CNAME records for portal.campus.test, www.campus.test, dns.campus.test, and www.internet.test.",
        design(ARCH, ADDRESSING, PLAYBOOK),
        DHCP_SERVERS,
        "L3 — L3-012",
        "Wired and wireless clients at both campuses resolve the documented names to the expected addresses.",
        "EV-L3-012-01.<ext>",
    ),
    Row(
        "FR-18",
        source("FR-18", "§7"),
        "Deploy the campus portal with HTTP disabled and HTTPS enabled, serving neutral Campus Network Portal text, and verify HTTPS by name and address and HTTP failure.",
        design(ARCH, ADDRESSING, PLAYBOOK),
        PORTAL,
        "L3 — L3-013; SEC — SEC-006",
        "HTTPS access succeeds by name and address, HTTP fails, and the simulated-HTTPS limitation is documented.",
        "EV-L3-013-01.<ext>; EV-SEC-006-01.<ext>",
    ),
    Row(
        "FR-19",
        source("FR-19", "§7"),
        "Simulate the external network with A-INET-SRV 198.51.100.10 behind A-ISP-R1 and configure PAT on each campus edge with a source ACL limited to the local campus supernet.",
        design(ARCH, ADDRESSING, PLAYBOOK),
        f"{EDGE_ISP}; A-INET-SRV",
        "L3 — L3-007, L3-008",
        "Campus clients reach the external test destination through PAT, translation evidence is captured, and no private campus address leaks to the simulated ISP.",
        "EV-L3-007-01.<ext>; EV-L3-008-01.<ext>",
    ),
    Row(
        "FR-20",
        source("FR-20", "§7"),
        "Define and enforce the inter-VLAN access policy matrix with identical named ACLs inbound on each client SVI on both cores, including the echo-reply permit before any deny.",
        design(ARCH, ADDRESSING, PLAYBOOK),
        CORES,
        "SEC — SEC-001, SEC-007",
        "Permitted DHCP, DNS, HTTPS, ICMP, and internet traffic succeeds; other inter-client traffic and VLAN 99 access from other VLANs are denied on each campus.",
        "EV-SEC-001-01.<ext>; EV-SEC-007-01.<ext>",
    ),
    Row(
        "FR-21",
        source("FR-21", "§7"),
        "Restrict management access to the authorized management host with ACL_VTY_MGMT and access-class on all VTY lines, SSH version 2 only, and no Telnet; keep ISP routers console-managed.",
        design(ARCH, NAMING, PLAYBOOK),
        f"{MGMT_HOSTS}; {ALL_DEVICES}",
        "MGMT — MGMT-002, MGMT-003",
        "SSH version 2 from the management host succeeds, SSH from a non-management VLAN fails, Telnet is disabled, and secrets remain placeholders.",
        "EV-MGMT-002-01.<ext>; EV-MGMT-003-01.<ext>",
    ),
    Row(
        "FR-22",
        source("FR-22", "§7"),
        "Apply V6_CLIENT_IN inbound on IPv6-enabled SVIs, permit ICMPv6 and forward-compatible DHCPv6, and deny other IPv6 traffic; record the V13 command-acceptance caveat and Campus B gap.",
        design(ARCH, ADDRESSING, PLAYBOOK),
        CORES,
        "SEC — SEC-003, SEC-004, SEC-005; V6 — V6-011 to V6-014",
        "Accepted IPv6 SVIs filter as intended; any SVI that rejects the filter is recorded as a limitation and not claimed as filtered.",
        "EV-SEC-004-01.<ext>",
    ),
    Row(
        "FR-23",
        source("FR-23", "§7"),
        "Document the single-point-of-failure register with impact, mitigation or accepted risk, and production recommendation, plus reserved expansion slots by address, port, and device name.",
        design(ARCH, ADDRESSING, PHYSICAL),
        f"{ARCH}; {ADDRESSING}",
        "FHRP — FHRP-004, FHRP-005; XC — XC-001; document review",
        "Each single point of failure is recorded with its impact, and the expansion slots show how inventory grows without renumbering.",
        "02-Architecture/network-architecture.tex",
    ),
    Row(
        "FR-24",
        source("FR-24", "§7"),
        "Implement the IPv4-only 203.0.113.8/30 inter-campus link, Campus B PAT and return routes, Campus B reachability to A-INET-SRV, and the negative and regression tests.",
        design(ARCH, ADDRESSING, INTERCAMPUS, PLAYBOOK),
        INTERCAMPUS_DEVICES,
        "XC — XC-001 to XC-008",
        "The link is up with the documented addresses, Campus B reaches A-INET-SRV through its own PAT, no private campus-to-campus or IPv6 path exists, and Campus A external reachability still passes.",
        "EV-XC-001-01.<ext>; EV-XC-005-01.<ext>",
    ),
]

MODULE_ROWS = [
    Row(
        "SRWE-01",
        source("M01 / FR-01", "§7 Module Area Coverage"),
        "Basic Device Configuration: device identity, secure local access, management addressing, interface descriptions, and saved configuration.",
        design(NAMING, ARCH, PLAYBOOK),
        ALL_DEVICES,
        "MGMT — MGMT-001",
        "Every device carries its site-prefixed hostname, management address, local authentication, and saved configuration.",
        "EV-MGMT-001-01.<ext>",
    ),
    Row(
        "SRWE-02",
        source("M02 / FR-02", "§7 Module Area Coverage"),
        "Switching Concepts: MAC learning, frame forwarding, and collision and broadcast domain separation.",
        design(ARCH, LOGICAL, PLAYBOOK),
        FABRIC,
        "L2 — L2-003",
        "The MAC address table and forwarding behavior demonstrate correct Layer 2 operation.",
        "EV-L2-003-01.<ext>",
    ),
    Row(
        "SRWE-03",
        source("M03 / FR-03", "§7 Module Area Coverage"),
        "VLANs: VLAN creation, access ports, 802.1Q trunks, native VLAN handling, allowed lists, and management VLAN separation.",
        design(ADDRESSING, LOGICAL, PLAYBOOK),
        FABRIC,
        "L2 — L2-001, L2-002",
        "Required VLANs exist, access assignments are correct, and trunks carry only their allowed VLANs.",
        "EV-L2-001-01.<ext>; EV-L2-002-01.<ext>",
    ),
    Row(
        "SRWE-04",
        source("M04 / FR-04", "§7 Module Area Coverage"),
        "Inter-VLAN Routing: SVI-based routing on both cores with the inter-VLAN policy applied on client SVIs.",
        design(ARCH, ADDRESSING, PLAYBOOK),
        CORES,
        "L3 — L3-001, L3-005",
        "Permitted inter-VLAN traffic is routed and denied traffic is blocked.",
        "EV-L3-001-01.<ext>",
    ),
    Row(
        "SRWE-05",
        source("M05 / FR-05", "§7 Module Area Coverage"),
        "STP: redundant Layer 2 links, root bridge and port roles, Rapid PVST+, HSRP-aligned roots, and root guard.",
        design(ARCH, LOGICAL, PLAYBOOK),
        FABRIC,
        "L2 — L2-004",
        "The spanning-tree topology is loop-free, root placement matches the HSRP split, and root guard is active.",
        "EV-L2-004-01.<ext>",
    ),
    Row(
        "SRWE-06",
        source("M06 / FR-06", "§7 Module Area Coverage"),
        "EtherChannel: LACP Port-Channel 1 between the cores, VLAN 100 carriage, and member-link failure behavior.",
        design(ARCH, LOGICAL, PLAYBOOK),
        CORES,
        "L2 — L2-005, L2-006",
        "The LACP channel is operational and survives a member-link failure.",
        "EV-L2-005-01.<ext>; EV-L2-006-01.<ext>",
    ),
    Row(
        "SRWE-07",
        source("M07 / FR-07", "§7 Module Area Coverage"),
        "DHCPv4: service, exclusions, pools, gateway and DNS options, relay, and the access-point management pool.",
        design(ARCH, ADDRESSING, PLAYBOOK),
        f"{DHCP_SERVERS}; {CORES}",
        "DHCP — DHCP-001 to DHCP-005",
        "Clients receive correct leases and access points discover the WLC through option 150.",
        "EV-DHCP-001-01.<ext>; EV-DHCP-005-01.<ext>",
    ),
    Row(
        "SRWE-08",
        source("M08 / FR-08", "§7 Module Area Coverage"),
        "SLAAC and DHCPv6: IPv6 addressing, SLAAC on VLAN 10 and VLAN 20, planned VLAN 30 through VLAN 60, and limitation V5.",
        design(ARCH, ADDRESSING, PLAYBOOK),
        CORES,
        "V6 — V6-001 to V6-014",
        "SLAAC succeeds on VLAN 10 and VLAN 20 per campus, planned VLANs remain Not Run, and DHCPv6 is recorded as V5.",
        "EV-V6-002-01.<ext>; EV-V6-004-01.<ext>",
    ),
    Row(
        "SRWE-09",
        source("M09 / FR-09", "§7 Module Area Coverage"),
        "FHRP: HSRP groups matching VLAN IDs, role split, virtual gateway, preemption, and gateway failover.",
        design(ARCH, LOGICAL, ADDRESSING, PLAYBOOK),
        f"{CORES}; {EDGE}",
        "FHRP — FHRP-001 to FHRP-005",
        "HSRP roles and priority match the design, the virtual gateway answers, and failover preserves gateway service.",
        "EV-FHRP-001-01.<ext>; EV-FHRP-003-01.<ext>",
    ),
    Row(
        "SRWE-10",
        source("M10 / FR-10", "§7 Module Area Coverage"),
        "LAN Security Concepts: threat rationale, policy-matrix intent, management-plane separation, and least-privilege access.",
        design(ARCH, NAMING),
        f"{ARCH}; {PLAYBOOK}",
        "SEC — SEC-002, SEC-007; document review",
        "Each LAN threat is addressed in the rationale and reflected in the policy matrix.",
        "02-Architecture/network-architecture.tex",
    ),
    Row(
        "SRWE-11",
        source("M11 / FR-11", "§7 Module Area Coverage"),
        "Switch Security: port security, unused ports, native VLAN, PortFast, BPDU Guard, root guard, DTP disablement, and DHCP snooping.",
        design(ARCH, PLAYBOOK),
        FABRIC,
        "SEC — SEC-002",
        "Supported Layer 2 hardening is configured and evidenced; unsupported features are recorded as limitations.",
        "EV-SEC-002-01.<ext>",
    ),
    Row(
        "SRWE-12",
        source("M12 / FR-12", "§7 Module Area Coverage"),
        "WLAN Concepts: controller and access-point roles, SSID design, coverage, threats, and WPA2-PSK with AES.",
        design(ARCH, PHYSICAL, PLAYBOOK),
        WLAN,
        "WLAN — WLAN-002",
        "The WLAN design documents the SSIDs, VLAN mapping, and controller and access-point roles.",
        "EV-WLAN-002-01.<ext>",
    ),
    Row(
        "SRWE-13",
        source("M13 / FR-13", "§7 Module Area Coverage"),
        "WLAN Configuration: Campus-Corporate and Campus-Guest, WLC trunk, access-point join, dynamic interfaces, and client validation.",
        design(ARCH, PHYSICAL, PLAYBOOK),
        f"{WLAN}; {ACCESS}",
        "WLAN — WLAN-001, WLAN-003 to WLAN-007",
        "Both wireless client types associate, authenticate, obtain addressing, and reach the gateway.",
        "EV-WLAN-001-01.<ext>; EV-WLAN-003-01.<ext>",
    ),
    Row(
        "SRWE-14",
        source("M14 / FR-14", "§7 Module Area Coverage"),
        "Routing Concepts: path selection, longest-prefix match, administrative distance, next hop, and symmetric return paths.",
        design(ARCH, ADDRESSING, PLAYBOOK),
        f"{CORES}; {EDGE}",
        "L3 — L3-006",
        "The routing-table explanation matches the configured primary and floating defaults.",
        "EV-L3-006-01.<ext>",
    ),
    Row(
        "SRWE-15",
        source("M15 / FR-15", "§7 Module Area Coverage"),
        "Static Routing: static, default, and floating static routes, VLAN 100 transit, PAT, and documented loop behavior.",
        design(ARCH, ADDRESSING, PLAYBOOK),
        f"{CORES}; {EDGE}",
        "L3 — L3-002, L3-006, L3-008, L3-009, L3-010",
        "Static and floating routes behave as designed and PAT provides external reachability.",
        "EV-L3-006-01.<ext>; EV-L3-009-01.<ext>",
    ),
    Row(
        "SRWE-16",
        source("M16 / FR-16", "§7 Module Area Coverage"),
        "Troubleshooting Static and Default Routes: an intentional routing fault, isolation, correction, verification, and the FLT-02 report.",
        design(ARCH, ADDRESSING, PLAYBOOK, FAULTS),
        EDGE,
        "L3 — FLT-02; 06-Troubleshooting/faults.tex",
        "FLT-02 is reproduced, isolated, corrected, and documented with evidence.",
        "EV-FLT-02-01.<ext>",
    ),
]

NON_FUNCTIONAL_ROWS = [
    Row(
        "NFR-01",
        source("NFR-01", "§8"),
        "Availability: a single core failure affects only that core's five active VLANs, and a core-to-edge link failure recovers through the floating default and matching return route.",
        design(ARCH, LOGICAL, ADDRESSING),
        f"{CORES}; {EDGE}",
        "FHRP — FHRP-004, FHRP-005; L3 — L3-010, L3-011; XC — XC-008",
        "Failover tests show only the documented VLANs affected and external reachability restored through the floating path.",
        "EV-FHRP-004-01.<ext>; EV-L3-010-01.<ext>",
    ),
    Row(
        "NFR-02",
        source("NFR-02", "§8"),
        "Capacity: every routed client VLAN uses a /24, the .21 to .254 DHCP range provides 234 leases, and the access-point pool provides 20 addresses.",
        design(ADDRESSING, REGISTER),
        f"{DHCP_SERVERS}; {CORES}",
        "DHCP — DHCP-003, DHCP-005; L3 — L3-003",
        "The address plan and DHCP pools match the documented capacity without overlap.",
        "EV-DHCP-003-01.<ext>; EV-L3-003-01.<ext>",
    ),
    Row(
        "NFR-03",
        source("NFR-03", "§8"),
        "Scalability: VLAN IDs stay inside the HSRP version 1 range, new sites and VLANs follow the naming and addressing convention, and expansion fits the reserved slots.",
        design(ADDRESSING, NAMING, PHYSICAL),
        f"{ARCH}; {ADDRESSING}",
        "L3 — L3-003; document review",
        "The expansion-slot register shows additional inventory added without renumbering existing VLANs, subnets, or devices.",
        "03-Addressing/addressing.tex",
    ),
    Row(
        "NFR-04",
        source("NFR-04", "§8"),
        "Performance: the design states functional reachability, not a throughput or latency guarantee, because Packet Tracer does not model line-rate forwarding.",
        design(ARCH, SCOPE),
        f"{ARCH}; 07-Documentation/final-report.tex",
        "L3 — L3-007; document review",
        "No throughput or latency service level is claimed, and the external reachability test remains functional.",
        "07-Documentation/final-report.tex",
    ),
    Row(
        "NFR-05",
        source("NFR-05", "§8"),
        "Manageability: all managed devices are reachable in VLAN 99, use the site-prefix grammar, allow SSH version 2 from the management host only, and keep exportable saved configuration.",
        design(NAMING, ARCH, PLAYBOOK),
        f"{ALL_DEVICES}; {MGMT_HOSTS}",
        "MGMT — MGMT-001 to MGMT-003",
        "Management reachability and SSH source restriction succeed, and configuration is saved and exportable.",
        "EV-MGMT-002-01.<ext>; EV-MGMT-003-01.<ext>",
    ),
    Row(
        "NFR-06",
        source("NFR-06", "§8"),
        "Security: client VLANs are separated by the policy matrix, Layer 2 hardening is applied where supported, management access is restricted, and IPv6 filtering mirrors the IPv4 intent.",
        design(ARCH, ADDRESSING, PLAYBOOK),
        FABRIC,
        "SEC — SEC-001 to SEC-007",
        "Policy permits and denies, Layer 2 hardening, management restriction, and IPv6 parity or limitation are evidenced.",
        "EV-SEC-007-01.<ext>",
    ),
    Row(
        "NFR-07",
        source("NFR-07", "§8"),
        "Portability and compatibility: the design is reproducible in Cisco Packet Tracer 9.0.1.0858 with the recorded models, and each limitation records its fallback.",
        design(ARCH, PLAYBOOK, PHYSICAL),
        ALL_DEVICES,
        "V6 — V6-001 to V6-014; SEC — SEC-003 to SEC-005; document review",
        "The recorded models and Packet Tracer version match the build, and each limitation states its fallback.",
        "05-Verification/CPT_VERSION.txt",
    ),
    Row(
        "NFR-08",
        source("NFR-08", "§8"),
        "Traceability: every functional requirement maps to this matrix, at least one test area, and an evidence file, and every acceptance criterion is checkable.",
        design(WORKBOOK, MATRIX, "05-Verification/evidence/"),
        "Class A Network Team",
        "Document review — RTM, test matrix, and evidence pack",
        "Every FR row has a design mapping, implementation owner, test area, expected result, and evidence reference.",
        "01-Requirements/traceability-matrix.xlsx",
    ),
    Row(
        "NFR-09",
        source("NFR-09", "§8"),
        "Documentation quality: canonical documents are English LaTeX with ISO 8601 dates, Design Baseline v1.4, Implementation Revision r8, Report Edition 1.0, and no unfinished-work markers.",
        design(
            SCOPE,
            "01-Requirements/project-requirements.tex",
            "07-Documentation/final-report.tex",
        ),
        "Class A Network Team",
        "Document review — check_project.py --all and --doc",
        "All canonical documents carry the required labels and pass the sentinel and forbidden-name checks.",
        "tools/check_project.py",
    ),
    Row(
        "NFR-10",
        source("NFR-10", "§8"),
        "Demonstrability: normal operation, one redundant-path failure, one policy denial, one wireless association, and one fault recovery are demonstrable within the defense window.",
        design(ARCH, LOGICAL, FAULTS),
        f"{FABRIC}; {WLAN}",
        "FHRP — FHRP-003; SEC — SEC-007; WLAN — WLAN-001; FLT-02",
        "Each demonstration is repeatable from a recorded initial condition and supported by an evidence file.",
        "05-Verification/evidence/",
    ),
]

INTERCAMPUS_ROWS = [
    Row(
        "XC-001",
        source("XC-001", "§14"),
        "Inter-campus link 203.0.113.8/30 is up with A-ISP-R1 G0/2 at .9 and B-ISP-R1 G0/1 at .10.",
        design(INTERCAMPUS, ADDRESSING),
        "A-ISP-R1, B-ISP-R1",
        "XC — XC-001",
        "Both link endpoints are up, addressed as documented, and reach each other over IPv4.",
        "EV-XC-001-01.<ext>",
    ),
    Row(
        "XC-002",
        source("XC-002", "§14"),
        "A-ISP-R1 carries the return route 203.0.113.4/30 via 203.0.113.10.",
        design(INTERCAMPUS, ADDRESSING),
        "A-ISP-R1",
        "XC — XC-002",
        "The return route is present and used for Campus B PAT replies.",
        "EV-XC-002-01.<ext>",
    ),
    Row(
        "XC-003",
        source("XC-003", "§14"),
        "B-ISP-R1 carries the route to 198.51.100.0/24 via 203.0.113.9.",
        design(INTERCAMPUS, ADDRESSING),
        "B-ISP-R1",
        "XC — XC-003",
        "The route to the external test subnet is present with the documented next hop.",
        "EV-XC-003-01.<ext>",
    ),
    Row(
        "XC-004",
        source("XC-004", "§14"),
        "B-EDGE-R1 uses the default route via 203.0.113.5 and PAT translates 10.31.0.0/16 to 203.0.113.6.",
        design(INTERCAMPUS, ADDRESSING),
        "B-EDGE-R1",
        "XC — XC-004",
        "The default route and PAT translation for Campus B are present and evidenced.",
        "EV-XC-004-01.<ext>",
    ),
    Row(
        "XC-005",
        source("XC-005", "§14"),
        "A Campus B client reaches A-INET-SRV 198.51.100.10 through its own PAT and the inter-campus link.",
        design(INTERCAMPUS, ADDRESSING),
        f"{INTERCAMPUS_DEVICES}; A-INET-SRV",
        "XC — XC-005",
        "The Campus B client receives replies from 198.51.100.10 and translation evidence is captured.",
        "EV-XC-005-01.<ext>",
    ),
    Row(
        "XC-006",
        source("XC-006", "§14"),
        "No private 10.30.0.0/16 or 10.31.0.0/16 reachability exists between the campuses; the negative test is expected to fail.",
        design(INTERCAMPUS, ARCH),
        "A-ISP-R1, B-ISP-R1",
        "XC — XC-006",
        "Private campus-to-campus traffic does not cross the link, and the negative result is recorded.",
        "EV-XC-006-01.<ext>",
    ),
    Row(
        "XC-007",
        source("XC-007", "§14"),
        "No IPv6 address, SLAAC, or route exists on the inter-campus link; the negative test is expected to fail.",
        design(INTERCAMPUS, ADDRESSING),
        "A-ISP-R1, B-ISP-R1",
        "XC — XC-007",
        "IPv6 traffic does not cross the link, and the negative result is recorded.",
        "EV-XC-007-01.<ext>",
    ),
    Row(
        "XC-008",
        source("XC-008", "§14"),
        "Campus A external reachability still passes after the inter-campus link is added.",
        design(INTERCAMPUS, ADDRESSING),
        "A-EDGE-R1, A-ISP-R1",
        "XC — XC-008",
        "A Campus A client still reaches A-INET-SRV through PAT with no regression.",
        "EV-XC-008-01.<ext>",
    ),
]

ROWS = [*FUNCTIONAL_ROWS, *MODULE_ROWS, *NON_FUNCTIONAL_ROWS, *INTERCAMPUS_ROWS]


def normalise_archive(path: Path) -> None:
    """Rewrite the xlsx zip with fixed timestamps so regeneration is byte-stable."""
    with zipfile.ZipFile(path) as source:
        entries = [
            (info.filename, source.read(info.filename)) for info in source.infolist()
        ]
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as target:
        for name, data in entries:
            if name == "docProps/core.xml":
                data = re.sub(
                    rb"<dcterms:modified[^>]*>[^<]*</dcterms:modified>",
                    b'<dcterms:modified xsi:type="dcterms:W3CDTF">'
                    b"2026-11-28T00:00:00Z</dcterms:modified>",
                    data,
                )
            info = zipfile.ZipInfo(name, date_time=(2026, 11, 28, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o600 << 16
            target.writestr(info, data)


def build_traceability(path: Path = TRACEABILITY_PATH) -> None:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = SHEET_NAME

    sheet.append(HEADERS)
    for row in ROWS:
        sheet.append(
            [
                row.requirement_id,
                row.source,
                row.requirement,
                row.design_mapping,
                row.implementation,
                row.verification_method,
                row.expected_result,
                row.evidence_reference,
                row.status,
            ]
        )

    header_fill = PatternFill("solid", fgColor=HEADER_FILL)
    header_font = Font(bold=True, color=HEADER_FONT)
    thin = Side(style="thin", color=BORDER_COLOR)
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    for cell in sheet[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(
            horizontal="center", vertical="center", wrap_text=True
        )
        cell.border = border

    for row in sheet.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(vertical="top", wrap_text=True)
            cell.border = border

    for column, width in COLUMN_WIDTHS.items():
        sheet.column_dimensions[column].width = width

    sheet.row_dimensions[1].height = 30
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = f"A1:{get_column_letter(len(HEADERS))}{sheet.max_row}"

    workbook.properties.creator = "Class A Network Team"
    workbook.properties.lastModifiedBy = "Class A Network Team"
    workbook.properties.title = (
        "Requirements Traceability Matrix — SRWE Class A Campus Network"
    )
    workbook.properties.subject = "Design Baseline v1.4 / Implementation Revision r8"
    workbook.properties.created = FIXED_TIMESTAMP
    workbook.properties.modified = FIXED_TIMESTAMP

    path.parent.mkdir(parents=True, exist_ok=True)
    workbook.save(path)
    normalise_archive(path)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument(
        "--traceability",
        action="store_true",
        help="generate the requirements traceability matrix",
    )
    group.add_argument(
        "--tests",
        action="store_true",
        help="generate the verification test matrix (not implemented yet)",
    )
    group.add_argument(
        "--all",
        action="store_true",
        help="generate every matrix that is implemented",
    )
    args = parser.parse_args(argv)

    if args.traceability or args.all:
        build_traceability()
        print(f"wrote {TRACEABILITY_PATH.relative_to(ROOT)}")
    if args.tests or args.all:
        print(
            "test matrix generation is Task 18; "
            f"{TEST_MATRIX_PATH.relative_to(ROOT)} was not modified"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
