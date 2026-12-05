"""Render controller-produced XYZUV with fixed cameras; not a Minecraft view."""
import hashlib
import importlib.util
import json
from pathlib import Path
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT/'docs/research/iceandfire-corpus-20261011/controller-state-audit-20261013'
spec = importlib.util.spec_from_file_location('prior_render', ROOT/'tools/skill_lab/renderer_channel_v01/render.py')
helpers = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helpers)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    dest = DATA/'renders'
    dest.mkdir(exist_ok=True)
    assert not any(dest.iterdir()), 'Never overwrite existing visual evidence'
    reports = []
    selections = {
        'fixture': [('hold_interrupt_reset', 22), ('hold_interrupt_reset', 50), ('hold_interrupt_reset', 70)],
        'silverfish': [('locomotion', 0), ('locomotion', 18), ('locomotion', 65),
                      ('combat', 18), ('combat', 47), ('combat', 72), ('combat', 85), ('combat', 100)],
    }
    for kind, choices in selections.items():
        source = DATA/f'{kind}-actual.json'
        data = json.loads(source.read_bytes())
        poses = [(name, tick, next(s for s in data['runs'][name]['samples'] if s['tick'] == tick)) for name, tick in choices]
        points = [helpers.world(v) for _, _, s in poses for v in s['render']['vertices_xyz_uv']]
        lo = [min(p[i] for p in points) for i in range(3)]
        hi = [max(p[i] for p in points) for i in range(3)]
        centre = [(a+b)/2 for a, b in zip(lo, hi)]
        size = max(b-a for a, b in zip(lo, hi))
        for name, tick, sample in poses:
            bpy.ops.wm.read_factory_settings(use_empty=True)
            scene = bpy.context.scene
            scene.render.engine = 'BLENDER_EEVEE'
            scene.render.resolution_x = scene.render.resolution_y = 512
            scene.render.resolution_percentage = 100
            scene.view_settings.view_transform = 'Standard'
            scene.world = bpy.data.worlds.new('Neutral')
            scene.world.use_nodes = True
            scene.world.node_tree.nodes['Background'].inputs[0].default_value = (.075, .085, .10, 1)
            texture = ROOT/'src/main/mobs/endermite/resources/assets/usless_mobs/textures/entity/silverfish_v06.png'
            image = bpy.data.images.load(str(texture)) if kind == 'silverfish' else None
            mats = [helpers.emission('Original owned atlas', image=image)] if image else [helpers.emission('Parent', (.8,.34,.08,1)), helpers.emission('Child', (.05,.65,.75,1))]
            raw = sample['render']['vertices_xyz_uv']
            vertices = [helpers.world(v) for v in raw]
            mesh = bpy.data.meshes.new('Actual controller and renderer output')
            mesh.from_pydata(vertices, [], [tuple(range(i, i+4)) for i in range(0, len(raw), 4)])
            mesh.update()
            obj = bpy.data.objects.new('Unmodified captured quad vertices', mesh)
            scene.collection.objects.link(obj)
            for material in mats:
                mesh.materials.append(material)
            uv = mesh.uv_layers.new(name='Actual captured UV')
            for face in mesh.polygons:
                if image is None:
                    face.material_index = int(face.index >= 6)
                for loop_index in face.loop_indices:
                    row = raw[mesh.loops[loop_index].vertex_index]
                    uv.data[loop_index].uv = (row[3], 1-row[4])
            max_error = max(abs(mesh.vertices[i].co[a]-vertices[i][a]) for i in range(len(raw)) for a in range(3))
            assert max_error < 1e-5
            camera = bpy.data.objects.new('Fixed camera', bpy.data.cameras.new('Fixed camera'))
            scene.collection.objects.link(camera)
            scene.camera = camera
            camera.data.type = 'ORTHO'
            camera.data.ortho_scale = size*1.65
            camera.location = Vector(centre)+Vector((1.5,2,1.25))*size
            helpers.aim(camera, centre)
            path = dest/f'{kind}-{name}-{tick}.png'
            scene.render.filepath = str(path)
            bpy.ops.render.render(write_still=True)
            reports.append({'path': str(path.relative_to(ROOT)), 'sha256': sha(path), 'source_sha256': sha(source),
                            'sequence': name, 'tick': tick, 'mesh_readback_error': max_error,
                            'camera_location': list(camera.location), 'ortho_scale': camera.data.ortho_scale,
                            'texture_sha256': sha(texture) if image else None,
                            'scope': 'actual core-controller/renderer output; emission material, fixed model space, no live world'})
    with (DATA/'render-report.json').open('x', encoding='utf8') as handle:
        json.dump(reports, handle, indent=2)
    print('CONTROLLER_POSE_IMAGES', len(reports))


if __name__ == '__main__':
    main()
