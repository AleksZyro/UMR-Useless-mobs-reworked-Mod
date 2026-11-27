"""Remap native Husk UVs to a packaged generated sheet, preserving geometry."""
import argparse
import base64
import json
import math
from pathlib import Path
import zlib

ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'Modelle/Exports/geckolib_husk_limb_candidate/rooted_husk/rooted_husk.bbmodel'
TILES={(4,0):0,(0,1):1,(13,0):2,(5,0):3,(0,3):4}


def build(atlas,output):
    output=Path(output)
    if output.exists(): raise ValueError('Candidate exists; never overwrite')
    png=Path(atlas).read_bytes()
    if png[:8]!=b'\x89PNG\r\n\x1a\n' or int.from_bytes(png[16:20],'big')!=128 or int.from_bytes(png[20:24],'big')!=128:
        raise ValueError('Requires packaged 128x128 PNG')
    doc=json.loads(SOURCE.read_text())
    for cube in doc['elements']:
        size=[b-a for a,b in zip(cube['from'],cube['to'])]
        for face,data in cube['faces'].items():
            old=data['uv']; swatch=tuple(math.floor(v) for v in old[:2])
            if swatch==(7,2):
                data['uv']=[old[0],old[1]+96,old[2],old[3]+96]
                continue
            tile=TILES[swatch]
            if face=='up' and tile in (0,1,2): tile=5
            axes=(0,1) if face in ('north','south') else ((2,1) if face in ('east','west') else (0,2))
            width,height=[max(1,math.ceil(size[a]*4)) for a in axes]
            if max(width,height)>28: raise ValueError('Face exceeds material tile; do not squash UVs')
            seed=zlib.crc32((cube['name']+':'+face).encode())
            u=tile%3*32+2+seed%(29-width)
            v=tile//3*32+2+(seed//31)%(29-height)
            data['uv']=[u,v,u+width,v+height]
    doc['resolution']={'width':128,'height':128}
    doc['textures'][0]['source']='data:image/png;base64,'+base64.b64encode(png).decode()
    for key in ('width','height','uv_width','uv_height'):
        if key in doc['textures'][0]: doc['textures'][0][key]=128
    doc['name']='Rooted Husk Generated Bark Material Candidate'
    doc['umr_material_review']={'source':str(SOURCE.relative_to(ROOT)),
        'sheet':'Modelle/References/husk-native-materials/husk-material-swatches-v1.png',
        'generated_with':'built-in ChatGPT imagegen','geometry_unchanged':True,
        'protected_palette_offset':[0,96],'visual_approval':False,'editor_ui_verified':False}
    output.mkdir(parents=True)
    path=output/'rooted_husk.bbmodel'
    path.write_text(json.dumps(doc,separators=(',',':')),encoding='utf-8')
    (output/'rooted_husk.png').write_bytes(png)
    return path


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('atlas',type=Path); parser.add_argument('output',type=Path)
    args=parser.parse_args(); print(build(args.atlas,args.output))
