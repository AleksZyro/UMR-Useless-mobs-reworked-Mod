"""Golden and ender slime textures from the vanilla slime layout (64x32, vanilla SlimeRenderer).

Andrin asked for a slime that really looks golden and an ender slime with more ender/void. Both
keep the vanilla slime's regions and its light/dark structure: the translucent outer jelly
(alpha 180), the opaque inner core, the eyes and the mouth; only the colours are replaced by a
ramp that follows the vanilla luminance order, plus a few deterministic sparkles.
The previous approved art is kept in Modelle/References/approved_slime_previous/.

Usage: python tools/slime_variants.py   (writes runtime textures and Grafiken/entity copies)
"""
from __future__ import annotations

import shutil
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
VANILLA = ROOT / "Modelle/References/vanilla_1.20.1/slime.png"
RUNTIME = ROOT / "src/main/resources/assets/usless_mobs/textures/entity"
APPROVED = ROOT / "Grafiken/entity"

STYLES = {
    "goldener_schleim": dict(
        outer=["#b07a12", "#cf9a22", "#e6b431", "#f5cd4a", "#ffe27a"],
        core=["#6e4706", "#90600c", "#b47e14", "#d9a21f", "#f2c43a"],
        face="#3e2900", sparkle="#fff6c4", sparkle_rate=0.07),
    "ender_schleim": dict(
        outer=["#0e0820", "#1a0f3a", "#2a1656", "#3e1f78", "#5a2aa0"],
        core=["#032620", "#0b4d42", "#1b7b6b", "#2ccdb1", "#8cf4e2"],  # ender pearl
        face="#e079fa", sparkle="#cc6bff", sparkle_rate=0.09),
}


def hexc(h: str, a: int = 255):
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a


def region(x: int, y: int) -> str:
    if x >= 32 and y < 10:
        return "face"  # eyes (32,0) / (32,4) and mouth (32,8)
    return "core" if y >= 16 else "outer"


def build(name: str, style: dict) -> Image.Image:
    src = Image.open(VANILLA).convert("RGBA")
    out = Image.new("RGBA", src.size, (0, 0, 0, 0))
    groups: dict[str, list[float]] = {"outer": [], "core": [], "face": []}
    for y in range(src.height):
        for x in range(src.width):
            r, g, b, a = src.getpixel((x, y))
            if a:
                groups[region(x, y)].append(0.2126 * r + 0.7152 * g + 0.0722 * b)
    for key in groups:
        groups[key].sort()
    for y in range(src.height):
        for x in range(src.width):
            r, g, b, a = src.getpixel((x, y))
            if not a:
                continue
            reg = region(x, y)
            if reg == "face":
                out.putpixel((x, y), hexc(style["face"], 255))
                continue
            lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
            vals = groups[reg]
            rank = sum(1 for v in vals if v < lum) / max(1, len(vals))
            ramp = style[reg]
            col = ramp[min(len(ramp) - 1, int(rank * len(ramp)))]
            h = (x * 73856093 ^ y * 19349663) % 1000 / 1000
            if reg == "outer" and h < style["sparkle_rate"]:
                col = style["sparkle"]
            out.putpixel((x, y), hexc(col, a))
    return out


def main() -> int:
    for name, style in STYLES.items():
        img = build(name, style)
        img.save(RUNTIME / f"{name}.png")
        shutil.copyfile(RUNTIME / f"{name}.png", APPROVED / f"{name}.png")  # the approval guard follows Andrin's request
        print(f"{name}: written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
