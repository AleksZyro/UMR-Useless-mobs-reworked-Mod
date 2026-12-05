"""Source-only finalisation: AST/math/old-input checks and immutable Root plan.

No Blender/Node/JVM/Minecraft call. Does not emit a native mesh or render.
"""
import ast
from datetime import datetime, timezone
import difflib
import hashlib
import json
from pathlib import Path

from geometry import OWNER, PARAMETERS, fixtures
from render_export import E, OUTPUT, ROOT, TARGET, V26, guard, load, read, sha


def save(path, value):
    path = Path(path).absolute()
    assert path.resolve() == path and path.is_relative_to(TARGET) and len(str(path)) < 260
    with path.open('x', encoding='utf8') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)


def main():
    freeze = load(E / 'freeze.json')
    state_hash = freeze['state']['whole']['sha256']
    checked = guard(freeze, state_hash)
    assert not OUTPUT.exists()
    reports = fixtures()
    paths = [Path(__file__).parent / name for name in
             ('preauthor.py', 'geometry.py', 'render_export.py', 'finish_prepare.py')]
    diffs, bindings = [], []
    for path in paths:
        data = read(path)
        ast.parse(data, filename=str(path))
        bindings.append({'path': str(path), 'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()})
        diffs.extend(difflib.unified_diff([], data.decode('utf8').splitlines(keepends=True),
                     fromfile='/dev/null', tofile=str(path.relative_to(ROOT)), n=3))
    with (E / 'new-sources.patch').open('x', encoding='utf8', newline='') as stream:
        stream.write(''.join(diffs))
    save(E / 'parameters.json', {'fixed_parameters': PARAMETERS, 'actual_inherited_owner': OWNER,
          'owner_source': freeze['actual_owner'], 'parent_source': freeze['actual_parent'],
          'no_parameter_sweep': True, 'no_new_model_source_export_yet': True})
    save(E / 'pure-source-preflight.json', {'at': datetime.now(timezone.utc).isoformat(),
          'actual_pure_math_tests': reports, 'four_final_sources_AST_parse': True,
          'old_inputs_after_authorship': checked, 'native_producer': 'UNRUN',
          'Blender_Node_JVM_Java_Gradle_MC_started': False,
          'scope': 'AST + mathematical topology and input preservation only; no form/export/rig/quality pass'})
    command = ['C:/Program Files/Blender Foundation/Blender 5.2/blender.exe', '--background', '--factory-startup',
               '--threads', '2', '--python-exit-code', '10', '--python', str(Path(__file__).parent / 'render_export.py'),
               '--', '--root-state-read-sha256', state_hash, '--root-go-file', str(E / 'root-go.json')]
    prior = load(V26 / 'model/n4/render-report.json')
    save(E / 'plan.json', {
        'schema': 'umr.single-closed-s1.source-before-execution.v1',
        'status': 'PREPARED_NOT_EXECUTED_ROOT_SEPARATE_GO_REQUIRED',
        'at': datetime.now(timezone.utc).isoformat(), 'workdir': str(ROOT), 'command': command,
        'freeze_sha256': sha(E / 'freeze.json'), 'producer_sha256': sha(Path(__file__).parent / 'render_export.py'),
        'geometry_sha256': sha(Path(__file__).parent / 'geometry.py'), 'source_bindings': bindings,
        'patch_sha256': sha(E / 'new-sources.patch'), 'fixed_parameters_sha256': sha(E / 'parameters.json'),
        'source_math_expected': {'new_closed_owner_solids': 1, 'vertices': 16, 'edges': 24,
                                'polygon_faces': 10, 'quads': 8, 'octagonal_caps': 2,
                                'triangle_equivalents': 28, 'backend_actual_triangles': 'UNRUN'},
        'old_control': {'source': str(V26 / 'model/source-v02/silverfish-study.bbmodel'),
                        'sha256': prior['source_sha256']['v26'], 'whole_closed_cuboids': 4,
                        'quads': 24, 'triangle_equivalents': 48,
                        'uuids': freeze['s1_control_direct_owned_uuids'],
                        'scope': 'S1 only; not complete creature; original whole Source/UV/rig/clips/spikes untouched'},
        'actual_owner': freeze['actual_owner'], 'actual_parent': freeze['actual_parent'],
        'static_pivot_math': reports['positive_candidate_math']['static_owner_pivot_reserve'],
        'backend': {'desired': ['Native Blender mesh saved/reloaded', 'Installed Blender glTF2 exporter binary GLB'],
                    'installed_prior': {'version': prior['blender_version'], 'build': prior['blender_build_hash']},
                    'flags': {'export_format': 'GLB', 'use_selection': True, 'export_yup': True,
                              'export_normals': True, 'export_texcoords': False,
                              'export_animations': False, 'export_extras': True},
                    'actual_test_on_this_artifact': 'UNRUN',
                    'triangulation': 'Actual mesh.loop_triangles and actual GLB index buffer must agree as oriented triangles; no guessed fan/diagonal',
                    'flat_normal_vertex_seams': 'GLB vertex rows can duplicate source vertices; record both separately',
                    'new_native_blend_visible_meshes': 1, 'new_native_blend_hidden_old_controls': 4,
                    'new_glb_selected_meshes': 1,
                    'no_BB_UI_import_or_bbmodel_codec': True,
                    'GeckoLib_cube_and_CSMESH1_runtime_compatibility': 'UNPROVEN_NOT_PROMOTED'},
        'native_go_required_keys': {'scope': 'one_fixed_s1_native_glb_proof',
                 'producer_sha256': 'must equal exact final producer', 'geometry_sha256': 'must equal exact final geometry',
                 'freeze_sha256': 'must equal exact preauthor freeze', 'plan_sha256': 'must equal this plan'},
        'cameras': [{key: c[key] for key in ('view', 'camera_location', 'camera_rotation', 'ortho_scale')}
                    for c in prior['captures'] if c['source'] == 'v26-source-v02'],
        'same_studio': prior['actual_common_studio'],
        'output': {'directory': str(OUTPUT), 'new_blend': 's1.blend', 'new_glb': 's1.glb',
                   'PNG': 14, 'same_seven_n4_cameras_each': True, 'frame': [768, 768],
                   'separate_model_reframing_or_source_fit': False, 'PNG_postprocessing': False,
                   'max_planned_path_characters': max(len(str(OUTPUT / ('old_s1_four_volumes-' + v + '.png')))
                       for v in ('front', 'left', 'right', 'rear', 'top', 'underside', 'perspective')),
                   'directory_currently_absent': True},
        'execution': {'Blender': 1, 'threads': 2, 'Node': 0, 'JVM_Java_Gradle_MC': 0,
                      'background_factory_startup': True, 'retries': 0, 'parameter_sweeps': 0,
                      'no_global_preference_save_or_installs': True, 'subtree_cleanup_pass_claim': False},
        'limits': {'reference_depth': 'Hypothesis, not calibrated', 'UV_texture': 'Absent/UNPROVEN',
                   'rig': 'Static one-owner pivot only; parent/child/moving joints and attachment reserves UNPROVEN',
                   'skill_quality_generalisation': 'UNPROVEN', 'form': 'Pending actual rendered image review',
                   'spikes': 'All retained exactly in untouched whole V26; intentionally absent from isolated S1 volume diagnosis',
                   'client_fps_human_release': 'UNPROVEN/pending/blocked'},
    })
    print('SOURCE_ONLY_PREPARE_PASS: 16 vertices/8 quads/2 caps; no Blender/GLB/render producer executed')


if __name__ == '__main__':
    main()
