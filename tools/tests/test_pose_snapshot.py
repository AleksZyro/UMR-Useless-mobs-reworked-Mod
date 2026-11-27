import json
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[2]
CLIENT = ROOT / 'src/main/java/com/Momik/usless_mobs/client'


def test_capture_exports_actual_pose_not_reimplemented_animation():
    qa = (CLIENT / 'BackgroundVisualQa.java').read_text()
    rig = (CLIENT / 'ExactWeightedRig.java').read_text()
    pose = (CLIENT / 'ExactWeightedRigPose.java').read_text()
    assert 'recordPose(entity, this.pose, ageInTicks)' in rig
    assert 'entity.getId() != qaSubject.getId()' in qa
    assert 'if (!isSupportedScene()' in qa
    assert 'pose.snapshot()' in qa
    assert '.pose.json' in qa
    assert 'this.local[bone].get(new float[16])' in pose
    assert 'this.world[bone].get(new float[16])' in pose
    runner = (ROOT / 'tools/visual_qa/run-pilot-review.ps1').read_text()
    assert 'Missing matching pose snapshot' in runner


def fixture():
    identity = [1,0,0,0, 0,1,0,0, 0,0,1,0, 0,0,0,1]
    return dict(coordinate_space='runtime_model_blocks_y_down', matrix_order='column_major',
                bones=[dict(name='root', parent=-1, pivot=[0,0,0], local=identity, world=identity)])


def test_accepts_rigid_snapshot():
    from tools.visual_qa.pose_snapshot import validate_snapshot
    assert validate_snapshot(fixture())['bones'] == 1


@pytest.mark.parametrize('change', ['translation', 'stretch', 'nan', 'parent'])
def test_rejects_wrong_world_transform_or_nonrigid_bone(change):
    from tools.visual_qa.pose_snapshot import validate_snapshot
    data = fixture()
    data['bones'][0]['world'] = data['bones'][0]['world'].copy()
    if change == 'translation': data['bones'][0]['world'][12] = 1
    if change == 'stretch': data['bones'][0]['local'][0] = 2
    if change == 'nan': data['bones'][0]['pivot'][1] = float('nan')
    if change == 'parent': data['bones'][0]['parent'] = 0
    with pytest.raises(ValueError): validate_snapshot(data)


def test_reconstructs_rotated_child_around_nonzero_pivot():
    import numpy as np
    from tools.visual_qa.pose_snapshot import validate_snapshot
    data = fixture()
    local = np.array([[0,-1,0,0], [1,0,0,0], [0,0,1,0], [0,0,0,1]], dtype=float)
    world = local.copy()
    world[:3, 3] = [3,1,0]  # pivot (1,2,0) minus R*pivot
    data['bones'].append(dict(name='hand', parent=0, pivot=[1,2,0],
                              local=local.ravel(order='F').tolist(), world=world.ravel(order='F').tolist()))
    assert validate_snapshot(data)['max_matrix_error'] == 0
    data['bones'][1]['world'] = world.ravel(order='C').tolist()
    with pytest.raises(ValueError): validate_snapshot(data)


def test_snapshot_must_match_candidate_bones_and_pivots():
    import numpy as np
    from types import SimpleNamespace
    from tools.visual_qa.pose_snapshot import validate_snapshot
    rig = SimpleNamespace(bone_names=('root',), parents=(-1,), pivots=np.array([[0,0,0]]))
    assert validate_snapshot(fixture(), rig)['bones'] == 1
    rig.pivots = np.array([[0,16,0]])
    with pytest.raises(ValueError, match='candidate'): validate_snapshot(fixture(), rig)


@pytest.mark.parametrize('damage', [None, 'bound', 'missing_image', 'stale', 'wrong_scene', 'wrong_count', 'wrong_scope', 'wrong_frame', 'wrong_stage', 'missing_frame', 'frame_tick_gap'])
def test_capture_set_evidence(tmp_path, damage):
    import numpy as np
    from types import SimpleNamespace
    from tools.visual_qa.pose_snapshot import audit_capture_set
    data = fixture()
    data.update(scene='ocelot', screenshot='umr-qa-ocelot-idle.png',
                scope='bone_deformation_only_excludes_entity_and_layer_transforms',
                render_ready_tick=59, capture_ready_tick=60)
    if damage == 'stale': data['render_ready_tick'] = 57
    if damage == 'wrong_scene': data['scene'] = 'rooted_husk'
    if damage == 'wrong_scope': data['scope'] = 'complete_pose'
    if damage == 'wrong_frame': data.update(render_frame=100, capture_frame=101, capture_stage='render_tick_end')
    if damage == 'wrong_stage': data.update(render_frame=100, capture_frame=100, capture_stage='client_tick')
    if damage in ('bound', 'missing_frame', 'frame_tick_gap'):
        data.update(render_frame=100, capture_frame=100, capture_stage='render_tick_end', render_ready_tick=60)
    if damage == 'missing_frame': del data['render_frame']
    if damage == 'frame_tick_gap': data['render_ready_tick'] = 59
    (tmp_path / 'umr-qa-ocelot-idle.pose.json').write_text(json.dumps(data))
    if damage != 'missing_image': (tmp_path / data['screenshot']).write_bytes(b'test fixture, not a visual approval')
    rig = SimpleNamespace(bone_names=('root',), parents=(-1,), pivots=np.array([[0,0,0]]))
    if damage not in (None, 'bound'):
        with pytest.raises(ValueError): audit_capture_set(tmp_path, 'ocelot', rig, 2 if damage == 'wrong_count' else 1)
    else:
        result = audit_capture_set(tmp_path, 'ocelot', rig, 1)
        assert result['max_tick_gap'] == (0 if damage == 'bound' else 1)
        assert result['frame_bound_samples'] == (1 if damage == 'bound' else 0)
        assert result['visual_approval'] is False
        assert result['exact_frame_binding_verified'] is False
