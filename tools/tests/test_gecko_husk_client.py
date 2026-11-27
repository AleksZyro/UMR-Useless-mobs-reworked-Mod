import json
import re
from pathlib import Path
import shutil
import subprocess
import pytest

ROOT=Path(__file__).resolve().parents[2]
REVIEW=ROOT/'Modelle/Exports/model_qa/rooted-husk-gecko-idle-20260903'


@pytest.mark.parametrize('review_name',[
    'rooted-husk-gecko-idle-20260903','rooted-husk-gecko-uniform-v2-20260903',
    'rooted-husk-gecko-head-20260903',
    'rooted-husk-gecko-body-20260903',
    'rooted-husk-gecko-limbs-20260903',
])
def test_retained_husk_client_frames_and_hand_draws(review_name):
    from tools.visual_qa.audit_gecko_idle import audit
    from tools.visual_qa.gecko_review_inputs import audit_archive
    review=REVIEW.parent/review_name
    assert audit_archive(review/'inputs')['mob']=='rooted_husk'
    result=audit(review,review/'inputs/rooted_husk.bbmodel',clip_name='animation.rooted_husk.idle')
    assert result['frames']==12 and result['bones']==19
    assert result['moving_bones']==['chest','head','neck','upper_arm_left','upper_arm_right']
    assert not result['visual_approval']
    for path in review.glob('*.pose.json'):
        data=json.loads(path.read_text())
        assert data['axe_draws']==1 and data['axe_anchor']=='axe_anchor'


@pytest.mark.parametrize('field,value',[
    ('axe_draws',0),('axe_draws',2),('axe_anchor','head'),('scene','ocelot'),
])
def test_husk_audit_rejects_missing_duplicate_or_wrong_attachment_metadata(tmp_path,field,value):
    from tools.visual_qa.audit_gecko_idle import audit
    # Small disposable evidence copy: originals stay immutable.
    for path in REVIEW.iterdir():
        if path.suffix=='.png' or path.name.endswith('.pose.json'):
            shutil.copyfile(path,tmp_path/path.name)
    frame=next(tmp_path.glob('*.pose.json'))
    data=json.loads(frame.read_text()); data[field]=value
    frame.write_text(json.dumps(data))
    with pytest.raises(ValueError,match='Husk hand attachment'):
        audit(tmp_path,REVIEW/'inputs/rooted_husk.bbmodel',clip_name='animation.rooted_husk.idle')


def test_husk_archive_retains_its_own_names_and_built_resources(tmp_path):
    from tools.visual_qa import gecko_review_inputs as inputs
    source=ROOT/'Modelle/Exports/geckolib_idle_candidate/rooted_husk'
    archive=tmp_path/'inputs'; built=tmp_path/'built'
    inputs.capture(source,archive,mob='rooted_husk')
    for folder,suffix in [('geo','.geo.json'),('animations','.animation.json'),('textures','.png')]:
        target=built/f'assets/usless_mobs/{folder}/qa/rooted_husk{suffix}'
        target.parent.mkdir(parents=True); shutil.copyfile(source/target.name,target)
    inputs.verify_built(archive,built)
    assert inputs.audit_archive(archive)['mob']=='rooted_husk'
    assert not (archive/'ocelot.bbmodel').exists()


@pytest.mark.parametrize('flags,accepted',[
    ('-Mob rooted_husk',True),('-Mob rooted_husk -Walk',False),
    ('-Mob rooted_husk -BodyStudy',False),('-Mob rooted_husk -AttackStudy entity_state',False),
])
def test_husk_rejects_ocelot_specific_modes_before_world_copy(flags,accepted):
    prefix=(ROOT/'tools/visual_qa/run-gecko-idle-review.ps1').read_text().split('$qaRoot=',1)[0]
    result=subprocess.run(['powershell','-NoProfile','-NonInteractive','-Command',
        '& {\n'+prefix+"\nWrite-Output 'VALIDATED'\n} -ReviewName parameter-test "+flags],
        capture_output=True,text=True,timeout=20)
    assert (result.returncode==0 and 'VALIDATED' in result.stdout)==accepted,result.stderr


def test_husk_official_renderer_uses_the_hand_anchor_and_real_item_layer():
    path=ROOT/'src/main/java/com/Momik/usless_mobs/client/GeckoHuskPilotRenderer.java'
    assert path.exists()
    src=path.read_text()
    assert 'GeoReplacedEntityRenderer<RootedHuskEntity' in src
    assert 'BlockAndItemGeoLayer' in src and '"axe_anchor".equals(bone.getName())' in src
    assert 'THIRD_PERSON_RIGHT_HAND' in src
    assert '!FMLEnvironment.production' in src
    assert 'thenLoop("animation.rooted_husk.idle")' in src
    assert 'recordGeckoPose' in src


def test_husk_renderer_preserves_author_proportions():
    src=(ROOT/'src/main/java/com/Momik/usless_mobs/client/GeckoHuskPilotRenderer.java').read_text()
    scales=re.findall(r'stack\.scale\(([^)]+)\)',src)
    assert len(scales)==1
    xyz=[float(v.strip().removesuffix('F')) for v in scales[0].split(',')]
    assert xyz[0]==xyz[1]==xyz[2], 'Do not stretch the native author model to fill the hitbox'
