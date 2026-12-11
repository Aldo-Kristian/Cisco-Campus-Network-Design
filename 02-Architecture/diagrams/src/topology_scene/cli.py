from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

from .checks import check_layout
from .model import Box, Device, Label, Link, Pipe, Room, Scene
from .svg import render_scene


def _package_root() -> Path:
    return Path(__file__).resolve().parents[2]


def _box(value: list[float] | None) -> Box | None:
    if value is None:
        return None
    x, y, w, h = value
    return Box(float(x), float(y), float(w), float(h))


def scene_from_dict(data: dict) -> Scene:
    rooms = [
        Room(
            id=item["id"],
            label=item.get("label", ""),
            polygon=[tuple(map(float, point)) for point in item.get("polygon", [])],
            fill=item.get("fill", "#E6F2F2"),
            stroke=item.get("stroke", "#64748B"),
            label_box=_box(item.get("label_box")),
        )
        for item in data.get("rooms", [])
    ]
    devices = [
        Device(
            id=item["id"],
            icon=item.get("icon", ""),
            room_id=item.get("room", ""),
            x=float(item["x"]),
            y=float(item["y"]),
            w=float(item["w"]),
            h=float(item["h"]),
            label=item.get("label", ""),
            label_box=_box(item.get("label_box"))
            or Box(item["x"], item["y"], item["w"], item["h"]),
            z=float(item.get("z", 0)),
            anchors={
                name: tuple(map(float, point))
                for name, point in item.get("anchors", {}).items()
            },
            label_font_size=float(item.get("label_font_size", 20)),
        )
        for item in data.get("devices", [])
    ]
    links = [
        Link(
            id=item["id"],
            from_id=item["from"],
            to_id=item["to"],
            from_anchor=item.get("from_anchor", "center"),
            to_anchor=item.get("to_anchor", "center"),
            kind=item.get("kind", "cable"),
            label=item.get("label"),
            points=[tuple(map(float, point)) for point in item.get("points", [])],
            label_box=_box(item.get("label_box")),
            overpass=bool(item.get("overpass", False)),
        )
        for item in data.get("links", [])
    ]
    labels = [
        Label(
            id=item["id"],
            text=item["text"],
            box=_box(item["box"]) or Box(0, 0, 0, 0),
            font_size=float(item.get("font_size", 20)),
            color=item.get("color", "#1F2933"),
            anchor=item.get("anchor", "start"),
        )
        for item in data.get("labels", [])
    ]
    pipes = [
        Pipe(
            id=item["id"],
            points=[tuple(map(float, point)) for point in item.get("points", [])],
            label=item.get("label", ""),
            label_box=_box(item.get("label_box")),
            font_size=float(item.get("font_size", 20)),
            label_background=bool(item.get("label_background", False)),
        )
        for item in data.get("pipes", [])
    ]
    return Scene(
        width=int(data["width"]),
        height=int(data["height"]),
        rooms=rooms,
        devices=devices,
        links=links,
        labels=labels,
        pipes=pipes,
    )


def load_scene(name: str) -> Scene:
    if name == "physical-floor":
        from .labels import solve_labels
        from .physical import build_scene

        return solve_labels(build_scene())
    if name == "logical":
        from .labels import solve_labels
        from .logical import build_scene

        return solve_labels(build_scene())
    if name == "inter-campus":
        from .intercampus import build_scene
        from .labels import solve_labels

        return solve_labels(build_scene())
    path = _package_root() / "scene" / f"{name}.json"
    return scene_from_dict(json.loads(path.read_text()))


PNG_WIDTH = {"a4": 3508, "a3": 4961}
OUTPUT_NAMES = {"logical": "logical-topology", "inter-campus": "inter-campus"}
SCENE_CHOICES = ("logical", "physical-floor", "inter-campus")


def _convert(svg_path: Path, formats: list[str], target: str) -> None:
    for fmt in formats:
        if fmt == "svg":
            continue
        output = svg_path.with_suffix(f".{fmt}")
        command = ["rsvg-convert", "-f", fmt, "-o", str(output), str(svg_path)]
        if fmt == "png":
            command = [
                "rsvg-convert",
                "-f",
                "png",
                "-w",
                str(PNG_WIDTH[target]),
                "-o",
                str(output),
                str(svg_path),
            ]
        subprocess.run(command, check=True)


def _render(args: argparse.Namespace) -> int:
    scene = load_scene(args.scene)
    issues = check_layout(scene, target=args.target)
    if issues:
        for issue in issues:
            print(issue)
        return 1

    output_name = OUTPUT_NAMES.get(args.scene, args.scene)
    out_base = (
        Path(args.out) if args.out else _package_root() / "rendered" / output_name
    )
    out_base.parent.mkdir(parents=True, exist_ok=True)
    svg_path = out_base.with_suffix(".svg")
    svg_path.write_text(render_scene(scene))
    _convert(
        svg_path,
        [item.strip() for item in args.formats.split(",") if item.strip()],
        args.target,
    )
    return 0


def _check(args: argparse.Namespace) -> int:
    issues = check_layout(load_scene(args.scene), target=args.target)
    for issue in issues:
        print(issue)
    return 1 if issues else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="topology-scene")
    subparsers = parser.add_subparsers(dest="command", required=True)

    render_parser = subparsers.add_parser("render")
    render_parser.add_argument("--scene", required=True, choices=SCENE_CHOICES)
    render_parser.add_argument("--formats", default="svg,pdf,png")
    render_parser.add_argument("--out")
    render_parser.add_argument("--target", default="a4", choices=["a4", "a3"])
    render_parser.set_defaults(func=_render)

    check_parser = subparsers.add_parser("check")
    check_parser.add_argument("--scene", required=True, choices=SCENE_CHOICES)
    check_parser.add_argument("--target", default="a4", choices=["a4", "a3"])
    check_parser.set_defaults(func=_check)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
