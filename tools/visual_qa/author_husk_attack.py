"""Editable once-only axe strike; preview playback is not damage verification."""
import argparse
import json
from pathlib import Path
import uuid

from tools.visual_qa.author_ocelot_attacks import envelope

ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'Modelle/Exports/geckolib_husk_limb_candidate/rooted_husk/rooted_husk.bbmodel'
NS=uuid.UUID('27a4bbdf-8266-4356-9146-f842070172fd')


def build(output):
    output=Path(output)
    if output.exists(): raise ValueError('Candidate exists; never overwrite')
    doc=json.loads(SOURCE.read_text()); nodes={}
    def visit(items):
        for node in items:
            if isinstance(node,dict):
                nodes[node['name']]=node
                visit(node['children'])
    visit(doc['outliner'])
    tracks={n:[] for n in ('chest','neck','head','upper_arm_right','lower_arm_right',
                           'hand_right','upper_arm_left','lower_arm_left')}
    for tick in range(13):
        def curve(windup,contact): return envelope(tick,[(0,0),(5,windup),(8,contact),(12,0)])
        pitch=curve(-7,10); twist=curve(-8,7)
        pose={'chest':[pitch,twist,0],'neck':[-pitch*.5,-twist*.5,0],
              'head':[-pitch*.5,-twist*.5,0],
              'upper_arm_right':[curve(125,60),0,curve(-8,-3)],
              'lower_arm_right':[curve(60,15),0,0],
              'hand_right':[curve(-15,8),0,0],
              'upper_arm_left':[curve(-15,20),0,curve(-12,-8)],
              'lower_arm_left':[curve(15,25),0,0]}
        for name,vector in pose.items():
            tracks[name].append({'uuid':str(uuid.uuid5(NS,f'{name}:{tick}')),
                'channel':'rotation','time':tick/20,'interpolation':'linear','easing':'linear',
                'data_points':[dict(zip('xyz',[round(v,7) for v in vector]))]})
    clip={'uuid':str(uuid.uuid5(NS,'clip')),'name':'animation.rooted_husk.axe_strike',
          'length':.6,'loop':'once','snapping':20,'override':False,'animators':{}}
    for name,keys in tracks.items():
        clip['animators'][nodes[name]['uuid']]={'name':name,'type':'bone','keyframes':keys}
    doc['animations'].append(clip)
    doc['name']='Rooted Husk Native Axe Strike Candidate'
    doc['umr_attack_review']={'source':str(SOURCE.relative_to(ROOT)),
        'duration_ticks':12,'contact_tick':8,'damage_synchronization_verified':False,
        'visual_approval':False,'editor_ui_verified':False}
    output.mkdir(parents=True)
    path=output/'rooted_husk.bbmodel'
    path.write_text(json.dumps(doc,separators=(',',':')),encoding='utf-8')
    (output/'rooted_husk.png').write_bytes((SOURCE.parent/'rooted_husk.png').read_bytes())
    return path


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    print(build(parser.parse_args().output))
