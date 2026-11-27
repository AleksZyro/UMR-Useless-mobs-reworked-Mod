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


SPEC = {
    "face_density": {'head:north': 7},  # whole study tile, crisp 1:1 on the face (no squashed blur)
    "name": "Webbed Cave Spider", "name_de": "Netz-Höhlenspinne", "faction": "Living", "density": 2,
    "summary": "Höhlenspinne mit eingesponnenem Hinterleib: verschiesst lähmende Netze und legt Netzfallen unter ihre Beute.",
    "abilities": ["Netzschuss: Langsamkeit IV, Schwäche, Abbaulähmung", "Netzfalle als Wolke am Boden",
                  "Giftbiss der Höhlenspinne", "Wird schneller, wenn sie an Wänden hängt"],
    "sounds": [], "triggers": ["web_cast"],
    "bones": bones, "clips": clips, "scale": 0.7, "bounds": (3, 2),
    "materials": [("abdomen", sheet_mat("web_cave_spider", {"down": 6, "*": 1})),
                  ("head", sheet_mat("web_cave_spider", {"north": 3, "*": 0}, fit=(3,), glow=(3,), fit_faces=("north",))),
                  ("fang_", sheet_mat("web_cave_spider", {"*": 7})),
                  ("spinnerets", sheet_mat("web_cave_spider", {"*": 8})),
                  ("web_strand", sheet_mat("web_cave_spider", {"*": 2}, shade=0)),
                  ("leg_", _leg),
                  ("*", sheet_mat("web_cave_spider", {"down": 6, "*": 0}))],
}
