"""Living Axolotl (VANILLA-PLUS rebuild, 29.11.2026).

Owner feedback on the realistic rework: the tail end piece was wrong (a separate tip block, a gap
and a fin that did not line up). This rebuild starts from the vanilla 1.20.1 AxolotlModel and the
pink axolotl_lucy.png (Modelle/References/vanilla_1.20.1):

Model (faces -Z, model left = +X): the exact vanilla cuboids and pivots, converted to geo
(y_geo = 24 - y_vanilla; vanilla rotations map 1:1 onto geo degrees):
* body 8 x 4 x 10 with the vanilla dorsal fin plane, head 8 x 5 x 5,
* the three vanilla gill planes: gills_top (8 x 3) and gills_left / gills_right (3 x 7),
* the four vanilla leg planes (3 x 5),
* the vanilla tail: ONE flat fin plane, 5 px high and 12 px long, whose taper comes from the
  vanilla texture. Only "plus": the plane is hinged in the middle (tail 6 px + tail_2 6 px, both on
  the same x = 0 plane, the joint on the shared edge) so the swim wave can travel to the tip. At
  rest it is exactly the vanilla plane; there is no separate tip block and no gap.
Rest pose = vanilla "lay still on ground" (legs folded out to the sides, gills fanned).

Texture: vanilla texel density everywhere (1 texel per model pixel). Every pixel is sampled 1:1
from axolotl_lucy.png, transparency included (gill fronds, fin and tail taper).

Clips (vanilla AxolotlModel formulas): idle (lay still: gill breathing, slow tail sway), walk
(ground crawl: legs paddle with the vanilla offsets, head and tail sway), swim (vanilla swimming:
legs folded back along the body, body pitches, gills stream back, the tail waves), attack (bite
lunge), bubble (gills flare, mouth up), hurt, death (vanilla play-dead legs, rolls belly up).
"""
from __future__ import annotations

import math

from surface import VanillaModel, VanillaPart, surface_material
from umr_mob import Bone, box, clip, cycle, kf, to_geo_hd

D = math.degrees
# vanilla "lay still on ground" pose (setupLayStillOnGroundAnimation), radians -> degrees
GILL = D(0.6)
LEG_BACK = (D(1.1), D(1.0), 0.0)
LEG_FRONT = (D(0.8), D(2.3), D(-0.5))


def _mirror(r):
    return (r[0], -r[1], -r[2])


# ---------------------------------------------------------------- model (exact vanilla cuboids)
def bones() -> list[Bone]:
    return [
        Bone("root", None, (0, 4, 0)),  # mid-body height: the death roll keeps it on the ground
        Bone("body", "root", (0, 4, 5), cubes=[box(-4, 2, -4, 8, 4, 10),
                                               box(0, 2, -3, 0, 5, 9)]),          # dorsal fin plane
        Bone("head", "body", (0, 4, -4), cubes=[box(-4, 2, -9, 8, 5, 5)]),
        Bone("gills_top", "head", (0, 7, -5), rotation=(GILL, 0, 0), cubes=[box(-4, 7, -5, 8, 3, 0)]),
        Bone("gills_left", "head", (4, 4, -5), rotation=(0, GILL, 0), cubes=[box(4, 2, -5, 3, 7, 0)]),
        Bone("gills_right", "head", (-4, 4, -5), rotation=(0, -GILL, 0), cubes=[box(-7, 2, -5, 3, 7, 0)]),
        Bone("leg_front_left", "body", (3.5, 3, -3), rotation=LEG_FRONT, cubes=[box(2.5, -2, -3, 3, 5, 0)]),
        Bone("leg_front_right", "body", (-3.5, 3, -3), rotation=_mirror(LEG_FRONT), cubes=[box(-5.5, -2, -3, 3, 5, 0)]),
        Bone("leg_back_left", "body", (3.5, 3, 4), rotation=LEG_BACK, cubes=[box(2.5, -2, 4, 3, 5, 0)]),
        Bone("leg_back_right", "body", (-3.5, 3, 4), rotation=_mirror(LEG_BACK), cubes=[box(-5.5, -2, 4, 3, 5, 0)]),
        # the vanilla tail plane (z 6..18), hinged on its shared edge at z 12
        Bone("tail", "body", (0, 4, 6), cubes=[box(0, 2, 6, 0, 5, 6)]),
        Bone("tail_2", "tail", (0, 4, 12), cubes=[box(0, 2, 12, 0, 5, 6)]),
    ]


REST = {b.name: tuple(b.rotation) for b in bones()}


def _post_geo(geo: dict) -> None:
    """Per-face UVs at vanilla texel density (1 texel per model pixel) everywhere."""
    desc = geo["minecraft:geometry"][0]["description"]
    hd = to_geo_hd(bones(), desc["identifier"], density=1,
                   bounds=(desc["visible_bounds_width"], desc["visible_bounds_height"]), sizes=(64, 128, 256))
    geo.clear()
    geo.update(hd)


# ---------------------------------------------------------------- texture: axolotl_lucy.png 1:1
# AxolotlModel.createBodyLayer (texOffs, addBox); pivots are the absolute vanilla pivots of the
# unrotated parts. Vanilla names its x = -4 gills "left_gills"; here they are gills_right (model
# right = -X), the texture follows the geometry.
_PARTS = {
    "body": [VanillaPart("body", (0, 11), (-4, -2, -9, 8, 4, 10), (0, 20, 5)),
             VanillaPart("fin", (2, 17), (0, -3, -8, 0, 5, 9), (0, 20, 5))],
    "head": [VanillaPart("head", (0, 1), (-4, -3, -5, 8, 5, 5), (0, 20, -4))],
    "gills_top": [VanillaPart("gills_top", (3, 37), (-4, -3, 0, 8, 3, 0), (0, 17, -5))],
    "gills_right": [VanillaPart("gills_right", (0, 40), (-3, -5, 0, 3, 7, 0), (-4, 20, -5))],
    "gills_left": [VanillaPart("gills_left", (11, 40), (0, -5, 0, 3, 7, 0), (4, 20, -5))],
    "leg_front_left": [VanillaPart("leg", (2, 13), (-1, 0, 0, 3, 5, 0), (3.5, 21, -3))],
    "leg_back_left": [VanillaPart("leg", (2, 13), (-1, 0, 0, 3, 5, 0), (3.5, 21, 4))],
    "leg_front_right": [VanillaPart("leg", (2, 13), (-2, 0, 0, 3, 5, 0), (-3.5, 21, -3))],
    "leg_back_right": [VanillaPart("leg", (2, 13), (-2, 0, 0, 3, 5, 0), (-3.5, 21, 4))],
    "tail": [VanillaPart("tail", (2, 19), (0, -3, 0, 0, 5, 12), (0, 20, 6))],
}
_PARTS["tail_2"] = _PARTS["tail"]
_MODELS = {bone: VanillaModel("axolotl_lucy.png", parts, tolerance=0.7) for bone, parts in _PARTS.items()}


UNDER = 0.74  # belly and chin one deep tone darker (light from above; the only change to the vanilla pixels)


def _paint(bone: str, p, n):
    model = _MODELS.get(bone)
    if model is None:
        return None
    if bone == "body" and abs(p[0]) < 1e-3 and n[0] != 0:
        return model.sample(p, n, only=["fin"])       # the dorsal fin plane runs through the body
    col = model.sample(p, n, only=["body"] if bone == "body" else None)
    if col is not None and n[1] < 0 and bone in ("body", "head"):
        col = (int(col[0] * UNDER), int(col[1] * UNDER), int(col[2] * UNDER), col[3])
    return col


# ---------------------------------------------------------------- animation (vanilla AxolotlModel)
# clips state full poses (clips_absolute): the build subtracts the rest rotations.
def _r(name: str, d=(0, 0, 0)) -> list:
    r = REST.get(name, (0, 0, 0))
    return [round(r[i] + d[i], 3) for i in range(3)]


def _gills(top_x_fn):
    """top gill xRot (degrees) as fn(phase); the side gills follow: left +top, right -top (vanilla)."""
    return {"gills_top": {"rotation": cycle(1.0, 24, lambda ph: [top_x_fn(ph), 0, 0])},
            "gills_left": {"rotation": cycle(1.0, 24, lambda ph: [0, top_x_fn(ph), 0])},
            "gills_right": {"rotation": cycle(1.0, 24, lambda ph: [0, -top_x_fn(ph), 0])}}


def _retime(bones_: dict, length: float) -> dict:
    return {b: {ch: {f"{float(t) * length:.4g}": v for t, v in tr.items()} for ch, tr in chans.items()}
            for b, chans in bones_.items()}


def _cyc(fn):
    return cycle(1.0, 24, fn)


def clips() -> dict:
    tau = 2 * math.pi

    # ---- idle: vanilla lay still (f = age * 0.09 -> one breath every 3.5 s)
    I = 3.5
    def f3(ph):
        s = math.sin(tau * ph)
        return s * s - 2 * s
    idle = _gills(lambda ph: GILL + D(0.05 * (math.cos(tau * ph) ** 2 - 3 * math.sin(tau * ph))))
    idle["head"] = {"rotation": _cyc(lambda ph: [D(-0.09 * f3(ph)), 0, 0])}
    idle["tail"] = {"rotation": _cyc(lambda ph: [0, D(-0.1 + 0.1 * f3(ph)), 0])}
    idle["tail_2"] = {"rotation": _cyc(lambda ph: [0, D(0.06 * f3((ph - 0.08) % 1.0)), 0])}
    idle = _retime(idle, I)

    # ---- walk: vanilla ground crawl (f = age * 0.11), the hind legs symmetric; a little body S-bend
    W = 1.6
    def c(ph):
        return math.cos(tau * ph)
    def f2(ph):
        return (c(ph) ** 2 - 2 * c(ph)) / 5
    walk = _gills(lambda ph: D(0.6 - 0.08 * (c(ph) ** 2 + 2 * math.sin(tau * ph))))
    walk["head"] = {"rotation": _cyc(lambda ph: [0, D(0.12 * c(ph)), 0])}
    walk["body"] = {"rotation": _cyc(lambda ph: [0, D(-0.06 * c(ph)), 0])}
    walk["tail"] = {"rotation": _cyc(lambda ph: [0, D(0.16 * c(ph - 0.1)), 0])}
    walk["tail_2"] = {"rotation": _cyc(lambda ph: [0, D(0.2 * c(ph - 0.2)), 0])}
    walk["leg_back_left"] = {"rotation": _cyc(lambda ph: [D(0.9425), D(1.5 - f2(ph)), D(-0.1)])}
    walk["leg_back_right"] = {"rotation": _cyc(lambda ph: [D(0.9425), D(-1.5 - f2(ph)), D(0.1)])}
    walk["leg_front_left"] = {"rotation": _cyc(lambda ph: [D(1.0996), D(math.pi / 2 - 0.7 * c(ph)), 0])}
    walk["leg_front_right"] = {"rotation": _cyc(lambda ph: [D(1.0996), D(-math.pi / 2 - 0.7 * c(ph)), 0])}
    walk = _retime(walk, W)

    # ---- swim: vanilla swimming (f = age * 0.33, ~1 s): legs folded back, body pitches and
    # bobs, head counters, gills stream back, the tail plane waves (the wave carries on into tail_2)
    S = 1.0
    def s1(ph):
        return math.sin(tau * ph)
    swim = _gills(lambda ph: D(-0.5 * s1(ph) - 0.8))
    swim["gills_left"] = {"rotation": _cyc(lambda ph: [0, -D(0.3 * s1(ph) + 0.9), 0])}
    swim["gills_right"] = {"rotation": _cyc(lambda ph: [0, D(0.3 * s1(ph) + 0.9), 0])}
    swim["body"] = {"rotation": _cyc(lambda ph: [D(0.13 * s1(ph)), 0, 0]),
                    "position": _cyc(lambda ph: [0, 0.45 * c(ph), 0])}
    swim["head"] = {"rotation": _cyc(lambda ph: [D(-0.13 * 1.8 * s1(ph)), 0, 0])}
    swim["tail"] = {"rotation": _cyc(lambda ph: [0, D(0.3 * c(ph)), 0])}
    swim["tail_2"] = {"rotation": _cyc(lambda ph: [0, D(0.35 * c(ph - 0.15)), 0])}
    swim["leg_back_left"] = {"rotation": _cyc(lambda ph: [D(1.885), D(-0.4 * s1(ph)), 90])}
    swim["leg_back_right"] = {"rotation": _cyc(lambda ph: [D(1.885), D(0.4 * s1(ph)), -90])}
    swim["leg_front_left"] = {"rotation": _cyc(lambda ph: [D(1.885), D(-0.2 * c(ph) - 0.1), 90])}
    swim["leg_front_right"] = {"rotation": _cyc(lambda ph: [D(1.885), D(0.2 * c(ph) + 0.1), -90])}
    swim = _retime(swim, S)

    # ---- attack: rear the head up, then a snapping lunge
    attack = {
        "head": {"rotation": kf({0: _r("head"), 0.12: _r("head", (-16, 0, 0)), 0.22: _r("head", (12, 0, 0)),
                                 0.3: _r("head", (6, 0, 0)), 0.5: _r("head")})},
        "body": {"rotation": kf({0: _r("body"), 0.12: _r("body", (-5, 0, 0)), 0.22: _r("body", (3, 0, 0)), 0.5: _r("body")})},
        "root": {"position": kf({0: [0, 0, 0], 0.12: [0, 0, 0.8], 0.22: [0, 0, -2], 0.3: [0, 0, -1.6], 0.5: [0, 0, 0]})},
        "tail": {"rotation": kf({0: _r("tail"), 0.12: _r("tail", (0, 12, 0)), 0.3: _r("tail", (0, -8, 0)), 0.5: _r("tail")})},
    }
    # ---- bubble: head up, gills flare wide, body puffs, then the burst
    bubble = {
        "head": {"rotation": kf({0: _r("head"), 0.25: _r("head", (-14, 0, 0)), 0.4: _r("head", (6, 0, 0)), 0.7: _r("head")})},
        "gills_top": {"rotation": kf({0: _r("gills_top"), 0.25: _r("gills_top", (-30, 0, 0)), 0.4: _r("gills_top", (14, 0, 0)), 0.7: _r("gills_top")})},
        "gills_left": {"rotation": kf({0: _r("gills_left"), 0.25: _r("gills_left", (0, -30, 0)), 0.4: _r("gills_left", (0, 14, 0)), 0.7: _r("gills_left")})},
        "gills_right": {"rotation": kf({0: _r("gills_right"), 0.25: _r("gills_right", (0, 30, 0)), 0.4: _r("gills_right", (0, -14, 0)), 0.7: _r("gills_right")})},
        "body": {"scale": kf({0: [1, 1, 1], 0.25: [1.06, 1.1, 1], 0.4: [0.96, 0.95, 1], 0.7: [1, 1, 1]})},
    }
    hurt = {
        "body": {"rotation": kf({0: _r("body"), 0.08: _r("body", (-6, 10, 0)), 0.18: _r("body", (2, -5, 0)), 0.3: _r("body")})},
        "tail": {"rotation": kf({0: _r("tail"), 0.08: _r("tail", (0, -16, 0)), 0.3: _r("tail")})},
        "gills_top": {"rotation": kf({0: _r("gills_top"), 0.08: _r("gills_top", (-20, 0, 0)), 0.3: _r("gills_top")})},
    }
    # ---- death: vanilla play-dead legs, gills go flat, rolls belly up (around mid-body height)
    death = {
        "root": {"rotation": kf({0: [0, 0, 0], 0.5: [0, 0, 189], 0.65: [0, 0, 180], 1.0: [0, 0, 180]}),
                 "position": kf({0: [0, 0, 0], 0.5: [0, 1, 0], 1.0: [0, 1, 0]})},
        "leg_back_left": {"rotation": kf({0: _r("leg_back_left"), 0.6: [D(1.414), D(1.1), 45], 1.0: [D(1.414), D(1.1), 45]})},
        "leg_back_right": {"rotation": kf({0: _r("leg_back_right"), 0.6: [D(1.414), -D(1.1), -45], 1.0: [D(1.414), -D(1.1), -45]})},
        "leg_front_left": {"rotation": kf({0: _r("leg_front_left"), 0.6: [45, D(2.042), 0], 1.0: [45, D(2.042), 0]})},
        "leg_front_right": {"rotation": kf({0: _r("leg_front_right"), 0.6: [45, -D(2.042), 0], 1.0: [45, -D(2.042), 0]})},
        "gills_top": {"rotation": kf({0: _r("gills_top"), 0.6: [0, 0, 0], 1.0: [0, 0, 0]})},
        "gills_left": {"rotation": kf({0: _r("gills_left"), 0.6: [0, 0, 0], 1.0: [0, 0, 0]})},
        "gills_right": {"rotation": kf({0: _r("gills_right"), 0.6: [0, 0, 0], 1.0: [0, 0, 0]})},
        "tail": {"rotation": kf({0: [0, 0, 0], 0.5: [0, 14, 0], 1.0: [0, 8, 0]})},
        "tail_2": {"rotation": kf({0: [0, 0, 0], 0.5: [0, 18, 0], 1.0: [0, 10, 0]})},
    }
    return {"idle": clip(I, idle, loop=True), "walk": clip(W, walk, loop=True), "swim": clip(S, swim, loop=True),
            "attack": clip(0.5, attack), "bubble": clip(0.7, bubble), "hurt": clip(0.3, hurt),
            "death": clip(1.0, death, loop="hold_on_last_frame")}


SPEC = {
    "name": "Living Axolotl", "name_de": "Lebendiger Axolotl", "faction": "Living",
    "summary": "Ein rosa Axolotl im Vanilla-Stil: drei Kiemenfächer, flacher Schwanz mit Flosse. Krabbelt am Boden, schwimmt mit angelegten Beinen in einer Welle und spuckt einen Blasenstoss.",
    "abilities": ["Blasenstoss (kleines Wassergeschoss)", "Biss", "Passiv-aggressiv: verteidigt sich und Unterwasserfreunde"],
    "sounds": [], "triggers": ["bubble"],
    "bones": bones, "clips": clips, "scale": 1.0, "bounds": (2, 1), "density": 1,
    "clips_absolute": True, "post_geo": _post_geo,
    "materials": [("*", surface_material(_paint))],
}
