"""Layered-plate item models (Java JSON) with a painted atlas – shared kit for the UMR swords and tools.

Construction (studied from licensed reference packs, nothing copied):
* The item is authored UPRIGHT (long axis along +y through x = 8) and tilted into the vanilla diagonal by the display
  transforms (Forge `right_rotation` [0, 0, -45], applied after the vanilla handheld rotation / scale).
* A painted FRONT CANVAS (D texels per model px) holds the whole front design. Every unrotated element samples its
  front (south) and back (north, mirrored) face straight from the canvas region it covers, so overlapping layers show
  the same texel and never fight; side faces sample the canvas one texel inside the element's edge.
* Layers: a thin silhouette card (alpha cut-out, no side faces) gives the exact outline, thicker plates give volume
  (spine / body thicker than the cut edge), hilt parts are real boxes, 45-degree turned boxes act as gems / collars.
* The GUI keeps the hand-drawn pixel sprite: the model uses the `forge:separate_transforms` loader, whose `gui`
  perspective is a plain item/generated model of the sprite (pixel-perfect 16 px readability).
"""
from __future__ import annotations

import math

import numpy as np

FACES_SIDE = ("east", "west", "up", "down")


def hx(s):
    s = s.lstrip("#")
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


class Canvas:
    """Upright front design: x in [x0, x1], y in [y0, y1] model px, D texels per px. Parts paint in order."""

    def __init__(self, x0, x1, y0, y1, D=2):
        self.x0, self.x1, self.y0, self.y1, self.D = x0, x1, y0, y1, D
        self.w, self.h = int((x1 - x0) * D), int((y1 - y0) * D)
        self.rgba = np.zeros((self.h, self.w, 4), np.uint8)
        self.part = np.full((self.h, self.w), -1, np.int16)
        self.tone = np.zeros((self.h, self.w), np.int8)
        self.ramps = []        # part id -> ramp (list of 5 rgb: outline, dark, mid, light, hi)
        self.names = []
        self.prio = []
        ys = self.y1 - (np.arange(self.h) + 0.5) / D
        xs = self.x0 + (np.arange(self.w) + 0.5) / D
        self.X, self.Y = np.meshgrid(xs, ys)

    # -------------------------------------------------------------------------------- painting
    def paint(self, name, ramp, mask, tones, outline=True):
        """mask: bool array; tones: int array (1..4) or scalar. Later parts cover earlier ones."""
        pid = len(self.ramps)
        self.ramps.append([np.array(c, np.uint8) for c in ramp])
        self.names.append(name)
        self.prio.append(outline)
        t = np.broadcast_to(np.asarray(tones, np.int8), mask.shape)
        self.part[mask] = pid
        self.tone[mask] = t[mask]
        return pid

    def finish(self, outline_against_lower=True):
        """Outline pass: a texel becomes tone 0 of its part when a 4-neighbour is empty or an earlier (lower) part."""
        p = self.part
        pad = np.pad(p, 1, constant_values=-1)
        edge = np.zeros_like(p, bool)
        for dy, dx in ((0, 1), (2, 1), (1, 0), (1, 2)):
            nb = pad[dy:dy + self.h, dx:dx + self.w]
            edge |= (p >= 0) & ((nb < 0) | ((nb < p) & outline_against_lower))
        for pid, ramp in enumerate(self.ramps):
            m = p == pid
            if not self.prio[pid]:
                e = m & edge & False
            else:
                e = m & edge
            for t in range(5):
                sel = m & (self.tone == t) & ~e
                self.rgba[sel, :3] = ramp[t]
            self.rgba[e, :3] = ramp[0]
            self.rgba[m, 3] = 255

    def mask_of(self, *names):
        ids = [i for i, n in enumerate(self.names) if n in names]
        return np.isin(self.part, ids)

    def px_to_tex(self, x, y):
        return (x - self.x0) * self.D, (self.y1 - y) * self.D


# ---------------------------------------------------------------------------------------------- shapes
def seg_dist(X, Y, a, b):
    ax, ay = a
    bx, by = b
    vx, vy = bx - ax, by - ay
    L = vx * vx + vy * vy or 1e-9
    t = np.clip(((X - ax) * vx + (Y - ay) * vy) / L, 0, 1)
    return np.hypot(X - (ax + t * vx), Y - (ay + t * vy)), t


def poly_mask(X, Y, pts):
    """even-odd point in polygon"""
    inside = np.zeros(X.shape, bool)
    n = len(pts)
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        cond = ((y1 > Y) != (y2 > Y))
        xin = (x2 - x1) * (Y - y1) / ((y2 - y1) if y2 != y1 else 1e-9) + x1
        inside ^= cond & (X < xin)
    return inside


def polyline_mask(X, Y, pts, r0, r1=None):
    """thick polyline (capsule chain) with radius tapering r0 -> r1; returns mask and along-parameter"""
    r1 = r0 if r1 is None else r1
    lens = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    tot = sum(lens) or 1e-9
    best = np.full(X.shape, 1e9)
    along = np.zeros(X.shape)
    acc = 0.0
    for i, L in enumerate(lens):
        d, t = seg_dist(X, Y, pts[i], pts[i + 1])
        g = (acc + t * L) / tot
        r = r0 + (r1 - r0) * g
        dd = d - r
        sel = dd < best
        best[sel] = dd[sel]
        along[sel] = g[sel]
        acc += L
    return best <= 0, along


def bezier(p0, p1, p2, n=24):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in np.linspace(0, 1, n)]


# ---------------------------------------------------------------------------------------------- atlas / model
class Builder:
    def __init__(self, canvas: Canvas, atlas_w=256, atlas_h=128):
        self.c = canvas
        self.W, self.H = atlas_w, atlas_h
        self.atlas = np.zeros((atlas_h, atlas_w, 4), np.uint8)
        self.used = np.zeros((atlas_h, atlas_w), bool)
        self.elements = []
        self.cache = {}
        # the canvas sits at the atlas origin
        self.cu, self.cv = self.place(canvas.rgba, "canvas")

    # ---- atlas
    def place(self, arr, key=None):
        """first fit on a 1-texel skyline (fast for a few hundred small rectangles)"""
        if key is not None and key in self.cache:
            return self.cache[key]
        h, w = arr.shape[:2]
        if not hasattr(self, "sky"):
            self.sky = np.zeros(self.W, int)
        best = None
        for u in range(0, self.W - w + 1):
            v = int(self.sky[u:u + w].max())
            if v + h <= self.H and (best is None or v < best[1]):
                best = (u, v)
        if best is None:
            raise RuntimeError(f"atlas full ({self.W}x{self.H}) placing {w}x{h}")
        u, v = best
        self.atlas[v:v + h, u:u + w] = arr
        self.sky[u:u + w] = v + h
        if key is not None:
            self.cache[key] = (u, v)
        return u, v

    def uv(self, u0, v0, u1, v1):
        k = 16.0
        return [round(u0 * k / self.W, 4), round(v0 * k / self.H, 4), round(u1 * k / self.W, 4), round(v1 * k / self.H, 4)]

    # ---- canvas sampling
    def canvas_rect(self, a, b, c, d):
        """front uv for x in [a,b], y in [c,d] (canvas region)"""
        u0, v0 = self.c.px_to_tex(a, d)
        u1, v1 = self.c.px_to_tex(b, c)
        return u0 + self.cu, v0 + self.cv, u1 + self.cu, v1 + self.cv

    def side_strip(self, a, b, c, d, face, depth_tex, inset=1):
        """paint a side face by sampling the canvas just inside the element edge"""
        C = self.c
        ia, ib = int(round((a - C.x0) * C.D)), int(round((b - C.x0) * C.D))
        jc, jd = int(round((C.y1 - c) * C.D)), int(round((C.y1 - d) * C.D))   # jc > jd (rows)
        ia, ib = max(ia, 0), min(ib, C.w)
        jd, jc = max(jd, 0), min(jc, C.h)
        dt = max(1, int(math.ceil(depth_tex)))
        if face in ("east", "west"):
            col = ib - 1 - inset if face == "east" else ia + inset
            col = min(max(col, ia), ib - 1)
            line = []
            for j in range(jd, jc):
                px = C.rgba[j, col]
                if px[3] == 0:   # fall back to the nearest opaque texel in the row inside the element
                    row = C.rgba[j, ia:ib]
                    op = np.nonzero(row[:, 3])[0]
                    px = row[op[-1] if face == "east" else op[0]] if len(op) else px
                line.append(px)
            arr = np.array(line, np.uint8).reshape(-1, 1, 4).repeat(dt, 1)
        else:
            row = jd + inset if face == "up" else jc - 1 - inset
            row = min(max(row, jd), jc - 1)
            line = []
            for i in range(ia, ib):
                px = C.rgba[row, i]
                if px[3] == 0:
                    colv = C.rgba[jd:jc, i]
                    op = np.nonzero(colv[:, 3])[0]
                    px = colv[op[0] if face == "up" else op[-1]] if len(op) else px
                line.append(px)
            arr = np.array(line, np.uint8).reshape(1, -1, 4).repeat(dt, 0)
        arr = arr.copy()
        arr[..., 3] = np.where(arr[..., 3] > 0, 255, 0)
        if (arr[..., 3] == 0).all():
            return None
        arr[arr[..., 3] == 0] = (arr[arr[..., 3] > 0][0]) if (arr[..., 3] > 0).any() else 0
        u, v = self.place(arr, ("side", face, a, b, c, d, dt, inset))
        h, w = arr.shape[:2]
        if face in ("east", "west"):
            return u, v, u + w * depth_tex / dt, v + h
        return u, v, u + w, v + h * depth_tex / dt

    # ---- elements
    def plate(self, a, b, c, d, thick, sides=FACES_SIDE, name=None, inset=0, front=True):
        """unrotated box x[a,b] y[c,d], centred on z = 8 with the given thickness; canvas front/back."""
        z0, z1 = 8 - thick / 2, 8 + thick / 2
        faces = {}
        if front:
            u0, v0, u1, v1 = self.canvas_rect(a, b, c, d)
            faces["south"] = {"uv": self.uv(u0, v0, u1, v1), "texture": "#main"}
            faces["north"] = {"uv": self.uv(u1, v0, u0, v1), "texture": "#main"}
        dtex = thick * self.c.D
        for f in sides:
            r = self.side_strip(a, b, c, d, f, dtex, inset)
            if r is None:
                continue
            u0, v0, u1, v1 = r
            if f == "east":       # columns: +z (front) .. -z
                faces[f] = {"uv": self.uv(u0, v0, u1, v1), "texture": "#main"}
            elif f == "west":
                faces[f] = {"uv": self.uv(u0, v0, u1, v1), "texture": "#main"}
            else:
                faces[f] = {"uv": self.uv(u0, v0, u1, v1), "texture": "#main"}
        el = {"from": [r4(a), r4(c), r4(z0)], "to": [r4(b), r4(d), r4(z1)], "faces": faces}
        if name:
            el["name"] = name
        self.elements.append(el)
        return el

    def card(self, thick=0.25, name="silhouette", mask=None):
        """the whole canvas as one thin cut-out card (no side faces); optional part mask -> own atlas copy"""
        C = self.c
        if mask is None:
            return self.plate(C.x0, C.x1, C.y0, C.y1, thick, sides=(), name=name)
        arr = C.rgba.copy()
        arr[~mask] = 0
        ys, xs = np.nonzero(mask)
        j0, j1, i0, i1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        sub = arr[j0:j1, i0:i1]
        u, v = self.place(sub)
        a, b = C.x0 + i0 / C.D, C.x0 + i1 / C.D
        d, c = C.y1 - j0 / C.D, C.y1 - j1 / C.D
        z0, z1 = 8 - thick / 2, 8 + thick / 2
        h, w = sub.shape[:2]
        faces = {"south": {"uv": self.uv(u, v, u + w, v + h), "texture": "#main"},
                 "north": {"uv": self.uv(u + w, v, u, v + h), "texture": "#main"}}
        el = {"name": name, "from": [r4(a), r4(c), r4(z0)], "to": [r4(b), r4(d), r4(z1)], "faces": faces}
        self.elements.append(el)
        return el

    def solid(self, frm, to, tex_fn, rot=None, name=None, faces=("north", "south", "east", "west", "up", "down")):
        """box painted by tex_fn(face, w_tex, h_tex) -> RGBA array (own atlas areas), optional rotation"""
        D = self.c.D
        sx, sy, sz = (to[0] - frm[0]), (to[1] - frm[1]), (to[2] - frm[2])
        dims = {"north": (sx, sy), "south": (sx, sy), "east": (sz, sy), "west": (sz, sy), "up": (sx, sz), "down": (sx, sz)}
        out = {}
        for f in faces:
            w, h = dims[f]
            tw, th = max(1, int(round(w * D))), max(1, int(round(h * D)))
            arr = tex_fn(f, tw, th)
            u, v = self.place(arr, (name, f, tw, th) if name else None)
            out[f] = {"uv": self.uv(u, v, u + tw, v + th), "texture": "#main"}
        el = {"from": [r4(c) for c in frm], "to": [r4(c) for c in to], "faces": out}
        if rot:
            el["rotation"] = {"angle": rot[0], "axis": rot[1], "origin": [r4(c) for c in rot[2]]}
        if name:
            el["name"] = name
        self.elements.append(el)
        return el

    def texture(self):
        return self.atlas


def r4(v):
    return round(float(v), 4)


# ---------------------------------------------------------------------------------------------- painters
def ramp_tex(ramp, kind="metal"):
    """painter for solid() boxes: lit top / left, shadow bottom, one specular texel; no drawn outline"""
    R = [np.array(tuple(c) + (255,) if len(c) == 3 else c, np.uint8) for c in ramp]

    def fn(face, w, h):
        a = np.zeros((h, w, 4), np.uint8)
        base = {"up": 3, "west": 2, "south": 2, "north": 2, "east": 1, "down": 1}[face]
        a[:] = R[base]
        if face in ("south", "north", "east", "west") and h >= 3:
            a[0, :] = R[min(4, base + 1)]
            a[-1, :] = R[max(0, base - 1)]
        if face in ("south", "north") and w >= 4 and h >= 3:
            a[0, 1] = R[4]
        return a
    return fn


def rgb_ramp(hexes):
    return [hx(h) for h in hexes]


# ---------------------------------------------------------------------------------------------- display
HANDHELD = {
    "thirdperson_righthand": {"rotation": [0, -90, 55], "translation": [0, 4, 0.5], "scale": [0.85, 0.85, 0.85]},
    "thirdperson_lefthand": {"rotation": [0, 90, -55], "translation": [0, 4, 0.5], "scale": [0.85, 0.85, 0.85]},
    "firstperson_righthand": {"rotation": [0, -90, 25], "translation": [1.13, 3.2, 1.13], "scale": [0.68, 0.68, 0.68]},
    "firstperson_lefthand": {"rotation": [0, 90, -25], "translation": [1.13, 3.2, 1.13], "scale": [0.68, 0.68, 0.68]},
    "ground": {"translation": [0, 2, 0], "scale": [0.5, 0.5, 0.5]},
    "head": {"rotation": [0, 180, 0], "translation": [0, 13, 7], "scale": [1, 1, 1]},
    "fixed": {"rotation": [0, 180, 0], "scale": [1, 1, 1]},
}


def euler_xyz(r):
    def R(axis, deg):
        a = math.radians(deg)
        c, s = math.cos(a), math.sin(a)
        if axis == "x":
            return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
        if axis == "y":
            return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
        return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
    return R("x", r[0]) @ R("y", r[1]) @ R("z", r[2])


def upright_display(hand_scale=1.0, grip=(8.0, 1.3, 8.0), tilt=-45.0, gui_scale=None):
    """vanilla handheld transforms + right_rotation tilt; hand views scaled by hand_scale about the grip point
    (grip given in the upright model frame), so the hand still closes on the grip."""
    disp = {}
    rz = euler_xyz([0, 0, tilt])
    g = (np.array(grip) - 8.0) / 16.0                 # block units from the model centre
    for view, v in HANDHELD.items():
        v = {k: list(x) for k, x in v.items()}
        f = hand_scale if view.startswith(("thirdperson", "firstperson")) else 1.0
        s = np.array(v.get("scale", [1, 1, 1]), float)
        R = euler_xyz(v.get("rotation", [0, 0, 0]))
        t = np.array(v.get("translation", [0, 0, 0]), float)
        if f != 1.0:
            # keep the grip fixed: t' = t + R s (1 - f) Rz g    (left hand: g has x = 0, the mirror is a no-op)
            t = t + (R @ (s * (1 - f) * (rz @ g))) * 16.0
            s = s * f
        v["scale"] = [r4(c) for c in s]
        v["translation"] = [r4(c) for c in t]
        v["right_rotation"] = [0, 0, tilt]
        disp[view] = v
    return disp


def separate_model(name, ns, elements, display, texture_size, icon_texture, credit):
    """forge:separate_transforms: 3D plate model everywhere, the pixel sprite (item/generated) in the GUI."""
    tex = f"{ns}:item/{name}"
    return {
        "credit": credit,
        "loader": "forge:separate_transforms",
        "gui_light": "front",
        "textures": {"particle": icon_texture},
        "base": {
            "texture_size": texture_size,
            "textures": {"main": f"{ns}:item/{name}_3d", "particle": icon_texture},
            "elements": elements,
            "display": display,
        },
        "perspectives": {
            "gui": {"parent": "minecraft:item/generated", "textures": {"layer0": icon_texture}},
        },
    }
