"""Pixel rules of the hand-authored 32x32 swords (tools/item_art/sword_art.py) and their installed assets."""
import json
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "item_art"))
import sword_art as A  # noqa: E402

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
        assert model["loader"] == "forge:separate_transforms", name
        assert model["perspectives"]["gui"]["textures"]["layer0"] == f"usless_mobs:item/{name}"
        base = model["base"]
        # blades with End-portal panels are a forge:composite (textured blade child + end_portal child)
        parts = list(base["children"].values()) if "children" in base else [base]
        assert parts[0]["textures"]["main"] == f"usless_mobs:item/{name}_3d"
        atlas = Image.open(ASSETS / f"textures/item/{name}_3d.png")
        assert atlas.size[0] == atlas.size[1] and atlas.size[0] in (32, 64, 128, 256)   # 256: extruded silhouettes
        elements = [el for part in parts for el in part["elements"]]
        n = len(elements)
        assert 15 <= n <= 120, (name, n)   # solid extrusion (Alpha 1) instead of thin cards
        for view in ("thirdperson_righthand", "thirdperson_lefthand", "firstperson_righthand",
                     "firstperson_lefthand", "gui", "ground", "fixed", "head"):
            assert view in base["display"], (name, view)
        for el in elements:
            r = el.get("rotation")
            if r:
                assert r["angle"] in (-45, -22.5, 0, 22.5, 45), (name, el["name"], r)
            for c in el["from"] + el["to"]:
                assert -16 <= c <= 32, (name, el["name"])
        hand = base["display"]["thirdperson_righthand"]["scale"][0]
        assert hand >= 0.85 * 1.15 - 1e-3, (name, hand)          # in-hand size approved 1.15x .. 1.35x
        if name.startswith("true_"):
            assert hand >= 0.85 * 1.35 - 1e-3, name


def test_installed_sword_models_match_the_generator(tmp_path):
    """The installed 3D models and atlases are exactly what tools/item_art/sword_refpack.py produces."""
    import sword_refpack as R
    for name in SWORDS:
        R.build(name, tmp_path, gui_sprite=True)
        new = (tmp_path / f"models/item/{name}.json").read_text(encoding="utf-8")
        assert new == (ASSETS / f"models/item/{name}.json").read_text(encoding="utf-8"), name
        a = Image.open(tmp_path / f"textures/item/{name}_3d.png").convert("RGBA")
        b = Image.open(ASSETS / f"textures/item/{name}_3d.png").convert("RGBA")
        assert a.size == b.size and a.tobytes() == b.tobytes(), name
