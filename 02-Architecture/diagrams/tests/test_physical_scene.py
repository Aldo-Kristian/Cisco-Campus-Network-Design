import json
from pathlib import Path

from topology_scene.checks import check_scene
from topology_scene.cli import load_scene
from topology_scene.conduits import validate_scene_routes


def test_physical_has_required_devices():
    ids = {device.id for device in load_scene("physical-floor").devices}
    assert {
        "A-CORE-SW1",
        "A-CORE-SW2",
        "A-EDGE-R1",
        "A-ACC-F1",
        "A-ACC-F4",
        "A-ACC-SHARED",
        "A-WLC",
        "A-AP-1",
        "A-AP-2",
        "A-ISP-R1",
        "A-INET-SRV",
    } <= ids


def test_physical_devices_are_inside_rooms():
    assert not [
        issue
        for issue in check_scene(load_scene("physical-floor"))
        if "outside room" in issue
    ]


def test_physical_links_have_anchors():
    for link in load_scene("physical-floor").links:
        assert link.from_anchor and link.to_anchor


def test_physical_has_no_scene_issues():
    assert check_scene(load_scene("physical-floor")) == []


def test_physical_uses_solver_labels():
    scene = load_scene("physical-floor")
    assert all(label.owner_kind != "manual" for label in scene.labels)
    assert any(label.owner_kind == "device" for label in scene.labels)
    assert any(label.owner_kind == "room" for label in scene.labels)


def test_physical_has_conduits():
    scene = load_scene("physical-floor")
    assert {
        "backbone",
        "wan",
        "faculty-a",
        "faculty-b",
        "faculty-c",
        "faculty-d",
    } <= set(scene.conduits)


def test_physical_routes_are_inside_conduits():
    assert validate_scene_routes(load_scene("physical-floor")) == []


def test_physical_scene_data_has_no_manual_placement():
    path = Path(__file__).resolve().parents[1] / "scene" / "physical-floor.json"
    raw = path.read_text()
    for field in ("label_side", "screen_via", "label_pos", "label_plan"):
        assert f'"{field}"' not in raw


def test_physical_inet_server_label_is_below_device():
    scene = load_scene("physical-floor")
    device = next(item for item in scene.devices if item.id == "A-INET-SRV")
    label = next(item for item in scene.labels if item.owner_id == "A-INET-SRV")
    assert label.box.top >= device.box.bottom


def test_physical_internet_label_is_above_cloud():
    scene = load_scene("physical-floor")
    cloud = next(item for item in scene.devices if item.id == "INTERNET")
    label = next(item for item in scene.labels if item.id == "internet-label")
    assert label.box.bottom <= cloud.box.top


def test_physical_solver_is_deterministic():
    first = load_scene("physical-floor")
    second = load_scene("physical-floor")
    assert [(label.id, label.box) for label in first.labels] == [
        (label.id, label.box) for label in second.labels
    ]


def _segments(points):
    return list(zip(points, points[1:]))


def _is_orthogonal(points):
    return all(
        abs(start[0] - end[0]) < 1e-6 or abs(start[1] - end[1]) < 1e-6
        for start, end in _segments(points)
    )


def test_physical_links_are_orthogonal():
    for link in load_scene("physical-floor").links:
        assert _is_orthogonal(link.points), link.id


def test_physical_unrelated_links_do_not_cross():
    from itertools import combinations
    from shapely.geometry import LineString

    links = load_scene("physical-floor").links
    for first, second in combinations(links, 2):
        if {first.from_id, first.to_id} & {second.from_id, second.to_id}:
            continue
        if first.overpass or second.overpass:
            continue
        assert not LineString(first.points).crosses(LineString(second.points)), (
            first.id,
            second.id,
        )


def test_physical_backbone_note_mentions_dual_links():
    scene = load_scene("physical-floor")
    texts = [label.text for label in scene.labels]
    texts += [link.label for link in scene.links if link.label]
    assert any("2× backbone" in text for text in texts)


def test_physical_link_labels_clear_all_links():
    from shapely.geometry import LineString, box as sbox

    scene = load_scene("physical-floor")
    for labelled in scene.links:
        if labelled.label_box is None:
            continue
        b = labelled.label_box
        box = sbox(b.x, b.y, b.x + b.w, b.y + b.h)
        for link in scene.links:
            assert not LineString(link.points).intersects(box), (
                labelled.id,
                link.id,
            )
