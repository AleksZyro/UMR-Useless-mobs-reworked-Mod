"""Textures for the UMR summons and variants, painted on the vanilla layouts (Minecraft-native).

The summons render with vanilla models (vex, wolf, rabbit, slime), so every texture keeps the vanilla
UV layout and the vanilla opacity mask. Root spirit, witch hound and witch decoy are hand-painted per
box face (no noise): each face knows which way is up, front, spine or belly, and is painted with a
small material ramp (3-6 tones), light from above, darker undersides and deliberate feature pixels.
Glowing parts go into a separate "_eyes" texture that the renderer draws full-bright (vanilla
EyesLayer, additive), like a spider's eyes.

- root_spirit(_charging): the Living Warden's root spirit on the vex model: living wood with lit bark
  ridges and dark grain, moss tufts on head and shoulders, leaf wings with a dark midrib and veins,
  amber-green eyes; charging opens glowing sap cracks along the grain.
- witch_hound: the witch's familiar on the (angry) wolf model: charcoal-violet fur with a dark saddle,
  long lit hair locks and a clean light belly and chest, violet sheen on the shoulders, violet eyes,
  a snarling lip line with small fangs, a studded leather collar round the neck and a potion-vial charm.
- witch_decoy: the witch's rabbit illusion: lilac fur with a soft gradient and tufts, lighter and more
  opaque rims (translucent body), violet eyes and a few sparkles.
- star_schleim: the Celestial Slime's star minion on the slime layout: night-blue gel with stars
  (luminance-rank recolour of the vanilla slime, unchanged).

Usage: python tools/visual_qa/build_summon_textures.py
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
REF = ROOT / "Modelle/References/vanilla_1.20.1"
OUT = ROOT / "src/main/resources/assets/usless_mobs/textures/entity"


def hexc(h: str, a: int = 255):
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a


def lum(c) -> float:
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


# ---------------------------------------------------------------- vanilla box-UV layout helpers
class Face:
    """One face of a vanilla box on the texture: i/j are local pixel coords (i to the right, j down).
    ``front`` (sides only) is 0 at the back edge and w-1 at the edge that touches the front face."""

    def __init__(self, box: str, name: str, i: int, j: int, w: int, h: int):
        self.box, self.name, self.i, self.j, self.w, self.h = box, name, i, j, w, h

    @property
    def front(self) -> int:  # distance from the back edge on a side face, toward the front face
        return self.i if self.name == "side_a" else self.w - 1 - self.i

    @property
    def edge(self) -> bool:
        return self.i in (0, self.w - 1) or self.j in (0, self.h - 1)


def layout(boxes: dict[str, tuple[int, int, int, int, int]]) -> dict[tuple[int, int], Face]:
    """Map every texel of the vanilla box nets (u, v, dx, dy, dz) to its Face. The side strip is
    side_a | front | side_b | back; side_a's right edge and side_b's left edge touch the front face,
    the top face's last row touches the front face."""
    lut: dict[tuple[int, int], Face] = {}
    for box, (u, v, dx, dy, dz) in boxes.items():
        rects = {"top": (u + dz, v, dx, dz), "bottom": (u + dz + dx, v, dx, dz),
                 "side_a": (u, v + dz, dz, dy), "front": (u + dz, v + dz, dx, dy),
                 "side_b": (u + dz + dx, v + dz, dz, dy), "back": (u + 2 * dz + dx, v + dz, dx, dy)}
        for name, (x0, y0, w, h) in rects.items():
            for j in range(h):
                for i in range(w):
                    lut.setdefault((x0 + i, y0 + j), Face(box, name, i, j, w, h))
    return lut


def paint(src: Image.Image, lut, painter, alpha=None, extra=()):
    """Paint every pixel that is opaque in the vanilla texture (plus ``extra`` coords) with
    painter(face, x, y) -> colour or (colour, glows). ``alpha(face, x, y, a)`` may change opacity."""
    out = Image.new("RGBA", src.size, (0, 0, 0, 0))
    glow = Image.new("RGBA", src.size, (0, 0, 0, 0))
    coords = {(x, y) for y in range(src.size[1]) for x in range(src.size[0]) if src.getpixel((x, y))[3]}
    coords |= set(extra)
    for (x, y) in sorted(coords):
        face = lut.get((x, y))
        res = painter(face, x, y)
        if res is None:
            continue
        col, glows = res if isinstance(res, tuple) and isinstance(res[1], bool) else (res, False)
        c = hexc(col) if isinstance(col, str) else col
        a = src.getpixel((x, y))[3] or 255
        if alpha:
            a = alpha(face, x, y, a)
        if glows:  # the eyes layer adds the full colour on top, so the base keeps a dim version
            glow.putpixel((x, y), (c[0], c[1], c[2], 255))
            c = tuple(int(v * GLOW_BASE) for v in c[:3])
        out.putpixel((x, y), (c[0], c[1], c[2], a))
    return out, glow


GLOW_BASE = 0.45  # base-texture brightness of glowing pixels (the additive eyes layer brings the rest)


def clamp(i: int, n: int) -> int:
    return max(0, min(n - 1, i))


# ---------------------------------------------------------------- root spirit (vex layout 32x32)
BARK = ["#21140b", "#3a2415", "#56371f", "#76502f", "#9a6d42"]  # deep, groove, mid, lit, ridge highlight
MOSS = ["#2b4514", "#3f651b", "#5a8a26", "#7fb23c"]
EYE = {"E": "#eefa78", "e": "#a6d63a"}  # amber-green glow: bright core, rim
SAP = ["#86d832", "#d2fa6e"]

VEX = layout({"head": (0, 0, 5, 5, 5), "body": (0, 10, 3, 4, 2), "skirt": (0, 16, 3, 5, 2),
              "rarm": (23, 0, 2, 4, 2), "larm": (23, 6, 2, 4, 2)})

# Leaf wing on the vex wing face (u 16..23, v 22..26). The wing hinges at u=23 (the box's front edge),
# so the stem sits on the right and the tip points to u=16. Light from above: upper half lighter.
LEAF_ROWS = ["..LLLL..",
             ".LGvGvGL",
             "Emmmmmms",
             ".edvdvde",
             "..eeee.."]
LEAF = {"L": "#a9dc62", "G": "#78b43c", "v": "#3c6c1e", "m": "#2a4c14", "s": "#6b4526",
        "d": "#4f8626", "e": "#3b6a1c", "E": "#a9dc62"}

# Head front 5x5 (x 5..9, y 5..9): moss fringe, deep eye sockets, a lit nose ridge, a knot mouth.
HEAD_FRONT = ["mMnMm",
              "KDLDK",
              "DKRKD",
              "eELEe",
              "BDKDB"]
FACE = {"M": MOSS[3], "m": MOSS[2], "n": MOSS[1], "K": BARK[0], "D": BARK[1], "B": BARK[2], "L": BARK[3],
        "R": BARK[4]}
HEAD_TOP = ["12321",  # row 0 = back edge, row 4 = front edge; moss mat, tufts lit in the middle
            "23332",
            "32323",
            "23332",
            "12221"]
# moss fringe hanging over the top rows of the head sides/back: per face, row 0 and row 1 masks
FRINGE = {"side_a": ("mMmnM", "n..n."), "side_b": ("MnmMm", ".n..n"), "back": ("mMnMm", ".n.n.")}

# Sap cracks for the charging variant, along the bark grain (x, y), the first pixel of each is the hot core.
CRACKS = [[(2, 6), (2, 7), (1, 8), (1, 9)], [(12, 7), (12, 6), (13, 8)], [(17, 7), (17, 6), (18, 8), (18, 9)],
          [(3, 13), (3, 12), (4, 14), (3, 15)], [(8, 13), (8, 12), (7, 14)], [(1, 13), (1, 14)],
          [(5, 13), (5, 14)], [(3, 20), (3, 19), (4, 21)], [(8, 20), (8, 19), (7, 21)],
          [(24, 4), (24, 3)], [(28, 4), (28, 3)], [(24, 10), (24, 9)], [(28, 10), (28, 9)]]


def bark(face: Face, phase: int = 0) -> str:
    """Vertical bark: ridge / mid / groove columns, the groove steps one column at mid-height (a living
    twist in the grain); lit top row, shadowed bottom row."""
    i, j, w, h = face.i, face.j, face.w, face.h
    shift = 1 if j >= h // 2 else 0
    col = (i + phase + shift) % 3  # 0 groove, 1 ridge, 2 mid
    tone = {0: 1, 1: 3, 2: 2}[col]
    if col == 1 and j == 0:
        tone = 4  # ridge catches the light
    if j == h - 1:
        tone -= 1
    if face.name in ("bottom",):
        tone = 1 if (i + j) % 2 else 0
    return BARK[clamp(tone, len(BARK))]


def root_spirit(charging: bool):
    src = Image.open(REF / "vex.png").convert("RGBA")
    crack_core = {pts[0] for pts in CRACKS}
    crack_px = {p for pts in CRACKS for p in pts}
    leaf_px = {(16 + c, 22 + r) for r, row in enumerate(LEAF_ROWS) for c, ch in enumerate(row) if ch != "."}

    def painter(face, x, y):
        if (x, y) in leaf_px or (16 <= x < 24 and 22 <= y < 27):
            ch = LEAF_ROWS[y - 22][x - 16]
            return None if ch == "." else LEAF[ch]
        if charging and (x, y) in crack_px:
            return (SAP[1] if (x, y) in crack_core else SAP[0]), True
        if face is None:
            return None
        if face.box == "head":
            if face.name == "front":
                ch = HEAD_FRONT[face.j][face.i]
                if ch in EYE:
                    return EYE[ch], True
                return FACE[ch]
            if face.name == "top":
                return MOSS[int(HEAD_TOP[face.j][face.i])]
            if face.name in FRINGE and face.j < 2:
                ch = FRINGE[face.name][face.j][face.i]
                if ch != ".":
                    return FACE[ch]
            if face.name == "bottom":
                return BARK[1] if (face.i + face.j) % 3 else BARK[0]
            return bark(face, phase=face.i // 5)
        if face.box in ("rarm", "larm"):
            # twig arms: moss on the shoulder (top face and the top row), dark knotted hands (bottom)
            if face.name == "top":
                return MOSS[2] if face.i == face.j else MOSS[3]
            if face.name == "bottom":
                return BARK[0] if face.i == face.j else BARK[1]
            if face.j == 0:
                return MOSS[2] if face.name in ("side_a", "side_b") else MOSS[1]
            if face.j == face.h - 1:
                return BARK[1] if face.i % 2 else BARK[3]  # knuckles: lit twig tips
            return bark(face, phase=1)
        if face.box == "body":
            if face.name == "top":
                return MOSS[1 + (face.i + face.j) % 2]  # moss collar under the head
            if face.j == 0 and face.name in ("side_a", "side_b"):
                return MOSS[2]  # shoulder tufts
            if face.name == "front":
                # chest: two roots crossing toward the middle, lit ridges, grooves between
                chest = ["LDR", "RKL", "BRD", "DKB"]
                return FACE[chest[face.j][face.i]]
            return bark(face, phase=2)
        if face.box == "skirt":
            # hanging root tendrils, darker toward their tips (translucent like the vex's tail)
            i, j = x, y - 18
            strand = i % 3
            tone = {0: 2, 1: 4, 2: 3}[strand] - (1 if j >= 3 else 0)  # lighter: it is see-through
            if j == 0 and strand == 1:
                tone = 4
            return BARK[clamp(tone, len(BARK))]
        return BARK[2]

    def alpha(face, x, y, a):
        return 255 if (16 <= x < 24 and 22 <= y < 27) else a

    return paint(src, VEX, painter, alpha=alpha, extra=leaf_px)


# ---------------------------------------------------------------- witch hound (wolf layout 64x32)
FUR = ["#17121d", "#211a29", "#2d2338", "#3b2f49", "#4c3e5c", "#615073", "#7a688c"]  # charcoal violet
SHEEN = ["#5d4380", "#7c5aa8"]
EYES_V = {"E": "#dcaaff", "e": "#9246ff"}
TOOTH = "#e9e2d6"
LIP = "#0d0a10"
NOSE = "#08070a"
LEATHER = ["#2a1810", "#4a2c1a", "#6b4426"]
BRASS = "#c9a24a"
VIAL = {"g": "#bfeee0", "l": "#62f07a", "L": "#c4ffb0", "c": "#9a6c42"}

WOLF = layout({"head": (0, 0, 6, 6, 4), "ear": (16, 14, 2, 2, 1), "snout": (0, 10, 3, 3, 4),
               "body": (18, 14, 6, 9, 6), "mane": (21, 0, 8, 6, 7), "leg": (0, 18, 2, 8, 2),
               "tail": (9, 18, 2, 8, 2)})

# Head front 6x6 (x 4..9, y 4..9): dark forehead, angry brows, violet eyes, lighter cheeks round the snout.
HOUND_FACE = ["133331",
              "002200",
              "eEssEe",
              "345543",
              "455554",
              "455554"]
# Snout side rows (y 14..16): side_a x0..3 (x3 at the front), front x4..6, side_b x7..10 (x7 at the front).
SNOUT_ROWS = ["45555N55554",  # muzzle fur, the nose leather only at the very tip
              "4LLLL4LLLL4",  # lip line round the muzzle (snarl), fur under the nose
              "4445T5T5444"]  # two small fangs showing under the lip


RUFF_BACK = ["1sS11Ss1",  # top of the shoulders behind the collar: dark saddle, sheen parting in a V
             "11sSSs11",
             "11111111",
             "11111111"]
RUFF_SIDE = ["sS23455",  # index 0 = top of the shoulders, 6 = throat; sheen locks on the shoulder
             "1sS3455",
             "12s3455",
             "1223455"]
# Ruff front face = the chest under the head (8x7, row 0 toward the back, row 6 the lower edge):
# light chest fur, darker toward the edges, a V of lighter fur down the middle.
CHEST = ["34455443",
         "34566543",
         "45666654",
         "45666654",
         "34566543",
         "34556543",
         "33455433"]
# Body side (6 wide spine -> belly, 9 long shoulder -> rump): a dark saddle over a clean light belly.
SIDE_BASE = [1, 1, 2, 3, 5, 5]
# long lit hair locks in the saddle, slanting back and down (row, col)
SIDE_LOCKS = {(1, 0), (2, 1), (3, 2), (4, 3), (4, 0), (5, 1), (6, 2), (7, 3), (7, 0), (8, 1)}


def fur_strokes(face: Face, spine_left: bool) -> int:
    d = face.i if spine_left else face.w - 1 - face.i  # 0 at the spine
    j = face.j  # 0 at the shoulder end
    tone = SIDE_BASE[d]
    if (j, d) in SIDE_LOCKS:
        tone += 1
    if d == 4 and j % 3 == 1:
        tone -= 1  # saddle hair tips hanging into the belly fur
    if j == 0 and d <= 2:
        tone += 1  # shoulder catches the light
    return tone


def witch_hound():
    src = Image.open(REF / "wolf_angry.png").convert("RGBA")

    def painter(face, x, y):
        if face is None:
            return None
        b, n, i, j = face.box, face.name, face.i, face.j
        if b == "head":
            if n == "front":
                ch = HOUND_FACE[j][i]
                if ch in EYES_V:
                    return EYES_V[ch], True
                if ch == "s":
                    return FUR[1]  # deep socket between the eyes (angry frown)
                return FUR[int(ch)]
            if n == "top":
                return FUR[1] if i in (2, 3) else FUR[2]  # dark crown stripe running into the saddle
            if n == "bottom":
                return FUR[4]
            if n == "back":
                return FUR[2] if j < 3 else FUR[3]
            f = face.front  # cheeks: fur strokes running back, lighter below
            tone = 2 + (1 if j >= 3 else 0) + (1 if j >= 4 and f >= 1 else 0)  # lighter cheeks below
            return FUR[tone]
        if b == "ear":
            if n == "front":
                return "#7a5592" if j == 1 else "#4b3360"  # violet inner ear
            return FUR[1] if n != "top" else FUR[3]
        if b == "snout":
            if n == "top":
                if j == 3:
                    return NOSE if i == 1 else FUR[4]  # nose leather at the tip
                return FUR[5] if j < 2 else FUR[4]  # clean muzzle bridge
            if n == "bottom":
                return FUR[5] if i == 1 else FUR[4]
            if n in ("side_a", "front", "side_b"):
                ch = SNOUT_ROWS[y - 14][x]
                return {"T": TOOTH, "N": NOSE, "L": LIP}.get(ch) or FUR[int(ch)]
            return FUR[3]
        if b == "mane":
            # the ruff, rotated like the body: front = throat, back = top of the shoulders,
            # top = chest facing forward, bottom = facing the body
            if n == "top":
                # row 6 is the lower edge (the box's front edge points down after the body rotation)
                if (x, y) == (32, 4):
                    return BRASS  # the charm's ring
                if (x, y) == (32, 5):
                    return VIAL["c"]  # cork
                if (x, y) == (32, 6):
                    return VIAL["L"], True  # glowing potion, in front of the collar rim
                if (x, y) in ((31, 6), (33, 6)):
                    return VIAL["g"]
                return FUR[int(CHEST[j][i])]
            if n == "front":  # throat
                if (x, y) == (32, 7):
                    return VIAL["l"], True
                if (x, y) in ((31, 7), (33, 7), (32, 8)):
                    return VIAL["g"]  # glass
                return FUR[5] if i in (0, 7) or j == face.h - 1 else FUR[6]
            if n == "bottom":
                return FUR[3]
            if j == 0:
                if i % 3 == 1:
                    return BRASS  # collar studs
                return LEATHER[2] if n == "back" else LEATHER[1]
            if j == 1:
                return FUR[0]  # the collar's shadow on the fur
            if n == "back":  # top of the shoulders: hair parts at the spine, violet sheen streaks
                ch = RUFF_BACK[j - 2][i]
            else:
                ch = RUFF_SIDE[j - 2][face.front]  # front index 0 = top of the shoulders
            return {"S": SHEEN[1], "s": SHEEN[0]}.get(ch) or FUR[int(ch)]
        if b == "body":
            if n == "front":  # belly: clean light fur, a touch darker at the edges
                return FUR[5] if i in (0, 5) else FUR[6]
            if n == "back":  # the saddle along the spine
                if j < 2 and i in (1, 4):
                    return SHEEN[0]
                return FUR[2] if i in (0, 5) else FUR[1]
            if n == "bottom":  # rump
                return FUR[2] if i in (0, 5) else FUR[1]
            if n == "top":
                return FUR[3]
            # side_a: x 18..23, side_b: x 30..35, the spine is the edge away from the belly (front face)
            tone = fur_strokes(face, spine_left=(n == "side_a"))
            return FUR[clamp(tone, len(FUR))]
        if b == "leg":
            if n == "top":
                return FUR[2]
            if n == "bottom":
                return "#0a080c"
            if j == face.h - 1:
                if n == "front":
                    return "#cfc6ba" if i == 0 else FUR[1]  # claw
                return FUR[1]
            tone = 3 if n == "front" else 2
            if j == face.h - 2:
                tone += 1  # paw top catches light
            elif j == 0:
                tone -= 1  # shadow under the body
            elif n in ("side_a", "side_b") and j in (2, 5) and face.front == 1:
                tone += 1  # a combed stroke down the leg
            return FUR[tone]
        if b == "tail":
            if j >= face.h - 2 and n not in ("top", "bottom"):
                return SHEEN[1] if j == face.h - 1 else SHEEN[0]  # violet tip
            if n == "top":
                return FUR[2]
            if n == "bottom":
                return SHEEN[1]
            tone = 2 if n == "back" else (4 if n == "front" else 3)
            if j % 3 == 2:
                tone -= 1
            return FUR[tone]
        return FUR[3]

    return paint(src, WOLF, painter)


# ---------------------------------------------------------------- witch decoy (rabbit layout 64x32)
LILAC = ["#4e357a", "#6a4c9c", "#8a6cbe", "#a98cda", "#c8b0ee", "#e8dcff"]
SPARK = "#fff6ff"
RABBIT = layout({"body": (0, 0, 6, 5, 10), "head": (32, 0, 5, 4, 5), "nose": (32, 9, 1, 1, 1),
                 "rear": (52, 0, 2, 5, 1), "lear": (58, 0, 2, 5, 1), "tail": (52, 6, 3, 3, 2),
                 "rfoot": (8, 24, 2, 1, 7), "lfoot": (26, 24, 2, 1, 7), "rhaunch": (16, 15, 2, 4, 5),
                 "lhaunch": (30, 15, 2, 4, 5), "rleg": (0, 15, 2, 7, 2), "lleg": (8, 15, 2, 7, 2)})
SPARKLES = {(12, 3), (19, 12), (55, 3), (35, 22), (4, 12)}
# fur tufts: small lighter 2-px clusters (x, y) placed along the back, cheeks and haunches
TUFTS = {(11, 2), (12, 2), (13, 6), (14, 6), (11, 8), (5, 11), (6, 12), (22, 11), (21, 12), (38, 1), (39, 1),
         (33, 6), (45, 6), (18, 21), (19, 22), (32, 21), (33, 22)}


def decoy_tone(face: Face) -> int:
    """Soft lilac gradient: light from above, darker undersides, lighter toward the front of the body."""
    n, j, h = face.name, face.j, face.h
    if n == "top":
        return 4
    if n == "bottom":
        return 1
    tone = 3 if j < h / 2 else 2
    if j == 0:
        tone = 4
    if j == h - 1:
        tone -= 1
    return tone


def witch_decoy():
    src = Image.open(REF / "white.png").convert("RGBA")

    def painter(face, x, y):
        if face is None:
            return None
        if (x, y) in ((38, 5), (40, 5)):
            return "#d49cff", True  # upper eye, lighter
        if (x, y) in ((38, 6), (40, 6)):
            return "#9a3cff", True
        if (x, y) in SPARKLES:
            return SPARK, True
        b, n = face.box, face.name
        if b == "nose":
            return "#e6a6e6"
        if b in ("rear", "lear") and n == "front":
            return "#e4b8f0" if face.j < 4 else "#c896e4"  # pale inner ear
        if b == "tail":
            return LILAC[5] if n != "bottom" else LILAC[4]  # fluffy pale tail
        n = face.name
        tone = decoy_tone(face)
        if b == "head" and n == "front" and face.j >= 2:
            tone = 4  # pale muzzle
        if b in ("rfoot", "lfoot") and n == "top" and face.j == face.h - 1:
            tone = 5  # toes
        if (x, y) in TUFTS:
            tone += 1
        if n in ("side_a", "side_b") and face.j == face.h - 1 and face.w > 2 and face.i % 2 == 0:
            tone += 1  # soft fringe tufts along the lower edge
        return LILAC[clamp(tone, len(LILAC))]

    def alpha(face, x, y, a):
        if (x, y) in ((38, 5), (40, 5), (38, 6), (40, 6)) or (x, y) in SPARKLES:
            return 255
        return 215 if face is not None and face.edge else 150  # lighter, denser rims; see-through centre

    def rim(face, x, y):
        res = painter(face, x, y)
        if isinstance(res, str) and face is not None and face.edge and face.w > 2 and face.h > 2:
            k = LILAC.index(res) if res in LILAC else None
            if k is not None:
                return LILAC[clamp(k + 1, len(LILAC))]
        return res

    return paint(src, RABBIT, rim, alpha=alpha)


# ---------------------------------------------------------------- star slime (slime layout 64x32)
def recolor(src: Image.Image, region, ramps: dict, alpha=None, special=None):
    """Map every opaque pixel onto ramps[region(x, y, colour)] by its luminance rank in that region.
    ``special(x, y, colour)`` may return (colour, glows) to override a pixel (eyes, cracks)."""
    w, h = src.size
    groups: dict[str, list[float]] = {}
    for y in range(h):
        for x in range(w):
            c = src.getpixel((x, y))
            if c[3]:
                groups.setdefault(region(x, y, c), []).append(lum(c))
    for g in groups.values():
        g.sort()
    out = Image.new("RGBA", src.size, (0, 0, 0, 0))
    glow = Image.new("RGBA", src.size, (0, 0, 0, 0))
    for y in range(h):
        for x in range(w):
            c = src.getpixel((x, y))
            if not c[3]:
                continue
            if special:
                hit = special(x, y, c)
                if hit:
                    col, glows = hit
                    out.putpixel((x, y), col)
                    if glows:
                        glow.putpixel((x, y), col)
                    continue
            reg = region(x, y, c)
            vals = groups[reg]
            rank = sum(1 for v in vals if v < lum(c)) / max(1, len(vals))
            ramp = ramps[reg]
            col = hexc(ramp[min(len(ramp) - 1, int(rank * len(ramp)))], alpha if alpha else c[3])
            out.putpixel((x, y), col)
    return out, glow


def star_schleim():
    src = Image.open(REF / "slime.png").convert("RGBA")

    def region(x, y, c):
        if x >= 32 and y < 10:
            return "face"
        return "core" if y >= 16 else "outer"

    def special(x, y, c):
        if region(x, y, c) == "face":
            return hexc("#fff3a8"), True  # bright starlit eyes and mouth
        if region(x, y, c) == "outer" and (x * 73856093 ^ y * 19349663) % 1000 < 60:
            return hexc("#fffbe0", c[3]), False  # stars in the gel
        return None

    return recolor(src, region, {"outer": ["#0b1640", "#13245e", "#1f3a8a", "#3156b8", "#5a80e0"],
                                 "core": ["#0a0f2a", "#141f52", "#24357c", "#3d5ab0", "#8fb0ff"],
                                 "face": ["#fff3a8"]}, special=special)


def main() -> int:
    for name, (tex, glow) in {"root_spirit": root_spirit(False), "root_spirit_charging": root_spirit(True),
                              "witch_hound": witch_hound(), "witch_decoy": witch_decoy(),
                              "star_schleim": star_schleim()}.items():
        tex.save(OUT / f"{name}.png")
        if glow.getbbox():
            glow.save(OUT / f"{name}_eyes.png")
        print(f"UMR_SUMMON_TEXTURE {name} glow={'yes' if glow.getbbox() else 'no'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
