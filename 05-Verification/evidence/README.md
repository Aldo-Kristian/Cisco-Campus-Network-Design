# Verification Evidence

Evidence files for the test matrix live in this directory. The canonical matrix
is `05-Verification/test-matrix.xlsx`; it holds 69 tests across `L2`, `L3`,
`DHCP`, `V6`, `FHRP`, `SEC`, `WLAN`, `MGMT`, and `XC`. Every row records the
campus scope (`A`, `B`, or `Both`), the expected result, the actual result, the
status, and the evidence file name.

The reference build is Cisco Packet Tracer `9.0.1.0858`. Evidence captured on a
different build must record that version in the test Notes.

## Naming

`EV-<test>-<nn>.<ext>`

- `<test>` is a canonical test ID such as `L2-001`, `DHCP-004`, or `XC-001`.
- `<nn>` is a two-digit sequence that starts at `01`.
- `<ext>` is a lowercase file extension: `png`, `txt`, `pdf`, or `log`.

The first evidence file for `XC-001` is `EV-XC-001-01.png`. A second file for
the same test is `EV-XC-001-02.png`. A test may have more than one file; list
each name in the matrix `Evidence File` cell separated by `;`.

## Capture contents

Every capture must show the device prompt or client command together with the
observed output. A screenshot of a result without the command is not evidence.

- `L2`, `L3`, `DHCP`, `V6`, `FHRP`, `SEC`, `MGMT`: the switch or router prompt,
  the exact `show` command from the matrix, and the output region that proves
  the expected result. Client captures show the command (for example
  `ipconfig /all`, `ping`, `nslookup`) and the reply.
- `WLAN`: the controller GUI page or the access-point and client command that
  proves the join, trunk, dynamic interface, or lease.
- `XC`: the ISP or edge router prompt with the exact `show` command, or the
  client command and reply. For `XC-006` and `XC-007` the expected result is
  failure, so the capture must show the failed attempt and the absent route.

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
