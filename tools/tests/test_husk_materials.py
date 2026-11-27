import copy
import json
import os
from pathlib import Path
import subprocess

from PIL import Image
import pytest

ROOT=Path(__file__).resolve().parents[2]
SHEET=ROOT/'Modelle/References/husk-native-materials/husk-material-swatches-v1.png'


def pack(tmp_path):
    # Reuse a separately authorised pack run without granting script execution
    # again. Pixel verification below still checks the actual generated atlas.
    if os.environ.get('UMR_HUSK_PACKED_ATLAS'):
        return Path(os.environ['UMR_HUSK_PACKED_ATLAS'])
    out=tmp_path/'atlas.png'
    result=subprocess.run(['powershell','-NoProfile','-NonInteractive','-File',
        str(ROOT/'tools/visual_qa/pack-husk-materials.ps1'),'-Sheet',str(SHEET),
        '-Palette',str(ROOT/'Modelle/Exports/geckolib_husk_limb_candidate/rooted_husk/rooted_husk.png'),
        '-Output',str(out)],capture_output=True,text=True,timeout=20)
    assert result.returncode==0,result.stderr
    return out


def test_atlas_copies_exact_source_pixels_and_protects_palette(tmp_path):
    atlas=Image.open(pack(tmp_path)).convert('RGBA'); source=Image.open(SHEET).convert('RGBA')
    palette=Image.open(ROOT/'Modelle/Exports/geckolib_husk_limb_candidate/rooted_husk/rooted_husk.png').convert('RGBA')
    assert atlas.size==(128,128)
    assert atlas.crop((0,96,16,112)).tobytes()==palette.tobytes()
    for tile in range(6):
        x,y=tile%3*32,tile//3*32
        for ty in range(32):
            for tx in range(32):
                u,v=max(0,min(27,tx-2)),max(0,min(27,ty-2))
                sx=tile%3*512+int((u+.5)*512/28)
                sy=tile//3*512+int((v+.5)*512/28)
                assert atlas.getpixel((x+tx,y+ty))==source.getpixel((sx,sy))


def test_material_candidate_changes_only_uv_and_texture(tmp_path):
    from tools.visual_qa.author_husk_materials import build,SOURCE
    atlas=pack(tmp_path); old=json.loads(SOURCE.read_text())
    path=build(atlas,tmp_path/'candidate'); doc=json.loads(path.read_text())
    assert doc['outliner']==old['outliner'] and doc['animations']==old['animations']
    stripped=lambda e:{k:v for k,v in e.items() if k!='faces'}
    assert [stripped(e) for e in doc['elements']]==[stripped(e) for e in old['elements']]
    assert doc['resolution']=={'width':128,'height':128}
    for before,after in zip(old['elements'],doc['elements']):
        for face in before['faces']:
            uv=after['faces'][face]['uv']
            assert 0<=uv[0]<uv[2]<=128 and 0<=uv[1]<uv[3]<=128
            if before['faces'][face]['uv'][:2]==[7.125,2.125]:
                assert uv==[7.125,98.125,7.875,98.875]
    with pytest.raises(ValueError,match='exists'): build(atlas,path.parent)


def test_material_selector_rejects_incomplete_husk_configuration():
    prefix=(ROOT/'tools/visual_qa/run-gecko-idle-review.ps1').read_text().split('$qaRoot=',1)[0]
    for flags,accepted in [('-Mob rooted_husk -HeadStudy -BodyStudy -LimbStudy -MaterialStudy',True),
                           ('-MaterialStudy',False),('-Mob rooted_husk -HeadStudy -MaterialStudy',False)]:
        result=subprocess.run(['powershell','-NoProfile','-NonInteractive','-Command',
            '& {\n'+prefix+"\nWrite-Output 'VALIDATED'\n} -ReviewName parameter-test "+flags],
            capture_output=True,text=True,timeout=20)
        assert (result.returncode==0 and 'VALIDATED' in result.stdout)==accepted,result.stderr


def test_actual_material_client_used_new_atlas_and_unchanged_rigid_geometry():
    from tools.visual_qa.gecko_review_inputs import audit_archive
    from tools.visual_qa.author_husk_materials import SOURCE
    review=ROOT/'Modelle/Exports/model_qa/rooted-husk-material-20260903'
    assert audit_archive(review/'inputs')['runtime_files']==3
    doc=json.loads((review/'inputs/rooted_husk.bbmodel').read_text())
    before=json.loads(SOURCE.read_text())
    assert doc['outliner']==before['outliner']
    assert doc['animations']==before['animations']
    stripped=lambda c:{k:v for k,v in c.items() if k!='faces'}
    assert [stripped(c) for c in doc['elements']]==[stripped(c) for c in before['elements']]
    assert len(doc['elements'])==126
    atlas=Image.open(review/'inputs/rooted_husk.png').convert('RGBA')
    palette=Image.open(SOURCE.with_suffix('.png')).convert('RGBA')
    assert atlas.size==(128,128)
    assert atlas.crop((0,96,16,112)).tobytes()==palette.tobytes()
    geo=json.loads((review/'inputs/rooted_husk.geo.json').read_text())['minecraft:geometry'][0]
    assert geo['description']['texture_width']==geo['description']['texture_height']==128
    pictures=list(review.glob('*.pose.json'))
    assert len(pictures)==12
    for path in pictures:
        f=json.loads(path.read_text())
        assert f['render_frame']==f['capture_frame']
        assert f['render_ready_tick']==f['capture_ready_tick']
        assert len(f['bones'])==19
        assert f['axe_draws']==1
        assert (review/f['screenshot']).is_file()
