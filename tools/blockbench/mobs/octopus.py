"""Octopus (V2 rules, docs/UMR_V2_PLAN.md), after the common octopus (Octopus vulgaris).

Build (faces -Z, left = +X, ground y = 0): a head with the eyes on its upper sides (golden iris,
horizontal bar pupil, a papilla "horn" above each eye), the mantle sac lying back over the body,
an interbrachial web joining the arm bases, eight four-part arms with two rows of suckers, six
skin papillae on the mantle that rise when it camouflages, and a siphon.
Skin: red-brown with the pale reticulated net and darker mottling of a resting octopus, paler
underside. Camouflage: a neutral "_camo" texture variant that the renderer tints towards the
colour of the block underneath while the papillae rise and the body flattens (see OctopusEntity).
Motion like the real animal: crawling by a metachronal wave round the arms (front arms reach and
pull, rear arms push, the body glides with hardly any bob), swimming by web strokes, grab with the
front arm pair, squeeze, ink with a mantle contraction.
Hitbox 1.50 x 1.40.
"""
from __future__ import annotations

import math

from surface import hash01, hexc, surface_material
from umr_mob import Bone, box, clip, cycle, death_topple, hurt_flinch, kf, mirror, wave

ARMS = 8
SEGMENTS = (("", 3, 2, 6), ("_mid", 2, 2, 5), ("_end", 2, 1, 4), ("_tip", 1, 1, 3))  # suffix, width, height, length
REST_CURL = {"": 0, "_mid": -4, "_end": -10, "_tip": -32}
PAPILLAE = ((-2, 1.5), (2, 1.5), (0, 3.5), (-2, 5.5), (2, 5.5), (0, 7.5))

NORMAL = dict(dark="#4e2219", brown="#6e3424", rust="#80402c", light="#9a5436", net="#b4704e",
              belly="#c08a68", web="#9c5a3e", sucker="#f0dcc8", rim="#c99a78")
CAMO = dict(dark="#b4b4ae", brown="#d2d2cc", rust="#dcdcd6", light="#e8e8e2", net="#f4f4ee",
            belly="#e6e6e0", web="#d0d0ca", sucker="#f4f4f0", rim="#c8c8c2")  # near white: the renderer multiplies in the ground colour
EYE, EYE_DARK, PUPIL = "#d8b450", "#9c7a2a", "#120c08"


def arm_yaw(i: int) -> float:
    return 22.5 + i * 45


def front_factor(i: int) -> float:
    """+1 for the arms pointing forward (-Z after their yaw), -1 for the rear arms."""
    return -math.cos(math.radians(arm_yaw(i)))


def bones() -> list[Bone]:
    b = [Bone("root", None, (0, 0, 0)),
         Bone("body", "root", (0, 4, 0), cubes=[box(-4, 2, -4, 8, 5, 7)]),
         Bone("web", "body", (0, 1.5, 0), cubes=[box(-6, 1, -6, 12, 1, 12)]),
         Bone("mantle", "body", (0, 6, 2), rotation=(18, 0, 0), cubes=[box(-4, 4, 2, 8, 6, 7)]),
         Bone("mantle_tip", "mantle", (0, 7, 9), cubes=[box(-3, 4.5, 9, 6, 4, 3)]),
         Bone("siphon", "body", (-4, 4, 1), rotation=(0, 0, 20), cubes=[box(-5, 3, 0, 1, 2, 2)])]
    for k, (px, pz) in enumerate(PAPILLAE):
        b.append(Bone(f"papilla_{k}", "mantle", (px, 9.5, 2 + pz), cubes=[box(px - 0.5, 9.5, 1.5 + pz, 1, 1, 1)]))
    left = [Bone("eye_left", "body", (3.5, 7, -1), cubes=[box(2.5, 6, -2.5, 2, 2, 3)]),
            Bone("eye_horn_left", "eye_left", (3.5, 7.5, -1), cubes=[box(3, 7.5, -1.5, 1, 1, 1)])]
    for i in range(ARMS):
        z, parent = -3.0, "body"
        for suffix, w, h, length in SEGMENTS:
            name = f"arm_{i}{suffix}"
            rot = (REST_CURL[suffix], arm_yaw(i) if not suffix else 0, 0)
            b.append(Bone(name, parent, (0, 2, z), rotation=rot, cubes=[box(-w / 2, 1, z - length, w, h, length)]))
            parent, z = name, z - length
    return b + left + mirror(left)


# ---------------------------------------------------------------- texture
def _voronoi_edge(p, cell: float, salt: int) -> float:
    """Distance between the nearest and second-nearest jittered centre: small on the net lines."""
    q = [c / cell for c in p]
    base = [math.floor(c) for c in q]
    ds = []
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                k = (base[0] + dx, base[1] + dy, base[2] + dz)
                c = [k[j] + 0.5 + (hash01(k[0], k[1], k[2], j, salt) - 0.5) * 0.8 for j in range(3)]
                ds.append(math.dist(q, c))
    ds.sort()
    return ds[1] - ds[0]


def _skin(c, p, n):
    s = tuple(math.floor(v * 2) / 2 + 0.25 for v in p)  # half-pixel grid: crisp, Minecraft-sized marks
    if n[1] < 0:
        return hexc(c["belly"])
    if _voronoi_edge(s, 3.0, 3) < 0.08:
        return hexc(c["net"])  # reticulated net, only a little paler than the skin
    k = hash01(math.floor(s[0]), math.floor(s[1]), math.floor(s[2]), 4)  # mottling in whole pixels
    return hexc(c["dark"] if k < 0.1 else c["brown"] if k < 0.62 else c["rust"] if k < 0.94 else c["light"])


def painter(c: dict):
    def paint(bone, p, n):
        x, y, z = p
        ax = abs(x)
        if bone.startswith("eye_horn"):
            return hexc(c["light"] if n[1] > 0 else c["rust"])
        if bone.startswith("eye_"):
            if n[0] != 0 and (n[0] > 0) == (x > 0) or n[1] > 0:  # golden iris, horizontal bar pupil
                if abs(y - 7.0) < 0.3 and -2.4 < z < -0.6 or (n[1] > 0 and abs(z + 1.5) < 0.3 and abs(ax - 3.5) < 0.6):
                    return hexc(PUPIL)
                return hexc(EYE if abs(y - 7.0) < 0.75 else EYE_DARK)
            return _skin(c, p, n)
        if bone.startswith("papilla"):
            return hexc(c["light"] if n[1] > 0 else c["brown"])
        if bone == "web":  # scalloped web between the arm bases
            ang = math.atan2(x, z)
            r = math.hypot(x, z)
            if r > 5.2 + 0.9 * math.cos(ang * 8):
                return None
            return hexc(c["belly"]) if n[1] < 0 else hexc(c["web"] if hash01(math.floor(x), math.floor(z), 6) < 0.7 else c["brown"])
        if bone == "siphon":
            return hexc(c["belly"])
        if bone.startswith("arm_"):
            seg = next((sf for sf, *_ in reversed(SEGMENTS) if sf and bone.endswith(sf)), "")
            w = next(sw for sf, sw, *_ in SEGMENTS if sf == seg)
            if n[1] < 0:  # sucker rows, larger near the arm base
                pitch = 1.0 if w > 1 else 0.75
                fz = ((-z) / pitch) % 1.0
                cols = (-0.5, 0.5) if w >= 2 else (0.0,)
                for cx in cols:
                    rr = math.hypot(fz - 0.5, (x - cx) * (1.2 if w >= 2 else 1.6))
                    if rr < 0.22:
                        return hexc(c["rim"])
                    if rr < 0.42:
                        return hexc(c["sucker"])
                return hexc(c["belly"])
            if seg == "_tip" and n[2] < 0:
                return hexc(c["light"])
            return _skin(c, p, n)
        if bone == "mantle" or bone == "mantle_tip":
            if n[1] > 0 and hash01(math.floor(x), math.floor(z), 7) < 0.06:
                return hexc(c["net"])  # a few pale display spots on top
            return _skin(c, p, n)
        return _skin(c, p, n)

    return surface_material(paint)


# ---------------------------------------------------------------- animation
def _arm(out: dict, i: int, period: float, fn_base, fn_mid, fn_end, fn_tip):
    for suffix, fn in (("", fn_base), ("_mid", fn_mid), ("_end", fn_end), ("_tip", fn_tip)):
        out[f"arm_{i}{suffix}"] = {"rotation": cycle(period, 16, fn)}


def clips() -> dict:
    idle = {"mantle": {"scale": cycle(3.0, 12, lambda ph: [1 + 0.05 * wave(ph), 1 + 0.06 * wave(ph), 1 + 0.03 * wave(ph)])},
            "siphon": {"rotation": cycle(3.0, 12, lambda ph: [0, 0, 6 * wave(ph, 0.4)])}}
    for i in range(ARMS):
        ph0 = i / ARMS
        _arm(idle, i, 6.0, lambda ph, o=ph0: [2 * wave(ph, o), 4 * wave(ph, o + 0.2), 0],
             lambda ph, o=ph0: [-5 * wave(ph, o + 0.1), 0, 0], lambda ph, o=ph0: [-8 * wave(ph, o + 0.2), 0, 0],
             lambda ph, o=ph0: [-14 * wave(ph, o + 0.3), 0, 0])

    # Crawl: a metachronal wave runs round the arms; the front arms reach out and pull, the rear
    # arms push; the body glides (real octopuses hardly bob) and the mantle sways behind.
    period = 1.6
    walk = {"body": {"position": cycle(period, 16, lambda ph: [0, 0.25 + 0.12 * wave(2 * ph), 0]),
                     "rotation": cycle(period, 16, lambda ph: [-3 + 1.5 * wave(2 * ph), 4 * wave(ph), 0])},
            "mantle": {"rotation": cycle(period, 16, lambda ph: [5 * wave(ph, 0.3), -5 * wave(ph, 0.35), 0]),
                       "scale": cycle(period, 16, lambda ph: [1, 1 + 0.03 * wave(2 * ph), 1])}}
    for i in range(ARMS):
        f, o = front_factor(i), i / ARMS
        reach = max(0.0, f)
        _arm(walk, i, period,
             lambda ph, o=o, f=f, r=reach: [-(6 + 10 * r) * max(0.0, wave(ph, o)) + 5 * max(0.0, -f) * max(0.0, wave(ph, o + 0.5)),
                                           12 * wave(ph, o + 0.25), 0],
             lambda ph, o=o, r=reach: [(10 + 8 * r) * wave(ph, o + 0.12), 0, 0],
             lambda ph, o=o: [16 * wave(ph, o + 0.24), 0, 0],
             lambda ph, o=o: [-10 + 24 * wave(ph, o + 0.36), 0, 0])

    # Swim: web strokes like an umbrella; arms sweep down together (power stroke) and open again.
    sp = 0.9
    swim = {"mantle": {"scale": cycle(sp, 12, lambda ph: [1 - 0.08 * max(0.0, wave(ph)), 1, 1 + 0.06 * max(0.0, wave(ph))])},
            "body": {"position": cycle(sp, 12, lambda ph: [0, 1.0 * max(0.0, wave(ph, 0.15)), 0])},
            "web": {"scale": cycle(sp, 12, lambda ph: [1 - 0.12 * max(0.0, wave(ph)), 1, 1 - 0.12 * max(0.0, wave(ph))])}}
    for i in range(ARMS):
        _arm(swim, i, sp, lambda ph: [-(18 + 36 * max(0.0, wave(ph))) + 10, 0, 0],
             lambda ph: [-8 * wave(ph, 0.1), 0, 0], lambda ph: [-6 * wave(ph, 0.2), 0, 0],
             lambda ph: [14 - 10 * wave(ph, 0.3), 0, 0])

    # Camouflage: flatten onto the ground, spread the arms, raise papillae and eye horns.
    camo = {"body": {"scale": cycle(4.0, 8, lambda ph: [1.08, 0.82, 1.08]),
                     "position": cycle(4.0, 8, lambda ph: [0, -0.6, 0])},
            "mantle": {"rotation": cycle(4.0, 8, lambda ph: [-12, 0, 0]),
                       "scale": cycle(4.0, 8, lambda ph: [1.05, 0.85 + 0.02 * wave(ph), 1])}}
    for k in range(len(PAPILLAE)):
        camo[f"papilla_{k}"] = {"scale": cycle(4.0, 8, lambda ph, k=k: [1.6, 2.8 + 0.3 * wave(ph, k / 6), 1.6])}
    for side in ("left", "right"):
        camo[f"eye_horn_{side}"] = {"scale": cycle(4.0, 8, lambda ph: [1.3, 2.4, 1.3])}
    for i in range(ARMS):
        _arm(camo, i, 4.0, lambda ph: [3, 0, 0], lambda ph: [3, 0, 0], lambda ph: [6, 0, 0],
             lambda ph, o=i / ARMS: [18 + 4 * wave(ph, o), 0, 0])

    grab: dict = {"body": {"rotation": kf({0: [0, 0, 0], 0.25: [-10, 0, 0], 0.5: [6, 0, 0], 0.8: [0, 0, 0]}),
                           "position": kf({0: [0, 0, 0], 0.25: [0, 0, 1], 0.5: [0, 0, -2], 0.8: [0, 0, 0]})}}
    for i in (2, 3, 4, 5):  # the front arm pairs shoot out and wrap
        strong = i in (3, 4)
        grab[f"arm_{i}"] = {"rotation": kf({0: [0, 0, 0], 0.25: [-35 if strong else -20, 0, 0], 0.5: [-8, 0, 0], 0.8: [0, 0, 0]})}
        grab[f"arm_{i}_mid"] = {"rotation": kf({0: [0, 0, 0], 0.25: [8, 0, 0], 0.5: [-35, 0, 0], 0.8: [0, 0, 0]})}
        grab[f"arm_{i}_end"] = {"rotation": kf({0: [0, 0, 0], 0.25: [10, 0, 0], 0.5: [-55, 0, 0], 0.8: [0, 0, 0]})}
        grab[f"arm_{i}_tip"] = {"rotation": kf({0: [0, 0, 0], 0.25: [30, 0, 0], 0.5: [-60, 0, 0], 0.8: [0, 0, 0]})}
    squeeze = {"mantle": {"scale": kf({0: [1, 1, 1], 0.3: [0.9, 1.1, 0.9], 0.9: [0.92, 1.08, 0.92], 1.2: [1, 1, 1]})}}
    for i in range(ARMS):
        for suffix, a in (("_mid", -40), ("_end", -55), ("_tip", -65)):
            squeeze[f"arm_{i}{suffix}"] = {"rotation": kf({0: [0, 0, 0], 0.3: [a, 0, 0], 0.9: [a - 5, 0, 0], 1.2: [0, 0, 0]})}
    ink = {"mantle": {"scale": kf({0: [1, 1, 1], 0.2: [1.15, 1.12, 1.1], 0.35: [0.82, 0.85, 0.9], 0.7: [1, 1, 1]}),
                      "rotation": kf({0: [0, 0, 0], 0.2: [10, 0, 0], 0.7: [0, 0, 0]})},
           "siphon": {"rotation": kf({0: [0, 0, 0], 0.2: [0, 0, 35], 0.5: [0, 0, 30], 0.7: [0, 0, 0]})}}
    for i in range(ARMS):
        ink[f"arm_{i}"] = {"rotation": kf({0: [0, 0, 0], 0.2: [-20, 0, 0], 0.4: [25, 0, 0], 0.7: [0, 0, 0]})}
    hurt = hurt_flinch("body", 10)
    death = {"body": {"scale": kf({0: [1, 1, 1], 0.6: [1.1, 0.8, 1.1], 1.2: [1.2, 0.6, 1.2]})},
             "mantle": {"rotation": kf({0: [0, 0, 0], 1.2: [-25, 0, 0]})}}
    for i in range(ARMS):
        death[f"arm_{i}"] = {"rotation": kf({0: [0, 0, 0], 1.2: [6, 0, 0]})}
        death[f"arm_{i}_tip"] = {"rotation": kf({0: [0, 0, 0], 1.2: [30, 0, 0]})}
    return {"idle": clip(6.0, idle, loop=True), "walk": clip(period, walk, loop=True), "swim": clip(sp, swim, loop=True),
            "camo": clip(4.0, camo, loop=True), "attack": clip(0.8, grab), "grab": clip(0.8, grab),
            "squeeze": clip(1.2, squeeze), "ink": clip(0.7, ink), "hurt": hurt,
            "death": clip(1.2, death, loop="hold_on_last_frame")}


SPEC = {
    "name": "Octopus", "name_de": "Oktopus", "faction": "Living",
    "summary": "Gemeiner Krake im Minecraft-Stil: kriecht mit einer Wellenbewegung über die Arme, schwimmt mit Schirmstössen und tarnt sich wie in echt, die Haut nimmt die Farbe des Untergrunds an und Hautwarzen richten sich auf.",
    "abilities": ["Echte Tarnung: Farbe des Untergrunds, aufgerichtete Papillen, flach angelegt", "Tentakelgriff mit Würgen",
                  "Tintenwolke", "Hinterhalt aus der Tarnung"],
    "sounds": ["octopus/ambient", "octopus/grab", "octopus/squeeze", "octopus/ink", "octopus/camouflage"],
    "triggers": ["grab", "squeeze", "ink"],
    "bones": bones, "clips": clips, "scale": 1.0, "bounds": (3, 2), "density": 2,
    "materials": [("*", painter(NORMAL))],
    "texture_variants": {"_camo": [("*", painter(CAMO))]},
}
