#!/usr/bin/env python3
"""Render the isometric icon sheet for style review."""

from __future__ import annotations

import argparse
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ICON_DIR = ROOT / "assets" / "icons3d"
CANVAS = (1100, 960)
BACKGROUND = "#F8FAFC"
INK = "#1F2933"
MUTED = "#52606D"
ACCENT = "#0B3D91"
CELL_W = 330
CELL_H = 250
GRID_X = 55
GRID_Y = 110
ICON_SIZE = 190
LABELS = {
    "ap": "AP",
    "cloud": "Cloud",
    "l2-switch": "L2 Switch",
    "l3-switch": "L3 Switch",
    "pc": "PC",
    "router": "Router",
    "server": "Server",
    "ups": "UPS",
    "wlc": "WLC",
}


def _font(size: int) -> ImageFont.ImageFont:
    for candidate in (
        "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/TTF/DejaVuSans.ttf",
    ):
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default(size=size)


def _png(icon: Path, width: int, directory: Path) -> Image.Image:
    target = directory / f"{icon.stem}-{width}.png"
    subprocess.run(
        ["rsvg-convert", "-f", "png", "-w", str(width), "-o", str(target), str(icon)],
        check=True,
    )
    return Image.open(target).convert("RGBA")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default=str(ROOT / "rendered" / "icon-sheet.png"))
    args = parser.parse_args()

    icons = sorted(ICON_DIR.glob("*.svg"))
    sheet = Image.new("RGB", CANVAS, BACKGROUND)
    draw = ImageDraw.Draw(sheet)
    draw.text((GRID_X, 34), "SRWE Class A Device Icons", font=_font(38), fill=ACCENT)
    draw.text(
        (GRID_X, 78),
        "Isometric style gate · 30° projection · layered shadows, no filters",
        font=_font(20),
        fill=MUTED,
    )

    with tempfile.TemporaryDirectory() as temp:
        temp_dir = Path(temp)
        for index, icon in enumerate(icons):
            row, column = divmod(index, 3)
            x = GRID_X + column * CELL_W
            y = GRID_Y + row * CELL_H
            image = _png(icon, 512, temp_dir).resize(
                (ICON_SIZE, ICON_SIZE), Image.LANCZOS
            )
            sheet.paste(image, (x + (CELL_W - ICON_SIZE) // 2, y), image)
            label = LABELS.get(icon.stem, icon.stem.replace("-", " ").title())
            draw.text(
                (x + CELL_W // 2, y + 200),
                label,
                font=_font(22),
                fill=INK,
                anchor="mm",
            )
            small = image.resize((32, 32), Image.LANCZOS)
            sheet.paste(small, (x + CELL_W // 2 - 16, y + 222), small)

    draw.text(
        (GRID_X, CANVAS[1] - 38),
        "Bottom previews are 32 px. Source: assets/icons3d/*.svg",
        font=_font(17),
        fill=MUTED,
    )
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
