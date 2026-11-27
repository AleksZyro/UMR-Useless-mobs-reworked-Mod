"""Rebuild a joint-safe rooted torso around the existing native Husk rig."""
import argparse
import json
from pathlib import Path
import uuid

ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'Modelle/Exports/geckolib_head_candidate/rooted_husk/rooted_husk.bbmodel'
BODY_BONES={'pelvis','spine_lower','chest','neck'}


def build(output):
    output=Path(output)
    if output.exists(): raise ValueError('Candidate exists; never overwrite')
    doc=json.loads(SOURCE.read_text()); groups={}; removed=set()
    def visit(nodes):
        for node in nodes:
            if not isinstance(node,dict): continue
            groups[node['name']]=node
            if node['name'] in BODY_BONES:
                removed.update(c for c in node['children'] if isinstance(c,str))
                node['children']=[c for c in node['children'] if not isinstance(c,str)]
            visit(node['children'])
    visit(doc['outliner'])
    doc['elements']=[e for e in doc['elements'] if e['uuid'] not in removed]
    bark=(4,0); light=(0,1); warm=(13,0); dark=(5,0); moss=(0,3)
    def piece(name,owner,lo,hi,color=bark,angle=0):
        uid=str(uuid.uuid5(uuid.NAMESPACE_URL,'umr-husk-torso-v1:'+name))
        faces={}
        for face in ('north','south','east','west','up','down'):
            u,v=dark if face=='down' and color!=moss else color
            faces[face]={'texture':0,'uv':[u+.125,v+.125,u+.875,v+.875]}
        doc['elements'].append({'type':'cube','name':name,'uuid':uid,'rig_bone':owner,
            'from':lo,'to':hi,'origin':[(a+b)/2 for a,b in zip(lo,hi)],
            'rotation':[0,0,angle],'box_uv':False,'autouv':0,'inflate':0,'faces':faces})
        groups[owner]['children'].append(uid)

    # Each joint centre has a solid interior on both parent and child sides.
    # The narrow internal column is hidden by the separate outer rib cage.
    piece('pelvis_core','pelvis',[-2.25,9.45,-1.55],[2.25,12.3,1.6],dark)
    piece('waist_core','spine_lower',[-1.65,10.8,-1.45],[1.65,15.3,1.5],dark)
    piece('chest_core','chest',[-2.65,13.0,-1.65],[2.65,17.35,1.8],dark)
    piece('clavicle','chest',[-3.3,15.75,-1.5],[3.3,17.45,1.55],warm)
    piece('collar_socket','chest',[-1.5,16.6,-1.4],[1.5,18.3,1.4],bark)
    piece('neck_core','neck',[-1.1,17.0,-1.15],[1.1,19.3,1.15],dark)
    piece('sternum','chest',[-.38,13.35,-2.45],[.38,17.15,-1.55],warm)
    for side,sign in [('left',-1),('right',1)]:
        def mirrored(name,owner,lo,hi,color=bark,angle=0):
            if sign<0: lo,hi=[-hi[0],lo[1],lo[2]],[-lo[0],hi[1],hi[2]]
            piece(name+'_'+side,owner,lo,hi,color,angle*sign)
        for i,y in enumerate((13.45,14.65,15.85)):
            length=2.25+i*.2
            mirrored(f'rib_{i}','chest',[.2,y,-2.32],[length,y+.62,-1.5],light,-8)
            mirrored(f'rib_side_{i}','chest',[length-.25,y-.13,-1.8],[length+.4,y+.6,.55],bark)
            mirrored(f'back_rib_{i}','chest',[.3,y,1.55],[2.5,y+.45,2.15],warm,7)
        mirrored('shoulder_root','chest',[2.4,16.7,-1.8],[3.35,17.55,1.1],bark,-7)
        mirrored('hip_rim','pelvis',[1.65,9.9,-1.8],[2.55,11.9,1.2],warm,-12)
        mirrored('hip_root','pelvis',[.45,9.5,-2.0],[1.1,12.0,-1.4],bark,28)
        mirrored('abdominal_root','spine_lower',[.25,11.25,-1.98],[.85,13.7,-1.3],warm,20)
        mirrored('neck_tendon','neck',[.62,17.4,-1.4],[1.15,19.1,-.85],warm,-5)
    piece('waist_knot','spine_lower',[-.6,11.7,-2.2],[.6,12.5,-1.3],bark)
    piece('chest_root_crossing','chest',[-.4,13.25,-2.52],[.35,17.1,-1.5],bark,-28)
    piece('back_spine','chest',[-.4,13.15,1.65],[.4,17.4,2.3],bark)
    piece('neck_back_root','neck',[-.4,17.1,.95],[.4,19.1,1.5],bark)
    piece('moss_rib','chest',[-2.0,14.15,-2.15],[-1.0,14.65,-1.5],moss)
    piece('moss_sternum','chest',[.1,15.25,-2.6],[.65,15.85,-1.5],moss)
    piece('moss_waist','spine_lower',[-.5,10.9,-1.65],[.15,11.6,-1.3],moss)
    doc['name']='Rooted Husk Native Rib Cage Candidate'
    doc['umr_body_review']={'source':str(SOURCE.relative_to(ROOT)),
        'protected':['head','limbs','bones','pivots','textures','animations'],
        'joint_overlap_review':'solid interiors, not full animation acceptance',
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
