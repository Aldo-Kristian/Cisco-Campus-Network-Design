from __future__ import annotations

import math
from dataclasses import dataclass, field

from ortools.sat.python import cp_model
from shapely.geometry import LineString, box as shapely_box

from .model import Box, Device, Label, Link, Pipe, Room, Scene
from .text import text_box

DEVICE_GAPS = (8.0, 16.0, 28.0, 44.0)
LINE_OFFSETS = (18.0, 30.0, 44.0, 60.0)
SIDES = ("left", "right", "above", "below")
ROOM_FRACTIONS = (0.5, 0.33, 0.67)
ROOM_INSET = 6.0
ROOM_ABOVE_GAPS = (6.0, 18.0, 32.0, 48.0)
CANVAS_MARGIN = 4.0
DEVICE_CLEARANCE = 4.0
LABEL_CLEARANCE = 1.0
CP_PAD = 0.5
LINK_CLEARANCE = 3.0
PIPE_CLEARANCE = 14.0
LINK_FONT_SIZE = 22.0
SOLVER_SCALE = 10
CANDIDATE_COST = 250


class LabelPlacementError(ValueError):
    pass


@dataclass(frozen=True)
class LabelSpec:
    id: str
    text: str
    owner_id: str
    owner_kind: str
    font_size: float
    box: Box
    preferred_side: str = "auto"
    fixed: bool = False
    bold: bool = False


@dataclass(frozen=True)
class LabelPlacement:
    label_id: str
    box: Box
    cost: float
    leader: list[tuple[float, float]] = field(default_factory=list)


def _box_at(
    center: tuple[float, float],
    text: str,
    font_size: float,
    bold: bool = False,
) -> Box:
    probe = text_box((0, 0), text, font_size, "middle", bold)
    return Box(
        center[0] - probe.w / 2,
        center[1] - probe.h / 2,
        probe.w,
        probe.h,
    )


def _dedupe(boxes: list[Box]) -> list[Box]:
    seen: set[tuple[float, float, float, float]] = set()
    unique: list[Box] = []
    for box in boxes:
        key = (round(box.x, 1), round(box.y, 1), round(box.w, 1), round(box.h, 1))
        if key in seen:
            continue
        seen.add(key)
        unique.append(box)
    return unique


def _preferred_side(device: Device, box: Box) -> str:
    cx, cy = box.center
    dx = cx - (device.x + device.w / 2)
    dy = cy - (device.y + device.h / 2)
    if abs(dx) >= abs(dy):
        return "right" if dx >= 0 else "left"
    return "below" if dy >= 0 else "above"


def _side_order(spec: LabelSpec, device: Device) -> list[str]:
    preferred = spec.preferred_side
    if preferred not in SIDES:
        preferred = _preferred_side(device, spec.box)
    return [preferred, *(side for side in SIDES if side != preferred)]


def _device_candidates(spec: LabelSpec, device: Device) -> list[Box]:
    boxes: list[Box] = []
    center_x = device.x + device.w / 2
    center_y = device.y + device.h / 2
    for side in _side_order(spec, device):
        for gap in DEVICE_GAPS:
            if side == "left":
                center = (device.x - gap - spec.box.w / 2, center_y)
            elif side == "right":
                center = (device.box.right + gap + spec.box.w / 2, center_y)
            elif side == "above":
                center = (center_x, device.y - gap - spec.box.h / 2)
            else:
                center = (center_x, device.box.bottom + gap + spec.box.h / 2)
            boxes.append(_box_at(center, spec.text, spec.font_size, spec.bold))
    for horizontal in ("right", "left"):
        for vertical in ("below", "above"):
            for gap in (DEVICE_GAPS[0], DEVICE_GAPS[1], DEVICE_GAPS[2]):
                corner_x = (
                    device.box.right + gap + spec.box.w / 2
                    if horizontal == "right"
                    else device.x - gap - spec.box.w / 2
                )
                corner_y = (
                    device.box.bottom + gap + spec.box.h / 2
                    if vertical == "below"
                    else device.y - gap - spec.box.h / 2
                )
                boxes.append(
                    _box_at(
                        (corner_x, corner_y),
                        spec.text,
                        spec.font_size,
                        spec.bold,
                    )
                )
    return _dedupe(boxes)


def _room_candidates(spec: LabelSpec, room: Room) -> list[Box]:
    ys = [point[1] for point in room.polygon]
    top = min(ys)
    top_xs = [x for x, y in room.polygon if abs(y - top) <= 1.0]
    if len(top_xs) >= 2:
        left, right = min(top_xs), max(top_xs)
    else:
        xs = [point[0] for point in room.polygon]
        left, right = min(xs), max(xs)
    boxes: list[Box] = []
    for fraction in ROOM_FRACTIONS:
        center_x = left + (right - left) * fraction
        inside = (center_x, top + ROOM_INSET + spec.box.h / 2)
        boxes.append(_box_at(inside, spec.text, spec.font_size, spec.bold))
        for gap in ROOM_ABOVE_GAPS:
            above = (center_x, top - gap - spec.box.h / 2)
            boxes.append(_box_at(above, spec.text, spec.font_size, spec.bold))
    return _dedupe(boxes)


def _line_candidates(
    text: str,
    font_size: float,
    points: list[tuple[float, float]],
    old: Box | None,
    bold: bool = False,
) -> list[Box]:
    probe = _box_at((0, 0), text, font_size, bold)
    boxes: list[Box] = []
    segments = sorted(
        zip(points, points[1:]),
        key=lambda pair: math.dist(pair[0], pair[1]),
        reverse=True,
    )
    for start, end in segments:
        dx = end[0] - start[0]
        dy = end[1] - start[1]
        length = (dx * dx + dy * dy) ** 0.5
        if length < 1:
            continue
        normal = (-dy / length, dx / length)
        half_span = probe.w / 2 if abs(normal[0]) > abs(normal[1]) else probe.h / 2
        offsets = tuple(half_span + gap for gap in LINE_OFFSETS)
        for fraction in (0.5, 0.35, 0.65):
            mid = (start[0] + dx * fraction, start[1] + dy * fraction)
            for offset in offsets:
                for sign in (1, -1):
                    center = (
                        mid[0] + normal[0] * offset * sign,
                        mid[1] + normal[1] * offset * sign,
                    )
                    boxes.append(_box_at(center, text, font_size, bold))
    if old is not None:
        boxes.append(old)
    return _dedupe(boxes)


def generate_candidates(scene: Scene, spec: LabelSpec) -> list[Box]:
    if spec.fixed or spec.owner_kind == "annotation":
        return [spec.box]
    if spec.owner_kind == "device":
        device = next(
            (item for item in scene.devices if item.id == spec.owner_id), None
        )
        return _device_candidates(spec, device) if device is not None else [spec.box]
    if spec.owner_kind == "room":
        room = next((item for item in scene.rooms if item.id == spec.owner_id), None)
        return _room_candidates(spec, room) if room is not None else [spec.box]
    if spec.owner_kind == "link":
        link = next((item for item in scene.links if item.id == spec.owner_id), None)
        if link is None:
            return [spec.box]
        return _line_candidates(
            spec.text, spec.font_size, link.points, spec.box, spec.bold
        )
    if spec.owner_kind == "pipe":
        pipe = next((item for item in scene.pipes if item.id == spec.owner_id), None)
        if pipe is None:
            return [spec.box]
        return _line_candidates(
            spec.text, spec.font_size, pipe.points, spec.box, spec.bold
        )
    return [spec.box]


def _midpoint(points: list[tuple[float, float]]) -> tuple[float, float]:
    if not points:
        return (0.0, 0.0)
    if len(points) == 1:
        return points[0]
    lengths: list[float] = []
    total = 0.0
    for start, end in zip(points, points[1:]):
        length = math.dist(start, end)
        lengths.append(length)
        total += length
    target = total / 2
    running = 0.0
    for start, end, length in zip(points, points[1:], lengths):
        if running + length >= target:
            fraction = (target - running) / length if length else 0.0
            return (
                start[0] + (end[0] - start[0]) * fraction,
                start[1] + (end[1] - start[1]) * fraction,
            )
        running += length
    return points[-1]


def _label_spec(label: Label) -> LabelSpec:
    return LabelSpec(
        id=label.id,
        text=label.text,
        owner_id=label.owner_id or "",
        owner_kind=label.owner_kind,
        font_size=label.font_size,
        box=label.box,
        preferred_side=label.preferred_side,
        fixed=label.fixed or label.owner_kind == "annotation",
        bold=label.bold,
    )


def _scene_specs(
    scene: Scene,
) -> tuple[list[LabelSpec], dict[str, Label | Link | Pipe]]:
    specs = [_label_spec(label) for label in scene.labels]
    owners: dict[str, Label | Link | Pipe] = {label.id: label for label in scene.labels}
    for link in scene.links:
        if not link.label:
            continue
        box = link.label_box
        if box is None:
            anchor = _midpoint(link.points)
            box = text_box(anchor, link.label, LINK_FONT_SIZE, "middle")
        spec_id = f"link:{link.id}"
        specs.append(
            LabelSpec(
                id=spec_id,
                text=link.label,
                owner_id=link.id,
                owner_kind="link",
                font_size=LINK_FONT_SIZE,
                box=box,
            )
        )
        owners[spec_id] = link
    for pipe in scene.pipes:
        if not pipe.label:
            continue
        box = pipe.label_box
        if box is None:
            anchor = _midpoint(pipe.points)
            box = text_box(anchor, pipe.label, pipe.font_size, "middle")
        spec_id = f"pipe:{pipe.id}"
        specs.append(
            LabelSpec(
                id=spec_id,
                text=pipe.label,
                owner_id=pipe.id,
                owner_kind="pipe",
                font_size=pipe.font_size,
                box=box,
            )
        )
        owners[spec_id] = pipe
    return specs, owners


def _blocked(
    scene: Scene,
    box: Box,
    fixed_boxes: list[Box],
    allow_links: bool = False,
    allow_pipes: bool = False,
) -> bool:
    if box.left < CANVAS_MARGIN or box.top < CANVAS_MARGIN:
        return True
    if (
        box.right > scene.width - CANVAS_MARGIN
        or box.bottom > scene.height - CANVAS_MARGIN
    ):
        return True
    for device in scene.devices:
        if box.overlaps(device.box, DEVICE_CLEARANCE):
            return True
    for other in fixed_boxes:
        if box.overlaps(other, LABEL_CLEARANCE):
            return True
    target = shapely_box(box.left, box.top, box.right, box.bottom)
    if not allow_links:
        for link in scene.links:
            if len(link.points) < 2:
                continue
            if LineString(link.points).buffer(LINK_CLEARANCE).intersects(target):
                return True
    if not allow_pipes:
        for pipe in scene.pipes:
            if len(pipe.points) < 2:
                continue
            if LineString(pipe.points).buffer(PIPE_CLEARANCE).intersects(target):
                return True
    return False


def _interval(
    model: cp_model.CpModel,
    box: Box,
    axis: str,
    name: str,
    present: cp_model.IntVar | None = None,
    pad: float | None = None,
) -> cp_model.IntervalVar:
    if pad is None:
        pad = CP_PAD
    position, extent = (box.x, box.w) if axis == "x" else (box.y, box.h)
    start = round((position - pad) * SOLVER_SCALE)
    size = max(1, round((extent + 2 * pad) * SOLVER_SCALE))
    if present is None:
        return model.new_interval_var(start, size, start + size, name)
    return model.new_optional_interval_var(start, size, start + size, present, name)


def solve_labels(scene: Scene) -> Scene:
    specs, owners = _scene_specs(scene)
    fixed = [spec for spec in specs if spec.fixed]
    movable = [spec for spec in specs if not spec.fixed]
    fixed_boxes = [spec.box for spec in fixed]
    candidates = {
        spec.id: [
            box
            for box in generate_candidates(scene, spec)
            if not _blocked(
                scene,
                box,
                fixed_boxes,
                allow_links=spec.owner_kind in {"room", "pipe"},
                allow_pipes=spec.owner_kind == "room",
            )
        ]
        for spec in movable
    }
    missing = sorted(spec.id for spec in movable if not candidates[spec.id])
    if missing:
        raise LabelPlacementError(
            "no collision-free candidates for labels: " + ", ".join(missing)
        )

    model = cp_model.CpModel()
    x_intervals: list[cp_model.IntervalVar] = []
    y_intervals: list[cp_model.IntervalVar] = []
    for spec in fixed:
        x_intervals.append(_interval(model, spec.box, "x", f"x-{spec.id}", pad=0.0))
        y_intervals.append(_interval(model, spec.box, "y", f"y-{spec.id}", pad=0.0))

    selected: dict[str, list[tuple[cp_model.IntVar, Box]]] = {}
    terms: list[cp_model.LinearExpr] = []
    for spec in movable:
        choices: list[tuple[cp_model.IntVar, Box]] = []
        for index, box in enumerate(candidates[spec.id]):
            literal = model.new_bool_var(f"pick-{spec.id}-{index}")
            x_intervals.append(
                _interval(model, box, "x", f"x-{spec.id}-{index}", literal)
            )
            y_intervals.append(
                _interval(model, box, "y", f"y-{spec.id}-{index}", literal)
            )
            cost = index * CANDIDATE_COST + round(
                math.dist(spec.box.center, box.center)
            )
            terms.append(literal * cost)
            choices.append((literal, box))
        model.add_exactly_one([literal for literal, _ in choices])
        selected[spec.id] = choices

    model.add_no_overlap_2d(x_intervals, y_intervals)
    model.minimize(sum(terms))

    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.random_seed = 0
    solver.parameters.max_time_in_seconds = 30
    status = solver.solve(model)
    if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        raise LabelPlacementError(
            "no collision-free placement for labels: "
            + ", ".join(sorted(spec.id for spec in movable))
        )

    for spec in movable:
        chosen = next(
            (box for literal, box in selected[spec.id] if solver.value(literal)),
            None,
        )
        if chosen is None:
            raise LabelPlacementError(f"no placement selected for label {spec.id}")
        owner = owners[spec.id]
        if isinstance(owner, Label):
            owner.box = chosen
            owner.anchor = "middle"
        else:
            owner.label_box = chosen
    return scene
