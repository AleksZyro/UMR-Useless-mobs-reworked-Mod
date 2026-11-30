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
    return out


SPEC = {
    "name": "Giant Squid", "name_de": "Riesenkalmar", "faction": "Living", "boss": True, "density": 2,
    "summary": "Abyssischer Riesenkalmar der Walruinen, rund zehn Blöcke lang: öffnet die Armkrone, schiesst die Hakententakel vor, zieht die Beute zum Schnabel und flieht in einer Tintenwolke.",
    "abilities": ["Fangschuss: Fangtentakel schnellen vor und packen (Ankündigung)", "Armkrone schliesst sich, Schnabelbiss",
                  "Tintenstoss mit Blindheit und Rückstoss-Flucht", "Riesige leuchtende Augen in der Tiefe"],
    "sounds": [], "triggers": ["grab", "ink"],
    "bones": bones, "clips": clips, "scale": 1.6, "bounds": (12, 5),
    "materials": squid_materials("giant_squid"),
    # Leuchtender Riesenkalmar: 25 % of giant squids spawn as this bioluminescent variant
    "texture_variants": {"_glow": squid_materials("giant_squid_glow")},
}


def common_clips() -> dict:
    return clips(common=True)
