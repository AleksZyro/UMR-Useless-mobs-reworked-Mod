"""Set tools (Balance / Celestial / Living / Voidbound), True Living Axe and Glowbait Rod: hand-drawn 16x16 art.

The PNGs must match the grids in tools/item_art/tool_grids.py (reproducible), stay vanilla-sized and clean
(opaque or fully transparent, <= 16 colours) and keep the vanilla handheld grip.
"""
import io
import json
import sys
import zipfile
from pathlib import Path

import pytest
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
    # Kampfaxt (Alpha 1): 3D double-bitted battle axe from sword_refpack.py, the 16x16 icon in the GUI
    axe = json.loads((ASSETS / "models/item/true_living_axe.json").read_text(encoding="utf-8"))
    assert axe["loader"] == "forge:separate_transforms"
    assert axe["perspectives"]["gui"]["textures"]["layer0"] == "usless_mobs:item/true_living_axe"
    assert axe["base"]["textures"]["main"] == "usless_mobs:item/true_living_axe_3d"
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


HOES = [f"{k}_hoe" for k in ("balance", "celestial", "living", "voidbound")]
VANILLA_JAR = Path.home() / ".gradle/caches/forge_gradle/minecraft_repo/versions/1.20.1/client-extra.jar"


def _mask(im):
    return [[im.getpixel((x, y))[3] > 0 for x in range(16)] for y in range(16)]


def test_set_hoes_use_exactly_the_vanilla_hoe_silhouette():
    want = [[ch != "." for ch in row] for row in G.VANILLA_HOE_MASK]
    for name in HOES:
        with Image.open(ASSETS / f"textures/item/{name}.png") as im:
            assert _mask(im.convert("RGBA")) == want, name


@pytest.mark.skipif(not VANILLA_JAR.is_file(), reason="Minecraft 1.20.1 client jar not in the Gradle cache")
def test_vanilla_hoe_mask_matches_the_client_jar():
    with zipfile.ZipFile(VANILLA_JAR) as jar:
        for vanilla in ("diamond_hoe", "netherite_hoe"):
            im = Image.open(io.BytesIO(jar.read(f"assets/minecraft/textures/item/{vanilla}.png"))).convert("RGBA")
            assert _mask(im) == [[ch != "." for ch in row] for row in G.VANILLA_HOE_MASK], vanilla
