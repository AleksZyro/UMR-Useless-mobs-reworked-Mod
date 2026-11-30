"""Build the Balance / Celestial swords and the balance catalyst icon from the pixel sprites in sprites.py.

Swords are voxel extrusions of a vanilla-layout sprite (1 texel = 1/16 block) with the vanilla handheld transforms.
Tools, shields and scythes of these sets moved to tools/item_art/build_tools.py, build_shields.py and
build_scythes.py (shared with the Living / Voidbound / Sith sets).
"""
import json
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
import sprites as S  # noqa: E402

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


def build_catalyst():
    rows = S.catalyst()
    tex = S.render(rows, S.PAL['balance']).resize((32, 32), Image.NEAREST)
    save_png(tex, A / "textures/item/balance_catalyst.png")


if __name__ == "__main__":
    for item, rows in S.SWORDS.items():
        n = build_handheld(item, rows, S.SWORD_PAL[item], set('TGHSLUYZ'), tex_scale=2)
        print(f"{item}: {n} elements")
    build_catalyst()
    print("balance_catalyst: 32x32 icon")
