"""Frost Stray: a vanilla stray turned into a frost revenant.

Hitbox 1.10 x 1.95. Ranged: bow shot ("attack") and a charged ice volley ("volley").
Build (faces -Z, model left = +X): the vanilla skeleton in its exact sizes and places (8x8x8 skull,
8x12x4 ribcage with real cut-out ribs, 2x12x2 limb bones) under the vanilla stray clothing layer
(hood, ragged cloak, sleeves and leg rags as inflated outer layers). The cloak is open below a
frozen ice clasp so the frost-rimed ribs and spine show; a hood brim with two small icicles shades
the glowing pale blue eye sockets; a ragged cape tail hangs behind the legs. Frost growths: a crown
of seven sharp ice spikes leaning out of the hood, crystal clusters on both shoulders, three shards
along the spine breaking through the back of the cloak, small crystals on the elbows and knees and
icicles hanging from the cloak front and the sleeve hems.
Bow: the D-shaped self bow (grip, two-segment limbs with recurved frozen tips, string) held the way
the vanilla skeleton holds it, in the right fist; when it aims both arms come up level, the bow
stands upright, the left hand draws in to the face, the limbs bend and spring back on release.
Texture: vanilla texel density (1 texel per model pixel), painted deliberately, no per-texel noise:
pale blue-white bone with lit tops, joint knobs, dark joint gaps and a few cracks; crisp ice with a
light top edge, cyan core and darker blue shade; cloak cloth with fold lines, lit shoulders, frost
rime, torn holes and ragged hems that end in icicles. "_raid" (Kristallbrecher) uses the same UVs:
glacier-blue cloth, ice plates grown onto the rags, brighter eyes.
"""
from __future__ import annotations

import math as _m
from types import SimpleNamespace

from surface import hexc as _c, texels as _texels
from umr_mob import Bone, box, clip, cycle, death_topple, hurt_flinch, kf, mirror, strike, to_geo_hd, wave


# ---------------------------------------------------------------------------------------- model
def _spike(name: str, cx: float, cz: float, base: tuple[int, int], tip: int, tilt: tuple[float, float]) -> Bone:
    """Ice spike standing on the hood: a 2x2 (or 1x1) foot sunk into the cloth and a 1x1 point."""
    bw, bh = base
    cubes = [box(cx - bw / 2, 32, cz - bw / 2, bw, bh, bw)]
    if tip:
        cubes.append(box(cx - 0.5, 32 + bh, cz - 0.5, 1, tip, 1))
    return Bone(name, "ice_crown", (cx, 32.25, cz), rotation=(tilt[0], 0, tilt[1]), cubes=cubes)


def _shard(name: str, y: float, cx: float, tip: int) -> Bone:
    """Ice shard on the spine, breaking out through the back of the cloak and leaning back."""
    cubes = [box(cx - 1, y - 1, 1.25, 2, 2, 2)]
    if tip:
        cubes.append(box(cx - 0.5, y + 1, 1.75, 1, tip, 1))
    return Bone(name, "body", (cx, y, 2.25), rotation=(-28, 0, 0), cubes=cubes)


def bones() -> list[Bone]:
    core = [
        Bone("root", None, (0, 0, 0)),
        Bone("body", "root", (0, 12, 0), cubes=[box(-4, 12, -2, 8, 12, 4)]),
        Bone("body_layer", "body", (0, 12, 0), cubes=[
            box(-4, 12, -2, 8, 12, 4, inflate=0.25),
            # icicles hanging from the two front corners of the cloak
            box(-4, 12, -2.5, 1, 2, 1), box(3, 12, -2.5, 1, 2, 1)]),
        # ragged cape tail hanging from the back of the cloak behind the legs
        Bone("cloak_tail", "body", (0, 15, 2.5), cubes=[box(-3.5, 6, 2.5, 7, 9, 0)]),
        _shard("frost_spine_1", 21.5, 0, 3),
        _shard("frost_spine_2", 19.0, 0.5, 2),
        _shard("frost_spine_3", 16.5, -0.5, 1),
        Bone("head", "body", (0, 24, 0), cubes=[box(-4, 24, -4, 8, 8, 8)]),
        Bone("head_layer", "head", (0, 24, 0), cubes=[
            box(-4, 24, -4, 8, 8, 8, inflate=0.25),
            box(-4.5, 31, -5.25, 9, 1, 1),                                 # hood brim over the brow
            box(-4.5, 29, -5.25, 1, 2, 1), box(3.5, 29, -5.25, 1, 2, 1)]),  # icicles at its corners
        Bone("ice_crown", "head_layer", (0, 32.25, 0)),
        _spike("ice_crown_front", 0, -3, (2, 2), 4, (14, 0)),
        _spike("ice_crown_front_left", 2.6, -2.4, (2, 2), 2, (12, 16)),
        _spike("ice_crown_front_right", -2.6, -2.4, (2, 2), 2, (12, -16)),
        _spike("ice_crown_left", 3.2, 0.6, (2, 1), 2, (0, 22)),
        _spike("ice_crown_right", -3.2, 0.6, (2, 1), 2, (0, -22)),
        _spike("ice_crown_back_left", 1.6, 3.2, (1, 2), 1, (-16, 8)),
        _spike("ice_crown_back_right", -1.6, 3.2, (1, 2), 1, (-16, -8)),
    ]
    left = [
        Bone("arm_left", "body", (5, 22, 0), cubes=[box(4, 12, -1, 2, 12, 2)]),
        Bone("arm_left_layer", "arm_left", (5, 22, 0), cubes=[
            box(4, 12, -2, 4, 12, 4, inflate=0.25),
            box(7.25, 16, -1, 1, 2, 1)]),                                   # icicle under the outer sleeve hem
        Bone("frost_shoulder_left", "arm_left", (6.5, 24.25, 0), rotation=(0, 0, 18), cubes=[
            box(5.5, 24, -1, 2, 2, 2), box(6, 26, -0.5, 1, 2, 1), box(5, 24, 1, 1, 1, 1)]),
        Bone("frost_elbow_left", "arm_left", (5, 17, 1), cubes=[box(4.5, 16, 0.75, 1, 2, 1)]),
        Bone("leg_left", "root", (2, 12, 0), cubes=[box(1, 0, -1, 2, 12, 2)]),
        Bone("leg_left_layer", "leg_left", (2, 12, 0), cubes=[box(-0.1, 0, -2, 4, 12, 4, inflate=0.25)]),
        Bone("frost_knee_left", "leg_left", (2, 6, -1), cubes=[box(1.5, 5, -1.75, 1, 2, 1)]),
    ]
    right = mirror(left)
    # vanilla bow hold: grip in the right fist; at rest the stave lies along Z through the hand, so
    # with the arm raised level it stands upright, string towards the archer (local +Y).
    # The stave is a D-shaped self bow: a thick wrapped grip, each limb in two segments that curve
    # towards the string, frozen recurved tips with nocks; the string runs tip to tip.
    bow = [
        Bone("bow", "arm_right", (-5, 12.5, 0), cubes=[box(-5.5, 11.5, -1.5, 1, 2, 3)]),
        Bone("bow_upper", "bow", (-5, 12.5, -1.5), rotation=(-8, 0, 0), cubes=[box(-5.5, 12, -5.5, 1, 1, 4)]),
        Bone("bow_upper_tip", "bow_upper", (-5, 12.5, -5.5), rotation=(-22, 0, 0), cubes=[
            box(-5.5, 12, -8.5, 1, 1, 3), box(-5.5, 13, -8.5, 1, 1, 1)]),
        Bone("bow_lower", "bow", (-5, 12.5, 1.5), rotation=(8, 0, 0), cubes=[box(-5.5, 12, 1.5, 1, 1, 4)]),
        Bone("bow_lower_tip", "bow_lower", (-5, 12.5, 5.5), rotation=(22, 0, 0), cubes=[
            box(-5.5, 12, 5.5, 1, 1, 3), box(-5.5, 13, 7.5, 1, 1, 1)]),
        Bone("bow_string", "bow", (-5, 14.6, 0), cubes=[box(-5, 14.1, -7.5, 0, 1, 15)]),
    ]
    return core + left + right + bow


def post_geo(geo: dict) -> None:
    """Vanilla texel density: per-face UVs at 1 texel per model pixel (the build only switches to
    per-face UVs for density > 1, the surface painter needs them)."""
    hd = to_geo_hd(bones(), "geometry.frost_stray", 1, bounds=(2, 3), sizes=(64, 128, 256))
    geo.clear()
    geo.update(hd)


# ---------------------------------------------------------------------------------------- clips
def clips() -> dict:
    idle = {"body": {"rotation": cycle(3.0, 8, lambda ph: [1.2 * wave(ph), 0, 0])},
            "head": {"rotation": cycle(4.5, 12, lambda ph: [2 * wave(ph, 0.3), 14 * wave(ph), 2 * wave(ph, 0.6)])},
            "arm_right": {"rotation": cycle(3.0, 8, lambda ph: [-10 + 2 * wave(ph), 0, -2])},
            "arm_left": {"rotation": cycle(3.0, 8, lambda ph: [-2 * wave(ph), 0, 3 + 1.5 * wave(ph)])},
            "cloak_tail": {"rotation": cycle(3.0, 8, lambda ph: [3 + 2.5 * wave(ph, 0.2), 0, 1.5 * wave(ph, 0.45)])},
            "ice_crown": {"scale": cycle(3.0, 6, lambda ph: [1, 1 + 0.04 * wave(ph), 1])}}

    # Skeleton walk: loose, light, the arms swing opposite to the legs, the bow arm less; the
    # body bobs on each step and the cape trails behind and flaps with the stride.
    period = 1.0
    walk = {"leg_left": {"rotation": cycle(period, 12, lambda ph: [28 * wave(ph), 0, 0])},
            "leg_right": {"rotation": cycle(period, 12, lambda ph: [-28 * wave(ph), 0, 0])},
            "arm_left": {"rotation": cycle(period, 12, lambda ph: [-24 * wave(ph), 0, 3])},
            "arm_right": {"rotation": cycle(period, 12, lambda ph: [-12 + 12 * wave(ph), 0, -2])},
            "body": {"rotation": cycle(period, 12, lambda ph: [2, 4 * wave(ph), 1.5 * wave(ph)])},
            "head": {"rotation": cycle(period, 12, lambda ph: [1.5 * wave(2 * ph), -4 * wave(ph), 0])},
            "root": {"position": cycle(period, 12, lambda ph: [0, 0.5 * (1 - abs(wave(ph))), 0])},
            "cloak_tail": {"rotation": cycle(period, 12, lambda ph: [20 + 6 * wave(2 * ph, 0.15), 0, 3 * wave(ph)])}}

    # Bow shot like the vanilla skeleton (BOW_AND_ARROW pose), with a real draw and release:
    # both arms level, the left hand draws in to the face, the body turns side-on, the limbs bend.
    draw = strike((0.3, 0.7, 0.76, 1.0), {
        "arm_right": ([-88, 6, 0], [-90, 6, 0], [-84, 4, 0]),
        "arm_left": ([-88, 18, 0], [-86, 34, 0], [-80, 8, -10]),
        "body": ([0, -14, 0], [0, -18, 0], [0, -10, 0]),
        "head": ([-2, 14, 0], [-2, 18, 0], [0, 10, 0]),
        "bow_upper": ([-4, 0, 0], [-14, 0, 0], [6, 0, 0]),
        "bow_lower": ([4, 0, 0], [14, 0, 0], [-6, 0, 0]),
        "cloak_tail": ([4, 0, 4], [6, 0, 6], [10, 0, 2]),
        "leg_left": ([-8, 0, 0], [-10, 0, 0], [-6, 0, 0]),
        "leg_right": ([6, 0, 0], [8, 0, 0], [4, 0, 0])})

    # Ice volley: lift both arms to the sky, the crown flares, then thrust both arms forward.
    volley = {"arm_left": {"rotation": kf({0: [0, 0, 0], 0.5: [-170, 0, 12], 1.2: [-175, 0, 16], 1.4: [-90, 0, 0], 1.7: [0, 0, 0]})},
              "arm_right": {"rotation": kf({0: [0, 0, 0], 0.5: [-170, 0, -12], 1.2: [-175, 0, -16], 1.4: [-90, 0, 0], 1.7: [0, 0, 0]})},
              "ice_crown": {"scale": kf({0: [1, 1, 1], 0.5: [1.15, 1.35, 1.15], 1.2: [1.2, 1.5, 1.2], 1.35: [0.9, 0.8, 0.9], 1.5: [1, 1, 1]})},
              "head": {"rotation": kf({0: [0, 0, 0], 0.5: [-20, 0, 0], 1.2: [-22, 0, 0], 1.4: [10, 0, 0], 1.7: [0, 0, 0]})},
              "body": {"rotation": kf({0: [0, 0, 0], 0.5: [-10, 0, 0], 1.4: [10, 0, 0], 1.7: [0, 0, 0]})},
              "cloak_tail": {"rotation": kf({0: [0, 0, 0], 0.5: [8, 0, 0], 1.2: [14, 0, 0], 1.4: [32, 0, 0], 1.7: [0, 0, 0]})},
              "root": {"position": kf({0: [0, 0, 0], 0.5: [0, 1, 0], 1.2: [0, 1.5, 0], 1.4: [0, -0.5, 0], 1.7: [0, 0, 0]})}}
    hurt = hurt_flinch("body", 10)
    hurt["bones"]["head"] = {"rotation": kf({0: [0, 0, 0], 0.08: [-10, 8, 0], 0.3: [0, 0, 0]})}
    hurt["bones"]["cloak_tail"] = {"rotation": kf({0: [0, 0, 0], 0.1: [14, 0, 0], 0.3: [0, 0, 0]})}
    death = death_topple("root", lift=3, roll=90, length=1.0)
    death["bones"]["ice_crown"] = {"position": kf({0: [0, 0, 0], 0.5: [0, 2, -1], 1.0: [0, -1, -4]}),
                                   "rotation": kf({0: [0, 0, 0], 1.0: [40, 0, 25]})}
    death["bones"]["arm_left"] = {"rotation": kf({0: [0, 0, 0], 0.5: [-20, 0, -30], 1.0: [-10, 0, -50]})}
    death["bones"]["head"] = {"rotation": kf({0: [0, 0, 0], 0.6: [0, 0, 10], 1.0: [10, 0, 18]})}
    return {"idle": clip(3.0, idle, loop=True), "walk": clip(period, walk, loop=True), "attack": clip(1.0, draw),
            "volley": clip(1.7, volley), "hurt": hurt, "death": death}


# ---------------------------------------------------------------------------------------- texture
BONE = ["#3f5262", "#6f8898", "#9fb6c4", "#c8dae3", "#eaf5f9"]   # crack, shade, mid, base, lit
HOLLOW = "#1a2630"                                               # nose cavity, mouth gaps
ICE = ["#1d4a73", "#3479b0", "#62bde6", "#aee6f8", "#effcff"]    # deep, shade, cyan core, light, top
RIME = ["#9cc6d3", "#d6eff6"]                                    # frost crust on cloth and bone
WOOD = ["#4a4352", "#6e6679", "#968fa3"]                         # frost-silvered bow wood
LEATHER = ["#1c1a20", "#2e2934", "#4a4152"]
STRING = "#e6f2f6"

PALETTES = {
    False: {"cloth": ["#1f2d35", "#31454f", "#425a65", "#557079", "#6b8890", "#88a5ab"],
            "eye": ["#2a86c8", "#74d0ff", "#e4faff"], "plates": False},
    # Kristallbrecher (Living-Raid): glacier-blue rags studded with ice plates, white-hot eyes
    True: {"cloth": ["#0f2234", "#183552", "#21476c", "#2d5b85", "#3d73a0", "#5590bd"],
           "eye": ["#74d0ff", "#c8f2ff", "#ffffff"], "plates": True},
}

_FACE = {(0, 0, -1): "north", (0, 0, 1): "south", (1, 0, 0): "west", (-1, 0, 0): "east",
         (0, 1, 0): "up", (0, -1, 0): "down"}


def _ctx(bone: str, cube: dict, tx: int, ty: int, p, n, pal: dict) -> SimpleNamespace:
    face = _FACE[tuple(n)]
    uv = cube["uv"][face]
    i, j = tx - int(uv["uv"][0]), ty - int(uv["uv"][1])
    w, h = int(uv["uv_size"][0]), int(uv["uv_size"][1])
    sx, sy, sz = cube["size"]
    off = {"north": 0, "west": sx, "south": sx + sz, "east": 2 * sx + sz}.get(face, 0)
    left = ("_left" in bone) if ("_left" in bone or "_right" in bone) else p[0] > 0
    return SimpleNamespace(bone=bone, face=face, i=i, j=j, w=w, h=h, a=off + i, ring=2 * (sx + sz),
                           x=_m.floor(p[0]), y=_m.floor(p[1]), z=_m.floor(p[2]), px=p[0], py=p[1], pz=p[2],
                           left=left, cube=cube, size=tuple(cube["size"]), pal=pal,
                           cloth=pal["cloth"])


def _role(c) -> tuple[str, int]:
    """Face of a limb (or its layer) as front/back/outer/inner with ``k`` counted from the outer
    edge (front/back faces) or from the front (outer/inner faces)."""
    f = c.face
    if f in ("up", "down"):
        return f, c.i
    if f == "north":
        return "front", (c.w - 1 - c.i) if c.left else c.i
    if f == "south":
        return "back", c.i if c.left else (c.w - 1 - c.i)
    outer = (f == "west") == c.left
    k = c.i if f == "west" else c.w - 1 - c.i
    return ("outer" if outer else "inner"), k


# ---- ice
def _ice(c, glow: bool = False):
    """Crisp ice: light top edge, cyan core on the lit faces, darker blue shade on the far faces."""
    if c.face == "up":
        return (_c(ICE[4]), glow)
    if c.face == "down":
        return _c(ICE[1])
    lit = c.face in ("north", "west")
    if c.j == 0:
        return (_c(ICE[4] if lit else ICE[3]), glow)
    if c.j == c.h - 1 and c.h > 2:
        return _c(ICE[1] if lit else ICE[0])
    if lit:
        return _c(ICE[3] if c.i == 0 and c.w > 1 else ICE[2])
    return _c(ICE[2] if c.i == 0 and c.w > 1 else ICE[1])


def _icicle(c):
    """Hanging icicle: frozen light where it grows out of the cloth, cyan body, dark-blue point."""
    if c.face == "up":
        return _c(ICE[3])
    if c.face == "down":
        return _c(ICE[1])
    lit = c.face in ("north", "west")
    if c.j == 0:
        return _c(ICE[4] if lit else ICE[3])
    return _c(ICE[2] if lit else ICE[1])


def _drip(n: int, row: int):
    """Painted icicle below a hem: ``row`` 0 is the pixel right under the cloth."""
    return _c((ICE[3], ICE[2], ICE[1])[min(row, 2)] if n > 1 else ICE[2])


# ---- bone
def _bone_tone(c, base: int = 3) -> str:
    role, _ = _role(c)
    if role in ("front", "outer"):
        return BONE[base]
    return BONE[base - 1]


ARM_CRACKS = {("outer", 0, 21), ("outer", 1, 20), ("outer", 1, 19)}
LEG_CRACKS = {("outer", 1, 3), ("outer", 0, 2), ("front", 0, 9), ("front", 1, 8)}


def _arm(c):
    role, k = _role(c)
    if c.face == "up":
        return _c(BONE[4])
    if c.face == "down":
        return _c(BONE[1])
    y = c.y
    if (role, k, y) in ARM_CRACKS and c.left:
        return _c(BONE[0])
    if (role, k, y) in {("front", 1, 21), ("front", 0, 20)} and not c.left:
        return _c(BONE[0])
    if y == 23:
        return _c(BONE[4])                                   # shoulder head
    if y == 17:                                              # elbow knob, rimed at the back
        return _c(RIME[1] if role == "back" else BONE[4])
    if y == 16:
        return _c(BONE[1])                                   # joint gap
    if y == 13:
        return _c(BONE[1])                                   # wrist
    if y == 12:                                              # knuckles and finger gaps
        return _c(BONE[3] if (k % 2 == 0) else BONE[1])
    if 14 <= y <= 15 and role in ("front", "back"):         # radius and ulna side by side
        return _c(BONE[3] if k == 0 else BONE[2])
    return _c(_bone_tone(c))


def _leg(c):
    role, k = _role(c)
    if c.face == "up":
        return _c(BONE[3])
    if c.face == "down":
        return _c(BONE[1])
    y = c.y
    if (role, k, y) in LEG_CRACKS and c.left == (role == "outer"):
        return _c(BONE[0])
    if y == 11:
        return _c(BONE[3])                                   # femur head
    if y == 6:                                               # knee cap, rimed in front
        return _c(RIME[1] if role == "front" else BONE[4])
    if y == 5:
        return _c(BONE[1])                                   # knee gap
    if y == 1:
        return _c(BONE[1])                                   # ankle
    if y == 0:                                               # foot: toes lit in front
        return _c(BONE[3] if role == "front" and k == 0 else BONE[2])
    if 2 <= y <= 4 and role == "front":                     # shin crest catches the light
        return _c(BONE[4] if k == 1 else BONE[3])
    return _c(_bone_tone(c))


def _skull(c):
    if c.face == "north":
        x, y = c.x, c.y
        ax = x if x >= 0 else -x - 1                         # 0..3 from the centre outwards
        eye = c.pal["eye"]
        if (x, y) in ((0, 30), (1, 29)):
            return _c(BONE[1])                               # frost crack over the right brow
        if y in (27, 28) and ax in (1, 2):                   # glowing sockets, bright inner corner
            if y == 28:
                return (_c(eye[2] if ax == 1 else eye[1]), True)
            return (_c(eye[1] if ax == 1 else eye[0]), True)
        if y == 29 and ax in (1, 2):
            return _c(BONE[4])                               # brow ridge
        if y == 29 and ax == 3 or y in (27, 28) and ax == 3:
            return _c(BONE[2])                               # temples
        if y in (27, 28) and ax == 0:
            return _c(BONE[3])                               # bridge between the sockets
        if y == 26:
            if ax == 0:
                return _c(HOLLOW)                            # nasal cavity
            return _c(BONE[4] if ax in (1, 2) else BONE[2])  # cheekbones
        if y == 25:                                          # teeth with dark gaps
            if ax == 3:
                return _c(BONE[2])
            return _c(HOLLOW if ax == 2 or (x == 0) else BONE[4])
        if y == 24:
            return _c(BONE[2] if ax < 3 else BONE[1])        # jaw
        return _c(BONE[3])
    if c.face == "up":
        return _c(BONE[3])
    if c.face == "down":
        return _c(BONE[1] if abs(c.px) < 3 and c.pz < 0 else BONE[2])
    if c.y == 24:
        return _c(BONE[1])
    return _c(BONE[2] if c.face != "south" else BONE[1])


def _ribcage(c):
    x, y = c.x, c.y
    f = c.face
    if f == "up":
        return _c(BONE[3])
    if f == "down":
        return _c(BONE[1])
    if f in ("north", "south"):
        spine = x in (-1, 0)
        edge = x in (-4, 3)
        if y == 23:
            return _c(BONE[4] if not edge else BONE[3])      # collarbones / shoulder blades
        if y in (21, 19, 17):                                # ribs, rimed at their ends
            if (f, x, y) in (("north", -3, 21), ("north", 2, 19), ("north", -3, 17), ("south", 2, 21)):
                return _c(RIME[1])
            if spine:
                return _c(BONE[4] if f == "north" else BONE[3])
            return _c(BONE[2] if edge else BONE[3])
        if 14 <= y <= 22:
            if spine:                                        # sternum / spine in segments
                return _c(BONE[2] if y % 2 == 0 else BONE[3])
            return None
        if y == 13:                                          # iliac crests of the pelvis
            if x in (-3, -2, 1, 2):
                return _c(BONE[3])
            return _c(BONE[2]) if spine else None
        if y == 12:
            return _c(BONE[2]) if -3 <= x <= 2 else None
        return None
    # flanks: only the rib ends and the pelvis
    if y == 23 or y in (21, 19, 17):
        return _c(BONE[2])
    if y == 12:
        return _c(BONE[1])
    return None


# ---- cloth
def _cloth(c, tone: int) -> tuple:
    return _c(c.cloth[max(0, min(5, tone))])


def _plate(c, cells: dict):
    """Raid ice plates: 2x2 facets (light top-left, dark bottom-right) at fixed cells."""
    if not c.pal["plates"]:
        return None
    key = (c.face, c.x if c.face in ("north", "south", "up", "down") else c.z, c.y)
    for (face, u0, y0) in cells.get(c.bone, ()):
        if face != c.face:
            continue
        du, dy = key[1] - u0, y0 - key[2]
        if 0 <= du <= 1 and 0 <= dy <= 1:
            return _c(ICE[(4, 3, 2, 1)[dy * 2 + du]])
    return None


PLATES = {"body_layer": [("north", -4, 21), ("north", 2, 17), ("south", -3, 18), ("west", 0, 21), ("east", -1, 16)],
          "arm_left_layer": [("west", -1, 22)], "arm_right_layer": [("east", 0, 21)],
          "head_layer": [("west", -1, 28), ("east", 1, 29), ("south", -2, 30)],
          "leg_left_layer": [("north", 1, 10)], "leg_right_layer": [("north", -3, 9)]}

def _drape(y: int, top: int, hem: int, k: int, folds=(), shift: int = 0) -> int:
    """Tone of a hanging cloth texel: lit along the top, darker towards the torn hem; each fold
    is a 1 px shadow with a lit crest on its near side, gathered at the top so it starts two rows
    down."""
    tone = 5 if y >= top else 4 if y >= top - 2 else 2 if y <= hem + 1 else 3
    if y <= top - 2:
        if k in folds:
            tone -= 1
        elif k + 1 in folds:
            tone += 1
    return tone + shift


FRONT_HEM = {-4: 14, -3: 13, -2: 18, 1: 18, 2: 13, 3: 14}
FRONT_DRIPS = {-3: 1, 2: 1}
FRONT_RIME = {-4: 1, -3: 0, 3: 0}
BACK_HEM = {-4: 13, -3: 14, -2: 12, -1: 13, 0: 14, 1: 12, 2: 13, 3: 14}
BACK_RIME = {-3: 0, 0: 1, 2: 0}
SIDE_HEM = [15, 14, 16, 15]
SIDE_DRIPS = {2: 2}
FRONT_HOLES = {(-3, 17), (-3, 16), (2, 20)}
BACK_HOLES = {(-3, 19), (2, 21), (2, 20)}


def _opening(x: int, y: int) -> bool:
    """Front opening of the cloak below the clasp (the ribs and spine show through)."""
    if y >= 22:
        return False
    return x in (-1, 0) if y >= 18 else x in (-2, -1, 0, 1)


def _hem(c, y: int, hem: int, drips: int, rimed: bool):
    """Below the hem: painted icicles (or nothing); on the hem: frozen or torn dark edge."""
    if y < hem:
        return _drip(drips, hem - 1 - y) if hem - 1 - y < drips else None
    return _c(RIME[0]) if rimed else _cloth(c, 0)


def _cloak(c):
    if c.size == (1, 2, 1):
        return _icicle(c)
    f, x, y = c.face, c.x, c.y
    if f == "down":
        return None
    if f == "up":
        return _cloth(c, 4)
    plate = _plate(c, PLATES)
    if f == "north":
        if y >= 22 and x in (-1, 0):                         # frozen clasp at the throat
            return _c(ICE[(4, 3, 2, 1)[(23 - y) * 2 + (x + 1)]])
        if _opening(x, y) or (x, y) in FRONT_HOLES:
            return None
        hem = FRONT_HEM[x]
        if y <= hem:
            return _hem(c, y, hem, FRONT_DRIPS.get(x, 0), x in FRONT_DRIPS or x in (-4, 3))
        if plate:
            return plate
        if y == 23 and x in FRONT_RIME:
            return _c(RIME[FRONT_RIME[x]])
        edge = _opening(x - 1, y) or _opening(x + 1, y) or (x, y + 1) in FRONT_HOLES
        return _cloth(c, _drape(y, 23, hem, x, (-3, 2), -1 if edge else 0))
    if f == "south":
        if (x, y) in BACK_HOLES:
            return None
        hem = BACK_HEM[x]
        if y <= hem:
            return _hem(c, y, hem, 0, False)
        if plate:
            return plate
        if y == 23 and x in BACK_RIME:
            return _c(RIME[BACK_RIME[x]])
        if (x, y + 1) in BACK_HOLES:
            return _cloth(c, 1)                              # torn edge under the hole
        return _cloth(c, _drape(y, 23, hem, x, (-2, 2)))
    k = c.i if f == "west" else c.w - 1 - c.i              # flanks, front -> back
    hem = SIDE_HEM[k]
    if y <= hem:
        return _hem(c, y, hem, SIDE_DRIPS.get(k, 0), k in SIDE_DRIPS)
    if plate:
        return plate
    if y == 23 and k == 1:
        return _c(RIME[0])
    return _cloth(c, _drape(y, 23, hem, k, (2,)))


def _hood(c):
    size = c.size
    if size == (1, 2, 1):
        return _icicle(c)
    if size == (9, 1, 1):                                   # brim: frosted top, shadowed underside
        if c.face == "up":
            return _c(RIME[1] if c.i % 3 == 1 else RIME[0])
        if c.face == "down":
            return _cloth(c, 0)
        if c.face == "north":
            return _c(RIME[0]) if c.i in (2, 6) else _cloth(c, 4)
        return _cloth(c, 3)
    f, x, y = c.face, c.x, c.y
    if f == "down":
        return None
    if f == "up":
        if (x, c.z) in ((-4, -1), (-3, 2), (3, -1), (2, 3), (-1, 3)):
            return _c(RIME[1])
        if (x, c.z) in ((-4, 0), (-4, -2), (3, 0), (3, 1), (-2, 3), (0, 3)):
            return _c(RIME[0])
        return _cloth(c, 5 if c.z < 0 else 4)
    if f == "north":                                        # hood frames the face
        ax = x if x >= 0 else -x - 1
        reach = {3: 25, 2: 31, 1: 31, 0: 31}[ax]
        if y < reach:
            return None
        if y == reach and ax == 3:
            return _cloth(c, 0)                              # ragged end of the hood edge
        if ax == 3:
            return _cloth(c, 3 if y >= 29 else 2)
        return _cloth(c, 1)                                  # inside of the hood, in shadow
    plate = _plate(c, PLATES)
    if plate:
        return plate
    if f == "south":
        if y == 31 and x in (-3, 0, 2):
            return _c(RIME[1] if x == 0 else RIME[0])
        # the hood is gathered into a point at the back: two folds run down from it
        folds = (-2, 1) if y <= 28 else (-1, 0)
        return _cloth(c, _drape(y, 31, 24, x, folds, -1 if y == 24 else 0))
    k = c.i if f == "west" else c.w - 1 - c.i              # hood sides, front -> back
    if y == 31 and k in (0, 1, 4):
        return _c(RIME[1] if k == 1 else RIME[0])
    fold = 3 + (29 - y) // 3                                 # one fold running down and back
    return _cloth(c, _drape(y, 31, 24, k, (fold,), -1 if y == 24 else 0))


SLEEVE_HEM = {"front": [18, 19, 20, 20], "outer": [19, 18, 19, 18], "back": [19, 18, 20, 20], "inner": [20, 21, 21, 20]}
SLEEVE_DRIPS = {("front", 0): 2, ("outer", 3): 1, ("back", 1): 2}
SLEEVE_FOLDS = {"outer": (2,), "front": (1,), "back": (2,), "inner": ()}
SLEEVE_SHIFT = {"outer": 0, "front": 0, "back": -1, "inner": -2}


def _sleeve(c):
    if c.size == (1, 2, 1):
        return _icicle(c)
    role, k = _role(c)
    y = c.y
    if role == "down":
        return None
    if role == "up":                                         # frost settled on the shoulder
        if c.i in (0, 3) and c.j in (1, 2):
            return _c(RIME[1])
        return _c(RIME[0]) if (c.i, c.j) in ((1, 0), (2, 3), (1, 3)) else _cloth(c, 5)
    hem = SLEEVE_HEM[role][k]
    if y <= hem:
        return _hem(c, y, hem, SLEEVE_DRIPS.get((role, k), 0), (role, k) in SLEEVE_DRIPS or (role, k) == ("outer", 1))
    plate = _plate(c, PLATES)
    if plate:
        return plate
    return _cloth(c, _drape(y, 23, hem, k, SLEEVE_FOLDS[role], SLEEVE_SHIFT[role]))


LEG_HEM = {"front": [8, 7, 9, 8], "outer": [9, 10, 8, 9], "back": [7, 8, 7, 9], "inner": [10, 11, 10, 11]}
LEG_DRIPS = {("front", 1): 2, ("back", 0): 1, ("outer", 2): 1}


def _rags(c):
    """Leg rags: strips of cloth hanging from under the cloak to above the knees."""
    role, k = _role(c)
    y = c.y
    if role == "down":
        return None
    if role == "up":
        return _cloth(c, 1)
    hem = LEG_HEM[role][k]
    if y <= hem:
        return _hem(c, y, hem, LEG_DRIPS.get((role, k), 0), (role, k) in LEG_DRIPS)
    plate = _plate(c, PLATES)
    if plate:
        return plate
    if y == 11 or role == "inner":
        return _cloth(c, 1)                                  # in the shadow of the cloak / between the legs
    strip = 3 if k % 2 == 0 else 2                           # alternate strips, the outer side lit
    return _cloth(c, strip + (1 if role == "outer" else 0) - (1 if y == hem + 1 else 0))


CAPE_HEM = {-3: 7, -2: 9, -1: 6, 0: 8, 1: 13, 2: 7, 3: 9}
CAPE_DRIPS = {-3: 1, 0: 2, 2: 1, -2: 1}


def _cape(c):
    if c.face not in ("north", "south"):
        return None
    x, y = c.x, c.y
    if x == 1 and y <= 12:
        return None                                          # torn slit splits the cape into tails
    hem = CAPE_HEM[x]
    if y <= hem:
        if c.face == "north" and y == hem:
            return _cloth(c, 0)
        return _hem(c, y, hem, CAPE_DRIPS.get(x, 0), x in CAPE_DRIPS)
    if c.face == "north":                                    # inside of the cape
        return _cloth(c, 1)
    return _cloth(c, _drape(y, 14, hem, x, (-2, 2), -1 if x in (0, 2) and y <= 12 else 0))


# ---- bow
def _bow(c):
    f = c.face
    if c.bone == "bow_string":
        return _c(STRING)
    if c.bone == "bow":                                      # leather-wrapped grip, raised band
        if f == "down":
            return _c(LEATHER[0])
        if f == "up":
            return _c(LEATHER[2])
        return _c(LEATHER[2] if c.z == 0 and f in ("west", "east") or f in ("north", "south") and c.j == 0 else LEATHER[1])
    az = abs(c.pz)
    if c.bone.endswith("_tip") and (az >= 7 or c.size == (1, 1, 1)):
        return _ice(c)                                       # frozen recurved tips and nocks
    if f == "up":
        return _c(WOOD[2])                                   # belly towards the string, lit
    if f == "down":
        return _c(WOOD[0])
    if f in ("north", "south"):
        return _c(WOOD[0])
    if c.bone.endswith("_tip") and az < 6.6:
        return _c(WOOD[0])                                   # joint between the limb segments
    return _c(WOOD[1])


# ---- dispatch
def _paint(bone: str, c):
    if bone.startswith("bow"):
        return _bow(c)
    if bone.startswith("ice_crown_"):
        return _ice(c, glow=True)
    if bone.startswith("frost_"):
        return _ice(c)
    if bone == "head":
        return _skull(c)
    if bone == "head_layer":
        return _hood(c)
    if bone == "body":
        return _ribcage(c)
    if bone == "body_layer":
        return _cloak(c)
    if bone == "cloak_tail":
        return _cape(c)
    if bone.startswith("arm_") and bone.endswith("_layer"):
        return _sleeve(c)
    if bone.startswith("leg_") and bone.endswith("_layer"):
        return _rags(c)
    if bone.startswith("arm_"):
        return _arm(c)
    if bone.startswith("leg_"):
        return _leg(c)
    return None


def _material(raid: bool):
    pal = PALETTES[raid]

    def material(p, cube, name):
        for tx, ty, point, normal in _texels(cube):
            out = _paint(name, _ctx(name, cube, tx, ty, point, normal, pal))
            colour, glow = out if isinstance(out, tuple) and len(out) == 2 and not isinstance(out[0], int) else (out, False)
            if colour is None:
                continue
            p.img.putpixel((tx, ty), colour)
            if glow:
                p.glow.putpixel((tx, ty), colour)
    return material


SPEC = {
    "name": "Frost Stray", "name_de": "Frost-Eiswanderer", "faction": "Living",
    "summary": "Zum Frost-Wiedergänger gewordener Streuner: bereifte, blassblaue Knochen mit Eiskristallen an Schultern, Gelenken und Wirbelsäule, eine zerrissene, gefrorene Kutte mit Eiszapfen an Saum und Ärmeln, eine Krone aus scharfen Eisstacheln auf der Kapuze und blassblau leuchtende Augenhöhlen. Hält den Bogen wie ein Vanilla-Skelett, spannt ihn seitlich stehend und lässt die Wurfarme zurückschnellen.",
    "abilities": ["Eisbogen-Schuss mit Verlangsamung", "Aufgeladene Eissalve", "Leuchtende Eiskrone"],
    "sounds": ["frost_stray/ambient", "frost_stray/hurt", "frost_stray/death", "frost_stray/volley"],
    "triggers": ["volley"],
    "density": 1, "post_geo": post_geo, "bones": bones, "clips": clips, "scale": 1.0, "bounds": (2, 3),
    "materials": [("*", _material(False))],
    "texture_variants": {"_raid": [("*", _material(True))]},
}
