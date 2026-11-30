"""Pixel sprites (8x8, 4 frames, vanilla particle scale, opaque pixels only) for the UMR material particles.

Each shape is drawn per frame from simple rules, so the frames evolve like the material:
splinters turn, spores pulse, ice shards glint, mist and wisps spread and thin out, the echo ring
opens. Writes textures/particle/<name>_<i>.png and particles/<name>.json.

Usage: python tools/visual_qa/build_umr_particles.py
"""
from __future__ import annotations

import json
import math
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "src/main/resources/assets/usless_mobs"


def hexc(h: str, a: int = 255):
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a


def frame(fn, i: int) -> Image.Image:
    img = Image.new("RGBA", (8, 8), (0, 0, 0, 0))
    for y in range(8):
        for x in range(8):
            c = fn(x - 3.5, 3.5 - y, i)
            if c:
                img.putpixel((x, y), c)
    return img


def splinter(x, y, i):  # a sliver of root wood, turning
    a = i * math.pi / 4
    u = x * math.cos(a) + y * math.sin(a)
    v = -x * math.sin(a) + y * math.cos(a)
    if abs(v) < 0.8 and abs(u) < 3.2:
        return hexc("#9a6c40" if v > 0 else "#5e3c22")
    return None


def spore(x, y, i):  # a round moss spore with a pale core that pulses
    r = math.hypot(x, y)
    if r < 1.0:
        return hexc("#d6f08a")
    if r < 1.8 + 0.3 * (i % 2):
        return hexc("#7a9e3c")
    return None


def shard(x, y, i):  # a thin diamond of ice with a moving glint
    if abs(x) / 1.6 + abs(y) / 3.4 > 1:
        return None
    if (x + y + i) % 4 < 0.6:
        return hexc("#ffffff")
    return hexc("#bfe9ff" if x < 0 else "#8fd3f4")


MIST_FRAMES = (  # a puff of cold air that opens and breaks up (opaque pixels, the particle fades it)
    ("........", "........", "...LL...", "..LWWL..", "..LWWL..", "...BB...", "........", "........"),
    ("........", "..LL.L..", ".LWWLWL.", ".LWWWWL.", ".BLWWLB.", "..BBBB..", "........", "........"),
    ("..L...L.", ".LWL.LWL", ".LWWLWWL", "..LWWWL.", ".BLL.LB.", "..B...B.", "........", "........"),
    (".L....L.", "LW....WL", ".L.LL.L.", "...WL...", ".L....L.", "BW...LB.", "........", "........"),
)
MIST_COLOURS = {"W": "#f4fbff", "L": "#cfeaff", "B": "#a9d3ee"}


def mist(x, y, i):
    ch = MIST_FRAMES[i][int(3.5 - y)][int(x + 3.5)]
    return hexc(MIST_COLOURS[ch]) if ch in MIST_COLOURS else None


def mote(colour_core, colour_glow):
    def fn(x, y, i):
        r = math.hypot(x, y)
        if r < 0.8:
            return hexc(colour_core)
        if r < 2.0 - 0.3 * i:
            return hexc(colour_glow)
        return None
    return fn


def wisp(x, y, i):  # a curl of void smoke
    yy = y + i * 0.5
    cx = 1.2 * math.sin(yy * 0.9)
    d = abs(x - cx)
    if d < 1.4 and abs(y) < 3.5:
        return hexc("#a35ad6" if d < 0.6 else "#5a2a8a" if abs(y) < 2.5 else "#3a1a5c")
    return None


def coral(x, y, i):  # a little broken coral branch
    # pixel centres sit on half steps: a stem that forks twice, like a staghorn coral tip
    pts = [(-0.5, -2.5), (-0.5, -1.5), (-0.5, -0.5), (-1.5, 0.5), (-2.5, 1.5), (0.5, 0.5), (1.5, 1.5),
           (1.5, 2.5), (0.5, 2.5) if i % 2 else (2.5, 2.5)]
    if any(abs(x - px) < 0.4 and abs(y - py) < 0.4 for px, py in pts):
        return hexc("#ffb0c8" if y > 1 else "#ff7aa8" if y > -1 else "#d8467a")
    return None


def ring(x, y, i):  # the bat's echo: a thin circle that opens
    r = math.hypot(x, y)
    target = 1.5 + 0.6 * i  # always an open ring, never a filled blob
    if abs(r - target) < 0.45:
        return hexc("#e8dcff" if y > 0 else "#b8a8e0")  # the particle fades it
    return None


def silk(x, y, i):  # a loose thread of silk
    yy = 0.8 * math.sin(x * 0.9 + i)
    if abs(y - yy) < 0.5 and abs(x) < 3.5:
        return hexc("#f2f0ec")
    return None


def fur(x, y, i):  # a tuft of ocelot fur: tan hairs with a dark tip
    for k in (-1, 0, 1):
        if abs(x - k * (0.8 + 0.2 * i) - y * 0.2 * k) < 0.5 and -2.5 < y < 2.5:
            return hexc("#3f2414" if y > 1.6 else "#c49a59")
    return None


SHAPES = {
    "root_splinter": splinter, "moss_spore": spore, "frost_shard": shard, "frost_mist": mist,
    "crimson_mote": mote("#ffc4b8", "#e0283c"), "void_wisp": wisp, "coral_fleck": coral,
    "allay_mote": mote("#ffffff", "#86ecee"), "echo_ring": ring, "silk_strand": silk, "fur_tuft": fur,
}


def main() -> int:
    tex = ASSETS / "textures/particle"
    defs = ASSETS / "particles"
    tex.mkdir(parents=True, exist_ok=True)
    defs.mkdir(parents=True, exist_ok=True)
    for name, fn in SHAPES.items():
        for i in range(4):
            frame(fn, i).save(tex / f"{name}_{i}.png")
        (defs / f"{name}.json").write_text(json.dumps(
            {"textures": [f"usless_mobs:{name}_{i}" for i in range(4)]}, indent=2) + "\n", encoding="utf-8")
        print(f"UMR_PARTICLE {name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
