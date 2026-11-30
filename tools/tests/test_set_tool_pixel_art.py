"""Set tools (Balance / Celestial / Living / Voidbound), True Living Axe and Glowbait Rod: hand-drawn 16x16 art.

The PNGs must match the grids in tools/item_art/tool_grids.py (reproducible), stay vanilla-sized and clean
(opaque or fully transparent, <= 16 colours) and keep the vanilla handheld grip.
"""
import json
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "src/main/resources/assets/usless_mobs"
sys.path.insert(0, str(ROOT / "tools/item_art"))

import tool_grids as G  # noqa: E402

TOOLS = [f"{k}_{t}" for k in ("balance", "celestial", "living", "voidbound") for t in ("axe", "pickaxe", "shovel", "hoe")]


def _pixels(path):
    with Image.open(path) as im:
        im = im.convert("RGBA")
        return im.size, list(im.getdata())


def test_textures_match_the_hand_drawn_grids():
    for name in TOOLS + ["true_living_axe", "glowbait_fishing_rod"]:
        size, px = _pixels(ASSETS / f"textures/item/{name}.png")
        assert size == (16, 16), name
        assert px == list(G.image(name).getdata()), f"{name}: run python tools/item_art/build_tools.py"
    size, px = _pixels(ASSETS / "textures/item/glowbait_fishing_rod_cast.png")
    assert px == list(G.image_rows("glowbait_fishing_rod_cast", G.glowbait_cast_rows()).getdata())


def test_clean_pixel_art_palette():
    for name in TOOLS + ["true_living_axe", "glowbait_fishing_rod", "glowbait_fishing_rod_cast"]:
        _, px = _pixels(ASSETS / f"textures/item/{name}.png")
        assert all(p[3] in (0, 255) for p in px), f"{name}: partial alpha"
        colours = {p for p in px if p[3]}
        assert 6 <= len(colours) <= 16, (name, len(colours))


def test_tool_models_keep_the_vanilla_handheld_grip():
    handheld = {
        "thirdperson_righthand": {"rotation": [0, -90, 55], "translation": [0, 4, 0.5], "scale": [0.85, 0.85, 0.85]},
        "firstperson_righthand": {"rotation": [0, -90, 25], "translation": [1.13, 3.2, 1.13], "scale": [0.68, 0.68, 0.68]},
    }
    for name in TOOLS:
        model = json.loads((ASSETS / f"models/item/{name}.json").read_text(encoding="utf-8"))
        assert model["textures"]["0"] == f"usless_mobs:item/{name}"
        for key, want in handheld.items():
            assert model["display"][key] == want, (name, key)
        for el in model["elements"]:
            assert all(0 <= c <= 16 for c in el["from"] + el["to"]), name
    axe = json.loads((ASSETS / "models/item/true_living_axe.json").read_text(encoding="utf-8"))
    assert axe["parent"] == "minecraft:item/handheld"
    rod = json.loads((ASSETS / "models/item/glowbait_fishing_rod.json").read_text(encoding="utf-8"))
    assert rod["parent"] == "minecraft:item/handheld_rod"
    assert rod["overrides"] == [{"predicate": {"cast": 1}, "model": "usless_mobs:item/glowbait_fishing_rod_cast"}]
    java = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ClientModEvents.java").read_text(encoding="utf-8")
    assert "ModItems.GLOWBAIT_FISHING_ROD.get()" in java and 'withDefaultNamespace("cast")' in java


def test_every_set_tool_has_a_distinct_head():
    seen = {}
    for name in TOOLS:
        payload = G.image(name).tobytes()
        assert payload not in seen, (name, seen.get(payload))
        seen[payload] = name
