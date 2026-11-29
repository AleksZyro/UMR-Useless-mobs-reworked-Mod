"""Living Warden (living_boss): a giant forest-guardian stag of living wood, moss and leafy antlers.

Stag rework 29.11.2026. The owner said the ravager-style version (square snout with nostrils and a
flat jaw plate) "looks like a pig". This version is a majestic elk built like the vanilla horse,
scaled up and kept in the chunky Mojang cuboid style (same hitbox 3.70 x 2.95, rendered at 2x):
- a long horse/elk body: a taller forequarter block (raised shoulder) and a slightly lower rump
  block; the body fills the hitbox, neck, head and antlers rise above it like a horse's head;
- a thick neck leaning forward 30 degrees with a moss mane along its back;
- a long, narrow deer face: 8 px skull -> 6 px muzzle -> 4 px nose tip with only a small dark
  nose (no nostril holes), a slim lower jaw under the muzzle with a moss beard, small glowing
  green eyes on the sides of the skull, ears sticking out sideways;
- slim horse-style legs (5 px) with painted cloven hooves and a moss fetlock ring, a short tail;
- the hero feature: two big symmetrical branching antlers (3 px burr, 2 px beam and tines: brow
  tine forward, middle tine, tall outer tine with a side tine), crowned by oak-leaf blocks and a
  flowering-azalea leaf block;
- moss block patches on the shoulders and the rump, a glowing sap heart in a crack of the chest.

Texture at vanilla texel size (1 texel per model pixel), painted like vanilla oak log / moss block /
oak leaves / flowering azalea: flat tones, fixed stripe patterns and small deliberate clusters, no
per-texel noise. Faces -Z, model left = +X.
"""
from __future__ import annotations

import math
import zlib

from surface import cell_spots, hexc, texels
from umr_mob import Bone, box, clip, cycle, death_topple, kf, mirror, to_geo_hd, wave

# ---------------------------------------------------------------- palette (dark -> light)
BARK = ["#24190d", "#3d2e1a", "#564229", "#715a39", "#9a7d51"]        # oak log side
WOOD = ["#5b4527", "#8a6b3d", "#ab8a55", "#c6a46c", "#dcbf85"]        # oak log top (rings)
MOSS = ["#20300c", "#324b17", "#466522", "#5c822c", "#7ca63b"]        # moss block
LEAF = ["#1d3610", "#2b5018", "#3a6a20", "#4c8829", "#61a234"]        # oak leaves
BLOOM = ["#8e3f86", "#c860b4", "#ef9fdc"]                             # flowering azalea
ANTLER = ["#3a2f23", "#56483a", "#73634f", "#928168", "#bba98b"]      # weathered pale wood
HOOF = ["#16110d", "#2a221c", "#41372e"]
NOSE = ["#120d09", "#2b221b"]
EAR_IN = ["#7a5a3a", "#a07a4e"]
EYE = ["#2fbf3a", "#8dff6a", "#eaffd2"]       # full-bright (glowmask)
SAP = ["#3a9a2c", "#8ff05a", "#e2ffb4"]       # full-bright (glowmask)
SPORE = "#b8ff7a"                             # full-bright (glowmask)

# rest pose of the neck chain (the clips are offsets from it)
NECK_REST, HEAD_REST, ANTLER_REST = 30, -20, -18

# cube kinds per bone (index-aligned with the bone's cubes; mirrored bones reuse the left list)
KINDS: dict[str, list[str]] = {}


def _bone(name, parent, pivot, *cubes, rotation=(0, 0, 0)) -> Bone:
    KINDS[name] = [k for k, _ in cubes]
    return Bone(name, parent, pivot, rotation=rotation, cubes=[c for _, c in cubes])


# ---------------------------------------------------------------- model
def bones() -> list[Bone]:
    core = [
        Bone("root", None, (0, 0, 0)),
        # horse/elk body: tall forequarters (the raised shoulder) and a lower rump
        _bone("body", "root", (0, 22, 0),
              ("chest", box(-7, 15, -16, 14, 14, 14)),
              ("rear", box(-7, 17, -2, 14, 11, 16))),
        _bone("heart", "body", (0, 20.5, -16.5), ("heart", box(-1, 19, -17, 2, 3, 1))),
        # moss block patches: a thick mantle over the shoulders, a flatter one over the rump
        _bone("moss_mantle", "body", (0, 29, -8),
              ("moss", box(-8, 27, -17, 16, 4, 13)),
              ("moss", box(-8, 26, 1, 16, 3, 10))),
        _bone("tail", "body", (0, 27, 14), ("tail", box(-2, 21, 13, 4, 6, 3)), rotation=(25, 0, 0)),
        # thick neck leaning forward, moss mane along its back
        _bone("neck", "body", (0, 24, -13),
              ("neck", box(-3.5, 22, -20, 7, 14, 12)),
              ("moss", box(-2, 25, -8, 4, 12, 2)),
              rotation=(NECK_REST, 0, 0)),
        # long narrow deer face: skull -> muzzle -> nose tip, eyes on the sides
        _bone("head", "neck", (0, 35, -14),
              ("skull", box(-4, 34, -19, 8, 7, 8)),
              ("muzzle", box(-3, 34, -27, 6, 5, 8)),
              ("nose", box(-2, 35, -29, 4, 4, 2)),
              rotation=(HEAD_REST, 0, 0)),
        _bone("jaw", "head", (0, 34, -18), ("jaw", box(-2, 32, -26, 4, 2, 8))),
        _bone("beard", "jaw", (0, 32, -22),
              ("beard", box(-2, 29, -24, 4, 3, 4)),
              ("beard", box(-1, 27, -23, 2, 2, 2))),
    ]
    left = [
        _bone("ear_left", "head", (4, 39, -12.5), ("ear", box(4, 38, -13, 4, 2, 1)), rotation=(0, 15, -15)),
        # the hero antler: burr, beam out, brow tine forward, middle tine, a tall main tine with a
        # forward tine, a side tine and a tip that curls outwards (a crown, symmetrical)
        _bone("antler_left", "head", (3.5, 41, -13.5),
              ("antler", box(2, 41, -15, 3, 3, 3)),
              ("antler", box(5, 42, -14, 7, 2, 2)),
              ("antler", box(3, 43, -19, 2, 2, 4)),
              ("antler", box(3, 45, -19, 2, 2, 2)),
              ("antler", box(8, 44, -14, 2, 8, 2)),
              ("antler", box(12, 42, -14, 2, 14, 2)),
              ("antler", box(12, 50, -18, 2, 2, 4)),
              ("antler", box(14, 47, -14, 3, 2, 2)),
              ("antler", box(14, 54, -14, 2, 2, 2)),
              rotation=(ANTLER_REST, 0, 0)),
        # an oak-leaf clump in the fork of the beam, flowering azalea leaves on the side tine
        _bone("leaf_left", "antler_left", (12, 45, -13),
              ("leaf", box(9, 44, -15, 4, 3, 4)),
              ("bloom", box(15, 49, -15, 3, 2, 4))),
        # slim horse legs with painted hooves
        _bone("leg_front_left", "body", (3.5, 17, -11.5), ("leg", box(1, 0, -14, 5, 18, 5))),
        _bone("leg_back_left", "body", (3.5, 18, 10.5), ("leg", box(1, 0, 8, 5, 19, 5))),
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
    return zlib.crc32("|".join(map(str, parts)).encode()) % 16


def _box_of(cube):
    (x0, y0, z0), (sx, sy, sz) = cube["origin"], cube["size"]
    return (x0, y0, z0), (x0 + sx, y0 + sy, z0 + sz)


# oak-log-like grain: a fixed stripe pattern across the grain (0 = dark furrow line), each stripe
# broken into dashes of 4-8 texels that step one tone up or down, like vanilla's oak log side
_STRIPES = (2, 2, 3, 2, 1, 2, 2, 3, 2, 0, 2, 3, 2, 2, 1, 2, 3, 2, 2, 0)
_DASH = (0, 0, 1, 0, -1, 0)


def _grain(across: int, along: int, salt: int) -> int:
    col = across + salt
    base = _STRIPES[col % len(_STRIPES)]
    length = 4 + (col * 7) % 5
    shift = _DASH[((along + col * 3) // length + col) % len(_DASH)]
    if base == 0:
        shift = min(shift, 0) + (1 if ((along + col) // length) % 3 == 2 else 0)  # furrows break up a little
    return max(0, min(4, base + shift))


def _rings(du: float, dv: float, hw: float, hh: float) -> int:
    """Log end (oak log top): square rings around the centre, outer ring = bark."""
    if min(hw - abs(du), hh - abs(dv)) < 1:
        return -1  # bark rim
    d = max(abs(du) / hw, abs(dv) / hh) * min(hw, hh)
    ring = int(d)
    return 1 if ring % 3 == 1 else 3 if ring % 3 == 0 else 2


def _bark_side(p, n, lo, hi, salt, along_axis):
    """Bark on a side face. along_axis: 1 = grain vertical (legs, neck), 2 = grain along Z."""
    x, y, z = p
    if along_axis == 1:
        across = _f(z) if n[0] else _f(x)
        along = _f(y)
    else:
        across = _f(y) if n[0] else _f(x)
        along = _f(z) if n[0] else _f(y)
    if n[0] < 0 or n[2] > 0:
        across = 40 - across  # the far side does not repeat the near side's stripes
    tone = _grain(across, along, salt)
    if _f(hi[1] - y) == 0:
        tone = min(4, tone + 1)    # top edge catches the light
    if _f(y - lo[1]) == 0:
        tone = max(0, tone - 1)    # contact shadow at the bottom edge
    return tone


def _moss_top(p, salt, glow_ok=True):
    d, cid = cell_spots((p[0], 0.0, p[2]), 3.0, salt=salt)
    if glow_ok and d < 0.12 and cid % 9 == 0:
        return (hexc(SPORE), True)   # a few glowing spores in the moss
    return hexc(MOSS[4] if d < 0.22 else MOSS[3] if d < 0.6 else MOSS[2])


_DRIP = (2, 0, 1, 2, 2, 0, 1, 2, 0, 2, 1, 1, 2, 0, 2)


def _moss_side(p, n, lo, hi, salt):
    x, y, z = p
    u = _f(z) if n[0] else _f(x)
    row, up = _f(hi[1] - y), _f(y - lo[1])
    if row == 0:
        return hexc(MOSS[4] if (u + salt) % 4 else MOSS[3])
    drip = _DRIP[(u + salt) % len(_DRIP)]
    if up < drip:
        return hexc(MOSS[1])          # moss hanging over the edge, darker underneath
    d, _ = cell_spots((u * 1.0, y, salt * 1.0), 2.6, salt=salt)
    return hexc(MOSS[3] if d < 0.3 else MOSS[2] if d < 0.75 else MOSS[1])


def _moss(p, n, lo, hi, salt):
    if n[1] > 0:
        return _moss_top(p, salt)
    if n[1] < 0:
        return hexc(MOSS[0] if (_f(p[0]) + _f(p[2])) % 3 else MOSS[1])
    return _moss_side(p, n, lo, hi, salt)


def _hang(p, n, lo, hi, salt):
    """A hanging clump of moss (beard, tail): moss-block clusters, darker towards the ragged tip."""
    if n[1] < 0:
        return hexc(MOSS[0])
    if n[1] > 0:
        return hexc(MOSS[3])
    u = _f(p[2]) if n[0] else _f(p[0])
    up = _f(p[1] - lo[1])
    if up == 0:
        return hexc(MOSS[1] if (u + salt) % 3 else MOSS[0])   # ragged dark tip
    d, _ = cell_spots((u * 1.0, p[1], salt * 1.0), 2.4, salt=salt)
    tone = 3 if d < 0.3 else 2 if d < 0.75 else 1
    return hexc(MOSS[tone if up > 1 else min(tone, 2)])


# 6 x 6 oak-leaf tile (tones into LEAF); 0 = the dark gaps between the leaves
_LEAF_TILE = ("341230", "230343", "402312", "314203", "123041", "032314")


def _leaf(p, n, lo, hi, bloom=False):
    x, y, z = p
    if n[1]:
        a, b = _f(x), _f(z)
    elif n[0]:
        a, b = _f(z), _f(y)
    else:
        a, b = _f(x), _f(y)
    if bloom:   # flowering azalea: small pink blossoms (a light centre with two mid petals)
        if (a % 4, b % 4) == (1, 1):
            return hexc(BLOOM[2])
        if (a % 4, b % 4) in ((2, 1), (1, 2)):
            return hexc(BLOOM[1])
        if (a % 4, b % 4) == (2, 2):
            return hexc(BLOOM[0])
    tone = int(_LEAF_TILE[b % 6][a % 6])
    if n[1] < 0:
        tone = max(0, tone - 1)
    elif n[1] == 0 and _f(hi[1] - y) == 0:
        tone = min(4, tone + 1)
    return hexc(LEAF[tone])


def _antler(p, n, lo, hi, salt):
    """Weathered pale wood: flat mid tone, a dark grain line now and then along the piece,
    lit upper edge and tine caps, dark underside."""
    size = [hi[i] - lo[i] for i in range(3)]
    axis = max(range(3), key=lambda i: size[i])
    if n[1] > 0:
        return hexc(ANTLER[4])
    if n[1] < 0:
        return hexc(ANTLER[1])
    along = _f(p[axis])
    row = _f(hi[1] - p[1])
    if axis != 1:                     # horizontal piece: lit top row, shadowed bottom row
        if row == 0:
            return hexc(ANTLER[3])
        if row == size[1] - 1:
            return hexc(ANTLER[1])
        return hexc(ANTLER[1] if (along + salt) % 5 == 0 else ANTLER[2])
    if row == 0:
        return hexc(ANTLER[3])
    across = _f(p[0]) if n[2] else _f(p[2])
    return hexc(ANTLER[1] if (across + along // 3 + salt) % 4 == 0 else ANTLER[2])


def _leg(p, n, lo, hi, salt):
    """Bark leg with a dark cloven hoof and a ring of moss over the hoof (the fetlock)."""
    x, y, z = p
    up = _f(y - lo[1])
    if n[1] < 0:
        return hexc(HOOF[0])
    cx = (lo[0] + hi[0]) / 2
    if up < 2:                                   # hoof
        if n[2] < 0 and _f(x) == _f(cx):
            return hexc(HOOF[0])                 # the split between the two toes
        return hexc(HOOF[2] if up == 1 else HOOF[1])
    u = _f(z) if n[0] else _f(x)
    if up == 2:                                  # moss fetlock ring
        return hexc(MOSS[3] if (u + salt) % 3 else MOSS[2])
    if up == 3 and (u + salt) % 3 == 1:
        return hexc(MOSS[2])                     # a few tufts creeping up
    tone = _bark_side(p, n, lo, hi, salt, 1)
    if y >= hi[1] - 3:
        tone = max(0, tone - 1)                  # the leg disappears into the body's shadow
    return hexc(BARK[tone])


def _head(kind, p, n, lo, hi, salt):
    """Exact face texels: eyes on the sides, a small dark nose tip, the mouth line, ears."""
    x, y, z = p
    ax = abs(x)
    if kind == "skull" and n[0]:
        if 37 <= y < 39 and -17 <= z < -15:      # small glowing eye on the side of the head
            front, top = z < -16, y >= 38
            return (hexc(EYE[2] if front and top else EYE[1] if front or top else EYE[0]), True)
        if 39 <= y < 40 and -18 <= z < -14:
            return hexc(BARK[0])                 # brow shadow over the eye
        if 36 <= y < 37 and -17 <= z < -15:
            return hexc(BARK[1])                 # lower lid
    if kind == "nose":
        if n[2] < 0:
            if y >= 37 and -1 <= x < 1:
                # one small 2 x 2 dark nose tip with a single sheen pixel, no nostrils
                return hexc(NOSE[1] if (y >= 38 and x < 0) else NOSE[0])
            if y >= 38:
                return hexc(BARK[2])             # the bark rim round the nose
            return hexc(BARK[3] if y >= 36 else BARK[2])
        if n[1] > 0:
            return hexc(NOSE[0] if z < -28 and -1 <= x < 1 else BARK[3])
    if kind == "muzzle" and n[2] < 0:
        return hexc(BARK[3] if y >= 38 else BARK[2])   # rim round the nose tip
    if kind == "jaw":
        if n[1] > 0:
            return hexc(NOSE[0])
        if n[0] and y >= 33:
            return hexc(BARK[0])                 # mouth line along the side
        if n[2] < 0:
            return hexc(BARK[1] if y >= 33 else BARK[2])
    if kind == "ear":
        if n[2] < 0:                             # inner ear, darker towards the tip and rim
            if ax >= 7 or y < 38.5:
                return hexc(BARK[2])
            return hexc(EAR_IN[1] if ax < 6 else EAR_IN[0])
        if ax >= 7:
            return hexc(BARK[1])
    return None


def _paint(bone: str, kind: str, cube: dict, p, n):
    lo, hi = _box_of(cube)
    salt = _salt(bone, kind, tuple(cube["origin"]))
    if kind == "moss":
        return _moss(p, n, lo, hi, salt)
    if kind in ("beard", "tail"):
        return _hang(p, n, lo, hi, salt)
    if kind in ("leaf", "bloom"):
        return _leaf(p, n, lo, hi, bloom=kind == "bloom")
    if kind == "antler":
        return _antler(p, n, lo, hi, salt)
    if kind == "leg":
        return _leg(p, n, lo, hi, salt)
    if kind == "heart":
        if n[2] < 0:
            return (hexc(SAP[2] if 20 <= p[1] < 21 else SAP[1]), True)
        return (hexc(SAP[0]), True)
    if kind in ("skull", "muzzle", "nose", "jaw", "ear"):
        feat = _head(kind, p, n, lo, hi, salt)
        if feat is not None:
            return feat
    x, y, z = p
    fx, fy = _f(x), _f(y)
    if kind == "chest" and n[2] < 0:
        # a glowing crack runs from the sap heart down the breast and up under the moss
        crack = {17: 0, 18: -1, 22: 0, 23: 1, 24: 0}
        if fy in crack and fx == crack[fy]:
            return (hexc(SAP[1] if fy in (18, 22) else SAP[0]), True)
        if fy in crack and abs(fx - crack[fy]) == 1:
            return hexc(BARK[0])                 # dark lips of the crack
        if 19 <= fy < 22 and fx in (-2, 1):
            return hexc(BARK[0])
    if kind == "rear" and n[2] > 0:              # the rump shows the rings of a cut log
        t = _rings(x, y - 22.5, 7, 5.5)
        return hexc(BARK[1]) if t < 0 else hexc(WOOD[t])
    if n[1] < 0:                                 # undersides
        return hexc(BARK[0] if (fx + _f(z)) % 4 == 0 else BARK[1])
    if n[1] > 0:                                 # top faces not covered by moss
        tone = _grain(fx + 20, _f(z), salt)
        if kind == "skull":
            tone = min(4, tone + 1)              # the forehead catches the light
        return hexc(BARK[tone])
    along_axis = 1 if kind == "neck" else 2
    tone = _bark_side(p, n, lo, hi, salt, along_axis)
    if kind == "chest" and y >= 25:
        tone = max(0, tone - 1)                  # shadow under the moss mantle
    if kind == "rear" and y >= 24:
        tone = max(0, tone - 1)
    if kind in ("muzzle", "skull") and n[0] and _f(y - lo[1]) == 0:
        tone = max(0, tone - 1)                  # jaw line shadow
    return hexc(BARK[tone])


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
def _sway(out: dict, period: float, steps: int, amp: float = 1.0) -> None:
    """The antler leaves and the ears stir, the tail flicks."""
    for s, sg in (("left", 1), ("right", -1)):
        out[f"leaf_{s}"] = {"rotation": cycle(period, steps, lambda ph, sg=sg: [3 * amp * wave(ph, 0.3), 0, sg * 3 * amp * wave(ph)])}
        out[f"ear_{s}"] = {"rotation": cycle(period, steps, lambda ph, sg=sg: [0, sg * 6 * amp * wave(ph, 0.2), sg * -4 * amp * wave(ph, 0.45)])}
    out["tail"] = {"rotation": cycle(period, steps, lambda ph: [4 * amp * wave(ph, 0.1), 8 * amp * wave(ph), 0])}


def _legs(out: dict, front: dict, back: dict) -> None:
    for s in ("left", "right"):
        out[f"leg_front_{s}"] = {"rotation": kf(front)}
        out[f"leg_back_{s}"] = {"rotation": kf(back)}


def clips() -> dict:
    # idle: slow breathing, the head looks around, ears flick, the heart glows
    idle = {"body": {"scale": cycle(4.0, 8, lambda ph: [1 + 0.01 * wave(ph), 1 + 0.015 * wave(ph), 1])},
            "neck": {"rotation": cycle(8.0, 12, lambda ph: [2 * wave(ph, 0.1), 6 * wave(ph), 0])},
            "head": {"rotation": cycle(8.0, 12, lambda ph: [3 * wave(2 * ph), 5 * wave(ph, 0.2), 2 * wave(ph, 0.4)])},
            "jaw": {"rotation": cycle(4.0, 8, lambda ph: [1.5 + 1.5 * wave(2 * ph, 0.1), 0, 0])},
            "heart": {"scale": cycle(2.0, 8, lambda ph: [1 + 0.15 * max(0.0, wave(ph)), 1 + 0.1 * max(0.0, wave(ph)), 1])}}
    _sway(idle, 4.0, 8)

    # walk: the horse's four-beat walk (left hind, left fore, right hind, right fore), long
    # elegant strides; the neck nods with every step, the body rocks a little
    wp = 1.4
    phases = {"leg_back_left": 0.0, "leg_front_left": 0.25, "leg_back_right": 0.5, "leg_front_right": 0.75}
    walk = {name: {"rotation": cycle(wp, 8, lambda ph, off=off: [-18 * wave(ph, off), 0, 0])}
            for name, off in phases.items()}
    walk["body"] = {"position": cycle(wp, 8, lambda ph: [0, 0.5 * abs(wave(2 * ph, 0.1)), 0]),
                    "rotation": cycle(wp, 8, lambda ph: [1.2 * wave(2 * ph, 0.2), 0, 1.2 * wave(ph, 0.125)])}
    walk["neck"] = {"rotation": cycle(wp, 8, lambda ph: [4 * wave(2 * ph, 0.35), 2 * wave(ph), 0])}
    walk["head"] = {"rotation": cycle(wp, 8, lambda ph: [-3 * wave(2 * ph, 0.35), 0, 0])}
    _sway(walk, wp, 8, amp=1.2)

    # attack: lowers the head so the antlers point forward, lunges, then tosses the antlers up
    attack = {"neck": {"rotation": kf({0: [0, 0, 0], 0.28: [32, -4, 0], 0.46: [-12, 6, 0], 0.62: [-4, 2, 0], 0.8: [0, 0, 0]})},
              "head": {"rotation": kf({0: [0, 0, 0], 0.28: [30, 0, 4], 0.46: [-18, 0, -6], 0.62: [-6, 0, -2], 0.8: [0, 0, 0]})},
              "jaw": {"rotation": kf({0: [0, 0, 0], 0.28: [4, 0, 0], 0.46: [14, 0, 0], 0.8: [0, 0, 0]})},
              "body": {"position": kf({0: [0, 0, 0], 0.28: [0, -0.8, 1.5], 0.46: [0, 0.4, -3.5], 0.8: [0, 0, 0]}),
                       "rotation": kf({0: [0, 0, 0], 0.28: [4, 0, 0], 0.46: [-4, 0, 0], 0.8: [0, 0, 0]})}}
    _legs(attack, {0: [0, 0, 0], 0.28: [10, 0, 0], 0.46: [-14, 0, 0], 0.8: [0, 0, 0]},
          {0: [0, 0, 0], 0.28: [-6, 0, 0], 0.46: [8, 0, 0], 0.8: [0, 0, 0]})
    _sway(attack, 0.4, 6, amp=1.5)

    # root wave: rears up on the hind legs, forelegs folded, and stamps them into the ground
    stomp = {"body": {"rotation": kf({0: [0, 0, 0], 0.55: [-22, 0, 0], 0.75: [-24, 0, 0], 0.9: [4, 0, 0], 1.1: [1, 0, 0], 1.4: [0, 0, 0]}),
                      "position": kf({0: [0, 0, 0], 0.55: [0, 3.0, 0], 0.75: [0, 3.3, 0], 0.9: [0, -0.6, 0], 1.1: [0, -0.2, 0], 1.4: [0, 0, 0]})},
             "neck": {"rotation": kf({0: [0, 0, 0], 0.55: [-10, 0, 0], 0.9: [14, 0, 0], 1.4: [0, 0, 0]})},
             "head": {"rotation": kf({0: [0, 0, 0], 0.55: [-6, 0, 0], 0.9: [12, 0, 0], 1.4: [0, 0, 0]})},
             "jaw": {"rotation": kf({0: [0, 0, 0], 0.55: [10, 0, 0], 0.9: [18, 0, 0], 1.4: [0, 0, 0]})}}
    _legs(stomp, {0: [0, 0, 0], 0.55: [-40, 0, 0], 0.75: [-48, 0, 0], 0.9: [-4, 0, 0], 1.4: [0, 0, 0]},
          {0: [0, 0, 0], 0.55: [22, 0, 0], 0.75: [24, 0, 0], 0.9: [-4, 0, 0], 1.4: [0, 0, 0]})
    _sway(stomp, 0.7, 6, amp=1.6)

    # rupture: rears up high, forelegs pawing the air, then slams the whole weight down
    rupture = {"body": {"rotation": kf({0: [0, 0, 0], 0.7: [-34, 0, 0], 1.0: [-37, 0, 0], 1.18: [5, 0, 0], 1.35: [2, 0, 0], 1.7: [0, 0, 0]}),
                        "position": kf({0: [0, 0, 0], 0.7: [0, 4.6, 0], 1.0: [0, 5.0, 0], 1.18: [0, -0.8, 0], 1.35: [0, -0.3, 0], 1.7: [0, 0, 0]})},
               "neck": {"rotation": kf({0: [0, 0, 0], 0.7: [14, 0, 0], 1.0: [8, 0, 0], 1.18: [16, 0, 0], 1.7: [0, 0, 0]})},
               "head": {"rotation": kf({0: [0, 0, 0], 0.7: [6, 0, 0], 1.0: [-10, 0, 0], 1.18: [8, 0, 0], 1.7: [0, 0, 0]})},
               "jaw": {"rotation": kf({0: [0, 0, 0], 0.7: [12, 0, 0], 1.0: [22, 0, 0], 1.18: [14, 0, 0], 1.7: [0, 0, 0]})}}
    for s, sg in (("left", 1), ("right", -1)):
        lead = 0.0 if s == "left" else 0.08   # the forelegs paw one after the other
        rupture[f"leg_front_{s}"] = {"rotation": kf({0: [0, 0, 0], 0.7: [-44, 0, sg * -4], 0.85 + lead: [-62, 0, sg * -5],
                                                     1.0: [-44, 0, sg * -4], 1.18: [-6, 0, 0], 1.7: [0, 0, 0]})}
        rupture[f"leg_back_{s}"] = {"rotation": kf({0: [0, 0, 0], 0.7: [34, 0, 0], 1.0: [37, 0, 0], 1.18: [-5, 0, 0], 1.7: [0, 0, 0]})}
    _sway(rupture, 0.85, 6, amp=1.8)

    # roar: the stag's bellow - head thrown up and back, muzzle to the sky, jaw open, ears back
    roar = {"neck": {"rotation": kf({0: [0, 0, 0], 0.35: [8, 0, 0], 0.6: [-26, 0, 0], 0.8: [-28, 3, 0], 1.0: [-28, -3, 0],
                                     1.2: [-26, 2, 0], 1.5: [0, 0, 0]})},
            "head": {"rotation": kf({0: [0, 0, 0], 0.35: [8, 0, 0], 0.6: [-30, 0, 0], 0.8: [-32, 0, 3], 1.0: [-32, 0, -3],
                                     1.2: [-30, 0, 2], 1.5: [0, 0, 0]})},
            "jaw": {"rotation": kf({0: [0, 0, 0], 0.35: [2, 0, 0], 0.6: [30, 0, 0], 1.2: [32, 0, 0], 1.5: [0, 0, 0]})},
            "body": {"rotation": kf({0: [0, 0, 0], 0.35: [3, 0, 0], 0.6: [-4, 0, 0], 1.2: [-4, 0, 0], 1.5: [0, 0, 0]}),
                     "position": kf({0: [0, 0, 0], 0.35: [0, -1, 0], 0.6: [0, 0.6, 0.5], 1.2: [0, 0.6, 0.5], 1.5: [0, 0, 0]})}}
    for s, sg in (("left", 1), ("right", -1)):
        roar[f"leg_front_{s}"] = {"rotation": kf({0: [0, 0, 0], 0.35: [-3, 0, 0], 0.6: [5, 0, 0], 1.2: [5, 0, 0], 1.5: [0, 0, 0]})}
        roar[f"ear_{s}"] = {"rotation": kf({0: [0, 0, 0], 0.35: [0, sg * 10, 0], 0.6: [0, sg * 35, 10 * sg], 1.2: [0, sg * 35, 10 * sg], 1.5: [0, 0, 0]})}
        roar[f"leaf_{s}"] = {"rotation": kf({0: [0, 0, 0], 0.6: [10, 0, 0], 0.7: [-8, 0, 0], 0.8: [9, 0, 0], 0.9: [-7, 0, 0],
                                             1.0: [8, 0, 0], 1.1: [-6, 0, 0], 1.2: [5, 0, 0], 1.5: [0, 0, 0]})}

    # pulse: the heart flares, the chest swells, the moss lifts, the head rises
    pulse = {"body": {"scale": kf({0: [1, 1, 1], 0.2: [1.04, 1.05, 1.03], 0.45: [0.99, 0.99, 1], 0.8: [1, 1, 1]})},
             "heart": {"scale": kf({0: [1, 1, 1], 0.2: [1.6, 1.4, 1.4], 0.45: [1.1, 1.05, 1.05], 0.8: [1, 1, 1]})},
             "moss_mantle": {"scale": kf({0: [1, 1, 1], 0.2: [1.03, 1.06, 1.03], 0.8: [1, 1, 1]})},
             "head": {"rotation": kf({0: [0, 0, 0], 0.2: [-8, 0, 0], 0.8: [0, 0, 0]})}}
    for s in ("left", "right"):
        pulse[f"leaf_{s}"] = {"rotation": kf({0: [0, 0, 0], 0.2: [8, 0, 0], 0.4: [-5, 0, 0], 0.6: [3, 0, 0], 0.8: [0, 0, 0]})}

    hurt = clip(0.4, {"body": {"rotation": kf({0: [0, 0, 0], 0.1: [-3, 4, 0], 0.25: [1.5, -2, 0], 0.4: [0, 0, 0]})},
                      "neck": {"rotation": kf({0: [0, 0, 0], 0.1: [-10, -6, 0], 0.25: [3, 3, 0], 0.4: [0, 0, 0]})},
                      "jaw": {"rotation": kf({0: [0, 0, 0], 0.1: [18, 0, 0], 0.4: [0, 0, 0]})}})
    death = death_topple("root", lift=8, roll=90, length=1.4)
    death["bones"]["neck"] = {"rotation": kf({0: [0, 0, 0], 0.5: [-16, 0, 0], 1.0: [22, 0, 0], 1.4: [22, 0, 0]})}
    death["bones"]["head"] = {"rotation": kf({0: [0, 0, 0], 0.5: [-10, 0, 0], 1.0: [14, 0, 0], 1.4: [14, 0, 0]})}
    death["bones"]["jaw"] = {"rotation": kf({0: [0, 0, 0], 0.5: [24, 0, 0], 1.0: [12, 0, 0], 1.4: [12, 0, 0]})}
    for s, sg in (("left", 1), ("right", -1)):
        death["bones"][f"leg_front_{s}"] = {"rotation": kf({0: [0, 0, 0], 0.7: [-10, 0, 0], 1.4: [-16, 0, sg * 4]})}
        death["bones"][f"leg_back_{s}"] = {"rotation": kf({0: [0, 0, 0], 0.7: [10, 0, 0], 1.4: [16, 0, sg * 4]})}
    return {"idle": clip(8.0, idle, loop=True), "walk": clip(wp, walk, loop=True), "attack": clip(0.8, attack),
            "root_wave": clip(1.4, stomp), "rupture": clip(1.7, rupture), "root_cage": clip(1.5, roar),
            "roar": clip(1.5, roar), "pulse": clip(0.8, pulse), "hurt": hurt, "death": death}


SPEC = {
    "name": "Living Warden", "name_de": "Lebendiger Wächter", "faction": "Living", "boss": True,
    "summary": "Uralter Waldwächter in Gestalt eines riesigen Hirsches aus lebendem Eichenholz: Moos auf Schultern und Kruppe, ein gewaltiges verzweigtes Holzgeweih mit Laub und Azaleenblüten, leuchtende Augen und ein Saftherz im Riss der Brust. Wurzelwelle, Erdbruch, Wurzelkäfig und Herzpuls.",
    "abilities": ["Wurzelwelle (Aufbäumen und Stampfen)", "Erdbruch (Aufbäumen und Aufschlag)", "Wurzelkäfig (Röhren)",
                  "Herz- und Wurzelpuls", "Ruft Wurzelgeister und lebende Schwärme"],
    "sounds": [], "triggers": ["root_wave", "rupture", "root_cage", "roar", "pulse"],
    "density": 1, "post_geo": post_geo, "bones": bones, "clips": clips, "scale": 2.0, "bounds": (5, 4),
    "materials": [("*", _warden_material)],
}
