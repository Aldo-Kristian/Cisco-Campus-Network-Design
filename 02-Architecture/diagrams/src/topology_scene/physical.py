from __future__ import annotations

import json
from pathlib import Path

from .conduits import route_link
from .model import Box, Conduit, Device, Label, Link, Room, RouteSpec, Scene
from .text import text_box as _text_box

SCENE_DIR = Path(__file__).resolve().parents[2] / "scene"
WALL_HEIGHT = 14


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
    owner_id: str | None = None,
    owner_kind: str = "annotation",
    preferred_side: str = "auto",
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
        owner_id=owner_id,
        owner_kind=owner_kind,
        preferred_side=preferred_side,
        fixed=fixed,
    )


def _room_polygon(plan: list[float], project) -> list[tuple[float, float]]:
    x, y, width, height = plan
    return [
        project(x, y),
        project(x + width, y),
        project(x + width, y + height),
        project(x, y + height),
    ]


def _wall_rooms(room_id: str, polygon: list[tuple[float, float]]) -> list[Room]:
    p0, p1, _, p3 = polygon
    top = [
        p0,
        p1,
        (p1[0], p1[1] - WALL_HEIGHT),
        (p0[0], p0[1] - WALL_HEIGHT),
    ]
    left = [
        p0,
        (p0[0], p0[1] - WALL_HEIGHT),
        (p3[0], p3[1] - WALL_HEIGHT),
        p3,
    ]
    return [
        Room(f"wall-{room_id}-top", "", top, fill="#B7E4DF", stroke="#6BB7B3"),
        Room(f"wall-{room_id}-left", "", left, fill="#9FD8D3", stroke="#6BB7B3"),
    ]


def _device_seed(
    device: Device,
    text: str,
    preferred: str,
    font_size: float = 20,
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


def _room_seed(room: Room, text: str, font_size: float) -> Label:
    top = min(point[1] for point in room.polygon)
    top_xs = [point[0] for point in room.polygon if abs(point[1] - top) <= 1.0]
    if len(top_xs) < 2:
        top_xs = [point[0] for point in room.polygon]
    center_x = (min(top_xs) + max(top_xs)) / 2
    box = _text_box((center_x, top + 6), text, font_size, "middle", True)
    return Label(
        id=f"room-{room.id}",
        text=text,
        box=box,
        font_size=font_size,
        color="#1F3A3A",
        anchor="middle",
        bold=True,
        owner_id=room.id,
        owner_kind="room",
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
    layout = _load("physical-floor.json")
    facts = _load("devices.json")
    origin_x, origin_y = layout["origin"]
    skew_x, skew_y = layout["skew"]

    def project(x: float, y: float) -> tuple[float, float]:
        return (origin_x + x + y * skew_x, origin_y + y * skew_y)

    conduits = _conduits(layout)

    rooms: list[Room] = []
    floor_polygon = _room_polygon([0, 0, 1100, 1000], project)
    rooms.append(
        Room(
            "slab",
            "",
            [(x, y + 18) for x, y in floor_polygon],
            fill="#D5E1E6",
            stroke="none",
        )
    )
    rooms.append(Room("floor", "", floor_polygon, fill="#F8FCFB", stroke="#94A3B8"))

    labels: list[Label] = []
    for item in layout["rooms"]:
        if "screen_polygon" in item:
            polygon = [tuple(point) for point in item["screen_polygon"]]
        else:
            polygon = _room_polygon(item["plan"], project)
        room = Room(
            item["id"],
            "",
            polygon,
            fill=item.get("fill", "#EEF7F6"),
            stroke="#6BB7B3",
            label_rail=item.get("label_rail", "top"),
            label_font_size=float(item.get("font_size", 22)),
        )
        rooms.append(room)
        if item.get("label"):
            labels.append(_room_seed(room, item["label"], room.label_font_size))
        rooms.extend(_wall_rooms(item["id"], polygon))

    devices: list[Device] = []
    for item in layout["devices"]:
        if "screen" in item:
            x, y = item["screen"]
        else:
            x, y = project(*item["plan"])
        width = item["w"]
        height = item["h"]
        facts_item = facts[item["id"]]
        model = facts_item.get("model", "")
        show_model = bool(model) and (
            item["icon"] in {"l3-switch.svg", "l2-switch.svg"}
            or item["id"].endswith("EDGE-R1")
        )
        text = item.get("label_text")
        if not text:
            text = facts_item["name"]
            if show_model:
                text = f"{text}\n{model}"
        preferred = item.get("label_pref", "auto")
        device = Device(
            id=item["id"],
            icon=item["icon"],
            room_id=item.get("room", ""),
            x=x - width / 2,
            y=y - height,
            w=width,
            h=height,
            label="",
            label_box=Box(x - width / 2, y - height, width, height),
            label_pref=preferred,
        )
        device.anchors = {
            "top-left": (device.x + 12, device.y),
            "top-right": (device.x + device.w - 12, device.y),
            "bottom-left": (device.x + 12, device.y + device.h),
            "bottom-right": (device.x + device.w - 12, device.y + device.h),
        }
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
        rooms=rooms,
        devices=devices,
        links=links,
        labels=labels,
        conduits=conduits,
    )
