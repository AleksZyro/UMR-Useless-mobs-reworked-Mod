"""Octopus (V3 rework), after the common octopus (Octopus vulgaris).

Build (faces -Z, left = +X, ground y = 0): a low head carrying two raised eye turrets (pale lid
ring, golden iris, horizontal bar pupil, a papilla "horn" above each eye), behind it the soft,
bulbous mantle that lies back over the body and sags at its end, with skin folds across it and
six papillae that rise when it camouflages. Eight muscular arms radiate from under the head,
joined at the base by a scalloped web; each arm has five segments that taper from 3 x 2 px to a
thin 1 px tip which curls up at rest. A siphon on the right flank.
Skin (1 texel per model pixel, eyes 2): rust red-brown, light from above, deliberate darker
mottling patches, pale papillae dots, dark cross bands on the arms, pale underside with two
staggered rows of suckers under each arm. Camouflage: a near-white "_camo" texture variant with
the same UV layout that the renderer tints towards the colour of the ground (see OctopusEntity)
while the papillae rise and the body flattens.
Motion: every arm moves as a wave that runs from the base to the tip (each segment lags the one
before it). Crawl: metachronal arm wave, front arms reach and pull, rear arms push. Swim: mantle
first, jet pulses, arms trailing. Grab with the front arm pair, squeeze, ink with a mantle
contraction. The held item anchors on "body" (OctopusEntity.umrHeldItemAnchor).
Hitbox 1.50 x 1.40.
"""
from __future__ import annotations

import math

from surface import cell_spots, hash01, hexc, surface_material
from umr_mob import Bone, box, clip, cycle, hurt_flinch, kf, mirror, to_geo_hd, wave

ARMS = 8
# suffix, width, height, length (model px); the arm starts 2 px from the centre under the head
SEGMENTS = (("", 3, 2, 5), ("_mid", 2, 2, 4), ("_end", 2, 1, 4), ("_tip", 1, 1, 3), ("_curl", 1, 1, 2))
SUFFIXES = tuple(s for s, *_ in SEGMENTS)
ARM_START = 2.0
REST_CURL = {"": 0, "_mid": 0, "_end": -4, "_tip": -16, "_curl": -42}  # tips curl up off the ground
REST_SWAY = (7, -9, 6, -7, 8, -6, 9, -8)  # each arm bends a little to one side, never in step
SWAY_SHARE = {"": 0, "_mid": 0.5, "_end": 1.0, "_tip": 1.6, "_curl": 2.6}
MANTLE_MAIN = (-5, 4, 1, 10, 7, 10)   # x, y, z, sx, sy, sz
MANTLE_CAP = (-4, 11, 2, 8, 1, 8)
PAPILLAE = ((-2, 3.5), (2, 3.5), (0, 5), (-2, 6.5), (2, 6.5), (0, 7.5))  # (x, z) on the mantle crown

NORMAL = dict(deep="#3e160f", dark="#5a2117", base="#7b321f", light="#974427", high="#b25c37",
              dot="#d08c62", side="#a65e46", belly="#e0b294", belly_dark="#c08b70",
              sucker="#f6e6d2", web="#8a3c24", web_edge="#5a2117",
              lid="#c99c74", beak="#2a120c")
CAMO = dict(deep="#a9a9a3", dark="#bcbcb6", base="#d0d0ca", light="#dcdcd6", high="#e8e8e2",
            dot="#f6f6f0", side="#e0e0da", belly="#ececE6", belly_dark="#d8d8d2",
            sucker="#fafaf6", web="#d4d4ce", web_edge="#b4b4ae",
            lid="#f4f4ee", beak="#8c8c86")  # near white: the renderer multiplies in the ground colour
IRIS, IRIS_DARK, PUPIL, GLINT = "#d9ab3c", "#9c6f1e", "#120a06", "#fff6de"


def arm_yaw(i: int) -> float:
    return 22.5 + i * 45


def front_factor(i: int) -> float:
    """+1 for the arms pointing forward (-Z), -1 for the rear arms (arms 0 and 7 lead)."""
    return math.cos(math.radians(arm_yaw(i)))


def bones() -> list[Bone]:
    b = [Bone("root", None, (0, 0, 0)),
         Bone("body", "root", (0, 4, 0), cubes=[box(-4, 2, -4, 8, 4, 7),      # low head over the arm crown
                                                 box(-2.5, 6, -3, 5, 1, 5)]),  # dome between the eyes
         Bone("web", "body", (0, 1, 0), cubes=[box(-7, 0.5, -7, 14, 1, 14)]),
         # ONE soft mantle sac: a big main block and a single low cap (rounded by painted, darkened
         # rims, not by more steps), plus the skin fold where it leaves the head
         Bone("mantle", "body", (0, 6, 2), rotation=(-7, 0, 0),  # lies back, the end sagging
              cubes=[box(*MANTLE_MAIN), box(*MANTLE_CAP), box(-4.5, 5.5, 0, 9, 2, 1)]),
         Bone("siphon", "body", (-4, 4, 1), rotation=(0, 0, 18), cubes=[box(-5, 3, 0, 1, 2, 2)])]
    for k, (px, pz) in enumerate(PAPILLAE):
        # half sunk at rest (a low wart); camouflage raises them to 2.5 px horns
        b.append(Bone(f"papilla_{k}", "mantle", (px, 11.5, pz), cubes=[box(px - 0.5, 11.5, pz - 0.5, 1, 1, 1)]))
    # eye turrets stand 2 px out from the head side so they also read from the front
    left = [Bone("eye_left", "body", (4.5, 6, -1.5), cubes=[box(3, 4.5, -3, 3, 3, 3)]),
            Bone("eye_horn_left", "eye_left", (4.5, 7.5, -1.5), cubes=[box(4, 7.5, -2, 1, 1, 1)])]
    for i in range(ARMS):
        z, parent = -ARM_START, "body"
        for suffix, w, h, length in SEGMENTS:
            name = f"arm_{i}{suffix}"
            yaw = arm_yaw(i) if not suffix else REST_SWAY[i] * SWAY_SHARE[suffix]
            curl = REST_CURL[suffix] - (5 if not suffix and i in (0, 7) else 0)  # front pair a little raised
            b.append(Bone(name, parent, (0, h / 2, z), rotation=(curl, yaw, 0),
                          cubes=[box(-w / 2, 0, z - length, w, h, length)]))
            parent, z = name, z - length
    return b + left + mirror(left)


EYE_FACES = {f"eye_{s}:{f}": 2 for s in ("left", "right") for f in ("north", "south", "east", "west", "up", "down")}


def _post_geo(geo: dict) -> None:
    """Per-face UVs at 1 texel per model pixel (build_mob only builds per-face UVs above density 1);
    the eye turrets get 2 texels per pixel for lid ring, iris, bar pupil and glint."""
    desc = geo["minecraft:geometry"][0]["description"]
    hd = to_geo_hd(bones(), desc["identifier"], density=1,
                   bounds=(desc["visible_bounds_width"], desc["visible_bounds_height"]),
                   sizes=(64, 128, 256), face_density=EYE_FACES)
    geo.clear()
    geo.update(hd)


# ---------------------------------------------------------------- texture
def _i(v: float) -> int:
    return math.floor(v + 1e-6)


def _patch(p, salt: int) -> str | None:
    """Deliberate mottling: darker patches 2-4 px across on a jittered lattice, a few deep cores,
    and single pale papilla dots between them."""
    q = (_i(p[0]) + 0.5, _i(p[1]) + 0.5, _i(p[2]) + 0.5)
    d, cid = cell_spots(q, 4.0, 0.3, salt)
    if d < 0.2:
        return "deep" if cid % 3 == 0 else "dark"
    if d < 0.36:
        return "dark"
    d2, _ = cell_spots(q, 3.0, 0.25, salt + 11)
    if d2 < 0.17:
        return "dot"
    return None


def _skin(c, p, n, salt: int, top: float, bottom: float):
    """Head, mantle and arm skin: lit from above, darker low on the sides, mottled."""
    if n[1] > 0:
        tone = "light"
    elif n[1] < 0:
        return "belly"
    else:
        h = (p[1] - bottom) / max(top - bottom, 1e-6)
        tone = "light" if h > 0.75 else "base" if h > 0.2 else "dark"
    mark = _patch(p, salt)
    if mark == "dot":
        return "dot" if tone != "dark" else "side"
    if mark:
        return "deep" if tone == "dark" or mark == "deep" else "dark"
    return tone


def _arm(bone: str, p, n):
    i = int(bone.split("_")[1])
    seg = next((sf for sf in reversed(SUFFIXES) if sf and bone.endswith(sf)), "")
    w, h = next((sw, sh) for sf, sw, sh, _ in SEGMENTS if sf == seg)
    t = -p[2]  # distance from the centre along the arm
    x = p[0]
    if n[1] < 0:  # underside: pale, two staggered rows of suckers along the groove
        row = _i(t)
        if w == 3:
            col = _i(x + 1.5)  # 0, 1, 2
            if col == 1:
                return "belly_dark"  # the groove between the two rows
            return "sucker" if (row + col // 2) % 2 == 0 else "belly"
        if w == 2:
            col = _i(x + 1)
            return "sucker" if (row + col) % 2 == 0 else "belly"
        return "sucker" if row % 2 == 0 else "belly_dark"
    if n[2] < 0:  # the cut end of a segment that shows: paler tip
        return "side" if seg in ("_tip", "_curl") else "base"
    # dark cross bands round the arm (a few broken), fading out towards the tip
    band = (_i(t) + 2 * i) % 4 == 0 and t < 15 and hash01(i, _i(t)) < 0.75
    mark = _patch((x + 13 * i, p[1], t), 41)
    if mark in ("dark", "deep") and n[1] > 0 and t < 14:
        return "dark"
    pale_tip = t >= 15.5
    if n[1] > 0:
        if band:
            return "dark"
        if pale_tip:
            return "high"
        if w == 3 and abs(x) < 0.6 and (_i(t) + i) % 4 == 2:
            return "dot"  # papillae along the arm crest
        return "light"
    # sides: upper part skin tone, lowest row pale where the suckers begin
    if h == 2 and p[1] < 1:
        return "side"
    if band:
        return "deep" if h == 2 else "dark"
    return "high" if pale_tip else "base"


def _eye_disc(u: int, v: int):
    """6 x 6 texel eye: pale lid ring, golden iris, horizontal bar pupil, one glint."""
    if (u in (0, 5)) and (v in (0, 5)):
        return "base"
    if u in (0, 5) or v in (0, 5):
        return "lid"
    if v == 2:
        return PUPIL
    if v == 1 and u == 2:
        return GLINT
    if v == 1 or (v == 3 and u in (2, 3)):
        return IRIS
    return IRIS_DARK


def _eye(bone: str, p, n):
    x, y, z = p
    side = 1 if bone.endswith("left") else -1
    v = _i((7.5 - y) * 2)  # 0 = top
    if n[2] < 0:  # front of the turret: the eye seen from ahead (0 = next to the head)
        return _eye_disc(_i((abs(x) - 3) * 2), v)
    if n[0] * side > 0:  # the eye looks outwards: 6 x 6 texels at 2 per pixel
        return _eye_disc(_i((z + 3) * 2), v)  # u 0 = front
    if n[1] > 0:  # lid on top: pale ring on the outer edge, skin inside
        return "lid" if abs(x) > 5.5 or z < -2.5 else "light"
    if n[1] < 0:
        return "belly"
    if abs(x) > 5.5:  # back face: pale rim along the outer edge
        return "lid"
    return "base" if y > 5.5 else "dark"


def _web(p, n):
    x, _, z = p
    ang = math.atan2(x, z)
    r = math.hypot(x, z)
    edge = 5.0 + 1.7 * math.cos(ang * 8)  # reaches furthest between the arms
    if r > edge:
        return None
    if n[1] < 0:
        return "belly"
    if n[1] > 0:
        return "web_edge" if r > edge - 0.9 else "web"
    return "web_edge"


def _body(p, n):
    x, y, z = p
    if n[1] < 0:  # beak in the middle of the arm crown, pale lips round it
        if abs(x) < 1 and -1.5 < z < 0.5:
            return "beak"
        if abs(x) < 2 and -2.5 < z < 1.5:
            return "belly_dark"
        return "belly"
    if n[1] > 0 and y > 6.5:
        return "high" if abs(x) < 1.5 and -2 < z < 1 else "light"
    if n[2] < 0 and 4 <= y < 5 and abs(x) < 3:  # front of the head: darker brow band under the eyes
        return "dark"
    return _skin(None, p, n, 21, 6, 2)


def _mantle(bone: str, p, n):
    x, y, z = p
    if bone == "mantle" and 0 <= z < 1:  # the skin fold where the sac leaves the head
        return "dark" if n[1] > 0 else "base"
    if n[1] > 0 or (n[0] != 0 and y > 7):
        # two soft transverse skin folds (wavy, not ruled): a dark crease behind a lit ridge
        wob = 1 if (_i(x) // 2) % 2 else 0
        for crease in (4.5, 8.5):
            c = crease + wob
            if c <= z < c + 1:
                return "dark"
            if c - 1 <= z < c:
                return "high"
    return _skin(None, p, n, 31, 11, 4)


DARKER = {"high": "light", "light": "base", "dot": "base", "base": "dark", "dark": "deep", "deep": "deep",
          "belly": "belly_dark", "belly_dark": "belly_dark"}


def _rim(bone: str, p, n) -> int:
    """How many face edges a mantle texel touches (0 inside, 1 along a rim, 2 in a corner): the
    rims are painted darker so the blocks read as one rounded sac instead of more steps."""
    for x0, y0, z0, sx, sy, sz in (MANTLE_MAIN, MANTLE_CAP):
        lo, hi = (x0, y0, z0), (x0 + sx, y0 + sy, z0 + sz)
        if all(lo[a] - 1e-3 <= p[a] <= hi[a] + 1e-3 for a in range(3)):
            axes = [a for a in range(3) if n[a] == 0]
            return sum(1 for a in axes if p[a] - lo[a] < 1 or hi[a] - p[a] < 1)
    return 0


def _mantle_round(bone: str, p, n):
    tone = _mantle(bone, p, n)
    if bone == "mantle" and 0 <= p[2] < 1:
        return tone
    for _ in range(_rim(bone, p, n)):
        tone = DARKER.get(tone, tone)
    return tone


def _paint(bone: str, p, n):
    if bone.startswith("arm_"):
        return _arm(bone, p, n)
    if bone.startswith("eye_horn"):
        return "dot" if n[1] > 0 else "light"
    if bone.startswith("eye_"):
        return _eye(bone, p, n)
    if bone.startswith("papilla"):
        return "high" if n[1] > 0 else "light"
    if bone == "web":
        return _web(p, n)
    if bone == "siphon":
        if n[2] < 0:
            return "deep"  # the opening
        return "belly_dark" if n[1] < 0 else "base"
    if bone.startswith("mantle"):
        return _mantle_round(bone, p, n)
    return _body(p, n)


def painter(c: dict):
    def paint(bone, p, n):
        tone = _paint(bone, p, n)
        if tone is None:
            return None
        return hexc(c.get(tone, tone) if not tone.startswith("#") else tone)

    return surface_material(paint)


# ---------------------------------------------------------------- animation
def _travel(out: dict, i: int, period: float, steps: int, fn, lag: float = 0.09):
    """Give every segment of arm i a rotation from fn(phase, k) where segment k lags k * lag behind
    the one before it: a wave that runs from the arm base to the tip."""
    for k, suffix in enumerate(SUFFIXES):
        out.setdefault(f"arm_{i}{suffix}", {})["rotation"] = cycle(period, steps, lambda ph, k=k: fn(ph - k * lag, k))


def clips() -> dict:
    idle = {"mantle": {"scale": cycle(3.0, 12, lambda ph: [1 + 0.05 * wave(ph), 1 + 0.06 * wave(ph), 1 + 0.03 * wave(ph)])},
            "siphon": {"rotation": cycle(3.0, 12, lambda ph: [0, 0, 6 * wave(ph, 0.4)])}}
    amp_x = (1.5, 3, 5, 8, 12)
    amp_y = (2, 3, 4, 6, 8)
    for i in range(ARMS):
        o = i / ARMS + 0.07 * hash01(i, 2)
        _travel(idle, i, 6.0, 24, lambda ph, k, o=o: [amp_x[k] * wave(ph, o), amp_y[k] * wave(ph, o + 0.25), 0], lag=0.07)

    # Crawl like the real animal (Huffard 2006, Levy et al. 2015): the arms lie on the ground and
    # stick with their suckers; the body glides forward at an even speed, low, without bobbing.
    # A planted arm keeps its tip still, so relative to the body the tip slides backwards: front
    # arms shorten (pull), rear arms lengthen (push), side arms sweep back. Then the arm lifts,
    # a curl wave runs out to its tip and it reaches out again. Neighbours alternate.
    period, duty = 2.2, 0.68

    def stance(ph: float):
        """Returns (s, lift): s runs -1 -> +1 while planted (even speed) and back while lifted."""
        ph %= 1.0
        if ph < duty:
            return -1 + 2 * ph / duty, 0.0
        u = (ph - duty) / (1 - duty)
        return 1 - 2 * (u * u * (3 - 2 * u)), math.sin(math.pi * u)

    walk = {"body": {"position": cycle(period, 24, lambda ph: [0.15 * wave(ph), 0.4 + 0.06 * wave(2 * ph), 0]),
                     "rotation": cycle(period, 24, lambda ph: [-1.5, 2.5 * wave(ph, 0.1), 1.2 * wave(ph, 0.35)])},
            "mantle": {"rotation": cycle(period, 24, lambda ph: [-4 + 2 * wave(2 * ph, 0.2), -4 * wave(ph, 0.3), 0]),
                       "scale": cycle(period, 24, lambda ph: [1, 1 + 0.03 * wave(ph, 0.5), 1 - 0.02 * wave(ph, 0.5)])},
            "web": {"scale": cycle(period, 24, lambda ph: [1 + 0.03 * wave(2 * ph), 1, 1 + 0.03 * wave(2 * ph)])}}
    lift_x = (-10, -6, -10, -18, -26)   # how far each segment rises while the arm reaches (wave base -> tip)
    plant_x = (1, 1, 2, 12, 34)         # planted: the arm presses flat, the curled tip unrolls on the ground
    for i in range(ARMS):
        f, yaw = front_factor(i), math.radians(arm_yaw(i))
        o = 0.5 * (i % 2) + 0.06 * hash01(i, 7, 3)  # alternate neighbours, a little irregular
        sweep = 11 * math.sin(yaw)  # side arms sweep backwards while planted

        def seg(ph, k, o=o, sw=sweep):
            s, lift = stance(ph + o)
            return [plant_x[k] * (1 - lift) + lift_x[k] * lift, (sw * s if k == 0 else 3 * lift * (1 if sw > 0 else -1)), 0]

        _travel(walk, i, period, 24, seg, lag=0.06)
        walk[f"arm_{i}"]["scale"] = cycle(period, 24, lambda ph, o=o, f=f: [1, 1, 1 - f * 0.16 * stance(ph + o)[0]])

    # Swim: jet propulsion, mantle first. The mantle slowly fills (arms and web open a little), then
    # contracts hard: the jet pushes it forward and the arms snap together; a wave runs down the
    # trailing arms.
    sp = 1.5
    fill = 0.62

    def pulse(ph: float) -> float:
        ph %= 1.0
        if ph < fill:
            u = ph / fill
            return u * u * (3 - 2 * u)
        u = (ph - fill) / (1 - fill)
        return (1 - u) ** 3

    def jet(ph: float) -> float:
        u = (ph % 1.0 - fill) % 1.0
        return math.exp(-5 * u)

    # No 180 degree turn on root (polish 30.11.2026): the walk <-> swim blend (3 ticks) used to spin
    # the whole animal. It now swims head first and streamlined: the mantle lies flat and streams
    # back over the trailing arms, the jet surges it forward (-Z), the head leads a little raised.
    swim = {"body": {"position": cycle(sp, 24, lambda ph: [0, 4.0, -0.8 * jet(ph)]),
                     "rotation": cycle(sp, 24, lambda ph: [-(4 - 3 * pulse(ph)), 0, 0])},
            "mantle": {"rotation": cycle(sp, 24, lambda ph: [7, 0, 0]),  # the sac streams straight out behind
                       "scale": cycle(sp, 24, lambda ph: [0.86 + 0.24 * pulse(ph), 0.88 + 0.22 * pulse(ph), 1.0 + 0.06 * pulse(ph)])},
            "siphon": {"rotation": cycle(sp, 24, lambda ph: [0, 0, 32 - 22 * pulse(ph)])},
            "web": {"scale": cycle(sp, 24, lambda ph: [0.5 + 0.15 * pulse(ph), 1, 0.5 + 0.15 * pulse(ph)])}}  # folded with the arms
    trail = (0, 4, 8, 18, 36)  # trailing arms lie straight: the rest curl is undone
    swave = (0, 5, 7, 9, 12)
    for i in range(ARMS):
        rest = arm_yaw(i) % 360           # 0..360, 180 = straight back (+Z)
        cone = 7 if i % 2 else -7  # alternate arms above and below: a trailing cone, not a flat fan
        o = i / ARMS

        def sseg(ph, k, rest=rest, cone=cone, o=o):
            if k == 0:
                # the arms sweep round to trail behind the body: yaw = 180 + (rest - 180) * spread
                spread = 0.14 + 0.16 * pulse(ph)
                return [cone * (0.6 + pulse(ph)), (180 - rest) * (1 - spread), 0]
            return [trail[k] + swave[k] * (0.4 + pulse(ph)) * wave(ph, o), -REST_SWAY[i] * SWAY_SHARE[SUFFIXES[k]] * 0.7, 0]

        _travel(swim, i, sp, 24, sseg, lag=0.1)
        swim[f"arm_{i}"]["scale"] = cycle(sp, 24, lambda ph: [1, 1, 1.08 - 0.06 * pulse(ph)])

    # Camouflage: flatten onto the ground, spread and unroll the arms, raise papillae and eye horns.
    camo = {"body": {"scale": cycle(4.0, 8, lambda ph: [1.08, 0.82, 1.08]),
                     "position": cycle(4.0, 8, lambda ph: [0, -0.6, 0])},
            "mantle": {"rotation": cycle(4.0, 8, lambda ph: [2, 0, 0]),
                       "scale": cycle(4.0, 8, lambda ph: [1.05, 0.85 + 0.02 * wave(ph), 1])}}
    for k in range(len(PAPILLAE)):
        camo[f"papilla_{k}"] = {"scale": cycle(4.0, 8, lambda ph, k=k: [1.2, 2.6 + 0.3 * wave(ph, k / 6), 1.2])}
    for side in ("left", "right"):
        camo[f"eye_horn_{side}"] = {"scale": cycle(4.0, 8, lambda ph: [1.3, 2.4, 1.3])}
    flat = (3, 3, 5, 14, 30)
    for i in range(ARMS):
        _travel(camo, i, 4.0, 8, lambda ph, k, o=i / ARMS: [flat[k] + (3 * wave(ph, o) if k == 4 else 0), 0, 0])

    # ---- actions, timed to OctopusEntity: "grab" starts a 22 tick (1.1 s) warm-up, then the pull
    # fires "squeeze"; a bite fires "attack" (bite + ink squirt in one, the ink sound bursts at once);
    # "ink" bursts with its sound at the trigger; death lasts the vanilla 20 ticks.
    from mobs._marine_motion import damped, env, track, venv

    front = sorted(range(ARMS), key=lambda i: -front_factor(i))
    strong, support = front[:2], front[2:4]

    def arm_track(out, length, fn):
        for i in range(ARMS):
            for k, suffix in enumerate(SUFFIXES):
                v = fn(i, k)
                if v is not None:
                    out.setdefault(f"arm_{i}{suffix}", {})["rotation"] = track(length, v)

    # Grab (1.4 s): rear up and coil the front pair (anticipation) -> shoot it out flat towards the
    # prey (0.36 s) -> hold the reach while the tips quest -> the pull at 1.1 s plays "squeeze";
    # without a pull the arms draw back in.
    GL = 1.4
    COIL = (-30, -20, -25, -30, -20)
    REACH = (-14, 2, 4, 16, 40)

    def grab_arm(i, k):
        if i not in strong and i not in support:
            return None
        f = 1.0 if i in strong else 0.6
        d = 0.02 * k + (0 if i in strong else 0.05)
        coil = [COIL[k] * f, 0, 0]
        reach = [REACH[k] * (f if k == 0 else 1), 0, 0]
        base = venv([(0, [0, 0, 0]), (0.22 + d, coil), (0.38 + d, reach, "out"), (1.15, reach), (GL, [0, 0, 0])])
        quest = env([(0, 0), (0.45, 0), (0.6, 1), (1.1, 1), (1.25, 0), (GL, 0)])
        return lambda t: [base(t)[0] + quest(t) * (0, 0, 3, 6, 9)[k] * math.sin(2 * math.pi * (2.5 * t - 0.15 * k)),
                          quest(t) * (0, 1, 2, 3, 4)[k] * math.sin(2 * math.pi * (1.5 * t - 0.2 * k + i * 0.3)), 0]

    grab: dict = {}
    arm_track(grab, GL, grab_arm)
    grab["body"] = {"rotation": track(GL, venv([(0, [0, 0, 0]), (0.22, [-8, 0, 0]), (0.36, [4, 0, 0], "snap"), (1.15, [2, 0, 0]), (GL, [0, 0, 0])])),
                    "position": track(GL, venv([(0, [0, 0, 0]), (0.22, [0, 0.4, 1]), (0.36, [0, 0, -1.5], "snap"), (1.15, [0, 0, -1.2]), (GL, [0, 0, 0])]))}
    grab["mantle"] = {"scale": track(GL, venv([(0, [1, 1, 1]), (0.22, [1.06, 1.06, 1.04]), (0.36, [0.96, 0.97, 0.98], "snap"), (1.15, [1, 1, 1]), (GL, [1, 1, 1])])),
                      "rotation": track(GL, venv([(0, [0, 0, 0]), (0.25, [-6, 0, 0]), (0.42, [5, 0, 0], "snap"), (0.8, [0, 0, 0]), (GL, [0, 0, 0])]))}

    # Squeeze (1.2 s, the pull): the front arms slam round the prey from base to tip, the others curl
    # up around the body, the mantle pumps twice while it squeezes, then it lets go.
    SL = 1.2
    WRAP = (20, 30, 38, 46, 52)
    CURL = (0, -30, -45, -45, -35)

    def squeeze_arm(i, k):
        d = 0.03 * k
        if i in strong or i in support:
            w = [WRAP[k] * (1 if i in strong else 0.8), 0, 0]
            return venv([(0, [0, 0, 0]), (0.1 + d, w, "snap"), (0.9, [w[0] + 4, 0, 0]), (SL, [0, 0, 0])])
        c = [CURL[k], 0, 0]
        return venv([(0, [0, 0, 0]), (0.2 + d, c), (0.9, [c[0] - 5, 0, 0]), (SL, [0, 0, 0])])

    squeeze: dict = {}
    arm_track(squeeze, SL, squeeze_arm)
    squeeze["mantle"] = {"scale": track(SL, venv([(0, [1, 1, 1]), (0.12, [0.9, 1.1, 0.9], "snap"), (0.42, [0.95, 1.05, 0.95]),
                                                  (0.65, [0.9, 1.1, 0.9]), (0.9, [0.93, 1.07, 0.93]), (SL, [1, 1, 1])]))}
    squeeze["body"] = {"position": track(SL, venv([(0, [0, 0, 0]), (0.12, [0, 0, -1], "snap"), (0.6, [0, 0, -1.5]), (SL, [0, 0, 0])])),
                       "rotation": track(SL, venv([(0, [0, 0, 0]), (0.12, [5, 0, 0], "snap"), (0.9, [3, 0, 0]), (SL, [0, 0, 0])]))}

    # Attack (0.9 s, bite + ink): lunge and slam the front arms down on the prey, the mantle jets
    # the ink at 0.16 s, the body recoils back and the arms flick, then it settles.
    AL = 0.9

    def attack_arm(i, k):
        d = 0.015 * k
        flick = [(-10, -4, -6, -8, -12)[k], 0, 0]
        if i in strong or i in support:
            slam = [(14, 26, 34, 40, 46)[k] * (1 if i in strong else 0.75), 0, 0]
            return venv([(0, [0, 0, 0]), (0.09 + d, slam, "out"), (0.18 + d, slam), (0.34 + d, flick), (0.6, [flick[0] * 0.3, 0, 0]), (AL, [0, 0, 0])])
        return venv([(0, [0, 0, 0]), (0.12 + d, [4, 0, 0]), (0.3 + d, flick, "snap"), (0.6, [flick[0] * 0.3, 0, 0]), (AL, [0, 0, 0])])

    attack: dict = {}
    arm_track(attack, AL, attack_arm)
    attack["body"] = {"position": track(AL, venv([(0, [0, 0, 0]), (0.08, [0, -0.3, -2.5], "snap"), (0.18, [0, 0, -2]), (0.32, [0, 0.4, 1.5], "out"),
                                                  (0.6, [0, 0.1, 0.4]), (AL, [0, 0, 0])])),
                      "rotation": track(AL, venv([(0, [0, 0, 0]), (0.08, [8, 0, 0], "snap"), (0.3, [-4, 0, 0]), (0.6, [1, 0, 0]), (AL, [0, 0, 0])]))}
    attack["mantle"] = {"scale": track(AL, venv([(0, [1, 1, 1]), (0.08, [1.08, 1.08, 1.05]), (0.16, [0.82, 0.85, 0.9], "snap"),
                                                 (0.45, [1.02, 1.02, 1.01]), (AL, [1, 1, 1])])),
                        "rotation": track(AL, venv([(0, [0, 0, 0]), (0.1, [8, 0, 0]), (0.3, [-5, 0, 0]), (0.6, [1, 0, 0]), (AL, [0, 0, 0])]))}
    attack["siphon"] = {"rotation": track(AL, venv([(0, [0, 0, 0]), (0.12, [0, 0, 35], "snap"), (0.45, [0, 0, 28]), (AL, [0, 0, 0])]))}

    # Ink (0.7 s): the sound bursts at the trigger, so the mantle fills for one tick and jets at
    # 0.12 s; the arms flick up then whip down, the snap travelling to the tips.
    IL = 0.7

    def ink_arm(i, k):
        d = 0.02 * k
        up = [(-14, -6, -8, -12, -16)[k], 0, 0]
        down = [(18, 6, 8, 12, 18)[k], 0, 0]
        return lambda t, i=i, k=k: [venv([(0, [0, 0, 0]), (0.07 + d, up, "out"), (0.2 + d, down, "snap"), (IL, [0, 0, 0])])(t)[0]
                                    + (2 + 2 * k) * damped(t - 0.2 - d, 2.2, 6.0) * fade(t), 0, 0]

    fade = env([(0, 1), (0.5, 1), (IL, 0)])
    ink: dict = {}
    arm_track(ink, IL, ink_arm)
    ink["mantle"] = {"scale": track(IL, venv([(0, [1, 1, 1]), (0.05, [1.12, 1.1, 1.08]), (0.12, [0.82, 0.85, 0.9], "snap"),
                                              (0.45, [0.98, 0.98, 0.99]), (IL, [1, 1, 1])])),
                     "rotation": track(IL, venv([(0, [0, 0, 0]), (0.05, [8, 0, 0]), (0.14, [-4, 0, 0], "snap"), (0.45, [1, 0, 0]), (IL, [0, 0, 0])]))}
    ink["siphon"] = {"rotation": track(IL, venv([(0, [0, 0, 0]), (0.06, [0, 0, 35], "snap"), (0.4, [0, 0, 30]), (IL, [0, 0, 0])]))}
    ink["body"] = {"position": track(IL, venv([(0, [0, 0, 0]), (0.14, [0, 0.6, 0.5], "snap"), (0.45, [0, 0.2, 0.2]), (IL, [0, 0, 0])]))}

    hurt = hurt_flinch("body", 10)
    for i in range(ARMS):
        for k, suffix in enumerate(SUFFIXES[1:], 1):
            hurt["bones"][f"arm_{i}{suffix}"] = {"rotation": track(0.3, venv([(0, [0, 0, 0]), (0.06 + 0.02 * k, [-6 * k, 0, 0], "snap"),
                                                                              (0.18 + 0.02 * k, [1.5 * k, 0, 0]), (0.3, [0, 0, 0])]))}

    # Death (1.0 s = 20 ticks): a last spasm curls every arm, then it collapses: the body flattens,
    # the mantle sags back and the arms fall flat from base to tip, the curled tips unrolling.
    DL = 1.0
    death = {"body": {"scale": track(DL, venv([(0, [1, 1, 1]), (0.1, [0.95, 1.08, 0.95], "snap"), (0.6, [1.12, 0.75, 1.12]), (DL, [1.2, 0.6, 1.2])])),
                      "position": track(DL, venv([(0, [0, 0, 0]), (0.1, [0, 0.3, 0], "snap"), (DL, [0, -0.5, 0])]))},
             "mantle": {"rotation": track(DL, venv([(0, [0, 0, 0]), (0.1, [6, 0, 0], "snap"), (0.85, [-25, 0, 0]), (DL, [-25, 0, 0])])),
                        "scale": track(DL, venv([(0, [1, 1, 1]), (0.1, [0.92, 0.95, 0.95], "snap"), (DL, [1.1, 0.75, 1.05])]))}}
    limp = (6, 2, 4, 16, 42)  # every arm falls flat, the curled tips unroll
    for i in range(ARMS):
        for k, suffix in enumerate(SUFFIXES):
            death[f"arm_{i}{suffix}"] = {"rotation": track(DL, venv([(0, [0, 0, 0]), (0.1 + 0.02 * k, [-8 - 4 * k, 0, 0], "snap"),
                                                                     (0.55 + 0.06 * k, [limp[k] * 0.8, 0, 0]), (DL, [limp[k], 0, 0])]))}
    return {"idle": clip(6.0, idle, loop=True), "walk": clip(period, walk, loop=True), "swim": clip(sp, swim, loop=True),
            "camo": clip(4.0, camo, loop=True), "attack": clip(AL, attack), "grab": clip(GL, grab),
            "squeeze": clip(SL, squeeze), "ink": clip(IL, ink), "hurt": hurt,
            "death": clip(DL, death, loop="hold_on_last_frame")}


SPEC = {
    "name": "Octopus", "name_de": "Oktopus", "faction": "Living",
    "summary": "Gemeiner Krake im Minecraft-Stil: kriecht mit einer Wellenbewegung über die Arme, schwimmt mit Schirmstössen und tarnt sich wie in echt, die Haut nimmt die Farbe des Untergrunds an und Hautwarzen richten sich auf.",
    "abilities": ["Echte Tarnung: Farbe des Untergrunds, aufgerichtete Papillen, flach angelegt", "Tentakelgriff mit Würgen",
                  "Tintenwolke", "Hinterhalt aus der Tarnung"],
    "sounds": ["octopus/ambient", "octopus/grab", "octopus/squeeze", "octopus/ink", "octopus/camouflage"],
    "triggers": ["grab", "squeeze", "ink"],
    "bones": bones, "clips": clips, "scale": 1.0, "bounds": (3, 2), "density": 1, "face_density": EYE_FACES,
    "post_geo": _post_geo,
    "materials": [("*", painter(NORMAL))],
    "texture_variants": {"_camo": [("*", painter(CAMO))]},
}
