"""V26 whole-body construction hypothesis. Preserve every non-body record as raw bytes."""
import argparse
import copy
import hashlib
import json
import math
from pathlib import Path
import uuid
from freeze_inputs import ROOT,BASE,TARGET,sha,save

REMOVED_NAMES={
 'whole_s1_body_core_v19','whole_s1_inner_back_v20','shell_anterior_main',
 'shell_anterior_cheek_left','shell_anterior_cheek_right',
 'whole_segment_1_upper_shoulder_left_v25','whole_segment_1_upper_shoulder_right_v25',
 'profile_core_2','whole_s2_inner_back_v20','shell_posterior_main',
 'shell_posterior_haunch_left','shell_posterior_haunch_right',
 'whole_segment_2_upper_shoulder_left_v25','whole_segment_2_upper_shoulder_right_v25'}


def rotate(v,degrees,order='XYZ'):
    x,y,z=v
    for axis in order:
        angle=math.radians(degrees['XYZ'.index(axis)]);s,c=math.sin(angle),math.cos(angle)
        if axis=='X':y,z=c*y-s*z,s*y+c*z
        elif axis=='Y':x,z=c*x+s*z,-s*x+c*z
        else:x,y=c*x-s*y,s*x+c*y
    return [x,y,z]


def reserve(cube,point):
    local=rotate([v-o for v,o in zip(point,cube['origin'])],[-v for v in cube['rotation']],order='ZYX')
    local=[v+o for v,o in zip(local,cube['origin'])]
    return min(min(v-a,b-v) for v,a,b in zip(local,cube['from'],cube['to']))


def composed(pitch,side_angle):
    p,a=math.radians(pitch),math.radians(side_angle)
    # Exact Euler ZYX decomposition of Rx(pitch)*Rz(side_angle).
    return [math.degrees(math.atan2(math.sin(p)*math.cos(a),math.cos(p))),
            math.degrees(math.asin(-math.sin(p)*math.sin(a))),
            math.degrees(math.atan2(math.cos(p)*math.sin(a),math.cos(a)))]


def new_cube(template,name,owner,centre,size,rotation):
    result=copy.deepcopy(template)
    result.update(uuid=str(uuid.uuid5(uuid.NAMESPACE_URL,'umr-silverfish-v26:'+name)),name=name,
                  rig_bone=owner,origin=list(centre),rotation=list(rotation),
                  **{'from':[c-s/2 for c,s in zip(centre,size)],'to':[c+s/2 for c,s in zip(centre,size)]})
    result['v26_geometry_only']={'construction':'Whole closed load-bearing body mass','surface_status':'inherited atlas and paint metadata diagnostic; physical density/frames not approved','source_uv_template_uuid':template['uuid']}
    return result


def source_spans(text):
    decoder=json.JSONDecoder();start=text.index('"elements"');start=text.index('[',start)
    entries=[];i=start+1
    while True:
        while text[i].isspace() or text[i]==',':i+=1
        if text[i]==']':return start,i+1,entries
        obj,end=decoder.raw_decode(text,i);entries.append((obj,text[i:end]));i=end


def root_value_span(text,key):
    start=text.index('"'+key+'"');start=text.index(':',start)+1
    while text[start].isspace():start+=1
    _,end=json.JSONDecoder().raw_decode(text,start)
    return start,end


def prune(nodes,remove,new_groups=None):
    result=[]
    for node in nodes:
        if isinstance(node,str):
            if node not in remove:result.append(node)
        else:
            b=copy.deepcopy(node);b['children']=prune(b['children'],remove,new_groups)
            if new_groups and b['name'] in new_groups:b['children']+=new_groups[b['name']]
            result.append(b)
    return result


def construct(doc,revision=1):
    named={c['name']:c for c in doc['elements']}
    assert REMOVED_NAMES<=set(named)
    new=[]
    specs=[(1,[0,5.4,-2.3577062261420365],7.9,3.3,4.88,38,-10,
            [0,5.7,-2.65],[2.5,7.2,3.6]),
           (2,[0,5.2,1.6],8.0,2.9,4.65,35,12,
            [0,5.5,1.75],[3.1,6.8,3.8])]
    for index,centre,width,height,depth,side_angle,pitch,spinecentre,spinesize in specs:
        owner='segment_'+str(index)
        inner=named['whole_s'+str(index)+'_inner_back_v20']
        # Narrow full height keystone supports the unchanged crystal root.
        new.append(new_cube(inner,f'whole_s{index}_dorsal_keystone_v26',owner,spinecentre,spinesize,[pitch,0,0]))
        templates=[named['shell_anterior_cheek_left' if index==1 else 'shell_posterior_haunch_left'],named['shell_anterior_cheek_right' if index==1 else 'shell_posterior_haunch_right']]
        for side,sign,template in zip(['left','right'],[-1,1],templates):
            bodycentre=[sign*(1.1 if index==1 else 1.05),centre[1],centre[2]]
            new.append(new_cube(template,f'whole_s{index}_oblique_body_{side}_v26',owner,bodycentre,[width,height,depth],composed(pitch,-sign*side_angle)))
        if revision==2:
            # The measured axial bone pivots need a low central body bridge.
            # It never covers the separated high keystone roofs.
            template=named['whole_s1_body_core_v19' if index==1 else 'profile_core_2']
            new.append(new_cube(template,f'whole_s{index}_lower_axial_body_v26',owner,
                                [0,3.9,-2.45 if index==1 else 1.6],
                                [2.8,3.6,5.7 if index==1 else 5.8],[-4 if index==1 else 8,0,0]))
    removed=[c for c in doc['elements'] if c['name'] in REMOVED_NAMES]
    assert len(removed)==14 and len(new)==(8 if revision==2 else 6)
    removed_ids={c['uuid'] for c in removed}
    protected=[c for c in doc['elements'] if c['uuid'] not in removed_ids]
    assert len(protected)==63
    crystals=[c for c in protected if c.get('material_role')=='crystal']
    # Eight requested groups have 28 parts; the separate tail point is a 29th
    # explicit crystal-role record and is protected too, not omitted to fit 28.
    assert len(crystals)==29
    requested=[c for c in crystals if c['uuid']!='f804d753-b5ba-52cd-a782-d3f28f102396']
    assert len(requested)==28
    groups={owner:[c['uuid'] for c in new if c['rig_bone']==owner] for owner in ['segment_1','segment_2']}
    result=copy.deepcopy(doc)
    result['elements']=protected+new
    result['outliner']=prune(doc['outliner'],removed_ids,groups)
    witnesses=[]
    bones={}
    def read_bones(nodes,parent=None):
        for node in nodes:
            if isinstance(node,dict):bones[node['name']]={**node,'parent':parent};read_bones(node['children'],node['name'])
    read_bones(doc['outliner'])
    for name in ['segment_1','segment_2','segment_3','leg_1_-1','leg_1_1','leg_2_-1','leg_2_1']:
        point=bones[name]['origin'];parent=bones[name]['parent']
        parentparts=[c for c in result['elements'] if c['rig_bone']==parent]
        childparts=[c for c in result['elements'] if c['rig_bone']==name]
        witnesses.append({'connection':name,'point':point,'parent_best_reserve':max(reserve(c,point) for c in parentparts),'child_best_reserve':max(reserve(c,point) for c in childparts),'declared_reserve':.10,'scope':'Rest point in actual transformed closed parent/child volume; not moving seam proof'})
    rootnames=['main_crystal_1_0','main_crystal_2_0','shoulder_cluster_root_-1','shoulder_cluster_root_1','front_center_crystal_0','rear_center_crystal_0','rear_cluster_-1_0','rear_cluster_1_0']
    for name in rootnames:
        cube=named[name];point=cube['origin'];owner=cube['rig_bone']
        body=[c for c in result['elements'] if c['rig_bone']==owner and c.get('material_role')!='crystal']
        witnesses.append({'connection':name,'point':point,'parent_best_reserve':max(reserve(c,point) for c in body),'child_best_reserve':reserve(cube,point),'declared_reserve':.10,'scope':'Same-owner static spike root point; complete unchanged crystal group, not animated crystal seam proof'})
    static=[]
    for index,point in [(1,[-.8,7,-2.5]),(1,[.8,7,-2.5]),(2,[-.9,6.9,1.8]),(2,[.9,6.9,1.8])]:
        side='left' if point[0]<0 else 'right'
        pair=[next(c for c in new if c['name']==f'whole_s{index}_{suffix}_v26') for suffix in ['dorsal_keystone','oblique_body_'+side]]
        static.append({'owner':'segment_'+str(index),'side':side,'point':point,'sided_reserves':[reserve(c,point) for c in pair],'declared_reserve':.10})
    return result,removed,new,protected,witnesses,static


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--revision',type=int,choices=[1,2],default=1);args=parser.parse_args()
    frozen=json.loads((TARGET/'evidence/readtime-freeze-v01.json').read_text(encoding='utf8'))
    for entry in frozen['files']:assert sha(entry['path'])==entry['sha256'],'Frozen input changed'
    for entry in frozen['installed_exporter_bytes']:assert sha(entry['path'])==entry['sha256'],'Installed source changed'
    reports=[]
    for suffix in ['', '-checker']:
        source=BASE/'model'/f'silverfish-study{suffix}.bbmodel'
        text=source.read_text(encoding='utf8');doc=json.loads(text)
        result,removed,new,protected,witnesses,static=construct(doc,args.revision)
        a,b,records=source_spans(text)
        originalblocks={c['uuid']:raw for c,raw in records}
        keep={c['uuid'] for c in protected}
        blocks=[raw for c,raw in records if c['uuid'] in keep]
        blocks += [json.dumps(c,ensure_ascii=False,indent=2).replace('\n','\n    ') for c in new]
        replacement='[\n    '+',\n    '.join(blocks)+'\n  ]'
        transformed=text[:a]+replacement+text[b:]
        a,b=root_value_span(transformed,'outliner')
        outline=json.dumps(result['outliner'],ensure_ascii=False,indent=2).replace('\n','\n  ')
        transformed=transformed[:a]+outline+transformed[b:]
        assert json.loads(transformed)==result
        _,_,actualblocks=source_spans(transformed)
        currentblocks={c['uuid']:raw for c,raw in actualblocks}
        assert all(currentblocks[c['uuid']]==originalblocks[c['uuid']] for c in protected),'Protected raw record bytes changed'
        assert result['animations']==doc['animations'] and result['textures']==doc['textures']
        modeldir=TARGET/'model' if args.revision==1 else TARGET/'model/source-v02'
        output=modeldir/f'silverfish-study{suffix}.bbmodel';output.parent.mkdir(parents=True,exist_ok=True)
        with output.open('x',encoding='utf8',newline='') as stream:stream.write(transformed)
        reports.append({'variant':suffix or 'colour','source_sha256':sha(output),'old_sha256':sha(source),'protected_raw_complete_records':len(protected),'protected_requested_crystal_records':28,'protected_total_crystal_role_records':29,'removed_records':removed,'new_records':new,'joint_spike_witnesses':witnesses,'same_bone_internal_witnesses':static,'all_changed_joint_reserves_pass':all(min(w['parent_best_reserve'],w['child_best_reserve'])>=.10-1e-7 for w in witnesses),'all_static_reserves_pass':all(min(w['sided_reserves'])>=.10-1e-7 for w in static)})
    plan={'longitudinal_intent':'S1 rises rearward at -10 degrees; S2 descends rearward at +12. Shorter narrow keystones preserve two separate raised crystal-bearing modules. No shared hood. These are own hypothesis angles, not recovered source depth/camera metrics.','cross_section_intent':'Two thick opposing oblique load-bearing masses and a narrow full keystone, replacing the broad lower core, vertical intermediate wall and thin lower/upper overlays together. External height/width must be judged from actual union profiles and matched images.','budget':'77 old -14 whole body records +6 new whole body records =69 cubes/414 quads/828 triangle equivalents. Six masses cover physical body and spike support; count reduction is not an acceptance gate.','spikes':'All28 parts/eight groups including14 additions raw-byte-exact; no translations, no omissions','UV':'Original face UV rectangles, embedded textures and atlas bytes retained only for geometry diagnosis; physical density and paint frames invalidate any carried surface approval','runtime':'No Java/Gradle/Minecraft executed; source-only rest geometry and Node export first','form':'unapproved hypothesis','variants':reports}
    count=63+len(new)
    plan.update(revision=args.revision,budget=f'77 -14 old body records +{len(new)} new closed body masses = {count} cubes/{count*6} quads/{count*12} triangle equivalents; narrow lower bridges protect actual axial pivots, not decorative count targets.' if args.revision==2 else plan['budget'],geometry_helper_sha256=sha(__file__))
    save(TARGET/'evidence'/f'source-construction-v0{args.revision}.json',plan)
    print(json.dumps({'revision':args.revision,'created':2,'cubes':count,'quads':count*6,'protected_raw_records':63,'crystals_exact':28,'joint_reserves_pass':[r['all_changed_joint_reserves_pass'] for r in reports],'static_reserves_pass':[r['all_static_reserves_pass'] for r in reports],'quality_approved':False}))


if __name__=='__main__':main()
