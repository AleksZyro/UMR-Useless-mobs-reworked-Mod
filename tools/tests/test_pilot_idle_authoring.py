import json
import hashlib
import base64
from pathlib import Path
import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.parametrize('mob', ['ocelot', 'rooted_husk'])
def test_idle_preserves_anatomy_and_closes_every_independent_channel(mob, tmp_path):
    from tools.visual_qa.author_pilot_idle import build, SOURCES
    output = tmp_path/mob
    path = build(mob, output)
    doc = json.loads(path.read_text())
    original = json.loads(SOURCES[mob].read_text())
    for field in ('elements', 'outliner', 'resolution', 'textures'):
        assert doc[field] == original[field]
    assert (output/(mob+'.png')).read_bytes() == base64.b64decode(original['textures'][0]['source'].split(',',1)[1])
    assert doc['meta']['model_format'] == 'geckolib_model'
    clip, = doc['animations']
    assert clip['loop'] == 'loop' and clip['length'] == 4
    names = set()
    for animator in clip['animators'].values():
        names.add(animator['name'])
        keys = animator['keyframes']
        assert keys[0]['time'] == 0 and keys[-1]['time'] == 4
        values = np.array([[k['data_points'][0][a] for a in 'xyz'] for k in keys])
        assert np.isfinite(values).all()
        np.testing.assert_allclose(values[0], values[-1], atol=1e-10)
        np.testing.assert_allclose(values[0], 0, atol=1e-10)
        assert abs(values).max() <= 8
        assert abs(values).max() > 0
        assert {k['channel'] for k in keys} == {'rotation'}
    if mob == 'ocelot':
        assert {'ear_left','ear_right','tail_base','tail_mid','tail_curve','tail_tip','tail_tip_end'} <= names
    else:
        assert {'chest','neck','head','upper_arm_left','upper_arm_right'} <= names
    before = path.read_bytes()
    with pytest.raises(ValueError, match='exists'):
        build(mob, output)
    assert path.read_bytes() == before


@pytest.mark.parametrize('mob', ['ocelot', 'rooted_husk'])
def test_real_geckolib_parser_and_easing_match_every_authored_and_half_tick_value(mob):
    directory = ROOT/f'Modelle/Exports/geckolib_idle_candidate/{mob}'
    doc = json.loads((directory/f'{mob}.bbmodel').read_text())
    evidence = json.loads((directory/f'{mob}.animation.baked.json').read_text())
    assert evidence['scope'] == 'actual_geckolib_parser_and_easing_not_controller_or_renderer'
    assert evidence['source_sha256'] == hashlib.sha256((directory/f'{mob}.animation.json').read_bytes()).hexdigest()
    clip, = doc['animations']
    baked = evidence['clips'][clip['name']]
    assert baked['length_ticks'] == 80 and baked['loop']
    assert set(baked['bones']) == {a['name'] for a in clip['animators'].values()}
    for animator in clip['animators'].values():
        keys = animator['keyframes']
        times = np.array([k['time']*20 for k in keys])
        rotations = np.deg2rad([[k['data_points'][0][a] for a in 'xyz'] for k in keys])
        samples = baked['bones'][animator['name']]
        assert len(samples) == 161
        for sample in samples:
            expected = [np.interp(sample['tick'], times, rotations[:, axis]) for axis in range(3)]
            np.testing.assert_allclose(sample['rotation'], expected, atol=1e-8)
            np.testing.assert_array_equal(sample['position'], [0,0,0])
