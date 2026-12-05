"""Silberfisch-Königin: the royal recolour of the corrupted silverfish atlas (same UV layout, so the V07 geometry and
V08 animation apply unchanged) and the 16x16 icon of the Verderbter Lockruf (a bone whistle with a corrupted crystal).

    python tools/item_art/build_queen_assets.py
"""
from __future__ import annotations

import colorsys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
ATLAS = ROOT / "src/main/mobs/endermite/resources/assets/usless_mobs/textures/entity/silverfish_v06.png"
QUEEN = ROOT / "src/main/mobs/endermite/resources/assets/usless_mobs/textures/entity/silverfish_queen.png"
LURE = ROOT / "src/main/resources/assets/usless_mobs/textures/item/corrupted_lure.png"


def royal(px: tuple[int, int, int, int]) -> tuple[int, int, int, int]:
    r, g, b, a = px
    if a == 0:
        return px
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    if s < 0.18:            # the grey chitin: deep royal violet, a little darker
        h, s, v = 0.76, 0.42 + s, v * 0.82
    else:                   # the corrupted crystals: shift towards gold
        h, s, v = 0.12, min(1.0, s * 1.1), min(1.0, v * 1.08)
    r, g, b = colorsys.hsv_to_rgb(h, s, v)
    return int(r * 255), int(g * 255), int(b * 255), a


LURE_GRID = [
    "................",
    "................",
    "..........cc....",
    ".........cCCc...",
    "........cCWCc...",
    ".......bbcCc....",
    "......bBBbc.....",
    ".....bBWBb......",
    "....bBBBb.......",
    "...bBBBb........",
    "..bBhBb.........",
    "..bBBb..........",
    "..obb...........",
    ".oo.............",
    "................",
    "................",
]
LURE_COLOURS = {
    ".": (0, 0, 0, 0), "b": (120, 104, 86, 255), "B": (214, 200, 172, 255), "W": (246, 240, 226, 255),
    "h": (70, 58, 50, 255), "c": (74, 36, 112, 255), "C": (168, 96, 232, 255), "o": (96, 70, 40, 255),
}


def main() -> None:
    atlas = Image.open(ATLAS).convert("RGBA")
    out = Image.new("RGBA", atlas.size)
    out.putdata([royal(px) for px in atlas.getdata()])
    out.save(QUEEN)
    icon = Image.new("RGBA", (16, 16))
    for y, row in enumerate(LURE_GRID):
        for x, ch in enumerate(row):
            icon.putpixel((x, y), LURE_COLOURS[ch])
    icon.save(LURE)


if __name__ == "__main__":
    main()
