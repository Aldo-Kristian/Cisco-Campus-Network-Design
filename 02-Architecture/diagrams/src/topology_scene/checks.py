from __future__ import annotations

import hashlib
import json
from collections import Counter

from shapely.geometry import LineString, Point, Polygon, box as shapely_box

from .conduits import validate_scene_routes
from .model import Box, Device, Label, Link, Scene

TARGET_MM = {"a4": (247.0, 170.0), "a3": (400.0, 260.0)}
MIN_FONT_PT = {"a4": 8.0, "a3": 12.0}
MIN_LABEL_ROOM_INSIDE = 0.8
MM_PER_INCH = 25.4
POINTS_PER_INCH = 72.0
PIPE_STROKE_WIDTH = 24.0


def _effective_font_pt(scene: Scene, font_size: float, target: str) -> float:
    limits = TARGET_MM.get(target)
    if limits is None:
        raise ValueError(f"unknown target: {target}")
    target_width, target_height = limits
    scale = min(target_width / scene.width, target_height / scene.height)
    return font_size * scale * (POINTS_PER_INCH / MM_PER_INCH)


def _box_polygon(box: Box) -> Polygon:
    return shapely_box(box.left, box.top, box.right, box.bottom)


def _link_line(scene: Scene, link: Link) -> LineString | None:
    if link.points:
        return LineString(link.points)
    by_id = {device.id: device for device in scene.devices}
    start = by_id.get(link.from_id)
    end = by_id.get(link.to_id)
    if start is None or end is None:
        return None
    return LineString([start.anchor(link.from_anchor), end.anchor(link.to_anchor)])


def _label_issues(scene: Scene, target: str) -> list[str]:
    issues: list[str] = []
    labels: list[tuple[str, Label]] = [(label.id, label) for label in scene.labels]
    for device in scene.devices:
        if not device.label:
            continue
        labels.append(
            (
                f"device:{device.id}",
                Label(
                    id=f"device:{device.id}",
                    text=device.label,
                    box=device.label_box,
                    font_size=device.label_font_size,
                ),
            )
        )
    for link in scene.links:
        if not link.label or link.label_box is None:
            continue
        labels.append(
            (
                f"link:{link.id}",
                Label(
                    id=f"link:{link.id}",
                    text=link.label,
                    box=link.label_box,
                    font_size=link.label_font_size,
                ),
            )
        )
    for pipe in scene.pipes:
        if not pipe.label:
            continue
        labels.append(
            (
                f"pipe:{pipe.id}",
                Label(
                    id=f"pipe:{pipe.id}",
                    text=pipe.label,
                    box=pipe.label_box or Box(0, 0, 0, 0),
                    font_size=pipe.font_size,
                ),
            )
        )

    canvas = Box(0, 0, scene.width, scene.height)
    minimum = MIN_FONT_PT.get(target)
    if minimum is None:
        raise ValueError(f"unknown target: {target}")

    for label_id, label in labels:
        if not canvas.contains(label.box):
            issues.append(f"{label_id}: label is outside canvas")
        if _effective_font_pt(scene, label.font_size, target) < minimum:
            issues.append(
                f"{label_id}: font {label.font_size:g} units is below {minimum:g} pt on {target}"
            )

    for index, (first_id, first) in enumerate(labels):
        for second_id, second in labels[index + 1 :]:
            if first.box.overlaps(second.box, gap=1.0):
                issues.append(f"{first_id}/{second_id}: label overlap")
    for label_id, label in labels:
        for device in scene.devices:
            if label.box.overlaps(device.box, gap=1.0):
                issues.append(f"{label_id}: label covers device {device.id}")
    return issues


def _pipe_bounds_issues(scene: Scene) -> list[str]:
    issues: list[str] = []
    half = PIPE_STROKE_WIDTH / 2
    for pipe in scene.pipes:
        if not pipe.points:
            continue
        xs = [point[0] for point in pipe.points]
        ys = [point[1] for point in pipe.points]
        if (
            min(xs) - half < 0
            or min(ys) - half < 0
            or max(xs) + half > scene.width
            or max(ys) + half > scene.height
        ):
            issues.append(f"pipe:{pipe.id}: pipe extends past the canvas")
    return issues


def _room_issues(scene: Scene) -> list[str]:
    issues: list[str] = []
    rooms = {room.id: room for room in scene.rooms}
    for device in scene.devices:
        if not device.room_id:
            continue
        room = rooms.get(device.room_id)
        if room is None:
            issues.append(f"{device.id}: unknown room {device.room_id}")
            continue
        polygon = Polygon(room.polygon)
        if not polygon.is_valid:
            issues.append(f"{room.id}: invalid room polygon")
            continue
        if not polygon.contains(Point(*device.box.center)):
            issues.append(f"{device.id}: device is outside room {room.id}")
    return issues


def _device_label_room_issues(scene: Scene) -> list[str]:
    issues: list[str] = []
    rooms = {room.id: room for room in scene.rooms}
    devices = {device.id: device for device in scene.devices}
    for label in scene.labels:
        if label.owner_kind != "device":
            continue
        device = devices.get(label.owner_id or "")
        if device is None or not device.room_id:
            continue
        room = rooms.get(device.room_id)
        if room is None:
            continue
        polygon = Polygon(room.polygon)
        if not polygon.is_valid:
            continue
        target = _box_polygon(label.box)
        if target.area <= 0:
            continue
        inside = polygon.intersection(target).area / target.area
        if inside < MIN_LABEL_ROOM_INSIDE:
            issues.append(
                f"{label.id}: label is only {inside:.0%} inside room {room.id}"
            )
    return issues


def _link_issues(scene: Scene) -> list[str]:
    issues: list[str] = []
    devices = {device.id: device for device in scene.devices}
    for link in scene.links:
        if link.from_id not in devices or link.to_id not in devices:
            issues.append(f"{link.id}: unknown link endpoint")
            continue
        line = _link_line(scene, link)
        if line is None:
            issues.append(f"{link.id}: link has no geometry")
            continue
        for device in scene.devices:
            if device.id in {link.from_id, link.to_id}:
                continue
            target = _box_polygon(device.box).buffer(-1.0)
            if not target.is_empty and line.intersects(target):
                issues.append(f"{link.id}: link crosses device {device.id}")
    return issues


def _label_geometry_issues(scene: Scene) -> list[str]:
    issues: list[str] = []
    labels: list[tuple[str, Box, str]] = [
        (label.id, label.box, label.owner_kind) for label in scene.labels
    ]
    for link in scene.links:
        if not link.label:
            continue
        if link.label_box is None:
            issues.append(f"link:{link.id}: label has no box")
            continue
        labels.append((f"link:{link.id}", link.label_box, "link"))
    for pipe in scene.pipes:
        if not pipe.label:
            continue
        if pipe.label_box is None:
            issues.append(f"pipe:{pipe.id}: label has no box")
            continue
        labels.append((f"pipe:{pipe.id}", pipe.label_box, "pipe"))

    links = [
        (link.id, LineString(link.points))
        for link in scene.links
        if len(link.points) >= 2
    ]
    pipes = [
        (pipe.id, LineString(pipe.points))
        for pipe in scene.pipes
        if len(pipe.points) >= 2
    ]
    for label_id, box, kind in labels:
        if kind in {"room", "annotation"}:
            continue
        target = shapely_box(box.left, box.top, box.right, box.bottom)
        if kind in {"device", "link"}:
            for link_id, line in links:
                if line.buffer(3.0).intersects(target):
                    issues.append(f"{label_id}: label overlaps link {link_id}")
        if kind in {"device", "link", "pipe"}:
            for pipe_id, line in pipes:
                if line.buffer(14.0).intersects(target):
                    issues.append(f"{label_id}: label overlaps pipe {pipe_id}")
    return issues


def _room_rail_issues(scene: Scene) -> list[str]:
    rooms = {room.id: room for room in scene.rooms}
    issues: list[str] = []
    for label in scene.labels:
        if label.owner_kind != "room":
            continue
        room = rooms.get(label.owner_id or "")
        if room is None:
            continue
        top = min(point[1] for point in room.polygon)
        if label.box.bottom > top + 2 * label.font_size or label.box.top < top - 120.0:
            issues.append(f"{label.id}: room title is off its top rail")
    return issues


def check_layout(scene: Scene, target: str = "a4") -> list[str]:
    issues = check_scene(scene, target)
    issues.extend(_label_geometry_issues(scene))
    issues.extend(_room_rail_issues(scene))
    issues.extend(validate_scene_routes(scene))
    return issues


def _rounded(value: float) -> float:
    return round(float(value), 3)


def _box_signature(box: Box | None) -> list[float] | None:
    if box is None:
        return None
    return [_rounded(box.x), _rounded(box.y), _rounded(box.w), _rounded(box.h)]


def scene_hash(scene: Scene) -> str:
    payload = {
        "width": scene.width,
        "height": scene.height,
        "rooms": [
            (
                room.id,
                room.label,
                [(_rounded(x), _rounded(y)) for x, y in room.polygon],
                _box_signature(room.label_box),
            )
            for room in scene.rooms
        ],
        "devices": [
            (
                device.id,
                _rounded(device.x),
                _rounded(device.y),
                _rounded(device.w),
                _rounded(device.h),
                device.label_pref,
                _rounded(device.label_font_size),
            )
            for device in scene.devices
        ],
        "links": [
            (
                link.id,
                [(_rounded(x), _rounded(y)) for x, y in link.points],
                link.label,
                _box_signature(link.label_box),
                _rounded(link.label_font_size),
            )
            for link in scene.links
        ],
        "labels": [
            (
                label.id,
                label.text,
                _box_signature(label.box),
                _rounded(label.font_size),
                label.owner_kind,
                label.fixed,
            )
            for label in scene.labels
        ],
        "pipes": [
            (
                pipe.id,
                [(_rounded(x), _rounded(y)) for x, y in pipe.points],
                pipe.label,
                _box_signature(pipe.label_box),
                _rounded(pipe.font_size),
                pipe.label_background,
            )
            for pipe in scene.pipes
        ],
        "conduits": {
            conduit_id: (
                [(_rounded(x), _rounded(y)) for x, y in conduit.points],
                _rounded(conduit.width),
                conduit.lane_count,
                _rounded(conduit.lane_spacing),
            )
            for conduit_id, conduit in sorted(scene.conduits.items())
        },
    }
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(encoded).hexdigest()


def check_scene(scene: Scene, target: str = "a4") -> list[str]:
    issues: list[str] = []
    ids = (
        [room.id for room in scene.rooms]
        + [device.id for device in scene.devices]
        + [link.id for link in scene.links]
        + [label.id for label in scene.labels]
        + [pipe.id for pipe in scene.pipes]
    )
    duplicates = sorted(key for key, count in Counter(ids).items() if count > 1)
    issues.extend(f"{key}: duplicate id" for key in duplicates)
    issues.extend(_pipe_bounds_issues(scene))
    issues.extend(_label_issues(scene, target))
    issues.extend(_room_issues(scene))
    issues.extend(_device_label_room_issues(scene))
    issues.extend(_link_issues(scene))
    return issues
