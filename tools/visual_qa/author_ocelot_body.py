"""Rebuild only torso/neck masses as connected bevelled native cuboids."""
import argparse
import copy
import json
import math
from pathlib import Path
import uuid

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT/'Modelle/Exports/geckolib_walk_upright_candidate/ocelot/ocelot.bbmodel'
BODY_BONES = {'chest','spine_mid','pelvis','neck'}


def build(output):
    output = Path(output)
    if output.exists():
        raise ValueError('Candidate directory exists; never overwrite')
    doc = json.loads(SOURCE.read_text())
    old = {e['uuid'] for e in doc['elements'] if e['rig_bone'] in BODY_BONES}
    doc['elements'] = [e for e in doc['elements'] if e['uuid'] not in old]
    added = {name:[] for name in BODY_BONES}

    def piece(name, owner, centre, size, angle_z, tilt, pivot, profile):
        # Rotate the centre and orientation together. Cubes remain whole rigid
        # components; no Free-model meshes or deformed corner vertices.
        cx, cy, cz = centre
        c, s = math.cos(math.radians(tilt)),math.sin(math.radians(tilt))
        dy,dz = cy-pivot[1],cz-pivot[2]
        centre = [cx,pivot[1]+c*dy-s*dz,pivot[2]+s*dy+c*dz]
        uid = str(uuid.uuid5(uuid.NAMESPACE_URL,'umr-native-body-'+name))
        faces = {}
        for face in ('north','east','south','west','up','down'):
            tile = 21 if face == 'down' else profile*3+(1 if face == 'up' else 0)
            u,v = (tile%8)*32,64+(tile//8)*32
            axes = (0,1) if face in ('north','south') else ((2,1) if face in ('east','west') else (0,2))
            width,height = [max(1,round(size[i]*4)) for i in axes]
            if max(width,height)>30:
                raise ValueError('Body face exceeds existing fur tile')
            u,v = u+1+(30-width)//2,v+1+(30-height)//2
            faces[face] = {'texture':0,'uv':[u,v,u+width,v+height]}
        doc['elements'].append({'type':'cube','name':name,'uuid':uid,'rig_bone':owner,
            'from':[centre[i]-size[i]/2 for i in range(3)],
            'to':[centre[i]+size[i]/2 for i in range(3)],'origin':centre,
            'rotation':[tilt,0,angle_z],'autouv':0,'inflate':0,'faces':faces})
        added[owner].append(uid)

    def mass(name,owner,width,bottom,top,front,back,bevel,profile,tilt=0,pivot=(0,0,0)):
        cy,cz,height,depth = (bottom+top)/2,(front+back)/2,top-bottom,back-front
        piece(name+'_core',owner,[0,cy,cz],[width-2*bevel,height,depth],0,tilt,pivot,profile)
        # Tiny distinct end planes prevent coplanar overdraw of overlapping caps.
        piece(name+'_sides',owner,[0,cy,cz],[width,height-2*bevel,depth+.02],0,tilt,pivot,profile)
        for sx in (-1,1):
            for sy in (-1,1):
                piece(f'{name}_bevel_{sx}_{sy}',owner,
                      [sx*(width/2-bevel),cy+sy*(height/2-bevel),cz],
                      [bevel*math.sqrt(2),bevel*math.sqrt(2),depth+.04],45,tilt,pivot,profile)

    mass('body_chest','chest',6.8,9.,15.4,-7.6,-2.7,.85,0)
    mass('body_ribs','spine_mid',6.2,9.8,15.15,-3.6,2.35,.8,1)
    mass('body_waist','spine_mid',4.9,11.,14.8,1.65,5.2,.65,1)
    mass('body_pelvis','pelvis',6.8,9.,15.3,4.2,8.25,.7,2)
    mass('body_collar','chest',4.8,11.,15.2,-9.,-6.5,.6,3)
    mass('body_neck','neck',4.5,11.,15.65,-11.75,-7.4,.65,3,-10,(0,13.7,-8.4))

    def update(nodes):
        for node in nodes:
            if not isinstance(node,dict): continue
            node['children'] = [child for child in node['children'] if not isinstance(child,str) or child not in old]
            if node['name'] in added:
                node['children'] += added[node['name']]
            if node['name'] == 'spine_mid': node['origin'] = [0,13.4,4.6]
            if node['name'] == 'chest': node['origin'] = [0,13.3,-3.15]
            update(node['children'])
    update(doc['outliner'])
    doc['name'] = 'Ocelot Native Bevelled Torso Candidate'
    doc['umr_body_review'] = {'protected':['limbs','head','ears','jaw','tail','textures','animations'],
        'changed_pivots':['spine_mid','chest'],'visual_approval':False,'editor_ui_verified':False}
    output.mkdir(parents=True)
    path = output/'ocelot.bbmodel'
    path.write_text(json.dumps(doc,separators=(',',':')),encoding='utf-8')
    (output/'ocelot.png').write_bytes((SOURCE.parent/'ocelot.png').read_bytes())
    return path


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    print(build(parser.parse_args().output))
