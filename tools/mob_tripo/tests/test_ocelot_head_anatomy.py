import json

import numpy as np
import pytest

from tools.mob_tripo import ocelot_head_anatomy, ocelot_limb_anatomy
from tools.mob_tripo.minecraft_native_ocelot import OCELOT_BONES, OCELOT_SOURCE_BONES, classify_from_metadata
from tools.mob_tripo.rigid_cuboid_runtime import load_rigid_cuboid_bbmodel
from tools.mob_tripo.tests.test_ocelot_limb_anatomy import sphere_clearance

HEAD_BONES = {'head', 'jaw', 'ear_left', 'ear_right'}


@pytest.fixture
def candidate(tmp_path):
    path = tmp_path / 'head.bbmodel'
    ocelot_head_anatomy.build_source(path)
    return path, json.loads(path.read_text())


@pytest.mark.parametrize('joint', ['head', 'jaw', 'ear_left', 'ear_right'])
def test_head_jaw_and_ears_have_covered_attachment_pivots(candidate, joint):
    _, doc = candidate
    name, parent, pivot = next(b for b in OCELOT_SOURCE_BONES if b[0] == joint)
    for owner in (name, parent):
        radius = max(sphere_clearance(cube, pivot) for cube in doc['elements'] if cube['rig_bone'] == owner)
        assert radius >= .2 - 1e-6, (joint, owner, radius)


def test_compact_nose_and_raised_chin_replace_long_pink_face(candidate):
    _, doc = candidate
    nose = next(e for e in doc['elements'] if e['name'] == 'nose')
    assert nose['to'][0] - nose['from'][0] <= .95
    assert nose['to'][1] - nose['from'][1] <= .5
    jaw = [e for e in doc['elements'] if e['rig_bone'] == 'jaw']
    assert min(e['from'][1] for e in jaw) >= 10.5
    assert max(e['to'][1] for e in jaw) >= 11.3


def test_skull_covers_ear_pivots_without_a_perched_crown_plate(candidate):
    _, doc = candidate
    cubes = {e['name']: e for e in doc['elements']}
    assert 'crown' not in cubes
    for name, _, pivot in OCELOT_SOURCE_BONES:
        if name.startswith('ear_'):
            assert sphere_clearance(cubes['skull'], pivot) >= .2 - 1e-6


def test_preserves_other_anatomy_texture_and_fits_stand_hitbox(candidate, tmp_path):
    path, doc = candidate
    previous = tmp_path / 'previous.bbmodel'
    ocelot_limb_anatomy.build_source(previous)
    old = json.loads(previous.read_text())
    protected = lambda d: [e for e in d['elements'] if e['rig_bone'] not in HEAD_BONES]
    assert protected(old) == protected(doc)
    assert old['textures'] == doc['textures']
    rig = load_rigid_cuboid_bbmodel(path, 'ocelot', OCELOT_BONES, classify_from_metadata)
    assert rig.bone_names == tuple(b[0] for b in OCELOT_BONES)
    np.testing.assert_array_equal(rig.weights[:, 0], 1)
    np.testing.assert_array_equal(rig.weights[:, 1:], 0)
    body = rig.positions[[not rig.bone_names[i].startswith('tail_') for i in rig.bone_indices[:, 0]]]
    assert 2*np.hypot(body[:, 0], body[:, 2]).max()/16 <= 1.70
    assert (24-body[:, 1].min())/16 <= 1.15
    assert body[:, 1].max() <= 24
    again = tmp_path / 'again.bbmodel'
    ocelot_head_anatomy.build_source(again)
    assert path.read_bytes() == again.read_bytes()


@pytest.mark.parametrize('owner', sorted(HEAD_BONES))
def test_no_detached_face_or_ear_pieces(candidate, owner):
    from tools.mob_tripo.cuboid_cohesion import connected_components
    _, doc = candidate
    cubes = [e for e in doc['elements'] if e['rig_bone'] == owner]
    groups = connected_components(cubes, doc)
    assert len(groups) == 1, [[cubes[i]['name'] for i in group] for group in groups]
