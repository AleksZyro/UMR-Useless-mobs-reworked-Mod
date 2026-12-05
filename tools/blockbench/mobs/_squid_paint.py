"""Hand-designed pixel painter for every squid on the giant_squid skeleton (third pass).

No per-texel noise: every face is painted from its own texel grid (face-local i/j, known face size
and texel density), so markings are placed deliberately:

* skin: posterised dorsal-to-ventral bands from one 8-step ramp per species (dark back, pale belly),
  lit up-faces with a lighter rim, darker step faces where a narrower mantle segment meets a wider one;
* chromatophores: one small 1-4 px cluster per lattice cell (cell, offset and stamp picked once per
  cell, not per texel), denser on the back, sparse on the flanks, none on the belly;
* fins: rhomboid planes with a dark rim and fine transverse muscle lines;
* eye: socket ring, silvery iris ring with radial striations, dark pupil plane, bright corneal glint;
* arms: red aboral side, pale protective membrane along the oral edge, two alternating rows of
  ringed suckers (pale ring, dark cup) that shrink towards the arm tips;
* feeding clubs: keel on top, large ringed suckers on the manus, small ones on carpus and dactylus,
  hooks along the club margins.

Glow palettes (glow squids) turn the chromatophores into photophores and add bioluminescent lines.
"""
from __future__ import annotations

import math
import zlib

from surface import hash01, hexc

EYE_CENTRE = (10.0, -1.0)  # y, z of the eye on both sides
ARM_AXIS = (0.0, 10.0)  # x, y of the arm crown centre

# ramp: 0 darkest .. 7 palest (8 steps, back -> belly)
PALETTES = {
    # Architeuthis dux: deep red-maroon back, red flanks, pink-cream belly
    "giant_squid": dict(
        ramp=["#2c0a10", "#4c131b", "#6a1f25", "#87302f", "#a5473f", "#c6776b", "#dcb0a4", "#efd9cf"],
        buccal="#d99a90", sucker="#f1e2d8", sucker_rim="#d2b2a6", sucker_core="#5a1c22",
        hook="#2a1410", hook_tip="#f4ead8",
        iris=["#140508", "#c3cdd0", "#8a9aa1", "#3c4c55"], pupil="#040607", glint="#ffffff", glint2="#cfe4ec",
        glow=False),
    # glowing deep-sea variant of the giant squid (25 % of spawns): navy skin, cyan photophores
    "giant_squid_glow": dict(
        ramp=["#060c1e", "#0b1630", "#122448", "#1a3460", "#24497a", "#386a98", "#5b8fb8", "#86b2d2"],
        buccal="#4a78a6", sucker="#b8fff2", sucker_rim="#6ccfd8", sucker_core="#0b1630",
        hook="#060c1e", hook_tip="#b8fff2",
        iris=["#03060f", "#7af8ff", "#3ad0e8", "#123a5a"], pupil="#020409", glint="#ffffff", glint2="#bff8ff",
        spot="#7af8ff", spot2="#d4fdff", line="#5fe8f4",
        glow=True),
    # common squid (Loligo) in the vanilla squid blues: blue-grey back, darker dorsal dots, pale belly
    "living_squid": dict(
        ramp=["#0a1620", "#132737", "#1e384b", "#2b4b61", "#3d6179", "#5d7f95", "#8fa8b8", "#bccdd6"],
        buccal="#8a5a62", sucker="#c9d8e0", sucker_rim="#8fa8b8", sucker_core="#1e384b",
        hook="#0a1620", hook_tip="#c9d8e0",
        iris=["#060d14", "#b7c6ce", "#7f97a4", "#2b4b61"], pupil="#03070a", glint="#ffffff", glint2="#d6e6ee",
        glow=False),
    # vanilla glow squid teals with bright cyan photophore lines
    "living_glow_squid": dict(
        ramp=["#033231", "#074746", "#0c5e5e", "#127574", "#1c8d8a", "#2ea6a0", "#57c3b8", "#86d8cc"],
        buccal="#3fb6a8", sucker="#c4fff0", sucker_rim="#7af0d6", sucker_core="#074746",
        hook="#033231", hook_tip="#c4fff0",
        iris=["#022322", "#9ffff0", "#4fe6d0", "#0c5e5e"], pupil="#021514", glint="#ffffff", glint2="#d8fff6",
        spot="#8ffff0", spot2="#e2fffb", line="#6ff6e0",
        glow=True),
}

# vertical extent used for the dorsal-ventral bands of each body bone
SKIN_RANGE = {"body": (5, 15), "mantle": (4, 16), "mantle_2": (5, 15), "mantle_3": (6, 14), "mantle_tip": (8, 12)}
FIN_RECTS = [(5, 8, 31, 44), (8, 11, 33, 43), (11, 14, 35, 42), (14, 16, 37, 41)]  # left fin (x0, x1, z0, z1)

STAMPS = [((0, 0),), ((0, 0), (1, 0)), ((0, 0), (0, 1)), ((0, 0), (1, 0), (0, 1)),
          ((0, 0), (1, 0), (1, 1)), ((0, 0), (1, 0), (0, 1), (1, 1)), ((1, 0), (0, 1), (1, 1))]

NORMALS = {"north": (0, 0, -1), "south": (0, 0, 1), "west": (1, 0, 0), "east": (-1, 0, 0),
           "up": (0, 1, 0), "down": (0, -1, 0)}


class Tex:
    """One texel: face, face-local indices (i, j from the top-left), face size, density, point, cube."""
    __slots__ = ("face", "i", "j", "w", "h", "d", "p", "n", "lo", "hi")

    def __init__(self, face, i, j, w, h, d, p, lo, hi):
        self.face, self.i, self.j, self.w, self.h, self.d, self.p = face, i, j, w, h, d, p
        self.n, self.lo, self.hi = NORMALS[face], lo, hi

    @property
    def along(self):
        """Texel index along Z from the -Z end (arm tips) on faces that run along the arm."""
        return {"west": self.i, "east": self.w - 1 - self.i}.get(self.face, self.j)

    @property
    def across(self):
        return {"west": self.j, "east": self.j}.get(self.face, self.i)

    @property
    def n_across(self):
        return self.h if self.face in ("west", "east") else self.w


def _point(face, i, j, w, h, lo, hi):
    (x0, y0, z0), (x1, y1, z1) = lo, hi
    u, v = (i + 0.5) / w, (j + 0.5) / h
    sx, sy, sz = x1 - x0, y1 - y0, z1 - z0
    return {"north": (x0 + u * sx, y1 - v * sy, z0), "south": (x1 - u * sx, y1 - v * sy, z1),
            "west": (x1, y1 - v * sy, z0 + u * sz), "east": (x0, y1 - v * sy, z1 - u * sz),
            "up": (x1 - u * sx, y1, z0 + v * sz), "down": (x1 - u * sx, y0, z0 + v * sz)}[face]


def _extent(face, lo, hi):
    axis = 2 if face in ("west", "east") else 0
    return hi[axis] - lo[axis]


# ------------------------------------------------------------------------------------ helpers
def _cluster(t: Tex, salt: int, prob: float, cell: int):
    """0 = no chromatophore, 1 = cluster core, 2 = cluster body. One cluster per lattice cell."""
    ci, cj = t.i // cell, t.j // cell
    if hash01(ci, cj, salt, 1) >= prob:
        return 0
    span = max(1, cell - 2)
    oi = int(hash01(ci, cj, salt, 2) * span)
    oj = int(hash01(ci, cj, salt, 3) * span)
    pool = STAMPS[1:] if t.d >= 2 else STAMPS  # at 2 texels per pixel every cluster has 2-4 dots
    stamp = pool[int(hash01(ci, cj, salt, 4) * len(pool)) % len(pool)]
    if t.d < 2:  # at 1 texel per pixel only single dots and pairs keep the clusters small
        stamp = stamp[:2] if hash01(ci, cj, salt, 5) < 0.4 else stamp[:1]
    rel = (t.i - ci * cell - oi, t.j - cj * cell - oj)
    if rel == stamp[0]:
        return 1
    return 2 if rel in stamp else 0


def _salt(name: str, face: str) -> int:
    return zlib.crc32(f"{name}:{face}".encode()) & 0xFFFF


def _side_band(y: float, z: float, lo: float, hi: float) -> int:
    t = (y - lo) / max(1e-6, hi - lo)
    if t > 0.74:
        return 2
    if t > 0.34:
        return 3
    # the red-to-pink border runs in a deliberate long zigzag along the body
    if t > 0.24 + (0.05 if int(z) % 6 < 3 else 0):
        return 4
    if t > 0.12:
        return 5
    return 6


def painter(mob_id: str):
    c = PALETTES[mob_id]
    R = [hexc(h) for h in c["ramp"]]
    glow = c["glow"]

    def ramp(k):
        return R[max(0, min(7, k))]

    # ------------------------------------------------------------------ body skin (head, mantle)
    def skin(name, t: Tex):
        x, y, z = t.p
        lo, hi = SKIN_RANGE.get(name, (4, 16))
        salt = _salt(name, t.face)
        cell = 7 if t.d >= 2 else 5
        if t.face == "up":
            half = max(1.0, (t.hi[0] - t.lo[0]) / 2)
            k = 1 if abs(x) < 0.3 * half + 0.01 else 2
            if t.i == 0 or t.i == t.w - 1:
                k = 3  # lit rim of the bevel
            prob = 0.75
        elif t.face == "down":
            k = 6 if (t.i == 0 or t.i == t.w - 1) else 7
            prob = 0.0
        else:
            k = _side_band(y, z, lo, hi)
            if t.face in ("north", "south"):
                k -= 1  # step faces between mantle segments sit in shadow
            elif name != "body" and t.along == 0 and name != "mantle":
                k -= 1  # contact shadow where the narrower segment leaves the wider one
            prob = {1: 0.7, 2: 0.7, 3: 0.6, 4: 0.3, 5: 0.15}.get(k, 0.0)
        if glow:
            # photophore lines along the flanks, dashed like the vanilla glow squid's light stripes
            if t.face in ("west", "east"):
                tt = (y - lo) / max(1e-6, hi - lo)
                row = 1.0 / (t.d * (hi - lo))
                if 0.56 <= tt < 0.56 + row:  # one continuous light line along the flank
                    return hexc(c["line"]), True
                if 0.28 <= tt < 0.28 + row and t.along % 3 == 1:  # a row of photophores below it
                    return hexc(c["spot2"]), True
            m = _cluster(t, salt, prob * 0.6, cell + 1)
            if m == 1:
                return hexc(c["spot2"]), True
            if m == 2:
                return hexc(c["spot"]), True
            return ramp(k)
        m = _cluster(t, salt, prob, cell)
        if m == 1:
            return ramp(0)
        if m == 2:
            return ramp(k - 2)
        return ramp(k)

    # ------------------------------------------------------------------ fins
    def fin_inside(ax, z):
        return any(x0 <= ax < x1 and z0 <= z < z1 for x0, x1, z0, z1 in FIN_RECTS)

    def fin(name, t: Tex):
        x, _, z = t.p
        ax, s = abs(x), 1.0 / t.d
        edge = False
        for dx, dz in ((s, 0), (-s, 0), (0, s), (0, -s)):
            if ax + dx < FIN_RECTS[0][0]:
                continue  # inner edge sits on the mantle
            if not fin_inside(ax + dx, z + dz):
                edge = True
        top = t.face == "up"
        if edge:
            if glow:
                return hexc(c["line"]), True
            return ramp(1 if top else 3)
        vein = int(math.floor(z * t.d)) % (4 if t.d >= 2 else 3) == 0 and ax > FIN_RECTS[0][0] + s
        k = (3 if top else 5) - (1 if vein else 0)
        if ax < FIN_RECTS[0][0] + s:
            k -= 1  # root shadow along the mantle
        return ramp(k)

    # ------------------------------------------------------------------ eye
    def eye_face(t: Tex):
        y, z = t.p[1], t.p[2]
        dy, dz = y - EYE_CENTRE[0], z - EYE_CENTRE[1]
        r = math.hypot(dy, dz)
        ir = c["iris"]
        if r > 2.95:
            return ramp(1)  # socket skin in the corners of the square eye face
        if r > 2.55:
            return hexc(ir[0])
        if r > 1.9:  # silvery iris ring with radial striations
            ray = int((math.atan2(dy, dz) + math.pi) / (2 * math.pi) * 12) % 2
            outer_band = r > 2.25
            return hexc(ir[1] if outer_band != bool(ray) else ir[2]), glow
        if r > 1.45:
            return hexc(ir[3])
        return hexc(c["pupil"])

    # ------------------------------------------------------------------ arms and tentacles
    def suckers(t: Tex, along: int, across: int, wdt: int, model_w: int | None = None):
        """Ringed suckers on the oral face: two staggered rows on 3 px wide segments, one row on
        2 px segments, small single cups on 1 px tips (``model_w`` = face width in model pixels)."""
        bg = ramp(5)
        ring, core = hexc(c["sucker"]), hexc(c["sucker_core"])
        mw = model_w if model_w is not None else max(1, round(wdt / t.d))
        if mw >= 3:
            if wdt >= 6:  # 3x3 rings, two rows staggered by half a pitch
                row = 0 if across < wdt // 2 else 1
                a0 = (along - 2 * row) % 4
                c0 = across - (0 if row == 0 else wdt - 3)
                if 0 <= c0 < 3 and a0 < 3:
                    return (core if (c0 == 1 and a0 == 1) else ring), glow
                return bg
            # 1 texel per pixel: pale dots alternating between the two outer columns
            k = along // 2
            if along % 2 == 0 and across == (0 if k % 2 == 0 else wdt - 1):
                return ring, glow
            return bg
        if mw == 2:  # one row of rings down the middle
            if wdt >= 4:  # rounded 4x3 ring with a dark 2x1 cup, centred on the face
                a0, c0 = along % 4, across - (wdt - 4) // 2
                if a0 == 3 or not 0 <= c0 < 4:
                    return bg
                edge = c0 in (0, 3)
                if a0 == 1:
                    return (ring if edge else core), glow
                return bg if edge else (ring, glow)
            if wdt == 3:  # 1 texel per pixel: centred dots
                return (ring, glow) if along % 2 == 0 and across == 1 else bg
            return (ring, glow) if along % 3 == 0 else bg  # 2 texels: one pale cup across the face
        # 1 px tips: a pale rim over a dark cup, every third step
        a0 = along % 3
        if wdt >= 2:
            if a0 == 0:
                return ring, glow
            if a0 == 1:
                return core, glow
            return bg
        return (ring, glow) if a0 == 0 else bg

    def limb(name, t: Tex):
        x, y, z = t.p
        tentacle = name.startswith("tentacle_")
        club = name.endswith("_club")
        cx = (t.lo[0] + t.hi[0]) / 2
        cy = (t.lo[1] + t.hi[1]) / 2
        if tentacle:
            inner_dir = (0.0, -1.0)
        else:
            rx, ry = cx - ARM_AXIS[0], cy - ARM_AXIS[1]
            rl = math.hypot(rx, ry) or 1.0
            ax_ = (-rx / rl, -ry / rl)
            inner_dir = (math.copysign(1, ax_[0]), 0.0) if abs(ax_[0]) >= abs(ax_[1]) else (0.0, math.copysign(1, ax_[1]))
        nx, ny = t.n[0], t.n[1]
        light = 1 if ny > 0 else (-1 if ny < 0 else 0)
        if t.face == "north":
            return ramp(4)
        if t.face == "south":
            return ramp(2)
        inner = (nx, ny) == inner_dir
        outer = (nx, ny) == (-inner_dir[0], -inner_dir[1])
        if inner:
            wdt = t.n_across
            if club:
                return club_face(t, wdt)
            if tentacle:  # the stalk carries only scattered small suckers
                if t.along % 6 == 2 and t.across == (t.along // 6) % max(1, wdt):
                    return hexc(c["sucker"]), glow
                return ramp(5)
            return suckers(t, t.along, t.across, wdt)
        s = 1.0 / t.d
        # lateral face: the protective membrane is the texel row next to the oral face
        near_inner = (inner_dir[0] != 0 and abs((t.hi[0] if inner_dir[0] > 0 else t.lo[0]) - x) < s) or \
                     (inner_dir[1] != 0 and abs((t.hi[1] if inner_dir[1] > 0 else t.lo[1]) - y) < s)
        if club and not outer and near_inner and t.along % 3 == 1:  # hooks along the club margin
            return hexc(c["hook"])
        if club and not outer and near_inner and t.along % 3 == 2:
            return hexc(c["hook_tip"]), glow
        if not outer and near_inner:
            return ramp(5)
        if outer:
            k = 2 + light
            if club:  # aboral keel down the club's back
                mid = t.n_across // 2
                return ramp(1 + light) if t.across in (mid - 1, mid) and t.n_across > 2 else ramp(3 + light)
            if glow:
                mid = t.n_across // 2
                if t.across == mid:
                    return hexc(c["line"]), True
                return ramp(k)
            if _cluster(t, _salt(name, t.face), 0.35, 4) == 1:
                return ramp(k - 2)
            return ramp(k)
        return ramp(3 + light)

    def club_face(t: Tex, wdt: int):
        n = t.w if t.face in ("up", "down") else t.h
        length = t.h if t.face in ("up", "down") else t.w
        a = t.along
        if length * 0.25 <= a < length * 0.75:  # manus: big ringed suckers
            return suckers(t, a, t.across, wdt, model_w=3)
        # dactylus (tip) and carpus (base): small single suckers
        return suckers(t, a, t.across, wdt, model_w=2)

    # ------------------------------------------------------------------ dispatcher
    def paint(name: str, t: Tex):
        x, y, z = t.p
        if name.startswith("pupil_"):
            r = math.hypot(y - EYE_CENTRE[0], z - EYE_CENTRE[1])
            if r > 1.5:
                return None
            return hexc(c["pupil"] if r < 1.15 else c["iris"][3])
        if name.startswith("glint_"):
            return hexc(c["glint"] if (t.i + t.j) < max(1, t.w - 1) else c["glint2"]), True
        if name.startswith("eyelid_"):
            upper = "upper" in name
            outward = t.n[0] != 0 and (t.n[0] > 0) == (x > 0)
            if outward:  # the ridge: lit crest on the upper lid, pale fold on the lower lid
                if upper:
                    return ramp(4) if t.j < t.h / 2 else ramp(3)
                return ramp(5) if t.j < t.h / 2 else ramp(4)
            if t.face == "up":
                return ramp(3 if upper else 2)
            if t.face == "down":
                return ramp(1 if upper else 3)
            return ramp(2)
        if name.startswith("eye_"):
            if t.n[0] != 0 and (t.n[0] > 0) == (x > 0):
                return eye_face(t)
            return ramp(1)
        if name == "beak":
            if t.face == "north":
                rows = t.h
                if t.j < rows / 2:
                    col = "#6a4428" if (t.j == 0 and t.i < t.w / 2) else "#4a2e1c"
                    if t.i in (0, t.w - 1):
                        col = "#3a2416"
                    return hexc(col)
                if t.j == math.ceil(rows / 2) - (0 if rows > 3 else 1) and rows > 3:
                    return hexc("#0e0604")
                return hexc("#24140c" if t.i not in (0, t.w - 1) else "#160c08")
            return hexc("#3a2416" if t.face == "up" else "#1e120c")
        if name == "siphon":
            if t.face == "north":
                ci, cj = (t.w - 1) / 2, (t.h - 1) / 2
                if abs(t.i - ci) < t.w * 0.3 and abs(t.j - cj) < t.h * 0.3:
                    return ramp(0)
                return ramp(5)
            return ramp({"up": 5, "down": 6}.get(t.face, 5 if t.j < t.h / 2 else 6))
        if name == "body":
            if t.face == "north":  # arm crown: buccal membrane around the beak, webbing between the arms
                r = math.hypot(x - ARM_AXIS[0], y - ARM_AXIS[1])
                if r < 2.4:
                    return hexc(c["buccal"])
                if r < 2.9:
                    return ramp(2)
                return ramp(3)
            if t.face in ("west", "east"):  # eye socket: dark ring, then a pale skin fold
                r = math.hypot(y - EYE_CENTRE[0], z - EYE_CENTRE[1])
                if 3.0 <= r < 3.6:
                    return ramp(1)
                if 3.6 <= r < 4.3:
                    return ramp(5)
            return skin(name, t)
        if name.startswith("mantle"):
            return skin(name, t)
        if name.startswith("fin_"):
            return fin(name, t)
        if name.startswith("arm_") or name.startswith("tentacle_"):
            return limb(name, t)
        return ramp(3)

    def material(p, cube, name):
        (x0, y0, z0), (sx, sy, sz) = cube["origin"], cube["size"]
        lo, hi = (x0, y0, z0), (x0 + sx, y0 + sy, z0 + sz)
        for face, uv in cube["uv"].items():
            (u0, v0), (w, h) = uv["uv"], uv["uv_size"]
            w, h = int(abs(w)), int(abs(h))
            d = w / max(1e-6, _extent(face, lo, hi))
            for j in range(h):
                for i in range(w):
                    t = Tex(face, i, j, w, h, d, _point(face, i, j, w, h, lo, hi), lo, hi)
                    out = paint(name, t)
                    colour, lit = (out if isinstance(out, tuple) and len(out) == 2 and not isinstance(out[0], int)
                                   else (out, False))
                    if colour is None:
                        continue
                    p.img.putpixel((int(u0) + i, int(v0) + j), colour)
                    if lit:
                        p.glow.putpixel((int(u0) + i, int(v0) + j), colour)

    return material
