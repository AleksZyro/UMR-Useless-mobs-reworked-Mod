import math
from px import render, MATS, hx
from PIL import Image

ICONS = {}


def icon(name, grid, mats, pal=None):
    ICONS[name] = render(grid, mats, pal or {})
    return ICONS[name]


def blank():
    return [["."] * 16 for _ in range(16)]


def to_grid(g):
    return ["".join(r) for r in g]


def disc(g, cx, cy, r, ch, only_empty=False):
    for y in range(16):
        for x in range(16):
            if math.hypot(x + 0.5 - cx, y + 0.5 - cy) <= r and (not only_empty or g[y][x] == "."):
                g[y][x] = ch


def ring(g, cx, cy, r0, r1, ch):
    for y in range(16):
        for x in range(16):
            d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
            if r0 < d <= r1:
                g[y][x] = ch


def put(g, pts, ch):
    for x, y in pts:
        if 0 <= x < 16 and 0 <= y < 16:
            g[y][x] = ch


# ------------------------------------------------------------------ slime balls
BALL = [
    "................",
    "................",
    "......aaaa......",
    "....aaaaaaaa....",
    "...aaaaaaaaaa...",
    "...a12aaaaaaa...",
    "..aa1aaaaaaaaa..",
    "..aa2aaaaaaaaa..",
    "..aaaaaaaaaaaa..",
    "..aaaaaaaaaaaa..",
    "...aaaaaaaaaaa..",
    "...aaaaaaaaaa...",
    "....aaaaaaaa....",
    ".....aaaaaa.....",
    "................",
    "................",
]


def ball(name, mat, extra=None, pal_extra=None):
    g = [list(r) for r in BALL]
    for (x, y), ch in (extra or {}).items():
        g[y][x] = ch
    m = MATS[mat]
    pal = {"1": "%02x%02x%02x" % m.t[4][:3], "2": "%02x%02x%02x" % m.t[3][:3]}
    pal.update(pal_extra or {})
    return icon(name, to_grid(g), {"a": (mat, "sphere")}, pal)


ball("blauer_schleimball", "slime_blue", {(9, 9): "3", (10, 8): "3", (8, 10): "3"}, {"3": "2a55a6"})
ball("goldener_schleimball", "slime_gold", {(10, 5): "4", (9, 9): "3", (10, 9): "3", (9, 10): "3"},
     {"3": "c2810e", "4": "fff7a8"})
ball("void_schleimball", "void", {(9, 6): "4", (6, 10): "4", (11, 9): "4", (8, 8): "3", (9, 9): "3", (8, 9): "3"},
     {"3": "2a0f44", "4": "ff9cf0"})


# ------------------------------------------------------------------ slime cores
def core(name, frame_mat, core_mat, rivet, glow):
    g = blank()
    for y in range(16):
        for x in range(16):
            dx, dy = abs(x + 0.5 - 8), abs(y + 0.5 - 8)
            if max(dx, dy) <= 7 and dx + dy <= 10.5:
                g[y][x] = "f"
    ring(g, 8, 8, 4.0, 5.1, "k")
    disc(g, 8, 8, 4.0, "c")
    # rivets on the bezel
    put(g, [(7, 1), (8, 1), (7, 14), (8, 14), (1, 7), (1, 8), (14, 7), (14, 8)], "r")
    # core highlight + glint
    put(g, [(6, 5), (5, 6)], "h")
    put(g, [(6, 6)], "w")
    put(g, [(9, 10), (10, 9)], "d")
    fm = MATS[frame_mat]
    return icon(name, to_grid(g), {"f": frame_mat, "c": (core_mat, "sphere")},
                {"k": "%02x%02x%02x" % fm.t[0][:3], "r": rivet, "h": glow,
                 "w": "ffffff", "d": "%02x%02x%02x" % MATS[core_mat].t[1][:3]})


core("schleimkern", "steel", "slime", "9aa8c8", "c9fece")
core("netherite_schleimkern", "netherite", "lava", "737173", "fff08a")


# ------------------------------------------------------------------ compasses
def compass(frame, frames, rim_mat, face_mat, inner, tip, tip_dark, tail, hub, drip=None):
    g = blank()
    disc(g, 8, 8, 7.2, "r")
    disc(g, 8, 8, 5.4, "f")
    ring(g, 8, 8, 5.4, 6.1, "i")
    # cardinal ticks
    put(g, [(7, 3), (8, 3)], "t") if False else None
    th = 2 * math.pi * frame / frames
    sx, sy = math.sin(th), -math.cos(th)
    tail_pts, tip_pts = [], []
    for i in range(1, 9):
        t = i * 0.5
        tip_pts.append((math.floor(8 + sx * t), math.floor(8 + sy * t)))
        tail_pts.append((math.floor(8 - sx * t * 0.8), math.floor(8 - sy * t * 0.8)))
    put(g, tail_pts, "n")
    for k, p in enumerate(tip_pts):
        put(g, [p], "p" if k < 5 else "P")
    put(g, [(7, 7), (8, 7), (7, 8), (8, 8)], "o") if False else put(g, [(math.floor(8 - 0.001), math.floor(8 - 0.001))], "o")
    if drip:
        put(g, [(7, 15), (8, 15)], "s")
        put(g, [(7, 14), (8, 14)], "s")
    for y in range(16):
        for x in range(16):
            if g[y][x] == "f":
                d = math.hypot(x + 0.5 - 8, y + 0.5 - 8)
                if d > 4.3 and (x + 0.5 - 8) + (y + 0.5 - 8) < -1.5:
                    g[y][x] = "b"
    fm = MATS[face_mat]
    pal = {"i": inner, "p": tip, "P": tip_dark, "n": tail, "o": hub, "b": "%02x%02x%02x" % fm.t[1][:3]}
    if drip:
        pal["s"] = drip
    return render(to_grid(g), {"r": rim_mat, "f": (face_mat, "flat")}, pal)


for k in range(32):
    ICONS["slime_kompass_%02d" % k] = compass(k, 32, "gold", "slime", "8a5a06", "ff3c3c", "be1515", "e8e8e8", "2a2a2a",
                                              drip=None)
for k in range(16):
    ICONS["soul_compass/soul_compass_%02d" % k] = compass(k, 16, "dark", "crimson", "8a5a06", "6adce0", "2ea6b0", "c8c8c8",
                                                          "0c0a12")

# ------------------------------------------------------------------ king slime spawner: crowned slime cube
icon("king_slime_spawner", [
    "................",
    "...g..g..g..g...",
    "...gg.gg.gg.gg..",
    "...gggggggggg...",
    "...gRgggBgggg...",
    "..bbbbbbbbbbbb..",
    "..bbbbbbbbbbbb..",
    "..bbbbbbbbbbbb..",
    "..bbEEbbbbEEbb..",
    "..bbEEbbbbEEbb..",
    "..bbbbbbbbbbbb..",
    "..bbbbbbbMMbbb..",
    "..bbbbbbbbbbbb..",
    "..bbbbbbbbbbbb..",
    "................",
    "................",
], {"g": "gold", "b": "slime_blue"}, {"R": "e8283c", "B": "4a86ff", "E": "0d1838", "M": "0d1838"})

# ------------------------------------------------------------------ Schleimreaktor smithing template
icon("schleimreaktor_schmiedevorlage", [
    "................",
    "....pppppppppp..",
    "...pppppppppppp.",
    "...pppppppppppp.",
    "...ppppkkkkpppp.",
    "...pppkSSSSkppp.",
    "...ppkSHSSSSkpp.",
    "...ppkSSccSSkpp.",
    "...ppkSSccSSkpp.",
    "...ppkSSSSSSkpp.",
    "...pppkSSSSkppp.",
    "...ppppkkkkpppp.",
    "...pppppppppppp.",
    "....ppppppppppp.",
    ".....pppppppp...",
    "................",
], {"p": "reactor"}, {"k": "34532f", "S": "76be6d", "H": "c9fece", "c": "2f6e2a"})


def stroke(g, pts, rad, ch, only_empty=False):
    """pts: list of (x, y) floats; rad: list of radii (same length)."""
    for (px_, py_), r in zip(pts, rad):
        for y in range(16):
            for x in range(16):
                if math.hypot(x + 0.5 - px_, y + 0.5 - py_) <= r and (not only_empty or g[y][x] == "."):
                    g[y][x] = ch


def curve(p0, p1, p2, n=40):
    out = []
    for i in range(n + 1):
        t = i / n
        a = (1 - t) ** 2
        b = 2 * (1 - t) * t
        c = t * t
        out.append((a * p0[0] + b * p1[0] + c * p2[0], a * p0[1] + b * p1[1] + c * p2[1]))
    return out
