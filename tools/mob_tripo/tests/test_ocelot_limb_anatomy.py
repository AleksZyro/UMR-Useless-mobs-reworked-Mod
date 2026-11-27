import json

import numpy as np
import pytest

from tools.mob_tripo import ocelot_angled_anatomy, ocelot_limb_anatomy
from tools.mob_tripo.minecraft_native_ocelot import OCELOT_SOURCE_BONES, OCELOT_BONES, classify_from_metadata
from tools.mob_tripo.rigid_cuboid_runtime import load_rigid_cuboid_bbmodel


def sphere_clearance(cube, point):
    """Largest sphere centred on point contained by this oriented cuboid."""
    # Inverse Euler rotations explicitly, independent of export helper.
    p = np.array(point, dtype=float) - cube.get('origin', [0, 0, 0])
    for axis, angle in reversed(list(enumerate(cube.get('rotation', [0, 0, 0])))):
        c, s = np.cos(np.deg2rad(angle)), np.sin(np.deg2rad(angle))
        a, b = ((1, 2), (2, 0), (0, 1))[axis]
        p[a], p[b] = c*p[a] + s*p[b], -s*p[a] + c*p[b]
    p += cube.get('origin', [0, 0, 0])
    return min(np.min(p - cube['from']), np.min(cube['to'] - p))


@pytest.fixture
def candidate(tmp_path):
    path = tmp_path / 'limbs.bbmodel'
    ocelot_limb_anatomy.build_source(path)
    return path, json.loads(path.read_text())


@pytest.mark.parametrize('region', ['front', 'hind'])
@pytest.mark.parametrize('side', ['left', 'right'])
def test_each_limb_joint_has_shared_solid_interior(candidate, region, side):
    _, doc = candidate
    for name, parent, pivot in OCELOT_SOURCE_BONES:
        if name.startswith(region + '_') and name.endswith('_' + side):
            for owner in (name, parent):
                clearance = max(sphere_clearance(cube, pivot) for cube in doc['elements'] if cube['rig_bone'] == owner)
                assert clearance >= 0.2 - 1e-6, (name, owner, clearance)


def test_limb_geometry_is_shaped_and_surface_details_not_outer_plates(candidate):
    _, doc = candidate
    cubes = {e['name']: e for e in doc['elements']}
    for region in ('front', 'hind'):
        for side in ('left', 'right'):
            assert f'anatomy_{region}_{side}_paw_dome' in cubes
            assert f'anatomy_{region}_{side}_toe_1' in cubes
            assert f'{region}_{side}_ankle_spot' not in cubes
            upper = [e for e in cubes.values() if e['rig_bone'] == f'{"front_upper" if region == "front" else "hind_thigh"}_{side}']
            assert len({round(e['to'][0] - e['from'][0], 3) for e in upper}) >= 3


def test_preserves_nonlimb_parts_and_stand_bounds(candidate, tmp_path):
    path, doc = candidate
    previous = tmp_path / 'previous.bbmodel'
    ocelot_angled_anatomy.build_source(previous)
    old = json.loads(previous.read_text())
    protected = lambda d: [e for e in d['elements'] if not e['rig_bone'].startswith(('front_', 'hind_'))]
    assert protected(old) == protected(doc)
    assert old['textures'] == doc['textures']
    rig = load_rigid_cuboid_bbmodel(path, 'ocelot', OCELOT_BONES, classify_from_metadata)
    assert rig.bone_names == tuple(b[0] for b in OCELOT_BONES)
    np.testing.assert_array_equal(rig.weights[:, 0], 1)
    np.testing.assert_array_equal(rig.weights[:, 1:], 0)
    assert np.isfinite(rig.positions).all()
    body = rig.positions[[not rig.bone_names[i].startswith('tail_') for i in rig.bone_indices[:, 0]]]
    assert 2 * np.hypot(body[:, 0], body[:, 2]).max() / 16 <= 1.70
    assert (24 - body[:, 1].min()) / 16 <= 1.15
    assert body[:, 1].max() <= 24
    again = tmp_path / 'again.bbmodel'
    ocelot_limb_anatomy.build_source(again)
    assert path.read_bytes() == again.read_bytes()


def test_limb_faces_have_consistent_texel_density(candidate):
    _, doc = candidate
    for cube in doc['elements']:
        if not cube['name'].startswith('anatomy_') or not cube['rig_bone'].startswith(('front_', 'hind_')):
            continue
        size = np.array(cube['to']) - cube['from']
        for face, data in cube['faces'].items():
            axes = (0, 1) if face in ('north', 'south') else ((2, 1) if face in ('east', 'west') else (0, 2))
            uv = data['uv']
            for texels, axis in zip((uv[2]-uv[0], uv[3]-uv[1]), axes):
                assert abs(texels - size[axis]*4) <= .501, (cube['name'], face, axis, texels, size[axis]*4)
