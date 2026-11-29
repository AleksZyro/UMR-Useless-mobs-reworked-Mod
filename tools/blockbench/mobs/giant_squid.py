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
    tentacles; grab and attack then only open and close the arm crown)."""
    def ur(bone, vec):
        return unrest(bone, vec, common)

    def fins(period: float, amp: float) -> dict:
        return {"fin_left": {"rotation": cycle(period, 12, lambda ph: [0, 0, -amp * wave(ph)])},
                "fin_right": {"rotation": cycle(period, 12, lambda ph: [0, 0, amp * wave(ph)])}}

    def tentacles(period: float, amp: float, trail: float = 0.0, cancel_rest: bool = False) -> dict:
        out = {}
        if common:
            return out
        for side, s in (("left", 1), ("right", -1)):
            for k, suffix in enumerate(("", "_b", "_c", "_club")):
                name = f"tentacle_{side}{suffix}"
                def fn(ph, k=k, s=s, name=name):
                    v = [trail + amp * (1 + 0.4 * k) * wave(ph, 0.15 * k), s * amp * 0.5 * wave(ph, 0.2 + 0.15 * k), 0]
                    return ur(name, v) if cancel_rest else v
                out[name] = {"rotation": cycle(period, 12, fn)}
        return out

    # idle: hovering, fins rippling, arms slowly curling, eyes "breathe" with the mantle
    idle = {}
    for i in range(ARMS):
        idle.update(arm_chain(i, base=0, wave_amp=4, period=5.0, phase=0, curl=2, common=common))  # the rest pose already fans the crown
    idle.update(fins(2.5, 12))
    idle.update(tentacles(5.0, 4))
    idle["mantle"] = {"scale": cycle(5.0, 12, lambda ph: [1 + 0.025 * wave(ph), 1 + 0.03 * wave(ph), 1])}
    idle["root"] = {"position": cycle(5.0, 12, lambda ph: [0, 0.8 * wave(ph), 0])}
    idle["siphon"] = {"rotation": cycle(5.0, 12, lambda ph: [4 * wave(ph, 0.5), 0, 0])}
    for side in ("left", "right"):  # slow deep-sea blink and a breathing pupil
        idle[f"eyelid_upper_{side}"] = {"position": kf({0: [0, 0, 0], 3.6: [0, 0, 0], 3.75: [0, -2.6, 0], 3.95: [0, 0, 0], 5.0: [0, 0, 0]})}
        idle[f"eyelid_lower_{side}"] = {"position": kf({0: [0, 0, 0], 3.6: [0, 0, 0], 3.75: [0, 2.4, 0], 3.95: [0, 0, 0], 5.0: [0, 0, 0]})}
        idle[f"pupil_{side}"] = {"scale": cycle(5.0, 12, lambda ph: [1, 0.92 + 0.08 * wave(ph), 0.92 + 0.08 * wave(ph)])}

    # swim: arms bundled into a streamline, strong fin beat, mantle jet pulses
    swim = {}
    for i in range(ARMS):
        swim.update(arm_chain(i, base=-8, wave_amp=3, period=1.4, phase=0.1, curl=-1, cancel_rest=True, common=common))
    swim.update(fins(0.7, 30))
    swim.update(tentacles(1.4, 3, trail=0, cancel_rest=True))
    swim["mantle"] = {"scale": cycle(1.4, 12, lambda ph: [1 - 0.08 * max(0, wave(ph)), 1 - 0.08 * max(0, wave(ph)), 1 + 0.05 * max(0, wave(ph))])}
    swim["body"] = {"rotation": cycle(1.4, 12, lambda ph: [2 * wave(ph, 0.25), 0, 0]),
                    "position": cycle(1.4, 12, lambda ph: [0, 0, -0.8 * max(0, wave(ph, 0.1))])}

    # attack / grab: flower open -> tentacles shoot out -> clubs snap -> arms close over prey
    def strike(length: float, hold: float) -> dict:
        t_open, t_shoot, t_snap, t_close = 0.3, 0.5, 0.62, 0.62 + hold
        out = {}
        for i in range(ARMS):
            for k, (suffix, _, _) in enumerate(SEGMENTS):
                arm = f"arm_{i}{suffix}"  # the closing crown grips exactly as on the straight skeleton
                out[arm] = {"rotation": kf({
                    0: [0, 0, 0], t_open: flare(i, 38 if k == 0 else 6), t_shoot: flare(i, 42 if k == 0 else 4),
                    t_snap: ur(arm, flare(i, 20 if k == 0 else -8)),
                    t_close: ur(arm, flare(i, -18 if k == 0 else -14)), length: [0, 0, 0]})}
        for side, s in (() if common else (("left", 1), ("right", -1))):
            out[f"tentacle_{side}"] = {"rotation": kf({0: [0, 0, 0], t_open: [-6, s * -4, 0], t_shoot: ur(f"tentacle_{side}", [0, s * 3, 0]),
                                                       length: [0, 0, 0]}),
                                       "scale": kf({0: [1, 1, 1], t_open: [1, 1, 0.9], t_shoot: [1, 1, 1.35], t_snap: [1, 1, 1.3],
                                                    t_close: [1, 1, 0.85], length: [1, 1, 1]})}
            out[f"tentacle_{side}_b"] = {"scale": kf({0: [1, 1, 1], t_open: [1, 1, 0.9], t_shoot: [1, 1, 1.25], t_snap: [1, 1, 1.2],
                                                      t_close: [1, 1, 0.8], length: [1, 1, 1]})}
            # the club is a child of both stretched stalk segments: undo their stretch so the club keeps its shape
            out[f"tentacle_{side}_club"] = {"rotation": kf({0: [0, 0, 0], t_open: [20, 0, 0], t_shoot: [25, 0, 0], t_snap: [-55, 0, 0],
                                                           t_close: [-70, 0, 0], length: [0, 0, 0]}),
                                            "scale": kf({0: [1, 1, 1], t_open: [1, 1, 1.23], t_shoot: [1, 1, 0.59], t_snap: [1, 1, 0.64],
                                                         t_close: [1, 1, 1.47], length: [1, 1, 1]})}
        out["body"] = {"position": kf({0: [0, 0, 0], t_open: [0, 0, 2], t_shoot: [0, 0, -3], t_close: [0, 0, -1], length: [0, 0, 0]}),
                       "rotation": kf({0: [0, 0, 0], t_open: [-4, 0, 0], t_shoot: [3, 0, 0], length: [0, 0, 0]})}
        out["beak"] = {"scale": kf({0: [1, 1, 1], t_snap: [1, 1, 1], t_snap + 0.08: [1.3, 1.3, 1.6], t_snap + 0.16: [1, 1, 1], length: [1, 1, 1]})}
        out["mantle"] = {"scale": kf({0: [1, 1, 1], t_open: [1.05, 1.05, 1], t_shoot: [0.94, 0.94, 1.03], length: [1, 1, 1]})}
        for side in ("left", "right"):  # the pupil blows wide as it locks on, narrows as it bites
            out[f"pupil_{side}"] = {"scale": kf({0: [1, 1, 1], t_open: [1, 1.35, 1.35], t_shoot: [1, 1.45, 1.45],
                                                  t_close: [1, 0.75, 0.75], length: [1, 1, 1]})}
            out[f"eyelid_upper_{side}"] = {"position": kf({0: [0, 0, 0], t_open: [0, 0.6, 0], t_close: [0, -1.2, 0], length: [0, 0, 0]})}
        return out

    ink = {"mantle": {"scale": kf({0: [1, 1, 1], 0.25: [1.12, 1.12, 0.96], 0.4: [0.8, 0.8, 1.06], 0.8: [1, 1, 1]})},
           "mantle_2": {"scale": kf({0: [1, 1, 1], 0.3: [1.08, 1.08, 0.97], 0.45: [0.85, 0.85, 1.05], 0.8: [1, 1, 1]})},
           "siphon": {"rotation": kf({0: [0, 0, 0], 0.25: [-35, 0, 0], 0.5: [-35, 0, 0], 0.8: [0, 0, 0]})},
           "root": {"position": kf({0: [0, 0, 0], 0.4: [0, 0, 0], 0.55: [0, 0, 6], 0.8: [0, 0, 7], 1.0: [0, 0, 0]})}}
    for i in range(ARMS):
        ink[f"arm_{i}"] = {"rotation": kf({0: [0, 0, 0], 0.35: ur(f"arm_{i}", flare(i, -14)),
                                           0.8: ur(f"arm_{i}", flare(i, -10)), 1.0: [0, 0, 0]})}
    ink.update(fins(0.5, 25))
    for side in ("left", "right"):  # squint while jetting away
        ink[f"eyelid_upper_{side}"] = {"position": kf({0: [0, 0, 0], 0.3: [0, -1.8, 0], 0.8: [0, -1.5, 0], 1.0: [0, 0, 0]})}
        ink[f"eyelid_lower_{side}"] = {"position": kf({0: [0, 0, 0], 0.3: [0, 1.6, 0], 0.8: [0, 1.4, 0], 1.0: [0, 0, 0]})}

    hurt = {"mantle": {"scale": kf({0: [1, 1, 1], 0.1: [0.9, 0.9, 1.04], 0.4: [1, 1, 1]})},
            "body": {"rotation": kf({0: [0, 0, 0], 0.1: [6, 8, 0], 0.25: [-3, -4, 0], 0.4: [0, 0, 0]})}}
    for i in range(ARMS):
        hurt[f"arm_{i}"] = {"rotation": kf({0: [0, 0, 0], 0.1: flare(i, 18), 0.4: [0, 0, 0]})}

    death = {"root": {"rotation": kf({0: [0, 0, 0], 0.8: [0, 0, 120], 1.4: [0, 0, 180], 2.0: [0, 0, 180]}),
                      "position": kf({0: [0, 0, 0], 0.8: [0, 10, 0], 1.4: [0, 16, 0], 2.0: [0, 15, 0]})},
             "fin_left": {"rotation": kf({0: [0, 0, 0], 1.4: [0, 0, 25], 2.0: [0, 0, 25]})},
             "fin_right": {"rotation": kf({0: [0, 0, 0], 1.4: [0, 0, -25], 2.0: [0, 0, -25]})}}
    for i in range(ARMS):
        death[f"arm_{i}"] = {"rotation": kf({0: [0, 0, 0], 1.4: flare(i, 14), 2.0: flare(i, 16)})}
    for side in ("left", "right"):  # the eye clouds over
        death[f"pupil_{side}"] = {"scale": kf({0: [1, 1, 1], 1.4: [1, 1.5, 1.5], 2.0: [1, 1.5, 1.5]})}
        death[f"glint_{side}"] = {"scale": kf({0: [1, 1, 1], 1.0: [1, 1, 1], 1.4: [0.01, 0.01, 0.01], 2.0: [0.01, 0.01, 0.01]})}

    return {"idle": clip(5.0, idle, loop=True), "walk": clip(1.4, swim, loop=True),
            "attack": clip(1.2, strike(1.2, 0.3)), "grab": clip(1.9, strike(1.9, 0.9)),
            "ink": clip(1.0, ink), "hurt": clip(0.4, hurt), "death": clip(2.0, death, loop="hold_on_last_frame")}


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
