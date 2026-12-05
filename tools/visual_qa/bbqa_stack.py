import sys
from PIL import Image
mobs = sys.argv[1].split(","); out = sys.argv[2]
sheets = [Image.open(f"Modelle/Blockbench/{m}/qa/client_qa.png").convert("RGB") for m in mobs]
w = 1200; ims = [s.resize((w, int(s.height * w / s.width))) for s in sheets]
canvas = Image.new("RGB", (w, sum(i.height for i in ims)), (20, 20, 20)); y = 0
for i in ims: canvas.paste(i, (0, y)); y += i.height
canvas.save(out)
