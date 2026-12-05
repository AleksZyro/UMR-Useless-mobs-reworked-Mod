"""Original anatomy-grid paint on six existing parts; retain all other pixels."""
import base64
import copy
from collections import Counter
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import unittest

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT/'Modelle/Exports/umr-studio/corrupted-silverfish/mc-surface-v05-20261013'
BASE = OUT.parent/'mc-fit-hurt-v04-20261013'
SOURCE = BASE/'model/silverfish-fit-hurt.bbmodel'
spec = importlib.util.spec_from_file_location('surface_profile_api', ROOT/'tools/skill_lab/silverfish_mc_profile_v02/build.py')
profile = importlib.util.module_from_spec(spec)
spec.loader.exec_module(profile)
load, sha, save = profile.load, profile.sha, profile.save

# Original hand-placed tone grids in shared anatomy coordinates, not copied
# image patches or borders repeated independently on each UV face.
ARMOR = {
    'segment_1': [
        '33444445544444333', '34455555554443333', '34555444445544323',
        '44543333444554323', '45433322334554333', '44332233333444343',
        '43323344333343443', '33334455443334433', '32334444333344323',
        '23333332233333222', '22233222223322222'],
    'segment_2': [
        '33334444455443333', '34444555555444333', '44555444434554433',
        '45543333333455433', '45433223333445323', '44332334433444323',
        '43334455333344333', '33445544323334433', '33444433332333433',
        '23333322223333322', '22222333222223222'],
}
FLANK = {
    'segment_1': ['001122332210', '0123ABBC3210', '122ABCBA3321', '23ABDCB23321',
                  '233BCB123321', '122332223321', '112233222211', '001122211100'],
    'segment_2': ['012233221100', '1233322BA210', '233322BCD321', '223332BCB321',
                  '122333AB3210', '112233233211', '011222222110', '001112211100'],
}
OWNERS = {'segment_1', 'segment_2'}
TARGET_NAMES = {f'{owner}_{part}' for owner in OWNERS for part in ('whole_chitin', 'shell_left', 'shell_right')}


def sample_grid(grid, u, v):
    row = min(len(grid)-1, max(0, int(v*len(grid))))
    col = min(len(grid[0])-1, max(0, int(u*len(grid[0]))))
    return grid[row][col]


def paint(cube, point):
    owner = cube['rig_bone']
    unit = profile.UNITS[owner]
    x, y, z = profile.rotate([a-b for a, b in zip(point, unit['centre'])], [-unit['pitch'], 0, 0])
    if cube['material_role'] == 'armor':
        value = int(sample_grid(ARMOR[owner], (x+4.25)/8.5, (z+2.6)/5.2))
        return profile.PALETTES['armor'][value], {2: 'armor_recess', 3: 'armor_plane',
            4: 'armor_light_patch', 5: 'armor_edge_light'}[value]
    if y < -1.2:
        # Quiet paired ventral fields on the actual narrower 7.6 x 3.6 core.
        if abs(x) < .4:
            value, category = 0, 'ventral_groove'
        elif abs(z) > 2.1:
            value, category = 0, 'ventral_joint'
        elif abs(x) > 2.8-.2*z or .1 < z < .6:
            value, category = 1, 'ventral_contour'
        else:
            value, category = 2, 'ventral_plate'
        return profile.PALETTES['chitin'][value], category
    u, v = (z+unit['core'][2]/2)/unit['core'][2], (1.8-y)/3.6
    # Explicit opposite-side offset, shared by every face of this anatomy unit.
    if x < 0:
        u = 1-u
    value = sample_grid(FLANK[owner], u, v)
    if value in 'ABCD':
        return profile.PALETTES['corruption']['ABCD'.index(value)+1], 'corruption_'+value
    return profile.PALETTES['chitin'][int(value)], 'chitin_'+value


def construct(source):
    assert all(len(rows) == 11 and all(len(row) == 17 for row in rows) for rows in ARMOR.values())
    assert all(len(rows) == 8 and all(len(row) == 12 for row in rows) for rows in FLANK.values())
    selected = [c for c in source['elements'] if c['name'] in TARGET_NAMES]
    assert len(selected) == 6 and {c['rig_bone'] for c in selected} == OWNERS
    # Existing fully-read API isolates/repaints selected islands, retains all
    # other padded blocks, then deduplicates only identical compatible blocks.
    previous = profile.paint
    profile.paint = paint
    try:
        result, atlas, faces, packing = profile.surface(source, source, selected)
    finally:
        profile.paint = previous
    return result, atlas, faces, packing


def validate(source, result, atlas, faces):
    restored = copy.deepcopy(result)
    restored['resolution'], restored['textures'] = source['resolution'], source['textures']
    for old, new in zip(source['elements'], restored['elements']):
        for face in old['faces']:
            new['faces'][face]['uv'] = old['faces'][face]['uv']
    assert restored == source
    assert len(result['elements']) == 69 and len(faces) == 414
    old_atlas, _ = profile.atlas_api.source_image(source)
    old_parts = {c['uuid']: c for c in source['elements']}
    count = 0
    categories = {owner: Counter() for owner in OWNERS}
    for row in faces:
        cube = result['elements'][row['cube_index']]
        uv = cube['faces'][row['face']]['uv']
        if not row['new_surface']:
            old_uv = old_parts[cube['uuid']]['faces'][row['face']]['uv']
            before = old_atlas.crop((old_uv[0]-2, old_uv[1]-2, old_uv[2]+2, old_uv[3]+2))
            after = atlas.crop((uv[0]-2, uv[1]-2, uv[2]+2, uv[3]+2))
            assert before.size == after.size and before.tobytes() == after.tobytes()
            count += 1
        else:
            categories[cube['rig_bone']].update(row['category_texels'])
    assert count == 378
    for owner, counts in categories.items():
        for key in ('armor_recess', 'armor_plane', 'armor_light_patch', 'armor_edge_light',
                    'ventral_groove', 'ventral_joint', 'ventral_contour', 'ventral_plate', 'corruption_B', 'corruption_C'):
            assert counts[key] > 0, (owner, key)
    return {'protected_face_and_gutter_blocks': count, 'repainted_faces': 36,
            'assigned_categories_not_visibility': {n: dict(c) for n, c in categories.items()}}


class SurfaceTests(unittest.TestCase):
    def test_deterministic_and_immutable(self):
        source = load(SOURCE); before = copy.deepcopy(source)
        a = construct(source); b = construct(source)
        self.assertEqual(a[0], b[0]); self.assertEqual(a[1].tobytes(), b[1].tobytes())
        self.assertEqual(before, source)

    def test_exact_geometry_rig_and_protected_pixels(self):
        source = load(SOURCE); result, atlas, faces, _ = construct(source)
        validate(source, result, atlas, faces)
        self.assertEqual(atlas.size, (256, 128))

    def test_painter_has_no_face_or_uuid_dependency(self):
        source = load(SOURCE)
        for owner in OWNERS:
            cube = next(c for c in source['elements'] if c['name'] == owner+'_shell_left')
            other = copy.deepcopy(cube); other.update(uuid='independent', name='different_name', faces={})
            for x in (-3, 0, 3):
                self.assertEqual(paint(cube, [x, 7, 0]), paint(other, [x, 7, 0]))


def main():
    for row in load(OUT/'evidence/read-binding.json')['inputs']:
        assert sha(row['path']) == row['sha256']
    runtime = load(BASE/'evidence/input-binding.json')['runtime_guard']
    for row in runtime:
        assert sha(row['path']) == row['sha256']
    tests = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(SurfaceTests))
    assert tests.wasSuccessful()
    source = load(SOURCE); result, atlas, faces, packing = construct(source)
    checks = validate(source, result, atlas, faces)
    if '--dry-run' in sys.argv:
        print('SURFACE_V05_DRY_PASS', checks)
        return
    assert not (OUT/'model/silverfish-surface.bbmodel').exists()
    inspected = subprocess.run([sys.executable, 'plugins/umr-studio/scripts/umr_studio.py', 'inspect', '--json'],
        cwd=ROOT, check=True, capture_output=True, text=True)
    save(OUT/'evidence/project-inspection.json', json.loads(inspected.stdout))
    save(OUT/'model/silverfish-surface.bbmodel', result)
    image_path = OUT/'texture/silverfish-surface.png'; image_path.parent.mkdir(exist_ok=True)
    with image_path.open('xb') as stream:
        stream.write(profile.atlas_api.png(atlas))
    save(OUT/'evidence/surface.json', {'script_sha256': sha(__file__), 'source_sha256': sha(SOURCE),
        'model_sha256': sha(OUT/'model/silverfish-surface.bbmodel'), 'atlas_sha256': sha(image_path),
        'tests': tests.testsRun, 'faces': faces, 'packing': packing, 'checks': checks,
        'geometry_bones_clips_exact': True, 'source_own_palette': profile.PALETTES,
        'original_anatomy_grids': {'armor': ARMOR, 'flank': FLANK}, 'runtime_guard': runtime,
        'source_form_approved': False, 'surface_approved': False,
        'scope': 'Original six-part surface test; assigned feature counts do not prove visible quality or seams'})
    print('SURFACE_V05_READY', json.dumps(checks))


if __name__ == '__main__':
    main()
