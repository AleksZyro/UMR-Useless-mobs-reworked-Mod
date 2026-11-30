import sys
from pathlib import Path
from PIL import Image
sys.path.insert(0, str(Path(__file__).parent))
import sprites as S
from tools_v3 import TOOLS
out = Image.new('RGBA', (16 * 12 * 5, 16 * 12 * 2), (139, 139, 139, 255))
for r, kind in enumerate(['balance', 'celestial']):
    pal = dict(S.PAL[kind])
    for c, t in enumerate(['axe', 'pickaxe', 'shovel', 'hoe']):
        out.alpha_composite(S.render(TOOLS[kind][t](), pal).resize((192, 192), Image.NEAREST), (c * 192, r * 192))
out.save(sys.argv[1])
