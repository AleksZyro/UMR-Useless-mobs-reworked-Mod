"""Repaint UMR slimes that use the vanilla SlimeRenderer (64x32 vanilla layout).

Layout (vanilla SlimeModel / SlimeOuterLayer): outer 8x8x8 at uv (0,0), translucent;
inner core 6x6x6 at (0,16); eyes 2x2x2 at (32,0) and (32,4); mouth 1x1x1 at (32,8).

Usage: python tools/blockbench/vanilla_slime_texture.py [--install]
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from umr_mob import Painter, faces  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "Modelle" / "Blockbench" / "vanilla_slimes"
ASSETS = ROOT / "src/main/resources/assets/usless_mobs/textures/entity"

SLIMES = {
    "blauer_schleim": {"ramp": ["#04212b", "#0b4a5e", "#16809a", "#3cb7cf", "#a6ecf7"], "eye": "#031018"},
    "ender_schleim": {"ramp": ["#0c0420", "#2a0f55", "#5222a0", "#8a4fe0", "#d6b8ff"], "eye": "#ff4fd8"},
    "goldener_schleim": {"ramp": ["#3a2500", "#7a5200", "#c98f12", "#f2c63a", "#fff0a6"], "eye": "#3a1f00"},
}


def cube(size, uv):
    return {"size": list(size), "uv": list(uv)}


def paint(spec: dict) -> Painter:
    ramp = spec["ramp"]
    p = Painter(64)
    p.img = p.img.crop((0, 0, 64, 32))
    outer = faces(cube((8, 8, 8), (0, 0)))
    for key, r in outer.items():  # translucent jelly shell with light rim and a glossy corner
        p.fill(r, ramp[3], alpha=150)
        for dx in range(r[2]):
            p.px(r, dx, 0, ramp[4], alpha=200)
            p.px(r, dx, r[3] - 1, ramp[2], alpha=180)
        for dy in range(r[3]):
            p.px(r, 0, dy, ramp[4], alpha=190)
            p.px(r, r[2] - 1, dy, ramp[2], alpha=170)
        p.px(r, 1, 1, "#ffffff", alpha=230)
        p.px(r, 2, 1, "#ffffff", alpha=200)
        p.px(r, 1, 2, "#ffffff", alpha=200)
    inner = p.shade(cube((6, 6, 6), (0, 16)), ramp)
    for r in inner.values():
        p.speckle(r, [ramp[1]], every=3, seed=r[0])
    for uv in ((32, 0), (32, 4)):
        for r in faces(cube((2, 2, 2), uv)).values():
            p.fill(r, spec["eye"])
        p.px(faces(cube((2, 2, 2), uv))["north"], 0, 0, "#ffffff")
    for r in faces(cube((1, 1, 1), (32, 8))).values():
        p.fill(r, ramp[0])
    return p


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--install", action="store_true")
    args = parser.parse_args(argv)
    OUT.mkdir(parents=True, exist_ok=True)
    for name, spec in SLIMES.items():
        img = paint(spec).img
        img.save(OUT / f"{name}.png")
        lum = sorted(0.2126 * r + 0.7152 * g + 0.0722 * b for r, g, b, a in img.getdata() if a > 20)
        contrast = lum[int(len(lum) * 0.95)] - lum[int(len(lum) * 0.05)]
        print(f"{name:18} 64x32 contrast={contrast:.0f}")
        if args.install:
            img.save(ASSETS / f"{name}.png")
    return 0


if __name__ == "__main__":
    sys.exit(main())
