"""Helping Allay (vanilla-plus pass, 29.11.2026): a guardian version of the vanilla allay.

Owner rule (VANILLA_PLUS): it must read as the vanilla allay at a glance. Model: the exact vanilla
AllayModel (5x5x5 head on the root, 3x4x2 body with the 3x5x2 translucent dress layer deflated by
0.2, 1x4x2 arms angled out, 0x5x8 wing planes at the vanilla pivots and rest angles), lifted by 3 px
so it floats in the middle of the larger hitbox (0.95 x 0.90). Few additions: a second, smaller
wing plane under each vanilla wing (two wings per side), a thin gold circlet round the head
(an inflated band whose top and bottom are left open) and a violet gem pendant on a gold chain.
Texture: 1 texel per model pixel everywhere, sampled straight from the vanilla allay.png (the
friendly vanilla face and colours) plus hand-painted gold and gem pixels; the hind wings sample
the vanilla wing scaled to their size. Glowmask: eyes and gem bright, the rest of the spirit at a
low level (the vanilla allay renders full-bright).
The ``body`` bone keeps its name: HelpingAllayEntity carries the held item in front of the chest
(HeldItemAnchor.carried("body", 0, 1, -2.8, 0.5)), so its pivot sits 1 px below the body top.
Clips (absolute poses): idle, walk, attack, reveal, shield, heal, bond, teleport, hurt, death.
"""
from __future__ import annotations

from surface import VanillaModel, VanillaPart, hexc
from umr_mob import Bone, box, clip, cycle, kf, mirror, to_geo_hd, wave

LIFT = 3  # geo y = 24 - model y + LIFT

ARM_L = [0, 0, -25]        # vanilla left_arm.zRot = -0.436 rad: arms angle out
WING_L = [25, 45, 0]       # vanilla left_wing at rest: xRot 0.436, yRot pi/4
HIND_L = [12, 68, 0]       # the added hind wing: lower, swept further back


def _r(v):  # right side of a left pose
    return [v[0], -v[1], -v[2]]


def bones() -> list[Bone]:
    core = [
        Bone("root", None, (0, 3.5, 0)),
        Bone("head", "root", (0, 7.5, 0), cubes=[box(-2.5, 7.5, -2.5, 5, 5, 5)]),
        Bone("circlet", "head", (0, 12, 0), cubes=[box(-2.5, 11.5, -2.5, 5, 1, 5, inflate=0.12)]),
        Bone("body", "root", (0, 5.5, 0), cubes=[box(-1.5, 3.5, -1, 3, 4, 2), box(-1.5, 2.5, -1, 3, 5, 2, inflate=-0.2)]),
        Bone("pendant", "body", (0, 5.5, -1), cubes=[box(-0.5, 4.5, -1.8, 1, 1, 1)]),
    ]
    left = [
        Bone("arm_left", "body", (1.75, 7.0, 0), tuple(ARM_L), cubes=[box(1.5, 3.5, -1, 1, 4, 2, inflate=-0.01)]),
        Bone("wing_left", "body", (0.5, 7.5, 0.6), tuple(WING_L), cubes=[box(0.5, 1.5, 0.6, 0, 5, 8)]),
        Bone("wing_left_low", "body", (0.5, 6.5, 0.6), tuple(HIND_L), cubes=[box(0.5, 1.5, 0.6, 0, 4, 6)]),
    ]
    return core + left + mirror(left)


def post_geo(geo: dict) -> None:
    """Per-face UVs at 1 texel per model pixel (the build only makes per-face UVs above density 1)."""
    hd = to_geo_hd(bones(), "geometry.helping_allay", 1, bounds=(1.5, 1.5), sizes=(64, 128))
    geo.clear()
    geo.update(hd)


# ---------------------------------------------------------------------------------------- paint
def _vp(name, uv, bx, pivot, mirror_=False):
    return VanillaPart(name, uv, bx, pivot=(pivot[0], pivot[1] - LIFT, pivot[2]), mirror=mirror_)


VANILLA = VanillaModel("allay.png", [
    _vp("head", (0, 0), (-2.5, -5, -2.5, 5, 5, 5), (0, 19.5, 0)),
    _vp("body", (0, 10), (-1.5, 0, -1, 3, 4, 2), (0, 19.5, 0)),
    _vp("dress", (0, 16), (-1.5, 0, -1, 3, 5, 2), (0, 19.5, 0)),
    _vp("arm_right", (23, 0), (-0.75, -0.5, -1, 1, 4, 2), (-1.75, 20, 0)),
    _vp("arm_left", (23, 6), (-0.25, -0.5, -1, 1, 4, 2), (1.75, 20, 0)),
], tolerance=0.7)

GOLD = ["#8a5a12", "#d39a2a", "#f6cf55", "#fff3a8"]
GEM = ["#3c1670", "#7a34c4", "#b070f0", "#ecd0ff"]
EYE_MIN = 225  # vanilla eye pixels are the near-white ones on the face


def _dim(c, f):
    return int(c[0] * f), int(c[1] * f), int(c[2] * f), c[3]


def _paint(bone, cube, p, n):
    if bone == "circlet":
        if n[1] != 0:
            return None  # open band: the head shows through top and bottom
        u = p[0] if n[2] != 0 else p[2]
        glint = abs(u - (-1.5 if n[2] < 0 else 1.0)) < 0.5
        return hexc(GOLD[3] if glint else GOLD[2])
    if bone == "pendant":
        if n[2] < 0:
            return hexc(GEM[2]), hexc(GEM[2])
        if n[1] > 0:
            return hexc(GEM[3]), _dim(hexc(GEM[3]), 0.7)
        if n[1] < 0:
            return hexc(GEM[0])
        return hexc(GEM[1]), _dim(hexc(GEM[1]), 0.7)
    if bone.startswith("wing_"):
        # both faces show the vanilla wing picture (allay.png 16,22, 8x5: u along the wing, v down);
        # the 4x6 hind plane samples it scaled to its size
        (_, y0, z0), (_, sy, sz) = cube["origin"], cube["size"]
        u = int((p[2] - z0) / sz * 8)
        v = int((y0 + sy - p[1]) / sy * 5)
        c = VANILLA.img.getpixel((16 + min(u, 7), 22 + min(v, 4)))
        return None if c[3] == 0 else (c, _dim(c, 0.35))
    only = ("body",) if bone == "body" and cube["size"][1] == 4 else ("dress",) if bone == "body" else (bone,)
    c = VANILLA.sample(p, n, only=only)
    if c is None:
        return None
    if bone == "body" and n[2] < 0 and cube["size"][1] == 4:  # gold chain from the shoulders to the gem
        col, row = int(p[0] + 1.5), int(7.5 - p[1])
        if row == 0 and col in (0, 2):
            return hexc(GOLD[2])
        if row == 1 and col == 1:
            return hexc(GOLD[1])
    lum = 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    if bone == "head" and n[2] < 0 and lum >= EYE_MIN:
        return c, c  # the vanilla eyes glow fully
    return c, _dim(c, 0.35)


def _material(painter, cube, name):
    from surface import texels
    for tx, ty, point, normal in texels(cube):
        out = _paint(name, cube, point, normal)
        if out is None:
            continue
        colour, glow = out if isinstance(out[0], tuple) else (out, None)
        painter.img.putpixel((tx, ty), colour)
        if glow:
            painter.glow.putpixel((tx, ty), glow)


# ---------------------------------------------------------------------------------------- clips
def clips() -> dict:
    """Absolute poses (clips_absolute): the build subtracts the rest rotations."""
    def flutter(period: float, amp: float, wing_x: float, beats: int, arms_x: float, bob: float) -> dict:
        out = {}
        for side, s in (("left", 1), ("right", -1)):
            # vanilla: wing.yRot = +-(pi/4 - cos(t) * 0.15 pi)
            out[f"wing_{side}"] = {"rotation": cycle(period, 16, lambda ph, s=s: [
                wing_x, s * (WING_L[1] - amp * wave(beats * ph, 0.25)), 0])}
            out[f"wing_{side}_low"] = {"rotation": cycle(period, 16, lambda ph, s=s: [
                wing_x * 0.5, s * (HIND_L[1] - amp * 0.8 * wave(beats * ph, 0.1)), 0])}
            # vanilla arm sway: zRot = -(0.436 - cos(f3 + 1.5 pi) * 0.075 pi)
            out[f"arm_{side}"] = {"rotation": cycle(period, 16, lambda ph, s=s: [
                arms_x, 0, s * (ARM_L[2] + 13.5 * wave(ph) * (1 if bob else 0))])}
        if bob:
            out["root"] = {"position": cycle(period, 16, lambda ph: [0, bob * wave(ph, 0.25), 0])}
        out["head"] = {"rotation": cycle(period, 16, lambda ph: [2 * wave(ph, 0.3), 6 * wave(ph), 0])}
        return out

    idle = flutter(1.8, 27, WING_L[0], 2, -8, 0.6)
    walk = flutter(0.9, 35, 0, 2, 0, 0)
    walk["body"] = {"rotation": cycle(0.9, 4, lambda ph: [45, 0, 0])}  # vanilla flying tilt
    walk["head"] = {"rotation": cycle(0.9, 4, lambda ph: [0, 0, 0])}

    rest_l, rest_r = ARM_L, _r(ARM_L)
    wl, wr, hl, hr = WING_L, _r(WING_L), HIND_L, _r(HIND_L)

    def arms_up(t):  # arms up in a wide V beside the head
        return {"arm_left": {"rotation": kf({0: rest_l, t * 0.3: [-160, 0, 20], t * 0.8: [-160, 0, 25], t: rest_l})},
                "arm_right": {"rotation": kf({0: rest_r, t * 0.3: [-160, 0, -20], t * 0.8: [-160, 0, -25], t: rest_r})}}

    def wings_open(t, extra):
        out = {}
        for side, s in (("left", 1), ("right", -1)):
            for name, rest in ((f"wing_{side}", WING_L), (f"wing_{side}_low", HIND_L)):
                r = rest if s > 0 else _r(rest)
                o = [rest[0] - 10, s * (rest[1] + extra), 0]
                out[name] = {"rotation": kf({0: r, t * 0.3: o, t * 0.8: o, t: r})}
        return out

    reveal = {**arms_up(1.0), **wings_open(1.0, 25)}
    reveal["head"] = {"rotation": kf({0: [0, 0, 0], 0.3: [0, -40, 0], 0.6: [0, 40, 0], 1.0: [0, 0, 0]})}
    # shield: both wing pairs sweep forward round the allay like a cloak, arms forward
    shield = {"arm_left": {"rotation": kf({0: rest_l, 0.25: [-80, 0, -10], 0.8: [-80, 0, -10], 1.0: rest_l})},
              "arm_right": {"rotation": kf({0: rest_r, 0.25: [-80, 0, 10], 0.8: [-80, 0, 10], 1.0: rest_r})},
              "wing_left": {"rotation": kf({0: wl, 0.25: [0, 135, 0], 0.8: [0, 140, 0], 1.0: wl})},
              "wing_right": {"rotation": kf({0: wr, 0.25: [0, -135, 0], 0.8: [0, -140, 0], 1.0: wr})},
              "wing_left_low": {"rotation": kf({0: hl, 0.25: [0, 125, 0], 0.8: [0, 130, 0], 1.0: hl})},
              "wing_right_low": {"rotation": kf({0: hr, 0.25: [0, -125, 0], 0.8: [0, -130, 0], 1.0: hr})}}
    heal = {**arms_up(1.2), **wings_open(1.2, 15)}
    heal["root"] = {"position": kf({0: [0, 0, 0], 0.4: [0, 2, 0], 0.9: [0, 2, 0], 1.2: [0, 0, 0]})}
    heal["head"] = {"rotation": kf({0: [0, 0, 0], 0.4: [-25, 0, 0], 0.9: [-25, 0, 0], 1.2: [0, 0, 0]})}
    # bond: the vanilla allay's dance spin
    bond = {"root": {"rotation": kf({0: [0, 0, 0], 0.5: [0, 360, 0], 0.8: [0, 360, 0]}),
                     "position": kf({0: [0, 0, 0], 0.4: [0, 1.5, 0], 0.8: [0, 0, 0]})},
            "head": {"rotation": kf({0: [0, 0, 0], 0.25: [0, 0, 14], 0.55: [0, 0, -14], 0.8: [0, 0, 0]})}}
    teleport = {"root": {"scale": kf({0: [1, 1, 1], 0.2: [0.3, 1.6, 0.3], 0.35: [0.05, 2, 0.05], 0.5: [1, 1, 1]})}}
    hurt = clip(0.3, {"root": {"rotation": kf({0: [0, 0, 0], 0.08: [-8, 12, 0], 0.18: [4, -7, 0], 0.3: [0, 0, 0]})}})
    death = clip(1.0, {"root": {"rotation": kf({0: [0, 0, 0], 0.5: [0, 0, 95], 0.65: [0, 0, 90], 1.0: [0, 0, 90]}),
                                "position": kf({0: [0, 0, 0], 0.5: [0, -1, 0], 1.0: [0, -1, 0]})},
                       "wing_left": {"rotation": kf({0: wl, 0.6: [10, 20, 0], 1.0: [10, 20, 0]})},
                       "wing_right": {"rotation": kf({0: wr, 0.6: [10, -20, 0], 1.0: [10, -20, 0]})}},
                 loop="hold_on_last_frame")
    return {"idle": clip(1.8, idle, loop=True), "walk": clip(0.9, walk, loop=True),
            "attack": clip(1.0, reveal), "reveal": clip(1.0, reveal), "shield": clip(1.0, shield), "heal": clip(1.2, heal),
            "bond": clip(0.8, bond), "teleport": clip(0.5, teleport), "hurt": hurt, "death": death}


SPEC = {
    "name": "Helping Allay", "name_de": "Helfender Allay", "faction": "Living",
    "summary": "Treuer Begleitgeist im Look des Allays: doppelte Flügel, ein feiner goldener Stirnreif und ein violetter Edelstein-Anhänger. Deckt Gefahren auf, schirmt ab, heilt und teleportiert zum Besitzer zurück.",
    "abilities": ["Gefahren aufdecken (Leuchten)", "Schutzschild", "Heilung", "Bindung an Besitzer", "Rück-Teleport"],
    "sounds": ["helping_allay/reveal", "helping_allay/shield", "helping_allay/heal", "helping_allay/return"],
    "triggers": ["reveal", "shield", "heal", "bond", "teleport"],
    "density": 1, "post_geo": post_geo, "bones": bones, "clips": clips, "clips_absolute": True,
    "scale": 1.0, "bounds": (1.5, 1.5),
    "materials": [("*", _material)],
}
