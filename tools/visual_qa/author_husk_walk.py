"""Editable human-knee gait from fixed-length limbs; no runtime deformation."""
import argparse
import json
import math
from pathlib import Path
import uuid

from tools.visual_qa.ocelot_walk_kinematics import solve_leg

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT/'Modelle/Exports/geckolib_husk_attack_candidate/rooted_husk/rooted_husk.bbmodel'
LENGTH, DUTY, AMPLITUDE, LIFT = 1.0, .625, 2.6, .75
SCALE = 1.32
LEG_CHAINS = [(('thigh_left','shin_left','foot_left'),0),
              (('thigh_right','shin_right','foot_right'),.5)]
NS = uuid.UUID('2cdb01be-a1e0-4b24-b8db-670980fedeee')


def foot_path(phase):
    phase %= 1
    if phase <= DUTY:
        return -AMPLITUDE + 2*AMPLITUDE*phase/DUTY, 0
    q = (phase-DUTY)/(1-DUTY)
    tangent = 2*AMPLITUDE*(1-DUTY)/DUTY
    return (AMPLITUDE*(4*q**3-6*q*q+1)+tangent*(2*q**3-3*q*q+q),
            LIFT*math.sin(math.pi*q)**2)


def build(output):
    output = Path(output)
    if output.exists():
        raise ValueError('Candidate exists; never overwrite')
    doc = json.loads(SOURCE.read_text())
    nodes = {}
    def visit(items):
        for node in items:
            if isinstance(node, dict):
                if node['name'] in nodes or any(node.get('rotation',[0,0,0])):
                    raise ValueError('Unique, unrotated source bones required')
                nodes[node['name']] = node
                visit(node['children'])
    visit(doc['outliner'])
    poses = []
    # Half-tick author samples limit the arc error of linear Euler interpolation.
    for frame in range(41):
        phase = frame/40 if frame < 40 else 0
        root_y = -.65 + .05*math.cos(phase*math.tau*2)
        pose = {'root':('position',[0,root_y,0])}
        for chain, offset in LEG_CHAINS:
            hip, knee, ankle = [nodes[n]['origin'][1:] for n in chain]
            z, lift = foot_path(phase+offset)
            angles = solve_leg(hip,knee,ankle,[ankle[0]+lift-root_y,ankle[1]+z],bend_direction=-1)
            for name, angle in zip(chain,angles):
                pose[name] = ('rotation',[math.degrees(angle),0,0])
        sway = math.sin(phase*math.tau)
        swing = math.cos(phase*math.tau)
        pose.update({
            'chest':('rotation',[2,2*sway,0]),
            'neck':('rotation',[-1,-sway,0]), 'head':('rotation',[-1,-sway,0]),
            'upper_arm_left':('rotation',[-12*swing,0,-2]),
            'upper_arm_right':('rotation',[9*swing,0,2]),
            'lower_arm_left':('rotation',[5+2*swing,0,0]),
            'lower_arm_right':('rotation',[7-2*swing,0,0]),
            'hand_right':('rotation',[-2*swing,0,0]),
        })
        poses.append(pose)
    def clip(name, duration, loop, samples):
        result = {'uuid':str(uuid.uuid5(NS,name)),'name':name,'length':duration,
                  'loop':loop,'snapping':40,'override':False,'animators':{}}
        for bone in samples[0]:
            keys = []
            for i, pose in enumerate(samples):
                channel, vector = pose[bone]
                keys.append({'uuid':str(uuid.uuid5(NS,f'{name}:{bone}:{i}')),
                    'channel':channel,'time':i*duration/(len(samples)-1),'interpolation':'linear',
                    'easing':'linear','data_points':[dict(zip('xyz',[round(v,7) for v in vector]))]})
            result['animators'][nodes[bone]['uuid']] = {'name':bone,'type':'bone','keyframes':keys}
        return result
    entry = []
    for i in range(13):
        t = i/12
        weight = t*t*(3-2*t)
        entry.append({n:(c,[v*weight for v in values]) for n,(c,values) in poses[0].items()})
    doc['animations'] += [clip('animation.rooted_husk.walk_start',.3,'once',entry),
                          clip('animation.rooted_husk.walk',LENGTH,'loop',poses),
                          clip('animation.rooted_husk.walk_stop',.3,'once',list(reversed(entry)))]
    doc['name'] = 'Rooted Husk Rigid Human-Knee Walk Candidate'
    doc['umr_walk_review'] = {
        'forward_axis':'-Z', 'stance_fraction':DUTY, 'runtime_scale':SCALE,
        'matching_blocks_per_tick':2*AMPLITUDE/DUTY/(20*LENGTH)/16*SCALE,
        'fixed_limb_lengths':True, 'visual_approval':False,
        'runtime_integrated':False, 'transition_foot_planting_verified':False,
        'editor_ui_verified':False,
    }
    output.mkdir(parents=True)
    path = output/'rooted_husk.bbmodel'
    path.write_text(json.dumps(doc,separators=(',',':')),encoding='utf-8')
    (output/'rooted_husk.png').write_bytes((SOURCE.parent/'rooted_husk.png').read_bytes())
    return path


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    print(build(parser.parse_args().output))
