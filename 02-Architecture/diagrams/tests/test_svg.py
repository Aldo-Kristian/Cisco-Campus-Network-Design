import xml.etree.ElementTree as ET

from topology_scene.model import Box
from topology_scene.svg import render_scene


def test_render_scene_escapes_text(scene_with_label):
    scene = scene_with_label(Box(10, 10, 200, 20), text="A & B")
    svg = render_scene(scene)
    assert "A &amp; B" in svg
    ET.fromstring(svg)


def test_render_scene_draws_label_halo(scene_with_label):
    scene = scene_with_label(Box(10, 10, 200, 20), text="Halo")
    svg = render_scene(scene)
    assert 'stroke="#FFFFFF"' in svg


def test_label_text_uses_middle_baseline(scene_with_label):
    scene = scene_with_label(Box(10, 10, 200, 20), text="G0/0")
    svg = render_scene(scene)
    assert 'dominant-baseline="middle"' in svg


def test_label_draws_halo_and_text_without_a_plate(scene_with_label):
    scene = scene_with_label(Box(10, 10, 200, 20), text="G0/0")
    svg = render_scene(scene)
    assert svg.count("<text") == 2
    assert svg.count("<rect") == 1


def test_scene_label_is_drawn_after_links():
    from topology_scene.model import Box, Device, Label, Link, Scene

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
        points=[(30, 20), (70, 20)],
    )
    label = Label("label", "G0/0", Box(30, 30, 60, 20), 20)
    svg = render_scene(Scene(200, 80, devices=devices, links=[link], labels=[label]))
    assert svg.rfind("G0/0") > svg.rfind("<path")


def test_link_label_uses_its_own_font_size():
    from topology_scene.model import Box, Device, Link, Scene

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
        "LINK-LABEL",
        points=[(30, 20), (70, 20)],
        label_box=Box(20, 0, 80, 20),
        label_font_size=26,
    )
    svg = render_scene(Scene(200, 80, devices=devices, links=[link]))
    assert 'font-size="26"' in svg


def test_link_label_is_drawn_after_the_cable():
    from topology_scene.model import Box, Device, Link, Scene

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
        "LINK-LABEL",
        points=[(30, 20), (70, 20)],
        label_box=Box(20, 0, 80, 20),
    )
    svg = render_scene(Scene(200, 80, devices=devices, links=[link]))
    assert svg.rfind("LINK-LABEL") > svg.rfind("<path")
