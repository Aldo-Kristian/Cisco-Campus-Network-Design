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
TEST_SHEET_NAME = "Test Matrix"
TEST_HEADERS = [
    "Test ID",
    "Campus",
    "Area",
    "Requirement",
    "Test Description",
    "Command / Action",
    "Expected Result",
    "Actual Result",
    "Status",
    "Evidence File",
    "Tester",
    "Test Date",
    "Notes",
]
TEST_COLUMN_WIDTHS = {
    "A": 12,
    "B": 9,
    "C": 9,
    "D": 26,
    "E": 46,
    "F": 46,
    "G": 60,
    "H": 26,
    "I": 10,
    "J": 22,
    "K": 14,
    "L": 12,
    "M": 44,
}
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


@dataclass(frozen=True)
class TestRow:
    test_id: str
    campus: str
    area: str
    requirement: str
    description: str
    command: str
    expected: str
    notes: str = ""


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

TEST_ROWS = [
    TestRow(
        "L2-001",
        "Both",
        "L2",
        "FR-03; SRWE-03",
        "Verify VLAN creation and naming on every switch.",
        "show vlan brief on every switch.",
        "VLANs 10 to 90, 99, 998, and 999 exist with the documented names; each access switch carries only its permitted VLANs; VLAN 1 is not used for user or management traffic.",
        "Covers the VLAN creation check in the architecture verification plan.",
    ),
    TestRow(
        "L2-002",
        "Both",
        "L2",
        "FR-03; SRWE-03",
        "Verify 802.1Q trunks to both cores.",
        "show interfaces trunk on access and core switches.",
        "Every access switch has two trunk uplinks, one per core; switch-to-switch trunks use native VLAN 999 and an identical explicit allowed-VLAN list at both ends; the WLC trunk uses native VLAN 99; no dynamic trunk negotiation is active.",
        "",
    ),
    TestRow(
        "L2-003",
        "Both",
        "L2",
        "FR-02; SRWE-02",
        "Verify MAC learning and same-VLAN forwarding.",
        "show mac address-table; ping between hosts in the same VLAN.",
        "Addresses are learned in the correct VLAN and port; same-VLAN traffic is forwarded and different-VLAN traffic is not flooded across the boundary.",
        "",
    ),
    TestRow(
        "L2-004",
        "Both",
        "L2",
        "FR-05; SRWE-05",
        "Verify Rapid PVST+ and HSRP-aligned root placement.",
        "show spanning-tree vlan <id> on cores and access switches.",
        "Rapid PVST+ is active; A-CORE-SW1 is root for VLAN 10, 30, 50, 70, 90 and A-CORE-SW2 for VLAN 20, 40, 60, 80, 99; Campus B mirrors the split; access switches are non-root; one uplink per VLAN is alternate or blocking.",
        "Root placement follows the logical topology.",
    ),
    TestRow(
        "L2-005",
        "Both",
        "L2",
        "FR-06; SRWE-06",
        "Verify the LACP EtherChannel between the cores.",
        "show etherchannel summary; show interfaces port-channel 1.",
        "Port-Channel 1 is in use (SU) with G0/1 and G0/2 bundled (P) using LACP and carries VLAN 100.",
        "",
    ),
    TestRow(
        "L2-006",
        "Both",
        "L2",
        "FR-06; SRWE-06",
        "Verify EtherChannel member-link failure.",
        "Shut A-CORE-SW1 G0/1 during a continuous ping across the channel, then restore the link.",
        "Port-Channel 1 stays up on the remaining member without sustained loss, and both members re-bundle after restore.",
        "",
    ),
    TestRow(
        "L2-007",
        "Both",
        "L2",
        "FR-05; SRWE-05",
        "Verify access uplink failure recovery.",
        "Shut A-CORE-SW1 F0/1, the A-ACC-F1 uplink, during a continuous ping from A-PC-F1; compare show spanning-tree before and after.",
        "Spanning tree reconverges through the other uplink and connectivity resumes.",
        "",
    ),
    TestRow(
        "L3-001",
        "Both",
        "L3",
        "FR-04; SRWE-04",
        "Verify authorized inter-VLAN routing.",
        "Ping between permitted VLANs; show ip route.",
        "Traffic allowed by the policy matrix is routed; denied inter-VLAN traffic is blocked from every client VLAN.",
        "",
    ),
    TestRow(
        "L3-002",
        "Both",
        "L3",
        "FR-15; SRWE-15",
        "Verify external routing and the primary path.",
        "show ip route on the cores and A-EDGE-R1; ping and traceroute to A-ISP-R1.",
        "The cores have a default route toward A-EDGE-R1; A-EDGE-R1 has the default via 203.0.113.1 and the per-VLAN return routes; the external test destination is reachable and the return path is symmetric.",
        "",
    ),
    TestRow(
        "L3-003",
        "Both",
        "L3",
        "FR-03; NFR-02; SRWE-03",
        "Verify VLAN subnet allocation.",
        "Inspect SVI and client addressing in every user VLAN.",
        "Every user VLAN uses its assigned /24; no subnet appears on two user VLANs; VLAN 100 uses 10.30.100.8/30 or 10.31.100.8/30.",
        "",
    ),
    TestRow(
        "L3-004",
        "Both",
        "L3",
        "FR-04; SRWE-04",
        "Verify core SVI addresses.",
        "show ip interface brief on both cores.",
        "The first core uses .2 and the second core uses .3 in every routed user VLAN; VLAN 100 uses the .9/.10 transit exception.",
        "",
    ),
    TestRow(
        "L3-005",
        "Both",
        "L3",
        "FR-04; SRWE-04",
        "Verify inter-VLAN connectivity on both cores.",
        "Ping between authorized VLANs on each campus.",
        "Authorized traffic succeeds through either core and denied traffic stays blocked.",
        "",
    ),
    TestRow(
        "L3-006",
        "Both",
        "L3",
        "FR-15; SRWE-15",
        "Verify static and default routes.",
        "show ip route on the cores and the edge router.",
        "The required static and default routes exist with reachable next hops: the primary default is at AD 1 and the floating default is at AD 10.",
        "",
    ),
    TestRow(
        "L3-007",
        "Both",
        "L3",
        "FR-19; SRWE-15",
        "Verify the external test destination through PAT.",
        "Ping and browse https://198.51.100.10 from a campus client.",
        "A-INET-SRV 198.51.100.10 replies and the Simulated Internet page loads through the campus PAT path.",
        "",
    ),
    TestRow(
        "L3-008",
        "Both",
        "L3",
        "FR-15; FR-19; SRWE-15",
        "Verify PAT translations.",
        "show ip nat translations on the edge router during an external ping.",
        "Inside-local campus addresses translate to 203.0.113.2 at Campus A or 203.0.113.6 at Campus B while the external destination is reached.",
        "",
    ),
    TestRow(
        "L3-009",
        "Both",
        "L3",
        "FR-06; FR-15; SRWE-15",
        "Verify VLAN 100 transit.",
        "show interfaces trunk on Port-Channel 1; show ip route on the cores.",
        "VLAN 100 is carried only on Port-Channel 1; the core-to-edge links are routed /30 transit links, not VLAN 100 trunks; the core VLAN 100 addresses are reachable over Port-Channel 1.",
        "",
    ),
    TestRow(
        "L3-010",
        "Both",
        "L3",
        "FR-15; SRWE-15",
        "Verify the floating static route on a core-to-edge failure.",
        "Shut A-CORE-SW1 F0/24; show ip route; ping the external destination; restore the link.",
        "The default route on A-CORE-SW1 moves to the floating static through the peer core, reachability recovers, and the primary route returns after restore.",
        "",
    ),
    TestRow(
        "L3-011",
        "Both",
        "L3",
        "FR-09; FR-15; SRWE-09",
        "Verify the edge return-path failover.",
        "Shut A-CORE-SW1 F0/24 during a continuous ping from VLAN 10 to 198.51.100.10; show ip route on A-EDGE-R1; restore the link.",
        "The return route moves to the distance-5 backup via 10.30.100.5, connectivity resumes, and the primary route returns after restore.",
        "",
    ),
    TestRow(
        "L3-012",
        "Both",
        "L3",
        "FR-17",
        "Verify DNS resolution.",
        "nslookup portal.campus.test, nslookup www.campus.test, and nslookup www.internet.test from a wired and a wireless client.",
        "The configured portal FQDN resolves to 10.30.70.12; its www alias resolves to the same address through the CNAME to the portal name; www.internet.test resolves to 198.51.100.10.",
        "The canonical command uses the campus.test name; if the build retains a legacy cosmetic label, substitute the configured portal FQDN and map it in non-public notes. The expected address is unchanged.",
    ),
    TestRow(
        "L3-013",
        "Both",
        "L3",
        "FR-18",
        "Verify the HTTPS portal by name and address.",
        "Browse https://portal.campus.test, https://10.30.70.12 or https://10.31.70.12, and http://portal.campus.test.",
        "HTTPS loads the Campus Network Portal page and HTTP fails because the service is HTTPS-only.",
        "The canonical command uses the campus.test name; if the build retains a legacy cosmetic label, substitute the configured portal FQDN and map it in non-public notes. The expected address is unchanged.",
    ),
    TestRow(
        "DHCP-001",
        "Both",
        "DHCP",
        "FR-07; SRWE-07",
        "Verify client leases in each DHCP VLAN.",
        "ipconfig /all on a client in each client VLAN; show ip dhcp binding.",
        "Each client receives an address in its own subnet, the .1 gateway, and the campus DNS server; the binding appears on the server.",
        "",
    ),
    TestRow(
        "DHCP-002",
        "Both",
        "DHCP",
        "FR-07; NFR-02",
        "Verify DHCP exclusions and the access-point pool range.",
        "show ip dhcp binding; show running-config | include excluded.",
        "No reserved or infrastructure address is leased, and the access-point pool leases only .100 to .119.",
        "",
    ),
    TestRow(
        "DHCP-003",
        "Both",
        "DHCP",
        "FR-07",
        "Verify DHCP options.",
        "ipconfig /all; show ip dhcp pool.",
        "Every user-VLAN lease carries the campus DNS server and the correct mask and gateway; the access-point pool does not require a DNS option.",
        "",
    ),
    TestRow(
        "DHCP-004",
        "Both",
        "DHCP",
        "FR-07",
        "Verify DHCP relay.",
        "show running-config interface vlan <id>; renew a lease on a remote-VLAN client.",
        "Each client SVI has an ip helper-address pointing at the campus DHCP server, and the remote client obtains a lease.",
        "",
    ),
    TestRow(
        "DHCP-005",
        "Both",
        "DHCP",
        "FR-07; FR-13; NFR-02",
        "Verify the access-point management pool.",
        "show ip dhcp binding; show running-config | section dhcp pool.",
        "An access point leases .100 to .119 and receives option 150 with the controller address.",
        "",
    ),
    TestRow(
        "V6-001",
        "Both",
        "V6",
        "FR-08; SRWE-08",
        "Verify IPv6 interface configuration.",
        "show ipv6 interface brief on both cores.",
        "The ::1 and ::2 addresses appear on the designated SVIs with the documented /64 prefixes.",
        "",
    ),
    TestRow(
        "V6-002",
        "Both",
        "V6",
        "FR-08; SRWE-08",
        "Verify SLAAC on VLAN 10.",
        "ipconfig /all on a VLAN 10 client; show ipv6 interface vlan 10 on the designated core.",
        "The client forms an address in 2001:DB8:3000:10::/64 or 2001:DB8:3001:10::/64 and reaches the gateway.",
        "",
    ),
    TestRow(
        "V6-003",
        "Both",
        "V6",
        "FR-08",
        "Verify the VLAN 10 Router Advertisement.",
        "ipconfig /all; show ipv6 neighbors.",
        "The client learns the prefix and one valid default router from the designated core.",
        "",
    ),
    TestRow(
        "V6-004",
        "Both",
        "V6",
        "FR-08; SRWE-08",
        "Verify SLAAC on VLAN 20.",
        "ipconfig /all on a VLAN 20 client; show ipv6 interface vlan 20 on the designated core.",
        "The client forms an address in 2001:DB8:3000:20::/64 or 2001:DB8:3001:20::/64 and reaches the gateway.",
        "",
    ),
    TestRow(
        "V6-005",
        "Both",
        "V6",
        "FR-08",
        "Record the DHCPv6 limitation.",
        "ipv6 dhcp ? in global configuration mode and ipv6 nd ? in interface configuration mode on A-CORE-SW2.",
        "The command help is captured; DHCPv6 pools and managed-configuration flags are unavailable or rejected, and limitation V5 remains recorded.",
        "Limitation V5.",
    ),
    TestRow(
        "V6-006",
        "Both",
        "V6",
        "FR-08",
        "Verify IPv6 gateway connectivity.",
        "Ping the IPv6 gateway from a dual-stack client.",
        "The client reaches its IPv6 gateway on VLAN 10 and VLAN 20.",
        "",
    ),
    TestRow(
        "V6-007",
        "Both",
        "V6",
        "FR-08",
        "Verify the IPv6 routing table.",
        "show ipv6 route on both cores.",
        "The VLAN 10 and VLAN 20 prefixes are present with the documented next hops.",
        "",
    ),
    TestRow(
        "V6-008",
        "Both",
        "V6",
        "FR-08",
        "Verify IPv6 inter-VLAN connectivity.",
        "Ping and tracert -6 between authorized IPv6 segments.",
        "Authorized IPv6 traffic reaches its destination.",
        "",
    ),
    TestRow(
        "V6-009",
        "Both",
        "V6",
        "FR-08",
        "Verify one Router Advertisement source per VLAN.",
        "show ipv6 interface vlan <id> on both cores; ipconfig /all on clients.",
        "Only the designated core advertises on each IPv6 VLAN, and the client lists one default router.",
        "",
    ),
    TestRow(
        "V6-010",
        "Both",
        "V6",
        "FR-08",
        "Verify the SDM template for IPv6.",
        "show sdm prefer on both cores.",
        "show sdm prefer reports dual-ipv4-and-ipv6 default on both cores. If Packet Tracer cannot expose the template, record the observed output and set Limitation; never set Verified.",
        "If the template is not observable, this row is a Limitation, not a pass.",
    ),
    TestRow(
        "V6-011",
        "Both",
        "V6",
        "FR-08",
        "Verify SLAAC on VLAN 30 when applied.",
        "ipconfig /all on a VLAN 30 client; show ipv6 interface vlan 30 on the designated core.",
        "The client forms an address in its own /64 and reaches the designated core.",
        "Planned scope; remains Not Run until applied.",
    ),
    TestRow(
        "V6-012",
        "Both",
        "V6",
        "FR-08",
        "Verify SLAAC on VLAN 40 when applied.",
        "ipconfig /all on a VLAN 40 client; show ipv6 interface vlan 40 on the designated core.",
        "The client forms an address in its own /64 and reaches the designated core.",
        "Planned scope; remains Not Run until applied.",
    ),
    TestRow(
        "V6-013",
        "Both",
        "V6",
        "FR-08",
        "Verify SLAAC on VLAN 50 when applied.",
        "ipconfig /all on a VLAN 50 client; show ipv6 interface vlan 50 on the designated core.",
        "The client forms an address in its own /64 and reaches the designated core.",
        "Planned scope; remains Not Run until applied.",
    ),
    TestRow(
        "V6-014",
        "Both",
        "V6",
        "FR-08",
        "Verify SLAAC on VLAN 60 when applied.",
        "ipconfig /all on a VLAN 60 client; show ipv6 interface vlan 60 on the designated core.",
        "The client forms an address in its own /64 and reaches the designated core.",
        "Planned scope; remains Not Run until applied.",
    ),
    TestRow(
        "FHRP-001",
        "Both",
        "FHRP",
        "FR-09; SRWE-09",
        "Verify HSRP roles and priority.",
        "show standby brief on both cores.",
        "The group number equals the VLAN ID; the first core is Active with priority 110 for VLAN 10, 30, 50, 70, 90 and Standby for VLAN 20, 40, 60, 80, 99; the second core is the reverse; preemption is enabled.",
        "",
    ),
    TestRow(
        "FHRP-002",
        "Both",
        "FHRP",
        "FR-09",
        "Verify the HSRP virtual gateway.",
        "show standby brief; ipconfig /all on clients.",
        "The virtual address .1 responds on every routed user VLAN and clients use it as the default gateway; VLAN 100 has no virtual address.",
        "",
    ),
    TestRow(
        "FHRP-003",
        "Both",
        "FHRP",
        "FR-09",
        "Verify gateway failover from a client.",
        "Run a continuous ping to another VLAN while shutting the active core SVI, then restore it.",
        "The client keeps gateway reachability through the standby core, and preemption restores the original role.",
        "",
    ),
    TestRow(
        "FHRP-004",
        "Both",
        "FHRP",
        "FR-09; NFR-01",
        "Verify failure of the first core.",
        "Power off or shut down A-CORE-SW1 during continuous pings from VLAN 10 and VLAN 50.",
        "A-CORE-SW2 becomes Active for VLAN 10, 30, 50, 70, 90; gateway, DHCP relay, and external reachability continue; the spanning-tree root moves; the first core preempts after recovery.",
        "IPv6 on VLAN 10 loses its router while the first core is down.",
    ),
    TestRow(
        "FHRP-005",
        "Both",
        "FHRP",
        "FR-09; NFR-01",
        "Verify failure of the second core.",
        "Power off or shut down A-CORE-SW2 during continuous pings from VLAN 20 and VLAN 60.",
        "A-CORE-SW1 becomes Active for VLAN 20, 40, 60, 80, 99; gateway and external reachability continue; the second core preempts after recovery.",
        "IPv6 on VLAN 20 loses its router while the second core is down.",
    ),
    TestRow(
        "SEC-001",
        "Both",
        "SEC",
        "FR-20; SRWE-10",
        "Verify guest isolation.",
        "From A-LAP-GUEST ping hosts in VLAN 10, 50, 70, and 99 and an external destination.",
        "Access to internal networks is denied; permitted external and service traffic succeeds where the topology supports it.",
        "",
    ),
    TestRow(
        "SEC-002",
        "Both",
        "SEC",
        "FR-11; SRWE-11",
        "Verify Layer 2 hardening.",
        "show port-security interface; show interfaces status; violation test; show ip dhcp snooping.",
        "Port security is active on endpoint ports; unused ports are shut in VLAN 998; switch-to-switch trunks use native VLAN 999 while the A-ACC-SHARED WLC trunk uses native VLAN 99; a violation produces the configured action; DHCP snooping trusts only the documented uplinks.",
        "Record unsupported features as limitations.",
    ),
    TestRow(
        "SEC-003",
        "A",
        "SEC",
        "FR-22",
        "Verify IPv6 filtering where configured.",
        "Inspect the IPv6 ACL and counters, or send a denied IPv6 test packet.",
        "Restricted IPv6 traffic is denied where V6_CLIENT_IN is accepted; an SVI that rejects the filter is recorded as a limitation and is not claimed as filtered.",
        "",
    ),
    TestRow(
        "SEC-004",
        "A",
        "SEC",
        "FR-22",
        "Verify IPv6 ACL parity on VLAN 10 and VLAN 20.",
        "show ipv6 access-list; show running-config interface vlan 10 and interface vlan 20 on both cores; ICMPv6 and denied IPv6 test.",
        "V6_CLIENT_IN is applied inbound on VLAN 10 and VLAN 20 on both A cores; ICMPv6 and forwarded DHCPv6 pass; other IPv6 traffic is denied.",
        "",
    ),
    TestRow(
        "SEC-005",
        "A",
        "SEC",
        "FR-22",
        "Verify IPv6 ACL parity on VLAN 30 to VLAN 60 when applied.",
        "show ipv6 access-list; inspect interfaces vlan 30 to vlan 60 on both cores; ICMPv6 and non-ICMP test per client.",
        "V6_CLIENT_IN is applied inbound on VLAN 30 to VLAN 60 on both A cores; ICMPv6 passes and other IPv6 is denied, or the rejection is recorded as a limitation.",
        "Planned scope.",
    ),
    TestRow(
        "SEC-006",
        "Both",
        "SEC",
        "FR-18",
        "Verify the HTTPS-only policy.",
        "Browse http://portal.campus.test and https://portal.campus.test.",
        "HTTP fails and HTTPS succeeds.",
        "",
    ),
    TestRow(
        "SEC-007",
        "Both",
        "SEC",
        "FR-20; NFR-06",
        "Verify the inter-VLAN policy matrix.",
        "Test each permitted and denied pair from the policy matrix on both cores.",
        "Every permitted pair succeeds and every denied pair fails identically on both cores.",
        "",
    ),
    TestRow(
        "WLAN-001",
        "Both",
        "WLAN",
        "FR-13; SRWE-13",
        "Verify WLAN association and addressing.",
        "Associate A-LAP-CORP and A-LAP-GUEST; ipconfig /all on each.",
        "Campus-Corporate associates on VLAN 90 and Campus-Guest on VLAN 80; each client receives an address in its own subnet with the .1 gateway on the secured WPA2-PSK (AES) SSID.",
        "If the build retains legacy cosmetic SSID or controller names, test the label actually configured and map it to Campus-Corporate/Campus-Guest in non-public notes; the VLAN and address expectations are unchanged.",
    ),
    TestRow(
        "WLAN-002",
        "Both",
        "WLAN",
        "FR-12; SRWE-12",
        "Verify access-point placement and management.",
        "show interfaces status and show vlan brief on A-ACC-SHARED.",
        "A-AP-1 is on F0/5 and A-AP-2 on F0/6, both up in VLAN 99 and reachable; no access-point ports are configured on the faculty access switches.",
        "",
    ),
    TestRow(
        "WLAN-003",
        "Both",
        "WLAN",
        "FR-13",
        "Verify access-point join and WLC trunk tagging.",
        "WLC GUI Wireless > Access Points; show interfaces trunk on A-ACC-SHARED F0/2.",
        "The access points are joined in the default group; F0/2 is a trunk with native VLAN 99 carrying VLANs 80, 90, and 99; DHCP offers reach both laptops.",
        "",
    ),
    TestRow(
        "WLAN-004",
        "Both",
        "WLAN",
        "FR-13",
        "Verify controller management access.",
        "Browse https://10.30.99.20 from A-PC-MGMT and from A-PC-ADMIN.",
        "The GUI opens and the login succeeds from A-PC-MGMT; access from A-PC-ADMIN is blocked by ACL_ADMIN_IN by design.",
        "",
    ),
    TestRow(
        "WLAN-005",
        "Both",
        "WLAN",
        "FR-07; FR-13",
        "Verify access-point join through DHCP option 150.",
        "show running-config | section dhcp pool and show ip dhcp binding on the core; WLC GUI Wireless > Access Points.",
        "The management pool advertises only option 150 with the controller address; the access points lease .100 to .119 and register without a manual controller address.",
        "",
    ),
    TestRow(
        "WLAN-006",
        "Both",
        "WLAN",
        "FR-13",
        "Verify wireless client DHCP and addressing.",
        "Associate A-LAP-CORP and A-LAP-GUEST; ipconfig /all on each.",
        "The corporate laptop receives a VLAN 90 address at .21 or above and the guest laptop a VLAN 80 address at .21 or above, each with gateway .1.",
        "",
    ),
    TestRow(
        "WLAN-007",
        "Both",
        "WLAN",
        "FR-13",
        "Verify controller dynamic interfaces and WLAN settings.",
        "WLC GUI Controller > Interfaces; WLANs.",
        "corp-int answers in VLAN 90 and guest-int in VLAN 80 with the campus DHCP server; the two WLANs use WPA2-PSK (AES) in AP group default.",
        "",
    ),
    TestRow(
        "MGMT-001",
        "Both",
        "MGMT",
        "FR-01; SRWE-01",
        "Verify basic device identity and configuration.",
        "show running-config | include hostname; show ip interface brief; inspect the local authentication and banner settings on every device.",
        "Every device shows its site-prefixed hostname, a VLAN 99 management address, local authentication with an enable-secret placeholder, interface descriptions, a neutral login banner, and saved configuration.",
        "No secret value is recorded.",
    ),
    TestRow(
        "MGMT-002",
        "Both",
        "MGMT",
        "FR-21; NFR-05",
        "Verify management reachability on VLAN 99.",
        "Ping the VLAN 99 addresses from A-PC-MGMT; attempt management access from a non-management VLAN.",
        "Cores, access switches, and the controller are reachable on VLAN 99; unauthorized segments cannot manage devices.",
        "",
    ),
    TestRow(
        "MGMT-003",
        "Both",
        "MGMT",
        "FR-21; NFR-05",
        "Verify SSH source restriction.",
        "SSH from A-PC-MGMT to a core; SSH from A-PC-F1 and A-LAP-CORP to the same core.",
        "SSH version 2 succeeds from 10.30.99.30 and fails from non-management VLANs; Telnet is disabled; no secret is recorded in the matrix.",
        "",
    ),
    TestRow(
        "XC-001",
        "Both",
        "XC",
        "FR-24",
        "Verify the inter-campus link is up with the documented addresses.",
        "show ip interface brief on A-ISP-R1 and B-ISP-R1.",
        "A-ISP-R1 G0/2 is 203.0.113.9 and B-ISP-R1 G0/1 is 203.0.113.10, both up/up.",
        "",
    ),
    TestRow(
        "XC-002",
        "A",
        "XC",
        "FR-24",
        "Verify the Campus A return route.",
        "show ip route 203.0.113.4 on A-ISP-R1.",
        "The 203.0.113.4/30 return route is present via 203.0.113.10 and is used for Campus B PAT replies.",
        "",
    ),
    TestRow(
        "XC-003",
        "B",
        "XC",
        "FR-24",
        "Verify the Campus B route to the external server.",
        "show ip route 198.51.100.0 on B-ISP-R1.",
        "The route to 198.51.100.0/24 is present via 203.0.113.9.",
        "",
    ),
    TestRow(
        "XC-004",
        "B",
        "XC",
        "FR-24",
        "Verify the Campus B default route and PAT.",
        "show ip route 0.0.0.0 and show ip nat translations on B-EDGE-R1.",
        "The default points at 203.0.113.5 and PAT translates 10.31.0.0/16 to 203.0.113.6.",
        "",
    ),
    TestRow(
        "XC-005",
        "B",
        "XC",
        "FR-24",
        "Verify Campus B internet reachability through its own PAT.",
        "From a Campus B client, ping 198.51.100.10 and browse https://198.51.100.10.",
        "The Simulated Internet page loads and the ping succeeds through the Campus B PAT path.",
        "",
    ),
    TestRow(
        "XC-006",
        "Both",
        "XC",
        "FR-24",
        "Verify that no private campus-to-campus reachability exists.",
        "Ping a Campus A host from Campus B and the reverse; show ip route on both ISP routers.",
        "Both pings fail and neither ISP router lists a 10.30.0.0/16 or 10.31.0.0/16 route; the expected failure is recorded.",
        "Negative test; the expected result is failure.",
    ),
    TestRow(
        "XC-007",
        "Both",
        "XC",
        "FR-24",
        "Verify that no IPv6 path crosses the inter-campus link.",
        "show ipv6 interface brief and show ipv6 route on both ISP routers; cross-link IPv6 ping.",
        "No IPv6 address or IPv6 route exists on the link and the cross-link IPv6 ping fails; the expected failure is recorded.",
        "Negative test; the expected result is failure.",
    ),
    TestRow(
        "XC-008",
        "A",
        "XC",
        "FR-24; NFR-01",
        "Verify Campus A external reachability after the link is added.",
        "Repeat the Campus A external check from a Campus A client.",
        "A-INET-SRV 198.51.100.10 is still reachable through Campus A PAT with no regression.",
        "",
    ),
]

# Explicit Campus B command and expected-result clauses for every non-XC row
# whose Campus value is Both. XC rows already name both endpoints in the
# inter-campus appendix and are excluded here.
CAMPUS_B = {
    "L2-001": (
        "repeat `show vlan brief` on B-CORE-SW1, B-CORE-SW2, and every B access switch.",
        "the same VLAN set and naming appear, with only the documented B access assignments.",
    ),
    "L2-002": (
        "repeat `show interfaces trunk` on the B cores and B access switches, including B-ACC-SHARED F0/2.",
        "the same two-trunk pattern holds, with native VLAN 999 on switch trunks, native VLAN 99 on the B-ACC-SHARED WLC trunk, and the same allowed lists.",
    ),
    "L2-003": (
        "repeat `show mac address-table` and same-VLAN pings on B access switches and B clients.",
        "addresses are learned in the correct B VLAN and port and same-VLAN traffic is forwarded.",
    ),
    "L2-004": (
        "repeat `show spanning-tree vlan <id>` on B-CORE-SW1, B-CORE-SW2, and the B access switches.",
        "B-CORE-SW1 is root for VLAN 10, 30, 50, 70, 90 and B-CORE-SW2 for VLAN 20, 40, 60, 80, 99, with the B access switches non-root.",
    ),
    "L2-005": (
        "repeat `show etherchannel summary` and `show interfaces port-channel 1` on both B cores.",
        "B Port-Channel 1 is in use (SU) with both B member links bundled (P) over LACP and carries VLAN 100.",
    ),
    "L2-006": (
        "repeat on B-CORE-SW1 G0/1 during a continuous ping across the B channel, then restore it.",
        "B Port-Channel 1 stays up on the remaining member and re-bundles after restore.",
    ),
    "L2-007": (
        "repeat on B-CORE-SW1, shutting the B-ACC-F1 uplink during a continuous ping from B-PC-F1.",
        "B spanning tree reconverges through the other B uplink and connectivity resumes.",
    ),
    "L3-001": (
        "repeat the permitted and denied pings from B clients through both B cores.",
        "the same permitted pairs are routed and the same denied pairs are blocked.",
    ),
    "L3-002": (
        "repeat `show ip route` on both B cores and B-EDGE-R1 and ping B-ISP-R1.",
        "the B cores use the default toward B-EDGE-R1, B-EDGE-R1 uses the default via 203.0.113.5, and the documented B return routes are present.",
    ),
    "L3-003": (
        "inspect the B core SVIs and a B client in each B user VLAN.",
        "every B user VLAN uses its assigned /24 from 10.31.0.0/16 and B VLAN 100 uses 10.31.100.8/30.",
    ),
    "L3-004": (
        "repeat `show ip interface brief` on B-CORE-SW1 and B-CORE-SW2.",
        "B-CORE-SW1 uses .2 and B-CORE-SW2 uses .3 in every B routed user VLAN; B VLAN 100 uses the .9/.10 transit exception.",
    ),
    "L3-005": (
        "repeat the authorized pings from B clients through each B core.",
        "authorized traffic succeeds through either B core.",
    ),
    "L3-006": (
        "repeat `show ip route` on both B cores and B-EDGE-R1.",
        "the same static, AD 1 default, and AD 10 floating default routes exist with B next hops.",
    ),
    "L3-007": (
        "repeat from a B client, pinging and browsing https://198.51.100.10.",
        "the B client reaches A-INET-SRV through the B PAT path and the inter-campus link.",
    ),
    "L3-008": (
        "repeat `show ip nat translations` on B-EDGE-R1 during a B client external ping.",
        "B-EDGE-R1 translates 10.31.x.x to 203.0.113.6 while 198.51.100.10 is reached.",
    ),
    "L3-009": (
        "repeat `show interfaces trunk` on B Port-Channel 1 and `show ip route` on both B cores.",
        "VLAN 100 is carried only on B Port-Channel 1, the B core-to-edge links are routed /30 transit links, and 10.31.100.9/.10 are reachable over B Port-Channel 1.",
    ),
    "L3-010": (
        "repeat by shutting B-CORE-SW1 F0/24, checking `show ip route`, and pinging the external destination from a B client.",
        "the B default moves to the floating route through B-CORE-SW2 and reachability recovers.",
    ),
    "L3-011": (
        "repeat by shutting B-CORE-SW1 F0/24 during a continuous B VLAN 10 ping to 198.51.100.10 and checking `show ip route` on B-EDGE-R1.",
        "the B return route moves to the distance-5 backup via 10.31.100.5 and connectivity recovers.",
    ),
    "L3-012": (
        "repeat the three lookups from a B wired and a B wireless client.",
        "the configured portal FQDN and its www alias resolve to 10.31.70.12 and www.internet.test resolves to 198.51.100.10.",
    ),
    "L3-013": (
        "repeat the HTTPS and HTTP checks from a B client.",
        "HTTPS loads the portal from 10.31.70.12 and HTTP fails.",
    ),
    "DHCP-001": (
        "repeat `ipconfig /all` on a B client in each B user VLAN and `show ip dhcp binding` on B-DHCP-DNS-SRV.",
        "B clients receive 10.31.x addresses, the .1 gateway, and 10.31.70.10 as DNS.",
    ),
    "DHCP-002": (
        "repeat `show ip dhcp binding` and the exclusion check on B-DHCP-DNS-SRV.",
        "no reserved address is leased and the B access-point pool uses only .100 to .119.",
    ),
    "DHCP-003": (
        "repeat `ipconfig /all` and `show ip dhcp pool` on B-DHCP-DNS-SRV for a B user-VLAN client.",
        "each B user-VLAN lease carries 10.31.70.10 and the correct mask and gateway.",
    ),
    "DHCP-004": (
        "repeat the SVI helper check and renew a lease on a B remote-VLAN client.",
        "every B client SVI points at 10.31.70.10 and the B client obtains a lease.",
    ),
    "DHCP-005": (
        "repeat the pool and binding checks on B-CORE-SW2 and B-DHCP-DNS-SRV and the join check on B-WLC.",
        "B-AP-1 and B-AP-2 lease .100 to .119 and learn only option 150 with 10.31.99.20.",
    ),
    "V6-001": (
        "repeat `show ipv6 interface brief` on B-CORE-SW1 and B-CORE-SW2.",
        "::1 and ::2 appear on the designated SVIs in 2001:DB8:3001::/48.",
    ),
    "V6-002": (
        "repeat `ipconfig /all` on a B VLAN 10 client and `show ipv6 interface vlan 10` on B-CORE-SW1.",
        "the B client forms an address in 2001:DB8:3001:10::/64 and reaches the B gateway.",
    ),
    "V6-003": (
        "repeat `ipconfig /all` and `show ipv6 neighbors` on the B VLAN 10 client.",
        "the B client learns the 2001:DB8:3001:10::/64 prefix and one B default router.",
    ),
    "V6-004": (
        "repeat `ipconfig /all` on a B VLAN 20 client and `show ipv6 interface vlan 20` on B-CORE-SW2.",
        "the B client forms an address in 2001:DB8:3001:20::/64 and reaches the B gateway.",
    ),
    "V6-005": (
        "repeat the command-help capture on B-CORE-SW2.",
        "the same DHCPv6 limitation is recorded and V5 remains recorded.",
    ),
    "V6-006": (
        "repeat the IPv6 gateway ping from a B dual-stack client.",
        "the B client reaches its B VLAN 10 and VLAN 20 gateways.",
    ),
    "V6-007": (
        "repeat `show ipv6 route` on both B cores.",
        "the 2001:DB8:3001:10::/64 and 2001:DB8:3001:20::/64 prefixes are present with B next hops.",
    ),
    "V6-008": (
        "repeat the IPv6 pings and `tracert -6` between authorized B segments.",
        "authorized Campus B IPv6 traffic reaches its destination.",
    ),
    "V6-009": (
        "repeat `show ipv6 interface vlan <id>` on both B cores and `ipconfig /all` on B clients.",
        "only the designated B core advertises and each B client lists one default router.",
    ),
    "V6-010": (
        "repeat `show sdm prefer` on B-CORE-SW1 and B-CORE-SW2.",
        "`show sdm prefer` reports dual-ipv4-and-ipv6 default, or records a Limitation with the observed output.",
    ),
    "V6-011": (
        "repeat on a B VLAN 30 client and B-CORE-SW1 when applied.",
        "the B client forms an address in 2001:DB8:3001:30::/64 and reaches the B core.",
    ),
    "V6-012": (
        "repeat on a B VLAN 40 client and B-CORE-SW2 when applied.",
        "the B client forms an address in 2001:DB8:3001:40::/64 and reaches the B core.",
    ),
    "V6-013": (
        "repeat on a B VLAN 50 client and B-CORE-SW1 when applied.",
        "the B client forms an address in 2001:DB8:3001:50::/64 and reaches the B core.",
    ),
    "V6-014": (
        "repeat on a B VLAN 60 client and B-CORE-SW2 when applied.",
        "the B client forms an address in 2001:DB8:3001:60::/64 and reaches the B core.",
    ),
    "FHRP-001": (
        "repeat `show standby brief` on B-CORE-SW1 and B-CORE-SW2.",
        "the role split mirrors Campus A with B group numbers, priorities, and preemption.",
    ),
    "FHRP-002": (
        "repeat `show standby brief` and `ipconfig /all` on B clients.",
        "the .1 virtual gateway answers on every B routed user VLAN and B clients use it; VLAN 100 has no virtual address.",
    ),
    "FHRP-003": (
        "repeat the continuous ping from a B client while shutting the active B core SVI, then restore it.",
        "the B client keeps gateway reachability through the standby B core and preemption restores the role.",
    ),
    "FHRP-004": (
        "repeat by powering off B-CORE-SW1 during continuous pings from B VLAN 10 and VLAN 50.",
        "B-CORE-SW2 becomes Active for the same B VLAN groups and gateway, DHCP relay, and external reachability continue.",
    ),
    "FHRP-005": (
        "repeat by powering off B-CORE-SW2 during continuous pings from B VLAN 20 and VLAN 60.",
        "B-CORE-SW1 becomes Active for the same B VLAN groups and gateway and external reachability continue.",
    ),
    "SEC-001": (
        "repeat from B-LAP-GUEST against B VLAN 10, 50, 70, and 99 hosts.",
        "guest isolation denies the same internal destinations.",
    ),
    "SEC-002": (
        "repeat the hardening checks on the B access switches, including B-ACC-SHARED F0/2.",
        "the same hardening applies with native VLAN 999 on switch trunks and native VLAN 99 on the B-ACC-SHARED WLC trunk.",
    ),
    "SEC-006": (
        "repeat the HTTP and HTTPS checks from a B client.",
        "HTTPS succeeds and HTTP fails.",
    ),
    "SEC-007": (
        "repeat every permitted and denied matrix pair from B clients through both B cores.",
        "the same pairs are permitted and denied identically on both B cores.",
    ),
    "WLAN-001": (
        "repeat with B-LAP-CORP and B-LAP-GUEST.",
        "the B clients associate to the same SSIDs and receive 10.31.90.x or 10.31.80.x addresses with gateway .1.",
    ),
    "WLAN-002": (
        "repeat `show interfaces status` and `show vlan brief` on B-ACC-SHARED.",
        "B-AP-1 is on F0/5 and B-AP-2 on F0/6, both up in VLAN 99 and reachable.",
    ),
    "WLAN-003": (
        "repeat the WLC GUI check and `show interfaces trunk` on B-ACC-SHARED F0/2.",
        "the B access points join in default, and F0/2 is a trunk with native VLAN 99 carrying VLANs 80, 90, and 99.",
    ),
    "WLAN-004": (
        "browse https://10.31.99.20 from B-PC-MGMT and B-PC-ADMIN.",
        "the B GUI opens from B-PC-MGMT and is blocked from B-PC-ADMIN by ACL_ADMIN_IN.",
    ),
    "WLAN-005": (
        "repeat the pool, binding, and join checks on B-CORE-SW2, B-DHCP-DNS-SRV, and B-WLC.",
        "the B management pool advertises only option 150 with 10.31.99.20 and B-AP-1 and B-AP-2 lease .100 to .119 and join.",
    ),
    "WLAN-006": (
        "repeat `ipconfig /all` on B-LAP-CORP and B-LAP-GUEST.",
        "the B corporate laptop receives 10.31.90.21 or above and the B guest laptop 10.31.80.21 or above, each with gateway .1.",
    ),
    "WLAN-007": (
        "repeat the WLC GUI interface and WLAN checks on B-WLC.",
        "B corp-int is VLAN 90 and B guest-int VLAN 80, both using the B DHCP server and WPA2-PSK (AES).",
    ),
    "MGMT-001": (
        "repeat the identity, management-address, authentication, banner, and saved-configuration checks on every B device.",
        "every B device shows its B- hostname, a 10.31.99.x management address, and the same local controls.",
    ),
    "MGMT-002": (
        "ping the B VLAN 99 addresses from B-PC-MGMT and attempt access from a B non-management VLAN.",
        "B cores, B access switches, and B-WLC are reachable on VLAN 99; B user and guest VLANs cannot manage devices.",
    ),
    "MGMT-003": (
        "SSH from B-PC-MGMT to B-CORE-SW1 and from B-PC-F1 and B-LAP-CORP to the same B core.",
        "SSH succeeds from 10.31.99.30 and fails from B non-management VLANs, and Telnet is disabled.",
    ),
}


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


def build_tests(path: Path = TEST_MATRIX_PATH) -> None:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = TEST_SHEET_NAME

    sheet.append(TEST_HEADERS)
    both_required = {
        row.test_id
        for row in TEST_ROWS
        if row.campus == "Both" and not row.test_id.startswith("XC-")
    }
    missing_campus_b = both_required - set(CAMPUS_B)
    if missing_campus_b:
        raise ValueError(
            "Campus B clauses are missing for: " + ", ".join(sorted(missing_campus_b))
        )

    for row in TEST_ROWS:
        command = row.command
        expected = row.expected
        if row.campus == "Both" and row.test_id in CAMPUS_B:
            b_command, b_expected = CAMPUS_B[row.test_id]
            command = f"{command} At Campus B, {b_command}"
            expected = f"{expected} At Campus B, {b_expected}"
        sheet.append(
            [
                row.test_id,
                row.campus,
                row.area,
                row.requirement,
                row.description,
                command,
                expected,
                "",
                "Not Run",
                "",
                "",
                "",
                row.notes,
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

    for column, width in TEST_COLUMN_WIDTHS.items():
        sheet.column_dimensions[column].width = width

    sheet.row_dimensions[1].height = 30
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = f"A1:{get_column_letter(len(TEST_HEADERS))}{sheet.max_row}"

    workbook.properties.creator = "Class A Network Team"
    workbook.properties.lastModifiedBy = "Class A Network Team"
    workbook.properties.title = "Verification Test Matrix — SRWE Class A Campus Network"
    workbook.properties.subject = (
        "Design Baseline v1.4 / Implementation Revision r8 / Packet Tracer 9.0.1.0858"
    )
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
        help="generate the verification test matrix",
    )
    group.add_argument(
        "--all",
        action="store_true",
        help="generate every matrix",
    )
    args = parser.parse_args(argv)

    if args.traceability or args.all:
        build_traceability()
        print(f"wrote {TRACEABILITY_PATH.relative_to(ROOT)}")
    if args.tests or args.all:
        build_tests()
        print(f"wrote {TEST_MATRIX_PATH.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
