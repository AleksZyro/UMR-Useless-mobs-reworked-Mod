"""Build Balance / Celestial tools, weapons, shields and scythes from the pixel sprites in sprites.py.

Every item is a voxel extrusion of a vanilla-layout sprite (1 texel = 1/16 block):
- tools / swords: Java item model elements (one element per same-colour run), vanilla handheld transforms
- shields: Java item model at the exact position of the vanilla shield entity model, vanilla shield
  transforms plus a blocking override model
- scythes: GeckoLib geo (ScytheRenderer stays), vanilla handheld transforms, scaled GUI/ground/frame
"""
import json
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
import sprites as S  # noqa: E402
from tools_v3 import TOOLS  # noqa: E402

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[3]
A = ROOT / "src/main/resources/assets/usless_mobs"
NS = "usless_mobs"

HANDHELD = {
    "thirdperson_righthand": {"rotation": [0, -90, 55], "translation": [0, 4.0, 0.5], "scale": [0.85, 0.85, 0.85]},
    "thirdperson_lefthand": {"rotation": [0, 90, -55], "translation": [0, 4.0, 0.5], "scale": [0.85, 0.85, 0.85]},
    "firstperson_righthand": {"rotation": [0, -90, 25], "translation": [1.13, 3.2, 1.13], "scale": [0.68, 0.68, 0.68]},
    "firstperson_lefthand": {"rotation": [0, 90, -25], "translation": [1.13, 3.2, 1.13], "scale": [0.68, 0.68, 0.68]},
    "ground": {"rotation": [0, 0, 0], "translation": [0, 2, 0], "scale": [0.5, 0.5, 0.5]},
    "head": {"rotation": [0, 180, 0], "translation": [0, 13, 7], "scale": [1, 1, 1]},
    "fixed": {"rotation": [0, 180, 0], "translation": [0, 0, 0], "scale": [1, 1, 1]},
}
SHIELD = {
    "thirdperson_righthand": {"rotation": [0, 90, 0], "translation": [10, 6, -4], "scale": [1, 1, 1]},
    "thirdperson_lefthand": {"rotation": [0, 90, 0], "translation": [10, 6, 12], "scale": [1, 1, 1]},
    "firstperson_righthand": {"rotation": [0, 180, 5], "translation": [-10, 2, -10], "scale": [1.25, 1.25, 1.25]},
    "firstperson_lefthand": {"rotation": [0, 180, 5], "translation": [10, 0, -10], "scale": [1.25, 1.25, 1.25]},
    "gui": {"rotation": [15, -25, -5], "translation": [2, 3, 0], "scale": [0.65, 0.65, 0.65]},
    "fixed": {"rotation": [0, 180, 0], "translation": [-4.5, 4.5, -5], "scale": [0.55, 0.55, 0.55]},
    "ground": {"rotation": [0, 0, 0], "translation": [2, 4, 2], "scale": [0.25, 0.25, 0.25]},
}
SHIELD_BLOCKING = {
    "thirdperson_righthand": {"rotation": [45, 135, 0], "translation": [3.51, 11, -2], "scale": [1, 1, 1]},
    "thirdperson_lefthand": {"rotation": [45, 135, 0], "translation": [13.51, 3, 5], "scale": [1, 1, 1]},
    "firstperson_righthand": {"rotation": [0, 180, -5], "translation": [-15, 5, -11], "scale": [1.25, 1.25, 1.25]},
    "firstperson_lefthand": {"rotation": [0, 180, -5], "translation": [5, 5, -11], "scale": [1.25, 1.25, 1.25]},
    "gui": {"rotation": [15, -25, -5], "translation": [2, 3, 0], "scale": [0.65, 0.65, 0.65]},
}


# Shared hand poses with the Living/Voidbound set (tools/item_art/build_set_items.py, tuned in game).
# Those transforms are written for a shield centred on the item pivot; this shield sits at the vanilla
# entity position (offset -8, -8, -7 px), so each translation gets the rotated/scaled offset added.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_set_items as _SET  # noqa: E402


def _shift_display(display, off=(8.0, 8.0, 7.0)):
    import math
    out = {}
    for key, tr in display.items():
        rx, ry, rz = tr.get("rotation", [0, 0, 0])
        left = key.endswith("_lefthand")
        if left:  # ItemTransform.apply mirrors the off hand: y/z rotation and x translation negated
            ry, rz = -ry, -rz
        sx, sy, sz = tr.get("scale", [1, 1, 1])
        x, y, z = off[0] * sx, off[1] * sy, off[2] * sz
        ax, ay, az = (math.radians(a) for a in (rx, ry, rz))
        x, y = x * math.cos(az) - y * math.sin(az), x * math.sin(az) + y * math.cos(az)
        x, z = x * math.cos(ay) + z * math.sin(ay), -x * math.sin(ay) + z * math.cos(ay)
        y, z = y * math.cos(ax) - z * math.sin(ax), y * math.sin(ax) + z * math.cos(ax)
        t = tr.get("translation", [0, 0, 0])
        nt = [t[0] + (-x if left else x), t[1] + y, t[2] + z]
        out[key] = dict(tr, translation=[round(v, 4) for v in nt])
    return out


SHIELD = _shift_display({k: v for k, v in _SET.SHIELD_DISPLAY.items() if k != "head"})
SHIELD_BLOCKING = _shift_display(_SET.SHIELD_BLOCKING_DISPLAY)
SCYTHE_HANDS = _SET.SCYTHE_HANDS

def r4(v):
    return round(v, 4)


def voxels(front, pal, depth=None, back=None, zrange=None, offx=0, offy=0, texel=None):
    """Return runs: list of dict(x0, x1, y, j-box, front char, back char).

    front/back: list of row strings, depth: per pixel int, zrange(d) -> (z0, z1) in JSON px.
    texel(ch, x, y, side) -> (u, v) texel coordinate in the texture (top-left of a 1x1 texel).
    """
    H = len(front)
    W = len(front[0])
    zr = {}
    for y in range(H):
        for x in range(W):
            if front[y][x] != '.':
                d = depth[y][x] if depth else 1
                zr[(x, y)] = zrange(d)
    runs = []
    for y in range(H):
        x = 0
        while x < W:
            ch = front[y][x]
            if ch == '.':
                x += 1
                continue
            bch = back[y][x] if back else ch
            key = (ch, bch, zr[(x, y)])
            x1 = x
            while x1 + 1 < W and front[y][x1 + 1] != '.' and (front[y][x1 + 1], back[y][x1 + 1] if back else front[y][x1 + 1], zr[(x1 + 1, y)]) == key:
                x1 += 1
            z0, z1 = key[2]
            run = dict(x0=x, x1=x1, y=y, ch=ch, bch=bch, z=(z0, z1),
                       j0=[x + offx, (H - 1 - y) + offy, z0], j1=[x1 + 1 + offx, (H - y) + offy, z1])

            def covers(px, py):
                n = zr.get((px, py))
                return n is not None and n[0] <= z0 and n[1] >= z1
            run['cull'] = {
                'west': covers(x - 1, y), 'east': covers(x1 + 1, y),
                'up': all(covers(i, y - 1) for i in range(x, x1 + 1)),
                'down': all(covers(i, y + 1) for i in range(x, x1 + 1)),
            }
            runs.append(run)
            x = x1 + 1
    return runs


def json_elements(runs, texel, tex_w, tex_h, var="main", cull=True):
    els = []
    for r in runs:
        faces = {}
        for f in ("north", "east", "south", "west", "up", "down"):
            if cull and r['cull'].get(f):
                continue
            ch = r['bch'] if f == "north" else r['ch']
            u, v = texel(ch, r['x0'], r['y'], 'back' if f == "north" else 'front')
            faces[f] = {"uv": [r4(u * 16 / tex_w), r4(v * 16 / tex_h), r4((u + 1) * 16 / tex_w), r4((v + 1) * 16 / tex_h)],
                        "texture": "#" + var}
        if faces:
            els.append({"from": [r4(c) for c in r['j0']], "to": [r4(c) for c in r['j1']], "faces": faces})
    return els


def save_png(im, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path)


def write_json(obj, path):
    path.write_text(json.dumps(obj, indent=2) + "\n", encoding="utf-8")


# ------------------------------------------------------------------ tools and swords (handheld)
def build_handheld(item, rows, pal, thick_chars, tex_scale=1):
    sprite = S.render(rows, pal)
    tex = sprite.resize((16 * tex_scale, 16 * tex_scale), Image.NEAREST) if tex_scale > 1 else sprite
    save_png(tex, A / f"textures/item/{item}.png")
    if thick_chars is None:
        # tools: the head (everything off the 3-px handle staircase below row 6) is 2 px thick
        depth = [[1 if (15 <= x + y <= 17 and y >= 7) or y >= 13 else 2 for x in range(16)] for y in range(16)]
    else:
        depth = [[2 if ch in thick_chars else 1 for ch in row] for row in rows]
    runs = voxels(rows, pal, depth, zrange=lambda d: (7.5, 8.5) if d == 1 else (7.0, 9.0))
    texel = lambda ch, x, y, side: (x * tex_scale, y * tex_scale)
    els = json_elements(runs, texel, 16 * tex_scale, 16 * tex_scale)
    model = {
        "credit": "UMR Balance/Celestial voxel pass (vanilla handheld layout, 1 texel = 1/16 block)",
        "gui_light": "front",
        "textures": {"main": f"{NS}:item/{item}", "particle": f"{NS}:item/{item}"},
        "elements": els,
        "display": HANDHELD,
    }
    write_json(model, A / f"models/item/{item}.json")
    return len(els)


# ------------------------------------------------------------------ shields
def build_shield(kind):
    item = f"{kind}_shield"
    front, back, depth = S.shield(kind)
    pal = S.PAL[kind]
    fim = S.render(front, pal)
    bim = S.render(back, pal)
    tex = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    tex.paste(fim, (0, 0))
    tex.paste(bim, (12, 0))
    # handle colours (texel row 24)
    handle_cols = {'grip': S.hexc(pal['T']), 'grip2': S.hexc(pal['S'])}
    tex.putpixel((0, 24), handle_cols['grip'])
    tex.putpixel((1, 24), handle_cols['grip2'])
    save_png(tex, A / f"textures/item/{item}.png")
    # plate: one element at the vanilla shield plate position x[-6,6] y[-11,11] z[1,2]
    h = 0.5  # 32 px texture -> 0.5 UV units per texel
    els = [{"from": [-6, -11, 1], "to": [6, 11, 2], "faces": {
        "south": {"uv": [0, 0, 12 * h, 22 * h], "texture": "#main"},
        "north": {"uv": [12 * h, 0, 24 * h, 22 * h], "texture": "#main"},
        "west": {"uv": [0, 0, 1 * h, 22 * h], "texture": "#main"},
        "east": {"uv": [11 * h, 0, 12 * h, 22 * h], "texture": "#main"},
        "up": {"uv": [0, 0, 12 * h, 1 * h], "texture": "#main"},
        "down": {"uv": [0, 21 * h, 12 * h, 22 * h], "texture": "#main"}}}]
    # raised emblem (1 px in front of the plate)
    raised = ["".join(ch if depth[y][x] == 2 else '.' for x, ch in enumerate(row)) for y, row in enumerate(front)]
    runs = voxels(raised, pal, None, zrange=lambda d: (2.0, 3.0), offx=-6, offy=-11)
    texel = lambda ch, x, y, side: (x, y)
    els += json_elements(runs, texel, 32, 32)
    uv_grip = [0, r4(24 * 0.5), 0.5, r4(25 * 0.5)]
    uv_grip2 = [0.5, r4(24 * 0.5), 1.0, r4(25 * 0.5)]
    els.append({"from": [-1, -3, -5], "to": [1, 3, 1], "faces": {
        f: {"uv": (uv_grip if f in ("up", "west", "north") else uv_grip2), "texture": "#main"}
        for f in ("north", "east", "south", "west", "up", "down")}})
    model = {
        "credit": "UMR Balance/Celestial voxel pass (vanilla shield entity size and position)",
        "gui_light": "front",
        "textures": {"main": f"{NS}:item/{item}", "particle": f"{NS}:item/{item}"},
        "elements": els,
        "display": SHIELD,
        "overrides": [{"predicate": {"blocking": 1}, "model": f"{NS}:item/{item}_blocking"}],
    }
    write_json(model, A / f"models/item/{item}.json")
    write_json({"parent": f"{NS}:item/{item}", "gui_light": "front", "display": SHIELD_BLOCKING},
               A / f"models/item/{item}_blocking.json")
    return len(els)


# ------------------------------------------------------------------ scythes (GeckoLib)
def build_scythe(kind):
    item = f"{kind}_scythe"
    rows, depth = S.scythe(kind)
    pal = S.PAL[kind]
    tex = S.render(rows, pal)
    save_png(tex, A / f"textures/item/{item}.png")
    glow_chars = {'balance': 'Yh', 'celestial': 'hlY'}[kind]
    glow = Image.new("RGBA", tex.size, (0, 0, 0, 0))
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch in glow_chars:
                glow.putpixel((x, y), tex.getpixel((x, y)))
    save_png(glow, A / f"textures/item/{item}_glowmask.png")
    H = len(rows)
    runs = voxels(rows, pal, depth, zrange=lambda d: (7.5, 8.5) if d == 1 else (7.0, 9.0))
    blade_chars = set('omslh')
    blade, body = [], []
    for r in runs:
        (jx0, jy0, jz0), (jx1, jy1, jz1) = r['j0'], r['j1']
        uv = {}
        for f in ("north", "east", "south", "west", "up", "down"):
            uv[f] = {"uv": [r['x0'], r['y']], "uv_size": [1, 1]}
        cube = {"origin": [r4(8 - jx1), r4(jy0 - 8), r4(jz0 - 8)],
                "size": [r4(jx1 - jx0), r4(jy1 - jy0), r4(jz1 - jz0)], "uv": uv}
        (blade if r['ch'] in blade_chars else body).append(cube)
    # grip: handle end of the sprite (j ~ (3.5, 3.5))
    pivot = [r4(8 - 3.5), r4(3.5 - 8), 0]
    geo = {
        "format_version": "1.12.0",
        "minecraft:geometry": [{
            "description": {"identifier": f"geometry.{item}", "texture_width": tex.width, "texture_height": tex.height,
                            "visible_bounds_width": 4, "visible_bounds_height": 3.5, "visible_bounds_offset": [0, 1, 0]},
            "bones": [
                {"name": "scythe", "pivot": pivot, "cubes": body},
                {"name": "blade", "parent": "scythe", "pivot": pivot, "cubes": blade},
            ],
        }],
    }
    write_json(geo, A / f"geo/{item}.geo.json")
    # bounding box in JSON space for GUI / ground / frame fitting
    xs = [x for r in runs for x in (r['j0'][0], r['j1'][0])]
    ys = [y for r in runs for y in (r['j0'][1], r['j1'][1])]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    span = max(max(xs) - min(xs), max(ys) - min(ys))
    g = 16.0 / span          # GUI: fit the slot like a vanilla icon
    gr = 0.5 * 24.0 / span   # ground: about 1.5x a vanilla dropped tool
    fx = 0.9 * 16.0 / span   # item frame
    display = {k: dict(v) for k, v in HANDHELD.items() if k != "head"}
    # hand views: smaller than a vanilla tool (scythe ~1.6 blocks), handle end kept where vanilla holds it
    import math
    def rot(v, r):
        x, y, z = v
        ax, ay, az = (math.radians(a) for a in r)
        # Quaternionf.rotationXYZ -> M = Rx * Ry * Rz
        x, y = x * math.cos(az) - y * math.sin(az), x * math.sin(az) + y * math.cos(az)
        x, z = x * math.cos(ay) + z * math.sin(ay), -x * math.sin(ay) + z * math.cos(ay)
        y, z = y * math.cos(ax) - z * math.sin(ax), y * math.sin(ax) + z * math.cos(ax)
        return (x, y, z)
    grip = (3.5 - 8, 3.5 - 8, 0.0)
    for view, new in (("thirdperson", 0.68), ("firstperson", 0.34)):
        right = SCYTHE_HANDS[view + "_righthand"]
        old = right["scale"][0]
        d = rot(tuple((old - new) * c for c in grip), right["rotation"])
        t = [r4(right["translation"][i] + d[i]) for i in range(3)]
        display[view + "_righthand"] = {"rotation": right["rotation"], "translation": t, "scale": [new] * 3}
        left = SCYTHE_HANDS[view + "_lefthand"]
        display[view + "_lefthand"] = {"rotation": left["rotation"], "translation": list(t), "scale": [new] * 3}
    display["gui"] = {"rotation": [0, 0, 0], "translation": [r4(-(cx - 8) * g), r4(-(cy - 8) * g), 0], "scale": [r4(g)] * 3}
    display["ground"] = {"rotation": [0, 0, 0], "translation": [r4(-(cx - 8) * gr), r4(-(cy - 8) * gr + 2), 0], "scale": [r4(gr)] * 3}
    display["fixed"] = {"rotation": [0, 180, 0], "translation": [r4((cx - 8) * fx), r4(-(cy - 8) * fx), 0], "scale": [r4(fx)] * 3}
    model = {"parent": "builtin/entity", "gui_light": "front",
             "textures": {"particle": f"{NS}:item/{item}"}, "display": display}
    write_json(model, A / f"models/item/{item}.json")
    return len(runs), (min(xs), max(xs), min(ys), max(ys))


def build_catalyst():
    rows = S.catalyst()
    tex = S.render(rows, S.PAL['balance']).resize((32, 32), Image.NEAREST)
    save_png(tex, A / "textures/item/balance_catalyst.png")


if __name__ == "__main__":
    head_chars = set('oOhlmsYZyzTGHSLUwWVkKM') - set()
    for kind in ("balance", "celestial"):
        for tool in ("axe", "pickaxe", "shovel", "hoe"):
            n = build_handheld(f"{kind}_{tool}", TOOLS[kind][tool](), S.PAL[kind], None)
            print(f"{kind}_{tool}: {n} elements")
        print(f"{kind}_shield: {build_shield(kind)} elements")
        print(f"{kind}_scythe:", build_scythe(kind))
    for item, rows in S.SWORDS.items():
        n = build_handheld(item, rows, S.SWORD_PAL[item], set('TGHSLUYZ'), tex_scale=2)
        print(f"{item}: {n} elements")
    build_catalyst()
    print("balance_catalyst: 32x32 icon")
