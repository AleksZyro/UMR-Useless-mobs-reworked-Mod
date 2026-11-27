"""Validate actual Java bone matrices, not a second implementation of animation."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np


def validate_snapshot(data, rig=None):
    def require(condition, message):
        if not condition:
            raise ValueError(message)
    require(data.get('coordinate_space') == 'runtime_model_blocks_y_down', 'Unknown coordinate space')
    require(data.get('matrix_order') == 'column_major', 'Unknown matrix order')
    bones = data.get('bones', [])
    require(0 < len(bones) <= 64, 'Invalid bone count')
    if rig is not None:
        require(len(bones) == len(rig.bone_names), 'Bone count differs from candidate')
    worlds, names = [], set()
    max_error = 0.0
    for index, bone in enumerate(bones):
        name, parent = bone['name'], bone['parent']
        require(isinstance(name, str) and name and name not in names, 'Invalid bone name')
        require(isinstance(parent, int) and -1 <= parent < index, 'Invalid parent order')
        require((parent == -1) == (index == 0), 'Expected one root')
        names.add(name)
        pivot = np.asarray(bone['pivot'], dtype=float)
        if rig is not None:
            require(name == rig.bone_names[index] and parent == rig.parents[index],
                    'Bone identity differs from candidate')
            require(pivot.shape == (3,) and np.allclose(pivot, rig.pivots[index] / 16,
                                                       rtol=0, atol=1e-6),
                    'Pivot differs from candidate')
        local = np.asarray(bone['local'], dtype=float).reshape((4, 4), order='F')
        world = np.asarray(bone['world'], dtype=float).reshape((4, 4), order='F')
        require(pivot.shape == (3,) and all(np.isfinite(x).all() for x in (pivot, local, world)), 'Nonfinite pose')
        require(np.allclose(local[3], [0,0,0,1], rtol=0, atol=1e-6), 'Non-affine local matrix')
        rotation = local[:3, :3]
        require(np.allclose(rotation.T @ rotation, np.eye(3), rtol=0, atol=1e-5)
                and abs(np.linalg.det(rotation) - 1) < 1e-5, 'Non-rigid local transform')
        to_pivot, from_pivot = np.eye(4), np.eye(4)
        to_pivot[:3, 3], from_pivot[:3, 3] = pivot, -pivot
        expected = (np.eye(4) if parent == -1 else worlds[parent]) @ to_pivot @ local @ from_pivot
        error = float(np.max(np.abs(world - expected)))
        require(error < 1e-5, 'World matrix does not match parent/pivot/local transform')
        max_error = max(max_error, error)
        worlds.append(world)
    return dict(bones=len(bones), max_matrix_error=max_error)


def audit_capture_set(directory, scene, rig, expected_count):
    """Check a named capture set. This does not certify image/render synchronisation."""
    directory = Path(directory)
    files = sorted(directory.glob(f'umr-qa-{scene}-*.pose.json'))
    if expected_count <= 0 or len(files) != expected_count:
        raise ValueError('Unexpected pose snapshot count')
    max_error, max_tick_gap = 0.0, 0
    frame_bound_samples = 0
    for file in files:
        data = json.loads(file.read_text(encoding='utf-8'))
        screenshot = file.name.removesuffix('.pose.json') + '.png'
        if data.get('scene') != scene or data.get('screenshot') != screenshot:
            raise ValueError('Scene/screenshot metadata mismatch')
        if not (directory / screenshot).is_file():
            raise ValueError('Missing screenshot')
        if data.get('scope') != 'bone_deformation_only_excludes_entity_and_layer_transforms':
            raise ValueError('Unknown snapshot scope')
        capture, render = data.get('capture_ready_tick'), data.get('render_ready_tick')
        if type(capture) is not int or type(render) is not int or not 0 <= capture - render <= 1:
            raise ValueError('Stale or invalid render tick')
        if any(key in data for key in ('render_frame', 'capture_frame', 'capture_stage')):
            frame = data.get('render_frame')
            if (type(frame) is not int or frame <= 0 or type(data.get('capture_frame')) is not int
                    or data['capture_frame'] != frame or data.get('capture_stage') != 'render_tick_end'
                    or capture != render):
                raise ValueError('Frame-bound capture metadata mismatch')
            frame_bound_samples += 1
        result = validate_snapshot(data, rig)
        max_error = max(max_error, result['max_matrix_error'])
        max_tick_gap = max(max_tick_gap, capture - render)
    return dict(scene=scene, snapshots=len(files), bones=len(rig.bone_names),
                max_matrix_error=max_error, max_tick_gap=max_tick_gap,
                frame_bound_samples=frame_bound_samples,
                visual_approval=False, exact_frame_binding_verified=False)


def main():
    from tools.mob_tripo.weighted_runtime import decode_umskin1
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--directory', type=Path, required=True)
    parser.add_argument('--scene', choices=['ocelot', 'rooted_husk'], required=True)
    parser.add_argument('--candidate', type=Path, required=True)
    parser.add_argument('--expected-count', type=int, required=True)
    args = parser.parse_args()
    payload = args.candidate.read_bytes()
    result = audit_capture_set(args.directory, args.scene, decode_umskin1(payload), args.expected_count)
    result['candidate_sha256'] = hashlib.sha256(payload).hexdigest()
    print(json.dumps(result, sort_keys=True))


if __name__ == '__main__':
    main()
