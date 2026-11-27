from pathlib import Path
import json
import re
import numpy as np
import pytest
import shutil

ROOT = Path(__file__).resolve().parents[2]


def test_gecko_renderer_is_opt_in_and_keeps_the_normal_renderer():
    source = (ROOT/'src/main/java/com/Momik/usless_mobs/client/ClientModEvents.java').read_text()
    assert 'GeckoIdlePilotRenderer.enabled()' in source
    assert 'LivingOcelotRenderer::new' in source
    renderer = (ROOT/'src/main/java/com/Momik/usless_mobs/client/GeckoIdlePilotRenderer.java').read_text()
    assert '!FMLEnvironment.production' in renderer
    assert 'GeoReplacedEntityRenderer<LivingOcelotEntity' in renderer
    assert 'thenLoop("animation.ocelot.idle")' in renderer
    assert 'recordGeckoPose' in renderer


def test_gecko_capture_is_separate_from_old_pose_matrices():
    source = (ROOT/'src/main/java/com/Momik/usless_mobs/client/BackgroundVisualQa.java').read_text()
    assert 'geckolib_bone_angles_not_weighted_matrices' in source
    assert 'runGeckoIdleCaptureSequence' in source
    assert 'gecko_idle' in source


def test_qa_assets_are_excluded_from_packaged_jar():
    source = (ROOT/'build.gradle').read_text()
    assert "exclude 'assets/usless_mobs/geo/qa/**'" in source
    assert "exclude 'assets/usless_mobs/animations/qa/**'" in source
    assert "exclude 'assets/usless_mobs/textures/qa/**'" in source


def test_renderer_body_centre_matches_the_reviewed_candidate():
    from tools.mob_tripo.weighted_runtime import decode_umskin1
    rig = decode_umskin1((ROOT/'Modelle/Exports/ocelot_v3/uv_corrected_candidate/ocelot.skinmesh').read_bytes())
    source = (ROOT/'src/main/java/com/Momik/usless_mobs/client/GeckoIdlePilotRenderer.java').read_text()
    offset = float(re.search(r'BODY_CENTER_OFFSET_Z = ([0-9.]+)D / 16D', source)[1])
    np.testing.assert_allclose(offset, rig.pivots[0,2], atol=1e-6)


CAPTURES = ROOT/'Modelle/Exports/model_qa/ocelot-gecko-idle-centred-20260903'
AUTHOR = ROOT/'Modelle/Exports/geckolib_idle_candidate/ocelot/ocelot.bbmodel'


def test_actual_gecko_client_animates_all_ten_tracks_with_fresh_frames():
    from tools.visual_qa.audit_gecko_idle import audit
    result = audit(CAPTURES, AUTHOR)
    assert result['frames'] == 12 and result['bones'] == 26
    assert len(result['moving_bones']) == 10
    assert not result['visual_approval']


@pytest.mark.parametrize('fault', ['stale', 'frozen', 'wrong_scope'])
def test_gecko_audit_rejects_false_animation_evidence(tmp_path, fault):
    from tools.visual_qa.audit_gecko_idle import audit
    for path in CAPTURES.glob('*gecko_idle-*'):
        if path.suffix in ('.json', '.png'):
            shutil.copyfile(path, tmp_path/path.name)
    for path in tmp_path.glob('*.pose.json'):
        data = json.loads(path.read_text())
        if fault == 'stale': data['capture_frame'] += 1
        if fault == 'wrong_scope': data['scope'] = 'bone_deformation_only_excludes_entity_and_layer_transforms'
        if fault == 'frozen':
            for bone in data['bones']:
                if bone['name'] == 'tail_base': bone['rotation'] = [0,0,0]
        path.write_text(json.dumps(data))
    with pytest.raises(ValueError):
        audit(tmp_path, AUTHOR)


def test_review_inputs_survive_a_later_normal_build(tmp_path):
    from tools.visual_qa import gecko_review_inputs as inputs
    archive = tmp_path/'inputs'
    inputs.capture(AUTHOR.parent, archive)
    built = tmp_path/'build'
    for folder, name in inputs.RUNTIME_FILES:
        target = built/f'assets/usless_mobs/{folder}/qa/{name}'
        target.parent.mkdir(parents=True)
        shutil.copyfile(AUTHOR.parent/name, target)
    inputs.verify_built(archive, built)
    shutil.rmtree(built)  # Disposable pytest build, never the project build.
    assert inputs.audit_archive(archive)['runtime_files'] == 3
    assert (archive/'ocelot.bbmodel').read_bytes() == AUTHOR.read_bytes()


def test_review_inputs_reject_changed_build_and_archive(tmp_path):
    from tools.visual_qa import gecko_review_inputs as inputs
    archive = tmp_path/'inputs'
    inputs.capture(AUTHOR.parent, archive)
    with pytest.raises(FileExistsError):
        inputs.capture(AUTHOR.parent, archive)
    built = tmp_path/'build'
    for folder, name in inputs.RUNTIME_FILES:
        target = built/f'assets/usless_mobs/{folder}/qa/{name}'
        target.parent.mkdir(parents=True)
        shutil.copyfile(AUTHOR.parent/name, target)
    (built/'assets/usless_mobs/textures/qa/ocelot.png').write_bytes(b'wrong build')
    with pytest.raises(ValueError, match='Built input differs'):
        inputs.verify_built(archive, built)
    assert not (archive/'built-verified.json').exists()
    (archive/'ocelot.png').write_bytes(b'changed archive')
    with pytest.raises(ValueError, match='Archived input differs'):
        inputs.audit_archive(archive)
