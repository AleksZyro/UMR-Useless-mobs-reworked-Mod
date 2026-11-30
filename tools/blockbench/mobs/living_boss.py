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
from mobs._fk_gait import Rig, close_ends, eased, lift_clear, lift_root, plant_rigid, smooth
from umr_mob import Bone, box, clip, cycle, kf, mirror, to_geo_hd, wave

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
# Animation polish 29.11.2026: every hoof that carries weight is solved with forward kinematics
# (mobs/_fk_gait.py, GeckoLib maths) so it stays planted: the rigid one-cube legs rotate about the
# shoulder/hip and slide a little along their socket (the top hides inside the body) to keep the
# hoof on the ground. Clip timings follow LivingBossEntity: attack at the hit (doHurtTarget),
# root_wave stomp at 32 ticks, rupture slam at 38 ticks, root_cage stomp at 26 ticks, the roar /
# pulse sounds at the trigger, death 20 ticks (vanilla removal).
HOOVES = {"leg_front_left": (3.5, 0, -11.5), "leg_back_left": (3.5, 0, 10.5),
        "leg_front_right": (-3.5, 0, -11.5), "leg_back_right": (-3.5, 0, 10.5)}
FORE = ("leg_front_left", "leg_front_right")
HIND = ("leg_back_left", "leg_back_right")
_RIG = None


def _rig():
    global _RIG
    if _RIG is None:
        _RIG = Rig(bones())
    return _RIG


def _hold_hip(pitch: float, lift: float = 0.0, dz: float = 0.0) -> list[float]:
    """Body position that keeps the hip sockets in place while the body pitches (rearing pivots
    over the hind legs, not over the middle of the trunk)."""
    a = math.radians(pitch)
    y, z = 18 - 22, 10.5        # hip socket relative to the body pivot (0, 22, 0)
    # GeckoLib: positive X tips the -Z end down, so the +Z end (the hip) rises by z*sin(a)
    ry, rz = y * math.cos(a) + z * math.sin(a), -y * math.sin(a) + z * math.cos(a)
    return [0, round(y - ry + lift, 3), round(z - rz + dz, 3)]


def _sway(out: dict, period: float, steps: int, amp: float = 1.0) -> None:
    """The antler leaves and the ears stir, the tail flicks (secondary motion, phase-delayed)."""
    for s, sg in (("left", 1), ("right", -1)):
        out[f"leaf_{s}"] = {"rotation": cycle(period, steps, lambda ph, sg=sg: [3 * amp * wave(ph, 0.3), 0, sg * 3 * amp * wave(ph, 0.1)])}
        out[f"ear_{s}"] = {"rotation": cycle(period, steps, lambda ph, sg=sg: [0, sg * 6 * amp * wave(ph, 0.2), sg * -4 * amp * wave(ph, 0.45)])}
    out["tail"] = {"rotation": cycle(period, steps, lambda ph: [4 * amp * wave(ph, 0.1), 8 * amp * wave(ph, 0.25), 0])}


def _whip(out: dict, t_hit: float, amp: float, length: float) -> None:
    """Leaves, ears and tail whip after an impact at t_hit and settle in a damped wobble."""
    for s, sg in (("left", 1), ("right", -1)):
        pts = {0: [0, 0, 0], t_hit: [0, 0, 0]}
        ear = {0: [0, 0, 0], t_hit: [0, 0, 0]}
        for k in range(1, 5):
            t = t_hit + 0.08 * k + 0.03
            if t < length - 0.05:
                d = amp * (0.55 ** (k - 1)) * (-1) ** k
                pts[t] = [-d * 10, 0, sg * d * 6]
                ear[t] = [0, sg * d * 14, -sg * d * 10]
        pts[length] = [0, 0, 0]
        ear[length] = [0, 0, 0]
        out[f"leaf_{s}"] = {"rotation": eased(pts, 1)}
        out[f"ear_{s}"] = {"rotation": eased(ear, 1)}
    tl = {0: [0, 0, 0], t_hit: [0, 0, 0], t_hit + 0.1: [-14 * amp, 0, 0], t_hit + 0.26: [6 * amp, 6, 0],
          t_hit + 0.42: [-2 * amp, -3, 0], length: [0, 0, 0]}
    out["tail"] = {"rotation": eased({t: v for t, v in tl.items() if t <= length}, 1)}


def _walk_targets(period, duty, stride, lift, phases):
    def target(leg, t):
        ph = (t / period - phases[leg]) % 1.0
        if ph < duty:                                   # stance: the hoof sweeps back on the ground
            return -stride / 2 + stride * ph / duty, 0.0
        u = (ph - duty) / (1 - duty)                   # swing: lift, reach forward, set down
        return stride / 2 - stride * smooth(u), lift[leg] * math.sin(math.pi * u) ** 0.8
    return target


def clips() -> dict:
    rig = _rig()

    # ---- idle (8 s): breathing, a slow weight shift from side to side (hooves planted), the head
    # looks around, ears flick, the tail swishes, the heart glows
    ip = 8.0
    idle = {"body": {"scale": cycle(4.0, 8, lambda ph: [1 + 0.012 * wave(ph), 1, 1 + 0.004 * wave(ph)]),
                     "rotation": cycle(ip, 8, lambda ph: [0.6 * wave(2 * ph, 0.25), 0, 1.4 * wave(ph)]),
                     "position": cycle(ip, 8, lambda ph: [0.5 * wave(ph), 0.15 * wave(2 * ph), 0])},
            "moss_mantle": {"scale": cycle(4.0, 8, lambda ph: [1, 1 + 0.03 * wave(ph, 0.05), 1])},
            "neck": {"rotation": cycle(ip, 12, lambda ph: [2 * wave(ph, 0.1), 6 * wave(ph), 0])},
            "head": {"rotation": cycle(ip, 12, lambda ph: [3 * wave(2 * ph), 5 * wave(ph, 0.2), 2 * wave(ph, 0.4)])},
            "jaw": {"rotation": cycle(4.0, 8, lambda ph: [1.5 + 1.5 * wave(2 * ph, 0.1), 0, 0])},
            "heart": {"scale": cycle(2.0, 8, lambda ph: [1 + 0.15 * max(0.0, wave(ph)), 1 + 0.1 * max(0.0, wave(ph)), 1])}}
    _sway(idle, 4.0, 8)
    for s, sg, t0 in (("left", 1, 2.6), ("right", -1, 6.1)):        # quick ear flicks
        idle[f"ear_{s}"] = {"rotation": kf({0: [0, 0, 0], t0: [0, 0, 0], t0 + 0.08: [0, sg * 4, sg * -26],
                                           t0 + 0.2: [0, sg * -3, sg * 8], t0 + 0.34: [0, 0, 0], ip: [0, 0, 0]})}
    idle["tail"] = {"rotation": kf({0: [0, 0, 0], 3.9: [0, 0, 0], 4.05: [-6, 14, 0], 4.25: [-4, -12, 0],
                                    4.45: [-2, 8, 0], 4.7: [0, -3, 0], 5.0: [0, 0, 0], ip: [0, 0, 0]})}
    plant_rigid(rig, idle, HOOVES, times=[i * ip / 16 for i in range(17)])

    # ---- walk: the four-beat walk of a horse or elk (left hind, left fore, right hind, right fore),
    # 65 % stance, hooves planted (stride matches 18 model px/s, the reference ground speed of
    # umrLocomotionSpeed at render scale 2), fore hooves lifted higher than the hind ones; the
    # trunk rolls onto the supporting side, the neck nods as each fore hoof lands
    wp, duty, stride = 1.2, 0.65, 14.0
    phases = {"leg_back_left": 0.0, "leg_front_left": 0.25, "leg_back_right": 0.5, "leg_front_right": 0.75}
    lift = {"leg_front_left": 3.6, "leg_front_right": 3.6, "leg_back_left": 2.6, "leg_back_right": 2.6}
    walk = {"body": {"position": cycle(wp, 24, lambda ph: [0.25 * wave(ph, 0.125), -0.6 + 0.35 * wave(2 * ph, 0.05), 0]),
                     "rotation": cycle(wp, 24, lambda ph: [0.8 * wave(2 * ph, 0.3), 1.2 * wave(ph, 0.1), 1.3 * wave(ph, 0.125)])},
            "neck": {"rotation": cycle(wp, 24, lambda ph: [3.5 * wave(2 * ph, 0.12), 2.5 * wave(ph, 0.2), 0])},
            "head": {"rotation": cycle(wp, 24, lambda ph: [-2.5 * wave(2 * ph, 0.2), -1.2 * wave(ph, 0.3), 0])},
            "jaw": {"rotation": cycle(wp, 12, lambda ph: [1.5 + 1.0 * wave(2 * ph, 0.35), 0, 0])},
            "moss_mantle": {"rotation": cycle(wp, 12, lambda ph: [0.6 * wave(2 * ph, 0.4), 0, -0.8 * wave(ph, 0.3)])}}
    _sway(walk, wp, 12, amp=1.2)
    walk["tail"] = {"rotation": cycle(wp, 12, lambda ph: [3 * wave(2 * ph, 0.35), 9 * wave(ph, 0.35), 0])}
    plant_rigid(rig, walk, HOOVES, times=[i * wp / 24 for i in range(25)],
                targets=_walk_targets(wp, duty, stride, lift, phases))

    # ---- attack (0.8 s, triggered as the hit lands): antlers already lowered by 0.06 s, the thrust
    # connects at 0.13 s with a short lunge (hooves stay planted), then the stag tosses its antlers
    # up and back (follow-through), the leaves and ears whip after it, settle
    attack = {"neck": {"rotation": eased({0: [0, 0, 0], 0.06: [18, -3, 0], 0.13: [34, -4, 0], 0.3: [-14, 6, 0],
                                          0.46: [-6, 2, 0], 0.8: [0, 0, 0]})},
              "head": {"rotation": eased({0: [0, 0, 0], 0.06: [16, 0, 3], 0.13: [30, 0, 4], 0.3: [-20, 0, -6],
                                          0.5: [-5, 0, -1], 0.8: [0, 0, 0]})},
              "jaw": {"rotation": eased({0: [0, 0, 0], 0.13: [4, 0, 0], 0.3: [16, 0, 0], 0.5: [4, 0, 0], 0.8: [0, 0, 0]})},
              "body": {"position": eased({0: [0, 0, 0], 0.06: [0, -0.6, -1.0], 0.13: [0, -0.9, -3.0], 0.3: [0, 0.3, -1.5],
                                          0.5: [0, 0, -0.3], 0.8: [0, 0, 0]}),
                       "rotation": eased({0: [0, 0, 0], 0.06: [3, 0, 0], 0.13: [5, 0, 0], 0.3: [-3, 0, 0], 0.5: [-0.5, 0, 0], 0.8: [0, 0, 0]})}}
    _whip(attack, 0.13, 1.2, 0.8)
    plant_rigid(rig, attack, HOOVES)

    # ---- root_wave (2.2 s; LivingBossEntity: bellow at the start, roots erupt 32 ticks later):
    # weight back (anticipation), rears up on the hind legs bellowing, forelegs paw the air in
    # turn, then crashes both fore hooves down at 1.6 s (the stomp), head whips down, settle
    rw = 2.2
    pitch = {0: 0, 0.25: 3, 0.85: -24, 1.15: -26, 1.36: -25, 1.5: -10, 1.6: 4, 1.72: 1.5, 1.9: -0.5, rw: 0}
    stomp = {"body": {"rotation": eased({t: [p, 0, 0] for t, p in pitch.items()}),
                      "position": eased({t: _hold_hip(p, lift=(-0.8 if t == 1.6 else -0.5 if t == 0.25 else 0.0))
                                         for t, p in pitch.items()})},
             "neck": {"rotation": eased({0: [0, 0, 0], 0.25: [10, 0, 0], 0.85: [-12, 0, 0], 1.15: [-14, 3, 0], 1.36: [-12, -3, 0],
                                         1.5: [-4, 0, 0], 1.62: [16, 0, 0], 1.8: [6, 0, 0], rw: [0, 0, 0]})},
             "head": {"rotation": eased({0: [0, 0, 0], 0.25: [6, 0, 0], 0.85: [-10, 0, 0], 1.36: [-8, 0, 0],
                                         1.5: [0, 0, 0], 1.64: [12, 0, 0], 1.84: [3, 0, 0], rw: [0, 0, 0]})},
             "jaw": {"rotation": eased({0: [0, 0, 0], 0.25: [3, 0, 0], 0.85: [20, 0, 0], 1.36: [22, 0, 0], 1.55: [8, 0, 0],
                                        1.64: [14, 0, 0], 1.9: [2, 0, 0], rw: [0, 0, 0]})}}
    for s, lead in (("left", 0.0), ("right", 0.1)):
        stomp[f"leg_front_{s}"] = {"rotation": eased({0: [0, 0, 0], 0.25: [0, 0, 0], 0.55: [-24, 0, 0],
                                                      0.85: [-46, 0, 0], 1.0 + lead: [-60, 0, 0], 1.2 + lead: [-38, 0, 0],
                                                      1.36: [-52, 0, 0], 1.5: [-14, 0, 0]}),
                                   "position": eased({0: [0, 0, 0], 0.25: [0, 0, 0], 0.85: [0, 2.5, 0], 1.36: [0, 2.5, 0], 1.5: [0, 0.5, 0]})}
    _whip(stomp, 1.6, 1.6, rw)
    plant_rigid(rig, stomp, {k: HOOVES[k] for k in HIND})
    plant_rigid(rig, stomp, {k: HOOVES[k] for k in FORE}, times=[0, 0.12, 0.25] + [1.6, 1.66, 1.72, 1.8, 1.9, 2.05, rw])
    lift_clear(rig, stomp, FORE, rw)

    # ---- rupture (2.4 s; the crack at the target sounds at the trigger, the slam lands at 38 ticks):
    # the weight drops onto the forelegs as the ground cracks, then the stag rears up higher and
    # longer than in the root wave, paws, and slams down at 1.9 s
    ru = 2.4
    pitch = {0: 0, 0.08: 4, 0.3: 2, 1.05: -34, 1.35: -37, 1.62: -35, 1.8: -12, 1.9: 5, 2.02: 2, 2.18: -0.5, ru: 0}
    rupture = {"body": {"rotation": eased({t: [p, 0, 0] for t, p in pitch.items()}),
                        "position": eased({t: _hold_hip(p, lift=(-1.2 if t in (0.08, 1.9) else 0.0)) for t, p in pitch.items()})},
               "neck": {"rotation": eased({0: [0, 0, 0], 0.08: [14, 0, 0], 0.3: [8, 0, 0], 1.05: [12, 0, 0], 1.35: [6, 4, 0],
                                           1.62: [8, -4, 0], 1.8: [0, 0, 0], 1.92: [18, 0, 0], 2.1: [6, 0, 0], ru: [0, 0, 0]})},
               "head": {"rotation": eased({0: [0, 0, 0], 0.08: [8, 0, 0], 1.05: [4, 0, 0], 1.35: [-12, 0, 0], 1.62: [-10, 0, 0],
                                           1.8: [-2, 0, 0], 1.94: [10, 0, 0], 2.15: [2, 0, 0], ru: [0, 0, 0]})},
               "jaw": {"rotation": eased({0: [0, 0, 0], 0.08: [8, 0, 0], 0.3: [2, 0, 0], 1.05: [14, 0, 0], 1.35: [24, 0, 0],
                                          1.7: [10, 0, 0], 1.94: [16, 0, 0], 2.2: [2, 0, 0], ru: [0, 0, 0]})}}
    for s, lead in (("left", 0.0), ("right", 0.1)):
        rupture[f"leg_front_{s}"] = {"rotation": eased({0: [0, 0, 0], 0.3: [0, 0, 0], 0.7: [-30, 0, 0], 1.05: [-50, 0, 0],
                                                        1.2 + lead: [-66, 0, 0], 1.42 + lead: [-44, 0, 0], 1.62: [-58, 0, 0], 1.8: [-16, 0, 0]}),
                                     "position": eased({0: [0, 0, 0], 0.3: [0, 0, 0], 1.05: [0, 2.8, 0], 1.62: [0, 2.8, 0], 1.8: [0, 0.6, 0]})}
    _whip(rupture, 1.9, 1.8, ru)
    plant_rigid(rig, rupture, {k: HOOVES[k] for k in HIND})
    plant_rigid(rig, rupture, {k: HOOVES[k] for k in FORE}, times=[0, 0.08, 0.18, 0.3] + [1.9, 1.96, 2.02, 2.1, 2.18, 2.3, ru])
    lift_clear(rig, rupture, FORE, ru)

    # ---- root_cage (1.8 s; stomp at the trigger and again when the cage closes at 26 ticks): the
    # weight drops with the first crack, the antlers sweep low over the ground towards the target
    # and rise (pulling the roots up), the left fore hoof lifts and stamps at 1.3 s with a head toss
    rc = 1.8
    root_cage = {"body": {"rotation": eased({0: [0, 0, 0], 0.08: [3, 0, 0], 0.5: [5, 0, -1.5], 0.95: [-4, 0, 1.5],
                                             1.18: [-6, 0, 2.5], 1.3: [3, 0, -1], 1.45: [1, 0, 0], rc: [0, 0, 0]}),
                          "position": eased({0: [0, 0, 0], 0.08: [0, -0.9, -0.4], 0.5: [0, -0.8, -1.2], 0.95: [0, 0.4, 0.4],
                                             1.18: [0, 0.8, 0.6], 1.3: [0, -0.9, -0.4], 1.45: [0, -0.2, 0], rc: [0, 0, 0]})},
                 "neck": {"rotation": eased({0: [0, 0, 0], 0.08: [12, 0, 0], 0.5: [30, -10, 0], 0.95: [-12, 8, 0],
                                             1.18: [-18, 4, 0], 1.32: [16, 0, 0], 1.5: [4, 0, 0], rc: [0, 0, 0]})},
                 "head": {"rotation": eased({0: [0, 0, 0], 0.08: [8, 0, 0], 0.5: [24, 0, -6], 0.95: [-14, 0, 5],
                                             1.18: [-20, 0, 2], 1.34: [12, 0, 0], 1.55: [2, 0, 0], rc: [0, 0, 0]})},
                 "jaw": {"rotation": eased({0: [0, 0, 0], 0.5: [4, 0, 0], 0.95: [20, 0, 0], 1.18: [26, 0, 0],
                                            1.34: [10, 0, 0], 1.6: [2, 0, 0], rc: [0, 0, 0]})},
                 "leg_front_left": {"rotation": eased({0: [0, 0, 0], 0.95: [0, 0, 0], 1.18: [-38, 0, 0], 1.3: [0, 0, 0]}),
                                    "position": eased({0: [0, 0, 0], 0.95: [0, 0, 0], 1.18: [0, 2.6, 0], 1.3: [0, 0, 0]})}}
    _whip(root_cage, 1.3, 1.4, rc)
    plant_rigid(rig, root_cage, {k: v for k, v in HOOVES.items() if k != "leg_front_left"})
    plant_rigid(rig, root_cage, {"leg_front_left": HOOVES["leg_front_left"]}, times=[0, 0.08, 0.3, 0.5, 0.7, 0.95, 1.3, 1.38, 1.45, 1.6, rc])
    lift_clear(rig, root_cage, ("leg_front_left",), rc)

    # ---- roar (2.0 s; LIVING_BOSS_ROAR / _HURT start at the trigger): a short dip, then the head is
    # thrown up and back, muzzle to the sky, jaw wide, ears back; the bellow shakes the antlers
    ro = 2.0
    roar = {"neck": {"rotation": eased({0: [0, 0, 0], 0.15: [7, 0, 0], 0.42: [-26, 0, 0], 0.7: [-28, 3, 0], 1.0: [-28, -3, 0],
                                        1.3: [-27, 2, 0], 1.55: [-20, 0, 0], ro: [0, 0, 0]})},
            "head": {"rotation": eased({0: [0, 0, 0], 0.15: [7, 0, 0], 0.45: [-30, 0, 0], 0.7: [-32, 0, 3], 1.0: [-32, 0, -3],
                                        1.3: [-31, 0, 2], 1.6: [-18, 0, 0], ro: [0, 0, 0]})},
            "jaw": {"rotation": eased({0: [0, 0, 0], 0.15: [2, 0, 0], 0.45: [30, 0, 0], 1.3: [32, 0, 0], 1.6: [10, 0, 0], ro: [0, 0, 0]})},
            "body": {"rotation": eased({0: [0, 0, 0], 0.15: [2.5, 0, 0], 0.45: [-4, 0, 0], 1.3: [-4, 0, 0], 1.7: [-0.5, 0, 0], ro: [0, 0, 0]}),
                     "position": eased({0: [0, 0, 0], 0.15: [0, -0.8, 0], 0.45: [0, 0.5, 0.4], 1.3: [0, 0.5, 0.4], 1.7: [0, 0.1, 0], ro: [0, 0, 0]})},
            "moss_mantle": {"scale": eased({0: [1, 1, 1], 0.45: [1.02, 1.06, 1.02], 1.3: [1.02, 1.06, 1.02], ro: [1, 1, 1]})},
            "tail": {"rotation": eased({0: [0, 0, 0], 0.45: [-16, 0, 0], 1.3: [-14, 0, 0], ro: [0, 0, 0]})}}
    for s, sg in (("left", 1), ("right", -1)):
        roar[f"ear_{s}"] = {"rotation": eased({0: [0, 0, 0], 0.15: [0, sg * 10, 0], 0.45: [0, sg * 35, 10 * sg], 1.3: [0, sg * 35, 10 * sg], ro: [0, 0, 0]})}
        tr = {0: [0, 0, 0], 0.45: [8, 0, 0]}
        for k, t in enumerate((0.55, 0.65, 0.75, 0.85, 0.95, 1.05, 1.15, 1.25, 1.35)):
            tr[t] = [(-1) ** (k + 1) * (8 - 0.6 * k), 0, sg * (-1) ** k * 2]
        tr[ro] = [0, 0, 0]
        roar[f"leaf_{s}"] = {"rotation": kf(tr)}
    plant_rigid(rig, roar, HOOVES)

    # ---- pulse (0.9 s; LIVING_BOSS_PULSE or the root-pulse stomp at the trigger): the weight
    # drops onto the hooves, the heart flares at 0.1 s, the chest swells and the moss lifts, the head
    # rises with the wave of life, the leaves shiver
    pu = 0.9
    pulse = {"body": {"scale": eased({0: [1, 1, 1], 0.1: [1.04, 1, 1.03], 0.4: [0.995, 1, 1], pu: [1, 1, 1]}),
                      "position": eased({0: [0, 0, 0], 0.06: [0, -0.8, 0], 0.2: [0, 0.3, 0], 0.45: [0, 0, 0], pu: [0, 0, 0]})},
             "heart": {"scale": eased({0: [1, 1, 1], 0.1: [1.7, 1.5, 1.4], 0.3: [1.15, 1.1, 1.05], 0.5: [1.3, 1.2, 1.1], pu: [1, 1, 1]})},
             "moss_mantle": {"scale": eased({0: [1, 1, 1], 0.12: [1.03, 1.08, 1.03], 0.5: [1, 1.01, 1], pu: [1, 1, 1]})},
             "neck": {"rotation": eased({0: [0, 0, 0], 0.06: [4, 0, 0], 0.25: [-8, 0, 0], 0.6: [-2, 0, 0], pu: [0, 0, 0]})},
             "head": {"rotation": eased({0: [0, 0, 0], 0.06: [3, 0, 0], 0.28: [-8, 0, 0], 0.65: [-1, 0, 0], pu: [0, 0, 0]})}}
    _whip(pulse, 0.08, 0.9, pu)
    plant_rigid(rig, pulse, HOOVES)

    # ---- hurt (0.4 s): recoil away from the blow, jaw opens with the hurt bellow, back by 0.4 s
    hurt = {"body": {"rotation": eased({0: [0, 0, 0], 0.07: [-3, 4, -1.5], 0.2: [1.5, -2, 0.8], 0.4: [0, 0, 0]}),
                     "position": eased({0: [0, 0, 0], 0.07: [0, 0.4, 1.2], 0.2: [0, -0.2, -0.3], 0.4: [0, 0, 0]})},
            "neck": {"rotation": eased({0: [0, 0, 0], 0.07: [-10, -6, 0], 0.2: [3, 3, 0], 0.4: [0, 0, 0]})},
            "head": {"rotation": eased({0: [0, 0, 0], 0.09: [-6, 0, -4], 0.22: [3, 0, 2], 0.4: [0, 0, 0]})},
            "jaw": {"rotation": eased({0: [0, 0, 0], 0.07: [18, 0, 0], 0.25: [6, 0, 0], 0.4: [0, 0, 0]})}}
    _whip(hurt, 0.07, 0.8, 0.4)
    plant_rigid(rig, hurt, HOOVES)

    # ---- death (1.0 s, entity removed at 20 ticks; hold): a last bellow with the head up, the
    # forelegs buckle and the trunk drops forward, it rolls onto its side, hits the ground at 0.68 s,
    # bounces once and lies still with the head down and the legs limp
    d = {0: 0, 0.18: -6, 0.42: 40, 0.68: 92, 0.78: 86, 0.88: 90, 1.0: 90}
    death = {"root": {"rotation": eased({t: [0, 0, r] for t, r in d.items()}, 1),
                      "position": kf({0: [0, 0, 0], 1.0: [0, 0, 0]})},   # fitted to the ground by lift_root
             "body": {"rotation": eased({0: [0, 0, 0], 0.18: [8, 0, 0], 0.42: [6, 0, 0], 0.68: [2, 0, 0], 1.0: [2, 0, 0]})},
             # the neck turns the head and antlers up off the ground so the trunk lies on its flank
             "neck": {"rotation": eased({0: [0, 0, 0], 0.15: [-16, 0, 0], 0.42: [6, 12, -10], 0.7: [24, 26, -28], 0.8: [18, 24, -24], 1.0: [20, 25, -25]})},
             "head": {"rotation": eased({0: [0, 0, 0], 0.15: [-10, 0, 0], 0.7: [16, 0, 0], 1.0: [14, 0, 0]})},
             "jaw": {"rotation": eased({0: [0, 0, 0], 0.15: [26, 0, 0], 0.6: [14, 0, 0], 1.0: [10, 0, 0]})},
             "tail": {"rotation": eased({0: [0, 0, 0], 0.3: [-10, 0, 0], 0.75: [12, 0, 0], 1.0: [8, 0, 0]})}}
    for s, sg in (("left", 1), ("right", -1)):
        death[f"leg_front_{s}"] = {"rotation": eased({0: [0, 0, 0], 0.18: [22, 0, 0], 0.42: [8, 0, sg * 4], 0.75: [-14, 0, sg * 6], 1.0: [-16, 0, sg * 5]})}
        death[f"leg_back_{s}"] = {"rotation": eased({0: [0, 0, 0], 0.18: [-6, 0, 0], 0.42: [6, 0, sg * 3], 0.75: [16, 0, sg * 6], 1.0: [15, 0, sg * 5]})}
        death[f"ear_{s}"] = {"rotation": eased({0: [0, 0, 0], 0.15: [0, sg * 30, sg * 10], 1.0: [0, sg * 10, sg * 20]})}
    lift_root(rig, death, 1.0)
    death = {**clip(1.0, death), "loop": "hold_on_last_frame"}

    return close_ends({"idle": clip(ip, idle, loop=True), "walk": clip(wp, walk, loop=True), "attack": clip(0.8, attack),
            "root_wave": clip(rw, stomp), "rupture": clip(ru, rupture), "root_cage": clip(rc, root_cage),
            "roar": clip(ro, roar), "pulse": clip(pu, pulse), "hurt": clip(0.4, hurt), "death": death})


SPEC = {
    "name": "Living Warden", "name_de": "Lebendiger Wächter", "faction": "Living", "boss": True,
    "summary": "Uralter Waldwächter in Gestalt eines riesigen Hirsches aus lebendem Eichenholz: Moos auf Schultern und Kruppe, ein gewaltiges verzweigtes Holzgeweih mit Laub und Azaleenblüten, leuchtende Augen und ein Saftherz im Riss der Brust. Wurzelwelle, Erdbruch, Wurzelkäfig und Herzpuls.",
    "abilities": ["Wurzelwelle (Aufbäumen und Stampfen)", "Erdbruch (Aufbäumen und Aufschlag)", "Wurzelkäfig (Röhren)",
                  "Herz- und Wurzelpuls", "Ruft Wurzelgeister und lebende Schwärme"],
    "sounds": [], "triggers": ["root_wave", "rupture", "root_cage", "roar", "pulse"],
    "density": 1, "post_geo": post_geo, "bones": bones, "clips": clips, "scale": 2.0, "bounds": (5, 4),
    "materials": [("*", _warden_material)],
}
