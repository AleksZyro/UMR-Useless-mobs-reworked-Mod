"""Paint the Webbed Cave Spider texture and glowmask (anatomical rework 28.11.2026).

Vanilla texel density (1 texel per model pixel, per-face UVs), the eye plate at 2 texels per pixel.
Every texel is coloured from where it sits on the model (see surface.py), painted by rules and
never by random noise:

* colours after the vanilla cave spider: near-black teal carapace and legs, a slightly bluer
  abdomen; 4-6 tones per material, light from above (lit top rows, darker sides, dark undersides),
  darker edges where parts meet (pedicel, coxae, spinnerets);
* carapace: lit rim, the raised cephalic region lighter, a dark fovea behind it with radial grooves
  running out towards the leg sockets;
* eye plate: eight eyes in two rows - two big anterior median eyes (3x3 texels, cyan-blue with a
  white glint and a deep-blue lower row), the anterior laterals low on the outer corners, the
  posterior row of four small eyes above; all in the glowmask; dark clypeus above the chelicerae;
* chelicerae: dark, glossy, with short vertical hair strokes; ivory fangs with dark tips;
* abdomen: a dark lanceolate heart mark at the front, then silk-white/teal chevrons along the
  midline whose arms continue down the flanks as oblique stripes; short hair strokes on an
  ordered lattice; pale book-lung patches underneath, darker ring round the spinnerets;
* legs: coxa, femur, patella/tibia and metatarsus/tarsus each with a pale band at the distal joint,
  a few spines as single lighter texels on top, dark claw tips.

Usage: python tools/blockbench/web_cave_spider_texture.py   (= build_mob.py web_cave_spider)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from surface import hexc, texels  # noqa: E402

# ------------------------------------------------------------------ palette (dark -> light)
CARA = ["#050d0b", "#0b1a17", "#11292a", "#183b39", "#22524d", "#33706a"]
ABD = ["#040a0a", "#0a1717", "#0f2427", "#163537", "#1f4a4b", "#2d6563"]
SILK = ["#5f8f8c", "#a9cfca", "#e6f6f2"]
LEG = ["#050c0b", "#0c1c19", "#132c2a", "#1c403c", "#2b5c56"]
BAND = ["#4f7d77", "#86b2ab"]
HAIR = "#3f7a72"
FANG = ["#2a2117", "#8f7f61", "#d6c8a6"]
EYE = {"deep": "#14608a", "main": "#3fd0f2", "glint": "#effcff", "small": "#0f4a5f", "small_hi": "#6fdcff"}


def c(h: str):
    return hexc(h)


def _tone(ramp: list[str], i: int):
    return c(ramp[max(0, min(len(ramp) - 1, i))])


def _ext(cube: dict) -> tuple[tuple[float, float, float], tuple[float, float, float]]:
    (x0, y0, z0), (sx, sy, sz) = cube["origin"], cube["size"]
    return (x0, y0, z0), (x0 + sx, y0 + sy, z0 + sz)


def _cell(v: float) -> int:
    return math.floor(v + 1e-4)


# ------------------------------------------------------------------ cephalothorax
_FOVEA = (0.0, 0.5)                                   # (x, z) on the carapace top
_GROOVES = [math.atan2(z - _FOVEA[1], 4.0) for z in (-3.0, -1.0, 1.0, 3.0)]


def _carapace_top(x: float, z: float, lo, hi) -> tuple:
    ax = abs(x)
    rim = ax > hi[0] - 1 or z > hi[2] - 1 or z < lo[2] + 1
    dx, dz = ax, z - _FOVEA[1]
    if abs(dx) < 1 and abs(dz) < 0.6:
        return c(CARA[0])                              # fovea pit
    a = math.atan2(dz, dx)
    if math.hypot(dx, dz) > 1 and any(abs(a - g) < 0.17 for g in _GROOVES) and not rim:
        return c(CARA[1])                              # radial groove
    if ax < 1 and z > 1.5 and z < 3.5:
        return c(CARA[2])                              # thoracic midline
    return c(CARA[4] if rim and z < hi[2] - 1 else CARA[3])


def _side_tone(ramp: list[str], y: float, lo, hi, top: int, bottom: int):
    """Vertical light ramp on a side face: lit top row, darker towards the bottom row."""
    rows = max(1, round(hi[1] - lo[1]))
    r = min(rows - 1, _cell(hi[1] - y))
    if r == 0:
        return _tone(ramp, top)
    if r == rows - 1:
        return _tone(ramp, bottom)
    return _tone(ramp, top - 1 if r < rows / 2 else top - 2)


def body(name: str, p, n, cube):
    lo, hi = _ext(cube)
    x, y, z = p
    if hi[2] - lo[2] <= 1.01 and lo[2] >= 4:          # pedicel: shaded waist
        return c(CARA[1] if n[1] >= 0 else CARA[0])
    if n == (0, 1, 0):
        return _carapace_top(x, z, lo, hi)
    if n == (0, -1, 0):                                # sternum: lighter shield, dark border
        inner = abs(x) < 2.5 and -2.5 < z < 3
        return c(CARA[2] if inner else CARA[1])
    if n[0] != 0 and abs(z - round(z)) < 0.6 and _cell(z) in (-4, -2, 0, 2) and y < 6.5:
        return c(CARA[1])                              # shadow at the coxa sockets
    return _side_tone(CARA, y, lo, hi, 4, 1)


# eye layout on the 12x8 plate (density 2): (row, |col from centre|) -> kind
def _eye_kind(row: int, k: int) -> str | None:
    if 1 <= row <= 2 and k in (1, 2):
        return "pme"
    if 1 <= row <= 2 and k in (4, 5):
        return "ple"
    if 3 <= row <= 5 and k in (1, 2, 3):
        return "ame"
    if 6 <= row <= 7 and k in (4, 5):
        return "ale"
    return None


def head(name: str, p, n, cube):
    lo, hi = _ext(cube)
    x, y, z = p
    plate = hi[2] - lo[2] <= 1.01
    if plate and n == (0, 0, -1):
        col = _cell((x - lo[0]) * 2)                  # 0..11, left = x min
        row = _cell((hi[1] - y) * 2)                  # 0..7, top first
        k = col - 6 if col >= 6 else 5 - col          # 0 = next to the midline
        kind = _eye_kind(row, k)
        right_eye = col >= 6                          # glint on the upper left as seen
        if kind == "ame":
            r0, k_left = 3, (1 if right_eye else 3)
            if row == r0 and k == k_left:
                return c(EYE["glint"]), True
            if row == 5:
                return c(EYE["deep"]), True
            return c(EYE["main"]), True
        if kind:
            top = 6 if kind == "ale" else 1
            k_left = (4 if kind in ("ple", "ale") else 1) if right_eye else (5 if kind in ("ple", "ale") else 2)
            if row == top and k == k_left:
                return c(EYE["small_hi"]), True
            return c(EYE["small"]), True
        if row == 0:
            return c(CARA[4])                          # lit brow rim
        if row >= 6:
            return c(CARA[1] if row == 6 else CARA[0])  # clypeus above the chelicerae
        return c(CARA[1] if k == 0 or row == 1 else CARA[2])  # dark surround of the eyes
    if n == (0, 1, 0):                                 # raised cephalic region: lit, pale midline
        if abs(x) < 1 and z > lo[2] + 1:
            return c(CARA[4])
        return c(CARA[4] if z < lo[2] + 1 or abs(x) > hi[0] - 1 else CARA[3])
    if n == (0, -1, 0):
        return c(CARA[0])
    return _side_tone(CARA, y, lo, hi, 4, 2)


def chelicera(name: str, p, n, cube):
    lo, hi = _ext(cube)
    x, y, z = p
    if hi[1] - lo[1] <= 1.01:                          # the fang under the chelicera tip
        if n == (0, -1, 0):
            return c(FANG[0])
        return c(FANG[2] if n[2] < 0 or n[1] > 0 else FANG[1])
    if n == (0, 1, 0):
        return c(CARA[3])
    row = _cell(hi[1] - y)
    if n == (0, 0, -1):                                # front: glossy, two short hair strokes
        col = _cell(abs(x) - 0.5)
        if row == 0:
            return c(CARA[3])
        if col == 1 and row == 1:
            return c(HAIR)
        if row == 2:
            return c(CARA[2] if col == 0 else CARA[1])  # fang groove
        return c(CARA[2])
    if n == (0, -1, 0):
        return c(CARA[0])
    return c(CARA[2] if row == 0 else CARA[1])


def palp(name: str, p, n, cube):
    lo, hi = _ext(cube)
    x, y, z = p
    if hi[1] - lo[1] > 1.01:                           # bent-down tip segment: pale joint, dark end
        row = _cell(hi[1] - y)
        if n == (0, -1, 0):
            return c(LEG[0])
        return c(BAND[0] if row == 0 else LEG[2])
    if n == (0, 1, 0):
        return c(LEG[4] if z > lo[2] + 1 else LEG[3])
    if n == (0, -1, 0):
        return c(LEG[1])
    return c(LEG[3] if z > hi[2] - 1 else LEG[2])


# ------------------------------------------------------------------ abdomen
# Dorsal pattern seen from above, half map from the flank edge (ax 4) to the midline (ax 0),
# one row per pixel from the pedicel (z 5) to the rear (z 14): a dark lanceolate heart mark in
# front, then three silk chevrons pointing forward, each with a dark shadow edge behind it.
#   . base   l hair stroke   d dark   D darkest   m silk-teal outline   s silk   S silk white
_DORSAL = {
    5: "..ddd",
    6: "...dD",
    7: "..ldD",
    8: "....S",
    9: ".l.s.",
    10: "..s..",
    11: ".s..S",
    12: "s..s.",
    13: "l.s..",
    14: ".s...",
}
_CHEVRONS = (8, 11)        # z row of each chevron apex on the midline


def _chevron(z: float, a: int) -> tuple[bool, bool]:
    """(silk texel, shadow texel) of the chevron arms; ``a`` = steps out from the midline."""
    row = _cell(z)
    for zk in _CHEVRONS:
        if row == zk + a - 1:
            return True, False
        if row == zk + a:
            return False, True
    return False, False


def _hair(row: int, col: int) -> bool:
    """Short 2-texel strokes along the body axis on every third column (ordered, not noise)."""
    return col % 3 == 0 and (row - col // 3) % 4 in (0, 1)


def abdomen(name: str, p, n, cube):
    lo, hi = _ext(cube)
    x, y, z = p
    ax = abs(x)
    rear = lo[2] >= 15 - 1e-3
    if n == (0, 1, 0):
        a = min(4, _cell(ax))
        key = _DORSAL.get(_cell(z), ".....")[4 - a]
        base = ABD[4] if y > 11.5 else ABD[3]
        return c({".": base, "l": ABD[5], "d": ABD[1], "D": ABD[0], "m": SILK[0],
                  "s": SILK[1], "S": SILK[2]}[key])
    if n == (0, -1, 0):
        if 5.5 < z < 8 and 1 < ax < 3:
            return c(ABD[3])                           # book-lung patches
        return c(ABD[1] if ax < 3 else ABD[0])
    if n[0] != 0:                                      # flanks: oblique stripes continue the chevrons
        silk, shadow = _chevron(z, 5 + _cell(hi[1] - y))
        rows = _cell(hi[1] - y)
        if silk and rows < 4 and not rear:
            return c(SILK[0] if rows else SILK[1])
        if _hair(_cell(z), rows + 1) and rows < 3:
            return c(ABD[4])
        return _side_tone(ABD, y, lo, hi, 3, 1)
    if n == (0, 0, 1):                                 # rear: dark ring round the spinnerets
        if rear and ax < 1.5 and y < 7:
            return c(ABD[0])
        return _side_tone(ABD, y, lo, hi, 4, 1)
    return c(ABD[1] if y < 7.5 else ABD[2])            # front face by the pedicel: in shadow


def spinnerets(name: str, p, n, cube):
    if n == (0, 0, 1):
        return c(SILK[1])                              # silk at the spigots
    return c(CARA[1] if n[1] <= 0 else CARA[2])


def web_strand(name: str, p, n, cube):
    lo, hi = _ext(cube)
    row = _cell(hi[1] - p[1])
    return hexc(SILK[1] if row % 2 == 0 else SILK[0], 190 - row * 35)


# ------------------------------------------------------------------ legs
def leg(name: str, p, n, cube):
    lo, hi = _ext(cube)
    x, y, z = p
    ax = abs(x)
    a0, a1 = sorted((abs(lo[0]), abs(hi[0])))
    pos = ax - a0                                      # 0 at the proximal end of the cube
    length = a1 - a0
    thin = hi[1] - lo[1] <= 1.01
    tip = name.endswith("_tip")
    if tip:
        if pos > length - 1:
            return c(LEG[0])                           # claw tuft
        if pos < 1:
            return c(BAND[1] if n[1] >= 0 else BAND[0])  # metatarsus joint band
        if n == (0, 1, 0):
            return c(HAIR if _cell(pos) % 3 == 2 else LEG[3])
        return c(LEG[1] if n == (0, -1, 0) else LEG[2])
    lower = name.endswith("_lower")
    coxa = not lower and length <= 2.01 and a0 < 4
    distal = pos > length - 1
    if coxa:
        if n == (0, 1, 0):
            return c(CARA[3])
        return c(CARA[2] if n[1] >= 0 else CARA[1])
    if lower and pos < 1:
        return c(LEG[1] if n[1] <= 0 else LEG[2])      # patella: dark knuckle under the band
    if distal and not thin:
        return c(BAND[1] if n[1] > 0 else BAND[0])      # pale ring at the knee / ankle
    if n == (0, 1, 0):
        spine = _cell(pos) % 3 == 1 and (_cell(z * 2) % 2 == (0 if lower else 1))
        return c(HAIR if spine else LEG[3])
    if n == (0, -1, 0):
        return c(LEG[0])
    row = _cell(hi[1] - y)
    return c(LEG[2] if row == 0 else LEG[1])


# ------------------------------------------------------------------ material list
def surface(fn):
    """Toolkit material that calls ``fn(bone, point, normal, cube)`` per texel."""
    def material(p, cube, name):
        for tx, ty, point, normal in texels(cube):
            out = fn(name, point, normal, cube)
            colour, glow = out if isinstance(out[0], tuple) else (out, False)
            p.img.putpixel((tx, ty), colour)
            if glow:
                p.glow.putpixel((tx, ty), colour)
    return material


MATERIALS = [
    ("body", surface(body)),
    ("head", surface(head)),
    ("fang_", surface(chelicera)),
    ("palp_", surface(palp)),
    ("abdomen", surface(abdomen)),
    ("spinnerets", surface(spinnerets)),
    ("web_strand", surface(web_strand)),
    ("leg_", surface(leg)),
]


def main() -> int:
    import build_mob
    return 0 if build_mob.build("web_cave_spider", install=False) else 1


if __name__ == "__main__":
    sys.exit(main())
