import json
from pathlib import Path

from topology_scene.checks import check_layout, check_scene
from topology_scene.cli import load_scene
from topology_scene.conduits import validate_scene_routes


def test_physical_has_required_devices():
    ids = {device.id for device in load_scene("physical-floor").devices}
    assert {
        "Batam-Core-1",
        "Batam-Core-2",
        "Batam-Edge",
        "Batam-Access-FTIM",
        "Batam-Access-FTDS",
        "Batam-Access-FMPL",
        "Batam-Access-FBPI",
        "Batam-Access-Rektorat-IT",
        "Batam-Access-Perpustakaan",
        "Batam-Access-Asrama",
        "WLC",
        "Batam-AP-FTIM-1",
        "Batam-AP-FTDS-1",
        "Batam-AP-Asrama",
        "Batam-ISP",
        "Internet-Simulasi",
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


def test_physical_has_seven_idfs():
    scene = load_scene("physical-floor")
    access = sorted(
        device.id for device in scene.devices if device.id.startswith("Batam-Access-")
    )
    assert access == [
        "Batam-Access-Asrama",
        "Batam-Access-FBPI",
        "Batam-Access-FMPL",
        "Batam-Access-FTDS",
        "Batam-Access-FTIM",
        "Batam-Access-Perpustakaan",
        "Batam-Access-Rektorat-IT",
    ]
    room_labels = {
        label.text for label in scene.labels if label.owner_kind == "room"
    }
    assert {
        "FTIM — IDF",
        "FTDS — IDF",
        "FMPL — IDF",
        "FBPI — IDF",
        "Rektorat/IT — IDF",
        "Perpustakaan — IDF",
        "Asrama — IDF",
    } <= room_labels


def test_physical_library_and_dorm_endpoints():
    scene = load_scene("physical-floor")
    rooms = {room.id: room for room in scene.rooms}
    devices = {device.id: device for device in scene.devices}
    assert devices["Batam-PC-Perpustakaan"].room_id == "library"
    assert devices["Batam-Access-Perpustakaan"].room_id == "library"
    assert devices["Batam-AP-Asrama"].room_id == "asrama"
    assert devices["Batam-Laptop-Asrama"].room_id == "asrama"
    assert "library" in rooms and "asrama" in rooms


def test_physical_asrama_laptop_is_wireless():
    scene = load_scene("physical-floor")
    laptop_links = [
        link
        for link in scene.links
        if "Batam-Laptop-Asrama" in {link.from_id, link.to_id}
    ]
    assert [link.kind for link in laptop_links] == ["wireless"]
    assert "cat6-asrama-laptop" not in scene.conduits
    assert "wifi-asrama-laptop" in scene.conduits


def test_physical_labels_use_current_names():
    labels = "\n".join(label.text for label in load_scene("physical-floor").labels)
    assert "3TIMA CAMPUS NETWORK — PHYSICAL FLOOR" in labels
    assert "IPv4-only" in labels
    assert "Tanjungpinang mirrors with" in labels
    assert "FKP, FPP, FAPP, FKBM" in labels
    assert "Rektorat/IT/Library" in labels
    assert "Stasiun-Laut" in labels
    assert "IPv6" not in labels and "SLAAC" not in labels and "DHCPv6" not in labels
    assert "CORE-SW" not in labels and "EDGE-R1" not in labels
    assert "ISP-R1" not in labels and "INET-SRV" not in labels
    assert "ACC-" not in labels and "Kampus A" not in labels
    assert "3TIMA-Corporate" not in labels and "3TIMA-Guest" not in labels


def test_physical_labels_are_at_least_22_units():
    for label in load_scene("physical-floor").labels:
        assert label.font_size >= 22, f"{label.id} font {label.font_size}"


def test_physical_has_conduits():
    scene = load_scene("physical-floor")
    assert {
        "backbone",
        "wan",
        "idf-ftim",
        "idf-ftds",
        "idf-fmpl",
        "idf-fbpi",
        "idf-perpustakaan",
        "idf-asrama",
    } <= set(scene.conduits)


def test_physical_routes_are_inside_conduits():
    assert validate_scene_routes(load_scene("physical-floor")) == []


def test_physical_scene_data_has_no_manual_placement():
    path = Path(__file__).resolve().parents[1] / "scene" / "physical-floor.json"
    raw = path.read_text()
    for field in ("label_side", "screen_via", "label_pos", "label_plan"):
        assert f'"{field}"' not in raw


def test_physical_internet_simulasi_label_is_below_device():
    scene = load_scene("physical-floor")
    device = next(item for item in scene.devices if item.id == "Internet-Simulasi")
    label = next(item for item in scene.labels if item.owner_id == "Internet-Simulasi")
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


def test_physical_backbone_note_matches_drawn_links():
    scene = load_scene("physical-floor")
    texts = [label.text for label in scene.labels]
    texts += [link.label for link in scene.links if link.label]
    assert any(
        "2× backbone in the build; one link per core drawn" in text
        for text in texts
    )
    assert not any("2× backbone to every IDF" in text for text in texts)


def test_physical_device_labels_stay_inside_owner_rooms():
    issues = check_layout(load_scene("physical-floor"))
    assert not [issue for issue in issues if "inside room" in issue]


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
