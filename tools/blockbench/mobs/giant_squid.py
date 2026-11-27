"""Giant Squid (Architeuthis): long tapered mantle with rhomboid fins, huge glowing eyes,
eight three-part arms and two very long hooked feeding tentacles.

Hitbox 5.80 x 3.20; rendered at 1.6x the body (mantle + head) matches the hitbox, arms and
tentacles trail ~5 blocks further. HD texture (4 texels per model pixel) sampled from the
Codex material study material/giant_squid_materials.png (tiles: 0 mantle top, 1 mantle side,
2 belly, 3 fin, 4 arm top, 5 suckers, 6 hooked club, 7 eye, 8 head skin).
Hostile: telegraphed tentacle grab and an ink burst.
"""
from __future__ import annotations

import math
from pathlib import Path

from umr_mob import Bone, MaterialSheet, box, clip, cycle, death_topple, faces_any, hurt_flinch, kf, mirror, wave

SHEET = Path(__file__).resolve().parents[3] / "Modelle/Blockbench/giant_squid/material/giant_squid_materials.png"
_sheet: MaterialSheet | None = None
ARMS = 8


def sheet() -> MaterialSheet:
    global _sheet
    if _sheet is None:
        _sheet = MaterialSheet(SHEET, grid=3, art_px=9, gap=8)
    return _sheet


def bones() -> list[Bone]:
    b = [Bone("root", None, (0, 0, 0)),
         Bone("body", "root", (0, 10, 0), cubes=[box(-6, 5, -4, 12, 10, 9)]),
         Bone("mantle", "body", (0, 10, -4), cubes=[box(-7, 4, -18, 14, 12, 14)]),
         Bone("mantle_2", "mantle", (0, 10, -18), cubes=[box(-6, 5, -32, 12, 10, 14)]),
         Bone("mantle_3", "mantle_2", (0, 10, -32), cubes=[box(-4, 6, -44, 8, 7, 12)]),
         Bone("mantle_tip", "mantle_3", (0, 10, -44), cubes=[box(-2, 8, -50, 4, 4, 6)]),
         Bone("fin_left", "mantle_3", (4, 10, -38), cubes=[box(4, 10, -46, 9, 0, 14), box(13, 10, -42, 4, 0, 6)]),
         Bone("eye_left", "body", (6, 10, 0), cubes=[box(6, 7, -2, 1, 6, 6)])]
    for i in range(ARMS):
        a = math.radians(22.5 + i * 45)
        x, y = round(3.5 * math.cos(a), 1), round(10 + 3.0 * math.sin(a), 1)
        b.append(Bone(f"arm_{i}", "body", (x, y, 5), cubes=[box(x - 1.5, y - 1.5, 5, 3, 3, 10)]))
        b.append(Bone(f"arm_{i}_mid", f"arm_{i}", (x, y, 15), cubes=[box(x - 1, y - 1, 15, 2, 2, 10)]))
        b.append(Bone(f"arm_{i}_tip", f"arm_{i}_mid", (x, y, 25), cubes=[box(x - 0.5, y - 0.5, 25, 1, 1, 9)]))
    b += [Bone("tentacle_left", "body", (3, 8, 5), rotation=(0, 4, 0), cubes=[box(2, 7, 5, 2, 2, 16)]),
          Bone("tentacle_left_mid", "tentacle_left", (3, 8, 21), cubes=[box(2.5, 7.5, 21, 1, 1, 16)]),
          Bone("tentacle_left_end", "tentacle_left_mid", (3, 8, 37), cubes=[box(2.5, 7.5, 37, 1, 1, 12)]),
          Bone("tentacle_left_club", "tentacle_left_end", (3, 8, 49), cubes=[box(1.5, 7, 49, 3, 2, 8)])]
    return b + mirror(b)


def _apply(p, cube, plan: dict, seed: int, shade_sides: float = 0.25, glow: bool = False):
    s = sheet()
    for face, r in faces_any(cube).items():
        tile = plan.get(face, plan.get("*"))
        if tile is None:
            continue
        fit = tile == 7
        side = face in ("north", "south", "east", "west")
        s.apply(p, r, tile, offset=(seed * 37 + r[0] * 3, seed * 53 + r[1] * 5), fit=fit,
                shade=shade_sides if side and not fit else 0.0, glow=glow and fit)


def paint_mantle(p, cube, name):
    _apply(p, cube, {"up": 0, "down": 2, "*": 1}, seed=len(name))


def paint_head(p, cube, name):
    _apply(p, cube, {"up": 0, "down": 2, "*": 8}, seed=3)


def paint_eye(p, cube, name):
    _apply(p, cube, {"east": 7, "west": 7, "*": 8}, seed=5, glow=True)


def paint_fin(p, cube, name):
    _apply(p, cube, {"*": 3}, seed=7, shade_sides=0)


def paint_arm(p, cube, name):
    if name.endswith("_club"):
        _apply(p, cube, {"up": 4, "*": 6}, seed=11, shade_sides=0.1)
    else:
        _apply(p, cube, {"down": 5, "*": 4}, seed=hash(name) % 97, shade_sides=0.15)


def arm_wave(i: int, amp: float, phase: float):
    a = math.radians(22.5 + i * 45)
    return lambda ph: [-amp * math.sin(a) * wave(ph, phase + i / ARMS), amp * math.cos(a) * wave(ph, phase + i / ARMS), 0]


def clips() -> dict:
    def arms(period: float, amp: float) -> dict:
        out = {}
        for i in range(ARMS):
            out[f"arm_{i}"] = {"rotation": cycle(period, 8, arm_wave(i, amp, 0))}
            out[f"arm_{i}_mid"] = {"rotation": cycle(period, 8, arm_wave(i, amp * 1.2, 0.12))}
            out[f"arm_{i}_tip"] = {"rotation": cycle(period, 8, arm_wave(i, amp * 1.5, 0.24))}
        for side, s in (("left", 1), ("right", -1)):
            out[f"tentacle_{side}"] = {"rotation": cycle(period, 8, lambda ph, s=s: [amp * 0.4 * wave(ph, 0.2), s * amp * 0.3 * wave(ph), 0])}
            out[f"tentacle_{side}_mid"] = {"rotation": cycle(period, 8, lambda ph: [amp * 0.6 * wave(ph, 0.35), 0, 0])}
            out[f"tentacle_{side}_end"] = {"rotation": cycle(period, 8, lambda ph: [amp * 0.8 * wave(ph, 0.5), 0, 0])}
        return out

    fins = lambda period, amp: {
        "fin_left": {"rotation": cycle(period, 8, lambda ph: [0, 0, -amp * wave(ph)])},
        "fin_right": {"rotation": cycle(period, 8, lambda ph: [0, 0, amp * wave(ph)])}}
    idle = arms(4.0, 6)
    idle.update(fins(4.0, 10))
    idle["mantle"] = {"scale": cycle(4.0, 6, lambda ph: [1 + 0.02 * wave(ph), 1 + 0.03 * wave(ph), 1])}
    swim = arms(1.6, 14)
    swim.update(fins(0.8, 28))
    swim["mantle"] = {"scale": cycle(1.6, 8, lambda ph: [1 - 0.07 * wave(ph), 1 - 0.07 * wave(ph), 1 + 0.04 * wave(ph)])}
    swim["mantle_2"] = {"rotation": cycle(1.6, 8, lambda ph: [3 * wave(ph, 0.15), 0, 0])}
    swim["body"] = {"position": cycle(1.6, 8, lambda ph: [0, 0.6 * wave(ph, 0.25), 0])}
    bite = {f"arm_{i}": {"rotation": kf({0: [0, 0, 0], 0.2: arm_wave(i, 30, 0)(0.25), 0.5: [0, 0, 0]})} for i in range(ARMS)}
    bite["body"] = {"position": kf({0: [0, 0, 0], 0.2: [0, 0, -2], 0.35: [0, 0, 3], 0.5: [0, 0, 0]})}
    grab = {"body": {"rotation": kf({0: [0, 0, 0], 0.5: [-6, 0, 0], 0.8: [4, 0, 0], 1.6: [0, 0, 0]})}}
    for side, s in (("left", 1), ("right", -1)):
        grab[f"tentacle_{side}"] = {"rotation": kf({0: [0, 0, 0], 0.5: [-25, s * 165, 0], 0.8: [-30, s * 175, 0],
                                                    1.2: [10, s * 160, 0], 1.6: [0, 0, 0]})}
        grab[f"tentacle_{side}_mid"] = {"rotation": kf({0: [0, 0, 0], 0.5: [10, 0, 0], 0.8: [-25, 0, 0], 1.2: [-40, 0, 0], 1.6: [0, 0, 0]})}
        grab[f"tentacle_{side}_end"] = {"rotation": kf({0: [0, 0, 0], 0.8: [-30, 0, 0], 1.2: [-60, 0, 0], 1.6: [0, 0, 0]})}
    ink = {"mantle": {"scale": kf({0: [1, 1, 1], 0.3: [1.14, 1.14, 0.94], 0.45: [0.86, 0.86, 1.08], 0.9: [1, 1, 1]})},
           "mantle_2": {"scale": kf({0: [1, 1, 1], 0.35: [1.1, 1.1, 0.95], 0.5: [0.9, 0.9, 1.05], 0.9: [1, 1, 1]})},
           "body": {"position": kf({0: [0, 0, 0], 0.45: [0, 0, -3], 0.9: [0, 0, 0]})}}
    for i in range(ARMS):
        ink[f"arm_{i}"] = {"rotation": kf({0: [0, 0, 0], 0.3: arm_wave(i, 35, 0)(0.25), 0.9: [0, 0, 0]})}
    return {"idle": clip(4.0, idle, loop=True), "walk": clip(1.6, swim, loop=True), "attack": clip(0.5, bite),
            "grab": clip(1.6, grab), "ink": clip(0.9, ink), "hurt": hurt_flinch("body", 4),
            "death": death_topple("root", lift=16, roll=180, length=1.6)}


SPEC = {
    "name": "Giant Squid", "name_de": "Riesenkalmar", "faction": "Living", "boss": True, "density": 4,
    "summary": "Abyssischer Riesenkalmar der Walruinen, über zehn Blöcke lang: kündigt Angriffe an, schleudert die Hakententakel nach vorn und hüllt Gegner in Tinte.",
    "abilities": ["Fangtentakel-Griff mit Ankündigung (Reichweite nach vorn)", "Tintenstoss mit Blindheit",
                  "Leuchtende Riesenaugen in der Tiefe", "Hakenkeulen an den Fangtentakeln"],
    "sounds": [], "triggers": ["grab", "ink"],
    "bones": bones, "clips": clips, "scale": 1.6, "bounds": (12, 5),
    "materials": [("mantle", paint_mantle), ("eye_", paint_eye), ("body", paint_head), ("fin_", paint_fin),
                  ("arm_", paint_arm), ("tentacle_", paint_arm)],
}
