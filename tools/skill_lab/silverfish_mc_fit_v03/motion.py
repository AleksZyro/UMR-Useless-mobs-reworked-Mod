"""Actual two-rig finite motion comparison for changed cuboid hips, not client QA."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[3]
BASE=ROOT/'Modelle/Exports/umr-studio/corrupted-silverfish/mc-profile-v02-20261013'
OUT=ROOT/'Modelle/Exports/umr-studio/corrupted-silverfish/mc-fit-v03-20261013'
PROBE=ROOT/'tools/skill_lab/silverfish_rig_probe_v01/probe.py'
spec=importlib.util.spec_from_file_location('bound_native_rig_probe',PROBE); probe=importlib.util.module_from_spec(spec); spec.loader.exec_module(probe)
def load(p): return json.loads(Path(p).read_text(encoding='utf8'))
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(p,value):
    with p.open('x',encoding='utf8') as stream: json.dump(value,stream,indent=2)
def author(p): return [p[0],p[2],-p[1]]
def native(p): return [p[0],-p[2],p[1]]


def bones(document):
    result={}
    def visit(nodes,parent=None):
        for node in nodes:
            if isinstance(node,dict):
                assert node['rotation']==[0,0,0]
                result[node['name']]={**node,'parent_name':parent}; visit(node['children'],node['name'])
    visit(document['outliner']); return result


def main():
    import bpy
    from mathutils import Matrix,Vector
    from bpy_extras.anim_utils import action_get_channelbag_for_slot
    folder=OUT/'motion'; assert not folder.exists()
    binding=load(OUT/'evidence/input-binding.json'); static=load(OUT/'evidence/render-report.json')
    for row in binding['inputs']+binding['runtime_guard']: assert sha(row['path'])==row['sha256']
    assert sha(probe.ORACLE)==probe.PINS[probe.ORACLE]
    folder.mkdir(); bpy.ops.wm.read_factory_settings(use_empty=True)
    fixture=probe.actual_fixture(); save(folder/'fixture.json',fixture)
    module_files=sorted({Path(m.__file__).resolve() for m in sys.modules.values() if getattr(m,'__file__',None) and Path(m.__file__).is_file() and str(Path(m.__file__).resolve()).startswith(str(ROOT))})
    save(folder/'input-binding.json',{'script_sha256':sha(__file__),'actual_fixture':fixture,
        'local_loaded_modules':[{'path':str(p),'sha256':sha(p)} for p in module_files],
        'sources':[{'path':str(p),'sha256':sha(p)} for p in (PROBE,probe.ORACLE,OUT/'model/silverfish-fit.bbmodel',BASE/'surface-v2/silverfish-profile.bbmodel')],
        'sampling_step_seconds':.005,'actual_target':'Blender rigid-owner keyframes, not a game codec'})
    all_reports=[]; controls=load(BASE/'surface-v2/render-report.json')['captures']; camera_control=next(c for c in controls if c['mode']=='unlit' and c['view']=='perspective')
    for variant in ('baseline','fit'):
        saved=next(r for r in static['native_saved'] if r['variant']==variant); assert sha(saved['path'])==saved['sha256']
        document=load(BASE/'surface-v2/silverfish-profile.bbmodel' if variant=='baseline' else OUT/'model/silverfish-fit.bbmodel')
        skeleton=bones(document); clips=probe.clip_source(document); assert len(skeleton)==23
        bpy.ops.wm.open_mainfile(filepath=saved['path']); scene=bpy.context.scene
        objects={p['uuid']:bpy.data.objects['part_'+p['uuid']] for p in document['elements']}
        ownership={p['uuid']:p['rig_bone'] for p in document['elements']}
        raw={uid:[author(o.matrix_world@v.co) for v in o.data.vertices] for uid,o in objects.items()}
        local={uid:[list(v.co) for v in o.data.vertices] for uid,o in objects.items()}
        owners=probe.make_owners(skeleton)
        for uid,obj in objects.items():
            origin=skeleton[ownership[uid]]['origin']; old_world=obj.matrix_world.copy()
            obj.parent=owners[ownership[uid]]; obj.matrix_parent_inverse=Matrix.Identity(4)
            obj.matrix_basis=Matrix.Translation(Vector(native([-x for x in origin])))@old_world
        probe.install_clips(owners,clips); scene.render.fps=probe.FPS
        scene.frame_start,scene.frame_end=0,1082
        for name,clip in clips.items(): scene.timeline_markers.new(name,frame=clip['start_frame'])
        scene.use_preview_range=True; scene.frame_preview_start=clips['walk']['start_frame']; scene.frame_preview_end=round(clips['walk']['start_frame']+probe.FPS*clips['walk']['duration'])
        feet={p['name']:p['uuid'] for p in document['elements'] if p['name'].startswith('foot_')}; assert len(feet)==6
        witnesses=load(OUT/'evidence/construction.json')['joint_witnesses']
        maximum_error=0
        def sample(clip_name,seconds,full=False):
            nonlocal maximum_error
            clip=clips[clip_name] if clip_name else {'start_frame':0,'tracks':{}}
            probe.frame(scene,clip,seconds); bpy.context.view_layer.update()
            expected=probe.source_matrices(skeleton,clip['tracks'],seconds)
            actual={uid:[author(obj.matrix_world@v.co) for v in obj.data.vertices] for uid,obj in objects.items()}
            err=max(abs(a-b) for uid,vertices in actual.items() for p,q in zip(vertices,raw[uid]) for a,b in zip(p,probe.oracle.point(expected[ownership[uid]],q)))
            maximum_error=max(maximum_error,err); assert err<probe.EPS
            sided=[]
            for w in witnesses:
                point=author(owners[w['connection']].matrix_world.translation)
                for side in w['sides']:
                    obj=objects[side['part']]
                    # Actual mesh planes avoid assuming a cuboid Euler inverse convention.
                    values=[]
                    for polygon in obj.data.polygons:
                        ids=list(polygon.vertices); a,b,c=[Vector(actual[side['part']][i]) for i in ids[:3]]
                        normal=(b-a).cross(c-a).normalized(); values.append(-normal.dot(Vector(point)-a))
                    sided.append({'connection':w['connection'],'owner':side['owner'],'minimum_reserve':min(values)})
            row={'clip':clip_name,'seconds':seconds,'minimum_model_y':min(v[1] for vs in actual.values() for v in vs),
                'feet':{name:{'minimum_y':min(p[1] for p in actual[uid]),'centre':[sum(p[i] for p in actual[uid])/len(actual[uid]) for i in range(3)]} for name,uid in feet.items()},
                'joint_sides':sided}
            if full: row['actual_XYZ']=actual
            return row
        rest=sample(None,0,True)
        dense={name:[sample(name,i*.005) for i in range(round(clips[name]['duration']/.005)+1)] for name in ('walk','hurt')}
        named={}; captures=[]
        for label,clip,t in [('rest',None,0),('walk-lift','walk',.25),('walk-other-lift','walk',.75),('hurt-peak','hurt',.1),('death-end','death',1)]:
            named[label]=sample(clip,t,True)
            scene.camera.location=camera_control['camera_location']; scene.camera.rotation_euler=camera_control['camera_rotation']; scene.camera.data.ortho_scale=camera_control['ortho_scale']
            scene.render.resolution_x=scene.render.resolution_y=768; scene.view_layers[0].material_override=None
            path=folder/f'{variant}-{label}.png'; scene.render.filepath=str(path); bpy.ops.render.render(write_still=True)
            captures.append({'variant':variant,'pose':label,'path':str(path),'sha256':sha(path),'camera':camera_control})
        resets=[]
        for name,clip in clips.items():
            scene.frame_set(round(clip['start_frame']+clip['duration']*probe.FPS+1)); bpy.context.view_layer.update()
            err=max(abs(a-b) for uid,obj in objects.items() for v,p in zip(obj.data.vertices,raw[uid]) for a,b in zip(author(obj.matrix_world@v.co),p)); assert err<probe.EPS
            resets.append({'clip':name,'maximum_XYZ_error':err})
        def actions():
            records={}
            for name,obj in owners.items():
                bag=action_get_channelbag_for_slot(obj.animation_data.action,obj.animation_data.action_slot)
                records[name]={'parent':obj.parent.name if obj.parent else None,'location':list(obj.location),'mode':obj.rotation_mode,
                    'curves':[{'axis':c.array_index,'keys':[[*k.co,k.interpolation] for k in c.keyframe_points]} for c in bag.fcurves]}
            return records
        before_actions=actions(); pose=sample('walk',.25,True); path=folder/(variant+'-rig.blend')
        bpy.ops.wm.save_as_mainfile(filepath=str(path),check_existing=False); bpy.ops.wm.open_mainfile(filepath=str(path)); scene=bpy.context.scene
        objects={uid:bpy.data.objects['part_'+uid] for uid in objects}; owners={name:bpy.data.objects['owner_'+name] for name in skeleton}
        assert actions()==before_actions and sample('walk',.25,True)==pose
        assert local=={uid:[list(v.co) for v in obj.data.vertices] for uid,obj in objects.items()}
        summary={name:{'samples':len(rows),'minimum_model_y':min(r['minimum_model_y'] for r in rows),
            'minimum_foot_y':min(f['minimum_y'] for r in rows for f in r['feet'].values()),
            'joint_side_reserve_minimum':min(j['minimum_reserve'] for r in rows for j in r['joint_sides']),
            'floor_at_samples':all(f['minimum_y']>=-probe.EPS for r in rows for f in r['feet'].values())} for name,rows in dense.items()}
        report={'variant':variant,'source_scene_sha256':saved['sha256'],'saved_rig_path':str(path),'saved_rig_sha256':sha(path),
            'actual_saved_reopened_actions':before_actions,'clips':clips,'named':named,'dense':dense,'resets':resets,'captures':captures,
            'actual_XYZ_source_max_error':maximum_error,'summary':summary,'mesh_vertices_unchanged':True,
            'limits':'Finite native FK/keyframes, not full collisions, moving seams, entity world foot-lock, controller blends, game codec/client/FPS or form approval'}
        save(folder/(variant+'-report.json'),report); all_reports.append(report); print('ACTUAL_FIT_RIG_DONE',variant,json.dumps(summary),flush=True)
    for row in binding['inputs']+binding['runtime_guard']: assert sha(row['path'])==row['sha256']
    comparison={}
    for clip in ('walk','hurt'):
        rows=[]
        for before,after in zip(all_reports[0]['dense'][clip],all_reports[1]['dense'][clip]):
            assert before['seconds']==after['seconds']
            rows.append({'seconds':after['seconds'],'feet':{name:{'old_y':before['feet'][name]['minimum_y'],'new_y':f['minimum_y'],
                'centre_delta':[a-b for a,b in zip(f['centre'],before['feet'][name]['centre'])]} for name,f in after['feet'].items()}})
        comparison[clip]=rows
    save(folder/'comparison.json',{'script_sha256':sha(__file__),'fixture':fixture,'summary':{r['variant']:r['summary'] for r in all_reports},
        'actual_foot_differences':comparison,'source_clips_exact':all_reports[0]['clips']==all_reports[1]['clips'],
        'runtime_files_unchanged':len(binding['runtime_guard']),'quality_game_motion_approval':False})
    print('CUBOID_FIT_MOTION_COMPARISON_DONE',flush=True)


if __name__=='__main__': main()
