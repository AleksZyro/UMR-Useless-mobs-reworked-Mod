"""Allegiance altars (void / celestial / living) and King Slime trophy: block models + 16x16 textures.

Writes into src/main/resources/assets/usless_mobs:
  textures/block/<set>_altar_{side,top,stone,focus,runes}.png  (+ runes .mcmeta, pulsing glow)
  models/block/<set>_altar.json   multi-element block model (pedestal, offering top, floating focus,
                                   emissive rune overlay via Forge "forge_data" block/sky light 15)
  textures/block/king_slime_trophy_{pedestal,gold}.png + models/block/king_slime_trophy.json textures

Style: vanilla texel density (16 px per block, element UVs follow the element position like the
enchanting table / lectern), 2-4 tones per material, opaque or fully transparent pixels only,
light from the top-left, set palettes shared with tools/item_art/px.py (void, gold, cel, leaf, bark).
The collision/selection shapes in AllegianceAltarBlock.java follow the element boxes defined here.

Usage: python tools/item_art/build_altar_blocks.py
"""
from __future__ import annotations

import json
import math
import random
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "src/main/resources/assets/usless_mobs"
TEX = ASSETS / "textures/block"
MODELS = ASSETS / "models/block"
NS = "usless_mobs:block/"


def hx(h: str):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


CLEAR = (0, 0, 0, 0)


class Tex:
    def __init__(self, w=16, h=16, fill=CLEAR):
        self.w, self.h = w, h
        self.p = [[fill for _ in range(w)] for _ in range(h)]

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h and c is not None:
            self.p[y][x] = c

    def get(self, x, y):
        return self.p[y][x]

    def rect(self, x0, y0, x1, y1, c):  # inclusive
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def grid(self, x0, y0, rows: list[str], pal: dict):
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch in pal:
                    self.set(x0 + dx, y0 + dy, pal[ch])

    def speckle(self, x0, y0, x1, y1, base, tones, rate, rng, cluster=True):
        """Mojang-like clusters: random 1-3 px patches of other tones on a base tone."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if self.p[y][x] != base:
                    continue
                if rng.random() < rate:
                    c = rng.choice(tones)
                    self.set(x, y, c)
                    if cluster and rng.random() < 0.45:
                        nx, ny = x + rng.choice((1, 0)), y + rng.choice((0, 1))
                        if x0 <= nx <= x1 and y0 <= ny <= y1 and self.p[ny][nx] == base:
                            self.set(nx, ny, c)

    def image(self):
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([c for row in self.p for c in row])
        return im


def save(name: str, tex: Tex | Image.Image, mcmeta: dict | None = None):
    TEX.mkdir(parents=True, exist_ok=True)
    im = tex.image() if isinstance(tex, Tex) else tex
    im.save(TEX / f"{name}.png")
    meta = TEX / f"{name}.png.mcmeta"
    if mcmeta:
        meta.write_text(json.dumps(mcmeta, indent=2) + "\n", encoding="utf-8")
    elif meta.exists():
        meta.unlink()


def pulse_strip(base: Tex, ramp: dict, steps: int = 4) -> Image.Image:
    """Animated strip: glyph colours step through `ramp` {colour: [frame colours]}."""
    strip = Image.new("RGBA", (16, 16 * steps))
    for f in range(steps):
        t = Tex()
        for y in range(16):
            for x in range(16):
                c = base.get(x, y)
                t.set(x, y, ramp[c][f] if c in ramp else c)
        strip.paste(t.image(), (0, 16 * f))
    return strip


RUNE_ANIM = {"animation": {"frametime": 8, "interpolate": True, "frames": [0, 1, 2, 3, 2, 1]}}

# ---------------------------------------------------------------- palettes
GOLD = [hx("fff7a8"), hx("fdf55f"), hx("e9b115"), hx("c2810e"), hx("8a5a06")]  # hi, light, mid, dark, outline

V = {  # void obsidian + purple (void_fragment_block / px.py "void")
    "a": hx("0e0618"), "b": hx("140820"), "c": hx("1c0a2c"), "d": hx("2a0f44"), "e": hx("45206a"),
    "f": hx("7034a0"), "g": hx("a35ad6"), "h": hx("e6b8ff"),
}
C = {  # celestial white stone + sky crystal (px.py "cel_white" / "cel")
    "w": hx("f4f8fb"), "m": hx("dfe8ef"), "n": hx("c3d1dd"), "o": hx("9aacbf"),
    "s": hx("9adcff"), "t": hx("58a8e6"), "u": hx("2f6fae"), "W": hx("ffffff"),
    "G": GOLD[1], "H": GOLD[0], "J": GOLD[2], "K": GOLD[3],
}
L = {  # living bark / moss / leaf / glow (px.py "bark" / "leaf")
    "k": hx("a88450"), "l": hx("8c6638"), "q": hx("6b4824"), "r": hx("4a3016"), "z": hx("2a1a0c"),
    "M": hx("b8ec7a"), "N": hx("74b83e"), "O": hx("4b8a28"), "P": hx("2f5e1a"),
    "R": hx("d9b77c"), "S": hx("b8925a"), "Y": hx("fff6b0"), "Z": hx("d6ff8c"),
}


# ================================================================= VOID ALTAR
def void_textures():
    rng = random.Random(1101)
    # plain polished obsidian (plinth ledge, slab underside, horns, bottom, particle)
    st = Tex(fill=V["c"])
    st.speckle(0, 0, 15, 15, V["c"], [V["b"], V["b"], V["d"], V["d"], V["e"]], 0.30, rng)
    for (x, y) in [(3, 4), (11, 2), (7, 12), (13, 10), (1, 13)]:
        st.set(x, y, V["f"])
    save("void_altar_stone", st)

    # side: rows follow the element heights (slab y10-12 -> rows 4-5, body y2-10 -> rows 6-13,
    # plinth y0-2 -> rows 14-15). Body faces sample cols 2-13, slab/plinth the full width.
    sd = Tex(fill=V["c"])
    sd.speckle(0, 0, 15, 3, V["c"], [V["b"], V["d"]], 0.3, rng)
    sd.rect(0, 4, 15, 4, V["e"])            # slab top edge, lit
    sd.rect(0, 5, 15, 5, V["d"])
    for x in (2, 6, 10, 14):
        sd.set(x, 4, V["f"])
    sd.rect(0, 6, 15, 6, V["a"])            # shadow under the slab overhang
    sd.rect(0, 7, 15, 13, V["c"])
    sd.speckle(0, 7, 15, 13, V["c"], [V["b"], V["d"]], 0.22, rng)
    for y in range(7, 14):                  # corner pillars of the body
        sd.set(2, y, V["e"]); sd.set(3, y, V["d"])
        sd.set(12, y, V["b"]); sd.set(13, y, V["a"])
    sd.rect(5, 7, 10, 12, V["b"])           # recessed rune panel
    sd.rect(5, 7, 10, 7, V["a"]); sd.rect(5, 7, 5, 12, V["a"])
    sd.rect(6, 13, 11, 13, V["d"]); sd.rect(11, 8, 11, 13, V["d"])
    sd.rect(0, 14, 15, 14, V["e"])          # plinth
    sd.rect(0, 15, 15, 15, V["b"])
    for x in (1, 5, 9, 13):
        sd.set(x, 15, V["c"]); sd.set(x + 1, 14, V["f"])
    save("void_altar_side", sd)

    # top of the slab (x/z 1-15): lit rim, rune ring around a dark pit under the crystal
    tp = Tex(fill=V["c"])
    tp.speckle(0, 0, 15, 15, V["c"], [V["b"], V["d"]], 0.25, rng)
    for i in range(1, 15):
        tp.set(i, 1, V["e"]); tp.set(1, i, V["e"]); tp.set(i, 14, V["b"]); tp.set(14, i, V["b"])
    for y in range(16):
        for x in range(16):
            d = math.hypot(x - 7.5, y - 7.5)
            if 3.6 <= d < 4.6:
                tp.set(x, y, V["f"])
            elif d < 2.2:
                tp.set(x, y, V["a"])
            elif d < 3.0:
                tp.set(x, y, V["b"])
    for (x, y) in [(7, 3), (8, 3), (7, 12), (8, 12), (3, 7), (3, 8), (12, 7), (12, 8)]:
        tp.set(x, y, V["g"])
    save("void_altar_top", tp)

    # floating crystal + horn tips: faceted columns (hi, light, mid, dark) every 4 px, darker downwards
    cr = Tex()
    cols = [V["h"], V["g"], V["g"], V["f"]]
    for y in range(16):
        for x in range(16):
            c = cols[x % 4]
            if y >= 10 and c == V["g"]:
                c = V["f"]
            elif y >= 10 and c == V["f"]:
                c = V["e"]
            cr.set(x, y, c)
    save("void_altar_focus", cr)

    # emissive rune overlay on the body (cols 2-13, rows 6-13): diamond rune in the panel + pillar studs
    rn = Tex()
    rn.grid(5, 7, ["..ff..",
                   ".f..f.",
                   "f.gg.f",
                   "f.gg.f",
                   ".f..f.",
                   "..ff.."], V)
    for y in (9, 10):
        rn.set(2, y, V["f"]); rn.set(13, y, V["f"])
    ramp = {V["f"]: [V["e"], V["f"], V["g"], V["g"]], V["g"]: [V["f"], V["g"], V["h"], V["h"]]}
    save("void_altar_runes", pulse_strip(rn, ramp), RUNE_ANIM)


def void_model():
    s, sd, tp, fo, rn = "#stone", "#side", "#top", "#focus", "#runes"
    el = [
        box("plinth", [0, 0, 0], [16, 2, 16], {"down": face(s, cull="down"), "up": face(s),
                                                **sides(sd, cull=True)}),
        box("body", [2, 2, 2], [14, 10, 14], sides(sd)),
        box("slab", [1, 10, 1], [15, 12, 15], {"down": face(s), "up": face(tp), **sides(sd)}),
    ]
    for cx, cz, tag in [(1, 1, "nw"), (13, 1, "ne"), (1, 13, "sw"), (13, 13, "se")]:
        el.append(box(f"horn_{tag}", [cx, 12, cz], [cx + 2, 14, cz + 2], {"up": face(s), **sides(s)}))
        el.append(box(f"horn_tip_{tag}", [cx + 0.5, 14, cz + 0.5], [cx + 1.5, 15.5, cz + 1.5],
                      {"up": face(fo), **sides(fo)}, glow=True))
    rot = {"angle": 45, "axis": "y", "origin": [8, 8, 8]}
    el += [
        box("crystal_tip", [7.25, 12.75, 7.25], [8.75, 13.5, 8.75], {"down": face(fo), **sides(fo)},
            rotation=rot, glow=True),
        box("crystal", [6.5, 13.5, 6.5], [9.5, 15.25, 9.5], {**sides(fo)}, rotation=rot, glow=True),
        box("crystal_top", [7.25, 15.25, 7.25], [8.75, 16, 8.75], {"up": face(fo), **sides(fo)},
            rotation=rot, glow=True),
        box("runes", [1.95, 2, 1.95], [14.05, 10, 14.05], sides(rn, uv=[2, 6, 14, 14]), glow=True, shade=False),
    ]
    return model("Void altar: obsidian pedestal, horned slab, floating void crystal, pulsing runes",
                 {"particle": NS + "void_altar_stone", "stone": NS + "void_altar_stone", "side": NS + "void_altar_side",
                  "top": NS + "void_altar_top", "focus": NS + "void_altar_focus", "runes": NS + "void_altar_runes"}, el)


# ============================================================ CELESTIAL ALTAR
def celestial_textures():
    rng = random.Random(2202)
    st = Tex(fill=C["m"])  # white sky-stone, calm
    st.speckle(0, 0, 15, 15, C["m"], [C["w"], C["w"], C["n"]], 0.22, rng)
    save("celestial_altar_stone", st)

    # side: plinth y0-2 rows 14-15, step y2-4 rows 12-13, column y4-10 rows 6-11 (cols 4-11),
    # capital y10-12 rows 4-5.
    sd = Tex(fill=C["m"])
    sd.speckle(0, 0, 15, 3, C["m"], [C["w"], C["n"]], 0.2, rng)
    sd.rect(0, 4, 15, 4, C["G"])              # gold band on the capital
    for x in range(0, 16, 2):
        sd.set(x, 4, C["H"] if x % 4 == 0 else C["J"])
    sd.rect(0, 5, 15, 5, C["w"])
    sd.set(0, 5, C["n"]); sd.set(15, 5, C["n"])
    flute = {4: "o", 5: "w", 6: "m", 7: "n", 8: "w", 9: "m", 10: "n", 11: "o"}
    for y in range(6, 12):
        for x in range(16):
            sd.set(x, y, C[flute.get(x, "m")])
    sd.rect(4, 6, 11, 6, C["o"])              # shadow under the capital
    sd.rect(0, 12, 15, 12, C["w"])            # step
    sd.rect(0, 13, 15, 13, C["n"])
    sd.rect(0, 14, 15, 14, C["G"])            # gold trim on the plinth
    for x in range(1, 16, 3):
        sd.set(x, 14, C["J"])
    sd.rect(0, 15, 15, 15, C["n"])
    for x in range(0, 16, 4):
        sd.set(x, 15, C["o"])
    save("celestial_altar_side", sd)

    # capital top (x/z 2-14): offering dish floor with a gold ring and a sky inlay star
    tp = Tex(fill=C["m"])
    tp.speckle(0, 0, 15, 15, C["m"], [C["w"], C["n"]], 0.18, rng)
    for y in range(16):
        for x in range(16):
            d = math.hypot(x - 7.5, y - 7.5)
            if 4.0 <= d < 5.0:
                tp.set(x, y, C["G"])
            elif 5.0 <= d < 5.6:
                tp.set(x, y, C["n"])
    tp.grid(5, 5, ["..ss..",
                   "..ts..",
                   "sttWss",
                   "ssWtts",
                   "..st..",
                   "..ss.."], C)
    save("celestial_altar_top", tp)

    gd = Tex(fill=GOLD[1])  # gold dish rim (Minecraft gold palette)
    for i in range(16):
        gd.set(i, 0, GOLD[0]); gd.set(0, i, GOLD[0]); gd.set(i, 15, GOLD[3]); gd.set(15, i, GOLD[3])
    gd.speckle(1, 1, 14, 14, GOLD[1], [GOLD[2], GOLD[2], GOLD[0]], 0.25, rng)
    save("celestial_altar_gold", gd)

    cr = Tex()  # sky crystal facets
    cols = [C["W"], C["W"], C["s"], C["t"]]
    for y in range(16):
        for x in range(16):
            c = cols[x % 4]
            if y >= 3 and c == C["W"] and x % 4 == 1:
                c = C["s"]
            cr.set(x, y, c)
    save("celestial_altar_focus", cr)

    rn = Tex()  # four-point star on the column (cols 4-11, rows 6-11)
    rn.grid(4, 6, ["...ss...",
                   "..sWWs..",
                   "..sWWs..",
                   "...ss...",
                   "........",
                   "...ss..."], C)
    ramp = {C["s"]: [C["t"], C["s"], C["s"], C["W"]], C["W"]: [C["s"], C["W"], C["W"], C["W"]]}
    save("celestial_altar_runes", pulse_strip(rn, ramp), RUNE_ANIM)


def celestial_model():
    s, sd, tp, gd, fo, rn = "#stone", "#side", "#top", "#gold", "#focus", "#runes"
    el = [
        box("plinth", [0, 0, 0], [16, 2, 16], {"down": face(s, cull="down"), "up": face(s), **sides(sd, cull=True)}),
        box("step", [2, 2, 2], [14, 4, 14], {"up": face(s), **sides(sd)}),
        box("column", [4, 4, 4], [12, 10, 12], sides(sd)),
        box("capital", [2, 10, 2], [14, 12, 14], {"down": face(s), "up": face(tp), **sides(sd)}),
        box("rim_n", [2, 12, 2], [14, 13, 3], {"up": face(gd), **sides(gd)}),
        box("rim_s", [2, 12, 13], [14, 13, 14], {"up": face(gd), **sides(gd)}),
        box("rim_w", [2, 12, 3], [3, 13, 13], {"up": face(gd), "west": face(gd), "east": face(gd)}),
        box("rim_e", [13, 12, 3], [14, 13, 13], {"up": face(gd), "west": face(gd), "east": face(gd)}),
    ]
    rot = {"angle": 45, "axis": "y", "origin": [8, 8, 8]}
    el += [
        box("crystal_tip", [7.25, 12.5, 7.25], [8.75, 13.5, 8.75], {"down": face(fo), **sides(fo)}, rotation=rot, glow=True),
        box("crystal", [6.25, 13.5, 6.25], [9.75, 15, 9.75], {**sides(fo)}, rotation=rot, glow=True),
        box("crystal_top", [7.25, 15, 7.25], [8.75, 16, 8.75], {"up": face(fo), **sides(fo)}, rotation=rot, glow=True),
        box("runes", [3.95, 4, 3.95], [12.05, 10, 12.05], sides(rn, uv=[4, 6, 12, 12]), glow=True, shade=False),
    ]
    return model("Celestial altar: white sky-stone pedestal, gold offering dish, floating sky crystal, star runes",
                 {"particle": NS + "celestial_altar_stone", "stone": NS + "celestial_altar_stone",
                  "side": NS + "celestial_altar_side", "top": NS + "celestial_altar_top",
                  "gold": NS + "celestial_altar_gold", "focus": NS + "celestial_altar_focus",
                  "runes": NS + "celestial_altar_runes"}, el)


# =============================================================== LIVING ALTAR
def living_textures():
    rng = random.Random(3303)
    # bark side: trunk y0-11 -> rows 5-15 (cols 2-13), vertical ridges, roots darker at the foot
    bk = Tex(fill=L["q"])
    ridge = {0: "r", 1: "q", 2: "l", 3: "q", 4: "r", 5: "l", 6: "k", 7: "l", 8: "q", 9: "r", 10: "q",
             11: "l", 12: "q", 13: "r", 14: "l", 15: "q"}
    for y in range(16):
        for x in range(16):
            bk.set(x, y, L[ridge[x]])
    for _ in range(14):  # short breaks in the ridges
        x, y = rng.randrange(16), rng.randrange(16)
        bk.set(x, y, L["r"] if bk.get(x, y) != L["r"] else L["z"])
    for x in range(16):
        bk.set(x, 15, L["r"] if x % 3 else L["z"])
    for (x, y) in [(3, 6), (4, 6), (10, 5), (11, 5), (11, 6), (7, 5), (12, 7)]:  # moss creeping under the rim
        bk.set(x, y, L["O"])
    for (x, y) in [(4, 5), (10, 4)]:
        bk.set(x, y, L["N"])
    save("living_altar_bark", bk)

    # trunk top (x/z 2-14): tree rings + moss nest around the seed
    tp = Tex(fill=L["R"])
    for y in range(16):
        for x in range(16):
            d = math.hypot(x - 7.5, y - 7.5)
            if d >= 5.6:
                tp.set(x, y, L["q"])
            elif int(d) % 2 == 1:
                tp.set(x, y, L["S"])
            if d < 2.2:
                tp.set(x, y, L["O"])
            if d < 1.2:
                tp.set(x, y, L["P"])
    for y in range(16):
        for x in range(16):
            if math.hypot(x - 7.5, y - 7.5) >= 6.4:
                tp.set(x, y, L["r"])
    for (x, y) in [(6, 5), (9, 10), (5, 9), (10, 6)]:
        tp.set(x, y, L["N"])
    save("living_altar_top", tp)

    # moss (rim top/sides, leaf tufts): rows 0-1 are the rim side band with drips into row 2
    ms = Tex(fill=L["N"])
    ms.speckle(0, 0, 15, 15, L["N"], [L["O"], L["O"], L["M"], L["P"]], 0.33, rng)
    for x in range(16):
        ms.set(x, 0, L["M"] if x % 5 == 1 else L["N"])
        ms.set(x, 1, L["O"])
    save("living_altar_moss", ms)

    # glowing life seed: green-gold facets
    sd = Tex()
    cols = [L["Z"], L["M"], L["M"], L["N"]]
    for y in range(16):
        for x in range(16):
            c = cols[x % 4]
            if (x + y) % 7 == 0:
                c = L["Y"]
            sd.set(x, y, c)
    save("living_altar_focus", sd)

    # carved, glowing leaf rune on the trunk (overlay cols 2-13, rows 9-14 = trunk y1-7)
    rn = Tex()
    rn.grid(5, 9, ["..Z...",
                   ".ZMZ..",
                   ".ZMMZ.",
                   "..ZMZ.",
                   "...Z..",
                   "...M.."], L)
    rn.set(3, 11, L["M"]); rn.set(12, 11, L["M"])
    ramp = {L["Z"]: [L["N"], L["M"], L["Z"], L["Y"]], L["M"]: [L["O"], L["N"], L["M"], L["Z"]]}
    save("living_altar_runes", pulse_strip(rn, ramp), RUNE_ANIM)


def living_model():
    b, tp, ms, fo, rn = "#bark", "#top", "#moss", "#focus", "#runes"
    el = [
        box("trunk", [2, 0, 2], [14, 11, 14], {"down": face(b, uv=[2, 2, 14, 14], cull="down"), "up": face(tp),
                                                **sides(b)}),
        box("moss_rim", [1, 8, 1], [15, 10, 15], {"up": face(ms), "down": face(ms), **sides(ms, uv=[1, 0, 15, 2])}),
        box("root_n", [6, 0, 0], [9, 2, 2], {"up": face(b), "north": face(b, cull="north"),
                                              "west": face(b), "east": face(b)}),
        box("root_s", [7, 0, 14], [10, 2, 16], {"up": face(b), "south": face(b, cull="south"),
                                                "west": face(b), "east": face(b)}),
        box("root_w", [0, 0, 7], [2, 2, 10], {"up": face(b), "west": face(b, cull="west"),
                                               "north": face(b), "south": face(b)}),
        box("root_e", [14, 0, 5], [16, 2, 8], {"up": face(b), "east": face(b, cull="east"),
                                                "north": face(b), "south": face(b)}),
    ]
    # +x rotation tips +y towards +z, +z rotation tips +y towards -x: every branch leans outwards
    prongs = [("n", [7, 11, 3], [9, 15, 5], "x", -22.5, [8, 11, 4]),
              ("s", [7, 11, 11], [9, 15, 13], "x", 22.5, [8, 11, 12]),
              ("w", [3, 11, 7], [5, 15, 9], "z", 22.5, [4, 11, 8]),
              ("e", [11, 11, 7], [13, 15, 9], "z", -22.5, [12, 11, 8])]
    for tag, f, t, axis, ang, org in prongs:
        rot = {"angle": ang, "axis": axis, "origin": org}
        el.append(box(f"branch_{tag}", f, t, {"up": face(b), **sides(b, uv=[6, 4, 8, 8])}, rotation=rot))
        lf = [f[0] - 0.5, 14, f[2] - 0.5]
        lt = [t[0] + 0.5, 16, t[2] + 0.5]
        el.append(box(f"leaves_{tag}", lf, lt, {"up": face(ms), "down": face(ms), **sides(ms, uv=[4, 4, 7, 6])},
                      rotation=rot))
    el += [
        box("seed", [6.25, 12, 6.25], [9.75, 15.5, 9.75], {"up": face(fo), "down": face(fo), **sides(fo)},
            rotation={"angle": 45, "axis": "y", "origin": [8, 13.5, 8]}, glow=True),
        box("seed_core", [7, 11.5, 7], [9, 16, 9], {"up": face(fo), "down": face(fo), **sides(fo)}, glow=True),
        box("runes", [1.95, 1, 1.95], [14.05, 7, 14.05], sides(rn, uv=[2, 9, 14, 15]), glow=True, shade=False),
    ]
    return model("Living altar: mossy root stump, four leafy branches cradling a glowing life seed, leaf runes",
                 {"particle": NS + "living_altar_bark", "bark": NS + "living_altar_bark", "top": NS + "living_altar_top",
                  "moss": NS + "living_altar_moss", "focus": NS + "living_altar_focus",
                  "runes": NS + "living_altar_runes"}, el)


# ========================================================= KING SLIME TROPHY
def trophy_textures():
    """Own 16x16 pedestal + frame textures for the King Slime trophy (replaces vanilla quartz/deepslate)."""
    rng = random.Random(4404)
    pd = Tex(fill=hx("e8e4dc"))  # royal white stone with a gold trim line at the top
    pd.speckle(0, 0, 15, 15, hx("e8e4dc"), [hx("f6f3ee"), hx("d2ccc2")], 0.22, rng)
    for x in range(16):
        pd.set(x, 0, GOLD[1] if x % 4 else GOLD[2])
        pd.set(x, 15, hx("b8b0a4"))
    save("king_slime_trophy_pedestal", pd)

    gd = Tex(fill=GOLD[1])
    for i in range(16):
        gd.set(i, 0, GOLD[0]); gd.set(0, i, GOLD[0]); gd.set(i, 15, GOLD[3]); gd.set(15, i, GOLD[3])
    gd.speckle(1, 1, 14, 14, GOLD[1], [GOLD[2], GOLD[2], GOLD[0]], 0.25, rng)
    save("king_slime_trophy_gold", gd)

    bk = Tex(fill=hx("1b2442"))  # dark royal-blue backing for the inner shadow frame
    bk.speckle(0, 0, 15, 15, hx("1b2442"), [hx("141a33"), hx("243058")], 0.2, rng)
    save("king_slime_trophy_backing", bk)


def trophy_model_retexture():
    path = MODELS / "king_slime_trophy.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    data["textures"].update({"marble": NS + "king_slime_trophy_pedestal",
                             "deepslate": NS + "king_slime_trophy_backing",
                             "gold": NS + "king_slime_trophy_gold"})
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


# ================================================================ model utils
def face(tex, uv=None, cull=None):
    f = {"texture": tex}
    if uv is not None:
        f["uv"] = uv
    if cull:
        f["cullface"] = cull
    return f


def sides(tex, uv=None, cull=False):
    return {d: face(tex, uv, d if cull else None) for d in ("north", "south", "west", "east")}


def box(name, frm, to, faces, rotation=None, glow=False, shade=True):
    e = {"name": name, "from": frm, "to": to}
    if rotation:
        e["rotation"] = rotation
    if not shade:
        e["shade"] = False
    if glow:  # Forge 47 ForgeFaceData: full block/sky light, no AO -> runes/crystals glow in the dark
        e["forge_data"] = {"block_light": 15, "sky_light": 15, "ambient_occlusion": False}
    e["faces"] = faces
    return e


def model(credit, textures, elements):
    return {"credit": credit, "parent": "minecraft:block/block", "render_type": "minecraft:cutout",
            "textures": textures, "elements": elements}


def write_model(name, data):
    (MODELS / f"{name}.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def main():
    void_textures(); write_model("void_altar", void_model())
    celestial_textures(); write_model("celestial_altar", celestial_model())
    living_textures(); write_model("living_altar", living_model())
    trophy_textures(); trophy_model_retexture()
    print("altar blocks written:", MODELS)


if __name__ == "__main__":
    main()
