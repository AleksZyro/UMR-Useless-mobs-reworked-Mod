"""Build the vanilla-style 16x16 item icons (slime set, compasses, mob drops, crystals, sith/soul,
corrupted, templates) and write them into the resource roots.

Usage: python tools/item_art/build_item_icons_16.py [--dry]
Preview sheet: python tools/item_art/preview.py icons_v2 out.png  (run from tools/item_art)

Write the 16x16 icons into the resource roots (path resolved from the item model's layer0)."""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import icons_slime, icons_drops, icons_crystals, icons_misc, icons_v2, icons_v3
from px import stats

ROOT = Path(__file__).resolve().parents[2].as_posix()
ROOTS = ["src/main/resources", "src/main/mobs/endermite/resources"]

ALL = {}
for m in (icons_slime, icons_drops, icons_crystals, icons_misc, icons_v2, icons_v3):  # later modules win
    for k, v in m.ICONS.items():
        ALL[k] = v


def texture_for(item):
    for r in ROOTS:
        mp = f"{ROOT}/{r}/assets/usless_mobs/models/item/{item}.json"
        if os.path.exists(mp):
            d = json.load(open(mp, encoding="utf8"))
            ref = d["textures"]["layer0"].split(":")[1]
            for r2 in ROOTS:
                tp = f"{ROOT}/{r2}/assets/usless_mobs/textures/{ref}.png"
                if os.path.exists(tp):
                    return tp
    # compass frames and others named by texture path
    for r in ROOTS:
        tp = f"{ROOT}/{r}/assets/usless_mobs/textures/item/{item}.png"
        if os.path.exists(tp):
            return tp
    raise FileNotFoundError(item)


written = []
SKIP: set[str] = set()  # balance_catalyst is authored in icons_v3 (gear quality pass)
for name, img in sorted(ALL.items()):
    if name in SKIP:
        continue
    assert img.size == (16, 16)
    cols, semi = stats(img)
    assert semi == 0, name
    path = texture_for(name) if "/" not in name else f"{ROOT}/src/main/resources/assets/usless_mobs/textures/item/{name}.png"
    assert os.path.exists(path), path
    if "--dry" not in sys.argv:
        img.save(path)
    written.append((name, os.path.relpath(path, ROOT).replace("\\", "/"), cols))
# unused legacy single-frame compass textures follow frame 0
if "--dry" not in sys.argv:
    ALL["slime_kompass_00"].save(f"{ROOT}/src/main/resources/assets/usless_mobs/textures/item/slime_kompass.png")
    ALL["soul_compass/soul_compass_00"].save(f"{ROOT}/src/main/resources/assets/usless_mobs/textures/item/soul_compass.png")
for w in written:
    print(*w)
print(len(written), "icons")
