import pytest

from topology_scene.model import Box, Device, Label, Link, Scene


def _scene_with_label(
    box: Box,
    text: str = "label",
    font_size: float = 20,
    canvas: tuple[int, int, int, int] = (0, 0, 1000, 500),
) -> Scene:
    _, _, width, height = canvas
    return Scene(
        width=width,
        height=height,
        labels=[Label("label-1", text, box, font_size)],
    )


def _scene_with_labels(first: Box, second: Box) -> Scene:
    return Scene(
        width=1000,
        height=500,
        labels=[
            Label("label-1", "first", first, 20),
            Label("label-2", "second", second, 20),
        ],
    )


def _scene_with_link_through_device() -> Scene:
    return Scene(
        width=1000,
        height=500,
        devices=[
            Device("a", "pc.svg", "", 10, 50, 20, 20, "A", Box(10, 50, 20, 20)),
            Device("middle", "pc.svg", "", 45, 40, 30, 30, "M", Box(45, 40, 30, 30)),
            Device("b", "pc.svg", "", 90, 50, 20, 20, "B", Box(90, 50, 20, 20)),
        ],
        links=[
            Link(
                "link-1",
                "a",
                "b",
                "right",
                "left",
                "cable",
                points=[(30, 60), (90, 60)],
            )
        ],
    )


@pytest.fixture
def scene_with_label():
    return _scene_with_label


@pytest.fixture
def scene_with_labels():
    return _scene_with_labels


@pytest.fixture
def scene_with_link_through_device():
    return _scene_with_link_through_device
