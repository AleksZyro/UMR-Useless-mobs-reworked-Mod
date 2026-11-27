"""King Slime crown (V2): a real royal crown on Andrin's approved King Slime body.

The approved body atlas (64 px) stays untouched. The crown is its own bone with its own texture
(textures/entity/king_slime_crown.png): KingSlimeRenderer overrides the texture for the "crown"
bone and GeckoLib reads that bone's UVs in the crown texture's pixels. Every face has its own
UV rect, so each face is designed (no single band image stretched over every face).

Design: a riveted lip, a jewelled gold band (ruby, emerald, sapphire in dark settings), four tall
centre points with gem tips and four corner points, a red velvet cap and an orb with a cross.

Usage: python tools/blockbench/king_slime_crown.py   (patches the runtime geo and writes the texture)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import umr_mob  # noqa: E402
from surface import hash01, hexc, surface_material, texels  # noqa: E402
from umr_mob import Bone, box  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "src/main/resources/assets/usless_mobs"
GEO = ASSETS / "geo/king_slime.geo.json"
TEXTURE = ASSETS / "textures/entity/king_slime_crown.png"
SOURCE = ROOT / "Modelle/Blockbench/king_slime/crown_bone.json"

GOLD = ["#4a2e06", "#7a4e0c", "#b07d1c", "#e0aa34", "#f6d266", "#fff2b0"]
VELVET = ["#4a0812", "#6e0f1d", "#98182c", "#c02a40"]
GEMS = [("#8a0a1c", "#e0283e", "#ff8a96"), ("#0c5a2a", "#22a650", "#8af0b0"), ("#0f2a80", "#2f5ee0", "#9ab8ff")]


def crown_cubes() -> list:
    c = [box(-5.5, 14, -5.5, 11, 1, 11),                      # riveted lip
         box(-5, 15, -5, 10, 2, 10),                           # jewelled band
         box(-4, 17, -4, 8, 2, 8), box(-2.5, 19, -2.5, 5, 1, 5),  # velvet cap
         box(-1, 20, -1, 2, 2, 2),                              # orb
         box(-0.5, 22, -0.5, 1, 2, 1), box(-1.5, 22.5, -0.5, 3, 1, 1)]  # cross
    for sx, sz in ((-1, -1), (1, -1), (-1, 1), (1, 1)):        # corner points
        c.append(box(4 if sx > 0 else -5, 17, 4 if sz > 0 else -5, 1, 3, 1))
    for x, z, w, d in ((-1, -5, 2, 1), (-1, 4, 2, 1), (-5, -1, 1, 2), (4, -1, 1, 2)):  # tall centre points
        c.append(box(x, 17, z, w, 4, d))
        c.append(box(x + (w - 1) / 2, 21, z + (d - 1) / 2, 1, 1, 1))  # gem tip
    return c


def _gold(n, t: float):
    """Gold by facing and height: bright tops, lit upper rows, dark undersides."""
    if n[1] > 0:
        return hexc(GOLD[4])
    if n[1] < 0:
        return hexc(GOLD[1])
    return hexc(GOLD[2] if t < 0.3 else GOLD[3] if t < 0.85 else GOLD[4])


def _paint(bone, p, n):
    x, y, z = p
    ax, az = abs(x), abs(z)
    side = max(ax, az)
    if y >= 22:  # cross
        return _gold(n, 0.9)
    if y >= 20 and side <= 1.01:  # orb with a gem band
        return hexc(GEMS[2][1]) if n[1] == 0 and 20.8 < y < 21.2 else _gold(n, (y - 20) / 2)
    if y >= 21 and side > 3.5:  # gem tips on the tall points
        k = 0 if z < -3 else 2 if z > 3 else 1  # ruby front, emerald sides, sapphire back
        return hexc(GEMS[k][2] if n[1] > 0 else GEMS[k][1])
    inward = n[0] * x + n[2] * z < 0  # a face looking at the crown centre belongs to a point, not the cap
    if 17 <= y and (side < 3.99 or (side <= 4.01 and not inward)):
        # velvet cap with shallow folds, gold trim at the cap edge
        if y < 17.25 and n[1] == 0:
            return hexc(GOLD[3])
        fold = (math.floor(x + z) % 3 == 0)
        return hexc(VELVET[3] if n[1] > 0 and not fold else VELVET[2] if not fold else VELVET[1])
    if y >= 17:  # points
        t = (y - 17) / 4
        if n[1] == 0 and 0.2 < t < 0.8 and (abs(x - round(x * 2) / 2) < 0.12 if az > ax else abs(z - round(z * 2) / 2) < 0.12):
            return hexc(GOLD[1])  # engraved line
        return _gold(n, t)
    if y >= 15:  # band: gems in dark settings between filigree rows
        if n[1] != 0:
            return _gold(n, 0.5)
        if y > 16.7 or y < 15.3:
            return hexc(GOLD[5] if y > 16.7 else GOLD[2])
        along = x if az > ax else z
        cell = (along + 5) / 2.5
        frac = cell - math.floor(cell)
        if 0.25 < frac < 0.75 and 15.6 < y < 16.4:
            gem = GEMS[int(math.floor(cell) + (0 if az > ax else 1)) % 3]
            return hexc(gem[2] if frac < 0.4 and y > 16.1 else gem[1])
        if 0.15 < frac < 0.85 and 15.45 < y < 16.55:
            return hexc(GOLD[0])  # setting
        scroll = abs(math.sin((along + 5) * 2.5) * 0.45 + 16.0 - y) < 0.12
        return hexc(GOLD[1] if scroll else GOLD[3])
    # lip with rivets
    if n[1] == 0:
        along = x if az > ax else z
        return hexc(GOLD[5]) if abs(((along + 5.5) % 2.0) - 1.0) < 0.2 else hexc(GOLD[2])
    return _gold(n, 0.2)


def _gold_detail(base_material):
    """Wraps the crown paint: every gold texel gets a hammered surface, bevelled cube edges
    (light top edge, dark lower edge and corners) and sparse glints, so the gold reads as metal."""
    gold = {hexc(c)[:3] for c in GOLD}

    def material(p, cube, name):
        base_material(p, cube, name)
        (x0, y0, z0), (sx, sy, sz) = cube["origin"], cube["size"]
        for tx, ty, (x, y, z), n in texels(cube):
            r, g, b, a = p.img.getpixel((tx, ty))
            if (r, g, b) not in gold:
                continue
            idx = [hexc(c)[:3] for c in GOLD].index((r, g, b))
            if n[1] == 0:  # bevel along the vertical faces
                fy = (y - y0) / max(sy, 1e-6)
                along = (x - x0) / max(sx, 1e-6) if n[2] != 0 else (z - z0) / max(sz, 1e-6)
                if fy > 0.86:
                    idx = min(5, idx + 1)
                elif fy < 0.12:
                    idx = max(0, idx - 1)
                if along < 0.08 or along > 0.92:
                    idx = max(0, idx - 1)
            k = hash01(int(tx), int(ty), 31)  # hammered surface, glints
            if k < 0.12:
                idx = max(0, idx - 1)
            elif k > 0.965:
                idx = 5
            p.img.putpixel((tx, ty), hexc(GOLD[idx]))
    return material


def main() -> int:
    bones = [Bone("root", None, (0, 0, 0)), Bone("crown", "root", (0, 14, 0), cubes=crown_cubes())]
    geo = umr_mob.to_geo_hd(bones, "geometry.king_slime_crown", density=4)
    painter = umr_mob.paint(geo, [("crown", _gold_detail(surface_material(_paint)))])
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
