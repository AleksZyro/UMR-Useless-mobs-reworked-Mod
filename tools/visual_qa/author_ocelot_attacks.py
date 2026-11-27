"""Editable attack clips for the native pilot; offline IK, no runtime deformation."""
import argparse
import json
import math
from pathlib import Path
import uuid

from tools.visual_qa.ocelot_walk_kinematics import solve_leg

ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'Modelle/Exports/geckolib_body_candidate/ocelot/ocelot.bbmodel'
NS=uuid.UUID('244cb970-eb6b-472e-bbe7-5cc8a3a2bb1a')


def envelope(t,keys):
    for (a,x),(b,y) in zip(keys,keys[1:]):
        if t <= b:
            u=max(0,min(1,(t-a)/(b-a)))
            return x+(y-x)*u*u*(3-2*u)
    return keys[-1][1]


def rotate(v,a):
    return [math.cos(a)*v[0]-math.sin(a)*v[1],math.sin(a)*v[0]+math.cos(a)*v[1]]


def build(output):
    output=Path(output)
    if output.exists(): raise ValueError('Candidate directory exists; never overwrite')
    doc=json.loads(SOURCE.read_text())
    nodes={}
    def visit(items):
        for node in items:
            if isinstance(node,dict):
                if node['name'] in nodes or any(node.get('rotation',[0,0,0])):
                    raise ValueError('Requires unique unrotated source bones')
                nodes[node['name']]=node
                visit(node['children'])
    visit(doc['outliner'])
    pivot=nodes['pelvis']['origin'][1:]
    for kind,duration in [('pounce_bite',10),('rear_scratch',24)]:
        samples=[]
        for tick in range(duration+1):
            scratch=kind=='rear_scratch'
            w=envelope(tick,[(0,0),(4,1),(19,1),(24,0)]) if scratch else envelope(tick,[(0,0),(2,.35),(5,1),(10,0)])
            pitch=28*w if scratch else -3*w
            shift=[-1.1*w,1.8*w] if scratch else [-.65*w,-1.6*w]
            pose={('root','position'):[0,*shift],('pelvis','rotation'):[pitch,0,0]}
            def angle(name,x,y=0,z=0): pose[name,'rotation']=[x,y,z]
            # Target is a fixed world-space ankle. Transform into the pitched
            # body's rest frame, solve rigid segments, and counterrotate paw.
            for side in ('left','right'):
                for family,parts in [('hind',('thigh','shin','paw')),('front',('upper','lower','paw'))]:
                    if scratch and family=='front': continue
                    chain=[f'{family}_{p}_{side}' for p in parts]
                    hip,knee,ankle=[nodes[n]['origin'][1:] for n in chain]
                    target=rotate([ankle[i]-shift[i]-pivot[i] for i in range(2)],-math.radians(pitch))
                    target=[target[i]+pivot[i] for i in range(2)]
                    a,b,c=solve_leg(hip,knee,ankle,target)
                    for name,value in zip(chain,(math.degrees(a),math.degrees(b),math.degrees(c)-pitch)):
                        angle(name,value)
            if scratch:
                for side,contact in [('left',7),('right',17)]:
                    stroke=envelope(tick,[(0,0),(contact-2,0),(contact,1),(contact+3,0),(24,0)])
                    angle('front_upper_'+side,(105-45*stroke)*w)
                    angle('front_lower_'+side,(-65+50*stroke)*w)
                    angle('front_paw_'+side,(-10+20*stroke)*w)
                angle('neck',-12*w); angle('head',-8*w)
                angle('jaw',-9*w)
            else:
                angle('neck',-6*w); angle('head',7*w)
                angle('jaw',envelope(tick,[(0,0),(3,-28),(5,0),(7,-4),(10,0)]))
            angle('ear_left',-12*w,0,-8*w); angle('ear_right',-12*w,0,8*w)
            for i,name in enumerate(['tail_base','tail_mid','tail_curve','tail_tip','tail_tip_end']):
                angle(name,(-8-i*2)*w)
            samples.append(pose)
        name='animation.ocelot.'+kind
        clip={'uuid':str(uuid.uuid5(NS,name)),'name':name,'length':duration/20,
              'loop':'once','snapping':20,'override':False,'animators':{}}
        for bone,channel in samples[0]:
            animator=clip['animators'].setdefault(nodes[bone]['uuid'],{'name':bone,'type':'bone','keyframes':[]})
            for tick,pose in enumerate(samples):
                animator['keyframes'].append({'uuid':str(uuid.uuid5(NS,f'{name}:{bone}:{channel}:{tick}')),
                    'channel':channel,'time':tick/20,'interpolation':'linear','easing':'linear',
                    'data_points':[dict(zip('xyz',[round(v,7) for v in pose[bone,channel]]))]})
        doc['animations'].append(clip)
    doc['name']='Ocelot Native Attack Candidate'
    doc['umr_attack_review']={'contacts_ticks':{'pounce_bite':[5],'rear_scratch':[7,17]},
        'rigid_offline_ik':True,'runtime_integrated':False,'visual_approval':False,
        'editor_ui_verified':False,'damage_synchronization_verified':False}
    output.mkdir(parents=True)
    path=output/'ocelot.bbmodel'
    path.write_text(json.dumps(doc,separators=(',',':')),encoding='utf-8')
    (output/'ocelot.png').write_bytes((SOURCE.parent/'ocelot.png').read_bytes())
    return path


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    print(build(parser.parse_args().output))
