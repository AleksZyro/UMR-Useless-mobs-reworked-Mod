"""Surface painting: colour every texel from *where it sits on the model*, not per face tile.

Each texel of a per-face-UV cube (``to_geo_hd``) maps to a point on the cube surface in model
space (geo coordinates: +Y up, the model faces -Z, model left = +X). A material is then a function
``fn(bone, point, normal) -> colour`` so markings continue across cube edges, flanks fade into the
belly and every side (also the underside) is designed instead of repeating one tile.

Face orientation (same as GeckoLib and the bestiary viewer, row 0 = top of the face rect):
  north (z=min): left = x min      south (z=max): left = x max
  west  (x=max): left = z min      east  (x=min): left = z max
  up    (y=max): left = x max, row 0 = z min     down (y=min): left = x max, row 0 = z min
"""
from __future__ import annotations

import math
from pathlib import Path
from typing import Callable, Iterator, Optional

Point = tuple[float, float, float]
Colour = Optional[tuple[int, int, int, int]]
SurfaceFn = Callable[[str, Point, Point], "Colour | tuple[Colour, bool]"]

NORMALS = {"north": (0, 0, -1), "south": (0, 0, 1), "west": (1, 0, 0), "east": (-1, 0, 0),
           "up": (0, 1, 0), "down": (0, -1, 0)}


def texels(cube: dict) -> Iterator[tuple[int, int, Point, Point]]:
    """Yield (tx, ty, point, normal) for every texel of a per-face-UV cube."""
    (x0, y0, z0), (sx, sy, sz) = cube["origin"], cube["size"]
    x1, y1, z1 = x0 + sx, y0 + sy, z0 + sz
    for face, uv in cube["uv"].items():
        (u0, v0), (w, h) = uv["uv"], uv["uv_size"]
        w, h = int(abs(w)), int(abs(h))
        for j in range(h):
            v = (j + 0.5) / h
            for i in range(w):
                u = (i + 0.5) / w
                if face == "north":
                    p = (x0 + u * sx, y1 - v * sy, z0)
                elif face == "south":
                    p = (x1 - u * sx, y1 - v * sy, z1)
                elif face == "west":
                    p = (x1, y1 - v * sy, z0 + u * sz)
                elif face == "east":
                    p = (x0, y1 - v * sy, z1 - u * sz)
                elif face == "up":
                    p = (x1 - u * sx, y1, z0 + v * sz)
                else:
                    p = (x1 - u * sx, y0, z0 + v * sz)
                yield int(u0) + i, int(v0) + j, p, NORMALS[face]


def surface_material(fn: SurfaceFn):
    """Toolkit material (``painter, cube, bone``) that colours each texel with ``fn``."""
    def material(p, cube, name):
        for tx, ty, point, normal in texels(cube):
            out = fn(name, point, normal)
            colour, glow = (out if isinstance(out, tuple) and len(out) == 2 and not isinstance(out[0], int)
                            else (out, False))
            if colour is None:
                continue
            p.img.putpixel((tx, ty), colour)
            if glow:
                p.glow.putpixel((tx, ty), colour)
    return material


# ---------------------------------------------------------------- helpers for markings
def hexc(h: str, a: int = 255) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a


def hash01(*k: int) -> float:
    """Deterministic 0..1 hash of integer lattice coordinates (no randomness between builds)."""
    n = 0x9E3779B1
    for v in k:
        n = (n ^ (v * 0x85EBCA6B + 0xC2B2AE35)) * 0x27D4EB2F & 0xFFFFFFFF
        n ^= n >> 15
    return (n & 0xFFFFFF) / 0xFFFFFF


def cell_spots(p: Point, cell: float, jitter: float = 0.35, salt: int = 0) -> tuple[float, int]:
    """Distance (in cells) to the nearest jittered lattice centre and that centre's id: the basis
    for rosettes and spots that flow over cube edges."""
    q = [c / cell for c in p]
    base = [math.floor(c) for c in q]
    best, best_id = 9.0, 0
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                k = (base[0] + dx, base[1] + dy, base[2] + dz)
                c = [k[i] + 0.5 + (hash01(k[0], k[1], k[2], i, salt) - 0.5) * 2 * jitter for i in range(3)]
                d = math.dist(q, c)
                if d < best:
                    best, best_id = d, (k[0] * 73856093) ^ (k[1] * 19349663) ^ (k[2] * 83492791)
    return best, best_id


def step(value: float, ramp: list[str]) -> tuple[int, int, int, int]:
    """Posterised gradient: 0..1 picks one of the ramp colours (Minecraft-style hard steps)."""
    i = min(len(ramp) - 1, max(0, int(value * len(ramp))))
    return hexc(ramp[i])


# ---------------------------------------------------------------- vanilla texture sampling
VANILLA_TEXTURES = Path(__file__).resolve().parents[2] / "Modelle" / "References" / "vanilla_1.20.1"


class VanillaPart:
    """One cube of a vanilla 1.20.1 ModelPart, given exactly as in the Minecraft source:
    ``addBox(x, y, z, w, h, d)`` with ``texOffs(u, v)``, ``PartPose.offsetAndRotation(px, py, pz,
    rx, ry, rz)`` (radians, applied as rotationZYX) and the vanilla mirror flag."""

    def __init__(self, name, uv, box, pivot=(0, 0, 0), rot=(0, 0, 0), mirror=False):
        self.name, self.uv, self.box, self.pivot, self.rot, self.mirror = name, uv, box, pivot, rot, mirror
        x, y, z, w, h, d = box
        self.lo, self.hi = (x, y, z), (x + w, y + h, z + d)

    def _to_local(self, v, translate=True):
        """Model-space vector -> part-local (inverse of translate + Rz*Ry*Rx)."""
        if translate:
            v = (v[0] - self.pivot[0], v[1] - self.pivot[1], v[2] - self.pivot[2])
        rx, ry, rz = self.rot
        x, y, z = v
        cz, sz = math.cos(-rz), math.sin(-rz)
        x, y = x * cz - y * sz, x * sz + y * cz
        cy, sy = math.cos(-ry), math.sin(-ry)
        x, z = x * cy + z * sy, -x * sy + z * cy
        cx, sx = math.cos(-rx), math.sin(-rx)
        y, z = y * cx - z * sx, y * sx + z * cx
        return x, y, z

    def locate(self, geo_point, geo_normal):
        """(score, face, local point): how well a geo surface point lies on this part's surface."""
        m = (geo_point[0], 24 - geo_point[1], geo_point[2])  # geo -> Minecraft model space
        n = (geo_normal[0], -geo_normal[1], geo_normal[2])
        lp, ln = self._to_local(m), self._to_local(n, translate=False)
        axis = max(range(3), key=lambda i: abs(ln[i]))
        face = {0: ("east", "west"), 1: ("bottom", "top"), 2: ("south", "north")}[axis][0 if ln[axis] > 0 else 1]
        plane = self.hi[axis] if ln[axis] > 0 else self.lo[axis]
        outside = sum(max(self.lo[i] - lp[i], 0, lp[i] - self.hi[i]) for i in range(3) if i != axis)
        return abs(lp[axis] - plane) + outside, face, lp

    def texel(self, face, lp):
        """Texture pixel (u, v) for a local point on ``face`` (ModelPart.Cube box-UV layout)."""
        x0, y0, z0 = self.lo
        x, y, z = (min(max(lp[i], self.lo[i]), self.hi[i] - 1e-4) for i in range(3))
        _, _, _, w, h, d = self.box
        u, v = self.uv
        fx = (x - x0) if not self.mirror else (w - (x - x0))
        if face == "top":
            return u + d + fx, v + (z0 + d - z)
        if face == "bottom":
            return u + d + w + fx, v + d - (z - z0)
        if face == "north":
            return u + d + fx, v + d + (y - y0)
        if face == "south":
            return u + 2 * d + 2 * w - fx, v + d + (y - y0)
        side_west = (face == "west") != self.mirror
        if side_west:
            return u + (z0 + d - z), v + d + (y - y0)
        return u + d + w + (z - z0), v + d + (y - y0)


class VanillaModel:
    """All parts of a vanilla model plus its texture; ``sample`` returns the vanilla pixel under a
    geo surface point (None if the point is not on any vanilla cube)."""

    def __init__(self, texture: str, parts: list[VanillaPart], tolerance: float = 0.6):
        from PIL import Image
        self.img = Image.open(VANILLA_TEXTURES / texture).convert("RGBA")
        self.parts, self.tolerance = parts, tolerance

    def locate(self, point, normal, only=None):
        best = None
        for part in self.parts:
            if only and not any(part.name.startswith(o) for o in only):
                continue
            score, face, lp = part.locate(point, normal)
            if best is None or score < best[0]:
                best = (score, part, face, lp)
        return best

    def sample(self, point, normal, only=None):
        best = self.locate(point, normal, only)
        if best is None or best[0] > self.tolerance:
            return None
        _, part, face, lp = best
        u, v = part.texel(face, lp)
        u = min(max(int(u), 0), self.img.size[0] - 1)
        v = min(max(int(v), 0), self.img.size[1] - 1)
        c = self.img.getpixel((u, v))
        return c if c[3] > 0 else None
