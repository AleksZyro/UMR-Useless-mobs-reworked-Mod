"""Write the UMR set tools from the hand-drawn grids in tools/item_art/tool_grids.py.

Run from the repo root: python tools/item_art/build_tools.py

* Balance / Celestial / Living / Voidbound axe, pickaxe, shovel, hoe: 16x16 texture + extruded item model
  (same layout as item/handheld, 1 texel = 1/16 block; handle 1 px thick, head 2 px), vanilla handheld display.
* True Living Axe: 16x16 texture on minecraft:item/handheld (vanilla sword size in the hand).
* Glowbait Fishing Rod: 16x16 texture + _cast texture on minecraft:item/handheld_rod with the vanilla "cast"
  override (the property is registered for the rod in ClientModEvents).
"""
import json
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tool_grids as G  # noqa: E402
from build_set_items import HANDHELD_DISPLAY  # noqa: E402

ASSETS = HERE.parents[1] / "src/main/resources/assets/usless_mobs"
NS = "usless_mobs"
SETS = ("balance", "celestial", "living", "voidbound")
TOOLS = ("axe", "pickaxe", "shovel", "hoe")
HANDLE_LETTERS = set("kefjqQ")


def r4(v):
    return round(v, 4)


def write_json(path, data):
    path.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")


def depth_of(ch):
    return 1 if ch in HANDLE_LETTERS else 2


def elements(rows):
    """Greedy same-letter rectangles -> extruded JSON elements; side faces only where a neighbour is thinner."""
    n = len(rows)
    depth = [[0 if ch == "." else depth_of(ch) for ch in row] for row in rows]
    left = {(x, y): rows[y][x] for y in range(n) for x in range(n) if rows[y][x] != "."}
    els = []

    def dep(x, y):
        return depth[y][x] if 0 <= x < n and 0 <= y < n else 0

    for y in range(n):
        for x in range(n):
            if (x, y) not in left:
                continue
            k = left[(x, y)]
            x1 = x
            while left.get((x1, y)) == k:
                x1 += 1
            y1 = y + 1
            while all(left.get((i, y1)) == k for i in range(x, x1)):
                y1 += 1
            for yy in range(y, y1):
                for xx in range(x, x1):
                    del left[(xx, yy)]
            d = depth_of(k)
            uv = [x, y, x1, y1]
            one = [x, y, x + 1, y + 1]
            faces = {"south": {"uv": uv, "texture": "#0"}, "north": {"uv": [x1, y, x, y1], "texture": "#0"}}
            if any(dep(i, y - 1) < d for i in range(x, x1)):
                faces["up"] = {"uv": one, "texture": "#0"}
            if any(dep(i, y1) < d for i in range(x, x1)):
                faces["down"] = {"uv": one, "texture": "#0"}
            if any(dep(x - 1, j) < d for j in range(y, y1)):
                faces["west"] = {"uv": one, "texture": "#0"}
            if any(dep(x1, j) < d for j in range(y, y1)):
                faces["east"] = {"uv": one, "texture": "#0"}
            els.append({"from": [x, n - y1, r4(8 - d / 2)], "to": [x1, n - y, r4(8 + d / 2)], "faces": faces})
    return els


def save_png(name, rows=None):
    im = G.image(name) if rows is None else G.image_rows(name, rows)
    im.save(ASSETS / f"textures/item/{name}.png")


def build_tool(item):
    _, rows = G.ITEMS[item]
    save_png(item)
    els = elements(rows)
    write_json(ASSETS / f"models/item/{item}.json", {
        "credit": "UMR set tools: hand-drawn grids in tools/item_art/tool_grids.py, built by build_tools.py",
        "texture_size": [16, 16],
        "gui_light": "front",
        "textures": {"0": f"{NS}:item/{item}", "particle": f"{NS}:item/{item}"},
        "elements": els,
        "display": HANDHELD_DISPLAY,
    })
    return len(els)


def build_true_living_axe():
    """Kampfaxt: 3D double-bitted battle axe (sword_refpack.py design), 16x16 icon in the GUI."""
    save_png("true_living_axe")
    import sword_refpack as SR
    SR.build("true_living_axe", ASSETS, gui_sprite=True)


def build_glowbait_rod():
    item = "glowbait_fishing_rod"
    save_png(item)
    save_png(item + "_cast", G.glowbait_cast_rows())
    write_json(ASSETS / f"models/item/{item}.json", {
        "parent": "minecraft:item/handheld_rod",
        "textures": {"layer0": f"{NS}:item/{item}"},
        "overrides": [{"predicate": {"cast": 1}, "model": f"{NS}:item/{item}_cast"}],
    })
    write_json(ASSETS / f"models/item/{item}_cast.json", {
        "parent": f"{NS}:item/{item}",
        "textures": {"layer0": f"{NS}:item/{item}_cast"},
    })


def main():
    global ASSETS
    if "--assets" in sys.argv:   # proposal root (assets/usless_mobs layout); default: the mod assets
        ASSETS = Path(sys.argv[sys.argv.index("--assets") + 1])
        (ASSETS / "textures/item").mkdir(parents=True, exist_ok=True)
        (ASSETS / "models/item").mkdir(parents=True, exist_ok=True)
    for kind in SETS:
        for tool in TOOLS:
            print(f"{kind}_{tool}: {build_tool(f'{kind}_{tool}')} elements")
    build_true_living_axe()
    build_glowbait_rod()
    print("true_living_axe, glowbait_fishing_rod (+ _cast) written")


if __name__ == "__main__":
    main()
