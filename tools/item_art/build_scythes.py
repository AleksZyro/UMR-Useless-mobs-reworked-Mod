"""Write the five reaper scythes (Living, Voidbound, Sith, Balance, Celestial): texture, glowmask, GeckoLib geo
and item model. Art lives in tools/item_art/scythe_art.py.

Run from the repo root: python tools/item_art/build_scythes.py

* 32x32 sprite, 1 geo px per texel, extruded per pixel role (edge 1 px, blade 2, spine/collar 3, gems 4).
* Layout and hand transforms are the in-game verified ones of the earlier Balance/Celestial scythes: grip at
  sprite texel (3, 28) = item px (3.5, 3.5); the bone pivot sits there so the swing turns around the hand.
* GUI / ground / item frame are fitted to the sprite bounding box.
"""
import json
import math
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import scythe_art as A  # noqa: E402
from build_set_items import HANDHELD_DISPLAY, SCYTHE_HANDS  # noqa: E402

ASSETS = HERE.parents[1] / "src/main/resources/assets/usless_mobs"
NS = "usless_mobs"
KINDS = ("living", "voidbound", "sith", "balance", "celestial")
GRIP = (3.5, 3.5)  # item px of the hand on the snath


def r4(v):
    return round(v, 4)


def write_json(path, data):
    path.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")


def runs(rows, depth):
    """Horizontal runs of identical letter and depth -> (x0, x1, y, ch, d)."""
    out = []
    for y, row in enumerate(rows):
        x = 0
        while x < len(row):
            ch = row[x]
            if ch == ".":
                x += 1
                continue
            x1 = x
            while x1 + 1 < len(row) and row[x1 + 1] == ch and depth[y][x1 + 1] == depth[y][x]:
                x1 += 1
            out.append((x, x1, y, ch, depth[y][x]))
            x = x1 + 1
    return out


def rot(v, r):
    x, y, z = v
    ax, ay, az = (math.radians(a) for a in r)
    x, y = x * math.cos(az) - y * math.sin(az), x * math.sin(az) + y * math.cos(az)
    x, z = x * math.cos(ay) + z * math.sin(ay), -x * math.sin(ay) + z * math.cos(ay)
    y, z = y * math.cos(ax) - z * math.sin(ax), y * math.sin(ax) + z * math.cos(ax)
    return x, y, z


def build(kind):
    item = f"{kind}_scythe"
    rows, depth = A.build(kind)
    pal = A.PALETTES[kind]
    n = len(rows)
    tex = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    glow = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch == ".":
                continue
            tex.putpixel((x, y), pal[ch] + (255,))
            if ch in A.GLOW[kind]:
                glow.putpixel((x, y), pal[ch] + (255,))
    tex.save(ASSETS / f"textures/item/{item}.png")
    glow_path = ASSETS / f"textures/item/{item}_glowmask.png"
    if A.GLOW[kind]:
        glow.save(glow_path)
    elif glow_path.exists():
        glow_path.unlink()

    cubes = []
    xs, ys = [], []
    for (x0, x1, y, ch, d) in runs(rows, depth):
        jx0, jx1, jy0 = x0, x1 + 1, n - 1 - y
        z0 = -d / 2
        # one letter per run = one colour: every face samples the run's first texel
        uv = {f: {"uv": [x0, y], "uv_size": [1, 1]} for f in ("north", "south", "east", "west", "up", "down")}
        cubes.append({"origin": [r4(8 - jx1), r4(jy0 - 8), r4(z0)], "size": [jx1 - jx0, 1, d], "uv": uv})
        xs += [jx0, jx1]
        ys += [jy0, jy0 + 1]
    pivot = [r4(8 - GRIP[0]), r4(GRIP[1] - 8), 0]
    write_json(ASSETS / f"geo/{item}.geo.json", {
        "format_version": "1.12.0",
        "minecraft:geometry": [{
            "description": {"identifier": f"geometry.{item}", "texture_width": n, "texture_height": n,
                            "visible_bounds_width": 4, "visible_bounds_height": 3.5, "visible_bounds_offset": [0, 1, 0]},
            "bones": [{"name": "scythe", "pivot": pivot, "cubes": cubes}],
        }],
    })

    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    span = max(max(xs) - min(xs), max(ys) - min(ys))
    g, gr, fx = 16.0 / span, 0.5 * 24.0 / span, 0.9 * 16.0 / span
    display = {k: dict(v) for k, v in HANDHELD_DISPLAY.items() if k not in ("head", "gui")}
    grip = (GRIP[0] - 8, GRIP[1] - 8, 0.0)
    for view, new in (("thirdperson", 0.68), ("firstperson", 0.34)):
        right = SCYTHE_HANDS[view + "_righthand"]
        old = right["scale"][0]
        dd = rot(tuple((old - new) * c for c in grip), right["rotation"])
        t = [r4(right["translation"][i] + dd[i]) for i in range(3)]
        display[view + "_righthand"] = {"rotation": right["rotation"], "translation": t, "scale": [new] * 3}
        left = SCYTHE_HANDS[view + "_lefthand"]
        display[view + "_lefthand"] = {"rotation": left["rotation"], "translation": list(t), "scale": [new] * 3}
    display["gui"] = {"rotation": [0, 0, 0], "translation": [r4(-(cx - 8) * g), r4(-(cy - 8) * g), 0], "scale": [r4(g)] * 3}
    display["ground"] = {"rotation": [0, 0, 0], "translation": [r4(-(cx - 8) * gr), r4(-(cy - 8) * gr + 2), 0],
                         "scale": [r4(gr)] * 3}
    display["fixed"] = {"rotation": [0, 180, 0], "translation": [r4((cx - 8) * fx), r4(-(cy - 8) * fx), 0],
                        "scale": [r4(fx)] * 3}
    write_json(ASSETS / f"models/item/{item}.json", {
        "credit": "UMR reaper scythes: generated by tools/item_art/build_scythes.py",
        "parent": "builtin/entity", "gui_light": "front",
        "textures": {"particle": f"{NS}:item/{item}"}, "display": display,
    })
    return len(cubes)


def main():
    for kind in KINDS:
        print(f"{kind}_scythe: {build(kind)} cubes")


if __name__ == "__main__":
    main()
