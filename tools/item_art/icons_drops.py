import math
from px import render, MATS
from icons_slime import blank, to_grid, disc, ring, put, stroke, curve

ICONS = {}


def icon(name, grid, mats, pal=None):
    if isinstance(grid[0], list):
        grid = to_grid(grid)
    ICONS[name] = render(grid, mats, pal or {})
    return ICONS[name]


BONE = {"W": "fcfbed", "w": "e0dcc4", "x": "b8b292", "X": "6b6d5a"}

# ------------------------------------------------------------------ bear claw
icon("bear_claw", [
    "................",
    "...........FF...",
    ".........fFFff..",
    "........ffffff..",
    "......bbbfffff..",
    ".....bWbbbbff...",
    "....bWbbbbbb....",
    "...bWbbbbbb.....",
    "...bWbbbbb......",
    "..bWbbbbb.......",
    "..bWbbbb........",
    "..bbbbb.........",
    "..bbbb..........",
    "...bbb..........",
    "....b...........",
    "................",
], {"b": "bone", "f": "leather"}, {"W": "fcfbed", "F": "9a6c38"})


# ------------------------------------------------------------------ bear-claw necklaces
def necklace(name, cord, bead, bead_hi, centre, centre_hi, vine=None):
    g = [list(r) for r in [
        "................",
        "..c..........c..",
        "..c..........c..",
        "..c..........c..",
        "...c........c...",
        "...c........c...",
        "....c......c....",
        "....kc....ck....",
        ".....cOOOOc.....",
        "...WW.OooO.WW...",
        "...Wx..OO..Wx...",
        "...Wx.WWWx.Wx...",
        "....x.WWxx.x....",
        "....X..Wx..X....",
        ".......Wx.......",
        "........X.......",
    ]]
    pal = dict(BONE)
    pal.update({"c": cord, "k": bead, "O": centre, "o": centre_hi})
    if vine:
        put(g, [(2, 2), (13, 4), (3, 5)], "v")
        pal["v"] = vine
    return icon(name, g, {}, pal)


necklace("bearclaw_necklace", "4a2c10", "8c6638", "a88450", "6e4a24", "a88450")
necklace("awakened_bearclaw_necklace", "2f5e1a", "e9b115", "fdf55f", "e8661a", "fca83a", vine="74b83e")

# ------------------------------------------------------------------ coral scale
g = blank()
for y in range(16):
    for x in range(16):
        u, v = x + 0.5 - 8, y + 0.5 - 8
        a, b = (u + v) / math.sqrt(2), (v - u) / math.sqrt(2)
        if (a / 7.2) ** 2 + (b / 4.6) ** 2 <= 1:
            g[y][x] = "c"
        if (a / 5.4) ** 2 + (b / 3.0) ** 2 <= 1:
            g[y][x] = "t"
for k in range(-4, 5, 2):
    for y in range(16):
        for x in range(16):
            u, v = x + 0.5 - 8, y + 0.5 - 8
            a, b = (u + v) / math.sqrt(2), (v - u) / math.sqrt(2)
            if g[y][x] == "t" and abs(a - k - 0.15 * b * b) < 0.45:
                g[y][x] = "r"
put(g, [(5, 6), (6, 5)], "h")
icon("coral_scale", g, {"c": "coral", "t": "teal"}, {"r": "1b7478", "h": "c8fff2"})

# ------------------------------------------------------------------ tentacle (curl)
g = blank()
pts = curve((2.5, 14.0), (3.5, 4.5), (10.5, 4.0), 30) + curve((10.5, 4.0), (14.0, 4.2), (13.0, 7.5), 12) \
    + curve((13.0, 7.5), (12.0, 9.5), (10.2, 8.2), 10)
rad = [2.6 - 1.9 * i / (len(pts) - 1) for i in range(len(pts))]
stroke(g, pts, rad, "t")
for (sx, sy) in [(4, 11), (5, 8), (6, 6), (8, 5), (10, 5)]:
    if g[sy][sx] == "t":
        g[sy][sx] = "s"
icon("tentacle", g, {"t": "ink"}, {"s": "c9a6d8"})

# ------------------------------------------------------------------ frost core
icon("frost_core", [
    "................",
    ".......ii.......",
    "......iWii......",
    "...i..iWii..i...",
    "...iiiiiiiiii...",
    "....iiCCCCii....",
    "..iiiCcHccCiii..",
    ".iiWiCcccccCiii.",
    "..iiiCccccdCii..",
    "....iiCCCCii....",
    "...iiiiiiiiii...",
    "...i..iiii..i...",
    "......iiii......",
    ".......ii.......",
    "................",
    "................",
], {"i": "ice"}, {"W": "ffffff", "C": "2f5f8f", "c": "3c8cd8", "H": "d6f4ff", "d": "1e4a86"})

# ------------------------------------------------------------------ ice arrow (vanilla arrow orientation)
icon("ice_arrow", [
    "................",
    "...........WII..",
    "..........WiiI..",
    ".........WiiiI..",
    "..........iiI...",
    ".........s.I....",
    "........s.......",
    ".......s........",
    "......s.........",
    ".....s..........",
    "..f.s...........",
    "..ffs...........",
    "...ff...........",
    "..f.ff..........",
    "................",
    "................",
], {}, {"W": "ffffff", "i": "a8daf8", "I": "3a76b4", "s": "896727", "f": "dbeefa"})

# ------------------------------------------------------------------ bat wing
icon("bat_wing", [
    "................",
    "..b.............",
    "..bb............",
    "..bmb...........",
    "..bmmbb.........",
    "..bmmmmbb.......",
    "...bmmmmmbbb....",
    "...bmmmmmmmmbbb.",
    "...bmmmmmmmmmmb.",
    "....bmmmmmmmmb..",
    "....bmmmmmmmb...",
    ".....bmmbmmb....",
    ".....bmb.bmb....",
    "......b...b.....",
    "................",
    "................",
], {"m": "wing"}, {"b": "1e1218"})

# ------------------------------------------------------------------ shadowtooth
icon("shadowtooth", [
    "................",
    "....pppppp......",
    "...pPPPPPPp.....",
    "...pPttttPp.....",
    "....tWtttt......",
    "....tWtttt......",
    "....tWtttt...q..",
    ".....Wttt...q.q.",
    ".....tttt....q..",
    ".....ttt..q.....",
    "......ttt.......",
    "......tt...q....",
    ".......t..q.....",
    ".......t........",
    "................",
    "................",
], {"t": "bone"}, {"W": "fcfbed", "p": "1c0a2c", "P": "45206a", "q": "7034a0"})

# ------------------------------------------------------------------ axolotl gills
icon("axolotl_gills", [
    "................",
    "..f..........f..",
    "...f..f..f..f...",
    ".f.ff..f.f.ff.f.",
    "..f.ff.f.f.ff.f.",
    "...ff.ff..ff.f..",
    ".f..fff....fff..",
    "..f..fff..fff..f",
    "...ff.ff..ff.f..",
    ".....fFF..FFf...",
    "......FsssF.....",
    ".......sss......",
    "........s.......",
    "................",
    "................",
    "................",
], {}, {"f": "e07ca6", "F": "b0507c", "s": "6a2448"})

# ------------------------------------------------------------------ glow flare
icon("glow_flare", [
    "................",
    "...........gg...",
    "..........gGGg..",
    ".........gGWGg..",
    ".........gGGGg..",
    "..........gGg...",
    ".........sk.....",
    "........sk......",
    ".......sk.......",
    "......sk........",
    ".....sk.........",
    "....sk..........",
    "...sk...........",
    "..sk............",
    "................",
    "................",
], {}, {"g": "157374", "G": "4bdeba", "W": "c8fff0", "s": "565674", "k": "2a2a46"})

# ------------------------------------------------------------------ giant ink heart
icon("giant_ink_heart", [
    "................",
    "................",
    "...hhh....hhh...",
    "..hhhhh..hhhhh..",
    ".hhVhhhhhhhhhhh.",
    ".hVhhhhVhhhhhhh.",
    ".hhhhhhhVhhVhhh.",
    ".hhhhVhhhVVhhhh.",
    "..hhhhVhhVhhhh..",
    "...hhhhVVhhhh...",
    "....hhhhVhhh....",
    ".....hhhhhh.....",
    "......hhhh......",
    ".......hh.......",
    "................",
    "................",
], {"h": ("ink", "sphere")}, {"V": "32a1a1"})

# ------------------------------------------------------------------ pressurized ink sac
icon("pressurized_ink_sac", [
    "................",
    "......bbbb......",
    "......BBBB......",
    ".......ss.......",
    "......ssss......",
    "....ssssssss....",
    "...ssssssssss...",
    "..sssGssssssss..",
    "..ssGGssssssss..",
    "..sssssssssss...",
    "..ssssssssssss..",
    "...ssssssssss...",
    "....ssssssss....",
    "......ssss......",
    "................",
    "................",
], {"s": ("ink", "sphere")}, {"b": "b8862a", "B": "8a5a12", "G": "80ffc0"})

# ------------------------------------------------------------------ web gland
icon("web_gland", [
    "................",
    ".w............w.",
    "..w....gg....w..",
    "...w.gggggg.w...",
    "....gggggggg....",
    "...gglggggggg...",
    "...gwwwwwwwwg...",
    "..gggggLgggggg..",
    "..ggLggggggLgg..",
    "..gwwwwwwwwwwg..",
    "...gggggLgggg...",
    "...ggggggggg....",
    "....w.gggg.w....",
    "...w........w...",
    "..w..........w..",
    "................",
], {"g": ("web", "sphere")}, {"w": "e6ead8", "l": "d0e4a8", "L": "a6f04a"})

# ------------------------------------------------------------------ potion of life (vanilla potion silhouette)
icon("potion_of_life", [
    "................",
    "......cccc......",
    "......CCCC......",
    ".......gg.......",
    ".......gg.......",
    "......gllg......",
    ".....gllllg.....",
    "....gllLlllg....",
    "...gllLLllllg...",
    "...glllLllllg...",
    "...gllllllllg...",
    "...gllllllllg...",
    "....gllllllg....",
    ".....gggggg.....",
    "................",
    "................",
], {"l": ("leaf", "sphere")}, {"c": "8c6638", "C": "4a3016", "g": "4a5a6e", "L": "c4f08a"})

# ------------------------------------------------------------------ lore tome
icon("lore_tome", [
    "................",
    "..GgggggggggG...",
    "..gbbbbbbbbbgp..",
    "..sbbbbbbbbbbp..",
    "..sbbbbbbbbbbp..",
    "..sbbbbEEbbbbp..",
    "..sbbbEPPEbbbp..",
    "..sbbEPkkPEbbp..",
    "..sbbbEPPEbbbp..",
    "..sbbbbEEbbbbp..",
    "..sbbbbbbbbbbp..",
    "..sbbbbbbbbbbp..",
    "..gbbbbbbbbbgp..",
    "..GgggggggggGP..",
    "...PPPPPPPPPPP..",
    "................",
], {"b": "leather"}, {"G": "fdf55f", "g": "c2810e", "s": "2e1a08", "p": "e0e0e0", "P": "999999",
                       "E": "45206a", "e": "7034a0", "k": "e6b8ff"})
ICONS["lore_tome"] = render([r.replace("EPPE", "EeeE").replace("EPkkPE", "EekkeE").replace("PP", "PP") if i in (6, 7, 8) else r
                             for i, r in enumerate([
    "................",
    "..GgggggggggG...",
    "..gbbbbbbbbbgp..",
    "..sbbbbbbbbbbp..",
    "..sbbbbbbbbbbp..",
    "..sbbbbEEbbbbp..",
    "..sbbbEPPEbbbp..",
    "..sbbEPkkPEbbp..",
    "..sbbbEPPEbbbp..",
    "..sbbbbEEbbbbp..",
    "..sbbbbbbbbbbp..",
    "..sbbbbbbbbbbp..",
    "..gbbbbbbbbbgp..",
    "..GgggggggggGP..",
    "...PPPPPPPPPPP..",
    "................",
])], {"b": "leather"}, {"G": "fdf55f", "g": "c2810e", "s": "2e1a08", "p": "e0e0e0", "P": "999999",
                       "E": "45206a", "e": "7034a0", "k": "e6b8ff"})

# ------------------------------------------------------------------ giant squid trophy
icon("giant_squid_trophy", [
    "................",
    "......ssss......",
    ".....ssssss.....",
    ".....sEssEs.....",
    ".....ssssss.....",
    ".....ssssss.....",
    "....s.s.s.s.s...",
    "....s.s.s.s.s...",
    "...s..s.s..s.s..",
    "......s.s.......",
    "....gggggggg....",
    ".....gggggg.....",
    "......gggg......",
    "......gggg......",
    "....gggggggg....",
    "...gggggggggg...",
], {"s": "teal", "g": "gold"}, {"E": "0e1e22"})

# ================================================================== revisions
necklace_grid = [
    "................",
    "..c..........c..",
    "..c..........c..",
    "...c........c...",
    "...c........c...",
    "....c......c....",
    "....kc....ck....",
    "....cccccccc....",
    "....WW.OO.WW....",
    "....Wx.WW.Wx....",
    "....Wx.Wx.Wx....",
    ".....x.Wx.x.....",
    ".....X.Wx.X.....",
    ".......Wx.......",
    "........X.......",
    "................",
]


def necklace2(name, cord, bead, centre, vine=None):
    g = [list(r) for r in necklace_grid]
    pal = dict(BONE)
    pal.update({"c": cord, "k": bead, "O": centre})
    if vine:
        put(g, [(3, 3), (12, 4), (2, 1), (4, 5)], "v")
        put(g, [(7, 8)], "o")
        pal["v"] = vine
        pal["o"] = "fff08a"
    return icon(name, g, {}, pal)


necklace2("bearclaw_necklace", "4a2c10", "8c6638", "6e4a24")
necklace2("awakened_bearclaw_necklace", "2f5e1a", "e9b115", "e8661a", vine="74b83e")

g = blank()
pts = curve((2.5, 14.0), (2.5, 4.0), (9.5, 3.5), 30) + curve((9.5, 3.5), (14.2, 3.5), (13.2, 7.8), 14) \
    + curve((13.2, 7.8), (12.2, 10.0), (10.0, 8.6), 10)
rad = [3.0 - 2.2 * i / (len(pts) - 1) for i in range(len(pts))]
stroke(g, pts, rad, "t")
for (sx, sy) in [(4, 12), (4, 9), (5, 7), (7, 6), (9, 6), (11, 6)]:
    if g[sy][sx] == "t":
        g[sy][sx] = "s"
icon("tentacle", g, {"t": "squid"}, {"s": "e0c4ec"})

icon("bat_wing", [
    "................",
    "..BB............",
    ".BbbBB..........",
    ".BnnbbBBB.......",
    "..BnnnBbbBBBB...",
    "..BnnmBnnnBbbB..",
    "...BmmBnmmmBnB..",
    "...BmmBmmmmBmB..",
    "...BmmBmmmBmmB..",
    "....BmBmmmBmB...",
    "....BdBmmdBdB...",
    ".....BBddBBdB...",
    ".....B.BdB.BB...",
    ".......BB...B...",
    "................",
    "................",
], {}, {"B": "24161e", "b": "8c6a7c", "n": "6e4c60", "m": "56384a", "d": "3a2430"})

icon("shadowtooth", [
    "................",
    "..........RRR...",
    ".........RPPPR..",
    "........RPPPPR..",
    ".......tttttR...",
    "......tWtttt....",
    ".....tWttttt....",
    ".....tWtttt.q...",
    "....tWtttt..qQ..",
    "....tWttt...Q...",
    "...tWttt..q.....",
    "...tttt..qQ.....",
    "...ttt...Q......",
    "..tt............",
    "..t.............",
    "................",
], {"t": "bone"}, {"W": "fcfbed", "R": "1c0a2c", "P": "45206a", "q": "45206a", "Q": "a35ad6"})

icon("axolotl_gills", [
    "................",
    "..f..........f..",
    ".fSf........fSf.",
    "..fSf......fSf..",
    ".f.fSf....fSf.f.",
    "..ffSf....fSff..",
    ".f.fSf....fSf.f.",
    "..ffSf....fSff..",
    "...fSf....fSf...",
    "....fSf..fSf....",
    ".....fSffSf.....",
    "......fSSf......",
    ".......SS.......",
    "................",
    "................",
    "................",
], {}, {"S": "b0507c", "f": "f8b0cc"})

icon("web_gland", [
    "................",
    "................",
    "......gggg......",
    "....gggggggg....",
    "...gggggggggg...",
    "..gwggggggggwg..",
    "..ggwggLgggwgg..",
    "..gggwwwwwwggg..",
    "..ggLgggggLggg..",
    "..gggggwwggggg..",
    "..ggggwggwgggg..",
    "...ggwgLggwgg...",
    "....wgggggwg....",
    "......gggg......",
    "................",
    "................",
], {"g": ("web", "sphere")}, {"w": "e6ead8", "L": "a6f04a"})

from px import hx as _hx
_t = ICONS["tentacle"]
for p in [(4, 8), (3, 11), (3, 13), (5, 5), (7, 4), (11, 4), (12, 6)]:
    _t.putpixel(p, _hx("d8b8e8"))
for p in [(4, 9), (3, 12), (6, 5), (8, 4)]:
    _t.putpixel(p, _hx("1e4a5c"))

icon("shadowtooth", [
    "................",
    "....RRRRRRR.....",
    "...RPPPPPPPR....",
    "...RPPQPPPPR....",
    "....ttttttt.....",
    "....tWttttt..q..",
    "....tWtttt..qQ..",
    ".....Wtttt...q..",
    ".....tttt.......",
    ".....ttt...q....",
    "......tt..qQ....",
    "......tt...q....",
    "......t.........",
    ".......q........",
    "......qQ........",
    "................",
], {"t": "bone"}, {"W": "fcfbed", "R": "1c0a2c", "P": "45206a", "q": "45206a", "Q": "a35ad6"})

# ---- axolotl gills: three feathery stalks per side, vanilla axolotl pinks
from px import line_px
g = blank()
stalks = [((5.5, 11.5), (1.0, 2.0)), ((5.5, 11.5), (0.5, 7.5)), ((6.5, 11.0), (5.0, 1.0)),
          ((10.5, 11.5), (15.0, 2.0)), ((10.5, 11.5), (15.5, 7.5)), ((9.5, 11.0), (11.0, 1.0))]
for (x0, y0), (x1, y1) in stalks:
    pts = line_px(x0, y0, x1, y1)
    for k, (x, y) in enumerate(pts):
        if 0 <= x < 16 and 0 <= y < 16:
            g[y][x] = "S" if k > 1 else "B"
    for k, (x, y) in enumerate(pts[2:], start=2):
        if k % 2 == 0:
            dx, dy = x1 - x0, y1 - y0
            n = (1 if dy > 0 else -1, 0) if abs(dy) > abs(dx) else (0, -1)
            for sgn in (1, -1):
                fx, fy = x + n[0] * sgn, y + n[1] * sgn
                if 0 <= fx < 16 and 0 <= fy < 16 and g[fy][fx] == ".":
                    g[fy][fx] = "f"
    tx, ty = pts[-1]
    if 0 <= tx < 16 and 0 <= ty < 16:
        g[ty][tx] = "T"
for y in range(11, 14):
    for x in range(5, 11):
        g[y][x] = "h" if y < 13 or 6 <= x <= 9 else g[y][x]
icon("axolotl_gills", g, {"h": "pink"}, {"S": "b0507c", "B": "6a2448", "f": "f8b0cc", "T": "e05a8a"})

icon("web_gland", [
    "................",
    "................",
    "......gggg......",
    "....gggggggg....",
    "...gggwggggwg...",
    "..gggggwggwggg..",
    "..ggLggwwwwggg..",
    "..gwwwwwggwggg..",
    "..gggwgggggwwg..",
    "..gggwgggLgggg..",
    "..gggwwwwwgggg..",
    "...gwggggwwgg...",
    "....ggggggwg....",
    "......gggg......",
    "................",
    "................",
], {"g": ("web", "sphere")}, {"w": "e6ead8", "L": "a6f04a"})

icon("pressurized_ink_sac", [
    "................",
    "......bBBb......",
    ".......kk.......",
    "......ssss......",
    ".....ssssss.....",
    "....ssssssss....",
    "...ssGssssssss..",
    "..ssGGsssssssss.",
    "..sssGsssssssss.",
    "..ssssssssssGss.",
    "..sssssssssGsss.",
    "...ssssssssssss.",
    "....sssssssss...",
    "...ss..ss..ss...",
    "..ss..ss....ss..",
    "................",
], {"s": ("ink", "sphere")}, {"b": "8a5a12", "B": "dcb050", "k": "3a3448", "G": "80ffc0"})
