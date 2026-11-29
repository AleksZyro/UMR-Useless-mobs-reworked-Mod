"""Rooted Husk: a desert nomad swallowed by an old tree spirit - half dead wanderer, half living tree.

Hitbox 1.10 x 2.15. Build (faces -Z, model left = +X): the vanilla husk/zombie proportions (8x8x8
head, 8x12x4 body, 4-wide limbs, shoulders at 24, hips at 12), pulled back to the Mojang look: the
head is the plain vanilla cube carrying the vanilla husk face pixels (the eye pixels glow green), the
limbs keep vanilla thickness and only split at elbow/wrist and knee, the clothes hang as chunky
panels. Texture at vanilla density (1 texel per model pixel), 2-4 flat tones per material, light
from above, a few deliberate detail pixels - the detail comes from the shapes and props.

Character:
- the nomad: a faded indigo turban over the forehead (half a pixel out like a vanilla hat layer)
  and the veil worn as a scarf round the neck, so the vanilla husk face - glowing green eyes, nose,
  mouth - stays bare; the scarf's pointed end hangs on the chest; a wrap tail down the back with a
  bone bead; a sun-bleached robe (loose sleeves, front, back and side panels below an indigo sash
  with a knot and a hanging end); a leather strap across the chest; linen leg wraps, a sandal,
- the tree: root antlers as a crown out of the turban, a small oak sapling sprouting between them,
  bark creeping up the left arm (bark forearm and a chunky bark fist, moss on the shoulder), the
  left leg rooted (bark grown over the shin, a root-ball foot with root toes and a root dragging
  behind the heel), a root strand painted up the back,
- posture: root-bound and stiff, leaning onto the rooted left side, head cocked.
Weapon: his old stone axe in the right fist (the wood-cutter's axe - the haft is now bound with
roots). At rest it hangs beside the leg; the attack is a two-handed overhead chop with both fists
on the haft; he dies felled like a tree.
"""
from __future__ import annotations

import math
from types import SimpleNamespace

from surface import hexc
from umr_mob import Bone, box, clip, kf, to_geo_hd

from mobs._ease import ease_points


# ------------------------------------------------------------------------------------- rest pose
D = 1                         # texels per model pixel (vanilla)
LEAN = 5.0                    # body rolls onto the rooted left side
REST_ROT = {
    "body": (4, 0, LEAN),     # hunched a little, leaning left
    "head": (3, 8, -7),       # cocked against the lean, looking a bit to its right
    "arm_left": (-50, 0, 0),  # the bark arm held out stiff (vanilla zombie arm), a little bent
    "forearm_left": (-14, 0, 0),
    "hand_left": (10, 0, 0),  # the heavy bark hand droops
    "arm_right": (-4, 0, 0),  # the axe arm hangs
    "forearm_right": (-8, 0, 0),
    "leg_left": (0, 0, -4),   # the rooted leg planted a little outwards
    "leg_right": (-2, 0, 2),
    "shin_right": (4, 0, 0),
    "wrap_tail": (-12, 0, 0),
    "wrap_tail_end": (6, 0, 0),
    "veil_drape": (-6, 0, 0),
    "sapling": (-6, 0, 7),
    "robe_front": (-2, 0, 0),
    "robe_back": (3, 0, 0),
    "robe_side_left": (0, 0, -7),
    "robe_side_right": (0, 0, 7),
    "sash_tail": (-6, 0, 0),
}
AXE_REST = (14, 0, 0)         # haft hanging down from the fist, head beside the shin, bit forward

TAGS: dict = {}


def _bone(name, parent, pivot, rotation=None, cubes=()):
    out = []
    for tag, cube in cubes:
        TAGS[(name, tuple(round(v, 3) for v in cube[0]), tuple(cube[1]))] = tag
        out.append(cube)
    return Bone(name, parent, pivot, rotation if rotation is not None else REST_ROT.get(name, (0, 0, 0)), out)


def _antlers():
    """Root antlers: per side a 2 px beam out of the turban leaning out and back, an outward tine
    and a tip bending outwards - a crown of roots."""
    out = []
    for side, s in (("left", 1), ("right", -1)):
        def X(x0, w):                      # mirror a box x range to the right side
            return x0 if s > 0 else -(x0 + w)
        out += [
            _bone(f"antler_{side}", "head", (3 * s, 33, 0), (-8, 0, 16 * s), [
                ("antler", box(X(2, 2), 33, -1, 2, 6, 2))]),
            _bone(f"antler_{side}_tine", f"antler_{side}", (4 * s, 36.5, 0), (0, 0, -40 * s), [
                ("antler", box(X(4, 3), 36, -1, 3, 2, 2))]),
            _bone(f"antler_{side}_tip", f"antler_{side}", (3 * s, 39, 0), (-12, 0, 26 * s), [
                ("antler_tip", box(X(2, 2), 39, -1, 2, 3, 2))]),
        ]
    return out


def _arm(side):
    """A loose robe sleeve (5 px, like a vanilla outer layer) over a 4 px forearm and a chunky
    block fist."""
    s = 1 if side == "left" else -1
    tag = "bark" if side == "left" else "skin"

    def X(x0, w):
        return x0 if s > 0 else -(x0 + w)
    return [
        _bone(f"arm_{side}", "body", (5 * s, 22, 0), cubes=[("sleeve", box(X(3.5, 5), 17, -2.5, 5, 7, 5))]),
        _bone(f"forearm_{side}", f"arm_{side}", (6 * s, 17.5, 0), cubes=[(f"forearm_{tag}", box(X(4, 4), 14, -2, 4, 4, 4))]),
        _bone(f"hand_{side}", f"forearm_{side}", (6 * s, 13.5, 0), cubes=[(f"hand_{tag}", box(X(4, 4), 11, -2, 4, 3, 4))]),
    ]


def bones() -> list[Bone]:
    TAGS.clear()
    b = [
        _bone("root", None, (0, 0, 0)),
        _bone("body", "root", (0, 12, 0), cubes=[
            ("tunic", box(-4, 12, -2, 8, 12, 4)),
            # the indigo sash round the waist with a knot on the left front
            ("sash", box(-4.5, 12.5, -2.5, 9, 2, 5)),
            ("sash_knot", box(1.5, 12, -3.5, 3, 3, 1))]),
        _bone("sash_tail", "body", (2.75, 12, -3.75), cubes=[("sash_tail", box(2, 7, -4.5, 2, 5, 1))]),
        # the robe hangs below the sash as panels: front and back in two parts (they bend at the
        # knee line), one at each hip flaring out
        _bone("robe_front", "body", (0, 12.5, -2.75), cubes=[("robe", box(-3.5, 9, -3.25, 7, 3, 1))]),
        _bone("robe_front_hem", "robe_front", (0, 9, -2.75), cubes=[("robe_hem", box(-3.5, 6, -3.25, 7, 3, 1))]),
        _bone("robe_back", "body", (0, 12.5, 2.75), cubes=[("robe", box(-3.5, 9, 2.25, 7, 3, 1))]),
        _bone("robe_back_hem", "robe_back", (0, 9, 2.75), cubes=[("robe_hem", box(-3.5, 5, 2.25, 7, 4, 1))]),
        _bone("robe_side_left", "body", (4.75, 12.5, 0), cubes=[("robe_side", box(4.25, 6.5, -2, 1, 6, 4))]),
        _bone("robe_side_right", "body", (-4.75, 12.5, 0), cubes=[("robe_side", box(-5.25, 6.5, -2, 1, 6, 4))]),
        _bone("head", "body", (0, 24, 0), cubes=[
            # the plain vanilla 8x8x8 head carrying the husk face pixels
            ("skull", box(-4, 24, -4, 8, 8, 8)),
            # the head wrap, like a vanilla hat layer half a pixel out: a turban over the forehead
            # (top two face rows) and the veil worn as a scarf round the neck, covering only the
            # chin row - eyes, nose and mouth of the husk face stay bare
            ("turban", box(-4.5, 30, -4.5, 9, 3, 9)),
            ("turban_top", box(-4, 33, -4, 8, 1, 8)),
            ("veil", box(-4.5, 23, -4.5, 9, 2, 9)),
            ("turban_knot", box(0.5, 30, 4.5, 4, 2, 1))]),
        _bone("veil_drape", "head", (0, 23, -5), cubes=[
            ("drape", box(-3, 21, -5, 6, 2, 1)),
            ("drape", box(-1, 20, -5, 2, 1, 1))]),
        _bone("wrap_tail", "head", (2.5, 30, 5), cubes=[("tail", box(1, 23, 5, 3, 7, 1))]),
        _bone("wrap_tail_end", "wrap_tail", (2.5, 23, 5.5), cubes=[("tail_end", box(1, 19, 5, 3, 4, 1))]),
        # an oak sapling sprouting from the crown between the antlers
        _bone("sapling", "head", (0, 34, 2), cubes=[("stem", box(-1, 34, 1, 2, 3, 2))]),
        _bone("sapling_leaves", "sapling", (0, 37, 2), cubes=[("leaves", box(-2.5, 36, -0.5, 5, 4, 5))]),
    ]
    b += _arm("left") + _arm("right")
    b += [
        # moss on the left shoulder where the bark arm meets the robe
        _bone("shoulder_moss", "arm_left", (6, 24, 0), cubes=[("moss", box(4.5, 24, -1.5, 3, 1, 3))]),
        # stone axe, the haft through the right fist (grip near the butt), head down beside the shin
        _bone("axe", "hand_right", (-6, 12.5, 0), AXE_REST, [
            ("haft", box(-6.5, 0.5, -0.5, 1, 16, 1)),
            ("lashing", box(-7, 2.5, -1, 2, 3, 2)),
            ("cheek", box(-7, 1.5, -4, 2, 5, 3)),
            ("bit", box(-6.5, 0.5, -6, 1, 7, 2))]),
        _bone("leg_left", "root", (1.9, 12, 0), cubes=[("trousers", box(-0.1, 6, -2, 4, 6, 4))]),
        _bone("shin_left", "leg_left", (1.9, 6.5, 0), cubes=[
            ("shin_rooted", box(-0.1, 1, -2, 4, 5, 4)),
            ("root_foot", box(-0.6, 0, -3, 5, 2, 5)),
            ("prong", box(0.4, 0, -5, 1, 1, 2)),
            ("prong", box(2.4, 0, -5, 1, 1, 2)),
            ("prong", box(4.4, 0, -1.5, 1, 1, 2))]),
        # a root dragging behind the heel (kept flat on the ground by the clips)
        _bone("heel_root", "shin_left", (1.9, 0.5, 2), cubes=[
            ("prong", box(0.9, 0, 2, 2, 1, 3)),
            ("prong", box(1.4, 0, 5, 1, 1, 2))]),
        _bone("leg_right", "root", (-1.9, 12, 0), cubes=[("trousers", box(-3.9, 6, -2, 4, 6, 4))]),
        _bone("shin_right", "leg_right", (-1.9, 6.5, 0), cubes=[
            ("shin_wrapped", box(-3.9, 1, -2, 4, 5, 4)),
            ("sandal", box(-3.9, 0, -3, 4, 1, 5))]),
    ]
    return b + _antlers()


def post_geo(geo: dict) -> None:
    """Per-face UVs at vanilla density (1 texel per model pixel; build_mob only builds per-face UVs
    above density 1 and the painter needs them)."""
    hd = to_geo_hd(bones(), "geometry.rooted_husk", D, bounds=(2, 3), sizes=(64, 128, 256))
    geo.clear()
    geo.update(hd)


# ------------------------------------------------------------------------------------- palette
BARK = ["#24170c", "#36230f", "#4c3119", "#634123", "#7d5631", "#9a7042"]
MOSS = ["#34501a", "#4a6d21", "#5f8a2a", "#79a735", "#97c247"]
STONE = ["#47474b", "#5e5e63", "#77777b", "#929293", "#b0afaa", "#cbc9c0"]
WOOD = ["#4e3520", "#6a4a2b", "#86613a", "#9f7a4a"]
CLOTH = ["#1d2134", "#283049", "#36405f", "#475378", "#5c6990", "#7482a6"]      # faded indigo
SAND = ["#5f4d2e", "#7f6b45", "#9c875a", "#b6a06c", "#cab47e", "#ddc995"]       # sun-bleached robe
TROUSER = ["#33291b", "#463925", "#5b4b30", "#71603e", "#87744d"]
LINEN = ["#6b604b", "#8b7f63", "#a89b7a", "#c0b38f", "#d6caa4"]
LEATHER = ["#2b1d12", "#3f2b1a", "#573c23", "#6f4e2d", "#8a6439"]
SKIN = ["#3f3627", "#524835", "#665a44", "#7b6d53", "#918163", "#a69574"]       # dry husk skin
LEAF = ["#264a14", "#346419", "#467f22", "#5b9a2c", "#77b43c"]
BRASS = ["#7a5a22", "#a8812f", "#cfa549", "#ead07a"]
BONE = ["#a99f84", "#cfc6a8", "#ebe4cc"]
EYE = {"dim": "#2f7a1a", "mid": "#5fc22c", "hot": "#c4ff74"}


def _c(h):
    return hexc(h)


def _mix(a, b, t):
    a, b = hexc(a), hexc(b)
    return tuple(round(a[k] + (b[k] - a[k]) * t) for k in range(3)) + (255,)


def _tone(ramp, x):
    """Ramp colour at index ``x`` (clamped); a fractional index blends the two neighbours."""
    x = min(max(x, 0.0), len(ramp) - 1.0)
    lo = int(math.floor(x))
    f = x - lo
    if f < 0.05 or lo + 1 >= len(ramp):
        return _c(ramp[lo])
    return _mix(ramp[lo], ramp[lo + 1], f)


# light from above and a little from the front-left (+X is the model's left = the "west" face)
LIGHT = {"up": 1.0, "north": 0.0, "west": 0.0, "east": -0.5, "south": -0.5, "down": -2.0}
_N = {"north": (0, 0, -1), "south": (0, 0, 1), "west": (1, 0, 0), "east": (-1, 0, 0), "up": (0, 1, 0), "down": (0, -1, 0)}
_DIMS = {"north": (0, 1), "south": (0, 1), "east": (2, 1), "west": (2, 1), "up": (0, 2), "down": (0, 2)}
SIDES = ("north", "east", "south", "west")


def _texels(cube, name):
    """(tx, ty, ctx) for every texel: face, column i / row j in the face rect (row 0 = top), the
    surface point p in rest geo coordinates, ``k`` a column index running once round the four side
    faces (so patterns wrap round a cuboid) and the density ``den``."""
    (x0, y0, z0), (sx, sy, sz) = cube["origin"], cube["size"]
    size = (sx, sy, sz)
    for face, uv in cube["uv"].items():
        (u0, v0), (w, h) = uv["uv"], uv["uv_size"]
        w, h = int(abs(w)), int(abs(h))
        den = w / size[_DIMS[face][0]] if size[_DIMS[face][0]] else D
        off = {"north": 0, "west": sx, "south": sx + sz, "east": 2 * sx + sz}.get(face, 0) * den
        for j in range(h):
            v = (j + 0.5) / h
            for i in range(w):
                u = (i + 0.5) / w
                p = {"north": (x0 + u * sx, y0 + sy - v * sy, z0), "south": (x0 + sx - u * sx, y0 + sy - v * sy, z0 + sz),
                     "west": (x0 + sx, y0 + sy - v * sy, z0 + u * sz), "east": (x0, y0 + sy - v * sy, z0 + sz - u * sz),
                     "up": (x0 + sx - u * sx, y0 + sy, z0 + v * sz), "down": (x0 + sx - u * sx, y0, z0 + v * sz)}[face]
                yield int(u0) + i, int(v0) + j, SimpleNamespace(
                    face=face, i=i, j=j, w=w, h=h, p=p, n=_N[face], s=size, o=(x0, y0, z0), den=den,
                    k=int(off) + i, bone=name, key=(name, tuple(cube["origin"]), face))


# ------------------------------------------------------------------------------------- materials
# Vanilla texel density: one texel per model pixel, 2-4 flat tones per material (top lighter, sides
# a tone lower, undersides dark) and a few deliberate detail pixels - no gradients, no noise.
def _shade(c):
    return -0.5 if c.face in ("east", "south") else 0.0


def _flat(ramp, c, base, up=1.0, down=-1.5):
    if c.face == "up":
        return _tone(ramp, base + up)
    if c.face == "down":
        return _tone(ramp, base + down)
    return _tone(ramp, base + _shade(c))


def _skin(c, base=3.0):
    """Dry husk skin: flat tones, one dark crack pixel on wider faces."""
    if c.face in SIDES and c.w >= 4 and c.h >= 3 and (c.i, c.j) in ((1, 1), (2, 2)):
        return _tone(SKIN, base - 1.5)
    return _flat(SKIN, c, base)


def _bark(c, along="y", moss_top=False, base=3.0):
    """Vanilla-log-like bark: ridges run along the part (lit ridge, flat, dark furrow every 3 px)
    and moss on top if wanted."""
    if c.face == "up":
        if moss_top:
            return _tone(MOSS, 3 if (c.i + c.j) % 3 else 2)
        return _tone(BARK, base + 1)
    if c.face == "down":
        return _tone(BARK, base - 2)
    t = base + _shade(c)
    col, row = (c.k, c.j) if along == "y" else (c.j, c.k)
    m = col % 3
    if m == 2:
        return _tone(BARK, t - 1.5)                          # furrow
    if m == 0 and (row + col) % 5 != 4:
        return _tone(BARK, t + 1)                            # lit ridge
    return _tone(BARK, t)


def _moss(c):
    if c.face == "up":
        return _tone(MOSS, 4 if (c.i + 2 * c.j) % 4 == 0 else 3)
    if c.face == "down":
        return _tone(MOSS, 0)
    return _tone(MOSS, 2 if c.i % 2 else 1.5)


def _cloth(c, ramp, base, fold=4, phase=0):
    """Cloth: a flat tone with a darker fold column every ``fold`` px."""
    if c.face == "up":
        return _tone(ramp, base + 1)
    if c.face == "down":
        return _tone(ramp, base - 2)
    t = base + _shade(c)
    if fold and (c.k + phase) % fold == fold - 1:
        t -= 1
    return _tone(ramp, t)


# ---- head
#: the vanilla husk face (husk.png, head front 8x8); E0/E1 mark the eye pixels, which glow green here
HUSK_FACE = [
    "b09864 59503b 5d5543 b09864 b09864 d3b87d d3b87d c9ad70",
    "9e8b60 5d5543 6a5d4a 5d5543 5d5543 827455 b09864 b09864",
    "59503b 6a5d4a 6a5d4a 797061 6c6454 6c6454 6a5d4a 524835",
    "6a5d4a 5d5543 6c6454 6c6454 6c6454 6a5d4a 5d5543 6a5d4a",
    "5d5543 E1 E0 6c6454 6a5d4a E0 E1 5d5543",
    "59503b 6a5d4a 6a5d4a 463d2c 463d2c 6a5d4a 6a5d4a 59503b",
    "524835 59503b 4b4231 524835 524835 463d2c 59503b 524835",
    "4b4231 4b4231 463d2c 463d2c 4b4231 463d2c 524835 524835",
]
EYE_GLOW = {"E0": "#c4ff74", "E1": "#5fd22c"}               # inner (towards the nose) / outer pixel


def _skull(c):
    """The plain head with the vanilla husk face: rows 2-6 (eyes, nose, mouth) are bare; the
    turban covers the forehead rows, the neck scarf the chin row."""
    if c.face == "north":
        col = min(max(int(c.p[0] + 4), 0), 7)
        row = min(max(int(32 - c.p[1]), 0), 7)
        px = HUSK_FACE[row].split()[col]
        if px in EYE_GLOW:
            return _c(EYE_GLOW[px]), True
        return _c("#" + px)
    src = _vanilla_husk()
    if src is not None and c.face in HUSK_HEAD_UV:
        u, v = HUSK_HEAD_UV[c.face]
        return tuple(src.getpixel((u + min(c.i, 7), v + min(c.j, 7)))[:3]) + (255,)
    return _flat(SKIN, c, 2.0)


#: vanilla husk head box-UV origins (64x64 skin layout) for the other faces of the skull
HUSK_HEAD_UV = {"east": (0, 8), "west": (16, 8), "south": (24, 8), "up": (8, 0), "down": (16, 0)}
_HUSK_SRC: list = []


def _vanilla_husk():
    """The vanilla husk texture from the project references (None if it is missing)."""
    if not _HUSK_SRC:
        from pathlib import Path
        path = Path(__file__).resolve().parents[3] / "Modelle/References/vanilla_1.20.1/husk.png"
        try:
            from PIL import Image
            _HUSK_SRC.append(Image.open(path).convert("RGBA"))
        except (OSError, ImportError):
            _HUSK_SRC.append(None)
    return _HUSK_SRC[0]


def _turban(c):
    """Wound indigo cloth: 1 px wraps stepping round the head on a slant, the lowest row in shadow
    over the eyes, a brass pin in front, a little moss over the top edge."""
    if c.face == "up":
        return _tone(CLOTH, 4)
    if c.face == "down":
        return _tone(CLOTH, 0.5)
    if c.face == "north" and c.i == 4 and c.j in (0, 1):
        return _tone(BRASS, 3 if c.j == 0 else 1)           # brass pin
    if c.face == "north" and c.j == 0 and c.i in (6, 7) and c.p[1] > 32:
        return _tone(MOSS, 3 if c.i == 6 else 2)            # moss creeping over the top edge
    if c.j == c.h - 1:
        return _tone(CLOTH, 1.5)                             # the shadowed lowest wrap
    t = 3 + _shade(c)
    if (c.j + c.k // 4) % 2 == 1:
        t -= 1                                               # the next wrap, a tone darker
    return _tone(CLOTH, t)


def _turban_top(c):
    if c.face == "up":
        moss = {(2, 3), (3, 4), (2, 4), (6, 4), (6, 5), (5, 3), (1, 5), (4, 6), (5, 2), (2, 5)}
        cell = (int(c.p[0] + 4), int(c.p[2] + 4))
        if cell in moss:
            return _tone(MOSS, 3 if (cell[0] + cell[1]) % 2 else 2)
        r = max(abs(c.p[0]), abs(c.p[2]))
        return _tone(CLOTH, 4.5 if r > 3 else 3.5)
    return _tone(CLOTH, 4 + _shade(c))


def _veil(c):
    """The veil worn as a scarf round the neck: a lit upper edge, a fold column or two."""
    if c.face == "up":
        return _tone(CLOTH, 3.5)
    if c.face == "down":
        return _tone(CLOTH, 0.5)
    if c.j == 0:
        return _tone(CLOTH, 3.5 + _shade(c))
    return _cloth(c, CLOTH, 3, fold=4, phase=1)


def _drape(c):
    """The pointed veil end on the chest with a fringe."""
    if c.face in ("up", "down"):
        return _tone(CLOTH, 1)
    if c.p[1] < 21:
        return _tone(CLOTH, 1.5 if c.i % 2 else 3)          # fringe
    if c.o[1] < 20.5 and c.j == c.h - 1:
        return _tone(CLOTH, 1.5 if c.i % 2 else 2.5)        # fringe
    return _cloth(c, CLOTH, 3, fold=3, phase=1)


def _knot(c):
    if c.face == "up":
        return _tone(CLOTH, 4)
    return _tone(CLOTH, 2 if c.k % 2 else 3)


def _tail(c, end=False):
    """The wrap tail down the back: a fold down the middle, a bone bead, a fringed end."""
    if c.face in ("up", "down"):
        return _tone(CLOTH, 1)
    if end and c.face in ("south", "north") and c.j == 1 and c.i == 1:
        return _tone(BONE, 2)                                # bone bead
    if end and c.j == c.h - 1:
        return _tone(CLOTH, 1.5 if c.i % 2 else 3)          # fringe
    if c.face in ("south", "north") and c.i == 1:
        return _tone(CLOTH, 2)
    return _tone(CLOTH, 3 + _shade(c))


# ---- body
def _strap_d(x, y, back=False):
    """Distance (px) from the leather strap running from the right shoulder to the left hip."""
    xs = -x if back else x
    return abs((xs + 3.5) * 10 - (24 - y) * 7.5) / math.hypot(10, 7.5)


#: the root strand painted up the back to the left shoulder: (column seen from behind, row from the
#: bottom) -> bark tone
BACK_STRAND = {}
for _x, _y in [(6, 1), (6, 2), (5, 3), (5, 4), (5, 5), (4, 6), (4, 7), (5, 8), (5, 9), (6, 10), (6, 11)]:
    BACK_STRAND[(_x, _y)] = 4
    BACK_STRAND[(_x + 1, _y)] = 1.5
BACK_STRAND[(3, 6)] = 3                                      # a side rootlet
BACK_STRAND[(2, 5)] = 2


def _tunic(c):
    """The robe's torso: sun-bleached cloth with a few fold columns, a leather strap across the
    chest with a brass buckle, a root strand up the back."""
    if c.face == "up":
        return _tone(SAND, 4)
    if c.face == "down":
        return _tone(SAND, 1)
    x, y = c.p[0], c.p[1]
    if c.face == "north":
        if _strap_d(x, y) < 1.0:
            if (c.i, c.j) in ((5, 7), (6, 7), (5, 8)):
                return _tone(BRASS, 2)                       # buckle
            return _tone(LEATHER, 2 if (c.i + c.j) % 3 else 1.5)
        if c.i == 3:
            return _tone(SAND, 2)                            # the robe's overlap seam
    if c.face == "south":
        k = BACK_STRAND.get((c.i, c.h - 1 - c.j))
        if k is not None:
            return _tone(BARK, k)
    t = 3 + _shade(c)
    if c.j == 0:
        t += 0.75                                            # shoulders catch the light
    elif c.face in ("north", "south") and c.i in (1, 6) and c.j > 6:
        t -= 1                                               # folds falling to the sash
    return _tone(SAND, t)


def _sash(c):
    """Indigo sash wound round the waist: twists every few px, a lit top row."""
    if c.face == "up":
        return _tone(CLOTH, 3.5)
    if c.face == "down":
        return _tone(CLOTH, 0.5)
    t = 3 + _shade(c)
    if (c.k + c.j) % 3 == 0:
        t -= 1
    elif c.j == 0:
        t += 0.5
    return _tone(CLOTH, t)


def _sash_knot(c):
    if c.face == "up":
        return _tone(CLOTH, 4)
    if c.face == "north" and (c.i, c.j) == (1, 1):
        return _tone(BRASS, 2)
    return _tone(CLOTH, 2 if (c.i + c.j) % 2 else 3)


def _sash_tail(c):
    if c.face in ("up", "down"):
        return _tone(CLOTH, 1)
    if c.j == c.h - 1:
        return _tone(CLOTH, 1.5 if c.i % 2 else 3)          # fringe
    return _tone(CLOTH, 3 + _shade(c) - (1 if c.i == c.w - 1 else 0))


def _robe(c, hem=False):
    """Hanging robe panel: sand cloth with fold columns; the hem has an indigo woven stripe above a
    frayed bottom row."""
    if c.face == "up":
        return _tone(SAND, 3.5)
    if c.face == "down":
        return _tone(SAND, 1)
    if hem:
        rows = c.h - 1 - c.j                                 # 0 = bottom row
        if rows == 0:
            return _tone(SAND, 1.5 if c.i % 2 else 2.5)      # frayed hem
        if rows == 1:
            return _tone(CLOTH, 2.5 if c.k % 3 else 1.5)    # woven indigo stripe
    elif c.j == 0:
        return _tone(SAND, 1.75)                             # shadow under the sash
    return _cloth(c, SAND, 3, fold=3, phase=1)


# ---- limbs
def _sleeve(c):
    """Robe sleeve with a frayed cuff. On the bark arm the bark has crept over the cuff and moss
    sits on the shoulder."""
    left = c.bone == "arm_left"
    if c.face == "up":
        if left and (c.i + c.j) % 3 != 0:
            return _tone(MOSS, 3)
        return _tone(SAND, 4)
    if c.face == "down":
        return _tone(BARK if left else SAND, 1)
    rows = c.h - 1 - c.j                                     # 0 = bottom row
    if left:
        reach = 1 + (1 if c.k % 3 == 0 else 0) + (1 if c.k % 5 == 2 else 0)
        if rows < reach:
            return _bark(c, "y")                             # bark crawling over the cuff
        if rows == reach:
            return _tone(BARK, 4.5)                          # its lit, ragged edge
        if c.j == 0 and c.k % 3 != 1:
            return _tone(MOSS, 2)                            # moss on the shoulder
    elif rows == 0:
        return _tone(SAND, 1.5 if c.k % 2 else 2.5)         # frayed cuff
    return _cloth(c, SAND, 3, fold=5, phase=2)


def _forearm_skin(c):
    """Husk skin with a linen wrap round the wrist (bottom row)."""
    if c.face in SIDES and c.j == c.h - 1:
        return _tone(LINEN, 3 if c.k % 3 else 2)
    if c.face == "down":
        return _tone(SKIN, 1)
    return _skin(c, 3.0 if c.j > 0 else 2.0)


def _hand(c, mat):
    """A chunky block fist: knuckle row on top of the front, finger gaps, lit back of the hand."""
    if mat == "bark":
        if c.face == "up":
            return _tone(MOSS, 2 if (c.i + c.j) % 3 else 3)
        if c.face == "down":
            return _tone(BARK, 1 if c.i in (1, 3) else 2.5)    # root finger tips curled under
        if c.face == "north":
            if c.i in (1, 3) and c.j >= 1:
                return _tone(BARK, 1)                        # gaps between the root fingers
            return _tone(BARK, 4 if c.j == 0 else 3)
        if c.face == "west" and (c.i, c.j) == (2, 1):
            return _tone(BARK, 5)                            # a burl on the back of the hand
        return _bark(c, "y")
    if c.face == "up":
        return _tone(SKIN, 4)
    if c.face == "down":
        return _tone(SKIN, 1.5)
    if c.face == "north":
        if c.i in (1, 3) and c.j >= 1:
            return _tone(SKIN, 1.5)                          # finger lines
        return _tone(SKIN, 4 if c.j == 0 else 3)
    return _flat(SKIN, c, 3.0)


def _trousers(c):
    if c.face == "up":
        return _tone(TROUSER, 2)
    if c.face == "down":
        return _tone(TROUSER, 0)
    t = 2.5 + _shade(c)
    if c.j <= 1:
        t -= 1                                               # in the robe's shadow
    elif c.k % 4 == 3:
        t -= 0.75                                            # a crease
    return _tone(TROUSER, t)


def _linen_wraps(c):
    """Linen leg wraps bound round the shin on a slant: 2 px bands with a dark crease between."""
    if c.face == "up":
        return _tone(LINEN, 2)
    if c.face == "down":
        return _tone(LINEN, 0)
    t = 3 + _shade(c)
    if (c.j + c.k // 2) % 3 == 2:
        t -= 1.5
    return _tone(LINEN, t)


def _shin_rooted(c):
    """The rooted shin: bark grown up from the foot over the linen wraps, a ragged lit edge."""
    if c.face in ("up", "down"):
        return _tone(BARK, 2)
    line = 2 + (1 if c.k % 3 == 0 else 0) + (1 if c.k % 5 == 1 else 0)      # bark height (rows from the bottom)
    rows = c.h - 1 - c.j
    if rows < line:
        return _bark(c, "y")
    if rows == line:
        return _tone(BARK, 4.5)
    return _linen_wraps(c)


def _sandal(c):
    """A leather sandal; a row of toes on top in front of the shin."""
    if c.face == "up":
        if c.p[2] < -2:
            return _tone(SKIN, 1.5 if c.i % 2 else 3.5)    # toes
        return _tone(LEATHER, 2)
    if c.face == "down":
        return _tone(LEATHER, 0)
    return _tone(LEATHER, 2.5 + _shade(c))


def _root_foot(c):
    if c.face == "up":
        return _tone(MOSS, 2) if (c.i + c.j) % 3 == 0 else _tone(BARK, 4)
    if c.face == "down":
        return _tone(BARK, 0)
    if c.j == 0 and c.k % 3 != 2:
        return _tone(MOSS, 2)
    return _bark(c, "y", base=2.5)


# ---- props
def _stem(c):
    if c.face in ("up", "down"):
        return _tone(WOOD, 0)
    return _tone(WOOD, 2 if c.k % 2 == 0 else 1)


LEAF_TILE = ["32142", "21302", "43120", "12432", "30213"]


def _leaves(c):
    """Mojang-style oak leaves: a fixed tile of light and dark pixels, the lowest row shaded."""
    t = int(LEAF_TILE[c.j % 5][(c.i + (2 * SIDES.index(c.face) if c.face in SIDES else 0)) % 5])
    if c.face == "up":
        t = min(t + 1, 4)
    elif c.face == "down":
        t = max(t - 2, 0)
    elif c.j == c.h - 1:
        t = max(t - 1, 0)
    if c.face in ("east", "south") and t > 1:
        t -= 1
    return _tone(LEAF, t)


def _axe(c, tag):
    f = c.face
    if tag == "haft":                                        # worn wood, a grain line every few px
        if f in ("up", "down"):
            return _tone(WOOD, 0)
        if c.j % 5 == 4:
            return _tone(WOOD, 0.5)
        return _tone(WOOD, 2 if f in ("north", "west") else 1.25)
    if tag == "lashing":                                     # wound root bands
        if f in ("up", "down"):
            return _tone(BARK, 1)
        return _tone(BARK, 4 if c.j % 2 == 0 else 2)
    if tag == "cheek":                                       # knapped stone: lit top-front facets
        if f == "up":
            return _tone(STONE, 4)
        if f == "down":
            return _tone(STONE, 0.5)
        if f in ("west", "east"):
            k = c.i + c.j if f == "west" else (c.w - 1 - c.i) + c.j
            tone = 4 if k <= 1 else 3 if k <= 3 else 2
            if (c.i, c.j) == (1, 3):
                tone -= 1                                    # a knapping scar
            return _tone(STONE, tone + _shade(c))
        return _tone(STONE, 2.5 if c.j == 0 else 1.5)
    if f == "up":                                            # bit: pale where it is sharpened
        return _tone(STONE, 3)
    if f == "down":
        return _tone(STONE, 1.5)
    if f == "north":
        return _tone(STONE, 5)
    if f in ("west", "east"):
        edge = c.i == 0 if f == "west" else c.i == c.w - 1
        if edge:
            return _tone(STONE, 5)                           # sharpened edge
        return _tone(STONE, 2.5 if c.j in (0, c.h - 1) else 3.5)
    return _tone(STONE, 1.5)


# ------------------------------------------------------------------------------------- dispatch
def _paint(bone, tag, c):
    if bone == "axe":
        return _axe(c, tag)
    simple = {
        "skull": _skull, "turban": _turban, "turban_top": _turban_top, "veil": _veil,
        "drape": _drape, "turban_knot": _knot, "tail": _tail,
        "tail_end": lambda c: _tail(c, True), "stem": _stem, "leaves": _leaves, "tunic": _tunic,
        "sash": _sash, "sash_knot": _sash_knot, "sash_tail": _sash_tail, "robe": _robe,
        "robe_hem": lambda c: _robe(c, True), "robe_side": lambda c: _robe(c, True), "sleeve": _sleeve,
        "forearm_skin": _forearm_skin, "forearm_bark": lambda c: _bark(c, "y"),
        "trousers": _trousers, "shin_wrapped": _linen_wraps, "shin_rooted": _shin_rooted, "sandal": _sandal,
        "root_foot": _root_foot, "prong": lambda c: _bark(c, "x", base=3.0),
        "moss": _moss, "antler": lambda c: _bark(c, "y"),
        "antler_tip": lambda c: _bark(c, "y", base=3.5),
    }
    if tag in simple:
        return simple[tag](c)
    if tag.startswith("hand_"):
        return _hand(c, tag[len("hand_"):])
    return _bark(c)


def _antler_moss(c, out):
    """Moss on the lowest px of the antler beams where they grow out of the turban."""
    if c.face in SIDES and c.p[1] < 35 and c.k % 3 != 2:
        return _tone(MOSS, 2)
    return out


def _material(p, cube, name):
    key = (name, tuple(round(v, 3) for v in cube["origin"]), tuple(cube["size"]))
    tag = TAGS.get(key)
    if tag is None:
        bones()
        tag = TAGS.get(key, "root")
    for tx, ty, c in _texels(cube, name):
        out = _paint(name, tag, c)
        if tag == "antler" and name in ("antler_left", "antler_right"):
            out = _antler_moss(c, out)
        colour, glow = out if isinstance(out, tuple) and len(out) == 2 and not isinstance(out[0], int) else (out, False)
        if colour is None:
            continue
        p.img.putpixel((tx, ty), colour)
        if glow:
            p.glow.putpixel((tx, ty), colour)


# ------------------------------------------------------------------------------------- animation
# All clips state full poses (clips_absolute): the build subtracts the rest rotations.
REST = {b.name: list(b.rotation) for b in bones()}
_BONES = {b.name: b for b in bones()}
FEET = ("leg_", "shin_", "heel_root")


def _r(name, d=(0, 0, 0)):
    r = REST.get(name, [0, 0, 0])
    return [r[0] + d[0], r[1] + d[1], r[2] + d[2]]


def clips() -> dict:
    return {"idle": _idle(), "walk": _walk(), "attack": _attack(), "hurt": _hurt(), "death": _death()}


# ---- forward kinematics (GeckoLib convention): feet on the ground, fists on the haft
def _rot(rot):
    x, y, z = (math.radians(v) for v in rot)
    cx, sx, cy, sy, cz, sz = math.cos(-x), math.sin(-x), math.cos(y), math.sin(y), math.cos(-z), math.sin(-z)
    rxm = ((1, 0, 0), (0, cx, -sx), (0, sx, cx))
    rym = ((cy, 0, sy), (0, 1, 0), (-sy, 0, cy))
    rzm = ((cz, -sz, 0), (sz, cz, 0), (0, 0, 1))
    return _mm(rzm, _mm(rym, rxm))


def _mm(a, b):
    return tuple(tuple(sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)) for i in range(3))


def _mv(a, v):
    return tuple(sum(a[i][k] * v[k] for k in range(3)) for i in range(3))


def _world(name, pose, pos, cache):
    if name in cache:
        return cache[name]
    b = _BONES[name]
    rl = _rot(pose.get(name, b.rotation))
    off = pos.get(name, (0, 0, 0))
    rp = _mv(rl, b.pivot)
    local_t = tuple(b.pivot[i] + off[i] - rp[i] for i in range(3))
    if b.parent:
        pr, pt = _world(b.parent, pose, pos, cache)
        lt = _mv(pr, local_t)
        out = (_mm(pr, rl), tuple(lt[i] + pt[i] for i in range(3)))
    else:
        out = (rl, local_t)
    cache[name] = out
    return out


def point(name, local, pose, pos=None):
    """World position of a rest-space point carried by bone ``name`` in a posed model."""
    r, t = _world(name, pose, pos or {}, {})
    v = _mv(r, local)
    return tuple(v[i] + t[i] for i in range(3))


def _lowest(pose, pos=None, prefixes=FEET):
    cache, low = {}, 99.0
    for name, b in _BONES.items():
        if not name.startswith(prefixes):
            continue
        r, t = _world(name, pose, pos or {}, cache)
        for (o, s, *_) in b.cubes:
            for cx in (o[0], o[0] + s[0]):
                for cy in (o[1], o[1] + s[1]):
                    for cz in (o[2], o[2] + s[2]):
                        low = min(low, _mv(r, (cx, cy, cz))[1] + t[1])
    return low


def _grounded(frames):
    return kf({t: [0, round(-_lowest(pose), 3), 0] for t, pose in frames.items()})


def _sample(length, steps, fn):
    return {i * length / steps: fn((i % steps) / steps) for i in range(steps + 1)}


def _tracks(frames):
    names = sorted({n for p in frames.values() for n in p if n != "root"})
    return {n: {"rotation": kf({t: [round(v, 2) for v in p.get(n, REST[n])] for t, p in frames.items()})} for n in names}


def _full(p):
    return {**{n: REST[n] for n in _BONES}, **p}


def _w(ph, off=0.0):
    return math.sin(2 * math.pi * (ph + off))


def _hump(ph, a, b):
    """0 outside [a, b], a smooth sin^2 bump inside (peak 1 in the middle)."""
    if not a < ph < b:
        return 0.0
    return math.sin(math.pi * (ph - a) / (b - a)) ** 2


def _antler_sway(p, ph, amp, reps=1):
    """The antler tips and tines give a little to every move (secondary motion)."""
    for side, s in (("left", 1), ("right", -1)):
        p[f"antler_{side}_tip"] = _r(f"antler_{side}_tip", (2 * amp * _w(ph * reps, 0.2), 0, s * 2.5 * amp * _w(ph * reps)))
        p[f"antler_{side}_tine"] = _r(f"antler_{side}_tine", (0, 0, s * 2 * amp * _w(ph * reps, 0.35)))


def _robe_follow(p, flutter=0.0):
    """The robe panels swing clear of the legs: the front panel goes with the leg that is forward,
    the back panel with the leg that is back (given in world pitch, the body pitch subtracted); the
    hems bend a little further at the knee line and trail (``flutter``); the side panels half-follow
    their thigh."""
    body_x = p.get("body", REST["body"])[0]
    legs = [p.get("leg_left", REST["leg_left"])[0], p.get("leg_right", REST["leg_right"])[0]]
    knees = [legs[0] + p.get("shin_left", REST["shin_left"])[0], legs[1] + p.get("shin_right", REST["shin_right"])[0]]
    p["robe_front"] = [min(0.0, *legs) * 0.95 - 2 - body_x, 0, 0]
    p["robe_back"] = [max(0.0, *legs) * 0.95 + 3 - body_x, 0, 0]
    p["robe_front_hem"] = [min(0.0, *legs) * 0.3 + min(0.0, *[k - l for k, l in zip(knees, legs)]) * 0.2 + flutter, 0, 0]
    p["robe_back_hem"] = [max(0.0, *legs) * 0.3 + max(0.0, *knees) * 0.15 + flutter, 0, 0]
    p["robe_side_left"] = [legs[0] * 0.5 - body_x * 0.6, 0, -7]
    p["robe_side_right"] = [legs[1] * 0.5 - body_x * 0.6, 0, 7]
    p["sash_tail"] = [min(0.0, legs[0]) * 0.8 - 6 - body_x + flutter * 1.5, 0, 0]


def _drag_root(p):
    """The dragging root behind the heel stays flat on the ground whatever the leg does."""
    leg = p.get("leg_left", REST["leg_left"])
    shin = p.get("shin_left", REST["shin_left"])
    p["heel_root"] = [-(leg[0] + shin[0]), 0, 0]


# ---- idle: root-bound and stiff, leaning on the rooted leg. Slow breaths; once per loop a creaking
# stretch (he arches back, the bark arm lifts and the elbow straightens, the neck rolls), later a
# sudden head twitch; the sapling's leaves rustle all the time and shiver after the twitch.
IDLE = 5.0


def _idle():
    def pose(ph):
        br = _w(ph * 3)
        st = _hump(ph, 0.12, 0.46)                           # creaking stretch
        tw = 0.0                                             # head twitch: snaps in, holds, eases back
        if 0.62 <= ph < 0.635:
            tw = (ph - 0.62) / 0.015
        elif 0.635 <= ph < 0.70:
            tw = 1.0
        elif 0.70 <= ph < 0.78:
            tw = 0.5 + 0.5 * math.cos(math.pi * (ph - 0.70) / 0.08)
        shiver = math.exp(-(ph - 0.62) * 30) * math.sin((ph - 0.62) * 2 * math.pi * 14) if ph >= 0.62 else 0.0
        look = 7 * _w(ph, 0.1)
        p = {
            "body": _r("body", (0.8 * br - 7 * st, 0, -3 * st)),
            "head": _r("head", (-0.8 * br - 9 * st, look - 4 * st + 16 * tw, 9 * st * _w(ph * 2, 0.05) - 9 * tw)),
            "arm_left": _r("arm_left", (-2 * _w(ph * 3, 0.1) - 14 * st, 0, 1.5 + 1.5 * _w(ph * 3, 0.3) - 6 * st)),
            "forearm_left": _r("forearm_left", (8 * st, 0, 0)),
            "hand_left": _r("hand_left", (1.5 * _w(ph * 3, 0.4) - 8 * st, 0, 4 * st)),
            "arm_right": _r("arm_right", (-1.2 * br, 0, -1.5 - 1.5 * _w(ph * 3, 0.3) - 7 * st)),
            "forearm_right": _r("forearm_right", (-1.5 * _w(ph * 3, 0.2) - 4 * st, 0, 0)),
            "axe": _r("axe", (2.5 * _w(ph * 3, 0.35) + 5 * st, 0, 0)),
            "wrap_tail": _r("wrap_tail", (2 * _w(ph * 2, 0.2) + 6 * st, 0, 3 * _w(ph * 2) - 6 * tw)),
            "wrap_tail_end": _r("wrap_tail_end", (3 * _w(ph * 2, 0.05) + 4 * st, 0, 2 * _w(ph * 2, 0.8) - 4 * tw)),
            "veil_drape": _r("veil_drape", (1.5 * _w(ph * 3, 0.3) + 6 * st, 0, 3 * tw)),
            "sapling": _r("sapling", (1.5 * _w(ph * 4), 0, 2 * _w(ph * 3, 0.2) + 10 * shiver)),
            "sapling_leaves": _r("sapling_leaves", (2.5 * _w(ph * 7, 0.1), 3 * _w(ph * 5), 2.5 * _w(ph * 6, 0.3) + 8 * shiver)),
        }
        _antler_sway(p, ph, 0.8 + 2.5 * abs(shiver), 3)
        _robe_follow(p, 1.2 * _w(ph * 3, 0.15))
        _drag_root(p)
        return p

    frames = _sample(IDLE, 100, pose)
    bones_ = _tracks(frames)
    bones_["root"] = {"position": _grounded({t: _full(p) for t, p in frames.items()})}
    return clip(IDLE, bones_, loop=True)


# ---- walk: a heavy, dragging zombie walk. The right leg steps (the knee bends on the swing), the
# rooted left leg stays stiff and is hauled after it (short, late swing, the heel root dragging along
# the ground); the body hitches over to the right to haul it and drops back onto the left. The bark
# arm is held out stiff, the axe arm hangs lower and swings the axe.
WALK = 1.4


def _walk():
    def pose(ph):
        sw = _w(ph)                                          # +: right leg forward, left leg back
        lw = _w(ph + 0.06 * _w(ph, 0.25))                    # the rooted leg drags: late and fast
        haul = _hump(ph, 0.5, 1.0)                           # the left leg comes forward in this half
        swing_r = max(0.0, math.cos(2 * math.pi * ph))       # the right foot swings forward
        p = {
            "body": _r("body", (2 + 2 * _w(ph * 2, 0.1), -4 * sw, 5 * sw - 3 * haul)),
            "head": _r("head", (-1 * _w(ph * 2, 0.1), 5 * sw, -3 * sw + 2 * haul)),
            "arm_left": [-56 - 2 * _w(ph * 2, 0.15) - 2 * sw, 0, 2 + 2 * sw],
            "forearm_left": [-14 - 2 * _w(ph * 2, 0.4), 0, 0],
            "hand_left": [10 + 4 * _w(ph * 2, 0.55), 0, 0],
            "arm_right": [-28 + 8 * sw, 0, -3 - 2 * _w(ph * 2, 0.3)],
            "forearm_right": [-16 - 5 * _w(ph, 0.1), 0, 0],
            "axe": [26 + 9 * _w(ph, 0.2), 0, 0],             # the axe head lags behind the arm swing
            "leg_right": [-26 * sw, 0, 2],
            "shin_right": [4 + 34 * swing_r ** 1.5, 0, 0],
            "leg_left": [8 + 16 * lw, 0, -4 - 2 * haul],
            "shin_left": [10 * _hump(ph, 0.55, 0.95), 0, 0],
            "wrap_tail": _r("wrap_tail", (5 + 4 * _w(ph * 2, 0.3), 0, 6 * _w(ph, 0.2))),
            "wrap_tail_end": _r("wrap_tail_end", (4 + 5 * _w(ph * 2, 0.1), 0, 4 * _w(ph, 0.05))),
            "veil_drape": _r("veil_drape", (-3 + 3 * _w(ph * 2, 0.25), 0, -3 * sw)),
            "sapling": _r("sapling", (3 * _w(ph * 2, 0.25), 0, -4 * sw)),
            "sapling_leaves": _r("sapling_leaves", (4 * _w(ph * 2, 0.4), 0, -5 * _w(ph, 0.15))),
        }
        _antler_sway(p, ph, 1.4, 2)
        _robe_follow(p, 3 * _w(ph * 2, 0.2))
        _drag_root(p)
        return p

    frames = _sample(WALK, 28, pose)
    bones_ = _tracks(frames)
    bones_["root"] = {"position": _grounded({t: _full(p) for t, p in frames.items()})}
    return clip(WALK, bones_, loop=True)


# ---- attack: the two-handed overhead chop of a wood-cutter. Both arms go up, the fists meet on the
# haft (keys solved with forward kinematics in ``solve_chop``: the left fist sits on the haft right
# below the right one), he rears back and holds the axe high behind the head for a beat, then
# brings it down in front with his whole weight.
#   0.00 carry - 0.22 wind-up - 0.30 hold, straining - 0.40 hit (the entity's contact tick) -
#   0.50 follow-through - 0.90 back to the carry
#: time: (body pitch, right fist target, haft direction fist -> axe head, bit direction), in rest
#: model space (geo units, -Z forward). The left fist closes on the haft GRIP px towards the butt.
CHOP_TARGETS = {
    0.10: (-4, (-1.5, 19.0, -7.5), (0.0, 0.55, -0.84), (0.0, -0.84, -0.55)),   # axe lifted in front, turned in the grip
    0.22: (-10, (-1.5, 25.0, -6.5), (0.0, 0.97, 0.25), (0.0, 0.25, -0.97)),    # wind-up: axe high over the head
    0.40: (18, (-2.0, 16.5, -7.0), (0.0, -0.62, -0.78), (0.0, -0.78, 0.62)),   # hit: head down in front, bit leading
    0.50: (22, (-2.0, 15.5, -6.0), (0.0, -0.9, -0.44), (0.0, -0.44, 0.9)),     # follow-through
    0.70: (10, (-3.0, 14.0, -4.5), (0.0, -0.97, -0.25), (0.0, -0.25, 0.97)),   # lowering
}
#: elbow bend (forearm pitch) per chop key: the arms are bent on the lift and nearly straight on the hit
CHOP_ELBOW = {0.10: -30, 0.22: -24, 0.40: -8, 0.50: -6, 0.70: -18}

CHOP_LENGTH = 0.9
GRIP = 3.5
FIST = 12.5           # fist centre height in rest space (the haft axis runs through it)


def _fist(side):
    return (6.0 * (1 if side == "left" else -1), FIST, 0.0)


def _solve_arm(side, pose, target, prev):
    """Upper arm rotation (pitch, yaw, roll) that puts its fist nearest ``target`` (the elbow bend is
    given): a coarse grid, then a fine one round the best; ties go to the solution nearest the
    previous key."""
    def err(rot):
        p = dict(pose)
        p[f"arm_{side}"] = list(rot)
        return math.dist(point(f"hand_{side}", _fist(side), p), target) + 0.008 * (abs(rot[1]) + abs(rot[2])) + 0.002 * math.dist(rot, prev)
    # coarse pitch sweep (yaw/roll 0 and the previous key's), then a pattern search
    starts = [(x, 0, 0) for x in range(-180, 31, 10)] + [tuple(prev)]
    best = min(starts, key=err)
    for step in (12, 6, 3, 1):
        moved = True
        while moved:
            moved = False
            for k in range(3):
                for sgn in (-1, 1):
                    cand = list(best)
                    cand[k] += sgn * step
                    if err(cand) < err(best) - 1e-9:
                        best, moved = tuple(cand), True
    return list(best), err(best)


def _euler(m):
    """GeckoLib rotation (x, y, z degrees) of a rotation matrix (inverse of ``_rot``)."""
    b = math.asin(max(-1.0, min(1.0, -m[2][0])))
    a = math.atan2(m[1][0], m[0][0])
    c = math.atan2(m[2][1], m[2][2])
    return [-math.degrees(c), math.degrees(b), -math.degrees(a)]


def _nearest_euler(e, prev):
    """The equivalent Euler triple (x+180, 180-y, z+180 and 360 wraps) nearest the previous key,
    so the interpolation between keys takes the short way round."""
    x, y, z = e
    best = None
    for cand in ((x, y, z), (x + 180, 180 - y, z + 180)):
        for kx in (-360, 0, 360):
            for ky in (-360, 0, 360):
                for kz in (-360, 0, 360):
                    c = [cand[0] + kx, cand[1] + ky, cand[2] + kz]
                    d = math.dist(c, prev)
                    if best is None or d < best[0]:
                        best = (d, c)
    return best[1]


def _axe_rotation(pose, u, b):
    """Axe rotation in the right fist that points the haft along ``u`` and the bit along ``b``."""
    n = lambda v: tuple(c / math.sqrt(sum(k * k for k in v)) for c in v)
    u, b = n(u), n(b)
    ycol = tuple(-c for c in u)                     # local +Y = towards the butt
    zcol = tuple(-c for c in b)                     # local -Z = the bit
    xcol = (ycol[1] * zcol[2] - ycol[2] * zcol[1], ycol[2] * zcol[0] - ycol[0] * zcol[2],
            ycol[0] * zcol[1] - ycol[1] * zcol[0])
    world = tuple(tuple((xcol, ycol, zcol)[j][i] for j in range(3)) for i in range(3))
    hand, _ = _world("hand_right", pose, {}, {})
    hand_t = tuple(tuple(hand[j][i] for j in range(3)) for i in range(3))
    return _euler(_mm(hand_t, world))


def solve_chop():
    """Solve the chop keys (run by hand after changing CHOP_TARGETS; prints CHOP_KEYS)."""
    keys, prev_r, prev_l, prev_axe = {}, REST["arm_right"], REST["arm_left"], REST["axe"]
    for t, (body, target_r, u, b) in CHOP_TARGETS.items():
        elbow = CHOP_ELBOW[t]
        bend = {"forearm_right": [elbow, 0, 0], "forearm_left": [elbow, 0, 0], "hand_left": [0, 0, 0], "hand_right": [0, 0, 0]}
        pose = _full({"body": [body, 0, 0], "head": [-body * 0.7, 0, 0], **bend})
        rest_body = _full({"body": [body, 0, 0]})
        r_body, t_body = _world("body", rest_body, {}, {})
        # targets ride with the body pitch (they are given for the upright body)
        world = lambda v: tuple(_mv(r_body, v)[i] + t_body[i] for i in range(3))
        target_r = world(target_r)
        u, b = _mv(r_body, u), _mv(r_body, b)
        pose["arm_right"], er = _solve_arm("right", pose, target_r, prev_r)
        pose["axe"] = _nearest_euler(_axe_rotation(pose, u, b), prev_axe)
        prev_axe = pose["axe"]
        grip = point("axe", (-6, FIST + GRIP, 0), pose)
        pose["arm_left"], el = _solve_arm("left", pose, grip, prev_l)
        prev_r, prev_l = pose["arm_right"], pose["arm_left"]
        keys[t] = {n: [round(v, 1) for v in pose[n]] for n in ("body", "head", "arm_right", "arm_left", "axe")}
        keys[t].update(bend)
        print(f"{t}: {keys[t]},  # err right {er:.2f} left {el:.2f}")
    return keys


CHOP_KEYS: dict = {   # solved by solve_chop() from CHOP_TARGETS and CHOP_ELBOW
    0.1: {'body': [-4, 0, 0], 'head': [2.8, 0, 0], 'arm_right': [-53, -30, -3], 'arm_left': [-29, 51, 18], 'axe': [39.3, -179.5, 30.1], 'forearm_right': [-30, 0, 0], 'forearm_left': [-30, 0, 0], 'hand_left': [0, 0, 0], 'hand_right': [0, 0, 0]},
    0.22: {'body': [-10, 0, 0], 'head': [7.0, 0, 0], 'arm_right': [-104, -30, 10], 'arm_left': [-78, 41, 0], 'axe': [71.7, -189.6, 30.1], 'forearm_right': [-24, 0, 0], 'forearm_left': [-24, 0, 0], 'hand_left': [0, 0, 0], 'hand_right': [0, 0, 0]},
    0.4: {'body': [18, 0, 0], 'head': [-12.6, 0, 0], 'arm_right': [-46, -22, -12], 'arm_left': [-63, 64, 0], 'axe': [-5.4, -177.3, 24.8], 'forearm_right': [-8, 0, 0], 'forearm_left': [-8, 0, 0], 'hand_left': [0, 0, 0], 'hand_right': [0, 0, 0]},
    0.5: {'body': [22, 0, 0], 'head': [-15.4, 0, 0], 'arm_right': [-38, -24, -12], 'arm_left': [-64, 63, 0], 'axe': [-22.4, -171.9, 25.5], 'forearm_right': [-6, 0, 0], 'forearm_left': [-6, 0, 0], 'hand_left': [0, 0, 0], 'hand_right': [0, 0, 0]},
    0.7: {'body': [10, 0, 0], 'head': [-7.0, 0, 0], 'arm_right': [-19, -16, -12], 'arm_left': [-53, 72, 0], 'axe': [-25.1, -174.8, 19.2], 'forearm_right': [-18, 0, 0], 'forearm_left': [-18, 0, 0], 'hand_left': [0, 0, 0], 'hand_right': [0, 0, 0]},
}


def _chop_keys():
    keys = {t: {n: list(v) for n, v in k.items()} for t, k in (CHOP_KEYS or solve_chop()).items()}
    # hold the wind-up for a beat, rearing back a little further (the arms ride on the body, so the
    # fists stay on the haft); the head looks up at the target over the axe
    hold = {n: list(v) for n, v in keys[0.22].items()}
    hold["body"] = [-14, 0, 0]
    hold["head"] = [3.0, 0, 0]
    hold["axe"] = [hold["axe"][0] + 5, hold["axe"][1], hold["axe"][2]]   # the head sags back a little: strain, no dead stop
    hold["arm_right"] = [hold["arm_right"][0] - 2, hold["arm_right"][1], hold["arm_right"][2]]
    keys[0.30] = hold
    return dict(sorted(keys.items()))


CHOP_LEGS = {   # braced stance: left foot forward (knee bent), right foot back
    0.0: (0, 0), 0.22: (-12, 10), 0.30: (-13, 12), 0.40: (-18, 14), 0.50: (-18, 14), 0.70: (-8, 6), CHOP_LENGTH: (0, 0),
}


def _attack():
    keys = {0.0: {}}
    keys.update(_chop_keys())
    keys[CHOP_LENGTH] = {}
    for t in keys:
        ts = sorted(CHOP_LEGS)
        for t0, t1 in zip(ts, ts[1:]):
            if t0 <= t <= t1:
                f = (t - t0) / (t1 - t0)
                l = CHOP_LEGS[t0][0] + (CHOP_LEGS[t1][0] - CHOP_LEGS[t0][0]) * f
                r = CHOP_LEGS[t0][1] + (CHOP_LEGS[t1][1] - CHOP_LEGS[t0][1]) * f
                keys[t]["leg_left"], keys[t]["leg_right"] = [l, 0, -4], [r - 2, 0, 2]
                keys[t]["shin_left"] = [-l * 0.9, 0, 0]             # the front knee bends, the foot stays planted
                keys[t]["shin_right"] = [4 + r * 0.3, 0, 0]
                break
    # secondary motion: everything loose trails the swing and snaps on the impact
    trail = {0: 0, 0.10: -4, 0.22: -10, 0.30: -12, 0.40: 16, 0.50: 8, 0.70: -3, CHOP_LENGTH: 0}
    for t, p in keys.items():
        v = trail[min(trail, key=lambda k: abs(k - t))]
        full = {**{n: REST[n] for n in ("body", "leg_left", "leg_right", "shin_left", "shin_right")}, **p}
        p["wrap_tail"] = _r("wrap_tail", (-v * 1.2, 0, 0))
        p["wrap_tail_end"] = _r("wrap_tail_end", (-v * 0.8, 0, 0))
        p["veil_drape"] = _r("veil_drape", (v * 0.8, 0, 0))
        p["sapling"] = _r("sapling", (v * 0.5, 0, 0))
        p["sapling_leaves"] = _r("sapling_leaves", (v * 0.6, 0, v * 0.3))
        for side in ("left", "right"):
            p[f"antler_{side}_tip"] = _r(f"antler_{side}_tip", (v, 0, 0))
        _robe_follow(full, v * 0.4)
        for n in ("robe_front", "robe_back", "robe_front_hem", "robe_back_hem", "robe_side_left", "robe_side_right", "sash_tail"):
            p[n] = full[n]
        _drag_root(full)
        p["heel_root"] = full["heel_root"]
    names = sorted({n for p in keys.values() for n in p})
    frames = {CHOP_WARP(t): {n: p.get(n, REST[n]) for n in names} for t, p in keys.items()}
    frames = _eased_frames(frames)
    bones_ = _tracks(frames)
    bones_["root"] = {"position": _grounded({t: _full(p) for t, p in frames.items()})}
    return clip(CHOP_LENGTH, bones_)


# Java: AXE_DURATION 12 ticks, the hit lands with 4 ticks left (tick 8) and the action controller
# blends 2 ticks in, so the bit must strike at clip time 0.30 s. The keys were authored with the hit
# at 0.40: the warp shortens the lift and the strain hold and gives the time to the heavy recovery.
_CHOP_WARP = ((0.0, 0.0), (0.10, 0.07), (0.22, 0.16), (0.30, 0.22), (0.40, 0.30), (0.50, 0.38), (0.70, 0.60),
              (CHOP_LENGTH, CHOP_LENGTH))


def CHOP_WARP(t):
    for (a, wa), (b, wb) in zip(_CHOP_WARP, _CHOP_WARP[1:]):
        if a <= t <= b:
            return round(wa + (wb - wa) * (t - a) / (b - a), 4)
    return t


def _eased_frames(frames, step=0.05):
    """Key poses -> dense poses along eased (monotone cubic) rotation curves, one per ``step``, so
    GeckoLib's linear interpolation no longer starts and stops dead on every key; the root is
    re-grounded on every dense frame by the caller."""
    names = sorted({n for p in frames.values() for n in p})
    curves = {n: ease_points({t: p[n] for t, p in frames.items()}, step) for n in names}
    times = sorted(curves[names[0]])
    return {t: {n: [round(v, 2) for v in curves[n][t]] for n in names} for t in times}


# ---- hurt: the wood takes the blow - a hard creaking shake through the whole trunk (bark
# splinters), the head snaps aside, leaves and antlers shiver
def _hurt():
    def pose(ph):
        t = ph * 0.3
        hit = min(t / 0.04, 1.0) * math.exp(-max(t - 0.04, 0) * 12)
        shake = math.sin(t * 2 * math.pi * 11) * math.exp(-t * 9)
        p = {
            "body": _r("body", (-7 * hit, 3 * shake, 5 * shake)),
            "head": _r("head", (-9 * hit, -10 * hit + 4 * shake, 6 * hit - 4 * shake)),
            "arm_left": _r("arm_left", (-6 * hit, 0, 5 * hit + 3 * shake)),
            "forearm_left": _r("forearm_left", (-6 * hit, 0, 0)),
            "arm_right": _r("arm_right", (-10 * hit, 0, -7 * hit - 3 * shake)),
            "forearm_right": _r("forearm_right", (-12 * hit, 0, 0)),
            "axe": _r("axe", (12 * hit, 0, 0)),
            "wrap_tail": _r("wrap_tail", (10 * hit, 0, 8 * shake)),
            "wrap_tail_end": _r("wrap_tail_end", (8 * hit, 0, 6 * shake)),
            "veil_drape": _r("veil_drape", (-8 * hit, 0, 5 * shake)),
            "sapling": _r("sapling", (6 * hit, 0, 10 * shake)),
            "sapling_leaves": _r("sapling_leaves", (8 * shake, 0, -10 * shake)),
        }
        for side, s in (("left", 1), ("right", -1)):
            p[f"antler_{side}_tip"] = _r(f"antler_{side}_tip", (-8 * hit, 0, s * 6 * shake))
            p[f"antler_{side}_tine"] = _r(f"antler_{side}_tine", (0, 0, -s * 5 * shake))
        _robe_follow(p, 6 * shake)
        _drag_root(p)
        return p

    frames = {i * 0.3 / 15: pose(i / 15) for i in range(15)}
    frames[0.3] = {n: REST[n] for n in frames[0.0]}
    _robe_follow(frames[0.3])
    _drag_root(frames[0.3])
    bones_ = _tracks(frames)
    bones_["root"] = {"position": _grounded({t: _full(p) for t, p in frames.items()})}
    return clip(0.3, bones_)


# ---- death: felled like a tree. A creak as he rocks back, the arms drop to his sides, then he goes
# over stiff as a trunk, forward on his face, slowly at first and then fast; he hits the ground,
# bounces once and lies still. The toes are the hinge (they stay where they stand).
DEATH = 1.4
FALL = {0.0: 0, 0.12: -3, 0.22: -4, 0.32: 4, 0.42: 15, 0.52: 33, 0.6: 55, 0.67: 78, 0.72: 92,
        0.78: 84, 0.86: 90, DEATH: 90}
HINGE = (0.0, 0.0, -2.75)


def _death():
    def pose(t):
        drop = min(max((t - 0.05) / 0.2, 0.0), 1.0)
        impact = math.exp(-max(t - 0.72, 0) * 10) * (t >= 0.72)
        fall = min(max((t - 0.4) / 0.3, 0), 1)
        return {
            "body": [REST["body"][0] * (1 - drop), 0, REST["body"][2] * (1 - drop)],
            "head": [REST["head"][0] - 6 * drop - 10 * impact, REST["head"][1] * (1 - drop), REST["head"][2] * (1 - drop)],
            "arm_left": [-50 + 46 * drop - 25 * impact, 0, 2 * drop],
            "forearm_left": [-14 * (1 - drop) - 10 * impact, 0, 0],
            "hand_left": [10 * (1 - drop), 0, 0],
            "arm_right": [-4 - 8 * impact, 0, -2 * drop],
            "forearm_right": [-8 * (1 - drop) - 6 * impact, 0, 0],
            "axe": [14 + 30 * drop + 40 * impact, 0, 10 * drop],
            "leg_left": [0, 0, -4 * (1 - drop)],
            "leg_right": [-2 * (1 - drop), 0, 2 * (1 - drop)],
            "shin_right": [4 * (1 - drop), 0, 0],
            "sapling": _r("sapling", (-14 * impact, 0, 0)),
            "sapling_leaves": _r("sapling_leaves", (-10 * impact, 0, 6 * impact)),
            "wrap_tail": _r("wrap_tail", (-30 * fall + 20 * impact, 0, 0)),
            "wrap_tail_end": _r("wrap_tail_end", (-20 * fall + 15 * impact, 0, 0)),
            "veil_drape": _r("veil_drape", (-50 * fall + 20 * impact, 0, 0)),
            **{f"antler_{s}_tip": _r(f"antler_{s}_tip", (-10 * impact, 0, 0)) for s in ("left", "right")},
        }

    frames = {}
    for t in FALL:
        p = pose(t)
        _robe_follow(p, -6 * min(max((t - 0.4) / 0.3, 0), 1))
        p["robe_front"][0] += -10 * min(max((t - 0.4) / 0.3, 0), 1)
        _drag_root(p)
        frames[t] = p
    bones_ = _tracks(frames)
    solid = tuple(n for n in _BONES if _BONES[n].cubes)
    rot, pos = {}, {}
    for t, p in frames.items():
        roll = [FALL[t], 0, 0]
        full = {**_full(p), "root": roll}
        h = point("root", HINGE, full)
        dz = HINGE[2] - h[2]
        lift = -_lowest(full, {"root": (0, 0, dz)}, prefixes=solid)
        rot[t], pos[t] = roll, [0, round(lift, 2), round(dz, 2)]
    bones_["root"] = {"rotation": kf(rot), "position": kf(pos)}
    # the entity is removed 20 ticks after death (the action controller blends 2 ticks in), so only
    # 0.9 s are ever seen: the fall is played 15 % faster so the impact (0.61 s), the bounce and the
    # still body (0.73 s) all happen on screen
    sc = DEATH_SPEED
    bones_ = {b: {ch: {f"{float(t) * sc:.4g}": v for t, v in keys.items()} for ch, keys in tr.items()} for b, tr in bones_.items()}
    return clip(round(DEATH * sc, 3), bones_, loop="hold_on_last_frame")


DEATH_SPEED = 0.85


SPEC = {
    "name": "Rooted Husk", "name_de": "Verwurzelter Wüstenzombie", "faction": "Living",
    "summary": "Ein Wüstenwanderer, den ein uralter Baumgeist verschluckt hat: halb toter Nomade, halb lebender Baum. Unter dem verblichenen Indigo-Turban glühen nur noch zwei grüne Augen, aus dem Kopf wachsen ein Wurzelgeweih und ein kleiner Eichensetzling, Rinde kriecht den linken Arm hinauf und das verwurzelte linke Bein schleift er hinter sich her. Mit seiner alten Holzfälleraxt holt er beidhändig über den Kopf aus – und fällt am Ende selbst wie ein gefällter Baum.",
    "abilities": ["Beidhändiger Holzfällerhieb über den Kopf", "Wurzelgeweih und Setzling", "Leuchtende grüne Augen"],
    "sounds": ["rooted_husk/ambient", "rooted_husk/hurt", "rooted_husk/death"],
    "density": D, "post_geo": post_geo, "bones": bones, "clips": clips, "scale": 1.0, "bounds": (2, 3),
    "clips_absolute": True,
    "materials": [("*", _material)],
}
