from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from PIL import ImageFont

FONT_DIRS = [
    Path.home() / ".TinyTeX/texmf-dist/fonts/opentype/public/tex-gyre",
    Path("/usr/share/fonts/opentype/tex-gyre"),
    Path("/usr/share/fonts/truetype/dejavu"),
]
LINE_HEIGHT = 1.22


def _font_file(bold: bool) -> Path:
    names = ["texgyreheros-bold.otf", "DejaVuSans-Bold.ttf"] if bold else [
        "texgyreheros-regular.otf",
        "DejaVuSans.ttf",
    ]
    for directory in FONT_DIRS:
        for name in names:
            path = directory / name
            if path.exists():
                return path
    raise FileNotFoundError("no usable label font found")


@lru_cache(maxsize=64)
def _font(size: int, bold: bool) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(_font_file(bold)), size)


def _line_width(text: str, font_size: float, bold: bool) -> float:
    font = _font(max(1, round(font_size)), bold)
    return float(font.getlength(text))


def text_box(
    pos: tuple[float, float],
    text: str,
    font_size: float,
    anchor: str = "start",
    bold: bool = False,
) -> "Box":
    from .model import Box

    lines = text.split("\n")
    width = max((_line_width(line, font_size, bold) for line in lines), default=0.0)
    height = len(lines) * font_size * LINE_HEIGHT
    x, y = pos
    if anchor == "middle":
        x -= width / 2
    elif anchor == "end":
        x -= width
    return Box(x, y, width, height)
