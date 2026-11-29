"""Living Warden (living_boss): a big forest beast of living wood and moss with antlers.

Vanilla-plus rework 29.11.2026 (owner: "Die Modelle sollten wie Minecraft aussehen"). Built like
the vanilla ravager, in its chunky Mojang style (same hitbox 3.70 x 2.95, rendered at 2x):
- a big body block (the forequarters, taller) with a slightly lower, narrower hind block, like a
  lying oak log: bark grain runs along the body, the cut ends show log rings;
- a chunky head block hanging in front of a short thick neck, a big square snout and a separate
  lower jaw plate under it (the ravager mouth), glowing green eyes beside the snout;
- four thick column legs on broad root feet (single bones like the ravager);
- a mossy back as two big moss blocks (high over the shoulders, lower over the hips) with a few
  hanging moss cubes along the flanks, a moss cap on the neck;
- two chunky branching wooden antlers (3 px beam, 3 px outer tine, 2 px inner tine) with two
  oak-leaf blocks each;
- a small glowing sap heart in the log rings of the chest (pulse clip).

Texture at vanilla texel size (1 texel per model pixel), painted like vanilla oak log / moss block /
oak leaves: flat tones, fixed stripe patterns and small deliberate clusters, no per-texel noise.
Faces -Z, model left = +X.
"""
from __future__ import annotations

import math
import zlib

from surface import cell_spots, hexc, texels
from umr_mob import Bone, box, clip, cycle, death_topple, kf, mirror, quad_walk, to_geo_hd, wave

# ---------------------------------------------------------------- palette (dark -> light)
BARK = ["#24190d", "#3d2e1a", "#564229", "#715a39", "#9a7d51"]        # oak log side
WOOD = ["#5b4527", "#8a6b3d", "#ab8a55", "#c6a46c", "#dcbf85"]        # oak log top (rings)
MOSS = ["#20300c", "#324b17", "#466522", "#5c822c", "#7ca63b"]        # moss block
LEAF = ["#1d3610", "#2b5018", "#3a6a20", "#4c8829", "#61a234"]        # oak leaves
ANTLER = ["#3a2f23", "#56483a", "#73634f", "#928168", "#bba98b"]      # weathered pale wood
ROOT = ["#2c2013", "#3d2d1b", "#544027", "#6b5434"]
MOUTH, TOOTH, TOOTH_DARK = "#1b100a", "#d2c49a", "#a3956c"
EYE = ["#2fbf3a", "#8dff6a", "#eaffd2"]       # full-bright (glowmask)
SAP = ["#3a9a2c", "#8ff05a", "#e2ffb4"]       # full-bright (glowmask)
SPORE = "#b8ff7a"                             # full-bright (glowmask)

# cube kinds per bone (index-aligned with the bone's cubes; mirrored bones reuse the left list)
KINDS: dict[str, list[str]] = {}


def _bone(name, parent, pivot, *cubes, rotation=(0, 0, 0)) -> Bone:
    KINDS[name] = [k for k, _ in cubes]
    return Bone(name, parent, pivot, rotation=rotation, cubes=[c for _, c in cubes])


# ---------------------------------------------------------------- model
def bones() -> list[Bone]:
    core = [
        Bone("root", None, (0, 0, 0)),
        # the body: a big forequarter block and a lower, narrower hind block (ravager build)
        _bone("body", "root", (0, 21, 0),
              ("chest", box(-10, 13, -16, 20, 14, 16)),
              ("rear", box(-9, 14, 0, 18, 11, 14))),
        _bone("heart", "body", (0, 16, -16), ("heart", box(-1, 14, -17, 2, 4, 1))),
        # mossy back: one big block over the shoulders, one lower block over the hips
        _bone("moss_mantle", "body", (0, 27, -8),
              ("moss", box(-11, 26, -17, 22, 5, 17)),
              ("moss", box(-10, 24, -1, 20, 3, 14))),
        # short thick neck with a moss cap
        _bone("neck", "body", (0, 24, -15), ("neck", box(-6, 18, -23, 12, 10, 8))),
        _bone("moss_neck", "neck", (0, 27, -19), ("moss", box(-7, 26, -22, 14, 3, 6))),
        # chunky head hanging in front of the neck, big square snout, ravager jaw plate
        _bone("head", "neck", (0, 22, -21),
              ("skull", box(-7, 11, -33, 14, 13, 12)),
              ("snout", box(-4, 14, -37, 8, 7, 4))),
        _bone("jaw", "head", (0, 11, -22), ("jaw", box(-6, 7, -35, 12, 4, 13))),
    ]
    left = [
        # hanging moss cubes along each flank, flush under the moss blocks
        _bone("moss_hang_left", "moss_mantle", (10, 26, -8),
              ("hang", box(9, 21, -15, 2, 5, 3)), ("hang", box(9, 22, -8, 2, 4, 2)),
              ("hang", box(8, 20, 4, 2, 4, 3))),
        # branching antler: base, outward beam, outer tine (3 px) and an inner tine (2 px)
        _bone("antler_left", "head", (5, 24, -26.5),
              ("antler", box(4, 23, -28, 3, 6, 3)),
              ("antler", box(7, 26, -28, 7, 3, 3)),
              ("antler", box(11, 29, -28, 3, 5, 3)),
              ("antler", box(8, 29, -27, 2, 3, 2)),
              rotation=(-10, 0, 0)),
        # two oak-leaf blocks growing from the antler
        _bone("leaf_left", "antler_left", (13, 28, -26.5),
              ("leaf", box(13, 27, -29, 3, 3, 5)),
              ("leaf", box(7, 31, -28, 4, 2, 4))),
        # thick column legs on broad root feet
        _bone("leg_front_left", "body", (7, 17, -10),
              ("leg", box(4, 1, -13, 7, 16, 7)), ("foot", box(3, 0, -14, 9, 2, 9))),
        _bone("leg_back_left", "body", (6, 17, 8),
              ("leg", box(3, 1, 5, 7, 16, 7)), ("foot", box(2, 0, 4, 9, 2, 9))),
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
    """Log end (oak log top): square rings around the centre (offsets of the texel centre),
    outer ring = bark."""
    if min(hw - abs(du), hh - abs(dv)) < 1:
        return -1  # bark rim
    d = max(abs(du) / hw, abs(dv) / hh) * min(hw, hh)
    ring = int(d)
    return 1 if ring % 3 == 1 else 3 if ring % 3 == 0 else 2


def _bark_side(kind, p, n, lo, hi, salt, along_axis):
    """Bark on a side face. along_axis: 1 = grain vertical (legs), 2 = grain along Z (body, head)."""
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
    row, up = _f(hi[1] - y), _f(y - lo[1])
    if row == 0:
        tone = min(4, tone + 1)    # top edge catches the light
    if up == 0:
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
    """A hanging clump of moss: moss-block clusters, darker towards the ragged tip."""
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


def _leaf(p, n, lo, hi):
    x, y, z = p
    if n[1]:
        a, b = _f(x), _f(z)
    elif n[0]:
        a, b = _f(z), _f(y)
    else:
        a, b = _f(x), _f(y)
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
    if axis != 1:                     # horizontal beam: lit top row, shadowed bottom row
        if row == 0:
            return hexc(ANTLER[3])
        if row == size[1] - 1:
            return hexc(ANTLER[1])
        return hexc(ANTLER[1] if (along + salt) % 5 == 0 else ANTLER[2])
    if row == 0:
        return hexc(ANTLER[3])
    across = _f(p[0]) if n[2] else _f(p[2])
    return hexc(ANTLER[1] if (across + along // 3 + salt) % 4 == 0 else ANTLER[2])


def _foot(p, n, lo, hi, salt):
    if n[1] > 0:
        return hexc(ROOT[3] if (_f(p[0]) + _f(p[2]) + salt) % 3 else ROOT[2])
    if n[1] < 0:
        return hexc(ROOT[0])
    u = _f(p[2]) if n[0] else _f(p[0])
    if _f(hi[1] - p[1]) == 0:
        return hexc(ROOT[3] if (u + salt) % 3 else ROOT[2])
    return hexc(ROOT[0] if (u + salt) % 4 == 0 else ROOT[1])   # root toes split by dark gaps


def _head(kind, p, n, lo, hi, salt):
    """Exact face texels: eyes, brow shadow, nostrils, mouth with teeth."""
    x, y, z = p
    ax = abs(x)
    if kind == "skull" and n[1] > 0:
        return _moss_top(p, salt, glow_ok=False)   # a moss cap between the antlers
    if kind == "skull" and n[2] < 0:
        if 20 <= y < 22 and 4 <= ax < 6:       # glowing eye beside the snout
            if y >= 21:
                return (hexc(EYE[2] if ax < 5 else EYE[1]), True)
            return (hexc(EYE[1] if ax < 5 else EYE[0]), True)
        if 22 <= y < 23 and 3 <= ax < 7:
            return hexc(BARK[0])                # brow shadow over the eye
        if 19 <= y < 20 and 4 <= ax < 6:
            return hexc(BARK[1])                # lower lid
        if 11 <= y < 14 and ax < 6:             # mouth between the snout and the jaw plate
            if y >= 13 and ax >= 1:
                return hexc(TOOTH if (_f(x) + 6) % 3 != 2 else TOOTH_DARK)
            return hexc(MOUTH)
    if kind == "skull" and n[0] and 20 <= y < 22 and z < -32:
        return (hexc(EYE[0]), True)             # eye glow wraps round the corner
    if kind == "skull" and n[0] and _f(hi[1] - y) == 0:
        return hexc(MOSS[2] if (_f(z) + salt) % 3 else MOSS[1])   # the moss cap's edge
    if kind == "snout":
        if n[2] < 0:
            if 17 <= y < 19 and 1 <= ax < 3:
                return hexc(BARK[0] if y < 18 else BARK[1])   # nostrils
            if y >= 20:
                return hexc(BARK[3])
            return hexc(BARK[1] if y < 15 else BARK[2] if (_f(x) + 4) % 3 else BARK[1])
        if n[1] < 0:
            return hexc(MOUTH)
    if kind == "jaw":
        if n[1] > 0:
            if z < -32:                          # lower teeth along the front rim
                return hexc(TOOTH if (_f(x) + 6) % 3 != 1 and ax >= 1 else MOUTH)
            return hexc(MOUTH)
        if n[2] < 0:
            return hexc(BARK[2] if y >= 10 else BARK[1])
    return None


def _paint(bone: str, kind: str, cube: dict, p, n):
    lo, hi = _box_of(cube)
    salt = _salt(bone, kind, tuple(cube["origin"]))
    if kind == "moss":
        return _moss(p, n, lo, hi, salt)
    if kind == "hang":
        return _hang(p, n, lo, hi, salt)
    if kind == "leaf":
        return _leaf(p, n, lo, hi)
    if kind == "antler":
        return _antler(p, n, lo, hi, salt)
    if kind == "foot":
        return _foot(p, n, lo, hi, salt)
    if kind == "heart":
        if n[2] < 0:
            return (hexc(SAP[2] if 15 <= p[1] < 17 else SAP[1]), True)
        return (hexc(SAP[0]), True)
    if kind in ("skull", "snout", "jaw"):
        feat = _head(kind, p, n, lo, hi, salt)
        if feat is not None:
            return feat
    x, y, z = p
    # log ends: chest front and the hind block's back show the rings of a cut log
    if kind == "chest" and n[2] < 0 and abs(x) < 2 and 13 <= y < 19:
        return (hexc(SAP[0]) if abs(x) >= 1 else hexc(SAP[1]), True)  # sap crack round the heart
    if kind == "rear" and n[2] > 0:
        t = _rings(x, y - 19.5, 9, 5.5)
        return hexc(BARK[1]) if t < 0 else hexc(WOOD[t])
    # undersides
    if n[1] < 0:
        return hexc(BARK[0] if (_f(x) + _f(z)) % 4 == 0 else BARK[1])
    # top faces (only where no moss covers them: head, jaw, neck sides of the moss cap)
    if n[1] > 0:
        tone = _grain(_f(x) + 20, _f(z), salt)
        return hexc(BARK[tone])
    along_axis = 1 if kind == "leg" else 2
    if kind in ("skull", "snout", "jaw") and n[2]:
        along_axis = 1  # the face: vertical grain
    if kind == "neck" and n[2]:
        along_axis = 1
    tone = _bark_side(kind, p, n, lo, hi, salt, along_axis)
    if kind == "chest" and y >= 25:
        tone = max(0, tone - 1)  # shadow under the moss block
    if kind == "rear" and y >= 23:
        tone = max(0, tone - 1)
    if kind == "leg" and y >= hi[1] - 3:
        tone = max(0, tone - 1)  # leg disappears into the body's shadow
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
    """The hanging moss and the antler leaves lag and stir."""
    for s, sg in (("left", 1), ("right", -1)):
        out[f"moss_hang_{s}"] = {"rotation": cycle(period, steps, lambda ph, sg=sg: [2 * amp * wave(ph, 0.2), 0, sg * 3 * amp * wave(ph, 0.15)])}
        out[f"leaf_{s}"] = {"rotation": cycle(period, steps, lambda ph, sg=sg: [4 * amp * wave(ph, 0.3), 0, sg * 4 * amp * wave(ph)])}


def clips() -> dict:
    # idle: slow breathing, the heavy head sways a little, the jaw works, the heart glows
    idle = {"body": {"scale": cycle(4.0, 8, lambda ph: [1 + 0.01 * wave(ph), 1 + 0.015 * wave(ph), 1])},
            "neck": {"rotation": cycle(8.0, 12, lambda ph: [2 * wave(ph, 0.1), 5 * wave(ph), 0])},
            "head": {"rotation": cycle(8.0, 12, lambda ph: [3 * wave(2 * ph), 4 * wave(ph, 0.2), 0])},
            "jaw": {"rotation": cycle(4.0, 8, lambda ph: [3 + 3 * wave(ph, 0.1), 0, 0])},
            "heart": {"scale": cycle(2.0, 8, lambda ph: [1 + 0.15 * max(0.0, wave(ph)), 1 + 0.1 * max(0.0, wave(ph)), 1])}}
    _sway(idle, 4.0, 8)

    # walk: the ravager's diagonal gait with heavy, stiff column legs; the head nods with each step
    wp = 1.6
    walk = quad_walk(wp, swing=16, lowers=False, body="body", bob=0.8)
    walk["body"]["rotation"] = cycle(wp, 8, lambda ph: [0, 0, 1.5 * wave(ph, 0.125)])
    walk["neck"] = {"rotation": cycle(wp, 8, lambda ph: [3 * wave(2 * ph, 0.1), 3 * wave(ph), 0])}
    walk["head"] = {"rotation": cycle(wp, 8, lambda ph: [3 * wave(2 * ph, 0.25), 0, 0])}
    walk["jaw"] = {"rotation": cycle(wp, 8, lambda ph: [3 + 2 * wave(2 * ph, 0.4), 0, 0])}
    _sway(walk, wp, 8, amp=1.3)

    # attack: like the ravager's bite-and-toss - the head drops, then sweeps the antlers up through the target
    attack = {"neck": {"rotation": kf({0: [0, 0, 0], 0.28: [14, -10, 0], 0.46: [-14, 12, 0], 0.62: [-5, 5, 0], 0.8: [0, 0, 0]})},
              "head": {"rotation": kf({0: [0, 0, 0], 0.28: [14, -8, 8], 0.46: [-20, 12, -10], 0.62: [-6, 5, -4], 0.8: [0, 0, 0]})},
              "jaw": {"rotation": kf({0: [0, 0, 0], 0.28: [10, 0, 0], 0.46: [28, 0, 0], 0.62: [8, 0, 0], 0.8: [0, 0, 0]})},
              "body": {"position": kf({0: [0, 0, 0], 0.28: [0, -0.8, 1.5], 0.46: [0, 0.4, -3], 0.8: [0, 0, 0]}),
                       "rotation": kf({0: [0, 0, 0], 0.28: [3, 2, 0], 0.46: [-3, -3, 0], 0.8: [0, 0, 0]})}}
    for s in ("left", "right"):
        attack[f"leg_front_{s}"] = {"rotation": kf({0: [0, 0, 0], 0.28: [-8, 0, 0], 0.46: [6, 0, 0], 0.8: [0, 0, 0]})}
        attack[f"leg_back_{s}"] = {"rotation": kf({0: [0, 0, 0], 0.28: [-4, 0, 0], 0.46: [5, 0, 0], 0.8: [0, 0, 0]})}
    _sway(attack, 0.4, 6, amp=1.5)

    # root wave: rears up on the hind legs, lifts both forefeet and stamps them into the ground
    stomp = {"body": {"rotation": kf({0: [0, 0, 0], 0.55: [-16, 0, 0], 0.75: [-18, 0, 0], 0.9: [4, 0, 0], 1.1: [1, 0, 0], 1.4: [0, 0, 0]}),
                      "position": kf({0: [0, 0, 0], 0.55: [0, 2.2, 0], 0.75: [0, 2.5, 0], 0.9: [0, -0.6, 0], 1.1: [0, -0.2, 0], 1.4: [0, 0, 0]})},
             "neck": {"rotation": kf({0: [0, 0, 0], 0.55: [-6, 0, 0], 0.9: [10, 0, 0], 1.4: [0, 0, 0]})},
             "head": {"rotation": kf({0: [0, 0, 0], 0.55: [-8, 0, 0], 0.9: [10, 0, 0], 1.4: [0, 0, 0]})},
             "jaw": {"rotation": kf({0: [0, 0, 0], 0.55: [12, 0, 0], 0.9: [26, 0, 0], 1.4: [0, 0, 0]})}}
    for s in ("left", "right"):
        stomp[f"leg_front_{s}"] = {"rotation": kf({0: [0, 0, 0], 0.55: [-34, 0, 0], 0.75: [-38, 0, 0], 0.9: [-4, 0, 0], 1.4: [0, 0, 0]})}
        stomp[f"leg_back_{s}"] = {"rotation": kf({0: [0, 0, 0], 0.55: [16, 0, 0], 0.75: [18, 0, 0], 0.9: [-4, 0, 0], 1.4: [0, 0, 0]})}
    _sway(stomp, 0.7, 6, amp=1.6)

    # rupture: rears up high, forelegs pawing, then slams the whole weight down
    rupture = {"body": {"rotation": kf({0: [0, 0, 0], 0.7: [-28, 0, 0], 1.0: [-31, 0, 0], 1.18: [5, 0, 0], 1.35: [2, 0, 0], 1.7: [0, 0, 0]}),
                        "position": kf({0: [0, 0, 0], 0.7: [0, 3.4, 0], 1.0: [0, 3.8, 0], 1.18: [0, -0.8, 0], 1.35: [0, -0.3, 0], 1.7: [0, 0, 0]})},
               "neck": {"rotation": kf({0: [0, 0, 0], 0.7: [12, 0, 0], 1.0: [8, 0, 0], 1.18: [10, 0, 0], 1.7: [0, 0, 0]})},
               "head": {"rotation": kf({0: [0, 0, 0], 0.7: [6, 0, 0], 1.0: [-10, 0, 0], 1.18: [6, 0, 0], 1.7: [0, 0, 0]})},
               "jaw": {"rotation": kf({0: [0, 0, 0], 0.7: [16, 0, 0], 1.0: [32, 0, 0], 1.18: [20, 0, 0], 1.7: [0, 0, 0]})}}
    for s, sg in (("left", 1), ("right", -1)):
        rupture[f"leg_front_{s}"] = {"rotation": kf({0: [0, 0, 0], 0.7: [-30, 0, sg * -4], 0.85: [-48, 0, sg * -5],
                                                     1.0: [-30, 0, sg * -4], 1.18: [-6, 0, 0], 1.7: [0, 0, 0]})}
        rupture[f"leg_back_{s}"] = {"rotation": kf({0: [0, 0, 0], 0.7: [28, 0, 0], 1.0: [31, 0, 0], 1.18: [-5, 0, 0], 1.7: [0, 0, 0]})}
    _sway(rupture, 0.85, 6, amp=1.8)

    # roar: the ravager roar - crouch, then throw the head up with the jaw wide open and shake it
    roar = {"neck": {"rotation": kf({0: [0, 0, 0], 0.35: [8, 0, 0], 0.6: [-18, 0, 0], 0.8: [-20, 4, 0], 1.0: [-20, -4, 0],
                                     1.2: [-18, 3, 0], 1.5: [0, 0, 0]})},
            "head": {"rotation": kf({0: [0, 0, 0], 0.35: [10, 0, 0], 0.6: [-22, 0, 0], 0.8: [-24, 0, 4], 1.0: [-24, 0, -4],
                                     1.2: [-22, 0, 3], 1.5: [0, 0, 0]})},
            "jaw": {"rotation": kf({0: [0, 0, 0], 0.35: [4, 0, 0], 0.6: [38, 0, 0], 1.2: [40, 0, 0], 1.5: [0, 0, 0]})},
            "body": {"rotation": kf({0: [0, 0, 0], 0.35: [3, 0, 0], 0.6: [-4, 0, 0], 1.2: [-4, 0, 0], 1.5: [0, 0, 0]}),
                     "position": kf({0: [0, 0, 0], 0.35: [0, -1, 0], 0.6: [0, 0.6, 0.5], 1.2: [0, 0.6, 0.5], 1.5: [0, 0, 0]})}}
    for s in ("left", "right"):
        roar[f"leg_front_{s}"] = {"rotation": kf({0: [0, 0, 0], 0.35: [-3, 0, 0], 0.6: [5, 0, 0], 1.2: [5, 0, 0], 1.5: [0, 0, 0]})}
        for part in (f"leaf_{s}", f"moss_hang_{s}"):
            roar[part] = {"rotation": kf({0: [0, 0, 0], 0.6: [10, 0, 0], 0.7: [-8, 0, 0], 0.8: [9, 0, 0], 0.9: [-7, 0, 0],
                                          1.0: [8, 0, 0], 1.1: [-6, 0, 0], 1.2: [5, 0, 0], 1.5: [0, 0, 0]})}

    # pulse: the heart flares, the chest swells, the moss lifts
    pulse = {"body": {"scale": kf({0: [1, 1, 1], 0.2: [1.04, 1.05, 1.03], 0.45: [0.99, 0.99, 1], 0.8: [1, 1, 1]})},
             "heart": {"scale": kf({0: [1, 1, 1], 0.2: [1.6, 1.4, 1.4], 0.45: [1.1, 1.05, 1.05], 0.8: [1, 1, 1]})},
             "moss_mantle": {"scale": kf({0: [1, 1, 1], 0.2: [1.03, 1.06, 1.03], 0.8: [1, 1, 1]})},
             "head": {"rotation": kf({0: [0, 0, 0], 0.2: [-8, 0, 0], 0.8: [0, 0, 0]})}}

    hurt = clip(0.4, {"body": {"rotation": kf({0: [0, 0, 0], 0.1: [-3, 4, 0], 0.25: [1.5, -2, 0], 0.4: [0, 0, 0]})},
                      "neck": {"rotation": kf({0: [0, 0, 0], 0.1: [-8, -6, 0], 0.25: [3, 3, 0], 0.4: [0, 0, 0]})},
                      "jaw": {"rotation": kf({0: [0, 0, 0], 0.1: [24, 0, 0], 0.4: [0, 0, 0]})}})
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
    "summary": "Uralter Waldwächter, gebaut wie ein Verwüster aus lebendem Eichenholz: Moosrücken, verzweigtes Holzgeweih mit Laub, leuchtende Augen und ein Saftherz in den Jahresringen der Brust. Wurzelwelle, Erdbruch, Wurzelkäfig und Herzpuls.",
    "abilities": ["Wurzelwelle (Stampfen)", "Erdbruch (Aufbäumen und Aufschlag)", "Wurzelkäfig (Brüllen)",
                  "Herz- und Wurzelpuls", "Ruft Wurzelgeister und lebende Schwärme"],
    "sounds": [], "triggers": ["root_wave", "rupture", "root_cage", "roar", "pulse"],
    "density": 1, "post_geo": post_geo, "bones": bones, "clips": clips, "scale": 2.0, "bounds": (5, 4),
    "materials": [("*", _warden_material)],
}
