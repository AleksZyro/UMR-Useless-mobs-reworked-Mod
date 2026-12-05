"""Source/installed-editor-UV diagnostic only, no GeckoLib runtime pose claim."""
import argparse
import json
import math
from pathlib import Path
import subprocess
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from freeze_inputs import ROOT,CANDIDATE
from render_common import render,save_new,sha


def posed(doc,oracle,clip=None,time=0):
    from mathutils import Matrix,Vector
    bones={}
    owners={}
    def walk(nodes,parent=None):
        for b in nodes:
            if isinstance(b,str):
                owners[b]=parent
            else:
                bones[b['name']]={**b,'parent':parent}
                walk(b['children'],b['name'])
    walk(doc['outliner'])
    changes={}
    if clip:
        animation=next(a for a in doc['animations'] if a['name']==clip)
        for animator in animation['animators'].values():
            fields={}
            for channel in ['rotation','position','scale']:
                keys=sorted([k for k in animator['keyframes'] if k['channel']==channel],key=lambda k:k['time'])
                if not keys: continue
                a,b=keys[0],keys[-1]
                for i in range(len(keys)-1):
                    if keys[i]['time']<=time<=keys[i+1]['time']:
                        a,b=keys[i:i+2];break
                f=0 if a['time']==b['time'] else max(0,min(1,(time-a['time'])/(b['time']-a['time'])))
                fields[channel]=[(1-f)*a['data_points'][0][v]+f*b['data_points'][0][v] for v in 'xyz']
            changes[animator['name']]=fields
    matrices={}
    def matrix(name):
        if name not in matrices:
            b=bones[name];p=Vector(b['origin']);c=changes.get(name,{})
            angles=[math.radians(v) for v in c.get('rotation',[0,0,0])]
            m=Matrix.Translation(Vector(c.get('position',[0,0,0])))@Matrix.Translation(p)
            for axis,angle in zip('ZYX',reversed(angles)):
                m=m@Matrix.Rotation(angle,4,axis)
            m=m@Matrix.Translation(-p)
            matrices[name]=matrix(b['parent'])@m if b['parent'] else m
        return matrices[name]
    data={e['uuid']:e for e in oracle['elements']}
    result=[]
    for cube in doc['elements']:
        p=Vector(cube['origin']);m=Matrix.Translation(p)
        for axis,angle in zip('ZYX',reversed(cube['rotation'])):
            m=m@Matrix.Rotation(math.radians(angle),4,axis)
        m=matrix(owners[cube['uuid']])@m@Matrix.Translation(-p)
        quads=[]
        for direction,rows in data[cube['uuid']]['faces'].items():
            # THREE BoxGeometry stores a 2x2 grid, not perimeter quad order.
            # UV and XYZ move together. This repairs only the diagnostic adapter.
            rows=[rows[i] for i in [0,1,3,2]]
            edges=[Vector(rows[(i+1)%4][:3])-Vector(rows[i][:3]) for i in range(4)]
            assert all(abs(edges[i].dot(edges[(i+1)%4]))<1e-6 for i in range(4)), 'Crossed source face'
            verts=[]
            for row in rows:
                v=m@Vector(row[:3])
                verts.append(([v.x/16,v.z/16,v.y/16],row[3:]))
            quads.append({'direction':direction,'vertices':verts})
        result.append({'name':cube['name'],'uuid':cube['uuid'],'rig_bone':owners[cube['uuid']],'quads':quads})
    return result


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--source',default='source/cavebird-clay.bbmodel')
    parser.add_argument('--tag',default='clay-v01')
    parser.add_argument('--surface',action='store_true')
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else None)
    source=CANDIDATE/args.source
    doc=json.loads(source.read_text(encoding='utf8'))
    payload={'width':128,'height':128,'elements':doc['elements']}
    process=subprocess.run(['C:/Program Files/nodejs/node.exe',str(ROOT/'tools/visual_qa/blockbench_cube_uv_oracle.mjs'),'C:/Users/Andrin/AppData/Local/Programs/Blockbench/resources/app.asar'],input=json.dumps(payload),text=True,capture_output=True,check=True)
    oracle=json.loads(process.stdout)
    poses={'rest':posed(doc,oracle)}
    if args.surface:
        for name,t in [('idle',.5),('walk',.25),('walk',.75),('wing_fold',.4),('peck',.3),('peck',.6)]:
            poses[f'{name}-{t}']=posed(doc,oracle,'animation.cavebird.'+name,t)
    materials={'clay':None}
    if args.surface:
        materials.update({'unlit':CANDIDATE/'textures/cavebird-owned.png','checker':CANDIDATE/'textures/cavebird-checker.png'})
    rendered=render(poses,materials,CANDIDATE/'renders'/args.tag,'cavebird-source')
    save_new(CANDIDATE/'evidence'/f'{args.tag}-render-v01.json',{'schema':'cavebird.source-render.v1','source_sha256':sha(source),'script_sha256':sha(__file__),'render_common_sha256':sha(Path(__file__).with_name('render_common.py')),'actual_official_editor_uv_oracle':oracle,'source_pose_quads':poses,'pose_transform_contract':'Own source degrees/additive rotations; parent absolute pivot T*Rz*Ry*Rx*T(-pivot), cube ZYX; independent source diagnosis only','GeckoLib_parser_or_renderer_executed':False,**rendered})
    print('CAVEBIRD_SOURCE_RENDER_COMPLETE',args.tag,'captures='+str(len(rendered['captures'])))


if __name__=='__main__':
    main()
