"""Native rigid head relief from the existing Husk concept; preserve the PNG."""
import argparse
import json
from pathlib import Path
import uuid

ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'Modelle/Exports/geckolib_idle_candidate/rooted_husk/rooted_husk.bbmodel'


def build(output):
    output=Path(output)
    if output.exists(): raise ValueError('Candidate exists; never overwrite')
    doc=json.loads(SOURCE.read_text())
    groups={}
    def collect(nodes):
        for node in nodes:
            if isinstance(node,dict):
                groups[node['name']]=node
                collect(node['children'])
    collect(doc['outliner'])
    head=groups['head']
    if any(not isinstance(c,str) for c in head['children']):
        raise ValueError('Unexpected head child bones; preserve manually')
    removed=set(head['children'])
    doc['elements']=[e for e in doc['elements'] if e['uuid'] not in removed]
    head['children']=[]

    # These swatches are already present in the protected 16x16 palette.
    bark=(4,0); light=(0,1); warm=(13,0); dark=(5,0)
    hollow=(7,2); moss=(0,3)
    def piece(name,lo,hi,color=bark,rotation=(0,0,0),pivot=None):
        uid=str(uuid.uuid5(uuid.NAMESPACE_URL,'umr-husk-head-relief-v1:'+name))
        faces={}
        for face in ('north','south','east','west','up','down'):
            shade=dark if face=='down' and color not in (hollow,moss) else color
            u,v=shade
            faces[face]={'texture':0,'uv':[u+.125,v+.125,u+.875,v+.875]}
        doc['elements'].append({'type':'cube','name':name,'uuid':uid,'rig_bone':'head',
            'from':lo,'to':hi,'origin':pivot or [(a+b)/2 for a,b in zip(lo,hi)],
            'rotation':list(rotation),'box_uv':False,'autouv':0,'inflate':0,'faces':faces})
        head['children'].append(uid)

    piece('cranium',[-2.6,18.05,-1.8],[2.6,23.6,2.65],warm)
    piece('occiput',[-2.1,18.7,2.5],[2.1,23.0,2.95],bark)
    piece('forehead',[-2.7,22.05,-2.65],[2.7,23.65,-1.7],bark)
    piece('chin',[-1.75,18.05,-2.65],[1.75,18.72,-1.6],light)
    piece('mouth_recess',[-.85,18.72,-2.03],[.85,20.05,-1.72],hollow)
    piece('upper_lip',[-1.2,20.0,-2.65],[1.2,20.6,-1.65],warm)
    piece('face_nose',[-.48,20.55,-3.35],[.48,22.55,-1.7],light)
    for side,sign in [('left',-1),('right',1)]:
        def mirrored(name,lo,hi,color=bark,angle=0):
            if sign<0: lo,hi=[-hi[0],lo[1],lo[2]],[-lo[0],hi[1],hi[2]]
            piece(name,lo,hi,color,(0,0,angle*sign))
        mirrored('eye_'+side+'_recess',[.58,20.9,-2.04],[2.32,22.08,-1.73],hollow)
        mirrored('brow_'+side,[.25,22.08,-3.06],[2.9,22.88,-1.72],light,7)
        mirrored('temple_'+side,[2.25,20.3,-2.6],[3.02,23.1,1.6],bark)
        mirrored('cheek_'+side,[.95,20.45,-2.7],[2.6,20.95,-1.65],warm)
        mirrored('jaw_'+side,[.85,18.45,-2.68],[1.6,20.5,-1.65],bark,-8)
        mirrored('crown_root_'+side,[.55,23.35,-2.05],[1.5,24.15,1.6],dark)
        mirrored('crown_tip_'+side,[.8,23.85,-1.3],[1.4,25.15,-.65],bark,-13)
        mirrored('root_ridge_'+side,[1.58,18.55,-2.83],[1.91,20.7,-2.1],light,-8)
        mirrored('side_bark_'+side,[2.75,20.65,-1.1],[3.15,22.8,-.5],warm,-5)
    # A few relief seams, not a cloud of disconnected noise voxels.
    piece('forehead_seam',[-.2,22.6,-2.79],[.15,23.6,-2.59],dark)
    piece('left_bark_fissure',[-2.35,22.95,-2.79],[-2.05,23.55,-2.59],dark)
    piece('right_bark_fissure',[1.65,22.92,-2.79],[1.98,23.6,-2.59],dark)
    piece('chin_moss',[-.8,18.15,-2.79],[.35,18.6,-2.55],moss)
    piece('crown_moss',[1.8,23.5,-1.5],[2.6,23.75,-.6],moss)
    doc['name']='Rooted Husk Native Face Relief Candidate'
    doc['umr_head_review']={'forward_axis':'-Z','source':str(SOURCE.relative_to(ROOT)),
        'reference':'Modelle/Exports/rooted_husk_v1/tripo_input/front.png',
        'protected':['non_head_geometry','bones','pivots','animations','textures'],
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
