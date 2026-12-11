from topology_scene.checks import check_layout, check_scene, scene_hash
from topology_scene.model import Box, Device, Label, Link, Room, Scene


def test_check_scene_flags_label_outside_canvas(scene_with_label):
    scene = scene_with_label(Box(950, 10, 100, 20), canvas=(0, 0, 1000, 500))
    assert "outside canvas" in " ".join(check_scene(scene))


def test_check_scene_flags_label_overlap(scene_with_labels):
    scene = scene_with_labels(Box(10, 10, 100, 20), Box(50, 10, 100, 20))
    assert "overlap" in " ".join(check_scene(scene)).lower()


def test_check_scene_flags_link_crossing_device(scene_with_link_through_device):
    scene = scene_with_link_through_device()
    assert "crosses device" in " ".join(check_scene(scene))


def test_check_scene_flags_font_below_minimum(scene_with_label):
    scene = scene_with_label(Box(10, 10, 100, 20), font_size=6)
    assert "font" in " ".join(check_scene(scene)).lower()


def test_check_layout_flags_link_label_on_cable():
    devices = [
        Device("a", "", "", 10, 10, 20, 20, "", Box(10, 10, 20, 20)),
        Device("b", "", "", 70, 10, 20, 20, "", Box(70, 10, 20, 20)),
    ]
    link = Link(
        "link",
        "a",
        "b",
        "right",
        "left",
        "cable",
        "10.30.100.0/30",
        points=[(30, 20), (70, 20)],
        label_box=Box(30, 14, 60, 12),
        label_font_size=22,
    )
    scene = Scene(200, 80, devices=devices, links=[link])
    issues = check_layout(scene)
    assert any("label" in issue and "link" in issue for issue in issues)


def test_check_layout_flags_missing_link_label_box():
    devices = [
        Device("a", "", "", 10, 10, 20, 20, "", Box(10, 10, 20, 20)),
        Device("b", "", "", 70, 10, 20, 20, "", Box(70, 10, 20, 20)),
    ]
    link = Link(
        "link",
        "a",
        "b",
        "right",
        "left",
        "cable",
        "10.30.100.0/30",
        points=[(30, 20), (70, 20)],
    )
    scene = Scene(200, 80, devices=devices, links=[link])
    issues = check_layout(scene)
    assert any("label has no box" in issue for issue in issues)


def test_check_layout_flags_room_title_off_rail():
    room = Room(
        id="room",
        label="",
        polygon=[(0, 0), (200, 0), (220, 100), (20, 100)],
    )
    label = Label(
        id="room-label",
        text="ROOM",
        box=Box(20, 80, 100, 24),
        font_size=22,
        owner_id="room",
        owner_kind="room",
    )
    scene = Scene(300, 200, rooms=[room], labels=[label])
    assert any("rail" in issue for issue in check_layout(scene))


def test_scene_hash_is_deterministic():
    from topology_scene.cli import load_scene

    first = scene_hash(load_scene("physical-floor"))
    second = scene_hash(load_scene("physical-floor"))
    assert first == second


def test_check_scene_flags_duplicate_ids():
    scene = Scene(
        width=1000,
        height=500,
        labels=[
            Label("same", "first", Box(10, 10, 100, 20), 20),
            Label("same", "second", Box(200, 10, 100, 20), 20),
        ],
    )
    assert "duplicate id" in " ".join(check_scene(scene)).lower()


def test_check_scene_flags_device_label_outside_owner_room():
    room = Room("room", "", [(40, 40), (160, 40), (160, 160), (40, 160)])
    device = Device(
        "d", "", "room", 70, 70, 20, 20, "", Box(70, 70, 20, 20)
    )
    label = Label(
        "lbl-d",
        "label",
        Box(200, 70, 60, 20),
        20,
        owner_id="d",
        owner_kind="device",
    )
    scene = Scene(400, 300, rooms=[room], devices=[device], labels=[label])
    assert any("inside room" in issue for issue in check_scene(scene))
