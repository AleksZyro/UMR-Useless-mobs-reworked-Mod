"""Artifact preservation, sampling and read-time provenance, never art approval."""
import copy
import importlib.util
from pathlib import Path
import sys
import unittest
from PIL import Image

sys.dont_write_bytecode = True
def module(name, filename):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(filename))
    result = importlib.util.module_from_spec(spec); spec.loader.exec_module(result)
    return result
b = module('surface_v05_builder', 'build.py')
renderer = module('surface_v05_renderer', 'render.py')


def main():
    tests = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(b.SurfaceTests))
    assert tests.wasSuccessful()
    surface = b.load(b.OUT/'evidence/surface.json')
    renders = b.load(b.OUT/'evidence/render-report.json')
    for row in b.load(b.OUT/'evidence/read-binding.json')['inputs']+surface['runtime_guard']:
        renderer.check_bound(row)
    assert b.sha(b.__file__) == surface['script_sha256']
    assert b.sha(renderer.__file__) == renders['script_sha256']
    assert b.sha(b.SOURCE) == surface['source_sha256']
    assert b.sha(b.OUT/'model/silverfish-surface.bbmodel') == surface['model_sha256']
    assert b.sha(b.OUT/'texture/silverfish-surface.png') == surface['atlas_sha256'] == renders['atlas_sha256']
    assert b.sha(renders['native_path']) == renders['native_sha256']
    document = b.load(b.OUT/'model/silverfish-surface.bbmodel')
    expected, atlas, faces, _ = b.construct(b.load(b.SOURCE))
    assert expected == document
    assert b.profile.atlas_api.source_image(document)[0].tobytes() == atlas.tobytes()
    b.validate(b.load(b.SOURCE), document, atlas, faces)
    for cube in document['elements']:
        for record in cube['faces'].values():
            a, c, d, e = record['uv']
            assert atlas.crop((a-2, c-2, d+2, e+2)).getchannel('A').getextrema() == (255, 255)
    oracle = b.load(b.OUT/'evidence/editor-oracle.json')
    assert oracle['source_sha256'] == surface['model_sha256']
    assert renders['actual_editor_XYZ_exact_to_v03'] and renders['native_geometry_and_actions_preserved']
    assert renders['save_reload_geometry_UV_actions_exact'] and renders['native_uv_max_error_to_editor'] == 0
    assert len(renders['exact_pose_checks']) == 7 and len(renders['captures']) == 9
    for row in renders['captures']:
        assert b.sha(row['path']) == row['sha256'] and b.sha(row['baseline_path']) == row['baseline_sha256']
        with Image.open(row['path']) as img:
            img.load(); assert img.size == (row['size'], row['size'])
    density = [value for row in faces if row['new_surface'] for value in row['texels_per_model_unit']]
    b.save(b.OUT/'evidence/verification.json', {'script_sha256': b.sha(__file__), 'passed': True, 'tests': tests.testsRun,
        'native_report_sha256': b.sha(b.OUT/'evidence/render-report.json'), 'captures_checked': 9,
        'source_and_embedded_atlas_exactly_reproduced': True, 'physical_density_min_max': [min(density), max(density)],
        'all_414_face_gutters_opaque': True, 'protected_face_and_gutter_blocks': 378,
        'new_paint_faces': 36, 'atlas_size': list(atlas.size), 'runtime_files_unchanged': len(surface['runtime_guard']),
        'same_geometry_bones_and_clips': True, 'form_texture_client_performance_approved': False})
    print('SURFACE_V05_VERIFIED', tests.testsRun, 'views=9 protected=378 runtime='+str(len(surface['runtime_guard'])))


if __name__ == '__main__': main()
