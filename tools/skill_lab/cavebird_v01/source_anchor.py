"""Pinned adult Cockatrice constructor-rest diagnosis. Foreign source never enters owned bird."""
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from freeze_inputs import ROOT,ANCHOR
from render_common import save_new,sha,render


def main():
    from mathutils import Matrix,Vector
    frozen = json.loads((ANCHOR/'readtime-freeze-v01.json').read_text(encoding='utf8'))
    for e in frozen['files']:
        assert sha(e['path'])==e['sha256'], 'Scoped input changed after freeze'
    corpus = ANCHOR.parent
    src = corpus/'source'
    model = src/'src/main/java/com/github/alexthe666/iceandfire/client/model/ModelCockatrice.java'
    text = model.read_text(encoding='utf8')
    start = text.index('    public ModelCockatrice() {')
    constructor = text[start:text.index('    @Override',start)]
    spec = importlib.util.spec_from_file_location('read_source_primitives',corpus/'myrmex-worker-assembled-anchor/render_worker_anchor_v01.py')
    adapter = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(adapter)
    nums = adapter.numbers
    created = re.findall(r'this\.(\w+) = new AdvancedModelBox\(this, (\d+), (\d+)\);',constructor)
    parts = {name:{'name':name,'uv_offset':[int(u),int(v)],'mirror':False,'rotation_radians':[0,0,0],'scale':[1,1,1],'parent':None,'children':[]} for name,u,v in created}
    assert len(parts)==32
    for name,args in re.findall(r'this\.(\w+)\.setPos\(([^;]+)\);',constructor):
        parts[name]['position']=nums(args,3)
    for name,args in re.findall(r'this\.(\w+)\.addBox\(([^;]+)\);',constructor):
        values=nums(args,7)
        assert values[-1]==0 and min(values[3:6])>0
        parts[name]['box']={'offset':values[:3],'size':values[3:6]}
    for name in re.findall(r'this\.(\w+)\.mirror = true;',constructor):
        parts[name]['mirror']=True
    for name,args in re.findall(r'this\.setRotateAngle\((\w+), ([^;]+)\);',constructor):
        parts[name]['rotation_radians']=nums(args,3)
    for name,args in re.findall(r'this\.(\w+)\.setScale\(([^;]+)\);',constructor):
        parts[name]['scale']=nums(args,3)
    for parent,child in re.findall(r'this\.(\w+)\.addChild\(this\.(\w+)\);',constructor):
        assert parts[child]['parent'] is None
        parts[child]['parent']=parent
        parts[parent]['children'].append(child)
    roots=[n for n,p in parts.items() if p['parent'] is None]
    assert roots==['lowerBody','leftThigh','rightThigh']
    assert parts['lowerJaw']['scale']==nums('0.99F,0.99F,0.99F',3)
    assert all('box' in p and 'position' in p for p in parts.values())
    base={}
    def matrix(name):
        if name not in base:
            p=parts[name]
            m=Matrix.Translation(Vector([v/16 for v in p['position']]))
            for axis,angle in zip('ZYX',reversed(p['rotation_radians'])):
                m=m@Matrix.Rotation(angle,4,axis)
            # scaleChildren=false: child's base excludes parent geometry-only scale.
            base[name]=matrix(p['parent'])@m if p['parent'] else m
        return base[name]
    assembled=[]
    for name,p in parts.items():
        geometry=matrix(name)@Matrix.Diagonal(Vector(p['scale']+[1]))
        quads=[]
        for q in adapter.box_quads(p):
            rows=[]
            for xyz,uv128 in q['vertices']:
                point=geometry@Vector([v/16 for v in xyz])
                rows.append(([point.x,point.z,-point.y],[uv128[0],uv128[1]*2]))
            quads.append({'direction':q['direction'],'vertices':rows})
        assembled.append({'name':name,'parent':p['parent'],'quads':quads,'matrix': [list(r) for r in geometry]})
    atlasbase=src/'src/main/resources/assets/iceandfire/textures/models/cockatrice'
    images=render({'rest':assembled},{'clay':None,'rooster-unlit':atlasbase/'cockatrice_0.png','hen-unlit':atlasbase/'cockatrice_1.png'},ANCHOR/'renders-v01','cockatrice-constructor')
    report={'schema':'icefire.cockatrice.assembled-source-anchor.v1','foreign_source_reference_only':True,'icefire_commit':frozen['icefire_commit'],'citadel_commit':frozen['citadel_commit'],'model_sha256':sha(model),'script_sha256':sha(__file__),'parts':parts,'assembled':assembled,'source_boxes':32,'nondegenerate_quads':192,'mirror_true_count':sum(p['mirror'] for p in parts.values()),'atlas_size':[128,64],'adult_scale':1,'roots':roots,'display_mapping':'Citadel down-Y model (x,y,z)/16 -> Blender (x,z,-y); proper rotation, no MobRenderer inversion','transform_contract':'parent*T(position/16)*Rz*Ry*Rx; own scale after rotations; scaleChildren false','limits':['Exact numeric constructor parsed, not executed Java/Citadel/JOML','No setupAnim, model selection changes, beam, baby/growth or entity yaw','Native original atlases are reference only; no original pixels or complete source volumes in owned bird','No Minecraft RenderType/shader/light/animation/performance parity'],'human_approved':False,'visually_reviewed':False,**images}
    save_new(ANCHOR/'assembled-anchor-v01.json',report)
    print('COCKATRICE_SOURCE_ANCHOR_COMPLETE boxes=32 quads=192 captures=21 no_Java_parity')


if __name__=='__main__':
    main()
