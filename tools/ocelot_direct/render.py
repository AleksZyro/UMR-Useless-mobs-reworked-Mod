"""Render saved geometry and its actual pixel atlas in a matched comparison."""

import hashlib
import json
from pathlib import Path
import sys

import bpy
import numpy as np
from mathutils import Vector

output = Path(sys.argv[sys.argv.index("--")+1])
clay = "--clay" in sys.argv
prefix = "clay-" if clay else ""
data = json.loads((output/"render-data.json").read_text(encoding="utf-8"))
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x = scene.render.resolution_y = 760
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "None"
scene.world.use_nodes = True
scene.world.node_tree.nodes["Background"].inputs[0].default_value = (.15,.18,.2,1)
scene.world.node_tree.nodes["Background"].inputs[1].default_value = .65
objects = {}
for name,entry in data.items():
    rows = np.asarray(entry["rows"],dtype=np.float32)
    positions = np.c_[rows[:,0],-rows[:,2],rows[:,1]]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(positions.tolist(),[],entry["faces"])
    mesh.update()
    uv = mesh.uv_layers.new(name="TextureUV")
    for loop in mesh.loops:
        uv.data[loop.index].uv = rows[loop.vertex_index,3],1-rows[loop.vertex_index,4]
    obj = bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj)
    mat = bpy.data.materials.new(name+"-fur")
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Roughness"].default_value = 1
    shader.inputs["Specular IOR Level"].default_value = 0
    texture = mat.node_tree.nodes.new("ShaderNodeTexImage")
    texture.name = "PixelAtlas"
    texture.image = bpy.data.images.load(entry["atlas"],check_existing=False)
    texture.image.pack()
    texture.interpolation = "Closest"
    if clay:
        shader.inputs["Base Color"].default_value = (.46, .46, .46, 1)
    else:
        mat.node_tree.links.new(texture.outputs["Color"],shader.inputs["Base Color"])
    mesh.materials.append(mat)
    objects[name] = obj
for name,location,energy,size in (("key",(25,35,50),26000,30),("fill",(-35,15,30),13000,30),("rear",(0,-35,30),12000,25)):
    lamp = bpy.data.lights.new(name,"AREA")
    lamp.energy, lamp.shape, lamp.size = energy,"DISK",size
    obj = bpy.data.objects.new(name,lamp)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    obj.rotation_euler = (Vector((0,0,8))-obj.location).to_track_quat("-Z","Y").to_euler()
camera = bpy.data.objects.new("Camera",bpy.data.cameras.new("Camera"))
bpy.context.collection.objects.link(camera)
camera.data.type = "ORTHO"
camera.data.clip_end = 1000
scene.camera = camera
views = [
    ("head-front",(0,10.3,12.7),(0,1,.13),6.5),
    ("head-oblique",(0,10.3,12.7),(1,1,.45),6.8),
    ("head-profile",(0,10.3,12.7),(1,0,.1),6.8),
    ("whole-oblique",(0,-4,7),(1,1,.55),39),
]
if clay:
    views = [
        ("whole-oblique", (0,-4,7), (1,1,.55), 39),
        ("whole-profile", (0,-6,8), (1,0,.08), 48),
        ("whole-left", (0,-6,8), (-1,0,.08), 48),
        ("whole-front", (0,-3,8), (0,1,.05), 24),
        ("whole-rear", (0,-3,8), (0,-1,.05), 24),
        ("whole-top", (0,-4,8), (0,.001,1), 42),
        ("whole-underside", (0,-4,8), (0,.001,-1), 42),
        ("head-front", (0,10.3,12.7), (0,1,.13), 6.5),
    ]
if "--head-study" in sys.argv:
    views = [
        ("head-front", (0,10.3,12.9), (0,1,.08), 7.5),
        ("head-oblique", (0,10.3,12.9), (1,1,.35), 7.8),
        ("head-profile", (0,10.3,12.9), (1,0,.08), 7.8),
        ("head-rear", (0,8.2,12.9), (0,-1,.08), 7.8),
        ("head-top", (0,8.6,12.9), (0,.001,1), 7.8),
        ("whole-oblique", (0,-4,7), (1,1,.55), 39),
    ]
captures = []
for name,target,direction,scale in views:
    direction = Vector(direction).normalized()
    camera.location = Vector(target)+direction*80
    camera.rotation_euler = (-direction).to_track_quat("-Z","Y").to_euler()
    camera.data.ortho_scale = scale
    for variant in data:
        for key,obj in objects.items():obj.hide_render = key!=variant
        scene.render.filepath = str(output/(prefix+variant+"-"+name+".png"))
        bpy.ops.render.render(write_still=True)
        capture_path = Path(scene.render.filepath)
        captures.append({"view":name,"variant":variant,"camera":list(camera.location),"ortho_scale":scale,
                         "path":str(capture_path),"sha256":hashlib.sha256(capture_path.read_bytes()).hexdigest(),
                         "render_data_sha256":hashlib.sha256((output/"render-data.json").read_bytes()).hexdigest(),
                         "source_path":data[variant].get("source_path")})
scene_path = output/(prefix+"ocelot-comparison.blend")
bpy.ops.wm.save_as_mainfile(filepath=str(scene_path))
bpy.ops.wm.open_mainfile(filepath=str(scene_path))
for name,entry in data.items():
    obj = bpy.data.objects[name]
    expected = np.asarray(entry["rows"],dtype=np.float32)
    positions = np.asarray([tuple(vertex.co) for vertex in obj.data.vertices],dtype=np.float32)
    assert np.array_equal(positions,np.c_[expected[:,0],-expected[:,2],expected[:,1]])
    actual_uv = np.asarray([tuple(loop.uv) for loop in obj.data.uv_layers["TextureUV"].data])
    expected_uv = np.asarray([
        (expected[loop.vertex_index,3],1-expected[loop.vertex_index,4])
        for loop in obj.data.loops
    ])
    assert np.allclose(actual_uv, expected_uv, atol=1e-7, rtol=0)
    image = obj.data.materials[0].node_tree.nodes["PixelAtlas"].image
    assert hashlib.sha256(image.packed_file.data).hexdigest() == hashlib.sha256(Path(entry["atlas"]).read_bytes()).hexdigest()
(output/(prefix+"render-checks.json")).write_text(json.dumps({"captures":captures,"saved_positions_uvs_and_atlases_verified":True,"clay":clay,"scope":"Static local preview of the saved source. Editor import and game integration are pending."},indent=2)+"\n",encoding="utf-8")
