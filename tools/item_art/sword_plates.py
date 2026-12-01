"""UMR swords as layered-plate 3D models (hand / ground / frame views); the GUI keeps the 32x32 sprite.

Upright frame: blade along +y on the axis x = 8, grip centre at y = GRIP_Y, tilted -45 degrees by the display.
Each sword = painted front canvas (plate_kit.Canvas, 4 texels per px, 256x128 atlas) + elements:
  silhouette card 0.25 px (cut-out edge) < deco cards 0.5-1.4 px < blade body 1.0 px < spine 1.6 px < hilt 2.0 px
  < gems 2.6 px; curved guards (claws, vines, arms) get a slim core of 22.5-degree segments under their card.
Designs follow the owner-approved sword types (sword_art.CONCEPTS) and the set palettes in sword_art.PALETTES.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plate_kit as K  # noqa: E402
import sword_art as A  # noqa: E402

D = 4
X0, X1, Y0, Y1 = 0.0, 16.0, -3.0, 20.0
GRIP_Y = 1.3          # grip centre (upright frame) -> vanilla grip after the -45 degree tilt
GUARD_Y = 5.0         # top of the guard / base of the blade
POMMEL_Y = -1.4


def ramps(name):
    """material ramps of a sword from its sprite palette: [(outline, dark, mid, light, hi), ...] by first char"""
    out = {}
    for chars, cols in A.PALETTES[name]:
        cols = [K.hx(c) for c in cols]
        while len(cols) < 5:
            cols.append(cols[-1])
        if len(chars) < 5:   # short ramps: outline, dark, mid, (light) -> stretch
            cols = [cols[0], cols[0] if len(chars) == 2 else cols[1], cols[1] if len(chars) == 2 else cols[2],
                    cols[min(3, len(chars) - 1)], cols[min(3, len(chars) - 1)]]
        out[chars[0]] = cols
    return out


def lit_tones(C, mask, cx, cy, r_hi=0.35):
    """tones for round parts: lit upper-left"""
    X, Y = C.X, C.Y
    s = (X - cx) - (Y - cy)        # + towards lower right (shadow)
    t = np.full(mask.shape, 2, np.int8)
    t[s < 0.3] = 3
    t[s < -0.9] = 4
    t[s > 1.0] = 1
    return t


# ---------------------------------------------------------------------------------------------- painters
def blade(C, name, ramp, y0, y1, half, centre=lambda y: 8.0, single=False, bevel=0.55):
    """blade between y0 and y1; half(y) -> (left, right) half widths. Bevelled cross-section, lit from the left:
    lit edge bevel (hi) | lit flat (light) | shadow flat (mid) | shadow bevel (dark); a thin bevel line between."""
    X, Y = C.X, C.Y
    yy = np.clip(Y, y0, y1)
    cx = np.vectorize(centre)(yy)
    hl, hr = np.vectorize(lambda v: half(v)[0])(yy), np.vectorize(lambda v: half(v)[1])(yy)
    m = (Y >= y0) & (Y <= y1) & (X >= cx - hl) & (X <= cx + hr)
    # distance to the edge in px (left / right)
    dl, dr = X - (cx - hl), (cx + hr) - X
    t = np.full(m.shape, 2, np.int8)
    t[X < cx] = 3
    t[dl < bevel] = 4
    t[dr < bevel] = 1
    line = 1.0 / C.D
    t[(dl >= bevel) & (dl < bevel + line) & (hl > bevel * 1.6)] = 2
    t[(dr >= bevel) & (dr < bevel + line) & (hr > bevel * 1.6)] = 1
    if single:
        t[dr < hr * 0.45] = 1
    # a lit glint near the tip
    t[(Y > y1 - 2.0) & (X < cx) & (dl < bevel + line)] = 4
    return C.paint(name, ramp, m, t), m


def fuller(C, name, ramp, y0, y1, w, centre=lambda y: 8.0, lit_line=True):
    """engraved fuller: dark groove walls, core colour inside, lit lower wall on the right"""
    X, Y = C.X, C.Y
    cx = np.vectorize(centre)(np.clip(Y, y0, y1))
    m = (Y >= y0) & (Y <= y1) & (np.abs(X - cx) <= w / 2)
    t = np.full(m.shape, 3, np.int8)
    t[X < cx - w / 2 + 1.0 / C.D] = 1
    t[X > cx + w / 2 - 1.0 / C.D] = 4
    t[(Y > y1 - 0.5)] = 2
    return C.paint(name, ramp, m, t), m


def grip(C, name, ramp, wrap, y0, y1, w=1.6):
    X, Y = C.X, C.Y
    m = (Y >= y0) & (Y <= y1) & (np.abs(X - 8) <= w / 2)
    band = np.floor((Y - X * 0.6) * 2.6).astype(int) % 3
    t = np.where(band == 0, 1, 2).astype(np.int8)
    t[(X < 8 - w / 2 + 1.0 / D) & (band != 0)] = 3
    pid = C.paint(name, wrap, m, t)
    return pid, m


def disc(C, name, ramp, cx, cy, r):
    m = np.hypot(C.X - cx, C.Y - cy) <= r
    return C.paint(name, ramp, m, lit_tones(C, m, cx, cy)), m


def capsule_chain(C, name, ramp, pts, r0, r1=None):
    m, along = K.polyline_mask(C.X, C.Y, pts, r0, r1)
    cx = np.mean([p[0] for p in pts])
    cy = np.mean([p[1] for p in pts])
    return C.paint(name, ramp, m, lit_tones(C, m, cx, cy)), m


def rect(C, name, ramp, a, b, c, d, tones=None):
    m = (C.X >= a) & (C.X <= b) & (C.Y >= c) & (C.Y <= d)
    t = lit_tones(C, m, (a + b) / 2, (c + d) / 2) if tones is None else tones
    return C.paint(name, ramp, m, t), m


def poly(C, name, ramp, pts, tones=None):
    m = K.poly_mask(C.X, C.Y, pts)
    cx = np.mean([p[0] for p in pts])
    cy = np.mean([p[1] for p in pts])
    t = lit_tones(C, m, cx, cy) if tones is None else tones
    return C.paint(name, ramp, m, t), m


def taper(w_base, w_mid, y0, y_mid, y_tip, tip_len):
    """symmetric blade half-width: base -> mid linearly, then a straight point over tip_len"""
    def f(y):
        if y > y_tip - tip_len:
            k = max(0.0, (y_tip - y) / tip_len)
            w = w_mid * k
        elif y > y_mid:
            w = w_mid
        else:
            w = w_base + (w_mid - w_base) * (y - y0) / max(1e-6, y_mid - y0)
        return w, w
    return f


# ---------------------------------------------------------------------------------------------- elements
def plates_from_mask(B, mask, thick, band=1.0, inset=0.5, min_w=0.75, name="body", sides=K.FACES_SIDE, ymin=None,
                     ymax=None):
    """vertical stack of plates following the mask's row extents (inset), merged where equal"""
    C = B.c
    rows = []
    y = C.y0
    while y < C.y1 - 1e-6:
        y2 = y + band
        sel = mask & (C.Y > y) & (C.Y < y2)
        if (ymin is None or y >= ymin - 1e-6) and (ymax is None or y2 <= ymax + 1e-6) and sel.any():
            # per texel row extents inside the band -> the intersection (narrowest row)
            js = np.unique(np.nonzero(sel)[0])
            lo, hi = -1e9, 1e9
            for j in js:
                xs = C.X[j][mask[j]]
                lo, hi = max(lo, xs.min() - 0.5 / D), min(hi, xs.max() + 0.5 / D)
            a, b = lo + inset, hi - inset
            a, b = math.ceil(a * D) / D, math.floor(b * D) / D
            if b - a >= min_w:
                rows.append([a, b, y, y2])
        y = y2
    merged = []
    for r in rows:
        if merged and abs(merged[-1][0] - r[0]) < 1e-6 and abs(merged[-1][1] - r[1]) < 1e-6 and abs(merged[-1][3] - r[2]) < 1e-6:
            merged[-1][3] = r[3]
        else:
            merged.append(r)
    for a, b, c, d in merged:
        B.plate(a, b, c, d, thick, sides=sides, name=name)
    return len(merged)


def bbox_plate(B, mask, thick, name, inset=0.0, sides=K.FACES_SIDE):
    C = B.c
    ys, xs = np.nonzero(mask)
    a = C.x0 + xs.min() / D + inset
    b = C.x0 + (xs.max() + 1) / D - inset
    d = C.y1 - ys.min() / D - inset
    c = C.y1 - (ys.max() + 1) / D + inset
    return B.plate(a, b, c, d, thick, sides=sides, name=name)


def segments(B, pts, r0, r1, thick, ramp, name, n=3, step=22.5):
    """a curve as n straight boxes rotated in 22.5-degree steps about z, chained end to end (real volume)"""
    idx = np.linspace(0, len(pts) - 1, n + 1).astype(int)
    x, y = pts[0]
    for i in range(n):
        tx, ty = pts[idx[i + 1]]
        ang = math.degrees(math.atan2(ty - y, tx - x))
        L = math.hypot(tx - x, ty - y) + 0.35
        # box laid along +x or +y, rotation limited to -45..45
        r = r0 + (r1 - r0) * (i + 0.5) / n
        if -45 <= ang <= 45 or ang >= 135 or ang <= -135:
            base = 0 if -90 < ang < 90 else 180
            rot = round((ang - base) / step) * step
            rot = max(-45, min(45, rot))
            sx = 1 if base == 0 else -1
            frm = [min(x, x + sx * L), y - r, 8 - thick / 2]
            to = [max(x, x + sx * L), y + r, 8 + thick / 2]
            real = math.radians(base + rot)
        else:
            base = 90 if ang > 0 else -90
            rot = round((ang - base) / step) * step
            rot = max(-45, min(45, rot))
            sy = 1 if base == 90 else -1
            frm = [x - r, min(y, y + sy * L), 8 - thick / 2]
            to = [x + r, max(y, y + sy * L), 8 + thick / 2]
            real = math.radians(base + rot)
        B.solid(frm, to, K.ramp_tex([ramp[0], ramp[0], ramp[1], ramp[2], ramp[3]]), rot=(rot, "z", [x, y, 8]) if rot else None, name=f"{name}{i}")
        x, y = x + (L - 0.35) * math.cos(real), y + (L - 0.35) * math.sin(real)


def gem(B, cx, cy, size, thick, ramp, name="gem"):
    """45-degree turned cube on the y axis: a faceted gem standing out of the hilt"""
    h = size / 2
    return B.solid([cx - h, cy - h, 8 - thick / 2], [cx + h, cy + h, 8 + thick / 2], K.ramp_tex(ramp),
                   rot=(45, "z", [cx, cy, 8]), name=name)


def collar(B, cx, cy, w, h, ramp, name="collar"):
    """45-degree ring around the long axis (turned about y), hides the joint between two plates"""
    return B.solid([cx - w / 2, cy - h / 2, 8 - w / 2], [cx + w / 2, cy + h / 2, 8 + w / 2], K.ramp_tex(ramp),
                   rot=(45, "y", [cx, cy, 8]), name=name)


# ---------------------------------------------------------------------------------------------- swords
def netherite_slime_core_sword():
    """A Klauen-Langschwert: long netherite blade with a green slime-core fuller, bronze claw guard, core pommel"""
    R = ramps("netherite_slime_core_sword")
    net, bronze, core, leather = R["a"], R["f"], R["l"], R["p"]
    C = K.Canvas(X0, X1, Y0, Y1, D)
    tip = 19.3
    _, mb = blade(C, "blade", net, GUARD_Y - 0.5, tip, taper(1.9, 1.6, GUARD_Y, 9, tip, 2.2))
    _, mf = fuller(C, "fuller", [core[0], core[1], core[2], core[4], core[4]], GUARD_Y + 0.5, tip - 2.6, 0.6)
    _, mg = grip(C, "grip", None or leather, leather, -0.3, GUARD_Y - 0.9, 1.6)
    # claw guard: two hooked prongs sweeping up towards the blade, heavy centre block
    left = K.bezier((7.0, GUARD_Y - 0.6), (3.8, GUARD_Y - 1.0), (3.4, GUARD_Y + 2.0), 16)
    right = [(16 - x, y) for x, y in left]
    capsule_chain(C, "claw_l", bronze, left, 1.0, 0.3)
    capsule_chain(C, "claw_r", bronze, right, 1.0, 0.3)
    _, mc = rect(C, "guard", bronze, 6.0, 10.0, GUARD_Y - 1.4, GUARD_Y + 0.3)
    _, mcore = disc(C, "core", [core[0], core[1], core[2], core[3], core[4]], 8, GUARD_Y - 0.55, 0.75)
    _, mp = disc(C, "pommel", net, 8, POMMEL_Y, 1.35)
    _, mpg = disc(C, "pommel_gem", [core[0], core[1], core[2], core[3], core[4]], 8.0, POMMEL_Y, 0.6)
    C.finish()
    B = K.Builder(C)
    B.card(0.25)
    plates_from_mask(B, mb, 1.0, band=2.0, inset=0.5, name="blade", ymax=tip - 1.5)
    plates_from_mask(B, mg, 1.5, band=10, inset=0.0, name="grip")
    B.card(0.6, "claws", mask=C.mask_of("claw_l", "claw_r"))
    segments(B, left[:12], 0.45, 0.3, 1.3, bronze, "claw_l", n=3)
    segments(B, right[:12], 0.45, 0.3, 1.3, bronze, "claw_r", n=3)
    bbox_plate(B, mc, 2.0, "guard_block")
    bbox_plate(B, mcore, 2.6, "guard_gem", inset=0.25)
    bbox_plate(B, mp, 2.0, "pommel", inset=0.5)
    bbox_plate(B, mpg, 2.6, "pommel_gem", inset=0.25)
    collar(B, 8, GUARD_Y - 1.75, 1.9, 0.6, bronze, "collar")
    return C, B


def edge_band(C, name, ramp, blade_mask, width):
    """recolour the outer `width` px of a blade with an edge material (magenta void edge)"""
    k = max(1, int(round(width * C.D)))
    pad = np.pad(blade_mask, k, constant_values=False)
    inner = blade_mask.copy()
    for dx in range(-k, k + 1):
        inner &= pad[k:k + C.h, k + dx:k + dx + C.w]
    m = blade_mask & ~inner
    return C.paint(name, ramp, m, np.where(C.X < 8, 4, 2).astype(np.int8)), m


def wing(C, name, ramp, root, sign, feathers):
    """feather fan: each feather a tapered bent capsule from the root; sign -1 = left wing"""
    mm = np.zeros(C.X.shape, bool)
    for (dx, dy, r) in feathers:
        m, _ = K.polyline_mask(C.X, C.Y, [root, (root[0] + sign * dx * 0.55, root[1] + dy * 0.45 + 0.4),
                                          (root[0] + sign * dx, root[1] + dy)], r, r * 0.45)
        mm |= m
    t = lit_tones(C, mm, root[0], root[1])
    ang = np.arctan2(C.Y - root[1], (C.X - root[0]) * sign)
    t[(np.floor(ang * 6) % 2 == 0) & (t > 1)] -= 1
    return C.paint(name, ramp, mm, t), mm


def yin_yang(C, name, light, dark, cx, cy, r):
    X, Y = C.X - cx, C.Y - cy
    m = np.hypot(X, Y) <= r
    s = r / 2
    white = X < 0
    white = np.where(np.hypot(X, Y - s) < s, True, white)
    white = np.where(np.hypot(X, Y + s) < s, False, white)
    white = np.where(np.hypot(X, Y - s) < r * 0.2, False, white)
    white = np.where(np.hypot(X, Y + s) < r * 0.2, True, white)
    C.paint(name + "_w", light, m & white, np.where(X - Y < -0.6, 4, 3).astype(np.int8), outline=False)
    C.paint(name + "_k", dark, m & ~white, np.where(X - Y < 0.4, 2, 1).astype(np.int8), outline=False)
    return m


def shard(C, name, ramp, base, ang_deg, length, width):
    a = math.radians(ang_deg)
    bx, by = base
    ux, uy = math.cos(a), math.sin(a)
    px, py = -uy, ux
    pts = [(bx + px * width, by + py * width), (bx + ux * length, by + uy * length), (bx - px * width, by - py * width)]
    return poly(C, name, ramp, pts)


def finish_hilt(B, C, guard_mask, pommel_mask, grip_mask, gem_masks=(), guard_thick=2.0):
    plates_from_mask(B, grip_mask, 1.5, band=10, inset=0.0, name="grip")
    plates_from_mask(B, guard_mask, guard_thick, band=0.75, inset=0.0, min_w=0.5, name="guard")
    plates_from_mask(B, pommel_mask, 2.0, band=0.75, inset=0.0, min_w=0.5, name="pommel")
    for i, gm in enumerate(gem_masks):
        plates_from_mask(B, gm, guard_thick + 0.6, band=0.75, inset=0.0, min_w=0.25, name=f"gem{i}")


def schleimkern_schwert():
    """B Ranken-Dao: broad single-edged slime-green dao (spine right), vine guard of curled tendrils round a
    slime-core knot, vine leaves on the spine, leather grip, bronze pommel"""
    R = ramps("schleimkern_schwert")
    slime, bronze, vine, leather = R["a"], R["f"], R["k"], R["p"]
    C = K.Canvas(X0, X1, Y0, Y1, D)
    X, Y = C.X, C.Y
    tip = 19.2

    def half(y):
        k = (y - GUARD_Y) / (tip - GUARD_Y)
        left = 1.35 + 1.1 * min(1.0, max(0.0, k) / 0.78)
        right = 1.0
        if k > 0.78:      # clipped curved point: the edge sweeps up into the spine corner
            q = min(1.0, (k - 0.78) / 0.22)
            left = (1.35 + 1.1) * math.sqrt(max(0.0, 1 - q * q))
            right = 1.0 * (1 - q * 0.35)
        return left, right
    _, mb = blade(C, "blade", slime, GUARD_Y - 0.5, tip, half, single=True)
    bub = np.zeros(X.shape, bool)
    for bx, by, br in ((7.2, 8.5, 0.45), (6.6, 12.4, 0.55), (7.6, 15.6, 0.4), (6.0, 16.2, 0.3)):
        bub |= np.hypot(X - bx, Y - by) <= br
    C.paint("bubbles", slime, bub & mb, np.where(X - Y < -11, 4, 3).astype(np.int8), outline=False)
    leaves = np.zeros(X.shape, bool)
    for ly in (9.0, 13.6):
        m, _ = K.polyline_mask(X, Y, [(9.0, ly), (10.2, ly + 0.9), (11.0, ly + 2.2)], 0.75, 0.15)
        leaves |= m
    C.paint("leaves", vine, leaves, lit_tones(C, leaves, 10, 11))
    _, mg = grip(C, "grip", leather, leather, -0.3, GUARD_Y - 1.0, 1.5)
    vl = [(7.0, GUARD_Y - 0.9), (5.0, GUARD_Y - 0.6), (3.4, GUARD_Y + 0.4), (2.9, GUARD_Y + 1.9), (3.6, GUARD_Y + 2.9),
          (4.7, GUARD_Y + 2.6), (4.8, GUARD_Y + 1.6)]
    vr = [(9.0, GUARD_Y - 0.9), (11.0, GUARD_Y - 1.4), (12.4, GUARD_Y - 2.4), (12.3, GUARD_Y - 3.6), (11.2, GUARD_Y - 3.7)]
    capsule_chain(C, "vine_l", vine, K.bezier(vl[0], vl[1], vl[2], 6) + vl[3:], 0.6, 0.3)
    capsule_chain(C, "vine_r", vine, vr, 0.55, 0.3)
    _, mk = disc(C, "knot", vine, 8, GUARD_Y - 0.7, 1.35)
    _, mcore = disc(C, "core", slime, 8, GUARD_Y - 0.7, 0.65)
    _, mp = disc(C, "pommel", bronze, 8, POMMEL_Y, 1.2)
    _, mpg = disc(C, "pommel_gem", slime, 8, POMMEL_Y, 0.5)
    C.finish()
    B = K.Builder(C)
    B.card(0.25)
    plates_from_mask(B, mb, 1.0, band=2.0, inset=0.5, name="blade", ymax=tip - 1.0)
    plates_from_mask(B, mb & (X > 8.2), 1.6, band=20, inset=0.0, min_w=0.5, name="spine", ymax=tip - 2.0)
    B.card(0.6, "leaves", mask=C.mask_of("leaves"))
    left = [(7.0, GUARD_Y - 0.9), (5.0, GUARD_Y - 0.6), (3.4, GUARD_Y + 0.4), (2.9, GUARD_Y + 1.9), (3.6, GUARD_Y + 2.9),
            (4.7, GUARD_Y + 2.6), (4.8, GUARD_Y + 1.6)]
    right = [(9.0, GUARD_Y - 0.9), (11.0, GUARD_Y - 1.4), (12.4, GUARD_Y - 2.4), (12.3, GUARD_Y - 3.6), (11.2, GUARD_Y - 3.7)]
    B.card(0.6, "vines", mask=C.mask_of("vine_l", "vine_r"))
    segments(B, left[:4], 0.3, 0.25, 1.1, vine, "vine_l", n=3)
    segments(B, right[:3], 0.3, 0.25, 1.1, vine, "vine_r", n=2)
    finish_hilt(B, C, mk, mp, mg, (mcore, mpg))
    return C, B


def void_slime_core_sword():
    """A Splitter-Khopesh: obsidian sickle sword, burning magenta cutting edge on the outer curve, magenta crystal
    splinters on the back of the hook, obsidian eye pommel"""
    R = ramps("void_slime_core_sword")
    obs, mag = R["a"], R["f"]
    C = K.Canvas(X0, X1, Y0, Y1, D)
    X, Y = C.X, C.Y
    hook = K.bezier((8.0, 10.0), (11.6, 17.2), (5.4, 19.2), 24) + K.bezier((5.4, 19.2), (3.6, 19.6), (3.0, 17.6), 10)[1:]
    neck_m, _ = K.polyline_mask(X, Y, [(8, GUARD_Y - 0.5), (8, 10.2)], 1.0)
    hook_m, _ = K.polyline_mask(X, Y, hook, 1.55, 0.35)
    blade_m = neck_m | hook_m
    rr = np.hypot(X - 6.4, Y - 15.6)
    C.paint("blade", obs, blade_m, np.where(X < 8, 3, 2).astype(np.int8))
    outer = hook_m & (rr > 3.55)
    C.paint("edge", mag, outer, np.where(Y > 16.5, 4, 3).astype(np.int8))
    for i, (bx, by, ang) in enumerate(((7.9, 12.4, 150), (8.3, 14.5, 155), (7.9, 16.1, 195))):   # rooted in the inner edge
        shard(C, f"splinter{i}", mag, (bx, by), ang, 1.7, 0.45)
    _, mg = grip(C, "grip", obs, obs, -0.3, GUARD_Y - 0.9, 1.4)
    _, mguard = poly(C, "guard", obs, [(6.0, GUARD_Y - 1.4), (10.0, GUARD_Y - 1.4), (9.2, GUARD_Y - 0.2), (6.8, GUARD_Y - 0.2)])
    _, mp = disc(C, "pommel", obs, 8, POMMEL_Y, 1.25)
    _, meye = disc(C, "eye", mag, 8, POMMEL_Y, 0.6)
    C.finish()
    B = K.Builder(C)
    B.card(0.25)
    plates_from_mask(B, neck_m, 1.0, band=10, inset=0.4, name="neck")
    B.card(0.8, "hook", mask=C.mask_of("blade", "edge") & ~neck_m)
    segments(B, hook[:22], 0.55, 0.35, 1.3, obs, "hook", n=4)
    B.card(0.5, "splinters", mask=C.mask_of("splinter0", "splinter1", "splinter2"))
    finish_hilt(B, C, mguard, mp, mg, (meye,))
    return C, B


def balance_slime_core_sword():
    """A Klauen-Jian: slim ivory jian with an onyx fuller, round gold guard carrying a large yin-yang disc with two
    short claw hooks, onyx grip with gold wraps, gold pommel and red tassel"""
    R = ramps("balance_slime_core_sword")
    ivory, gold, onyx, red = R["a"], R["f"], R["k"], R["p"]
    C = K.Canvas(X0, X1, Y0, Y1, D)
    X, Y = C.X, C.Y
    tip = 19.4
    _, mb = blade(C, "blade", ivory, GUARD_Y - 0.5, tip, taper(1.35, 1.2, GUARD_Y, 10, tip, 2.6))
    fuller(C, "fuller", [onyx[0], onyx[0], onyx[1], onyx[1], onyx[2]], GUARD_Y + 1.6, tip - 3.0, 0.7)
    _, mg = grip(C, "grip", onyx, onyx, -0.3, GUARD_Y - 2.0, 1.5)
    wraps = ((np.abs(Y - 0.8) < 0.3) | (np.abs(Y - 2.3) < 0.3)) & (np.abs(X - 8) <= 0.8)
    C.paint("wraps", gold, wraps, 3)
    cy = GUARD_Y - 0.9
    _, md = disc(C, "disc", gold, 8, cy, 2.55)
    myy = yin_yang(C, "yy", ivory, onyx, 8, cy, 1.85)
    hl_ = [(5.7, cy + 0.4), (4.9, cy + 1.2), (5.0, cy + 2.2)]
    capsule_chain(C, "hook_l", gold, K.bezier(*hl_, 8), 0.5, 0.25)
    capsule_chain(C, "hook_r", gold, [(16 - x, y) for x, y in K.bezier(*hl_, 8)], 0.5, 0.25)
    _, mp = disc(C, "pommel", gold, 8, POMMEL_Y, 1.1)
    tassel, _ = K.polyline_mask(X, Y, [(8, POMMEL_Y - 0.8), (7.2, POMMEL_Y - 1.4), (6.6, -2.8)], 0.45, 0.6)
    C.paint("tassel", red, tassel, np.where(X < 7.0, 3, 2).astype(np.int8))
    C.finish()
    B = K.Builder(C)
    B.card(0.25)
    plates_from_mask(B, mb, 1.0, band=2.0, inset=0.45, name="blade", ymax=tip - 1.2)
    hooks_l = [(5.7, cy + 0.4), (4.9, cy + 1.2), (5.0, cy + 2.2)]
    hooks_r = [(16 - x, y) for x, y in hooks_l]
    B.card(0.9, "hooks", mask=C.mask_of("hook_l", "hook_r"))
    B.card(0.6, "tassel", mask=C.mask_of("tassel"))
    finish_hilt(B, C, md, mp, mg, (myy,))
    return C, B


def celestial_slime_core_sword():
    """B Fluegel-Ritterschwert: silver-crystal knight sword with a sky fuller, white-gold feather wings swept up
    along the blade, star pommel"""
    R = ramps("celestial_slime_core_sword")
    silver, wgold, sky = R["a"], R["f"], R["k"]
    C = K.Canvas(X0, X1, Y0, Y1, D)
    X, Y = C.X, C.Y
    tip = 19.4
    _, mb = blade(C, "blade", silver, GUARD_Y - 0.5, tip, taper(1.6, 1.4, GUARD_Y, 10, tip, 2.4))
    fuller(C, "fuller", [sky[0], sky[0], sky[1], sky[2], sky[2]], GUARD_Y + 0.6, tip - 3.0, 0.75)
    # solid swept wings (feather tips as a saw edge on top), feather lines painted, mirrored right
    wl = [(7.3, GUARD_Y - 1.2), (5.2, GUARD_Y - 1.7), (2.9, GUARD_Y - 0.9), (1.5, GUARD_Y + 3.4), (2.9, GUARD_Y + 2.5),
          (3.0, GUARD_Y + 4.4), (4.3, GUARD_Y + 2.9), (4.7, GUARD_Y + 4.4), (5.7, GUARD_Y + 1.8), (6.4, GUARD_Y + 2.6),
          (7.3, GUARD_Y + 0.2)]
    for side, pts in (("wing_l", wl), ("wing_r", [(16 - x, y) for x, y in wl])):
        m = K.poly_mask(X, Y, pts)
        t = lit_tones(C, m, 8, GUARD_Y)
        rel = np.abs(X - 8)
        t[(np.floor(rel * 1.6 + (Y - GUARD_Y) * 0.55) % 3 == 0) & (t > 1)] -= 1
        C.paint(side, wgold, m, t)
    _, mg = grip(C, "grip", sky, sky, -0.3, GUARD_Y - 1.0, 1.4)
    _, mc = rect(C, "guard", wgold, 6.6, 9.4, GUARD_Y - 1.5, GUARD_Y + 0.1)
    _, mgem = disc(C, "gem", sky, 8, GUARD_Y - 0.7, 0.55)
    star = K.poly_mask(X, Y, [(8, POMMEL_Y + 1.6), (8.45, POMMEL_Y + 0.45), (9.6, POMMEL_Y), (8.45, POMMEL_Y - 0.45),
                              (8, POMMEL_Y - 1.6), (7.55, POMMEL_Y - 0.45), (6.4, POMMEL_Y), (7.55, POMMEL_Y + 0.45)])
    C.paint("star", wgold, star, lit_tones(C, star, 8, POMMEL_Y))
    C.finish()
    B = K.Builder(C)
    B.card(0.25)
    plates_from_mask(B, mb, 1.0, band=2.0, inset=0.45, name="blade", ymax=tip - 1.2)
    B.card(0.7, "wings", mask=C.mask_of("wing_l", "wing_r"))
    B.card(1.2, "wing_root", mask=C.mask_of("wing_l", "wing_r") & (np.abs(C.X - 8) < 2.6) & (C.Y < GUARD_Y + 1.2))
    finish_hilt(B, C, mc, star, mg, (mgem,))
    return C, B


def true_void_sword():
    """A Splitter-Zweihaender: broad obsidian greatsword, magenta edges and crystal splinters on both edges,
    void-iron claw guard with a void eye, long grip"""
    R = ramps("true_void_sword")
    obs, mag, iron = R["a"], R["f"], R["l"]
    C = K.Canvas(X0, X1, Y0, Y1, D)
    X, Y = C.X, C.Y
    tip = 19.6
    _, mb = blade(C, "blade", obs, GUARD_Y - 0.5, tip, taper(2.3, 2.1, GUARD_Y, 9, tip, 2.4))
    edge_band(C, "edge", mag, mb, 0.55)
    fuller(C, "fuller", [mag[0], mag[0], mag[1], mag[2], mag[3]], GUARD_Y + 1.0, tip - 3.4, 0.6)
    for i, (bx, by, ang) in enumerate(((5.9, 9.0, 150), (5.9, 13.4, 150), (10.1, 11.2, 30), (10.1, 15.4, 30))):
        shard(C, f"splinter{i}", mag, (bx, by), ang, 1.7, 0.45)
    _, mg = grip(C, "grip", iron, iron, -1.0, GUARD_Y - 1.0, 1.6)
    # void-iron quillons swept DOWN towards the hand (the netherite claws hook up towards the blade)
    left = K.bezier((7.0, GUARD_Y - 0.9), (4.0, GUARD_Y - 1.0), (2.9, GUARD_Y - 3.2), 16)
    right = [(16 - x, y) for x, y in left]
    capsule_chain(C, "claw_l", iron, left, 1.0, 0.3)
    capsule_chain(C, "claw_r", iron, right, 1.0, 0.3)
    _, mc = poly(C, "guard", iron, [(5.8, GUARD_Y - 1.7), (10.2, GUARD_Y - 1.7), (9.6, GUARD_Y), (6.4, GUARD_Y)])
    _, meye = disc(C, "eye", mag, 8, GUARD_Y - 0.85, 0.6)
    _, mp = disc(C, "pommel", iron, 8, POMMEL_Y - 0.6, 1.2)
    C.finish()
    B = K.Builder(C)
    B.card(0.25)
    plates_from_mask(B, mb, 1.0, band=2.0, inset=0.55, name="blade", ymax=tip - 1.2)
    plates_from_mask(B, mb & (np.abs(X - 8) < 0.6), 1.6, band=20, inset=0.0, min_w=0.5, name="spine", ymax=tip - 3.0)
    B.card(0.55, "splinters", mask=C.mask_of(*[f"splinter{i}" for i in range(4)]))
    B.card(0.7, "claws", mask=C.mask_of("claw_l", "claw_r"))
    segments(B, left[:12], 0.45, 0.3, 1.4, iron, "claw_l", n=3)
    segments(B, right[:12], 0.45, 0.3, 1.4, iron, "claw_r", n=3)
    finish_hilt(B, C, mc, mp, mg, (meye,))
    return C, B


def true_celestial_sword():
    """A Kristall-Claymore: broad crystal claymore with a sky core, crystal splinters on the edges, white-gold arms
    swept down to the blade with quatrefoil knobs, crystal pommel"""
    R = ramps("true_celestial_sword")
    cry, wgold, sky = R["a"], R["f"], R["k"]
    C = K.Canvas(X0, X1, Y0, Y1, D)
    X, Y = C.X, C.Y
    tip = 19.6
    _, mb = blade(C, "blade", cry, GUARD_Y - 0.5, tip, taper(2.2, 2.0, GUARD_Y, 9, tip, 2.6))
    fuller(C, "fuller", [sky[0], sky[0], sky[1], sky[2], sky[2]], GUARD_Y + 0.8, tip - 3.2, 1.0)
    for i, (bx, by, ang) in enumerate(((6.1, 10.4, 140), (9.9, 13.0, 40), (6.1, 15.4, 140))):
        shard(C, f"splinter{i}", sky, (bx, by), ang, 1.5, 0.45)
    _, mg = grip(C, "grip", wgold, wgold, -1.0, GUARD_Y - 1.0, 1.5)
    _, mc = rect(C, "guard", wgold, 6.4, 9.6, GUARD_Y - 1.5, GUARD_Y)
    capsule_chain(C, "arm_l", wgold, K.bezier((6.6, GUARD_Y - 0.8), (4.6, GUARD_Y - 1.0), (3.4, GUARD_Y - 2.0), 8), 0.55, 0.45)
    capsule_chain(C, "arm_r", wgold, K.bezier((9.4, GUARD_Y - 0.8), (11.4, GUARD_Y - 1.0), (12.6, GUARD_Y - 2.0), 8), 0.55, 0.45)
    knobs = np.zeros(X.shape, bool)
    for kx in (3.4, 12.6):
        for dx, dy in ((0, 0.45), (0, -0.45), (0.45, 0), (-0.45, 0)):
            knobs |= np.hypot(X - kx - dx, Y - (GUARD_Y - 2.0) - dy) <= 0.5
    C.paint("knobs", wgold, knobs, lit_tones(C, knobs, 8, GUARD_Y - 2))
    _, mgem = disc(C, "gem", sky, 8, GUARD_Y - 0.75, 0.55)
    _, mp = disc(C, "pommel", cry, 8, POMMEL_Y - 0.6, 1.15)
    C.finish()
    B = K.Builder(C)
    B.card(0.25)
    plates_from_mask(B, mb, 1.0, band=2.0, inset=0.5, name="blade", ymax=tip - 1.2)
    plates_from_mask(B, mb & (np.abs(X - 8) < 0.7), 1.6, band=20, inset=0.0, min_w=0.5, name="core", ymax=tip - 3.0)
    B.card(0.55, "splinters", mask=C.mask_of("splinter0", "splinter1", "splinter2"))
    B.card(0.8, "arms", mask=C.mask_of("arm_l", "arm_r"))
    segments(B, [(6.6, GUARD_Y - 0.8), (4.6, GUARD_Y - 1.2), (3.6, GUARD_Y - 1.9)], 0.35, 0.3, 1.3, wgold, "arm_l", n=2)
    segments(B, [(9.4, GUARD_Y - 0.8), (11.4, GUARD_Y - 1.2), (12.4, GUARD_Y - 1.9)], 0.35, 0.3, 1.3, wgold, "arm_r", n=2)
    B.card(1.4, "knobs", mask=C.mask_of("knobs"))
    finish_hilt(B, C, mc, mp, mg, (mgem,))
    return C, B


SWORDS = {
    "schleimkern_schwert": schleimkern_schwert,
    "netherite_slime_core_sword": netherite_slime_core_sword,
    "void_slime_core_sword": void_slime_core_sword,
    "balance_slime_core_sword": balance_slime_core_sword,
    "true_void_sword": true_void_sword,
    "true_celestial_sword": true_celestial_sword,
}

# In-hand size, decided in game (run/audit42 = 1.0x vs run/audit42/x15 = 1.5x): 1.5x overfills first person, clips
# the guard into the body in third person and dwarfs vanilla swords, so normal swords stay at the vanilla 1.0x and the
# true path swords keep their 1.2x (true >= normal).
# Quality gate (owner rule, 01.12.2026): celestial_slime_core_sword is NOT installed as plates - its swept wing guard
# read weaker in game than the current extruded wings (run/audit42/final); the design function stays for a later pass.
NOT_INSTALLED = {"celestial_slime_core_sword": celestial_slime_core_sword}
HAND_SCALE = {"true_void_sword": 1.2, "true_celestial_sword": 1.2}
