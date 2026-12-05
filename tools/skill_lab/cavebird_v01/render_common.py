"""Small source-quad Blender renderer, explicitly not Minecraft/Java parity."""
import hashlib
import json
from pathlib import Path


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def save_new(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf-8') as stream:
        json.dump(data, stream, ensure_ascii=False, indent=2)


def render(poses, materials, output, prefix, frame=640):
    import bpy
    from mathutils import Vector
    from bpy_extras.object_utils import world_to_camera_view
    output = Path(output)
    assert not output.exists(), 'Preserve previous producer outputs'
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    try:
        scene.render.engine = 'BLENDER_EEVEE_NEXT'
    except TypeError:
        scene.render.engine = 'BLENDER_EEVEE'
    scene.render.resolution_x = scene.render.resolution_y = frame
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = True
    scene.render.use_border = scene.render.use_crop_to_border = False
    scene.render.dither_intensity = 0
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGBA'
    scene.view_settings.view_transform, scene.view_settings.look = 'Standard', 'None'
    scene.view_settings.exposure, scene.view_settings.gamma = 0, 1
    scene.use_nodes = False
    mats = {}
    for mode, path in materials.items():
        mat = bpy.data.materials.new(mode)
        mat.use_nodes = True
        if path is None:
            bsdf = mat.node_tree.nodes.get('Principled BSDF')
            bsdf.inputs['Base Color'].default_value = (.42, .42, .42, 1)
            bsdf.inputs['Roughness'].default_value = 1
        else:
            image = bpy.data.images.load(str(path), check_existing=False)
            image.colorspace_settings.name = 'sRGB'
            nodes, links = mat.node_tree.nodes, mat.node_tree.links
            nodes.clear()
            tex, emit, transparent = nodes.new('ShaderNodeTexImage'), nodes.new('ShaderNodeEmission'), nodes.new('ShaderNodeBsdfTransparent')
            tex.image, tex.interpolation = image, 'Closest'
            mix, end = nodes.new('ShaderNodeMixShader'), nodes.new('ShaderNodeOutputMaterial')
            links.new(tex.outputs['Color'], emit.inputs['Color'])
            links.new(tex.outputs['Alpha'], mix.inputs[0])
            links.new(transparent.outputs[0], mix.inputs[1])
            links.new(emit.outputs[0], mix.inputs[2])
            links.new(mix.outputs[0], end.inputs['Surface'])
        mats[mode] = mat
    rest = poses['rest']
    objects = []
    max_xyz_error = max_uv_error = 0
    for part in rest:
        rows = [v for quad in part['quads'] for v in quad['vertices']]
        mesh = bpy.data.meshes.new(part['name'])
        mesh.from_pydata([r[0] for r in rows], [], [tuple(range(i, i+4)) for i in range(0,len(rows),4)])
        mesh.update()
        uv = mesh.uv_layers.new(name='ExactSourceTopOriginUV')
        for poly in mesh.polygons:
            for loop in poly.loop_indices:
                i = mesh.loops[loop].vertex_index
                uv.data[loop].uv = (rows[i][1][0], 1-rows[i][1][1])
                max_uv_error = max(max_uv_error,abs(uv.data[loop].uv.x-rows[i][1][0]),abs(uv.data[loop].uv.y-(1-rows[i][1][1])))
        for i, vert in enumerate(mesh.vertices):
            max_xyz_error = max(max_xyz_error,*(abs(vert.co[a]-rows[i][0][a]) for a in range(3)))
        obj = bpy.data.objects.new(part['name'],mesh)
        scene.collection.objects.link(obj)
        mesh.materials.append(next(iter(mats.values())))
        objects.append(obj)
    assert max_xyz_error < 2e-6 and max_uv_error < 2e-7
    all_points = [Vector(row[0]) for parts in poses.values() for part in parts for quad in part['quads'] for row in quad['vertices']]
    lo, hi = (Vector([fn(p[i] for p in all_points) for i in range(3)]) for fn in [min,max])
    centre, diagonal = (lo+hi)/2,(hi-lo).length
    camdata = bpy.data.cameras.new('fixed diagnostic cameras')
    camdata.type, camdata.ortho_scale = 'ORTHO',diagonal*1.08
    camera = bpy.data.objects.new(camdata.name,camdata)
    scene.collection.objects.link(camera)
    scene.camera = camera
    directions = {'front':(0,-1,0),'left':(-1,0,0),'right':(1,0,0),'rear':(0,1,0),'top':(0,0,1),'underside':(0,0,-1),'perspective':(1,-1,.65)}
    fixed = {}
    for view, direction in directions.items():
        camera.location = centre+Vector(direction).normalized()*diagonal*3
        camera.rotation_euler = (centre-camera.location).to_track_quat('-Z','Y').to_euler()
        bpy.context.view_layer.update()
        projected = [world_to_camera_view(scene,camera,p) for p in all_points]
        assert all(.02 <= p.x <= .98 and .02 <= p.y <= .98 and p.z>0 for p in projected), 'Clipped view'
        fixed[view] = {'location':list(camera.location),'rotation':list(camera.rotation_euler),'ortho_scale':camdata.ortho_scale}
    world = bpy.data.worlds.new('controlled grey clay illumination')
    world.use_nodes = True
    world.node_tree.nodes['Background'].inputs['Strength'].default_value = .5
    lights = []
    for name, direction, energy in [('key',(-1,-1,1.4),60),('fill',(1,-.3,.8),35),('rim',(.2,1,1),45)]:
        data = bpy.data.lights.new(name,'AREA')
        data.energy, data.size = energy*diagonal*diagonal,diagonal
        obj = bpy.data.objects.new(name,data)
        scene.collection.objects.link(obj)
        obj.location = centre+Vector(direction)*diagonal*1.8
        obj.rotation_euler = (centre-obj.location).to_track_quat('-Z','Y').to_euler()
        lights.append(obj)
    output.mkdir(parents=True,exist_ok=False)
    captures = []
    for pose, parts in poses.items():
        assert [p['name'] for p in parts] == [p['name'] for p in rest]
        for part,obj in zip(parts,objects):
            rows = [v for quad in part['quads'] for v in quad['vertices']]
            for i,row in enumerate(rows):
                obj.data.vertices[i].co = row[0]
            obj.data.update()
        for mode, mat in mats.items():
            # Seven view set for rest; diagnostic pose extremes use profile and oblique.
            views = fixed if pose=='rest' else {v:fixed[v] for v in ['right','perspective']}
            scene.world = world if mode=='clay' else None
            for light in lights:
                light.hide_render = mode != 'clay'
            for obj in objects:
                obj.data.materials[0] = mat
            for view, values in views.items():
                camera.location, camera.rotation_euler = values['location'],values['rotation']
                path = output/f'{prefix}-{pose}-{mode}-{view}.png'
                scene.render.filepath = str(path)
                bpy.ops.render.render(write_still=True)
                captures.append({'path':str(path),'sha256':sha(path),'pose':pose,'material':mode,'view':view,'camera':values,'frame':[frame,frame]})
    return {'captures':captures,'blender_version':bpy.app.version_string,'source_xyz_mesh_readback_max_error':max_xyz_error,'source_uv_mesh_readback_max_error':max_uv_error,'cameras':fixed,'bounds':[list(lo),list(hi)],'limits':['Source quad render, no Java/JOML/Minecraft parity','Nearest unlit emission/alpha mix is not actual RenderType','No client, full motion, FPS or editor UI verification']}
