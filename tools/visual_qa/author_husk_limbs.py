"""Whole native limb sections with overlapping joint interiors; no slicing."""
import argparse
import json
from pathlib import Path
import uuid

ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'Modelle/Exports/geckolib_husk_body_candidate/rooted_husk/rooted_husk.bbmodel'
LIMB_BONES={p+'_'+s for p in ('upper_arm','lower_arm','hand','thigh','shin','foot') for s in ('left','right')}


def build(output):
    output=Path(output)
    if output.exists(): raise ValueError('Candidate exists; never overwrite')
    doc=json.loads(SOURCE.read_text()); groups={}; removed=set()
    def visit(nodes):
        for node in nodes:
            if not isinstance(node,dict): continue
            groups[node['name']]=node
            if node['name'] in LIMB_BONES:
                removed.update(c for c in node['children'] if isinstance(c,str))
                node['children']=[c for c in node['children'] if not isinstance(c,str)]
            visit(node['children'])
    visit(doc['outliner'])
    doc['elements']=[e for e in doc['elements'] if e['uuid'] not in removed]
    bark=(4,0); light=(0,1); warm=(13,0); dark=(5,0); moss=(0,3)
    for side,sign in [('left',-1),('right',1)]:
        def piece(name,part,lo,hi,color=bark,angle=0):
            if sign<0: lo,hi=[-hi[0],lo[1],lo[2]],[-lo[0],hi[1],hi[2]]
            owner=part+'_'+side
            uid=str(uuid.uuid5(uuid.NAMESPACE_URL,'umr-husk-limbs-v1:'+name+'_'+side))
            faces={}
            for face in ('north','south','east','west','up','down'):
                u,v=dark if face=='down' and color!=moss else color
                faces[face]={'texture':0,'uv':[u+.125,v+.125,u+.875,v+.875]}
            doc['elements'].append({'type':'cube','name':name+'_'+side,'uuid':uid,'rig_bone':owner,
                'from':lo,'to':hi,'origin':[(a+b)/2 for a,b in zip(lo,hi)],
                'rotation':[0,0,angle*sign],'box_uv':False,'autouv':0,'inflate':0,'faces':faces})
            groups[owner]['children'].append(uid)
        piece('upper_arm_core','upper_arm',[2.8,11.65,-1.0],[4.9,16.65,1.1],dark,13)
        piece('shoulder_cap','upper_arm',[2.4,15.65,-1.4],[4.6,17.0,1.3],warm,13)
        piece('upper_arm_bark','upper_arm',[3.35,12.4,-1.3],[4.1,15.7,-.7],bark,13)
        piece('upper_arm_back','upper_arm',[3.8,12.45,.8],[4.5,15.7,1.3],warm,13)
        piece('shoulder_moss','upper_arm',[2.8,16.65,-.7],[3.6,17.15,.45],moss,13)
        piece('forearm_core','lower_arm',[3.05,7.65,-.95],[4.95,12.3,1.0],dark)
        piece('forearm_front','lower_arm',[3.25,8.1,-1.3],[4.7,11.55,-.75],warm,-6)
        piece('forearm_back','lower_arm',[3.4,8.2,.75],[4.8,11.6,1.3],bark,7)
        piece('elbow','lower_arm',[3.2,11.4,-1.1],[4.8,12.45,1.05],bark)
        piece('palm','hand',[3.0,6.65,-1.25],[5.0,8.4,1.05],warm)
        piece('thumb','hand',[2.7,6.7,-1.55],[3.45,8.1,-.65],bark,12)
        for i in range(3):
            x=3.05+i*.68
            piece('finger_'+str(i),'hand',[x,5.95,-1.25],[x+.52,7.05,-.45],bark)
        piece('thigh_core','thigh',[.4,4.65,-1.0],[2.6,10.3,1.25],dark)
        piece('thigh_front','thigh',[.65,5.35,-1.4],[2.3,9.4,-.8],warm,-5)
        piece('thigh_root','thigh',[.85,5.15,-1.58],[1.4,9.5,-1.1],bark,9)
        piece('thigh_outer','thigh',[2.15,5.55,-.6],[2.8,9.7,.9],bark,-4)
        piece('shin_core','shin',[.55,.7,-1.0],[2.45,5.3,1.05],dark)
        piece('knee_cap','shin',[.6,4.5,-1.5],[2.4,5.45,-.8],warm)
        piece('shin_front','shin',[.85,1.2,-1.35],[2.1,4.7,-.8],warm,4)
        piece('shin_root','shin',[1.35,1.1,-1.6],[1.78,4.5,-1.1],bark,-6)
        piece('foot_core','foot',[.35,.12,-1.85],[2.65,1.4,1.1],warm)
        piece('sole','foot',[.3,0,-1.9],[2.7,.3,1.15],dark)
        for i in range(3):
            x=.4+i*.78
            piece('toe_'+str(i),'foot',[x,.05,-2.2],[x+.65,.65,-1.65],bark)
    doc['name']='Rooted Husk Native Whole Limbs Candidate'
    doc['umr_limb_review']={'source':str(SOURCE.relative_to(ROOT)),
        'protected':['head','torso','bones','pivots','textures','animations','axe_anchor'],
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
