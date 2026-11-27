"""Verify actual Gecko-rendered bone-angle evidence; not visual approval."""
import argparse
import json
from pathlib import Path

import numpy as np


def audit(directory, author, *, clip_name='animation.ocelot.idle', capture_kind='gecko_idle'):
    doc = json.loads(Path(author).read_text())
    clip, = [a for a in doc['animations'] if a['name'] == clip_name]
    expected = {}
    def walk(nodes):
        for node in nodes:
            if isinstance(node, dict):
                expected[node['name']] = np.deg2rad(node.get('rotation', [0,0,0]))
                walk(node['children'])
    walk(doc['outliner'])
    paths = sorted(Path(directory).glob(f'*{capture_kind}-*.pose.json'))
    if len(paths) != 12:
        raise ValueError('Expected 12 complete Gecko captures')
    samples = []
    position_samples = []
    for path in paths:
        data = json.loads(path.read_text())
        if clip_name == 'animation.rooted_husk.idle' and (
                data.get('scene') != 'rooted_husk'
                or data.get('axe_draws') != 1
                or data.get('axe_anchor') != 'axe_anchor'):
            # This scene deliberately equips one axe. Draw metadata is not a
            # world-matrix, grip alignment or pixel-contact proof.
            raise ValueError('Husk hand attachment metadata missing or inconsistent')
        if (data.get('scope') != 'geckolib_bone_angles_not_weighted_matrices'
                or data.get('renderer') != 'GeoReplacedEntityRenderer'
                or data.get('clip') != clip['name']
                or data.get('capture_stage') != 'render_tick_end'
                or data.get('render_frame', 0) <= 0
                or data['render_frame'] != data.get('capture_frame')
                or data.get('render_ready_tick') != data.get('capture_ready_tick')):
            raise ValueError('Wrong renderer or stale frame')
        picture = path.with_name(path.name.replace('.pose.json','.png'))
        if capture_kind == 'gecko_attack' and data.get('playback_scope') != 'attack_preview_loop_not_gameplay':
            raise ValueError('Missing attack preview scope')
        if not picture.is_file() or data.get('screenshot') != picture.name:
            raise ValueError('Missing corresponding image')
        bones = {b['name']: np.asarray(b['rotation']) for b in data['bones']}
        if len(bones) != len(data['bones']) or set(bones) != set(expected):
            raise ValueError('Missing/duplicate/unknown bone')
        if any(v.shape != (3,) or not np.isfinite(v).all() for v in bones.values()):
            raise ValueError('Invalid angles')
        samples.append(bones)
        if capture_kind == 'gecko_walk' and any('position' not in b for b in data['bones']):
            raise ValueError('Missing walk bone positions')
        if capture_kind == 'gecko_attack' and any('position' not in b for b in data['bones']):
            raise ValueError('Missing attack bone positions')
        positions = {b['name']:np.asarray(b.get('position',[0,0,0])) for b in data['bones']}
        if any(v.shape != (3,) or not np.isfinite(v).all() for v in positions.values()):
            raise ValueError('Invalid positions')
        position_samples.append(positions)
    changed = []
    animated = {a['name']: a for a in clip['animators'].values()}
    for name, rest in expected.items():
        moving = False
        for channel, channel_samples, base in [('rotation',samples,rest), ('position',position_samples,np.zeros(3))]:
            values = np.array([s[name] for s in channel_samples])
            keys = [k for k in animated.get(name,{}).get('keyframes',[]) if k['channel'] == channel]
            if keys:
                authored = np.array([[k['data_points'][0][a] for a in 'xyz'] for k in keys])
                if channel == 'rotation': authored = np.deg2rad(authored)
                if (values < authored.min(axis=0)+base-1e-6).any() or (values > authored.max(axis=0)+base+1e-6).any():
                    raise ValueError('Rendered '+channel+' outside authored bounds: '+name)
                if np.ptp(authored,axis=0).max() > 1e-4:
                    if np.ptp(values,axis=0).max() < 1e-4:
                        raise ValueError('Animated bone remained frozen: '+name)
                    moving = True
            elif not np.allclose(values,base,atol=1e-6):
                raise ValueError('Unanimated channel changed: '+name+' '+channel)
        if moving:
            changed.append(name)
    return {'frames': len(samples), 'bones': len(expected), 'moving_bones': sorted(changed),
            'same_frame_metadata': True, 'visual_approval': False,
            'scope': 'rendered_angle_presence_and_bounds_not_exact_animation_phase_or_pixel_proof'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('author', type=Path)
    parser.add_argument('--clip',default='animation.ocelot.idle')
    parser.add_argument('--kind',choices=['gecko_idle','gecko_walk','gecko_attack'],default='gecko_idle')
    args = parser.parse_args()
    print(json.dumps(audit(args.directory, args.author,clip_name=args.clip,capture_kind=args.kind)))
