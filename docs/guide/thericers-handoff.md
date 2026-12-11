# TheRicers Handoff Guide

**Audience:** TheRicers, the implementation/verification collaborator.
**Project:** 3TIMA Campus Network — two campuses, Batam and Tanjungpinang.
**Report:** 14-page English final report in `07-Documentation/final-report-en/`.
**Status:** Design and report complete; verification has not started.

## 1. Is the evidence work still needed?

Two different answers, depending on what is being submitted.

- **For the final report: no.** The report is deliberately design-only. It states that all 80 checks are `Not Started`, no matrix check has a recorded result, and no screenshots or command logs are attached. Do not add Packet Tracer screenshots, command output, or “verified/passed” claims to the report. That would contradict its evidence boundary and the design scope.
- **For the implementation handoff: yes, if the course or lecturer requires the built network to be demonstrated.** The test matrix, the six fault tutorials, the evidence folders, and the `.pkt` files are the handoff artifacts. TheRicers uses them to execute the checks and record evidence.
- **If the lecturer accepts a design-only submission:** the evidence artifacts are not part of the submission, but keep them as handoff material. Confirm the requirement with the lecturer before spending time on captures.

The report’s Appendix A / Lampiran 3 explains the evidence format. The report itself does not become a results report unless the scope is explicitly changed.

## 2. What is already done

| Area | State | Where |
|---|---|---|
| English final report | 14 pages, three topology views, checker PASS | `07-Documentation/final-report-en/` |
| Report build | `make report` from the repository root | `Makefile`, `07-Documentation/final-report-en/README.md` |
| Topology figures | Overview, logical, physical; current Batam/Tanjungpinang names | `02-Architecture/diagrams/rendered/` |
| Test matrix | 80 checks in 13 areas; all `Not Started` | `05-Verification/test-matrix.xlsx` |
| Fault tutorials | FLT-01 to FLT-06, step-by-step | `06-Troubleshooting/` |
| Fault evidence | 51 placeholder rows; no captured files | `06-Troubleshooting/evidence/` |
| Implementation docs | CLI, playbook, startup configs | `04-Implementation/` |
| Packet Tracer files | Distributed separately; not tracked | `08-Packet-Tracer/` |

## 3. What TheRicers needs to do

### 3.1 Confirm the scope first

Ask the lecturer whether the submission needs:

1. only the design report;
2. the design report plus a demonstrated Packet Tracer build; or
3. a full verification report with evidence.

If the answer is 1, the report is ready; the rest is optional handoff material. If 2 or 3, continue.

### 3.2 Prepare the build

- Use Cisco Packet Tracer **9.0.1**.
- Obtain `3TIMA-REWORK.pkt` or the checkpoint set from the author. These are distributed separately and are not in Git.
- Read `docs/daftar-nama.md` before touching names. The current device names are `Batam-Core-1`, `Batam-Access-FTIM`, `Tanjungpinang-Access-FKP`, and so on. Do not reintroduce `Kampus A/B`, `CORE-SW`, `ACC-`, or `F1`–`F4`.
- The latest `main` uses the campus-neutral SSIDs `Kampus-Mahasiswa`, `Kampus-Staf`, `Kampus-Tamu`, and `Kampus-Asrama`; the city-prefixed SSIDs in the historical `docs/daftar-nama.md` mapping were rolled back. Use `04-Implementation/playbook-*.md` and `03-Addressing/vlan-ip-plan.md` for current WLAN interface/AP-group names.
- Read `03-Addressing/vlan-ip-plan.md` and `04-Implementation/` for the expected configuration.

### 3.3 Run the 80 checks

Open `05-Verification/test-matrix.xlsx`, sheet **Test Matrix**. It has 80 rows in 13 areas.

For every row:

1. Run the command or action in **Test Command / Action**.
2. Record what you actually saw in **Actual Result**.
3. Save the evidence file and put its name in **Evidence File**.
4. Set **Status**: `Not Started`, `In Progress`, `Blocked`, `Failed`, `Verified`, or `Design-only`.
5. Fill **Tester**, **Test Date**, and **Notes**.

Rules:

- `Verified` only when the observed result matches the expected result and the evidence file is complete.
- `Design-only` for a feature Packet Tracer cannot run. Do not pretend it is installed.
- `Failed` and `Blocked` are valid results. Do not change an expected result to make a test pass.
- One row, one evidence file (or a numbered set for long output).

### 3.4 Run the fault scenarios

The six worksheets are in `06-Troubleshooting/`:

| ID | Scenario | Worksheet |
|---|---|---|
| FLT-01 | Layer 2 / trunk | `fault-01-layer2.md` |
| FLT-02 | Routing | `fault-02-routing.md` |
| FLT-03 | DHCPv4 | `fault-03-dhcp.md` |
| FLT-04 | IPv6 / SLAAC | `fault-04-ipv6-wlan.md` |
| FLT-05 | Port security | `fault-05-security-fhrp.md` |
| FLT-06 | Services / NAT (optional) | `fault-06-services-nat.md` |

Follow the worksheet in order: symptom, diagnosis, fix, after. Do not jump to the fix before capturing the diagnosis. One fault per `.pkt` file. Do not edit `_instructor/`.

### 3.5 Capture evidence

The full rules are in `06-Troubleshooting/README.md` and `06-Troubleshooting/evidence/README.md`. The short version:

- PNG, at least 900 px wide.
- Include the device prompt, the command, and the relevant output.
- Name: `EV-FLT-<nn>-<urut>-<stage>-<DEVICE>-<command>.png`
  Example: `EV-FLT-01-03-diagnosis-Batam-Access-FTIM-show-interfaces-trunk.png`
- Stage: `01-symptom`, `02-diagnosis`, `03-fix`, `04-after`.
- Do not capture raw `show running-config`, passwords, WPA keys, or secrets.
- Update `06-Troubleshooting/evidence/INDEX.md` and the worksheet checklist.
- The index currently has 51 evidence rows; keep the names exact.

### 3.6 Rebuild the report only if its data changes

The report is design-only; normal evidence capture does not change it. If a report number, name, or topology changes:

```bash
# from the repository root
make diagrams       # regenerate the three topology PDFs and racks
make report         # rebuild the 14-page English report

# or, from 07-Documentation/final-report-en/
python3 check_report_en.py
pdfinfo final-report.pdf | grep Pages   # expect 14
```

The report checker requires exactly three figures and 10–14 pages. The topology figures are generated in `02-Architecture/diagrams/`; the report uses them by explicit relative path. Do not edit the generated PDFs by hand.

If the change is only evidence, leave the report alone and keep the evidence in the matrix and fault folders.

## 4. What not to do

- Do not add Packet Tracer screenshots or command logs to the final report.
- Do not mark a check `Verified` without an evidence file and a tester/date.
- Do not use old campus names, device names, IDs, or SSIDs.
- Do not edit the report’s design numbers without updating the source documents, re-rendering the figures, and rebuilding.
- Do not commit the `.pkt` file; it is distributed separately.
- Do not push or open a PR without the owner’s approval.

## 5. Handoff checklist

- [ ] Lecturer confirms whether evidence is required.
- [ ] Packet Tracer 9.0.1 and the current `.pkt` build are available.
- [ ] 80 matrix rows executed; statuses and evidence filled.
- [ ] FLT-01 to FLT-05 completed; FLT-06 optional decision recorded.
- [ ] `06-Troubleshooting/evidence/INDEX.md` and worksheets updated.
- [ ] No secrets or raw running-config in any screenshot.
- [ ] Report rebuilt and checked only if its data changed.
- [ ] Human cold read of the report completed.
- [ ] Submission filename, cover/identity rules, and deadline confirmed with the lecturer.

## 6. Quick reference

| Need | File / command |
|---|---|
| Current names | `docs/daftar-nama.md` |
| Addressing | `03-Addressing/vlan-ip-plan.md` |
| Test matrix | `05-Verification/test-matrix.xlsx` |
| Fault tutorials | `06-Troubleshooting/fault-*.md` |
| Evidence rules | `06-Troubleshooting/README.md`, `06-Troubleshooting/evidence/README.md` |
| Report source | `07-Documentation/final-report-en/` |
| Report build | `make report` (root) or `make pdf` (report directory) |
| Report check | `python3 check_report_en.py` |
| Topology scenes | `02-Architecture/diagrams/scene/` |
| Topology render | `02-Architecture/diagrams/README` / the three `.venv` commands in the report README |
