"""Living Polar Bear (V2 rules, docs/UMR_V2_PLAN.md; rework 28.11.2026, second pass after review).

Natural reference (Ursus maritimus): long thick neck carrying a small, narrow head with a long
straight "Roman" muzzle and hardly any stop, small rounded ears set on the sides of the head,
shoulders lower than the high rump, columnar legs on huge furred snowshoe paws with black toe and
sole pads and short dark claws. Coat: white on the back, cream on the flanks, yellowish on the lower
legs and belly, cool blue-grey in the shadows; black nose leather, black lips, small dark eyes with
black rims.

Build: chest and higher rump as two overlapping blocks, a long neck angled down, a small head with
full cheeks and a narrower crown stepped in on top, a straight muzzle (1 px brow step) and a
recessed hinged jaw; legs in three parts (upper, lower, paw only a little wider than the leg).
Fur layers: inflated overlays carry the shaggy belly fringe and the long hair ("trousers") on the
backs of the legs.
Texture at 2 texels per model pixel, painted by rules, no per-texel noise: light from above, cool
shadow below; rows of hook-shaped fur locks that run back and down on the body and hang down the
legs, each with a lighter guard-hair top; darker grooves at the shoulder-blade and thigh edges; a
darker shaggy belly band; exact feature texels (nose leather, nostrils, glint, philtrum, lips, eyes
with rim and brow, inner ears, five claws, black pads underneath). Faces -Z, left = +X.
Hitbox 1.90 x 1.40.
"""
from __future__ import annotations

import math

from surface import hash01, hexc, surface_material
from mobs._fk_gait import Rig, Sampler, close_ends, eased, key_times, lift_clear, lift_root, plant_chain, smooth
from umr_mob import Bone, box, clip, cycle, kf, mirror, wave

D = 2  # texels per model pixel
# coat ramp, light -> dark: guard-hair light, white back, coat, cream flank, yellow stain, cool shadow, deep cool shadow
HI, WHITE, COAT, CREAM, STAIN, SHADOW, DEEP = (
    "#ffffff", "#f6f5ee", "#e9e5d6", "#ddd2b4", "#c9b98f", "#a9b2bd", "#86919f")
RAMP = [HI, WHITE, COAT, CREAM, STAIN, SHADOW, DEEP]
NOSE, NOSE_HI, NOSTRIL, LIP = "#2a2a2e", "#6a6d74", "#000000", "#242427"
EYE, EYE_RIM, EAR_IN, CLAW, PAD, GUM = "#0a0a0b", "#4a4744", "#9d9891", "#34302b", "#1e1e21", "#4a2e30"


# ---------------------------------------------------------------- model
def bones() -> list[Bone]:
    core = [
        Bone("root", None, (0, 0, 0)),
        # rears around the hind legs: body and hips share the pivot over the hip joint
        Bone("body", "root", (0, 14, 6), cubes=[box(-7, 9, -13, 14, 11, 14)]),
        Bone("body_layer", "body", (0, 14, 6), cubes=[box(-7, 9, -13, 14, 11, 14, inflate=0.4)]),
        Bone("hips", "body", (0, 14, 6), cubes=[box(-7.5, 10, -1, 15, 12, 13)]),
        Bone("hips_layer", "hips", (0, 14, 6), cubes=[box(-7.5, 10, -1, 15, 12, 13, inflate=0.4)]),
        Bone("neck", "body", (0, 17, -12), rotation=(12, 0, 0), cubes=[box(-4, 12.5, -21, 8, 7, 9)]),
        # full cheeks below, the crown steps in on top and starts a pixel behind the brow
        Bone("head", "neck", (0, 16.5, -20), rotation=(-10, 0, 0),
             cubes=[box(-3.5, 13, -26, 7, 5, 6), box(-2.5, 18, -25, 5, 1.5, 5)]),
        Bone("snout", "head", (0, 15, -26), cubes=[box(-2.5, 13.5, -32, 5, 3.5, 6)]),  # 1 px brow step
        Bone("jaw", "head", (0, 13.5, -25), cubes=[box(-2, 12.5, -31, 4, 1.5, 6)]),
        Bone("tail", "hips", (0, 19, 12), rotation=(-25, 0, 0), cubes=[box(-1.5, 17, 11.5, 3, 3, 2)]),
    ]
    left = [Bone("ear_left", "head", (3, 19, -22), cubes=[box(2, 18, -22.5, 2, 2, 1)])]
    # columnar legs (upper, lower) on snowshoe paws; x stays off the torso sides (no z-fighting)
    for label, parent, zc, paw in (("front", "body", -8, box(0.8, 0, -12, 6, 2, 7)),
                                   ("back", "hips", 7, box(0.8, 0, 3, 6, 2, 7))):
        upper = f"leg_{label}_left"
        ub = box(0.8, 6, zc - 2.5, 6, 10, 5) if label == "front" else box(0.8, 6, zc - 3, 6, 10, 6)
        left += [Bone(upper, parent, (3.8, 15, zc), cubes=[ub]),
                 Bone(f"{upper}_layer", upper, (3.8, 15, zc), cubes=[ub[:2] + (0.4,)]),
                 Bone(f"{upper}_lower", upper, (3.8, 6.5, zc), cubes=[box(1.3, 2, zc - 2, 5, 5, 4)]),
                 Bone(f"paw_{label}_left", f"{upper}_lower", (3.8, 2, zc), cubes=[paw])]
    return core + left + mirror(left)


_BOXES: dict[str, list[tuple[tuple, tuple]]] = {}


def _boxes(bone: str):
    if not _BOXES:
        for b in bones():
            _BOXES[b.name] = [((o[0], o[1], o[2]), (o[0] + s[0], o[1] + s[1], o[2] + s[2])) for o, s, *_ in b.cubes]
    return _BOXES[bone]


def _cube(bone: str, p):
    """The cube of ``bone`` the surface point lies on: (lo, hi)."""
    for lo, hi in _boxes(bone):
        if all(lo[i] - 1e-4 <= p[i] <= hi[i] + 1e-4 for i in range(3)):
            return lo, hi
    return _boxes(bone)[0]


# ---------------------------------------------------------------- texture
def _tone(i: int) -> tuple:
    return hexc(RAMP[max(0, min(len(RAMP) - 1, i))])


def _t(v: float) -> int:
    """Texel index of a model coordinate."""
    return math.floor(v * D + 1e-6)


# Fur locks in texel offsets (a grows backwards / sideways, b grows upwards).
BODY_LOCK = (((0, 0), (1, 0), (2, -1), (3, -1), (4, -2)), ((0, 1), (1, 1), (2, 0)))  # hook, back and down
NECK_LOCK = (((0, 0), (1, 0), (2, -1), (3, -1)), ((0, 1), (1, 1)))
LEG_LOCK = (((0, 0), (0, -1), (1, -2), (1, -3)), ((0, 1), (-1, 0)))  # hangs down, curls back at the tip
HANG_LOCK = (((0, 0), (0, -1), (0, -2)), ((0, 1),))                   # front and back faces of legs/chest
TOP_LOCK = (((0, 0), (1, 0), (2, 0)), ((0, 1), (1, 1)))               # along the back, seen from above


def _lock(a: int, b: int, lock, cw: int, ch: int, salt: int, fill: float = 0.72):
    """Rows of locks: one lock per lattice cell, every other row shifted half a cell (like real
    overlapping fur), jittered by at most one texel and a few cells left calm. Returns 'dark',
    'light' or None. Deterministic and structured, not per-texel noise."""
    dark, light = lock
    rb0 = b // ch
    for rb in (rb0 - 1, rb0, rb0 + 1):
        shift = (cw // 2) if rb % 2 else 0
        ca0 = (a - shift) // cw
        for ca in (ca0 - 1, ca0, ca0 + 1):
            if hash01(ca, rb, salt, 7) > fill:
                continue
            ax = ca * cw + shift + int(hash01(ca, rb, salt, 1) * 2)
            ay = rb * ch + ch - 2
            off = (a - ax, b - ay)
            if off in dark:
                return "dark"
            if off in light:
                return "light"
    return None


def _hang(col: int, salt: int, most: int = 3) -> int:
    """Length (texels) of the lock of lighter fur hanging over a tone edge in this column."""
    h = hash01(col // 1, salt, 3)
    return 0 if h < 0.3 else 1 if h < 0.6 else 2 if h < 0.85 else most


def _band(row: int, h: int, bands, col: int, salt: int) -> int:
    f = max(0, row - _hang(col, salt)) / h
    for limit, tone in bands:
        if f < limit:
            return tone
    return bands[-1][1]


def _fur(p, n, lo, hi, bands, lock, cell, salt, belly: int = 0, groove=None, cap: int = 4):
    """Side fur: tone bands lit from above with hanging edges, rows of locks two tones darker with
    a guard-hair top, an optional muscle groove and a darker shaggy band of ``belly`` texels."""
    x, y, z = p
    a = _t(z) if n[0] != 0 else _t(x)
    b = _t(y)
    row = _t(hi[1]) - 1 - b  # 0 = top texel row
    h = max(1, _t(hi[1]) - _t(lo[1]))
    i = _band(row, h, bands, a, salt)
    if belly and h - row <= belly + (_hang(a, salt + 9) if (h - row) > 1 else 0):
        i = max(i, 3) if h - row > 1 else 5  # shaggy belly band, shade on the last row
    if groove:
        g = groove(p)
        if g == "dark":
            return _tone(min(i + 2, 5))
        if g == "light":
            return _tone(max(i - 1, 0))
    t = _lock(a, b, lock, cell[0], cell[1], salt)
    if t == "dark":
        return _tone(min(i + 2, cap))
    if t == "light":
        return _tone(max(i - 1, 0))
    return _tone(i)


def _shoulder_groove(p):
    """Back edge of the shoulder blade: a curve from the withers down and back to the elbow."""
    _, y, z = p
    if not 11.5 < y < 19.5:
        return None
    zc = -7.0 + (19.5 - y) * 0.45
    d = z - zc
    return "dark" if 0 <= d < 0.5 else "light" if -0.5 <= d < 0 else None


def _thigh_groove(p):
    """Front and upper edge of the thigh: an arc round the hip joint."""
    _, y, z = p
    if y < 11.5:
        return None
    r = math.hypot(z - 7.5, (y - 11.5) * 1.1)
    return "dark" if 6.0 <= r < 6.5 else "light" if 5.5 <= r < 6.0 else None


TORSO = ((0.12, 1), (0.5, 1), (0.78, 2), (2.0, 3))
CHEST = ((0.2, 2), (0.7, 3), (2.0, 3))
NECK = ((0.2, 1), (0.6, 2), (2.0, 3))
LEG_UP = ((0.5, 2), (2.0, 3))
LEG_LO = ((0.4, 2), (2.0, 3))


def _top(p, salt=0, base=1):
    x, _, z = p
    t = _lock(_t(z), _t(x), TOP_LOCK, 7, 4, salt, fill=0.7)
    return _tone(base + 2 if t == "dark" else 0 if t == "light" else base)


def _under(p, lo, hi):
    """Undersides: cool blue-grey, deepest in the middle, hair lines along the belly."""
    x, _, z = p
    inner = lo[0] + 2 < x < hi[0] - 2 and lo[2] + 2 < z < hi[2] - 2
    return _tone(6 if inner and _t(x) % 3 else 5)


def _paint(bone: str, p, n):
    x, y, z = p
    lo, hi = _cube(bone, p)
    up, down = n[1] > 0, n[1] < 0

    if bone.endswith("_layer"):
        return _layer(bone, p, n, lo, hi)
    if bone in ("body", "hips"):
        salt = 10 if bone == "body" else 20
        if up:
            return _top(p, salt + 1)
        if down:
            return _under(p, lo, hi)
        if bone == "body" and n[2] < 0:  # chest: hair hangs down
            return _fur(p, n, lo, hi, CHEST, HANG_LOCK, (4, 6), 12, belly=4)
        if bone == "hips" and n[2] > 0:  # rump: the hair parts round the tail
            if abs(x) < 2.5 and 16.5 < y < 20.5:
                return _tone(3)
            return _fur(p, n, lo, hi, TORSO, HANG_LOCK, (4, 6), 22, belly=4)
        groove = _shoulder_groove if bone == "body" else _thigh_groove
        return _fur(p, n, lo, hi, TORSO, BODY_LOCK, (8, 6), salt + 3, belly=5, groove=groove)
    if bone == "neck":
        if up:
            return _top(p, 31)
        if down:
            return _fur(p, (1, 0, 0), lo, hi, ((2.0, 4),), NECK_LOCK, (5, 4), 34) if abs(x) > 2 else _tone(5)
        if n[2] > 0:
            return _tone(4)
        return _fur(p, n, lo, hi, NECK, NECK_LOCK, (5, 4), 33, belly=3)
    if bone == "head":
        return _head(p, n, lo, hi)
    if bone == "snout":
        return _snout(p, n, lo, hi)
    if bone == "jaw":
        if up:
            return hexc(GUM)
        if down:
            return _tone(5)
        top_row = 13 < y < 13.5  # the highest visible row under the muzzle
        if n[2] < 0:
            return hexc(LIP) if top_row else _tone(3)  # black lower lip
        if top_row and z < -28:
            return hexc(LIP)
        return _tone(4)
    if bone.startswith("ear_"):
        return _ear(p, n, lo, hi)
    if bone == "tail":
        if down:
            return _tone(5)
        if n[2] > 0:
            c, r = _t(x) - _t(lo[0]), _t(hi[1]) - 1 - _t(y)
            if r == 0 and c in (0, _t(hi[0]) - _t(lo[0]) - 1):
                return None  # rounded tip
            return _tone(2 if r < 3 else 3)
        return _tone(1 if up else 3)
    if bone.startswith("paw_"):
        return _paw(bone, p, n, lo, hi)
    if bone.startswith("leg_"):
        lower = bone.endswith("_lower")
        if up:
            return _tone(4)
        if down:
            return _tone(5)
        visible_top = 9 if "front" in bone else 10
        if not lower and visible_top - 0.5 < y < visible_top:
            return _tone(5 if n[2] == 0 else 4)  # the body's shadow on the leg (one texel row)
        if n[2] > 0:  # back of the leg: darker, long hair
            return _fur(p, n, lo, hi, ((2.0, 3),), HANG_LOCK, (3, 6), 45 + lower, cap=5)
        if n[2] < 0:
            return _fur(p, n, lo, hi, LEG_LO if lower else LEG_UP, HANG_LOCK, (4, 7), 47 + lower, cap=4)
        return _fur(p, n, lo, hi, LEG_LO if lower else LEG_UP, LEG_LOCK, (5, 7), 40 + lower, cap=4)
    return _tone(2)


def _head(p, n, lo, hi):
    """Cheek block (rows from the top r, columns c) and the narrower crown on top."""
    x, y, z = p
    ax = abs(x)
    crown = lo[1] > 17.5
    if n[1] > 0:
        return _top(p, 51)
    if crown:
        if n[2] < 0:
            return _tone(2 if _t(y) % 3 else 3)  # brow ridge, short hair
        return _tone(1)
    if n[1] < 0:
        return _tone(4)
    r = _t(hi[1]) - 1 - _t(y)  # 0..9
    if n[2] < 0:  # forehead edge and cheeks beside the muzzle
        c = _t(hi[0]) - 1 - _t(ax)  # 0 = outer texel column on either side
        if r == 3 and c == 0:
            return hexc(EYE)
        if (r == 3 and c == 1) or (r in (2, 4) and c <= 1):
            return hexc(EYE_RIM)
        if r == 1 and c <= 2:
            return _tone(4)  # brow ridge shadow
        if r == 0:
            return _tone(1)
        return _tone(2 if r < 6 else 3)
    if n[2] > 0:
        return _tone(3)
    k = _t(z) - _t(lo[2])  # 0 = front texel column on the side
    if r == 3 and k == 0:
        return hexc(EYE)
    if (r == 3 and k == 1) or (r in (2, 4) and k <= 1):
        return hexc(EYE_RIM)
    if r == 1 and k <= 2:
        return _tone(4)
    if r == 0:
        return _tone(1)
    if r >= 7:
        return _tone(3)
    # cheek fur: short locks running back
    return _fur(p, n, lo, hi, ((0.4, 1), (2.0, 2)), NECK_LOCK, (5, 4), 55)


def _snout(p, n, lo, hi):
    """Long straight muzzle: black nose leather over the top 40 %, philtrum and lip below."""
    x, y, z = p
    w = _t(hi[0]) - _t(lo[0])          # 10 texels
    c = _t(x) - _t(lo[0])              # 0..9 from the right side
    r = _t(hi[1]) - 1 - _t(y)          # 0..6 from the top
    if n[2] < 0:
        nose_l, nose_r = 2, w - 3      # 60 % of the width, top 3 of 7 rows
        if r <= 2 and nose_l <= c <= nose_r:
            if r == 2 and c in (nose_l, nose_r):
                return _tone(3)  # rounded lower corners
            if r == 1 and c in (nose_l + 1, nose_r - 1):
                return hexc(NOSTRIL)
            if r == 0 and c == nose_l + 1:
                return hexc(NOSE_HI)  # wet glint
            return hexc(NOSE)
        if r == 6 and 2 <= c <= w - 3:
            return hexc(LIP)  # mouth line
        if c == w // 2 and r in (3, 4, 5):
            return hexc(LIP)  # philtrum from the nose down to the lip
        return _tone(2 if r < 4 else 3)
    if n[1] > 0:
        k = _t(z) - _t(lo[2])  # 0 = tip
        if k <= 1 and 2 <= c <= w - 3 and not (k == 1 and c in (2, w - 3)):
            return hexc(NOSE) if not (k == 0 and c == 3) else hexc(NOSE_HI)  # leather over the tip
        return _top(p, 61) if k > 4 else _tone(1 if c % 4 else 2)
    if n[1] < 0:
        return _tone(5)
    if n[2] > 0:
        return _tone(3)
    k = _t(z) - _t(lo[2])
    if r == 6 and k <= 6:
        return hexc(LIP)  # lip line along the side
    if r == 5 and k == 6:
        return hexc(LIP)  # the mouth corner turns up
    if r >= 5:
        return _tone(3)
    return _tone(1 if r == 0 else 2)


def _ear(p, n, lo, hi):
    x, y, z = p
    w = _t(hi[0]) - _t(lo[0])
    c = (_t(x) - _t(lo[0])) if x > 0 else (_t(hi[0]) - 1 - _t(x))  # 0 = inner
    r = _t(hi[1]) - 1 - _t(y)
    if n[2] != 0 and r == 0 and c in (0, w - 1):
        return None  # rounded top
    if n[1] > 0:
        return None if c in (0, w - 1) else _tone(1)
    if n[2] < 0 and r >= 1 and 1 <= c <= w - 2:
        return hexc(EAR_IN) if r >= 2 else _tone(4)
    return _tone(2 if r <= 1 else 3)


def _paw(bone, p, n, lo, hi):
    x, y, z = p
    w = _t(hi[0]) - _t(lo[0])                                      # 12 texels
    c = (_t(x) - _t(lo[0])) if x > 0 else (_t(hi[0]) - 1 - _t(x))  # 0 = inner
    k = _t(z) - _t(lo[2])                                          # 0 = toes
    r = _t(hi[1]) - 1 - _t(y)                                      # 0..3 from the top
    toes = (1, 3, 6, 8, 10)
    if n[2] < 0:  # toes: furred, the fur hangs over; five short claws at the bottom edge
        if r == 3:
            return hexc(CLAW) if c in toes else _tone(4)
        if r == 2 and c in (0, 2, 5, 7, 9, 11) and c % 3 != 1:
            return _tone(4)  # the gap between two toes
        return _tone(3)
    if n[1] < 0:  # sole: black toe pads, a big black sole pad, fur between them
        if k == 1 and c in toes:
            return hexc(PAD)
        heel = 11 if "back" in bone else 9
        if 4 <= k <= heel and 2 <= c <= w - 3 and not (k in (4, heel) and c in (2, w - 3)):
            return hexc(PAD)
        return _tone(5)
    if n[1] > 0:  # continues the leg fur; the toes show as short furrows
        if k <= 2 and c in (2, 5, 7, 9) and k > 0:
            return _tone(4)
        return _tone(3 if k < 3 else 4)
    # sides and heel: leg fur colour, a cool texel row where it meets the ground
    return _tone(4) if r >= 2 else _tone(3)


def _layer(bone, p, n, lo, hi):
    """Overlay fur: only the long hair is painted, everything else stays transparent."""
    x, y, z = p
    if bone in ("body_layer", "hips_layer"):
        if n[0] == 0:
            return None
        a = _t(z)
        up_from_bottom = _t(y) - _t(lo[1])  # 0 = lowest texel row
        length = _hang(a, 71, 4)
        if up_from_bottom < length:  # shaggy fringe below the belly line, locks of 1-4 texels
            return _tone(4 if up_from_bottom < 2 else 3)
        return None
    if n[1] != 0:
        return None
    visible_top = 9 if "front" in bone else 10
    if y > visible_top - 0.5:
        return None
    a = _t(x) if n[2] != 0 else _t(z)
    up_from_bottom = _t(y) - _t(lo[1])
    if n[2] > 0:  # trousers: long darker hair on the back of the leg, ragged ends
        if up_from_bottom < _hang(a, 73, 2):
            return None
        return _tone(5 if up_from_bottom < 3 else 4) if _t(y) % 3 else _tone(3)
    if n[0] != 0 and (z - lo[2]) > (hi[2] - lo[2]) * 0.6 and up_from_bottom >= _hang(a, 75, 2):
        return _tone(4) if _t(y) % 3 else _tone(3)  # the long hair wraps round the back edge
    return None


# ---------------------------------------------------------------- animation
# Animation polish 29.11.2026: every weight-bearing paw is solved with forward kinematics
# (mobs/_fk_gait.py, GeckoLib maths): upper leg and lower leg place the paw, the paw keeps its sole
# flat on the ground and rolls heel-to-toe (plantigrade), so planted paws neither slide nor sink.
# Timing follows LivingPolarBearEntity: "attack" starts when the bear rears up for its warning
# (PolarBear.setStanding, ~10 ticks before the swing lands), "charge" at the impact of the gallop,
# hurt at the hit, death 20 ticks.
def _sole(side: str, kind: str):
    x = 3.8 if side == "left" else -3.8
    z0 = -12 if kind == "front" else 3
    return (x, 0, z0), (x, 0, z0 + 7)


LEGS = {f"leg_{k}_{s}": (f"leg_{k}_{s}_lower", f"paw_{k}_{s}") + _sole(s, k)
        for k in ("front", "back") for s in ("left", "right")}
BEND = {f"leg_{k}_{s}": (1 if k == "front" else -1) for k in ("front", "back") for s in ("left", "right")}
_RIG = None


def _rig():
    global _RIG
    if _RIG is None:
        _RIG = Rig(bones())
    return _RIG


def _plant(c: dict, legs=None, times=None, targets=None) -> None:
    legs = {k: LEGS[k] for k in (legs or LEGS)}
    plant_chain(_rig(), c, legs, times if times is not None else key_times(c),
                targets or (lambda leg, t: (0.0, 0.0, 0.0)), BEND)


def _gait(period, duty, stride, lift, phases, heel=-6.0, toe=18.0, shift=0.0):
    """Paw targets of a walk/gallop: stance sweeps the sole back on the ground (heel strike ->
    flat -> heel lifts at toe-off), swing lifts the paw with the toes hanging, reaches forward and
    sets it down heel first."""
    def target(leg, t):
        ph = (t / period - phases[leg]) % 1.0
        if ph < duty:
            u = ph / duty
            dz = -stride / 2 + stride * u + shift
            pitch = heel * (1 - smooth(u / 0.18)) if u < 0.18 else toe * smooth((u - 0.7) / 0.3) if u > 0.7 else 0.0
            return dz, 0.0, pitch
        u = (ph - duty) / (1 - duty)
        dz = stride / 2 - stride * smooth(u) + shift
        dy = lift[leg] * math.sin(math.pi * u) ** 0.8
        pitch = toe + (heel - toe) * smooth(u)
        return dz, dy, pitch
    return target


def _vault(c: dict, period: float, gait, phases, duty: float, steps: int = 24, reach: float = 12.9) -> None:
    """Body height and pitch of a walk from its stance legs (inverted pendulum): the shoulders and
    hips ride as high as the planted legs allow nearly straight, so the trunk rises over each
    supporting leg and dips between steps instead of crouching on bent legs. Adds to the authored
    body keys, in place."""
    rot = Sampler({"bones": {"b": c["body"]}})
    pos_k, rot_k, raw = {}, {}, []
    for i in range(steps + 1):
        t = period * i / steps
        need = {}
        for pair in ("front", "back"):
            vals = []
            for leg, ph0 in phases.items():
                if pair in leg and (t / period - ph0) % 1.0 < duty:
                    dz, dy, pitch = gait(leg, t)
                    vals.append(math.sqrt(max(0.0, reach ** 2 - dz ** 2)) - 13.0 + dy)
            need[pair] = min(vals) if vals else 0.0
        raw.append((t, need["back"], need["front"]))
    n = len(raw) - 1                                     # cyclic smoothing: no jolt when a paw lands
    sm = [(raw[i][0], *[sum(raw[(i + k) % n][j] * w for k, w in ((-2, 1), (-1, 2), (0, 3), (1, 2), (2, 1))) / 9
                         for j in (1, 2)]) for i in range(n)]
    sm.append((raw[-1][0], sm[0][1], sm[0][2]))
    for t, back, front in sm:
        base = rot(t)["b"]
        pitch = math.degrees(math.asin(max(-0.3, min(0.3, (back - front) / 14.0))))
        pos_k[t] = [base["position"][0], round(back - 0.15, 3), base["position"][2]]
        rot_k[t] = [base["rotation"][0] + pitch, base["rotation"][1], base["rotation"][2]]
    c["body"]["position"] = kf(pos_k)
    c["body"]["rotation"] = kf(rot_k)


def clips() -> dict:
    # ---- idle (8 s): breathing, the weight shifts slowly from side to side (paws planted), the long
    # neck swings low, the snout sniffs twice, an ear flicks, the stub tail twitches
    ip = 8.0
    idle = {"body": {"scale": cycle(4.0, 12, lambda ph: [1 + 0.012 * wave(ph), 1, 1 + 0.004 * wave(ph)]),
                     "rotation": cycle(ip, 8, lambda ph: [0.5 * wave(2 * ph, 0.25), 0, 1.2 * wave(ph)]),
                     "position": cycle(ip, 8, lambda ph: [0.3 * wave(ph), -0.45 + 0.15 * wave(2 * ph), 0])},
            "hips": {"rotation": cycle(ip, 8, lambda ph: [0, 0, -0.8 * wave(ph, 0.05)])},
            "neck": {"rotation": cycle(ip, 12, lambda ph: [4 * wave(ph, 0.3), 10 * wave(ph), 0])},
            "head": {"rotation": cycle(ip, 12, lambda ph: [3 * wave(2 * ph), 6 * wave(ph, 0.2), 0])},
            "snout": {"rotation": kf({0: [0, 0, 0], 2.0: [0, 0, 0], 2.12: [-4, 0, 0], 2.24: [0, 0, 0],
                                      2.36: [-4, 0, 0], 2.5: [0, 0, 0], 8.0: [0, 0, 0]})},
            "ear_left": {"rotation": kf({0: [0, 0, 0], 5.0: [0, 0, 0], 5.08: [0, 0, -25], 5.2: [0, 0, 6], 5.32: [0, 0, 0], 8.0: [0, 0, 0]})},
            "tail": {"rotation": kf({0: [0, 0, 0], 3.2: [0, 0, 0], 3.3: [0, 12, 0], 3.42: [0, -9, 0], 3.56: [0, 4, 0], 3.7: [0, 0, 0], 8.0: [0, 0, 0]})}}
    _plant(idle, times=[i * ip / 16 for i in range(17)])

    # ---- walk (0.55 s at playback rate 1.0): the bear's lateral four-beat walk (hind left,
    # fore left, hind right, fore right), 60 % stance, plantigrade heel-to-toe roll; the heavy trunk
    # rolls onto the supporting side, the hips waddle against it, the low head swings with the steps.
    # Stride 12.5 px in 0.33 s of stance: the planted soles sweep back at 37.9 px/s = 2.37 blocks/s.
    # LivingPolarBearEntity plays it at ground speed / 2.37 (wander 3.15 b/s -> 1.33, melee chase
    # 4.92 b/s -> 2.08), so the soles stay planted at every speed.
    wp, duty, stride = 0.55, 0.6, 12.5
    phases = {"leg_back_left": 0.0, "leg_front_left": 0.25, "leg_back_right": 0.5, "leg_front_right": 0.75}
    lift = {"leg_front_left": 2.6, "leg_front_right": 2.6, "leg_back_left": 2.2, "leg_back_right": 2.2}
    walk = {"body": {"rotation": cycle(wp, 24, lambda ph: [0.8 * wave(2 * ph, 0.2), 1.5 * wave(ph, 0.1), 2.4 * wave(ph, 0.125)]),
                     "position": cycle(wp, 24, lambda ph: [0.3 * wave(ph, 0.125), -0.5 + 0.25 * wave(2 * ph, 0.0), 0])},
            "hips": {"rotation": cycle(wp, 24, lambda ph: [0, -2.5 * wave(ph, 0.05), -2.5 * wave(ph, 0.375)])},
            "neck": {"rotation": cycle(wp, 24, lambda ph: [3 * wave(2 * ph, 0.15), 7 * wave(ph, 0.2), 0])},
            "head": {"rotation": cycle(wp, 24, lambda ph: [-2.5 * wave(2 * ph, 0.25), -3 * wave(ph, 0.3), 0])},
            "snout": {"rotation": cycle(wp, 12, lambda ph: [0, 0, 0])},
            "ear_left": {"rotation": cycle(wp, 12, lambda ph: [0, 0, -4 * wave(2 * ph, 0.4)])},
            "ear_right": {"rotation": cycle(wp, 12, lambda ph: [0, 0, 4 * wave(2 * ph, 0.4)])},
            "tail": {"rotation": cycle(wp, 12, lambda ph: [0, 8 * wave(ph, 0.35), 0])}}
    gait = _gait(wp, duty, stride, lift, phases, heel=-8.0, toe=26.0, shift=1.0)
    _vault(walk, wp, gait, phases, duty)
    _plant(walk, times=[i * wp / 24 for i in range(25)], targets=gait)

    # ---- run (0.4 s at playback rate 1.0): rotary gallop for the charge (hind left, hind right, fore
    # left, fore right), 20 % stance per paw (a sprinting gallop), two flight phases; the spine bunches
    # and stretches, the head is low and driving. Stride 16 px in 0.08 s of stance: 200 px/s =
    # 12.5 blocks/s at rate 1.0; the sprinting charge (~23.4 b/s) plays it at the entity's clamp.
    rp, rduty, rstride = 0.36, 0.18, 13.0
    rph = {"leg_back_left": 0.0, "leg_back_right": 0.12, "leg_front_left": 0.42, "leg_front_right": 0.54}
    rlift = {k: (4.2 if "front" in k else 3.6) for k in rph}
    run = {"body": {"rotation": cycle(rp, 24, lambda ph: [5 * wave(ph, 0.3), 0, 1.2 * wave(ph, 0.1)]),
                    "position": cycle(rp, 24, lambda ph: [0, -2.6 + 1.0 * max(0.0, wave(2 * ph, -0.47)), 0])},  # rises in both flight phases
           "hips": {"rotation": cycle(rp, 24, lambda ph: [-7 * wave(ph, 0.3), 0, 0])},
           "neck": {"rotation": cycle(rp, 24, lambda ph: [-8 + 5 * wave(ph, 0.55), 0, 0])},
           "head": {"rotation": cycle(rp, 24, lambda ph: [6 - 3 * wave(ph, 0.65), 0, 0])},
           "jaw": {"rotation": cycle(rp, 12, lambda ph: [6 + 4 * wave(ph, 0.6), 0, 0])},
           "ear_left": {"rotation": cycle(rp, 12, lambda ph: [0, 0, 18])},
           "ear_right": {"rotation": cycle(rp, 12, lambda ph: [0, 0, -18])},
           "tail": {"rotation": cycle(rp, 12, lambda ph: [-10 * wave(ph, 0.5), 0, 0])}}
    _plant(run, times=[i * rp / 24 for i in range(25)], targets=_gait(rp, rduty, rstride, rlift, rph, heel=-6.0, toe=16.0))

    # ---- attack (1.0 s; triggered when the bear stands up for its warning, the swing lands ~0.5 s
    # later): rears up on the hind legs (body pivots over the hips, hind paws planted), forepaws
    # raised and spread, jaw wide; then slams both forepaws down at 0.5 s and the head snaps forward
    at = 1.0
    rear = {"body": {"rotation": eased({0: [0, 0, 0], 0.08: [4, 0, 0], 0.3: [-50, 0, 0], 0.4: [-54, 0, 0], 0.5: [3, 0, 0],
                                        0.58: [2, 0, 0], 0.75: [0, 0, 0], at: [0, 0, 0]}),
                     "position": eased({0: [0, 0, 0], 0.08: [0, -0.6, 0], 0.3: [0, -0.6, 0], 0.4: [0, -0.5, 0], 0.5: [0, -0.35, -1.5],
                                        0.62: [0, -0.4, -0.6], 0.8: [0, -0.2, -0.1], at: [0, 0, 0]})},
            "hips": {"rotation": eased({0: [0, 0, 0], 0.08: [-2, 0, 0], 0.3: [42, 0, 0], 0.4: [45, 0, 0], 0.5: [-5, 0, 0],
                                        0.62: [-1, 0, 0], at: [0, 0, 0]})},
            "neck": {"rotation": eased({0: [0, 0, 0], 0.08: [4, 0, 0], 0.3: [12, 0, 0], 0.4: [10, 0, 0], 0.5: [-10, 0, 0],
                                        0.62: [-4, 0, 0], 0.8: [2, 0, 0], at: [0, 0, 0]})},
            "head": {"rotation": eased({0: [0, 0, 0], 0.3: [22, 0, 0], 0.42: [20, 0, 0], 0.52: [-6, 0, 0], 0.7: [2, 0, 0], at: [0, 0, 0]})},
            "jaw": {"rotation": eased({0: [0, 0, 0], 0.12: [10, 0, 0], 0.3: [30, 0, 0], 0.44: [32, 0, 0], 0.52: [14, 0, 0],
                                       0.7: [4, 0, 0], at: [0, 0, 0]})},
            "tail": {"rotation": eased({0: [0, 0, 0], 0.3: [-12, 0, 0], 0.5: [8, 0, 0], 0.7: [-3, 0, 0], at: [0, 0, 0]})}}
    for side, s in (("left", 1), ("right", -1)):
        rear[f"leg_front_{side}"] = {"rotation": eased({0: [0, 0, 0], 0.08: [0, 0, 0], 0.3: [-20, 0, s * -10], 0.42: [-58, 0, s * -16],
                                                        0.5: [14, 0, 0]})}
        rear[f"leg_front_{side}_lower"] = {"rotation": eased({0: [0, 0, 0], 0.08: [0, 0, 0], 0.3: [35, 0, 0], 0.42: [24, 0, 0], 0.5: [20, 0, 0]})}
        rear[f"paw_front_{side}"] = {"rotation": eased({0: [0, 0, 0], 0.08: [0, 0, 0], 0.3: [30, 0, 0], 0.42: [-22, 0, 0], 0.5: [0, 0, 0]})}
    fore = ("leg_front_left", "leg_front_right")
    _plant(rear, legs=("leg_back_left", "leg_back_right"))
    _plant(rear, legs=fore, times=[t for t in key_times(rear) if t <= 0.08 or t >= 0.5])
    lift_clear(_rig(), rear, [LEGS[k][1] for k in fore], at, step=1 / 60)

    # ---- charge (0.7 s; triggered at the impact of the gallop, POLAR_BEAR_CHARGE roars with it):
    # the forepaws fly up (0.05 s) and slam into the target with the head at 0.13 s, the body
    # rebounds and settles; hind paws stay planted
    ch = 0.7
    charge = {"body": {"rotation": eased({0: [0, 0, 0], 0.05: [-7, 0, 0], 0.13: [5, 0, 0], 0.26: [-1.5, 0, 0], 0.42: [1.5, 0, 0], ch: [0, 0, 0]}),
                       "position": eased({0: [0, 0, 0], 0.05: [0, -0.3, -0.8], 0.13: [0, -0.45, -2.0], 0.26: [0, -0.3, 0.3], 0.42: [0, -0.2, 0], ch: [0, 0, 0]})},
              "hips": {"rotation": eased({0: [0, 0, 0], 0.05: [5, 0, 0], 0.13: [-6, 0, 0], 0.26: [3, 0, 0], ch: [0, 0, 0]})},
              "neck": {"rotation": eased({0: [0, 0, 0], 0.05: [-8, 0, 0], 0.13: [6, 0, 0], 0.26: [-10, 0, 0], 0.42: [-2, 0, 0], ch: [0, 0, 0]})},
              "head": {"rotation": eased({0: [0, 0, 0], 0.13: [3, 0, 0], 0.28: [-8, 0, 0], 0.46: [0, 0, 0], ch: [0, 0, 0]})},
              "jaw": {"rotation": eased({0: [0, 0, 0], 0.05: [20, 0, 0], 0.13: [30, 0, 0], 0.32: [26, 0, 0], 0.52: [6, 0, 0], ch: [0, 0, 0]})},
              "tail": {"rotation": eased({0: [0, 0, 0], 0.05: [-8, 0, 0], 0.17: [10, 0, 0], 0.32: [-4, 0, 0], ch: [0, 0, 0]})}}
    for side, s in (("left", 1), ("right", -1)):
        charge[f"leg_front_{side}"] = {"rotation": eased({0: [0, 0, 0], 0.05: [-52, 0, s * -6], 0.13: [8, 0, 0]})}
        charge[f"leg_front_{side}_lower"] = {"rotation": eased({0: [0, 0, 0], 0.05: [40, 0, 0], 0.13: [25, 0, 0]})}
        charge[f"paw_front_{side}"] = {"rotation": eased({0: [0, 0, 0], 0.05: [-14, 0, 0], 0.13: [0, 0, 0]})}
    _plant(charge, legs=("leg_back_left", "leg_back_right"))
    _plant(charge, legs=fore, times=[t for t in key_times(charge) if t >= 0.13 or t == 0])
    lift_clear(_rig(), charge, [LEGS[k][1] for k in fore], ch, step=1 / 60)

    # ---- hurt (0.4 s): recoils from the blow, head jerks up and away, jaw opens with the hurt growl
    hurt = {"body": {"rotation": eased({0: [0, 0, 0], 0.07: [-3, 4, 1], 0.2: [1.5, -2, -0.5], 0.4: [0, 0, 0]}),
                     "position": eased({0: [0, 0, 0], 0.07: [0, -0.6, 0.6], 0.2: [0, -0.4, -0.2], 0.4: [0, 0, 0]})},
            "neck": {"rotation": eased({0: [0, 0, 0], 0.07: [-12, -8, 0], 0.2: [4, 4, 0], 0.4: [0, 0, 0]})},
            "head": {"rotation": eased({0: [0, 0, 0], 0.09: [-6, 0, -5], 0.22: [2, 0, 2], 0.4: [0, 0, 0]})},
            "jaw": {"rotation": eased({0: [0, 0, 0], 0.07: [22, 0, 0], 0.24: [6, 0, 0], 0.4: [0, 0, 0]})},
            "ear_left": {"rotation": eased({0: [0, 0, 0], 0.07: [0, 0, 20], 0.3: [0, 0, 0], 0.4: [0, 0, 0]})},
            "ear_right": {"rotation": eased({0: [0, 0, 0], 0.07: [0, 0, -20], 0.3: [0, 0, 0], 0.4: [0, 0, 0]})}}
    _plant(hurt)

    # ---- death (1.0 s, removed at 20 ticks; hold): staggers, the forelegs give way, rolls onto its
    # side, hits the ground at 0.65 s, a small bounce, lies still with the head down
    d = {0: 0, 0.2: -5, 0.42: 40, 0.65: 92, 0.76: 86, 0.88: 90, 1.0: 90}
    death = {"root": {"rotation": eased({t: [0, 0, r] for t, r in d.items()}, 1),
                      "position": kf({0: [0, 0, 0], 1.0: [0, 0, 0]})},   # fitted to the ground by lift_root
             "body": {"rotation": eased({0: [0, 0, 0], 0.2: [8, 0, 0], 0.65: [2, 0, 0], 1.0: [2, 0, 0]})},
             "neck": {"rotation": eased({0: [0, 0, 0], 0.15: [-14, 0, 0], 0.45: [6, 0, 0], 0.7: [22, 0, 0], 0.8: [16, 0, 0], 1.0: [20, 0, 0]})},
             "head": {"rotation": eased({0: [0, 0, 0], 0.15: [-8, 0, 0], 0.7: [10, 0, 0], 1.0: [8, 0, 0]})},
             "jaw": {"rotation": eased({0: [0, 0, 0], 0.15: [24, 0, 0], 0.6: [10, 0, 0], 1.0: [8, 0, 0]})}}
    for side, s in (("left", 1), ("right", -1)):
        death[f"leg_front_{side}"] = {"rotation": eased({0: [0, 0, 0], 0.2: [10, 0, 0], 0.5: [-10, 0, s * 4], 1.0: [-18, 0, s * 6]})}
        death[f"leg_front_{side}_lower"] = {"rotation": eased({0: [0, 0, 0], 0.2: [30, 0, 0], 0.6: [14, 0, 0], 1.0: [18, 0, 0]})}
        death[f"leg_back_{side}"] = {"rotation": eased({0: [0, 0, 0], 0.2: [-4, 0, 0], 0.5: [10, 0, s * 3], 1.0: [16, 0, s * 5]})}
        death[f"leg_back_{side}_lower"] = {"rotation": eased({0: [0, 0, 0], 0.5: [-10, 0, 0], 1.0: [-14, 0, 0]})}
    lift_root(_rig(), death, 1.0)
    death = {**clip(1.0, death), "loop": "hold_on_last_frame"}

    return close_ends({"idle": clip(ip, idle, loop=True), "walk": clip(wp, walk, loop=True), "run": clip(rp, run, loop=True),
            "attack": clip(at, rear), "charge": clip(ch, charge), "hurt": clip(0.4, hurt), "death": death})


SPEC = {
    "name": "Living Polar Bear", "name_de": "Lebendiger Eisbär", "faction": "Living",
    "summary": "Vanilla-Eisbär im echten Körperbau: langer Hals, hohe Hüfte, Schneeschuh-Pfoten. Stürmt im Galopp heran (Sprintangriff) und richtet sich zum Prankenhieb auf.",
    "abilities": ["Sprintangriff: Galopp, Aufprall mit 1,5-fachem Schaden und Rückstoss", "Aufrichten und Prankenhieb",
                  "Zottiges Fell mit Überzug-Schicht"],
    "sounds": ["polar_bear/ambient", "polar_bear/hurt", "polar_bear/death"], "triggers": ["charge"],
    "bones": bones, "clips": clips, "scale": 1.0, "bounds": (3, 2.5),
    "density": D,  # 2 texels per model pixel: room for fur locks, eye rim and nose shape
    "min_contrast": (55, "white fur: vanilla polarbear.png itself measures p5-p95 = 32.9"),
    "materials": [("*", surface_material(_paint))],
}
