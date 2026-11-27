"""Read the saved five-mesh proof before/after activation; no render or file save."""
import hashlib
import json
from pathlib import Path
import bpy

ROOT = Path(__file__).resolve().parents[3]
BLEND = ROOT / 'Modelle/Exports/umr-studio/corrupted-silverfish/body-proof-v01-20261013/m/s1.blend'
assert hashlib.sha256(BLEND.read_bytes()).hexdigest() == '216efeac459f6d9624cadc6d08319d63696d12717673b6368e6d5d1d6bfbee6e'
assert bpy.app.version_string == '5.2.1 LTS' and bpy.app.build_hash.decode() == '9e2066aef7ef'
bpy.ops.wm.open_mainfile(filepath=str(BLEND))
bpy.context.view_layer.update()
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
assert len(meshes) == 5

def readback():
    return {o.name: {'hide_viewport': o.hide_viewport, 'hide_render': o.hide_render,
                    'location': list(o.location), 'matrix_world': [list(row) for row in o.matrix_world],
                    'world_xyz': [list(o.matrix_world @ v.co) for v in o.data.vertices]}
            for o in meshes}

before = readback()
for obj in meshes:
    obj.hide_viewport = obj.hide_render = False
bpy.context.view_layer.update()
after = readback()
changes = {name: {'before': before[name], 'after': after[name]} for name in before
           if before[name]['world_xyz'] != after[name]['world_xyz']}
print('ACTUAL_ACTIVATION_READBACK_JSON=' + json.dumps({'mesh_count': len(meshes), 'changed_world_geometry': changes,
      'unchanged_world_geometry_names': [name for name in before if name not in changes],
      'blend_sha256_after': hashlib.sha256(BLEND.read_bytes()).hexdigest(),
      'rendered': False, 'saved': False, 'new_files': False}))
