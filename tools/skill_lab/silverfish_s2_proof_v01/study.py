"""Fixed native S2 whole-context study; --prepare runs pure source maths only."""
import argparse
import difflib
import json
from collections import Counter
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[3]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / 'tools/skill_lab/silverfish_s1_context_v01'))
import context_v3 as ctx
prior = ctx.prior
import s2_geometry as geom
TARGET = ROOT / 'Modelle/Exports/umr-studio/corrupted-silverfish/s2-proof-v01-20261013'
E, OUTPUT = TARGET / 'e', TARGET / 'm'
BASE = ctx.TARGET / 'm3'
VIEWS = ctx.VIEWS

def save(path, value):
    path = Path(path).absolute()
    assert path.resolve() == path and path.is_relative_to(TARGET) and len(str(path)) < 260
    with path.open('x', encoding='utf8') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)

def guards(binding):
    for record in binding['existing'] + prior.load(E / 'pre-authorship.json')['instructions']:
        data = prior.read(record['path'])
        assert len(data) == record['bytes'] and prior.sha(record['path']) == record['sha256'], record['path']
    return ctx.guards(prior.load(ctx.E / 'binding-v3.json'))

def prepare():
    assert E.exists() and not OUTPUT.exists()
    whole = prior.load(BASE / 'report.json')
    pre = prior.load(E / 'pre-authorship.json')
    assert pre['skill_revision'] == '0.16 review candidate; experimental/uninstalled'
    paths = [E / 'pre-authorship.json', E / 'inspect.json', BASE / 'report.json', BASE / 'whole-context.blend',
             ctx.E / 'binding-v3.json', ctx.E / 'plan-v3.json', Path(ctx.__file__),
             Path(__file__).parent / 's2_geometry.py',
             ROOT / 'Modelle/Exports/corrupted_silverfish_v2/concept/corrupted_silverfish_concept_v2.png',
             ROOT / 'Modelle/Exports/corrupted_silverfish_v5/tripo_input/right.png']
    paths += [Path(row['path']) for row in whole['captures']]
    binding = {'existing': [{'path': str(p), 'bytes': len(prior.read(p)), 'sha256': prior.sha(p)} for p in paths],
               'state_sha256': ctx.STATE_SHA, 'skill': pre['skill_revision'],
               'scope': 'Reuse exact proven V03/native scene, old raw chain and runtime guards; selected instructions bound before S2 source authorship, no broad new source copies'}
    before = guards(binding)
    document = prior.load(prior.V26 / 'model/source-v02/silverfish-study.bbmodel')
    records = {part['uuid']: part for part in document['elements']}
    selected = [records[uuid] for uuid in geom.REPLACE]
    assert len(selected) == 4 and all(p['rig_bone'] == geom.OWNER['name'] and p['material_role'] != 'crystal' for p in selected)
    crystals = [p for p in document['elements'] if p['material_role'] == 'crystal']
    assert len(crystals) == 29 and len([p for p in crystals if p['rig_bone'] == 'segment_2']) == 3
    save(E / 'source.json', geom.source())
    save(E / 'math.json', geom.maths(whole['actual_mesh_readbacks']))
    save(E / 'binding.json', binding)
    with (E / 'context-v3-to-s2-study.patch').open('x', encoding='utf8', newline='') as stream:
        stream.write(''.join(difflib.unified_diff(prior.read(ctx.__file__).decode().splitlines(True),
            prior.read(__file__).decode().splitlines(True), fromfile=str(Path(ctx.__file__).relative_to(ROOT)),
            tofile=str(Path(__file__).relative_to(ROOT)))))
    command = ['C:/Program Files/Blender Foundation/Blender 5.2/blender.exe', '--background', '--factory-startup',
               '--threads', '2', '--python-exit-code', '10', '--python', str(Path(__file__).absolute()),
               '--', '--root-state-read-sha256', ctx.STATE_SHA, '--root-go-file', str(E / 'root-go.json')]
    save(E / 'plan.json', {'status': 'PREPARED_ROOT_GO_REQUIRED_NATIVE_UNRUN', 'command': command,
         'helper_sha256': prior.sha(__file__), 'geometry_sha256': prior.sha(Path(__file__).parent / 's2_geometry.py'),
         'binding_sha256': prior.sha(E / 'binding.json'), 'patch_sha256': prior.sha(E / 'context-v3-to-s2-study.patch'),
         'before_source_only_guard': before, 'owner': geom.OWNER, 'replace_only_uuids': list(geom.REPLACE),
         'expected': {'baseline_meshes': 68, 'baseline_quads': 410, 'baseline_octagonal_caps': 2, 'baseline_triangles': 832,
                      'new_meshes': 65, 'new_quads': 392, 'new_octagonal_caps': 2, 'new_hexagonal_caps': 2, 'new_triangles': 804,
                      'all_crystal_records_active': 29, 's2_crystals_unchanged': 3, 'PNG': 14, 'native_scene': 1},
         'go_keys': ['scope=one_fixed_s2_native_whole_context', 'helper_sha256', 'geometry_sha256', 'binding_sha256', 'plan_sha256'],
         'output': str(OUTPUT), 'scope': 'Fixed neutral whole comparison, source/native S2 and static point reserves only. No UV/skin/rig-motion/GLB/game format/runtime/quality or cold generalisation pass',
         'processes': {'Blender': 1, 'threads': 2, 'Node_JVM_Java_Gradle_MC': 0, 'parameter_sweep': False, 'retry': 0}})
    print('S2_SOURCE_ONLY_PREPARED: native producer UNRUN, output absent')

def mesh_state(obj, local=False):
    obj.data.calc_loop_triangles()
    return {'xyz': [list(v.co) if local else prior.blender_to_author(obj.matrix_world @ v.co) for v in obj.data.vertices],
            'faces': [list(p.vertices) for p in obj.data.polygons], 'triangles': [list(t.vertices) for t in obj.data.loop_triangles]}

def studio(scene, material):
    import bpy
    bsdf, bg = material.node_tree.nodes['Principled BSDF'], scene.world.node_tree.nodes['Background']
    keys = prior.load(prior.TARGET / 'm/report.json')['studio']['eevee']
    return [scene.render.engine, scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage,
            scene.view_settings.view_transform, scene.view_settings.look, scene.view_settings.exposure, scene.view_settings.gamma,
            scene.render.film_transparent, [getattr(scene.eevee, k) for k in keys],
            [list(bg.inputs['Color'].default_value), bg.inputs['Strength'].default_value],
            [list(bsdf.inputs[s].default_value) if s in ('Base Color','Emission Color') else bsdf.inputs[s].default_value
             for s in ('Base Color','Roughness','Metallic','Alpha','Specular IOR Level','Emission Color','Emission Strength')],
            [[o.name,list(o.location),list(o.rotation_euler),o.data.energy,o.data.size,o.data.shape,list(o.data.color)]
             for o in bpy.data.objects if o.type == 'LIGHT']]

def main(options):
    binding, plan, go = prior.load(E/'binding.json'), prior.load(E/'plan.json'), prior.load(options.root_go_file)
    assert Path(options.root_go_file).resolve().is_relative_to(E.resolve())
    assert go['scope'] == 'one_fixed_s2_native_whole_context' and options.root_state_read_sha256 == ctx.STATE_SHA
    for key, path in [('helper_sha256',__file__),('geometry_sha256',Path(__file__).parent/'s2_geometry.py'),
                      ('binding_sha256',E/'binding.json')]:
        assert go[key] == plan[key] == prior.sha(path)
    assert go['plan_sha256'] == prior.sha(E/'plan.json')
    before = guards(binding)
    assert not OUTPUT.exists()
    import bpy
    from mathutils import Vector
    from bpy_extras.object_utils import world_to_camera_view
    assert bpy.app.version_string == '5.2.1 LTS' and bpy.app.build_hash.decode() == '9e2066aef7ef'
    bpy.ops.wm.open_mainfile(filepath=str(BASE/'whole-context.blend'))
    bpy.context.view_layer.update()
    whole = prior.load(BASE/'report.json')
    objects = [bpy.data.objects[name] for name in whole['actual_mesh_readbacks']]
    ctx.ensure_equal('native_mesh_identity', sorted(o.name for o in bpy.data.objects if o.type == 'MESH'), sorted(o.name for o in objects))
    original_active = [o for o in objects if not o.hide_render]
    assert len(original_active) == 68
    local_before = {o.name:mesh_state(o,True) for o in objects}
    for obj in objects:
        obj.hide_viewport = False
    bpy.context.view_layer.update()
    baseline = {o.name:mesh_state(o) for o in objects}
    ctx.ensure_equal('activated_exact_existing_m3_world', baseline, whole['actual_mesh_readbacks'])
    ctx.ensure_equal('activation_unchanged_local_mesh', {o.name:mesh_state(o,True) for o in objects}, local_before)
    scene, s1 = bpy.context.scene, bpy.data.objects['s1_closed_profile_proof']
    material = s1.data.materials[0]
    ctx.ensure_equal('same_loaded_studio', studio(scene,material), whole['studio_unchanged'])
    fixed_studio = studio(scene,material)
    control = [bpy.data.objects['context_'+uuid] for uuid in geom.REPLACE]
    document = prior.load(prior.V26/'model/source-v02/silverfish-study.bbmodel')
    crystals = [bpy.data.objects['context_'+p['uuid']] for p in document['elements'] if p['material_role']=='crystal']
    assert len(crystals) == 29
    crystal_names = [o.name for o in crystals]
    source = prior.load(E/'source.json')
    ctx.ensure_equal('fixed_source_parameters', source, geom.source())
    pivot = Vector(prior.author_to_blender(geom.OWNER['origin']))
    mesh = bpy.data.meshes.new('s2_closed_profile_proof')
    mesh.from_pydata([Vector(prior.author_to_blender(v))-pivot for v in source['vertices_author_xyz']],[],source['faces'],shade_flat=True)
    assert not mesh.validate()
    mesh.update()
    mesh.materials.append(material)
    new = bpy.data.objects.new(mesh.name,mesh)
    scene.collection.objects.link(new)
    new.location, new.hide_render = pivot, True
    for key,value in geom.OWNER.items():
        new['owner_'+key] = value
    new['scope'] = 'Static rigid owner metadata only; not bones/skinning/game codec'
    bpy.context.view_layer.update()
    native = mesh_state(new)
    ctx.ensure_equal('actual_native_polygons',native['faces'],source['faces'])
    assert len(native['xyz']) == 12 and len(native['triangles']) == 20 and not mesh.uv_layers
    residual = max(prior.length(prior.sub(a,b)) for a,b in zip(native['xyz'],source['vertices_author_xyz']))
    assert residual < 2e-6
    source_audit = geom.audit(source['vertices_author_xyz'],source['faces'],geom.OWNER['origin'])
    normals = [prior.blender_to_author(p.normal) for p in mesh.polygons]
    assert min(prior.dot(n,item['normal_author']) for n,item in zip(normals,source_audit['faces'])) > 0.99999
    edges, oriented = Counter(),Counter()
    for triangle in native['triangles']:
        for a,b in zip(triangle,triangle[1:]+triangle[:1]):
            edges[tuple(sorted((a,b)))] += 1
            oriented[(a,b)] += 1
    assert all(count==2 and oriented[(a,b)]==oriented[(b,a)]==1 for (a,b),count in edges.items())
    joints = geom.static_joints(baseline,native)
    all_objects = objects+[new]
    world_baseline, local_baseline = {o.name:mesh_state(o) for o in all_objects},{o.name:mesh_state(o,True) for o in all_objects}
    cameras = {c['view']:c['fixed_camera'] for c in whole['captures'] if c['label']=='new_s1_whole_context'}
    assert set(cameras) == set(VIEWS)
    OUTPUT.mkdir(exist_ok=False)
    save(OUTPUT/'native-s2.json',{'native':native,'source_audit':source_audit,'source_residual_max':residual,
                               'actual_triangle_edges_closed_oriented':True,'static_joints':joints,'UV_skin_game_codec':'Absent/unproven'})
    captures, counts = [],{}
    for label,active in [('baseline_s1',original_active),('new_s2',[o for o in original_active if o not in control]+[new])]:
        for obj in all_objects:
            obj.hide_render,obj.hide_viewport = obj not in active,False
        assert all(not o.hide_render and not o.hide_viewport for o in crystals)
        polygons = [p for o in active for p in o.data.polygons]
        actual = {'active_meshes':len(active),'quads':sum(len(p.vertices)==4 for p in polygons),
                  'octagonal_caps':sum(len(p.vertices)==8 for p in polygons),'hexagonal_caps':sum(len(p.vertices)==6 for p in polygons),
                  'triangles':sum(len(o.data.loop_triangles) for o in active)}
        expected = {'active_meshes':68,'quads':410,'octagonal_caps':2,'hexagonal_caps':0,'triangles':832} if label=='baseline_s1' else {'active_meshes':65,'quads':392,'octagonal_caps':2,'hexagonal_caps':2,'triangles':804}
        ctx.ensure_equal('active_counts.'+label,actual,expected)
        counts[label] = actual
        for view in VIEWS:
            camera = cameras[view]
            scene.camera.location,scene.camera.rotation_euler,scene.camera.data.ortho_scale = camera['camera_location'],camera['camera_rotation'],camera['ortho_scale']
            bpy.context.view_layer.update()
            ctx.ensure_equal('studio.'+label+'.'+view,studio(scene,material),fixed_studio)
            ctx.ensure_equal('local.'+label+'.'+view,{o.name:mesh_state(o,True) for o in all_objects},local_baseline)
            ctx.ensure_equal('world.'+label+'.'+view,{o.name:mesh_state(o) for o in all_objects},world_baseline)
            points = [world_to_camera_view(scene,scene.camera,o.matrix_world@v.co) for o in active for v in o.data.vertices]
            assert all(.015<=p.x<=.985 and .015<=p.y<=.985 and p.z>0 for p in points)
            path = OUTPUT/(label+'-'+view+'.png')
            assert len(str(path))<260 and not path.exists()
            scene.render.filepath = str(path)
            bpy.ops.render.render(write_still=True)
            image = bpy.data.images.load(str(path),check_existing=False)
            assert list(image.size)==[768,768] and image.channels==4
            bpy.data.images.remove(image)
            captures.append({'label':label,'view':view,'path':str(path),'sha256':prior.sha(path),'fixed_camera':camera})
    for obj in all_objects:
        obj.hide_viewport = obj.hide_render
    visibility = {o.name:[o.hide_render,o.hide_viewport] for o in all_objects}
    path = OUTPUT/'whole-context.blend'
    assert not path.exists()
    bpy.ops.wm.save_as_mainfile(filepath=str(path),check_existing=False)
    saved_sha = prior.sha(path)
    bpy.ops.wm.open_mainfile(filepath=str(path))
    bpy.context.view_layer.update()
    reloaded = [bpy.data.objects[name] for name in world_baseline]
    ctx.ensure_equal('saved_visibility',{o.name:[o.hide_render,o.hide_viewport] for o in reloaded},visibility)
    ctx.ensure_equal('saved_local',{o.name:mesh_state(o,True) for o in reloaded},local_baseline)
    for obj in reloaded:
        obj.hide_viewport = False
    bpy.context.view_layer.update()
    ctx.ensure_equal('saved_activated_world',{o.name:mesh_state(o) for o in reloaded},world_baseline)
    assert prior.sha(path)==saved_sha
    assert all(not bpy.data.objects[name].hide_render for name in crystal_names)
    after = guards(binding)
    save(OUTPUT/'report.json',{'before':before,'after':after,'helper_sha256':prior.sha(__file__),'binding_sha256':prior.sha(E/'binding.json'),
         'plan_sha256':prior.sha(E/'plan.json'),'scene_sha256':saved_sha,'captures':captures,'observed_active_counts':counts,
         'actual_mesh_readbacks':world_baseline,'local_mesh_readbacks':local_baseline,'saved_visibility_readback':visibility,
         'actual_new_s2':native,'actual_static_joints':joints,'source_residual_max':residual,'studio_unchanged':fixed_studio,
         'replaced_only_four_s2_uuids':list(geom.REPLACE),'all_29_crystals_unchanged_active':True,'s2_crystals_unchanged':3,
         'scope':'Warm experimental0.16 native form study only; no UV/skin/motion/GLB/target/runtime/FPS/human quality or generalisation pass'})
    print('FIXED_S2_NATIVE_CONTEXT_DONE: actual images need separate review; runtime unchanged')

if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--prepare',action='store_true')
    parser.add_argument('--root-state-read-sha256')
    parser.add_argument('--root-go-file')
    options = parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:])
    prepare() if options.prepare else main(options)
