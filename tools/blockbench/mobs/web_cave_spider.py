"""Webbed Cave Spider on the shared toolkit (anatomical rework 28.11.2026).

The spider keeps its own three-part pipeline: geometry from web_cave_spider.py (variant F), the
texture painter from web_cave_spider_texture.py and the clips from web_cave_spider_anim.py.
Vanilla texel density (1 texel per model pixel, per-face UVs); the eye plate gets 2 texels per
pixel so the eight eyes (two rows) have room.
"""
from __future__ import annotations

from umr_mob import to_geo_hd
import web_cave_spider
import web_cave_spider_anim
import web_cave_spider_texture


def bones():
    return web_cave_spider.build_bones(web_cave_spider.VARIANTS["F"])


def clips() -> dict:
    anims = web_cave_spider_anim.build()["animations"]
    return {k.rsplit(".", 1)[1]: v for k, v in anims.items()}


FACE_DENSITY = {"head:north": 2}


def post_geo(geo: dict) -> None:
    """Per-face UVs at 1 texel per model pixel (the build only switches to per-face UVs above
    density 1; the surface painter needs them), the eye plate at 2."""
    hd = to_geo_hd(bones(), "geometry.web_cave_spider", 1, bounds=(3, 2), sizes=(64, 128, 256),
                   face_density=FACE_DENSITY)
    geo.clear()
    geo.update(hd)


SPEC = {
    "name": "Webbed Cave Spider", "name_de": "Netz-Höhlenspinne", "faction": "Living", "density": 1,
    "summary": "Höhlenspinne mit eingesponnenem Hinterleib: verschiesst lähmende Netze und legt Netzfallen unter ihre Beute.",
    "abilities": ["Netzschuss: Langsamkeit IV, Schwäche, Abbaulähmung", "Netzfalle als Wolke am Boden",
                  "Giftbiss der Höhlenspinne", "Wird schneller, wenn sie an Wänden hängt"],
    "sounds": [], "triggers": ["web_cast"],
    "bones": bones, "clips": clips, "post_geo": post_geo, "scale": 0.7, "bounds": (3, 2),
    "materials": web_cave_spider_texture.MATERIALS,
}
