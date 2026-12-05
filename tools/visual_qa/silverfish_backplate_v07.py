"""Scoped V07 plate repair, original atlas/rig/clips preserved. Run with Blender -b -P."""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess

import bpy
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / 'Modelle/Exports/umr-studio/corrupted-silverfish/mc-animation-v06-20261013'
OUT = BASE.parent / 'mc-backplate-v07-20261013'
SOURCE = BASE / 'model/silverfish-animated.bbmodel'


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf8') as stream:
        json.dump(value, stream, indent=2, ensure_ascii=False)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    assert sha(SOURCE) == '67d4c24a8edb36c5311e288b73b43e4d52c37523a8d318a86d23954914dadf2e'
    OUT.mkdir(exist_ok=False)
    doc = json.loads(SOURCE.read_text(encoding='utf8'))
    result = copy.deepcopy(doc)
    changes = []
    for part in result['elements']:
        if part['name'] in ('segment_1_shell_left', 'segment_1_shell_right'):
            part['to'][2] += 1.1
        elif part['name'] in ('segment_2_shell_left', 'segment_2_shell_right'):
            part['from'][2] -= .4
        else:
            continue
        original = next(p for p in doc['elements'] if p['uuid'] == part['uuid'])
        changes.append({'name':part['name'], 'uuid':part['uuid'],
                        'before':{'from':original['from'], 'to':original['to']},
                        'after':{'from':part['from'], 'to':part['to']}})
        assert {k:v for k,v in part.items() if k not in ('from','to')} == {k:v for k,v in original.items() if k not in ('from','to')}
    assert len(changes) == 4
    assert {k:v for k,v in doc.items() if k != 'elements'} == {k:v for k,v in result.items() if k != 'elements'}
    model = OUT / 'model/silverfish-backplate.bbmodel'
    save(model, result)
    (OUT/'rig').mkdir()
    (OUT/'rig/silverfish.animation.json').write_bytes((BASE/'rig/silverfish.animation.json').read_bytes())
    subprocess.run(['C:/Program Files/nodejs/node.exe', str(ROOT/'tools/visual_qa/blockbench_geckolib_export.mjs'),
                    str(model), str(OUT/'model/silverfish_v07.geo.json'),
                    'C:/Users/Andrin/AppData/Local/Programs/Blockbench/resources/app.asar',
                    'C:/Users/Andrin/AppData/Roaming/Blockbench/plugins/geckolib.js'], check=True)

    spec = importlib.util.spec_from_file_location('oracle', BASE.parent/'icefire-v01-20261011/evidence/geckolib-parity-v01.py')
    oracle = importlib.util.module_from_spec(spec); spec.loader.exec_module(oracle)
    oracle.self_test()
    bpy.ops.wm.open_mainfile(filepath=str(BASE/'native/silverfish-animated.blend'))
    scene = bpy.context.scene
    scene.frame_set(0); bpy.context.view_layer.update()
    scene.render.resolution_x = scene.render.resolution_y = 768
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    objects = {p['uuid']:bpy.data.objects['part_'+p['uuid']] for p in doc['elements']}
    assert len(objects) == 69 and sum(len(o.data.polygons) for o in objects.values()) == 414
    # Saved scene is author units: (x, y, z) -> Blender (x, -z, y).
    def author(p): return Vector((p.x, p.z, -p.y))
    def native(p): return Vector((p.x, -p.z, p.y))
    unchanged = {uid: [list(v.co) for v in obj.data.vertices] for uid,obj in objects.items()}
    camera = scene.camera
    target = Vector((0, 0, 6))
    views = {'top':(0,0,46), 'front':(0,45,6), 'rear':(0,-45,6),
             'left':(-45,0,6), 'right':(45,0,6), 'underside':(0,0,-40), 'perspective':(29,34,29)}
    captures = []
    clay = bpy.data.materials.new('V07 neutral gap diagnostic')
    clay.diffuse_color = (.4,.42,.43,1)
    render_dir = OUT/'preview'; render_dir.mkdir()
    def render(label):
        for view,location in views.items():
            camera.location = location
            camera.rotation_euler = (target-camera.location).to_track_quat('-Z','Y').to_euler()
            camera.data.type = 'ORTHO'; camera.data.ortho_scale = 32
            for mode in (('color','clay') if view == 'top' else ('color',)):
                scene.view_layers[0].material_override = clay if mode == 'clay' else None
                dest = render_dir/f'{label}-{view}-{mode}.png'
                scene.render.filepath = str(dest); bpy.ops.render.render(write_still=True)
                captures.append({'path':str(dest), 'sha256':sha(dest), 'state':label, 'view':view, 'mode':mode})
    render('before')
    changed = {row['uuid'] for row in changes}
    for row in changes:
        obj = objects[row['uuid']]
        source = next(p for p in doc['elements'] if p['uuid'] == row['uuid'])
        rotation = Matrix(oracle.pivot_matrix(source['origin'],source.get('rotation',[0,0,0])))
        inverse = rotation.inverted()
        old_min,old_max = row['before']['from'][2],row['before']['to'][2]
        new_min,new_max = row['after']['from'][2],row['after']['to'][2]
        for vertex in obj.data.vertices:
            p = inverse @ author(obj.matrix_world @ vertex.co)
            assert min(abs(p.z-old_min),abs(p.z-old_max)) < 1e-4, (row['name'],list(p))
            p.z = new_min if abs(p.z-old_min) < abs(p.z-old_max) else new_max
            vertex.co = obj.matrix_world.inverted() @ native(rotation @ p)
        obj.data.update()
    assert all([list(v.co) for v in objects[uid].data.vertices] == vertices for uid,vertices in unchanged.items() if uid not in changed)
    render('after')
    scene.view_layers[0].material_override = None
    (OUT/'native').mkdir()
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'native/silverfish-backplate.blend'),check_existing=False)
    save(OUT/'evidence/repair.json', {'source_sha256':sha(SOURCE), 'model_sha256':sha(model),
        'geometry_sha256':sha(OUT/'model/silverfish_v07.geo.json'), 'changes':changes,
        'preserved':{'cubes':69, 'quads':414, 'bones':23, 'all_crystals':True, 'texture':True, 'uv':True, 'animations':True},
        'physical_uv_note':'Only four plate depths changed; their existing painted face proportions stretch along the extension.',
        'scope':'Source/native diagnostic, installed official geometry export. Not Blockbench UI import or runtime proof.',
        'captures':captures})
    print('SILVERFISH_V07_REPAIR_COMPLETE',flush=True)


if __name__ == '__main__': main()
