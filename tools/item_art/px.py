"""Tiny 16x16 pixel-art engine: ASCII grids with auto-shaded materials (vanilla-style
outline + light from the top-left) and explicit palette pixels."""
from __future__ import annotations

import math
from PIL import Image

T = None  # transparent


def hx(h: str):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


class Mat:
    """outline, dark, mid, light, hi"""

    def __init__(self, outline, dark, mid, light, hi=None, rim=True):
        self.t = [hx(outline), hx(dark), hx(mid), hx(light), hx(hi or light)]
        self.rim = rim


MATS = {
    "slime": Mat("34532f", "57914f", "76be6d", "8cd782", "c9fece"),
    "slime_blue": Mat("17285c", "2a55a6", "3f82d6", "74b4f2", "d2f0ff"),
    "slime_gold": Mat("8a5a06", "c2810e", "e9b115", "fdf55f", "fff7a8"),
    "gold": Mat("8a5a06", "c2810e", "e9b115", "fdf55f", "fff7a8"),
    "void": Mat("1c0a2c", "45206a", "7034a0", "a35ad6", "e6b8ff"),
    "netherite": Mat("1d1719", "31292a", "4d494d", "5a575a", "737173"),
    "steel": Mat("1a2236", "2f3a56", "475676", "65769a", "9aa8c8"),
    "bone": Mat("6b6d5a", "b8b292", "e0dcc4", "f6f4e4", "fffffd"),
    "ice": Mat("2f5f8f", "5e93c8", "93c4ee", "c6e8ff", "ffffff"),
    "coral": Mat("5a1430", "a83a5a", "dd5f7f", "f59ab0", "ffd8e2"),
    "teal": Mat("0e3e44", "1b7478", "2fa6a0", "6fd8c8", "c8fff2"),
    "ink": Mat("15172b", "2a2a46", "3c3c5c", "565674", "8a8aa8"),
    "glow": Mat("125050", "157374", "32a1a1", "4bdeba", "80ffc0"),
    "leaf": Mat("17320e", "2f5e1a", "4b8a28", "74b83e", "b8ec7a"),
    "bark": Mat("2a1a0c", "4a3016", "6b4824", "8c6638", "a88450"),
    "flesh": Mat("3a1410", "7a2e22", "a84a36", "cf7258", "f0a888"),
    "cel": Mat("163a64", "2f6fae", "58a8e6", "9adcff", "ffffff"),
    "cel_white": Mat("6a7c96", "a8b8cc", "d4e0ea", "eef6fb", "ffffff"),
    "red": Mat("3a0610", "780e20", "b41e2c", "e44646", "ff9c8c"),
    "soul": Mat("0e3c44", "1a6e78", "2ea6b0", "6adce0", "d0ffff"),
    "amethyst": Mat("3e2a6a", "6f4fab", "8d6acc", "b38ef3", "fecbe6"),
    "chitin": Mat("120a18", "241631", "36224a", "4e3466", "6e4e88"),
    "magenta": Mat("3c0846", "7a1488", "b62cc4", "e46cf0", "ffd0ff"),
    "silver": Mat("3a3c48", "6c7080", "a0a6b6", "cfd4e0", "ffffff"),
    "stone": Mat("3c3c3c", "5c5c5c", "747474", "8c8c8c", "a6a6a6"),
    "paper": Mat("5b5b5b", "999999", "b7b7b7", "d6d6d6", "f0f0f0"),
    "leather": Mat("2e1a08", "4a2c10", "65401a", "7e5428", "9a6c38"),
    "dark": Mat("0c0a12", "1c1826", "2a2436", "3a3448", "56506a"),
    "brass": Mat("4a2e08", "8a5a12", "b8862a", "dcb050", "f4dc8c"),
    "lava": Mat("5a1206", "b8300c", "e8661a", "fca83a", "fff08a"),
    "wing": Mat("1e1218", "3a2430", "56384a", "6e4c60", "8c6a7c"),
    "pink": Mat("6a2448", "b0507c", "e07ca6", "f8b0cc", "ffe0ee"),
    "web": Mat("2a3424", "4a5a3a", "6e8452", "98b070", "d0e4a8"),
    "glass": Mat("4a5a6e", "8badd0", "b3cfec", "d4e5f7", "ffffff"),
    "wood": Mat("281e0b", "4a3814", "6e5420", "896727", "a88a48"),
    "crimson": Mat("1a0208", "3a0612", "5c0c1c", "7a1426", "a02234"),
    "reactor": Mat("0f2412", "21402a", "2f5a38", "3f7448", "5a9462"),
    "squid": Mat("0f2634", "1e4a5c", "2e6c7e", "4a92a2", "8cc8d0"),
    "emerald": Mat("005300", "009529", "17dd62", "82f6ad", "dbffeb"),
    "darkcr": Mat("0c0a12", "281e38", "3c2e54", "5a467c", "8c74b8"),
    "leafroot": Mat("3a2410", "2f5e1a", "4b8a28", "74b83e", "b8ec7a"),
    "white": Mat("8a8a8a", "c6c6c6", "e0e0e0", "f4f4f4", "ffffff"),
}


def render(grid: list[str], mats: dict[str, str], pal: dict[str, str], shade="diag") -> Image.Image:
    """grid chars: '.' transparent; a key of `mats` -> auto-shaded material;
    a key of `pal` -> explicit colour (counts as solid for outlines)."""
    assert len(grid) == 16, len(grid)
    for r in grid:
        assert len(r) == 16, (r, len(r))
    solid = [[grid[y][x] != "." for x in range(16)] for y in range(16)]
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    # per-material centroid / extent for diagonal shading
    stats = {}
    for ch in mats:
        pts = [(x, y) for y in range(16) for x in range(16) if grid[y][x] == ch]
        if pts:
            cx = sum(p[0] for p in pts) / len(pts)
            cy = sum(p[1] for p in pts) / len(pts)
            ext = max(1.0, max(abs((p[0] - cx) + (p[1] - cy)) for p in pts))
            stats[ch] = (cx, cy, ext)

    def is_solid(x, y):
        return 0 <= x < 16 and 0 <= y < 16 and solid[y][x]

    for y in range(16):
        for x in range(16):
            ch = grid[y][x]
            if ch == ".":
                continue
            if ch in pal:
                img.putpixel((x, y), hx(pal[ch]))
                continue
            spec = mats[ch]
            mode = "diag"
            if isinstance(spec, tuple):
                spec, mode = spec
            mat = MATS[spec]
            edge = any(not is_solid(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if edge and mat.rim:
                img.putpixel((x, y), mat.t[0])
                continue
            cx, cy, ext = stats[ch]
            if mode == "flat":
                img.putpixel((x, y), mat.t[2])
                continue
            if mode == "sphere":
                rad = ext / 1.2
                nx, ny = (x - cx) / rad, (y - cy) / rad
                rr = min(1.0, nx * nx + ny * ny)
                v = 0.6 * (-(nx + ny) / 1.41) + 0.55 * math.sqrt(1 - rr)
                t = 3 if v > 0.62 else 2 if v > 0.2 else 1
                img.putpixel((x, y), mat.t[t])
                continue
            s = ((x - cx) + (y - cy)) / ext
            # rim light/shadow next to the outline
            br = (not is_solid(x + 1, y + 1)) or (not is_solid(x + 2, y)) or (not is_solid(x, y + 2))
            tl = (not is_solid(x - 1, y - 1)) or (not is_solid(x - 2, y)) or (not is_solid(x, y - 2))
            if s < -0.45:
                t = 3
            elif s > 0.4:
                t = 1
            else:
                t = 2
            if br and not tl:
                t = min(t, 1) if t <= 2 else 2
            elif tl and not br and t == 2:
                t = 3
            img.putpixel((x, y), mat.t[t])
    return img


def sphere(cx, cy, r, mat: Mat, img=None, outline=True, light=(-0.6, -0.75)):
    img = img or Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    lx, ly = light
    for y in range(16):
        for x in range(16):
            dx, dy = x + 0.5 - cx, y + 0.5 - cy
            d = math.hypot(dx, dy)
            if d > r:
                continue
            if outline and d > r - 1.0:
                img.putpixel((x, y), mat.t[0])
                continue
            nz = math.sqrt(max(0.0, 1 - (d / r) ** 2))
            dot = (-(dx / r) * lx + -(dy / r) * ly) * -1
            v = 0.55 * (dx / r * lx + dy / r * ly) + 0.45 * nz
            t = 1 if v < 0.25 else 2 if v < 0.55 else 3
            img.putpixel((x, y), mat.t[t])
    return img


def line_px(x0, y0, x1, y1):
    pts = []
    n = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
    for i in range(n + 1):
        t = i / n
        p = (round(x0 + (x1 - x0) * t - 0.5), round(y0 + (y1 - y0) * t - 0.5))
        if p not in pts:
            pts.append(p)
    return pts


def stats(img: Image.Image):
    cols = {p for p in img.getdata() if p[3] > 0}
    semi = sum(1 for p in img.getdata() if 0 < p[3] < 255)
    return len(cols), semi
