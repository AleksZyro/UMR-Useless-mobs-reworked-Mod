"""Read actual gait transforms and measure foot motion during support phases."""
import argparse
import json
import math
from pathlib import Path

from tools.visual_qa.author_husk_walk import DUTY, LENGTH, LEG_CHAINS, SCALE


def report(review):
    review = Path(review)
    marker = 'QA_HUSK_WALK_FRAME '
    frames = [json.loads(line.split(marker,1)[1]) for line in (review/'client.log').read_text().splitlines()
              if marker in line]
    if len(frames) < 50:
        raise ValueError('Insufficient real walking frames')
    doc = json.loads((review/'inputs/rooted_husk.bbmodel').read_text())
    nodes = {}
    def visit(items):
        for node in items:
            if isinstance(node,dict):
                nodes[node['name']] = node
                visit(node['children'])
    visit(doc['outliner'])
    def rotate(v,a):
        c,s = math.cos(a),math.sin(a)
        return [c*v[0]-s*v[1],s*v[0]+c*v[1]]
    sole_min, tilt_max = 100, 0
    ranges = []
    for chain,offset in LEG_CHAINS:
        hip,knee,ankle = [nodes[n]['origin'][1:] for n in chain]
        previous_phase, segment = None, []
        for frame in frames:
            if abs((frame['entity_body_yaw']-180+180)%360-180) > .01:
                raise ValueError('This world-foot comparison requires the captured forward frame')
            bones = {b['name']:b for b in frame['bones']}
            a,b,c = [bones[n]['rotation'][0] for n in chain]
            v1 = rotate([knee[i]-hip[i] for i in range(2)],a)
            v2 = rotate([ankle[i]-knee[i] for i in range(2)],a+b)
            y = hip[0]+bones['root']['position'][1]+v1[0]+v2[0]
            z = hip[1]+v1[1]+v2[1]
            sole_min = min(sole_min,(y-ankle[0])*SCALE/16)
            tilt_max = max(tilt_max,abs(a+b+c))
            phase = (frame['controller_tick']/(20*LENGTH)+offset)%1
            if phase <= DUTY:
                if previous_phase is not None and phase < previous_phase and segment:
                    ranges.append(max(segment)-min(segment))
                    segment = []
                segment.append(frame['render_entity_z']+(z-.5)*SCALE/16)
            elif segment:
                ranges.append(max(segment)-min(segment))
                segment = []
            previous_phase = phase
        if segment:
            ranges.append(max(segment)-min(segment))
    return {'render_samples':len(frames), 'stance_segments':len(ranges),
            'max_world_stance_drift_blocks':max(ranges),
            'lowest_sole_relative_to_support_blocks':sole_min,
            'max_foot_tilt_degrees':math.degrees(tilt_max),
            'visual_approval':False}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('review',type=Path)
    print(json.dumps(report(parser.parse_args().review),indent=2))
