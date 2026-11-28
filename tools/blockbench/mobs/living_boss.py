"""Living Warden (living_boss): an ancient forest guardian of bark, moss and roots.

Rework 28.11.2026. A heavy ravager-like quadruped (same hitbox 3.70 x 2.95, rendered at 2x): a
deep barrel chest that is higher and wider than the narrower hips, bark plates over the chest
with glowing sap cracks around a recessed green heart, a thick moss mantle over the withers
(two stepped layers, moss shoulder pads with hanging strands, a moss patch on the rump) carrying
ferns and glowing spore pods. The heavy head hangs low in front of the shoulders: a brow ridge
over deep sockets with glowing green eyes, a blunt snout with nostrils, a separate hinged lower
jaw (split mouth with root-wood teeth and two upward root tusks), a moss beard and a moss crown.
Branching antler-branches (forward brow tine, outer tine, an upper beam with back and outer
tines) carry leaf clusters. Columnar root legs on wide feet that split into root toes with a
root climbing the shin; a short root tail that forks at the tip.

Texture at vanilla density (1 texel per model pixel), painted by rules, no per-texel noise:
bark = vertical ridges separated by dark furrows that jog sideways every few rows, each ridge
broken into plates with a lit top row and a dark crack below, occasional knots (dark hole, lit
upper lip); light from above (lit top rows, dark undersides, AO under the mantle and at the
ground). Moss = clumps (lit tuft tops, darker gaps) with glowing spores in a few clumps, a lit
lip and a hanging fringe on the sides. Faces -Z, model left = +X.
"""
from __future__ import annotations

import math
import zlib

from surface import cell_spots, hash01, hexc, texels
from umr_mob import Bone, box, clip, cycle, death_topple, kf, mirror, natural_quad, to_geo_hd, wave

# ---------------------------------------------------------------- palette (dark -> light)
BARK = ["#140d08", "#261a10", "#3a2a1a", "#4f3a25", "#6a5034", "#8b6d47"]
MOSS = ["#1d3014", "#2c4719", "#3f6522", "#56842b", "#79aa3a"]
LEAF = ["#1f3d14", "#2f5e1b", "#467f25", "#67a232"]
ANTLER = ["#1e140c", "#3a2817", "#5a4128", "#7d5f3d", "#a2845a"]
ROOT = ["#21150c", "#3d2a18", "#5f4429", "#86643f"]
TUSK = ["#6e5a3a", "#a48c62", "#cdb98c"]
TOOTH, MOUTH, TONGUE = "#c2ae80", "#1b0d08", "#4a2418"
SAP = ["#3d9a2c", "#8ff05a", "#e2ffb4"]       # full-bright (glowmask)
EYE = ["#2fbf3a", "#8dff6a", "#eaffd2"]       # full-bright (glowmask)
SPORE = ["#9cff6a", "#e4ffc0"]                # full-bright (glowmask)

# cube kinds per bone (index-aligned with the bone's cubes; mirrored bones reuse the left list)
KINDS: dict[str, list[str]] = {}


def _bone(name, parent, pivot, *cubes, rotation=(0, 0, 0)) -> Bone:
    KINDS[name] = [k for k, _ in cubes]
    return Bone(name, parent, pivot, rotation=rotation, cubes=[c for _, c in cubes])


# ---------------------------------------------------------------- model
def bones() -> list[Bone]:
    core = [
        Bone("root", None, (0, 0, 0)),
        # barrel chest (higher, wider) and two bark plates over the breast around the recessed heart
        _bone("body", "root", (0, 16, 0),
              ("torso", box(-7, 10, -12, 14, 14, 12)),
              ("plate", box(-6, 10, -13, 5, 5, 1)), ("plate", box(1, 10, -13, 5, 5, 1))),
        _bone("heart", "body", (0, 12.5, -12.5), ("heart", box(-1, 11, -12.5, 2, 3, 1))),
        _bone("hips", "body", (0, 16, 0), ("hips", box(-6, 11, 0, 12, 12, 11))),
        _bone("moss_rump", "hips", (0, 23, 4), ("moss", box(-5, 23, 0.5, 10, 1, 7))),
        # moss mantle: a thick layer over the withers and a raised crest on top
        _bone("moss_mantle", "body", (0, 24, -6),
              ("moss", box(-7.5, 21, -12.5, 15, 4, 12)), ("moss", box(-6.5, 25, -11.5, 13, 2, 10)),
              ("moss", box(-4.5, 27, -10, 9, 1, 6))),
        _bone("spores_back", "moss_mantle", (0, 28, -6),
              ("spore", box(-6, 27, -8, 1, 1, 1)), ("spore", box(3, 27, -3, 1, 1, 1)),
              ("spore", box(-1, 28, -6, 1, 1, 1)), ("spore", box(6.5, 25, -9, 1, 1, 1)),
              ("spore", box(-7.5, 25, -4, 1, 1, 1))),
        _bone("fern_mid", "moss_mantle", (-1.5, 28, -8),
              ("fern", box(-4, 28, -8, 5, 6, 0)), ("fern", box(-1.5, 28, -10.5, 0, 6, 5)), rotation=(0, 20, 0)),
        _bone("belly_roots", "body", (0, 10, -3),
              ("rootlet", box(-2, 6, -8, 1, 4, 1)), ("rootlet", box(1, 7, -5, 1, 3, 1)),
              ("rootlet", box(-1, 5, -1, 1, 5, 1)), ("rootlet", box(1, 8, 4, 1, 3, 1))),
        _bone("tail", "hips", (0, 20, 11), ("tail", box(-2, 14, 10.5, 4, 6, 3)), rotation=(35, 0, 0)),
        _bone("tail_tip", "tail", (0, 14, 12), ("tail", box(-1.5, 9, 10.5, 3, 5, 3)),
              ("rootlet", box(-1.5, 7, 11, 1, 2, 1)), ("rootlet", box(0.5, 7, 12, 1, 2, 1)), rotation=(20, 0, 0)),
        _bone("neck", "body", (0, 20, -11), ("neck", box(-4.5, 14, -16, 9, 9, 5))),
        _bone("head", "neck", (0, 19, -16),
              ("skull", box(-5, 14, -24, 10, 9, 8)), ("brow", box(-5.5, 20, -25, 11, 2, 2)),
              ("snout", box(-3.5, 14, -28, 7, 4, 4))),
        _bone("moss_crown", "head", (0, 23, -20), ("moss", box(-4, 23, -23, 8, 1, 6))),
        _bone("jaw", "head", (0, 14, -19), ("jaw", box(-4, 11, -27.5, 8, 3, 9))),
        _bone("moss_beard", "jaw", (0, 11, -24), ("fringe", box(-3, 8, -25, 6, 3, 0))),
    ]
    # antlers sweep back (negative X) and outwards (positive Z tips a +X upright part outwards)
    left = [
        _bone("tusk_left", "jaw", (4, 14, -26.5), ("tusk", box(3.5, 13, -27, 1, 4, 1)), rotation=(-8, 0, 12)),
        _bone("antler_left", "head", (4, 23, -19),
              ("antler", box(3, 23, -20, 2, 7, 2)),
              ("antler", box(3.5, 26, -24, 1, 1, 4)), ("tip", box(3.5, 27, -24, 1, 2, 1)),
              ("antler", box(5, 28, -19.5, 3, 1, 1)), ("tip", box(7, 29, -19.5, 1, 2, 1)),
              rotation=(-6, 0, 24)),
        _bone("leaf_cluster_left", "antler_left", (7.5, 30.5, -19), ("leaf", box(5.5, 30, -21, 4, 3, 4))),
        _bone("antler_left_upper", "antler_left", (4, 30, -19),
              ("antler", box(3.5, 30, -19.5, 1, 7, 1)),
              ("antler", box(3.5, 33, -18.5, 1, 1, 3)), ("tip", box(3.5, 34, -16.5, 1, 2, 1)),
              ("antler", box(4.5, 35, -19.5, 2, 1, 1)), ("tip", box(5.5, 36, -19.5, 1, 2, 1)),
              rotation=(6, 0, -12)),
        _bone("leaf_top_left", "antler_left_upper", (4, 37, -19), ("leaf", box(2, 37, -21, 4, 3, 4))),
        _bone("moss_drape_left", "moss_mantle", (7.75, 21, -7),
              ("fringe", box(7.75, 17, -12, 0, 4, 10)), ("fringe", box(5, 17, -12.75, 3, 4, 0))),
        _bone("fern_left", "moss_mantle", (4.5, 27, -3.5),
              ("fern", box(2, 27, -3.5, 5, 6, 0)), ("fern", box(4.5, 27, -6, 0, 6, 5)), rotation=(0, -15, 8)),
    ]
    for z, label in ((-7, "front"), (7, "back")):
        upper = f"leg_{label}_left"
        left += [
            _bone(upper, "body" if label == "front" else "hips", (6, 15, z),
                  ("leg", box(2.5, 7, z - 3.5, 7, 10, 7))),
            _bone(f"{upper}_lower", upper, (6, 7, z),
                  ("leg", box(3.5, 1, z - 2.5, 5, 6, 5)), ("foot", box(3, 0, z - 3, 6, 2, 6)),
                  ("toe", box(3, 0, z - 5, 1, 1, 2)), ("toe", box(5, 0, z - 6, 2, 1, 3)),
                  ("toe", box(8, 0, z - 5, 1, 1, 2)), ("toe", box(9, 0, z - 1, 2, 1, 1)),
                  ("toe", box(5, 0, z + 3, 1, 1, 2)), ("rootlet", box(8.5, 1, z - 1, 1, 5, 1))),
        ]
    return core + left + mirror(left)


def post_geo(geo: dict) -> None:
    """Per-face UVs at 1 texel per model pixel (the build only switches to per-face UVs above
    density 1; the surface painter needs them)."""
    desc = geo["minecraft:geometry"][0]["description"]
    hd = to_geo_hd(bones(), desc["identifier"], density=1,
                   bounds=(desc["visible_bounds_width"], desc["visible_bounds_height"]), sizes=(64, 128, 256))
    geo.clear()
    geo.update(hd)


# ---------------------------------------------------------------- painting helpers
def _f(v: float) -> int:
    return math.floor(v + 1e-4)


def _salt(*parts) -> int:
    return zlib.crc32("|".join(map(str, parts)).encode()) % 61


_RIDGES = (4, 3, 5, 4, 3, 4)   # ridge widths incl. the furrow column
_PLATES = (6, 9, 5, 8, 10)     # bark plate lengths along the grain
_JOG = (0, 1, 1, 0, -1, -1)    # furrows wander sideways every 5 rows


def _bark_tone(u: int, v: int, salt: int) -> int:
    """Bark tone 0..5 at across-grain u, along-grain v (v grows upwards / forwards)."""
    uu = u + _JOG[((v + salt * 5) // 5) % 6] + salt * 7
    k, m = divmod(uu, sum(_RIDGES))
    acc = 0
    for i, w in enumerate(_RIDGES):
        if m < acc + w:
            pos = m - acc
            break
        acc += w
    ridge = k * len(_RIDGES) + i
    k2, m2 = divmod(v + ridge * 3 + salt * 11, sum(_PLATES))
    acc = 0
    for j, length in enumerate(_PLATES):
        if m2 < acc + length:
            pv = m2 - acc
            break
        acc += length
    if pos == 0:
        return 0 if 1 <= pv < length - 1 and ridge % 2 == 0 else 1  # deep furrows alternate with shallow ones
    crest = pos == w // 2
    if w >= 4 and length >= 6 and hash01(ridge, k2 * 5 + j, salt) < 0.14:  # knot in the middle of the plate
        dx, dy = pos - w // 2, pv - length // 2
        if abs(dx) <= 1 and abs(dy) <= 1:
            return 0 if (dx, dy) == (0, 0) else 5 if dy == 1 else 1 if dy == -1 else 2
    if pv == length - 1:
        return 5 if crest else 4  # lit top of the plate
    if pv == 0:
        return 1 if crest else 2  # crack under the plate above
    return 4 if crest else 3


def _box_of(cube):
    (x0, y0, z0), (sx, sy, sz) = cube["origin"], cube["size"]
    return (x0, y0, z0), (x0 + sx, y0 + sy, z0 + sz)


def _moss_top(p, salt):
    d, cid = cell_spots((p[0], 0.0, p[2]), 2.6, salt=salt)
    if d < 0.22 and cid % 6 == 0:
        return (hexc(SPORE[1] if d < 0.12 else SPORE[0]), True)  # glowing spores in some clumps
    return hexc(MOSS[4] if d < 0.28 else MOSS[3] if d < 0.55 else MOSS[2] if d < 0.85 else MOSS[1])


_FRINGE = (2, 0, 1, 3, 1, 0, 2, 1, 3, 0, 1, 2, 0)


def _moss_side(p, n, lo, hi, salt, plane=False):
    x, y, z = p
    u = _f(z) if n[0] else _f(x)
    row = _f(hi[1] - y)            # 0 = top row
    up = _f(y - lo[1])             # 0 = bottom row
    hang = _FRINGE[(u + salt) % len(_FRINGE)]
    if plane:  # hanging strands: ragged bottom with gaps between the strands
        if up < 3 - hang:
            return None
        return hexc(MOSS[3] if row == 0 else MOSS[1] if up <= 3 - hang else MOSS[2] if (u + row) % 3 else MOSS[1])
    if row == 0:
        return hexc(MOSS[4] if (u + salt) % 4 else MOSS[3])  # lit lip
    if up == 0:
        return hexc(MOSS[0] if hang >= 2 else MOSS[1])
    if up == 1 and hang == 3:
        return hexc(MOSS[1])  # a longer strand reaching down
    d, _ = cell_spots((u * 1.0, y * 1.4, 0.0), 2.4, salt=salt)
    return hexc(MOSS[3] if d < 0.35 else MOSS[2] if d < 0.75 else MOSS[1])


def _moss(p, n, lo, hi, salt):
    if n[1] > 0:
        return _moss_top(p, salt)
    if n[1] < 0:
        return hexc(MOSS[0])
    return _moss_side(p, n, lo, hi, salt)


# fern frond 5 x 5 (row 0 = top): L lit leaflet, l leaflet, s stem
_FERN = ("..L..", ".LLL.", "LLsLL", ".lsl.", "llsll", "..s..")


def _fern(p, n, lo, hi):
    col = _f(p[2] - lo[2]) if n[0] else _f(p[0] - lo[0])
    row = _f(hi[1] - p[1])
    ch = _FERN[min(row, 5)][min(col, 4)]
    return None if ch == "." else hexc({"L": LEAF[3], "l": LEAF[2], "s": LEAF[0]}[ch])


def _leaf(p, n, lo, hi, salt):
    span = [hi[i] - lo[i] for i in range(3)]
    rel = [p[i] - lo[i] for i in range(3)]
    axes = [i for i in range(3) if not n[i]]
    corner = all(min(rel[i], span[i] - rel[i]) < 1 for i in axes)
    if corner and n[1] == 0:
        return hexc(LEAF[0])  # darker corners round the cluster off
    d, cid = cell_spots(p, 1.5, salt=salt)
    if n[1] < 0:
        return hexc(LEAF[0] if d > 0.4 else LEAF[1])
    if d < 0.3:
        return hexc(LEAF[3] if n[1] > 0 or rel[1] > span[1] - 1 else LEAF[2])
    return hexc(LEAF[2] if d < 0.6 else LEAF[1] if d < 0.85 else LEAF[0])


def _antler(p, n, lo, hi, kind):
    if n[1] > 0:
        return hexc(ANTLER[4])
    if n[1] < 0:
        return hexc(ANTLER[1])
    row = _f(hi[1] - p[1])
    up = _f(p[1] - lo[1])
    long_axis = max(range(3), key=lambda i: hi[i] - lo[i])
    if kind == "tip":
        return hexc(ANTLER[4] if row == 0 else ANTLER[3])
    if long_axis == 1:  # beam: growth rings every 3 rows, mossy where it grows from the crown
        if lo[1] <= 23.01 and up == 0:
            return hexc(MOSS[2])
        return hexc(ANTLER[1] if (_f(p[1]) % 3 == 0) else ANTLER[3] if n[0] > 0 or n[2] < 0 else ANTLER[2])
    along = _f(p[long_axis])
    return hexc(ANTLER[3] if row == 0 and along % 2 else ANTLER[2])


def _root(p, n, lo, hi, palette=ROOT):
    if n[1] > 0:
        return hexc(palette[3])
    if n[1] < 0:
        return hexc(palette[0])
    up = _f(p[1] - lo[1])
    if hi[1] - lo[1] <= 1:  # lying root (toe): end grain on the end faces
        return hexc(palette[2] if (n[2] and abs(n[2])) else palette[1])
    return hexc(palette[1] if up == 0 else palette[2] if _f(p[1]) % 3 else palette[1])


def _toe(p, n, lo, hi):
    if n[1] > 0:
        return hexc(ROOT[3])
    if n[1] < 0:
        return hexc(ROOT[0])
    along = max((0, 2), key=lambda i: hi[i] - lo[i])
    if n[along]:  # the root's cut end: dark heart in a paler ring
        return hexc(ROOT[0] if n[along] < 0 else ROOT[1])
    return hexc(ROOT[2] if _f(p[along]) % 2 else ROOT[1])


_PLATE_CRACK = {(0, 2): 2, (1, 2): 2, (1, 1): 1, (2, 1): 1, (3, 0): 1, (2, 3): 1, (3, 3): 1, (4, 4): 1}
_TORSO_SEAM = {(5, 15): 1, (5, 16): 1, (6, 17): 1, (6, 18): 1, (5, 19): 1, (6, 20): 0}


def _bark(bone, kind, p, n, lo, hi, salt):
    """Generic bark: ridges vertical on legs/body/neck, along the head (Z) on skull, snout and jaw."""
    x, y, z = p
    face = "up" if n[1] > 0 else "down" if n[1] < 0 else "ns" if n[2] else "ew"
    along_z = kind in ("skull", "snout", "jaw", "brow", "tail")
    if face in ("ns", "ew"):
        if along_z and face == "ew":
            u, v = _f(y), _f(-z)
        elif face == "ew":
            u, v = (_f(z) if n[0] > 0 else 40 - _f(z)), _f(y)
        else:
            u, v = (_f(x) if n[2] < 0 else 40 - _f(x)), _f(y)
    else:
        u, v = _f(x), _f(-z)
    tone = _bark_tone(u, v, salt)
    if face == "down":
        tone = max(0, min(tone, 2) - 1)
    elif face == "up":
        tone = min(4, tone)
    else:
        row, up = _f(hi[1] - y), _f(y - lo[1])
        if row == 0 and kind not in ("torso", "hips"):
            tone = min(5, max(tone, 3) + 1)  # edge catching the light
        if up == 0:
            tone = max(0, tone - 1)          # contact shadow at the bottom edge
        if kind in ("torso", "hips") and y < 13:
            tone = max(0, tone - 1)          # the belly side turns away from the light
        if kind == "torso" and 20 <= y < 21:
            tone = max(0, tone - 2)          # shadow under the moss mantle
        if kind == "leg" and lo[1] >= 6.99 and up <= 1 and not n[2] < 0:
            tone = max(0, tone - 1)          # the shin disappears into the shoulder's shadow
    return hexc(BARK[tone])


def _head_face(kind, p, n, lo, hi):
    """Exact feature texels of the face: eyes, sockets, brow shadow, nostrils, mouth, teeth."""
    x, y, z = p
    ax = abs(x)
    if kind == "skull" and n[2] < 0:
        if 18 <= y < 20:
            if 1 <= ax < 3:  # glowing eyes deep under the brow, highlight at the outer top corner
                if y >= 19:
                    return (hexc(EYE[2] if ax >= 2 else EYE[1]), True)
                return (hexc(EYE[1] if ax >= 2 else EYE[0]), True)
            if ax < 1:
                return hexc(BARK[2])  # bridge of the nose
            if ax < 4:
                return hexc(BARK[0])  # socket
        if y >= 22:
            return hexc(BARK[1])      # behind the brow
        if y < 18 and ax >= 3.5:
            return hexc(BARK[2] if y >= 16 else BARK[1])  # cheek beside the snout
    if kind == "brow":
        if n[1] < 0:
            return hexc(BARK[0])      # the brow's shadow over the eyes
        if n[2] < 0:
            return hexc(BARK[5] if y >= 21 and _f(x) % 3 else BARK[4] if y >= 21 else BARK[3])
    if kind == "snout":
        if n[2] < 0:
            if y >= 17:
                return hexc(BARK[4])
            if 16 <= y < 17:
                return hexc(BARK[0] if 0.5 <= ax < 1.5 else BARK[3])  # nostrils
            if y < 15:
                return hexc(TOOTH if 1.5 <= ax < 2.5 else MOUTH)  # two upper fangs on the mouth line
        if n[1] < 0:  # roof of the mouth, teeth on the rim
            return hexc(TOOTH if (ax >= 3 or z < -27) and (_f(x) + _f(z)) % 2 else MOUTH)
        if n[0] and y < 15:
            return hexc(TOOTH if _f(z) in (-27, -25) else MOUTH)
    if kind == "jaw":
        if n[1] > 0:  # inside of the lower jaw
            if (ax >= 3 or z < -27) and (_f(x) + _f(z)) % 2:
                return hexc(TOOTH)
            return hexc(TONGUE if ax < 1.5 and z > -26 else MOUTH)
        if n[2] < 0 and y >= 13:
            return hexc(TOOTH if 0.5 <= ax < 1.5 or ax >= 3 else BARK[2])
        if n[0] and y >= 13 and z < -23:
            return hexc(TOOTH if _f(z) in (-26, -24) else BARK[2])
    return None


def _paint(bone: str, kind: str, cube: dict, p, n):
    lo, hi = _box_of(cube)
    salt = _salt(bone, kind, tuple(cube["origin"]))
    if kind == "moss":
        return _moss(p, n, lo, hi, salt)
    if kind == "fringe":
        return _moss_side(p, n, lo, hi, salt, plane=True)
    if kind == "fern":
        return _fern(p, n, lo, hi)
    if kind == "leaf":
        return _leaf(p, n, lo, hi, salt)
    if kind == "spore":
        return (hexc(SPORE[1] if n[1] > 0 else SPORE[0]), True)
    if kind == "heart":
        if n[2] < 0:
            core = 11.5 <= p[1] < 13.5
            return (hexc(SAP[2] if core and abs(p[0]) < 1 and 12 <= p[1] < 13 else SAP[1] if core else SAP[0]), True)
        return (hexc(SAP[0]), True)
    if kind in ("antler", "tip"):
        return _antler(p, n, lo, hi, kind)
    if kind == "tusk":
        return hexc(TUSK[2] if n[1] > 0 or p[1] >= hi[1] - 1 else TUSK[1] if p[1] >= lo[1] + 1.5 else TUSK[0])
    if kind == "rootlet":
        return _root(p, n, lo, hi)
    if kind == "toe":
        return _toe(p, n, lo, hi)
    if kind == "plate" and n[2] < 0:
        col = _f(p[0] - 1) if p[0] > 0 else _f(-1 - p[0])   # columns counted outwards from the heart
        row = _f(15 - p[1])
        glow = _PLATE_CRACK.get((col, row))
        if glow is not None:
            return (hexc(SAP[glow]), True)
        if row == 0:
            return hexc(BARK[5] if col % 2 else BARK[4])
        if (col, row) in ((4, 1), (0, 4)):
            return hexc(BARK[1])
        return hexc(BARK[3] if (col + row) % 4 else BARK[2])
    if kind == "torso" and n[2] < 0:
        glow = _TORSO_SEAM.get((_f(abs(p[0])), _f(p[1])))
        if glow is not None:
            return (hexc(SAP[glow]), True)
    if kind == "hips" and n[1] > 0 and p[2] < 9:
        return _moss_top(p, salt)  # the moss runs back over the rump
    if kind in ("neck", "leg") and n[1] > 0:
        return _moss_top(p, salt)  # moss on the nape and on the shoulders
    if kind == "torso" and n[1] < 0:
        return hexc(BARK[1] if _f(p[0]) % 4 else BARK[0])
    if kind == "foot":
        if n[1] > 0:
            return hexc(ROOT[3] if (_f(p[0]) + _f(p[2])) % 3 else ROOT[2])
        if n[1] < 0:
            return hexc(ROOT[0])
        return hexc(ROOT[2] if _f(p[1]) == 1 else ROOT[1])
    if kind in ("skull", "brow", "snout", "jaw"):
        feat = _head_face(kind, p, n, lo, hi)
        if feat is not None:
            return feat
    return _bark(bone, kind, p, n, lo, hi, salt)


_INDEX: dict = {}


def _kind(bone: str, cube: dict) -> str:
    if not _INDEX:
        for b in bones():
            kinds = KINDS.get(b.name.replace("_right", "_left"), [])
            for (o, s, *_), k in zip(b.cubes, kinds):
                _INDEX[(b.name, tuple(round(v, 3) for v in o), tuple(s))] = k
    return _INDEX[(bone, tuple(round(v, 3) for v in cube["origin"]), tuple(cube["size"]))]


def _warden_material(painter, cube, name):
    kind = _kind(name, cube)
    for tx, ty, point, normal in texels(cube):
        out = _paint(name, kind, cube, point, normal)
        colour, glow = (out if isinstance(out, tuple) and len(out) == 2 and not isinstance(out[0], int) else (out, False))
        if colour is None:
            continue
        painter.img.putpixel((tx, ty), colour)
        if glow:
            painter.glow.putpixel((tx, ty), colour)


# ---------------------------------------------------------------- animation
def clips() -> dict:
    # idle: slow deep breathing, the heavy head sways and lowers, moss, ferns and leaves stir
    idle = {"body": {"scale": cycle(4.0, 8, lambda ph: [1 + 0.012 * wave(ph), 1 + 0.02 * wave(ph), 1])},
            "neck": {"rotation": cycle(8.0, 12, lambda ph: [3 * wave(ph, 0.1), 6 * wave(ph), 0])},
            "head": {"rotation": cycle(8.0, 12, lambda ph: [2 + 3 * wave(2 * ph), 5 * wave(ph, 0.2), 1.5 * wave(ph, 0.4)])},
            "jaw": {"rotation": cycle(4.0, 8, lambda ph: [3 + 3 * wave(ph, 0.1), 0, 0])},
            "heart": {"scale": cycle(2.0, 8, lambda ph: [1 + 0.1 * max(0.0, wave(ph)), 1 + 0.1 * max(0.0, wave(ph)), 1])},
            "spores_back": {"scale": cycle(2.0, 6, lambda ph: [1 + 0.15 * wave(ph)] * 3)},
            "tail": {"rotation": cycle(4.0, 8, lambda ph: [3 * wave(ph), 7 * wave(ph, 0.2), 0])},
            "tail_tip": {"rotation": cycle(4.0, 8, lambda ph: [4 * wave(ph, 0.2), 10 * wave(ph, 0.4), 0])},
            "belly_roots": {"rotation": cycle(4.0, 8, lambda ph: [4 * wave(ph), 0, 3 * wave(ph, 0.3)])},
            "moss_beard": {"rotation": cycle(4.0, 8, lambda ph: [5 * wave(ph, 0.3), 0, 0])},
            "fern_mid": {"rotation": cycle(4.0, 8, lambda ph: [3 * wave(ph), 0, 4 * wave(ph, 0.25)])}}
    for s, sg in (("left", 1), ("right", -1)):
        idle[f"moss_drape_{s}"] = {"rotation": cycle(4.0, 8, lambda ph, sg=sg: [0, 0, sg * 2 * wave(ph, 0.15)])}
        idle[f"fern_{s}"] = {"rotation": cycle(4.0, 8, lambda ph, sg=sg: [4 * wave(ph, 0.4), 0, sg * 5 * wave(ph, 0.1)])}
        idle[f"leaf_cluster_{s}"] = {"rotation": cycle(4.0, 8, lambda ph, sg=sg: [4 * wave(ph, 0.3), 0, sg * 4 * wave(ph)])}
        idle[f"leaf_top_{s}"] = {"rotation": cycle(4.0, 8, lambda ph, sg=sg: [5 * wave(ph, 0.6), 0, sg * 5 * wave(ph, 0.2)])}

    # walk: slow, heavy lateral-sequence gait; the trunk rolls over the supporting legs, the head
    # swings low, moss and leaves lag behind
    wp = 2.0
    walk = natural_quad(wp, swing=17, knee=24, roll=2.5, bob=0.9, head_counter=3)
    walk["neck"] = {"rotation": cycle(wp, 12, lambda ph: [3 + 2.5 * wave(2 * ph, 0.1), 5 * wave(ph, 0.1), 0])}
    walk["head"] = {"rotation": cycle(wp, 12, lambda ph: [3 * wave(2 * ph, 0.25), 3 * wave(ph, 0.2), 2.5 * wave(ph)])}
    walk["hips"] = {"rotation": cycle(wp, 12, lambda ph: [0, -2 * wave(ph), -2.5 * wave(ph, 0.375)])}
    walk["tail"] = {"rotation": cycle(wp, 12, lambda ph: [3 * wave(2 * ph), 10 * wave(ph, 0.3), 0])}
    walk["tail_tip"] = {"rotation": cycle(wp, 12, lambda ph: [4 * wave(2 * ph, 0.2), 14 * wave(ph, 0.45), 0])}
    walk["belly_roots"] = {"rotation": cycle(wp, 12, lambda ph: [7 * wave(2 * ph, 0.2), 0, 4 * wave(ph, 0.3)])}
    walk["moss_beard"] = {"rotation": cycle(wp, 12, lambda ph: [6 * wave(2 * ph, 0.3), 0, 3 * wave(ph)])}
    walk["jaw"] = {"rotation": cycle(wp, 12, lambda ph: [3 + 2 * wave(2 * ph, 0.4), 0, 0])}
    for s, sg in (("left", 1), ("right", -1)):
        walk[f"moss_drape_{s}"] = {"rotation": cycle(wp, 12, lambda ph, sg=sg: [3 * wave(2 * ph, 0.3), 0, sg * 3 * wave(ph, 0.4)])}
        walk[f"leaf_cluster_{s}"] = {"rotation": cycle(wp, 12, lambda ph, sg=sg: [5 * wave(2 * ph, 0.35), 0, sg * 4 * wave(ph, 0.2)])}
        walk[f"leaf_top_{s}"] = {"rotation": cycle(wp, 12, lambda ph, sg=sg: [6 * wave(2 * ph, 0.45), 0, sg * 5 * wave(ph, 0.3)])}
        walk[f"fern_{s}"] = {"rotation": cycle(wp, 12, lambda ph, sg=sg: [5 * wave(2 * ph, 0.3), 0, sg * 4 * wave(ph, 0.25)])}

    # attack: ravager head-butt - head dips low, then the antlers sweep up through the target
    attack = {"neck": {"rotation": kf({0: [0, 0, 0], 0.25: [14, 0, 0], 0.42: [-14, 0, 0], 0.6: [-4, 0, 0], 0.8: [0, 0, 0]})},
              "head": {"rotation": kf({0: [0, 0, 0], 0.25: [16, 0, 0], 0.42: [-22, 0, 0], 0.6: [-6, 0, 0], 0.8: [0, 0, 0]})},
              "jaw": {"rotation": kf({0: [0, 0, 0], 0.25: [8, 0, 0], 0.42: [28, 0, 0], 0.6: [10, 0, 0], 0.8: [0, 0, 0]})},
              "body": {"position": kf({0: [0, 0, 0], 0.25: [0, -0.5, 1.5], 0.42: [0, 0.5, -2.5], 0.8: [0, 0, 0]}),
                       "rotation": kf({0: [0, 0, 0], 0.25: [3, 0, 0], 0.42: [-3, 0, 0], 0.8: [0, 0, 0]})}}

    # root wave: rises on the hind legs a little, lifts both forefeet and stamps them into the ground
    stomp = {"body": {"rotation": kf({0: [0, 0, 0], 0.55: [-17, 0, 0], 0.75: [-19, 0, 0], 0.9: [5, 0, 0], 1.1: [2, 0, 0], 1.4: [0, 0, 0]}),
                      "position": kf({0: [0, 0, 0], 0.55: [0, 3.5, 1.5], 0.75: [0, 4, 1.5], 0.9: [0, 0.2, -0.5], 1.4: [0, 0, 0]})},
             "neck": {"rotation": kf({0: [0, 0, 0], 0.55: [-8, 0, 0], 0.9: [9, 0, 0], 1.4: [0, 0, 0]})},
             "head": {"rotation": kf({0: [0, 0, 0], 0.55: [-6, 0, 0], 0.9: [8, 0, 0], 1.4: [0, 0, 0]})},
             "jaw": {"rotation": kf({0: [0, 0, 0], 0.55: [12, 0, 0], 0.9: [26, 0, 0], 1.4: [0, 0, 0]})}}
    for s in ("left", "right"):
        stomp[f"leg_front_{s}"] = {"rotation": kf({0: [0, 0, 0], 0.55: [-26, 0, 0], 0.75: [-30, 0, 0], 0.9: [-4, 0, 0], 1.4: [0, 0, 0]})}
        stomp[f"leg_front_{s}_lower"] = {"rotation": kf({0: [0, 0, 0], 0.55: [62, 0, 0], 0.75: [66, 0, 0], 0.9: [0, 0, 0], 1.4: [0, 0, 0]})}
        stomp[f"leg_back_{s}"] = {"rotation": kf({0: [0, 0, 0], 0.55: [17, 0, 0], 0.75: [19, 0, 0], 0.9: [-5, 0, 0], 1.4: [0, 0, 0]})}

    # rupture: rears up high on the hind legs, forelegs pawing, then slams the whole weight down
    rupture = {"body": {"rotation": kf({0: [0, 0, 0], 0.7: [-32, 0, 0], 1.0: [-35, 0, 0], 1.18: [6, 0, 0], 1.35: [3, 0, 0], 1.7: [0, 0, 0]}),
                        "position": kf({0: [0, 0, 0], 0.7: [0, 5, 3], 1.0: [0, 5.5, 3], 1.18: [0, 0.4, -1], 1.7: [0, 0, 0]})},
               "neck": {"rotation": kf({0: [0, 0, 0], 0.7: [10, 0, 0], 1.0: [6, 0, 0], 1.18: [8, 0, 0], 1.7: [0, 0, 0]})},
               "head": {"rotation": kf({0: [0, 0, 0], 0.7: [6, 0, 0], 1.0: [-8, 0, 0], 1.18: [4, 0, 0], 1.7: [0, 0, 0]})},
               "jaw": {"rotation": kf({0: [0, 0, 0], 0.7: [14, 0, 0], 1.0: [30, 0, 0], 1.18: [20, 0, 0], 1.7: [0, 0, 0]})},
               "tail": {"rotation": kf({0: [0, 0, 0], 0.7: [-25, 0, 0], 1.18: [10, 0, 0], 1.7: [0, 0, 0]})}}
    for s, sg in (("left", 1), ("right", -1)):
        rupture[f"leg_front_{s}"] = {"rotation": kf({0: [0, 0, 0], 0.7: [-10, 0, sg * -6], 0.85: [-30, 0, sg * -8],
                                                     1.0: [-15, 0, sg * -6], 1.18: [-8, 0, 0], 1.7: [0, 0, 0]})}
        rupture[f"leg_front_{s}_lower"] = {"rotation": kf({0: [0, 0, 0], 0.7: [50, 0, 0], 0.85: [30, 0, 0],
                                                           1.0: [45, 0, 0], 1.18: [0, 0, 0], 1.7: [0, 0, 0]})}
        rupture[f"leg_back_{s}"] = {"rotation": kf({0: [0, 0, 0], 0.7: [34, 0, 0], 1.0: [37, 0, 0], 1.18: [-8, 0, 0], 1.7: [0, 0, 0]})}
        rupture[f"leg_back_{s}_lower"] = {"rotation": kf({0: [0, 0, 0], 0.7: [-4, 0, 0], 1.18: [6, 0, 0], 1.7: [0, 0, 0]})}

    # roar: crouches, then throws the head up with the jaw wide open and shakes it
    roar = {"neck": {"rotation": kf({0: [0, 0, 0], 0.35: [8, 0, 0], 0.6: [-11, 0, 0], 0.8: [-12, 3, 0], 1.0: [-12, -3, 0],
                                     1.2: [-11, 2, 0], 1.5: [0, 0, 0]})},
            "head": {"rotation": kf({0: [0, 0, 0], 0.35: [10, 0, 0], 0.6: [-18, 0, 0], 0.8: [-20, 0, 3], 1.0: [-20, 0, -3],
                                     1.2: [-19, 0, 2], 1.5: [0, 0, 0]})},
            "jaw": {"rotation": kf({0: [0, 0, 0], 0.35: [4, 0, 0], 0.6: [44, 0, 0], 1.2: [46, 0, 0], 1.5: [0, 0, 0]})},
            "body": {"rotation": kf({0: [0, 0, 0], 0.35: [3, 0, 0], 0.6: [-5, 0, 0], 1.2: [-5, 0, 0], 1.5: [0, 0, 0]}),
                     "position": kf({0: [0, 0, 0], 0.35: [0, -1, 0], 0.6: [0, 0.6, 0.5], 1.2: [0, 0.6, 0.5], 1.5: [0, 0, 0]})},
            "spores_back": {"scale": kf({0: [1, 1, 1], 0.6: [1.6, 1.6, 1.6], 1.2: [1.5, 1.5, 1.5], 1.5: [1, 1, 1]})},
            "moss_beard": {"rotation": kf({0: [0, 0, 0], 0.6: [-20, 0, 0], 0.8: [-10, 0, 0], 1.0: [-22, 0, 0], 1.5: [0, 0, 0]})}}
    for s in ("left", "right"):
        roar[f"leg_front_{s}"] = {"rotation": kf({0: [0, 0, 0], 0.35: [-3, 0, 0], 0.6: [5, 0, 0], 1.2: [5, 0, 0], 1.5: [0, 0, 0]})}
        for leaf in (f"leaf_cluster_{s}", f"leaf_top_{s}"):
            roar[leaf] = {"rotation": kf({0: [0, 0, 0], 0.6: [10, 0, 0], 0.7: [-8, 0, 0], 0.8: [9, 0, 0], 0.9: [-7, 0, 0],
                                          1.0: [8, 0, 0], 1.1: [-6, 0, 0], 1.2: [5, 0, 0], 1.5: [0, 0, 0]})}

    # pulse: the heart flares, the chest swells, spores burst
    pulse = {"body": {"scale": kf({0: [1, 1, 1], 0.2: [1.04, 1.05, 1.03], 0.45: [0.99, 0.99, 1], 0.8: [1, 1, 1]})},
             "heart": {"scale": kf({0: [1, 1, 1], 0.2: [1.6, 1.5, 1.4], 0.45: [1.1, 1.1, 1.1], 0.8: [1, 1, 1]})},
             "spores_back": {"scale": kf({0: [1, 1, 1], 0.2: [1.9, 1.9, 1.9], 0.8: [1, 1, 1]})},
             "moss_mantle": {"scale": kf({0: [1, 1, 1], 0.2: [1.04, 1.06, 1.04], 0.8: [1, 1, 1]})},
             "head": {"rotation": kf({0: [0, 0, 0], 0.2: [-6, 0, 0], 0.8: [0, 0, 0]})}}

    hurt = clip(0.4, {"body": {"rotation": kf({0: [0, 0, 0], 0.1: [-3, 4, 0], 0.25: [1.5, -2, 0], 0.4: [0, 0, 0]})},
                      "neck": {"rotation": kf({0: [0, 0, 0], 0.1: [-8, -6, 0], 0.25: [3, 3, 0], 0.4: [0, 0, 0]})},
                      "jaw": {"rotation": kf({0: [0, 0, 0], 0.1: [22, 0, 0], 0.4: [0, 0, 0]})}})
    death = death_topple("root", lift=10, roll=90, length=1.4)
    death["bones"]["neck"] = {"rotation": kf({0: [0, 0, 0], 0.5: [-12, 0, 0], 1.0: [10, 0, 0], 1.4: [10, 0, 0]})}
    death["bones"]["jaw"] = {"rotation": kf({0: [0, 0, 0], 0.5: [30, 0, 0], 1.0: [18, 0, 0], 1.4: [18, 0, 0]})}
    return {"idle": clip(8.0, idle, loop=True), "walk": clip(wp, walk, loop=True), "attack": clip(0.8, attack),
            "root_wave": clip(1.4, stomp), "rupture": clip(1.7, rupture), "root_cage": clip(1.5, roar),
            "roar": clip(1.5, roar), "pulse": clip(0.8, pulse), "hurt": hurt, "death": death}


SPEC = {
    "name": "Living Warden", "name_de": "Lebendiger Wächter", "faction": "Living", "boss": True,
    "summary": "Uralter Waldwächter aus Borke, Moos und Wurzeln mit Geweihästen und leuchtendem Saftherz: Wurzelwelle, Erdbruch, Wurzelkäfig und Herzpuls.",
    "abilities": ["Wurzelwelle (Stampfen)", "Erdbruch (Aufbäumen und Aufschlag)", "Wurzelkäfig (Brüllen)",
                  "Herz- und Wurzelpuls", "Ruft Wurzelgeister und lebende Schwärme"],
    "sounds": [], "triggers": ["root_wave", "rupture", "root_cage", "roar", "pulse"],
    "density": 1, "post_geo": post_geo, "bones": bones, "clips": clips, "scale": 2.0, "bounds": (5, 4),
    "materials": [("*", _warden_material)],
}
