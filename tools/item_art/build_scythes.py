"""Write the five reaper scythes (Sith, Voidbound, Balance, Celestial, Living): texture, glowmask, GeckoLib geo
and item model. Art lives in tools/item_art/scythe_art.py (concept v4 "V1 Klaue", 64x64).

Run from the repo root: python tools/item_art/build_scythes.py

* 64x64 sprite, 0.5 geo px per texel (the item spans 32 px = 2 blocks like the old 32x32 scythes), extruded per pixel
  role: staff 1 texel, blade 2, spine / spikes / head / rings / pommel 3, gems + motif 4 (outline = deepest
  neighbour). Equal-colour, equal-depth texels are merged into rectangles; every cube samples one texel.
* Root bone `scythe` (the swing animation turns it) with its pivot at the grip in the middle of the staff wrap.
  The grip texel sits at item px GRIP_PX so the hand transforms stay in the usual handheld frame.
* GUI / ground / item frame are fitted to the sprite bounding box; hands: HANDS below.
"""
import json
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import scythe_art as A  # noqa: E402
from build_set_items import HANDHELD_DISPLAY  # noqa: E402

ASSETS = HERE.parents[1] / "src/main/resources/assets/usless_mobs"
NS = "usless_mobs"
KINDS = A.KINDS
TEXEL = 0.5            # geo px per texel
GRIP_PX = (3.5, 3.5)   # item px of the hand on the staff
# Hand transforms for the V1 "Klaue" reaper scythe (tuned 30.11.2026 in the item gallery and in game, run/audit38):
# third person the staff rises from the fist past the head and the blade claws down in front / beside the head;
# first person the head and the whole blade with its tip stay on screen, the staff runs down to the hand.
HANDS = {
    "thirdperson": ([0, 70, 85], [0, 4, 1], 0.8),
    "firstperson": ([0, -20, 30], [-9, 3, 0], 0.28),
}


def r4(v):
    return round(v, 4)


def write_json(path, data):
    path.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")


def write_geo(path, data):
    """Geo JSON with one cube per line (several hundred cubes; fully indented it would be ~400 kB per item)."""
    bone = data["minecraft:geometry"][0]["bones"][0]
    cubes = bone.pop("cubes")
    text = json.dumps(data, indent=1)
    lines = ",\n".join("     " + json.dumps(c, separators=(",", ":")) for c in cubes)
    text = text.replace('"pivot": [', '"cubes": [\n' + lines + '\n    ],\n    "pivot": [', 1)
    json.loads(text)  # must stay valid
    path.write_text(text + "\n", encoding="utf-8")


def rects(colour, depth):
    """Greedy rectangles of equal colour + depth -> (x0, y0, x1, y1) inclusive texel bounds."""
    n = len(colour)
    seen = [[False] * n for _ in range(n)]
    out = []
    for y in range(n):
        for x in range(n):
            if seen[y][x] or colour[y][x] is None:
                continue
            key = (colour[y][x], depth[y][x])

            def same(xx, yy):
                return not seen[yy][xx] and colour[yy][xx] is not None and (colour[yy][xx], depth[yy][xx]) == key
            x1 = x
            while x1 + 1 < n and same(x1 + 1, y):
                x1 += 1
            y1 = y
            while y1 + 1 < n and all(same(xx, y1 + 1) for xx in range(x, x1 + 1)):
                y1 += 1
            for yy in range(y, y1 + 1):
                for xx in range(x, x1 + 1):
                    seen[yy][xx] = True
            out.append((x, y, x1, y1))
    return out


def build(kind):
    item = f"{kind}_scythe"
    res = A.build(kind)
    n = res["size"]
    colour, depth, glowm = res["colour"], res["depth"], res["glow"]
    A.image(res).save(ASSETS / f"textures/item/{item}.png")
    glow = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    any_glow = False
    for y in range(n):
        for x in range(n):
            if glowm[y][x]:
                glow.putpixel((x, y), colour[y][x] + (255,))
                any_glow = True
    glow_path = ASSETS / f"textures/item/{item}_glowmask.png"
    if any_glow:
        glow.save(glow_path)
    elif glow_path.exists():
        glow_path.unlink()

    # texel (x, y) -> item px: grip texel centre lands on GRIP_PX, x right, y up
    gx, gy = int(res["grip"][0]) + 0.5, int(res["grip"][1]) + 0.5

    def ix(x):
        return GRIP_PX[0] + (x - gx) * TEXEL

    def iy(y):
        return GRIP_PX[1] + (gy - y) * TEXEL

    cubes = []
    xs, ys = [], []
    for (x0, y0, x1, y1) in rects(colour, depth):
        d = depth[y0][x0] * TEXEL
        jx0, jx1 = ix(x0), ix(x1 + 1)
        jy0, jy1 = iy(y1 + 1), iy(y0)
        uv = {f: {"uv": [x0, y0], "uv_size": [1, 1]} for f in ("north", "south", "east", "west", "up", "down")}
        # geo x is mirrored (item px x -> 8 - x), geo y = item px y - 8 (as in the in-game verified builder)
        cubes.append({"origin": [r4(8 - jx1), r4(jy0 - 8), r4(-d / 2)],
                      "size": [r4(jx1 - jx0), r4(jy1 - jy0), r4(d)], "uv": uv})
        xs += [jx0, jx1]
        ys += [jy0, jy1]
    pivot = [r4(8 - GRIP_PX[0]), r4(GRIP_PX[1] - 8), 0]
    write_geo(ASSETS / f"geo/{item}.geo.json", {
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
    for view, (rot_r, trans, sc) in HANDS.items():
        display[view + "_righthand"] = {"rotation": rot_r, "translation": trans, "scale": [sc] * 3}
        display[view + "_lefthand"] = {"rotation": [rot_r[0], -rot_r[1], -rot_r[2]], "translation": list(trans),
                                       "scale": [sc] * 3}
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
    return len(cubes), res["stats"], any_glow


def main():
    for kind in KINDS:
        n, st, gl = build(kind)
        print(f"{kind}_scythe: {n} cubes, {st['colours']} colours, {st['orphans']} orphans cleaned, "
              f"{st['merged']} colours merged, glowmask={'yes' if gl else 'no'}")


if __name__ == "__main__":
    main()
