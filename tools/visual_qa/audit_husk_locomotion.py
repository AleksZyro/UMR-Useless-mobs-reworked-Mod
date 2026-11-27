"""Inspect actual start/stop states and rigid leg support in rendered frames."""
import argparse
import json
import math
from pathlib import Path

from tools.visual_qa.author_husk_walk import LEG_CHAINS,SCALE


def report(review):
    review = Path(review)
    marker = 'QA_HUSK_LOCOMOTION_FRAME '
    frames = [json.loads(line.split(marker,1)[1]) for line in (review/'client.log').read_text().splitlines()
              if marker in line]
    if len(frames) < 100:
        raise ValueError('Missing actual locomotion coverage')
    doc = json.loads((review/'inputs/rooted_husk.bbmodel').read_text())
    nodes = {}
    def visit(items):
        for node in items:
            if isinstance(node,dict):
                nodes[node['name']] = node
                visit(node['children'])
    visit(doc['outliner'])
    def rotate(v,a):
        return [math.cos(a)*v[0]-math.sin(a)*v[1],math.sin(a)*v[0]+math.cos(a)*v[1]]
    lowest, edges, max_step = 0, [], 0
    previous = None
    for frame in frames:
        bones = {b['name']:b for b in frame['bones']}
        for chain,_ in LEG_CHAINS:
            hip,knee,ankle = [nodes[n]['origin'][1:] for n in chain]
            a,b,c = [bones[n]['rotation'][0] for n in chain]
            upper = rotate([knee[i]-hip[i] for i in range(2)],a)
            lower = rotate([ankle[i]-knee[i] for i in range(2)],a+b)
            sole = (hip[0]+bones['root']['position'][1]+upper[0]+lower[0]-ankle[0])*SCALE/16
            lowest = min(lowest,sole)
        if previous and frame['render_ready_tick']-previous['render_ready_tick'] <= 1:
            if previous['locomotion_moving'] != frame['locomotion_moving']:
                edges.append({'tick':frame['render_ready_tick'],'moving':frame['locomotion_moving']})
            prior = {b['name']:b for b in previous['bones']}
            max_step = max(max_step,max(abs(x-y) for name,bone in bones.items()
                                       for x,y in zip(bone['rotation'],prior[name]['rotation'])))
        previous = frame
    return {'render_samples':len(frames),'movement_edges':edges,
            'lowest_sole_blocks':lowest,'max_adjacent_angle_step_degrees':math.degrees(max_step),
            'last_clip':frames[-1]['clip'],'last_state':frames[-1]['controller_state'],
            'last_moving':frames[-1]['locomotion_moving'],'visual_approval':False}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('review',type=Path)
    print(json.dumps(report(parser.parse_args().review),indent=2))
