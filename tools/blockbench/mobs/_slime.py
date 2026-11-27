"""Shared jelly-cube slime: one 16x14x16 body (same footprint as the old models, so the
renderer's size scaling and the King Slime crown placement stay valid) painted as layered
jelly with an inner core, big eyes and a mouth. Clip contract: idle, jump, death.
"""
from __future__ import annotations

from umr_mob import Bone, box, clip, cycle, kf, wave


def bones() -> list[Bone]:
    return [Bone("root", None, (0, 0, 0)),
            Bone("body", "root", (0, 7, 0), cubes=[box(-8, 0, -8, 16, 14, 16)])]


def painter(ramp: list[str], core: str, eye: str, eye_glow: bool, sparkle: str | None = None):
    """ramp dark -> light (5). Outer rim lighter, inner core darker square, face on north."""
    def paint(p, cube, name):
        f = p.shade(cube, ramp)
        for key, r in f.items():
            x0, y0, w, h = r
            # jelly rim: 1 px light frame, darker inner core block
            for dy in range(h):
                for dx in range(w):
                    if dx in (0, w - 1) or dy in (0, h - 1):
                        p.px(r, dx, dy, ramp[4] if key != "down" else ramp[2])
                    elif 3 <= dx < w - 3 and 3 <= dy < h - 3 and key != "up":
                        p.px(r, dx, dy, core)
            if sparkle:
                p.speckle(r, [sparkle], every=4, seed=x0)
            for dx, dy in ((2, 1), (3, 1), (2, 2)):  # glossy highlight
                p.px(r, dx, dy, "#ffffff")
        r = f["north"]
        w, h = r[2], r[3]
        for ex in (3, w - 6):  # big eyes
            for oy in range(3):
                for ox in range(3):
                    p.px(r, ex + ox, 4 + oy, eye, glow=eye_glow)
            p.px(r, ex, 4, "#ffffff", glow=eye_glow)
        for dx in range(w // 2 - 2, w // 2 + 2):
            p.px(r, dx, 10, ramp[0])  # mouth
    return paint


def clips() -> dict:
    """Jelly physics: volume-preserving squash/stretch (x*y*z ~ 1) with a damped wobble after
    every impact, plus a slow wobble lean so the cube never looks rigid."""
    def vol(y: float) -> list[float]:
        side = round((1 / y) ** 0.5, 3)
        return [side, y, side]

    idle = {"body": {"scale": cycle(2.0, 12, lambda ph: vol(1 - 0.05 * wave(ph) - 0.015 * wave(ph, 0.33) * wave(2 * ph))),
                     "rotation": cycle(2.0, 12, lambda ph: [1.5 * wave(ph, 0.25), 0, 1.5 * wave(ph)])}}
    jump = {"body": {"scale": kf({0: vol(1), 0.08: vol(0.72), 0.14: vol(0.66), 0.22: vol(1.3), 0.32: vol(1.08),
                                  0.4: vol(0.8), 0.44: vol(0.88), 0.47: vol(1.06), 0.5: vol(1)}),
                     "rotation": kf({0: [0, 0, 0], 0.14: [-4, 0, 0], 0.22: [6, 0, 0], 0.4: [-3, 0, 0], 0.5: [0, 0, 0]})}}
    death = {"body": {"scale": kf({0: vol(1), 0.15: vol(1.15), 0.35: vol(0.6), 0.6: [1.6, 0.25, 1.6], 0.85: [1.8, 0.1, 1.8], 1.0: [1.9, 0.04, 1.9]}),
                      "rotation": kf({0: [0, 0, 0], 0.15: [0, 0, 4], 0.35: [0, 0, -3], 0.6: [0, 0, 0]})}}
    return {"idle": clip(2.0, idle, loop=True), "jump": clip(0.5, jump, loop=True),
            "death": clip(1.0, death, loop="hold_on_last_frame")}
