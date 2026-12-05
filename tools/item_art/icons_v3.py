"""Third pass (gear quality pass 30.11.2026): fully hand-authored 16x16 icons with explicit per-item palettes.

Every icon is one grid of palette letters ('.' = transparent). Rules: 1-px outline in the darkest tone of the
material (never pure black), light from the top left, 4-5 hue-shifted tones per material, one crisp highlight,
opaque or fully transparent pixels only. Replaces the weaker icons_v2 / icons_crystals versions of:
lore_tome, web_gland, living_tissue, potion_of_life, pressurized_ink_sac, giant_squid_trophy,
giant_glow_squid_trophy, dark_crystal, awakened_void_crystal, awakened_celestial_crystal and balance_catalyst.
"""
from __future__ import annotations

from PIL import Image

ICONS: dict[str, Image.Image] = {}


def _rgb(h: str):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


def icon(name: str, grid: list[str], pal: dict[str, str]) -> Image.Image:
    assert len(grid) == 16, (name, len(grid))
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y, row in enumerate(grid):
        assert len(row) == 16, (name, y, row, len(row))
        for x, ch in enumerate(row):
            if ch != ".":
                img.putpixel((x, y), _rgb(pal[ch]))
    ICONS[name] = img
    return img


# --------------------------------------------------------------------------------------------- lore tome
# Old leather tome seen slightly turned: banded spine on the left, gold corner caps, page edge on the right,
# a gold-framed amethyst eye on the cover.
icon("lore_tome", [
    "................",
    ".oooooooooooooo.",
    "osSoYCCCCCCCYPo.",
    "oSSoCCCCCCCCcPo.",
    "osSoCCCbbbbCcpo.",
    "ogGoCCbeEebCcPo.",
    "osSoCCbEHEbCcpo.",
    "oSSoCCbeEebCcPo.",
    "osSoCCCbbbbCcpo.",
    "ogGoCCCCCCCCcPo.",
    "osSoCCCCCCCCcpo.",
    "oSSoCcccccccCPo.",
    "osSoYkkkkkkkYpo.",
    ".oooooooooooooo.",
    "................",
    "................",
], {"o": "2a140c", "s": "4a2412", "C": "8a4a26", "c": "6a361a", "k": "4a2412", "b": "c2810e",
    "Y": "fdf55f", "g": "c2810e", "P": "efe6cc", "p": "c8bc98", "e": "5a1e8a", "E": "9a4ae0",
    "H": "eac4ff", "S": "6a3a1e", "G": "fdf55f"})

# --------------------------------------------------------------------------------------------- web gland
# Pale silk gland: a round venom-green sac with dark veins, a spinneret nub at the bottom and a silk thread.
icon("web_gland", [
    "................",
    "......ooo.......",
    "....ooMMmoo.....",
    "...oMHMWWmmo....",
    "..oMHMWmmWWdo...",
    "..oMWWmmmmmWo...",
    ".oMMmWWmmmmdWo..",
    ".oMmmmmWWmmdWo..",
    ".oWWmmmmmWWddo..",
    "..oWWmmmmmmdo...",
    "..oddWWdddWWo...",
    "...ooddddWo.....",
    ".....oSso.......",
    "....W.oo........",
    "...W..W.........",
    "..W.............",
], {"o": "2a1820", "M": "b07890", "H": "e8c4d0", "m": "8a5470", "d": "5e3448", "W": "f0f0ea", "S": "e0d8c8", "s": "a89880"})

# --------------------------------------------------------------------------------------------- living tissue
# A slab of living flesh: pink-red meat with pale fat streak and a living moss/leaf growth on top.
icon("living_tissue", [
    "................",
    "................",
    "..........ooo...",
    "........ooRRro..",
    "......ooRRWRrro.",
    ".....oRRRWWRrro.",
    "....oRRWWRRrrgo.",
    "...oRRWRRRRLgeo.",
    "..oRRRRRRrLLgeo.",
    "..oRrRRRRrgLeo..",
    ".oRrrRRrrgFLeo..",
    ".orrrrrrrgLeo...",
    ".oddrrrrdeeo....",
    "..oodddddoo.....",
    "....ooooo.......",
    "................",
], {"o": "3a0e12", "R": "c8505a", "r": "9a2e3c", "d": "6a1a26", "W": "f0b8a8",
    "G": "6aa83a", "g": "3e7424", "F": "9ad458", "e": "2e5a1a", "L": "8cd04a", "l": "4e8a2a"})

# --------------------------------------------------------------------------------------------- potion of life
# Round flask, cork stopper, emerald life liquid with a bright heart bubble.
icon("potion_of_life", [
    "................",
    "......oooo......",
    ".....oKKkko.....",
    "......oKko......",
    "......oGgo......",
    "......oGgo......",
    ".....oGGggo.....",
    "....oGLLLLgo....",
    "...oGLHLLLlgo...",
    "...oGLrLrLlgo...",
    "...oGrhrrrlgo...",
    "...oLLrrrllgo...",
    "...olLLrlllgo...",
    "....olllllgo....",
    ".....oooooo.....",
    "................",
], {"o": "1e2e34", "K": "b08450", "k": "6e4a26", "G": "d4ecf4", "g": "86a6b4",
    "L": "5ed46a", "l": "2e9a48", "H": "e4ffe0", "h": "ffb8c0", "r": "e8344a"})

# --------------------------------------------------------------------------------------------- pressurized ink sac
# Vanilla-like ink sac shape, bulging, tied off with a brass valve cap and pressure rivets.
icon("pressurized_ink_sac", [
    "................",
    "..........oo....",
    ".........oBbo...",
    "........oBYbbo..",
    "........obbbao..",
    ".....ooooaaoo...",
    "...ooIIiiooo....",
    "..oIIHIiiiio....",
    ".oIHIIiiiiiio...",
    ".oBYBBbbbbaao...",
    ".oiIiiiidddio...",
    ".oiiiiidddddo...",
    "..oiidddddddo...",
    "...ooddddoo.....",
    ".....oooo.......",
    "................",
], {"o": "0e0e1a", "I": "4a4a6a", "H": "8a8ab4", "i": "34344e", "d": "22223a",
    "B": "dcb050", "Y": "fff0a0", "b": "b8862a", "a": "7a5414"})

# --------------------------------------------------------------------------------------------- squid trophies
# A hunting trophy: dark-oak plaque with a gold rim; the squid head mounted on it, tentacles hanging below.
SQUID_TROPHY = [
    "......oooo......",
    ".....oSSSso.....",
    "....oSHSSsso....",
    "....oSSSSsso....",
    "...ooSESsEsoo...",
    "..oPoSSSssssoPo.",
    ".oPGosSssssoGPo.",
    ".oPGotsotsotGPo.",
    ".oPGotootsotGPo.",
    ".oPGPotoPtoPGPo.",
    ".oPGPoto.toPGPo.",
    ".opGPPoPPoPPGpo.",
    "..opGGGGGGGGpo..",
    "...oppppppppo...",
    "....oooooooo....",
    "................",
]
icon("giant_squid_trophy", SQUID_TROPHY, {
    "o": "0e1824", "S": "3a6a8c", "H": "8cc0dc", "s": "24486a", "t": "2e5a7a", "E": "e8f4f8",
    "P": "8a5a32", "p": "5a3a1e", "G": "e9b115"})
icon("giant_glow_squid_trophy", SQUID_TROPHY, {
    "o": "0a2a2a", "S": "1e8a8a", "H": "8affe8", "s": "14606a", "t": "2ab0a0", "E": "c8fff0",
    "P": "8a5a32", "p": "5a3a1e", "G": "e9b115"})

# --------------------------------------------------------------------------------------------- dark crystal
# A long obsidian-black shard, diagonal like the vanilla echo shard: three facets, bright ridge, violet chips.
icon("dark_crystal", [
    "................",
    "............oo..",
    "...........ohwo.",
    "..........ohlmo.",
    ".........ohllmo.",
    "........ohllmdo.",
    ".......ohlvlmdo.",
    "......ohllmmdo..",
    ".....ohllvmdo...",
    "....ohllmmdo....",
    "...ohllmmdo.....",
    "..ohwlmmdo......",
    "..olllmdo.......",
    "..oldmdo........",
    "...oooo.........",
    "................",
], {"o": "0a0810", "d": "1c1628", "m": "2e2440", "l": "4a3c66", "h": "8c74b8", "w": "eadcff",
    "v": "9a5ae6"})

# --------------------------------------------------------------------------------------------- awakened crystals
# Same family as awakened_living_crystal: the dormant cluster set on a gold base with a set gem, sparkles.
AWAKENED = [
    "........aa......",
    "...d...abca.....",
    "..ddd..abca..d..",
    "...d..abbcda....",
    "......abbcda....",
    ".aa...aeccda..aa",
    ".aba..aeccda.abc",
    ".abca.aeccda.abc",
    ".abcaaaeccdaaaea",
    "..aecaaeccdaaea.",
    "..aecaaeccdaeca.",
    "..aaaaaaaaaaaa..",
    "..gYYhYYYjkkkg..",
    "..gYkgGGgkkjkg..",
    "...ll.llll.ll...",
    "..l...l..l...l..",
]
icon("awakened_void_crystal", AWAKENED, {
    "a": "1c0a2c", "b": "e6b8ff", "c": "7034a0", "d": "ff8cf4", "e": "a35ad6",
    "g": "8a5a06", "Y": "fdf55f", "h": "e9b115", "j": "e9b115", "k": "c2810e", "G": "e46cf0",
    "l": "2a1a0c"})
icon("awakened_celestial_crystal", AWAKENED, {
    "a": "163a64", "b": "ffffff", "c": "58a8e6", "d": "ffffff", "e": "9adcff",
    "g": "8a5a06", "Y": "fdf55f", "h": "e9b115", "j": "e9b115", "k": "c2810e", "G": "6ad8ff",
    "l": "2a1a0c"})

# --------------------------------------------------------------------------------------------- balance catalyst
# Gold ring (Minecraft gold ramp, lit top-left) holding a clean onyx/ivory yin-yang, on a short gold foot.
TAIJI = [
    "..WXXX..",
    ".WWXXXX.",
    "WWWXWXXX",
    "WWWXXXXX",
    "WWWWWXXX",
    "WWWXWWXX",
    ".WWWWWX.",
    "..WWWX..",
]
GOLD = {"o": "5a3a04", "k": "8a5a06", "g": "c2810e", "G": "e9b115", "y": "fdf55f", "Y": "fff7a8",
        "W": "fbfaf3", "w": "d8d4c4", "X": "18161d"}


def _catalyst() -> list[str]:
    import math
    rows = []
    for y in range(16):
        row = ""
        for x in range(16):
            cx, cy = x + 0.5 - 8.0, y + 0.5 - 7.5
            d = math.hypot(cx, cy)
            tx, ty = x - 4, y - 4 + 0  # taiji 8x8 at x4..11, y3..10 (shifted below)
            ty = y - 3
            ch = "."
            if 0 <= tx < 8 and 0 <= ty < 8 and TAIJI[ty][tx] != ".":
                ch = TAIJI[ty][tx]
            elif d <= 5.6:
                lit = -(cx + cy) / max(d, 0.01)  # +1 = top-left
                ch = "Y" if lit > 0.75 else "y" if lit > 0.2 else "G" if lit > -0.35 else "g" if lit > -0.8 else "k"
                if d > 4.75:
                    ch = {"Y": "y", "y": "G", "G": "g", "g": "k", "k": "k"}[ch]
            elif d <= 6.5:
                ch = "o"
            row += ch
        rows.append(row)
    # inner shade: the ivory half gets a soft shadow along the ring on its lower left
    rows[9] = rows[9][:5] + "w" + rows[9][6:]
    rows[8] = rows[8][:4] + "w" + rows[8][5:]
    # foot: collar, stem and base plate
    rows[14] = ".....okGGgko....".ljust(16, ".")
    rows[15] = "....oooooooo....".ljust(16, ".")
    return rows


icon("balance_catalyst", _catalyst(), GOLD)

# --------------------------------------------------------------------------------------------- krone gem swatch
# crown_gem.png: faceted diamond swatch for king_slime_krone / netherite_kings_krone. Their gem faces sample
# uv 3..13 (and 1..15 / 2..14), so the facets fill the whole square: crisp planes instead of a soft blob.
CROWN_GEM = [
    "oooooooooooooooo",
    "oddddddddddddddo",
    "odHHWWWWWWWWLmdo",
    "odHHHWWWWWWLLmdo",
    "odWHHWWWWWLLmmdo",
    "odWWHHWWWLLLmmdo",
    "odWWWHHWLLLmmmdo",
    "odWWWWHLLLmmmmdo",
    "odLLLLLmmmmmmmdo",
    "odLLLLmmmmmmkkdo",
    "odLLLmmmmmmkkkdo",
    "odLLmmmmmmkkkkdo",
    "odLmmmmmmkkkkkdo",
    "odmmmmmmkkkkkkdo",
    "oddddddddddddddo",
    "oooooooooooooooo",
]
icon("crown_gem", CROWN_GEM, {"o": "0e2a4a", "d": "1f5a8c", "k": "2e86c8", "m": "4ab4ec", "L": "8ae0ff",
                              "W": "c8f4ff", "H": "ffffff"})
