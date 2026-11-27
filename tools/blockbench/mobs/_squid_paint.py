"""Surface painting for every squid on the giant_squid skeleton (V2 rules, docs/UMR_V2_PLAN.md).

Natural reference (Architeuthis dux / Loligo): dark dorsal mantle fading to a pale silvery belly,
scattered chromatophore dots, thin fins with darker veins and rim, arms with a darker outer
(aboral) side and two rows of pale ringed suckers on the side facing the mouth, feeding clubs
with larger suckers and hooks, a dark beak in a pink buccal ring.

The eye has its own identity instead of a texture tile: a deep, ender-pearl-teal iris with radial
striations, a silvery reflecting tapetum ring (deep-sea squid eyes shine), a separate pupil plane
(can dilate) and a separate corneal glint, framed by a dark socket ring and a pale skin fold.
"""
from __future__ import annotations

import math

from surface import cell_spots, hash01, hexc, surface_material

ARM_AXIS = (0.0, 10.0)  # x, y of the arm crown centre in model space
EYE_CENTRE = (10.0, -1.0)  # y, z of the eye on both sides

PALETTES = {
    # Architeuthis: deep red-brown back, pink flanks, silvery-pink belly
    "giant_squid": dict(top="#5e1e24", mid="#8a3236", light="#a85048", flank="#c4776c", belly="#e2cbc4",
                        belly_shade="#c8aca6", chromo="#3e1016", chromo_halo="#6a222a", fin="#b0605a",
                        fin_edge="#5e1e24", sucker="#ecdcd4", sucker_core="#7a3a3a", buccal="#d88f86",
                        glow_spots=False),
    # vanilla squid blues, real squid build
    "living_squid": dict(top="#122737", mid="#223b4d", light="#385265", flank="#406078", belly="#708899",
                         belly_shade="#546d80", chromo="#0b1a26", chromo_halo="#1a3346", fin="#385265",
                         fin_edge="#122737", sucker="#a8bac6", sucker_core="#701919", buccal="#961717",
                         glow_spots=False),
    # abyssal glowing Leviathan: deep blue skin, bioluminescent photophores, suckers and fin rims
    "giant_squid_glow": dict(top="#0b1630", mid="#12244a", light="#1d3a6a", flank="#2a5a8a", belly="#5f8fb8",
                             belly_shade="#3f6f98", chromo="#7af8ff", chromo_halo="#3ad0e8", fin="#1d3a6a",
                             fin_edge="#7af8ff", sucker="#b8fff2", sucker_core="#12244a", buccal="#3a6fa0",
                             glow_spots=True),
    # vanilla glow squid teals with glowing photophores
    "living_glow_squid": dict(top="#095656", mid="#126d6e", light="#227f80", flank="#2f9799", belly="#3ab5b2",
                              belly_shade="#32a1a1", chromo="#80ffc0", chromo_halo="#54dd99", fin="#288c8d",
                              fin_edge="#095656", sucker="#a5ffcc", sucker_core="#126d6e", buccal="#4fc2a9",
                              glow_spots=True),
}
IRIS = ["#032620", "#063931", "#0b4d42", "#105e51", "#1b7b6b", "#258474", "#2ccdb1", "#8cf4e2"]  # ender pearl
TAPETUM, TAPETUM_DARK, PUPIL, GLINT = "#cfe9e2", "#8fb3ac", "#030707", "#f2fffb"
COLLAR, COLLAR_DARK = "#e0b84e", "#a87a24"


def _snap(p):
    return tuple(math.floor(c) + 0.5 for c in p)


def _skin(c: dict, p, n, lo: float, hi: float, chromo_density: float = 0.55):
    """Dorsal-to-ventral gradient with wobbling borders and pixel-sized chromatophores."""
    x, y, z = p
    if n[1] < 0:
        base = c["belly"] if abs(x) < 4 else c["belly_shade"]
    elif n[1] > 0:
        base = c["top"] if abs(x) < 3 + 0.6 * math.sin(z * 0.4) else c["mid"]
    else:
        t = (y - lo) / max(1e-6, hi - lo) + 0.06 * math.sin(z * 0.7 + y)
        base = c["belly"] if t < 0.18 else c["flank"] if t < 0.36 else c["light"] if t < 0.62 else c["mid"] if t < 0.86 else c["top"]
    s = _snap(p)
    d, cid = cell_spots(s, 2.1, jitter=0.35, salt=11)
    dens = chromo_density * (0.4 if n[1] < 0 else 1.0)
    if hash01(cid, 3) < dens:
        if d < 0.22:
            return hexc(c["chromo"]), c["glow_spots"]
        if d < 0.34 and not c["glow_spots"]:
            return hexc(c["chromo_halo"])
    return hexc(base)


def _eye_face(c: dict, y: float, z: float):
    """Iris painted on the outer eye face: dark rim, tapetum ring, striated pearl-teal iris."""
    dy, dz = y - EYE_CENTRE[0], z - EYE_CENTRE[1]
    r = math.hypot(dy, dz) / 3.0
    ang = math.atan2(dy, dz)
    if r > 0.93:
        return hexc(c["top"])
    if r > 0.84:
        return hexc(IRIS[0])
    if r > 0.72:
        return (hexc(TAPETUM if math.sin(ang * 6) > -0.2 else TAPETUM_DARK), True)
    if r > 0.56:  # striated pearl-teal iris: alternating radial rays with bright tips
        ray = int((ang + math.pi) / (2 * math.pi) * 18) % 2
        if r > 0.66:
            return (hexc(IRIS[6] if ray else IRIS[3]), bool(ray))
        return hexc(IRIS[4] if ray else IRIS[2])
    if r > 0.44:  # gold collarette around the pupil: the Leviathan's own mark
        return (hexc(COLLAR if int((ang + math.pi) * 3) % 2 else COLLAR_DARK), True)
    return hexc(PUPIL)


def painter(mob_id: str):
    c = PALETTES[mob_id]

    def paint(bone: str, p, n):
        x, y, z = p
        ax = abs(x)
        if bone.startswith("pupil_"):
            r = math.hypot(y - EYE_CENTRE[0], z - EYE_CENTRE[1])
            return None if r > 1.3 else hexc(PUPIL if r < 1.1 else IRIS[1])
        if bone.startswith("glint_"):
            return hexc(GLINT), True
        if bone.startswith("eyelid_"):
            return hexc(c["top"] if n[1] >= 0 else c["mid"])
        if bone.startswith("eye_"):
            if n[0] != 0 and (n[0] > 0) == (x > 0):
                return _eye_face(c, y, z)
            return hexc(c["mid"])
        if bone == "beak":
            return hexc("#4a3a30") if n[2] < 0 and y > 11.0 else hexc("#1b1310")
        if bone == "siphon":
            return hexc(c["belly"] if n[1] <= 0 else c["flank"])
        if bone == "body":
            if n[2] < 0:  # arm crown base: pink buccal membrane around the beak
                return hexc(c["buccal"] if math.hypot(x, y - 10) < 2.6 else c["light"])
            if n[0] != 0:  # eye socket on the head sides: dark ring and pale fold
                r = math.hypot(y - EYE_CENTRE[0], z - EYE_CENTRE[1])
                if 3.0 <= r < 3.7:
                    return hexc(c["top"])
                if 3.7 <= r < 4.3:
                    return hexc(c["flank"])
            return _skin(c, p, n, 5, 15)
        if bone.startswith("mantle"):
            tip = bone == "mantle_tip"
            out = _skin(c, p, n, 4, 16, 0.65 if not tip else 0.8)
            if tip and n[1] >= 0 and len(out) == 4:
                return hexc(c["top"])
            return out
        if bone.startswith("fin_"):
            edge = ax > 15.5 or z < 33.6 or z > 46.4
            vein = int(ax) % 3 == 0
            if edge:
                return hexc(c["fin_edge"]), c["glow_spots"]
            return hexc(c["top"] if vein else c["fin"])
        if bone.startswith("arm_") or bone.startswith("tentacle_"):
            club = bone.endswith("_club")
            if bone.startswith("tentacle_"):
                inner = n[1] < 0 or (n[0] != 0 and (n[0] > 0) != (x > 0))
            else:
                rx, ry = x - ARM_AXIS[0], y - ARM_AXIS[1]
                rl = math.hypot(rx, ry) or 1.0
                inner = (n[0] * rx + n[1] * ry) / rl < -0.5
            if inner and n[2] == 0:  # sucker side: rows of pale ringed suckers
                pitch = 1.5 if club else 1.0
                fz = (z / pitch) % 1.0
                across = (y if n[0] != 0 else x) * (1 if not club else 0.75)
                fa = (across * 2) % 1.0
                rr = math.hypot(fz - 0.5, fa - 0.5)
                if rr < 0.22:
                    return (hexc(c["sucker_core"] if not club else "#2a1a18"), c["glow_spots"])
                if rr < 0.42:
                    return hexc(c["sucker"]), c["glow_spots"]
                return hexc(c["belly_shade"])
            if n[2] != 0:
                return hexc(c["light"] if not c["glow_spots"] else c["chromo_halo"]), c["glow_spots"] and n[2] < 0
            return _skin(c, p, n, 4, 16, 0.45)
        return hexc(c["mid"])

    return surface_material(paint)
