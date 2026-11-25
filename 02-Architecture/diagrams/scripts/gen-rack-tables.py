#!/usr/bin/env python3
"""Generate LaTeX rack-allocation tables from data/rack-plan.json."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "rack-plan.json"
OUT = ROOT.parent / "generated" / "rack-tables.tex"

SPECIALS = {
    "\\": r"\textbackslash{}",
    "&": r"\&",
    "%": r"\%",
    "#": r"\#",
    "$": r"\$",
    "_": r"\_",
    "{": r"\{",
    "}": r"\}",
}


def tex(value: str) -> str:
    return "".join(SPECIALS.get(char, char) for char in value)


def u_range(device: dict) -> str:
    start = int(device["u"])
    span = int(device["height_u"])
    if span == 1:
        return f"U{start}"
    return f"U{start}--{start + span - 1}"


def table(rack: dict, label: str) -> str:
    lines = [
        r"\begingroup\small",
        rf"\captionof{{table}}{{{tex(rack['title'])}}}\label{{{label}}}",
        r"\begin{tabularx}{\linewidth}{@{}r l l c X@{}}",
        r"\toprule",
        r"\rowcolor{3timalight}\textbf{U} & \textbf{Device} & \textbf{Model / role} & \textbf{Height} & \textbf{Notes}\\",
        r"\midrule",
    ]
    devices = sorted(rack["devices"], key=lambda item: item["u"], reverse=True)
    for device in devices:
        lines.append(
            rf"{u_range(device)} & \texttt{{{tex(device['name'])}}} & "
            rf"{tex(device['model'])} & {device['height_u']}U & {tex(device['note'])}\\"
        )
    lines += [r"\bottomrule", r"\end{tabularx}", r"\endgroup", ""]
    return "\n".join(lines)


def main() -> None:
    plan = json.loads(DATA.read_text())
    racks = plan["racks"]
    if len(racks) != 3:
        raise SystemExit("expected exactly three racks in rack-plan.json")

    parts = [
        "% GENERATED from data/rack-plan.json — do not edit by hand.",
        "% Included by physical-topology.tex section 8.",
        "",
        table(racks[0], "tab:rack-mdf"),
        table(racks[1], "tab:rack-idf-shared"),
        table(racks[2], "tab:rack-idf-faculty"),
    ]
    OUT.write_text("\n".join(parts))
    print(f"wrote {OUT.relative_to(ROOT.parent.parent)}")


if __name__ == "__main__":
    main()
