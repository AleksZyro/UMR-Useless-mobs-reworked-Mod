"""Measure actual Ocelot render clocks and return-to-idle discontinuities."""
import argparse
import json
import math
from pathlib import Path


def frames(review):
    marker='QA_OCELOT_ATTACK_FRAME '
    return [json.loads(line.split(marker,1)[1]) for line in (Path(review)/'client.log').read_text().splitlines() if marker in line]


def report(review):
    trace=frames(review)
    if len(trace)<100:
        raise ValueError('Missing actual Ocelot attack trace')
    reversals={1:0,2:0}
    max_step=0
    max_skew=0
    edges=[]
    doc=json.loads((Path(review)/'inputs/ocelot.bbmodel').read_text())
    nodes={}
    def visit(items):
        for item in items:
            if isinstance(item,dict):
                nodes[item['name']]=item
                visit(item['children'])
    visit(doc['outliner'])
    def rotate(v,a):
        return [math.cos(a)*v[0]-math.sin(a)*v[1],math.sin(a)*v[0]+math.cos(a)*v[1]]
    largest_paw_offset=0
    lowest_paw_delta=0
    for f in trace:
        bones={b['name']:b for b in f['bones']}
        pivot=nodes['pelvis']['origin'][1:]
        pitch=bones['pelvis']['rotation'][0]
        shift=bones['root']['position'][1:]
        for side in ('left','right'):
            chain=[f'hind_{part}_{side}' for part in ('thigh','shin','paw')]
            hip,knee,ankle=[nodes[n]['origin'][1:] for n in chain]
            a,b=[bones[n]['rotation'][0] for n in chain[:2]]
            upper=rotate([knee[i]-hip[i] for i in range(2)],a)
            lower=rotate([ankle[i]-knee[i] for i in range(2)],a+b)
            v=rotate([hip[i]+upper[i]+lower[i]-pivot[i] for i in range(2)],pitch)
            delta=[pivot[i]+v[i]+shift[i]-ankle[i] for i in range(2)]
            largest_paw_offset=max(largest_paw_offset,math.hypot(*delta))
            lowest_paw_delta=min(lowest_paw_delta,delta[0])
        if f['entity_action'] and f['controller_state']=='RUNNING':
            duration=24 if f['entity_action']==2 else 10
            max_skew=max(max_skew,abs(f['controller_tick']-duration*f['entity_attack_progress']))
    for a,b in zip(trace,trace[1:]):
        if b['render_ready_tick']-a['render_ready_tick']>1: continue
        old={bone['name']:bone for bone in a['bones']}
        delta=max(abs(x-y) for bone in b['bones'] for x,y in zip(bone['rotation'],old[bone['name']]['rotation']))
        max_step=max(max_step,delta)
        if a['entity_action']!=b['entity_action']:
            edges.append({'tick':b['render_ready_tick'],'from':a['entity_action'],'to':b['entity_action'],'angle_step_degrees':math.degrees(delta)})
        elif a['entity_action'] and a['controller_state']==b['controller_state']=='RUNNING':
            if b['controller_tick']<a['controller_tick']-1e-5:
                reversals[a['entity_action']]+=1
    return {'render_samples':len(trace),'backwards_bite_steps':reversals[1],
            'backwards_scratch_steps':reversals[2],'max_received_phase_skew_ticks':max_skew,
            'max_adjacent_angle_degrees':math.degrees(max_step),'action_edges':edges,
            'max_hind_paw_displacement_pixels':largest_paw_offset,
            'min_hind_paw_vertical_delta_pixels':lowest_paw_delta,
            'visual_approval':False}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('review',type=Path)
    print(json.dumps(report(parser.parse_args().review),indent=2))
