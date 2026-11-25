from __future__ import annotations

import pytest
from shapely.geometry import LineString, Point

from topology_scene.conduits import lane_offset, route_link, validate_route
from topology_scene.model import Box, Conduit, Device, Link, RouteSpec


def device(device_id: str, x: float, y: float, ports: dict[str, tuple[float, float]]):
    return Device(
        id=device_id,
        icon="l2-switch.svg",
        room_id="",
        x=x,
        y=y,
        w=50,
        h=50,
        label="",
        label_box=Box(x, y, 50, 50),
        anchors=dict(ports),
    )


def corridor_conduit() -> Conduit:
    return Conduit(
        id="corridor",
        points=[(50.0, 125.0), (350.0, 125.0)],
        width=24.0,
        lane_count=2,
        lane_spacing=8.0,
        allowed_kinds=["backbone"],
    )


def two_port_link(lane: int = 1) -> tuple[Link, dict[str, Device]]:
    devices = {
        "A": device("A", 0, 100, {"right": (50.0, 125.0)}),
        "B": device("B", 300, 100, {"left": (300.0, 125.0)}),
    }
    link = Link(
        id="ab",
        from_id="A",
        to_id="B",
        from_anchor="right",
        to_anchor="left",
        kind="backbone",
        route=RouteSpec(conduits=["corridor"], lane=lane),
    )
    return link, devices


def dual_links() -> tuple[Link, Link, dict[str, Device]]:
    devices = {
        "A": device("A", 0, 92, {"g0": (50.0, 125.0), "g1": (50.0, 133.0)}),
        "B": device("B", 300, 92, {"g0": (300.0, 125.0), "g1": (300.0, 133.0)}),
    }
    first = Link(
        id="a0",
        from_id="A",
        to_id="B",
        from_anchor="g0",
        to_anchor="g0",
        kind="backbone",
        route=RouteSpec(conduits=["corridor"], lane=0),
    )
    second = Link(
        id="a1",
        from_id="A",
        to_id="B",
        from_anchor="g1",
        to_anchor="g1",
        kind="backbone",
        route=RouteSpec(conduits=["corridor"], lane=1),
    )
    return first, second, devices


def segment_is_orthogonal(start: tuple[float, float], end: tuple[float, float]) -> bool:
    return abs(start[0] - end[0]) < 1e-6 or abs(start[1] - end[1]) < 1e-6


def test_router_uses_requested_lane():
    link, devices = two_port_link(lane=1)
    route = route_link(link, devices, {"corridor": corridor_conduit()})
    assert any(
        abs(start[1] - 133.0) < 1e-6 and abs(end[1] - 133.0) < 1e-6
        for start, end in zip(route, route[1:])
    )
    assert max(abs(y - 125.0) for _, y in route) >= 7.9


def test_dual_links_are_separated():
    first_link, second_link, devices = dual_links()
    conduit = corridor_conduit()
    first = route_link(first_link, devices, {"corridor": conduit})
    second = route_link(second_link, devices, {"corridor": conduit})
    assert LineString(first).distance(LineString(second)) >= 8.0 - 1e-6


def test_route_stays_inside_conduit_corridor():
    link, devices = two_port_link(lane=1)
    conduit = corridor_conduit()
    route = route_link(link, devices, {"corridor": conduit})
    assert all(
        segment_is_orthogonal(start, end) for start, end in zip(route, route[1:])
    )
    line = LineString(conduit.points)
    assert all(line.distance(Point(point)) <= conduit.width / 2 for point in route)


def test_router_follows_conduit_junction():
    devices = {
        "A": device("A", 0, 100, {"right": (50.0, 125.0)}),
        "B": device("B", 250, 250, {"left": (300.0, 300.0)}),
    }
    first = Conduit(
        id="bus",
        points=[(50.0, 125.0), (300.0, 125.0)],
        width=20.0,
        lane_count=1,
    )
    second = Conduit(
        id="drop",
        points=[(150.0, 125.0), (150.0, 300.0), (300.0, 300.0)],
        width=20.0,
        lane_count=1,
    )
    link = Link(
        id="ab",
        from_id="A",
        to_id="B",
        from_anchor="right",
        to_anchor="left",
        kind="backbone",
        route=RouteSpec(conduits=["bus", "drop"], lane=0),
    )
    route = route_link(link, devices, {"bus": first, "drop": second})
    assert (150.0, 125.0) in route
    assert (150.0, 300.0) in route
    assert (300.0, 125.0) not in route


def test_lane_offset_miters_corner():
    offset = lane_offset([(0.0, 0.0), (100.0, 0.0), (100.0, 100.0)], 1, 10.0)
    assert offset == [(0.0, 10.0), (90.0, 10.0), (90.0, 100.0)]


def test_router_rejects_link_kind_outside_conduit():
    link, devices = two_port_link()
    conduit = corridor_conduit()
    conduit.allowed_kinds = ["wan"]
    with pytest.raises(ValueError, match="not allowed"):
        route_link(link, devices, {"corridor": conduit})


def test_validate_route_accepts_clean_route():
    link, devices = two_port_link(lane=1)
    conduit = corridor_conduit()
    route = route_link(link, devices, {"corridor": conduit})
    assert validate_route(route, devices, {"corridor": conduit}) == []


def test_validate_route_flags_device_collision():
    devices = {
        "A": device("A", 0, 100, {"right": (50.0, 125.0)}),
        "B": device("B", 300, 100, {"left": (300.0, 125.0)}),
        "X": device("X", 150, 100, {}),
    }
    conduit = corridor_conduit()
    route = [(50.0, 125.0), (300.0, 125.0)]
    issues = validate_route(route, devices, {"corridor": conduit})
    assert any("X" in issue for issue in issues)


def test_device_anchor_resolves_named_port():
    switch = device("A", 0, 100, {"g0": (50.0, 125.0)})
    assert switch.anchor("g0") == (50.0, 125.0)
