"""Reaper scythes for all five sets (Sith, Voidbound, Balance, Celestial, Living), 64x64 texels.

Design: owner-approved concept v4 "V1 Klaue" (scratchpad concepts_weapons_v4, 30.11.2026). Thin staff from the
pommel at the bottom left up to a compact head collar at the top centre; the blade leaves the head to the right,
bows outward and claws DOWN to a needle tip at about mid-staff height, so a wide wedge-shaped hollow opens between
blade and staff (Lambda silhouette). Back spikes lean towards the head; rings and a grip wrap on the staff; a gem in
the collar carries the set motif; pommel cap + orb + short spike.

Final pixel pass on top of the concept (owner brief 30.11.2026):
  * Celestial: the star on the head sits on a deep sky disc in white-gold, so it reads (was white on pale blue).
  * Sith: the blade body is one tone lighter (#474755 instead of #31313b) so it no longer melts into the outline.
  * orphan pixels (a colour that touches no pixel of the same colour) are folded into their material neighbours.
  * <= 16 colours per sprite (least-used near-duplicates merged), opaque or fully transparent only.

Every pixel carries (material, tone 1..5, role). The role sets the extrusion depth of the GeckoLib geo
(build_scythes.py: staff 1, blade 2, spine / spikes / head / rings / pommel 3, gem 4 texels) and which pixels go into
the glowmask. Coordinates are authored in 64-px units with the light from the upper left.
"""
from __future__ import annotations

import math

N = 64

# ramps: outline, deep, dark, mid, light, hi   (shadows cooler, highlights warmer)
RAMPS = {
    "gold":     ["4a2c06", "8a5a0a", "c2840e", "e8b218", "fde35a", "fff8c0"],
    "ivory":    ["4a3f30", "8c806a", "b5ab92", "d8d0b8", "f0eadb", "fffdf6"],
    "onyx":     ["07060b", "141020", "221b30", "302842", "463c5c", "6c608a"],
    "wgold":    ["4c3c18", "8e7840", "bca86a", "e0d09a", "f6eccc", "ffffff"],
    "sky":      ["0e2a56", "1d4f90", "3784c8", "68b4ee", "a6dcfe", "f2fbff"],
    "holy":     ["2e3a58", "5c6e96", "8ea2c4", "bccde4", "e2ecf9", "ffffff"],
    "bark":     ["1c1007", "382210", "55371b", "71502b", "8d6939", "a8844c"],
    "leaf":     ["0c2409", "1e4a15", "347221", "509c31", "7ac446", "c0ea86"],
    "lcrys":    ["052e1a", "0b5631", "17844b", "2cba68", "72e49a", "d4ffe4"],
    "obsid":    ["040208", "120a1e", "1e1432", "2e1f48", "44306a", "6a52a0"],
    "vmag":     ["2a0630", "5c0e68", "9a1aa8", "d03cdc", "f07cf6", "fba6fc"],   # top tone rose, not white
    "crimson":  ["1a0205", "3e060d", "6c0c19", "a01625", "d83034", "ff8a78"],
    "bsteel":   ["070709", "141419", "212128", "31313b", "474755", "70707f"],
    "redcloth": ["220307", "480a11", "76131f", "a2212b", "c63f3b", "e66f5a"],
    "portal":   ["03080c", "0b2a30", "155a5c", "2ea89c", "7ee8d4", "e6fff8"],   # end-portal teal sparks
    "blood":    ["140003", "2e0207", "520710", "7a0c18", "a81a22", "d23a34"],
    "bloom":    ["4a1030", "8a2a5a", "c4568a", "ec8cb6", "fcc0da", "fff0f6"],   # wild-rose petals
    "rose":     ["1a0608", "3a0e12", "5e1a1c", "84302a", "a8503c", "c87858"],   # rose-thorn tips
}


def _hx(h):
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


RGB = {k: [_hx(c) for c in v] for k, v in RAMPS.items()}

# extrusion depth in texels per role (outline pixels take the deepest 4-neighbour)
DEPTH = {"staff": 1, "wrap": 1, "blade": 2, "edge": 2, "spine": 3, "spike": 3, "head": 3, "band": 3,
         "pommel": 3, "gem": 4, "motif": 4}

# set palettes (concept v4) + the final-pass tweaks
PAL = {
    "sith":      dict(staff="bsteel", metal="bsteel", spine="bsteel", edge="crimson", spike="crimson", gem="crimson",
                      band="crimson", head="bsteel", wrap="redcloth", body_tone=4),
    "voidbound": dict(staff="obsid", metal="obsid", spine="obsid", edge="vmag", spike="vmag", gem="vmag", band="vmag",
                      head="obsid", wrap="vmag", motif="eye", edge_tone=3),
    "balance":   dict(staff="onyx", metal="gold", spine="onyx", edge="ivory", spike="gold", gem="gold", band="gold",
                      head="onyx", wrap="ivory", motif="yinyang", body_tone=3),
    "celestial": dict(staff="wgold", metal="holy", spine="wgold", edge="sky", spike="wgold", gem="sky", band="sky",
                      head="holy", wrap="sky", motif="star", edge_tone=4),   # sky-blue glow, not white
    "living":    dict(staff="bark", metal="leaf", spine="bark", edge="lcrys", spike="bark", gem="lcrys", band="leaf",
                      head="bark", wrap="leaf", motif="leaf", body_tone=2, edge_tone=4),   # green glow, not white
}
KINDS = ("sith", "voidbound", "balance", "celestial", "living")

# glowmask: (role, material) pairs that glow per set (None = any material); balance does not glow
GLOW = {
    "sith":      {("edge-line", "crimson"), ("gem", "crimson"), ("motif", "crimson")},
    "voidbound": {("edge-line", "vmag"), ("motif", None)},
    "balance":   set(),
    "celestial": {("motif", None), ("edge-line", "sky")},
    "living":    {("edge-line", "lcrys"), ("gem", "lcrys"), ("motif", "lcrys")},
}

# V1 "Klaue" geometry (64 units): butt bottom-left, head top-centre, blade back = cubic bezier P0..tip
GEOM = dict(butt=(5.5, 59.5), head=(35.0, 10.0), P0=(37.5, 6.5), P1=(52.0, 3.5), P2=(61.5, 25.0), tip=(56.0, 51.0),
            heel=0.21, spikes=7, spike_len=6.0, rings=(0.36, 0.62), wrap=(0.06, 0.22))
# per-set blade silhouettes (staff, grip and head stay shared so hands and swing animation carry over):
#   sith = the V1 claw (reference), voidbound = hook sickle whose tip curls back in, balance = short broad
#   crescent moon without spikes, celestial = long slim sweeping wing with few feather spikes,
#   living = thorn scythe with a serrated inner edge and long thorns.
BLADES = {
    "sith": {},
    "voidbound": dict(P1=(58.0, 2.0), P2=(63.5, 34.0), tip=(49.0, 50.5), heel=0.19, spikes=9, spike_len=3.6, taper=1.0),
    "balance": dict(P1=(56.0, 4.0), P2=(62.5, 28.0), tip=(53.0, 50.5), heel=0.28, spikes=0, taper=0.8),
    "celestial": dict(P1=(50.0, 2.0), P2=(63.0, 18.0), tip=(59.0, 51.0), heel=0.17, spikes=4, spike_len=8.5, taper=1.25),
    "living": dict(P1=(54.0, 5.0), P2=(61.0, 30.0), tip=(53.5, 50.5), heel=0.25, spikes=5, spike_len=7.5, serrate=1.6),
}
# per-set surface and part styles: spikes, staff, grip wrap, blade pattern
STYLE = {
    "sith": dict(spikes="claw", staff="plain", wrap="diag", blade="hammer"),
    "voidbound": dict(spikes="barbs", staff="segments", wrap="cross", blade="veins"),
    "balance": dict(spikes="studs", staff="spiral2", wrap="bands", blade="split"),
    "celestial": dict(spikes="feathers", staff="spiral", wrap="diamond", blade="feather"),
    "living": dict(spikes="thorns", staff="bark", wrap="vine", blade="leafvein"),
}
GRIP_T = 0.86   # hand position along the staff (0 head .. 1 butt): middle of the grip wrap


# ---------------------------------------------------------------- geometry helpers
def unit(v):
    ln = math.hypot(*v) or 1
    return (v[0] / ln, v[1] / ln)


def bez3(p0, p1, p2, p3, n=400):
    out = []
    for i in range(n):
        t = i / (n - 1)
        a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3
        out.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return out


def polyline(pts, n=400):
    acc = [0.0]
    for a, b in zip(pts, pts[1:]):
        acc.append(acc[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    out, j = [], 0
    for i in range(n):
        s = acc[-1] * i / (n - 1)
        while j < len(acc) - 2 and acc[j + 1] < s:
            j += 1
        u = (s - acc[j]) / ((acc[j + 1] - acc[j]) or 1)
        a, b = pts[j], pts[j + 1]
        out.append((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u))
    return out


class Canvas:
    """Pixel -> (material, tone 1..5, role). Material '@out' / '@sh' = outline (lit / shadow side), the role
    then names the darkest neighbouring material."""

    def __init__(self, n):
        self.w = self.h = n
        self.px: dict[tuple[int, int], tuple] = {}

    def set(self, x, y, mat, tone=3, role="blade"):
        x, y = int(x), int(y)
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[(x, y)] = (mat, max(1, min(5, tone)), role)

    def paint(self, fn, box=None):
        """fn(cx, cy) at every pixel centre -> (mat, tone, role) | None."""
        x0, y0, x1, y1 = box or (0, 0, self.w, self.h)
        for y in range(max(0, int(y0)), min(self.h, int(y1) + 1)):
            for x in range(max(0, int(x0)), min(self.w, int(x1) + 1)):
                r = fn(x + 0.5, y + 0.5)
                if r:
                    self.set(x, y, *r)

    def outline(self):
        add = {}
        for y in range(self.h):
            for x in range(self.w):
                if (x, y) in self.px:
                    continue
                nb = []
                for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1)):
                    v = self.px.get((x + dx, y + dy))
                    if v and not v[0].startswith("@"):
                        nb.append((dx, dy, v))
                if not nb:
                    continue
                lit = any((dx, dy) in ((1, 0), (0, 1)) for dx, dy, _ in nb)
                m = min((v[0] for _, _, v in nb), key=lambda mm: sum(RGB[mm][0]))
                depth = max(DEPTH[v[2]] for _, _, v in nb)
                add[(x, y)] = ("@out" if lit else "@sh", 0, m, depth)
        self.px.update(add)
        for (x, y), v in list(self.px.items()):   # outline spurs (no solid 4-neighbour)
            if v[0].startswith("@") and not any(
                    (x + dx, y + dy) in self.px and not self.px[(x + dx, y + dy)][0].startswith("@")
                    for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1))):
                del self.px[(x, y)]

    def colour(self, v):
        if v[0] == "@out":
            return RGB[v[2]][0]
        if v[0] == "@sh":
            c = RGB[v[2]][0]
            return (int(c[0] * 0.6), int(c[1] * 0.6), int(c[2] * 0.6))
        return RGB[v[0]][v[1]]


class Frame:
    """Straight local frame: origin o, axis ax; v positive = +90 deg (shadow side)."""

    def __init__(self, o, ax):
        self.o = o
        self.ax = unit(ax)
        self.nv = (-self.ax[1], self.ax[0])

    def uv(self, x, y):
        dx, dy = x - self.o[0], y - self.o[1]
        return dx * self.ax[0] + dy * self.ax[1], dx * self.nv[0] + dy * self.nv[1]

    def xy(self, u, v):
        return (self.o[0] + u * self.ax[0] + v * self.nv[0], self.o[1] + u * self.ax[1] + v * self.nv[1])

    def rect(self, cv, u0, u1, v0, v1, shade):
        def fn(x, y):
            u, v = self.uv(x, y)
            if u0 <= u <= u1 and v0 <= v <= v1:
                return shade((u - u0) / ((u1 - u0) or 1), (v - v0) / ((v1 - v0) or 1), u, v)
            return None
        cv.paint(fn)

    def disc(self, cv, u, v, r, shade):
        def fn(x, y):
            uu, vv = self.uv(x, y)
            q = ((uu - u) / r) ** 2 + ((vv - v) / r) ** 2
            return shade(q, uu - u, vv - v) if q <= 1.0 else None
        cv.paint(fn)

    def shape(self, cv, inside, shade):
        def fn(x, y):
            u, v = self.uv(x, y)
            return shade(u, v) if inside(u, v) else None
        cv.paint(fn)


def stamp(cv, x0, y0, rows, key):
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch not in ". ":
                cv.set(x0 + dx, y0 + dy, *key[ch])


# ---------------------------------------------------------------- the scythe
def paint(kind, final_pass=True):
    """Concept v4 'K' painter. final_pass=False reproduces the approved concept sprite exactly."""
    p = dict(PAL[kind])
    staff, metal, spine, edge = p["staff"], p["metal"], p["spine"], p["edge"]
    spike, gem, band, head, wrap = p["spike"], p["gem"], p["band"], p["head"], p["wrap"]
    motif = p.get("motif")
    edge_tone = p.get("edge_tone", 5)
    body_tone = p.get("body_tone", 3) if final_pass else (3 if kind == "sith" else p.get("body_tone", 3))
    staff_lit = 4
    G = {**GEOM, **BLADES.get(kind, {})}
    style = STYLE[kind]
    cv = Canvas(N)
    butt, headp = G["butt"], G["head"]
    a = unit((butt[0] - headp[0], butt[1] - headp[1]))      # down the staff
    up = (-a[0], -a[1])

    # blade: back curve (outer, convex) and width profile towards the inside
    back = polyline(bez3(G["P0"], G["P1"], G["P2"], G["tip"], 600), 420)
    L = sum(math.hypot(b[0] - q[0], b[1] - q[1]) for q, b in zip(back, back[1:]))
    staff_len = math.hypot(butt[0] - headp[0], butt[1] - headp[1])
    hw = G["heel"] * L
    nS = len(back)
    T, D = [], []
    acc = 0.0
    for i in range(nS):
        if i:
            acc += math.hypot(back[i][0] - back[i - 1][0], back[i][1] - back[i - 1][1])
        T.append(acc / L)
        p0, p1 = back[max(0, i - 2)], back[min(nS - 1, i + 2)]
        D.append(unit((p1[0] - p0[0], p1[1] - p0[1])))
    mid = nS // 2
    nin = (-D[mid][1], D[mid][0])
    chord_mid = ((back[0][0] + back[-1][0]) / 2, (back[0][1] + back[-1][1]) / 2)
    sgn = 1 if (chord_mid[0] - back[mid][0]) * nin[0] + (chord_mid[1] - back[mid][1]) * nin[1] > 0 else -1
    NIN = [(-d[1] * sgn, d[0] * sgn) for d in D]

    taper, serrate = G.get("taper", 1.15), G.get("serrate", 0.0)

    def width(t):
        w = hw if t < 0.10 else hw * ((1 - t) / 0.90) ** taper
        if serrate and 0.08 < t < 0.62:   # thorny inner edge: a few saw-tooth bites, the point stays clean
            w -= serrate * ((t * 7.0) % 1.0) * min(1.0, w / 4.0)
        return max(0.0, w)

    edge_pts = [(back[i][0] + NIN[i][0] * width(T[i]), back[i][1] + NIN[i][1] * width(T[i])) for i in range(nS)]
    poly = back + edge_pts[::-1]

    def inside(x, y):
        c = False
        j = len(poly) - 1
        for i in range(len(poly)):
            xi, yi = poly[i]
            xj, yj = poly[j]
            if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / ((yj - yi) or 1e-9) + xi:
                c = not c
            j = i
        return c

    def nearest(pts, x, y):
        best, bi = 1e9, 0
        for i, (sx, sy) in enumerate(pts):
            dd = (x - sx) ** 2 + (y - sy) ** 2
            if dd < best:
                best, bi = dd, i
        return bi, math.sqrt(best)

    xs = [q[0] for q in poly]
    ys = [q[1] for q in poly]
    edge_px, bevel_px = 1.35, 2.6

    def hsh(x, y):
        return ((x * 73856093) ^ (y * 19349663)) % 97

    studs = []
    if style["spikes"] == "studs":
        for i in range(6):
            j = min(nS - 1, int((0.12 + i * 0.12) * (nS - 1)))
            studs.append((back[j][0] + NIN[j][0] * 2.2, back[j][1] + NIN[j][1] * 2.2))

    flowers = []
    if kind == "living":
        for ft in (0.22, 0.47, 0.70):
            j = min(nS - 1, int(ft * (nS - 1)))
            flowers.append((back[j][0] + NIN[j][0] * 3.2, back[j][1] + NIN[j][1] * 3.2))

    def blade_fn(x, y):
        if not inside(x, y):
            return None
        bi, db = nearest(back, x, y)
        _, de = nearest(edge_pts, x, y)
        t = T[bi]
        w = max(0.01, width(t))
        g = min(1.0, db / w)              # 0 back .. 1 edge
        if de < edge_px:
            return (edge, edge_tone, "edge")
        for sx, sy in studs:              # balance: gold studs set into the spine
            if (x - sx) ** 2 + (y - sy) ** 2 < 2.1:
                return ("gold", 5 if (x - sx) + (y - sy) < 0 else 3, "spike")
        if de < bevel_px:
            return ("leaf", 4, "blade") if kind == "living" else (edge, 3, "blade")
        if db < 1.3:
            return (spine, 4, "spine")    # lit spine rim
        if db < 2.4 and w > 3:
            return (spine, 2, "spine")
        if style["blade"] in ("split", "leafvein", "veins", "feather") and db >= 2.4:
            return pattern(g, t, x, y)
        if 0.42 < g < 0.52 and t < 0.8:   # fuller groove + light streak
            return (metal, body_tone - 1, "blade")
        if 0.30 < g <= 0.42 and t < 0.85:
            return (metal, body_tone + 1, "blade")
        return pattern(g, t, x, y)

    def pattern(g, t, x, y):
        tone = body_tone
        bs = style["blade"]
        if bs == "veins":                 # void: a rift torn along the blade (bright lips, deep core)
            rift = abs(g - 0.66 - 0.09 * math.sin(t * 22.0))
            if rift < 0.05 and 0.08 < t < 0.8:
                return ("obsid", 0, "blade")
            if rift < 0.13 and t < 0.85:
                return ("vmag", 3 if rift < 0.09 else 2, "motif")
            if abs(g - 0.66 - (t * 30.0 % 3.0 - 1.5) * 0.12) < 0.06 and int(t * 10) % 3 == 0 and t < 0.8:
                return ("vmag", 3, "motif")
        elif bs == "split":               # balance: dark and light halves on a gold S-seam, each with the opposite dot
            sg = 0.51 + 0.1 * math.sin(t * 13.0)
            if abs(g - sg) < 0.045 and t < 0.9:
                return ("gold", 5 if g < sg else 3, "blade")
            for dt, dg, dark in ((0.36, 0.30, False), (0.52, 0.74, True)):
                if (t - dt) ** 2 * 900 + (g - dg) ** 2 * 120 < 1.0:
                    return ("onyx", 2, "blade") if dark else ("ivory", 5, "blade")
            return ("onyx", 3 if g < 0.3 else 4, "blade") if g < sg else ("ivory", 4 if g < 0.7 else 3, "blade")
        elif bs == "feather":             # celestial: a gold quill with feather barbs slanting to the edge
            if abs(g - 0.34) < 0.05 and t < 0.85:
                return ("wgold", 5 if int(t * 40) % 4 else 4, "blade")
            if int(t * 34.0 + g * 3.0) % 2 == 0 and g > 0.38:
                return (metal, body_tone + 1, "blade")
        elif bs == "leafvein":            # living: the blade is a leaf. Glowing crystal midrib, light side veins
            if abs(g - 0.5) < 0.06 and t < 0.85:
                return ("lcrys", 4, "motif")
            vein = (t * 9.0) % 1.0 - abs(g - 0.5) * 0.9
            if abs(vein) < 0.07 and 0.24 < g < 0.86 and t < 0.82:
                return ("leaf", 5, "blade")
            return ("leaf", 2 if g < 0.38 else (3 if g < 0.7 else 4), "blade")
        elif hsh(int(x), int(y)) < 5 and t < 0.75:
            tone = body_tone - 1          # hammered marks (sparse; isolated ones are cleaned below)
        return (metal, tone, "blade")
    base_blade_fn = blade_fn

    def blade_fn(x, y):
        """Set texture on top of the blade bands: sith blood, void end-portal starfield, celestial marble, living moss."""
        r = base_blade_fn(x, y)
        if r is None or r[2] in ("edge", "motif"):
            return r
        mat, tone, role = r
        # ---- shading pass (all sets): occlusion at the collar, light along the curve, spine glints, bright
        # bevel towards the tip. Pixel art stays at the sprite resolution; only the tone choice gets richer.
        bi, db = nearest(back, x, y)
        t = T[bi]
        if role == "blade" and kind != "balance":
            w_ = max(0.01, width(t))
            if 0.17 < db / w_ < 0.25 and 0.08 < t < 0.8:
                tone -= 1                                          # etched groove parallel to the spine
        if role in ("blade", "spine"):
            if t < 0.07:
                tone -= 1                                          # occlusion under the head collar
            elif t > 0.55 and role == "blade" and (int(x) + int(y)) % 2 == 0 and t < 0.8:
                tone += 1                                          # dithered light falling on the outer curve
            if role == "spine" and db < 1.3 and int(t * 46) % 6 == 0:
                tone = 5                                           # glints along the lit spine rim
            if mat == edge and role == "blade":                    # bevel: brighter and dithered to the tip
                tone = 4 if t > 0.45 else 3
                if t > 0.75 and (int(x) + int(y)) % 2 == 0:
                    tone = 5
            tone = max(1, min(5, tone))
            r = (mat, tone, role)
        h = hsh(int(x), int(y))
        if kind == "sith":
            w_ = max(0.01, width(t))
            g_ = db / w_
            if role == "blade" and 0.36 < g_ < 0.56 and 0.10 < t < 0.82:   # glowing blood channel, runes cut in
                k = int(t * 46)
                glyph = (k % 5) in ((0, 1, 3), (0, 2, 3), (1, 2, 4))[(k // 5) % 3] and 0.40 < g_ < 0.52
                if glyph:
                    return ("bsteel", 0, "blade")
                return ("crimson", 5 if 0.42 < g_ < 0.50 else 4, "motif")
            _, de = nearest(edge_pts, x, y)
            if de < 7.0 and hsh(int(x), int(y) // 3) < 58 - int(de * 4):          # blood run-off streaks from the edge
                return ("blood", 4 if hsh(int(x), int(y) // 3) < 20 else 3, "blade")
            if h < 8:                                               # spatter
                return ("blood", 3 if h < 4 else 2, "blade")
            return (mat, max(1, tone - 1), role)                    # darker, colder steel
        if kind == "voidbound" and role == "blade":   # clean obsidian: no scattered sparkle pixels
            return ("obsid", 1 if hsh(int(x) // 2, int(y) // 2) < 60 else 2, "blade")
        if kind == "celestial" and role == "blade":
            if h < 2:
                return ("holy", 5, "motif")                          # a few clean sparkles
        if kind == "living":
            for fx, fy in flowers:                                      # wild roses blooming on the leaf
                d2 = (x - fx) ** 2 + (y - fy) ** 2
                if d2 < 1.1:
                    return ("gold", 5 if (x - fx) + (y - fy) < 0 else 4, "motif")
                if d2 < 4.2:
                    return ("bloom", 5 if (x - fx) + (y - fy) < -0.5 else (4 if (x - fx) + (y - fy) < 1 else 3), "motif")
                if d2 < 5.6:
                    return ("bloom", 1, "motif")
        if kind == "living" and role == "blade" and h < 3:
            return ("lcrys", 4, "motif")                                # dew drops of living crystal
        if kind == "living" and role == "spine":
            _, db = nearest(back, x, y)
            if hsh(int(x) // 2, int(y) // 2) < (62 if role == "spine" else 34) and db < 5.0:   # moss along the back
                return ("leaf", 4 if h % 3 else 3, role)
        return r
    cv.paint(blade_fn, (min(xs) - 1, min(ys) - 1, max(xs) + 1, max(ys) + 1))
    spikes = []

    # back spikes (outward, leaning back towards the head)
    n_sp = G["spikes"]
    sp_style = style["spikes"]
    t0, t1 = (0.10, 0.80) if sp_style == "barbs" else ((0.14, 0.62) if sp_style == "feathers" else (0.12, 0.66))
    for i in range(n_sp):
        t = t0 + i * (t1 - t0) / max(1, n_sp - 1)
        j = min(nS - 1, int(t * (nS - 1)))
        q = back[j]
        out = (-NIN[j][0], -NIN[j][1])
        tg = D[j]
        frac = i / max(1, n_sp - 1)
        if sp_style == "barbs":       # short even saw-barbs, hooked back hard
            lean = unit((out[0] * 0.6 - tg[0] * 0.8, out[1] * 0.6 - tg[1] * 0.8))
            size, bw = G["spike_len"], 1.25
        elif sp_style == "feathers":  # long slim feathers lying back along the spine
            lean = unit((out[0] * 0.5 - tg[0] * 0.87, out[1] * 0.5 - tg[1] * 0.87))
            size, bw = G["spike_len"] * (1.0 - 0.3 * frac), 1.05
        elif sp_style == "thorns":    # alternating long and short thorns standing upright
            lean = unit((out[0] * 0.95 - tg[0] * 0.3, out[1] * 0.95 - tg[1] * 0.3))
            size, bw = G["spike_len"] * (1.0 if i % 2 == 0 else 0.55), 1.8 if i % 2 == 0 else 1.3
        else:
            lean = unit((out[0] * 0.85 - tg[0] * 0.55, out[1] * 0.85 - tg[1] * 0.55))
            size = G["spike_len"] * (1.0 - 0.55 * frac)
            bw = 1.7 - 0.6 * frac
        fr = Frame((q[0] - out[0] * 0.8, q[1] - out[1] * 0.8), lean)
        spikes.append((fr, size, bw))
        fr.shape(cv, lambda u, v, s=size, b=bw: 0 <= u <= s and abs(v) <= b * (1 - u / s) + 0.2,
                 lambda u, v, s=size: (("rose" if sp_style == "thorns" and u > s * 0.62 else spike),
                                       5 if (u > s * 0.6 and v <= 0.3) else (4 if v < 0 else 2), "spike"))

    # staff
    sw = 1.25
    fr_s = Frame(headp, a)
    rings = G["rings"]
    w0, w1 = G["wrap"]

    def staff_fn(fu, fv, u, v):
        tt = u / staff_len              # 0 head .. 1 butt
        for r in rings:
            if abs(tt - r) * staff_len < 1.0:
                return None             # rings drawn separately (wider)
        lit = v < 0
        if 1 - w1 < tt < 1 - w0:
            ws = style["wrap"]
            if ws == "cross":         # criss-cross binding
                on = int(u + v + 40) % 3 == 0 or int(u - v + 40) % 3 == 0
                return (wrap, 4, "wrap") if on else (staff, 2, "wrap")
            if ws == "bands":         # alternating ivory / gold rings
                return ("gold", 4 if lit else 3, "wrap") if int(u / 1.5) % 2 else (wrap, 4 if lit else 3, "wrap")
            if ws == "diamond":       # sky wrap with white-gold diamonds
                if abs((u % 3.0) - 1.5) + abs(v) < 1.1:
                    return ("wgold", 5, "wrap")
                return (wrap, 3 if lit else 2, "wrap")
            if ws == "vine":          # leaf vine spiralling over bark
                return ("leaf", 4 if lit else 3, "wrap") if (u - v * 1.3) % 3.0 < 1.3 else ("bark", 3, "wrap")
            stripe = int((u + v) / 1.6) % 2
            return (wrap, 4 if stripe else 2, "wrap")
        ss = style["staff"]
        hu = hsh(int(u * 1.4) + 7, int(v * 2 + 9))
        if kind == "sith" and hu < 11:
            return ("blood", 3, "staff")                            # blood spatter on the shaft
        if ss == "segments":          # obsidian segments with thin magenta joints, starfield inside
            if u % 4.5 < 0.9:
                return ("vmag", 3 if lit else 2, "staff")
            return ("obsid", 2 if lit else 1, "staff")
        elif ss == "spiral2":         # onyx and ivory twisted together
            if int((u + v * 1.2 + 40) / 2.4) % 2:
                return ("ivory", 4 if lit else 3, "staff")
        elif ss == "spiral":          # white-gold shaft with a thin sky spiral
            if (u + v * 1.5 + 40) % 4.0 < 0.9:
                return ("sky", 4, "staff")
        elif ss == "bark":            # knotted bark, wood grain, a vine spiralling down with leaflets
            ph = (u * 0.9 + v * 2.2) % 6.0
            if ph < 1.2:
                return ("leaf", 4 if lit else 3, "staff")
            if ph < 2.4 and int(u) % 6 == 2 and lit:
                return ("leaf", 5, "staff")                         # leaflet on the vine
            if hsh(int(u * 1.3), int(v + 9)) < 9:
                return (staff, 1, "staff")
            if int(v * 2.5 + 40) % 2 == 0:
                return (staff, 3, "staff")                          # grain lines along the shaft
            return (staff, (staff_lit if lit else 2) - (int(u * 0.7) % 3 == 0), "staff")
        cyl = 4 if v < -0.55 else (3 if v < 0.35 else 2)               # round shaft: light, mid, shadow
        if int(u) % 9 == 4 and v < -0.55:
            cyl = 5                                                     # sparse specular dots on the lit side
        return (staff, cyl, "staff")
    fr_s.rect(cv, 0, staff_len, -sw, sw, staff_fn)
    for r in rings:
        fr_s.rect(cv, r * staff_len - 1.0, r * staff_len + 1.0, -sw - 0.9, sw + 0.9,
                  lambda fu, fv, u, v: (band, 5 if fv < 0.35 else 3, "band"))

    # head collar at the top of the staff
    fh = Frame(headp, up)
    fh.rect(cv, -3.2, 3.4, -3.0, 3.0, lambda fu, fv, u, v: (head, 4 if fv < 0.3 else (3 if fv < 0.75 else 2), "head"))
    fh.rect(cv, 3.4, 5.4, -2.0, 2.0, lambda fu, fv, u, v: (band, 5 if fv < 0.4 else 3, "band"))
    for ru, rv in ((-2.6, -2.4), (-2.6, 2.4), (2.8, -2.4), (2.8, 2.4)):   # rivets on the collar corners
        x_, y_ = fh.xy(ru, rv)
        cv.set(x_, y_, band, 5, "head")
    fh.rect(cv, -5.0, -3.2, -2.2, 2.2, lambda fu, fv, u, v: (band, 4 if fv < 0.4 else 2, "band"))
    if final_pass and motif == "star":
        # celestial: deep sky disc so the white-gold star reads against the pale holy-silver collar
        fh.disc(cv, 0.0, 0.0, 2.9, lambda q, du, dv: (gem, 1 if q > 0.5 else 2, "gem"))
    else:
        fh.disc(cv, 0.0, 0.0, 2.1,
                lambda q, du, dv: (gem, 5 if q < 0.25 else (4 if (du > 0 and q < 0.7) else 3), "gem"))
    cx, cy = fh.xy(0, 0)
    if motif == "yinyang":
        pat = [".WWo.", "WoWoo", "WWWoo", "WWoWo", ".Woo."]
        stamp(cv, int(cx) - 2, int(cy) - 2, pat, {"W": ("ivory", 5, "motif"), "o": ("onyx", 2, "motif")})
    elif motif == "eye":
        pat = [".mmm.", "mMXMm", ".mmm."]
        stamp(cv, int(cx) - 2, int(cy) - 1, pat,
              {"m": ("vmag", 3, "motif"), "M": ("vmag", 4, "motif"), "X": ("vmag", 5, "motif")})
    elif motif == "star":
        x, y = int(cx), int(cy)
        if final_pass:
            # four-point sparkle: white core + white-gold arms, fully ringed by the navy disc so it never touches
            # the pale collar (longer arms ran into the collar and the star dissolved)
            cv.set(x, y, "wgold", 5, "motif")
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                cv.set(x + dx, y + dy, "wgold", 4, "motif")
        else:
            cv.set(x, y, "wgold", 5, "motif")
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (2, 0), (-2, 0), (0, 2), (0, -2)):
                cv.set(x + dx, y + dy, "sky", 5 if abs(dx) + abs(dy) == 1 else 4, "motif")
    elif motif == "leaf":
        x, y = int(cx), int(cy)
        stamp(cv, x - 1, y - 1, ["..L", ".LL", "LC."], {"L": ("leaf", 4, "motif"), "C": ("lcrys", 5, "motif")})

    # pommel: cap + orb + short spike
    fb = Frame(butt, a)
    fb.rect(cv, -2.2, 0.4, -2.0, 2.0, lambda fu, fv, u, v: (head, 4 if fv < 0.4 else 2, "pommel"))
    fb.disc(cv, 1.6, 0, 1.5, lambda q, du, dv: (gem, 5 if q < 0.3 else (4 if dv < 0 else 3), "gem"))
    fb.shape(cv, lambda u, v: 2.8 <= u <= 5.0 and abs(v) <= 1.0 * (1 - (u - 2.8) / 2.2) + 0.15,
             lambda u, v: (spike, 4 if v < 0 else 2, "spike"))
    cv.outline()
    # construction data for the layered-plate GeckoLib builder (build_scythes.py); does not change the sprite
    cv.geom = dict(back=back, T=T, D=D, NIN=NIN, width=width, edge_px=edge_px, bevel_px=bevel_px, blade_fn=blade_fn,
                   spikes=spikes, staff=fr_s, staff_len=staff_len, staff_w=sw, staff_fn=staff_fn, head=fh, butt=fb,
                   pal=p, edge_tone=edge_tone, body_tone=body_tone, motif=motif, final_pass=final_pass)
    grip = (headp[0] + (butt[0] - headp[0]) * GRIP_T, headp[1] + (butt[1] - headp[1]) * GRIP_T)
    return cv, grip


# ---------------------------------------------------------------- final pixel pass
def clean_orphans(cv):
    """A solid pixel whose colour touches no 8-neighbour of the same colour is a speck: give it the most common
    colour of its 4-neighbours of the same material and role. Motif / gem pixels are drawn on purpose."""
    changed = 0
    for (x, y), v in sorted(cv.px.items()):
        if v[0].startswith("@") or v[2] in ("motif", "gem"):
            continue
        col = cv.colour(v)
        same = False
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                w = cv.px.get((x + dx, y + dy))
                if (dx or dy) and w and cv.colour(w) == col:
                    same = True
        if same:
            continue
        cand = {}
        for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            w = cv.px.get((x + dx, y + dy))
            if w and w[0] == v[0] and w[2] == v[2]:
                cand[w] = cand.get(w, 0) + 1
        if cand:
            cv.px[(x, y)] = max(cand, key=cand.get)
            changed += 1
    return changed


def limit_colours(cols, counts, maxc=16):
    """Merge least-used colours into their nearest neighbour until <= maxc remain. -> {old: new}."""
    mapping = {c: c for c in cols}
    live = dict(counts)

    def dist(a, b):
        return sum((p - q) ** 2 for p, q in zip(a, b))
    while len(live) > maxc:
        best = None
        for c, n in live.items():
            near = min((o for o in live if o != c), key=lambda o: dist(c, o))
            score = n * dist(c, near)
            if best is None or score < best[0]:
                best = (score, c, near)
        _, c, near = best
        live[near] += live.pop(c)
        for k, v in mapping.items():
            if v == c:
                mapping[k] = near
    return mapping


def build(kind, final_pass=True):
    """-> dict(size, colour[y][x] (rgb | None), depth[y][x], glow[y][x] bool, grip (x, y) sprite coords, stats)."""
    cv, grip = paint(kind, final_pass)
    orphans = clean_orphans(cv) if final_pass else 0
    colour = [[None] * N for _ in range(N)]
    depth = [[0] * N for _ in range(N)]
    glow = [[False] * N for _ in range(N)]
    glow_rules = GLOW[kind]
    for (x, y), v in cv.px.items():
        colour[y][x] = cv.colour(v)
        if v[0].startswith("@"):
            depth[y][x] = v[3]
            continue
        depth[y][x] = DEPTH[v[2]]
        role = "edge-line" if v[2] == "edge" else v[2]
        glow[y][x] = (role, v[0]) in glow_rules or (role, None) in glow_rules
    counts = {}
    for row in colour:
        for c in row:
            if c:
                counts[c] = counts.get(c, 0) + 1
    merged = 0
    if final_pass and len(counts) > 24:
        m = limit_colours(list(counts), counts, maxc=24)
        merged = len(counts) - len(set(m.values()))
        colour = [[m[c] if c else None for c in row] for row in colour]
    ncol = len({c for row in colour for c in row if c})
    return dict(size=N, colour=colour, depth=depth, glow=glow, grip=grip, geom=cv.geom, canvas=cv,
                colour_map=(m if merged else None),
                stats=dict(orphans=orphans, merged=merged, colours=ncol))


def image(res):
    from PIL import Image
    img = Image.new("RGBA", (res["size"], res["size"]), (0, 0, 0, 0))
    for y, row in enumerate(res["colour"]):
        for x, c in enumerate(row):
            if c:
                img.putpixel((x, y), c + (255,))
    return img
