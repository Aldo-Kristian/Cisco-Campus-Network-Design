# 02 — Architecture

The logical and physical topology documents are maintained in LaTeX.

- Canonical sources: `logical-topology.tex`, `physical-topology.tex`
- Compiled deliverables: `logical-topology.pdf`, `physical-topology.pdf`
- `logical-topology.md` and `physical-topology.md` are pointer stubs only. Do
  not add content there; edit the `.tex` source.

## Build

Requirements (verified on this machine):

- D2 `v0.9.0` for the rack elevations
- Python 3 with `uv`, `drawsvg` 2.5.1, `shapely` 2.2.0, `Pillow` 13.0.0,
  `ortools` 9.15.6755
- `rsvg-convert` `2.63.4`
- LuaLaTeX `1.24.0` / `latexmk` `4.88`
- GNU Make

```bash
make diagrams   # render isometric scenes + D2 racks
make docs       # compile both LaTeX documents and A3 masters
make all        # diagrams + docs
make check      # scene, sentinel, reference, font, and PDF checks
make clean      # remove LaTeX auxiliary files only
```

Scene sources live in `diagrams/scene/`: `logical.json`, `physical-floor.json`,
and `inter-campus.json`. Original isometric icons are in
`diagrams/assets/icons3d/`; rendered figures in `diagrams/rendered/`. Rack U
positions come from `diagrams/data/rack-plan.json` and drive both the rack
drawings and the LaTeX rack tables.

Mono font: Latin Modern Mono (fallback for DejaVu Sans Mono).

Print masters: `logical-topology-a3.pdf`, `physical-floor-a3.pdf`, and
`inter-campus-a3.pdf` are the A3 landscape wall/print versions. The shared
logical and physical figures carry `A-` infrastructure labels and the B-mirror
note; the inter-campus overview is the only both-sites figure.

Layout engines: logical and physical figures use the deterministic Python
isometric renderer under `diagrams/src/topology_scene/`; rack elevations use D2
with TALA.

## Constrained layout

The scene JSON stores intent, not final label coordinates:

- `label_pref` on devices (`left`, `right`, `above`, `below`, `auto`);
- room titles on the top rail;
- `route: {conduits: [...], lane: n}` on links;
- authored conduit polylines in `conduits`;
- fixed annotations for the title, subtitle, legend, and document notes.

`load_scene()` builds the scene, routes links through the conduit graph, then
runs a CP-SAT label solver. The solver chooses one collision-free candidate per
label, keeps device/link labels off cables, keeps pipe labels off their pipes,
and minimises preferred-side and distance cost. Room and pipe labels may cross
cables with a halo where the drawing has no other semantic slot.

`make check` verifies label geometry, conduit containment, link-label presence,
effective A4 font size, and a deterministic scene hash. Do not add manual
`label_pos`, `label_side`, `label_plan`, `screen_via`, or `label_box` values to
these scenes; add a conduit or a label preference instead.

## Document status

Design baseline v1.4 · Implementation Revision r8 · 2026-11-29.
