# Verification Evidence

Evidence files for the test matrix live in this directory. The canonical matrix
is `05-Verification/test-matrix.xlsx`; it holds 69 tests across `L2`, `L3`,
`DHCP`, `V6`, `FHRP`, `SEC`, `WLAN`, `MGMT`, and `XC`. Every row records the
campus scope (`A`, `B`, or `Both`), the expected result, the actual result, the
status, and the evidence file name.

The reference build is Cisco Packet Tracer `9.0.1.0858`. Evidence captured on a
different build must record that version in the test Notes.

## Naming

`EV-<test>-<nn>.<ext>` or `EV-<test>-<nn>__<suffix>.<ext>`

- `<test>` is a canonical test ID such as `L2-001`, `DHCP-004`, or `XC-001`.
- `<nn>` is a two-digit sequence that starts at `01`.
- `<suffix>` is optional. It names the device and command so the capture is
  readable at a glance, for example `A-CORE-SW1__show-ip-route`. Use only
  letters, digits, dots, underscores, and hyphens.
- `<ext>` is a lowercase file extension: `png`, `txt`, `pdf`, or `log`.

The first evidence file for `XC-001` is `EV-XC-001-01.png`. A second file for
the same test is `EV-XC-001-02.png`. A capture with a descriptive suffix is
`EV-L3-002-01__A-CORE-SW1__show-ip-route.png`.

The canonical `EV-<test>-<nn>` prefix, not the descriptive suffix, is the
matrix key: the `Evidence File` cell and the `--submission` evidence check read
the test ID from that prefix. Every file must still carry the prefix that
matches a matrix row.

A single capture may prove more than one test. Duplicate or rename it for each
row, giving every row its own canonical-prefix filename. A test may have more
than one file; list each name in the matrix `Evidence File` cell separated by
`;`.

## Capture contents

Every capture must show the device prompt or client command together with the
observed output. A screenshot of a result without the command is not evidence.

The `Command / Action` cell in the matrix row is authoritative. The table below
is a summary of the prompt and command families; if the two differ, follow the
matrix row. The prompt must name the tested device. For a non-XC `Both` row,
capture Campus A and Campus B separately, using the `B-` device names and
`10.31.x.x` or `2001:DB8:3001::/48` addressing; Campus A output never verifies
Campus B. The XC `Both` rows use the `203.0.113.x` endpoints named in their
matrix rows.

| Area | Prompt to show | Exact commands or actions |
|---|---|---|
| `L2` | `A-CORE-SW1#`, `A-CORE-SW2#`, or `A-ACC-… #` | `show vlan brief`; `show interfaces trunk`; `show mac address-table`; `show spanning-tree vlan <id>`; `show etherchannel summary`; `show interfaces port-channel 1` |
| `L3` | `A-CORE-SW1#`, `A-EDGE-R1#`, or `A-ISP-R1#` | `show ip route`; `show ip interface brief`; `show ip nat translations`; `ping`; `traceroute`; `nslookup`; browser to the portal and external server |
| `DHCP` | `A-CORE-SW2#` or `A-DHCP-DNS-SRV` | `show ip dhcp binding`; `show running-config \| section dhcp pool`; `show running-config \| include excluded`; `ipconfig /all` |
| `V6` | `A-CORE-SW1#`, `A-CORE-SW2#`, or a dual-stack client | `show ipv6 interface brief`; `show ipv6 interface vlan <id>`; `show ipv6 route`; `show ipv6 neighbors`; `show sdm prefer`; `ipconfig /all`; `ping`; `tracert -6` |
| `FHRP` | `A-CORE-SW1#` and `A-CORE-SW2#` | `show standby brief`; the documented shutdown or power-off action; client `ping` |
| `SEC` | `A-CORE-SW1#`, an A access switch prompt, or a client | `show port-security interface`; `show interfaces status`; `show ip dhcp snooping`; `show ipv6 access-list`; `show access-lists`; browser and `ping` |
| `WLAN` | the `A-WLC` GUI, `A-ACC-SHARED#`, or an A wireless client | WLC `Wireless > Access Points` and `Controller > Interfaces`; `show interfaces trunk`; `show ip dhcp binding`; `ipconfig /all` |
| `MGMT` | `A-PC-MGMT` or a managed device prompt | `ssh`; `ping`; `show running-config`; `show ip interface brief` |
| `XC` | `A-ISP-R1#`, `B-ISP-R1#`, or `B-EDGE-R1#` | the `show ip route`, `show ip nat translations`, and `show ipv6` commands named in the XC matrix rows |

For `XC-006` and `XC-007` the expected result is failure, so the capture must
show the failed attempt and the absent route.

## Packet Tracer 9.0.1.0858 limitations

- `terminal length 0` is not supported in Packet Tracer 9.0.1.0858. Do not use
  it. Use `show ... | include` or `show ... | section` where the command
  supports it; otherwise accept the paged output and capture every page. Record
  `terminal length 0` as an unsupported Packet Tracer limitation in the test
  Notes when paging affects the capture.
- If the build retains legacy cosmetic labels, test the label actually
  configured in the build and map it to the canonical
  `Campus-Corporate`/`Campus-Guest`/`campus.test` names in the non-public
  working notes. The VLAN and address expected results are unchanged. Keep the
  canonical command text, but substitute the configured label when the build
  uses a legacy one.
- For DNS, the expected result remains the portal address `10.30.70.12` at
  Campus A or `10.31.70.12` at Campus B. The FQDN is the configured portal name
  under the substitution rule.

## Status definitions

- `Verified`: the expected result was observed and the evidence file exists and
  is named with the test ID. Campus A evidence never verifies Campus B.
- `Limitation`: the behaviour cannot be demonstrated on the reference build and
  the matrix `Notes` cell records the reason and the fallback. A limitation is
  not a substitute for a failed test.
- `Not Run`: no evidence exists yet. This is the starting status of every test.

`Pending`, `Not Started`, and similar markers are not valid matrix statuses.

## Rules

- Do not fabricate an actual result. The matrix ships with `Not Run` and blank
  actual-result and evidence cells until the Packet Tracer pass.
- Evidence is append-only after review. Do not rename or overwrite a reviewed
  file; add the next sequence number instead.
- `tools/check_project.py --tests` validates the matrix structure and status
  vocabulary. `--submission` additionally requires an existing evidence file for
  every `Verified` row and a reason for every `Limitation` row.
