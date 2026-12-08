"""Kit for pack-style Java JSON item models: upright geometry on a texel grid, painted atlas, tilted by display.

Built after a study of the owner's reference texture packs (construction principles only, nothing copied):
* the weapon is built upright along +Y (blade face = south/north, thickness along Z) and tilted -45 deg into the
  vanilla sword diagonal by the display transforms, so elements stay axis aligned or use 22.5/45 deg rotations;
* every face samples a hand-painted part image (projection of that part), side faces get painted edge strips;
* thin "cards" (south/north only, alpha silhouette) carry fine outlines like tips, bevels and leaves, real boxes
  with walls give the depth (spine thicker than body, body thicker than edge).

Geometry is given in texel units T (1 T = 1/D item px) relative to the item centre (x = 8, z = 8) and y = 0.
"""
from __future__ import annotations

import json
import math
from dataclasses import dataclass, field

import numpy as np
from PIL import Image

D = 3  # texels per item pixel
SIDE_GRAIN = True  # random grain on side strips; generators that run material_kit afterwards switch it off


def hx(s):
    s = s.lstrip("#")
    return np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)], np.float32)


def ramp(*cols):
    return [hx(c) for c in cols]


# ------------------------------------------------------------------------------------------- canvas painting
class Canvas:
    """RGBA texel image of one part in its local (upright) frame. Origin: bbox (x0, y0) in T, row 0 = top."""

    def __init__(self, x0, y0, x1, y1):
        self.x0, self.y0, self.x1, self.y1 = x0, y0, x1, y1
        self.w, self.h = x1 - x0, y1 - y0
        self.rgb = np.zeros((self.h, self.w, 3), np.float32)
        self.a = np.zeros((self.h, self.w), bool)
        # texel centre coordinates in T
        xs = np.arange(self.w) + x0 + 0.5
        ys = y1 - (np.arange(self.h) + 0.5)
        self.X, self.Y = np.meshgrid(xs, ys)

    def poly(self, pts):
        """Mask of texel centres inside a polygon [(x, y), ...] in T (even-odd rule)."""
        X, Y = self.X, self.Y
        inside = np.zeros(X.shape, bool)
        n = len(pts)
        for i in range(n):
            xa, ya = pts[i]
            xb, yb = pts[(i + 1) % n]
            cond = (ya > Y) != (yb > Y)
            with np.errstate(divide="ignore", invalid="ignore"):
                xc = xa + (Y - ya) * (xb - xa) / (yb - ya)
            inside ^= cond & (X < xc)
        return inside

    def fill(self, mask, col):
        self.rgb[mask] = col
        self.a |= mask

    def image(self):
        out = np.zeros((self.h, self.w, 4), np.uint8)
        out[..., :3] = np.clip(np.round(self.rgb), 0, 255)
        out[..., 3] = np.where(self.a, 255, 0)
        return out


def shift(m, dx, dy):
    """m shifted so that out[y, x] = m[y - dy, x - dx] (dx +right, dy +down in rows), outside = False."""
    out = np.zeros_like(m)
    h, w = m.shape
    ys, yd = (slice(0, h - dy), slice(dy, h)) if dy >= 0 else (slice(-dy, h), slice(0, h + dy))
    xs, xd = (slice(0, w - dx), slice(dx, w)) if dx >= 0 else (slice(-dx, w), slice(0, w + dx))
    out[yd, xd] = m[ys, xs]
    return out


def border(m):
    """Texels of m that touch a non-m texel (4-neighbourhood)."""
    inner = m & shift(m, 1, 0) & shift(m, -1, 0) & shift(m, 0, 1) & shift(m, 0, -1)
    return m & ~inner


def erode(m, n=1):
    for _ in range(n):
        m = m & ~border(m)
    return m


def lit_edge(m):
    """Inner texels on the lit side (upright -x and +y face the light after the -45 deg display tilt)."""
    return m & (~shift(m, 1, 0) | ~shift(m, 0, 1))


def shadow_edge(m):
    return m & (~shift(m, -1, 0) | ~shift(m, 0, -1))


def shade_ramp(cv, mask, r, field_, outline=True, lo=1, hi=None):
    """Quantise a 0..1 field onto ramp tones lo..hi inside mask; outline tone 0 on the silhouette."""
    hi = len(r) - 1 if hi is None else hi
    idx = np.clip(np.round(lo + field_ * (hi - lo)), lo, hi).astype(int)
    for i in range(lo, hi + 1):
        cv.fill(mask & (idx == i), r[i])
    if outline:
        cv.fill(border(mask), r[0])


# ------------------------------------------------------------------------------------------- model building
@dataclass
class Part:
    """A painted part. Elements of the part project their south/north faces onto the part canvas."""
    name: str
    canvas: Canvas
    side: dict = field(default_factory=dict)  # optional override colours per side role


@dataclass
class El:
    part: Part
    frm: tuple  # T
    to: tuple   # T  (z relative to the centre plane)
    card: bool = False          # only south / north (alpha silhouette)
    faces: tuple = ("north", "south", "east", "west", "up", "down")
    rot: tuple | None = None    # (axis, angle, origin T)
    glow: bool = False
    side_tone: dict = field(default_factory=dict)  # face -> rgb override for side strips
    name: str = ""
    off: tuple = (0, 0)         # placement offset: world (x, y) = canvas (x, y) + off
    portal: bool = False        # drawn with the vanilla end portal shader (separate composite child)


class Atlas:
    def __init__(self, size=128):
        self.size = size
        self.img = np.zeros((size, size, 4), np.uint8)
        self.cx = self.cy = self.row_h = 0
        self.cache = {}

    def put(self, arr, key=None):
        if key is not None and key in self.cache:
            return self.cache[key]
        h, w = arr.shape[:2]
        if self.cx + w > self.size:
            self.cx, self.cy, self.row_h = 0, self.cy + self.row_h, 0
        if self.cy + h > self.size:
            raise ValueError("atlas full")
        self.img[self.cy:self.cy + h, self.cx:self.cx + w] = arr
        pos = (self.cx, self.cy)
        self.cx += w
        self.row_h = max(self.row_h, h)
        if key is not None:
            self.cache[key] = pos
        return pos

    def used(self):
        return self.cy + self.row_h


def r4(v):
    return round(float(v), 4)


def material_noise(arr, seed):
    """Vanilla-style material grain on a side strip (like the bosses' per-face textures): sparse darker and lighter
    texels plus a darker line where the face meets the front, instead of one flat colour per row."""
    h, w = arr.shape[:2]
    J, I = np.mgrid[0:h, 0:w]
    n = np.sin(I * 12.9898 + J * 78.233 + seed * 3.7) * 43758.5453
    n = n - np.floor(n)
    rgb = arr[..., :3].astype(np.float32)
    rgb = np.where((n < 0.20)[..., None], rgb * 0.84, rgb)
    rgb = np.where((n > 0.86)[..., None], np.minimum(255, rgb * 1.12 + 6), rgb)
    return np.clip(rgb, 0, 255).astype(arr.dtype)


def build_elements(els, atlas, tex="#main"):
    """Pack part canvases and side strips, emit JSON elements (item px, centre x = z = 8)."""
    S = 16.0 / atlas.size
    part_pos = {}
    out = []
    for e in els:
        cv = e.part.canvas
        if e.part.name not in part_pos:
            part_pos[e.part.name] = atlas.put(cv.image(), key=("part", e.part.name))
        px0, py0 = part_pos[e.part.name]
        (x0, y0, z0), (x1, y1, z1) = e.frm, e.to
        ox, oy = e.off
        c0, c1 = int(round(x0 - ox - cv.x0)), int(round(x1 - ox - cv.x0))
        rr0, rr1 = int(round(cv.y1 - (y1 - oy))), int(round(cv.y1 - (y0 - oy)))
        assert 0 <= c0 < c1 <= cv.w and 0 <= rr0 < rr1 <= cv.h, (e.part.name, e.name, e.frm, e.to)
        faces = {}
        uv = lambda u0, v0, u1, v1: [r4(u0 * S), r4(v0 * S), r4(u1 * S), r4(v1 * S)]
        if "south" in e.faces:
            faces["south"] = {"uv": uv(px0 + c0, py0 + rr0, px0 + c1, py0 + rr1), "texture": tex}
        if "north" in e.faces:
            faces["north"] = {"uv": uv(px0 + c1, py0 + rr0, px0 + c0, py0 + rr1), "texture": tex}
        if not e.card:
            img = cv.image()
            th = max(1, int(round(z1 - z0)))

            def strip_cols(col_idx):  # per row colour from the canvas column (nearest opaque inward)
                rows = []
                step = 1 if col_idx == c0 else -1
                for r in range(rr0, rr1):
                    c = col_idx
                    while img[r, c, 3] == 0 and c0 <= c + step < c1:
                        c += step
                    rows.append(img[r, c])
                return np.array(rows)

            def strip_rows(row_idx):
                cols = []
                step = 1 if row_idx == rr0 else -1
                for c in range(c0, c1):
                    r = row_idx
                    while img[r, c, 3] == 0 and rr0 <= r + step < rr1:
                        r += step
                    cols.append(img[r, c])
                return np.array(cols)

            for f in ("east", "west"):
                if f not in e.faces:
                    continue
                col = strip_cols(c1 - 1 if f == "east" else c0)
                arr = np.repeat(col[:, None, :], th, axis=1).copy()
                if f in e.side_tone:
                    arr[..., :3] = e.side_tone[f]
                if SIDE_GRAIN:
                    arr[..., :3] = material_noise(arr, (sum(map(ord, e.part.name + f)) * 31 + c0 * 7 + rr0) % 997)
                arr[..., 3] = 255
                u, v = atlas.put(arr, key=(e.part.name, f, c0, c1, rr0, rr1, th, str(e.side_tone.get(f))))
                faces[f] = {"uv": uv(u, v, u + th, v + (rr1 - rr0)), "texture": tex}
            for f in ("up", "down"):
                if f not in e.faces:
                    continue
                row = strip_rows(rr0 if f == "up" else rr1 - 1)
                arr = np.repeat(row[None, :, :], th, axis=0).copy()
                if f in e.side_tone:
                    arr[..., :3] = e.side_tone[f]
                if SIDE_GRAIN:
                    arr[..., :3] = material_noise(arr, (sum(map(ord, e.part.name + f)) * 31 + c0 * 7 + rr0) % 997 + 1)
                arr[..., 3] = 255
                u, v = atlas.put(arr, key=(e.part.name, f, c0, c1, rr0, rr1, th, str(e.side_tone.get(f))))
                faces[f] = {"uv": uv(u, v, u + (c1 - c0), v + th), "texture": tex}
        el = {"name": e.name or e.part.name,
              "from": [r4(8 + x0 / D), r4(y0 / D), r4(8 + z0 / D)],
              "to": [r4(8 + x1 / D), r4(y1 / D), r4(8 + z1 / D)],
              "faces": faces}
        if e.rot:
            ax, ang, o = e.rot
            el["rotation"] = {"axis": ax, "angle": ang, "origin": [r4(8 + o[0] / D), r4(o[1] / D), r4(8 + o[2] / D)]}
        if e.glow:
            el["forge_data"] = {"block_light": 15, "sky_light": 15}
            el["shade"] = False
        out.append(el)
    return out


# ------------------------------------------------------------------------------------------- display
VANILLA_HANDHELD = {
    "thirdperson_righthand": {"rotation": [0, -90, 55], "translation": [0, 4, 0.5], "scale": [0.85, 0.85, 0.85]},
    "thirdperson_lefthand": {"rotation": [0, 90, -55], "translation": [0, 4, 0.5], "scale": [0.85, 0.85, 0.85]},
    "firstperson_righthand": {"rotation": [0, -90, 25], "translation": [1.13, 3.2, 1.13], "scale": [0.68, 0.68, 0.68]},
    "firstperson_lefthand": {"rotation": [0, 90, -25], "translation": [1.13, 3.2, 1.13], "scale": [0.68, 0.68, 0.68]},
    "ground": {"translation": [0, 2, 0], "scale": [0.5, 0.5, 0.5]},
    "gui": {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [1, 1, 1]},
    "head": {"rotation": [0, 180, 0], "translation": [0, 13, 7], "scale": [1, 1, 1]},
    "fixed": {"rotation": [0, 180, 0], "scale": [1, 1, 1]},
}
HAND_VIEWS = ("thirdperson_righthand", "thirdperson_lefthand", "firstperson_righthand", "firstperson_lefthand")


def rot(axis, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return {"x": np.array([[1, 0, 0], [0, c, -s], [0, s, c]]),
            "y": np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]),
            "z": np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])}[axis]


def euler_xyz(r):
    return rot("x", r[0]) @ rot("y", r[1]) @ rot("z", r[2])


def to_euler_xyz(R):
    """Inverse of euler_xyz (Quaternionf.rotationXYZ order)."""
    b = math.asin(max(-1.0, min(1.0, R[0, 2])))
    if abs(math.cos(b)) > 1e-6:
        a = math.atan2(-R[1, 2], R[2, 2])
        c = math.atan2(-R[0, 1], R[0, 0])
    else:
        a = math.atan2(R[2, 1], R[1, 1])
        c = 0.0
    return [math.degrees(a), math.degrees(b), math.degrees(c)]


def element_points(elements):
    pts = []
    for e in elements:
        f, t = e["from"], e["to"]
        P = np.array([[x, y, z] for x in (f[0], t[0]) for y in (f[1], t[1]) for z in (f[2], t[2])], float)
        if "rotation" in e:
            r = e["rotation"]
            o = np.array(r["origin"], float)
            P = (P - o) @ rot(r["axis"], r["angle"]).T + o
        pts.append(P)
    return np.concatenate(pts)


def tilted_display(grip_y_px, hand_scale=1.0, tilt=-45.0, base=VANILLA_HANDHELD, points=None, slot=15.5, fp_scale=None):
    """Vanilla handheld transforms composed with the upright -> diagonal tilt (about the item centre).

    Hand views additionally scale by hand_scale about the grip, so the hand still holds the grip; with fp_scale the
    first-person views use that factor instead (long blades must not cover half the screen).
    With points (model corners, px), gui and fixed are fitted into a slot-size box and centred."""
    Rt = rot("z", tilt)
    c = np.array([8.0, 8.0, 8.0])
    fit, ctr = 1.0, np.zeros(3)
    if points is not None:
        q = (points - c) @ Rt.T
        lo, hi = q.min(0), q.max(0)
        fit = min(1.0, slot / max(hi[0] - lo[0], hi[1] - lo[1]))
        ctr = np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, 0.0])
    grip_d = c + Rt @ (np.array([8.0, grip_y_px, 8.0]) - c)  # grip in the vanilla diagonal item space
    disp = {}
    for view, v in base.items():
        Rv = euler_xyz(v.get("rotation", [0, 0, 0]))
        s = v.get("scale", [1, 1, 1])[0]
        T = np.array(v.get("translation", [0, 0, 0]), float)
        f = hand_scale if view in HAND_VIEWS else 1.0
        if fp_scale is not None and view.startswith("firstperson"):
            f = fp_scale
        T = T + Rv @ ((grip_d - c) * s * (1 - f))
        R = Rv @ Rt
        if view in ("gui", "fixed", "ground", "head") and points is not None:
            s = s * fit
            if view in ("gui", "fixed"):
                T = T - Rv @ (ctr * s)
        e = to_euler_xyz(R)
        assert np.allclose(euler_xyz(e), R, atol=1e-6)
        disp[view] = {"rotation": [r4(a) for a in e], "translation": [r4(t) for t in T], "scale": [r4(s * f)] * 3}
    return disp


# ------------------------------------------------------------------------------------------- write
def write_model(path_json, path_png, tex_ref, elements, atlas, display, gui_sprite_ref=None, credit=""):
    used = atlas.used()
    size = atlas.size
    while size > 32 and used <= size // 2 and atlas.img[:, size // 2:].max() == 0:
        size //= 2
    img = atlas.img[:size, :size]
    if size != atlas.size:  # rescale uv to the cropped atlas
        k = atlas.size / size
        for el in elements:
            for f in el["faces"].values():
                f["uv"] = [r4(u * k) for u in f["uv"]]
    Image.fromarray(img, "RGBA").save(path_png)
    particle = gui_sprite_ref or tex_ref
    base = {"credit": credit, "texture_size": [size, size], "gui_light": "front",
            "textures": {"main": tex_ref, "particle": particle}, "elements": elements, "display": display}
    model = base
    if gui_sprite_ref:
        model = {"credit": credit, "loader": "forge:separate_transforms",
                 "gui_light": "front",
                 "textures": {"particle": particle},
                 "base": base,
                 "perspectives": {"gui": {"parent": "minecraft:item/handheld", "textures": {"layer0": gui_sprite_ref}}}}
    path_json.write_text(json.dumps(model, indent=1) + "\n", encoding="utf-8")
    return size


# ------------------------------------------------------------------------------------------- lit painting
LIGHT = np.array([-1.0, 0.45]) / np.hypot(1.0, 0.45)  # upright frame: light from -x (upper left after the tilt)


def local_light(theta):
    """World light direction expressed in the canvas frame of an element rotated by theta (deg, about z)."""
    a = np.radians(-theta)
    c, s = np.cos(a), np.sin(a)
    return np.array([c * LIGHT[0] - s * LIGHT[1], s * LIGHT[0] + c * LIGHT[1]])


def rim(m, d):
    """Texels of m whose neighbour one step towards direction d (canvas x right, y up) is outside m."""
    dx = int(np.sign(np.round(d[0] * 1.3)))
    dy = int(np.sign(np.round(d[1] * 1.3)))
    out = np.zeros_like(m)
    if dx:
        out |= m & ~shift(m, -dx, 0)
    if dy:
        out |= m & ~shift(m, 0, dy)
    return out


def lit_solid(cv, m, r, theta=0.0, base=0.5, contrast=0.35, along=0.0, rim_hi=1, rim_lo=1, lo=1, hi=None,
              mottle=0.16, seed=0, ridge=0.0):
    """Light-direction shading for a part (no outline): gradient towards the light, lit rim +, shadow rim -."""
    if not m.any():
        return
    L = local_light(theta)
    X, Y = cv.X, cv.Y
    cx, cy = X[m].mean(), Y[m].mean()
    ext = max(1.0, np.abs(X[m] - cx).max(), np.abs(Y[m] - cy).max())
    f = base + contrast * ((X - cx) * L[0] + (Y - cy) * L[1]) / ext
    if along:
        f = f + along * (Y - cy) / max(1.0, np.abs(Y[m] - cy).max())
    if mottle:
        h = np.sin((np.floor(X / 2) * 12.9898 + np.floor(Y / 2) * 78.233 + seed) * 1.0) * 43758.5453
        f = f + mottle * ((h - np.floor(h)) - 0.5)
    if ridge:  # sculpted ridge line along the long axis of the part
        if (X[m].max() - X[m].min()) <= (Y[m].max() - Y[m].min()):
            f = np.where(np.abs(X - cx) < 0.55, f + ridge, f)
        else:
            f = np.where(np.abs(Y - cy) < 0.55, f + ridge, f)
    hi = len(r) - 1 if hi is None else hi
    n = hi - lo
    if rim_hi:
        f = np.where(rim(m, L), f + rim_hi / max(1, n), f)
    if rim_lo:
        f = np.where(rim(m, -L), f - rim_lo / max(1, n), f)
    shade_ramp(cv, m, r, np.clip(f, 0, 1), outline=False, lo=lo, hi=hi)
    # specular point: the lit-rim texel furthest towards the light gets the brightest tone (crisp metal read)
    lr = rim(m, L)
    if lr.sum() >= 3 and m.sum() >= 24:   # only on larger parts: on small steps the side strips turned white
        ys, xs = np.nonzero(lr)
        d = (X[ys, xs] - cx) * L[0] + (Y[ys, xs] - cy) * L[1]
        k = int(np.argmax(d))
        cv.rgb[ys[k], xs[k]] = r[hi]


def seg(part_name, canvas_painter, p0, ang, length, width, zh, ramp_, **paint):
    """A straight segment from p0 (T) pointing at ang (deg from +y, + leans to -x), any multiple of 22.5.

    Returns (Part, El). Boxes stay within the allowed -45..45 rotation by swapping to a horizontal box."""
    ang = ((ang + 180) % 360) - 180
    x0, y0 = p0
    w2 = width / 2
    if -45 <= ang <= 45:
        frm, to, theta = (x0 - w2, y0, -zh), (x0 + w2, y0 + length, zh), ang
    elif 45 < ang <= 135:      # horizontal, pointing -x
        frm, to, theta = (x0 - length, y0 - w2, -zh), (x0, y0 + w2, zh), ang - 90
    elif -135 <= ang < -45:    # horizontal, pointing +x
        frm, to, theta = (x0, y0 - w2, -zh), (x0 + length, y0 + w2, zh), ang + 90
    else:                      # pointing down
        frm, to, theta = (x0 - w2, y0 - length, -zh), (x0 + w2, y0, zh), ang - 180 if ang > 0 else ang + 180
    W, H = int(round(to[0] - frm[0])), int(round(to[1] - frm[1]))
    cv = Canvas(0, 0, W, H)
    m = cv.poly([(0, 0), (W, 0), (W, H), (0, H)])
    canvas_painter(cv, m, ramp_, theta=theta, **paint)
    part = Part(part_name, cv)
    el = El(part, frm, to, rot=("z", theta, (x0, y0, 0)) if theta else None, off=(frm[0], frm[1]), name=part_name)
    return part, el, theta


def tip_point(p0, ang, length):
    a = np.radians(ang)
    return (p0[0] - np.sin(a) * length, p0[1] + np.cos(a) * length)
