"""Structural guardrails for v0.4; not visual approval."""
import unittest
from ocelot_detailed_study import build


class DetailedStudyTests(unittest.TestCase):
    def setUp(self):
        self.doc = build()
        self.parts = {p['name']: p for p in self.doc['elements']}
        self.groups = {}
        self.owners = {}
        def visit(g):
            self.groups[g['name']] = g
            for c in g['children']:
                if isinstance(c,dict):
                    visit(c)
                else:
                    self.assertNotIn(c,self.owners)
                    self.owners[c] = g['name']
        visit(self.doc['outliner'][0])

    def test_longer_body_without_stretching_head(self):
        self.assertGreaterEqual(self.groups['pelvis']['origin'][2],11.8)
        for actual, expected in zip(self.groups['head']['origin'],[0,14.4,-10.6]):
            self.assertAlmostEqual(actual,expected)
        self.assertGreaterEqual(self.parts['abdomen_core']['to'][2],10)

    def test_face_details_are_attached_to_head(self):
        for side in ['left','right']:
            for stem in ['eye_socket','eye','brow','cheek_core','muzzle_lobe_core']:
                p = self.parts[stem+'_'+side]
                self.assertEqual(self.owners[p['uuid']],'head')

    def test_independent_parts_and_flat_soles(self):
        for kind in ['front','hind']:
            for side in ['left','right']:
                paw = self.parts[f'{kind}_{side}_paw_pad']
                self.assertEqual(paw['from'][1],0)
                self.assertEqual(self.owners[paw['uuid']],f'{kind}_{side}_paw')
        for side in ['left','right']:
            self.assertEqual(self.owners[self.parts['ear_inner_'+side]['uuid']],'ear_'+side)

    def test_tail_and_solid_geometry(self):
        self.assertEqual(7,len([n for n in self.groups if n.startswith('tail_')]))
        self.assertEqual(len(self.owners),len(self.parts))
        for p in self.parts.values():
            self.assertTrue(all(a<b for a,b in zip(p['from'],p['to'])),p['name'])
        self.assertFalse(self.doc['umr_review']['production_ready'])


if __name__=='__main__':
    unittest.main()
