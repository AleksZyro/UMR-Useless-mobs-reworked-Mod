"""Create separate Blockbench diagnostic replays from captured Java poses.

Not authored gameplay clips: linear interpolation between captured samples is
only a preview. Entity/layer transforms and held items are not captured.
Blockbench 5.1.6 bundled sources: timeline_animators.js uses direct XYZ channel
signs; ModelFormat defaults to ZYX Euler order. Runtime Y-down is reflected once.
"""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import uuid

import numpy as np

from tools.mob_tripo.rigid_cuboid_runtime import _face_corners
from tools.mob_tripo.weighted_runtime import decode_umskin1
from tools.visual_qa.pose_snapshot import validate_snapshot

REFLECT = np.diag([1., -1., 1.])
OFFSET = np.array([0., 24., 0.])


def editor_channels(local):
    """Rigid runtime local (blocks) -> Blockbench ZYX degrees + pixel offset."""
    r = REFLECT @ local[:3, :3] @ REFLECT
    y = np.arcsin(np.clip(-r[2, 0], -1, 1))
    if abs(r[2, 0]) < 0.9999999:
        x, z = np.arctan2(r[2, 1], r[2, 2]), np.arctan2(r[1, 0], r[0, 0])
    else:
        x, z = 0., np.arctan2(-r[0, 1], r[1, 1])
    return np.rad2deg([x, y, z]), 16 * REFLECT @ local[:3, 3]


def _groups(document):
    groups, parents, owners = [], [], {}
    def visit(nodes, parent=-1):
        for node in nodes:
            if isinstance(node, dict):
                index = len(groups)
                if any(node.get('rotation', [0, 0, 0])):
                    raise ValueError('Rest-rotated groups are not supported')
                groups.append(node)
                parents.append(parent)
                visit(node.get('children', []), index)
            else:
                if parent < 0 or node in owners:
                    raise ValueError('Cube must have exactly one bone')
                owners[node] = parent
    visit(document['outliner'])
    return groups, tuple(parents), owners


def _geometry(document):
    groups, parents, owners = _groups(document)
    positions, bone_ids = [], []
    for element in document['elements']:
        if (element.get('type') != 'cube' or any(element.get('rotation', [0, 0, 0]))
                or element.get('inflate', 0)):
            raise ValueError('Replay requires unrotated, uninflated cuboids')
        for name, corners in _face_corners(element['from'], element['to']).items():
            face = element['faces'].get(name)
            if not face or face.get('texture') is None:
                raise ValueError('Replay requires six rendered faces per cuboid')
            positions.extend(corners)
            bone_ids.extend([owners[element['uuid']]] * 4)
    return np.asarray(positions), np.asarray(bone_ids), groups, parents


def _samples(samples):
    ordered = sorted(samples, key=lambda s: s['age_in_ticks'])
    ages = np.array([s['age_in_ticks'] for s in ordered])
    if len(ages) < 2 or not np.isfinite(ages).all() or (np.diff(ages) <= 0).any():
        raise ValueError('Replay requires distinct increasing finite sample times')
    return ordered, (ages - ages[0]) / 20


def build_replay(document, rig, samples):
    if document.get('animations'):
        raise ValueError('Existing animations must not be replaced')
    output = copy.deepcopy(document)
    source_positions, owners, groups, parents = _geometry(output)
    if tuple(g['name'] for g in groups) != rig.bone_names or parents != rig.parents:
        raise ValueError('Review hierarchy differs from candidate')
    if (len(source_positions) != len(rig.positions) or len(rig.positions) % 24
            or not np.array_equal(owners, rig.bone_indices[:, 0])
            or not np.all(rig.weights[:, 0] == 1) or np.any(rig.weights[:, 1:])):
        raise ValueError('Review geometry/ownership differs from rigid candidate')
    width, height = document['resolution']['width'], document['resolution']['height']
    source_uvs = []
    for element in document['elements']:
        for face_name in _face_corners(element['from'], element['to']):
            face = element['faces'][face_name]
            if face.get('rotation', 0) or face.get('texture') != 0:
                raise ValueError('Unsupported UV rotation/texture selection')
            u0, v0, u1, v1 = face['uv']
            source_uvs.extend([(u0/width,v1/height), (u0/width,v0/height),
                               (u1/width,v0/height), (u1/width,v1/height)])
    if not np.allclose(source_uvs, rig.uvs, rtol=0, atol=1e-6):
        raise ValueError('Source UV mapping differs from candidate')
    # Use actual runtime extents, not inverse nonuniform source scaling. A
    # rotation conjugated by the Husk source's anisotropic scale would shear.
    positions = rig.positions @ REFLECT + OFFSET
    for index, element in enumerate(output['elements']):
        vertices = positions[index * 24:(index + 1) * 24]
        element['from'], element['to'] = vertices.min(axis=0).tolist(), vertices.max(axis=0).tolist()
        element['origin'] = ((vertices.min(axis=0) + vertices.max(axis=0)) / 2).tolist()
    for group, pivot in zip(groups, rig.pivots):
        group['origin'] = (REFLECT @ pivot + OFFSET).tolist()
    actual, _, _, _ = _geometry(output)
    if not np.allclose(actual, positions, rtol=0, atol=1e-5):
        raise ValueError('Candidate is not an equivalent cuboid surface')
    samples, times = _samples(samples)
    rotations, translations = [], []
    for sample in samples:
        validate_snapshot(sample, rig)
        channels = [editor_channels(np.array(b['local']).reshape(4, 4, order='F')) for b in sample['bones']]
        rotations.append([c[0] for c in channels])
        translations.append([c[1] for c in channels])
    rotations = np.rad2deg(np.unwrap(np.deg2rad(rotations), axis=0))
    namespace = uuid.UUID('14385f4b-8ea7-45e1-a25a-c0483becfa62')
    clip = dict(uuid=str(uuid.uuid5(namespace, samples[0]['scene'])),
                name='qa.captured_combat_replay', loop='once', override=True,
                length=float(times[-1]), snapping=20, animators={})
    for bone, group in enumerate(groups):
        keys = []
        for frame, time in enumerate(times):
            for channel, values in [('rotation', rotations[frame][bone]), ('position', translations[frame][bone])]:
                keys.append(dict(uuid=str(uuid.uuid5(namespace, f'{group["uuid"]}:{frame}:{channel}')),
                                 channel=channel, time=float(time), interpolation='linear',
                                 data_points=[dict(zip('xyz', map(str, values)))]))
        clip['animators'][group['uuid']] = dict(name=group['name'], type='bone', keyframes=keys)
    output['animations'] = [clip]
    output['name'] += ' Captured Pose Replay'
    output['umr_pose_replay'] = dict(
        scope='bone_deformation_only', editor_euler_order='ZYX',
        interpolation_between_samples_verified=False, editor_ui_verified=False,
        production_animation=False,
        samples=[dict(time=float(t), screenshot=s['screenshot'],
                      render_ready_tick=s['render_ready_tick'], capture_ready_tick=s['capture_ready_tick'])
                 for s, t in zip(samples, times)])
    return output


def verify_replay(document, rig, samples):
    """Independently recompose editor Euler channels and check every vertex."""
    positions, owners, groups, parents = _geometry(document)
    samples, times = _samples(samples)
    clip = document['animations'][0]
    maximum, matrix_error = 0., 0.
    conversion = np.eye(4)
    conversion[:3, :3], conversion[:3, 3] = 16 * REFLECT, OFFSET
    inverse = np.linalg.inv(conversion)
    for frame, (sample, time) in enumerate(zip(samples, times)):
        worlds = []
        for index, group in enumerate(groups):
            keys = clip['animators'][group['uuid']]['keyframes'][2*frame:2*frame+2]
            if len(keys) != 2 or any(abs(k['time'] - time) > 1e-8 for k in keys):
                raise ValueError('Missing replay keyframe')
            values = {k['channel']: np.array([float(k['data_points'][0][a]) for a in 'xyz']) for k in keys}
            if set(values) != {'rotation', 'position'} or not all(np.isfinite(v).all() for v in values.values()):
                raise ValueError('Invalid editor channels')
            x, y, z = np.deg2rad(values['rotation'])
            cx, cy, cz = np.cos([x, y, z]); sx, sy, sz = np.sin([x, y, z])
            rx = np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])
            ry = np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])
            rz = np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])
            local = np.eye(4)
            local[:3, :3] = rz @ ry @ rx
            pivot = np.array(group['origin'])
            local[:3, 3] = pivot + values['position'] - local[:3, :3] @ pivot
            world = local if parents[index] < 0 else worlds[parents[index]] @ local
            worlds.append(world)
            runtime = np.array(sample['bones'][index]['world']).reshape(4, 4, order='F')
            error = float(np.max(np.abs(world - conversion @ runtime @ inverse)))
            matrix_error = max(matrix_error, error)
            if not np.isfinite(world).all() or error > 1e-4:
                raise ValueError('Editor bone/anchor transform differs from runtime')
            selected = owners == index
            if not selected.any():
                continue
            actual = positions[selected] @ world[:3, :3].T + world[:3, 3]
            expected = ((rig.positions[selected] / 16 @ runtime[:3, :3].T
                         + runtime[:3, 3]) * 16) @ REFLECT + OFFSET
            maximum = max(maximum, float(np.max(np.abs(actual - expected))))
    if maximum > 1e-4:
        raise ValueError(f'Editor replay differs from runtime: {maximum} pixels')
    return dict(samples=len(samples), vertices_per_sample=len(positions),
                max_vertex_error_pixels=maximum, max_matrix_error=matrix_error,
                editor_ui_verified=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ['source', 'candidate', 'captures', 'output']:
        parser.add_argument('--'+name, type=Path, required=True)
    parser.add_argument('--scene', choices=['ocelot', 'rooted_husk'], required=True)
    args = parser.parse_args()
    payload = args.candidate.read_bytes()
    rig = decode_umskin1(payload)
    samples = [json.loads(p.read_text(encoding='utf-8'))
               for p in args.captures.glob('umr-qa-'+args.scene+'-combat-*.pose.json')]
    document = build_replay(json.loads(args.source.read_text(encoding='utf-8')), rig, samples)
    report = verify_replay(document, rig, samples)
    document['umr_pose_replay']['candidate_sha256'] = hashlib.sha256(payload).hexdigest()
    document['umr_pose_replay']['verification'] = report
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('x', encoding='utf-8') as output:
        json.dump(document, output, separators=(',', ':'))
    print(json.dumps(report))


if __name__ == '__main__':
    main()
