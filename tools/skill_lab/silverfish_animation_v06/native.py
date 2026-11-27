"""Save/reopen actual rigid animation, audit finite poses and render real frames."""
import importlib.util
import json
import math
from pathlib import Path
import sys

sys.dont_write_bytecode=True
spec=importlib.util.spec_from_file_location('animation_build',Path(__file__).with_name('build.py'))
build=importlib.util.module_from_spec(spec);spec.loader.exec_module(build)
OUT,BASE,ROOT=build.OUT,build.BASE,build.ROOT
load,sha,save,probe=build.load,build.sha,build.save,build.probe
author,native=build.motion.author,build.motion.native


def main():
    import bpy
    from mathutils import Vector
    from bpy_extras.anim_utils import action_get_channelbag_for_slot
    from bpy_extras.object_utils import world_to_camera_view
    binding=load(OUT/'evidence/input-binding.json')
    for row in binding['inputs']+binding['runtime_guard']:assert sha(row['path'])==row['sha256'],row['path']
    folder=OUT/'native';assert not folder.exists();folder.mkdir()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    fixture=probe.actual_fixture()
    bpy.ops.wm.open_mainfile(filepath=str(BASE/'motion-v2/fit-hurt-rig.blend'))
    scene=bpy.context.scene;scene.frame_set(0);bpy.context.view_layer.update()
    doc=load(build.MODEL);skeleton=build.motion.bones(doc);clips=build.parse(doc)
    objects={p['uuid']:bpy.data.objects['part_'+p['uuid']] for p in doc['elements']}
    owners={n:bpy.data.objects['owner_'+n] for n in skeleton}
    ownership={p['uuid']:p['rig_bone'] for p in doc['elements']}
    raw={uid:[author(o.matrix_world@v.co) for v in o.data.vertices] for uid,o in objects.items()}
    def surface():
        return {uid:{'vertices':[list(v.co) for v in o.data.vertices],'faces':[list(p.vertices) for p in o.data.polygons],
            'uv':[list(v.uv) for v in o.data.uv_layers.active.data], 'materials':[m.name for m in o.data.materials],
            'parent':o.parent.name,'local_matrix':[list(r) for r in o.matrix_basis]} for uid,o in objects.items()}
    unchanged=surface()
    assert len(objects)==69 and sum(len(o.data.polygons) for o in objects.values())==414
    bases={n:list(o.location) for n,o in owners.items()}
    for n,obj in owners.items():
        obj.animation_data_clear()
        for clip in clips.values():
            start,duration=clip['start_frame'],clip['duration']
            for channel,attr in [('rotation','rotation_euler'),('position','location')]:
                points=clip['tracks'].get(n,{}).get(channel,[[0,[0,0,0]],[duration,[0,0,0]]])
                def assign(v):
                    setattr(obj,attr,probe.native_euler(v) if channel=='rotation' else [a+b for a,b in zip(bases[n],native(v))])
                assign([0,0,0]);obj.keyframe_insert(data_path=attr,frame=start-1)
                for t,v in points:assign(v);obj.keyframe_insert(data_path=attr,frame=start+t*probe.FPS)
                assign([0,0,0]);obj.keyframe_insert(data_path=attr,frame=start+duration*probe.FPS+1)
        bag=action_get_channelbag_for_slot(obj.animation_data.action,obj.animation_data.action_slot)
        assert len(bag.fcurves)==6
        for c in bag.fcurves:
            for k in c.keyframe_points:k.interpolation='LINEAR'
        obj.animation_data.action.name='silverfish_v06_'+n
    scene.render.fps=probe.FPS
    scene.frame_start,scene.frame_end=0,round(clips['death']['start_frame']+1.2*probe.FPS)
    scene.timeline_markers.clear()
    for n,c in clips.items():scene.timeline_markers.new(n,frame=c['start_frame'])
    scene.use_preview_range=True;scene.frame_preview_start=clips['walk']['start_frame'];scene.frame_preview_end=round(clips['walk']['start_frame']+.8*probe.FPS)
    def actions():
        return {n:{'parent':o.parent.name if o.parent else None,'mode':o.rotation_mode,
            'curves':[{'path':c.data_path,'axis':c.array_index,'keys':[[*k.co,k.interpolation] for k in c.keyframe_points]}
                for c in action_get_channelbag_for_slot(o.animation_data.action,o.animation_data.action_slot).fcurves]} for n,o in owners.items()}
    def vertices(name,t):
        if name:probe.frame(scene,clips[name],t)
        else:scene.frame_set(0)
        bpy.context.view_layer.update()
        return {uid:[author(o.matrix_world@v.co) for v in o.data.vertices] for uid,o in objects.items()}
    rest=vertices(None,0)
    assert surface()==unchanged and rest==raw
    before_actions=actions();sample_pose=vertices('death',.65)
    native_path=folder/'silverfish-animated.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(native_path),check_existing=False)
    bpy.ops.wm.open_mainfile(filepath=str(native_path));scene=bpy.context.scene
    owners={n:bpy.data.objects['owner_'+n] for n in skeleton}
    objects={uid:bpy.data.objects['part_'+uid] for uid in objects}
    assert actions()==before_actions and surface()==unchanged and vertices('death',.65)==sample_pose
    feet={p['name']:p['uuid'] for p in doc['elements'] if p['name'].startswith('foot_')}
    sole={n:[i for i,p in enumerate(raw[uid]) if abs(p[1]-min(v[1] for v in raw[uid]))<1e-5] for n,uid in feet.items()}
    joints=load(BASE.parent/'mc-fit-v03-20261013/evidence/construction.json')['joint_witnesses']
    max_error=0.;summaries={};samples={};resets=[]
    for name,clip in clips.items():
        rows=[]
        for i in range(round(clip['duration']/.005)+1):
            t=i*.005;actual=vertices(name,t);expected=build.matrices(skeleton,clip['tracks'],t)
            err=max(abs(a-b) for uid,pts in actual.items() for p,q in zip(pts,raw[uid]) for a,b in zip(p,build.oracle.point(expected[ownership[uid]],q)))
            max_error=max(max_error,err);assert err<probe.EPS,(name,t,err)
            joint_reserve=[]
            for joint in joints:
                point=Vector(author(owners[joint['connection']].matrix_world.translation))
                for side in joint['sides']:
                    reserves=[]
                    for polygon in objects[side['part']].data.polygons:
                        a,b,c=[Vector(actual[side['part']][j]) for j in list(polygon.vertices)[:3]]
                        reserves.append(-(b-a).cross(c-a).normalized().dot(point-a))
                    joint_reserve.append(min(reserves))
            rows.append({'time':t,'minimum_y':min(p[1] for pts in actual.values() for p in pts),
                'joint_reserve':min(joint_reserve),
                'feet':{n:{'centre':[sum(p[k] for p in actual[uid])/len(actual[uid]) for k in range(3)],
                          'min_y':min(p[1] for p in actual[uid]),
                          'sole_range':max(actual[uid][j][1] for j in sole[n])-min(actual[uid][j][1] for j in sole[n])} for n,uid in feet.items()}})
        loop_error=None
        if clip['loop']=='loop':
            first,last=vertices(name,0),vertices(name,clip['duration'])
            loop_error=max(abs(a-b) for uid in first for p,q in zip(first[uid],last[uid]) for a,b in zip(p,q));assert loop_error<probe.EPS
        summaries[name]={'samples':len(rows),'minimum_model_y':min(r['minimum_y'] for r in rows),
            'minimum_foot_y':min(f['min_y'] for r in rows for f in r['feet'].values()),
            'max_sole_y_range':max(f['sole_range'] for r in rows for f in r['feet'].values()),
            'minimum_joint_reserve':min(r['joint_reserve'] for r in rows),'loop_XYZ_error':loop_error}
        samples[name]=rows
        scene.frame_set(round(clip['start_frame']+clip['duration']*probe.FPS+1));bpy.context.view_layer.update()
        reset=max(abs(a-b) for uid,o in objects.items() for v,p in zip(o.data.vertices,raw[uid]) for a,b in zip(author(o.matrix_world@v.co),p))
        assert reset<probe.EPS;resets.append({'clip':name,'max_error':reset})
    passed=all(s['minimum_model_y']>=-probe.EPS and s['minimum_joint_reserve']>0 for s in summaries.values())
    save(folder/'audit.json',{'summaries':summaries,'samples':samples,'resets':resets,'max_source_XYZ_error':max_error,
        'fixture':fixture,'surface_unchanged':True,'actual_save_reload_exact':True,'native_sha256':sha(native_path),
        'script_sha256':sha(__file__),'model_sha256':sha(build.MODEL),'finite_floor_joint_pass':passed,
        'limits':'Finite 5 ms samples. Joint-point reserves, not all surface collisions. No client/controller, world IK or FPS claim.'})
    print('ANIMATION_NATIVE_AUDIT',json.dumps(summaries),'PASS',passed,flush=True)
    assert passed,'Keep failed evidence; do not render a claimed passing preview'
    # Diagnostic floor is a separate object; model/UV/materials remain unchanged.
    floor_mat=bpy.data.materials.new('preview_floor');floor_mat.diffuse_color=(.13,.15,.19,1)
    bpy.ops.mesh.primitive_plane_add(size=160,location=(0,0,0));bpy.context.object.name='preview_floor';bpy.context.object.data.materials.append(floor_mat)
    camera=load(BASE/'motion-v2/report.json')['captures'][0]['camera']
    scene.camera.location=camera['camera_location'];scene.camera.rotation_euler=camera['camera_rotation'];scene.camera.data.ortho_scale=camera['ortho_scale']*1.12
    scene.render.resolution_x=scene.render.resolution_y=512;scene.render.resolution_percentage=100
    scene.view_layers[0].material_override=None
    frames=OUT/'preview/frames';frames.mkdir(parents=True)
    captures=[]
    for name,clip in clips.items():
        for i in range(round(clip['duration']*20)+1):
            t=i/20;vertices(name,t)
            points=[world_to_camera_view(scene,scene.camera,o.matrix_world@v.co) for o in objects.values() for v in o.data.vertices]
            assert all(.01<p.x<.99 and .01<p.y<.99 and p.z>0 for p in points),(name,t,'framing')
            path=frames/f'{name}-{i:03}.png';scene.render.filepath=str(path);bpy.ops.render.render(write_still=True)
            captures.append({'clip':name,'time':t,'path':str(path),'sha256':sha(path)})
    for row in binding['inputs']+binding['runtime_guard']:assert sha(row['path'])==row['sha256'],row['path']
    save(OUT/'evidence/render-report.json',{'captures':captures,'native_path':str(native_path),'native_sha256':sha(native_path),
        'blender':bpy.app.version_string,'runtime_guard_count':len(binding['runtime_guard']),
        'script_sha256':sha(__file__),'render_floor_only':True,'render_fps':20,'preview':'In place. No simulated moving Minecraft entity.'})
    print('ANIMATION_FRAMES_DONE',len(captures),flush=True)


if __name__=='__main__':main()
