"""King Slime crown (V3, gold pass): a real royal crown on Andrin's approved King Slime body.

The approved body atlas (64 px) stays untouched. The crown is its own bone with its own texture
(textures/entity/king_slime_crown.png): KingSlimeRenderer overrides the texture for the "crown"
bone and GeckoLib reads that bone's UVs in the crown texture's pixels. Every face has its own
UV rect, so each face is designed (no single band image stretched over every face).

Design: a riveted lip, a gold band with one gem per side (ruby front, emerald flanks, sapphire back)
in a dark setting, four tall centre points with gold knob tips and four corner points, a small red
velvet cushion inside and a gold orb with a cross.

Paint (owner request 30.11.2026 "gold colours, above all on the crown"): Minecraft gold-block palette
in five tones, light from above, crisp one-texel bevels (lit top/left edge, shaded bottom/right edge),
recessed inner walls one tone darker, no per-texel noise. At density 4 one texel is 1/16 block on the
King rendered at size 8 (scale 4), i.e. vanilla block texel size in the world.

Usage: python tools/blockbench/king_slime_crown.py   (patches the runtime geo and writes the texture)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import umr_mob  # noqa: E402
from surface import NORMALS, hexc  # noqa: E402
from umr_mob import Bone, box  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "src/main/resources/assets/usless_mobs"
GEO = ASSETS / "geo/king_slime.geo.json"
TEXTURE = ASSETS / "textures/entity/king_slime_crown.png"
SOURCE = ROOT / "Modelle/Blockbench/king_slime/crown_bone.json"

# Minecraft gold block / gold ingot ramp: deep shadow -> highlight
GOLD = ["#8a5a06", "#c2810e", "#e9b115", "#fdf55f", "#fff7a8"]
VELVET = ["#3a0610", "#5e0a1a", "#7e1226"]  # deep, small: gold must dominate
GEMS = {  # (shadow, body, highlight)
    "ruby": ("#7a0a1a", "#d8233a", "#ff9aa6"),
    "emerald": ("#0b5a2a", "#1fae52", "#9af5bc"),
    "sapphire": ("#0f2a80", "#2f62e6", "#a8c4ff"),
}


def crown_cubes() -> list:
    c = [box(-5.5, 14, -5.5, 11, 1, 11),                      # riveted lip
         box(-5, 15, -5, 10, 2, 10),                           # jewelled band
         box(-4, 17, -4, 8, 2, 8), box(-2.5, 19, -2.5, 5, 1, 5),  # inner floor, velvet cushion
         box(-1, 20, -1, 2, 2, 2),                              # orb
         box(-0.5, 22, -0.5, 1, 2, 1), box(-1.5, 22.5, -0.5, 3, 1, 1)]  # cross
    for sx, sz in ((-1, -1), (1, -1), (-1, 1), (1, 1)):        # corner points
        c.append(box(4 if sx > 0 else -5, 17, 4 if sz > 0 else -5, 1, 3, 1))
    for x, z, w, d in ((-1, -5, 2, 1), (-1, 4, 2, 1), (-5, -1, 1, 2), (4, -1, 1, 2)):  # tall centre points
        c.append(box(x, 17, z, w, 4, d))
        c.append(box(x + (w - 1) / 2, 21, z + (d - 1) / 2, 1, 1, 1))  # knob tip
    return c


def _g(i: int) -> tuple:
    return hexc(GOLD[max(0, min(4, i))])


def _kind(cube: dict) -> str:
    (_, y0, _), (sx, sy, sz) = cube["origin"], cube["size"]
    return {(11, 1, 11): "lip", (10, 2, 10): "band", (8, 2, 8): "floor", (5, 1, 5): "cushion",
            (2, 2, 2): "orb"}.get((round(sx), round(sy), round(sz)), "point")


def _metal(face: str, i: int, j: int, w: int, h: int, base: int) -> tuple:
    """Gold-block bevel: top faces brightest with a lit rim, undersides deep shadow, vertical faces
    lit along the top and left edge, shaded along the bottom and right edge."""
    if face == "up":
        return _g(4 if i == 0 or j == 0 else base + 1)  # lit rim on the two edges toward the light
    if face == "down":
        return _g(0)
    k = base
    if j == 0:
        k += 2
    elif j == 1 or (h >= 12 and j <= h // 4):
        k += 1
    elif j == h - 1:
        k -= 1
    if i == 0 and j < h - 1:
        k += 1
    elif i == w - 1 and j > 0:
        k -= 1
    return _g(k)


def _gem(name: str, gi: int, gj: int, gw: int, gh: int) -> tuple:
    shadow, body, light = GEMS[name]
    if (gi, gj) in ((0, 0), (1, 0), (0, 1)):
        return hexc(light)
    if gj == gh - 1 or gi == gw - 1:
        return hexc(shadow)
    return hexc(body)


def _side_gem(n) -> str:
    if n[2] < 0:
        return "ruby"
    if n[2] > 0:
        return "sapphire"
    return "emerald"


def _colour(kind: str, face: str, i: int, j: int, w: int, h: int, p, n) -> tuple:
    x, y, z = p
    inward = n[1] == 0 and (n[0] * x + n[2] * z) < 0  # looks at the crown centre: recessed, one tone darker
    if kind == "lip":
        if face not in ("up", "down"):
            if i % 8 == 4 and j == 1:
                return _g(4)  # rivet head
            if i % 8 == 4 and j == 2:
                return _g(1)  # rivet shadow
        return _metal(face, i, j, w, h, 2)
    if kind == "band" and face not in ("up", "down"):
        c = w // 2
        if c - 4 <= i < c + 4 and 1 <= j <= 6:  # one gem per side in a dark setting
            if c - 3 <= i < c + 3 and 2 <= j <= 5:
                return _gem(_side_gem(n), i - (c - 3), j - 2, 6, 4)
            return _g(0)
        for q in (w // 4, 3 * w // 4):  # small gold studs at the quarter marks
            if (i, j) == (q - 1, 3):
                return _g(4)
            if (i, j) in ((q, 3), (q - 1, 4)):
                return _g(3)
            if (i, j) == (q, 4):
                return _g(1)
        if j == 6:
            return _g(1)  # engraved line above the lip
        return _metal(face, i, j, w, h, 2)
    if kind == "floor":  # recessed inner wall between the points and the floor around the cushion
        if face == "up":
            return _g(1)  # shadowed floor inside the points
        return _metal(face, i, j, w, h, 1)
    if kind == "cushion":
        if face == "down":
            return _g(0)
        if face == "up":
            border = i in (0, w - 1) or j in (0, h - 1)
            return _g(1) if border else hexc(VELVET[2])  # gold piping around a small velvet cap
        return hexc(VELVET[2] if j == 0 else VELVET[1] if j < h - 1 else VELVET[0])
    if kind == "orb":
        if face == "up":
            return _g(4 if 2 <= i <= 4 and 2 <= j <= 4 else 3)
        if face == "down":
            return _g(0)
        if j == 4:
            return _g(1)  # engraved equator
        if 1 <= i <= 2 and 1 <= j <= 2:
            return _g(4)  # specular spot
        return _g(3 if j < 4 else 2 if j < 7 else 1) if i < w - 1 else _g(2 if j < 4 else 1)
    # points, knob tips, cross
    base = 1 if inward else 2
    if face not in ("up", "down") and h >= 12 and not inward and w >= 8:
        if i in (w // 2 - 1, w // 2) and 4 <= j <= h - 4:  # engraved centre rib on the broad points
            return _g(4 if i == w // 2 - 1 else 1)
    return _metal(face, i, j, w, h, base)


def _crown_material(p, cube, name):
    (x0, y0, z0), (sx, sy, sz) = cube["origin"], cube["size"]
    x1, y1, z1 = x0 + sx, y0 + sy, z0 + sz
    kind = _kind(cube)
    for face, uv in cube["uv"].items():
        (u0, v0), (w, h) = uv["uv"], uv["uv_size"]
        w, h = int(abs(w)), int(abs(h))
        for j in range(h):
            v = (j + 0.5) / h
            for i in range(w):
                u = (i + 0.5) / w
                pt = {"north": (x0 + u * sx, y1 - v * sy, z0), "south": (x1 - u * sx, y1 - v * sy, z1),
                      "west": (x1, y1 - v * sy, z0 + u * sz), "east": (x0, y1 - v * sy, z1 - u * sz),
                      "up": (x1 - u * sx, y1, z0 + v * sz), "down": (x1 - u * sx, y0, z0 + v * sz)}[face]
                p.img.putpixel((int(u0) + i, int(v0) + j), _colour(kind, face, i, j, w, h, pt, NORMALS[face]))


def main() -> int:
    bones = [Bone("root", None, (0, 0, 0)), Bone("crown", "root", (0, 14, 0), cubes=crown_cubes())]
    geo = umr_mob.to_geo_hd(bones, "geometry.king_slime_crown", density=4)
    painter = umr_mob.paint(geo, [("crown", _crown_material)])
    TEXTURE.parent.mkdir(parents=True, exist_ok=True)
    painter.img.save(TEXTURE)
    crown = next(b for b in geo["minecraft:geometry"][0]["bones"] if b["name"] == "crown")
    crown["parent"] = "body"
    runtime = json.loads(GEO.read_text(encoding="utf-8"))
    g = runtime["minecraft:geometry"][0]
    g["bones"] = [b for b in g["bones"] if b["name"] != "crown"] + [crown]
    GEO.write_text(json.dumps(runtime, indent=2) + "\n", encoding="utf-8")
    SOURCE.write_text(json.dumps(crown, indent=2) + "\n", encoding="utf-8")
    size = geo["minecraft:geometry"][0]["description"]["texture_width"]
    print(f"crown: {len(crown['cubes'])} cubes, texture {size}x{size} -> {TEXTURE.relative_to(ROOT).as_posix()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
