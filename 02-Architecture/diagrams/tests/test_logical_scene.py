import json
from pathlib import Path

from topology_scene.checks import check_scene
from topology_scene.cli import load_scene
from topology_scene.conduits import validate_scene_routes


def test_logical_contains_current_facts():
    labels = "\n".join(label.text for label in load_scene("logical").labels)
    assert "3TIMA CAMPUS NETWORK — LOGICAL TOPOLOGY" in labels
    assert "IPv4-only" in labels
    assert (
        "Tanjungpinang mirrors with FKP, FPP, FAPP, FKBM, Rektorat/IT/Library, "
        "Asrama, Stasiun-Laut" in labels
    )
    assert "72 design APs / 8 sample" in labels
    assert "15 (7 Batam + 8 Tanjungpinang)" in labels
    assert "128 APs (56 Batam + 72 Tanjungpinang)" in labels
    assert "WLC 3504" in labels
    assert "Kampus-Mahasiswa per AP group" in labels
    assert "Kampus-Staf" in labels and "Kampus-Tamu" in labels
    assert "Kampus-Asrama" in labels
    assert "Batam-Mahasiswa" not in labels and "Batam-Staf" not in labels
    assert "Batam-Tamu" not in labels and "Batam-Asrama" not in labels
    assert "IPv6" not in labels and "SLAAC" not in labels and "DHCPv6" not in labels
    assert "3TIMA-Corporate" not in labels and "3TIMA-Guest" not in labels
    assert "Po1" in labels and "VLAN 100" in labels
    assert "10.30.100.8/30" in labels


def test_logical_pipes_have_labels():
    pipes = load_scene("logical").pipes
    assert any(pipe.label for pipe in pipes)


def test_logical_has_no_scene_issues():
    assert check_scene(load_scene("logical")) == []


def test_logical_uses_solver_labels():
    scene = load_scene("logical")
    assert all(label.owner_kind != "manual" for label in scene.labels)
    assert any(label.owner_kind == "device" for label in scene.labels)


def test_logical_has_conduits():
    scene = load_scene("logical")
    assert {
        "access-trunk",
        "vlan-10",
        "vlan-20",
        "vlan-30",
        "vlan-40",
    } <= set(scene.conduits)


def test_logical_has_seven_access_switches_and_service_buses():
    scene = load_scene("logical")
    access = [
        device.id for device in scene.devices if device.id.startswith("Batam-Access-")
    ]
    assert len(access) == 7
    assert {"Batam-Access-Perpustakaan", "Batam-Access-Asrama"} <= set(access)
    assert {"vlan-lib", "vlan-shared"} <= set(scene.conduits)


def test_logical_wifi_client_vlans_stay_off_access_buses():
    scene = load_scene("logical")
    pipes = {pipe.id: pipe for pipe in scene.pipes}
    assert pipes["vlan-lib"].label == "VLAN 60\n10.30.60.0/24"
    assert "vlan-dorm" not in pipes
    note = next(label for label in scene.labels if label.id == "wlc-wifi")
    assert "WLC trunk only" in note.text
    for line in ("VLAN 61 10.30.144.0/22", "VLAN 150 10.30.148.0/23"):
        assert line in note.text


def test_logical_hsrp_note_matches_the_core_split():
    scene = load_scene("logical")
    note = next(label for label in scene.labels if label.id == "hsrp")
    assert "Core-1: 10,11,30,31,50,70,71,90,95,110" in note.text
    assert "Core-2: 20,21,40,41,60,61,80,99,120,150" in note.text


def test_logical_routes_are_inside_conduits():
    assert validate_scene_routes(load_scene("logical")) == []


def test_logical_scene_data_has_no_manual_placement():
    path = Path(__file__).resolve().parents[1] / "scene" / "logical.json"
    raw = path.read_text()
    for field in ("label_side", "label_pos", "label_box", '"via"'):
        assert field not in raw


def test_logical_solver_is_deterministic():
    first = load_scene("logical")
    second = load_scene("logical")
    assert [(label.id, label.box) for label in first.labels] == [
        (label.id, label.box) for label in second.labels
    ]


def test_logical_labels_are_at_least_22_units():
    scene = load_scene("logical")
    for label in scene.labels:
        assert label.font_size >= 22, f"{label.id} font {label.font_size}"
    for pipe in scene.pipes:
        assert pipe.font_size >= 22, f"{pipe.id} font {pipe.font_size}"


def _segments(points):
    return list(zip(points, points[1:]))


def _is_orthogonal(points):
    return all(
        abs(start[0] - end[0]) < 1e-6 or abs(start[1] - end[1]) < 1e-6
        for start, end in _segments(points)
    )


def test_logical_links_are_orthogonal():
    for link in load_scene("logical").links:
        assert _is_orthogonal(link.points), link.id


def test_logical_unrelated_links_do_not_cross():
    from itertools import combinations
    from shapely.geometry import LineString

    links = load_scene("logical").links
    for first, second in combinations(links, 2):
        if {first.from_id, first.to_id} & {second.from_id, second.to_id}:
            continue
        assert not LineString(first.points).crosses(LineString(second.points)), (
            first.id,
            second.id,
        )


def test_logical_internet_label_is_above_cloud():
    scene = load_scene("logical")
    cloud = next(item for item in scene.devices if item.id == "INTERNET")
    label = next(item for item in scene.labels if item.id == "internet-label")
    assert label.box.bottom <= cloud.box.top


def test_logical_shared_server_labels_stay_in_the_shared_row():
    scene = load_scene("logical")
    devices = {device.id: device for device in scene.devices}
    for device_id in (
        "Batam-Server-DHCP-DNS",
        "Batam-Server-Web-Portal",
        "Batam-PC-Pengelola-Jaringan",
    ):
        label = next(item for item in scene.labels if item.owner_id == device_id)
        assert label.box.left > 1300
        assert label.box.top >= devices[device_id].box.bottom - 1
        assert label.box.bottom < 1090


def test_logical_pipe_labels_clear_their_pipes():
    from shapely.geometry import LineString, box as sbox

    for pipe in load_scene("logical").pipes:
        if pipe.label_box is None:
            continue
        b = pipe.label_box
        box = sbox(b.x, b.y, b.x + b.w, b.y + b.h)
        assert not LineString(pipe.points).buffer(14.0).intersects(box), pipe.id


def test_logical_link_labels_clear_all_links():
    from shapely.geometry import LineString, box as sbox

    scene = load_scene("logical")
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
