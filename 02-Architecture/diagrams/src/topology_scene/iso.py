from __future__ import annotations

import math


def iso_project(
    x: float,
    y: float,
    z: float = 0.0,
    angle: float = 30.0,
) -> tuple[float, float]:
    """Project scene axes onto a stylized isometric screen plane."""
    radians = math.radians(angle)
    screen_x = x + y * math.cos(radians) + z * 0.5 * math.cos(radians)
    screen_y = y * math.sin(radians) - z
    return (screen_x, screen_y)
