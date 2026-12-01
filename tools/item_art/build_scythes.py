"""Write the five reaper scythes (Sith, Voidbound, Balance, Celestial, Living): atlas, glowmask, GeckoLib geo and
item model. Art lives in tools/item_art/scythe_art.py (concept v4 "V1 Klaue", 64x64 sprite = design source).

Run from the repo root: python tools/item_art/build_scythes.py [--assets DIR]

Layered-plate construction (plate rebuild 01.12.2026, after the reference-pack study):
* Atlas 128x64. Left 64x64 = the approved sprite. It is drawn once as a thin centre card (0.12 px, Carnivoret-style
  blade card): it carries the pixel silhouette with its outline and the thin cutting edge, so the 16 px GUI read is
  the sprite's read and the inner (cutting) edge has no segment joints at all.
* Right half = painted faces of the real volumes, all inside the card silhouette and centred on it in depth:
  - staff: square post segments (shared UV) joined by rings = axis box + 45 deg diamond collar, raised grip wrap;
  - head collar block with cap / neck bands and an octagonal gem (square + 45 deg diamond) carrying the set motif,
    painted at double density and upright on screen;
  - blade: N segments along the bezier back curve (any angle, GeckoLib) x 3 layered plates (spine 1.6 px >
    body 1.0 px > bevel 0.5 px > card edge 0.12 px). Front faces are painted with the sprite's own band function
    (spine rim, fuller, light streak, bevel, edge), side faces from shared ridge strips;
  - back spikes: two stepped boxes each, inside the sprite's spike triangles;
  - pommel cap, diamond orb and a two-step spike.
* Same item-px footprint and grip pivot as the voxel version (0.5 px per sprite texel, grip at GRIP_PX), so the
  swing animation and the in-game tuned hand transforms carry over. Glowmask = same atlas, from the GLOW roles.
"""
import argparse
import json
import math
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import scythe_art as A  # noqa: E402
from build_set_items import HANDHELD_DISPLAY  # noqa: E402

ASSETS = HERE.parents[1] / "src/main/resources/assets/usless_mobs"
NS = "usless_mobs"
KINDS = A.KINDS
TEXEL = 0.5            # item px per sprite texel
GRIP_PX = (3.5, 3.5)   # item px of the hand on the staff
ATLAS = (128, 64)
SEGMENTS = 12          # blade segments along the back curve
# Hand transforms for the V1 "Klaue" reaper scythe (tuned 30.11.2026 in the item gallery and in game, run/audit38):
# third person the staff rises from the fist past the head and the blade claws down in front / beside the head;
# first person the head and the whole blade with its tip stay on screen, the staff runs down to the hand.
HANDS = {
    "thirdperson": ([0, 70, 85], [0, 4, 1], 0.8),
    "firstperson": ([0, -20, 30], [-9, 3, 0], 0.28),
}


def r4(v):
    return round(v, 4)


def write_json(path, data):
    path.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")


def write_geo(path, data):
    """Geo JSON with one cube per line."""
    bone = data["minecraft:geometry"][0]["bones"][0]
    cubes = bone.pop("cubes")
    text = json.dumps(data, indent=1)
    lines = ",\n".join("     " + json.dumps(c, separators=(",", ":")) for c in cubes)
    text = text.replace('"pivot": [', '"cubes": [\n' + lines + '\n    ],\n    "pivot": [', 1)
    json.loads(text)
    path.write_text(text + "\n", encoding="utf-8")


# ------------------------------------------------------------------------------------------------ atlas
class Atlas:
    """Shelf packer for the right half of the atlas; colour + glow layer."""

    def __init__(self, sprite_img, sprite_glow, cmap):
        self.img = Image.new("RGBA", ATLAS, (0, 0, 0, 0))
        self.glow = Image.new("RGBA", ATLAS, (0, 0, 0, 0))
        self.img.paste(sprite_img, (0, 0))
        self.glow.paste(sprite_glow, (0, 0))
        self.cmap = cmap or {}
        self.x, self.y, self.row_h = 64, 0, 0
        self.cache = {}

    def alloc(self, w, h):
        if self.x + w > ATLAS[0]:
            self.x, self.y, self.row_h = 64, self.y + self.row_h, 0
        if self.y + h > ATLAS[1]:
            raise RuntimeError("scythe atlas full")
        pos = (self.x, self.y)
        self.x += w
        self.row_h = max(self.row_h, h)
        return pos

    def rgb(self, mat, tone):
        c = A.RGB[mat][max(0, min(5, tone))]
        return self.cmap.get(c, c)

    def face(self, w, h, fn, key=None):
        """fn(i, j) -> (rgb, glow) | None at texel column i, row j; returns the uv rect (u, v, w, h)."""
        if key is not None and key in self.cache:
            return self.cache[key]
        x0, y0 = self.alloc(w, h)
        for j in range(h):
            for i in range(w):
                r = fn(i, j)
                if r:
                    c, g = r
                    self.img.putpixel((x0 + i, y0 + j), tuple(c) + (255,))
                    if g:
                        self.glow.putpixel((x0 + i, y0 + j), tuple(c) + (255,))
        rect = (x0, y0, w, h)
        if key is not None:
            self.cache[key] = rect
        return rect

    def strip(self, mat, tones, length=6, across_rows=True):
        """Shared side strip: uniform along its length, tone profile across (rows if across_rows, else columns)."""
        key = ("strip", mat, tuple(tones), length, across_rows)
        n = len(tones)
        if across_rows:
            return self.face(length, n, lambda i, j: (self.rgb(mat, tones[j]), False), key)
        return self.face(n, length, lambda i, j: (self.rgb(mat, tones[i]), False), key)


# ------------------------------------------------------------------------------------------------ parts
class Builder:
    def __init__(self, res):
        self.res = res
        gx, gy = int(res["grip"][0]) + 0.5, int(res["grip"][1]) + 0.5
        self.gx, self.gy = gx, gy
        self.cubes = []

    def item(self, x, y):
        return (GRIP_PX[0] + (x - self.gx) * TEXEL, GRIP_PX[1] + (self.gy - y) * TEXEL)

    def box(self, frame, u0, u1, v0, v1, depth, faces, rx=0.0, z0=None):
        """Box in a sprite Frame (u along frame.ax, v along frame.nv, sprite units) with depth in item px centred
        on the card plane. faces: {face: (u, v, w, h) | None}; north reuses the south rect mirrored."""
        ax = (frame.ax[0], -frame.ax[1])            # item frame (y up)
        theta = math.degrees(math.atan2(ax[1], ax[0]))
        P = self.item(*frame.o)
        # frame v (sprite) = -b (item local y)
        a0, a1 = u0 * TEXEL, u1 * TEXEL
        b0, b1 = -v1 * TEXEL, -v0 * TEXEL
        c0 = -depth / 2 if z0 is None else z0
        c1 = c0 + depth
        uv = {}
        for f, rect in faces.items():
            if rect is None:
                continue
            u, v, w, h = rect
            if f == "north":
                uv[f] = {"uv": [u + w, v], "uv_size": [-w, h]}
            else:
                uv[f] = {"uv": [u, v], "uv_size": [w, h]}
        if "south" in faces and "north" not in faces and faces["south"] is not None:
            u, v, w, h = faces["south"]
            uv["north"] = {"uv": [u + w, v], "uv_size": [-w, h]}
        cube = {"origin": [r4(8 - (P[0] + a1)), r4(P[1] + b0 - 8), r4(c0)],
                "size": [r4(a1 - a0), r4(b1 - b0), r4(c1 - c0)],
                "pivot": [r4(8 - P[0]), r4(P[1] - 8), 0],
                "rotation": [r4(rx), 0, r4(theta)], "uv": uv}
        if abs(theta) < 1e-6 and abs(rx) < 1e-6:
            del cube["pivot"], cube["rotation"]
        self.cubes.append(cube)
        return cube


def front_fn(atlas, frame, u0, u1, v0, v1, w, h, sample):
    """Front-face painter: texel (i, j) -> frame (u, v) -> sprite point -> sample(x, y, u, v)."""
    def fn(i, j):
        u = u0 + (i + 0.5) / w * (u1 - u0)
        v = v0 + (j + 0.5) / h * (v1 - v0)
        x, y = frame.xy(u, v)
        return sample(x, y, u, v)
    return fn


def tex_size(length, minimum=2):
    return max(minimum, int(round(length)))


def build_parts(kind, res, atlas):
    g = res["geom"]
    p = g["pal"]
    glow_rules = A.GLOW[kind]
    B = Builder(res)

    def glows(role, mat):
        role = "edge-line" if role == "edge" else role
        return (role, mat) in glow_rules or (role, None) in glow_rules

    def mt(mat, tone, role):
        return atlas.rgb(mat, tone), glows(role, mat)

    # ---- centre card: the approved sprite, both sides, no side faces
    card = A.Frame((0.0, 0.0), (1.0, 0.0))
    B.box(card, 0, 64, 0, 64, 0.12, {"south": (0, 0, 64, 64)})

    # ---- blade plates
    back, T, NIN, width = g["back"], g["T"], g["NIN"], g["width"]
    blade_fn = g["blade_fn"]
    n = len(back)

    def idx(t):
        return min(n - 1, max(0, int(round(t * (n - 1)))))

    def blade_sample(x, y, u, v):
        r = blade_fn(x, y)
        if r is None:   # plate corner just outside the bezier outline: continue the neighbouring band
            r = (p["spine"], 2, "spine")
        return mt(*r)

    spine_side = atlas.strip(p["spine"], [1, 3, 4, 3, 1])
    body_side = atlas.strip(p["metal"], [2, 3, 2])
    bevel_side = atlas.strip(p["edge"], [3, 4])
    end_spine = atlas.strip(p["spine"], [1, 3, 1], 4, across_rows=False)
    end_body = atlas.strip(p["metal"], [2, 3, 2], 4, across_rows=False)
    layers = [  # (name, v_from, v_to(wmin), depth(t), side strip, end strip)
        ("spine", 0.0, lambda w: min(2.4, 0.55 * w), lambda t: 1.6 - 0.6 * t, spine_side, end_spine),
        ("body", 0.6, lambda w: w - g["bevel_px"], lambda t: 1.0 - 0.3 * t, body_side, end_body),
        ("bevel", 0.6, lambda w: w - g["edge_px"], lambda t: 0.5, bevel_side, end_body),
    ]
    for k in range(SEGMENTS):
        ta, tb = k / SEGMENTS, (k + 1) / SEGMENTS
        A_, B_ = back[idx(ta)], back[idx(tb)]
        d = A.unit((B_[0] - A_[0], B_[1] - A_[1]))
        fr = A.Frame(A_, d)
        nin = NIN[idx((ta + tb) / 2)]
        s = 1 if fr.nv[0] * nin[0] + fr.nv[1] * nin[1] > 0 else -1
        seg = math.hypot(B_[0] - A_[0], B_[1] - A_[1])
        u0, u1 = -0.35, seg + 0.35
        wmin = width(tb)
        for name, vf, vt, dep, side, end in layers:
            vto = vt(wmin)
            if vto - vf < 0.7:
                continue
            v0, v1 = (vf, vto) if s > 0 else (-vto, -vf)
            w, h = tex_size(u1 - u0), tex_size(v1 - v0)
            rect = atlas.face(w, h, front_fn(atlas, fr, u0, u1, v0, v1, w, h, blade_sample))
            B.box(fr, u0, u1, v0, v1, dep((ta + tb) / 2), {"south": rect, "up": side, "down": side,
                                                          "east": end, "west": end})

    # ---- back spikes (two stepped boxes inside each sprite triangle)
    spike_side = atlas.strip(p["spike"], [2, 4, 2])
    for fr, size, bw in g["spikes"]:
        def sp(x, y, u, v, s=size):
            return mt(p["spike"], 5 if (u > s * 0.6 and v <= 0.3) else (4 if v < 0 else 2), "spike")
        for (ua, ub, hw, dep) in ((-0.6, 0.45 * size, bw * 0.55 + 0.05, 1.7), (0.45 * size, 0.8 * size, bw * 0.2 + 0.15, 1.0)):
            w, h = tex_size(ub - ua), tex_size(2 * hw)
            rect = atlas.face(w, h, front_fn(atlas, fr, ua, ub, -hw, hw, w, h, sp))
            B.box(fr, ua, ub, -hw, hw, dep, {"south": rect, "up": spike_side, "down": spike_side,
                                             "east": spike_side, "west": spike_side})

    # ---- staff: post segments, rings, wrap. The posts are as wide as the sprite staff incl. its outline and their
    # front rows are the sprite's own cross-section, so the card's staff pixels can be cut out (no pixel teeth
    # beside the smooth post in 3D, unchanged read in the GUI).
    st, L = g["staff"], g["staff_len"]
    rings = [r * L for r in A.GEOM["rings"]]
    w0, w1 = A.GEOM["wrap"]
    wa, wb = (1 - w1) * L, (1 - w0) * L
    colour = res["colour"]

    def sprite_rows(frame, us, v0, v1, rows):
        out = []
        for j in range(rows):
            v = v0 + (j + 0.5) / rows * (v1 - v0)
            cnt = {}
            for u in us:
                x, y = frame.xy(u, v)
                c = colour[int(y)][int(x)] if 0 <= int(x) < 64 and 0 <= int(y) < 64 else None
                if c is not None:
                    cnt[c] = cnt.get(c, 0) + 1
            out.append(max(cnt, key=cnt.get) if cnt else atlas.rgb(p["staff"], 0))
        return out
    hw_post = 2.25
    plain = [u for u in range(6, int(rings[0]) - 2)] + [u for u in range(int(rings[0]) + 3, int(rings[1]) - 2)]
    prow = sprite_rows(st, plain, -hw_post, hw_post, 5)
    post_rect = atlas.face(8, 5, lambda i, j: (prow[j], False), key="post")
    post_side = atlas.strip(p["staff"], [1, 2, 3, 2, 1])
    post_end = atlas.strip(p["staff"], [1, 3, 2, 1], 5, across_rows=False)
    cut = []   # card areas replaced by staff volumes: (frame, u0, u1, v0, v1)
    for ua, ub in ((4.5, rings[0]), (rings[0], rings[1]), (rings[1], wa + 0.5), (wb - 0.5, L - 1.2)):
        B.box(st, ua, ub, -hw_post, hw_post, 1.6, {"south": post_rect, "up": post_side, "down": post_side,
                                                   "east": post_end, "west": post_end})
        cut.append((st, ua, ub, -hw_post - 0.7, hw_post + 0.7))

    wrow = sprite_rows(st, [wa + 1, wb - 1], -hw_post, hw_post, 5)

    def wrap_sample(x, y, u, v):
        j = min(4, max(0, int((v + hw_post) / (2 * hw_post) * 5)))
        if j in (0, 4):
            return wrow[j], False
        stripe = int((u + v + 40) / 1.6) % 2
        return mt(p["wrap"], 4 if stripe else 2, "wrap")
    w, h = tex_size(wb - wa), 5
    wrap_rect = atlas.face(w, h, front_fn(atlas, st, wa, wb, -hw_post, hw_post, w, h, wrap_sample))
    wrap_side = atlas.face(w, 3, lambda i, j: mt(p["wrap"], 4 if (i + j) % 3 == 0 else 2, "wrap"))
    B.box(st, wa, wb, -hw_post - 0.15, hw_post + 0.15, 1.9, {"south": wrap_rect, "up": wrap_side, "down": wrap_side,
                                                             "east": post_end, "west": post_end})
    cut.append((st, wa, wb, -hw_post - 0.7, hw_post + 0.7))
    ring_side = atlas.strip(p["band"], [2, 3, 5, 3, 2], 3, across_rows=False)
    diamond = atlas.face(3, 4, lambda i, j: mt(p["band"], (4, 5, 3, 2)[j], "band"), key="ring_d")
    for r in rings:
        rrow = sprite_rows(st, [r - 0.4, r, r + 0.4], -3.15, 3.15, 6)
        ring_rect = atlas.face(2, 6, lambda i, j, rr=rrow: (rr[j], False))
        B.box(st, r - 1.05, r + 1.05, -3.15, 3.15, 2.0, {"south": ring_rect, "up": ring_side, "down": ring_side,
                                                      "east": ring_side, "west": ring_side})
        B.box(st, r - 0.8, r + 0.8, -2.0, 2.0, 2.0, {"south": diamond, "up": diamond, "down": diamond,
                                                    "east": ring_side, "west": ring_side}, rx=45.0)
        cut.append((st, r - 1.3, r + 1.3, -3.7, 3.7))
    for y in range(64):
        for x in range(64):
            for fr, u0, u1, v0, v1 in cut:
                u, v = fr.uv(x + 0.5, y + 0.5)
                if u0 <= u <= u1 and v0 <= v <= v1:
                    atlas.img.putpixel((x, y), (0, 0, 0, 0))
                    atlas.glow.putpixel((x, y), (0, 0, 0, 0))
                    break

    # ---- head collar, bands and gem
    fh = g["head"]
    head_rect = atlas.face(7, 6, lambda i, j: mt(p["head"], 4 if j < 2 else (3 if j < 5 else 2), "head"))
    head_side = atlas.strip(p["head"], [2, 3, 4, 3, 2])
    B.box(fh, -3.2, 3.4, -3.0, 3.0, 2.2, {"south": head_rect, "up": head_side, "down": head_side,
                                          "east": head_side, "west": head_side})
    cap_rect = atlas.face(2, 4, lambda i, j: mt(p["band"], 5 if j < 2 else 3, "band"))
    neck_rect = atlas.face(2, 4, lambda i, j: mt(p["band"], 4 if j < 2 else 2, "band"))
    band_side = atlas.strip(p["band"], [2, 4, 2])
    B.box(fh, 3.4, 5.4, -2.0, 2.0, 1.8, {"south": cap_rect, "up": band_side, "down": band_side,
                                         "east": band_side, "west": band_side})
    B.box(fh, -5.0, -3.2, -2.2, 2.2, 1.9, {"south": neck_rect, "up": band_side, "down": band_side,
                                           "east": band_side, "west": band_side})
    cx, cy = fh.o
    motif = gem_painter(kind, p, g)

    def gem_sample(x, y, u, v):
        r = motif(x - cx, y - cy)
        return mt(*r)
    gem_side = atlas.strip(p["gem"], [1, 3, 1])
    for rot, hw, dep in ((0.0, 2.1, 2.75), (45.0, 2.1, 2.6)):
        fr = A.Frame(fh.o, rotate(fh.ax, rot))
        rect = atlas.face(9, 9, front_fn(atlas, fr, -hw, hw, -hw, hw, 9, 9, gem_sample))
        B.box(fr, -hw, hw, -hw, hw, dep, {"south": rect, "up": gem_side, "down": gem_side,
                                          "east": gem_side, "west": gem_side})

    # ---- pommel: cap, diamond orb, two-step spike
    fb = g["butt"]
    pom_rect = atlas.face(3, 4, lambda i, j: mt(p["head"], 4 if j < 2 else 2, "pommel"))
    B.box(fb, -2.2, 0.4, -2.0, 2.0, 1.7, {"south": pom_rect, "up": head_side, "down": head_side,
                                          "east": head_side, "west": head_side})
    orb = A.Frame(fb.xy(1.6, 0), rotate(fb.ax, 45.0))
    orb_rect = atlas.face(3, 3, lambda i, j: mt(p["gem"], (5, 4, 3)[min(2, (i + j) // 2)], "gem"))
    B.box(orb, -1.05, 1.05, -1.05, 1.05, 1.6, {"south": orb_rect, "up": gem_side, "down": gem_side,
                                               "east": gem_side, "west": gem_side})
    tip_rect = atlas.face(3, 2, lambda i, j: mt(p["spike"], 4 if j == 0 else 2, "spike"))
    B.box(fb, 2.6, 4.0, -0.8, 0.8, 1.0, {"south": tip_rect, "up": spike_side, "down": spike_side,
                                         "east": spike_side, "west": spike_side})
    B.box(fb, 3.8, 5.0, -0.4, 0.4, 0.55, {"south": tip_rect, "up": spike_side, "down": spike_side,
                                          "east": spike_side, "west": spike_side})
    return B.cubes


def rotate(v, deg):
    a = math.radians(deg)
    return (v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a))


def gem_painter(kind, p, g):
    """Gem face in screen-aligned sprite units around the gem centre (x right, y down), octagon inradius 2.1:
    -> (mat, tone, role). Motifs are drawn upright and fill most of the gem."""
    gem = p["gem"]
    motif = g["motif"]

    def base(x, y):
        r = math.hypot(x, y)
        if r > 2.35:
            return (gem, 1, "gem")
        lit = (-x - y) / 2.9
        return (gem, 5 if (lit > 0.45 and r > 0.9) else (4 if lit > -0.1 else 3), "gem")

    if motif == "yinyang":
        def fn(x, y):
            r = math.hypot(x, y)
            if r > 2.0:
                return ("gold", 4 if (-x - y) > 0 else 2, "gem")
            top = math.hypot(x, y + 1.0) < 1.0
            bot = math.hypot(x, y - 1.0) < 1.0
            light = (x < 0 or top) and not bot
            if math.hypot(x, y + 1.0) < 0.35:
                light = False
            if math.hypot(x, y - 1.0) < 0.35:
                light = True
            return ("ivory", 5, "motif") if light else ("onyx", 2, "motif")
        return fn
    if motif == "eye":
        def fn(x, y):
            if abs(y) < 1.25 * (1 - (x / 2.3) ** 2) and abs(x) < 2.3:
                if abs(x) < 0.45 and abs(y) < 1.1:
                    return ("obsid", 0, "motif")
                return ("vmag", 5 if math.hypot(x, y) < 1.0 else 4, "motif")
            return base(x, y)[:1] + (2, "gem")
        return fn
    if motif == "star":
        def fn(x, y):
            ax_, ay_ = abs(x), abs(y)
            if (ax_ < 0.45 and ay_ < 1.9) or (ay_ < 0.45 and ax_ < 1.9) or (ax_ + ay_ < 0.9):
                return ("wgold", 5 if ax_ + ay_ < 0.6 else 4, "motif")
            r = math.hypot(x, y)
            return (gem, 1 if r < 2.35 else 2, "gem")
        return fn
    if motif == "leaf":
        def fn(x, y):
            # leaf along the diagonal (stem lower left, tip upper right)
            a, b = (x - y) / math.sqrt(2), (x + y) / math.sqrt(2)
            if abs(a) < 1.9 and abs(b) < 0.95 * (1 - (a / 1.9) ** 2) + 0.05:
                return ("lcrys", 5, "motif") if abs(b) < 0.22 else ("leaf", 5 if b < 0 else 4, "motif")
            return (gem, 1 if math.hypot(x, y) > 2.35 else 2, "gem")
        return fn

    def fn(x, y):  # sith: faceted crimson gem with a cross glint
        if (abs(x) < 0.3 and abs(y) < 1.4) or (abs(y) < 0.3 and abs(x) < 1.4):
            return (gem, 5, "gem")
        return base(x, y)
    return fn


# ------------------------------------------------------------------------------------------------ build
def build(kind, assets=ASSETS):
    item = f"{kind}_scythe"
    res = A.build(kind)
    n = res["size"]
    colour, glowm = res["colour"], res["glow"]
    sprite = A.image(res)
    sglow = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    for y in range(n):
        for x in range(n):
            if glowm[y][x]:
                sglow.putpixel((x, y), colour[y][x] + (255,))
    atlas = Atlas(sprite, sglow, res.get("colour_map"))
    cubes = build_parts(kind, res, atlas)
    atlas.img.save(assets / f"textures/item/{item}.png")
    any_glow = atlas.glow.getbbox() is not None
    glow_path = assets / f"textures/item/{item}_glowmask.png"
    if any_glow:
        atlas.glow.save(glow_path)
    elif glow_path.exists():
        glow_path.unlink()

    pivot = [r4(8 - GRIP_PX[0]), r4(GRIP_PX[1] - 8), 0]
    write_geo(assets / f"geo/{item}.geo.json", {
        "format_version": "1.12.0",
        "minecraft:geometry": [{
            "description": {"identifier": f"geometry.{item}", "texture_width": ATLAS[0], "texture_height": ATLAS[1],
                            "visible_bounds_width": 4, "visible_bounds_height": 3.5, "visible_bounds_offset": [0, 1, 0]},
            "bones": [{"name": "scythe", "pivot": pivot, "cubes": cubes}],
        }],
    })

    # display fitted to the sprite's opaque bounding box (identical footprint to the voxel version)
    b = Builder(res)
    xs, ys = [], []
    for y in range(n):
        for x in range(n):
            if colour[y][x] is not None:
                for xx, yy in ((x, y), (x + 1, y + 1)):
                    ix, iy = b.item(xx, yy)
                    xs.append(ix)
                    ys.append(iy)
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    span = max(max(xs) - min(xs), max(ys) - min(ys))
    g, gr, fx = 16.0 / span, 0.5 * 24.0 / span, 0.9 * 16.0 / span
    display = {k: dict(v) for k, v in HANDHELD_DISPLAY.items() if k not in ("head", "gui")}
    for view, (rot_r, trans, sc) in HANDS.items():
        display[view + "_righthand"] = {"rotation": rot_r, "translation": trans, "scale": [sc] * 3}
        display[view + "_lefthand"] = {"rotation": [rot_r[0], -rot_r[1], -rot_r[2]], "translation": list(trans),
                                       "scale": [sc] * 3}
    display["gui"] = {"rotation": [0, 0, 0], "translation": [r4(-(cx - 8) * g), r4(-(cy - 8) * g), 0], "scale": [r4(g)] * 3}
    display["ground"] = {"rotation": [0, 0, 0], "translation": [r4(-(cx - 8) * gr), r4(-(cy - 8) * gr + 2), 0],
                         "scale": [r4(gr)] * 3}
    display["fixed"] = {"rotation": [0, 180, 0], "translation": [r4((cx - 8) * fx), r4(-(cy - 8) * fx), 0],
                        "scale": [r4(fx)] * 3}
    # head slot: hidden on purpose (a two-block scythe on the head only clips; same choice as the reference packs)
    display["head"] = {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [0, 0, 0]}
    write_json(assets / f"models/item/{item}.json", {
        "credit": "UMR reaper scythes: generated by tools/item_art/build_scythes.py",
        "parent": "builtin/entity", "gui_light": "front",
        "textures": {"particle": f"{NS}:item/{item}"}, "display": display,
    })
    cols = len({c[:3] for _, c in atlas.img.getcolors(1 << 16) if c[3]})
    return len(cubes), res["stats"], any_glow, cols


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--assets", type=Path, default=ASSETS)
    a = ap.parse_args()
    for sub in ("textures/item", "geo", "models/item"):
        (a.assets / sub).mkdir(parents=True, exist_ok=True)
    for kind in KINDS:
        n, st, gl, cols = build(kind, a.assets)
        print(f"{kind}_scythe: {n} cubes, {cols} atlas colours, sprite {st['colours']} colours, "
              f"glowmask={'yes' if gl else 'no'}")


if __name__ == "__main__":
    main()
