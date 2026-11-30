"""Helping Allay: a guardian version of the vanilla allay.

Hitbox 0.95 x 0.90. Support companion: reveal, shield, heal, bond, teleport actions.
Build (faces -Z, model left = +X): the vanilla allay silhouette - a big 5x5x5 head on a slim
3x4x2 tunic body, thin 1 px arms hanging from the shoulders - with a golden circlet (an inflated
band round the head) carrying a small violet gem over the brow, a violet gem pendant on a gold
chain at the chest, a wispy tail that tapers in three steps (3x2 -> 2x2 -> 1x2) and two pairs of
long lacewing wings (zero-thickness planes).
Texture: vanilla texel density (1 texel per model pixel); the face, both gems and the wings use
2 texels per pixel so the eyes, the gem facets and the wing net can be drawn. Painted deliberately
(no per-texel noise): soft light from above (lit tops, darker undersides), a brighter core down the
middle of every body part, two tall pale glowing eyes with a top highlight and no dark sockets,
lilac cheek dots, translucent wisps that fade towards the tail tip, lacewing membranes with a bright
leading vein, fanning long veins and a staggered ladder of cross veins plus a lilac pterostigma.
Glowmask: eyes, gems and hands at full strength, the bright core of the body and the wing veins
dimmed for a subtle inner glow. The entity renders translucent (umrTranslucent). The ``body`` bone
keeps its name: HelpingAllayEntity carries the held item in front of the chest
(HeldItemAnchor.carried on "body").
"""
from __future__ import annotations

import copy
import math

from surface import hexc, texels
from umr_mob import Bone, box, clip, cycle, kf, mirror, to_geo_hd, wave
from mobs._slime import track as _track

# blue-cyan spirit, dark -> light
BODY = ["#173f7a", "#1f5fa6", "#2b86cc", "#3fb0e4", "#6fd6f2", "#b6f2ff"]
EYE = ["#a6ecfa", "#e4fcff", "#ffffff"]
CHEEK = "#b9b0ff"
GOLD = ["#7a4c10", "#c08a24", "#f0c048", "#fff0a0"]
GEM = ["#3c1670", "#7a34c4", "#b070f0", "#ecd0ff"]
WING_MEMBRANE = ["#8fe6ff", "#bff2ff"]
WING_VEIN = "#dcf8ff"
WING_EDGE = "#ffffff"
WING_STIGMA = "#c7a6ff"

TAIL_REST = {"tail": 8, "tail_mid": 12, "tail_tip": 16}  # the wisp trails slightly backwards
ARM_REST_Z = -10
FORE_REST = (0, -25, 0)
HIND_REST = (0, -38, -6)


def bones() -> list[Bone]:
    core = [
        Bone("root", None, (0, 0, 0)),
        Bone("body", "root", (0, 8, 0), cubes=[box(-1.5, 6, -1, 3, 4, 2)]),
        Bone("pendant", "body", (0, 7.5, -1), cubes=[box(-0.5, 7, -1.6, 1, 1, 1)]),
        Bone("head", "body", (0, 10, 0), cubes=[box(-2.5, 10, -2.5, 5, 5, 5)]),
        Bone("circlet", "head", (0, 14, 0), cubes=[box(-2.5, 13.75, -2.5, 5, 1, 5, inflate=0.12)]),
        Bone("circlet_gem", "circlet", (0, 14.25, -2.6), cubes=[box(-0.5, 13.75, -3.05, 1, 1, 1)]),
        Bone("tail", "body", (0, 6, 0), (TAIL_REST["tail"], 0, 0), cubes=[box(-1.5, 4, -1, 3, 2, 2)]),
        Bone("tail_mid", "tail", (0, 4, 0), (TAIL_REST["tail_mid"], 0, 0), cubes=[box(-1, 2, -0.5, 2, 2, 1)]),
        Bone("tail_tip", "tail_mid", (0, 2, 0), (TAIL_REST["tail_tip"], 0, 0), cubes=[box(-0.5, 0, -0.5, 1, 2, 1)]),
    ]
    left = [
        Bone("arm_left", "body", (2, 9.5, 0), (0, 0, ARM_REST_Z), cubes=[box(1.5, 7.5, -0.5, 1, 2, 1)]),
        Bone("arm_left_lower", "arm_left", (2, 7.5, 0), cubes=[box(1.5, 5.5, -0.5, 1, 2, 1)]),
        # lacewing: a long forewing and a slightly shorter hindwing below it, both see-through
        Bone("wing_left", "body", (0.5, 9.5, 1), FORE_REST, cubes=[box(0.5, 7, 1, 0, 7, 12)]),
        Bone("wing_left_low", "body", (0.5, 8.5, 1), HIND_REST, cubes=[box(0.5, 4.5, 1, 0, 5, 10)]),
    ]
    return core + left + mirror(left)


FACE_DENSITY = {"head:north": 2, "pendant:north": 2, "circlet_gem:north": 2,
                **{f"wing_{s}{part}:{f}": 2 for s in ("left", "right") for part in ("", "_low") for f in ("east", "west")}}


def post_geo(geo: dict) -> None:
    """Vanilla texel density with per-face UVs (the build only uses per-face UVs above density 1,
    the surface painter needs them); the face, gems and wings get 2 texels per pixel."""
    hd = to_geo_hd(bones(), "geometry.helping_allay", 1, bounds=(1.5, 1.5), sizes=(64, 128, 256),
                   face_density=FACE_DENSITY)
    geo.clear()
    geo.update(hd)


# ---------------------------------------------------------------------------------------- paint
_FACE = {(0, 0, -1): "north", (0, 0, 1): "south", (1, 0, 0): "west", (-1, 0, 0): "east",
         (0, 1, 0): "up", (0, -1, 0): "down"}
FACE_BASE = {"up": 4, "north": 3, "east": 2.6, "west": 2.6, "south": 2.2, "down": 1}


def _dim(c, f=0.5):
    return int(c[0] * f), int(c[1] * f), int(c[2] * f), 255


def _spirit(bone, face, i, j, w, h, alpha=255, top_lit=True, bottom_ao=False):
    """Soft spirit flesh: lit from above, a brighter core down the middle of the part."""
    lvl = FACE_BASE[face]
    if face in ("north", "south", "east", "west"):
        if j == 0 and top_lit:
            lvl += 1
        elif j == h - 1 and bottom_ao:
            lvl -= 1
        if w >= 3 and face in ("north", "south") and abs(i - (w - 1) / 2) < w / 4:
            lvl += 1  # bright inner core
    elif face == "up" and w >= 3 and abs(i - (w - 1) / 2) < w / 4 and abs(j - (h - 1) / 2) < h / 4:
        lvl += 1
    k = max(0, min(len(BODY) - 1, round(lvl)))
    col = hexc(BODY[k], alpha)
    return (col, _dim(col, 0.4)) if k >= 4 else col


def _head(face, i, j, w, h):
    if face == "north":  # 10 x 10 texels
        ax = i if i >= 5 else 9 - i  # mirrored: 5 = centre, 9 = outer edge
        if 4 <= j <= 6 and ax in (6, 7):  # two tall eyes, 2 x 3 each, highlight on the outer top
            if j == 4:
                return (hexc(EYE[2]), hexc(EYE[2]))
            if j == 5:
                return (hexc(EYE[1]), hexc(EYE[1]))
            return (hexc(EYE[0]), hexc(EYE[0]))
        if j == 7 and ax == 8:
            return hexc(CHEEK)
        if j <= 1:
            return hexc(BODY[4])
        if j == 9:
            return hexc(BODY[3])
        if ax == 9:
            return hexc(BODY[3])
        if 3 <= j <= 8 and ax <= 7:  # the soft, lighter face
            return hexc(BODY[4])
        return hexc(BODY[3])
    if face == "up":
        return hexc(BODY[5] if j == 0 else BODY[4])  # lit front rim
    if face == "down":
        return hexc(BODY[2] if 1 <= i <= 3 and 1 <= j <= 3 else BODY[1])
    # sides and back of the head: lit top row, soft middle, a darker chin row
    if j == 0:
        return hexc(BODY[4])
    if j == h - 1:
        return hexc(BODY[2])
    return hexc(BODY[3] if face != "south" or j <= 2 else BODY[2])


def _gold(face, i, j, w, h):
    if face == "up":
        return hexc(GOLD[2])
    if face == "down":
        return hexc(GOLD[0])
    # a smooth polished band, one glint per side
    glint = {"north": (1, 3), "south": (2,), "east": (1,), "west": (3,)}[face]
    return hexc(GOLD[3] if i in glint else GOLD[2])


def _gem(face, i, j, w, h):
    if face == "north" and w == 2:  # 2 x 2 facets: light from the upper left
        col = [[GEM[3], GEM[2]], [GEM[2], GEM[1]]][j][i]
        return (hexc(col), hexc(col))
    if face == "up":
        return (hexc(GEM[2]), _dim(hexc(GEM[2]), 0.6))
    if face == "down":
        return hexc(GEM[0])
    return (hexc(GEM[1]), _dim(hexc(GEM[1]), 0.6))


def _body(face, i, j, w, h):
    if face == "north":  # 3 x 4: gold chain from both shoulders down to the pendant
        if (j == 0 and i in (0, 2)) or (j == 1 and i == 1):
            return hexc(GOLD[2] if j == 0 else GOLD[3])
    if face in ("east", "west", "south") and j == 0:
        return hexc(BODY[4])
    return _spirit("body", face, i, j, w, h)


def _arm(bone, face, i, j, w, h):
    lower = bone.endswith("_lower")
    if lower and (face == "down" or j == h - 1):  # glowing little hands
        col = hexc(BODY[4])
        return (col, _dim(col, 0.6))
    if face == "up":
        return hexc(BODY[4])
    if face == "down":
        return hexc(BODY[2])
    lvl = 3 if face in ("north", "west", "east") else 2
    if j == 0 and not lower:
        lvl += 1
    return hexc(BODY[lvl])


TAIL_ALPHA = {"tail": (235, 205), "tail_mid": (190, 150), "tail_tip": (130, 80)}


def _tail(bone, face, i, j, w, h):
    top, bottom = TAIL_ALPHA[bone]
    a = top if j < h / 2 or face == "up" else bottom
    if face == "down":
        a = bottom
    if bone == "tail_tip":  # the wisp's end glows palest
        col = hexc(BODY[5] if j == h - 1 or face == "down" else BODY[4], a)
        return (col, _dim(col, 0.45))
    lvl = FACE_BASE[face] + (0.6 if bone == "tail_mid" else 0)
    if face in ("north", "south") and w >= 3 and i == 1:
        lvl += 1
    k = max(0, min(5, round(lvl)))
    col = hexc(BODY[k], a)
    return (col, _dim(col, 0.4)) if k >= 4 else col


# Wing outline in the wing plane: u runs from the root backwards (px), v is the height. The leading
# edge (top) runs straight like a lacewing's costa, the trailing edge is curved; veins run along
# straight texel rows so they stay clean lines instead of pixel stairs.
FORE = dict(length=12.0, top=12.0, depth=4.6)
HIND = dict(length=10.0, top=8.8, depth=3.8)


def _wing(bone, p):
    """Lacewing wing, clearly see-through: pale cyan-white membrane at low alpha; only the veins
    are nearly opaque - a white costa and outline, two long veins, a calm ladder of costal cross
    veins every 2 px and two cross veins in the main field (large cells), a small lilac
    pterostigma near the tip. The entity renders translucent, so the membrane shows what is
    behind it."""
    s = HIND if bone.endswith("_low") else FORE
    u = p[2] - 1.0
    if not 0 <= u <= s["length"]:
        return None
    t = u / s["length"]
    # straight leading edge, dropping only at the narrow root and round at the tip
    top = s["top"] - 1.2 * max(0.0, 1 - t / 0.15) - 2.2 * max(0.0, (t - 0.82) / 0.18) ** 2
    bottom = s["top"] - s["depth"] * (math.sin(math.pi * min(1.0, t ** 0.8)) ** 0.7) - 0.4 * (1 - t)
    y = p[1]
    if not bottom <= y <= top or top - bottom < 0.45:
        return None
    col_u = math.floor(u * 2)  # texel column along the wing (2 texels per pixel)
    row = math.floor((s["top"] - y) * 2)  # texel row below the leading edge line
    vein = lambda a: (hexc(WING_VEIN, a), _dim(hexc(WING_VEIN), 0.3))
    if y > top - 0.5 or t > 0.97:  # costa and the rounded tip
        return (hexc(WING_EDGE, 230), _dim(hexc(WING_VEIN), 0.45))
    if y < bottom + 0.5:  # fine trailing outline
        return vein(200)
    if row == 3 and t > 0.08:  # subcosta: closes the costal field
        return vein(215)
    if row in (1, 2):  # costal field: the lacewing ladder, one cross vein every 2 px
        if 0.6 < t < 0.75:
            return (hexc(WING_STIGMA, 215), _dim(hexc(WING_STIGMA), 0.6))  # pterostigma
        if col_u % 4 == 1 and 0.1 < t < 0.9:
            return vein(200)
        return hexc(WING_MEMBRANE[1], 85)
    if row == 6 and 0.15 < t < 0.9:  # radial sector, ends before the tip
        return vein(205)
    n = int(s["length"] * 2)
    if col_u in (round(n * 0.4), round(n * 0.7)) and row > 3:  # two cross veins: large calm cells
        return vein(200)
    return hexc(WING_MEMBRANE[0] if t < 0.4 else WING_MEMBRANE[1], 100 if t < 0.4 else 75)


def _paint(bone, face, i, j, w, h, p):
    if bone.startswith("wing_"):
        return _wing(bone, p)
    if bone == "head":
        return _head(face, i, j, w, h)
    if bone == "circlet":
        return _gold(face, i, j, w, h)
    if bone in ("circlet_gem", "pendant"):
        return _gem(face, i, j, w, h)
    if bone == "body":
        return _body(face, i, j, w, h)
    if bone.startswith("arm_"):
        return _arm(bone, face, i, j, w, h)
    if bone.startswith("tail"):
        return _tail(bone, face, i, j, w, h)
    return hexc(BODY[3])


def _material(painter, cube, name):
    for tx, ty, point, normal in texels(cube):
        face = _FACE[tuple(normal)]
        uv = cube["uv"][face]
        i, j = tx - int(uv["uv"][0]), ty - int(uv["uv"][1])
        w, h = int(uv["uv_size"][0]), int(uv["uv_size"][1])
        out = _paint(name, face, i, j, w, h, point)
        if out is None:
            continue
        colour, glow = (out if isinstance(out[0], tuple) else (out, None))
        painter.img.putpixel((tx, ty), colour)
        if glow:
            painter.glow.putpixel((tx, ty), glow)


# ---------------------------------------------------------------------------------------- clips
def _eased(points: list, step: float = 0.025) -> dict:
    """Eased key poses (t, value, ease) -> dense linear keys (see mobs/_slime.track)."""
    return kf(_track(points, step))


def clips() -> dict:
    """Full poses (clips_absolute). Timing matches HelpingAllayEntity: reveal 18 ticks, shield 28, heal 26,
    bond 24/18, teleport 10; each ability sound starts on the trigger tick, so every clip puts its
    accent on the sound's peak (reveal ~0.1 s, shield ~0.22 s, heal ~0.25 s, bond ~0.3 s, return ~0.08 s)."""
    tail_rest = lambda b: TAIL_REST[b]

    def flutter(period: float, amp: float, arms_forward: float = -18) -> dict:
        out = {}
        for side, s in (("left", 1), ("right", -1)):
            # hovering insects beat in a figure eight: sweep forward and back, the wing twists at
            # each turn; the hindwing leads the forewing by about a quarter beat (like lacewings)
            out[f"wing_{side}"] = {"rotation": cycle(period, 12, lambda ph, s=s: [
                0, s * (FORE_REST[1] - amp * wave(ph)), -s * 6 * wave(2 * ph, 0.25)])}
            out[f"wing_{side}_low"] = {"rotation": cycle(period, 12, lambda ph, s=s: [
                0, s * (HIND_REST[1] - amp * 0.85 * wave(ph, 0.25)), s * (HIND_REST[2] - 5 * wave(2 * ph, 0.5))])}
        # hover bob over four beats; the body tips a little against the bob and the head lags it,
        # the wisp tail and the arms trail further behind (overlapping action)
        out["root"] = {"position": cycle(period * 4, 8, lambda ph: [0, 0.8 * wave(ph), 0])}
        out["body"] = {"rotation": cycle(period * 4, 8, lambda ph: [-2 * wave(ph, -0.15), 0, 0])}
        for k, b in enumerate(("tail", "tail_mid", "tail_tip")):
            out[b] = {"rotation": cycle(period * 4, 8, lambda ph, b=b, k=k: [
                tail_rest(b) + (6 + 4 * k) * wave(ph, -0.12 * (k + 1)), 0, (4 + 3 * k) * wave(ph, 0.25 - 0.12 * k)])}
        out["head"] = {"rotation": cycle(period * 8, 8, lambda ph: [3 * wave(ph, 0.3) + 1.5 * wave(2 * ph, -0.2), 8 * wave(ph), 3 * wave(ph, 0.6)])}
        # arms rest a little forward, cradling what the allay carries in front of its chest
        out["arm_left"] = {"rotation": cycle(period * 4, 8, lambda ph: [arms_forward + 5 * wave(ph, -0.1), 0, ARM_REST_Z])}
        out["arm_right"] = {"rotation": cycle(period * 4, 8, lambda ph: [arms_forward + 5 * wave(ph, -0.15), 0, -ARM_REST_Z])}
        out["arm_left_lower"] = {"rotation": cycle(period * 4, 8, lambda ph: [-12 + 4 * wave(ph, -0.2), 0, 0])}
        out["arm_right_lower"] = {"rotation": cycle(period * 4, 8, lambda ph: [-12 + 4 * wave(ph, -0.25), 0, 0])}
        return out

    idle = flutter(0.4, 24)
    fly = flutter(0.25, 32, arms_forward=10)
    fly["body"] = {"rotation": cycle(1.0, 8, lambda ph: [14 - 2 * wave(ph, -0.15), 0, 0])}
    fly["tail"]["rotation"] = cycle(1.0, 8, lambda ph: [tail_rest("tail") + 14 + 5 * wave(ph), 0, 4 * wave(ph, 0.25)])
    fly["tail_mid"]["rotation"] = cycle(1.0, 8, lambda ph: [tail_rest("tail_mid") + 10 + 8 * wave(ph, -0.15), 0, 6 * wave(ph, 0.1)])
    fly["tail_tip"]["rotation"] = cycle(1.0, 8, lambda ph: [tail_rest("tail_tip") + 10 + 12 * wave(ph, -0.3), 0, 8 * wave(ph, -0.05)])

    rest_l, rest_r = [0, 0, ARM_REST_Z], [0, 0, -ARM_REST_Z]
    fore = lambda s: [0, s * FORE_REST[1], 0]
    hind = lambda s: [0, s * HIND_REST[1], s * HIND_REST[2]]
    zero = [0, 0, 0]

    def sym(name: str, pts_left: list) -> dict:
        """Left track as given, right track mirrored (Y and Z negated)."""
        right = [(p[0], [p[1][0], -p[1][1], -p[1][2]], *p[2:]) for p in pts_left]
        return {f"{name}_left": {"rotation": _eased(pts_left)}, f"{name.replace('_left', '')}_right": {"rotation": _eased(right)}}

    def arms(pts: list, lower: list) -> dict:
        out = sym("arm", pts)
        out.update({"arm_left_lower": {"rotation": _eased(lower)},
                    "arm_right_lower": {"rotation": _eased([(p[0], [p[1][0], -p[1][1], -p[1][2]], *p[2:]) for p in lower])}})
        return out

    def shimmer(pts: list, t0: float, t1: float, amp: float, period: float = 0.12) -> list:
        """Add a fast wing tremble (Y) between two held keys so a held wing never freezes."""
        base = {p[0]: p for p in pts}
        hold = base[t0][1]
        n = int((t1 - t0) / period)
        extra = [(round(t0 + (i + 0.5) * period, 4), [hold[0], hold[1] + amp * (1 if i % 2 == 0 else -1), hold[2]], "io")
                 for i in range(n)]
        return sorted(pts + extra, key=lambda p: p[0])

    # Reveal (0.9 s): gather (crouch, arms in) -> fling both arms up into a wide V with the wings
    # flared on the sound's sparkle -> scan left, scan right -> settle.
    R = 0.9
    reveal = arms([(0, rest_l), (0.1, [-20, 0, -4], "out"), (0.23, [-155, 0, 44], "io"), (0.28, [-148, 0, 40]),
                   (0.66, [-150, 0, 44]), (R, rest_l, "io")],
                  [(0, zero), (0.1, [-30, 0, 0], "out"), (0.22, [0, 0, 14], "out"), (0.3, [-6, 0, 8]), (0.66, [0, 0, 10]), (R, zero)])
    for side, s in (("left", 1), ("right", -1)):
        reveal[f"wing_{side}"] = {"rotation": _eased([(0, fore(s)), (0.1, [0, s * -10, 0], "out"),
                                                      (0.24, [0, s * -72, -s * 16], "out"), (0.3, [0, s * -64, -s * 12]),
                                                      (0.66, [0, s * -68, -s * 14]), (R, fore(s))])}
        reveal[f"wing_{side}_low"] = {"rotation": _eased([(0, hind(s)), (0.12, [0, s * -24, s * -4], "out"),
                                                          (0.27, [0, s * -80, s * 6], "out"), (0.33, [0, s * -72, s * 4]),
                                                          (0.66, [0, s * -76, s * 6]), (R, hind(s))])}
    reveal["head"] = {"rotation": _eased([(0, zero), (0.1, [10, 0, 0], "out"), (0.22, [-8, 0, 0], "out"),
                                          (0.38, [-6, -38, 4]), (0.46, [-6, -36, 4]), (0.6, [-6, 38, -4]),
                                          (0.68, [-6, 36, -4]), (R, zero)])}
    reveal["root"] = {"position": _eased([(0, zero), (0.1, [0, -0.8, 0], "out"), (0.24, [0, 1.2, 0], "out"),
                                          (0.4, [0, 0.8, 0]), (R, zero)])}

    # Shield (1.4 s): pull the wings back and the arms in (anticipation) -> both wing pairs snap
    # forward round the allay like a cloak on the sound's peak (~0.22 s) with a small overshoot ->
    # hold with a fast tremble -> release.
    S = 1.4
    shield = arms([(0, rest_l), (0.1, [10, 0, -4], "out"), (0.22, [-95, 0, -72], "io"), (0.3, [-88, 0, -70]),
                   (1.05, [-90, 0, -74]), (S, rest_l, "io")],
                  [(0, zero), (0.1, [-20, 0, 0], "out"), (0.22, [-10, 0, 0]), (1.05, [-10, 0, 0]), (S, zero)])
    for side, s in (("left", 1), ("right", -1)):
        shield[f"wing_{side}"] = {"rotation": _eased(shimmer(
            [(0, fore(s)), (0.1, [0, s * -8, 0], "out"), (0.21, [0, s * -88, 0], "in"), (0.28, [0, s * -80, 0], "out"),
             (1.05, [0, s * -80, 0]), (S, fore(s), "io")], 0.28, 1.05, s * -4))}
        shield[f"wing_{side}_low"] = {"rotation": _eased(shimmer(
            [(0, hind(s)), (0.12, [0, s * -20, s * -6], "out"), (0.24, [0, s * -94, s * -4], "in"),
             (0.31, [0, s * -88, s * -4], "out"), (1.05, [0, s * -88, s * -4]), (S, hind(s), "io")], 0.31, 1.05, s * 3))}
    shield["head"] = {"rotation": _eased([(0, zero), (0.1, [-6, 0, 0], "out"), (0.22, [8, 0, 0], "out"),
                                          (1.05, [6, 0, 0]), (S, zero)])}
    shield["root"] = {"position": _eased([(0, zero), (0.1, [0, 0.5, 0.5], "out"), (0.22, [0, -0.4, -0.6], "out"),
                                          (1.05, [0, -0.2, -0.4]), (S, zero)])}

    # Heal (1.3 s): a small dip, then it rises with the arms raised and the wings opened, face turned
    # up, a gentle sway while the light flows, and it sinks back.
    H = 1.3
    heal = arms([(0, rest_l), (0.1, [-15, 0, -6], "out"), (0.3, [-150, 0, 40], "io"), (0.36, [-146, 0, 38]),
                 (0.62, [-152, 0, 46]), (0.95, [-148, 0, 40]), (H, rest_l, "io")],
                [(0, zero), (0.1, [-20, 0, 0], "out"), (0.3, [0, 0, 10], "out"), (0.95, [0, 0, 10]), (H, zero)])
    for side, s in (("left", 1), ("right", -1)):
        heal[f"wing_{side}"] = {"rotation": _eased(shimmer([(0, fore(s)), (0.32, [0, s * -40, -s * 8], "out"),
                                                            (0.95, [0, s * -40, -s * 8]), (H, fore(s))], 0.32, 0.95, s * 6, 0.16))}
        heal[f"wing_{side}_low"] = {"rotation": _eased(shimmer([(0, hind(s)), (0.36, [0, s * -54, s * 0], "out"),
                                                                (0.95, [0, s * -54, s * 0]), (H, hind(s))], 0.36, 0.95, s * -5, 0.16))}
    heal["root"] = {"position": _eased([(0, zero), (0.1, [0, -0.6, 0], "out"), (0.38, [0, 2.2, 0], "out"),
                                        (0.65, [0, 1.8, 0]), (0.95, [0, 2.1, 0]), (H, zero, "io")])}
    heal["head"] = {"rotation": _eased([(0, zero), (0.1, [8, 0, 0], "out"), (0.4, [-25, 0, 0], "out"),
                                        (0.6, [-24, 0, 5]), (0.8, [-24, 0, -5]), (0.95, [-25, 0, 0]), (H, zero)])}

    # Bond (0.9 s): a joyful pirouette - squat and wind up, spin once (ease in-out, a little
    # overshoot), arms flung out by the spin, a hop up in the middle, settle.
    B = 0.9
    bond = {"body": {"rotation": _eased([(0, zero), (0.12, [6, -18, 0], "out"), (0.55, [0, 372, 0], "io"),
                                         (0.66, [0, 356, 0], "io"), (0.76, [0, 361, 0]), (B, [0, 360, 0], "out")])},
            "root": {"position": _eased([(0, zero), (0.12, [0, -0.8, 0], "out"), (0.36, [0, 1.8, 0], "out"),
                                         (0.6, [0, 0.2, 0], "in"), (0.68, [0, -0.3, 0], "out"), (B, zero)])},
            "head": {"rotation": _eased([(0, zero), (0.12, [10, 0, 0], "out"), (0.36, [-14, 0, 0], "out"),
                                         (0.62, [4, 0, 0]), (B, zero)])}}
    bond.update(arms([(0, rest_l), (0.12, [10, 0, -2], "out"), (0.3, [-20, 0, -70], "out"), (0.52, [-15, 0, -65]),
                      (0.68, [0, 0, -20], "io"), (B, rest_l, "out")],
                     [(0, zero), (0.12, [-25, 0, 0], "out"), (0.3, [0, 0, 0]), (0.6, [-5, 0, 0]), (B, zero)]))
    for side, s in (("left", 1), ("right", -1)):
        # the wings fold back during the spin (drag) and flick open as it stops
        bond[f"wing_{side}"] = {"rotation": _eased([(0, fore(s)), (0.15, [0, s * -10, 0], "out"),
                                                    (0.5, [0, s * -6, 0]), (0.62, [0, s * -45, 0], "out"), (B, fore(s))])}
        bond[f"wing_{side}_low"] = {"rotation": _eased([(0, hind(s)), (0.17, [0, s * -18, s * -6], "out"),
                                                        (0.52, [0, s * -16, s * -6]), (0.65, [0, s * -56, s * -2], "out"), (B, hind(s))])}

    # Teleport (0.5 s, played where it arrives, return chime peak ~0.08 s): it pops into being - a
    # squashed flash, stretched rebound, damped wobble.
    teleport = {"root": {"scale": _eased([(0, [1, 1, 1]), (0.06, [1.35, 0.7, 1.35], "out"), (0.15, [0.78, 1.28, 0.78], "io"),
                                          (0.25, [1.1, 0.92, 1.1]), (0.35, [0.97, 1.03, 0.97]), (0.5, [1, 1, 1], "out")])}}
    for side, s in (("left", 1), ("right", -1)):
        teleport[f"wing_{side}"] = {"rotation": _eased([(0, fore(s)), (0.08, [0, s * -60, -s * 10], "out"),
                                                        (0.2, [0, s * -15, 0]), (0.32, [0, s * -32, 0]), (0.5, fore(s))])}
        teleport[f"wing_{side}_low"] = {"rotation": _eased([(0, hind(s)), (0.1, [0, s * -70, s * -2], "out"),
                                                            (0.22, [0, s * -28, s * -6]), (0.34, [0, s * -44, s * -6]), (0.5, hind(s))])}

    # Hurt (0.3 s): the head and body jolt back, arms flinch up, wings flick, settle.
    hurt = {"body": {"rotation": _eased([(0, zero), (0.06, [-12, 10, 4], "out"), (0.16, [4, -5, -2]), (0.3, zero, "out")])},
            "head": {"rotation": _eased([(0, zero), (0.08, [-16, -6, 0], "out"), (0.18, [5, 2, 0]), (0.3, zero, "out")])}}
    hurt.update(arms([(0, rest_l), (0.07, [-50, 0, -30], "out"), (0.18, [-8, 0, -12]), (0.3, rest_l, "out")],
                     [(0, zero), (0.07, [-35, 0, 0], "out"), (0.3, zero, "io")]))
    for side, s in (("left", 1), ("right", -1)):
        hurt[f"wing_{side}"] = {"rotation": _eased([(0, fore(s)), (0.07, [0, s * -55, -s * 12], "out"),
                                                    (0.18, [0, s * -18, 0]), (0.3, fore(s), "out")])}
        hurt[f"wing_{side}_low"] = {"rotation": _eased([(0, hind(s)), (0.09, [0, s * -64, s * 4], "out"),
                                                        (0.2, [0, s * -30, s * -6]), (0.3, hind(s), "out")])}

    # Death (1.0 s, 20 ticks): a jolt, the wings stop and droop, the spirit sinks, then tips over
    # onto its side with a small bounce and lies still (wings folded flat).
    death = {"root": {"rotation": _eased([(0, zero), (0.1, [-8, 0, 0], "out"), (0.45, [8, 0, 8], "io"),
                                          (0.78, [0, 0, 88], "in"), (0.86, [0, 0, 82], "out"), (1.0, [0, 0, 86], "io")]),
                      "position": _eased([(0, zero), (0.1, [0, 0.6, 0], "out"), (0.45, [0, -2.5, 0], "io"),
                                          (0.78, [-8, 2.9, 0], "in"), (0.86, [-8, 3.7, 0], "out"), (1.0, [-8, 3.0, 0], "io")])},
             "head": {"rotation": _eased([(0, zero), (0.1, [-20, 0, 0], "out"), (0.45, [18, 0, 0], "io"),
                                          (0.8, [10, 0, -8], "in"), (1.0, [12, 0, -6])])}}
    death.update(arms([(0, rest_l), (0.1, [-60, 0, -25], "out"), (0.45, [8, 0, -6], "io"), (0.82, [-20, 0, -14], "in"),
                       (1.0, [-12, 0, -12])],
                      [(0, zero), (0.1, [-30, 0, 0], "out"), (0.45, [-4, 0, 0]), (1.0, [-8, 0, 0])]))
    for side, s in (("left", 1), ("right", -1)):
        death[f"wing_{side}"] = {"rotation": _eased([(0, fore(s)), (0.1, [0, s * -60, -s * 10], "out"),
                                                     (0.45, [-18, s * -12, s * 4], "io"), (1.0, [-10, s * -6, 0])])}
        death[f"wing_{side}_low"] = {"rotation": _eased([(0, hind(s)), (0.12, [0, s * -70, s * 2], "out"),
                                                         (0.47, [-20, s * -16, s * -4], "io"), (1.0, [-12, s * -10, s * -4])])}
    for k, b in enumerate(("tail", "tail_mid", "tail_tip")):
        death[b] = {"rotation": _eased([(0, [tail_rest(b), 0, 0]), (0.12 + 0.03 * k, [tail_rest(b) - 15, 0, 0], "out"),
                                        (0.5 + 0.03 * k, [tail_rest(b) + 12 + 6 * k, 0, 0], "io"),
                                        (1.0, [tail_rest(b) + 8, 0, 0])])}

    out = {"idle": clip(1.6, idle, loop=True), "walk": clip(1.0, fly, loop=True),
           "attack": clip(R, reveal), "reveal": clip(R, reveal), "shield": clip(S, shield), "heal": clip(H, heal),
           "bond": clip(B, bond), "teleport": clip(0.5, teleport),
           "hurt": clip(0.3, hurt), "death": clip(1.0, death, loop="hold_on_last_frame")}
    # HelpingAllayEntity plays its actions on the flutter controller (umrActionsBlendIntoLoop):
    # each one ends on the hover loop's first frame, so the wings flow back into the flutter
    from mobs._ease import settle_into_loop
    for name in ("attack", "reveal", "shield", "heal", "bond", "teleport", "hurt"):
        out[name] = copy.deepcopy(out[name])
        settle_into_loop(out[name], out["idle"])
    return out


SPEC = {
    "name": "Helping Allay", "name_de": "Helfender Allay", "faction": "Living",
    "summary": "Treuer Begleitgeist mit Florfliegenflügeln, goldenem Stirnreif und violettem Anhänger: deckt Gefahren auf, schirmt ab, heilt und teleportiert zum Besitzer zurück.",
    "abilities": ["Gefahren aufdecken (Leuchten)", "Schutzschild", "Heilung", "Bindung an Besitzer", "Rück-Teleport"],
    "sounds": ["helping_allay/reveal", "helping_allay/shield", "helping_allay/heal", "helping_allay/return"],
    "triggers": ["reveal", "shield", "heal", "bond", "teleport"],
    "density": 1, "post_geo": post_geo, "bones": bones, "clips": clips, "clips_absolute": True,
    "scale": 1.0, "bounds": (1.5, 1.5),
    "materials": [("*", _material)],
}
