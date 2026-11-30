"""Hand-authored 16x16 pixel art for the UMR set tools (Balance, Celestial, Living, Voidbound), the True Living
Axe and the Glowbait Fishing Rod.

Every head is drawn by hand, row by row: ``R((x, "pixels"), ...)`` places a run of palette letters starting at
column x ('.' inside a run keeps what is below). The handle is the vanilla 1.20 tool staircase (row y covers
x = 15-y .. 17-y, bottom cap at row 14), stamped first, then the head is drawn over it. Pickaxe heads are drawn as
one arm + hub and mirrored across the handle axis (pixel (x, y) -> (15-y, 15-x)) with a lit -> shadow tone map,
exactly like vanilla pickaxes are symmetric.

Palette letters (per set): 0-5 primary metal/material ramp (0 = darkest outline .. 5 = specular),
A-E secondary crystal / accent ramp (A = outline .. E = brightest facet), lower case = motif colours,
k e f j = handle (k outline, e lit edge, f core, j grain), q Q = grip wrap.
Light comes from the top left. Every texture keeps <= 16 opaque colours, no partial alpha.
"""
from __future__ import annotations

from PIL import Image

N = 16


def _h(s):
    s = s.lstrip("#")
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


# ---------------------------------------------------------------------------------------------- palettes
PAL = {
    # gold (Minecraft gold ramp) + ivory / onyx yin-yang inlay, ebony haft
    "balance": {
        "0": "#5a3a04", "1": "#8a5a06", "2": "#c2810e", "3": "#e9b115", "4": "#fdf55f", "5": "#fff7a8",
        "w": "#f6f1df", "v": "#c9c0a2", "x": "#1d1824", "y": "#3b3447",
        "k": "#1a141f", "e": "#3e3448", "f": "#574b64", "j": "#74678a", "q": "#c2810e", "Q": "#fdf55f",
    },
    # white gold + sky crystal + star, night-blue haft
    "celestial": {
        "0": "#6b4e12", "1": "#a87a1c", "2": "#d9ae45", "3": "#f2d57e", "4": "#fff2be", "5": "#ffffff",
        "A": "#1a3c78", "B": "#2d6cc0", "C": "#4fa6ec", "D": "#93d8ff", "E": "#e6faff",
        "t": "#fff7a8",
        "k": "#0d1230", "e": "#1f2b5e", "f": "#2e4388", "j": "#4863b4", "q": "#d9ae45", "Q": "#fff2be",
    },
    # living bark + living green crystal + leaf, bark haft with vine wrap
    "living": {
        "0": "#24160a", "1": "#3f2812", "2": "#5e3e1e", "3": "#7d5630", "4": "#a07444",
        "A": "#0b3a24", "B": "#137a42", "C": "#27b35c", "D": "#72e68e", "E": "#d6ffdc",
        "g": "#1f5a1c", "h": "#3f8f2a", "i": "#86cc4a",
        "k": "#24160a", "e": "#4a3016", "f": "#6b4824", "j": "#8c6638", "q": "#1f5a1c", "Q": "#3f8f2a",
    },
    # obsidian + magenta void edge / eye, obsidian haft
    "voidbound": {
        "0": "#08050f", "1": "#1d1230", "2": "#2e1f48", "3": "#46316c", "4": "#6a509c", "5": "#b59cea", "r": "#5b4690",
        "A": "#4a0a52", "B": "#9a1ea6", "C": "#e040e0", "D": "#ff8cf4", "E": "#ffe4fc",
        "k": "#08050f", "e": "#2c1f48", "f": "#3f2e66", "j": "#5c4790", "q": "#4a0a52", "Q": "#9a1ea6",
    },
}

PAL["glowbait"] = {
    "k": "#281e0b", "e": "#493615", "f": "#684e1e", "j": "#896727", "m": "#444444", "l": "#747474",
    "A": "#0d4a48", "B": "#16857c", "C": "#38cfb4", "D": "#8ff5df", "E": "#eafffb",
}

# handle stamp per set: grip wrap rows, pommel rows 13 (x2..4) and 14 (x2..3)
HANDLE = {
    "balance": {"wraps": (10, 12), "p13": "420", "p14": "10"},
    "celestial": {"wraps": (10, 12), "p13": "DBA", "p14": "BA"},
    "living": {"wraps": (11, 13), "p13": None, "p14": "gg"},
    "voidbound": {"wraps": (10, 12), "p13": "DBk", "p14": "Bk"},
}

# pickaxe mirror tone maps: the mirrored arm faces down-right, away from the light
MIRROR = {
    "balance": {"5": "3", "4": "2", "3": "2", "2": "1", "w": "x", "v": "y"},
    "celestial": {"5": "3", "4": "2", "3": "2", "2": "1", "E": "C", "D": "C", "C": "B"},
    "living": {"4": "2", "3": "2", "2": "1", "E": "C", "D": "C", "C": "B"},
    "voidbound": {"5": "3", "4": "2", "3": "2", "2": "1", "E": "C", "D": "C"},
}


def R(*segs):
    """One grid row from (x, pixels) runs; everything else transparent."""
    row = ["."] * N
    for x, px in segs:
        for i, ch in enumerate(px):
            if ch != ".":
                assert 0 <= x + i < N, (segs, x + i)
                row[x + i] = ch
    return "".join(row)


def E():
    return "." * N


def handle(kind, top):
    """Vanilla tool haft from row `top` down to the cap: lit edge e, core f/j grain, outline k; wraps + pommel."""
    h = HANDLE[kind]
    g = [["."] * N for _ in range(N)]
    for y in range(top, 14):
        x0 = 15 - y
        core = "j" if (y - top) % 3 == 1 else "f"
        cols = ("e", core, "k")
        if y in h["wraps"]:
            cols = ("Q", "q", "k")
        for i, ch in enumerate(cols):
            g[y][x0 + i] = ch
    if h["p13"]:
        for i, ch in enumerate(h["p13"]):
            g[13][2 + i] = ch
    for i, ch in enumerate(h["p14"]):
        g[14][2 + i] = ch
    return g


def compose(kind, top, head, mirror=False, arm_max_x=8, axis=15, tone=None):
    g = handle(kind, top)
    head = list(head) + [E()] * (N - len(head))
    assert len(head) == N
    for y, row in enumerate(head):
        assert len(row) == N, (y, row, len(row))
    if mirror:
        tone = MIRROR[kind] if tone is None else tone
        for y, row in enumerate(head):
            for x, ch in enumerate(row):
                if ch not in "._" and x + y < axis and x <= arm_max_x:   # the left arm only
                    g[axis - x][axis - y] = tone.get(ch, ch)
    for y, row in enumerate(head):
        for x, ch in enumerate(row):
            if ch == "_":
                g[y][x] = "."
            elif ch != ".":
                g[y][x] = ch
    if kind == "voidbound":   # lighter obsidian rim on the lit (top / left) outline so the silhouette reads on dark
        solid = lambda x, y: 0 <= x < N and 0 <= y < N and g[y][x] != "."
        for y in range(N):
            for x in range(N):
                if g[y][x] == "0" and (not solid(x, y - 1) or not solid(x - 1, y))                         and solid(x + 1, y) and solid(x, y + 1):
                    g[y][x] = "r"
    return ["".join(r) for r in g]


def pickaxe(kind, arm, tip, tip_m, hub, tone, lit="1", extra=()):
    """Vanilla pickaxe arc: top arm mirrored across the haft centre line x + y = 16 (exactly like the vanilla
    diamond pickaxe), the haft end pokes out above the head; `hub` = (10,4), (11,4), (11,5) motif pixels."""
    a, b, c = hub
    head = [
        E(), E(),
        R((5, lit * 6)),
        R((4, lit + tip + arm + lit)),
        R((5, lit + "0000" + a + b)),
        R((11, c)),
    ]
    head[3] = R((4, lit + tip + arm + lit), (14, "_"))
    for x, y, ch in extra:
        row = list(head[y]) if y < len(head) else list(E())
        while len(head) <= y:
            head.append(E())
        row[x] = ch
        head[y] = "".join(row)
    mt = {lit: "0", tip: tip_m}
    mt.update(tone)
    return compose(kind, 3, head, mirror=True, arm_max_x=11, axis=16, tone=mt)


# ============================================================================================== Balance
BALANCE_AXE = compose("balance", 7, [
    E(),
    R((3, "00"), (11, "000")),
    R((2, "0w50"), (10, "04430")),
    R((1, "0w544"), (6, "0000"), (10, "0wwx0")),
    R((1, "0w4433432"), (10, "0wxx0")),
    R((1, "0w4332222"), (10, "03210")),
    R((1, "0v332100"), (9, "43"), (11, "000")),
    R((1, "0v320")),
    R((2, "0v10")),
    R((3, "00")),
])

BALANCE_PICKAXE = pickaxe("balance", "54334", "w", "x", ("w", "w", "4"), {"w": "x", "4": "3"})

BALANCE_SHOVEL = compose("balance", 8, [
    E(),
    R((11, "0000")),
    R((10, "05wx30")),
    R((9, "05wwwx0")),
    R((8, "044wxxx0")),
    R((8, "0332wx0")),
    R((9, "40210")),
    R((8, "420"), (11, "10")),
    R((11, "0")),
])

# Hoe = balance beam: a gold beam runs from the yin-yang disc at the haft to a blade split ivory / onyx (yin / yang)
# hanging from its far end like a scale pan. Variants: (a) pan blade, (b) split blade + disc, (c) twin blades ->
# (b) reads as a hoe at 1x and carries the motif.
BALANCE_HOE = compose("balance", 6, [
    R((10, ".0000")),
    R((1, "000000000"), (10, "0wwwx0")),
    R((0, "0w55444444"), (10, "0wwxx0")),
    R((0, "0wx3222221"), (10, "0wwxx0")),
    R((0, "0wx000000"), (10, "0wxxx0")),
    R((0, "0wx0"), (11, "0000")),
    R((0, "0wwx0")),
    R((0, "0vwxy0")),
    R((0, "053320")),
    R((1, "0000")),
])

# ============================================================================================== Celestial
CELESTIAL_AXE = compose("celestial", 7, [
    R((3, "AAAA")),
    R((2, "AEDDDA"), (14, "t")),
    R((1, "AEDDCA"), (10, "000"), (13, "t5t")),
    R((1, "AEDCEA0005430"), (14, "t")),
    R((1, "AECEBA4333D20")),
    R((1, "ADEBBA0003210")),
    R((1, "AEBBA"), (9, "4200")),
    R((1, "ACBBBA")),
    R((2, "ABBA")),
    R((3, "AA")),
])

CELESTIAL_PICKAXE = pickaxe("celestial", "54334", "D", "C", ("3", "E", "5"), {"E": "D", "3": "2"})

CELESTIAL_SHOVEL = compose("celestial", 8, [
    E(),
    R((11, "AAAA")),
    R((10, "AEEDDA")),
    R((9, "AEDtDCA")),
    R((8, "ADDt5tBA")),
    R((8, "ACCBtBA")),
    R((9, "4ABBA")),
    R((8, "420"), (11, "BA")),
    R((11, "A")),
])

# Hoe = crescent moon: the white-gold arm ends in a sky-crystal crescent whose lower horn is the hoe edge; star
# sparkle at the haft. Variants: (a) crescent opening right, (b) crescent ")" on the arm end, (c) full moon disc ->
# (b): the horns read as a hoe blade, (a) hid the blade in the hollow.
CELESTIAL_HOE = compose("celestial", 5, [
    R((14, "t")),
    R((0, "AAA"), (4, "000000000"), (13, "t5t")),
    R((1, "AEDA"), (5, "5444443"), (12, "0"), (14, "t")),
    R((2, "ADA"), (5, "2222221"), (12, "0")),
    R((2, "AEDA"), (6, "00000"), (11, "420")),
    R((2, "ADCA")),
    R((1, "ADCBA")),
    R((0, "ACBA")),
    R((0, "ABA")),
    R((0, "A")),
])

# ============================================================================================== Living
LIVING_AXE = compose("living", 7, [
    R((6, "AA"), (12, "gi")),
    R((4, "ADEBA"), (11, "ghg")),
    R((3, "ADECBA"), (10, "0g00")),
    R((2, "ADECCBA04320")),
    R((1, "ADECBA322C210")),
    R((1, "AECBA00003210")),
    R((1, "ACBA"), (9, "ihg0")),
    R((1, "AA")),
])

LIVING_PICKAXE = pickaxe("living", "43432", "D", "C", ("C", "D", "E"), {"D": "C", "C": "B"},
                         extra=((13, 2, "h"), (14, 1, "i"), (12, 1, "g")))

LIVING_SHOVEL = compose("living", 8, [
    E(),
    R((11, "AAAA")),
    R((10, "ADDCEA")),
    R((9, "ADCDECA")),
    R((8, "ADDDECBA")),
    R((8, "ACDEBCA")),
    R((8, "ihABBA")),
    R((8, "hg."), (11, "BA")),
    R((11, "A")),
])

# Hoe = leaf scythe: a bark arm carries a living-crystal leaf blade that curves down to a sickle point, with a
# bright midrib; fresh sprouts at the haft. Variants: (a) round leaf, (b) sickle leaf, (c) vine hook -> (b).
LIVING_HOE = compose("living", 5, [
    R((12, "g")),
    R((2, "AA"), (4, "0000000"), (11, "ghi")),
    R((1, "ADEA"), (5, "434434"), (11, "0"), (13, "g")),
    R((0, "ADDEA"), (5, "212212"), (11, "0")),
    R((0, "ACDEDA"), (6, "0000"), (10, "ih0")),
    R((0, "ACDECA")),
    R((0, "ACEDBA")),
    R((0, "ABECA")),
    R((0, "ABEBA")),
    R((0, "ABA")),
    R((0, "A")),
])

# ============================================================================================== Voidbound
VOIDBOUND_AXE = compose("voidbound", 7, [
    R((3, "0")),
    R((2, "0D0"), (11, "0000")),
    R((2, "0D50"), (10, "044320")),
    R((1, "0D443"), (6, "00000"), (11, "3B210")),
    R((1, "0D43334320CEC10")),
    R((1, "0C43222210"), (11, "2B110")),
    R((2, "0C210"), (9, "42"), (11, "0000")),
    R((1, "0C320")),
    R((2, "0B0")),
    R((2, "0")),
])

VOIDBOUND_PICKAXE = pickaxe("voidbound", "54334", "D", "C", ("B", "C", "E"), {"C": "B", "B": "A"}, lit="r")

VOIDBOUND_SHOVEL = compose("voidbound", 8, [
    E(),
    R((11, "0000")),
    R((10, "0DDCC0")),
    R((9, "0D453C0")),
    R((8, "0D4CECB0")),
    R((8, "0C32B10")),
    R((9, "40210")),
    R((8, "420"), (11, "10")),
    R((11, "0")),
])

# Hoe = barbed void shard: an obsidian arm ends in a jagged crystal shard pointing down, two harpoon barbs on the
# inner side and a burning magenta edge and point. Variants: (a) straight shard, (b) barbed shard, (c) twin shards
# -> (b): the barbs make it unique at 1x without noise.
VOIDBOUND_HOE = compose("voidbound", 5, [
    R((14, "0")),
    R((1, "00000000000"), (13, "0B0")),
    R((0, "0D544434433CE0")),
    R((0, "0D43222222C10")),
    R((0, "0C320000000"), (11, "420")),
    R((0, "0DC20")),
    R((0, "0CB2E0")),
    R((0, "0C200")),
    R((0, "0C2E0")),
    R((0, "0C00")),
    R((1, "0E0")),
    R((2, "0")),
])

# ============================================================================================== specials
TRUE_LIVING_AXE = compose("living", 7, [
    R((5, "AAA"), (12, "gi")),
    R((3, "ADDCEA"), (11, "ghg")),
    R((2, "ADCDECA"), (10, "0g00")),
    R((1, "ADDCECBA04320A")),
    R((0, "ADCDECB322D210CA")),
    R((0, "ADDECBA0003210BA")),
    R((0, "ACECBA"), (9, "ihg0ABA")),
    R((0, "AECBA"), (13, "AA")),
    R((1, "AAA")),
])

GLOWBAIT_FISHING_ROD = [
    E(),
    R((13, "ml")),
    R((12, "mek")),
    R((11, "mefk")),
    R((10, "mejk"), (14, "l")),
    R((9, "mejk"), (14, "l")),
    R((8, "mejk"), (14, "l")),
    R((7, "mejk"), (14, "l")),
    R((6, "mefk"), (14, "l")),
    R((5, "mefk"), (14, "l")),
    R((5, "efk"), (13, "mlm")),
    R((4, "eCCB"), (13, "AEA")),
    R((3, "eekDCB"), (13, "BDB")),
    R((2, "eek.BB"), (13, "mlm")),
    R((2, "kk"), (14, "m")),
    E(),
]

ITEMS = {
    "balance_axe": ("balance", BALANCE_AXE),
    "balance_pickaxe": ("balance", BALANCE_PICKAXE),
    "balance_shovel": ("balance", BALANCE_SHOVEL),
    "balance_hoe": ("balance", BALANCE_HOE),
    "celestial_axe": ("celestial", CELESTIAL_AXE),
    "celestial_pickaxe": ("celestial", CELESTIAL_PICKAXE),
    "celestial_shovel": ("celestial", CELESTIAL_SHOVEL),
    "celestial_hoe": ("celestial", CELESTIAL_HOE),
    "living_axe": ("living", LIVING_AXE),
    "living_pickaxe": ("living", LIVING_PICKAXE),
    "living_shovel": ("living", LIVING_SHOVEL),
    "living_hoe": ("living", LIVING_HOE),
    "voidbound_axe": ("voidbound", VOIDBOUND_AXE),
    "voidbound_pickaxe": ("voidbound", VOIDBOUND_PICKAXE),
    "voidbound_shovel": ("voidbound", VOIDBOUND_SHOVEL),
    "voidbound_hoe": ("voidbound", VOIDBOUND_HOE),
    "true_living_axe": ("living", TRUE_LIVING_AXE),
    "glowbait_fishing_rod": ("glowbait", GLOWBAIT_FISHING_ROD),
}


def rgb(kind, ch):
    return _h(PAL[kind][ch])


def glowbait_cast_rows():
    """Cast state: the line and the glowing lure are out in the water; rod, reel and the line along the rod stay."""
    rows = [list(r) for r in GLOWBAIT_FISHING_ROD]
    for y in range(N):
        for x in range(N):
            if (x == 14 and 4 <= y <= 8) or (x >= 12 and y >= 9):
                rows[y][x] = "."
    return ["".join(r) for r in rows]


def image_rows(name, rows):
    kind = ITEMS[name.removesuffix("_cast")][0]
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch != ".":
                im.putpixel((x, y), rgb(kind, ch) + (255,))
    return im


def image(name):
    kind, rows = ITEMS[name]
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    assert len(rows) == N, name
    for y, r in enumerate(rows):
        assert len(r) == N, (name, y, r, len(r))
        for x, ch in enumerate(r):
            if ch != ".":
                im.putpixel((x, y), rgb(kind, ch) + (255,))
    return im
