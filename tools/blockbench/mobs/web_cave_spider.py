"""Webbed Cave Spider on the shared toolkit: geometry and clips from web_cave_spider.py /
web_cave_spider_anim.py (variant F, unchanged), HD materials from the Codex study
(tiles: 0 carapace, 1 silk-wrapped abdomen, 2 silk, 3 face, 4 leg, 5 leg tip, 6 underside,
7 fang, 8 spinnerets)."""
from __future__ import annotations

from umr_mob import sheet_mat
import web_cave_spider
import web_cave_spider_anim


def bones():
    return web_cave_spider.build_bones(web_cave_spider.VARIANTS["F"])


def clips() -> dict:
    anims = web_cave_spider_anim.build()["animations"]
    return {k.rsplit(".", 1)[1]: v for k, v in anims.items()}


def _leg(p, cube, name):
    tile = 5 if name.endswith("_lower") else 4
    sheet_mat("web_cave_spider", {"down": 6, "*": tile})(p, cube, name)


import math as _m
from surface import hexc as _c, texels as _texels

# Eight eyes like a real spider: two large anterior median eyes, the anterior laterals beside them,
# the posterior row above. Nothing else on the face: the chelicerae are their own cubes below.
_EYES = [(0.55, 7.05, 0.47), (1.6, 6.95, 0.34), (0.85, 7.95, 0.3), (1.85, 7.8, 0.3)]
CARAPACE, CARAPACE_DARK, EYE, EYE_HI, EYE_RIM = "#2b2f3a", "#1a1d25", "#5ac8ff", "#d9f6ff", "#0c0e14"


def _head(p, cube, name):
    sheet_mat("web_cave_spider", {"*": 0})(p, cube, name)  # carapace on every side
    for tx, ty, (x, y, z), n in _texels(cube):
        if n != (0, 0, -1):
            continue
        col, glow = (CARAPACE_DARK if y < 5.6 else CARAPACE), False
        for ex, ey, r in _EYES:
            d = _m.hypot(abs(x) - ex, y - ey)
            if d < r:
                col, glow = (EYE_HI if (abs(x) - ex) * (1 if x > 0 else -1) < -0.1 and y - ey > 0.1 else EYE), True
            elif d < r + 0.14:
                col, glow = EYE_RIM, False
        p.img.putpixel((tx, ty), _c(col))
        if glow:
            p.glow.putpixel((tx, ty), _c(col))


def _fang(p, cube, name):
    """Chelicera: dark and bristly at the base, the curved fang tip glossy and pale."""
    for tx, ty, (x, y, z), n in _texels(cube):
        tip = y < 2.8
        p.img.putpixel((tx, ty), _c("#d8c9a8" if tip and n[2] <= 0 else "#8a7a5c" if tip else "#20232b"))


SPEC = {
    "face_density": {'head:north': 7},  # whole study tile, crisp 1:1 on the face (no squashed blur)
    "name": "Webbed Cave Spider", "name_de": "Netz-Höhlenspinne", "faction": "Living", "density": 2,
    "summary": "Höhlenspinne mit eingesponnenem Hinterleib: verschiesst lähmende Netze und legt Netzfallen unter ihre Beute.",
    "abilities": ["Netzschuss: Langsamkeit IV, Schwäche, Abbaulähmung", "Netzfalle als Wolke am Boden",
                  "Giftbiss der Höhlenspinne", "Wird schneller, wenn sie an Wänden hängt"],
    "sounds": [], "triggers": ["web_cast"],
    "bones": bones, "clips": clips, "scale": 0.7, "bounds": (3, 2),
    "materials": [("abdomen", sheet_mat("web_cave_spider", {"down": 6, "*": 1})),
                  ("head", _head),
                  ("fang_", _fang),
                  ("spinnerets", sheet_mat("web_cave_spider", {"*": 8})),
                  ("web_strand", sheet_mat("web_cave_spider", {"*": 2}, shade=0)),
                  ("leg_", _leg),
                  ("*", sheet_mat("web_cave_spider", {"down": 6, "*": 0}))],
}
