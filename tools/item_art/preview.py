import sys, importlib
from PIL import Image, ImageDraw
from px import stats

mod = importlib.import_module(sys.argv[1])
names = [n for n in mod.ICONS if (len(sys.argv) < 4 or any(k in n for k in sys.argv[3].split(",")))]
S = 6
cell = 16 * S + 40
cols = 8
rows = (len(names) + cols - 1) // cols
out = Image.new("RGBA", (cols * cell, rows * (cell + 14)), (139, 139, 139, 255))
dr = ImageDraw.Draw(out)
for k, n in enumerate(names):
    im = mod.ICONS[n]
    x, y = (k % cols) * cell, (k // cols) * (cell + 14)
    out.alpha_composite(im.resize((16 * S, 16 * S), Image.NEAREST), (x + 4, y + 4))
    out.alpha_composite(im, (x + 16 * S + 8, y + 4))
    out.alpha_composite(im.resize((32, 32), Image.NEAREST), (x + 16 * S + 6, y + 24))
    c, semi = stats(im)
    dr.text((x + 2, y + cell - 4), f"{n.split('/')[-1][:16]} {c}", fill=(0, 0, 0, 255))
out.save(sys.argv[2])
