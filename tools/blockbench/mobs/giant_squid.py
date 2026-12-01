"""Giant Squid (Architeuthis dux), second pass.

The model faces its target like every Minecraft mob: head, eyes, beak and the arm crown point
to -Z, the mantle trails behind (+Z). Real anatomy: octagonal (bevelled) mantle tapering in
four stages to a pointed tip with rhomboid terminal fins; the largest eyes in the animal
kingdom set in a ridged socket on each side of the head; a beak in the centre of the arm
crown; a funnel under the mantle opening; eight four-part arms and two long feeding
tentacles ending in hooked clubs.

Attacks follow the real prey strike: arms open like a flower, the feeding tentacles shoot
forward (bone scale lengthens them), the clubs snap shut and the arms close over the prey.
Ink: the mantle contracts, the funnel aims, the squid jets backwards.

Texture: hand-designed pixel painter (_squid_paint.py) at 2 texels per model pixel: maroon back,
red flanks, pink-cream belly, chromatophore clusters, dark-rimmed fins, silver-ringed eye with glint,
ringed sucker rows on the arms and hooked clubs. Rendered at 1.6x: ~10 blocks from mantle tip to
tentacle clubs.
"""
from __future__ import annotations

import math

from umr_mob import Bone, box, clip, cycle, kf, mirror, to_geo_hd, wave
from mobs._squid_paint import FIN_RECTS

ARMS = 8
SEGMENTS = (("", 9, 3), ("_b", 9, 2), ("_c", 8, 2), ("_d", 7, 1))  # suffix, length, thickness
# common squids (living_squid, living_glow_squid) read like the vanilla squid: eight equal, evenly
# fanned arms, a little longer than the giant's, and no long feeding tentacles
COMMON_SEGMENTS = (("", 10, 3), ("_b", 10, 2), ("_c", 9, 2), ("_d", 8, 1))


def bones(common: bool = False) -> list[Bone]:
    b = [Bone("root", None, (0, 0, 0)),
         Bone("body", "root", (0, 10, 0), cubes=[box(-6, 5, -5, 12, 10, 9), box(-7, 7, -5, 14, 6, 9)]),
         Bone("beak", "body", (0, 10, -5), cubes=[box(-1.5, 8.5, -6, 3, 3, 1)]),
         Bone("siphon", "body", (0, 5, 3), rotation=(-15, 0, 0), cubes=[box(-2, 3, 2, 4, 2, 5)]),
         Bone("mantle", "body", (0, 10, 4), cubes=[box(-7, 4, 4, 14, 12, 14), box(-8, 6, 4, 16, 8, 14)]),
         Bone("mantle_2", "mantle", (0, 10, 18), cubes=[box(-6, 5, 18, 12, 10, 14), box(-7, 7, 18, 14, 6, 14)]),
         Bone("mantle_3", "mantle_2", (0, 10, 32), cubes=[box(-4, 6, 32, 8, 8, 12), box(-5, 8, 32, 10, 4, 12)]),
         Bone("mantle_tip", "mantle_3", (0, 10, 44), cubes=[box(-2, 8, 44, 4, 4, 6), box(-1, 9, 50, 2, 2, 2)]),
         # rhomboid terminal fin: stepped diamond, widest behind its middle, root along mantle_3
         Bone("fin_left", "mantle_3", (5, 10, 38), cubes=[box(x0, 10, z0, x1 - x0, 0, z1 - z0) for x0, x1, z0, z1 in FIN_RECTS]),
         Bone("eye_left", "body", (7, 10, -1), cubes=[box(7, 7, -4, 1, 6, 6)]),
         Bone("eyelid_upper_left", "eye_left", (7.5, 13, -1), cubes=[box(6.5, 13, -4.5, 2, 1, 7)]),
         Bone("eyelid_lower_left", "eye_left", (7.5, 7, -1), cubes=[box(6.5, 6, -4.5, 2, 1, 7)]),
         Bone("pupil_left", "eye_left", (8.05, 10, -1), cubes=[box(8.05, 8.5, -2.5, 0, 3, 3)]),
         Bone("glint_left", "eye_left", (8.1, 11.5, -2.5), cubes=[box(8.1, 11, -3, 0, 1, 1)])]
    for i in range(ARMS):
        a = math.radians(22.5 + i * 45)
        x, y = round(3.6 * math.cos(a), 1), round(10 + 3.0 * math.sin(a), 1)
        z, parent = -5.0, "body"
        for k, (suffix, length, thick) in enumerate(COMMON_SEGMENTS if common else SEGMENTS):
            name = f"arm_{i}{suffix}"
            b.append(Bone(name, parent, (x, y, z), rotation=tuple(arm_rest(i, k, common)),
                          cubes=[box(x - thick / 2, y - thick / 2, z - length, thick, thick, length)]))
            parent, z = name, z - length
    if common:
        return b + mirror(b)
    z, parent = -5.0, "body"
    for suffix, length, thick in (("", 14, 2), ("_b", 14, 1), ("_c", 12, 1)):
        name = f"tentacle_left{suffix}"
        extra = TENTACLE_REST[suffix]
        b.append(Bone(name, parent, (3, 8, z), rotation=(extra[0], -3 if not suffix else 0, 0),
                      cubes=[box(3 - thick / 2, 8 - thick / 2, z - length, thick, thick, length)]))
        parent, z = name, z - length
    b.append(Bone("tentacle_left_club", parent, (3, 8, z), cubes=[box(1.5, 7, z - 8, 3, 2, 8)]))
    return b + mirror(b)


def squid_materials(mob_id: str) -> list:
    """Hand-designed pixel painter for any squid on this skeleton (palette per mob)."""
    from mobs._squid_paint import painter
    return [("*", painter(mob_id))]


# the eye, pupil and glint planes get 2 texels per pixel so the iris ring and the pupil stay round
EYE_FACE_DENSITY = {**{f"eye_{s}:{'west' if s == 'left' else 'east'}": 2 for s in ("left", "right")},
                    **{f"{b}_{s}:{f}": 2 for b in ("pupil", "glint") for s in ("left", "right") for f in ("west", "east")}}


def common_bones() -> list[Bone]:
    """The common squids' skeleton: the eight arms only (see COMMON_SEGMENTS)."""
    return bones(common=True)


def density_one_geo(geo: dict) -> None:
    """post_geo for the small squids: per-face UVs at 1 texel per model pixel (build_mob only builds
    per-face UVs above density 1), eye planes at 2."""
    desc = geo["minecraft:geometry"][0]["description"]
    hd = to_geo_hd(common_bones(), desc["identifier"], density=1,
                   bounds=(desc["visible_bounds_width"], desc["visible_bounds_height"]),
                   sizes=(64, 128, 256), face_density=EYE_FACE_DENSITY)
    geo.clear()
    geo.update(hd)


# ---------------------------------------------------------------------------- motion
def flare(i: int, amount: float) -> list[float]:
    """Rotate arm i's base radially: positive opens the crown, negative bundles the arms.
    Measured signs: +geo X tips a -Z end down, +geo Y swings a -Z end towards -X."""
    a = math.radians(22.5 + i * 45)
    return [-math.sin(a) * amount, -math.cos(a) * amount, 0]


def tangent(i: int, amount: float) -> list[float]:
    """Swing arm i sideways around the crown (perpendicular to ``flare``)."""
    a = math.radians(22.5 + i * 45)
    return [-math.cos(a) * amount, math.sin(a) * amount, 0]


def arm_rest(i: int, k: int, common: bool = False) -> list[float]:
    """Organic rest pose of arm i, segment k: the bases fan out from the head (the lateral arms
    most), every later segment curls a little inwards and sideways (direction alternates per arm),
    the tips bend down. Common squids: every arm fans out by the same amount (vanilla squid ring)
    and curls the same way, only the tips bend down."""
    a = math.radians(22.5 + i * 45)
    s = 1 if i % 2 == 0 else -1
    if common:
        v = flare(i, 8) if k == 0 else flare(i, -(1 + k))
        if k == 3:
            v[0] += 3
        return [round(c, 2) for c in v]
    if k == 0:
        v = flare(i, 4 + 6 * abs(math.cos(a)))
    else:
        v = [f + t for f, t in zip(flare(i, -(1 + k)), tangent(i, s * (3 + k)))]
        if k == 3:
            v[0] += 3
    return [round(c, 2) for c in v]


# the feeding tentacles hang a little lower than the arm crown (on top of the base's yaw of -3)
TENTACLE_REST = {"": [6, 0, 0], "_b": [3, 0, 0], "_c": [2, 0, 0], "_club": [0, 0, 0]}


def unrest(bone: str, vec: list[float], common: bool = False) -> list[float]:
    """Clip value that reaches the pose ``vec`` reached on the old straight skeleton (GeckoLib adds
    the rest rotation): used where a clip needs a precise streamline or grip."""
    if bone.startswith("arm_"):
        i = int(bone.split("_")[1])
        r = arm_rest(i, ["", "_b", "_c", "_d"].index(bone[len(f"arm_{i}"):]), common)
    elif bone.startswith("tentacle_"):
        side = "left" if "_left" in bone else "right"
        r = TENTACLE_REST[bone[len(f"tentacle_{side}"):]]
    else:
        return vec
    return [round(v - q, 3) for v, q in zip(vec, r)]


def arm_chain(i: int, base: float, wave_amp: float, period: float, phase: float, curl: float = 0.0,
              cancel_rest: bool = False, common: bool = False) -> dict:
    """Base opening plus a travelling wave down the four segments (each later and wider).
    ``cancel_rest`` first straightens the organic rest curl (streamlined swim)."""
    out = {}
    for k, (suffix, _, _) in enumerate(SEGMENTS):
        amp = wave_amp * (1 + 0.35 * k)
        name = f"arm_{i}{suffix}"
        def fn(ph, k=k, amp=amp, name=name):
            w = wave(ph, phase + i / ARMS + 0.12 * k)
            open_ = (base if k == 0 else curl * k) + amp * w
            return unrest(name, flare(i, open_), common) if cancel_rest else flare(i, open_)
        out[name] = {"rotation": cycle(period, 12, fn)}
    return out


def clips(common: bool = False) -> dict:
    """All squid clips. ``common``: the eight-arm skeleton of the common squids (no feeding
    tentacles). Timing follows GiantSquidEntity: every attack telegraphs 26 ticks (1.3 s) before it
    fires, so grab/attack/ink put their release key at 1.3 s; death lasts the vanilla 20 ticks."""
    from mobs._marine_motion import damped, env, loop_track, track, vadd, venv

    SUF = ("", "_b", "_c", "_d")
    TSUF = ("", "_b", "_c", "_club")
    SIDES = () if common else (("left", 1), ("right", -1))

    def ur(bone, vec):
        return unrest(bone, vec, common)

    def per_arm(out, length, fn, loop=False, tmap=lambda t: t):
        """fn(t, i, k, name) -> relative rotation of arm i segment k; ``tmap`` retimes the clip."""
        mk = loop_track if loop else track
        for i in range(ARMS):
            for k, suffix in enumerate(SUF):
                name = f"arm_{i}{suffix}"
                out.setdefault(name, {})["rotation"] = mk(length, lambda t, i=i, k=k, name=name: fn(tmap(t), i, k, name))

    def per_tentacle(out, length, fn, loop=False, channel="rotation", tmap=lambda t: t):
        mk = loop_track if loop else track
        for side, s in SIDES:
            for k, suffix in enumerate(TSUF):
                name = f"tentacle_{side}{suffix}"
                out.setdefault(name, {})[channel] = mk(length, lambda t, s=s, k=k, name=name: fn(tmap(t), s, k, name))

    def fins(out, length, f, loop=False, tmap=lambda t: t):
        mk = loop_track if loop else track
        out["fin_left"] = {"rotation": mk(length, lambda t: [0, 0, -f(tmap(t))])}
        out["fin_right"] = {"rotation": mk(length, lambda t: [0, 0, f(tmap(t))])}

    # ------------------------------------------------------------------ idle: hovering
    L_IDLE = 5.0
    idle: dict = {}
    per_arm(idle, L_IDLE, lambda t, i, k, n: vadd(
        flare(i, 2 * k + 4 * (1 + 0.35 * k) * math.sin(2 * math.pi * (t / L_IDLE + i / ARMS + 0.12 * k))),
        tangent(i, 1.5 * (1 + 0.5 * k) * math.sin(2 * math.pi * (2 * t / L_IDLE + i / ARMS * 0.5 + 0.15 * k)))), loop=True)
    per_tentacle(idle, L_IDLE, lambda t, s, k, n: [
        4 * (1 + 0.4 * k) * math.sin(2 * math.pi * (t / L_IDLE - 0.15 * k)),
        s * 2 * math.sin(2 * math.pi * (t / L_IDLE + 0.2 + 0.15 * k)), 0], loop=True)
    fins(idle, L_IDLE, lambda t: 12 * math.sin(2 * math.pi * t / 2.5), loop=True)

    def breathe(t):
        return math.sin(2 * math.pi * t / L_IDLE)

    idle["mantle"] = {"scale": loop_track(L_IDLE, lambda t: [1 + 0.025 * breathe(t), 1 + 0.03 * breathe(t), 1])}
    idle["root"] = {"position": loop_track(L_IDLE, lambda t: [0, 0.8 * math.sin(2 * math.pi * (t / L_IDLE - 0.15)), 0])}
    idle["siphon"] = {"rotation": loop_track(L_IDLE, lambda t: [4 * math.sin(2 * math.pi * (t / L_IDLE + 0.5)), 0, 0])}
    for side in ("left", "right"):  # slow deep-sea blink and a breathing pupil
        idle[f"eyelid_upper_{side}"] = {"position": track(L_IDLE, venv([(0, [0, 0, 0]), (3.6, [0, 0, 0]), (3.75, [0, -2.6, 0], "in"),
                                                                         (3.95, [0, 0, 0], "out"), (L_IDLE, [0, 0, 0])]))}
        idle[f"eyelid_lower_{side}"] = {"position": track(L_IDLE, venv([(0, [0, 0, 0]), (3.6, [0, 0, 0]), (3.75, [0, 2.4, 0], "in"),
                                                                         (3.95, [0, 0, 0], "out"), (L_IDLE, [0, 0, 0])]))}
        idle[f"pupil_{side}"] = {"scale": loop_track(L_IDLE, lambda t: [1, 0.92 + 0.08 * breathe(t), 0.92 + 0.08 * breathe(t)])}

    # ------------------------------------------------------------------ swim: mantle first, jet pulses
    # contract the mantle (jet) -> the body surges mantle first (+Z) -> the arms are dragged into a
    # trailing bundle a few frames later, tips whipping -> glide -> the mantle slowly refills while
    # the arms drift a little open and the fins give one stroke.
    P = 1.6 if common else 2.0
    C = env([(0, 0), (0.13 * P, 1, "snap"), (0.42 * P, 0.8), (0.92 * P, 0), (P, 0)], P)   # contraction
    S = env([(0, 0), (0.1 * P, 1, "snap"), (0.55 * P, 0.15), (P, 0)], P)                   # surge
    F = env([(0, 4), (0.12 * P, -26, "out"), (0.45 * P, -18), (0.66 * P, 20), (0.84 * P, -6), (P, 4)], P)
    OPEN, TIGHT = (3, 2.5, 2.5, 3), (-4, -0.5, 0, 0)  # tighter would cross the tips
    WHIP = (1.5, 5, 7, 9)
    swim: dict = {}

    def swim_arm(t, i, k, name):
        b = C(t - (0.025 + 0.03 * k) * P)
        whip = WHIP[k] * damped(((t / P - 0.06 - 0.04 * k) % 1.0) * P, 1.4, 2.6)
        sway = tangent(i, 2 * (1 + 0.4 * k) * math.sin(2 * math.pi * (t / P + i / ARMS + 0.1 * k)))
        return ur(name, vadd(flare(i, OPEN[k] + (TIGHT[k] - OPEN[k]) * b + whip), sway))

    per_arm(swim, P, swim_arm, loop=True)
    per_tentacle(swim, P, lambda t, s, k, n: ur(n, [
        (2 + 3 * k) * damped(((t / P - 0.08 - 0.05 * k) % 1.0) * P, 1.2, 2.2),
        s * (1.5 - 2.5 * C(t - 0.04 * k * P)), 0]), loop=True)
    fins(swim, P, F, loop=True)
    swim["mantle"] = {"scale": loop_track(P, lambda t: [1.03 - 0.13 * C(t), 1.03 - 0.13 * C(t), 1 + 0.04 * C(t)])}
    swim["root"] = {"position": loop_track(P, lambda t: [0, 0.3 * S(t), 1.6 * S(t)])}
    swim["body"] = {"rotation": loop_track(P, lambda t: [1.5 * S(t) - 0.8 * C(t - 0.3 * P), 0, 0])}
    swim["siphon"] = {"rotation": loop_track(P, lambda t: [-20 * C(t), 0, 0])}

    # ------------------------------------------------------------------ hunt: arm crown first (giant only)
    # the arms close into a spear that leads, the fins row (two strokes per loop), small mantle
    # pulses push through the funnel turned back towards the mantle; the eyes are locked on.
    H = 1.6
    hunt: dict = {}

    def beat(t):
        return math.sin(2 * math.pi * 2 * t / H)

    per_arm(hunt, H, lambda t, i, k, n: ur(n, vadd(
        flare(i, (-3.5, -0.5, 0, 0)[k] + (0.8 + 0.6 * k) * math.sin(2 * math.pi * (t / H - 0.12 * k))),
        tangent(i, 1.6 * k * math.sin(2 * math.pi * (t / H + i / ARMS - 0.1 * k))))), loop=True)
    per_tentacle(hunt, H, lambda t, s, k, n: ur(n, [(1 + k) * math.sin(2 * math.pi * (t / H - 0.12 * k)), -s * 1.0, 0]), loop=True)
    fins(hunt, H, lambda t: 26 * beat(t - 0.04), loop=True)
    hunt["mantle"] = {"scale": loop_track(H, lambda t: [1 - 0.035 * max(0.0, beat(t)), 1 - 0.035 * max(0.0, beat(t)), 1])}
    hunt["root"] = {"position": loop_track(H, lambda t: [0, 0.25 * beat(t + 0.2), -0.6 * max(0.0, beat(t - 0.05))])}
    hunt["body"] = {"rotation": loop_track(H, lambda t: [0.8 * beat(t + 0.25), 0, 0])}
    hunt["siphon"] = {"rotation": loop_track(H, lambda t: [24, 0, 0])}
    for side in ("left", "right"):
        hunt[f"pupil_{side}"] = {"scale": loop_track(H, lambda t: [1, 1.3, 1.3])}
        hunt[f"eyelid_upper_{side}"] = {"position": loop_track(H, lambda t: [0, -0.6, 0])}

    # ------------------------------------------------------------------ attack: the dash (Java: 26 tick
    # telegraph, then a 12 tick ram). Flower opens and builds tension, then the crown snaps shut
    # into a spear, the tentacles shoot straight, the jet fires (1.3 s) and the beak bites on contact.
    REL = 1.3

    def petal(i, k, amount):
        """The arm crown opening like a flower: the base fans out, every later segment curls further
        back, alternate arms twist a little sideways."""
        sgn = 1 if i % 2 == 0 else -1
        return vadd(flare(i, amount * (26, 9, 11, 14)[k]), tangent(i, amount * sgn * (0, 3, 4, 5)[k]))

    def lagged(keys, k, d=0.025):
        """Shift the keys at or after the release by k * d (the snap travels down the arm)."""
        return [(t + (k * d if REL - 0.11 <= t < 2.2 else 0), *rest) for t, *rest in keys]

    def attack_arm(t, i, k, n):
        return venv(lagged([(0, [0, 0, 0]), (0.45 + 0.04 * k, petal(i, k, 0.8)),
                            (1.1 + 0.02 * k, petal(i, k, 0.95)), (1.2, petal(i, k, 1.05), "in"),
                            (REL + 0.06, ur(n, flare(i, -5 if k == 0 else -0.5)), "snap"),
                            (1.9, ur(n, flare(i, -4 if k == 0 else 0))), (2.2, [0, 0, 0])], k))(t)

    attack: dict = {}
    per_arm(attack, 2.2, attack_arm)
    COIL = ([-14, -6, 0], [24, 0, 0], [-20, 0, 0], [30, 0, 0])

    def attack_tentacle(t, s, k, n):
        coil = [COIL[k][0], s * COIL[k][1], 0]
        return venv(lagged([(0, [0, 0, 0]), (0.45, coil), (1.15, vadd(coil, [-4 if k == 0 else 4, 0, 0])),
                            (REL + 0.06, ur(n, [10 if k == 3 else 0, s * 2 if k == 0 else 0, 0]), "snap"),
                            (1.75, ur(n, [10 if k == 3 else 0, 0, 0])), (1.88, ur(n, [-45 if k == 3 else 0, 0, 0]), "io"),
                            (2.2, [0, 0, 0])], k, 0.03))(t)

    per_tentacle(attack, 2.2, attack_tentacle)
    stretch = env([(0, 1), (1.2, 1), (REL + 0.06, 1.1, "snap"), (1.7, 1.0), (2.2, 1)])
    for side, s in SIDES:  # a little elastic reach, never a laser: the club keeps its own length
        attack[f"tentacle_{side}"]["scale"] = track(2.2, lambda t: [1, 1, stretch(t)])
        attack[f"tentacle_{side}_b"]["scale"] = track(2.2, lambda t: [1, 1, stretch(t)])
        attack[f"tentacle_{side}_club"]["scale"] = track(2.2, lambda t: [1, 1, 1 / stretch(t) ** 2])
    attack["body"] = {"position": track(2.2, venv([(0, [0, 0, 0]), (0.45, [0, 0, 2.5]), (1.2, [0, 0, 3.5], "in"),
                                                   (REL + 0.06, [0, 0, -3], "snap"), (1.9, [0, 0, -2]), (2.2, [0, 0, 0])])),
                      "rotation": track(2.2, venv([(0, [0, 0, 0]), (0.45, [-4, 0, 0]), (1.2, [-5, 0, 0]),
                                                   (REL + 0.08, [3, 0, 0], "snap"), (2.2, [0, 0, 0])]))}
    attack["mantle"] = {"scale": track(2.2, venv([(0, [1, 1, 1]), (0.45, [1.06, 1.06, 0.98]), (1.2, [1.1, 1.1, 0.97], "in"),
                                                  (REL + 0.04, [0.86, 0.86, 1.05], "snap"), (1.9, [0.95, 0.95, 1.01]), (2.2, [1, 1, 1])]))}
    attack["siphon"] = {"rotation": track(2.2, venv([(0, [0, 0, 0]), (1.15, [-30, 0, 0]), (1.45, [-30, 0, 0]), (2.0, [0, 0, 0]), (2.2, [0, 0, 0])]))}
    fins(attack, 2.2, env([(0, 0), (0.45, 10), (1.2, 12), (REL + 0.06, -30, "snap"), (1.9, -22), (2.2, 0)]))
    attack["beak"] = {"scale": track(2.2, venv([(0, [1, 1, 1]), (1.8, [1, 1, 1]), (1.86, [1.35, 1.35, 1.6], "out"), (1.98, [1, 1, 1]), (2.2, [1, 1, 1])]))}
    for side in ("left", "right"):  # the pupil blows wide as it locks on, narrows as it rams
        attack[f"pupil_{side}"] = {"scale": track(2.2, venv([(0, [1, 1, 1]), (0.45, [1, 1.35, 1.35]), (REL, [1, 1.45, 1.45]),
                                                              (1.9, [1, 0.8, 0.8]), (2.2, [1, 1, 1])]))}
        attack[f"eyelid_upper_{side}"] = {"position": track(2.2, venv([(0, [0, 0, 0]), (0.45, [0, 0.6, 0]), (1.4, [0, -1.0, 0], "snap"),
                                                                       (2.2, [0, 0, 0])]))}

    # ------------------------------------------------------------------ grab: tentacle strike (fires at 1.3 s)
    # lock on: the crown opens, the tentacles draw back into an S-coil -> they shoot straight
    # (1.2-1.3 s), the clubs open and snap shut on the prey -> haul in: the stalks shorten and curl
    # back to the beak while the arms close over the prey from base to tip -> beak bite -> settle.
    GL = 2.4

    def grab_arm(t, i, k, n):
        return venv([(0, [0, 0, 0]), (0.45 + 0.04 * k, petal(i, k, 0.85)), (1.1 + 0.02 * k, petal(i, k, 1.0)),
                     (1.45, petal(i, k, 0.85)),
                     (1.85 + 0.05 * k, ur(n, flare(i, -16 if k == 0 else -12))), (2.1 + 0.03 * k, ur(n, flare(i, -14 if k == 0 else -10))),
                     (GL, [0, 0, 0])])(t)

    grab: dict = {}
    per_arm(grab, GL, grab_arm)
    HAUL = ([-8, 6, 0], [30, 0, 0], [35, 0, 0], [-70, 0, 0])

    def grab_tentacle(t, s, k, n):
        coil = [COIL[k][0], s * COIL[k][1], 0]
        d = 0.03 * k
        return venv([(0, [0, 0, 0]), (0.45, coil), (1.1 + d * 0.5, vadd(coil, [-4 if k == 0 else 5, 0, 0])),
                     (REL + d, ur(n, [15 if k == 3 else 0, s * 3 if k == 0 else 0, 0]), "snap"),
                     (REL + 0.12 + d, ur(n, [-55 if k == 3 else 0, s * 3 if k == 0 else 0, 0]), "io"),
                     (REL + 0.2 + d, ur(n, [-55 if k == 3 else 0, s * 3 if k == 0 else 0, 0])),
                     (1.95 + d, [HAUL[k][0], s * HAUL[k][1], 0]), (GL, [0, 0, 0])])(t)

    per_tentacle(grab, GL, grab_tentacle)
    g_base = env([(0, 1), (0.45, 0.92), (1.1, 0.9), (REL, 1.12, "snap"), (REL + 0.2, 1.1), (1.95, 0.85), (GL, 1)])
    g_b = env([(0, 1), (0.45, 0.94), (1.1, 0.92), (REL + 0.03, 1.1, "snap"), (REL + 0.23, 1.08), (1.98, 0.9), (GL, 1)])
    for side, s in SIDES:
        grab[f"tentacle_{side}"]["scale"] = track(GL, lambda t: [1, 1, g_base(t)])
        grab[f"tentacle_{side}_b"]["scale"] = track(GL, lambda t: [1, 1, g_b(t)])
        grab[f"tentacle_{side}_club"]["scale"] = track(GL, lambda t: [1, 1, 1 / (g_base(t) * g_b(t))])
    grab["body"] = {"position": track(GL, venv([(0, [0, 0, 0]), (0.45, [0, 0, 2]), (1.15, [0, 0, 2.5], "in"), (REL, [0, 0, -2.5], "snap"),
                                                (1.5, [0, 0, -2.5]), (1.95, [0, 0, 2]), (GL, [0, 0, 0])])),
                    "rotation": track(GL, venv([(0, [0, 0, 0]), (0.45, [-3, 0, 0]), (REL, [3, 0, 0], "snap"), (1.95, [-2, 0, 0]), (GL, [0, 0, 0])]))}
    grab["beak"] = {"scale": track(GL, venv([(0, [1, 1, 1]), (1.95, [1, 1, 1]), (2.02, [1.35, 1.35, 1.6], "out"), (2.14, [1, 1, 1]), (GL, [1, 1, 1])]))}
    grab["mantle"] = {"scale": track(GL, venv([(0, [1, 1, 1]), (0.45, [1.05, 1.05, 1]), (1.15, [1.06, 1.06, 0.99]),
                                               (REL, [0.93, 0.93, 1.03], "snap"), (1.9, [0.98, 0.98, 1]), (GL, [1, 1, 1])]))}
    fins(grab, GL, env([(0, 0), (0.45, 10), (0.8, -8), (1.15, 10), (REL, -16, "snap"), (1.7, 8), (2.05, -6), (GL, 0)]))
    for side in ("left", "right"):
        grab[f"pupil_{side}"] = {"scale": track(GL, venv([(0, [1, 1, 1]), (0.45, [1, 1.4, 1.4]), (REL, [1, 1.45, 1.45]),
                                                          (1.95, [1, 0.75, 0.75]), (GL, [1, 1, 1])]))}

    # ------------------------------------------------------------------ ink: fill, aim, jet (fires at 1.3 s)
    # The common squids ink as a reflex when hit (vanilla spawnInk with the squirt sound): the same
    # motion retimed so the jet fires at 0.12 s after a one-tick fill, then a 0.9 s glide.
    IL = 2.0
    IOUT = 1.0 if common else IL
    if common:
        def tm(t):
            for (a0, b0), (a1, b1) in zip(((0, 0), (0.06, 1.22), (0.12, REL), (IOUT, IL)), ((0.06, 1.22), (0.12, REL), (IOUT, IL))):
                if t <= a1:
                    return b0 + (b1 - b0) * (t - a0) / (a1 - a0)
            return IL
    else:
        def tm(t):
            return t
    ink: dict = {}

    def ink_arm(t, i, k, n):
        whip = (2 + 2.5 * k) * damped(t - (REL + 0.1 + 0.04 * k), 1.6, 3.0)
        return vadd(venv([(0, [0, 0, 0]), (0.9, flare(i, -4)), (1.22, flare(i, 6 if k == 0 else 2), "in"),
                          (REL + 0.1 + 0.035 * k, ur(n, flare(i, -5 if k == 0 else -0.5)), "snap"),
                          (1.75, ur(n, flare(i, -4 if k == 0 else 0))), (IL, [0, 0, 0])])(t),
                    flare(i, whip * env([(0, 1), (1.8, 1), (IL, 0)])(t)))

    per_arm(ink, IOUT, ink_arm, tmap=tm)
    per_tentacle(ink, IOUT, lambda t, s, k, n: vadd(
        venv([(0, [0, 0, 0]), (1.22, [-6, s * -4, 0], "in"), (REL + 0.12 + 0.04 * k, ur(n, [0, s, 0]), "snap"),
              (1.75, ur(n, [0, 0, 0])), (IL, [0, 0, 0])])(t),
        [(3 + 3 * k) * damped(t - (REL + 0.12 + 0.05 * k), 1.4, 2.6) * env([(0, 1), (1.8, 1), (IL, 0)])(t), 0, 0]), tmap=tm)
    ink["mantle"] = {"scale": track(IOUT, lambda t, f=venv([(0, [1, 1, 1]), (1.05, [1.16, 1.16, 0.95]), (1.22, [1.18, 1.18, 0.94], "in"),
                                              (REL + 0.04, [0.8, 0.8, 1.07], "snap"), (1.75, [0.95, 0.95, 1.01]), (IL, [1, 1, 1])]): f(tm(t)))}
    ink["mantle_2"] = {"scale": track(IOUT, lambda t, f=venv([(0, [1, 1, 1]), (1.22, [1.03, 1.03, 1]), (REL + 0.08, [0.94, 0.94, 1.02], "snap"),
                                                (1.8, [1, 1, 1]), (IL, [1, 1, 1])]): f(tm(t)))}
    ink["siphon"] = {"rotation": track(IOUT, lambda t, f=venv([(0, [0, 0, 0]), (0.6, [-20, 0, 0]), (1.1, [-38, 0, 0]), (1.45, [-38, 0, 0]), (1.9, [0, 0, 0]), (IL, [0, 0, 0])]): f(tm(t)))}
    ink["root"] = {"position": track(IOUT, lambda t, f=venv([(0, [0, 0, 0]), (1.22, [0, 0, -1], "in"), (REL + 0.15, [0, 0.6, 5], "snap"),
                                               (1.7, [0, 0.4, 5.5]), (IL, [0, 0, 0])]): f(tm(t)))}
    fins(ink, IOUT, tmap=tm, f=env([(0, 0), (0.5, 8), (1.0, -6), (1.22, 8), (REL + 0.06, -32, "snap"), (1.75, -20), (IL, 0)]))
    for side in ("left", "right"):  # squint while jetting away
        ink[f"eyelid_upper_{side}"] = {"position": track(IOUT, lambda t, f=venv([(0, [0, 0, 0]), (REL, [0, 0, 0]), (REL + 0.1, [0, -1.8, 0], "snap"),
                                                                    (1.8, [0, -1.2, 0]), (IL, [0, 0, 0])]): f(tm(t)))}
        ink[f"eyelid_lower_{side}"] = {"position": track(IOUT, lambda t, f=venv([(0, [0, 0, 0]), (REL, [0, 0, 0]), (REL + 0.1, [0, 1.6, 0], "snap"),
                                                                    (1.8, [0, 1.1, 0]), (IL, [0, 0, 0])]): f(tm(t)))}

    # ------------------------------------------------------------------ hurt: flinch, the crown spasms
    HL = 0.45
    hurt: dict = {"mantle": {"scale": track(HL, venv([(0, [1, 1, 1]), (0.06, [0.9, 0.9, 1.04], "snap"), (0.25, [1.02, 1.02, 1]), (HL, [1, 1, 1])]))},
                  "body": {"rotation": track(HL, venv([(0, [0, 0, 0]), (0.07, [6, 8, 0], "snap"), (0.22, [-3, -4, 0]), (0.35, [1, 1, 0]), (HL, [0, 0, 0])]))}}
    per_arm(hurt, HL, lambda t, i, k, n: venv([(0, [0, 0, 0]), (0.07 + 0.03 * k, flare(i, 14 if k == 0 else 6), "snap"),
                                               (0.24 + 0.03 * k, flare(i, -3 if k == 0 else -2)), (HL, [0, 0, 0])])(t))
    per_tentacle(hurt, HL, lambda t, s, k, n: venv([(0, [0, 0, 0]), (0.08 + 0.03 * k, [-8 - 3 * k, s * 4, 0], "snap"),
                                                    (0.26 + 0.03 * k, [3, 0, 0]), (HL, [0, 0, 0])])(t))
    for side in ("left", "right"):
        hurt[f"eyelid_upper_{side}"] = {"position": track(HL, venv([(0, [0, 0, 0]), (0.05, [0, -2.6, 0], "snap"), (0.2, [0, -2.2, 0]), (0.32, [0, 0, 0]), (HL, [0, 0, 0])]))}
        hurt[f"eyelid_lower_{side}"] = {"position": track(HL, venv([(0, [0, 0, 0]), (0.05, [0, 2.4, 0], "snap"), (0.2, [0, 2.0, 0]), (0.32, [0, 0, 0]), (HL, [0, 0, 0])]))}

    # ------------------------------------------------------------------ death: 20 ticks, then removed
    # last spasm (the crown clenches), then it rolls belly up and drifts upwards while the arms go
    # limp and fan open, the fins droop and the eye clouds over.
    DL = 1.0
    roll = env([(0, 0), (0.12, -10, "out"), (0.8, 172), (DL, 180)])
    rise = env([(0, 0), (DL, 2)])
    death: dict = {"root": {"rotation": track(DL, lambda t: [0, 0, roll(t)]),
                            # a roll about the root (y 0) would sink the body: keep the mantle axis (y 10), float up a little
                            "position": track(DL, lambda t: [0, 10 - 10 * math.cos(math.radians(roll(t))) + rise(t), 0])},
                   "mantle": {"scale": track(DL, venv([(0, [1, 1, 1]), (0.1, [0.9, 0.9, 1.04], "snap"), (0.5, [1.02, 1.02, 1]), (DL, [0.95, 0.95, 1])]))}}
    fins(death, DL, env([(0, 0), (0.1, -20, "snap"), (0.7, 22), (DL, 25)]))
    per_arm(death, DL, lambda t, i, k, n: venv([(0, [0, 0, 0]), (0.1 + 0.02 * k, flare(i, -10 if k == 0 else -6), "snap"),
                                                (0.75 + 0.05 * k, flare(i, 14 if k == 0 else 5)), (DL, flare(i, 16 if k == 0 else 6))])(t))
    per_tentacle(death, DL, lambda t, s, k, n: venv([(0, [0, 0, 0]), (0.12 + 0.03 * k, [-10, 0, 0], "snap"),
                                                     (0.8 + 0.04 * k, [6 + 3 * k, s * 6, 0]), (DL, [8 + 3 * k, s * 7, 0])])(t))
    for side in ("left", "right"):  # the eye clouds over
        death[f"pupil_{side}"] = {"scale": track(DL, venv([(0, [1, 1, 1]), (0.7, [1, 1.5, 1.5]), (DL, [1, 1.5, 1.5])]))}
        death[f"glint_{side}"] = {"scale": track(DL, venv([(0, [1, 1, 1]), (0.5, [1, 1, 1]), (0.75, [0.01, 0.01, 0.01], "in"), (DL, [0.01, 0.01, 0.01])]))}

    out = {"idle": clip(L_IDLE, idle, loop=True), "walk": clip(P, swim, loop=True),
           "attack": clip(2.2, attack), "grab": clip(GL, grab), "ink": clip(IOUT, ink), "hurt": clip(HL, hurt),
           "death": clip(DL, death, loop="hold_on_last_frame")}
    if not common:
        out["hunt"] = clip(H, hunt, loop=True)
        out.update(boss_clips(per_arm, per_tentacle, fins, petal, ur))
        # frenzy: the same strikes with the telegraph squeezed from 1.3 s to 0.7 s (GiantSquidEntity.TELEGRAPH_FAST)
        for name in ("attack", "grab", "ink", "slam", "sweep"):
            out[f"{name}_fast"] = retime(out[name], REL, FAST_REL)
    return out


FAST_REL = 0.7


def retime(c: dict, rel: float, new_rel: float) -> dict:
    """Copy of a clip whose anticipation [0, rel] is compressed to [0, new_rel]; everything after the
    release key keeps its timing (shifted earlier). Keys stay sorted and both clip ends stay keyed."""
    shift = rel - new_rel

    def mt(t: float) -> float:
        return t * new_rel / rel if t <= rel else t - shift

    bones = {}
    for bone, channels in c["bones"].items():
        bones[bone] = {ch: {f"{mt(float(t)):.4g}": v for t, v in keys.items()} for ch, keys in channels.items()}
    out = dict(c)
    out["bones"] = bones
    out["animation_length"] = round(c["animation_length"] - shift, 4)
    return out


def boss_clips(per_arm, per_tentacle, fins, petal, ur) -> dict:
    """Boss-fight clips of the giant squids (GiantSquidEntity). Every strike holds its anticipation to
    the release key at 1.3 s (the Java telegraph), hits with a snap and settles with damped
    follow-through that travels down the arms (later segments lag 1-3 frames)."""
    from mobs._marine_motion import damped, env, loop_track, track, vadd, venv

    REL = 1.3
    SIDES = (("left", 1), ("right", -1))
    clips_out: dict = {}

    # ------------------------------------------------------------------ slam: rear up, crown and tentacles
    # high over the head (1.15 s, trembling), then everything crashes down on the ring (1.3 s), the body
    # shudders on impact and the tips whip before settling.
    SL = 2.4
    slam: dict = {}
    tremble = lambda t: 0.0 if t < 0.5 or t > 1.2 else math.sin(2 * math.pi * 9 * t) * (t - 0.5) / 0.7

    def slam_arm(t, i, k, n):
        whip = (3 + 3 * k) * damped(t - (REL + 0.05 + 0.03 * k), 2.2, 3.5)
        return vadd(venv([(0, [0, 0, 0]), (0.5 + 0.03 * k, vadd([-30 if k == 0 else -8, 0, 0], petal(i, k, 0.5)), "out"),
                          (1.15 + 0.02 * k, vadd([-38 if k == 0 else -12, 0, 0], petal(i, k, 0.65)), "in"),
                          (REL + 0.03 * k, [34 if k == 0 else 10, 0, 0], "snap"),
                          (1.85, [10 if k == 0 else 3, 0, 0]), (SL, [0, 0, 0])])(t),
                    [whip + 1.5 * tremble(t), 0, 0], tangent(i, 1.2 * tremble(t + 0.03 * k)))

    per_arm(slam, SL, slam_arm)

    def slam_tentacle(t, s, k, n):
        whip = (4 + 4 * k) * damped(t - (REL + 0.06 + 0.04 * k), 2.0, 3.2)
        return vadd(venv([(0, [0, 0, 0]), (0.5 + 0.04 * k, [-55 if k == 0 else -18, s * 10 if k == 0 else 0, 0], "out"),
                          (1.15 + 0.03 * k, [-62 if k == 0 else -24, s * 12 if k == 0 else 0, 0], "in"),
                          (REL + 0.04 * k, [50 if k == 0 else 14, s * 4 if k == 0 else 0, 0], "snap"),
                          (1.9, [12 if k == 0 else 4, 0, 0]), (SL, [0, 0, 0])])(t), [whip, 0, 0])

    per_tentacle(slam, SL, slam_tentacle)
    shake = lambda t: 2.5 * damped(t - REL, 4.0, 5.0)
    slam["body"] = {"rotation": track(SL, lambda t: vadd(venv([(0, [0, 0, 0]), (0.5, [-18, 0, 0], "out"), (1.15, [-24, 0, 0], "in"),
                                                               (REL + 0.03, [16, 0, 0], "snap"), (1.9, [4, 0, 0]), (SL, [0, 0, 0])])(t),
                                                         [shake(t), 0, shake(t + 0.05)]))}
    slam["root"] = {"position": track(SL, venv([(0, [0, 0, 0]), (0.5, [0, 3, 1], "out"), (1.15, [0, 4, 1.5], "in"),
                                                (REL + 0.03, [0, -1.5, -2], "snap"), (1.9, [0, -0.5, 0]), (SL, [0, 0, 0])]))}
    slam["mantle"] = {"scale": track(SL, venv([(0, [1, 1, 1]), (1.15, [1.08, 1.08, 0.97], "in"), (REL + 0.03, [0.9, 0.88, 1.05], "snap"),
                                               (1.7, [1.02, 1.02, 1]), (SL, [1, 1, 1])]))}
    fins(slam, SL, env([(0, 0), (0.5, 14), (1.15, 18), (REL, -28, "snap"), (1.8, -10), (SL, 0)]))
    for side in ("left", "right"):
        slam[f"pupil_{side}"] = {"scale": track(SL, venv([(0, [1, 1, 1]), (0.5, [1, 1.4, 1.4]), (REL, [1, 1.5, 1.5]), (1.6, [1, 0.8, 0.8]), (SL, [1, 1, 1])]))}
        slam[f"eyelid_upper_{side}"] = {"position": track(SL, venv([(0, [0, 0, 0]), (REL, [0, 0.4, 0]), (REL + 0.05, [0, -1.6, 0], "snap"), (1.8, [0, 0, 0]), (SL, [0, 0, 0])]))}
    clips_out["slam"] = clip(SL, slam)

    # ------------------------------------------------------------------ sweep: wind the whole crown to its
    # left (+X), hold, then lash it across to the right (-X) at 1.3 s, the tentacles trailing 2-3 frames.
    WL = 2.2
    sweep: dict = {}

    def sweep_arm(t, i, k, n):
        whip = (3 + 2.5 * k) * damped(t - (REL + 0.08 + 0.04 * k), 1.8, 3.2)
        return vadd(venv([(0, [0, 0, 0]), (0.55 + 0.03 * k, vadd([0, -26 if k == 0 else -8, 0], flare(i, 6 if k == 0 else 2)), "out"),
                          (1.15 + 0.03 * k, vadd([0, -32 if k == 0 else -10, 0], flare(i, 8 if k == 0 else 3)), "in"),
                          (REL + 0.04 * k, vadd([0, 40 if k == 0 else 12, 0], flare(i, 4 if k == 0 else 1)), "snap"),
                          (1.8, [0, 8 if k == 0 else 2, 0]), (WL, [0, 0, 0])])(t), [0, whip, 0])

    per_arm(sweep, WL, sweep_arm)

    def sweep_tentacle(t, s, k, n):
        whip = (5 + 4 * k) * damped(t - (REL + 0.1 + 0.05 * k), 1.6, 3.0)
        return vadd(venv([(0, [0, 0, 0]), (0.55 + 0.04 * k, [-6, -30 if k == 0 else -10, 0], "out"),
                          (1.15 + 0.04 * k, [-8, -38 if k == 0 else -14, 0], "in"),
                          (REL + 0.03 + 0.05 * k, [4, 46 if k == 0 else 16, 0], "snap"),
                          (1.85, [0, 10 if k == 0 else 3, 0]), (WL, [0, 0, 0])])(t), [0, whip, 0])

    per_tentacle(sweep, WL, sweep_tentacle)
    sweep["body"] = {"rotation": track(WL, venv([(0, [0, 0, 0]), (0.55, [0, -14, 4], "out"), (1.15, [-3, -18, 6], "in"),
                                                 (REL + 0.05, [2, 22, -6], "snap"), (1.8, [0, 5, -1]), (WL, [0, 0, 0])]))}
    sweep["root"] = {"position": track(WL, venv([(0, [0, 0, 0]), (1.15, [1.5, 0, 1], "in"), (REL + 0.05, [-2, 0, -1.5], "snap"), (WL, [0, 0, 0])]))}
    sweep["mantle"] = {"scale": track(WL, venv([(0, [1, 1, 1]), (1.15, [1.05, 1.05, 0.98]), (REL + 0.04, [0.92, 0.92, 1.03], "snap"), (WL, [1, 1, 1])]))}
    fins(sweep, WL, env([(0, 0), (0.55, 10), (1.15, 14), (REL, -24, "snap"), (1.8, -6), (WL, 0)]))
    clips_out["sweep"] = clip(WL, sweep)

    # ------------------------------------------------------------------ vortex: counter-wind, then the whole
    # squid spins three times (accelerating, easing out), the arms flared like a pinwheel and trailing.
    VL = 5.0
    churn_on = env([(0, 0), (1.1, 0), (1.6, 1, "in"), (4.3, 1), (VL, 0)])
    spin = lambda t: env([(0, 0), (1.1, -30, "out"), (1.6, 0), (VL, 0)])(t) + churn_on(t) * 28 * math.sin(2 * math.pi * 1.3 * (t - 1.3))
    spin_rate = lambda t: churn_on(t) * (0.6 + 0.4 * math.cos(2 * math.pi * 1.3 * (t - 1.3)))
    # the whirl is carried by a wave that runs round the arm crown (a pinwheel), the body churns and rolls
    vortex: dict = {"root": {"rotation": track(VL, lambda t: [0, spin(t), churn_on(t) * 6 * math.sin(2 * math.pi * 0.9 * (t - 1.3))])}}

    def vortex_arm(t, i, k, n):
        open_ = env([(0, 0), (1.1, 1.0, "out"), (REL, 1.0), (4.4, 1.0), (VL, 0)])(t)
        drag = max(0.0, min(1.2, spin_rate(t)))
        wob = math.sin(2 * math.pi * (t * 1.6 - i / ARMS + 0.12 * k)) * (1 + 1.5 * churn_on(t))
        return vadd(flare(i, open_ * (16 if k == 0 else 5) + 3 * k * wob * open_), tangent(i, -drag * (4 + 6 * k)))

    per_arm(vortex, VL, vortex_arm)
    per_tentacle(vortex, VL, lambda t, s, k, n: vadd(
        [env([(0, 0), (1.1, -10), (4.4, -10), (VL, 0)])(t), s * env([(0, 0), (1.1, 22), (4.4, 22), (VL, 0)])(t) if k == 0 else 0, 0],
        [0, -s * max(0.0, min(1.2, spin_rate(t))) * (6 + 6 * k), 0]))
    vortex["mantle"] = {"scale": track(VL, lambda t: [1 + 0.05 * math.sin(2 * math.pi * t * 1.5) * env([(0, 0), (REL, 1), (4.4, 1), (VL, 0)])(t),
                                                      1 + 0.05 * math.sin(2 * math.pi * t * 1.5) * env([(0, 0), (REL, 1), (4.4, 1), (VL, 0)])(t), 1])}
    vortex["siphon"] = {"rotation": track(VL, venv([(0, [0, 0, 0]), (1.1, [-30, 0, 0]), (4.4, [-30, 0, 0]), (VL, [0, 0, 0])]))}
    fins(vortex, VL, lambda t: env([(0, 0), (REL, 1), (4.4, 1), (VL, 0)])(t) * 20 * math.sin(2 * math.pi * t * 2.5))
    clips_out["vortex"] = clip(VL, vortex)

    # ------------------------------------------------------------------ abyss: three ink pumps (the middle one
    # at 1.3 s is the big plume), the arms bundle, the eyes squint, the body is kicked back with each jet.
    AL = 2.6
    pumps = (0.85, REL, 1.75)
    pump = env([(0, 0), (0.7, 1), (0.85, -0.6, "snap"), (1.15, 1.2, "in"), (REL, -1.0, "snap"), (1.6, 0.8), (1.75, -0.6, "snap"), (2.2, 0), (AL, 0)])
    abyss: dict = {"mantle": {"scale": track(AL, lambda t: [1 + 0.15 * pump(t), 1 + 0.15 * pump(t), 1 - 0.05 * pump(t)])},
                   "siphon": {"rotation": track(AL, venv([(0, [0, 0, 0]), (0.6, [-34, 0, 0]), (2.0, [-34, 0, 0]), (AL, [0, 0, 0])]))},
                   "root": {"position": track(AL, venv([(0, [0, 0, 0]), (0.85, [0, 0.3, 1.5], "snap"), (1.15, [0, 0.2, 1]),
                                                       (REL, [0, 0.6, 4], "snap"), (1.75, [0, 0.8, 5.5], "snap"), (AL, [0, 0, 0])]))}}

    def abyss_arm(t, i, k, n):
        kick = sum((2 + 2 * k) * damped(t - (p + 0.06 + 0.03 * k), 1.6, 3.5) for p in pumps)
        return vadd(venv([(0, [0, 0, 0]), (0.6, flare(i, -6 if k == 0 else -1)), (2.1, flare(i, -6 if k == 0 else -1)), (AL, [0, 0, 0])])(t),
                    flare(i, kick))

    per_arm(abyss, AL, abyss_arm)
    per_tentacle(abyss, AL, lambda t, s, k, n: [sum((3 + 3 * k) * damped(t - (p + 0.08 + 0.04 * k), 1.4, 3.0) for p in pumps), s * -2, 0])
    fins(abyss, AL, env([(0, 0), (0.85, -18, "snap"), (1.15, 8), (REL, -30, "snap"), (1.75, -20, "snap"), (2.2, 0), (AL, 0)]))
    for side in ("left", "right"):
        abyss[f"eyelid_upper_{side}"] = {"position": track(AL, venv([(0, [0, 0, 0]), (0.8, [0, -1.4, 0], "snap"), (2.1, [0, -1.4, 0]), (AL, [0, 0, 0])]))}
        abyss[f"eyelid_lower_{side}"] = {"position": track(AL, venv([(0, [0, 0, 0]), (0.8, [0, 1.2, 0], "snap"), (2.1, [0, 1.2, 0]), (AL, [0, 0, 0])]))}
    clips_out["abyss"] = clip(AL, abyss)

    # ------------------------------------------------------------------ breach: the crown tilts up and the
    # arms close into a spear (crouch), the jet fires at 1.0 s and the squid rockets up, the arms flare
    # open at the top to seize, then it settles.
    BR, BL = 1.0, 2.0
    breach: dict = {"body": {"rotation": track(BL, venv([(0, [0, 0, 0]), (0.85, [-42, 0, 0], "io"), (BR, [-48, 0, 0]),
                                                         (1.45, [-40, 0, 0]), (BL, [0, 0, 0])]))},
                    "root": {"position": track(BL, venv([(0, [0, 0, 0]), (0.85, [0, -1.5, 0.5], "io"), (BR + 0.05, [0, 3.5, -1], "snap"),
                                                         (1.5, [0, 2, 0]), (BL, [0, 0, 0])]))},
                    "mantle": {"scale": track(BL, venv([(0, [1, 1, 1]), (0.85, [1.12, 1.12, 0.96], "in"), (BR + 0.03, [0.84, 0.84, 1.07], "snap"),
                                                        (1.5, [0.98, 0.98, 1]), (BL, [1, 1, 1])]))},
                    "siphon": {"rotation": track(BL, venv([(0, [0, 0, 0]), (0.7, [24, 0, 0]), (1.2, [24, 0, 0]), (BL, [0, 0, 0])]))}}

    def breach_arm(t, i, k, n):
        return venv([(0, [0, 0, 0]), (0.8 + 0.02 * k, ur(n, flare(i, -6 if k == 0 else -0.5))),
                     (BR + 0.08 + 0.03 * k, ur(n, flare(i, -5 if k == 0 else 0)), "snap"),
                     (1.4 + 0.04 * k, petal(i, k, 0.9), "out"), (1.65 + 0.03 * k, petal(i, k, 0.75)), (BL, [0, 0, 0])])(t)

    per_arm(breach, BL, breach_arm)
    per_tentacle(breach, BL, lambda t, s, k, n: vadd(venv([(0, [0, 0, 0]), (0.8, ur(n, [0, 0, 0])), (1.45, [-14 if k == 0 else 6, s * 14 if k == 0 else 0, 0], "out"),
                                                           (BL, [0, 0, 0])])(t), [(3 + 3 * k) * damped(t - (BR + 0.1 + 0.04 * k), 1.6, 3.0), 0, 0]))
    fins(breach, BL, env([(0, 0), (0.85, 12), (BR, -32, "snap"), (1.5, -12), (BL, 0)]))
    clips_out["breach"] = clip(BL, breach)

    # ------------------------------------------------------------------ crush: the arms hold the prey to the
    # beak; the body lunges to chew at 0.5 s and 1.0 s, the final crunch at 1.5 s (Java: 30 ticks), then the
    # arms fling the prey away and open.
    CL = 1.9
    crush: dict = {}
    chew = lambda t: sum(damped(t - c, 3.0, 6.0) * a for c, a in ((0.5, 1), (1.0, 1), (1.5, 2.0)))

    def crush_arm(t, i, k, n):
        return vadd(venv([(0, [0, 0, 0]), (0.15 + 0.02 * k, ur(n, flare(i, -14 if k == 0 else -10)), "snap"), (1.45, ur(n, flare(i, -16 if k == 0 else -12))),
                          (1.6 + 0.03 * k, petal(i, k, 0.6), "snap"), (CL, [0, 0, 0])])(t), flare(i, -2 * chew(t - 0.03 * k)))

    per_arm(crush, CL, crush_arm)
    per_tentacle(crush, CL, lambda t, s, k, n: venv([(0, [0, 0, 0]), (0.18 + 0.02 * k, [(-8, 30, 35, -70)[k], s * (6 if k == 0 else 0), 0], "snap"), (1.45, [(-10, 34, 38, -74)[k], s * (6 if k == 0 else 0), 0]),
                                                     (1.62 + 0.04 * k, [6 + 4 * k, s * 10 if k == 0 else 0, 0], "snap"), (CL, [0, 0, 0])])(t))
    crush["body"] = {"rotation": track(CL, lambda t: [6 * chew(t), 0, 0]),
                     "position": track(CL, lambda t: [0, 0, -1.2 * chew(t)])}
    crush["beak"] = {"scale": track(CL, lambda t: [1 + 0.25 * max(0.0, chew(t + 0.03)), 1 + 0.25 * max(0.0, chew(t + 0.03)), 1 + 0.4 * max(0.0, chew(t + 0.03))])}
    crush["mantle"] = {"scale": track(CL, lambda t: [1 - 0.04 * max(0.0, chew(t)), 1 - 0.04 * max(0.0, chew(t)), 1])}
    for side in ("left", "right"):
        crush[f"pupil_{side}"] = {"scale": track(CL, venv([(0, [1, 1, 1]), (0.15, [1, 0.8, 0.8]), (1.45, [1, 0.75, 0.75]), (1.55, [1, 1.4, 1.4], "snap"), (CL, [1, 1, 1])]))}
    clips_out["crush"] = clip(CL, crush)

    # ------------------------------------------------------------------ roar (phase change, 2.5 s, burst 1.4 s):
    # it rears up, the crown opens wide and trembles harder and harder, the mantle swells; a short squeeze,
    # then the ink burst: everything snaps open, the body shudders and settles.
    RL, RB = 2.5, 1.4
    roar: dict = {}
    quake = lambda t: (math.sin(2 * math.pi * 11 * t) * env([(0, 0), (0.4, 0.3), (1.25, 1.0), (RB, 0.2), (RL, 0)])(t)
                       + 3 * damped(t - RB, 5.0, 4.0))

    def roar_arm(t, i, k, n):
        return vadd(venv([(0, [0, 0, 0]), (0.9 + 0.03 * k, vadd([-14 if k == 0 else -4, 0, 0], petal(i, k, 1.1)), "out"),
                          (1.3, petal(i, k, 0.95), "in"), (RB + 0.03 * k, petal(i, k, 1.35), "snap"),
                          (2.0, petal(i, k, 0.4)), (RL, [0, 0, 0])])(t), flare(i, 1.5 * (1 + 0.4 * k) * quake(t - 0.02 * k)))

    per_arm(roar, RL, roar_arm)
    per_tentacle(roar, RL, lambda t, s, k, n: vadd(venv([(0, [0, 0, 0]), (0.9 + 0.04 * k, [-45 if k == 0 else -10, s * 26 if k == 0 else s * 4, 0], "out"),
                                                         (RB + 0.04 * k, [-55 if k == 0 else -14, s * 34 if k == 0 else s * 6, 0], "snap"),
                                                         (2.05, [-10 if k == 0 else 0, s * 6 if k == 0 else 0, 0]), (RL, [0, 0, 0])])(t),
                                                   [1.5 * quake(t - 0.03 * k), 0, 0]))
    roar["body"] = {"rotation": track(RL, lambda t: vadd(venv([(0, [0, 0, 0]), (0.9, [-26, 0, 0], "out"), (1.3, [-22, 0, 0]),
                                                               (RB + 0.04, [-34, 0, 0], "snap"), (2.0, [-8, 0, 0]), (RL, [0, 0, 0])])(t),
                                                         [0.8 * quake(t), 0, 0.8 * quake(t + 0.04)]))}
    roar["root"] = {"position": track(RL, venv([(0, [0, 0, 0]), (0.9, [0, 2.5, 1], "out"), (RB + 0.04, [0, 3.5, 2.5], "snap"), (RL, [0, 0, 0])]))}
    roar["mantle"] = {"scale": track(RL, venv([(0, [1, 1, 1]), (0.9, [1.14, 1.14, 0.97], "out"), (1.3, [1.2, 1.2, 0.95], "in"),
                                               (RB + 0.03, [0.82, 0.82, 1.08], "snap"), (2.0, [1.02, 1.02, 1]), (RL, [1, 1, 1])]))}
    roar["siphon"] = {"rotation": track(RL, venv([(0, [0, 0, 0]), (1.2, [-36, 0, 0]), (1.8, [-36, 0, 0]), (RL, [0, 0, 0])]))}
    roar["beak"] = {"scale": track(RL, venv([(0, [1, 1, 1]), (0.9, [1.3, 1.3, 1.5], "out"), (RB, [1.45, 1.45, 1.7]), (2.0, [1, 1, 1]), (RL, [1, 1, 1])]))}
    fins(roar, RL, lambda t: env([(0, 0), (0.9, 22, "out"), (RB, 30), (RB + 0.06, -30, "snap"), (2.0, -6), (RL, 0)])(t) + 4 * quake(t))
    for side in ("left", "right"):
        roar[f"pupil_{side}"] = {"scale": track(RL, venv([(0, [1, 1, 1]), (0.9, [1, 1.55, 1.55]), (RB, [1, 1.6, 1.6]), (2.1, [1, 1, 1]), (RL, [1, 1, 1])]))}
        roar[f"eyelid_upper_{side}"] = {"position": track(RL, venv([(0, [0, 0, 0]), (0.9, [0, 0.7, 0]), (RB, [0, 0.7, 0]), (RB + 0.06, [0, -1.8, 0], "snap"), (2.1, [0, 0, 0]), (RL, [0, 0, 0])]))}
    clips_out["roar"] = clip(RL, roar)

    # ------------------------------------------------------------------ flop: stranded on land (loop). The body
    # rolls and heaves, the arms drag limp on the ground with a delayed slap.
    FL = 1.2
    heave = lambda t: math.sin(2 * math.pi * t / FL)
    flop: dict = {"root": {"rotation": loop_track(FL, lambda t: [0, 0, 10 * heave(t)]),
                           "position": loop_track(FL, lambda t: [0, 10 - 10 * math.cos(math.radians(10 * heave(t))) + 0.6 * abs(heave(t)), 0])},
                  "mantle": {"scale": loop_track(FL, lambda t: [1 + 0.06 * heave(2 * t), 1 - 0.05 * heave(2 * t), 1])}}
    per_arm(flop, FL, lambda t, i, k, n: vadd(flare(i, 3 if k == 0 else 2), [12 + 4 * k + (6 if k == 3 else 0) + 6 * (1 + 0.5 * k) * math.sin(2 * math.pi * (t / FL - 0.1 * k)), 0, 0],
                                             tangent(i, 4 * (1 + 0.5 * k) * math.sin(2 * math.pi * (t / FL + 0.25 - 0.1 * k)))), loop=True)
    per_tentacle(flop, FL, lambda t, s, k, n: [10 + 4 * k + 8 * math.sin(2 * math.pi * (t / FL - 0.12 * k)), s * 6, 0], loop=True)
    fins(flop, FL, lambda t: -14 + 10 * math.sin(2 * math.pi * (2 * t / FL)), loop=True)
    for side in ("left", "right"):
        flop[f"eyelid_upper_{side}"] = {"position": loop_track(FL, lambda t: [0, -1.2, 0])}
    clips_out["flop"] = clip(FL, flop, loop=True)

    # ------------------------------------------------------------------ glow squid: lure (lift the glowing arm
    # tips into a raised fan by 1.3 s, then a slow hypnotic sway for the 3.5 s lure) and mines (the arms flick
    # open one after another at 1.3 s, seeding the light orbs, with a mantle pulse).
    LL = 5.0
    lure_on = env([(0, 0), (1.2, 1, "out"), (4.6, 1), (LL, 0)])
    lure: dict = {}
    per_arm(lure, LL, lambda t, i, k, n: vadd(
        [lure_on(t) * (-26 if k == 0 else -4), 0, 0], flare(i, lure_on(t) * (10 if k == 0 else -2)),
        tangent(i, lure_on(t) * (3 + 3 * k) * math.sin(2 * math.pi * (t / 1.25 + i / ARMS - 0.1 * k))),
        flare(i, lure_on(t) * 2 * k * math.sin(2 * math.pi * (t / 1.25 + 0.25 + i / ARMS - 0.1 * k)))))
    per_tentacle(lure, LL, lambda t, s, k, n: [lure_on(t) * ((-40 if k == 0 else -10) + 6 * math.sin(2 * math.pi * (t / 1.6 - 0.15 * k))),
                                               s * lure_on(t) * (18 if k == 0 else 4 * math.sin(2 * math.pi * (t / 1.6 + 0.2 - 0.1 * k))), 0])
    lure["body"] = {"rotation": track(LL, lambda t: [lure_on(t) * (-10 + 2 * math.sin(2 * math.pi * t / 2.5)), 0, lure_on(t) * 3 * math.sin(2 * math.pi * t / 2.5)])}
    lure["root"] = {"position": track(LL, lambda t: [0, lure_on(t) * (1.5 + 0.6 * math.sin(2 * math.pi * t / 2.5)), 0])}
    fins(lure, LL, lambda t: lure_on(t) * 10 * math.sin(2 * math.pi * t / 1.25))
    for side in ("left", "right"):
        lure[f"pupil_{side}"] = {"scale": track(LL, lambda t: [1, 1 + 0.4 * lure_on(t), 1 + 0.4 * lure_on(t)])}
    clips_out["lure"] = clip(LL, lure)

    ML = 2.2
    mines: dict = {"mantle": {"scale": track(ML, venv([(0, [1, 1, 1]), (1.15, [1.12, 1.12, 0.97], "in"), (REL + 0.03, [0.86, 0.86, 1.05], "snap"),
                                                       (1.8, [1.01, 1.01, 1]), (ML, [1, 1, 1])]))},
                   "body": {"rotation": track(ML, venv([(0, [0, 0, 0]), (1.15, [-6, 0, 0]), (REL + 0.05, [4, 0, 0], "snap"), (ML, [0, 0, 0])]))}}

    def mines_arm(t, i, k, n):
        at = REL + 0.045 * i + 0.025 * k
        return vadd(venv([(0, [0, 0, 0]), (1.15, flare(i, -8 if k == 0 else -2), "in"), (at, flare(i, 20 if k == 0 else 8), "snap"),
                          (1.9, flare(i, 4 if k == 0 else 1)), (ML, [0, 0, 0])])(t), flare(i, (2 + 2 * k) * damped(t - at - 0.05, 2.0, 3.5)))

    per_arm(mines, ML, mines_arm)
    per_tentacle(mines, ML, lambda t, s, k, n: vadd(venv([(0, [0, 0, 0]), (1.15, [-6, s * -4, 0]), (REL + 0.4 + 0.03 * k, [4, s * 14 if k == 0 else s * 3, 0], "snap"),
                                                          (ML, [0, 0, 0])])(t), [(2 + 2 * k) * damped(t - REL - 0.45, 1.8, 5.0), 0, 0]))
    fins(mines, ML, env([(0, 0), (1.15, 10), (REL, -22, "snap"), (1.8, -6), (ML, 0)]))
    clips_out["mines"] = clip(ML, mines)
    for name, c in clips_out.items():
        if c.get("loop"):
            continue
        for bone, chans in c["bones"].items():
            for ch, keys in chans.items():
                ts = sorted(keys, key=float)
                first, last = keys[ts[0]], keys[ts[-1]]
                residual = max(abs(a - b) for a, b in zip(first, last))
                assert residual < 2.0, (name, bone, ch, first, last)
                keys[ts[-1]] = list(first)
    return clips_out


GLOW_ONLY_CLIPS = ("lure", "mines")

SPEC = {
    "name": "Giant Squid", "name_de": "Riesenkalmar", "faction": "Living", "boss": True, "density": 2,
    "summary": "Abyssischer Riesenkalmar der Walruinen, rund zehn Blöcke lang. Bosskampf in drei Phasen (Lauern, Jagd, "
               "Raserei): kreist um die Beute, taucht in die Tiefe ab und schiesst wieder hervor, brüllt bei jedem "
               "Phasenwechsel eine Tintenschockwelle und entfesselt unter 12 % Leben einen Mahlstrom.",
    "abilities": ["Boss-Bewegung: kreist, taucht ab, greift aus der Tiefe an, flieht gestrandet ins Wasser zurück",
                  "Drei Phasen mit Brüllen, Tintenschockwelle und neuer Bossleiste; Raserei mit schnelleren Angriffen und Kombos",
                  "Fangschuss: Fangtentakel packen; ab Phase 2 Schnabelbiss (Befreiung durch Schaden)",
                  "Tentakelschlag von oben auf einen markierten Ring",
                  "Tentakelfeger: wischt alles im Halbkreis vor sich weg",
                  "Strudel: zieht Schwimmende in einen Wirbel, im Zentrum mahlt der Schnabel",
                  "Tintenabgrund: Dunkelfeld, aus dem der Kalmar zurammt",
                  "Durchbruch: schiesst unter Beute an der Oberfläche empor",
                  "Mahlstrom (Verzweiflung unter 12 %): Riesenstrudel mit Schlägen, danach erschöpft",
                  "Tintenstoss, Strömungssog und Rammstoss"],
    "sounds": [], "triggers": ["slam", "sweep", "vortex", "abyss", "breach", "grab", "crush", "roar", "ink"],
    "bones": bones, "clips": lambda: {k: v for k, v in clips().items() if k not in GLOW_ONLY_CLIPS},
    "scale": 1.6, "bounds": (12, 5),
    "materials": squid_materials("giant_squid"),
    # Leuchtender Riesenkalmar: 25 % of giant squids spawn as this bioluminescent variant
    "texture_variants": {"_glow": squid_materials("giant_squid_glow")},
}


def common_clips() -> dict:
    return clips(common=True)
