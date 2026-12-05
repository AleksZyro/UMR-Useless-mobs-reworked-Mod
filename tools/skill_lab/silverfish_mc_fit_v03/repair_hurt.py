"""Isolated Hurt repair for mc-fit-v03; no geometry, surface or runtime edits."""
import copy
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import subprocess
import sys
import unittest
import uuid

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT/'Modelle/Exports/umr-studio/corrupted-silverfish/mc-fit-v03-20261013'
OUT = BASE.parent/'mc-fit-hurt-v04-20261013'
SOURCE = BASE/'model/silverfish-fit.bbmodel'
spec = importlib.util.spec_from_file_location('fit_motion_helpers', Path(__file__).with_name('motion.py'))
motion = importlib.util.module_from_spec(spec)
spec.loader.exec_module(motion)
load, sha, probe = motion.load, motion.sha, motion.probe
SOURCE_SHA = 'be8482ff81926f9c0c53a0e05dc5fc91f2abef168c9e9ece477fe375930d461a'


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf8') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)


def solve_angles(hip, knee, root_z, previous_hip_z):
    """Existing rebind_hurt_v3 formula: knee height, not horizontal foot lock."""
    p = math.radians(root_z)
    h_y = math.sin(p)*hip[0]+math.cos(p)*hip[1]
    dx, dy = knee[0]-hip[0], knee[1]-hip[1]
    radius = math.hypot(dx, dy)
    ratio = (knee[1]-h_y)/radius
    if not -1 <= ratio <= 1:
        raise ValueError('Unreachable knee height; do not clamp')
    initial = math.atan2(dy, dx)
    principal = math.asin(ratio)
    options = [(v-initial+math.pi)%(2*math.pi)-math.pi for v in (principal, math.pi-principal)]
    old_alpha = math.radians(root_z+previous_hip_z)
    alpha = min(options, key=lambda a: abs(a-old_alpha))
    return math.degrees(alpha)-root_z, -math.degrees(alpha)


def repair(document):
    result = copy.deepcopy(document)
    skeleton, clips = motion.bones(document), probe.clip_source(document)
    old = clips['hurt']['tracks']
    root = skeleton['root']
    if root['origin'] != [0, 0, 0] or root['parent_name'] is not None:
        raise ValueError('Solver requires origin-centred root')
    if clips['hurt']['duration'] != .4 or any(abs(v)>1e-12 for _, a in old['root'] for v in a[:2]):
        raise ValueError('Expected 0.4 second pure-Z root roll')
    anim = next(a for a in result['animations'] if a['name'].endswith('.hurt'))
    named = {a['name']: a for a in anim['animators'].values()}
    rows = load(BASE/'evidence/construction.json')['hips']
    changed = []
    for row in rows:
        name, lower = row['owner'], row['owner'].replace('leg_', 'tibia_')
        hip, knee = skeleton[name]['origin'], skeleton[lower]['origin']
        if hip != row['hip'] or knee != row['knee'] or hip[2] != knee[2] or skeleton[lower]['parent_name'] != name:
            raise ValueError('Planar coupled hip/knee contract changed')
        ancestor = skeleton[name]['parent_name']
        while ancestor != 'root':
            if ancestor is None or any(abs(v)>1e-12 for _, a in old.get(ancestor, []) for v in a):
                raise ValueError('Moving intermediate ancestor unsupported')
            ancestor = skeleton[ancestor]['parent_name']
        if any(abs(v)>1e-12 for n in (name, lower) for _, a in old[n] for v in a[:2]):
            raise ValueError('Expected pure-Z joint rotations')
        for n in (name, lower):
            named[n]['keyframes'] = []
        for i in range(81):
            seconds = i*.005
            root_z = probe.oracle.sample(old['root'], seconds)[2]
            previous_z = probe.oracle.sample(old[name], seconds)[2]
            angles = solve_angles(hip, knee, root_z, previous_z)
            if i in (0, 80):
                assert sum(abs(a) for a in angles)<1e-10
                angles = (0., 0.)
            for n, angle in zip((name, lower), angles):
                key = copy.deepcopy(named[n]['keyframes'][0] if named[n]['keyframes'] else
                                    next(a for a in document['animations'] if a['name'].endswith('.hurt'))['animators'][skeleton[n]['uuid']]['keyframes'][0])
                key.update(time=seconds, data_points=[{'x': 0., 'y': 0., 'z': angle}],
                           uuid=str(uuid.uuid5(uuid.NAMESPACE_URL, f'umr/mc-fit-hurt-v04/{n}/{i}')))
                named[n]['keyframes'].append(key)
        changed.extend((name, lower))
    assert len(changed) == len(set(changed)) == 8
    return result, changed


class RepairTests(unittest.TestCase):
    def setUp(self):
        self.doc = load(SOURCE)

    def test_exact_scope_and_immutable_deterministic_source(self):
        before = copy.deepcopy(self.doc)
        result, changed = repair(self.doc)
        self.assertEqual(before, self.doc)
        self.assertEqual((result, changed), repair(self.doc))
        old = next(a for a in before['animations'] if a['name'].endswith('.hurt'))
        new = next(a for a in result['animations'] if a['name'].endswith('.hurt'))
        changed_actual = []
        for uid, track in new['animators'].items():
            if track != old['animators'][uid]:
                changed_actual.append(track['name'])
                self.assertEqual(len(track['keyframes']), 81)
                track['keyframes'] = copy.deepcopy(old['animators'][uid]['keyframes'])
        self.assertEqual(set(changed_actual), set(changed))
        self.assertEqual(result, before)

    def test_analytic_height_and_sole_at_keyframes(self):
        result, changed = repair(self.doc)
        bones, clips = motion.bones(result), probe.clip_source(result)
        for i in range(81):
            t = i*.005
            transforms = probe.source_matrices(bones, clips['hurt']['tracks'], t)
            for n in changed:
                if not n.startswith('tibia_'):
                    continue
                p = probe.oracle.point(transforms[n], bones[n]['origin'])
                self.assertAlmostEqual(p[1], bones[n]['origin'][1], places=10)
                up = list(bones[n]['origin']); up[1] += 1
                q = probe.oracle.point(transforms[n], up)
                self.assertAlmostEqual(q[1]-p[1], 1, places=10)

    def test_unreachable_height_rejected(self):
        with self.assertRaises(ValueError):
            solve_angles([100, 0, 0], [101, 0, 0], 90, 0)

    def test_non_origin_root_rejected(self):
        motion.bones(self.doc)['root']['origin'][0] = 1
        with self.assertRaises(ValueError):
            repair(self.doc)

    def test_moving_ancestor_rejected(self):
        bones = motion.bones(self.doc)
        parent = bones['leg_1_1']['parent_name']
        anim = next(a for a in self.doc['animations'] if a['name'].endswith('.hurt'))
        anim['animators'][bones[parent]['uuid']] = {'name': parent, 'type': 'bone', 'keyframes': [
            {'channel': 'rotation', 'time': 0, 'interpolation': 'linear', 'data_points': [{'x': 1, 'y': 0, 'z': 0}]}]}
        with self.assertRaises(ValueError):
            repair(self.doc)


def check_inputs():
    assert sha(SOURCE) == SOURCE_SHA
    binding = load(BASE/'evidence/input-binding.json')
    for row in binding['inputs']+binding['runtime_guard']:
        assert sha(row['path']) == row['sha256'], row['path']
    # The old failed native probe and every local module it used remain immutable.
    previous = load(BASE/'motion/input-binding.json')
    for row in previous['local_loaded_modules']:
        assert sha(row['path']) == row['sha256'], row['path']
    return binding


def main():
    tests = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(RepairTests))
    assert tests.wasSuccessful()
    binding = check_inputs()
    result, changed = repair(load(SOURCE))
    if '--dry-run' in sys.argv:
        print('HURT_REPAIR_DRY_PASS', tests.testsRun)
        return
    assert not OUT.exists()
    initialized = subprocess.run([sys.executable, 'plugins/umr-studio/scripts/umr_studio.py', 'init-candidate',
        '--mob', 'corrupted-silverfish', '--name', OUT.name, '--reference',
        'Modelle/Exports/corrupted_silverfish_v2/concept/corrupted_silverfish_concept_v2.png', '--generator', 'manual'],
        cwd=ROOT, capture_output=True, text=True, check=True)
    save(OUT/'evidence/init-result.json', json.loads(initialized.stdout))
    sources = [Path(__file__), SOURCE, Path(motion.__file__), Path(probe.__file__),
        ROOT/'tools/skill_lab/silverfish_rig_probe_v01/rebind_hurt_v3.py', BASE/'motion/fit-report.json',
        BASE/'evidence/construction.json', BASE/'evidence/render-report.json', BASE/'renders/fit.blend']
    skills = Path('C:/Users/Andrin/.codex/skills')
    sources += [skills/n/'SKILL.md' for n in ('tool-aware-workflow', 'tool-router', 'german-umlauts', 'icefire-creature-modeling')]
    sources += [skills/'icefire-creature-modeling/references/articulated-feature-clearance.md',
        Path('C:/Users/Andrin/.codex/plugins/cache/umr-local/umr-studio/0.1.0/skills/umr-rig-animation/SKILL.md')]
    save(OUT/'evidence/input-binding.json', {'sources': [{'path': str(p), 'sha256': sha(p)} for p in sources],
        'runtime_guard': binding['runtime_guard'], 'source_binding': sha(BASE/'evidence/input-binding.json'),
        'state_sha256': sha(ROOT/'docs/UMR_ACTIVE_PROJECT_STATE.md'), 'tests': tests.testsRun,
        'changed_tracks': changed, 'preserved': 'All elements, texture pixels, UVs, bone pivots, root roll, other Hurt tracks and four other clips',
        'scope': 'Frozen existing solver applied to new hip lengths; not a new skill-quality claim or client export'})
    save(OUT/'model/silverfish-fit-hurt.bbmodel', result)
    print('HURT_REPAIR_SOURCE_READY', len(changed))


if __name__ == '__main__':
    main()
