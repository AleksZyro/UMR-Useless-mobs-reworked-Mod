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
import material_kit as MK  # noqa: E402
from build_set_items import HANDHELD_DISPLAY  # noqa: E402

ASSETS = HERE.parents[1] / "src/main/resources/assets/usless_mobs"
NS = "usless_mobs"
KINDS = A.KINDS
TEXEL = 0.5            # item px per sprite texel
GRIP_PX = (3.5, 3.5)   # item px of the hand on the staff
ATLAS = (128, 64)
SEGMENTS = 12          # blade segments along the back curve
# Hand transforms for the V1 "Klaue" reaper scythe.
# Third person (09.12.2026, solved for the two-handed arm pose in WeaponAnimations): the grip (GRIP_PX) sits in the
# middle of the fist (arm-space px (-1, 8.5, 0)) and the staff crosses the fist at a right angle to the forearm, as a
# real grip does; with the resting arms the staff runs diagonally up across the body past the off-hand shoulder and
# the blade points forward. WeaponAnimations.STAFF_DIR and GRIP must match these numbers.
# First person the head and the whole blade with its tip stay on screen, the staff runs down to the hand.
HANDS = {
    "thirdperson": ([-18.67, 45.31, 68.58], [-1.253, 2.274, 1.394], 0.7),
    "firstperson": ([0, 160, 20], [4, 1, 0], 0.3),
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

    def strip(self, mat, tones, length=16, across_rows=True):
        """Shared side strip: uniform along its length, tone profile across (rows if across_rows, else columns)."""
        key = ("strip", mat, tuple(tones), length, across_rows)
        n = len(tones)
        def tone(t, i, j):   # material grain (bosses' per-face texture look): sparse darker / lighter texels
            h = ((i * 73856093) ^ (j * 19349663) ^ (t * 83492791)) % 100
            return max(0, min(5, t - 1)) if h < 18 else (min(5, t + 1) if h > 88 else t)
        if across_rows:
            return self.face(length, n, lambda i, j: (self.rgb(mat, tone(tones[j], i, j)), False), key)
        return self.face(n, length, lambda i, j: (self.rgb(mat, tone(tones[i], i, j)), False), key)


# ------------------------------------------------------------------------------------------------ parts
class Builder:
    def __init__(self, res):
        self.res = res
        gx, gy = int(res["grip"][0]) + 0.5, int(res["grip"][1]) + 0.5
        self.gx, self.gy = gx, gy
        self.cubes = []
        self.portal = []   # cubes of the "portal" bone: drawn with the vanilla end portal shader (ScythePortalLayer)

    def item(self, x, y):
        return (GRIP_PX[0] + (x - self.gx) * TEXEL, GRIP_PX[1] + (self.gy - y) * TEXEL)

    def box(self, frame, u0, u1, v0, v1, depth, faces, rx=0.0, z0=None, portal=False):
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
        (self.portal if portal else self.cubes).append(cube)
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
    card = A.Frame((0.0, 0.0), (1.0, 0.0))   # sprite frame: u = x, v = y; the card is extruded at the end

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
    # Layers sit side by side across the blade (no shared bands), so their end faces never share a plane;
    # odd segments are a hair thicker, so the overlap at a joint is always buried in one of the two segments.
    spine_v = lambda w: min(2.4, 0.55 * w)
    layers = [  # (name, v_from(wmin), v_to(wmin), depth(t), side strip, end strip)
        ("spine", lambda w: -0.06, spine_v, lambda t: 1.6 - 0.6 * t, spine_side, end_spine),
        ("body", spine_v, lambda w: w - g["bevel_px"], lambda t: 1.05 - 0.25 * t, body_side, end_body),
        ("bevel", lambda w: w - g["bevel_px"], lambda w: w - g["edge_px"], lambda t: 0.44, bevel_side, end_body),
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
        lift = 0.18 if k % 2 else 0.0
        for name, vfn, vt, dep, side, end in layers:
            vf, vto = vfn(wmin), vt(wmin)
            if vto - vf < 0.7:
                continue
            v0, v1 = (vf, vto) if s > 0 else (-vto, -vf)
            w, h = tex_size(u1 - u0), tex_size(v1 - v0)
            rect = atlas.face(w, h, front_fn(atlas, fr, u0, u1, v0, v1, w, h, blade_sample))
            B.box(fr, u0, u1, v0, v1, dep((ta + tb) / 2) + lift, {"south": rect, "up": side, "down": side,
                                                                 "east": end, "west": end})
            if kind == "voidbound" and name == "body":
                pa, pb = min(2.4, 0.55 * wmin) + 0.3, wmin - g["bevel_px"] - 0.25
                if pb - pa >= 0.6:
                    q0, q1 = (pa, pb) if s > 0 else (-pb, -pa)
                    B.box(fr, u0 + 0.35, u1 - 0.35, q0, q1, dep((ta + tb) / 2) + lift + 0.12, {"south": rect}, portal=True)

    # ---- back spikes (two stepped boxes inside each sprite triangle)
    spike_side = atlas.strip(p["spike"], [2, 4, 2])
    for fr, size, bw in g["spikes"]:
        def sp(x, y, u, v, s=size):
            return mt(p["spike"], 5 if (u > s * 0.6 and v <= 0.3) else (4 if v < 0 else 2), "spike")
        for (ua, ub, hw, dep) in ((-0.6, 0.45 * size, bw * 0.55 + 0.05, 1.95), (0.45 * size, 0.8 * size, bw * 0.2 + 0.15, 1.2)):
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
    staff_fn, sw = g["staff_fn"], g["staff_w"]

    def sprite_px(x, y, u, v):
        """Staff / wrap front faces from the staff pattern in (u, v) across the whole post width (no outline rows:
        the post is a round shaft in 3D, its silhouette comes from the geometry)."""
        r = staff_fn(0, 0, u, max(-sw, min(sw, v * sw / hw_post)))
        return mt(*r) if r else mt(p["band"], 3, "band")

    def side_face(ua, ub, lit, rows=3):
        """Side of a post / wrap: the same pattern as the front, continued round the shaft (lit top, shaded
        bottom), so front and sides read as one turned shaft instead of a painted card on a plain stick."""
        w = tex_size(ub - ua)

        def fn(i, j):
            u = ua + (i + 0.5) / w * (ub - ua)
            v = -sw if lit else sw
            r = staff_fn(0, 0, u, v)
            if r is None:
                return mt(p["band"], 3, "band")
            mat, tone, role = r
            return mt(mat, max(1, min(5, tone + (0 if lit else -1) - (1 if j == rows - 1 else 0))), role)
        return atlas.face(w, rows, fn)

    for ua, ub in ((4.5, rings[0]), (rings[0], rings[1]), (rings[1], wa + 0.5), (wb - 0.5, L - 1.2)):
        w, h = tex_size(ub - ua), 5
        post_face = atlas.face(w, h, front_fn(atlas, st, ua, ub, -hw_post, hw_post, w, h, sprite_px))
        if kind == "voidbound":
            B.box(st, ua + 0.6, ub - 0.6, -hw_post + 0.9, hw_post - 0.9, 1.72, {"south": post_face}, portal=True)
        B.box(st, ua, ub, -hw_post, hw_post, 1.6, {"south": post_face, "up": side_face(ua, ub, True),
                                                   "down": side_face(ua, ub, False),
                                                   "east": post_end, "west": post_end})
        cut.append((st, ua, ub, -hw_post - 0.7, hw_post + 0.7))

    wrow = sprite_rows(st, [wa + 1, wb - 1], -hw_post, hw_post, 5)

    def wrap_sample(x, y, u, v):
        j = min(4, max(0, int((v + hw_post) / (2 * hw_post) * 5)))
        if j in (0, 4):
            return wrow[j], False
        return sprite_px(x, y, u, v)
    w, h = tex_size(wb - wa), 5
    wrap_rect = atlas.face(w, h, front_fn(atlas, st, wa, wb, -hw_post, hw_post, w, h, sprite_px))
    B.box(st, wa, wb, -hw_post - 0.15, hw_post + 0.15, 1.9, {"south": wrap_rect, "up": side_face(wa, wb, True),
                                                             "down": side_face(wa, wb, False),
                                                             "east": post_end, "west": post_end})
    cut.append((st, wa, wb, -hw_post - 0.7, hw_post + 0.7))
    # finished grip: a metal collar at each end of the wrap (hides the wrap ends, frames the hand)
    collar_f = atlas.face(2, 6, lambda i, j: mt(p["band"], (5, 4, 4, 3, 3, 2)[j], "band"), key="collar_f")
    collar_s = atlas.strip(p["band"], [2, 4, 3], 2, across_rows=False)
    for cu in (wa, wb):
        B.box(st, cu - 0.55, cu + 0.55, -hw_post - 0.6, hw_post + 0.6, 2.2,
              {"south": collar_f, "up": collar_s, "down": collar_s, "east": collar_s, "west": collar_s})
    ring_side = atlas.strip(p["band"], [2, 3, 5, 3, 2], 3, across_rows=False)
    diamond = atlas.face(3, 4, lambda i, j: mt(p["band"], (4, 5, 3, 2)[j], "band"), key="ring_d")
    for r in rings:
        rrow = sprite_rows(st, [r - 0.4, r, r + 0.4], -3.15, 3.15, 6)
        ring_rect = atlas.face(2, 6, lambda i, j, rr=rrow: (rr[j], False))
        B.box(st, r - 1.05, r + 1.05, -3.15, 3.15, 2.0, {"south": ring_rect, "up": ring_side, "down": ring_side,
                                                      "east": ring_side, "west": ring_side})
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
    B.box(fh, -5.0, -3.2, -2.45, 2.45, 1.9, {"south": neck_rect, "up": band_side, "down": band_side,
                                           "east": band_side, "west": band_side})
    cx, cy = fh.o
    motif = gem_painter(kind, p, g)

    def gem_sample(x, y, u, v):
        r = motif(x - cx, y - cy)
        return mt(*r)
    gem_side = atlas.strip(p["gem"], [1, 3, 1])
    for rot, hw, dep in ((0.0, 2.1, 2.95), (45.0, 2.1, 2.6)):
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
    B.box(orb, -1.05, 1.05, -1.05, 1.05, 1.45, {"south": orb_rect, "up": gem_side, "down": gem_side,
                                               "east": gem_side, "west": gem_side})
    tip_rect = atlas.face(3, 2, lambda i, j: mt(p["spike"], 4 if j == 0 else 2, "spike"))
    B.box(fb, 2.6, 4.0, -0.8, 0.8, 1.0, {"south": tip_rect, "up": spike_side, "down": spike_side,
                                         "east": spike_side, "west": spike_side})
    B.box(fb, 3.8, 5.0, -0.4, 0.4, 0.55, {"south": tip_rect, "up": spike_side, "down": spike_side,
                                          "east": spike_side, "west": spike_side})
    # ---- extruded sprite: the approved pixel silhouette (outline, thin cutting edge, spikes) as solid boxes, one per
    # run of opaque texels, equal rows merged. Replaces the 0.12 px centre card, which read as thin lines edge-on.
    rows = []
    for y in range(64):
        runs, x = [], 0
        while x < 64:
            if atlas.img.getpixel((x, y))[3]:
                x0 = x
                while x < 64 and atlas.img.getpixel((x, y))[3]:
                    x += 1
                runs.append((x0, x))
            else:
                x += 1
        rows.append(tuple(runs))
    y = 0
    while y < 64:
        y2 = y
        while y2 + 1 < 64 and rows[y2 + 1] == rows[y]:
            y2 += 1
        for x0, x1 in rows[y]:
            h = y2 + 1 - y
            B.box(card, x0, x1, y, y2 + 1, 0.34, {"south": (x0, y, x1 - x0, h), "up": (x0, y, x1 - x0, 1),
                                                 "down": (x0, y2, x1 - x0, 1), "east": (x1 - 1, y, 1, h),
                                                 "west": (x0, y, 1, h)})
        y = y2 + 1
    return B.cubes, B.portal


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
# ramp -> material pattern (tools/item_art/material_kit.py); portal sparks stay as painted
MATERIALS = {"gold": "gold", "wgold": "polished", "ivory": "ivory", "onyx": "stone", "sky": "polished", "holy": "polished",
             "bark": "bark", "leaf": "moss", "lcrys": "crystal", "obsid": "obsidian", "vmag": "crystal",
             "crimson": "crystal", "bsteel": "netherite", "redcloth": "leather", "blood": "blood", "portal": None,
             "bloom": None, "rose": "bark"}


def apply_materials(atlas):
    """Per-material surface pattern on every ramp texel of the atlas; the glowmask follows the new colours."""
    ramps = []
    for mat, cols in A.RGB.items():
        ramps.append(([atlas.cmap.get(c, c) for c in cols], MATERIALS.get(mat)))
    before = atlas.img.copy()
    atlas.img, _ = MK.apply(atlas.img, ramps)
    g = atlas.glow.load()
    b, a = before.load(), atlas.img.load()
    for y in range(ATLAS[1]):
        for x in range(ATLAS[0]):
            if g[x, y][3] and b[x, y][:3] == g[x, y][:3]:
                g[x, y] = a[x, y]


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
    cubes, portal_cubes = build_parts(kind, res, atlas)
    apply_materials(atlas)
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
            "bones": [{"name": "scythe", "pivot": pivot, "cubes": cubes}]
                     + ([{"name": "portal", "parent": "scythe", "pivot": pivot, "cubes": portal_cubes}] if portal_cubes else []),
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
