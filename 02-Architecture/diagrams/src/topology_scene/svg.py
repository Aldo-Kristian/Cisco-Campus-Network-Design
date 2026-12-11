from __future__ import annotations

from pathlib import Path

import drawsvg as draw

from .model import Box, Link, Pipe, Room, Scene

FONT_FAMILY = "TeX Gyre Heros, DejaVu Sans, sans-serif"
ICON_ROOT = Path(__file__).resolve().parents[2] / "assets" / "icons3d"

LINK_STYLES: dict[str, dict[str, object]] = {
    "cable": {"stroke": "#94A3B8", "stroke_width": 2.0},
    "trunk": {"stroke": "#1F6FEB", "stroke_width": 4.0},
    "backbone": {"stroke": "#0F766E", "stroke_width": 4.0},
    "routed": {"stroke": "#C2410C", "stroke_width": 3.0},
    "wan": {"stroke": "#C2410C", "stroke_width": 2.0, "stroke_dasharray": "7 5"},
    "pipe": {
        "stroke": "#0F766E",
        "stroke_width": 18.0,
        "stroke_linecap": "round",
        "opacity": 0.28,
    },
    "wireless": {
        "stroke": "#7E22CE",
        "stroke_width": 2.0,
        "stroke_dasharray": "6 5",
    },
}


def _polygon(points: list[tuple[float, float]], **kwargs: object) -> draw.Lines:
    if not points:
        raise ValueError("polygon requires at least one point")
    first_x, first_y = points[0]
    rest = [coordinate for point in points[1:] for coordinate in point]
    return draw.Lines(first_x, first_y, *rest, close=True, **kwargs)


def _room_label_position(room: Room) -> tuple[float, float]:
    if room.label_box is not None:
        return room.label_box.center
    x_values = [point[0] for point in room.polygon]
    y_values = [point[1] for point in room.polygon]
    return (sum(x_values) / len(x_values), sum(y_values) / len(y_values))


def _draw_text(
    drawing: draw.Drawing,
    text: str,
    font_size: float,
    x: float,
    y: float,
    fill: str,
    anchor: str = "start",
    bold: bool = False,
    halo: bool = True,
) -> None:
    common = dict(
        font_family=FONT_FAMILY,
        text_anchor=anchor,
        font_weight="bold" if bold else "normal",
        dominant_baseline="middle",
    )
    if halo:
        drawing.append(
            draw.Text(
                text,
                font_size,
                x,
                y,
                fill="none",
                stroke="#FFFFFF",
                stroke_width=5,
                stroke_linejoin="round",
                **common,
            )
        )
    drawing.append(draw.Text(text, font_size, x, y, fill=fill, **common))


def _draw_label(
    drawing: draw.Drawing,
    text: str,
    box: Box,
    font_size: float,
    color: str,
    anchor: str = "start",
    bold: bool = False,
) -> None:
    if anchor == "middle":
        x = box.x + box.w / 2
    elif anchor == "end":
        x = box.right
    else:
        x = box.x
    _draw_text(
        drawing,
        text,
        font_size,
        x,
        box.center[1],
        color,
        anchor,
        bold,
    )


def _draw_device(drawing: draw.Drawing, device) -> None:
    icon = ICON_ROOT / device.icon if device.icon else None
    if icon is not None and icon.exists():
        drawing.append(
            draw.Image(
                device.x,
                device.y,
                device.w,
                device.h,
                path=str(icon),
                embed=True,
                mime_type="image/svg+xml",
            )
        )
        return
    drawing.append(
        draw.Rectangle(
            device.x,
            device.y,
            device.w,
            device.h,
            rx=4,
            ry=4,
            fill="#FFFFFF",
            stroke="#CBD5E1",
            stroke_width=1.5,
        )
    )


def _draw_pipe(drawing: draw.Drawing, pipe: Pipe) -> None:
    if len(pipe.points) < 2:
        return
    first_x, first_y = pipe.points[0]
    rest = [coordinate for point in pipe.points[1:] for coordinate in point]
    drawing.append(
        draw.Lines(
            first_x,
            first_y,
            *rest,
            fill="none",
            stroke="#0F766E",
            stroke_width=24,
            stroke_linecap="round",
            stroke_linejoin="round",
            opacity=0.35,
        )
    )
    drawing.append(
        draw.Lines(
            first_x,
            first_y,
            *rest,
            fill="none",
            stroke="#8FE0D8",
            stroke_width=12,
            stroke_linecap="round",
            stroke_linejoin="round",
            opacity=0.9,
        )
    )
    drawing.append(
        draw.Lines(
            first_x,
            first_y,
            *rest,
            fill="none",
            stroke="#FFFFFF",
            stroke_width=3,
            stroke_linecap="round",
            stroke_linejoin="round",
            opacity=0.65,
        )
    )


def _draw_link(drawing: draw.Drawing, link: Link, scene: Scene) -> None:
    points = list(link.points)
    if not points:
        devices = {device.id: device for device in scene.devices}
        start = devices.get(link.from_id)
        end = devices.get(link.to_id)
        if start is None or end is None:
            return
        points = [start.anchor(link.from_anchor), end.anchor(link.to_anchor)]

    style = LINK_STYLES.get(link.kind, LINK_STYLES["cable"])
    first_x, first_y = points[0]
    rest = [coordinate for point in points[1:] for coordinate in point]
    if link.overpass and link.kind != "wan":
        drawing.append(
            draw.Lines(
                first_x,
                first_y,
                *rest,
                fill="none",
                stroke="#FFFFFF",
                stroke_width=10,
                stroke_linejoin="round",
            )
        )
    drawing.append(draw.Lines(first_x, first_y, *rest, fill="none", **style))


def _draw_pipe_label(drawing: draw.Drawing, pipe: Pipe) -> None:
    if not pipe.label:
        return
    if pipe.label_box is None:
        return
    box = pipe.label_box
    if pipe.label_background:
        drawing.append(
            draw.Rectangle(
                box.x - 6,
                box.y - 3,
                box.w + 12,
                box.h + 6,
                rx=5,
                ry=5,
                fill="#FFFFFF",
                stroke="none",
            )
        )
    _draw_text(
        drawing,
        pipe.label,
        pipe.font_size,
        box.center[0],
        box.center[1],
        "#134E4A",
        "middle",
        False,
    )


def _draw_link_label(drawing: draw.Drawing, link: Link) -> None:
    if not link.label or link.label_box is None:
        return
    box = link.label_box
    _draw_text(
        drawing,
        link.label,
        link.label_font_size,
        box.center[0],
        box.center[1],
        "#334155",
        "middle",
        False,
    )


def render_scene(scene: Scene) -> str:
    drawing = draw.Drawing(scene.width, scene.height, origin="top-left")
    drawing.append(
        draw.Rectangle(
            0,
            0,
            scene.width,
            scene.height,
            fill="#FFFFFF",
            stroke="none",
        )
    )

    for room in scene.rooms:
        drawing.append(
            _polygon(
                room.polygon,
                fill=room.fill,
                stroke=room.stroke,
                stroke_width=2,
            )
        )
        if room.label:
            label_x, label_y = _room_label_position(room)
            drawing.append(
                draw.Text(
                    room.label,
                    18,
                    label_x,
                    label_y,
                    fill="#334155",
                    font_family=FONT_FAMILY,
                    text_anchor="middle",
                    font_weight="bold",
                )
            )

    for link in scene.links:
        _draw_link(drawing, link, scene)

    for pipe in scene.pipes:
        _draw_pipe(drawing, pipe)

    for device in scene.devices:
        _draw_device(drawing, device)

    for label in scene.labels:
        _draw_label(
            drawing,
            label.text,
            label.box,
            label.font_size,
            label.color,
            label.anchor,
            label.bold,
        )

    for link in scene.links:
        _draw_link_label(drawing, link)

    for pipe in scene.pipes:
        _draw_pipe_label(drawing, pipe)

    svg = drawing.as_svg()
    if not svg.startswith("<?xml"):
        svg = '<?xml version="1.0" encoding="UTF-8"?>\n' + svg
    return svg
