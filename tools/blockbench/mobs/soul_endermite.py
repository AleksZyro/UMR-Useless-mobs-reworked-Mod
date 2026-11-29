"""Soul Endermite (vanilla-plus pass, 29.11.2026).

Owner rule (VANILLA_PLUS): it must read as the vanilla endermite at a glance. Model: the exact
vanilla EndermiteModel - four segments in a row, head 4x3x2, body 6x4x5, abdomen 3x3x1, tail
1x2x1 with the vanilla spacing - raised by 1 px. The only addition: four short legs per side
(1x1x2, one cube each) under the body segment, angled down to the ground (the vanilla endermite
itself has no legs).
Texture: 1 texel per model pixel, sampled from the vanilla endermite.png and recoloured into a
dark violet-black ramp (same pixel layout and tone pattern as Mojang's texture), plus crimson
accents: two glowing crimson eyes, a few glowing crimson soul spots in fixed, symmetric places on
the back and a crimson rear rim on each segment. Legs painted by hand in the same ramp.
Motion: the vanilla segment wiggle (EndermiteModel.setupAnim: per-segment yaw and side shift with
a phase offset of 0.15 pi per segment), slow in idle and at vanilla speed in move, with the legs
stepping in alternating pairs. Bite: rear up and lunge. Death: frantic wiggle, roll onto the side
(the vanilla death flop; the renderer's own flop is off), legs curl.
Faces -Z, model left = +X, ground y = 0. Hitbox 0.40 x 0.30 like vanilla.
Clip contract (SoulEndermite.java): idle, move, attack, hurt, death.
"""
from __future__ import annotations

import math

from surface import VanillaModel, VanillaPart, hexc, surface_material
from umr_mob import Bone, box, clip, cycle, kf, mirror, to_geo_hd, wave

LIFT = 1  # the segments stand 1 px above the ground on their legs

# vanilla EndermiteModel: (w, h, d) and texOffs per segment, pivot z from the vanilla loop
SIZES = ((4, 3, 2), (6, 4, 5), (3, 3, 1), (1, 2, 1))
TEXS = ((0, 0), (0, 5), (0, 14), (0, 18))
SEGMENTS = ("head", "body", "abdomen", "tail")


def _seg_z() -> list[float]:
    z, out = -3.5, []
    for i in range(4):
        out.append(z)
        if i < 3:
            z += (SIZES[i][2] + SIZES[i + 1][2]) * 0.5
    return out


SEG_Z = _seg_z()  # -3.5, 0, 3, 4
LEG_Z = (-1.875, -0.625, 0.625, 1.875)
LEG_YAW = (24.0, 8.0, -8.0, -24.0)  # front pairs reach forward, rear pairs back
LEG_DROP = 45.0                      # positive Z lowers a +X limb

# ---------------------------------------------------------------- palette: violet-black chitin
VOID = "#07040a"
RAMP = ["#0e0814", "#1a0f25", "#271735", "#352046", "#462b5c"]  # dark -> light chitin
RIM_DK, RIM = "#5a0a1c", "#9c1430"
SOUL = "#e8203c"


def bones() -> list[Bone]:
    b = [Bone("root", None, (0, 0, 0))]
    for name, (w, h, d), z in zip(SEGMENTS, SIZES, SEG_Z):
        b.append(Bone(name, "root", (0, LIFT, z), cubes=[box(-w / 2, LIFT, z - d / 2, w, h, d)]))
    left = []
    for i, (z, yaw) in enumerate(zip(LEG_Z, LEG_YAW)):
        left.append(Bone(f"leg_{i}_left", "body", (3, LIFT + 1, z), rotation=(0, yaw, LEG_DROP),
                         cubes=[box(3, LIFT + 0.5, z - 0.5, 2, 1, 1)]))
    return b + left + mirror(left)


def _post_geo(geo: dict) -> None:
    """Per-face UVs at 1 texel per model pixel everywhere (also the face)."""
    desc = geo["minecraft:geometry"][0]["description"]
    hd = to_geo_hd(bones(), desc["identifier"], density=1,
                   bounds=(desc["visible_bounds_width"], desc["visible_bounds_height"]), sizes=(64, 128))
    geo.clear()
    geo.update(hd)


# ---------------------------------------------------------------- texture
# the vanilla parts in Minecraft model space, shifted up by LIFT (model y = 24 - geo y)
VANILLA = VanillaModel("endermite.png", [
    VanillaPart(name, uv, (-w / 2, 0, -d / 2, w, h, d), pivot=(0, 24 - h - LIFT, z))
    for name, uv, (w, h, d), z in zip(SEGMENTS, TEXS, SIZES, SEG_Z)])


def _recolour(c) -> tuple:
    """Vanilla endermite pixel -> violet-black ramp by its luminance (keeps Mojang's pattern)."""
    r, g, b, _ = c
    if r > 1.4 * b:  # the vanilla magenta eye pixels: handled by the eye overrides
        return hexc(RAMP[1])
    lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
    k = 0 if lum < 21 else 1 if lum < 30 else 2 if lum < 49 else 3 if lum < 56 else 4
    return hexc(RAMP[k])


def _c(h, glow=False):
    return (hexc(h), True) if glow else hexc(h)


# glowing soul spots on the body's top face: (column from the left x edge, row from the front)
BODY_SPOTS = {(1, 1), (4, 1), (2, 3), (3, 3)}


def _paint(bone, p, n):
    x, y, z = p
    if bone.startswith("leg_"):
        right = "_right" in bone
        lx = (-x if right else x) - 3  # 0 at the socket .. 2 at the foot
        if lx > 1.0:
            return _c(VOID if n[1] <= 0 or abs(n[0]) > 0 else RAMP[1])  # dark claw
        if n[1] > 0:
            return _c(RAMP[3])
        if n[1] < 0:
            return _c(RAMP[0])
        return _c(RAMP[2] if n[2] != 0 else RAMP[1])
    seg = SEGMENTS.index(bone)
    w, h, d = SIZES[seg]
    x0, z0 = -w / 2, SEG_Z[seg] - d / 2
    col, row = int(x - x0), int(LIFT + h - y)
    if bone == "head" and n[2] < 0:  # face: two glowing crimson eyes, dark mouth
        if row == 0 and col in (0, 3):
            return _c(SOUL, True)
        if row == 1 and col in (0, 3):
            return _c(RIM, True)
        if row == 2 and col in (1, 2):
            return _c(VOID)
    if bone == "body" and n[1] > 0 and (col, int(z - z0)) in BODY_SPOTS:
        return _c(SOUL, True)
    if bone == "body" and n[0] != 0 and row == 2 and int(z - z0) == 2:
        return _c(SOUL, True)  # one glowing spiracle per flank
    if n[2] > 0 and row == 0 and bone in ("head", "body", "abdomen"):
        return _c(RIM if bone == "body" else RIM_DK)  # crimson rear rim of the segment plate
    if bone == "tail" and n[2] > 0:
        return _c(RIM, True)  # glowing tail tip
    if n[1] > 0 and int(z - z0) == d - 1 and bone in ("head", "body", "abdomen") and 0 < col < w - 1:
        return _c(RIM_DK)  # the rim continues on the top edge
    s = VANILLA.sample(p, n, only=(bone,))
    if s is None:
        return _c(RAMP[1])
    return _recolour(s)


# ---------------------------------------------------------------- animation
SIDES = (("left", 1), ("right", -1))


def _wiggle(period: float, amp: float, steps: int = 12) -> dict:
    """EndermiteModel.setupAnim: yRot = cos(t + i 0.15 pi) * pi 0.01 * (1 + |i - 2|),
    x = sin(t + i 0.15 pi) * pi 0.1 * |i - 2| (radians / px), scaled by ``amp``."""
    out = {}
    for i, name in enumerate(SEGMENTS):
        k = 1 + abs(i - 2)
        out[name] = {
            "rotation": cycle(period, steps, lambda ph, i=i, k=k: [
                0, amp * math.degrees(math.pi * 0.01 * k) * math.cos(2 * math.pi * (ph + 0.075 * i)), 0]),
            "position": cycle(period, steps, lambda ph, i=i: [
                amp * math.pi * 0.1 * abs(i - 2) * math.sin(2 * math.pi * (ph + 0.075 * i)), 0, 0])}
    return out


def _legs(period: float, sweep: float, lift: float, steps: int = 12) -> dict:
    """Alternating pairs: L0 R1 L2 R3 against R0 L1 R2 L3; a leg swings forward lifted, then
    sweeps back on the ground."""
    out = {}
    for i in range(4):
        for side, s in SIDES:
            off = 0.0 if (i % 2 == 0) == (side == "left") else 0.5
            out[f"leg_{i}_{side}"] = {"rotation": cycle(period, steps, lambda ph, off=off, s=s: [
                0, s * sweep * wave(ph, off + 0.25), -s * lift * max(0.0, wave(ph, off))])}
    return out


def clips() -> dict:
    ip = 1.4
    idle = _wiggle(ip, 0.7, steps=16)
    for side, s, t0 in (("left", 1, 0.2), ("right", -1, 0.65)):  # a front leg twitches now and then
        idle[f"leg_0_{side}"] = {"rotation": kf({0: [0, 0, 0], t0 * ip: [0, 0, 0], (t0 + 0.06) * ip: [0, s * 10, -s * 25],
                                                 (t0 + 0.14) * ip: [0, 0, 0], ip: [0, 0, 0]})}

    mp = 0.36  # vanilla: 0.9 rad per tick = one wiggle every 7 ticks
    move = _wiggle(mp, 1.5)
    move.update(_legs(mp, 18, 28))

    T = (0.0, 0.14, 0.24, 0.45)

    def strike(a, b):
        return kf({T[0]: [0, 0, 0], T[1]: a, T[2]: b, T[3]: [0, 0, 0]})

    attack = {"head": {"rotation": strike([-22, 0, 0], [14, 0, 0]), "position": strike([0, 1.2, 0.4], [0, 0, -1.6])},
              "body": {"rotation": strike([-12, 0, 0], [6, 0, 0]), "position": strike([0, 0.6, 0.4], [0, 0, -1.2])},
              "abdomen": {"rotation": strike([8, 0, 0], [-4, 0, 0])},
              "tail": {"rotation": strike([16, 0, 0], [-6, 0, 0])}}
    for side, s in SIDES:
        attack[f"leg_0_{side}"] = {"rotation": strike([0, s * 10, -s * 40], [0, -s * 6, s * 6])}
        attack[f"leg_3_{side}"] = {"rotation": strike([0, -s * 10, s * 6], [0, 0, 0])}

    hurt = {"root": {"position": kf({0: [0, 0, 0], 0.07: [0, 0.6, 0.8], 0.3: [0, 0, 0]})},
            "head": {"rotation": kf({0: [0, 0, 0], 0.07: [-14, 16, 0], 0.17: [4, -8, 0], 0.3: [0, 0, 0]})},
            "tail": {"rotation": kf({0: [0, 0, 0], 0.07: [10, -20, 0], 0.17: [-4, 8, 0], 0.3: [0, 0, 0]})}}
    for i in range(4):
        for side, s in SIDES:
            hurt[f"leg_{i}_{side}"] = {"rotation": kf({0: [0, 0, 0], 0.06: [0, 0, -s * 20], 0.16: [0, 0, s * 6], 0.3: [0, 0, 0]})}

    # death: frantic vanilla wiggle, then the vanilla death flop onto the side; legs curl in
    death = _wiggle(0.25, 2.5, steps=8)
    for name, ch in death.items():  # wiggle for 0.5 s (two fast cycles), then die down
        rot = {float(t): v for t, v in ch["rotation"].items()}
        pos = {float(t): v for t, v in ch["position"].items()}
        ch["rotation"] = kf({**{t: v for t, v in rot.items()}, **{t + 0.25: v for t, v in rot.items()},
                             0.75: [0, 0, 0], 1.0: [0, 0, 0]})
        ch["position"] = kf({**{t: v for t, v in pos.items()}, **{t + 0.25: v for t, v in pos.items()},
                             0.75: [0, 0, 0], 1.0: [0, 0, 0]})
    death["root"] = {"rotation": kf({0: [0, 0, 0], 0.45: [0, 0, 0], 0.7: [0, 0, 95], 0.8: [0, 0, 88], 1.0: [0, 0, 90]}),
                     "position": kf({0: [0, 0, 0], 0.45: [0, 0, 0], 0.7: [-1.5, 3, 0], 1.0: [-1.5, 3, 0]})}
    for i in range(4):
        for side, s in SIDES:
            flail = 16 if (i + (side == "left")) % 2 else -16
            death[f"leg_{i}_{side}"] = {"rotation": kf({0: [0, 0, 0], 0.12: [0, s * flail, -s * 18], 0.25: [0, -s * flail, s * 8],
                                                        0.38: [0, s * flail, -s * 18], 0.6: [0, 0, s * 25], 1.0: [0, 0, s * 35]})}
    return {"idle": clip(ip, idle, loop=True), "move": clip(mp, move, loop=True), "attack": clip(T[3], attack),
            "hurt": clip(0.3, hurt), "death": {**clip(1.0, death), "loop": False}}  # plays once; removed after 20 ticks


SPEC = {
    "name": "Soul Endermite", "name_de": "Seelen-Endermite", "faction": "Void",
    "summary": "Eine Endermilbe, die Seelen frisst: der vertraute Vier-Segment-Körper in Violettschwarz, glühend karmesinrote Augen und Seelenpunkte, kurze Beinchen und das typische Endermiten-Zappeln.",
    "abilities": ["Schneller Biss", "Glühende Seelenpunkte", "Schwärmt um Leerenkreaturen"],
    "sounds": [], "bones": bones, "clips": clips, "scale": 1.0, "bounds": (1.5, 1),
    "density": 1, "post_geo": _post_geo,
    "materials": [("*", surface_material(_paint))],
    "min_contrast": (40, "violet-black chitin: the vanilla endermite itself is a near-black body (vanilla p5-p95 = 37); the crimson glow carries the accents"),
}
