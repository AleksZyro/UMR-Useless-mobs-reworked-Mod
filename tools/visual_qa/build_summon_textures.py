"""Textures for the UMR summons and variants, painted on the vanilla layouts (Minecraft-native).

Each texture keeps the vanilla model's UV layout and its light/dark structure: every painted pixel
is mapped by its luminance rank (inside its region) onto a new material ramp, so folds, edges and
shading stay where Mojang put them. Glowing parts go into a separate "_eyes" texture that the
renderer draws full-bright (vanilla EyesLayer), like a spider's eyes.

- root_spirit(_charging): the Living Warden's root spirit on the vex model: bark body with moss,
  leaf wings with veins, eyes of green sap; charging opens glowing sap cracks.
- witch_hound: the witch's hunting hound on the wolf model: charcoal-violet fur, acid-green eyes.
- witch_decoy: the witch's rabbit decoy: a translucent lilac illusion with magenta eyes.
- star_schleim: the Celestial Slime's star minion on the slime layout: night-blue gel with stars.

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


# ---------------------------------------------------------------- root spirit (vex layout 32x32)
BARK = ["#2a1a0e", "#43291a", "#5e3c22", "#7a5230", "#9a6c40"]
LEAF = ["#1f3d12", "#2e5a16", "#46801f", "#68a82c", "#9ad04a"]
SAP = ["#9cff6a", "#e0ffc0"]


def vex_region(x, y, c):
    return "wing" if y >= 21 and x >= 14 else "body"


def root_spirit(charging: bool):
    src = Image.open(REF / ("vex_charging.png" if charging else "vex.png")).convert("RGBA")

    def special(x, y, c):
        if y < 16 and lum(c) > 215:  # the vex's white eyes -> green sap light
            return hexc(SAP[1] if x % 2 else SAP[0]), True
        if charging and c[0] > c[1] + 40 and lum(c) < 95:  # only the vex's dark red veins -> thin sap cracks
            return hexc(SAP[0]), True
        if vex_region(x, y, c) == "body" and y < 8 and lum(c) > 175:
            return hexc("#557d2c"), False  # moss on top of the head
        return None

    return recolor(src, vex_region, {"body": BARK, "wing": LEAF}, special=special)


# ---------------------------------------------------------------- witch hound (wolf layout 64x32)
FUR = ["#1e1824", "#2e2438", "#43364f", "#5e4d6c", "#83709a"]  # charcoal violet, still readable
ACID = ["#7dff3a", "#d8ff9a"]


def witch_hound():
    src = Image.open(REF / "wolf_angry.png").convert("RGBA")

    def special(x, y, c):
        if c[0] > 150 and c[1] < 80:  # the angry wolf's red eyes -> acid green
            return hexc(ACID[1] if c[0] > 200 else ACID[0]), True
        if lum(c) < 40:
            return c, False  # nose, mouth and lips stay dark
        return None

    return recolor(src, lambda x, y, c: "fur", {"fur": FUR}, special=special)


# ---------------------------------------------------------------- witch decoy (rabbit layout 64x32)
ILLUSION = ["#5a3a78", "#7a52a0", "#9c76c4", "#c2a2e4", "#e8d8ff"]


def witch_decoy():
    src = Image.open(REF / "white.png").convert("RGBA")

    def special(x, y, c):
        if c[0] > 150 and c[1] < 90:  # red rabbit eyes -> magenta glow
            return hexc("#ff4fd8"), True
        return None

    return recolor(src, lambda x, y, c: "body", {"body": ILLUSION}, alpha=175, special=special)


# ---------------------------------------------------------------- star slime (slime layout 64x32)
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
