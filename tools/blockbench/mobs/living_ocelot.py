"""Living Ocelot (rework 28.11.2026, vanilla texel density).

Natural reference (Leopardus pardalis): slim muscular wild cat with a small head, rounded ears
(black backs with a white spot), large green-amber eyes with round pupils, white muzzle, chin
and throat, two black cheek stripes running back from the eye corners, a black tear line from
the inner eye corner down the side of the nose, four black stripes along the nape, a tawny-golden
coat with open black-edged rosettes (darker tan centre) in chain-like rows along the flanks,
solid black spots on the legs (black bars on the inner forelegs), a white spotted belly, a
ringed tail with a black tip and a pink-brown nose. The vanilla ocelot stays recognisable
(golden coat, brown-black spotting, green eyes, short square face with a 3 px muzzle).

Build: deep ribcage with a shoulder hump, narrower waist and hips, haunches proud of the hips,
short neck, small head (5x4x5 like vanilla) with cheek ruff, muzzle and a hinged jaw, rounded
ears, forelegs in shoulder / forearm / big paw, hind legs in haunch / hock / paw, six-part tail.
Texture: 1 texel per model pixel; the face (eyes, nose) and the ears carry 2 texels per pixel.
Every marking is placed by hand in the maps below (no per-texel noise).
Faces -Z, model left = +X. Hitbox 1.45 x 0.90, renderer scale 0.8.
"""
from __future__ import annotations

import math

from surface import hexc, surface_material
from umr_mob import Bone, box, clip, cycle, death_topple, hurt_flinch, kf, mirror, natural_quad, strike, to_geo_hd, wave

# ---------------------------------------------------------------- palette (3-6 tones per material)
COAT_HI, COAT, COAT_LO, COAT_SH = "#eebf68", "#dea654", "#c68a42", "#9e6732"
CENTRE = "#b5783a"                       # rosette centre: darker tan
MARK, MARK_SOFT = "#22150d", "#4b2e1b"   # black-brown markings, soft edge where shaded
CREAM, WHITE, WHITE_SH, WHITE_DK = "#efdcb4", "#f8f3e6", "#ddd3ba", "#b9ad92"
NOSE, NOSE_DK, MOUTH = "#c27b69", "#7b473c", "#5a3a2e"
EAR_IN = "#e3b9a4"
IRIS_G, IRIS_A, PUPIL, GLINT = "#78a33a", "#d6a13a", "#110b09", "#fbf7e8"
PAD = "#4a3028"
TAIL = ("tail", "tail_2", "tail_3", "tail_4", "tail_5", "tail_6")
TAIL_LEN = (3, 3, 3, 3, 2, 2)
TAIL_Z = tuple(10 + sum(TAIL_LEN[:i]) for i in range(6))


def bones() -> list[Bone]:
    core = [
        Bone("root", None, (0, 0, 0)),
        # ribcage + shoulder hump (scapulae); hips narrower and a little lower: the waist tucks in
        Bone("body", "root", (0, 12, 0), cubes=[box(-3, 8, -10, 6, 7, 11), box(-2, 14, -9, 4, 2, 4)]),
        Bone("hips", "body", (0, 12, 0), cubes=[box(-2.5, 8.5, 0, 5, 6, 11)]),
        Bone("neck", "body", (0, 13, -9), rotation=(-8, 0, 0), cubes=[box(-2, 10, -13, 4, 5, 5)]),
        Bone("head", "neck", (0, 14, -13), rotation=(8, 0, 0), cubes=[
            box(-3, 12.5, -18, 6, 4, 5),        # skull
            box(-1.5, 12, -19, 3, 2, 2),        # muzzle (whisker pads + nose)
            box(-3.5, 12, -17, 7, 2, 3),        # cheek ruff
        ]),
        Bone("jaw", "head", (0, 12, -16.5), cubes=[box(-1, 11, -18.5, 2, 1, 3)]),
    ]
    for i, name in enumerate(TAIL):
        z = TAIL_Z[i]
        rot = (-34, -8, -4, 6, 10, 8)[i]  # hangs, then curls up at the end (J-curve at rest)
        core.append(Bone(name, "hips" if i == 0 else TAIL[i - 1], (0, 13.5, z), rotation=(rot, 0, 0),
                         cubes=[box(-1, 12.5, z - (1 if i == 0 else 0), 2, 2, TAIL_LEN[i] + (1 if i == 0 else 0))]))
    left = [
        Bone("ear_left", "head", (2, 16.5, -15), rotation=(0, 0, -12), cubes=[box(0.5, 16, -15.5, 3, 2, 1)]),
        # foreleg: shoulder bulge on the flank, long forearm, big paw ("manigordo")
        Bone("leg_front_left", "body", (2, 12.5, -7.5), cubes=[box(0.5, 6, -9, 3, 7, 3)]),
        Bone("leg_front_left_lower", "leg_front_left", (2, 6.5, -7.5), cubes=[box(1, 1, -8.5, 2, 6, 2)]),
        Bone("paw_front_left", "leg_front_left_lower", (2, 1.5, -7.5), cubes=[box(0.5, 0, -9.5, 3, 2, 3)]),
        # hind leg: haunch slanting back to the hock, near-vertical metatarsus, paw
        Bone("leg_back_left", "hips", (2, 13, 7), rotation=(14, 0, 0), cubes=[box(0.5, 6.5, 5, 3, 7, 4)]),
        Bone("leg_back_left_lower", "leg_back_left", (2, 7, 8), rotation=(-30, 0, 0), cubes=[box(1, 0.4, 7, 2, 7, 2)]),
        Bone("paw_back_left", "leg_back_left_lower", (2, 0.9, 8), rotation=(16, 0, 0), cubes=[box(0.5, -0.6, 6, 3, 2, 3)]),
    ]
    return core + left + mirror(left)


FACE_DENSITY = {"head:north": 2, **{f"ear_{s}:{f}": 2 for s in ("left", "right")
                                    for f in ("north", "south", "east", "west", "up", "down")}}


def _post_geo(geo: dict) -> None:
    """Per-face UVs at 1 texel per model pixel (build_mob only builds per-face UVs above density 1);
    the face and the ears get 2 texels per pixel for the eyes, nose and ear spots."""
    desc = geo["minecraft:geometry"][0]["description"]
    hd = to_geo_hd(bones(), desc["identifier"], density=1,
                   bounds=(desc["visible_bounds_width"], desc["visible_bounds_height"]),
                   sizes=(64, 128, 256), face_density=FACE_DENSITY)
    geo.clear()
    geo.update(hd)


# ---------------------------------------------------------------- hand-placed marking maps
# X = black mark, c = rosette centre (darker tan), . = coat
# Flank map: columns are z = -10 .. 11 (front -> back), rows y = 14 .. 6 (top -> bottom), built from
# hand-placed stamps: open rosettes (black broken ring, darker tan centre) in two staggered chains
# from shoulder to haunch, single solid spots on the pale low flank and the leg tops.
_R4 = (".XX.", "XccX", ".X.X")
_R5 = (".XXX.", "XcccX", "X.XX.")
_R4B = (".XX.", "XccX", "X.X.")
_L4 = (".XX.", "XccX", "X..X")
_FLANK_W = 22
_STAMPS = [(1, 14, _R4), (8, 14, _R5), (16, 14, _R4B), (5, 11, _L4), (12, 11, _R4B), (19, 11, _L4)]
_SPOTS = [(2, 8), (10, 8), (17, 8), (1, 7), (7, 7), (13, 7), (19, 7), (4, 6), (10, 6), (16, 6), (21, 6)]


def _build_flank() -> list[str]:
    rows = [["."] * _FLANK_W for _ in range(9)]
    for col, top, shape in _STAMPS:
        for r, line in enumerate(shape):
            for c, ch in enumerate(line):
                if ch != ".":
                    rows[14 - top + r][(col + c) % _FLANK_W] = ch
    for col, y in _SPOTS:
        rows[14 - y][col] = "X"
    return ["".join(r) for r in rows]


FLANK = _build_flank()
# Back map: columns x = -3 .. 2, rows z = -13 .. 10 (nape -> rump): nape stripes, then short
# broken dashes along the spine, the odd spot towards the flanks; calm coat in between.
BACK = [
    ".X..X.", ".X..X.", ".X..X.", "..XX..",   # z -13..-10
    "......", "..XX..", "X....X", "..X...",   # z -9..-6
    "...X..", "X....X", "..XX..", "......",   # z -5..-2
    ".X..X.", "..XX..", "......", "X....X",   # z -1..2
    "..XX..", "......", ".X..X.", "..X...",   # z 3..6
    "...X..", "X....X", "..XX..", "......",   # z 7..10
]
# Face (head north, 2 texels per pixel): 12 x 8, as seen from the front, row 0 = top.
# T coat, X black, W white, G/A iris green/amber, P pupil (round, 2x2), H glint.
# Forehead stripes, white brows, black lids, big eyes, white inner corners, tear lines and the
# outer cheek stripe; the muzzle covers columns 3-8 of rows 5-7.
FACE = [
    "TWWTXTTXTWWT",
    "TXXXXTTXXXXT",
    "XXGGXTTXGGXX",
    "TGPHGWWGPHGT",
    "TAPPAWWAPPAT",
    "XWX......XWX",
    "TXW......WXT",
    "TTW......WTT",
]
# Muzzle front (2 texels per pixel): 6 x 4. Triangular pink-brown nose, white whisker pads with
# whisker dots.
MUZZLE = [
    "WNNNNW",
    "WWnnWW",
    "WwWWwW",
    "WWWWWW",
]
# Ears (2 texels per pixel, 6 x 4): rounded, black backs with the white ocelot spot.
EAR_BACK = ["..XX..", ".XWWX.", "XXWWXX", "XXXXXX"]
EAR_FRONT = ["..TT..", ".TppT.", "TTppTT", "TTTTTT"]

_CH = {"X": MARK, "c": CENTRE, "W": WHITE, "w": WHITE_SH, "t": COAT_HI, "T": COAT, "G": IRIS_G, "A": IRIS_A,
       "P": PUPIL, "H": GLINT, "N": NOSE, "n": NOSE_DK, "M": MOUTH, "p": EAR_IN}


def _i(v: float) -> int:
    """Integer texel index of a texel centre (.5 or .0 positions both map stably)."""
    return math.floor(v + 0.25)


def _flank(z: float, y: float, side: int) -> str:
    col = _i(z) + 10 + (0 if side > 0 else 3)  # right flank shifted: no mirror-twin pattern
    row = 14 - _i(y)
    if 0 <= row < len(FLANK):
        return FLANK[row][col % _FLANK_W]
    return "."


def _back(x: float, z: float) -> str:
    row, col = _i(z) + 13, _i(x) + 3
    if 0 <= row < len(BACK) and 0 <= col < 6:
        return BACK[row][col]
    return "."


def _side_base(iy: int, top: int, belly: int) -> str:
    """Flank tone by height: lit top row, coat, darker low flank, cream, shaded white edge."""
    if iy >= top:
        return COAT_HI
    if iy >= belly + 3:
        return COAT
    if iy == belly + 2:
        return COAT_LO
    if iy == belly + 1:
        return CREAM
    return WHITE_SH


def _mark(ch: str, base: str):
    if ch == "X":
        return hexc(MARK)
    if ch == "c":
        return hexc(CENTRE)
    return hexc(base)


def _trunk(bone: str, p, n, top: int, belly: int):
    x, y, z = p
    side = 1 if x >= 0 else -1
    if n[1] > 0:  # back
        ch = _back(x, z)
        return _mark(ch, COAT_HI)
    if n[1] < 0:  # belly: white, shaded towards the flanks, a few black belly spots
        ix, iz = _i(x), _i(z)
        if (ix, iz) in ((0, -6), (-2, -3), (1, 1), (-1, 4), (1, 7)):
            return hexc(MARK)
        return hexc(WHITE if -2 <= ix <= 1 else WHITE_SH)
    if n[0] != 0:
        iy = _i(y)
        base = _side_base(iy, top, belly)
        ch = _flank(z, y, side)
        if ch == "c" and iy <= belly + 1:
            ch = "."
        return _mark(ch, base)
    if n[2] < 0:  # chest front: white bib framed by coat
        ix, iy = _i(x), _i(y)
        if iy <= 11 or (iy <= 13 and -2 <= ix <= 1):
            return hexc(MARK) if (ix, iy) in ((-2, 12), (1, 12)) else hexc(WHITE if iy > 8 else WHITE_SH)
        return hexc(COAT_HI if iy >= 14 else COAT)
    # rump (south): coat with rosette tops, cream under the tail
    ix, iy = _i(x), _i(y)
    if iy <= 10 and -1 <= ix <= 0:
        return hexc(CREAM)
    if (ix, iy) in ((-2, 12), (1, 11), (-1, 13), (1, 13)):
        return hexc(MARK)
    return hexc(COAT_HI if iy >= 13 else COAT if iy >= 10 else COAT_LO)


def _neck(p, n):
    x, y, z = p
    if n[1] > 0:
        return _mark(_back(x, z), COAT_HI)
    if n[1] < 0 or n[2] < 0:
        return hexc(WHITE)
    if n[0] != 0:
        iy, iz = _i(y), _i(z)
        if iy <= 11:  # white throat
            return hexc(WHITE)
        if (iy == 14 and iz <= -10) or (iy == 12 and iz in (-12, -11)):  # nape stripes run down the sides
            return hexc(MARK)
        return hexc(COAT_HI if iy >= 15 else COAT)
    return hexc(COAT)


def _head(p, n):
    x, y, z = p
    ix, iy, iz = _i(x), _i(y), _i(z)
    if n[2] < 0:
        if z < -18.5:  # muzzle front
            col, row = math.floor((x + 1.5) * 2), math.floor((14 - y) * 2)
            return hexc(_CH[MUZZLE[min(row, 3)][min(col, 5)]])
        if z < -17.5:  # face
            col, row = math.floor((x + 3) * 2), math.floor((16.5 - y) * 2)
            ch = FACE[min(max(row, 0), 7)][min(max(col, 0), 11)]
            return hexc(_CH["W" if ch == "." else ch])
        # cheek ruff front (outer half pixel and below the skull): coat, lower stripe, white chin
        row = math.floor((14 - y) * 2)
        if row >= 3 or abs(x) < 2.0:
            return hexc(WHITE)
        return hexc(MARK if row == 1 else COAT)
    if n[1] > 0:
        if y > 16.4:  # crown: two stripes diverge back from the forehead, a spot between them
            if ix in (-2, 1) and iz != -15 or (ix in (-1, 0) and iz == -14):
                return hexc(MARK)
            return hexc(COAT_HI)
        if z < -18:  # nose bridge
            return hexc(COAT_HI)
        return hexc(COAT_HI if abs(x) > 3.2 else COAT)  # cheek tops
    if n[1] < 0:
        return hexc(WHITE if abs(x) < 2.4 else WHITE_SH)
    if n[0] != 0:
        if abs(x) > 3.4:  # cheek ruff sides: lower cheek stripe on the upper row, white below
            if iy == 13:
                return hexc(MARK if iz <= -16 else COAT)
            return hexc(WHITE)
        if abs(x) > 2.9:  # skull sides: upper cheek stripe from the outer eye corner, sloping back
            if (iy == 15 and iz == -18) or (iy == 14 and iz in (-17, -16)):
                return hexc(MARK)
            if iy == 16 and iz == -14:
                return hexc(MARK)  # spot behind the ear
            return hexc(COAT_HI if iy >= 16 else COAT if iy >= 14 else WHITE)
        return hexc(WHITE)  # muzzle sides: white whisker pads
    # back of the skull and cheeks
    if y < 14:
        return hexc(CREAM)
    return hexc(MARK) if ix in (-2, 1) and iy >= 15 else hexc(COAT)


def _ear(bone: str, p, n):
    x, y, z = p
    side = 1 if x >= 0 else -1
    x0, x1 = (0.5, 3.5) if side > 0 else (-3.5, -0.5)
    row = min(max(math.floor((18 - y) * 2), 0), 3)
    if n[2] != 0:
        col = min(max(math.floor(((x1 - x) if n[2] > 0 else (x - x0)) * 2), 0), 5)
        ch = (EAR_BACK if n[2] > 0 else EAR_FRONT)[row][col]
        return None if ch == "." else hexc(_CH[ch])
    if n[1] > 0:  # rounded tip: only the middle of the top is closed
        col = math.floor((x - x0) * 2)
        return hexc(MARK) if col in (2, 3) else None
    if n[0] != 0:
        return None if row < 2 else hexc(MARK)
    return hexc(COAT)


def _leg(bone: str, p, n):
    x, y, z = p
    ix, iy, iz = _i(x), _i(y), _i(z)
    side = 1 if x >= 0 else -1
    outer = n[0] == side
    inner = n[0] == -side
    front = "front" in bone
    lower = bone.endswith("_lower")
    if not lower:  # shoulder bulge / haunch: part of the flank pattern
        if n[1] > 0:
            return _mark(_back(x, z), COAT_HI)
        if n[1] < 0:
            return hexc(WHITE_SH)
        if inner:
            return hexc(CREAM if iy >= 8 else WHITE)
        if outer:
            if front:  # shoulder: continues the flank, then the elbow below the chest
                base = _side_base(iy, 14, 8) if iy >= 8 else (COAT_LO if iy == 7 else COAT)
            else:  # haunch: lit top, coat, shaded towards the hock
                base = COAT_HI if iy >= 13 else COAT if iy >= 9 else COAT_LO
            return _mark(_flank(z, y, side), base)
        if n[2] > 0 and not front:  # back of the haunch: horizontal stripes like the real cat
            return hexc(MARK) if iy in (12, 9) else hexc(COAT if iy >= 9 else CREAM)
        return hexc(COAT_HI if n[2] < 0 else COAT)
    # forearm / metatarsus: solid spots, inner forelegs with two black bars
    if n[1] != 0:
        return hexc(COAT)
    if inner:
        if front and iy in (5, 3):
            return hexc(MARK)
        return hexc(CREAM if iy >= 4 else WHITE)
    if outer:
        spots = {(-8, 6), (-7, 4), (-8, 2)} if front else {(6, 6), (5, 4), (6, 2)}
        return hexc(MARK) if (iz, iy) in spots else hexc(COAT if iy >= 3 else COAT_LO)
    if n[2] < 0:  # single spots on the front of the leg, never a full band
        if (front and (_i(abs(x)), iy) in ((1, 5), (2, 3))) or (not front and (_i(abs(x)), iy) == (1, 4)):
            return hexc(MARK)
        return hexc(COAT_HI if front else COAT)
    return hexc(CREAM if front else (MARK_SOFT if iy == 4 else COAT_LO))


def _paw(bone: str, p, n):
    """Big golden paws: toe grooves on top and in front, cream toes, dark pads underneath."""
    x, y, z = p
    side = 1 if x >= 0 else -1
    z0 = -9.5 if "front" in bone else 6
    middle = abs(x - side * 2.0) < 0.6
    iy = 1 if y > (1 if "front" in bone else 0.4) else 0  # upper / lower texel row
    if n[1] < 0:  # sole: toe pads in front, the big pad behind
        return hexc(PAD if _i(z) in (math.floor(z0), math.floor(z0) + 2) else WHITE_DK)
    if n[1] > 0:
        if z < z0 + 1:
            return hexc(COAT_LO if middle else COAT_HI)
        return hexc(MARK) if (middle and z > z0 + 2) else hexc(COAT_HI)
    if n[2] < 0:  # toes from the front: a groove between cream toes
        if iy == 1:
            return hexc(COAT_LO if middle else COAT)
        return hexc(COAT_SH if middle else CREAM)
    return hexc(COAT_LO if iy == 1 else CREAM)


def _tail(bone: str, p, n):
    x, y, z = p
    i = TAIL.index(bone)
    k = _i(z) - TAIL_Z[i]  # position along this segment
    if i == 5 and k >= 1:
        return hexc(MARK)  # black tip
    ring = i >= 2 and k == TAIL_LEN[i] - 1
    if n[1] < 0:  # rings stay open underneath
        return hexc(MARK_SOFT if ring and i >= 3 else CREAM)
    if ring:
        return hexc(MARK)
    if i < 2:  # base of the tail: spots, not rings
        ix = _i(x)
        spot = (k, ix) in ((0, 0), (1, -1), (2, 0)) if n[1] > 0 else (k == 1 and n[0] != 0 and i == 1)
        if spot:
            return hexc(MARK)
    if n[1] > 0:
        return hexc(COAT_HI)
    if n[0] != 0:
        return hexc(COAT if _i(y) >= 13 else COAT_LO)
    return hexc(COAT)


def _paint(bone: str, p, n):
    if bone == "body":
        return _trunk(bone, p, n, top=14, belly=8)
    if bone == "hips":
        return _trunk(bone, p, n, top=14, belly=9)
    if bone == "neck":
        return _neck(p, n)
    if bone == "head":
        return _head(p, n)
    if bone == "jaw":
        return hexc(MOUTH) if n[1] > 0 else hexc(WHITE if n[1] < 0 or n[2] < 0 else WHITE_SH)
    if bone.startswith("ear_"):
        return _ear(bone, p, n)
    if bone in TAIL:
        return _tail(bone, p, n)
    if bone.startswith("paw_"):
        return _paw(bone, p, n)
    if bone.startswith("leg_"):
        return _leg(bone, p, n)
    return hexc(COAT)


# ---------------------------------------------------------------- animation
def clips() -> dict:
    idle = {"body": {"scale": cycle(3.0, 12, lambda ph: [1 + 0.015 * wave(ph), 1 + 0.02 * wave(ph), 1])},
            "neck": {"rotation": cycle(6.0, 12, lambda ph: [3 * wave(ph, 0.2), 0, 0])},
            "head": {"rotation": cycle(6.0, 12, lambda ph: [2 * wave(ph, 0.3), 18 * wave(ph), 3 * wave(ph, 0.6)])},
            "ear_left": {"rotation": kf({0: [0, 0, 0], 2.2: [0, 0, 0], 2.3: [0, 0, -30], 2.45: [0, 0, 0], 6.0: [0, 0, 0]})},
            "ear_right": {"rotation": kf({0: [0, 0, 0], 4.1: [0, 0, 0], 4.2: [0, 0, 30], 4.35: [0, 0, 0], 6.0: [0, 0, 0]})}}
    for i, t in enumerate(TAIL):  # lazy S-curve sway travelling to the tip
        idle[t] = {"rotation": cycle(3.0, 12, lambda ph, i=i: [2 * wave(ph, 0.1 * i), (4 + 3 * i) * wave(ph, 0.09 * i), 0])}
    walk = natural_quad(0.9, swing=22, knee=26, tail=TAIL, roll=2.0, bob=0.3, head_counter=3)
    for side, off in (("left", 0.0), ("right", 0.5)):
        walk[f"paw_front_{side}"] = {"rotation": cycle(0.9, 12, lambda ph, o=off: [-25 * max(0.0, wave(ph, o + 0.3)), 0, 0])}
        walk[f"paw_back_{side}"] = {"rotation": cycle(0.9, 12, lambda ph, o=off: [-22 * max(0.0, wave(ph, o + 0.05)), 0, 0])}
    walk["hips"] = {"rotation": cycle(0.9, 12, lambda ph: [0, 0, -2 * wave(ph, 0.375)])}

    # Sneak: shoulders up, belly low, head low and level, long slow placed steps, tail low with a twitching tip.
    sneak = natural_quad(1.6, swing=14, knee=38, tail=(), roll=1.0, bob=0.1, head_counter=1)
    sneak["body"]["position"] = cycle(1.6, 12, lambda ph: [0, -2.2 + 0.1 * abs(wave(ph)), 0])
    sneak["neck"] = {"rotation": cycle(1.6, 12, lambda ph: [14, 0, 0])}
    sneak["head"] = {"rotation": cycle(1.6, 12, lambda ph: [-12, 2 * wave(ph), 0])}
    for leg, o in (("leg_front_left", 0.25), ("leg_front_right", 0.75)):
        sneak[leg]["rotation"] = cycle(1.6, 12, lambda ph, o=o: [-14 + 14 * wave(ph, o), 0, 0])
    sneak["tail"] = {"rotation": cycle(1.6, 12, lambda ph: [-14, 2 * wave(ph), 0])}
    sneak["tail_6"] = {"rotation": cycle(0.8, 12, lambda ph: [0, 26 * wave(ph), 0])}

    # Run: rotary gallop (hind pair then fore pair), spine flex, ears back, tail straight out for balance.
    rp = 0.44
    run: dict = {}
    for leg, off in (("back_left", 0.0), ("back_right", 0.08), ("front_left", 0.5), ("front_right", 0.58)):
        run[f"leg_{leg}"] = {"rotation": cycle(rp, 12, lambda ph, o=off: [44 * wave(ph, o), 0, 0])}
        run[f"leg_{leg}_lower"] = {"rotation": cycle(rp, 12, lambda ph, o=off: [40 * max(0.0, wave(ph, o - 0.2)), 0, 0])}
        run[f"paw_{leg}"] = {"rotation": cycle(rp, 12, lambda ph, o=off: [-30 * max(0.0, wave(ph, o + 0.1)), 0, 0])}
    run["body"] = {"rotation": cycle(rp, 12, lambda ph: [5 * wave(ph, 0.25), 0, 0]),
                   "position": cycle(rp, 12, lambda ph: [0, 1.1 * max(0.0, wave(ph, 0.3)), 0])}
    run["hips"] = {"rotation": cycle(rp, 12, lambda ph: [-6 * wave(ph, 0.25), 0, 0])}
    run["neck"] = {"rotation": cycle(rp, 12, lambda ph: [8 + 4 * wave(ph, 0.5), 0, 0])}
    run["head"] = {"rotation": cycle(rp, 12, lambda ph: [-6 - 4 * wave(ph, 0.5), 0, 0])}
    run["tail"] = {"rotation": cycle(rp, 12, lambda ph: [26 + 4 * wave(ph), 0, 0])}
    for t in TAIL[1:]:
        run[t] = {"rotation": cycle(rp, 12, lambda ph: [-3 + 3 * wave(ph, 0.3), 0, 0])}
    run["ear_left"] = {"rotation": cycle(rp, 12, lambda ph: [30, 0, 0])}
    run["ear_right"] = {"rotation": cycle(rp, 12, lambda ph: [30, 0, 0])}

    scratch = strike((0.12, 0.22, 0.3, 0.5), {
        "leg_front_left": ([-35, 0, 10], [-85, 0, 0], [18, 0, 0]),
        "paw_front_left": ([-40, 0, 0], [25, 0, 0], [0, 0, 0]),
        "body": ([-6, -10, 0], [4, 8, 0], [0, 0, 0]),
        "head": ([10, 8, 0], [-6, -4, 0], [0, 0, 0]),
        "jaw": ([28, 0, 0], [10, 0, 0], [0, 0, 0]),
        "ear_left": ([30, 0, 0], [30, 0, 0], [10, 0, 0]),
        "ear_right": ([30, 0, 0], [30, 0, 0], [10, 0, 0])})
    pounce = {"body": {"rotation": kf({0: [0, 0, 0], 0.15: [4, 0, -3], 0.25: [4, 0, 3], 0.32: [6, 0, 0],
                                       0.45: [-22, 0, 0], 0.7: [12, 0, 0], 1.0: [0, 0, 0]}),
                       "position": kf({0: [0, 0, 0], 0.15: [0, -2, 1], 0.32: [0, -2.5, 1], 0.45: [0, 6, -6],
                                       0.7: [0, 0, -7], 1.0: [0, 0, 0]})},
              "head": {"rotation": kf({0: [0, 0, 0], 0.32: [10, 0, 0], 0.45: [18, 0, 0], 0.7: [-12, 0, 0], 1.0: [0, 0, 0]})},
              "jaw": {"rotation": kf({0: [0, 0, 0], 0.4: [38, 0, 0], 0.62: [42, 0, 0], 0.7: [0, 0, 0], 1.0: [0, 0, 0]})},
              "hips": {"rotation": kf({0: [0, 0, 0], 0.08: [0, 0, 6], 0.16: [0, 0, -6], 0.24: [0, 0, 6], 0.32: [0, 0, 0], 1.0: [0, 0, 0]})},
              "tail_6": {"rotation": kf({0: [0, 0, 0], 0.08: [0, 30, 0], 0.16: [0, -30, 0], 0.24: [0, 30, 0],
                                         0.32: [0, 0, 0], 1.0: [0, 0, 0]})}}
    for side in ("left", "right"):
        pounce[f"leg_front_{side}"] = {"rotation": kf({0: [0, 0, 0], 0.32: [25, 0, 0], 0.45: [-80, 0, 0], 0.7: [-25, 0, 0], 1.0: [0, 0, 0]})}
        pounce[f"paw_front_{side}"] = {"rotation": kf({0: [0, 0, 0], 0.45: [-30, 0, 0], 0.7: [10, 0, 0], 1.0: [0, 0, 0]})}
        pounce[f"leg_back_{side}"] = {"rotation": kf({0: [0, 0, 0], 0.32: [-30, 0, 0], 0.45: [55, 0, 0], 0.7: [10, 0, 0], 1.0: [0, 0, 0]})}
        pounce[f"leg_back_{side}_lower"] = {"rotation": kf({0: [0, 0, 0], 0.32: [35, 0, 0], 0.45: [-15, 0, 0], 1.0: [0, 0, 0]})}
    hurt = hurt_flinch("body", 10)
    hurt["bones"]["ear_left"] = {"rotation": kf({0: [0, 0, 0], 0.1: [35, 0, 0], 0.3: [0, 0, 0]})}
    hurt["bones"]["ear_right"] = {"rotation": kf({0: [0, 0, 0], 0.1: [35, 0, 0], 0.3: [0, 0, 0]})}
    death = death_topple("root", lift=3, roll=90, length=1.0)
    return {"idle": clip(6.0, idle, loop=True), "walk": clip(0.9, walk, loop=True),
            "sneak": clip(1.6, sneak, loop=True), "run": clip(rp, run, loop=True),
            "attack": clip(0.5, scratch), "pounce": clip(1.0, pounce), "hurt": hurt, "death": death}


SPEC = {
    "name": "Living Ocelot", "name_de": "Lebendiger Ozelot", "faction": "Living",
    "summary": "Kräftige Raubkatze im Minecraft-Stil: offene Kettenrosetten wie das echte Tier, schleicht geduckt an, sprintet im Galopp und springt mit einem Biss an.",
    "abilities": ["Anschleichen (geduckt)", "Galopp-Sprint", "Sprungbiss (Pounce)", "Prankenkratzer"],
    "sounds": [], "triggers": ["pounce"],
    "bones": bones, "clips": clips, "scale": 0.8, "bounds": (3, 2), "density": 1, "face_density": FACE_DENSITY,
    "post_geo": _post_geo,
    "materials": [("*", surface_material(_paint))],
}
