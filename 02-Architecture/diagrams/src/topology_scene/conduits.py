from __future__ import annotations

import math

from shapely.geometry import LineString, Point, box as shapely_box
from shapely.ops import nearest_points, substring

from .model import Conduit, Device, Link, Scene
from .routing import orthogonalize

EPSILON = 1e-6
CORRIDOR_TOLERANCE = 1.0
DEVICE_TOLERANCE = 2.0


def _clean(points: list[tuple[float, float]]) -> list[tuple[float, float]]:
    cleaned: list[tuple[float, float]] = []
    for point in points:
        if cleaned and math.dist(cleaned[-1], point) <= EPSILON:
            continue
        cleaned.append(point)
    return cleaned


def _offset_line(
    start: tuple[float, float],
    end: tuple[float, float],
    offset: float,
) -> tuple[tuple[float, float], tuple[float, float]]:
    dx = end[0] - start[0]
    dy = end[1] - start[1]
    length = math.hypot(dx, dy)
    if length <= EPSILON:
        return start, end
    normal = (-dy / length, dx / length)
    return (
        (start[0] + normal[0] * offset, start[1] + normal[1] * offset),
        (end[0] + normal[0] * offset, end[1] + normal[1] * offset),
    )


def lane_offset(
    points: list[tuple[float, float]],
    lane: int,
    spacing: float,
) -> list[tuple[float, float]]:
    if len(points) < 2 or lane == 0 or spacing == 0:
        return list(points)
    offset = lane * spacing
    segments = [
        _offset_line(start, end, offset) for start, end in zip(points, points[1:])
    ]
    result: list[tuple[float, float]] = [segments[0][0]]
    for previous, current in zip(segments, segments[1:]):
        intersection = LineString(previous).intersection(LineString(current))
        if intersection.geom_type == "Point":
            result.append((intersection.x, intersection.y))
        else:
            result.append(current[0])
    result.append(segments[-1][1])
    return _clean(result)


def _nearest_on(
    conduit: Conduit,
    point: tuple[float, float],
) -> tuple[tuple[float, float], float]:
    line = LineString(conduit.points)
    projection = nearest_points(line, Point(point))[0]
    return ((projection.x, projection.y), line.project(projection))


def _axis(
    start: tuple[float, float],
    end: tuple[float, float],
) -> str | None:
    if abs(start[1] - end[1]) <= EPSILON:
        return "h"
    if abs(start[0] - end[0]) <= EPSILON:
        return "v"
    return None


def _connector(
    start: tuple[float, float],
    end: tuple[float, float],
    axis: str | None,
) -> list[tuple[float, float]]:
    if math.dist(start, end) <= EPSILON:
        return [end]
    if _axis(start, end) is not None:
        return [end]
    if axis == "h":
        elbow = (start[0], end[1])
    elif axis == "v":
        elbow = (end[0], start[1])
    else:
        elbow = (
            (end[0], start[1])
            if abs(end[0] - start[0]) >= abs(end[1] - start[1])
            else (start[0], end[1])
        )
    return [elbow, end]


def _junction(
    first: Conduit,
    second: Conduit,
    toward: tuple[float, float],
) -> tuple[tuple[float, float], tuple[float, float]]:
    first_line = LineString(first.points)
    second_line = LineString(second.points)
    intersection = first_line.intersection(second_line)
    if not intersection.is_empty:
        point = nearest_points(intersection, Point(toward))[0]
        shared = (point.x, point.y)
        return shared, shared
    first_point, second_point = nearest_points(first_line, second_line)
    return (first_point.x, first_point.y), (second_point.x, second_point.y)


def _span(
    conduit: Conduit,
    start: tuple[float, float],
    end: tuple[float, float],
    lane: int,
) -> list[tuple[float, float]]:
    entry, start_distance = _nearest_on(conduit, start)
    exit_point, end_distance = _nearest_on(conduit, end)
    line = LineString(conduit.points)
    low, high = sorted((start_distance, end_distance))
    if high - low <= EPSILON:
        return [entry]
    part = substring(line, low, high)
    points = [(x, y) for x, y in part.coords]
    if start_distance > end_distance:
        points.reverse()
    points = lane_offset(points, lane, conduit.lane_spacing)
    return _clean(points)


def route_link(
    link: Link,
    devices: dict[str, Device],
    conduits: dict[str, Conduit],
) -> list[tuple[float, float]]:
    start_device = devices.get(link.from_id)
    end_device = devices.get(link.to_id)
    if start_device is None or end_device is None:
        raise ValueError(f"{link.id}: unknown link endpoint")
    start = start_device.anchor(link.from_anchor)
    end = end_device.anchor(link.to_anchor)

    if link.route is None or not link.route.conduits:
        return orthogonalize([start, end])

    lane = link.route.lane
    route_conduits: list[Conduit] = []
    for conduit_id in link.route.conduits:
        conduit = conduits.get(conduit_id)
        if conduit is None:
            raise ValueError(f"{link.id}: unknown conduit {conduit_id}")
        if lane < 0 or lane >= conduit.lane_count:
            raise ValueError(f"{link.id}: lane {lane} is outside conduit {conduit_id}")
        if conduit.allowed_kinds and link.kind not in conduit.allowed_kinds:
            raise ValueError(
                f"{link.id}: kind {link.kind} is not allowed in conduit {conduit_id}"
            )
        route_conduits.append(conduit)

    exits: list[tuple[float, float]] = []
    for current, following in zip(route_conduits, route_conduits[1:]):
        exits.append(_junction(current, following, end)[0])

    points: list[tuple[float, float]] = [start]
    last_axis: str | None = None
    for index, conduit in enumerate(route_conduits):
        target = end if index == len(route_conduits) - 1 else exits[index]
        span = _span(conduit, points[-1], target, lane)
        if not span:
            continue
        first_axis = _axis(span[0], span[1]) if len(span) > 1 else last_axis
        points.extend(_connector(points[-1], span[0], first_axis))
        points.extend(span[1:])
        last_axis = _axis(span[-2], span[-1]) if len(span) > 1 else last_axis

    points.extend(_connector(points[-1], end, last_axis))
    points.append(end)
    return _clean(points)


def validate_route(
    route: list[tuple[float, float]],
    devices: dict[str, Device],
    conduits: dict[str, Conduit],
) -> list[str]:
    issues: list[str] = []
    if len(route) < 2:
        return ["route has fewer than two points"]
    for start, end in zip(route, route[1:]):
        if _axis(start, end) is None:
            issues.append(f"non-orthogonal segment {start}→{end}")

    if conduits:
        lines = [
            (conduit, LineString(conduit.points))
            for conduit in conduits.values()
            if len(conduit.points) >= 2
        ]
        for point in route:
            inside = any(
                line.distance(Point(point))
                <= conduit.width / 2
                + conduit.lane_spacing * max(0, conduit.lane_count - 1)
                + CORRIDOR_TOLERANCE
                for conduit, line in lines
            )
            if not inside:
                issues.append(f"point {point} is outside every conduit")
                break

    line = LineString(route)
    for device in devices.values():
        target = shapely_box(
            device.box.left,
            device.box.top,
            device.box.right,
            device.box.bottom,
        ).buffer(-1.0)
        if target.is_empty or not line.intersects(target):
            continue
        endpoints = (route[0], route[-1])
        if any(
            Point(point).distance(target) <= DEVICE_TOLERANCE for point in endpoints
        ):
            continue
        issues.append(f"route crosses device {device.id}")
    return issues


def validate_scene_routes(scene: Scene) -> list[str]:
    devices = {device.id: device for device in scene.devices}
    issues: list[str] = []
    for link in scene.links:
        if len(link.points) < 2:
            issues.append(f"{link.id}: route has fewer than two points")
            continue
        conduits = scene.conduits if link.route is not None else {}
        for issue in validate_route(link.points, devices, conduits):
            issues.append(f"{link.id}: {issue}")
    return issues
