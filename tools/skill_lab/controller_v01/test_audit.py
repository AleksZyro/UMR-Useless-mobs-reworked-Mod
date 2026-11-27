import copy
import json
import pytest
from audit import (DATA, PRIOR, CANDIDATE, validate, steady_source_comparison,
                   calibration_checks, silverfish_checks, at, controller)
from verify_vertices import verify


@pytest.fixture(scope='module')
def fixture_data():
    return json.loads((DATA/'fixture-actual.json').read_bytes())


@pytest.fixture(scope='module')
def silverfish_data():
    return json.loads((DATA/'silverfish-actual.json').read_bytes())


def validate_fixture(data):
    path = DATA/'fixture-plan.json'
    return validate(data, json.loads(path.read_bytes()), PRIOR/'nested.geo.json', PRIOR/'nested.animation.json', path)


def test_actual_fixture_inventory(fixture_data):
    assert validate_fixture(fixture_data) == 835


def test_actual_silverfish_inventory(silverfish_data):
    path = DATA/'silverfish-plan.json'
    assert validate(silverfish_data, json.loads(path.read_bytes()), CANDIDATE/'model/silverfish_v07.geo.json',
                    CANDIDATE/'rig/silverfish.animation.json', path) == 1573


def test_actual_fixture_source(fixture_data):
    assert steady_source_comparison(fixture_data, PRIOR/'nested.bbmodel')['channel_vectors'] == 3408


def test_actual_silverfish_source(silverfish_data):
    assert steady_source_comparison(silverfish_data, CANDIDATE/'model/silverfish-backplate.bbmodel')['channel_vectors'] == 24028


def test_actual_reset_loop_hold(fixture_data):
    assert calibration_checks(fixture_data)['independent_invariants'] == 9


def test_actual_silverfish_priority(silverfish_data):
    assert silverfish_checks(silverfish_data)['death_flag_without_trigger_selection_delay_ticks'] == 12.25


def test_reject_missing_frame(fixture_data):
    data = copy.deepcopy(fixture_data)
    data['runs']['loop_stop']['samples'].pop(12)
    with pytest.raises(ValueError, match='samples'):
        validate_fixture(data)


def test_reject_stale_hash(fixture_data):
    data = copy.deepcopy(fixture_data)
    data['input_sha256']['animation'] = '0'*64
    with pytest.raises(ValueError, match='Stale animation'):
        validate_fixture(data)


def test_reject_nonfinite_bone(fixture_data):
    data = copy.deepcopy(fixture_data)
    at(data['runs']['loop_stop'], 12)['bones']['parent'][3] = float('nan')
    with pytest.raises(ValueError, match='Nonfinite'):
        validate_fixture(data)


def test_reject_changed_position(fixture_data):
    data = copy.deepcopy(fixture_data)
    at(data['runs']['loop_stop'], 12)['bones']['parent'][3] += .05
    with pytest.raises(ValueError, match='Source channel mismatch'):
        steady_source_comparison(data, PRIOR/'nested.bbmodel')


def test_reject_stuck_scale(fixture_data):
    data = copy.deepcopy(fixture_data)
    at(data['runs']['once_reset_reentry'], 27)['bones']['child'][6] = 1.2
    with pytest.raises(ValueError, match='reset all channels'):
        calibration_checks(data)


def test_reject_action_speed(silverfish_data):
    data = copy.deepcopy(silverfish_data)
    controller(at(data['runs']['combat'], 18), 'action')['speed'] = 3
    with pytest.raises(ValueError, match='speed contaminated'):
        silverfish_checks(data)


def test_reject_changed_hold(fixture_data):
    data = copy.deepcopy(fixture_data)
    at(data['runs']['hold_interrupt_reset'], 40)['bones']['parent'][0] += .1
    with pytest.raises(ValueError, match='Hold pose changed'):
        calibration_checks(data)


def test_actual_fixture_vertices(fixture_data):
    assert verify(fixture_data, PRIOR/'nested.bbmodel')['uv_max'] == 0


def test_actual_silverfish_vertices(silverfish_data):
    assert verify(silverfish_data, CANDIDATE/'model/silverfish-backplate.bbmodel')['uv_max'] == 0


def test_reject_bad_vertex(fixture_data):
    data = copy.deepcopy(fixture_data)
    at(data['runs']['hold_interrupt_reset'], 22)['render']['vertices_xyz_uv'][0][0] += .001
    with pytest.raises(ValueError, match='Rendered position mismatch'):
        verify(data, PRIOR/'nested.bbmodel')
