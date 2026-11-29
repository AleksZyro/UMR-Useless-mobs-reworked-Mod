"""The vanilla squid model for the common UMR squids (living_squid, living_glow_squid).

Owner rule (VANILLA_PLUS): these two must look like the vanilla squid / glow squid. Geometry is the
exact vanilla SquidModel: a 12x16x12 body block and eight 2x18x2 tentacles on a radius-5 ring
under it, each turned about Y like vanilla (yRot = pi/2 - k pi/4), raised by 9 px so the tentacle
tips touch y = 0. The cubes keep the vanilla box-UV offsets (body 0,0, tentacles 48,0), so the
texture *is* the vanilla layout: squid.png recoloured (living squid) or glow_squid.png as is with
its bright spots in the glowmask (living glow squid). 1 texel per model pixel.
Motion like vanilla: tentacles open and snap shut (vanilla tentacleAngle), the body pitches mantle
first while swimming (the Java SquidHeading turns a cruising squid's -Z away from the travel
direction, so the travel direction is +Z and the body top tips towards +Z).
Clip contract (common squid): idle, walk, attack, grab, ink, hurt, death.
"""
from __future__ import annotations

import math

from PIL import Image

from surface import VANILLA_TEXTURES
from umr_mob import Bone, box, clip, cycle, kf, wave

LIFT = 9
TENTACLES = 8
BODY_CENTRE = 8 + LIFT  # geo y of the body centre (vanilla body pivot y 8)


def bones() -> list[Bone]:
    b = [Bone("root", None, (0, 0, 0)),
         Bone("body", "root", (0, BODY_CENTRE + 8, 0), cubes=[box(-6, 8 + LIFT, -6, 12, 16, 12)])]
    for k in range(TENTACLES):
        a = k * 2 * math.pi / TENTACLES
        x, z = round(math.cos(a) * 5, 3), round(math.sin(a) * 5, 3)
        yaw = round(90 - 45 * k, 3)
        yaw = yaw + 360 if yaw <= -180 else yaw
        # vanilla: pivot at model y 15 (= geo 9 + LIFT), box 0..18 downwards
        b.append(Bone(f"tentacle_{k}", "body", (x, 9 + LIFT, z), rotation=(0, yaw, 0),
                      cubes=[box(x - 1, 9 + LIFT - 18, z - 1, 2, 18, 2)]))
    return b


def post_geo(geo: dict) -> None:
    """Vanilla box-UV offsets on a 64 px texture (the vanilla 64x32 layout in the top half)."""
    desc = geo["minecraft:geometry"][0]
    desc["description"]["texture_width"] = desc["description"]["texture_height"] = 64
    for bone in desc["bones"]:
        for cube in bone.get("cubes", []):
            cube["uv"] = [0, 0] if bone["name"] == "body" else [48, 0]


def _lum(c) -> float:
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


# living squid: the vanilla squid.png colours, a touch deeper blue and with lighter ovals so the
# texture keeps the styleguide contrast (vanilla squid p5-p95 = 69); same pixels, same pattern
LIVING_SQUID = {
    (0x12, 0x27, 0x37): (0x08, 0x15, 0x20),  # outline / tentacles
    (0x22, 0x3b, 0x4d): (0x1a, 0x36, 0x4c),  # dark ring
    (0x38, 0x52, 0x65): (0x34, 0x5c, 0x7a),  # oval edge
    (0x40, 0x60, 0x78): (0x4a, 0x76, 0x98),  # oval shade
    (0x54, 0x6d, 0x80): (0x7c, 0xa2, 0xbe),  # oval
    (0x70, 0x88, 0x99): (0xb4, 0xcf, 0xe0),  # oval highlight
}


def material(mob_id: str):
    glow_squid = mob_id == "living_glow_squid"
    src = Image.open(VANILLA_TEXTURES / ("glow_squid.png" if glow_squid else "squid.png")).convert("RGBA")

    def paint(p, cube, name):
        if name != "body":
            return  # the whole vanilla sheet is copied once, with the body
        for y in range(src.size[1]):
            for x in range(src.size[0]):
                c = src.getpixel((x, y))
                if c[3] == 0:
                    continue
                if not glow_squid:
                    c = LIVING_SQUID.get(c[:3], c[:3]) + (255,)
                p.img.putpixel((x, y), c)
                if glow_squid and _lum(c) >= 150:  # the glow squid's light spots
                    p.glow.putpixel((x, y), c)
    return paint


# ---------------------------------------------------------------------------- motion
def _tentacles(fn) -> dict:
    """``fn(ph, k) -> flare`` in degrees (positive opens the ring: the tip swings outwards)."""
    return {f"tentacle_{k}": {"rotation": fn(k)} for k in range(TENTACLES)}


def clips() -> dict:
    # idle: hovering upright, the tentacles slowly open and close, a gentle bob
    ip = 3.0
    idle = _tentacles(lambda k: cycle(ip, 12, lambda ph: [10 + 9 * wave(ph, 0.02 * k), 0, 0]))
    idle["body"] = {"position": cycle(ip, 12, lambda ph: [0, 0.8 * wave(ph, 0.25), 0]),
                    "rotation": cycle(ip, 12, lambda ph: [3 * wave(ph), 0, 2 * wave(ph, 0.3)])}

    # walk (swim): body pitched mantle first (top towards +Z), vanilla tentacle stroke: open, snap
    # shut (the jet), drift
    sp = 1.0
    walk = _tentacles(lambda k: kf({0: [0, 0, 0], 0.35: [45, 0, 0], 0.55: [-4, 0, 0], 0.75: [2, 0, 0], sp: [0, 0, 0]}))
    walk["body"] = {"rotation": kf({0: [-70, 0, 0], 0.35: [-66, 0, 0], 0.55: [-74, 0, 0], sp: [-70, 0, 0]}),
                    "position": kf({0: [0, 0, 0], 0.35: [0, 0, -0.6], 0.55: [0, 0, 1.4], sp: [0, 0, 0]})}

    # attack / grab: tip towards the target (-Z), open the ring wide, snap shut round the prey
    def strike(length: float, hold: float) -> dict:
        t_open, t_snap, t_close = 0.3, 0.5, 0.5 + hold
        out = _tentacles(lambda k: kf({0: [0, 0, 0], t_open: [60, 0, 0], t_snap: [-8, 0, 0], t_close: [-6, 0, 0], length: [0, 0, 0]}))
        out["body"] = {"rotation": kf({0: [0, 0, 0], t_open: [18, 0, 0], t_snap: [30, 0, 0], t_close: [24, 0, 0], length: [0, 0, 0]}),
                       "position": kf({0: [0, 0, 0], t_open: [0, 0, 1], t_snap: [0, -1, -3], t_close: [0, -1, -2], length: [0, 0, 0]})}
        return out

    # ink: the body squeezes, the tentacles close and the squid jets away (+Z)
    ink = _tentacles(lambda k: kf({0: [0, 0, 0], 0.2: [25, 0, 0], 0.4: [-6, 0, 0], 0.8: [-2, 0, 0], 1.0: [0, 0, 0]}))
    ink["body"] = {"scale": kf({0: [1, 1, 1], 0.2: [1.08, 0.95, 1.08], 0.4: [0.9, 1.05, 0.9], 0.8: [1, 1, 1], 1.0: [1, 1, 1]}),
                   "rotation": kf({0: [0, 0, 0], 0.3: [-25, 0, 0], 0.8: [-20, 0, 0], 1.0: [0, 0, 0]})}
    ink["root"] = {"position": kf({0: [0, 0, 0], 0.4: [0, 0, 0], 0.6: [0, 0, 5], 0.85: [0, 0, 6], 1.0: [0, 0, 0]})}

    hurt = _tentacles(lambda k: kf({0: [0, 0, 0], 0.1: [28, 0, 0], 0.4: [0, 0, 0]}))
    hurt["body"] = {"rotation": kf({0: [0, 0, 0], 0.1: [8, 0, 10], 0.25: [-4, 0, -5], 0.4: [0, 0, 0]})}

    # death: rolls onto its side like the vanilla death flop and sinks, tentacles go limp
    death = _tentacles(lambda k: kf({0: [0, 0, 0], 0.6: [30, 0, 0], 1.4: [18, 0, 0], 2.0: [18, 0, 0]}))
    death["body"] = {"rotation": kf({0: [0, 0, 0], 0.8: [0, 0, 95], 1.1: [0, 0, 88], 1.4: [0, 0, 90], 2.0: [0, 0, 90]}),
                     "position": kf({0: [0, 0, 0], 0.8: [0, -8, 0], 1.4: [0, -16, 0], 2.0: [0, -16, 0]})}

    return {"idle": clip(ip, idle, loop=True), "walk": clip(sp, walk, loop=True),
            "attack": clip(1.2, strike(1.2, 0.3)), "grab": clip(1.9, strike(1.9, 0.9)),
            "ink": clip(1.0, ink), "hurt": clip(0.4, hurt), "death": clip(2.0, death, loop="hold_on_last_frame")}
