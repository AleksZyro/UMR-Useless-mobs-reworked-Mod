import json
import subprocess
from collections import Counter
from pathlib import Path

import numpy as np
import pytest

from tools.mob_tripo import ocelot_tapered_anatomy as model
from tools.mob_tripo.minecraft_native_ocelot import OCELOT_BONES, OCELOT_SOURCE_BONES, classify_from_metadata
from tools.mob_tripo.rigid_cuboid_runtime import load_rigid_cuboid_bbmodel
from tools.mob_tripo.tests.test_ocelot_limb_anatomy import sphere_clearance

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / 'Modelle/Exports/ocelot_v3/generated_fur_v2_candidate/ocelot-source.bbmodel'


@pytest.fixture
def candidate(tmp_path):
    path = tmp_path / 'taper.bbmodel'
    model.build_source(BASE, path)
    return path, json.loads(path.read_text())


def mesh_clearance(mesh, point):
    p = np.array(point)
    triangles = np.array([[mesh['vertices'][k] for k in f['vertices']] for f in mesh['faces'].values()])
    a, b, c = (triangles[:, i] - p for i in range(3))
    la, lb, lc = (np.linalg.norm(x, axis=1) for x in (a, b, c))
    angles = 2*np.arctan2(np.einsum('ij,ij->i', a, np.cross(b, c)),
                         la*lb*lc + np.einsum('ij,ij->i', a, b)*lc
                         + np.einsum('ij,ij->i', b, c)*la + np.einsum('ij,ij->i', c, a)*lb)
    if abs(angles.sum()) < 6: return -1.0
    distances = []
    for tri in triangles:
        a, b, c = tri
        n = np.cross(b-a, c-a); n /= np.linalg.norm(n)
        projection = p - np.dot(p-a, n)*n
        crosses = [np.dot(np.cross(v-u, projection-u), n) for u, v in ((a,b),(b,c),(c,a))]
        if min(crosses) >= -1e-9: distances.append(abs(np.dot(p-a, n)))
        for u, v in ((a,b),(b,c),(c,a)):
            nearest = u + np.clip(np.dot(p-u, v-u)/np.dot(v-u, v-u), 0, 1)*(v-u)
            distances.append(np.linalg.norm(p-nearest))
    return min(distances)


def test_new_body_parts_are_closed_connected_outward_meshes(candidate):
    _, doc = candidate
    meshes = [e for e in doc['elements'] if e['type'] == 'mesh']
    assert {e['rig_bone'] for e in meshes} == {'chest', 'spine_mid', 'pelvis', 'neck', 'head'}
    for mesh in meshes:
        edges = Counter()
        volume = 0
        for face in mesh['faces'].values():
            keys = face['vertices']
            a, b, c = [np.array(mesh['vertices'][k]) for k in keys]
            assert np.linalg.norm(np.cross(b-a, c-a)) > 1e-8
            volume += np.dot(a, np.cross(b,c))/6
            for i in range(3): edges[keys[i], keys[(i+1)%3]] += 1
        assert volume > 0
        assert all(count == 1 and edges[v,u] == 1 for (u,v), count in edges.items())
        # Euler characteristic of each closed genus-zero shell.
        assert len(mesh['vertices']) - len(edges)//2 + len(mesh['faces']) == 2


def test_every_animated_joint_still_has_shared_solid_attachment(candidate):
    _, doc = candidate
    for name, parent, pivot in OCELOT_SOURCE_BONES:
        if parent in (None, 'root'): continue
        for owner in (name, parent):
            parts = [e for e in doc['elements'] if e['rig_bone'] == owner]
            clearance = max(mesh_clearance(e, pivot) if e['type']=='mesh' else sphere_clearance(e, pivot) for e in parts)
            # Existing tail segments are excluded from the new body attachment gate.
            if name.startswith('tail_'): continue
            assert clearance >= .2-1e-6, (name, owner, clearance)


def test_protected_parts_texture_and_rigid_weights_are_preserved(candidate):
    path, doc = candidate
    old = json.loads(BASE.read_text())
    removed = model.REPLACED_NAMES
    assert [e for e in doc['elements'] if e['type']=='cube'] == [e for e in old['elements'] if e['name'] not in removed]
    assert doc['textures'] == old['textures']
    rig = load_rigid_cuboid_bbmodel(path, 'ocelot', OCELOT_BONES, classify_from_metadata)
    assert len(rig.bone_names) == 26
    assert len(rig.triangles) < 1800
    np.testing.assert_array_equal(rig.weights[:, 0], 1)
    np.testing.assert_array_equal(rig.weights[:, 1:], 0)
    for triangle in rig.triangles:
        assert len(set(rig.bone_indices[triangle, 0])) == 1
    assert np.isfinite(rig.positions).all() and np.isfinite(rig.uvs).all()
    assert np.min(rig.uvs) >= 0 and np.max(rig.uvs) <= 1
    body = rig.positions[[not rig.bone_names[i].startswith('tail_') for i in rig.bone_indices[:, 0]]]
    assert 2*np.hypot(body[:, 0], body[:, 2]).max()/16 <= 1.70
    assert (24-body[:, 1].min())/16 <= 1.15


def test_mesh_positions_indices_and_uvs_match_installed_blockbench(candidate):
    _, doc = candidate
    meshes = [e for e in doc['elements'] if e['type']=='mesh']
    archive = Path('C:/Users/Andrin/AppData/Local/Programs/Blockbench/resources/app.asar')
    assert archive.is_file(), 'Installed editor oracle required for this pilot'
    result = subprocess.run(['node', str(ROOT/'tools/visual_qa/blockbench_native_mesh_oracle.mjs'), str(archive)],
                            input=json.dumps({'elements':meshes,'width':256,'height':256}),
                            text=True, capture_output=True, check=True)
    evidence = json.loads(result.stdout)
    for mesh, actual in zip(meshes, evidence['results'], strict=True):
        expected = [mesh['vertices'][k] for f in mesh['faces'].values() for k in f['vertices']]
        expected_uv = [[f['uv'][k][0]/256, 1-f['uv'][k][1]/256] for f in mesh['faces'].values() for k in f['vertices']]
        np.testing.assert_allclose(np.array(actual['positions']).reshape(-1,3), expected, atol=1e-6)
        np.testing.assert_allclose(np.array(actual['uvs']).reshape(-1,2), expected_uv, atol=1e-6)
        np.testing.assert_array_equal(actual['indices'], np.arange(len(expected)))
