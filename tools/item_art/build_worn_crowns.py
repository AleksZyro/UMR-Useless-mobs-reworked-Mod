"""Paint the 64x64 worn-crown textures for KingCrownWornModel (king/netherite krone in the helmet slot,
royal path crowns via PathCrownCurioRenderer) (box UVs in the lower half)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from PIL import Image
from px import hx

GOLD = dict(hi="fff7a8", li="fdf55f", mid="e9b115", dk="c2810e", out="8a5a06",
            vel="7e1226", vel_dk="5e0a1a", vel_li="a01c34",
            gems=["d8233a", "2f62e6", "1fae52"], gem_hi="ffffff")
NETH = dict(hi="8a8488", li="5a575a", mid="4d494d", dk="31292a", out="1d1719",
            vel="3a0a14", vel_dk="24060c", vel_li="5a1020",
            gems=["7ae6ff", "7ae6ff", "7ae6ff"], gem_hi="ffffff", trim="c2810e")

# royal path crowns (Curios, PathCrownCurioRenderer)
VOID = dict(hi="5a4880", li="3e3058", mid="2c2240", dk="1c1428", out="0e0a16",
            vel="45206a", vel_dk="2a0f44", vel_li="7034a0",
            gems=["e46cf0", "b38ef3", "b38ef3"], gem_hi="ffd0ff", trim="8d6acc")
CELESTIAL = dict(hi="ffffff", li="f4f6fa", mid="d8e0ea", dk="a8b8cc", out="6a7c96",
                 vel="2f6fae", vel_dk="163a64", vel_li="58a8e6",
                 gems=["9adcff", "e9b115", "e9b115"], gem_hi="ffffff", trim="e9b115")
LIVING = dict(hi="a88450", li="8c6638", mid="6b4824", dk="4a3016", out="2a1a0c",
              vel="2f5e1a", vel_dk="17320e", vel_li="4b8a28",
              gems=["17dd62", "74b83e", "74b83e"], gem_hi="dbffeb", trim="74b83e")


def faces(u, v, w, h, d):
    """Minecraft box UV: name -> (x0, y0, width, height)."""
    return {
        "up": (u + d, v, w, d),
        "down": (u + d + w, v, w, d),
        "right": (u, v + d, d, h),       # -x side (entity's right), seen from outside
        "front": (u + d, v + d, w, h),   # -z (north, face side)
        "left": (u + d + w, v + d, d, h),
        "back": (u + 2 * d + w, v + d, w, h),
    }


def fill(img, rect, col):
    x0, y0, w, h = rect
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            img.putpixel((x, y), hx(col))


def band_side(img, rect, P, gems=None, inner=False):
    """3 px band face: top row light, middle mid, bottom dark; rivets/gems along the middle."""
    x0, y0, w, h = rect
    if inner:
        fill(img, rect, P["dk"])
        for x in range(x0, x0 + w):
            img.putpixel((x, y0 + h - 1), hx(P["out"]))
        return
    for x in range(x0, x0 + w):
        img.putpixel((x, y0), hx(P["li"]))
        img.putpixel((x, y0 + 1), hx(P["mid"]))
        img.putpixel((x, y0 + 2), hx(P["dk"]))
    img.putpixel((x0, y0), hx(P["hi"]))
    if gems:
        for gx, col in gems:
            img.putpixel((x0 + gx, y0 + 1), hx(col))


def paint(P, out):
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    g0, g1, g2 = P["gems"]
    # band front 10x3x1 at (0,32): gems on the outward (front) face
    f = faces(0, 32, 10, 3, 1)
    fill(img, f["up"], P["li"]); fill(img, f["down"], P["out"])
    band_side(img, f["front"], P, gems=[(1, g2), (4, g0), (5, g0), (8, g1)])
    band_side(img, f["back"], P, inner=True)
    band_side(img, f["right"], P); band_side(img, f["left"], P)
    # band back 10x3x1 at (0,36): outward face is "back"
    f = faces(0, 36, 10, 3, 1)
    fill(img, f["up"], P["li"]); fill(img, f["down"], P["out"])
    band_side(img, f["back"], P, gems=[(1, g1), (4, g0), (5, g0), (8, g2)])
    band_side(img, f["front"], P, inner=True)
    band_side(img, f["right"], P); band_side(img, f["left"], P)
    # side bands 1x3x8: left band (+x) outward face is "left", right band (-x) outward is "right"
    for (u, v), outward in (((24, 32), "left"), ((42, 32), "right")):
        f = faces(u, v, 1, 3, 8)
        fill(img, f["up"], P["li"]); fill(img, f["down"], P["out"])
        band_side(img, f[outward], P, gems=[(2, g1), (3, g0), (4, g0), (5, g2)] if False else [(3, g0), (4, g0)])
        band_side(img, f["left" if outward == "right" else "right"], P, inner=True)
        band_side(img, f["front"], P); band_side(img, f["back"], P)
    # posts 1x2x1 at (0,44), points 2x3x1 at (8,44), side points 1x3x2 at (14,44), nubs 1x1x1 at (20,44)
    for (u, v, w, h, d) in ((0, 44, 1, 2, 1), (8, 44, 2, 3, 1), (14, 44, 1, 3, 2), (20, 44, 1, 1, 1)):
        f = faces(u, v, w, h, d)
        fill(img, f["up"], P["hi"]); fill(img, f["down"], P["out"])
        for name in ("front", "back", "left", "right"):
            x0, y0, fw, fh = f[name]
            for y in range(y0, y0 + fh):
                for x in range(x0, x0 + fw):
                    k = y - y0
                    col = P["li"] if k == 0 else P["mid"] if k < fh - 1 else P["dk"]
                    if fh == 1:
                        col = P["li"]
                    img.putpixel((x, y), hx(col))
        if (w, h) == (2, 3):  # gem on the tall front/back points
            for name in ("front", "back"):
                x0, y0, fw, fh = f[name]
                img.putpixel((x0, y0 + 1), hx(g0)); img.putpixel((x0 + 1, y0 + 1), hx(g0))
                img.putpixel((x0, y0), hx(P["hi"]))
        if (w, h, d) == (1, 3, 2):
            for name in ("left", "right"):
                x0, y0, fw, fh = f[name]
                img.putpixel((x0, y0 + 1), hx(g0)); img.putpixel((x0 + 1, y0 + 1), hx(g0))
    # velvet cap 8x2x8 at (0,50): top velvet with a cross of gold trim, sides velvet
    f = faces(0, 50, 8, 2, 8)
    x0, y0, w, h = f["up"]
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            dx, dy = x - x0, y - y0
            col = P["vel"]
            if (dx + dy) % 4 == 0:
                col = P["vel_li"]
            if dx in (3, 4) or dy in (3, 4):
                col = P.get("trim", P["mid"])
            img.putpixel((x, y), hx(col))
    for name in ("front", "back", "left", "right"):
        x0, y0, fw, fh = f[name]
        for x in range(x0, x0 + fw):
            img.putpixel((x, y0), hx(P["vel_li"]))
            img.putpixel((x, y0 + 1), hx(P["vel_dk"]))
    fill(img, f["down"], P["vel_dk"])
    # orb 2x2x2 at (32,50)
    f = faces(32, 50, 2, 2, 2)
    fill(img, f["up"], P["hi"]); fill(img, f["down"], P["dk"])
    for name in ("front", "back", "left", "right"):
        x0, y0, fw, fh = f[name]
        img.putpixel((x0, y0), hx(P["hi"])); img.putpixel((x0 + 1, y0), hx(P["li"]))
        img.putpixel((x0, y0 + 1), hx(P["mid"])); img.putpixel((x0 + 1, y0 + 1), hx(P["dk"]))
    img.save(out)
    return img


if __name__ == "__main__":
    d = sys.argv[1] if len(sys.argv) > 1 else str(Path(__file__).resolve().parents[2] / "src/main/resources/assets/usless_mobs/textures/models/armor")
    paint(GOLD, d + "/king_slime_krone_worn.png")
    paint(NETH, d + "/netherite_kings_krone_worn.png")
    paint(VOID, d + "/royal_void_crown_worn.png")
    paint(CELESTIAL, d + "/royal_celestial_crown_worn.png")
    paint(LIVING, d + "/royal_living_crown_worn.png")
