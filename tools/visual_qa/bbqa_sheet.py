import sys
from PIL import Image, ImageDraw
mob = sys.argv[1]; names = sys.argv[2].split(",")
tiles = []
for n in names:
    try: im = Image.open(f"run/screenshots/umr-bbqa-{mob}-{n}.png").convert("RGB")
    except FileNotFoundError: continue
    w, h = im.size; im = im.crop((w//2-400, h//2-260, w//2+400, h//2+240)).resize((400, 250))
    d = ImageDraw.Draw(im); d.rectangle((0,0,110,14), fill=(0,0,0)); d.text((3,1), n, fill=(255,255,255)); tiles.append(im)
cols = 4; rows = (len(tiles)+cols-1)//cols
s = Image.new("RGB", (cols*400, rows*250), (40,40,40))
for i, t in enumerate(tiles): s.paste(t, ((i%cols)*400, (i//cols)*250))
import os; os.makedirs(f"Modelle/Blockbench/{mob}/qa", exist_ok=True); s.save(f"Modelle/Blockbench/{mob}/qa/client_qa.png")
