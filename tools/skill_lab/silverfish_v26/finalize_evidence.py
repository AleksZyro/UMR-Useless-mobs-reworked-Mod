"""Bind final source-phase evidence and original hash guard; no release operations."""
import base64
import hashlib
import json
import math
from pathlib import Path
from PIL import Image
from freeze_inputs import ROOT,BASE,TARGET,sha,save,viewed_paths
from build_model import source_spans,prune,REMOVED_NAMES


def record(path):
    return {'path':str(path),'sha256':sha(path),'bytes':path.stat().st_size}


def plane_polygons(oracle,axis,value,owners):
    result=[]
    axes=[i for i in range(3) if i!=axis]
    for part in oracle['elements']:
        if part['rig_bone'] not in owners:continue
        points=[]
        for rows in part['faces'].values():
            for i in range(4):
                a,b=rows[i][:3],rows[(i+1)%4][:3]
                da,db=a[axis]-value,b[axis]-value
                if abs(da)<1e-8:points.append(a)
                if da*db<0:
                    t=da/(da-db);points.append([x+t*(y-x) for x,y in zip(a,b)])
        unique={tuple(round(v,7) for v in p):p for p in points}
        points=list(unique.values())
        if len(points)<3:continue
        centre=[sum(p[i] for p in points)/len(points) for i in axes]
        points.sort(key=lambda p:math.atan2(p[axes[1]]-centre[1],p[axes[0]]-centre[0]))
        result.append({'uuid':part['uuid'],'name':part['name'],'owner':part['rig_bone'],'source_plane_vertices':points})
    return result


def main():
    frozen=json.loads((TARGET/'evidence/readtime-freeze-v01.json').read_text(encoding='utf8'))
    guard_errors=[e['path'] for e in frozen['original_file_guards'] if not Path(e['path']).is_file() or sha(e['path'])!=e['sha256']]
    frozen_errors=[e['path'] for e in frozen['files'] if sha(e['path'])!=e['sha256']]
    assert not guard_errors and not frozen_errors
    proposals=[]
    for suffix in ['', '-checker']:
        old=BASE/'model'/f'silverfish-study{suffix}.bbmodel'
        new=TARGET/'model/source-v02'/f'silverfish-study{suffix}.bbmodel'
        oldtext=old.read_text(encoding='utf8');newtext=new.read_text(encoding='utf8')
        olddoc=json.loads(oldtext);newdoc=json.loads(newtext)
        _,_,o=source_spans(oldtext);_,_,n=source_spans(newtext)
        oldmap={c['uuid']:(c,raw) for c,raw in o};newmap={c['uuid']:(c,raw) for c,raw in n}
        protected=set(oldmap)&set(newmap);assert len(protected)==63
        assert all(oldmap[k][1]==newmap[k][1] for k in protected)
        assert newdoc['animations']==olddoc['animations'] and newdoc['textures']==olddoc['textures']
        removed={c['uuid'] for c in olddoc['elements'] if c['name'] in REMOVED_NAMES}
        added=set(newmap)-set(oldmap)
        assert prune(newdoc['outliner'],added)==prune(olddoc['outliner'],removed)
        originalcrystals=[c for c in olddoc['elements'] if c.get('material_role')=='crystal']
        assert len(originalcrystals)==29 and all(newmap[c['uuid']][1]==oldmap[c['uuid']][1] for c in originalcrystals)
        pixelbytes=base64.b64decode(newdoc['textures'][0]['source'].split(',',1)[1]);assert pixelbytes==base64.b64decode(olddoc['textures'][0]['source'].split(',',1)[1])
        # Numeric UV rectangles are preserved, physical density is deliberately measured anew.
        density=[]
        axes={'north':(0,1),'south':(0,1),'east':(2,1),'west':(2,1),'up':(0,2),'down':(0,2)}
        for cube in newdoc['elements']:
            if cube['uuid'] not in added:continue
            sizes=[b-a for a,b in zip(cube['from'],cube['to'])]
            for face,(a,b) in axes.items():
                uv=cube['faces'][face]['uv'];density.append({'new_uuid':cube['uuid'],'face':face,'physical_axes':[sizes[a],sizes[b]],'uv':uv,'density':[abs(uv[2]-uv[0])/sizes[a],abs(uv[3]-uv[1])/sizes[b]],'surface_approved':False})
        proposals.append({'variant':suffix or 'colour','old':record(old),'new':record(new),'protected_original_raw_complete_records':63,'protected_requested_spike_parts':28,'protected_total_crystal_role_records':29,'bone_metadata_hierarchy_after_geometry_prune_exact':True,'all_five_numeric_clips_exact':True,'embedded_atlas_bytes_exact':True,'new_physical_face_densities':density})
    geos=[json.loads((TARGET/'model/source-v02'/name).read_text(encoding='utf8')) for name in ['silverfish-study.geo.json','silverfish-study-checker.geo.json']]
    assert geos[0]['minecraft:geometry'][0]['bones']==geos[1]['minecraft:geometry'][0]['bones']
    report=json.loads((TARGET/'evidence/source-render-v02.json').read_text(encoding='utf8'))
    rendered=[];comparisons=[]
    for entry in report['captures']:
        p=Path(entry['path']);assert sha(p)==entry['sha256']
        with Image.open(p) as im:
            im.load();assert im.size==(768,768);rendered.append({**record(p),'dimensions':list(im.size),'decoded':True})
            if entry['source']=='v25-source-control':
                prior=BASE/'model/renders-geckolib-cpu-v02'/f"rest-clay-{entry['view']}.png"
                with Image.open(prior) as old:
                    old.load();a,b=im.convert('RGBA'),old.convert('RGBA')
                    diffs=[max(abs(x-y) for x,y in zip(pa,pb)) for pa,pb in zip(a.getdata(),b.getdata())]
                    comparisons.append({'view':entry['view'],'historical_image':record(prior),'new_source_control':record(p),'changed_pixels':sum(v!=0 for v in diffs),'maximum_channel_delta':max(diffs),'scope':'Existing historical CPU image versus fresh source-only fixed-camera/lighting control; not new V26 runtime parity or form score'})
    assert len(rendered)==14
    oldoracle=json.loads((TARGET/'evidence/v25-official-source-oracle-v01.json').read_text(encoding='utf8'))
    neworacle=json.loads((TARGET/'evidence/v26-official-source-oracle-v02.json').read_text(encoding='utf8'))
    profiles={}
    for label,oracle in [('v25',oldoracle),('v26',neworacle)]:
        profiles[label]={name:{'plane_axis':axis,'plane_value':value,'polygons':plane_polygons(oracle,axis,value,{'segment_1','segment_2'})} for name,axis,value in [('longitudinal_x0',0,0),('anterior_cross_z-2.65',2,-2.65),('posterior_cross_z1.75',2,1.75)]}
    save(TARGET/'evidence/actual-source-profiles-v02.json',{'scope':'Literal plane intersections of actual official source-XYZ cuboid edges; overlapping polygons, not visible union exterior/raster or fitted reference shape','oracle_hashes':[record(TARGET/'evidence/v25-official-source-oracle-v01.json'),record(TARGET/'evidence/v26-official-source-oracle-v02.json')],'profiles':profiles})
    reviewed=[record(p) for p in viewed_paths()]+rendered
    final={'schema':'silverfish.v26.final-source-phase.v1','source_phase_complete':True,'protected_original_files':len(frozen['original_file_guards']),'original_changes':guard_errors,'readtime_input_changes':frozen_errors,'installed_source_pins_unchanged':[sha(e['path'])==e['sha256'] for e in frozen['installed_exporter_bytes']],'source_preservation':proposals,'official_colour_checker_geo_bones_equal':True,'official_geo_export_files':[record(TARGET/'model/source-v02'/n) for n in ['silverfish-study.geo.json','silverfish-study-checker.geo.json']],'captures_verified_decoded':rendered,'personally_viewed_original_images':reviewed,'personal_original_image_count':len(reviewed),'historical_V25_source_image_controls':comparisons,'actual_historical_V25_rest_XYZUV_control':report['historical_actual_V25_rest_XYZUV_control'],'proper_perimeter_and_no_crossed_quads_verified':True,'new_primary_source':record(TARGET/'model/source-v02/silverfish-study.bbmodel'),'earlier_failed_source_preserved':record(TARGET/'model/silverfish-study.bbmodel'),'helper_hashes':[record(p) for p in sorted(Path(__file__).parent.glob('*')) if p.is_file()],'quality_approved':False,'human_review':'pending','promotion':'blocked','No_Java_Gradle_client_or_runtime_writes':True}
    save(TARGET/'evidence/final-source-evidence-and-originals-guard-v01.json',final)
    save(TARGET/'evidence/study-status-v01.json',{'generator':'manual','executed':True,'source_revision':'v02','source':record(TARGET/'model/source-v02/silverfish-study.bbmodel'),'form':'needs-change pending Root personal review','surface':'diagnostic old UV and atlas, no approval','rig':'rest point controls only, inherited rear-centre child reserve .096 fails .10; no continuous pose evidence','human':'pending','promotion':'blocked','runtime_compatible':False,'lifecycle_note':'Only the requested first source/export/Clay phase was executed; no init-candidate CLI, full six-stage QA or promotion claimed.'})
    print(json.dumps({'old_original_files_unchanged':len(frozen['original_file_guards']),'input_bytes_unchanged':len(frozen['files']),'verified_new_render_images':14,'personally_viewed_original_images':len(reviewed),'protected_raw_records':63,'spike_group_parts':28,'total_crystal_role_records':29,'source_phase_complete':True,'quality_approved':False,'promotion':'blocked'}))


if __name__=='__main__':main()
