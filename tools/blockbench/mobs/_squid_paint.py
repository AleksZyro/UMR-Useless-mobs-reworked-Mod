"""Vanilla-style painter for the giant squid (and its glowing variant), vanilla-plus pass 29.11.2026.

Style of the vanilla squid.png, at 1 texel per model pixel, no noise:
* every big face: a 1 px dark outline, a darker ring and a lighter oval with a highlight in its
  upper (front) corner - exactly how the vanilla squid's body faces are drawn;
* step faces between mantle segments (north/south) flat dark, the belly (down faces) one step
  lighter than the back;
* arms and tentacles flat: lit top, mid sides, dark underside and dark tips, a row of pale sucker
  dots on the side facing the crown axis; clubs with two rows of dots;
* the arm crown (front of the head) carries the vanilla squid's mouth: dark red with a ring of
  white teeth round the beak;
* a simple eye like vanilla: dark rim, white eye with a black 2x2 pupil towards the front; the eye
  glows (glowmask), so the giant's eyes shine in the deep.
The glowing variant swaps the palette to navy and lights a few fixed spots per face and the fin
rims (like the vanilla glow squid's light spots).
"""
from __future__ import annotations

import math

EYE_CENTRE = (10.0, -1.0)  # y, z of the eye on both sides
ARM_AXIS = (0.0, 10.0)  # x, y of the arm crown centre
FIN_RECTS = [(5, 8, 31, 44), (8, 11, 33, 43), (11, 14, 35, 42), (14, 16, 37, 41)]  # left fin (x0, x1, z0, z1)

PALETTES = {
    # Architeuthis red, in the vanilla squid's flat tone steps: outline, dark ring, mid, oval, highlight
    "giant_squid": dict(tones=["#12030a", "#3a0f17", "#7a2e30", "#c45e48", "#ec9474"],
                        sucker="#efc9b4", eye="#f4f1ec", pupil="#111014", glow=False),
    # glowing deep-sea variant: navy body, cyan light spots
    "giant_squid_glow": dict(tones=["#030713", "#0a1834", "#173a68", "#2a6496", "#52a6d2"],
                             sucker="#9ffcff", eye="#dffcff", pupil="#03070f", spot="#7af8ff", glow=True),
}
MOUTH = ["#5c0000", "#701919", "#961717"]
TOOTH = "#ffffff"
BEAK = ["#1c100a", "#3a2416", "#5c3a22"]

NORMALS = {"north": (0, 0, -1), "south": (0, 0, 1), "west": (1, 0, 0), "east": (-1, 0, 0),
           "up": (0, 1, 0), "down": (0, -1, 0)}


def _point(face, i, j, w, h, lo, hi):
    (x0, y0, z0), (x1, y1, z1) = lo, hi
    u, v = (i + 0.5) / w, (j + 0.5) / h
    sx, sy, sz = x1 - x0, y1 - y0, z1 - z0
    return {"north": (x0 + u * sx, y1 - v * sy, z0), "south": (x1 - u * sx, y1 - v * sy, z1),
            "west": (x1, y1 - v * sy, z0 + u * sz), "east": (x0, y1 - v * sy, z1 - u * sz),
            "up": (x1 - u * sx, y1, z0 + v * sz), "down": (x1 - u * sx, y0, z0 + v * sz)}[face]


def painter(mob_id: str):
    c = PALETTES[mob_id]
    T = [c["tones"][k] for k in range(5)]
    glow = c["glow"]

    def hexc(h):
        h = h.lstrip("#")
        return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255

    def tone(k, lit=False):
        col = hexc(T[max(0, min(4, k))])
        return (col, True) if lit else col

    def front_left(face, i, w):
        """Face-local column counted from the face's front (-Z) edge on side faces."""
        return {"west": i, "east": w - 1 - i}.get(face, i)

    def oval(face, i, j, w, h, belly=False):
        """Vanilla squid face: outline, dark ring, mid oval edge, light oval, highlight corner."""
        if i in (0, w - 1) or j in (0, h - 1):
            return tone(0)
        if w < 5 or h < 5:
            return tone(2 + belly)
        dx = (i + 0.5 - w / 2) / (w / 2 - 1)
        dy = (j + 0.5 - h / 2) / (h / 2 - 1)
        r = dx * dx + dy * dy
        if r > 1.0:
            return tone(1)
        if r > 0.62:
            return tone(2 + belly)
        fi = front_left(face, i, w)
        fdx = (fi + 0.5 - w / 2) / (w / 2 - 1)
        if fdx < -0.15 and dy < -0.15 and r < 0.5:
            return tone(4)  # highlight in the upper front corner of the oval
        return tone(3)

    def spot(face, i, j, w, h):
        """Glow variant: a few fixed light spots per big face (vanilla glow squid style)."""
        return glow and w >= 6 and h >= 6 and 1 < i < w - 2 and 1 < j < h - 2 and (i * 5 + j * 3) % 11 == 0

    def eye_face(face, y, z):
        dy, dz = y - EYE_CENTRE[0], z - EYE_CENTRE[1]
        if max(abs(dy), abs(dz)) > 2:
            return tone(0)  # dark rim round the eye
        if -2 <= dz < 0 and -1 <= dy < 1:
            return hexc(c["pupil"]), True  # black pupil, towards the front and a little low
        return hexc(c["eye"]), True

    def mouth(x, y):
        dx, dy = abs(x - ARM_AXIS[0]), abs(y - ARM_AXIS[1])
        m = max(dx, dy)
        if m > 3.5:
            return None
        if m > 2.5:  # ring of teeth: white and red alternating like vanilla
            k = int(math.floor(x + 10)) + int(math.floor(y + 10))
            return hexc(TOOTH if k % 2 == 0 else MOUTH[1])
        return hexc(MOUTH[0] if m < 1.5 else MOUTH[2])

    def limb(name, face, i, j, w, h, p, lo, hi):
        club = name.endswith("_club")
        if face == "north":
            return tone(1)  # the tip
        if face == "south":
            return tone(0)
        cx, cy = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2
        if name.startswith("tentacle_"):
            inner = (0, -1)  # the club's sucker face looks down
        else:
            rx, ry = ARM_AXIS[0] - cx, ARM_AXIS[1] - cy
            inner = (int(math.copysign(1, rx)), 0) if abs(rx) >= abs(ry) else (0, int(math.copysign(1, ry)))
        n = NORMALS[face]
        along = {"west": i, "east": w - 1 - i}.get(face, j)  # 0 at the tip end (-Z)
        if (n[0], n[1]) == inner:
            across = j if face in ("west", "east") else i
            n_across = h if face in ("west", "east") else w
            if club and along % 2 == 0 and across in (0, n_across - 1):
                return hexc(c["sucker"]), glow
            if not club and along % 2 == 0 and across == n_across // 2:
                return hexc(c["sucker"]), glow
            return tone(3)
        if n[1] > 0:
            return tone(3)
        if n[1] < 0:
            return tone(1)
        return tone(2)

    def fin(face, p):
        x, _, z = p
        ax = abs(x)
        inside = lambda a, b: any(x0 <= a < x1 and z0 <= b < z1 for x0, x1, z0, z1 in FIN_RECTS)
        edge = any(not inside(ax + dx, z + dz) for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))
                   if ax + dx >= FIN_RECTS[0][0])
        if edge:
            return (hexc(c["spot"]), True) if glow else tone(0)
        return tone(3 if face == "up" else 2)

    def paint(name, face, i, j, w, h, p, lo, hi):
        x, y, z = p
        if name.startswith("eye_"):
            if NORMALS[face][0] != 0 and (NORMALS[face][0] > 0) == (x > 0):
                return eye_face(face, y, z)
            return tone(0)
        if name.startswith("eyelid_"):
            return tone(0) if face in ("down", "north", "south") else tone(2)
        if name == "beak":
            return hexc(BEAK[2] if face == "up" else BEAK[1] if face == "north" else BEAK[0])
        if name == "siphon":
            if face == "north":
                return tone(0) if 0 < i < w - 1 and 0 < j < h - 1 else tone(1)
            return tone(2 if face != "down" else 1)
        if name.startswith("fin_"):
            return fin(face, p)
        if name.startswith("arm_") or name.startswith("tentacle_"):
            return limb(name, face, i, j, w, h, p, lo, hi)
        # head and mantle
        if face == "north" and name == "body":
            m = mouth(x, y)
            return m if m else tone(1)
        if face in ("north", "south"):
            if name == "mantle_tip" and face == "south":
                return tone(1)
            return tone(1)  # step faces between the segments sit in shadow
        if name == "body" and face in ("west", "east"):  # dark socket round the eye
            if max(abs(y - EYE_CENTRE[0]), abs(z - EYE_CENTRE[1])) < 4.5:
                return tone(1)
        if spot(face, i, j, w, h):
            return hexc(c["spot"]), True
        return oval(face, i, j, w, h, belly=face == "down")

    def material(p, cube, name):
        (x0, y0, z0), (sx, sy, sz) = cube["origin"], cube["size"]
        lo, hi = (x0, y0, z0), (x0 + sx, y0 + sy, z0 + sz)
        for face, uv in cube["uv"].items():
            (u0, v0), (w, h) = uv["uv"], uv["uv_size"]
            w, h = int(abs(w)), int(abs(h))
            for j in range(h):
                for i in range(w):
                    out = paint(name, face, i, j, w, h, _point(face, i, j, w, h, lo, hi), lo, hi)
                    colour, lit = (out if isinstance(out[0], tuple) else (out, False))
                    p.img.putpixel((int(u0) + i, int(v0) + j), colour)
                    if lit:
                        p.glow.putpixel((int(u0) + i, int(v0) + j), colour)

    return material
