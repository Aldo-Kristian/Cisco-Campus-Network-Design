# English Final Report

The 16–17 page English final report for the 3TIMA two-campus network
design. It replaces the removed Indonesian UIB/skripsi report with a
formal article built from LaTeX. The prose edition adds one worked example
per key decision, plain-language reasons, and the five-scenario verification
record around the existing tables and figures.

## Build

The report includes the three topology PDFs under
`02-Architecture/diagrams/rendered/`, so render them first. Run
`make diagrams` from the repository root to regenerate every scene, then
run `make pdf` from this directory:

```bash
make pdf
```

The command runs LuaLaTeX through `latexmk` and writes `final-report.pdf`.
The shared style comes from `02-Architecture/topology-common.sty`, which
the `pdf` target exposes through `TEXINPUTS`.

Remove intermediate files:

```bash
make clean
```

## Check

```bash
python3 check_report_en.py
```

Build the PDF first, because the page-count check reads `final-report.pdf`.
The checker reads `final-report.tex` and every `sections/*.tex`. It fails
when a required section is missing, a legacy name or internal code is
present, the five fault-scenario evidence files are missing, an unnegated
positive verification claim appears, the report does not contain exactly
three figures, or the built PDF is outside the 10–17 page range. Negated
claims and table headers are reported as manual-review notes instead of
failures.

Required sections: `Executive Summary`, `Business and End-User
Requirements`, `Hardware and Topology`, `VLAN and IPv4 Addressing`,
`Implementation Summary`, `Verification Status`, `Limitations and
Recommendations`, `Conclusion`, and `Appendix A`.

## Layout

| Path | Purpose |
|---|---|
| `final-report.tex` | Document class, metadata, and section inputs |
| `sections/00-front.tex` | Title page and document control |
| `sections/` | Body sections and Appendix A |
| `assets/figures/` | Retired Mermaid sources and PNGs; the report uses the rendered PDFs |
| `data/id-source/` | Preserved Indonesian report tables, reference only |

Section inputs are added in report order, with the appendix last:

```text
00-front, 01-executive, 02-requirements, 03-hardware-topology,
04-addressing, 05-implementation, 06-verification, 07-limitations,
08-conclusion, \appendix, appendix-a-vlsm
```

## Figures

The report carries three design diagrams, one per page, rendered by the
topology renderer in `02-Architecture/diagrams/` with the current
Batam/Tanjungpinang names:

| Figure | Scene | Rendered PDF |
|---|---|---|
| 1 | `inter-campus` | `rendered/inter-campus.pdf` |
| 2 | `logical` | `rendered/logical-topology.pdf` |
| 3 | `physical-floor` | `rendered/physical-floor.pdf` |

All three are design diagrams, not Packet Tracer screenshots. The report
includes the PDFs by explicit relative path, so they must exist before
`make pdf`. To regenerate only these three figures:

```bash
cd 02-Architecture/diagrams
PYTHONPATH=src .venv/bin/python -m topology_scene.cli render --scene inter-campus --formats svg,pdf,png --target a3
PYTHONPATH=src .venv/bin/python -m topology_scene.cli render --scene logical --formats svg,pdf,png --target a3
PYTHONPATH=src .venv/bin/python -m topology_scene.cli render --scene physical-floor --formats svg,pdf,png --target a3
```

The Mermaid sources in `assets/figures/` are retired from the report and
kept only as history.

## Data sources

- `07-Documentation/project-master-blueprint.md` — report structure and
  Chapter 1–2 content.
- `docs/daftar-nama.md` — current campus, device, VLAN, and SSID names.
- `03-Addressing/vlan-ip-plan.md` — VLAN and IPv4 plan.
- `07-Documentation/final-report-en/data/id-source/` — reviewed
  device-based VLSM, zone, and capacity tables from the removed report.
- `07-Documentation/wlc-flat-ssid-plan.md` — PT flat VLAN 99 and
  one-SSID-per-AP baseline.
- `07-Documentation/session-decisions-20261212.md` — WLAN, STP, and LACP
  decisions.
- `05-Verification/test-matrix.xlsx` — 80-item planning checklist; not the
  verification record.
- `08-Packet-Tracer/faults/README.md` and `screenshots/` — five reconstructed
  fault scenarios and fifteen evidence cards; the verification source of
  truth.

## Evidence boundary

The network design is documented, and the verification record for this report
is the five reconstructed fault scenarios under `08-Packet-Tracer/faults/`:
five faulty `.pkt` files, fifteen PNG evidence cards (symptom, diagnosis,
fix/after; rendered from live command output), and command-output text. The
scenarios cover the access-trunk
allowed list, default routing, DHCP relay, IPv6 global address and RA, and
port security. The faulty `.pkt` files are intentionally left in the faulty
state for the demonstration; the fix/after card records the documented repair.
The report must not claim results for other design checks; the 80-item matrix
is a planning draft, not the verification record. The checker still rejects
unnegated positive claim words, so the report uses recorded/observed wording
for the five scenarios. Live observations in the limitations section describe
the build baseline. The report separates the
production WLAN design (per-building VLANs and role-based `Kampus-*` SSIDs)
from the Packet Tracer fallback (flat VLAN 99, one SSID per AP,
`WIFI-FLAT-VLAN99`).
