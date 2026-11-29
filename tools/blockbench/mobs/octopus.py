"""Octopus: a vanilla-squid relative (VANILLA-PLUS, 29.11.2026; the owner wants every mob to look
like Minecraft). There is no vanilla octopus, so it is built and painted like the vanilla squid:
big plain blocks, flat colours, a dark rim round every face with a lighter rounded centre and one
highlight pixel, a few single pale spots, simple 2-pixel eyes.

Model (faces -Z, model left = +X, ground y = 0):
* body: the chunky head block 10 x 8 x 10 resting on the arm crown (the held-item anchor bone of
  OctopusEntity.umrHeldItemAnchor: the catch is shown in front of the head);
* mantle: the 8 x 7 x 8 sac on top of the head, leaning back;
* eye_left / eye_right: two 3 x 3 x 3 eye bumps on the front corners of the head;
* eight chunky arms arm_<i> (3 x 3 x 4), arm_<i>_mid (2 x 2 x 4) and arm_<i>_tip (2 x 2 x 4)
  radiating from under the head; the tips curl up off the ground at rest.
Texture: 1 texel per model pixel everywhere, rust red like a real octopus in the squid style; the
"_camo" variant has the same UV layout in light greys, the renderer tints it with the colour of
the ground while the octopus camouflages (OctopusEntity.umrRenderTint).
Clips: idle (arms curl slowly, the mantle breathes), walk (crawl: neighbouring arms lift and pull
in turn), swim (mantle first like the vanilla squid, the arms open and snap shut), camo (flat on the
ground, arms spread), attack/grab (front arms reach up and wrap), squeeze, ink (mantle contracts,
arms flick), hurt, death (arms go limp, the body slumps).
Hitbox 1.50 x 1.40.
"""
from __future__ import annotations

import math

from surface import hexc, texels as _texels
from umr_mob import Bone, box, clip, cycle, kf, to_geo_hd, wave

ARMS = 8
SUFFIXES = ("", "_mid", "_tip")
REST_CURL = {"": 0, "_mid": -6, "_tip": -30}  # the tips curl up off the ground


def arm_yaw(i: int) -> float:
    return 22.5 + i * 45


def front_factor(i: int) -> float:
    """+1 for the arms pointing forward (-Z), -1 for the rear arms."""
    return math.cos(math.radians(arm_yaw(i)))


# ------------------------------------------------------------------------------------------ model
def bones() -> list[Bone]:
    b = [Bone("root", None, (0, 0, 0)),
         Bone("body", "root", (0, 4, 0), cubes=[box(-5, 3, -5, 10, 8, 10)]),
         Bone("mantle", "body", (0, 9, 3), rotation=(-18, 0, 0), cubes=[box(-4, 9, -2, 8, 7, 8)]),
         Bone("eye_left", "body", (3.5, 11, -3.5), cubes=[box(2, 10, -5.5, 3, 3, 3)]),
         Bone("eye_right", "body", (-3.5, 11, -3.5), cubes=[box(-5, 10, -5.5, 3, 3, 3)])]
    for i in range(ARMS):
        sway = 6 if i % 2 else -6  # neighbours bend a little to opposite sides
        b += [Bone(f"arm_{i}", "body", (0, 1.5, 0), rotation=(0, arm_yaw(i), 0),
                   cubes=[box(-1.5, 0, -7, 3, 3, 4)]),
              Bone(f"arm_{i}_mid", f"arm_{i}", (0, 1, -7), rotation=(REST_CURL["_mid"], sway, 0),
                   cubes=[box(-1, 0, -11, 2, 2, 4)]),
              Bone(f"arm_{i}_tip", f"arm_{i}_mid", (0, 1, -11), rotation=(REST_CURL["_tip"], sway, 0),
                   cubes=[box(-1, 0, -15, 2, 2, 4)])]
    return b


def post_geo(geo: dict) -> None:
    """Per-face UVs at 1 texel per model pixel (the face painter needs them)."""
    hd = to_geo_hd(bones(), "geometry.octopus", 1, bounds=(3, 2), sizes=(64, 128, 256))
    geo.clear()
    geo.update(hd)


# ---------------------------------------------------------------------------------------- texture
NORMAL = dict(rim="#4e1c13", dark="#6e2a1c", base="#8f3a25", light="#aa5133", high="#c8774f",
              spot="#d99a72", belly="#dcae92", belly_dark="#b98468", sucker="#f4e0cf",
              white="#f2eee6", pupil="#150907", beak="#2a120c")
CAMO = dict(rim="#a4a49e", dark="#b8b8b2", base="#cbcbc5", light="#d9d9d3", high="#e9e9e3",
            spot="#f4f4ee", belly="#e4e4de", belly_dark="#cfcfc9", sucker="#f8f8f4",
            white="#fbfbf8", pupil="#7c7c76", beak="#8a8a84")  # near white: tinted with the ground colour


def _local(cube, p, n):
    """Face-local (i, j, w, h) in pixels: i left->right seen from outside, j top->bottom."""
    (x0, y0, z0), (sx, sy, sz) = cube["origin"], cube["size"]
    if n[2] == -1:
        return int(p[0] - x0), int(y0 + sy - p[1]), sx, sy
    if n[2] == 1:
        return int(x0 + sx - p[0]), int(y0 + sy - p[1]), sx, sy
    if n[0] == 1:
        return int(p[2] - z0), int(y0 + sy - p[1]), sz, sy
    if n[0] == -1:
        return int(z0 + sz - p[2]), int(y0 + sy - p[1]), sz, sy
    return int(p[0] - x0), int(p[2] - z0), sx, sz


def _squid_face(i, j, w, h, salt=0, top=False):
    """The vanilla squid face: dark rim, a lighter rounded centre, one highlight pixel up left,
    a few single pale spots placed on a fixed rhythm."""
    if i in (0, w - 1) or j in (0, h - 1):
        return "rim"
    u, v = (i + 0.5) / w - 0.5, (j + 0.5) / h - 0.5
    if u * u + v * v > 0.16 + (0.03 if top else 0):
        return "dark"
    if i == max(1, w // 4) and j == max(1, h // 4):
        return "high"
    if (i * 3 + j * 5 + salt) % 13 == 0:
        return "spot"
    return "light" if top else "base"


def _body(cube, p, n):
    i, j, w, h = _local(cube, p, n)
    if n[1] == -1:  # under the head: beak in the middle of the arm crown, pale ring round it
        if 4 <= i <= 5 and 4 <= j <= 5:
            return "beak"
        if 3 <= i <= 6 and 3 <= j <= 6:
            return "belly_dark"
        return "belly"
    if n[2] == -1 and j == h - 2 and 3 <= i <= 6:
        return "rim"  # mouth crease above the arm crown, like the squid's face line
    return _squid_face(i, j, w, h, salt=(3 if n[0] else 7), top=n[1] == 1)


def _mantle(cube, p, n):
    i, j, w, h = _local(cube, p, n)
    if n[1] == -1:
        return "dark"
    return _squid_face(i, j, w, h, salt=11 if n[2] else 5, top=n[1] == 1)


def _eye(bone, cube, p, n):
    i, j, w, h = _local(cube, p, n)
    outward = n[0] == (1 if bone.endswith("left") else -1)
    if outward or n[2] == -1:
        # simple squid eye: a white pixel pair with the dark pupil on the inner / front side
        if j == 1:
            if n[2] == -1:
                inner = i == (0 if bone.endswith("left") else 2)
                return "rim" if inner else ("pupil" if i == 1 else "white")
            return "pupil" if i == 0 else "white" if i == 1 else "rim"
        return "light" if j == 0 else "rim"
    if n[1] == 1:
        return "light" if i == 1 and j == 1 else "base"
    return "rim" if n[1] == -1 else "dark"


def _arm(bone, cube, p, n):
    i, j, w, h = _local(cube, p, n)
    seg = "tip" if bone.endswith("_tip") else "mid" if bone.endswith("_mid") else "base"
    if n[1] == -1:  # underside: pale with a row of suckers
        if w == 3:
            return "sucker" if i == 1 and j % 2 == 0 else "belly"
        return "sucker" if (i + j) % 2 == 0 else "belly"
    if n[2] != 0:  # the cut ends
        return "light" if seg == "tip" else "base"
    if n[1] == 1:  # top: lit, the tip a little paler, a dark rim along the edges of the thick base
        if seg == "tip":
            return "high" if j == 0 else "light"
        if w == 3 and i != 1:
            return "base"
        return "light"
    # sides: skin tone, a dark lowest row where the arm meets the ground, one spot per segment
    k = int(bone.split("_")[1])
    if j == h - 1:
        return "dark" if seg != "tip" else "base"
    if i == (k + (1 if n[0] > 0 else 2)) % 4 and seg != "tip":
        return "spot"
    return "base" if seg != "tip" else "light"


def _paint(bone, cube, p, n):
    if bone.startswith("arm_"):
        return _arm(bone, cube, p, n)
    if bone.startswith("eye_"):
        return _eye(bone, cube, p, n)
    if bone == "mantle":
        return _mantle(cube, p, n)
    return _body(cube, p, n)


def painter(colours: dict):
    def material(img_painter, cube, name):
        for tx, ty, point, normal in _texels(cube):
            tone = _paint(name, cube, point, normal)
            if tone is not None:
                img_painter.img.putpixel((tx, ty), hexc(colours[tone]))
    return material


# ------------------------------------------------------------------------------------------ clips
def _arms(out: dict, period: float, steps: int, fn):
    """fn(i, k, phase) -> rotation for segment k (0 base, 1 mid, 2 tip) of arm i."""
    for i in range(ARMS):
        for k, suffix in enumerate(SUFFIXES):
            out.setdefault(f"arm_{i}{suffix}", {})["rotation"] = cycle(period, steps, lambda ph, i=i, k=k: fn(i, k, ph))


def clips() -> dict:
    # ---- idle: the arms curl and uncurl slowly, each a little out of step; the mantle breathes
    P = 4.0
    idle = {"mantle": {"scale": cycle(P, 12, lambda ph: [1 + 0.04 * wave(ph), 1 + 0.05 * wave(ph), 1 + 0.03 * wave(ph)]),
                       "rotation": cycle(P, 12, lambda ph: [2 * wave(ph, 0.2), 0, 0])},
            "body": {"position": cycle(P, 12, lambda ph: [0, 0.2 * wave(ph), 0])}}
    _arms(idle, P, 12, lambda i, k, ph: [(0, -6, -10)[k] * (0.5 + 0.5 * wave(ph, i / ARMS)), 0, 0])

    # ---- walk: crawl. Neighbouring arms alternate: one lifts and reaches while the other is
    # planted and pulls; the body glides low with a small sway
    W = 1.4

    def crawl(i, k, ph):
        o = 0.5 * (i % 2)
        lift = max(0.0, wave(ph, o))
        sweep = 10 * wave(ph, o + 0.25)
        return [(-22, 10, 20)[k] * lift, sweep if k == 0 else 0, 0]

    walk = {"body": {"position": cycle(W, 12, lambda ph: [0, 0.4 + 0.2 * wave(2 * ph), 0]),
                     "rotation": cycle(W, 12, lambda ph: [0, 3 * wave(ph), 1.5 * wave(ph, 0.25)])},
            "mantle": {"rotation": cycle(W, 12, lambda ph: [3 * wave(2 * ph), 4 * wave(ph, 0.2), 0])}}
    _arms(walk, W, 12, crawl)

    # ---- swim: like the vanilla squid, mantle first; the arms trail and open and snap shut
    S = 1.2

    def pulse(ph):
        ph %= 1.0
        return math.sin(math.pi * ph / 0.6) if ph < 0.6 else 0.0  # slow open, quick close

    swim = {"body": {"rotation": cycle(S, 12, lambda ph: [80, 0, 0]),
                     "position": cycle(S, 12, lambda ph: [0, 6 + 0.5 * wave(ph), 0])},
            "mantle": {"rotation": cycle(S, 12, lambda ph: [14, 0, 0]),
                       "scale": cycle(S, 12, lambda ph: [1 + 0.1 * pulse(ph), 1 + 0.08 * pulse(ph), 1])}}
    _arms(swim, S, 12, lambda i, k, ph: [(70 - 35 * pulse(ph), 6 + 10 * pulse(ph), 30 + 10 * pulse(ph))[k], 0, 0])

    # ---- camo: flat on the ground, the arms spread and unroll, a slow breath
    C = 4.0
    camo = {"body": {"scale": cycle(C, 8, lambda ph: [1.1, 0.8 + 0.02 * wave(ph), 1.1]),
                     "position": cycle(C, 8, lambda ph: [0, -0.8, 0])},
            "mantle": {"rotation": cycle(C, 8, lambda ph: [12, 0, 0]),
                       "scale": cycle(C, 8, lambda ph: [1.05, 0.8, 1.05])},
            "eye_left": {"scale": cycle(C, 8, lambda ph: [1, 1.3, 1])},
            "eye_right": {"scale": cycle(C, 8, lambda ph: [1, 1.3, 1])}}
    _arms(camo, C, 8, lambda i, k, ph: [(1, 6, 28 + 3 * wave(ph, i / ARMS))[k], 0, 0])

    # ---- grab: the front arms rise and reach, then slam down and wrap round the prey in front
    G = 0.8
    front = sorted(range(ARMS), key=lambda i: -front_factor(i))[:4]
    grab: dict = {"body": {"rotation": kf({0: [0, 0, 0], 0.25: [-10, 0, 0], 0.45: [8, 0, 0], G: [0, 0, 0]}),
                           "position": kf({0: [0, 0, 0], 0.25: [0, 1, 1], 0.45: [0, 0, -2], G: [0, 0, 0]})}}
    for i in front:
        strong = front_factor(i) > 0.8
        reach, wrap = ((-55, 10, 30), (15, 45, 60)) if strong else ((-30, 6, 20), (8, 30, 45))
        for k, suffix in enumerate(SUFFIXES):
            grab[f"arm_{i}{suffix}"] = {"rotation": kf({0: [0, 0, 0], 0.22 + 0.03 * k: [reach[k], 0, 0],
                                                         0.45 + 0.04 * k: [wrap[k], 0, 0], G: [0, 0, 0]})}

    # ---- squeeze: every arm coils up and in, the mantle swells and holds
    Q = 1.2
    squeeze = {"mantle": {"scale": kf({0: [1, 1, 1], 0.3: [0.9, 1.12, 0.9], 0.9: [0.92, 1.1, 0.92], Q: [1, 1, 1]})},
               "body": {"scale": kf({0: [1, 1, 1], 0.3: [0.94, 1.06, 0.94], 0.9: [0.94, 1.06, 0.94], Q: [1, 1, 1]})}}
    for i in range(ARMS):
        for k, (suffix, a) in enumerate(zip(SUFFIXES, (-30, -45, -50))):
            squeeze[f"arm_{i}{suffix}"] = {"rotation": kf({0: [0, 0, 0], 0.25 + 0.05 * k: [a, 0, 0], 0.9: [a - 5, 0, 0], Q: [0, 0, 0]})}

    # ---- ink: the mantle fills, then contracts hard; the body jolts back and the arms flick
    I = 0.7
    ink = {"mantle": {"scale": kf({0: [1, 1, 1], 0.2: [1.15, 1.12, 1.1], 0.35: [0.82, 0.85, 0.88], I: [1, 1, 1]}),
                      "rotation": kf({0: [0, 0, 0], 0.2: [-8, 0, 0], 0.35: [10, 0, 0], I: [0, 0, 0]})},
           "body": {"position": kf({0: [0, 0, 0], 0.35: [0, 0.5, 1.5], I: [0, 0, 0]})}}
    for i in range(ARMS):
        for k, suffix in enumerate(SUFFIXES):
            ink[f"arm_{i}{suffix}"] = {"rotation": kf({0: [0, 0, 0], 0.18 + 0.03 * k: [(-18, -8, -12)[k], 0, 0],
                                                        0.38 + 0.03 * k: [(10, 8, 16)[k], 0, 0], I: [0, 0, 0]})}

    # ---- hurt: a flinch, the arms twitch in
    hurt = {"body": {"rotation": kf({0: [0, 0, 0], 0.08: [-8, 8, 0], 0.18: [3, -4, 0], 0.3: [0, 0, 0]})},
            "mantle": {"scale": kf({0: [1, 1, 1], 0.08: [0.9, 0.92, 0.9], 0.3: [1, 1, 1]})}}
    for i in range(ARMS):
        for k, suffix in enumerate(SUFFIXES[1:], 1):
            hurt[f"arm_{i}{suffix}"] = {"rotation": kf({0: [0, 0, 0], 0.08 + 0.02 * k: [-10 * k, 0, 0], 0.3: [0, 0, 0]})}

    # ---- death: the arms go limp and flat, the curled tips unroll, the body slumps
    D = 1.2
    death = {"body": {"scale": kf({0: [1, 1, 1], 0.6: [1.08, 0.82, 1.08], D: [1.15, 0.65, 1.15]}),
                      "position": kf({0: [0, 0, 0], D: [0, -0.6, 0]})},
             "mantle": {"rotation": kf({0: [0, 0, 0], D: [30, 0, 0]}),
                        "scale": kf({0: [1, 1, 1], D: [1.1, 0.75, 1.05]})}}
    for i in range(ARMS):
        for k, suffix in enumerate(SUFFIXES):
            limp = (2, 6, 30)[k]
            death[f"arm_{i}{suffix}"] = {"rotation": kf({0: [0, 0, 0], 0.5 + 0.1 * k: [limp * 0.7, 0, 0], D: [limp, 0, 0]})}

    return {"idle": clip(P, idle, loop=True), "walk": clip(W, walk, loop=True), "swim": clip(S, swim, loop=True),
            "camo": clip(C, camo, loop=True), "attack": clip(G, grab), "grab": clip(G, grab),
            "squeeze": clip(Q, squeeze), "ink": clip(I, ink), "hurt": clip(0.3, hurt),
            "death": clip(D, death, loop="hold_on_last_frame")}


SPEC = {
    "name": "Octopus", "name_de": "Oktopus", "faction": "Living",
    "summary": "Ein Verwandter des Minecraft-Tintenfischs: kantiger Kopf mit Mantel, zwei Augen und acht kräftige Arme, die sich einrollen. Kriecht über den Grund, schwimmt mit Schirmstössen und tarnt sich in der Farbe des Untergrunds.",
    "abilities": ["Tarnung: Farbe des Untergrunds, flach angelegt", "Tentakelgriff mit Würgen",
                  "Tintenwolke", "Hinterhalt aus der Tarnung"],
    "sounds": ["octopus/ambient", "octopus/grab", "octopus/squeeze", "octopus/ink", "octopus/camouflage"],
    "triggers": ["grab", "squeeze", "ink"],
    "bones": bones, "clips": clips, "scale": 1.0, "bounds": (3, 2), "density": 1,
    "post_geo": post_geo,
    "materials": [("*", painter(NORMAL))],
    "texture_variants": {"_camo": [("*", painter(CAMO))]},
}
