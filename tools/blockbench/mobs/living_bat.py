"""Living Bat (V2 rules, docs/UMR_V2_PLAN.md): rebuilt from scratch after a real microbat, in the
vanilla bat's browns.

Build (faces -Z, left = +X): a horizontal furred body with a shaggy fur layer (vanilla-style
inflated overlay), a short-snouted head with a jaw that opens, tall ears with a pale inner side,
and the real wing skeleton: upper arm and forearm along the leading edge, the thumb claw at the
wrist and the hand wing spanned by the fingers; the membrane runs from the body side to the ankle
and is scalloped between the finger tips. A tail membrane joins the legs. Undersides are paler
with a gradient (belly lighter towards the chest, membranes lighter near the body).
Motion after real bats: the downstroke sweeps the fully spread wing down and forward; on the
upstroke the hand wing flexes at the wrist and trails, so the wing rises half folded. The head is
kept steady (echolocation). Hover: body tilted up, stroke flatter. Roost: hanging head down by the
feet with both wings wrapped round the body, head raised to look out. Bite: brake with the wings,
lunge, jaw snaps.
Hitbox 0.90 x 0.65.
"""
from __future__ import annotations

import math

from surface import hash01, hexc, surface_material
from umr_mob import Bone, box, clip, cycle, hurt_flinch, kf, mirror

# vanilla bat.png browns (measured), back darker, belly lighter
FUR = ["#201808", "#312410", "#392c18", "#413829", "#4c3e30", "#5a4c31", "#5e4e34", "#736539"]
MEMBRANE_TOP = ["#1c140c", "#261b11", "#30231a"]
MEMBRANE_UNDER = ["#3a2c20", "#46362a", "#544232"]
BONE_C, BONE_JOINT = "#3a2c1e", "#4c3e30"  # bones under skin: only a little lighter than the membrane
EAR_IN, EAR_IN_DARK = "#8a5e54", "#6a443c"
EYE, GLINT, NOSE, MOUTH, TOOTH, CLAW = "#0a0604", "#f6f2f6", "#140c06", "#5a2422", "#efe8dc", "#2a2018"

MEMBRANE_Y = 10.25  # the wing plane runs through the arm bones, just above the legs (no z-fight)


def bones() -> list[Bone]:
    b = [Bone("root", None, (0, 9, 0)),
         Bone("body", "root", (0, 9, 0), cubes=[box(-2, 7, -3, 4, 4, 6)]),
         Bone("body_layer", "body", (0, 9, 0), cubes=[box(-2, 7, -3, 4, 4, 6, inflate=0.35)]),
         Bone("head", "body", (0, 10, -3), cubes=[box(-2.5, 8, -7, 5, 4, 4)]),
         Bone("head_layer", "head", (0, 10, -3), cubes=[box(-2.5, 8, -7, 5, 4, 4, inflate=0.3)]),
         Bone("snout", "head", (0, 9.5, -7), cubes=[box(-1, 9, -9, 2, 1, 2)]),
         Bone("jaw", "head", (0, 9, -7), cubes=[box(-1, 8, -9, 2, 1, 2)]),
         Bone("tail", "body", (0, 9.5, 3), cubes=[box(-2, 9.5, 3, 4, 0, 4)])]
    left = [Bone("ear_left", "head", (1.5, 12, -4.5), rotation=(0, 0, 18), cubes=[box(0.5, 12, -5, 2, 3, 1)]),  # ears splay outwards in a V
            Bone("wing_left", "body", (2, 10.5, -2),
                 cubes=[box(2, 10, -2.5, 6, 1, 1),                     # upper arm + forearm (leading edge)
                        box(7, 10, -3.5, 1, 1, 1),                     # thumb claw at the wrist
                        box(2, MEMBRANE_Y, -1.5, 6, 0, 8)]),           # arm membrane, body side to ankle
            Bone("wing_left_outer", "wing_left", (8, 10.5, -2),
                 cubes=[box(8, 10, -2.5, 8, 1, 1),                     # third finger (leading edge)
                        box(8, MEMBRANE_Y, -1.5, 8, 0, 7)]),           # hand membrane between the fingers
            Bone("leg_left", "body", (2, 9.5, 2),
                 cubes=[box(1.5, 9, 2, 1, 1, 4), box(1.5, 8.5, 6, 1, 1, 1)])]  # leg trailing back, hooked foot
    return b + left + mirror(left)


# ---------------------------------------------------------------- texture
def _fur(p, n, salt: int = 1):
    """Fur that flows from head to tail (streaks along z); paler belly with a chest gradient."""
    x, y, z = p
    k = hash01(math.floor(x * 2), math.floor(y * 2), math.floor(z * 0.8), salt)
    if n[1] < 0:
        t = max(0.0, min(1.0, (z + 3) / 6))  # chest (front) light -> belly towards the tail darker
        base = 7 - int(round(2.5 * t))
        return hexc(FUR[base - (1 if k < 0.3 else 0)])
    if n[1] > 0:
        return hexc(FUR[1] if k < 0.2 else FUR[2] if k < 0.85 else FUR[3])
    t = max(0.0, min(1.0, (11 - y) / 4))  # sides: dark back blending into the paler flank
    idx = 1 + int(round(3 * t))
    return hexc(FUR[max(1, idx - 1)] if k < 0.18 else FUR[idx])


def _in_polygon(px, pz, poly) -> bool:
    inside = False
    for (ax, az), (bx, bz) in zip(poly, poly[1:] + poly[:1]):
        if (az > pz) != (bz > pz) and px < ax + (pz - az) * (bx - ax) / (bz - az):
            inside = not inside
    return inside


def _seg(px, pz, a, b):
    (ax, az), (bx, bz) = a, b
    dx, dz = bx - ax, bz - az
    t = max(0.0, min(1.0, ((px - ax) * dx + (pz - az) * dz) / (dx * dx + dz * dz)))
    return math.hypot(px - (ax + t * dx), pz - (az + t * dz)), t


def _membrane(ax, z, n, poly, trailing, fingers, inner_x):
    """A wing membrane: polygon outline, scalloped (concave) trailing edges between the supports,
    finger bones, fine veins; paler underneath and towards the body."""
    if not _in_polygon(ax, z, poly):
        return None
    for a, b, sag in trailing:
        d, t = _seg(ax, z, a, b)
        if d < sag * math.sin(math.pi * t):
            return None  # the membrane edge sags between two finger tips
    for a, b in fingers:
        d, _ = _seg(ax, z, a, b)
        if d < 0.3:
            return hexc(BONE_C if n[1] >= 0 else BONE_JOINT)
    near = max(0.0, min(1.0, 1 - (ax - inner_x) / 7))
    vein = abs(math.sin(ax * 1.7 + z * 0.9)) < 0.09 or abs(math.sin(ax * 0.6 - z * 1.9)) < 0.06
    if n[1] < 0:
        ramp = MEMBRANE_UNDER
        return hexc(ramp[0] if vein else ramp[min(2, int(near * 2.99))])
    ramp = MEMBRANE_TOP
    return hexc(ramp[2] if vein else ramp[min(1, int(near * 1.99))])


INNER_POLY = [(2.0, -1.5), (8.0, -1.5), (8.0, 4.6), (2.0, 5.6)]
INNER_TRAIL = [((8.0, 4.6), (2.0, 5.6), 0.9)]
OUTER_POLY = [(8.0, -1.5), (16.0, -1.5), (14.0, 4.4), (9.2, 4.6), (8.0, 4.6)]
OUTER_TRAIL = [((16.0, -1.5), (14.0, 4.4), 1.1), ((14.0, 4.4), (9.2, 4.6), 1.0)]
OUTER_FINGERS = [((8.0, -1.8), (14.0, 4.4)), ((8.0, -1.8), (9.2, 4.6))]  # fourth and fifth finger


def _paint(bone, p, n):
    x, y, z = p
    ax = abs(x)
    if bone == "head":
        if n[2] < 0:  # the face (own resolution, see face_density)
            if 10.0 < y < 11.0 and 0.75 < ax < 1.75:
                if y > 10.62 and 0.95 < ax < 1.2:
                    return hexc(GLINT)  # wet glint like the vanilla bat's eyes
                return hexc(EYE)
            if 11.0 <= y < 11.35 and 0.6 < ax < 1.95:
                return hexc(FUR[0])  # brow shadow
            if y < 10.0 and ax < 1.6:
                return hexc(FUR[4] if ax > 1.0 else FUR[3])  # muzzle base
            return _fur(p, (0, 0, -1), 3)
        return _fur(p, n, 3)
    if bone == "head_layer":
        if n[2] < 0 or n[1] < 0:
            return None  # the fur layer frames the face, it never covers it
        k = hash01(math.floor(x * 3), math.floor(y * 3), math.floor(z * 3), 17)
        if k < 0.38:
            return None  # ragged, shaggy edge
        return _fur(p, n, 5)
    if bone == "body_layer":
        k = hash01(math.floor(x * 3), math.floor(y * 3), math.floor(z * 1.5), 23)
        if k < (0.55 if n[1] < 0 else 0.4):
            return None
        return _fur(p, n, 7)
    if bone == "snout":
        if n[2] < 0:
            if y > 9.5 and 0.25 < ax < 0.65:
                return hexc(NOSE)  # nostrils
            return hexc(FUR[2] if y > 9.5 else FUR[3])
        if n[1] < 0:
            return hexc(TOOTH) if 0.3 < ax < 0.6 and z < -8.4 else hexc(MOUTH)  # upper fangs, palate
        return hexc(FUR[2] if n[1] > 0 else FUR[3])
    if bone == "jaw":
        if n[1] > 0:
            return hexc(TOOTH) if 0.3 < ax < 0.6 and z < -8.4 else hexc(MOUTH)  # lower fangs, tongue bed
        if n[2] < 0:
            return hexc(FUR[4] if y > 8.5 else FUR[5])  # chin
        return hexc(FUR[5] if n[1] < 0 else FUR[3])
    if bone.startswith("ear_"):
        if n[2] < 0 and 12.35 < y < 14.65 and 0.75 < ax < 2.25:
            fold = abs(y - 13.2) < 0.12 or abs(y - 14.0) < 0.12
            return hexc(EAR_IN_DARK if fold or ax > 2.0 else EAR_IN)  # pale inner ear with folds
        return _fur(p, n, 9)
    if bone.startswith("wing_"):
        outer = bone.endswith("_outer")
        if abs(y - MEMBRANE_Y) > 0.01 or n[1] == 0:  # arm and finger bones, thumb claw
            if z < -2.55 and not outer:
                return hexc(CLAW)
            if (not outer and ax > 7.6) or (outer and ax > 15.6):
                return hexc(BONE_JOINT)  # wrist joint, finger tip
            return hexc(BONE_C if n[1] >= 0 else BONE_JOINT)
        if outer:
            return _membrane(ax, z, n, OUTER_POLY, OUTER_TRAIL, OUTER_FINGERS, 8.0)
        return _membrane(ax, z, n, INNER_POLY, INNER_TRAIL, [], 2.0)
    if bone == "tail":
        if z > 7 - 1.4 * (1 - ax / 2) and ax > 0.3:
            return None  # V-shaped trailing edge
        if ax < 0.25:
            return hexc(BONE_C)  # tail vertebrae
        return hexc(MEMBRANE_UNDER[1] if n[1] < 0 else MEMBRANE_TOP[1])
    if bone.startswith("leg_"):
        return hexc(CLAW) if z > 6 else hexc(FUR[2] if n[1] >= 0 else FUR[4])
    return _fur(p, n)


# ---------------------------------------------------------------- animation
def _flap(period: float, amp: float, sweep: float, steps: int = 16) -> dict:
    """Real wingbeat. ph 0 = top of the stroke; downstroke 0..0.5 with the hand wing spread and
    lagging slightly, upstroke 0.5..1 with the hand wing flexed down and back at the wrist."""
    tau = 2 * math.pi
    out: dict = {}
    for side, s in (("left", 1), ("right", -1)):
        # GeckoLib (X mirrored at bake): a positive Z lowers a +X (left) wing, a positive Y swings it forward
        out[f"wing_{side}"] = {"rotation": cycle(period, steps, lambda ph, s=s: [
            0, s * sweep * math.sin(tau * ph), s * (5 - amp * math.cos(tau * ph))])}
        out[f"wing_{side}_outer"] = {"rotation": cycle(period, steps, lambda ph, s=s: [
            0, -s * 28 * max(0.0, -math.sin(tau * ph)),
            s * (34 * max(0.0, -math.sin(tau * ph)) - 14 * max(0.0, math.sin(tau * ph)))])}
    # the downstroke lifts the body, it sinks a little on the upstroke; the head stays steady
    out["body"] = {"position": cycle(period, steps, lambda ph: [0, 0.6 * math.sin(tau * (ph - 0.1)), 0])}
    for side in ("left", "right"):
        out[f"leg_{side}"] = {"rotation": cycle(period, steps, lambda ph: [-4 * math.sin(tau * (ph - 0.25)), 0, 0])}
    out["tail"] = {"rotation": cycle(period, steps, lambda ph: [-6 * math.sin(tau * (ph - 0.3)), 0, 0])}
    return out


def clips() -> dict:
    tau = 2 * math.pi
    fly_p = 0.32
    fly = _flap(fly_p, 48, 12)
    fly["root"] = {"rotation": cycle(fly_p, 16, lambda ph: [4, 0, 0])}  # nose slightly down in level flight
    fly["head"] = {"rotation": cycle(fly_p, 16, lambda ph: [-4 + 2 * math.sin(tau * (ph - 0.1)), 0, 0])}

    hover_p = 0.38
    hover = _flap(hover_p, 40, 22)  # flatter, more forward-and-back stroke
    hover["root"] = {"rotation": cycle(hover_p, 16, lambda ph: [-28, 0, 0])}  # body tilted up
    hover["head"] = {"rotation": cycle(hover_p, 16, lambda ph: [24, 0, 0])}   # head level, looking ahead
    for side in ("left", "right"):
        hover[f"leg_{side}"] = {"rotation": cycle(hover_p, 16, lambda ph: [16 + 4 * math.sin(tau * ph), 0, 0])}
        hover[f"ear_{side}"] = {"rotation": cycle(hover_p * 4, 8, lambda ph: [3 * math.sin(tau * ph), 0, 0])}

    # Roost: hanging head down from the feet, belly towards the front, wings folded along the
    # flanks like a cloak (membrane folded narrow), head bent up to look out.
    # GeckoLib applies X, then Y, then Z: X rolls the wing round its arm (membrane down the flank),
    # Y swings the arm back along the body, Z tips the fold slightly outwards over the fur.
    roost_p = 4.0
    roost = {"root": {"rotation": cycle(roost_p, 8, lambda ph: [90, 180, 0]),
                      "position": cycle(roost_p, 8, lambda ph: [0, -5.6, 0])},
             "body": {"scale": cycle(roost_p, 8, lambda ph: [1 + 0.02 * math.sin(tau * ph), 1 + 0.02 * math.sin(tau * ph), 1])},
             "head": {"rotation": cycle(roost_p, 8, lambda ph: [75, 10 * math.sin(tau * ph), 0])},
             "tail": {"rotation": cycle(roost_p, 8, lambda ph: [25, 0, 0])}}
    for side, s in (("left", 1), ("right", -1)):
        roost[f"wing_{side}"] = {"rotation": cycle(roost_p, 8, lambda ph, s=s: [-90, s * 90, s * 12]),
                                 "scale": cycle(roost_p, 8, lambda ph: [1, 1, 0.45])}
        roost[f"wing_{side}_outer"] = {"rotation": cycle(roost_p, 8, lambda ph, s=s: [0, 0, s * 172])}
        roost[f"leg_{side}"] = {"rotation": cycle(roost_p, 8, lambda ph: [-6, 0, 0])}
        roost[f"ear_{side}"] = {"rotation": cycle(roost_p, 8, lambda ph, s=s: [0, 0, s * 4 * math.sin(tau * ph)])}

    # Bite: flare the wings to brake, lunge and snap the jaw, recover with a strong stroke.
    bite = {"root": {"rotation": kf({0: [0, 0, 0], 0.12: [-25, 0, 0], 0.3: [22, 0, 0], 0.55: [0, 0, 0]}),
                     "position": kf({0: [0, 0, 0], 0.3: [0, -1, -2.5], 0.55: [0, 0, 0]})},
            "head": {"rotation": kf({0: [0, 0, 0], 0.12: [-18, 0, 0], 0.3: [12, 0, 0], 0.55: [0, 0, 0]})},
            "jaw": {"rotation": kf({0: [0, 0, 0], 0.12: [38, 0, 0], 0.26: [40, 0, 0], 0.32: [0, 0, 0]})}}
    for side, s in (("left", 1), ("right", -1)):
        bite[f"wing_{side}"] = {"rotation": kf({0: [0, 0, 0], 0.12: [0, -s * 25, -s * 55], 0.3: [0, s * 10, s * 40],
                                                0.55: [0, 0, 0]})}
        bite[f"wing_{side}_outer"] = {"rotation": kf({0: [0, 0, 0], 0.12: [0, 0, -s * 10], 0.3: [0, -s * 30, s * 30],
                                                      0.55: [0, 0, 0]})}
        bite[f"leg_{side}"] = {"rotation": kf({0: [0, 0, 0], 0.3: [25, 0, 0], 0.55: [0, 0, 0]})}

    hurt = hurt_flinch("body", 14)
    for side, s in (("left", 1), ("right", -1)):
        hurt[f"wing_{side}"] = {"rotation": kf({0: [0, 0, 0], 0.1: [0, 0, -s * 40], 0.3: [0, 0, 0]})}

    # Death: the wings go limp and fold, the bat tumbles down on its back.
    death = {"root": {"rotation": kf({0: [0, 0, 0], 0.5: [0, 0, 120], 1.0: [0, 0, 180]}),
                      "position": kf({0: [0, 0, 0], 1.0: [0, -6, 0]})},
             "jaw": {"rotation": kf({0: [0, 0, 0], 0.4: [25, 0, 0]})}}
    for side, s in (("left", 1), ("right", -1)):
        death[f"wing_{side}"] = {"rotation": kf({0: [0, 0, 0], 0.3: [0, 0, s * 50], 1.0: [0, -s * 30, s * 25]})}
        death[f"wing_{side}_outer"] = {"rotation": kf({0: [0, 0, 0], 1.0: [0, -s * 70, s * 20]})}
    return {"idle": clip(hover_p, hover, loop=True), "walk": clip(fly_p, fly, loop=True),
            "roost": clip(roost_p, roost, loop=True), "attack": clip(0.55, bite), "hurt": hurt,
            "death": clip(1.0, death, loop="hold_on_last_frame")}


SPEC = {
    "name": "Living Bat", "name_de": "Lebendige Fledermaus", "faction": "Living",
    "summary": "Neu aufgebaut nach einer echten Fledermaus in Vanilla-Brauntönen: Arm- und Fingerknochen spannen die Flughaut, Fellschicht, Ohren mit hellem Innenohr. Schlägt mit echtem Flügelschlag, schwebt, hängt kopfüber mit eingewickelten Flügeln und beisst mit Giftbiss.",
    "abilities": ["Echter Flügelschlag und Schwebeflug", "Hängt kopfüber an der Decke", "Giftbiss (nachts Blindheit)"],
    "sounds": ["living_bat/ambient", "living_bat/hurt", "living_bat/death"],
    "bones": bones, "clips": clips, "scale": 1.0, "bounds": (2, 1), "density": 4,
    "face_density": {"head:north": 10, "snout:north": 10, "ear_left:north": 8, "ear_right:north": 8},
    "materials": [("*", surface_material(_paint))],
    "min_contrast": (52.5, "dark cave bat: vanilla bat.png itself measures p5-p95 = 52.5; this one must not be flatter"),
}
