from __future__ import annotations

import json
from pathlib import Path

from .conduits import route_link
from .model import Box, Conduit, Device, Label, Link, Pipe, RouteSpec, Scene
from .text import text_box as _text_box

SCENE_DIR = Path(__file__).resolve().parents[2] / "scene"


def _load(name: str) -> dict:
    return json.loads((SCENE_DIR / name).read_text())


def _make_label(
    label_id: str,
    text: str,
    pos: tuple[float, float],
    font_size: float,
    color: str = "#1F2933",
    anchor: str = "start",
    bold: bool = False,
    fixed: bool = False,
) -> Label:
    return Label(
        id=label_id,
        text=text,
        box=_text_box(pos, text, font_size, anchor, bold),
        font_size=font_size,
        color=color,
        anchor=anchor,
        bold=bold,
        fixed=fixed,
    )


def _device_seed(
    device: Device,
    text: str,
    preferred: str,
    font_size: float = 22,
) -> Label:
    probe = _text_box((0, 0), text, font_size, "middle")
    center_x = device.x + device.w / 2
    center_y = device.y + device.h / 2
    if preferred == "left":
        center = (device.x - 10 - probe.w / 2, center_y)
    elif preferred == "right":
        center = (device.box.right + 10 + probe.w / 2, center_y)
    elif preferred == "above":
        center = (center_x, device.y - 10 - probe.h / 2)
    else:
        center = (center_x, device.box.bottom + 10 + probe.h / 2)
    box = Box(center[0] - probe.w / 2, center[1] - probe.h / 2, probe.w, probe.h)
    device.label_box = box
    device.label_font_size = font_size
    return Label(
        id=f"lbl-{device.id}",
        text=text,
        box=box,
        font_size=font_size,
        anchor="middle",
        owner_id=device.id,
        owner_kind="device",
        preferred_side=preferred,
    )


def _conduits(layout: dict) -> dict[str, Conduit]:
    conduits: dict[str, Conduit] = {}
    for conduit_id, item in layout.get("conduits", {}).items():
        conduits[conduit_id] = Conduit(
            id=conduit_id,
            points=[tuple(map(float, point)) for point in item["points"]],
            width=float(item.get("width", 24)),
            lane_count=int(item.get("lane_count", 1)),
            lane_spacing=float(item.get("lane_spacing", 8)),
            allowed_kinds=list(item.get("allowed_kinds", [])),
        )
    return conduits


def _route(item: dict) -> RouteSpec | None:
    route = item.get("route")
    if not route:
        return None
    conduit_ids = list(route.get("conduits") or [])
    if route.get("conduit"):
        conduit_ids = [route["conduit"]]
    return RouteSpec(
        conduits=conduit_ids,
        lane=int(route.get("lane", 0)),
        entry=tuple(route["entry"]) if route.get("entry") else None,
        exit=tuple(route["exit"]) if route.get("exit") else None,
    )


def build_scene() -> Scene:
    layout = _load("logical.json")
    facts = _load("devices.json")
    conduits = _conduits(layout)

    devices: list[Device] = []
    labels: list[Label] = []
    for item in layout["devices"]:
        x, y = item["screen"]
        width = item["w"]
        height = item["h"]
        facts_item = facts[item["id"]]
        model = facts_item.get("model", "")
        show_model = bool(model) and (
            item["icon"] in {"l3-switch.svg", "l2-switch.svg"}
            or item["id"] == "EDGE-R1"
        )
        text = facts_item.get("short_name") or facts_item["name"]
        if show_model:
            text = f"{text}\n{model}"
        preferred = item.get("label_pref", "auto")
        device = Device(
            id=item["id"],
            icon=item["icon"],
            room_id="",
            x=x - width / 2,
            y=y - height,
            w=width,
            h=height,
            label="",
            label_box=Box(x - width / 2, y - height, width, height),
            label_pref=preferred,
        )
        if preferred != "none":
            labels.append(_device_seed(device, text, preferred))
        devices.append(device)

    by_id = {device.id: device for device in devices}
    links: list[Link] = []
    for item in layout["links"]:
        route = _route(item)
        link = Link(
            id=item["id"],
            from_id=item["from"],
            to_id=item["to"],
            from_anchor=item.get("from_anchor", "center"),
            to_anchor=item.get("to_anchor", "center"),
            kind=item["kind"],
            label=item.get("label") or None,
            label_box=None,
            overpass=bool(item.get("overpass", False)),
            route=route,
        )
        link.points = route_link(link, by_id, conduits)
        links.append(link)

    pipes = [
        Pipe(
            id=item["id"],
            points=[tuple(map(float, point)) for point in item["points"]],
            label=item.get("label", ""),
            label_box=None,
            font_size=float(item.get("font_size", 22)),
            label_background=bool(item.get("label_background", False)),
        )
        for item in layout.get("pipes", [])
    ]

    for item in layout.get("annotations", []):
        labels.append(
            _make_label(
                item["id"],
                item["text"],
                item["pos"],
                item["font_size"],
                color=item.get("color", "#1F2933"),
                bold=item.get("bold", False),
                fixed=True,
            )
        )

    return Scene(
        width=layout["width"],
        height=layout["height"],
        devices=devices,
        links=links,
        labels=labels,
        pipes=pipes,
        conduits=conduits,
    )
