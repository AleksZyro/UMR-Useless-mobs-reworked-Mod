"""Living Warden (living_boss): a colossal moss-grown forest guardian of living wood.

Rework 28.11.2026 (2nd pass). Built like a bison/moose (same hitbox 3.70 x 2.95, rendered at 2x):
a huge shoulder hump under a draped moss mane (three stepped layers with hanging fringe strands
along the flanks), a deep chest that steps down into a brisket and a hanging dewlap, a back that
slopes down to lower, narrower hindquarters, and a short tufted tail. The heavy head is carried
low (rest tilt 22 degrees): long face with a Roman-nose ridge, overhanging moose nose with
nostrils, brow ridge over deep-set glowing eyes, broad jowls, a hinged lower jaw with a hanging
moss "bell", two curved root tusks. Big palmate antlers: beam, flat palm with tines along the top
and outer edge, a forward brow tine, hanging moss strands and a few small leaf tufts made of
flat crossed planes. Column legs (5-6 px) with carpal knees in front and a backward hock behind,
broad root-feet with cloven hoof toes and gripping root toes.

Texture at vanilla density (1 texel per model pixel), painted by rules, no per-texel noise:
bark = vertical ridges separated by dark furrows that jog sideways every few rows, each ridge
broken into plates with a lit top row and a dark crack below, occasional knots, sparse pale
lichen patches; light from above (lit top rows, dark undersides, AO under the mane and at the
ground). Moss = muted olive clumps with lit tuft tops, darker gaps and a few glowing spores; no
bright solid green. A glowing sap heart sits recessed in a crack between two breast plates.
Faces -Z, model left = +X.
"""
from __future__ import annotations

import math
import zlib

from surface import cell_spots, hash01, hexc, texels
from umr_mob import Bone, box, clip, cycle, death_topple, kf, mirror, natural_quad, to_geo_hd, wave

# ---------------------------------------------------------------- palette (dark -> light)
BARK = ["#170f09", "#33251a", "#4d3a26", "#665035", "#836a48", "#b09468"]
MOSS = ["#1b2710", "#273a19", "#344b22", "#43602a", "#537332", "#668a3d"]
LEAF = ["#1c3412", "#2a4c19", "#3c6522", "#53812d"]
ANTLER = ["#21190f", "#372b1f", "#4f4030", "#685743", "#867361", "#a89880"]
ROOT = ["#1f140b", "#3a2816", "#584027", "#7a5c3a"]
HOOF = ["#14110d", "#262019", "#3b3226"]
TUSK = ["#6b5a3c", "#9f8a62", "#c9b78d"]
LICHEN = ["#5d654c", "#7b8565", "#96a07c"]
TOOTH, MOUTH, TONGUE = "#bba97c", "#1a0c07", "#4a2418"
SAP_DIM = "#2f7a24"                           # thin shoulder cracks (glowmask)
SAP = ["#3a9a2c", "#8ff05a", "#e2ffb4"]       # full-bright (glowmask)
EYE = ["#2fbf3a", "#8dff6a", "#eaffd2"]       # full-bright (glowmask)
SPORE = ["#9cff6a", "#e4ffc0"]                # full-bright (glowmask)

HEAD_TILT = 16  # rest tilt of the head (nose down)

# cube kinds per bone (index-aligned with the bone's cubes; mirrored bones reuse the left list)
KINDS: dict[str, list[str]] = {}


def _bone(name, parent, pivot, *cubes, rotation=(0, 0, 0)) -> Bone:
    KINDS[name] = [k for k, _ in cubes]
    return Bone(name, parent, pivot, rotation=rotation, cubes=[c for _, c in cubes])


# Softening of the stepped mane: moss cushions of different sizes that sit across the step lines
# (each sticks out ~1 px over the riser below it and rises over the step edge), and hanging fringe
# planes draped over every step lip. Left and right are placed differently so nothing reads as a
# mirrored pattern. Steps: S1 x +-10.5 y 23-27 z -15.5..-1.5, S2 x +-9 y 27-29 z -15..-3,
# S3 x +-6.5 y 29-31 z -14..-7. No cushion face is coplanar with a step face or another cushion.
_MANTLE_SOFTENING = (
    # over the S1 lip
    ("cushion", box(9.5, 25.5, -13.5, 2, 2, 4)), ("cushion", box(9.5, 25.5, -7.5, 2, 2, 3)),
    ("cushion", box(-11.5, 25.5, -12, 2, 2, 3)), ("cushion", box(-11.5, 25.5, -6.5, 2, 2, 4)),
    # across the S1/S2 step line
    ("cushion", box(8, 26.5, -11, 2, 2, 5)), ("cushion", box(8, 26.5, -4, 2, 2, 2)),
    ("cushion", box(-10, 26.5, -14, 2, 2, 3)), ("cushion", box(-10, 26.5, -8, 2, 2, 4)),
    # across the S2/S3 step line
    ("cushion", box(5.5, 28.5, -13.5, 2, 2, 2)), ("cushion", box(5.5, 28.5, -9, 2, 2, 3)),
    ("cushion", box(-7.5, 28.5, -14, 2, 2, 2)), ("cushion", box(-7.5, 28.5, -9.5, 2, 2, 3)),
    # back step lines and the front
    ("cushion", box(-7, 26.5, -4.5, 4, 2, 2)), ("cushion", box(1.5, 26.5, -4.5, 3, 2, 2)),
    ("cushion", box(-5, 28.5, -8, 4, 2, 2)), ("cushion", box(2, 28.5, -8, 3, 2, 2)),
    ("cushion", box(-3, 26.5, -16, 5, 2, 2)),
    # fringe hanging over the S1 lip (continues the flank drapes upwards)
    ("fringe", box(10.8, 23, -15, 0, 4, 4)), ("fringe", box(10.8, 23, -6, 0, 4, 3)),
    ("fringe", box(-10.8, 23, -11, 0, 4, 5)), ("fringe", box(-10.8, 23, -4.5, 0, 4, 2)),
    # fringe over the S2 and S3 lips (the lower part hides in the step below, the strands end on the ledge)
    ("fringe", box(9.2, 25, -14.5, 0, 4, 3)), ("fringe", box(9.2, 25, -6, 0, 4, 2)),
    ("fringe", box(-9.2, 25, -11, 0, 4, 3)), ("fringe", box(-9.2, 25, -5, 0, 4, 2)),
    ("fringe", box(6.7, 27, -11.5, 0, 4, 2)), ("fringe", box(-6.7, 27, -12, 0, 4, 2)),
    # fringe over the back lips
    ("fringe", box(-6, 23, -1.3, 4, 4, 0)), ("fringe", box(3, 23, -1.3, 3, 4, 0)),
    ("fringe", box(-2, 25, -2.8, 3, 4, 0)), ("fringe", box(5, 25, -2.8, 3, 4, 0)),
    ("fringe", box(-1, 27, -6.8, 3, 4, 0)),
)


# ---------------------------------------------------------------- model
def bones() -> list[Bone]:
    core = [
        Bone("root", None, (0, 0, 0)),
        # forequarters: deep chest, breast plates around the heart crack, brisket and loin
        _bone("body", "root", (0, 17, 0),
              ("chest", box(-10, 10, -15, 20, 15, 13)),
              ("breast", box(1, 5, -17, 6, 9, 2)), ("breast", box(-7, 5, -17, 6, 9, 2)),
              ("brisket", box(-5, 6, -15, 10, 4, 6)),
              ("loin", box(-9, 11, -3, 18, 12, 6))),
        _bone("heart", "body", (0, 9.5, -16), ("heart", box(-1, 6, -16, 2, 7, 1))),
        # hindquarters: lower and narrower than the chest
        _bone("hips", "body", (0, 17, 3),
              ("rump", box(-8, 11, 2, 16, 11, 10)), ("rump", box(-6.5, 12, 12, 13, 9, 2)),
              ("rump", box(-4.5, 14, 14, 9, 6, 1)), ("rumpcap", box(-6.5, 22, 3, 13, 1, 8))),
        # the moss mane is the hump: three stepped layers, a crest over the withers, a tongue down the back
        _bone("moss_mantle", "body", (0, 26, -9),
              ("mane", box(-10.5, 23, -15.5, 21, 4, 14)), ("mane", box(-9, 27, -15, 18, 2, 12)),
              ("mane", box(-6.5, 29, -14, 13, 2, 7)),
              ("mane", box(-8, 22, -1.5, 16, 2, 5)), ("mane", box(-5.5, 23, 3, 11, 1, 4)),
              ("clump", box(4, 27, -6, 3, 1, 3)), ("clump", box(-8, 27, -13, 3, 1, 3)),
              ("clump", box(-6, 29, -9, 3, 1, 2)), ("clump", box(1, 31, -11, 3, 1, 2)),
              ("clump", box(-7.5, 24, 0, 3, 1, 2)),
              *_MANTLE_SOFTENING),
        _bone("spores_back", "moss_mantle", (0, 31, -9),
              ("spore", box(-3, 31, -12, 1, 1, 1)), ("spore", box(4, 31, -9, 1, 1, 1)),
              ("spore", box(7, 29, -13, 1, 1, 1)), ("spore", box(-8.5, 28, -6, 1, 1, 1)),
              ("spore", box(2, 24, -1, 1, 1, 1))),
        _bone("fern_mid", "moss_mantle", (4, 24, 1),
              ("fernS", box(2.5, 24, 1, 3, 4, 0)), ("fernS", box(4, 24, -0.5, 0, 4, 3)), rotation=(0, 20, 0)),
        _bone("belly_roots", "body", (0, 10, -3),
              ("rootlet", box(-3, 6, -5, 1, 4, 1)), ("rootlet", box(2, 7, -2, 1, 3, 1)),
              ("rootlet", box(-1, 8, 3, 1, 3, 1))),
        _bone("tail", "hips", (0, 20, 15), ("tail", box(-1.5, 13, 15, 3, 7, 2)), rotation=(12, 0, 0)),
        _bone("tail_tip", "tail", (0, 13, 16), ("tuft", box(-2, 8, 14.5, 4, 5, 3)),
              ("rootlet", box(-1.5, 6, 15.5, 1, 2, 1)), ("rootlet", box(0.5, 7, 15, 1, 1, 1)), rotation=(6, 0, 0)),
        # neck: thick and low, the dewlap hangs under it
        _bone("neck", "body", (0, 21, -14),
              ("neck", box(-6, 12, -21, 12, 12, 7)), ("dewlap", box(-3, 10, -21, 6, 2, 4))),
        _bone("moss_neck", "neck", (0, 24, -17), ("mane", box(-6.5, 23, -21.5, 13, 2, 7))),
        # head: long heavy face carried low
        _bone("head", "neck", (0, 18, -20),
              ("skull", box(-5, 13, -27, 10, 9, 8)), ("jowl", box(-5.5, 12, -24, 11, 5, 4)),
              ("brow", box(-6, 19, -28, 12, 2, 2)), ("muzzle", box(-4, 12, -35, 8, 5, 8)),
              ("nose", box(-4.5, 12.5, -37, 9, 5, 3)), ("ridge", box(-2, 17, -34, 4, 1, 7)),
              rotation=(HEAD_TILT, 0, 0)),
        _bone("jaw", "head", (0, 12, -26), ("jaw", box(-3.5, 10, -36, 7, 2, 10))),
        _bone("moss_beard", "jaw", (0, 10, -30), ("fringe", box(-2.5, 5, -31, 5, 5, 0))),
    ]
    left = [
        _bone("tusk_left", "jaw", (4.5, 11, -32.5),
              ("tusk", box(4, 11, -33, 1, 4, 1)), ("tusk", box(4, 15, -34, 1, 2, 1)), rotation=(0, 0, 14)),
        # palmate moose antler: burr, a short thick beam, a small forward brow palm and a broad
        # cupped palm in two steps (inner low step = the moss-filled cup, outer step rises higher,
        # wider at the top and reaching back) with short tines pointing up along the upper rim
        _bone("antler_left", "head", (5, 20, -23),
              ("burr", box(4.5, 19, -24.5, 2, 3, 3)),
              ("beam", box(6.5, 19.5, -24.5, 3, 3, 3)),
              ("brow", box(7, 20, -28.5, 2, 2, 4)), ("tip", box(7, 22, -28.5, 1, 2, 1)), ("tip", box(8, 22, -27, 1, 1, 1)),
              ("palm", box(9.5, 20, -26, 2, 5, 8)), ("palm", box(11.5, 22, -27, 2, 7, 11)),
              ("tip", box(12, 29, -26.5, 1, 2, 1)), ("tip", box(12, 29, -24, 1, 3, 1)),
              ("tip", box(12, 29, -21.5, 1, 2, 1)), ("tip", box(12, 29, -19, 1, 3, 1)),
              ("tip", box(12, 29, -17, 1, 2, 1)), ("tip", box(12, 27, -16, 1, 1, 2)),
              rotation=(-HEAD_TILT, 30, 15)),
        # moss strands hang from the beam and the palm's lower edge
        _bone("antler_moss_left", "antler_left", (10.5, 20, -22),
              ("strand", box(10.5, 16, -25.5, 0, 4, 2)), ("strand", box(10.5, 15, -21.5, 0, 5, 2)),
              ("strand", box(7, 16.5, -23, 2, 3, 0)),
              rotation=(HEAD_TILT, 0, -15)),
        _bone("leaf_top_left", "antler_left", (10.5, 25, -21),
              ("leafx", box(9, 25, -21, 3, 3, 0)), ("leafx", box(10.5, 25, -22.5, 0, 3, 3))),
        _bone("leaf_cluster_left", "antler_left", (8, 22, -25.5),
              ("leafx", box(7, 22, -25.5, 2, 2, 0)), ("leafx", box(8, 22, -26.5, 0, 2, 2))),
        _bone("moss_drape_left", "moss_mantle", (10.5, 23, -9),
              ("fringe", box(10.6, 15, -15.5, 0, 8, 14))),
        _bone("moss_drape_neck_left", "moss_neck", (6.6, 23, -18),
              ("fringe", box(6.6, 17, -21.5, 0, 6, 7))),
        _bone("fern_left", "moss_mantle", (8.5, 29, -12),
              ("fernS", box(7, 29, -12, 3, 4, 0)), ("fernS", box(8.5, 29, -13.5, 0, 4, 3)), rotation=(0, -15, 10)),
        # front leg: heavy shoulder and forearm, carpal knee, broad root-foot with cloven hoof toes
        _bone("leg_front_left", "body", (8, 19, -9),
              ("leg", box(5, 8, -12, 6, 13, 6))),
        _bone("leg_front_left_lower", "leg_front_left", (8, 9, -9),
              ("leg", box(5.5, 1, -11.5, 5, 9, 5)), ("knob", box(6.5, 6, -12, 3, 3, 1)),
              ("foot", box(4.5, 0, -13, 7, 2, 7)),
              ("hoof", box(5, 0, -15, 2, 1, 2)), ("hoof", box(9, 0, -15, 2, 1, 2)),
              ("toe", box(11.5, 0, -10, 2, 1, 1)), ("toe", box(3.5, 0, -8, 1, 1, 2)), ("toe", box(7, 0, -6, 1, 1, 2)),
              ("rootlet", box(10.5, 2, -9, 1, 5, 1))),
        # hind leg: ham, gaskin angled back to a pointed hock, upright cannon on a root-foot
        _bone("leg_back_left", "hips", (6.5, 18, 8),
              ("leg", box(3.5, 9, 3.5, 6, 12, 9))),
        _bone("leg_back_left_lower", "leg_back_left", (6.5, 10, 9.5),
              ("leg", box(4, 5, 9, 5, 6, 5)), ("hock", box(5, 4, 14, 3, 3, 1)),
              ("leg", box(4.5, 1, 8.5, 4, 5, 4)),
              ("foot", box(3.5, 0, 7, 7, 2, 7)),
              ("hoof", box(4, 0, 5, 2, 1, 2)), ("hoof", box(8, 0, 5, 2, 1, 2)),
              ("toe", box(10.5, 0, 10, 2, 1, 1)), ("toe", box(6, 0, 14, 1, 1, 2))),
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


_RIDGES = (4, 3, 4, 4, 3)      # ridge widths incl. the furrow column: a furrow every 3-4 px
_PLATES = (5, 4, 6, 5, 4, 6)   # bark plate lengths along the grain (4-6 px)
_JOG = (0, 1, 0, -1)           # furrows wander sideways from one plate band to the next


def _bark_tone(u: int, v: int, salt: int) -> int:
    """Bark tone 0..5 at across-grain u, along-grain v (v grows upwards / forwards).

    Readable plates: each ridge is cut into 4-6 px plates with a lit top row and a dark crack
    below; the plate face is one mid tone with a lit left edge; furrows are dark, only some deep."""
    uu = u + _JOG[((v + salt * 5) // 5) % 4] + salt * 7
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
        return 0 if ridge % 3 == 0 and 1 <= pv < length - 1 else 1  # furrow, deep only on some ridges
    if w >= 4 and length >= 5 and hash01(ridge, k2 * 7 + j, salt) < 0.06 and pos == 2 and pv == length // 2:
        return 0  # a knot hole in the middle of a plate
    if pv == length - 1:
        return 5 if pos == 1 else 4  # lit top edge of the plate
    if pv == 0:
        return 2 if pos == w - 1 else 1 if pos == 2 else 2  # crack under the plate above
    return 4 if pos == 1 else 3     # plate face, lit on its left edge


def _lichen(u: int, v: int, salt: int):
    """Sparse pale lichen patches (2-4 texel clusters) on the bark."""
    d, cid = cell_spots((u * 1.0, v * 1.0, salt * 3.0), 6.0, salt=salt)
    if cid % 6:
        return None
    if d < 0.1:
        return hexc(LICHEN[1])
    if d < 0.18:
        return hexc(LICHEN[0])
    return None


def _box_of(cube):
    (x0, y0, z0), (sx, sy, sz) = cube["origin"], cube["size"]
    return (x0, y0, z0), (x0 + sx, y0 + sy, z0 + sz)


def _moss_top(p, salt, edge=False):
    d, cid = cell_spots((p[0], 0.0, p[2]), 2.6, salt=salt)
    if d < 0.2 and cid % 11 == 0 and not edge:
        return (hexc(SPORE[1] if d < 0.1 else SPORE[0]), True)  # a few glowing spores
    tone = 5 if d < 0.18 else 4 if d < 0.5 else 3 if d < 0.8 else 2
    if edge:
        # the cushion rounds off towards its rim: darker rim texels, a few dropping two tones
        tone = max(1, tone - (2 if (_f(p[0]) + _f(p[2]) + salt) % 3 == 0 else 1))
    return hexc(MOSS[tone])


_FRINGE = (2, 0, 1, 3, 1, 0, 2, 1, 3, 0, 1, 2, 0)


def _moss_side(p, n, lo, hi, salt, plane=False):
    x, y, z = p
    u = _f(z) if n[0] else _f(x)
    row = _f(hi[1] - y)            # 0 = top row
    up = _f(y - lo[1])             # 0 = bottom row
    hang = _FRINGE[(u + salt) % len(_FRINGE)]
    if plane:  # hanging strands: ragged bottom with gaps between the strands
        if up < 3 - hang or (hang == 0 and up < 4 and (u + salt) % 2):
            return None
        if up <= 3 - hang:
            return hexc(MOSS[1])  # strand tips
        return hexc(MOSS[4] if row == 0 else MOSS[3] if (u + row) % 3 else MOSS[2])
    if row == 0:
        return hexc(MOSS[3] if (u + salt) % 3 else MOSS[2])  # rounded lip, no hard lit line
    if up == 0:
        return hexc(MOSS[0] if hang >= 2 else MOSS[1])
    if up == 1 and hang == 3:
        return hexc(MOSS[1])  # a longer strand reaching down
    # vertical hanging strands: lit strand columns between darker gaps
    col = (u + salt) % 3
    if col == 0:
        return hexc(MOSS[2] if (row + u) % 4 else MOSS[1])
    return hexc(MOSS[4] if col == 1 and row <= 1 else MOSS[3] if col == 1 else MOSS[2])


def _moss(p, n, lo, hi, salt):
    if n[1] > 0:
        edge = min(p[0] - lo[0], hi[0] - p[0], p[2] - lo[2], hi[2] - p[2]) < 1
        return _moss_top(p, salt, edge)
    if n[1] < 0:
        return hexc(MOSS[0])
    return _moss_side(p, n, lo, hi, salt)


# fern frond 5 x 6 (row 0 = top): L lit leaflet, l leaflet, s stem
_FERN = ("..L..", ".LLL.", "LLsLL", ".lsl.", "llsll", "..s..")
# small fern 3 x 4
_FERN_S = (".L.", "LsL", "lsl", ".s.")
# small leaf tuft 3 x 3
_TUFT = (".L.", "LlL", "l.l")


def _fern(p, n, lo, hi):
    col = _f(p[2] - lo[2]) if n[0] else _f(p[0] - lo[0])
    row = _f(hi[1] - p[1])
    ch = _FERN[min(row, 5)][min(col, 4)]
    return None if ch == "." else hexc({"L": LEAF[3], "l": LEAF[2], "s": LEAF[0]}[ch])


def _fern_s(p, n, lo, hi):
    col = _f(p[2] - lo[2]) if n[0] else _f(p[0] - lo[0])
    row = _f(hi[1] - p[1])
    ch = _FERN_S[min(row, 3)][min(col, 2)]
    return None if ch == "." else hexc({"L": LEAF[3], "l": LEAF[2], "s": LEAF[1]}[ch])


def _tuft(p, n, lo, hi):
    col = _f(p[2] - lo[2]) if n[0] else _f(p[0] - lo[0])
    row = _f(hi[1] - p[1])
    ch = _TUFT[min(row, 2)][min(col, 2)]
    return None if ch == "." else hexc(LEAF[3] if ch == "L" else LEAF[1])


def _antler(p, n, lo, hi, kind):
    """Weathered grey-brown antler wood: lighter on top, grain lines on the sides, moss on the palm."""
    x, y, z = p
    if kind == "burr":  # rough knobbly ring where the antler grows from the skull, moss in it
        if n[1] > 0:
            return hexc(MOSS[3] if (_f(x) + _f(z)) % 2 else MOSS[4])
        return hexc(ANTLER[1] if (_f(y) + _f(z) + _f(x)) % 2 else ANTLER[2])
    if n[1] < 0:
        return hexc(ANTLER[2] if kind in ("beam", "tine") else ANTLER[3] if kind == "palm" and _f(x + z) % 4 else ANTLER[2])
    if kind == "tip":  # short rounded tine: lit cap, mid sides
        if n[1] > 0:
            return hexc(ANTLER[5])
        return hexc(ANTLER[4] if (n[0] > 0 or n[2] < 0) and _f(hi[1] - y) == 0 else ANTLER[3])
    if kind in ("beam", "tine", "brow"):
        if n[1] > 0:
            return hexc(ANTLER[4])
        along = _f(x) if kind == "beam" else _f(z)
        return hexc(ANTLER[2] if along % 3 == 0 else ANTLER[3])
    # palm: weathered grey-brown wood with darker grooves fanning up and back; moss only in the cup
    inner_step = lo[0] < 10
    if n[1] > 0:
        if inner_step:  # floor of the cup
            d, _ = cell_spots((x, 0.0, z), 2.0, salt=7)
            return hexc(MOSS[4] if d < 0.35 else MOSS[3] if d < 0.7 else MOSS[2])
        return hexc(ANTLER[5])  # lit upper rim
    if n[0]:
        row = _f(hi[1] - y)
        if row == 0:
            return hexc(ANTLER[5] if n[0] > 0 else ANTLER[4])
        groove = _f(y + (z + 27) * 0.6) % 3 == 0
        if groove:
            return hexc(ANTLER[2])
        return hexc(ANTLER[4] if n[0] > 0 else ANTLER[3])
    return hexc(ANTLER[3] if _f(y) % 3 else ANTLER[2])


def _root(p, n, lo, hi, palette=ROOT):
    if n[1] > 0:
        return hexc(palette[3])
    if n[1] < 0:
        return hexc(palette[0])
    up = _f(p[1] - lo[1])
    if hi[1] - lo[1] <= 1:
        return hexc(palette[2] if n[2] else palette[1])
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


def _hoof(p, n, lo, hi):
    if n[1] > 0:
        return hexc(HOOF[2])
    if n[1] < 0:
        return hexc(HOOF[0])
    return hexc(HOOF[2] if n[2] < 0 and (_f(p[0]) % 2) else HOOF[1])


def _bark(bone, kind, p, n, lo, hi, salt):
    """Generic bark: ridges vertical on legs/body/neck, along the head (Z) on the face and jaw."""
    x, y, z = p
    face = "up" if n[1] > 0 else "down" if n[1] < 0 else "ns" if n[2] else "ew"
    along_z = kind in ("skull", "jowl", "muzzle", "nose", "ridge", "jaw", "brow", "tail")
    if face in ("ns", "ew"):
        if along_z and face == "ew":
            u, v = _f(y), _f(-z)
        elif face == "ew":
            u, v = (_f(z) if n[0] > 0 else 40 - _f(z)), _f(y)
        else:
            u, v = (_f(x) if n[2] < 0 else 40 - _f(x)), _f(y)
    else:
        u, v = _f(x), _f(-z)
    if face != "down" and kind not in ("knob", "hock"):
        lich = _lichen(u, v, salt)
        if lich is not None and not (kind == "chest" and n[2] < 0):
            return lich
    tone = _bark_tone(u, v, salt)
    if face == "down":
        tone = max(0, min(tone, 2) - 1)
    elif face == "up":
        tone = min(4, tone)
    else:
        row, up = _f(hi[1] - y), _f(y - lo[1])
        big = kind in ("chest", "loin", "rump", "neck")
        if row == 0 and not big:
            tone = min(5, max(tone, 3) + 1)  # edge catching the light
        if up == 0:
            tone = max(0, tone - 1)          # contact shadow at the bottom edge
        if big and y < lo[1] + 3:
            tone = max(0, tone - 1)          # the belly side turns away from the light
        if kind in ("chest", "loin", "neck") and hi[1] - 2 <= y:
            tone = max(0, tone - 2)          # shadow under the moss mane
        if kind == "rump" and y < 14 and z > 11:
            tone = max(0, tone - 1)
        if kind == "leg" and up <= 1 and lo[1] <= 1.01:
            tone = max(0, tone - 1)          # shin into the foot's shadow
        if kind == "leg" and lo[1] >= 7.99 and _f(hi[1] - y) >= 10:
            tone = max(0, tone - 1)          # elbow / stifle under the body
    return hexc(BARK[tone])


def _head_face(kind, p, n, lo, hi):
    """Exact feature texels of the face: eyes, sockets, brow shadow, nostrils, mouth, teeth."""
    x, y, z = p
    ax = abs(x)
    if kind == "skull":
        if n[2] < 0 and 17 <= y < 19:   # strip between the face and the brow seen from the front
            if ax >= 4:
                return (hexc(EYE[2] if y >= 18 else EYE[1]), True)  # outer corner of the eye
            if ax >= 2.5:
                return hexc(BARK[0])  # socket
            return hexc(BARK[2] if y >= 18 else BARK[1])  # bridge of the nose
        if n[0] and 16 <= y < 19 and z < -24:   # deep-set eye on the side under the brow
            if 17 <= y < 19 and z < -25:
                hi_px = y >= 18 and z < -26
                return (hexc(EYE[2] if hi_px else EYE[1] if y >= 18 else EYE[0]), True)
            return hexc(BARK[0])  # socket rim
        if n[2] < 0 and y >= 21:
            return hexc(BARK[1])      # behind the brow
    if kind == "brow":
        if n[1] < 0:
            return hexc(BARK[0])      # the brow's shadow over the eyes
        if n[2] < 0 or n[0]:
            return hexc(BARK[5] if y >= 20 and _f(x + z) % 3 else BARK[4] if y >= 20 else BARK[2])
    if kind == "ridge" and n[1] > 0:
        return hexc(BARK[4] if _f(z) % 3 else BARK[3])
    if kind == "nose":
        if n[2] < 0:
            if y >= 16.5:
                return hexc(BARK[4] if _f(x) % 3 else BARK[5])
            if 14.5 <= y < 16.5 and 1.5 <= ax < 2.5:
                return hexc(BARK[0])  # nostril slit
            if 14.5 <= y < 15.5 and 2.5 <= ax < 3.5:
                return hexc(BARK[1])  # flare of the nostril
            if y < 13.5:
                return hexc(BARK[1])
            return hexc(BARK[3])
        if n[1] < 0:
            return hexc(MOUTH)
    if kind == "muzzle":
        if n[1] < 0:  # roof of the mouth, teeth on the rim
            return hexc(TOOTH if (ax >= 3 and _f(z) % 2) else MOUTH)
        if n[0] and y < 13:
            return hexc(MOUTH if _f(z) % 3 else TOOTH)  # mouth line along the side
    if kind == "jaw":
        if n[1] > 0:  # inside of the lower jaw
            if ax >= 2.5 and _f(z) % 2:
                return hexc(TOOTH)
            return hexc(TONGUE if ax < 1.5 and z > -33 else MOUTH)
        if n[2] < 0:
            return hexc(BARK[3] if y >= 11 else BARK[1])
        if n[0] and y >= 11 and z < -27:
            return hexc(BARK[1] if _f(z) % 4 == 0 else BARK[3])
    if kind == "jowl" and n[1] < 0:
        return hexc(BARK[0])
    return None


_SIDE_CRACK = {17: -4, 16: -4, 15: -3, 14: -3}


def _breast(p, n, lo, hi):
    """Two bark breast plates; the inner edges are split by a jagged glowing sap crack."""
    if n[2] >= 0 and not n[0]:
        return None
    x, y, z = p
    inner = 1.0 if x > 0 else -1.0
    edge = abs(x - inner)  # texel distance from the crack edge
    row = _f(hi[1] - y)
    if n[0] and n[0] * x < 0:  # inner side faces line the crack: glowing sap seeping
        return (hexc(SAP[1] if (row % 3) else SAP[0]), True)
    if n[2] < 0:
        jag = (0, 1, 1, 0, 0, 1, 2, 1, 0)[row % 9]
        if edge < 1 + jag * (1 if x > 0 else 0) and row not in (0, 8):
            return (hexc(SAP[0] if edge >= 1 else SAP[1]), True)
        if row == 0:
            return hexc(BARK[5] if _f(x) % 2 else BARK[4])
        if row == 8:
            return hexc(BARK[1])
        return None  # bark from the generic painter
    return None


def _paint(bone: str, kind: str, cube: dict, p, n):
    lo, hi = _box_of(cube)
    salt = _salt(bone, kind, tuple(cube["origin"]))
    if kind == "mane":
        return _moss(p, n, lo, hi, salt)
    if kind == "cushion":  # moss cushion across a step line: rounded rim, dark underside
        if n[1] > 0:
            edge = min(p[0] - lo[0], hi[0] - p[0], p[2] - lo[2], hi[2] - p[2]) < 1
            return _moss_top(p, salt + 5, edge)
        if n[1] < 0:
            return hexc(MOSS[0])
        u = _f(p[2]) if n[0] else _f(p[0])
        row = _f(hi[1] - p[1])
        if row == 0:
            return hexc(MOSS[3] if (u + salt) % 2 else MOSS[2])
        return hexc(MOSS[1] if (u + salt) % 3 == 0 else MOSS[2])
    if kind == "clump":  # small irregular moss cushions that break up the stepped mane
        if n[1] > 0:
            return hexc(MOSS[5] if (_f(p[0]) + _f(p[2])) % 3 == 0 else MOSS[4])
        return hexc(MOSS[3] if n[1] == 0 else MOSS[1])
    if kind in ("fringe", "strand"):
        return _moss_side(p, n, lo, hi, salt, plane=True)
    if kind == "fern":
        return _fern(p, n, lo, hi)
    if kind == "fernS":
        return _fern_s(p, n, lo, hi)
    if kind == "leafx":
        return _tuft(p, n, lo, hi)
    if kind == "spore":
        return (hexc(SPORE[1] if n[1] > 0 else SPORE[0]), True)
    if kind == "heart":
        if n[2] < 0:
            core = 8 <= p[1] < 11
            return (hexc(SAP[2] if core and abs(p[0]) < 0.6 else SAP[1] if core else SAP[0]), True)
        return (hexc(SAP[0]), True)
    if kind in ("burr", "beam", "tine", "tip", "palm", "cap") or (kind == "brow" and bone.startswith("antler")):
        return _antler(p, n, lo, hi, kind)
    if kind == "tusk":
        return hexc(TUSK[2] if n[1] > 0 or p[1] >= hi[1] - 1 else TUSK[1] if n[0] >= 0 else TUSK[0])
    if kind == "rootlet":
        return _root(p, n, lo, hi)
    if kind == "toe":
        return _toe(p, n, lo, hi)
    if kind == "hoof":
        return _hoof(p, n, lo, hi)
    if kind == "tuft":  # mossy root tuft at the tail tip
        if n[1] < 0:
            return hexc(MOSS[0])
        return _moss_side(p, n, lo, hi, salt) if not n[1] else _moss_top(p, salt)
    if kind == "breast":
        out = _breast(p, n, lo, hi)
        if out is not None:
            return out
    if kind == "chest" and n[2] < 0 and abs(p[0]) < 1:  # chest wall seen through the crack
        return (hexc(SAP[0]), True)
    if kind == "chest" and n[0]:  # a sap-filled split in the bark behind each shoulder
        crack = _SIDE_CRACK.get(_f(p[1]))
        if crack is not None:
            dz = _f(p[2]) - crack
            if dz == 0:
                return (hexc(SAP_DIM), True)
            if dz == 1:
                return hexc(BARK[1])
    if kind in ("rumpcap",) and n[1] > 0:
        return _moss_top(p, salt)
    if kind in ("rump", "loin") and n[1] > 0:
        return _moss_top(p, salt)
    if kind in ("leg",) and n[1] > 0:
        return hexc(MOSS[2])  # moss in the shoulder / hip crease
    if kind in ("chest", "brisket", "dewlap", "rump", "loin", "neck") and n[1] < 0:
        return hexc(BARK[1] if _f(p[0]) % 4 else BARK[0])
    if kind == "foot":
        if n[1] > 0:
            return hexc(ROOT[3] if (_f(p[0]) + _f(p[2])) % 3 else ROOT[2])
        if n[1] < 0:
            return hexc(ROOT[0])
        return hexc(ROOT[2] if _f(p[1]) == 1 else ROOT[1])
    if kind in ("skull", "brow", "muzzle", "nose", "jaw", "ridge", "jowl"):
        feat = _head_face(kind, p, n, lo, hi)
        if feat == "moss":
            return _moss_top(p, salt)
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
def _sway(clips_bones: dict, period: float, steps: int, amp: float = 1.0) -> None:
    """Moss, ferns, antler moss and leaf tufts lag and stir."""
    for s, sg in (("left", 1), ("right", -1)):
        clips_bones[f"moss_drape_{s}"] = {"rotation": cycle(period, steps, lambda ph, sg=sg: [0, 0, sg * 2.5 * amp * wave(ph, 0.15)])}
        clips_bones[f"moss_drape_neck_{s}"] = {"rotation": cycle(period, steps, lambda ph, sg=sg: [0, 0, sg * 3 * amp * wave(ph, 0.3)])}
        clips_bones[f"fern_{s}"] = {"rotation": cycle(period, steps, lambda ph, sg=sg: [4 * amp * wave(ph, 0.4), 0, sg * 5 * amp * wave(ph, 0.1)])}
        clips_bones[f"antler_moss_{s}"] = {"rotation": cycle(period, steps, lambda ph, sg=sg: [6 * amp * wave(ph, 0.3), 0, sg * 3 * amp * wave(ph)])}
        clips_bones[f"leaf_cluster_{s}"] = {"rotation": cycle(period, steps, lambda ph, sg=sg: [5 * amp * wave(ph, 0.3), 0, sg * 5 * amp * wave(ph)])}
        clips_bones[f"leaf_top_{s}"] = {"rotation": cycle(period, steps, lambda ph, sg=sg: [5 * amp * wave(ph, 0.6), 0, sg * 5 * amp * wave(ph, 0.2)])}


def clips() -> dict:
    # idle: slow deep breathing, the heavy head sways and lowers to graze, moss and leaves stir
    idle = {"body": {"scale": cycle(4.0, 8, lambda ph: [1 + 0.012 * wave(ph), 1 + 0.018 * wave(ph), 1])},
            "neck": {"rotation": cycle(8.0, 12, lambda ph: [3 * wave(ph, 0.1), 6 * wave(ph), 0])},
            "head": {"rotation": cycle(8.0, 12, lambda ph: [3 * wave(2 * ph), 5 * wave(ph, 0.2), 2 * wave(ph, 0.4)])},
            "jaw": {"rotation": cycle(4.0, 8, lambda ph: [2 + 2 * wave(ph, 0.1), 0, 0])},
            "heart": {"scale": cycle(2.0, 8, lambda ph: [1 + 0.12 * max(0.0, wave(ph)), 1 + 0.08 * max(0.0, wave(ph)), 1])},
            "spores_back": {"scale": cycle(2.0, 6, lambda ph: [1 + 0.15 * wave(ph)] * 3)},
            "tail": {"rotation": cycle(4.0, 8, lambda ph: [3 * wave(ph), 8 * wave(ph, 0.2), 0])},
            "tail_tip": {"rotation": cycle(4.0, 8, lambda ph: [4 * wave(ph, 0.2), 12 * wave(ph, 0.4), 0])},
            "belly_roots": {"rotation": cycle(4.0, 8, lambda ph: [4 * wave(ph), 0, 3 * wave(ph, 0.3)])},
            "moss_beard": {"rotation": cycle(4.0, 8, lambda ph: [5 * wave(ph, 0.3), 0, 2 * wave(ph)])},
            "fern_mid": {"rotation": cycle(4.0, 8, lambda ph: [3 * wave(ph), 0, 4 * wave(ph, 0.25)])}}
    _sway(idle, 4.0, 8)

    # walk: slow, heavy lateral-sequence gait; the trunk rolls over the supporting legs, the hips
    # counter-roll, the low head nods with each step, moss and leaves lag behind
    wp = 2.2
    walk = natural_quad(wp, swing=16, knee=28, roll=2.8, bob=0.9, head_counter=3)
    walk["neck"] = {"rotation": cycle(wp, 12, lambda ph: [2 + 3 * wave(2 * ph, 0.1), 5 * wave(ph, 0.1), 0])}
    walk["head"] = {"rotation": cycle(wp, 12, lambda ph: [2.5 * wave(2 * ph, 0.25), 3 * wave(ph, 0.2), 2.5 * wave(ph)])}
    walk["hips"] = {"rotation": cycle(wp, 12, lambda ph: [0, -2 * wave(ph), -3 * wave(ph, 0.375)])}
    walk["tail"] = {"rotation": cycle(wp, 12, lambda ph: [3 * wave(2 * ph), 10 * wave(ph, 0.3), 0])}
    walk["tail_tip"] = {"rotation": cycle(wp, 12, lambda ph: [4 * wave(2 * ph, 0.2), 14 * wave(ph, 0.45), 0])}
    walk["belly_roots"] = {"rotation": cycle(wp, 12, lambda ph: [7 * wave(2 * ph, 0.2), 0, 4 * wave(ph, 0.3)])}
    walk["moss_beard"] = {"rotation": cycle(wp, 12, lambda ph: [7 * wave(2 * ph, 0.3), 0, 4 * wave(ph)])}
    walk["jaw"] = {"rotation": cycle(wp, 12, lambda ph: [2 + 2 * wave(2 * ph, 0.4), 0, 0])}
    _sway(walk, wp, 12, amp=1.3)

    # attack: gore - the head drops and cocks to one side, then the antlers sweep across and up
    # through the target; the forequarters lunge and the front legs brace
    attack = {"neck": {"rotation": kf({0: [0, 0, 0], 0.28: [12, -14, 0], 0.46: [-12, 16, 0], 0.62: [-5, 8, 0], 0.8: [0, 0, 0]})},
              "head": {"rotation": kf({0: [0, 0, 0], 0.28: [16, -12, 10], 0.46: [-22, 18, -14], 0.62: [-8, 8, -5], 0.8: [0, 0, 0]})},
              "jaw": {"rotation": kf({0: [0, 0, 0], 0.28: [6, 0, 0], 0.46: [18, 0, 0], 0.62: [8, 0, 0], 0.8: [0, 0, 0]})},
              "body": {"position": kf({0: [0, 0, 0], 0.28: [0, -0.8, 1.5], 0.46: [0, 0.4, -3], 0.8: [0, 0, 0]}),
                       "rotation": kf({0: [0, 0, 0], 0.28: [3, 3, 0], 0.46: [-3, -4, 0], 0.8: [0, 0, 0]})}}
    for s in ("left", "right"):
        attack[f"leg_front_{s}"] = {"rotation": kf({0: [0, 0, 0], 0.28: [-6, 0, 0], 0.46: [8, 0, 0], 0.8: [0, 0, 0]})}
        attack[f"leg_front_{s}_lower"] = {"rotation": kf({0: [0, 0, 0], 0.28: [6, 0, 0], 0.46: [-4, 0, 0], 0.8: [0, 0, 0]})}
        attack[f"leg_back_{s}"] = {"rotation": kf({0: [0, 0, 0], 0.28: [-4, 0, 0], 0.46: [6, 0, 0], 0.8: [0, 0, 0]})}

    # root wave: rears up on the hind legs, lifts both forefeet and stamps them into the ground
    def rear(angle, lift):
        """Body rotation + lift that keeps the hind feet planted while the forehand rises."""
        return [angle, 0, 0], [0, lift, 0]
    r1, p1 = rear(-17, 2.4)
    r2, p2 = rear(-19, 2.7)
    stomp = {"body": {"rotation": kf({0: [0, 0, 0], 0.55: r1, 0.75: r2, 0.9: [5, 0, 0], 1.1: [2, 0, 0], 1.4: [0, 0, 0]}),
                      "position": kf({0: [0, 0, 0], 0.55: p1, 0.75: p2, 0.9: [0, -0.6, 0], 1.1: [0, -0.2, 0], 1.4: [0, 0, 0]})},
             "neck": {"rotation": kf({0: [0, 0, 0], 0.55: [-6, 0, 0], 0.9: [10, 0, 0], 1.4: [0, 0, 0]})},
             "head": {"rotation": kf({0: [0, 0, 0], 0.55: [-8, 0, 0], 0.9: [10, 0, 0], 1.4: [0, 0, 0]})},
             "jaw": {"rotation": kf({0: [0, 0, 0], 0.55: [10, 0, 0], 0.9: [24, 0, 0], 1.4: [0, 0, 0]})},
             "tail": {"rotation": kf({0: [0, 0, 0], 0.55: [-15, 0, 0], 0.9: [8, 0, 0], 1.4: [0, 0, 0]})}}
    for s in ("left", "right"):
        stomp[f"leg_front_{s}"] = {"rotation": kf({0: [0, 0, 0], 0.55: [-24, 0, 0], 0.75: [-28, 0, 0], 0.9: [-4, 0, 0], 1.4: [0, 0, 0]})}
        stomp[f"leg_front_{s}_lower"] = {"rotation": kf({0: [0, 0, 0], 0.55: [58, 0, 0], 0.75: [64, 0, 0], 0.9: [0, 0, 0], 1.4: [0, 0, 0]})}
        stomp[f"leg_back_{s}"] = {"rotation": kf({0: [0, 0, 0], 0.55: [17, 0, 0], 0.75: [19, 0, 0], 0.9: [-5, 0, 0], 1.4: [0, 0, 0]})}
        stomp[f"leg_back_{s}_lower"] = {"rotation": kf({0: [0, 0, 0], 0.55: [-4, 0, 0], 0.9: [3, 0, 0], 1.4: [0, 0, 0]})}
    _sway(stomp, 0.7, 6, amp=1.6)

    # rupture: rears up high on the hind legs, forelegs pawing, then slams the whole weight down
    r3, p3 = rear(-32, 3.6)
    r4, p4 = rear(-35, 4.0)
    rupture = {"body": {"rotation": kf({0: [0, 0, 0], 0.7: r3, 1.0: r4, 1.18: [6, 0, 0], 1.35: [3, 0, 0], 1.7: [0, 0, 0]}),
                        "position": kf({0: [0, 0, 0], 0.7: p3, 1.0: p4, 1.18: [0, -0.8, 0], 1.35: [0, -0.3, 0], 1.7: [0, 0, 0]})},
               "neck": {"rotation": kf({0: [0, 0, 0], 0.7: [12, 0, 0], 1.0: [8, 0, 0], 1.18: [10, 0, 0], 1.7: [0, 0, 0]})},
               "head": {"rotation": kf({0: [0, 0, 0], 0.7: [6, 0, 0], 1.0: [-10, 0, 0], 1.18: [6, 0, 0], 1.7: [0, 0, 0]})},
               "jaw": {"rotation": kf({0: [0, 0, 0], 0.7: [14, 0, 0], 1.0: [30, 0, 0], 1.18: [20, 0, 0], 1.7: [0, 0, 0]})},
               "tail": {"rotation": kf({0: [0, 0, 0], 0.7: [-25, 0, 0], 1.18: [10, 0, 0], 1.7: [0, 0, 0]})}}
    for s, sg in (("left", 1), ("right", -1)):
        rupture[f"leg_front_{s}"] = {"rotation": kf({0: [0, 0, 0], 0.7: [-10, 0, sg * -5], 0.85: [-32, 0, sg * -6],
                                                     1.0: [-16, 0, sg * -5], 1.18: [-6, 0, 0], 1.7: [0, 0, 0]})}
        rupture[f"leg_front_{s}_lower"] = {"rotation": kf({0: [0, 0, 0], 0.7: [55, 0, 0], 0.85: [30, 0, 0],
                                                           1.0: [50, 0, 0], 1.18: [0, 0, 0], 1.7: [0, 0, 0]})}
        rupture[f"leg_back_{s}"] = {"rotation": kf({0: [0, 0, 0], 0.7: [32, 0, 0], 1.0: [35, 0, 0], 1.18: [-6, 0, 0], 1.7: [0, 0, 0]})}
        rupture[f"leg_back_{s}_lower"] = {"rotation": kf({0: [0, 0, 0], 0.7: [-6, 0, 0], 1.18: [6, 0, 0], 1.7: [0, 0, 0]})}
    _sway(rupture, 0.85, 6, amp=1.8)

    # roar: crouches, then throws the head up with the jaw wide open and bellows, shaking the antlers
    roar = {"neck": {"rotation": kf({0: [0, 0, 0], 0.35: [8, 0, 0], 0.6: [-20, 0, 0], 0.8: [-22, 3, 0], 1.0: [-22, -3, 0],
                                     1.2: [-20, 2, 0], 1.5: [0, 0, 0]})},
            "head": {"rotation": kf({0: [0, 0, 0], 0.35: [10, 0, 0], 0.6: [-26, 0, 0], 0.8: [-28, 0, 3], 1.0: [-28, 0, -3],
                                     1.2: [-26, 0, 2], 1.5: [0, 0, 0]})},
            "jaw": {"rotation": kf({0: [0, 0, 0], 0.35: [4, 0, 0], 0.6: [40, 0, 0], 1.2: [42, 0, 0], 1.5: [0, 0, 0]})},
            "body": {"rotation": kf({0: [0, 0, 0], 0.35: [3, 0, 0], 0.6: [-5, 0, 0], 1.2: [-5, 0, 0], 1.5: [0, 0, 0]}),
                     "position": kf({0: [0, 0, 0], 0.35: [0, -1, 0], 0.6: [0, 0.6, 0.5], 1.2: [0, 0.6, 0.5], 1.5: [0, 0, 0]})},
            "spores_back": {"scale": kf({0: [1, 1, 1], 0.6: [1.6, 1.6, 1.6], 1.2: [1.5, 1.5, 1.5], 1.5: [1, 1, 1]})},
            "moss_beard": {"rotation": kf({0: [0, 0, 0], 0.6: [-25, 0, 0], 0.8: [-12, 0, 0], 1.0: [-26, 0, 0], 1.5: [0, 0, 0]})}}
    for s in ("left", "right"):
        roar[f"leg_front_{s}"] = {"rotation": kf({0: [0, 0, 0], 0.35: [-3, 0, 0], 0.6: [5, 0, 0], 1.2: [5, 0, 0], 1.5: [0, 0, 0]})}
        for leaf in (f"leaf_cluster_{s}", f"leaf_top_{s}", f"antler_moss_{s}"):
            roar[leaf] = {"rotation": kf({0: [0, 0, 0], 0.6: [10, 0, 0], 0.7: [-8, 0, 0], 0.8: [9, 0, 0], 0.9: [-7, 0, 0],
                                          1.0: [8, 0, 0], 1.1: [-6, 0, 0], 1.2: [5, 0, 0], 1.5: [0, 0, 0]})}

    # pulse: the heart flares, the chest swells, spores burst
    pulse = {"body": {"scale": kf({0: [1, 1, 1], 0.2: [1.04, 1.05, 1.03], 0.45: [0.99, 0.99, 1], 0.8: [1, 1, 1]})},
             "heart": {"scale": kf({0: [1, 1, 1], 0.2: [1.6, 1.3, 1.2], 0.45: [1.1, 1.05, 1.05], 0.8: [1, 1, 1]})},
             "spores_back": {"scale": kf({0: [1, 1, 1], 0.2: [1.9, 1.9, 1.9], 0.8: [1, 1, 1]})},
             "moss_mantle": {"scale": kf({0: [1, 1, 1], 0.2: [1.04, 1.06, 1.04], 0.8: [1, 1, 1]})},
             "head": {"rotation": kf({0: [0, 0, 0], 0.2: [-8, 0, 0], 0.8: [0, 0, 0]})}}

    hurt = clip(0.4, {"body": {"rotation": kf({0: [0, 0, 0], 0.1: [-3, 4, 0], 0.25: [1.5, -2, 0], 0.4: [0, 0, 0]})},
                      "neck": {"rotation": kf({0: [0, 0, 0], 0.1: [-8, -6, 0], 0.25: [3, 3, 0], 0.4: [0, 0, 0]})},
                      "jaw": {"rotation": kf({0: [0, 0, 0], 0.1: [22, 0, 0], 0.4: [0, 0, 0]})}})
    death = death_topple("root", lift=11, roll=90, length=1.4)
    death["bones"]["neck"] = {"rotation": kf({0: [0, 0, 0], 0.5: [-14, 0, 0], 1.0: [8, 0, 0], 1.4: [8, 0, 0]})}
    death["bones"]["jaw"] = {"rotation": kf({0: [0, 0, 0], 0.5: [30, 0, 0], 1.0: [18, 0, 0], 1.4: [18, 0, 0]})}
    for s, sg in (("left", 1), ("right", -1)):
        death["bones"][f"leg_front_{s}"] = {"rotation": kf({0: [0, 0, 0], 0.7: [-10, 0, 0], 1.4: [-14, 0, sg * 4]})}
        death["bones"][f"leg_back_{s}"] = {"rotation": kf({0: [0, 0, 0], 0.7: [10, 0, 0], 1.4: [14, 0, sg * 4]})}
    return {"idle": clip(8.0, idle, loop=True), "walk": clip(wp, walk, loop=True), "attack": clip(0.8, attack),
            "root_wave": clip(1.4, stomp), "rupture": clip(1.7, rupture), "root_cage": clip(1.5, roar),
            "roar": clip(1.5, roar), "pulse": clip(0.8, pulse), "hurt": hurt, "death": death}


SPEC = {
    "name": "Living Warden", "name_de": "Lebendiger Wächter", "faction": "Living", "boss": True,
    "summary": "Uralter Waldwächter wie ein riesiger Elch aus lebendem Holz: Moosmähne über dem Widerrist, Schaufelgeweih und ein leuchtendes Saftherz im Brustspalt. Wurzelwelle, Erdbruch, Wurzelkäfig und Herzpuls.",
    "abilities": ["Wurzelwelle (Stampfen)", "Erdbruch (Aufbäumen und Aufschlag)", "Wurzelkäfig (Brüllen)",
                  "Herz- und Wurzelpuls", "Ruft Wurzelgeister und lebende Schwärme"],
    "sounds": [], "triggers": ["root_wave", "rupture", "root_cage", "roar", "pulse"],
    "density": 1, "post_geo": post_geo, "bones": bones, "clips": clips, "scale": 2.0, "bounds": (5, 4),
    "materials": [("*", _warden_material)],
}
