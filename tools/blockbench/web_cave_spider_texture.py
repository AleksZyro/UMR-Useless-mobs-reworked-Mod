"""Paint the Webbed Cave Spider texture and glowmask into its box-UV layout.

Pixel-art rules (plan styleguide): limited ramps instead of noise, light from
above (top faces lighter, undersides darker), silk as the high-contrast accent,
eyes in a separate _glowmask. Faces follow Blockbench box UV:
up (u+z, v), down (u+z+x, v), side rows at v+z: east (u), north/front (u+z),
west (u+z+x), south/back (u+2z+x).

Usage: python tools/blockbench/web_cave_spider_texture.py [GEO] [--out DIR]
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DIR = ROOT / "Modelle" / "Blockbench" / "web_cave_spider"

CARAPACE = ["#1b1e27", "#2a2f3c", "#3d4456", "#5c6680", "#8a96b0"]  # dark -> light
ABDOMEN = ["#15171e", "#1f222c", "#2a2e3a"]
SILK = ["#6f7688", "#b6bccb", "#eef1f7"]
LEG = ["#20242f", "#30364a", "#7f89a0", "#c9d0de"]
FANG = ["#3d4456", "#a59d88", "#e4dcc6"]
EYE = ["#0e1016", "#5fc9e8", "#bff4ff"]


def rgba(hex_color: str, alpha: int = 255) -> tuple[int, int, int, int]:
    h = hex_color.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha


def faces(cube: dict) -> dict[str, tuple[int, int, int, int]]:
    (x, y, z), (u, v) = [int(s) for s in cube["size"]], [int(t) for t in cube["uv"]]
    return {
        "up": (u + z, v, x, z),
        "down": (u + z + x, v, x, z),
        "east": (u, v + z, z, y),
        "north": (u + z, v + z, x, y),
        "west": (u + z + x, v + z, z, y),
        "south": (u + 2 * z + x, v + z, x, y),
    }


class Painter:
    def __init__(self, size: int) -> None:
        self.img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        self.glow = Image.new("RGBA", (size, size), (0, 0, 0, 0))

    def rect(self, r: tuple[int, int, int, int], color: str, alpha: int = 255) -> None:
        x0, y0, w, h = r
        for yy in range(y0, y0 + h):
            for xx in range(x0, x0 + w):
                self.img.putpixel((xx, yy), rgba(color, alpha))

    def px(self, r: tuple[int, int, int, int], dx: int, dy: int, color: str, glow: bool = False) -> None:
        x0, y0, w, h = r
        if 0 <= dx < w and 0 <= dy < h:
            self.img.putpixel((x0 + dx, y0 + dy), rgba(color))
            if glow:
                self.glow.putpixel((x0 + dx, y0 + dy), rgba(color))

    def shaded_side(self, r: tuple[int, int, int, int], ramp: list[str]) -> None:
        """Vertical ramp: top row light, body mid, bottom row dark."""
        x0, y0, w, h = r
        self.rect(r, ramp[2])
        for dx in range(w):
            self.px(r, dx, 0, ramp[3])
            self.px(r, dx, h - 1, ramp[1])
        if h >= 4:
            for dx in range(w):
                self.px(r, dx, h - 2, ramp[1] if dx % 2 else ramp[2])

    def web(self, r: tuple[int, int, int, int], center: tuple[float, float],
            spokes: int = 8, rings: tuple[float, ...] = (3.5,), offset: float = 0) -> None:
        """Sparse orb-web: white spokes, one grey ring; most of the face stays dark."""
        x0, y0, w, h = r
        cx, cy = center
        reach = max(w, h)
        for k in range(spokes):
            a = math.radians(k * 360 / spokes + offset)
            for t in range(1, reach * 2):
                d = t / 2
                dx, dy = round(cx + math.cos(a) * d), round(cy + math.sin(a) * d)
                if 0 <= dx < w and 0 <= dy < h:
                    self.px(r, dx, dy, SILK[2])
        for rad in rings:
            for t in range(int(2 * math.pi * rad * 3) + 6):
                a = t / (rad * 3)
                dx, dy = round(cx + math.cos(a) * rad), round(cy + math.sin(a) * rad)
                if 0 <= dx < w and 0 <= dy < h and self.img.getpixel((x0 + dx, y0 + dy))[:3] != rgba(SILK[2])[:3]:
                    self.px(r, dx, dy, SILK[1])
        self.px(r, round(cx), round(cy), SILK[2])

def paint(geo: dict) -> Painter:
    desc = geo["minecraft:geometry"][0]
    p = Painter(desc["description"]["texture_width"])
    for bone in desc["bones"]:
        name = bone["name"]
        for cube in bone.get("cubes", []):
            f = faces(cube)
            if name == "abdomen":
                for key, r in f.items():
                    p.rect(r, ABDOMEN[1])
                    if key == "down":
                        p.rect(r, ABDOMEN[0])
                        continue
                    # Silk-wrapped sac: big orb on top, partial orbs on the sides and rear.
                    x0, y0, w, h = r
                    centre = {"up": (w / 2 - 0.5, h * 0.55), "south": (w / 2 - 0.5, h / 2 - 0.5),
                              "north": (w / 2 - 0.5, h - 1), "east": (w * 0.55, h * 0.35),
                              "west": (w * 0.45, h * 0.35)}[key]
                    style = {"up": (8, (3.5,), 0), "south": (4, (2,), 45), "north": (3, (), 225),
                             "east": (3, (), 200), "west": (3, (), 340)}[key]
                    p.web(r, centre, spokes=style[0], rings=style[1], offset=style[2])
                    for dx in range(w):
                        if key != "up":
                            p.px(r, dx, h - 1, ABDOMEN[0])
            elif name in ("body", "head"):
                for key, r in f.items():
                    if key == "up":
                        p.rect(r, CARAPACE[3])
                        x0, y0, w, h = r
                        for dx in range(w):  # rim
                            p.px(r, dx, 0, CARAPACE[4])
                            p.px(r, dx, h - 1, CARAPACE[2])
                        if name == "body":  # radial grooves from the fovea
                            for dy in range(1, h - 1):
                                p.px(r, w // 2, dy, CARAPACE[2])
                            for d in range(1, w // 2):
                                p.px(r, w // 2 - d, h // 2 - d // 2, CARAPACE[2])
                                p.px(r, w // 2 + d, h // 2 - d // 2, CARAPACE[2])
                    elif key == "down":
                        p.rect(r, CARAPACE[0])
                    else:
                        p.shaded_side(r, CARAPACE[1:5])
                if name == "head":
                    r = f["north"]
                    x0, y0, w, h = r
                    p.rect(r, CARAPACE[1])
                    for dx in range(w):
                        p.px(r, dx, 0, CARAPACE[3])
                    cx = w // 2
                    # Two big principal eyes (2x2) and four small secondary eyes.
                    for ex in (cx - 2, cx):
                        for oy in (1, 2):
                            for ox in (0, 1):
                                p.px(r, ex + ox, oy, EYE[1], glow=True)
                        p.px(r, ex, 1, EYE[2], glow=True)
                    for ex, ey in ((cx - 3, 0), (cx + 2, 0), (cx - 3, 3), (cx + 2, 3)):
                        p.px(r, ex, ey, EYE[1], glow=True)
            elif name.startswith("fang"):
                for key, r in f.items():
                    x0, y0, w, h = r
                    p.rect(r, FANG[1])
                    if key not in ("up", "down"):
                        p.px(r, 0, 0, FANG[0])
                        for dx in range(w):
                            p.px(r, dx, h - 1, FANG[2])
            elif name.startswith("leg_"):
                lower = name.endswith("_lower")
                for key, r in f.items():
                    p.rect(r, LEG[1] if key != "down" else LEG[0])
                # Bands along the length (box-UV length runs along u for x-long cubes).
                length = int(cube["size"][0])
                for key in ("up", "north", "south", "down"):
                    r = f[key]
                    x0, y0, w, h = r
                    for dy in range(h):
                        if lower:
                            p.px(r, 0, dy, LEG[2])            # knee band
                            p.px(r, length - 1, dy, LEG[3])   # pale tip
                            p.px(r, length - 2, dy, LEG[3])
                            p.px(r, length // 2, dy, LEG[2])
                        else:
                            p.px(r, length - 1, dy, LEG[2])   # knee band
                            p.px(r, length // 2, dy, LEG[0])
                    if key == "up":
                        for dx in range(w):
                            if dx not in (0, length - 1, length - 2, length // 2):
                                p.px(r, dx, 0, LEG[2] if (dx % 3 == 0) else LEG[1])
            elif name == "spinnerets":
                for key, r in f.items():
                    p.shaded_side(r, CARAPACE[0:4]) if key not in ("up", "down") else p.rect(r, CARAPACE[2])
                    if key == "south":
                        p.px(r, 1, 0, SILK[2])
            elif name.startswith("web_strand"):
                for key, r in f.items():
                    x0, y0, w, h = r
                    for dy in range(h):
                        for dx in range(w):
                            p.img.putpixel((x0 + dx, y0 + dy), rgba(SILK[2] if dy % 2 == 0 else SILK[1], 220 - dy * 18))
    return p


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("geo", nargs="?", type=Path, default=DEFAULT_DIR / "web_cave_spider.geo.json")
    parser.add_argument("--out", type=Path, default=DEFAULT_DIR)
    args = parser.parse_args(argv)
    p = paint(json.loads(args.geo.read_text(encoding="utf-8")))
    args.out.mkdir(parents=True, exist_ok=True)
    p.img.save(args.out / "web_cave_spider.png")
    p.glow.save(args.out / "web_cave_spider_glowmask.png")
    print(f"wrote {args.out / 'web_cave_spider.png'} and _glowmask.png ({p.img.size[0]} px)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
