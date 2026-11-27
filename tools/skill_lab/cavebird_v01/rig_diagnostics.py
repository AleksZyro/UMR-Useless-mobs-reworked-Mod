"""Dense own-source FK floor/foot/joint diagnosis, explicitly not Java/GeckoLib parity."""
import json
import math
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from freeze_inputs import CANDIDATE
from render_common import save_new,sha
from render_bird import posed


def main():
    from mathutils import Vector
    source=CANDIDATE/'source/cavebird.bbmodel'
    doc=json.loads(source.read_text(encoding='utf8'))
    renderdata=json.loads((CANDIDATE/'evidence/surface-v01-render-v01.json').read_text(encoding='utf8'))
    assert renderdata['source_sha256']==sha(source)
    oracle=renderdata['actual_official_editor_uv_oracle']
    rest=posed(doc,oracle)
    bones={}
    def walk(nodes,parent=None):
        for b in nodes:
            if isinstance(b,dict):bones[b['name']]={**b,'parent':parent};walk(b['children'],b['name'])
    walk(doc['outliner'])
    def reserve(part,point):
        # Actual transformed closed cuboid; normal direction from its centroid.
        q=part['quads'];corners=[Vector(r[0]) for face in q for r in face['vertices']]
        centre=sum(corners,Vector())/len(corners)
        depths=[]
        for face in q:
            a,b,c=[Vector(r[0]) for r in face['vertices'][:3]]
            normal=(b-a).cross(c-a).normalized()
            if normal.dot(centre-a)>0:normal=-normal
            depths.append(-normal.dot(point-a)*16)
        return min(depths)
    joints=[]
    for name,bone in bones.items():
        parent=bone['parent']
        if parent is None or parent=='root':continue
        p=Vector([bone['origin'][0]/16,bone['origin'][2]/16,bone['origin'][1]/16])
        left=[r for r in rest if r['rig_bone']==parent]
        right=[r for r in rest if r['rig_bone']==name]
        parent_reserve=max((reserve(r,p) for r in left),default=None)
        child_reserve=max((reserve(r,p) for r in right),default=None)
        joints.append({'joint':name,'parent':parent,'parent_point_reserve':parent_reserve,'child_point_reserve':child_reserve,'declared_minimum':.10,'passes_both_sides':parent_reserve is not None and child_reserve is not None and min(parent_reserve,child_reserve)>=.10-2e-6})
    samples=[]
    for i in range(401):
        time=i/400
        parts=posed(doc,oracle,'animation.cavebird.walk',time)
        feet={}
        for side in ['left','right']:
            points=[Vector(r[0]) for part in parts if part['rig_bone']==side+'_foot' for q in part['quads'] for r in q['vertices']]
            centre=sum(points,Vector())/len(points)
            feet[side]={'centre_author_xyz':[centre.x*16,centre.z*16,centre.y*16],'minimum_author_y':min(p.z*16 for p in points)}
        samples.append({'time':time,'feet':feet,'whole_minimum_author_y':min(r[0][2]*16 for p in parts for q in p['quads'] for r in q['vertices'])})
    drift={}
    for side,interval in [('left',(0,.5)),('right',(.5,1))]:
        window=[s['feet'][side]['centre_author_xyz'] for s in samples if interval[0]<=s['time']<=interval[1]]
        drift[side]={'horizontal_range_author_x':max(v[0] for v in window)-min(v[0] for v in window),'horizontal_range_author_z':max(v[2] for v in window)-min(v[2] for v in window),'vertical_centre_range':max(v[1] for v in window)-min(v[1] for v in window)}
    resets={}
    for a in doc['animations']:
        start=posed(doc,oracle,a['name'],0)
        end=posed(doc,oracle,a['name'],a['length'])
        def rows(data):return [r[0] for p in data for q in p['quads'] for r in q['vertices']]
        resets[a['name']]={'start_rest_xyz_error':max(abs(x-y) for u,v in zip(rows(start),rows(rest)) for x,y in zip(u,v)),'end_rest_xyz_error':max(abs(x-y) for u,v in zip(rows(end),rows(rest)) for x,y in zip(u,v))}
    floor=min(s['whole_minimum_author_y'] for s in samples)
    save_new(CANDIDATE/'evidence/rig-source-diagnostics-v01.json',{'schema':'cavebird.source-rig-diagnostics.v1','source_sha256':sha(source),'script_sha256':sha(__file__),'transform_helper_sha256':sha(Path(__file__).with_name('render_bird.py')),'rest_joint_point_reserves':joints,'declared_internal_reserve_author_units':.10,'walk_source_states':samples,'walk_minimum_author_y':floor,'floor_penetrating_states':sum(s['whole_minimum_author_y']< -1e-6 for s in samples),'support_interval_source_foot_drift':drift,'clip_reset_source_xyz':resets,'limits':['Source FK matrix evaluation only; official Blockbench UV geometry but no Java/GeckoLib animation parser/render execution','Point reserve is not full moving seam or collision proof','Zero entity velocity; foot height/centre is not world locking','No client/controller/start-stop blend/FPS proof'],'rig_pass':False,'moving_joint_gap_pass':False,'footlock_pass':False})
    print(json.dumps({'source_joint_failures':[j['joint'] for j in joints if not j['passes_both_sides']],'walk_source_samples':401,'walk_minimum_author_y':floor,'support_drift':drift,'rig_approved':False}))


if __name__=='__main__':main()
