#!/usr/bin/env python3
"""Generate rack-elevation D2 boards from data/rack-plan.json."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "rack-plan.json"
SRC = ROOT / "src"

UNIT = 40
PAD = 20
FRAME_TOP = 50
FRAME_W = 360
PANEL_W = 320
LABEL_LEFT = 430
LABEL_W = 340
CONTAINER_W = 800
PAGE_W = 820
HEADER_H = 90
RACK_TOP = 100


def d2_escape(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"')


def header() -> str:
    return f"""header: {{
  width: {PAGE_W}
  height: {HEADER_H}
  top: 0
  left: 0
  label: ""
  style: {{ fill: "transparent"; stroke-width: 0 }}
  title: {{ shape: text; width: 800; height: 40; top: 0; left: 10; label: "${{project}} — Rack Elevations"; style: {{ font-size: 26; bold: true; font-color: "#0B3D91" }} }}
  subtitle: {{ shape: text; width: 800; height: 24; top: 42; left: 10; label: "${{baseline}} · ${{edition}} · ${{date}}"; style: {{ font-size: 15; font-color: "#52606D" }} }}
}}"""


def rack(rack_data: dict, key: str) -> str:
    height_u = int(rack_data["height_u"])
    frame_h = height_u * UNIT
    container_h = FRAME_TOP + frame_h + PAD
    lines: list[str] = []
    lines.append(f"  {key}: {{")
    lines.append(f"    width: {CONTAINER_W}")
    lines.append(f"    height: {container_h}")
    lines.append('    label: ""')
    lines.append('    style: { fill: "transparent"; stroke-width: 0 }')
    lines.append(
        f"    title: {{ shape: text; width: {CONTAINER_W}; height: 30; top: 0; left: 0; "
        f'label: "{d2_escape(rack_data["title"])}"; '
        'style: { font-size: 22; bold: true; font-color: "#0B3D91" } }'
    )
    lines.append(
        f"    frame: {{ shape: rectangle; width: {FRAME_W}; height: {frame_h}; "
        f'top: {FRAME_TOP}; left: 50; label: ""; '
        'style: { fill: "#F9FAFB"; stroke: "#374151"; stroke-width: 2 } }'
    )

    for u in range(height_u, 1, -2):
        top = FRAME_TOP + (height_u - u) * UNIT + (UNIT - 14) // 2
        lines.append(
            f"    u{u}: {{ shape: text; width: 45; height: 14; top: {top}; left: 0; "
            f'label: "U{u}"; style: {{ font-size: 14; font-color: "#52606D" }} }}'
        )

    u1_top = FRAME_TOP + (height_u - 1) * UNIT + (UNIT - 14) // 2
    lines.append(
        f"    u1: {{ shape: text; width: 45; height: 14; top: {u1_top}; left: 0; "
        'label: "U1"; style: { font-size: 14; font-color: "#52606D" } }'
    )
    lines.append(
        f"    front: {{ shape: text; width: 80; height: 16; top: {FRAME_TOP + frame_h - 18}; left: 160; "
        'label: "FRONT"; style: { font-size: 10; font-color: "#52606D" } }'
    )

    devices = sorted(rack_data["devices"], key=lambda item: item["u"], reverse=True)
    lowest = min(int(item["u"]) for item in devices)
    if lowest > 1:
        spare_top = FRAME_TOP + (height_u - 5) * UNIT
        lines.append(
            f"    spare: {{ shape: text; width: 300; height: 20; top: {spare_top}; left: 80; "
            f'label: "SPARE U1–U{lowest - 1}"; style: {{ font-size: 12; font-color: "#94A3B8" }} }}'
        )
    for index, device in enumerate(devices):
        start = int(device["u"])
        span = int(device["height_u"])
        top = FRAME_TOP + (height_u - (start + span - 1)) * UNIT + 2
        panel_h = span * UNIT - 4
        u_label = f"U{start}" if span == 1 else f"U{start}-{start + span - 1}"
        lines.append(
            f'    dev{index}: {{ shape: image; label: ""; icon: ../assets/panels/{device["panel"]}; '
            f"width: {PANEL_W}; height: {panel_h}; top: {top}; left: 70 }}"
        )
        name = d2_escape(device["name"])
        if span == 1:
            lines.append(
                f"    lbl{index}: {{ shape: text; width: {LABEL_W}; height: 24; "
                f'top: {top + 6}; left: {LABEL_LEFT}; label: "{u_label} · {name}"; '
                'style: { font-size: 18; font-color: "#1F2933" } }'
            )
        else:
            block_h = 44
            name_top = top + max(4, (panel_h - block_h) // 2)
            model_top = name_top + 22
            lines.append(
                f"    lbl{index}a: {{ shape: text; width: {LABEL_W}; height: 22; "
                f'top: {name_top}; left: {LABEL_LEFT}; label: "{u_label} · {name}"; '
                'style: { font-size: 18; font-color: "#1F2933" } }'
            )
            lines.append(
                f"    lbl{index}b: {{ shape: text; width: {LABEL_W}; height: 22; "
                f'top: {model_top}; left: {LABEL_LEFT}; label: "{d2_escape(device["model"])}"; '
                'style: { font-size: 18; font-color: "#1F2933" } }'
            )

    lines.append("  }")
    return "\n".join(lines)


def main() -> None:
    plan = json.loads(DATA.read_text())
    racks = plan["racks"]
    if len(racks) != 3:
        raise SystemExit("expected exactly three racks in rack-plan.json")

    files = {
        "mdf": "rack-mdf.d2",
        "idf-shared": "rack-idf-shared.d2",
        "idf-faculty": "rack-faculty.d2",
    }
    for rack_data in racks:
        key = rack_data["id"].replace("-", "_")
        height_u = int(rack_data["height_u"])
        content = f"""# GENERATED from data/rack-plan.json — do not edit by hand.
...@lib/style
...@lib/inventory

vars: {{ d2-config: {{ layout-engine: tala }} }}

racks: {{
  width: {CONTAINER_W}
  height: {FRAME_TOP + height_u * UNIT + PAD}
  grid-columns: 1
  label: ""
  style: {{ fill: "transparent"; stroke-width: 0 }}
{rack(rack_data, key)}
}}
"""
        (SRC / files[rack_data["id"]]).write_text(content)
        print(f"wrote src/{files[rack_data['id']]}")


if __name__ == "__main__":
    main()
