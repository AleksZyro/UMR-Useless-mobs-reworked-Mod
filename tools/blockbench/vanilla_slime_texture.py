"""Repaint UMR slimes that use the vanilla SlimeRenderer (64x32 vanilla layout).

Layout (vanilla SlimeModel / SlimeOuterLayer): outer 8x8x8 at uv (0,0), translucent (vanilla alpha 180,
rendered by SlimeOuterLayer with entityTranslucent); inner core 6x6x6 at (0,16), eyes 2x2x2 at (32,0)
and (32,4), mouth 1x1x1 at (32,8), all opaque (cutout). Eye fronts are (34,2) and (34,6); the pupil sits
on the inner side like vanilla (35,3) / (34,7).

The approved runtime art lives in Grafiken/entity and is pinned by test_approved_slime_textures.
ender_schleim and goldener_schleim were repainted by hand-placed pixels on the owner's request
(30.11.2026: "gold colours" / "the Ender slime should be made better, texture-wise"); blauer_schleim
stays Andrin's approved art and is never written by this script.

Usage: python tools/blockbench/vanilla_slime_texture.py [ender_schleim goldener_schleim] [--install] [--approve]
  --install  writes the runtime texture, --approve also refreshes the approved copy in Grafiken/entity.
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
APPROVED = ROOT / "Grafiken" / "entity"

SIDES = ("north", "east", "south", "west")


def cube(size, uv):
    return {"size": list(size), "uv": list(uv)}


OUTER = faces(cube((8, 8, 8), (0, 0)))
INNER = faces(cube((6, 6, 6), (0, 16)))
EYES = (faces(cube((2, 2, 2), (32, 0))), faces(cube((2, 2, 2), (32, 4))))
MOUTH = faces(cube((1, 1, 1), (32, 8)))
PUPIL = ((1, 1), (0, 1))  # vanilla: right eye pupil at its inner lower texel, left eye mirrored

# Deliberate 2-texel clusters (lighter jelly) per outer side face; the front keeps the eye rows
# (2-3) and the mouth row (5) clear so the face behind the shell stays readable.
CLUSTERS = {
    "north": [(4, 1), (5, 1), (1, 6), (2, 6)],
    "east": [(4, 2), (5, 2), (2, 5), (2, 6)],
    "south": [(2, 3), (3, 3), (5, 5), (5, 6)],
    "west": [(2, 2), (3, 2), (5, 5), (6, 5)],
    "up": [(4, 2), (5, 2), (2, 5), (3, 5)],
}


def shell(p: Painter, tone: dict, stars: dict, alpha: int = 180) -> None:
    """Translucent jelly: lit top row and gloss corner, shaded bottom row, a few clusters and sparks."""
    for key, r in OUTER.items():
        if key == "down":
            p.fill(r, tone["dark"], alpha=alpha)
            continue
        if key == "up":
            p.fill(r, tone["mid"], alpha=alpha)
            for i in range(8):
                for edge in ((i, 0), (0, i)):
                    p.px(r, *edge, tone["light"], alpha=alpha + 15)
            for i in range(1, 8):
                for edge in ((i, 7), (7, i)):
                    p.px(r, *edge, tone["base"], alpha=alpha)
        else:
            p.fill(r, tone["base"], alpha=alpha)
            for i in range(8):
                p.px(r, i, 0, tone["mid"], alpha=alpha + 10)
                p.px(r, i, 7, tone["dark"], alpha=alpha + 15)
            p.px(r, 1, 1, tone["gloss"], alpha=alpha + 40)
            p.px(r, 2, 1, tone["light"], alpha=alpha + 25)
            if key != "north":  # on the front (1,2) would wash over the right eye
                p.px(r, 1, 2, tone["light"], alpha=alpha + 25)
        for dx, dy in CLUSTERS.get(key, ()):
            p.px(r, dx, dy, tone["mid"], alpha=alpha + 5)
        for dx, dy, c in stars.get(key, ()):
            p.px(r, dx, dy, tone[c], alpha=min(255, alpha + 50))


def core(p: Painter, tone: dict) -> None:
    """Opaque inner core: one-texel darker rim like vanilla, a lit corner and a shaded corner."""
    for key, r in INNER.items():
        rim, body = (tone["rim"], tone["body"]) if key != "down" else (tone["rim_dark"], tone["shade"])
        p.fill(r, body)
        for i in range(6):
            for edge in ((i, 0), (i, 5), (0, i), (5, i)):
                p.px(r, *edge, rim)
        if key == "down":
            continue
        p.px(r, 1, 1, tone["glint"])
        p.px(r, 2, 1, tone["lit"])
        p.px(r, 1, 2, tone["lit"])
        for dx, dy in ((4, 4), (3, 4), (4, 3)):
            p.px(r, dx, dy, tone["shade"])
        for dx, dy in tone.get("marks", {}).get(key, ()):
            p.px(r, dx, dy, tone["shade"])


def face(p: Painter, eye: dict, mouth: str) -> None:
    for k, rects in enumerate(EYES):
        for key, r in rects.items():
            p.fill(r, eye["side"])
        front = rects["north"]
        p.fill(front, eye["iris"])
        p.px(front, *eye.get("lit_at", (0, 0)), eye["lit"])
        p.px(front, *PUPIL[k], eye["pupil"])
    for r in MOUTH.values():
        p.fill(r, mouth)


ENDER = {
    "alpha": 160,  # a little clearer than vanilla 180 so the pearl core and the eyes read through the dark jelly
    # obsidian-purple jelly with a few end-sky sparks
    "shell": {"dark": "#1c0a30", "base": "#34185c", "mid": "#4a237c", "light": "#6a3fa8", "gloss": "#a37fe0",
              "spark": "#e2c4ff", "spark2": "#b585f2"},
    "stars": {"north": [(6, 5, "spark2")], "east": [(5, 4, "spark"), (2, 2, "spark2")],
              "south": [(5, 2, "spark"), (2, 6, "spark2")], "west": [(2, 4, "spark"), (5, 2, "spark2")],
              "up": [(5, 5, "spark"), (2, 3, "spark2"), (6, 2, "spark2")]},
    # calm ender-pearl core
    "core": {"rim": "#105c52", "rim_dark": "#0a3632", "body": "#24a08a", "lit": "#4fd4b8", "glint": "#9cf2df",
             "shade": "#1a7d6c", "marks": {"north": [(3, 2)], "south": [(2, 3)], "up": [(3, 3)]}},
    # enderman eyes: violet-magenta with a pale lit texel and a dark pupil on the inner side
    "eye": {"side": "#8a16b8", "iris": "#e02cff", "lit": "#f7c2ff", "pupil": "#3a0657"},
    "mouth": "#160523",
}

GOLDEN = {
    # gold-block ramp: #8A5A06 / #C2810E / #E9B115 / #FDF55F / #FFF7A8
    "shell": {"dark": "#c2810e", "base": "#e9b115", "mid": "#f6d23a", "light": "#fdf55f", "gloss": "#fff7a8",
              "spark": "#fff7a8", "spark2": "#fdf55f"},
    "stars": {"north": [(6, 5, "spark")], "east": [(5, 4, "spark")], "south": [(5, 2, "spark")],
              "west": [(2, 4, "spark")], "up": [(5, 5, "spark"), (2, 3, "spark2")]},
    "core": {"rim": "#c2810e", "rim_dark": "#8a5a06", "body": "#e9b115", "lit": "#fdf55f", "glint": "#fff7a8",
             "shade": "#d4980f"},
    "eye": {"side": "#4a2c00", "iris": "#3a2200", "lit": "#6e4a06", "pupil": "#120900", "lit_at": (0, 0)},
    "mouth": "#2a1800",
}

SLIMES = {"ender_schleim": ENDER, "goldener_schleim": GOLDEN}


def paint(spec: dict) -> Painter:
    p = Painter(64)
    p.img = p.img.crop((0, 0, 64, 32))
    p.glow = p.glow.crop((0, 0, 64, 32))
    shell(p, spec["shell"], spec["stars"], spec.get("alpha", 180))
    core(p, spec["core"])
    face(p, spec["eye"], spec["mouth"])
    return p


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("names", nargs="*", help=f"subset of {', '.join(SLIMES)} (default: all)")
    parser.add_argument("--install", action="store_true", help="write the runtime texture")
    parser.add_argument("--approve", action="store_true", help="also refresh Grafiken/entity (owner-approved art)")
    args = parser.parse_args(argv)
    unknown = sorted(set(args.names) - set(SLIMES))
    if unknown:
        parser.error(f"unknown slime(s) {unknown}; blauer_schleim is approved art and not painted here")
    OUT.mkdir(parents=True, exist_ok=True)
    for name in args.names or list(SLIMES):
        img = paint(SLIMES[name]).img
        img.save(OUT / f"{name}.png")
        lum = sorted(0.2126 * r + 0.7152 * g + 0.0722 * b for r, g, b, a in img.getdata() if a > 20)
        contrast = lum[int(len(lum) * 0.95)] - lum[int(len(lum) * 0.05)]
        print(f"{name:18} 64x32 contrast={contrast:.0f}")
        if args.install:
            img.save(ASSETS / f"{name}.png")
        if args.approve:
            img.save(APPROVED / f"{name}.png")
    return 0


if __name__ == "__main__":
    sys.exit(main())
