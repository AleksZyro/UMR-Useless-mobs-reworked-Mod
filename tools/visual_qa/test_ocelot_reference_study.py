"""Narrow structural regressions, not an aesthetic acceptance test."""
import unittest
from ocelot_reference_study import build


class ReferenceStudyTests(unittest.TestCase):
    def setUp(self):
        self.model = build()
        self.parts = {e['name']: e for e in self.model['elements']}

    def test_cranium_tracks_shoulder_height(self):
        self.assertLessEqual(self.parts['cranium_core']['to'][1],
                             self.parts['ribcage_core']['to'][1] + .5)

    def test_rear_jaw_joins_skull_without_air_gap(self):
        self.assertGreaterEqual(self.parts['lower_jaw_core']['to'][1],
                                self.parts['cranium_core']['from'][1] + .1)

    def test_front_lower_leg_is_not_thinner_than_reference_target(self):
        shafts = [p for n, p in self.parts.items() if n.startswith('front_left_lower_shaft')]
        self.assertTrue(shafts)
        self.assertGreaterEqual(max(p['to'][0] - p['from'][0] for p in shafts), 2.4)

    def test_jaw_reaches_neck_in_profile(self):
        # Vertical overlap alone missed a black notch behind the jaw in editor.
        jaw, neck = self.parts['lower_jaw_core'], self.parts['neck_mass_core']
        for axis in range(3):
            overlap = min(jaw['to'][axis],neck['to'][axis]) - max(jaw['from'][axis],neck['from'][axis])
            self.assertGreater(overlap, .1)

    def test_single_owner_and_rigid_parts(self):
        owned = []
        groups = []
        def visit(group):
            groups.append(group['name'])
            for child in group['children']:
                if isinstance(child, dict):
                    visit(child)
                else:
                    owned.append(child)
        for root in self.model['outliner']:
            visit(root)
        self.assertEqual(len(owned), len(set(owned)))
        self.assertEqual(set(owned), {e['uuid'] for e in self.model['elements']})
        self.assertEqual(26, len(groups))
        self.assertIn('ear_left', groups)
        self.assertIn('ear_right', groups)
        for e in self.model['elements']:
            self.assertEqual('cube', e['type'])
            self.assertTrue(all(b > a for a, b in zip(e['from'], e['to'])))
        self.assertFalse(self.model['umr_review']['production_ready'])

    def test_face_width_matches_front_reference_proportion(self):
        head = self.parts['cranium_side']
        shoulders = [e for n,e in self.parts.items() if n.startswith('front_') and '_upper_mass' in n]
        span = max(e['to'][0] for e in shoulders) - min(e['from'][0] for e in shoulders)
        ratio = (head['to'][0] - head['from'][0]) / span
        # Front concept: approximately 177 px face / 188 px shoulders.
        self.assertGreaterEqual(ratio, .85)
        self.assertLessEqual(ratio, 1.0)

    def test_lower_legs_are_single_unstepped_parts(self):
        for kind in ['front','hind']:
            for side in ['left','right']:
                pieces = [e for n,e in self.parts.items() if n.startswith(f'{kind}_{side}_lower_shaft')]
                self.assertEqual(1, len(pieces))
                self.assertAlmostEqual(0, pieces[0]['rotation'][0] % 180)

    def test_ears_have_recessed_inner_panel(self):
        for side in ['left','right']:
            name = f'ear_inner_{side}'
            self.assertTrue(name in self.parts, name+' is missing')
            inner = self.parts[name]
            rim = self.parts[f'ear_rim_left_{side}']
            self.assertGreater(inner['from'][2], rim['from'][2] + .15)

    def test_head_and_body_preserved_from_reviewed_v02(self):
        import json
        from ocelot_reference_study import ROOT
        old = json.loads((ROOT/'Modelle/Exports/ocelot_reference_refinement_20260903_103129_626942/after.bbmodel').read_text(encoding='utf-8'))
        protected = ('cranium','muzzle','nose','lower_jaw','neck_mass','ribcage','flank','haunch','tail_')
        for e in old['elements']:
            if e['name'].startswith(protected):
                current = self.parts[e['name']]
                for key in ['from','to','origin','rotation']:
                    self.assertTrue(all(abs(a-b)<1e-4 for a,b in zip(e.get(key,[0,0,0]),current[key])),e['name'])


if __name__ == '__main__':
    unittest.main()
