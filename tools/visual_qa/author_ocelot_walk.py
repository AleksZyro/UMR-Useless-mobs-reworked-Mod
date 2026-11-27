"""Author editable, rigid walk keys from paw paths; never promote a candidate."""
import argparse
import copy
import json
import math
from pathlib import Path
import uuid

from tools.visual_qa.ocelot_walk_kinematics import AMPLITUDE, DUTY, foot_path, solve_leg

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT/'Modelle/Exports/geckolib_idle_candidate/ocelot/ocelot.bbmodel'
LENGTH, ROOT_DROP = 1.2, .6
LEGS = [
    (('hind_thigh_left','hind_shin_left','hind_paw_left'), 0.),
    (('front_upper_left','front_lower_left','front_paw_left'), .75),
    (('hind_thigh_right','hind_shin_right','hind_paw_right'), .5),
    (('front_upper_right','front_lower_right','front_paw_right'), .25),
]
TAIL = ['tail_base','tail_mid','tail_curve','tail_tip','tail_tip_end']
NAMESPACE = uuid.UUID('aeaa2be5-d544-488c-b0dc-a9d456896aaa')


def build(output, *, style='baseline'):
    if style not in ('baseline','upright'):
        raise ValueError('Unknown walk style')
    output = Path(output)
    if output.exists():
        raise ValueError('Candidate directory exists; never overwrite')
    doc = json.loads(SOURCE.read_text())
    nodes = {}
    def visit(items):
        for node in items:
            if isinstance(node, dict):
                if node['name'] in nodes or any(node.get('rotation',[0,0,0])):
                    raise ValueError('Requires unique unrotated source bones')
                nodes[node['name']] = node
                visit(node['children'])
    visit(doc['outliner'])
    poses = []
    for frame in range(25):
        phase = frame/24 if frame < 24 else 0.
        root_y = (-.18 if style == 'upright' else -ROOT_DROP) + (.02 if style == 'upright' else .04)*math.cos(phase*math.tau*2)
        pose = {'root': ('position',[0,root_y,0])}
        for chain, offset in LEGS:
            hip, knee, ankle = [nodes[name]['origin'][1:] for name in chain]
            z, lift = foot_path(phase+offset)
            if style == 'upright':
                lift *= .65/.9
            centre_z = hip[1] if style == 'upright' else ankle[1]
            angles = solve_leg(hip,knee,ankle,[ankle[0]+lift-root_y,centre_z+z])
            for name, angle in zip(chain,angles,strict=True):
                pose[name] = ('rotation',[math.degrees(angle),0,0])
        for i,name in enumerate(TAIL):
            pose[name] = ('rotation',[-(2+i), 1.5*math.sin(phase*math.tau-i*.4),0])
        poses.append(pose)

    def clip(name, duration, loop, samples):
        result = {'uuid':str(uuid.uuid5(NAMESPACE,name)), 'name':name,
                  'length':duration,'loop':loop,'snapping':20,'override':False,'animators':{}}
        for bone in samples[0]:
            keys = []
            for frame,pose in enumerate(samples):
                channel, vector = pose[bone]
                keys.append({'uuid':str(uuid.uuid5(NAMESPACE,f'{name}:{bone}:{frame}')),
                             'channel':channel,'time':frame/20,'interpolation':'linear',
                             'easing':'linear','data_points':[dict(zip('xyz',[round(v,7) for v in vector]))]})
            result['animators'][nodes[bone]['uuid']] = {'name':bone,'type':'bone','keyframes':keys}
        return result

    # A cyclic gait is not the standing rest pose. Explicit bridges close the
    # complete sequence, without hiding the offset inside a renderer correction.
    entry = []
    for frame in range(7):
        t = frame/6
        weight = t*t*(3-2*t)
        entry.append({name:(channel,[v*weight for v in vector])
                      for name,(channel,vector) in poses[0].items()})
    result = copy.deepcopy(doc)
    result['animations'] += [clip('animation.ocelot.walk_start',.3,'once',entry),
                             clip('animation.ocelot.walk',LENGTH,'loop',poses),
                             clip('animation.ocelot.walk_stop',.3,'once',list(reversed(entry)))]
    result['name'] = 'Ocelot Official Rigid Walk Candidate'
    result['umr_walk_review'] = {'forward_axis':'-Z','authored_not_capture':True,
        'style':style,'step_centre':'hip' if style == 'upright' else 'rest_ankle',
        'stride_model_pixels':2*AMPLITUDE/DUTY,
        'matching_blocks_per_tick':2*AMPLITUDE/DUTY/(LENGTH*20)/16,
        'stance_fraction':DUTY,'stance_verified_scope':'linear_keys_offline_not_gameplay',
        'transition_foot_planting_verified':False,'runtime_integrated':False,
        'visual_approval':False,'editor_ui_verified':False}
    output.mkdir(parents=True)
    path = output/'ocelot.bbmodel'
    path.write_text(json.dumps(result,separators=(',',':')),encoding='utf-8')
    (output/'ocelot.png').write_bytes((SOURCE.parent/'ocelot.png').read_bytes())
    return path


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    parser.add_argument('--style',choices=['baseline','upright'],default='baseline')
    args = parser.parse_args()
    print(build(args.output,style=args.style))
