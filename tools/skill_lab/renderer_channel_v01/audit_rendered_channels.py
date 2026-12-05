"""Compare explicit-UV numeric authoring against real recursive renderer XYZUV.

Read-only, standard library. Zero rest-bone rotation, closed uninflated cuboids,
linear numeric keys only. Model space, NOT controller/reset/lighting/client QA.
"""
import hashlib
import json
import math
from pathlib import Path
import sys

TOL = 2e-5  # author model units, not blocks or a gameplay seam budget
DIRECTIONS = ('west', 'east', 'north', 'south', 'up', 'down')

def identity(): return [[float(i == j) for j in range(4)] for i in range(4)]
def mul(a,b): return [[sum(a[i][k]*b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]
def point(a,p): return [sum(a[i][j]*[*p,1][j] for j in range(4)) for i in range(3)]
def translate(v):
    m=identity()
    for i in range(3): m[i][3]=v[i]
    return m
def rotation(angles):
    x,y,z=map(math.radians,angles)
    sx,cx,sy,cy,sz,cz=math.sin(x),math.cos(x),math.sin(y),math.cos(y),math.sin(z),math.cos(z)
    return mul(mul([[cz,-sz,0,0],[sz,cz,0,0],[0,0,1,0],[0,0,0,1]],
                   [[cy,0,sy,0],[0,1,0,0],[-sy,0,cy,0],[0,0,0,1]]),
                   [[1,0,0,0],[0,cx,-sx,0],[0,sx,cx,0],[0,0,0,1]])
def transform(pivot,angles,offset=(0,0,0),scale=(1,1,1)):
    s=identity()
    for i in range(3):s[i][i]=scale[i]
    return mul(mul(mul(translate([a+b for a,b in zip(pivot,offset)]),rotation(angles)),s),translate([-x for x in pivot]))
def sample(points,t):
    if t<=points[0][0]:return points[0][1]
    for (a,x),(b,y) in zip(points,points[1:]):
        if t<=b:return [u+(v-u)*(t-a)/(b-a) for u,v in zip(x,y)]
    return points[-1][1]
def corners(c):
    xl,yl,zl=c['from'];xh,yh,zh=c['to']
    return {'west':[(xl,yh,zh),(xl,yh,zl),(xl,yl,zl),(xl,yl,zh)],
            'east':[(xh,yh,zl),(xh,yh,zh),(xh,yl,zh),(xh,yl,zl)],
            'north':[(xl,yh,zl),(xh,yh,zl),(xh,yl,zl),(xl,yl,zl)],
            'south':[(xh,yh,zh),(xl,yh,zh),(xl,yl,zh),(xh,yl,zh)],
            'up':[(xl,yh,zh),(xh,yh,zh),(xh,yh,zl),(xl,yh,zl)],
            'down':[(xl,yl,zl),(xh,yl,zl),(xh,yl,zh),(xl,yl,zh)]}
def need(ok,message):
    if not ok:raise ValueError(message)
def numeric_vector(v, length=3):
    return isinstance(v,list) and len(v)==length and all(type(x) in (int,float) and math.isfinite(x) for x in v)
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def audit(source, geometry, animation, schedule, report):
    doc=json.loads(Path(source).read_bytes());geo=json.loads(Path(geometry).read_bytes())
    plan=json.loads(Path(schedule).read_bytes());actual=json.loads(Path(report).read_bytes())
    need(actual['schema']=='geckolib_rendered_channels_v1','Unsupported capture schema')
    for name,path in (('geometry',geometry),('animation',animation),('schedule',schedule)):
        need(actual['input_sha256'][name]==sha(path),'Stale '+name+' capture')
    elems={e['uuid']:e for e in doc['elements']};bones={};owned={};uuids=set()
    need(len(elems)==len(doc['elements']),'Duplicate cube UUID')
    def walk(nodes,parent=None):
        for b in nodes:
            if isinstance(b,str):
                need(parent is not None and b in elems and b not in owned,'Invalid cube owner');owned[b]=parent
                bones[parent]['cubes'].append(elems[b]);continue
            need(b['name'] not in bones and b['uuid'] not in uuids,'Duplicate bone')
            need(b.get('rotation',[0,0,0])==[0,0,0],'Unsupported nonzero rest-bone rotation')
            need(numeric_vector(b.get('origin')),'Invalid bone pivot')
            uuids.add(b['uuid']);bones[b['name']]={'source':b,'parent':parent,'cubes':[]};walk(b['children'],b['name'])
    walk(doc['outliner']);need(set(owned)==set(elems),'Unowned cubes')
    for e in elems.values():
        need(e['type']=='cube' and not any(e.get(k) for k in ('inflate','rescale','box_uv','mirror_uv')),
             'Unsupported cube deformation')
        need(all(numeric_vector(e.get(k)) for k in ('from','to','origin','rotation')),'Invalid cube transform')
        need(e.get('stretch',[1,1,1])==[1,1,1] and e.get('export',True),'Unsupported stretch/hidden export')
        need(all(b>a for a,b in zip(e['from'],e['to'])),'Only closed positive cuboids')
        need(set(e['faces'])==set(DIRECTIONS),'All six faces required')
        for f in e['faces'].values():
            need(f.get('texture')==0 and not f.get('rotation') and numeric_vector(f.get('uv'),4),'Unsupported face mapping')
    rawbones=geo['minecraft:geometry'][0]['bones']
    need({b['name'] for b in rawbones}==set(bones),'Source/export bones differ')
    need(sum(len(b.get('cubes',[])) for b in rawbones)==len(elems),'Source/export cube count differs')
    clips={}
    for a in doc['animations']:
        need(a['name'] not in clips and a.get('snapping') in (20,40),'Duplicate clip/unsupported raster')
        need(a.get('loop') in ('loop','once','hold') and not any(a.get(k) for k in
             ('anim_time_update','blend_weight','start_delay','loop_delay')),'Unsupported animation timing')
        tracks={}
        for uid,tr in a['animators'].items():
            need(tr['name'] in bones and bones[tr['name']]['source']['uuid']==uid,'Unknown animator owner')
            need(tr.get('type')=='bone' and not tr.get('rotation_global'),'Unsupported animator')
            channels={}
            for k in tr['keyframes']:
                need(k['channel'] in ('rotation','position','scale') and k['interpolation']=='linear'
                     and k.get('easing','linear')=='linear' and len(k['data_points'])==1
                     and not k.get('easingArgs') and not k.get('bezier'),'Unsupported interpolation')
                v=[k['data_points'][0][axis] for axis in 'xyz']
                need(all(isinstance(x,(int,float)) and math.isfinite(x) for x in v),'Nonnumeric key')
                need(math.isfinite(k['time']) and 0<=k['time']<=a['length'],'Invalid key time')
                need(k['channel']!='scale' or all(x>0 for x in v),'Unsupported zero/negative scale')
                channels.setdefault(k['channel'],[]).append((k['time'],v))
            for values in channels.values():
                values.sort();need(values[0][0]==0 and all(b[0]>a[0] for a,b in zip(values,values[1:])),'Missing start/duplicate key')
            tracks[tr['name']]=channels
        clips[a['name']]={'duration':a['length'],'tracks':tracks}
    need(set(actual['diagnostic_poses'])=={p['label'] for p in plan},'Missing/extra poses')
    maximum=0.;uvmax=0.;rows=0
    for req in plan:
        pose=actual['diagnostic_poses'][req['label']];need(pose['request']==req,'Changed sample request')
        tracks={} if req['clip'] is None else clips[req['clip']]['tracks']
        if req['clip'] is not None:need(0<=req['seconds']<=clips[req['clip']]['duration'],'Out-of-range sample')
        world={}
        for name,b in bones.items():
            values={c:sample(v,req['seconds']) for c,v in tracks.get(name,{}).items() if c in req['channels']}
            local=transform(b['source']['origin'],values.get('rotation',[0,0,0]),
                            values.get('position',[0,0,0]),values.get('scale',[1,1,1]))
            world[name]=mul(world[b['parent']],local) if b['parent'] else local
        rendered=pose['render'];verts=rendered['vertices_xyz_uv'];covered=set();seen=set()
        for span in rendered['cube_spans']:
            name,index=span['bone'],span['cube_index'];need((name,index) not in seen,'Repeated cube span');seen.add((name,index))
            c=bones[name]['cubes'][index]
            matrix=mul(world[name],transform(c['origin'],c.get('rotation',[0,0,0])))
            xyz=corners(c);directions=span['quad_directions']
            need(len(directions)==6 and set(directions)==set(DIRECTIONS),'Missing cube faces')
            need(span['end']-span['start']==24,'Unexpected vertex count')
            for face_index,face in enumerate(directions):
                u0,v0,u1,v1=c['faces'][face]['uv']
                if face in ('up','down'):u0,v0,u1,v1=u1,v1,u0,v0
                uv=[(u1,v0),(u0,v0),(u0,v1),(u1,v1)]
                for i,p in enumerate(xyz[face]):
                    row=span['start']+face_index*4+i;need(row not in covered,'Overlapping spans');covered.add(row)
                    v=verts[row];expected=point(matrix,p)
                    need(len(v)==5 and all(math.isfinite(x) for x in v),'Nonfinite rendered row')
                    error=max(abs(v[a]*16-expected[a]) for a in range(3));maximum=max(maximum,error)
                    uv_error=max(abs(v[3]-uv[i][0]/doc['resolution']['width']),abs(v[4]-uv[i][1]/doc['resolution']['height']))
                    uvmax=max(uvmax,uv_error);rows+=1
                    need(error<=TOL,f"XYZ mismatch {req['label']}/{name}/{index}/{face}/{i}: {error}")
                    need(uv_error<=1e-6,'UV mismatch')
        need(len(seen)==len(elems) and covered==set(range(len(verts))),'Incomplete capture topology')
    return {'status':'PASS_RENDERED_CHANNELS_DIAGNOSTIC_ONLY','poses':len(plan),'vertex_rows':rows,
            'max_xyz_error_model_units':maximum,'max_uv_error':uvmax,
            'not_proven':['controller reset/hold/blend','GPU normals/shading','world foot locking','client','aesthetic quality','FPS']}

if __name__=='__main__':
    try: print(json.dumps(audit(*sys.argv[1:]),indent=2))
    except (ValueError,KeyError,IndexError,TypeError) as error:
        print(json.dumps({'status':'FAIL_RENDERED_CHANNELS','error':str(error)}));raise SystemExit(1)
