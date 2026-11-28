# SRWE Class A Campus Network

Submission project for Switching, Routing, and Wireless Essentials (SRWE) v7.0.
The design covers two sites that share one internal campus topology:

- Campus A — Batam, hostnames prefixed `A-`
- Campus B — Tanjung Pinang, hostnames prefixed `B-`

Design Baseline v1.4 · Implementation Revision r8 · Report Edition 1.0.
Dates use ISO 8601.

LaTeX is canonical. Markdown files are navigation or pointer stubs; they are not
a second specification.

## Canonical document map

| Path | Contents |
|---|---|
| `00-Project/scope.tex` | Scope, authority order, site model, assumptions, constraints |
| `00-Project/naming-conventions.tex` | Identifiers, hostname grammar, forbidden names |
| `01-Requirements/project-requirements.tex` | Functional requirements `FR-01`–`FR-24` |
| `01-Requirements/traceability-matrix.xlsx` | Requirement-to-test traceability |
| `02-Architecture/network-architecture.tex` | Architecture, policy matrix, SPOF register |
| `02-Architecture/logical-topology.tex` | Shared logical topology and role tables |
| `02-Architecture/physical-topology.tex` | Shared physical topology, racks, cabling |
| `02-Architecture/topology-common.sty` | Shared LaTeX style |
| `03-Addressing/addressing.tex` | A/B addressing authority |
| `03-Addressing/address-register.csv` | Per-device address register |
| `04-Implementation/playbook.tex` | Build playbook and validated CLI blocks |
| `04-Implementation/inter-campus.tex` | Inter-campus appendix |
| `05-Verification/test-matrix.xlsx` | Test matrix with campus and `XC-*` coverage |
| `05-Verification/evidence/` | Evidence files, named `EV-<test>-<nn>.<ext>` |
| `06-Troubleshooting/faults.tex` | Fault reports `FLT-01`–`FLT-05` |
| `07-Documentation/final-report.tex` | Final report, Report Edition 1.0 |
| `08-Packet-Tracer/class-a-intercampus-final.pkt` | Final Packet Tracer build |

## Build

```bash
make diagrams        # render shared figures and rack elevations
make docs            # compile the canonical LaTeX documents and A3 masters
make matrices        # rebuild the workbooks from their source data
make check           # diagram and rendered-figure checks
make check-project   # project structure, naming, and version checks
make all             # diagrams + docs
```

One document at a time:

```bash
bash tools/build-tex.sh 00-Project/scope.tex
```

The script sets a root-absolute `TEXINPUTS`, so a document finds
`topology-common.sty`, the rendered figures, and the generated tables from any
directory.

## Checks

```bash
uv run --with openpyxl==3.1.5 python tools/check_project.py --all
uv run --with openpyxl==3.1.5 python tools/check_project.py --doc 00-Project/scope.tex
uv run --with openpyxl==3.1.5 python tools/check_project.py --submission
```

`--all` checks the canonical scaffold that exists. `--doc` checks one document
against its sentinels. `--submission` adds the strict naming, matrix, register,
evidence, and placeholder checks.

## Status

- Documents: the canonical LaTeX tree is being rebuilt in the order listed
  above. A path without a built `.tex` source is not yet published.
- Figures: shared logical, physical, and inter-campus figures use `A-` labels
  with a Campus B mirror note. Campus B has no duplicate floor plan.
- Tests: every test starts at `Not Run`. `Verified` requires an evidence file
  whose actual result matches the expected result. `Limitation` requires a
  recorded reason.
- Report: Report Edition 1.0 is the target; no `Pending` marker is allowed in
  the final report.

## Figures and evidence

- Figure sources: `02-Architecture/diagrams/scene/`
- Rendered figures: `02-Architecture/diagrams/rendered/`
- Generated tables: `02-Architecture/generated/`
- A3 print masters: `02-Architecture/*-a3.pdf`
- Evidence files: `05-Verification/evidence/` (see its `README.md`)
