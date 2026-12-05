"""Read-only artifact checks plus a new, non-overwriting verification record."""
import importlib.util
from pathlib import Path
import sys
import unittest

sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location('hurt_repair', Path(__file__).with_name('repair_hurt.py'))
r = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r)


def main():
    from PIL import Image, ImageChops
    tests = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(r.RepairTests))
    assert tests.wasSuccessful()
    binding = r.check_inputs()
    current = r.load(r.OUT/'evidence/input-binding.json')
    for row in current['sources']+current['runtime_guard']:
        assert r.sha(row['path']) == row['sha256']
    report = r.load(r.OUT/'motion-v2/report.json')
    for row in report['actual_loaded_modules']:
        assert r.sha(row['path']) == row['sha256']
    assert r.sha(r.OUT/'model/silverfish-fit-hurt.bbmodel') == report['source_sha256']
    assert r.sha(report['native_path']) == report['native_sha256']
    assert r.sha(Path(__file__).with_name('verify_hurt_native.py')) == report['script_sha256']
    doc = r.load(r.OUT/'model/silverfish-fit-hurt.bbmodel')
    assert doc == r.repair(r.load(r.SOURCE))[0]
    assert report['surface_save_reload_exact'] and report['actions_save_reload_exact']
    assert report['actual_source_XYZ_max_error'] < r.probe.EPS
    assert report['unchanged_walk_foot_max_error'] == 0
    assert report['summary']['hurt']['samples'] == 401 and report['summary']['walk']['samples'] == 201
    assert report['summary']['hurt']['max_sole_y_range'] < r.probe.EPS
    for s in report['summary'].values():
        assert min(s['minimum_model_y'], s['minimum_foot_y'], s['minimum_joint_side_reserve']) > 0
    assert report['previous_hurt']['minimum_foot_y'] < -.4
    assert report['death_end']['minimum_model_y'] < -8  # Retained failure, not a full rig pass.
    assert all(row['maximum_XYZ_error'] < r.probe.EPS for row in report['resets'])
    for row in report['captures']:
        assert r.sha(row['path']) == row['sha256']
        with Image.open(row['path']) as image:
            image.load()
            assert image.size == (768, 768)
    with Image.open(report['captures'][0]['path']) as first, Image.open(report['captures'][-1]['path']) as last:
        delta = ImageChops.difference(first.convert('RGBA'), last.convert('RGBA'))
        endpoint_raster_exact = all(channel.getbbox() is None for channel in delta.split())
    r.save(r.OUT/'evidence/verification.json', {'script_sha256': r.sha(__file__), 'tests': tests.testsRun,
        'native_report_sha256': r.sha(r.OUT/'motion-v2/report.json'), 'passed': True,
        'pngs_decoded_and_hashed': len(report['captures']), 'rig_save_reload_verified': True,
        'neutral_endpoint_raster_exact': endpoint_raster_exact, 'runtime_files_unchanged': len(binding['runtime_guard']),
        'hurt_summary': report['summary']['hurt'], 'death_failure_retained': report['death_end']['minimum_model_y'],
        'full_rig_or_visual_approval': False})
    print('HURT_ARTIFACTS_PASS', tests.testsRun, 'runtime', len(binding['runtime_guard']), 'endpoint_raster_exact', endpoint_raster_exact)


if __name__ == '__main__':
    main()
