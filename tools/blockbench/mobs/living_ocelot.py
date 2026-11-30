"""Living Ocelot (Minecrafty pass on top of the middle-way and personality work, 29.11.2026).

Character: a shy, agile, curious jungle cat - a stealthy hunter that turns loyal once trusted.
Minecrafty (owner): the face is the vanilla ocelot face, pixel for pixel, and the whole mob uses
the vanilla texel size, so it sits next to a vanilla ocelot without looking foreign. The rework
shows in the shapes and the motion, not in fine pixels.

Model (faces -Z, model left = +X):
* vanilla head: the 5 x 4 x 5 skull and the 3 x 2 x 2 nose cube exactly where vanilla has them;
* upright cat ears (owner: ears point straight UP): a 2 x 1 base with a 1 px tip above the outer
  side; own bones (perk, twitch, flatten);
* the vanilla 4 px wide body, 16 px long: a 6 px deep chest and a hind body with the belly tucked
  up by 1 px (same back line and length as vanilla);
* legs split at the elbow / knee (vanilla 2 px thickness, vanilla lengths 10 and 7) with chunky
  paws that reach 1 px forward;
* tail in 3 links (8 + 4 + 4 px, the vanilla length).
Texture: density 1 (vanilla texel size) everywhere. Head and nose are sampled 1:1 from the vanilla
1.20.1 ocelot texture (green eyes with the white outer pixel, dark nose pixel, striped forehead).
Body, legs and tail are painted in the vanilla ocelot palette with flat tones (light back, coat
flanks, a shade towards the cream belly) and a calm, hand-placed set of single and paired spots,
cream inner ears with dark backs, a ringed tail with a dark tip and darker paw pads.

Clips: idle (stands, sits down like the vanilla cat, looks round with a curious head tilt, licks
a fore paw, tail curled around the feet with a tip flick, ear twitches, stands up again), walk
(trot, tail raised with a hooked tip and a travelling sway, wrists and hocks fold in the swing),
sneak (low stalk: body and head down, ears flat, low tail with a twitching tip), run (bounding
half-bound sprint, ears back, tail streaming), attack (quick left-right paw swat), pounce (crouch
with butt-wiggle and tail-tip lashing, big leap with the fore paws reaching, land and absorb),
hurt (ears flatten, flinch), death.
"""
from __future__ import annotations

import math

from surface import VanillaModel, VanillaPart, hexc, surface_material
from umr_mob import Bone, box, clip, death_topple, kf, to_geo_hd

TAIL_REST = 51.57                     # vanilla tail1.xRot = 0.9 rad
TAIL2_REST = 99.0 - TAIL_REST         # vanilla tail2.xRot = 1.7279 rad (absolute), chained to tail
TAIL3_REST = 20.0                     # relaxed hook of the last links
TAIL4_REST = 16.0
REST = {"tail": [TAIL_REST, 0, 0], "tail_2": [TAIL2_REST, 0, 0], "tail_3": [TAIL3_REST, 0, 0],
        "tail_4": [TAIL4_REST, 0, 0]}
# clips state full poses (clips_absolute): the build subtracts the rest rotations


# ---------------------------------------------------------------- model
def _leg_pair(side: str, s: int) -> list[Bone]:
    """Fore leg (upper arm + forearm with paw) and hind leg (haunch + shank with paw); s = +1 left."""
    fx, hx = 0.2, 0.1                    # vanilla leg offsets from the centre line
    fl = (lambda a, w: a if s > 0 else -(a + w))
    return [
        # upper arm: the shoulder joint sits inside the chest (y 7.5), the part above it stays hidden in
        # the chest at every swing, so a raised leg always comes out of the chest, never off the back
        Bone(f"leg_front_{side}", "root", (s * 1.2, 7.5, -4), cubes=[box(fl(fx, 2), 4.9, -5, 2, 5, 2)]),
        Bone(f"leg_front_{side}_lower", f"leg_front_{side}", (s * 1.2, 4.9, -4),
             cubes=[box(fl(fx, 2), 0.9, -5, 2, 4, 2),            # forearm
                    box(fl(fx, 2), -0.1, -6, 2, 1, 3),           # paw, 1 px toes in front
                    box(fl(fx, 2), 4.4, -5, 2, 1, 2, inflate=-0.05)]),   # elbow plug: fills the bend
        # haunch: a 4 px deep thigh that stands 0.5 px out of the flank (the cat's hip muscle)
        Bone(f"leg_back_{side}", "root", (s * 1.1, 7, 7), cubes=[box(fl(0.5, 2), 3, 5, 2, 5, 4)]),
        Bone(f"leg_back_{side}_lower", f"leg_back_{side}", (s * 1.1, 3, 7.5),
             cubes=[box(fl(hx, 2), 1, 6.5, 2, 2, 2),             # shank
                    box(fl(hx, 2), 0, 5.5, 2, 1, 3),             # paw
                    box(fl(hx, 2), 2.5, 6.5, 2, 1, 2, inflate=-0.05)]),  # hock plug: fills the bend
    ]


def bones() -> list[Bone]:
    return [
        Bone("root", None, (0, 0, 0)),
        Bone("body", "root", (0, 12, -10), cubes=[
            box(-2, 6, -7, 4, 4, 6),            # deep chest, upper part
            box(-2, 4, -5, 4, 2, 4),            # lower chest behind the chamfered front corner
            box(-2, 10, -6, 4, 1, 3),           # withers over the shoulder blades
            box(-2, 6, -1, 4, 4, 5),            # waist, belly tucked up 2 px
            box(-2, 5, 4, 4, 5, 5),             # hind body / rump
        ]),
        # cream chest bib: a rigid 45 degree chamfer flush across the chest's front-bottom corner (part of
        # the chest outline, never moves on its own). Sitting, it faces straight forward: a lit cream chest
        Bone("chest_bib", "body", (0, 4, -5), rotation=(-45, 0, 0), cubes=[box(-2, 4, -8, 4, 2, 3, inflate=-0.05)]),
        # the vanilla head, carried 1 px higher than vanilla (alert, head up)
        Bone("head", "root", (0, 10, -9), cubes=[
            box(-2.5, 8, -12, 5, 4, 5),         # vanilla skull
            box(-1.5, 8, -13, 3, 2, 2),         # vanilla nose cube (the muzzle)
            box(-1.5, 6.5, -9, 3, 2, 2, inflate=-0.05),   # throat / neck, 0.5 px up into the skull
            box(2.5, 8, -10, 1, 2, 2),          # cheek fur, sides only (behind the face plane)
            box(-3.5, 8, -10, 1, 2, 2),
        ]),
        # triangular cat ears on the top corners of the skull: 3 px base (1 px over the side, framing
        # the face with the cheek ruff), 2 px middle, 1 px centred tip
        *[Bone(f"ear_{side}", "head", (s * 2, 12, -8.5), cubes=[
            box(s * 2 - 1.5, 12, -9, 3, 1, 1), box(s * 2 - 1, 13, -9, 2, 1, 1), box(s * 2 - 0.5, 14, -9, 1, 1, 1),
            # root: 1 px of the ear sunk into the skull (and down the skull corner under the 1 px
            # overhang), so a tilted or flicked ear never lifts off and its overhang never floats
            box(s * 2 - 1.5, 11, -9, 3, 1, 1, inflate=-0.05)])
          for side, s in (("left", 1), ("right", -1))],
        *_leg_pair("left", 1),
        *_leg_pair("right", -1),
        # tail 8 + 4 + 2 + 2 px (the vanilla length), the two short tip links curl
        Bone("tail", "root", (0, 9, 8), rotation=tuple(REST["tail"]), cubes=[box(-0.5, 1, 8, 1, 8, 1)]),
        # joints pivot on the centre line of the 1 px tail; a joint plug fills the bend at any curl
        Bone("tail_2", "tail", (0, 1, 8.5), rotation=tuple(REST["tail_2"]),
             cubes=[box(-0.5, -3, 8, 1, 4, 1), box(-0.5, 0.5, 8, 1, 1, 1, inflate=-0.05)]),
        Bone("tail_3", "tail_2", (0, -3, 8.5), rotation=tuple(REST["tail_3"]),
             cubes=[box(-0.5, -5, 8, 1, 2, 1), box(-0.5, -3.5, 8, 1, 1, 1, inflate=-0.05)]),
        Bone("tail_4", "tail_3", (0, -5, 8.5), rotation=tuple(REST["tail_4"]),
             cubes=[box(-0.5, -7, 8, 1, 2, 1), box(-0.5, -5.5, 8, 1, 1, 1, inflate=-0.05)]),
    ]


def post_geo(geo: dict) -> None:
    """Vanilla texel density with per-face UVs (the build only builds per-face UVs above density 1,
    the surface painter needs them). Every face rect then gets a 1 px border (filled with its own
    edge colours in ``details``), so no neighbouring texel can bleed in as a thin line at an edge."""
    hd = to_geo_hd(bones(), "geometry.living_ocelot", 1, bounds=(3, 2), sizes=(64, 128, 256))
    rects = [(f["uv_size"][0], f["uv_size"][1], f) for b in hd["minecraft:geometry"][0]["bones"]
             for c in b.get("cubes", []) for f in c["uv"].values()]
    rects.sort(key=lambda r: (-r[1], -r[0]))
    for size in (64, 128, 256):
        x = y = row = 0
        pos, ok = [], True
        for w, h, f in rects:
            if x + w + 2 > size:
                x, y, row = 0, y + row, 0
            if y + h + 2 > size:
                ok = False
                break
            pos.append((f, x + 1, y + 1))
            x, row = x + w + 2, max(row, h + 2)
        if ok:
            break
    for f, u, v in pos:
        f["uv"] = [u, v]
    desc = hd["minecraft:geometry"][0]["description"]
    desc["texture_width"] = desc["texture_height"] = size
    geo.clear()
    geo.update(hd)


def details(painter, geo: dict) -> None:
    """Dilate every face rect by 1 px into its padding (same colours at the edges: no UV bleeding)."""
    img = painter.img
    for b in geo["minecraft:geometry"][0]["bones"]:
        for c in b.get("cubes", []):
            for f in c["uv"].values():
                (u, v), (w, h) = f["uv"], f["uv_size"]
                u, v, w, h = int(u), int(v), int(abs(w)), int(abs(h))
                for xx in range(-1, w + 1):
                    for yy in range(-1, h + 1):
                        if 0 <= xx < w and 0 <= yy < h:
                            continue
                        sx, sy = min(max(xx, 0), w - 1), min(max(yy, 0), h - 1)
                        img.putpixel((u + xx, v + yy), img.getpixel((u + sx, v + sy)))


# ---------------------------------------------------------------- texture (density 1, vanilla palette)
# the vanilla ocelot head (skull + nose cube) with its texture, sampled 1:1
VANILLA_HEAD = VanillaModel("ocelot.png", [
    VanillaPart("head", (0, 0), (-2.5, -2, -3, 5, 4, 5), pivot=(0, 14, -9)),
    VanillaPart("nose", (0, 24), (-1.5, -0.001, -4, 3, 2, 2), pivot=(0, 14, -9)),
], tolerance=0.3)

LIGHT, COAT, COAT_2, SHADE = "#ffdd74", "#f0cb74", "#f1b363", "#db9e55"     # vanilla coat tones
RING, WARM = "#8e552a", "#de9a48"            # rosette: dark vanilla spot ring around a warm centre
DARK = "#5e3618"                             # spine line, ear backs, tail tip
CREAM, CREAM_LT, WHITE = "#f2d19a", "#f6e3aa", "#fff4dc"
PINK = "#eaa58e"                             # inner ear
PAD = "#7a4a26"

# rosettes as small pixel stamps: rows top -> bottom, columns front (-Z) -> back (+Z)
ROS = {"o": [".DD.", "DWWD", ".DD."],      # oval ring
       "c": [".DD", "DW.", ".DD"],          # ring open to the back
       "u": ["D.D", "DWD"]}                 # half ring


def _stamp(out: dict, kind: str, z0: int, y0: int) -> None:
    for r, row in enumerate(ROS[kind]):
        for c, ch in enumerate(row):
            if ch != ".":
                out[(z0 + c, y0 - r)] = RING if ch == "D" else WARM


def _flank(stamps, dashes) -> dict:
    out: dict = {}
    for kind, z0, y0 in stamps:
        _stamp(out, kind, z0, y0)
    for z, y in dashes:
        out[(z, y)] = RING
    return out


# (tz, ty) -> colour; tz = floor(z), ty = floor(y). A neck stripe in front, two rosettes along the
# flank (chest behind the elbow, waist); the haunch carries its own rosette. Calm on purpose.
FLANK_L = _flank([("u", -3, 8), ("o", 0, 9)], [(-7, 8), (-6, 8), (5, 9)])
FLANK_R = _flank([("c", -3, 9), ("o", 0, 8)], [(-7, 7), (-6, 7), (6, 9)])
# spine: a broken dark line that wanders between the two centre columns
SPINE = {(-1, z) for z in (-6, -5, 0, 1, 6, 7)} | {(0, z) for z in (-3, -2, 3, 4)}


def _f(v: float) -> int:
    return math.floor(v + 1e-6)


def _body(x, y, z, n):
    tx, ty, tz = _f(x), _f(y), _f(z)
    if n[1] > 0.5:                                  # back: light coat, spine line
        return hexc(DARK) if (tx, tz) in SPINE else hexc(LIGHT)
    if n[1] < -0.5:                                 # cream belly, pale brisket (faces forward when sitting)
        return hexc(WHITE) if z < -1 else hexc(CREAM)   # pale chest: it faces forward when sitting
    if n[2] < -0.5:                                 # chest front: cream throat bib, coat edges
        if ty >= 10:
            return hexc(LIGHT)
        if ty == 8 and tx in (-2, 1):
            return hexc(RING)                       # broken collar line round the neck
        if abs(x) < 1.01 and ty < 9:
            return hexc(CREAM_LT if ty >= 6 else CREAM)
        return hexc(COAT)
    if n[2] > 0.5:                                  # rump
        if ty <= 5:
            return hexc(CREAM)
        return hexc(COAT) if ty >= 8 else hexc(COAT_2)
    if ty >= 10:                                    # withers sides
        return hexc(LIGHT)
    spot = (FLANK_L if x > 0 else FLANK_R).get((tz, ty))
    if spot:
        return hexc(spot)
    bottom = 4 if z < -1 else (6 if z < 4 else 5)   # lowest row of chest / waist / rump
    if ty == bottom:
        return hexc(CREAM)                          # cream belly line
    if ty == bottom + 1:
        return hexc(COAT_2)
    if ty == 9:
        return hexc(LIGHT)
    return hexc(COAT)


def _head(x, y, z, n):
    if y < 7.98:                                    # throat: cream, a coat edge on the sides
        return hexc(CREAM_LT) if n[2] < -0.5 or n[1] < -0.5 else hexc(CREAM)
    if abs(x) > 2.51 or (abs(x) > 2.49 and n[0] * x > 0 and -10 <= z <= -8 and y < 10):
        return _cheek(x, y, z, n)
    c = VANILLA_HEAD.sample((x, y, z), n)
    if c is not None and n[0] * x > 0.5 and _f(z) == -13 and _f(y) == 9:
        return hexc(WHITE)                          # whisker pad pixel on the muzzle side
    return c if c is not None else hexc(COAT)


def _cheek(x, y, z, n):
    ty, tz = _f(y) - 1, _f(z)
    if n[2] < -0.5:                                 # front of the ruff: whisker pixels
        return hexc(CREAM_LT) if ty == 8 else hexc(CREAM)
    if n[1] < -0.5:
        return hexc(CREAM)
    if n[1] > 0.5:
        return hexc(COAT)
    if abs(n[0]) > 0.5:                             # outer side: the dark cheek stripe running back
        if ty == 8:
            return hexc(RING) if tz == -9 else hexc(COAT)
        return hexc(CREAM)
    return hexc(COAT_2)


def _ear(x, y, z, n):
    dx = abs(x) - 2                                 # across the ear: -1.5 (inner edge) .. 1.5 (outer edge)
    row = _f(y) - 12                                # 0 base, 1 middle, 2 tip
    if row < 0:                                     # root on the skull corner: coat like the ear rim
        return hexc(DARK) if n[2] > 0.5 else hexc(COAT_2)
    if row >= 2:                                    # the tip: coat in front, dark tuft on top and back
        return hexc(SHADE) if n[2] < -0.5 or abs(n[0]) > 0.5 else hexc(DARK)
    if n[2] < -0.5:                                 # front: pink inner ear inside a coat rim
        if row == 0:
            return hexc(PINK) if abs(dx) < 0.5 else hexc(COAT_2)
        return hexc(PINK) if dx < 0 else hexc(COAT_2)
    if n[2] > 0.5:                                  # back: dark with the ocelot's pale ear spot
        return hexc(CREAM_LT) if row == 0 and abs(dx) < 0.5 else hexc(DARK)
    return hexc(SHADE)


# leg bands / rosette on the outer leg faces, (tz, ty)
ARM_BANDS = {(-5, 7): RING, (-4, 7): RING, (-4, 3): RING}
THIGH_ROS = {(6, 7): RING, (7, 7): RING, (5, 6): RING, (6, 6): WARM, (7, 6): WARM, (8, 6): RING,
             (6, 5): RING}
SHANK_BANDS = {(7, 2): RING}


def _leg(bone, x, y, z, n):
    left = x > 0
    outer = (n[0] > 0.5) if left else (n[0] < -0.5)
    inner = (n[0] < -0.5) if left else (n[0] > 0.5)
    front = bone.startswith("leg_front")
    paw = y < (0.9 if front else 1.0) + 1e-3
    tz, ty = _f(z), _f(y)
    if n[1] < -0.5:
        return hexc(PAD)                            # paw pads
    if paw:
        if n[1] > 0.5:                              # toes: lighter front row
            return hexc(CREAM_LT) if z < (-5 if front else 6.5) else hexc(CREAM)
        return hexc(CREAM_LT) if n[2] < -0.5 else hexc(CREAM)
    if outer:
        bands = ARM_BANDS if front else (SHANK_BANDS if bone.endswith("_lower") else THIGH_ROS)
        spot = bands.get((tz, ty))
        if spot:
            return hexc(spot)
    if inner:
        return hexc(CREAM)
    if n[2] > 0.5:
        return hexc(COAT_2)                         # back of the leg in shadow
    if n[1] > 0.5:
        return hexc(LIGHT)
    return hexc(COAT)


def _tail(bone, x, y, z, n):
    k = 9 - y if bone == "tail" else 8 + (1 - y)    # length from the tail root: 0 .. 16
    under = n[2] < -0.5                             # the local -Z face is the underside at rest
    kk = _f(k)
    if kk >= 14:
        return hexc(DARK)                           # dark tip
    if kk in (5, 8, 11):
        return hexc(RING)                           # rings, closer towards the tip
    if under:
        return hexc(CREAM)
    if kk == 2 and n[2] > 0.5:
        return hexc(RING)                           # a short spine dash at the root
    return hexc(LIGHT) if n[2] > 0.5 else hexc(COAT)


def _paint(bone: str, p, n):
    x, y, z = p
    if bone == "body":
        return _body(x, y, z, n)
    if bone == "chest_bib":
        return hexc(WHITE) if n[1] < -0.5 else hexc(CREAM_LT)
    if bone == "head":
        return _head(x, y, z, n)
    if bone.startswith("ear_"):
        return _ear(x, y, z, n)
    if bone.startswith("leg_"):
        return _leg(bone, x, y, z, n)
    if bone.startswith("tail"):
        return _tail(bone, x, y, z, n)
    return None


# ---------------------------------------------------------------- animation helpers
ANIM_BONES = ("root", "body", "head", "ear_left", "ear_right", "leg_front_left", "leg_front_right",
              "leg_back_left", "leg_back_right", "leg_front_left_lower", "leg_front_right_lower",
              "leg_back_left_lower", "leg_back_right_lower", "tail", "tail_2", "tail_3", "tail_4")
LEGS = ("leg_front_left", "leg_front_right", "leg_back_left", "leg_back_right")
LOWER = {f"{b}_lower": b for b in LEGS}       # forearm / shank -> its upper leg
ZERO = [0.0, 0.0, 0.0]
EAR_TILT = {"ear_left": [0, 0, 10], "ear_right": [0, 0, -10]}


def _ease(a: float) -> float:
    return 0.5 - 0.5 * math.cos(math.pi * min(max(a, 0.0), 1.0))


def _add(*vs):
    return [sum(v[i] for v in vs) for i in range(3)]


def _default(bone: str, ch: str):
    return list(REST.get(bone, ZERO)) if ch == "rot" else list(ZERO)


def pose(**bones_):
    """Pose = {bone: {"rot": [...], "pos": [...]}}; keyword values are (rot,) or (rot, pos)."""
    out = {}
    for b, v in bones_.items():
        out[b] = {"rot": list(v[0])}
        if len(v) > 1:
            out[b]["pos"] = list(v[1])
    return out


def _merge(*poses):
    out: dict = {}
    for p in poses:
        for b, chans in p.items():
            out.setdefault(b, {}).update(chans)
    return out


def _timeline(keys):
    """keys = [(t, pose)], sorted: eased (ease-in-out) interpolation per bone and channel."""
    def f(bone, ch, t):
        def val(p):
            return p.get(bone, {}).get(ch, _default(bone, ch))
        if t <= keys[0][0]:
            return val(keys[0][1])
        for (t0, p0), (t1, p1) in zip(keys, keys[1:]):
            if t <= t1:
                a = _ease((t - t0) / (t1 - t0)) if t1 > t0 else 1.0
                v0, v1 = val(p0), val(p1)
                return [v0[i] + (v1[i] - v0[i]) * a for i in range(3)]
        return val(keys[-1][1])
    return f


def _bake(length: float, fn, fps: int = 20, bones_=ANIM_BONES) -> dict:
    """Sample fn(bone, ch, t) -> vec into rotation/position keyframes for every bone and channel."""
    steps = max(2, round(length * fps))
    out: dict = {}
    inner = fn

    def fn(b, ch, t):                       # noqa: F811 - the tip link curls on with the third link
        if b == "tail_4":
            v = inner("tail_3", ch, t)
            return [0.8 * v[0], 0.8 * v[1], v[2]] if ch == "rot" else list(ZERO)
        v = inner(b, ch, t)
        if ch == "rot" and b in EAR_TILT:       # the ears always stand a little outward, like a cat's
            v = _add(v, EAR_TILT[b])
        return v
    for b in bones_:
        for ch, key in (("rot", "rotation"), ("pos", "position")):
            pts = {round(length * i / steps, 4): fn(b, ch, length * i / steps) for i in range(steps + 1)}
            # every channel is keyed, even at rest: an action clip then fully replaces the
            # locomotion pose underneath (no sitting body left under a paw swat)
            out.setdefault(b, {})[key] = kf(pts)
    return out


def _bump(t: float, t0: float, dur: float) -> float:
    """0 -> 1 -> 0 over [t0, t0 + dur] (a twitch / flick)."""
    if t < t0 or t > t0 + dur:
        return 0.0
    return math.sin(math.pi * (t - t0) / dur)


def _sin(t: float, period: float, phase: float = 0.0) -> float:
    return math.sin(2 * math.pi * (t / period + phase))


# ---------------------------------------------------------------- key poses
STAND = pose(ear_left=([6, 0, 0],), ear_right=([6, 0, 0],),
             tail=([58, 0, 0],), tail_2=([52, 0, 0],), tail_3=([30, 0, 0],))   # tail curves up into a J
# vanilla CatModel sitting pose (body PI/4 and offsets), legs kept on the ground, tail curled round
SIT = pose(
    body=([-45, 0, 0], [0, 4, 5]),
    head=([0, 0, 0], [0, 3.3, 3]),             # head back on the chest top, the throat bridges to the chest
    # fore legs straight and vertical under the shoulders (the shoulder joint of the raised chest sits
    # right above them), paws together
    leg_front_left=([0, 0, 0], [0, 0.1, 0]), leg_front_right=([0, 0, 0], [0, 0.1, 0]),
    leg_front_left_lower=([0, 0, 0],), leg_front_right_lower=([0, 0, 0],),
    # haunches angled forward beside the rump, shank upright, hind paws flat under the knees
    # thighs lie forward along the sitting rump (hip at the rump's side), shanks upright, paws flat
    leg_back_left=([-90, 0, 0], [0, -3.5, -3.5]), leg_back_right=([-90, 0, 0], [0, -3.5, -3.5]),
    leg_back_left_lower=([90, 0, 0],), leg_back_right_lower=([90, 0, 0],),
    tail=([92, 70, 0], [0, -8, -2]), tail_2=([0, 0, -50],), tail_3=([0, 0, -55],),   # wrapped round the paws
    ear_left=([6, 0, 0],), ear_right=([6, 0, 0],),
)
LOOK_L = pose(head=([-4, 32, 0], [0, 3.3, 3]))
LOOK_R = pose(head=([-2, -30, -10], [0, 3.3, 3]))                       # curious head tilt
GROOM = pose(leg_front_left=([-60, 0, -8], [0, 0.1, 0]), leg_front_left_lower=([-74, 0, 0],),
             head=([44, 10, 8], [0, 3.3, 3]),
             ear_left=([-8, 0, 0],), ear_right=([-8, 0, 0],))


def _idle():
    L = 12.0
    sit_look_l, sit_look_r, sit_groom = _merge(SIT, LOOK_L), _merge(SIT, LOOK_R), _merge(SIT, GROOM)
    base = _timeline([(0.0, STAND), (0.9, STAND), (1.7, SIT), (2.3, SIT), (2.8, sit_look_l), (3.6, sit_look_l),
                      (4.1, SIT), (4.6, sit_groom), (6.2, sit_groom), (6.7, SIT), (7.1, sit_look_r),
                      (8.0, sit_look_r), (8.5, SIT), (9.4, STAND), (L, STAND)])
    sitting = _timeline([(0.0, {"w": {"rot": ZERO}}), (0.9, {"w": {"rot": ZERO}}), (1.7, {"w": {"rot": [1, 0, 0]}}),
                         (8.5, {"w": {"rot": [1, 0, 0]}}), (9.4, {"w": {"rot": ZERO}}), (L, {"w": {"rot": ZERO}})])

    def fn(b, ch, t):
        v = base(b, ch, t)
        if ch != "rot":
            return v
        s = sitting("w", "rot", t)[0]          # 0 standing .. 1 sitting
        stand = 1.0 - s
        if b == "head":
            # licking: small quick nods while the paw is up; standing: a slow look round
            lick = 5 * _sin(t, 0.4) * _ease((t - 4.6) / 0.3) * _ease((6.2 - t) / 0.3)
            v = _add(v, [lick + 2 * stand * _sin(t, 6), 14 * stand * _bump(t, 9.6, 2.4), 0])
        elif b == "ear_left":
            v = _add(v, [-30 * _bump(t, 0.35, 0.2) - 30 * _bump(t, 3.2, 0.22) - 30 * _bump(t, 10.6, 0.22), 0,
                         12 * _bump(t, 3.2, 0.22) + 10 * _bump(t, 0.35, 0.2)])
        elif b == "ear_right":
            v = _add(v, [-30 * _bump(t, 7.6, 0.22) - 30 * _bump(t, 11.2, 0.22), 0, -12 * _bump(t, 7.6, 0.22)])
        elif b == "tail":
            v = _add(v, [0, 6 * stand * _sin(t, 4.0), 0])
        elif b == "tail_2":
            v = _add(v, [0, -12 * stand * _sin(t, 4.0, 0.15), 0])        # slow S-curve while standing
        elif b == "tail_3":
            flick = _bump(t, 3.0, 0.5) + _bump(t, 5.4, 0.5) + _bump(t, 7.4, 0.5)
            curl = _bump(t, 0.1, 0.8) + _bump(t, 10.0, 1.4)            # the tip curls into a hook and lets go
            v = _add(v, [-25 * s * flick + 35 * stand * curl, 16 * stand * _sin(t, 4.0, 0.3), 0])
        elif b == "leg_front_left":
            v = _add(v, [-4 * _sin(t, 0.4) * _ease((t - 4.6) / 0.3) * _ease((6.2 - t) / 0.3), 0, 0])
        elif b == "body":
            v = _add(v, [0.6 * _sin(t, 3.0), 0, 0])                       # breathing
        return v
    return clip(L, _bake(L, fn, fps=15), loop=True)


def _trot(t: float, period: float, amp: float, offset: float) -> float:
    """Vanilla leg swing cos(limbSwing * 0.6662 + offset) * amount; offset as phase 0..1."""
    return amp * math.cos(2 * math.pi * (t / period + offset))


TROT = {"leg_back_left": 0.0, "leg_front_right": 0.0, "leg_back_right": 0.5, "leg_front_left": 0.5}


def _walk():
    W, step = 1.6, 0.8                      # two strides per loop

    def fn(b, ch, t):
        ph = t / step
        if ch == "pos":
            if b == "body":
                return [0, 0.5 * abs(math.sin(2 * math.pi * ph)), 0]
            if b == "head":
                return [0, 0.5 * abs(math.sin(2 * math.pi * ph + 0.6)), 0]
            return list(ZERO)
        if b in TROT:
            return [_trot(t, step, 30, TROT[b]), 0, 0]
        if b in LOWER:                      # paw stays flat in the stance, wrist / hock fold in the swing
            th = 2 * math.pi * (t / step + TROT[LOWER[b]])
            flex = 45 if "front" in b else 35
            return [-0.5 * 30 * math.cos(th) + flex * max(0.0, math.sin(th)), 0, 0]
        if b == "head":
            return [-3 + 1.5 * math.sin(4 * math.pi * ph), 4 * _sin(t, W), 0]
        if b in ("ear_left", "ear_right"):
            return [8, 0, 0]
        # tail raised with a hooked tip; a sway travels down the tail
        if b == "tail":
            return [102 + 3 * math.sin(4 * math.pi * ph), 6 * _sin(t, W), 0]
        if b == "tail_2":
            return [28, 10 * _sin(t, W, -0.12), 0]
        if b == "tail_3":
            return [-38 + 6 * math.sin(4 * math.pi * ph + 1.0), 14 * _sin(t, W, -0.25), 0]
        return _default(b, ch)
    return clip(W, _bake(W, fn), loop=True)


# low stalk: body 1 px and head 2.5 px down (vanilla crouch is 1 / 2); legs splayed so paws stay down
# 2.6 cos(a) + 5 cos(a + b) = 6.6 (fore) and 4 cos(a) + 3 cos(a + b) = 6 (hind): the paws stay down
SNEAK_FRONT, SNEAK_FRONT_LO = 30.0, -60.0   # elbows back, forearms forward (shoulder joint at y 7.5)
SNEAK_BACK, SNEAK_BACK_LO = -35.0, 60.0     # knees forward, hocks back


def _sneak():
    S, step = 2.0, 1.0

    def fn(b, ch, t):
        ph = t / step
        if ch == "pos":
            if b == "body":
                return [0, -1, 0]
            if b == "head":
                return [0, -2.5, -0.5]
            if b in LEGS:
                return [0, -1, 0]
            if b == "tail":
                return [0, -1, 0]
            return list(ZERO)
        if b in TROT:
            base = SNEAK_FRONT if "front" in b else SNEAK_BACK
            return [base + _trot(t, step, 12, TROT[b]), 0, 0]
        if b in LOWER:
            base = SNEAK_FRONT_LO if "front" in b else SNEAK_BACK_LO
            th = 2 * math.pi * (t / step + TROT[LOWER[b]])
            return [base + 20 * max(0.0, math.sin(th)), 0, 0]
        if b == "body":
            return [0, 0, 1.5 * math.sin(2 * math.pi * ph)]
        if b == "head":
            return [-8, 3 * _sin(t, S), 0]           # chin level, eyes locked forward
        if b in ("ear_left", "ear_right"):
            return [-50, 0, 0]                        # flattened
        if b == "tail":
            return [72, 3 * _sin(t, S), 0]
        if b == "tail_2":
            return [14, 0, 0]
        if b == "tail_3":
            flick = _bump(t, 0.5, 0.25) - _bump(t, 0.75, 0.25) + _bump(t, 1.5, 0.25) - _bump(t, 1.75, 0.25)
            return [8, 28 * flick, 0]                 # the hunter's twitching tail tip
        return _default(b, ch)
    return clip(S, _bake(S, fn), loop=True)


# half-bound: the fore pair and the hind pair land almost together
BOUND = {"leg_front_left": 0.0, "leg_front_right": 0.07, "leg_back_left": 0.5, "leg_back_right": 0.57}


def _run():
    R, stride = 0.9, 0.45                   # two bounds per loop

    def fn(b, ch, t):
        ph = t / stride
        ext = -math.cos(2 * math.pi * ph)   # +1 stretched (flight), -1 gathered
        if ch == "pos":
            if b == "root":
                return [0, 0.5 + 0.7 * ext, 0]
            return list(ZERO)
        if b in BOUND:
            return [_trot(t, stride, 52, BOUND[b]), 0, 0]      # fore paws reach when the body is highest
        if b in LOWER:
            th = 2 * math.pi * (t / stride + BOUND[LOWER[b]])
            flex = 60 if "front" in b else 50
            return [-0.3 * 52 * math.cos(th) + flex * max(0.0, math.sin(th)), 0, 0]
        if b == "root":
            return [4 * math.sin(2 * math.pi * ph), 0, 0]
        if b == "head":
            return [-4 - 4 * math.sin(2 * math.pi * ph), 0, 0]
        if b in ("ear_left", "ear_right"):
            return [-40, 0, 0]
        if b == "tail":
            return [92 + 5 * ext, 0, 0]
        if b == "tail_2":
            return [-4 + 10 * math.sin(2 * math.pi * ph - 1.0), 0, 0]
        if b == "tail_3":
            return [-6 + 14 * math.sin(2 * math.pi * ph - 2.0), 0, 0]
        return _default(b, ch)
    return clip(R, _bake(R, fn), loop=True)


# Java timing (LivingOcelotEntity): rear scratch = 24 ticks, paw contacts after 7 and 17 ticks
# (0.35 s, 0.85 s); pounce bite = 10 ticks, bite contact after 5 ticks (0.25 s). Hurt sound 0.36 s,
# death sound 0.85 s, vanilla death 20 ticks.
SCRATCH_HITS = (0.35, 0.85)
BITE_HIT = 0.25
EARS_BACK = pose(ear_left=([-50, 0, 0],), ear_right=([-50, 0, 0],))


def _lag(base, delays: dict):
    """Overlapping action: the listed bones follow the key poses a few frames late (clamped at 0)."""
    def fn(b, ch, t):
        return base(b, ch, max(0.0, t - delays.get(b, 0.0)))
    return fn


TAIL_LAG = {"tail": 0.03, "tail_2": 0.05, "tail_3": 0.07, "ear_left": 0.03, "ear_right": 0.04}


def _attack():
    """Rear scratch: rise onto the hind legs, two alternating swats on the Java contact ticks."""
    A = 1.2
    h1, h2 = SCRATCH_HITS
    rear = dict(root=([-14, 0, 0], [0, 0.8, 1.2]), body=([0, 0, 0],),
                leg_back_left=([-14, 0, 0],), leg_back_right=([-14, 0, 0],),
                leg_back_left_lower=([14, 0, 0],), leg_back_right_lower=([14, 0, 0],))
    up_l = _merge(EARS_BACK, pose(**rear, head=([-6, -10, 0],),
                                  leg_front_left=([-105, 0, -12],), leg_front_left_lower=([-60, 0, 0],),
                                  leg_front_right=([-20, 0, 0],), leg_front_right_lower=([10, 0, 0],),
                                  tail=([70, 0, 0],), tail_2=([30, -20, 0],), tail_3=([10, -30, 0],)))
    hit_l = _merge(EARS_BACK, pose(root=([4, 0, 0], [0, 0, -1.4]), head=([12, 10, 0], [0, -0.5, -0.5]),
                                   leg_front_left=([-28, 0, 10],), leg_front_left_lower=([18, 0, 0],),
                                   leg_front_right=([-10, 0, 0],),
                                   leg_back_left=([6, 0, 0],), leg_back_right=([6, 0, 0],),
                                   tail=([64, 0, 0],), tail_2=([24, 25, 0],), tail_3=([8, 35, 0],)))
    up_r = _merge(EARS_BACK, pose(**rear, head=([-6, 10, 0],),
                                  leg_front_right=([-105, 0, 12],), leg_front_right_lower=([-60, 0, 0],),
                                  leg_front_left=([-20, 0, 0],), leg_front_left_lower=([10, 0, 0],),
                                  tail=([70, 0, 0],), tail_2=([30, 20, 0],), tail_3=([10, 30, 0],)))
    hit_r = _merge(EARS_BACK, pose(root=([4, 0, 0], [0, 0, -1.4]), head=([12, -10, 0], [0, -0.5, -0.5]),
                                   leg_front_right=([-28, 0, -10],), leg_front_right_lower=([18, 0, 0],),
                                   leg_front_left=([-10, 0, 0],),
                                   leg_back_left=([6, 0, 0],), leg_back_right=([6, 0, 0],),
                                   tail=([64, 0, 0],), tail_2=([24, -25, 0],), tail_3=([8, -35, 0],)))
    settle = _merge(pose(ear_left=([-15, 0, 0],), ear_right=([-15, 0, 0],)), pose(root=([1, 0, 0], [0, 0, -0.4])))
    keys = [(0.0, STAND), (0.22, up_l), (h1 - 0.03, _merge(up_l, pose(leg_front_left=([-70, 0, 0],)))),
            (h1 + 0.02, hit_l), (h1 + 0.17, _merge(hit_l, pose(root=([0, 0, 0], [0, 0, -0.8])))),
            (h2 - 0.15, up_r), (h2 - 0.03, _merge(up_r, pose(leg_front_right=([-70, 0, 0],)))),
            (h2 + 0.02, hit_r), (h2 + 0.15, settle), (A - 0.08, STAND), (A, STAND)]
    return clip(A, _bake(A, _lag(_timeline(keys), TAIL_LAG), fps=40))


def _pounce():
    """Snap crouch, lunge, bite on the Java contact tick (0.25 s), land and absorb, settle."""
    P = 0.7
    crouch = pose(body=([0, 0, 0], [0, -1, 0]), head=([-8, 0, 0], [0, -2.5, -0.5]),
                  ear_left=([-35, 0, 0],), ear_right=([-35, 0, 0],),
                  leg_front_left=([SNEAK_FRONT, 0, 0], [0, -1, 0]), leg_front_right=([SNEAK_FRONT, 0, 0], [0, -1, 0]),
                  leg_back_left=([SNEAK_BACK, 0, 0], [0, -1, 0]), leg_back_right=([SNEAK_BACK, 0, 0], [0, -1, 0]),
                  leg_front_left_lower=([SNEAK_FRONT_LO, 0, 0],), leg_front_right_lower=([SNEAK_FRONT_LO, 0, 0],),
                  leg_back_left_lower=([SNEAK_BACK_LO, 0, 0],), leg_back_right_lower=([SNEAK_BACK_LO, 0, 0],),
                  tail=([80, 0, 0], [0, -1, 0]), tail_2=([6, 0, 0],), tail_3=([14, 0, 0],))
    gather = _merge(crouch, pose(root=([4, 0, 0], [0, -0.3, 0.5]),
                                 leg_back_left=([-45, 0, 0], [0, -1, 0]), leg_back_right=([-45, 0, 0], [0, -1, 0]),
                                 leg_back_left_lower=([70, 0, 0],), leg_back_right_lower=([70, 0, 0],),
                                 head=([-12, 0, 0], [0, -2.5, -0.5])))
    leap = pose(root=([-18, 0, 0], [0, 4.5, -2]), head=([-10, 0, 0],),
                ear_left=([-55, 0, 0],), ear_right=([-55, 0, 0],),
                leg_front_left=([-85, 0, 0],), leg_front_right=([-78, 0, 0],),
                leg_back_left=([65, 0, 0],), leg_back_right=([58, 0, 0],),
                leg_front_left_lower=([-8, 0, 0],), leg_front_right_lower=([-4, 0, 0],),
                leg_back_left_lower=([20, 0, 0],), leg_back_right_lower=([20, 0, 0],),
                tail=([98, 0, 0],), tail_2=([-6, 0, 0],), tail_3=([-4, 0, 0],))
    bite = pose(root=([10, 0, 0], [0, 2.2, -3]), head=([22, 0, 0], [0, -0.5, -0.8]),
                ear_left=([-60, 0, 0],), ear_right=([-60, 0, 0],),
                leg_front_left=([-55, 0, 6],), leg_front_right=([-50, 0, -6],),
                leg_front_left_lower=([30, 0, 0],), leg_front_right_lower=([30, 0, 0],),
                leg_back_left=([40, 0, 0],), leg_back_right=([36, 0, 0],),
                tail=([108, 0, 0],), tail_2=([14, 0, 0],), tail_3=([-10, 0, 0],))
    land = pose(root=([3, 0, 0], [0, -0.6, -3]), body=([0, 0, 0], [0, -0.6, 0]), head=([12, 0, 0], [0, -1.5, 0]),
                ear_left=([-25, 0, 0],), ear_right=([-25, 0, 0],),
                leg_front_left=([-12, 0, 0],), leg_front_right=([-12, 0, 0],),
                leg_back_left=([-12, 0, 0],), leg_back_right=([-12, 0, 0],),
                leg_front_left_lower=([26, 0, 0],), leg_front_right_lower=([26, 0, 0],),
                leg_back_left_lower=([32, 0, 0],), leg_back_right_lower=([32, 0, 0],),
                tail=([84, 0, 0],), tail_2=([22, 0, 0],), tail_3=([26, 0, 0],))
    base = _timeline([(0.0, STAND), (0.06, crouch), (0.11, gather), (0.18, leap),
                      (BITE_HIT, bite), (0.36, land), (0.48, _merge(land, pose(root=([0, 0, 0], [0, 0, -2])))),
                      (P, STAND)])

    def fn(b, ch, t):
        v = base(b, ch, t)
        if ch == "rot":
            if b == "body":
                v = _add(v, [0, 4 * _bump(t, 0.02, 0.1), 0])      # a quick hip shift as it loads
            elif b == "tail_3":
                v = _add(v, [0, 35 * _bump(t, 0.02, 0.12), 0])    # tail tip lashes before the launch
            elif b == "tail_2" and t > 0.3:
                v = _add(v, [0, 12 * _bump(t, 0.3, 0.3), 0])      # tail swings on after the landing
        return v
    return clip(P, _bake(P, fn, fps=40))


def _hurt():
    """A clear flinch: head ducks, ears flat, recoil away, tail flicks up and bristles."""
    H = 0.4
    hit = pose(root=([-8, 16, 6], [0, 0.6, 1.6]), body=([0, 0, 0], [0, -0.8, 0]),
               head=([32, -12, 0], [0, -2.2, 1.0]),
               ear_left=([-85, 0, 0],), ear_right=([-85, 0, 0],),
               leg_front_left=([-14, 0, 0],), leg_front_right=([-14, 0, 0],),
               leg_front_left_lower=([16, 0, 0],), leg_front_right_lower=([16, 0, 0],),
               leg_back_left=([-10, 0, 0],), leg_back_right=([-10, 0, 0],),
               leg_back_left_lower=([14, 0, 0],), leg_back_right_lower=([14, 0, 0],),
               tail=([120, 0, 0],), tail_2=([-30, 0, 0],), tail_3=([-20, 0, 0],))   # tail shoots up stiff
    back = pose(root=([2, -5, -1], [0, 0, 0.3]), head=([8, 5, 0], [0, -0.6, 0]),
                ear_left=([-55, 0, 0],), ear_right=([-55, 0, 0],),
                tail=([92, 0, 0],), tail_2=([10, 0, 0],), tail_3=([40, 0, 0],))
    keys = [(0.0, STAND), (0.06, hit), (0.16, hit), (0.27, back), (H - 0.08, STAND), (H, STAND)]
    return clip(H, _bake(H, _lag(_timeline(keys), TAIL_LAG), fps=40))


def _death():
    """Stagger, legs buckle, topple onto the side (20 ticks), tail goes limp; the end pose holds."""
    D = 1.0
    stagger = _merge(STAND, pose(root=([-6, 0, 6], [0, 0.3, 0.5]), head=([-14, 0, 8], [0, 0.4, 0]),
                                 ear_left=([-75, 0, 0],), ear_right=([-75, 0, 0],),
                                 tail=([96, 0, 0],), tail_2=([0, 0, 0],), tail_3=([0, 0, 0],)))
    buckle = pose(root=([4, 0, 14], [0, -1.6, 0]), head=([18, 0, 10], [0, -1, 0]),
                  ear_left=([-75, 0, 0],), ear_right=([-75, 0, 0],),
                  leg_front_left=([-30, 0, 0],), leg_front_right=([-30, 0, 0],),
                  leg_front_left_lower=([50, 0, 0],), leg_front_right_lower=([50, 0, 0],),
                  leg_back_left=([-40, 0, 0],), leg_back_right=([-40, 0, 0],),
                  leg_back_left_lower=([60, 0, 0],), leg_back_right_lower=([60, 0, 0],),
                  tail=([70, 0, 0],), tail_2=([10, 0, 0],), tail_3=([5, 0, 0],))
    side = pose(root=([0, 0, 90], [0, 2.2, 0]), head=([6, 0, -10],),
                ear_left=([-75, 0, 0],), ear_right=([-75, 0, 0],),
                # legs loose and a little bent, the upper pair lying over the lower one
                leg_front_left=([-22, 0, -6],), leg_front_right=([-34, 0, 4],),
                leg_front_left_lower=([42, 0, 0],), leg_front_right_lower=([50, 0, 0],),
                leg_back_left=([10, 0, -6],), leg_back_right=([22, 0, 4],),
                leg_back_left_lower=([36, 0, 0],), leg_back_right_lower=([44, 0, 0],),
                tail=([80, 0, 0],), tail_2=([22, 0, 0],), tail_3=([18, 0, 0],))   # tail curls on the ground
    settle = _merge(side, pose(root=([0, 0, 86], [0, 2.0, 0])))
    keys = [(0.0, STAND), (0.12, stagger), (0.34, buckle), (0.58, side), (0.7, settle), (D, side)]
    return clip(D, _bake(D, _lag(_timeline(keys), TAIL_LAG), fps=30))


def clips() -> dict:
    return {"idle": _idle(), "walk": _walk(), "sneak": _sneak(), "run": _run(),
            "attack": _attack(), "pounce": _pounce(), "hurt": _hurt(), "death": _death()}


SPEC = {
    "name": "Living Ocelot", "name_de": "Lebendiger Ozelot", "faction": "Living",
    "summary": "Ein scheuer, neugieriger Dschungel-Ozelot im Vanilla-Stil: gelbes Fell mit ruhigen dunklen Flecken, das grünäugige Vanilla-Ozelotgesicht, aufgestellte Katzenohren und ein langer Schwanz. Setzt sich hin und putzt sich, schleicht geduckt mit angelegten Ohren an, springt mit einem grossen Satz an und teilt schnelle Prankenhiebe aus.",
    "abilities": ["Anschleichen (geduckt)", "Sprint", "Sprungangriff (Pounce)", "Prankenhieb"],
    "sounds": [], "triggers": ["pounce"],
    "bones": bones, "clips": clips, "scale": 0.8, "bounds": (3, 2), "density": 1, "post_geo": post_geo,
    "clips_absolute": True,
    "materials": [("*", surface_material(_paint))], "details": details,
}
