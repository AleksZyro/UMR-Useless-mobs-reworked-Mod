"""Death-only scope, real exporter and dense floor checks; not client visual approval."""
import importlib.util
import json
import math
from pathlib import Path
import pytest

ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('death_v08',ROOT/'tools/visual_qa/silverfish_death_v08.py')
d=importlib.util.module_from_spec(spec);spec.loader.exec_module(d)
old=json.loads(d.SOURCE.read_text(encoding='utf8'))
new=json.loads((d.OUT/'model/silverfish-death-curl.bbmodel').read_text(encoding='utf8'))


def test_only_death_changes():
    assert {k:v for k,v in old.items() if k!='animations'}=={k:v for k,v in new.items() if k!='animations'}
    assert [a for a in old['animations'] if not a['name'].endswith('.death')]==[a for a in new['animations'] if not a['name'].endswith('.death')]
    assert new==d.construct(old)


def test_official_export_preserves_other_four_clips():
    exported=json.loads((d.OUT/'rig/silverfish_v08.animation.json').read_text())
    previous=json.loads((d.ASSETS/'animations/silverfish_v06.animation.json').read_text())
    for name,clip in previous['animations'].items():
        if not name.endswith('.death'): assert exported['animations'][name]==clip
    spec=importlib.util.spec_from_file_location('export_check',ROOT/'tools/skill_lab/silverfish_animation_v06/finish.py')
    f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f)
    assert f.verify_export(new,exported)>1000


def test_upside_down_curl_then_still_hold():
    death=d.b.parse(new)['death']
    assert death['duration']==1.8 and death['loop']=='hold'
    assert len(death['tracks'])==23
    assert death['tracks']['root']['rotation'][-1][1]==[0,0,180]
    for pair in range(3):
        for side in (-1,1):
            assert death['tracks'][f'leg_{pair}_{side}']['rotation'][-1][1][2]*side < -25
            assert death['tracks'][f'tibia_{pair}_{side}']['rotation'][-1][1][2]*side <= -70
    for track in death['tracks'].values():
        for points in track.values():
            end=points[-1][1]
            assert all(max(abs(x-y) for x,y in zip(value,end))<1e-9 for time,value in points if time>=1.45)


def test_dense_interpolated_floor_clearance():
    skeleton=d.b.motion.bones(new)
    tracks=d.b.parse(new)['death']['tracks']
    lowest=math.inf
    for step in range(361):
        values={name:{channel:d.b.oracle.sample(points,step/200) for channel,points in tr.items()} for name,tr in tracks.items()}
        lowest=min(lowest,min(p[1] for p in d.posed_points(new,skeleton,values)))
    assert lowest >= -.015, lowest  # under 0.001 block even between authored samples


def test_actual_controller_interrupts_attack_and_holds_final_pose():
    actual=json.loads((d.OUT/'evidence/controller-actual.json').read_text())
    assert actual['input_sha256']['animation']==d.sha(d.OUT/'rig/silverfish_v08.animation.json')
    samples={s['tick']:s for s in actual['runs']['death_roll']['samples']}
    assert samples[12]['controllers'][1]['clip'].endswith('.death')
    assert samples[50]['controllers'][1]['state']=='PAUSED'
    assert samples[50]['bones']==samples[55]['bones']
    assert abs(abs(samples[50]['bones']['root'][2])-math.pi)<1e-6
    captured=[s for s in samples.values() if 'render' in s and s['tick']>=14]
    assert min(row[1]*16 for s in captured for row in s['render']['vertices_xyz_uv'])>=-.02


def test_runtime_uses_new_export_and_preserves_visual_scale():
    assert (d.ASSETS/'animations/silverfish_v08.animation.json').read_bytes()==(d.OUT/'rig/silverfish_v08.animation.json').read_bytes()
    renderer=(ROOT/'src/main/mobs/endermite/java/net/mysith/client/CorruptedSilverfishCuboidRenderer.java').read_text()
    assert '"animations/silverfish_v08.animation.json"' in renderer
    assert '"geo/silverfish_v07.geo.json"' in renderer
    assert '"textures/entity/silverfish_v06.png"' in renderer
    assert 'withScale(CorruptedSilverfishEntity.MODEL_SCALE)' in renderer


def test_probe_controller_registration_still_matches_entity():
    entity=(ROOT/'src/main/mobs/endermite/java/net/mysith/silverfish/CorruptedSilverfishEntity.java').read_text()
    fixture=(ROOT/'docs/research/iceandfire-corpus-20261011/controller-state-audit-20261013/SilverfishControllerFixture.java').read_text()
    def registration(text):
        start=text.index('public void registerControllers(')
        body=text.index('{',start)
        depth=0
        for end in range(body,len(text)):
            depth+=(text[end]=='{')-(text[end]=='}')
            if depth==0: return text[start:end+1]
        raise AssertionError('Unclosed method')
    assert registration(entity)==registration(fixture)


def float_verifier():
    spec=importlib.util.spec_from_file_location('death_v08_finish',ROOT/'tools/visual_qa/finish_silverfish_death_v08.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module


def test_float_oracle_matches_real_installed_joml_witness():
    f=float_verifier()
    rows=(d.OUT/'evidence/joml-witness.csv').read_text(encoding='utf-8-sig').splitlines()
    assert len(rows)==6
    for row in rows:
        angle,z,w,m00,m01=map(float,row.split(','))
        matrix=f.quaternion_rotation([0,0,math.degrees(angle)])
        assert abs(matrix[0][0]-m00)<2e-7
        assert abs(matrix[1][0]-m01)<2e-7


def test_actual_vertices_with_float_oracle_and_original_tolerance():
    f=float_verifier()
    actual=json.loads((d.OUT/'evidence/controller-actual.json').read_text())
    result=f.verify_float_path(actual,d.OUT/'model/silverfish-death-curl.bbmodel')
    assert result['captures']==48 and result['vertex_rows']==79488
    assert result['xyz_max_author_units']<2e-5 and result['uv_max']==0


def test_float_oracle_still_rejects_a_changed_vertex():
    f=float_verifier()
    actual=json.loads((d.OUT/'evidence/controller-actual.json').read_text())
    sample=next(s for s in actual['runs']['death_roll']['samples'] if s['tick']==40)
    sample['render']['vertices_xyz_uv'][0][0]+=.01/16
    with pytest.raises(ValueError,match='Rendered position mismatch'):
        f.verify_float_path(actual,d.OUT/'model/silverfish-death-curl.bbmodel')
