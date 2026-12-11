# English Final Report

The 10–12 page English final report for the 3TIMA two-campus network
design. It replaces the removed Indonesian UIB/skripsi report with a
formal article built from LaTeX.

## Build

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
present, an unnegated positive verification claim appears, the report does
not contain exactly one figure, or the built PDF is outside the 10–12
page range. Negated claims and table headers are reported as manual-review
notes instead of failures.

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
| `assets/figures/` | Mermaid sources and rendered PNG figures |
| `data/id-source/` | Preserved Indonesian report tables, reference only |

Section inputs are added in report order, with the appendix last:

```text
00-front, 01-executive, 02-requirements, 03-hardware-topology,
04-addressing, 05-implementation, 06-verification, 07-limitations,
08-conclusion, \appendix, appendix-a-vlsm
```

## Figures

The report carries one design diagram, a logical topology rendered from
Mermaid with the current Batam/Tanjungpinang names. Building placement is a
table instead of a second figure, which keeps the diagram at full page width.
It is a design diagram, not a Packet Tracer screenshot. `physical-topology.png`
is kept as an unused reference. Regenerate the diagrams from
`assets/figures/` with:

```bash
mmdc -i logical-topology.mmd -o logical-topology.png --size 1600 -b white
mmdc -i physical-topology.mmd -o physical-topology.png --size 1600 -b white
```

These commands use `@mermaid-js/mermaid-cli` 12.2.0, where `--size` sets
the maximum output dimension and `-b` sets the background.

## Data sources

- `07-Documentation/project-master-blueprint.md` — report structure and
  Chapter 1–2 content.
- `docs/daftar-nama.md` — current campus, device, VLAN, and SSID names.
- `03-Addressing/vlan-ip-plan.md` — VLAN and IPv4 plan.
- `07-Documentation/final-report-en/data/id-source/` — reviewed
  device-based VLSM, zone, and capacity tables from the removed report.
- `05-Verification/test-matrix.xlsx` — 80 checks in 13 areas.

## Evidence boundary

The network design is documented; verification has not started. All 80
checks in 13 areas are `Not Started`, and no matrix check has a recorded
result. No screenshots or command logs are attached, and the five
verification transcripts expected for Batam-Access-FTIM are absent from
the repository. The report must not state or imply that a check was
verified, passed, or proven. Live observations that appear in the
limitations section describe the build baseline; they are not matrix
results.
