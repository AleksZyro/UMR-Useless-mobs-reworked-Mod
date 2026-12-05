"""Generate exclusive raw wing-animation delivery inputs for an independent use case."""
import copy
import json
from pathlib import Path
import subprocess
import uuid

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'docs/research/iceandfire-corpus-20261011/animation-channel-audit-20261013/wing-delivery'


def main():
    OUT.mkdir()
    ids = {name: str(uuid.uuid5(uuid.NAMESPACE_URL, 'wing-delivery/' + name))
           for name in ('thorax', 'wing_left', 'wing_tip')}
    doc = {'outliner': [{'name': 'thorax', 'uuid': ids['thorax'], 'children': [
        {'name': 'wing_left', 'uuid': ids['wing_left'], 'children': [
            {'name': 'wing_tip', 'uuid': ids['wing_tip'], 'children': []}]}]}], 'animations': []}
    for name, loop in [('animation.moth.open', 'once'), ('animation.moth.fold', 'hold')]:
        clip = {'name': name, 'loop': loop, 'length': 1.25, 'snapping': 40, 'animators': {}}
        channels = {
            'thorax': {'position': [[0, 0, 0], [.2, .4, -.7], [.8, -.3, .6], [0, .1, 0]]},
            'wing_left': {'rotation': [[2, 3, 5], [8, -15, 37], [-4, 9, 12], [1, 2, 3]],
                          'scale': [[1, 1, 1], [1.25, .8, 1.1], [.9, 1.05, .95], [1, 1, 1]]},
            'wing_tip': {'rotation': [[0, 0, 0], [-5, 23, -11], [7, -18, 4], [0, 0, 0]],
                         'position': [[0, 0, 0], [.3, -.1, .7], [-.2, .4, -.3], [.1, 0, 0]]},
        }
        for bone, tracks in channels.items():
            animator = {'name': bone, 'type': 'bone', 'keyframes': []}
            for channel, points in tracks.items():
                for time, point in zip((0, .3, .85, 1.25), points):
                    animator['keyframes'].append({'channel': channel, 'time': time, 'interpolation': 'linear',
                        'easing': 'linear', 'data_points': [dict(zip('xyz', point))]})
            clip['animators'][ids[bone]] = animator
        doc['animations'].append(clip)
    source = OUT / 'wing.bbmodel'
    with source.open('x', encoding='utf8') as stream:
        json.dump(doc, stream, indent=2)
    official = OUT.parent / 'wing-official.animation.json'
    subprocess.run(['node', str(ROOT / 'tools/visual_qa/blockbench_animation_export.mjs'), str(source), str(official),
        'C:/Users/Andrin/AppData/Local/Programs/Blockbench/resources/app.asar',
        'C:/Users/Andrin/AppData/Roaming/Blockbench/plugins/geckolib.js'], check=True)
    delivery = json.loads(official.read_bytes())
    # Fault injection belongs to evaluation setup, never to production or the skill rule.
    delivery['animations']['animation.moth.fold']['loop'] = False
    with (OUT / 'wing.animation.json').open('x', encoding='utf8') as stream:
        json.dump(delivery, stream, indent=2)
    print('WING_DELIVERY_CREATED')


if __name__ == '__main__':
    main()
