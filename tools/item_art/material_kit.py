"""Per-material surface patterns for item and armour atlases (boss-texture level: every face carries its material).

The generators paint with small tone ramps (outline .. highlight). This pass looks up every opaque texel whose colour
is a ramp tone, asks the ramp's material pattern for a tone offset at that texel and blends towards the neighbouring
ramp tone. Offsets are quantised to thirds of a tone step, so the result stays crisp Minecraft pixels on the ramp's
own hue line, only with in-between shades: brushed steel streaks, netherite bands, obsidian shards with a glint,
hammered gold dimples, crystal facets, stitched leather, bark fibres with moss, ivory pores, stone veins, gel bubbles.

Colours that are not ramp tones (decals, star fields, portal, glow art) and outline tones are left unchanged.
Patterns use atlas texel coordinates, so a face keeps one continuous pattern and shared strips stay shared.
"""
from __future__ import annotations

import numpy as np

STEP = 1.0 / 3.0


def _h(*v):
    """Deterministic hash of integers -> [0, 1)."""
    x = 2166136261
    for a in v:
        x = ((x ^ (int(a) & 0xFFFFFFFF)) * 16777619) & 0xFFFFFFFF
        x ^= x >> 13
        x = (x * 1274126177) & 0xFFFFFFFF
    return ((x ^ (x >> 16)) & 0xFFFF) / 65536.0


# ---------------------------------------------------------------------------------------------- patterns
# each pattern: (x, y, seed) -> (tone offset, tint rgb | None, tint amount)

def steel(x, y, s):
    """Brushed steel: long horizontal streaks of varying length, rare bright scratch."""
    L = 4 + int(_h(y, s, 1) * 5)
    seg = (x + int(_h(y, s) * 9)) // L
    v = _h(seg, y, s)
    if _h(x, y, s, 9) > 0.975:
        return 2 * STEP, None, 0
    return (-STEP if v < 0.3 else (STEP if v > 0.74 else 0.0)), None, 0


def netherite(x, y, s):
    """Netherite: dark horizontal bands in pairs of rows, broken segments, rare warm debris fleck."""
    band = (y + int(_h(x // 6, s) * 3)) % 4
    v = _h((x + y * 3) // 3, y, s)
    if _h(x, y, s, 3) > 0.985:
        return STEP, (176, 108, 72), 0.35
    if band == 0:
        return (-2 * STEP if v < 0.6 else -STEP), None, 0
    if band == 2 and v > 0.7:
        return STEP, None, 0
    return 0.0, None, 0


def obsidian(x, y, s):
    """Obsidian: jittered 3x3 shards, each its own shade; shard top-left glints violet, bottom-right edge dark."""
    ox = (y // 3) % 2 * 2
    cx, cy = (x + ox) // 3, y // 3
    lx, ly = (x + ox) % 3, y % 3
    v = _h(cx, cy, s)
    d = (-STEP if v < 0.3 else (STEP if v > 0.72 else 0.0))
    if v > 0.82 and lx == 0 and ly == 0:
        return 3 * STEP, (196, 150, 255), 0.3
    if lx == 2 and ly == 2:
        return d - STEP, None, 0
    return d, None, 0


def gold(x, y, s):
    """Hammered gold: rows of dimples (lit upper-left rim, shaded lower-right), sparse sun glints."""
    ox = (y // 3) % 2
    lx, ly = (x + ox * 2) % 3, y % 3
    k = _h((x + ox * 2) // 3, y // 3, s)
    if _h(x, y, s, 5) > 0.97:
        return 3 * STEP, None, 0
    if k < 0.35:
        return 0.0, None, 0   # flat patch between the dimples
    if lx == 0 and ly == 0:
        return 2 * STEP, None, 0
    if lx == 2 and ly == 2:
        return -2 * STEP, None, 0
    if lx == 1 and ly == 1:
        return -STEP, (190, 110, 40), 0.18
    return 0.0, None, 0


def crystal(x, y, s):
    """Crystal: large diamond facets (one shade each), a lit line on every facet's upper edge, a shaded lower
    edge, rare sparkles. Clean planes instead of per-texel noise."""
    u, v = x + y, x - y + 96
    cu, cv = u // 6, v // 6
    lu = u % 6
    k = _h(cu, cv, s)
    if _h(x, y, s, 7) > 0.985:
        return 3 * STEP, None, 0
    if lu == 0:
        return 2 * STEP, None, 0
    if lu == 5:
        return -STEP, None, 0
    return (-STEP if k < 0.33 else (STEP if k > 0.67 else 0.0)), None, 0


def silver(x, y, s):
    """Polished silver / enamelled plate (near-white ramps): engraved filigree lines and long brushed streaks,
    strong enough to read on white."""
    if (x + 2 * y) % 13 == 0 and _h(x // 5, y // 5, s, 2) > 0.35:
        return -3 * STEP, None, 0
    if (2 * x - y) % 17 == 0 and _h(x // 5, y // 5, s, 3) > 0.55:
        return -2 * STEP, None, 0
    L = 5 + int(_h(y, s, 1) * 6)
    seg = (x + int(_h(y, s) * 11)) // L
    w = _h(seg, y, s)
    return (-STEP if w < 0.28 else (STEP if w > 0.8 else 0.0)), None, 0


def leather(x, y, s):
    """Leather wrap: soft mottle, a stitch row every 4 texels and a shadow under it."""
    r = (y + s) % 4
    if r == 0:
        return ((2 * STEP, (232, 214, 170), 0.22) if x % 3 == 0 else (-STEP, None, 0))
    if r == 1:
        return -STEP, None, 0
    v = _h(x // 2, y // 2, s)
    return (-STEP if v < 0.3 else (STEP if v > 0.78 else 0.0)), None, 0


def cloth(x, y, s):
    """Woven cloth: fine twill diagonal with a darker weft line every 5 rows."""
    if (y + s) % 5 == 0:
        return -STEP, None, 0
    return (STEP if (x + y) % 3 == 0 else (-STEP if (x - y) % 4 == 0 else 0.0)), None, 0


def bark(x, y, s):
    """Bark: vertical fibre runs with dark cracks; mossy clumps tinted green."""
    L = 3 + int(_h(x, s, 2) * 4)
    seg = (y + int(_h(x, s) * 7)) // L
    v = _h(x, seg, s)
    d = -2 * STEP if v < 0.22 else (STEP if v > 0.8 else 0.0)
    if _h(x // 4, y // 3, s, 11) > 0.74 and _h(x, y, s, 12) > 0.35:
        return d + STEP, (86, 132, 44), 0.5
    return d, None, 0


def moss(x, y, s):
    """Leaves and moss: clumped light and dark blobs with tiny bright tips."""
    if _h(x, y, s, 4) > 0.93:
        return 3 * STEP, None, 0
    v = _h(x // 2, y // 2, s)
    return (-2 * STEP if v < 0.2 else (-STEP if v < 0.42 else (STEP if v > 0.75 else 0.0))), None, 0


def ivory(x, y, s):
    """Ivory / bone: fine pores, hairline cracks, warm mottle."""
    if _h(x, y, s, 6) > 0.93:
        return -2 * STEP, None, 0
    if (x - 2 * y) % 11 == 0 and _h(x // 3, y // 3, s) > 0.5:
        return -STEP, (140, 110, 70), 0.2
    v = _h(x // 2, y // 2, s, 1)
    return (STEP if v > 0.7 else (-STEP if v < 0.25 else 0.0)), None, 0


def stone(x, y, s):
    """Polished stone / onyx: pale meandering veins over coarse mottle."""
    wob = int(_h(y // 3, s, 8) * 4)
    if (x + 2 * y + wob) % 9 == 0 and _h(x // 4, y // 4, s, 2) > 0.3:
        return 2 * STEP, (205, 196, 232), 0.22
    v = _h(x // 3, y // 2, s)
    return (-STEP if v < 0.3 else (STEP if v > 0.75 else 0.0)), None, 0


def gel(x, y, s):
    """Slime gel: soft clouds with bubbles (bright core, dark rim below right)."""
    cx, cy = x // 4, y // 4
    if _h(cx, cy, s, 3) > 0.55:
        bx, by = cx * 4 + 1 + int(_h(cx, cy, s, 5) * 2), cy * 4 + 1 + int(_h(cx, cy, s, 6) * 2)
        if (x, y) == (bx, by):
            return 3 * STEP, None, 0
        if (x, y) in ((bx + 1, by + 1), (bx + 1, by), (bx, by + 1)):
            return -STEP, None, 0
    v = _h(x // 2, y // 2, s)
    return (STEP if v > 0.72 else (-STEP if v < 0.22 else 0.0)), None, 0


def blood(x, y, s):
    """Blood-stained metal: dark drip runs from the top of each 8-row block, wet highlights."""
    if _h(x, y, s, 2) > 0.965:
        return 3 * STEP, None, 0
    if _h(x, y // 8, s) > 0.68 and (y % 8) < 2 + int(_h(x, y // 8, s, 1) * 6):
        return -2 * STEP, None, 0
    v = _h(x // 2, y // 2, s, 4)
    return (-STEP if v < 0.25 else (STEP if v > 0.8 else 0.0)), None, 0


def polished(x, y, s):
    """Polished, clean surface (celestial): no grain, only a long soft diagonal sheen and rare glints."""
    if _h(x, y, s, 9) > 0.992:
        return 2 * STEP, None, 0
    return (STEP if (x + y + s) % 11 == 0 else 0.0), None, 0


PATTERNS = dict(polished=polished, silver=silver, steel=steel, netherite=netherite, obsidian=obsidian, gold=gold, crystal=crystal, leather=leather,
                cloth=cloth, bark=bark, moss=moss, ivory=ivory, stone=stone, gel=gel, blood=blood)


# ---------------------------------------------------------------------------------------------- application
def _rgb(c):
    if isinstance(c, str):
        c = c.lstrip("#")
        return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16))
    return tuple(int(round(float(v))) for v in c[:3])


def lookup(ramps):
    """ramps: [(ramp colours, material name[, strength]), ...] -> {rgb: (ramp rgb list, tone index, material)}. First ramp wins."""
    table = {}
    for entry in ramps:
        r, mat = entry[0], entry[1]
        k = entry[2] if len(entry) > 2 else 1.0
        if mat is None:
            continue
        cols = [_rgb(c) for c in r]
        for i, c in enumerate(cols):
            table.setdefault(c, (cols, i, mat, k))
    return table


def tone_at(cols, t, outline=True):
    """Colour at a fractional tone t on the ramp. With outline=True tone 0 is the outline: shading from tone 1 and
    up never goes more than a third of the way into it."""
    lo = (1 if len(cols) > 2 else 0) if outline else 0
    t = max(lo - STEP if outline else 0, min(len(cols) - 1, t))
    a = int(np.floor(t))
    f = t - a
    if a >= len(cols) - 1:
        return np.array(cols[-1], np.float32)
    return np.array(cols[a], np.float32) * (1 - f) + np.array(cols[a + 1], np.float32) * f


WARM = np.array([7.0, 3.0, -6.0], np.float32)    # highlights lean warm,
COOL = np.array([-5.0, -1.0, 7.0], np.float32)    # shadows lean cool (per full tone step)


# materials whose pattern carries hard structure (bands, shards, dimples, facets, veins): drawn stronger
STRONG = {"netherite": 1.5, "obsidian": 1.4, "gold": 1.3, "stone": 1.4, "steel": 1.4, "bark": 1.3, "crystal": 1.2,
          "silver": 1.3, "leather": 1.3}


def apply(img, ramps, seed=0, mask=None, skip_outline=True, strength=1.0, micro=0.1, temper=0.0, bevel=1.0,
          _snap=False):
    """Apply material patterns in place to an RGBA uint8 array (or PIL image, returned converted).

    bevel: tone steps of the panel bevel: on faces at least 3 texels deep, the texel row/column bordering empty
    space or another material is lit on the upper/left side and shaded on the lower/right side, so every plate
    reads with a crisp edge like the bosses' panels.
    micro: amplitude (tones) of a per-texel jitter added before quantising to sixths of a tone, so every material
    shows several in-between shades; temper: strength of the warm-light / cool-shadow hue shift.
    mask: optional bool array; only texels where it is True are touched.
    Returns the number of texels changed."""
    pil = None
    if not isinstance(img, np.ndarray):
        pil = img
        img = np.array(img.convert("RGBA"))
    table = lookup(ramps)
    h, w = img.shape[:2]
    changed = 0
    cache = {}
    snap = {}
    if _snap:   # half-tone bevel colours made by hd(): map them to (ramp, fractional tone)
        for entry in ramps:
            if entry[1] is None:
                continue
            cols = [_rgb(c) for c in entry[0]]
            k = entry[2] if len(entry) > 2 else 1.0
            for i in range(len(cols) - 1):
                for fr in (1 / 3, 0.5, 2 / 3):
                    c = tuple(int(v) for v in np.clip(np.round(tone_at(cols, i + fr, outline=False)), 0, 255))
                    snap.setdefault(c, (cols, i + fr, entry[1], k))
    mid = np.full((h + 4, w + 4), -1, np.int32)   # material id per texel (padded), -1 = empty / unknown
    names = {}
    for y in range(h):
        for x in range(w):
            if img[y, x, 3]:
                hit = table.get((int(img[y, x, 0]), int(img[y, x, 1]), int(img[y, x, 2])))
                mid[y + 2, x + 2] = names.setdefault(id(hit[0]), len(names)) if hit else -2

    def edge(x, y):
        m = mid[y + 2, x + 2]
        same = lambda dx, dy: mid[y + 2 + dy, x + 2 + dx] == m
        e = 0.0
        if not same(0, -1) and same(0, 1) and same(0, 2):
            e += 1
        elif not same(-1, 0) and same(1, 0) and same(2, 0):
            e += 1
        if not same(0, 1) and same(0, -1) and same(0, -2):
            e -= 1
        elif not same(1, 0) and same(-1, 0) and same(-2, 0):
            e -= 1
        return e
    for y in range(h):
        for x in range(w):
            if img[y, x, 3] == 0 or (mask is not None and not mask[y, x]):
                continue
            key = (int(img[y, x, 0]), int(img[y, x, 1]), int(img[y, x, 2]))
            hit = table.get(key)
            if hit is None and _snap:
                hit = snap.get(key)
            if hit is None:
                continue
            cols, t, mat, k = hit
            if skip_outline and t == 0:
                continue
            d, tint, amt = PATTERNS[mat](x, y, seed)
            d = d * strength * k * STRONG.get(mat, 1.0) + micro * (2 * _h(x, y, seed, 77) - 1)
            if bevel:
                d += edge(x, y) * bevel * STEP * 2
            d = round(d * 6) / 6
            if not d and not tint:
                continue
            ck = (key, d, tint, amt)
            c = cache.get(ck)
            if c is None:
                c = tone_at(cols, t + d, skip_outline)
                c = c + (WARM if d > 0 else COOL) * abs(d) * temper * (0.4 + c.mean() / 255.0)
                if tint:
                    tv = np.array(tint, np.float32)
                    tv = tv * (max(8.0, c.mean()) / max(8.0, tv.mean()))   # tint hue at the texel's brightness
                    c = c * (1 - amt) + tv * amt
                c = np.clip(np.round(c), 0, 255).astype(np.uint8)
                cache[ck] = c
            img[y, x, :3] = c
            changed += 1
    if pil is not None:
        from PIL import Image
        return Image.fromarray(img, "RGBA"), changed
    return changed


def colour_count(img):
    a = np.asarray(img)
    m = a[..., 3] > 0
    return len(np.unique(a[m][:, :3].reshape(-1, 3), axis=0))


# ---------------------------------------------------------------------------------------------- HD (density 2)
GROOVED = {"gold", "silver", "steel", "netherite", "obsidian", "stone", "ivory"}   # plate metals and stone


def hd(img, ramps, factor=2, seam=0.5, seed=0, micro=0.08, strength=1.0):
    """Paint a 1-texel-per-pixel atlas at density ``factor`` (boss textures use 2): every texel becomes a
    factor x factor block; where a texel borders a seam (empty space, another material, or a tone jump of two or
    more steps: plate edges, trims, rivets, engraved lines) the half-texel row/column on that side is lit (upper /
    left) or shaded (lower / right) by ``seam`` tones; then the material patterns run at the fine scale.
    The model keeps its UV size; only the PNG gets larger (Minecraft normalises UVs by the declared size).
    Colours that are not ramp tones (glow colours, decals) are only enlarged."""
    from PIL import Image
    src = np.array(img.convert("RGBA")) if not isinstance(img, np.ndarray) else img
    table = lookup(ramps)
    h, w = src.shape[:2]
    info = {}
    for y in range(h):
        for x in range(w):
            if src[y, x, 3]:
                hit = table.get((int(src[y, x, 0]), int(src[y, x, 1]), int(src[y, x, 2])))
                info[(x, y)] = (id(hit[0]), hit[1], hit) if hit else (None, None, None)
    out = np.repeat(np.repeat(src, factor, axis=0), factor, axis=1)

    def seam_to(a, b):
        nb = info.get(b)
        if nb is None:
            return True
        ra, ta, _ = info[a]
        rb, tb, _ = nb
        if ra is None or rb is None:
            return (ra, ta) != (rb, tb) and tuple(src[a[1], a[0], :3]) != tuple(src[b[1], b[0], :3])
        return ra != rb or abs(ta - tb) >= 2

    f = factor
    S = lambda a, b: seam_to(a, b) if a in info else True

    def inset(x, y, dx, dy):
        """Texel one step in from a plate edge in direction (dx, dy) on a plate deep enough for a groove."""
        p, q = (x - dx, y - dy), (x + dx, y + dy)
        return (not S((x, y), p) and S(p, (x - 2 * dx, y - 2 * dy))
                and not S((x, y), q) and not S(q, (x + 2 * dx, y + 2 * dy)))

    for (x, y), (rid, t, hit) in info.items():
        if hit is None:
            continue
        cols = hit[0]
        lit = (seam_to((x, y), (x, y - 1)), seam_to((x, y), (x - 1, y)))
        dark = (seam_to((x, y), (x, y + 1)), seam_to((x, y), (x + 1, y)))
        blk = np.zeros((f, f), np.float32)
        if hit[2] in GROOVED and f >= 2:
            g = {k: inset(x, y, *k) for k in ((0, 1), (1, 0), (0, -1), (-1, 0))}
            if g[(0, 1)] or g[(0, -1)]:          # engraved inner frame: shadowed upper wall, lit lower wall
                blk[0, :] -= 2 * STEP
                blk[f - 1, :] += STEP
            if g[(1, 0)] or g[(-1, 0)]:
                blk[:, 0] -= 2 * STEP
                blk[:, f - 1] += STEP
            if (g[(0, 1)] or g[(0, -1)]) and (g[(1, 0)] or g[(-1, 0)]):   # rivet where two grooves meet
                blk[:, :] = 0
                blk[0, 0] = 1.0
                blk[f - 1, f - 1] = -1.0
                blk[0, f - 1] = blk[f - 1, 0] = -STEP
        if not (any(lit) or any(dark) or blk.any()):
            continue
        for j in range(f):
            for i in range(f):
                d = float(blk[j, i])
                if (lit[0] and j == 0) or (lit[1] and i == 0):
                    d += seam
                if (dark[0] and j == f - 1) or (dark[1] and i == f - 1):
                    d -= seam
                if d:
                    c = tone_at(cols, t + max(-1.0, min(1.0, d)), outline=False)
                    out[y * f + j, x * f + i, :3] = np.clip(np.round(c), 0, 255)
    # patterns at the fine scale: snap the bevelled colours back onto ramp tones first so the lookup still hits
    apply(out, ramps, seed=seed, skip_outline=False, micro=micro, bevel=0, strength=strength, _snap=True)
    return Image.fromarray(out, "RGBA")


# ---------------------------------------------------------------------------------------------- HD motifs
class Engraver:
    """Draw engraved / inlaid motifs onto an HD atlas region. Every texel is first matched to the nearest tone of a
    material ramp (sixth-tone samples, so patterned and bevelled texels are recognised); texels that match no ramp
    (glow colours, decals) are never touched. Coordinates are local to a face rectangle (x0, y0, w, h) and are
    mirrored horizontally for the left twin of a mirrored pair."""

    def __init__(self, arr, ramps):
        self.a = arr
        self.samples = []
        for entry in ramps:
            if entry[1] is None:
                continue
            cols = [_rgb(c) for c in entry[0]]
            for k in range((len(cols) - 1) * 6 + 1):
                t = k / 6
                self.samples.append((tone_at(cols, t, outline=False), cols, t))
        self.S = np.array([s[0] for s in self.samples], np.float32)
        self.rect = (0, 0, self.a.shape[1], self.a.shape[0])
        self.mirror = False

    def face(self, rect, mirror=False):
        self.rect, self.mirror = rect, mirror
        return self

    def _xy(self, x, y):
        x0, y0, w, h = self.rect
        if not (0 <= x < w and 0 <= y < h):
            return None
        return (x0 + (w - 1 - x if self.mirror else x), y0 + y)

    def _match(self, X, Y):
        if self.a[Y, X, 3] == 0:
            return None
        d = np.abs(self.S - self.a[Y, X, :3].astype(np.float32)).sum(1)
        i = int(np.argmin(d))
        return self.samples[i] if d[i] <= 14 else None

    def shift(self, x, y, dt):
        p = self._xy(x, y)
        if p is None:
            return
        m = self._match(*p)
        if m is None:
            return
        _, cols, t = m
        self.a[p[1], p[0], :3] = np.clip(np.round(tone_at(cols, t + dt, outline=False)), 0, 255)

    def paint(self, x, y, ramp, t):
        p = self._xy(x, y)
        if p is None or self._match(*p) is None:
            return
        self.a[p[1], p[0], :3] = np.clip(np.round(tone_at([_rgb(c) for c in ramp], t, outline=False)), 0, 255)

    @staticmethod
    def _line(x0, y0, x1, y1):
        pts = []
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
        err = dx + dy
        while True:
            pts.append((x0, y0))
            if (x0, y0) == (x1, y1):
                return pts
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def engrave(self, pts, depth=1.0):
        """Cut line: the line texel darker, the texel below it lit (light from above), like a chisel groove."""
        pts = list(pts)
        s = set(pts)
        for x, y in pts:
            self.shift(x, y, -depth)
        for x, y in pts:
            if (x, y + 1) not in s:
                self.shift(x, y + 1, depth / 2)

    def inlay(self, pts, ramp, t=3.0, shadow=True):
        """Metal inlay: the line in another material (gold in silver, amethyst in obsidian) with a contact shadow."""
        pts = list(pts)
        s = set(pts)
        for x, y in pts:
            if shadow and (x, y + 1) not in s:
                self.shift(x, y + 1, -2 * STEP)
        for x, y in pts:
            self.paint(x, y, ramp, t)

    def line(self, x0, y0, x1, y1):
        return self._line(int(x0), int(y0), int(x1), int(y1))

    def stud(self, x, y, ramp, t=3.0):
        """2 x 2 boss: lit top-left, deep bottom-right."""
        self.paint(x, y, ramp, min(len(ramp) - 1, t + 1))
        self.paint(x + 1, y, ramp, t)
        self.paint(x, y + 1, ramp, t)
        self.paint(x + 1, y + 1, ramp, max(0, t - 1.5))
