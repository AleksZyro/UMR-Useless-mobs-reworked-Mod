"""Pixel rules of the hand-authored 32x32 swords (tools/item_art/sword_art.py) and their installed assets."""
import json
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "item_art"))
import sword_art as A  # noqa: E402
import sword_plates as S  # noqa: E402

ASSETS = ROOT / "src/main/resources/assets/usless_mobs"
NB4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
SWORDS = ("schleimkern_schwert", "netherite_slime_core_sword", "void_slime_core_sword", "balance_slime_core_sword",
          "celestial_slime_core_sword", "true_void_sword", "true_celestial_sword")


def test_all_seven_swords_are_hand_authored_grids():
    assert set(A.GRIDS) == set(SWORDS) == set(A.DEPTHS) == set(A.PALETTES)
    for name in SWORDS:
        assert len(A.GRIDS[name]) == 32 and all(len(r) == 32 for r in A.GRIDS[name])
        assert len(A.DEPTHS[name]) == 32 and all(len(r) == 32 for r in A.DEPTHS[name])
        for row, drow in zip(A.GRIDS[name], A.DEPTHS[name]):
            for ch, d in zip(row, drow):
                assert (ch == ".") == (d == "0"), name
                assert d in "02345", name


def test_pixel_rules_outline_palette_orphans():
    for name in SWORDS:
        g = A.GRIDS[name]
        outline = {chars[0] for chars, _ in A.PALETTES[name]}
        pal = A.palette(A.PALETTES[name])
        used = {ch for r in g for ch in r if ch != "."}
        assert len({pal[c] for c in used}) <= 16, name
        for c in used:
            assert max(pal[c]) >= 0x1a, (name, c, "pure black")

        def at(x, y):
            return g[y][x] if 0 <= x < 32 and 0 <= y < 32 else "."
        for y in range(32):
            for x in range(32):
                ch = g[y][x]
                if ch == ".":
                    continue
                nb = [at(x + dx, y + dy) for dx, dy in NB4]
                assert any(n != "." for n in nb), (name, x, y, "orphan pixel")
                if "." in nb:
                    assert ch in outline, (name, x, y, ch, "silhouette edge must be an outline tone")


def test_grip_sits_on_the_vanilla_grip_line():
    for name in SWORDS:
        sp = A.SWORDS[name]()
        grip = [(x, y) for (x, y) in sp.px if -22 <= x - y <= -17]
        assert grip and all(abs(x + y - 31) <= 2 for x, y in grip), name


def test_installed_textures_and_models_match_the_art():
    for name in SWORDS:
        sp = A.SWORDS[name]()
        im = Image.open(ASSETS / f"textures/item/{name}.png").convert("RGBA")
        assert im.size == (32, 32)
        assert {im.getpixel((x, y))[3] for x in range(32) for y in range(32)} <= {0, 255}
        for y in range(32):
            for x in range(32):
                p = im.getpixel((x, y))
                if (x, y) in sp.px:
                    assert p[:3] == sp.px[(x, y)][0] and p[3] == 255, (name, x, y)
                else:
                    assert p[3] == 0, (name, x, y)
        model = json.loads((ASSETS / f"models/item/{name}.json").read_text(encoding="utf-8"))
        if name not in S.SWORDS:   # plate design not installed (quality gate): previous extruded sprite model
            assert model["textures"]["main"] == f"usless_mobs:item/{name}"
            assert 25 <= len(model["elements"]) <= 80, name
            assert model["display"]["thirdperson_righthand"]["rotation"] == [0, -90, 55]
            continue
        # GUI: the pixel sprite; hand / ground / frame: the layered-plate model with its own atlas
        assert model["loader"] == "forge:separate_transforms"
        assert model["perspectives"]["gui"] == {"parent": "minecraft:item/generated",
                                                "textures": {"layer0": f"usless_mobs:item/{name}"}}
        base = model["base"]
        assert base["textures"]["main"] == f"usless_mobs:item/{name}_3d"
        assert (ASSETS / f"textures/item/{name}_3d.png").is_file()
        n = len(base["elements"])
        assert 10 <= n <= 45, (name, n)
        for view in ("thirdperson_righthand", "thirdperson_lefthand", "firstperson_righthand", "firstperson_lefthand",
                     "ground", "fixed", "head"):
            assert base["display"][view]["right_rotation"] == [0, 0, -45], (name, view)
        hand = base["display"]["thirdperson_righthand"]
        assert hand["rotation"] == [0, -90, 55]
        if name.startswith("true_"):   # true path swords are at least as large in the hand as the normal ones
            assert hand["scale"][0] >= 0.85, name


def test_owner_fixes_slime_blade_yin_yang_and_distinct_guards():
    """schleimkern keeps a green slime blade, balance a large yin-yang disc, and no two swords share a guard."""
    pal = A.palette(A.PALETTES["schleimkern_schwert"])
    blade = pal["c"]
    assert blade[1] > blade[0] + 40 and blade[1] > blade[2] + 40, "schleimkern blade must be slime green"
    g = A.GRIDS["balance_slime_core_sword"]
    onyx = sum(r.count("l") + r.count("k") for r in g[15:26])
    ivory = sum(r[5:18].count("d") + r[5:18].count("e") for r in g[15:26])
    assert onyx >= 12 and ivory >= 12, "balance guard must carry a large yin-yang disc"
    guards = {}
    for name in SWORDS:
        rows = tuple(r[0:20] for r in A.GRIDS[name][12:27])
        assert rows not in guards, (name, guards.get(rows))
        guards[rows] = name
