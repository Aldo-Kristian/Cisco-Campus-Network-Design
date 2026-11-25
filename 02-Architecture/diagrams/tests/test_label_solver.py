from __future__ import annotations

import copy

import pytest
from shapely.geometry import LineString, box as shapely_box

from topology_scene.labels import (
    LabelPlacementError,
    LabelSpec,
    generate_candidates,
    solve_labels,
)
from topology_scene.model import (
    Box,
    Conduit,
    Device,
    Label,
    Link,
    Pipe,
    Port,
    Room,
    Scene,
)
from topology_scene.text import text_box


def scene_with_one_device() -> tuple[Scene, Device]:
    device = Device(
        id="SW1",
        icon="l2-switch.svg",
        room_id="room",
        x=200,
        y=150,
        w=80,
        h=50,
        label="SW1",
        label_box=Box(200, 150, 80, 50),
    )
    scene = Scene(width=700, height=500, devices=[device])
    return scene, device


def device_label_spec(scene: Scene, device: Device) -> LabelSpec:
    text = f"{device.id} · MODEL"
    font_size = 22
    box = text_box((device.x, device.y), text, font_size, "middle")
    return LabelSpec(
        id=f"lbl-{device.id}",
        text=text,
        owner_id=device.id,
        owner_kind="device",
        font_size=font_size,
        box=box,
        preferred_side="left",
    )


def scene_with_one_room() -> tuple[Scene, Room]:
    room = Room(
        id="faculty-a",
        label="FACULTY A",
        polygon=[(100, 100), (400, 100), (450, 250), (150, 250)],
    )
    scene = Scene(width=700, height=500, rooms=[room])
    return scene, room


def room_label_spec(scene: Scene, room: Room) -> LabelSpec:
    font_size = 22
    box = text_box((200, 120), room.label, font_size, "middle", bold=True)
    return LabelSpec(
        id=f"room-{room.id}",
        text=room.label,
        owner_id=room.id,
        owner_kind="room",
        font_size=font_size,
        box=box,
        fixed=False,
        bold=True,
    )


def room_top(room: Room) -> float:
    return min(y for _, y in room.polygon)


def test_device_candidates_include_all_sides():
    scene, device = scene_with_one_device()
    spec = device_label_spec(scene, device)
    boxes = generate_candidates(scene, spec)
    assert any(box.right < device.x for box in boxes)
    assert any(box.x > device.box.right for box in boxes)
    assert any(box.bottom < device.y for box in boxes)
    assert any(box.y > device.box.bottom for box in boxes)


def test_device_candidates_start_with_preferred_side():
    scene, device = scene_with_one_device()
    spec = device_label_spec(scene, device)
    first = generate_candidates(scene, spec)[0]
    assert first.right < device.x


def test_device_candidates_include_corners():
    scene, device = scene_with_one_device()
    spec = device_label_spec(scene, device)
    boxes = generate_candidates(scene, spec)
    assert any(box.x > device.box.right and box.y > device.box.bottom for box in boxes)
    assert any(box.right < device.x and box.bottom < device.y for box in boxes)


def test_room_label_candidates_stay_on_top_rail():
    scene, room = scene_with_one_room()
    spec = room_label_spec(scene, room)
    top = room_top(room)
    boxes = generate_candidates(scene, spec)
    assert len({round(box.center[0]) for box in boxes}) >= 3
    for box in boxes:
        assert box.top >= top - 120
        assert box.bottom <= top + 2 * spec.font_size


def device_label(device: Device, preferred: str = "left") -> Label:
    text = f"{device.id} · MODEL"
    font_size = 22
    box = text_box(
        (device.x - 10, device.y + device.h / 2),
        text,
        font_size,
        "end",
    )
    return Label(
        id=f"lbl-{device.id}",
        text=text,
        box=box,
        font_size=font_size,
        anchor="end",
        owner_id=device.id,
        owner_kind="device",
        preferred_side=preferred,
    )


def scene_with_device_label_over_cable() -> tuple[Scene, Device, Label]:
    scene, device = scene_with_one_device()
    label = device_label(device)
    scene.labels.append(label)
    scene.links.append(
        Link(
            id="cable",
            from_id="SW1",
            to_id="SW1",
            from_anchor="center",
            to_anchor="center",
            kind="cable",
            points=[(120, 0), (120, 500)],
        )
    )
    return scene, device, label


def test_solver_moves_label_off_cable():
    scene, _, label = scene_with_device_label_over_cable()
    original = label.box
    solved = solve_labels(scene)
    solved_label = next(item for item in solved.labels if item.id == label.id)
    cable = LineString(solved.links[0].points).buffer(3.0)
    target = shapely_box(
        solved_label.box.left,
        solved_label.box.top,
        solved_label.box.right,
        solved_label.box.bottom,
    )
    assert not target.intersects(cable)
    assert solved_label.box != original


def test_solver_prefers_device_side_when_free():
    scene, device = scene_with_one_device()
    scene.labels.append(device_label(device))
    solved = solve_labels(scene)
    label = next(item for item in solved.labels if item.owner_id == device.id)
    assert label.box.right < device.x


def scene_with_room_label_inside_devices() -> tuple[Scene, Room, Label]:
    room = Room(
        id="faculty-a",
        label="FACULTY A",
        polygon=[(100, 100), (500, 100), (550, 300), (150, 300)],
    )
    devices = [
        Device(
            id=f"PC-{index}",
            icon="pc.svg",
            room_id=room.id,
            x=200 + index * 100,
            y=150,
            w=80,
            h=60,
            label="",
            label_box=Box(200 + index * 100, 150, 80, 60),
        )
        for index in range(3)
    ]
    font_size = 22
    box = text_box((300, 200), room.label, font_size, "middle", bold=True)
    label = Label(
        id="room-faculty-a",
        text=room.label,
        box=box,
        font_size=font_size,
        anchor="middle",
        bold=True,
        owner_id=room.id,
        owner_kind="room",
    )
    scene = Scene(width=700, height=400, rooms=[room], devices=devices, labels=[label])
    return scene, room, label


def test_solver_moves_room_label_to_rail():
    scene, room, label = scene_with_room_label_inside_devices()
    solved = solve_labels(scene)
    solved_label = next(item for item in solved.labels if item.id == label.id)
    top = min(y for _, y in room.polygon)
    assert solved_label.box.top >= top - 2 * solved_label.font_size
    assert solved_label.box.bottom <= top + 2 * solved_label.font_size
    for device in solved.devices:
        assert not solved_label.box.overlaps(device.box, 2.0)


def test_room_label_may_cross_a_riser_but_not_a_device():
    scene, room = scene_with_one_room()
    font_size = 22
    box = text_box((250, 120), room.label, font_size, "middle", bold=True)
    label = Label(
        id="room-faculty-a",
        text=room.label,
        box=box,
        font_size=font_size,
        anchor="middle",
        bold=True,
        owner_id=room.id,
        owner_kind="room",
    )
    scene.labels.append(label)
    scene.links.append(
        Link(
            id="riser",
            from_id="A",
            to_id="B",
            from_anchor="center",
            to_anchor="center",
            kind="backbone",
            points=[(250, 0), (250, 400)],
        )
    )
    solved = solve_labels(scene)
    solved_label = next(item for item in solved.labels if item.id == label.id)
    top = min(y for _, y in room.polygon)
    assert solved_label.box.top >= top - 2 * solved_label.font_size
    assert solved_label.box.bottom <= top + 2 * solved_label.font_size


def scene_with_no_free_label_position() -> tuple[Scene, Device]:
    device = Device(
        id="SW1",
        icon="l2-switch.svg",
        room_id="room",
        x=0,
        y=0,
        w=100,
        h=100,
        label="",
        label_box=Box(0, 0, 100, 100),
    )
    label = device_label(device)
    scene = Scene(width=100, height=100, devices=[device], labels=[label])
    return scene, device


def test_infeasible_solver_names_labels():
    scene, _ = scene_with_no_free_label_position()
    with pytest.raises(LabelPlacementError) as error:
        solve_labels(scene)
    assert "lbl-SW1" in str(error.value)


def test_solver_is_deterministic():
    scene, device = scene_with_one_device()
    scene.labels.append(device_label(device))
    second_device = Device(
        id="SW2",
        icon="l2-switch.svg",
        room_id="room",
        x=450,
        y=300,
        w=80,
        h=50,
        label="",
        label_box=Box(450, 300, 80, 50),
    )
    scene.devices.append(second_device)
    scene.labels.append(device_label(second_device, preferred="right"))
    first = solve_labels(copy.deepcopy(scene))
    second = solve_labels(copy.deepcopy(scene))
    assert [(label.id, label.box) for label in first.labels] == [
        (label.id, label.box) for label in second.labels
    ]


def test_vertical_link_label_candidates_clear_the_link():
    text = "203.0.113.0/30"
    font_size = 22
    scene = Scene(
        width=600,
        height=600,
        links=[
            Link(
                id="wan",
                from_id="A",
                to_id="B",
                from_anchor="center",
                to_anchor="center",
                kind="routed",
                points=[(300.0, 100.0), (300.0, 500.0)],
                label=text,
            )
        ],
    )
    spec = LabelSpec(
        id="link:wan",
        text=text,
        owner_id="wan",
        owner_kind="link",
        font_size=font_size,
        box=text_box((300, 300), text, font_size, "middle"),
    )
    line = LineString([(300.0, 100.0), (300.0, 500.0)]).buffer(3.0)
    assert any(
        not shapely_box(box.left, box.top, box.right, box.bottom).intersects(line)
        for box in generate_candidates(scene, spec)
    )


def test_link_label_prefers_longest_segment():
    text = "10.30.100.0/30"
    font_size = 22
    scene = Scene(
        width=600,
        height=600,
        links=[
            Link(
                id="edge",
                from_id="A",
                to_id="B",
                from_anchor="center",
                to_anchor="center",
                kind="routed",
                points=[(100.0, 100.0), (150.0, 100.0), (150.0, 500.0)],
                label=text,
            )
        ],
    )
    spec = LabelSpec(
        id="link:edge",
        text=text,
        owner_id="edge",
        owner_kind="link",
        font_size=font_size,
        box=text_box((100, 100), text, font_size, "middle"),
    )
    first = generate_candidates(scene, spec)[0]
    assert abs(first.center[1] - 300) < 20


def test_pipe_label_may_cross_a_link_but_clears_the_pipe():
    scene = Scene(
        width=600,
        height=600,
        links=[
            Link(
                id="riser",
                from_id="A",
                to_id="B",
                from_anchor="center",
                to_anchor="center",
                kind="cable",
                points=[(300.0, 0.0), (300.0, 600.0)],
            )
        ],
        pipes=[
            Pipe(
                id="vlan",
                points=[(100.0, 300.0), (500.0, 300.0)],
                label="VLAN 10\n10.30.10.0/24",
                font_size=22,
            )
        ],
    )
    solved = solve_labels(scene)
    box = solved.pipes[0].label_box
    assert box is not None
    pipe_line = LineString([(100.0, 300.0), (500.0, 300.0)]).buffer(14.0)
    assert not shapely_box(box.left, box.top, box.right, box.bottom).intersects(
        pipe_line
    )


def test_fixed_annotations_may_share_x_when_y_separated():
    scene = Scene(
        width=500,
        height=500,
        labels=[
            Label(
                id="first",
                text="first",
                box=Box(50, 50, 200, 30),
                font_size=20,
                fixed=True,
            ),
            Label(
                id="second",
                text="second",
                box=Box(50, 120, 200, 30),
                font_size=20,
                fixed=True,
            ),
        ],
    )
    assert solve_labels(scene) is scene


def test_model_accepts_ports_and_conduits():
    port = Port(id="g0", point=(10.0, 20.0), side="right", direction="right")
    device = Device(
        id="SW1",
        icon="l2-switch.svg",
        room_id="room",
        x=0,
        y=0,
        w=10,
        h=10,
        label="SW1",
        label_box=Box(0, 0, 10, 10),
        ports={port.id: port},
    )
    conduit = Conduit(
        id="backbone",
        points=[(0.0, 0.0), (100.0, 0.0)],
        width=24.0,
        lane_count=2,
        lane_spacing=8.0,
        allowed_kinds=["backbone"],
    )
    scene = Scene(
        width=100, height=100, devices=[device], conduits={conduit.id: conduit}
    )
    assert scene.devices[0].ports["g0"].direction == "right"
    assert scene.conduits["backbone"].lane_count == 2
