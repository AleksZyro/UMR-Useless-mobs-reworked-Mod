"""Audit captured rigid-bone transitions; not autonomous combat or visual approval."""
import argparse
import json
import math
from pathlib import Path


def report(review):
    marker='QA_HUSK_COMBINED_FRAME '
    frames=[json.loads(line.split(marker,1)[1]) for line in (Path(review)/'client.log').read_text().splitlines() if marker in line]
    if len(frames)<100:
        raise ValueError('Missing combined runtime coverage')
    largest=0
    edges=[]
    lowest=0
    backwards=0
    largest_skew=0
    for frame in frames:
        if frame['entity_attack_active'] and frame['controller_state']=='RUNNING':
            largest_skew=max(largest_skew,abs(frame['controller_tick']-12*frame['entity_attack_progress']))
        bones={b['name']:b for b in frame['bones']}
        for side in ('left','right'):
            a=bones['thigh_'+side]['rotation'][0]
            b=bones['shin_'+side]['rotation'][0]
            sole=(9+bones['root']['position'][1]-5*math.cos(a)-4*math.cos(a+b)+.5*math.sin(a+b))*1.32/16
            lowest=min(lowest,sole)
    for before,after in zip(frames,frames[1:]):
        if after['render_ready_tick']-before['render_ready_tick']>1:
            continue
        if (before['entity_attack_active'] and after['entity_attack_active']
                and before['controller_state']=='RUNNING' and after['controller_state']=='RUNNING'
                and after['controller_tick']<before['controller_tick']-1e-5):
            backwards+=1
        prior={b['name']:b for b in before['bones']}
        delta=max(abs(x-y) for bone in after['bones'] for x,y in zip(bone['rotation'],prior[bone['name']]['rotation']))
        largest=max(largest,delta)
        if before['entity_attack_active']!=after['entity_attack_active']:
            edges.append({'tick':after['render_ready_tick'],'attack_active':after['entity_attack_active'],
                          'angle_step_degrees':math.degrees(delta)})
    return {'render_samples':len(frames),'attack_edges':edges,
            'largest_adjacent_angle_degrees':math.degrees(largest),
            'backwards_attack_clock_steps':backwards,'max_received_phase_skew_ticks':largest_skew,
            'lowest_reconstructed_sole_blocks':lowest,'final_clip':frames[-1]['clip'],
            'visual_approval':False}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('review',type=Path)
    print(json.dumps(report(parser.parse_args().review),indent=2))
