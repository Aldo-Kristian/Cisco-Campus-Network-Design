from __future__ import annotations

import json
from pathlib import Path

from .conduits import route_link
from .model import Box, Device, Label, Link, Room, Scene
from .text import text_box as _text_box

SCENE_DIR = Path(__file__).resolve().parents[2] / "scene"

MARGIN_X = 60
TITLE_Y = 38
TITLE_FONT_SIZE = 40
SUBTITLE_Y = 96
SUBTITLE_FONT_SIZE = 22
NOTES_Y = 812
NOTE_LINE_HEIGHT = 30
NOTE_FONT_SIZE = 22
DEVICE_FONT_SIZE = 22
ROOM_FONT_SIZE = 26
ROOM_INSET = 8
LABEL_GAP = 10


def _load(name: str) -> dict:
    return json.loads((SCENE_DIR / name).read_text())


def _make_label(
    label_id: str,
    text: str,
    pos: tuple[float, float],
    font_size: float,
    color: str = "#1F2933",
    bold: bool = False,
) -> Label:
    return Label(
        id=label_id,
        text=text,
        box=_text_box(pos, text, font_size, "start", bold),
        font_size=font_size,
        color=color,
        anchor="start",
        bold=bold,
        fixed=True,
    )


def _room_seed(room: Room, text: str) -> Label:
    top = min(point[1] for point in room.polygon)
    xs = [point[0] for point in room.polygon]
    box = _text_box(
        ((min(xs) + max(xs)) / 2, top + ROOM_INSET),
        text,
        ROOM_FONT_SIZE,
        "middle",
        True,
    )
    room.label_font_size = ROOM_FONT_SIZE
    return Label(
        id=f"room-{room.id}",
        text=text,
        box=box,
        font_size=ROOM_FONT_SIZE,
        color="#1F3A3A",
        anchor="middle",
        bold=True,
        owner_id=room.id,
        owner_kind="room",
    )


def _device_seed(device: Device, text: str, preferred: str) -> Label:
    probe = _text_box((0, 0), text, DEVICE_FONT_SIZE, "middle")
    center_x = device.x + device.w / 2
    center_y = device.y + device.h / 2
    if preferred == "left":
        center = (device.x - LABEL_GAP - probe.w / 2, center_y)
    elif preferred == "right":
        center = (device.box.right + LABEL_GAP + probe.w / 2, center_y)
    elif preferred == "above":
        center = (center_x, device.y - LABEL_GAP - probe.h / 2)
    else:
        center = (center_x, device.box.bottom + LABEL_GAP + probe.h / 2)
    box = Box(center[0] - probe.w / 2, center[1] - probe.h / 2, probe.w, probe.h)
    device.label_box = box
    device.label_font_size = DEVICE_FONT_SIZE
    return Label(
        id=f"lbl-{device.id}",
        text=text,
        box=box,
        font_size=DEVICE_FONT_SIZE,
        anchor="middle",
        owner_id=device.id,
        owner_kind="device",
        preferred_side=preferred,
    )


def build_scene() -> Scene:
    layout = _load("inter-campus.json")

    rooms: list[Room] = []
    labels: list[Label] = []
    for item in layout["rooms"]:
        room = Room(
            id=item["id"],
            label="",
            polygon=[tuple(map(float, point)) for point in item["polygon"]],
            fill=item.get("fill", "#EEF7F6"),
            stroke=item.get("stroke", "#6BB7B3"),
        )
        rooms.append(room)
        labels.append(_room_seed(room, item["label"]))

    devices: list[Device] = []
    for item in layout["devices"]:
        x, baseline = item["screen"]
        width = item["w"]
        height = item["h"]
        preferred = item.get("label_pref", "auto")
        device = Device(
            id=item["id"],
            icon=item["icon"],
            room_id=item.get("room", ""),
            x=x - width / 2,
            y=baseline - height,
            w=width,
            h=height,
            label="",
            label_box=Box(x - width / 2, baseline - height, width, height),
            label_pref=preferred,
        )
        devices.append(device)
        if item.get("label") and preferred != "none":
            labels.append(_device_seed(device, item["label"], preferred))

    by_id = {device.id: device for device in devices}
    links: list[Link] = []
    for item in layout["links"]:
        link = Link(
            id=item["id"],
            from_id=item["from"],
            to_id=item["to"],
            from_anchor=item.get("from_anchor", "center"),
            to_anchor=item.get("to_anchor", "center"),
            kind=item["kind"],
            label=item.get("label") or None,
        )
        link.points = route_link(link, by_id, {})
        links.append(link)

    labels.append(
        _make_label(
            "title",
            layout["title"],
            (MARGIN_X, TITLE_Y),
            TITLE_FONT_SIZE,
            color="#0B3D91",
            bold=True,
        )
    )
    labels.append(
        _make_label(
            "subtitle",
            layout["subtitle"],
            (MARGIN_X + 2, SUBTITLE_Y),
            SUBTITLE_FONT_SIZE,
            color="#52606D",
        )
    )
    for index, item in enumerate(layout["notes"]):
        labels.append(
            _make_label(
                item["id"],
                item["text"],
                (MARGIN_X, NOTES_Y + index * NOTE_LINE_HEIGHT),
                NOTE_FONT_SIZE,
                color="#334155",
            )
        )

    return Scene(
        width=layout["width"],
        height=layout["height"],
        rooms=rooms,
        devices=devices,
        links=links,
        labels=labels,
    )
