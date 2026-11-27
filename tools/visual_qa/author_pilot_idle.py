"""Author separate editable idle clips, not captured gameplay replays."""
import argparse
import base64
import copy
import json
import math
from pathlib import Path
import uuid

ROOT = Path(__file__).resolve().parents[2]
SOURCES = {
    'ocelot': ROOT/'Modelle/Exports/ocelot_v3/uv_corrected_candidate/ocelot-rig-review.bbmodel',
    'rooted_husk': ROOT/'Modelle/Exports/rooted_husk_v1/pivot_frame_candidate/rooted_husk Rigid Rig QA.bbmodel',
}
NAMESPACE = uuid.UUID('da136b2f-c80a-4e50-9509-4a7731b96e7a')


def build(mob, output):
    if output.exists():
        raise ValueError('Candidate directory exists; never overwrite')
    doc = json.loads(SOURCES[mob].read_text())
    if doc.get('animations') or any(e['type'] != 'cube' for e in doc['elements']):
        raise ValueError('Requires unchanged unanimated cuboid pilot')
    groups = {}
    def visit(nodes):
        for node in nodes:
            if isinstance(node, dict):
                if node['name'] in groups or any(node.get('rotation', [0,0,0])):
                    raise ValueError('Duplicate or rest-rotated bone')
                groups[node['name']] = node
                visit(node['children'])
    visit(doc['outliner'])
    # Small rigid rotations, no stretch/scale and no joint translation.
    tracks = {'chest': (0, .6, 0), 'neck': (0, -.25, 0), 'head': (0, .15, 0)}
    if mob == 'ocelot':
        for i, name in enumerate(('tail_base','tail_mid','tail_curve','tail_tip','tail_tip_end')):
            tracks[name] = (1, 1.2+i*.55, i*.32)
        tracks.update(ear_left=(2, 2.2, .3), ear_right=(2, -1.7, 1.3))
    else:
        tracks.update(upper_arm_left=(0, .65, .45), upper_arm_right=(0, -.65, .45))
    clip = {'uuid': str(uuid.uuid5(NAMESPACE, mob)), 'name': f'animation.{mob}.idle',
            'loop': 'loop', 'length': 4, 'snapping': 20, 'override': False, 'animators': {}}
    for name, (axis, amplitude, phase) in tracks.items():
        group = groups[name]
        keys = []
        for frame in range(81):
            time = frame/20
            angle = amplitude*(math.sin(time*math.tau/4-phase)+math.sin(phase))
            if frame in (0,80): angle = 0
            vector = [0.,0.,0.]
            vector[axis] = round(angle, 7)
            keys.append({'uuid': str(uuid.uuid5(NAMESPACE, f'{mob}:{name}:{frame}')),
                         'channel': 'rotation', 'time': time, 'interpolation': 'linear',
                         'easing': 'linear', 'data_points': [dict(zip('xyz', vector))]})
        clip['animators'][group['uuid']] = {'name': name, 'type': 'bone', 'keyframes': keys}
    result = copy.deepcopy(doc)
    # Explicit candidate conversion to the official model format; geometry is
    # already restricted to supported cuboids and is compared unchanged in tests.
    result['meta']['model_format'] = 'geckolib_model'
    result['animations'] = [clip]
    result['name'] = mob+' Official GeckoLib Idle Candidate'
    result['umr_animation_review'] = {'source': str(SOURCES[mob].relative_to(ROOT)),
                                    'authored_not_capture': True, 'visual_approval': False,
                                    'editor_ui_verified': False, 'runtime_integrated': False}
    textures = result.get('textures', [])
    if len(textures) != 1 or not textures[0].get('source', '').startswith('data:image/png;base64,'):
        raise ValueError('Expected one embedded PNG, no texture conversion')
    texture = base64.b64decode(textures[0]['source'].split(',', 1)[1], validate=True)
    output.mkdir(parents=True)
    path = output/(mob+'.bbmodel')
    path.write_text(json.dumps(result, separators=(',', ':')), encoding='utf-8')
    (output/(mob+'.png')).write_bytes(texture)
    return path


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mob', choices=SOURCES)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    print(build(args.mob, args.output))
