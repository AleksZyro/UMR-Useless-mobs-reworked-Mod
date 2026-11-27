import copy
import json
import unittest
from ocelot_profile_trial import SOURCE, PREFIXES, build


class ProfileTrialTests(unittest.TestCase):
    def setUp(self):
        self.source=json.loads(SOURCE.read_text(encoding='utf-8'))
        self.before=copy.deepcopy(self.source)
        self.doc=build(self.source)

    def test_source_and_texture_unchanged(self):
        self.assertEqual(self.source,self.before)
        self.assertEqual(self.doc['textures'],self.source['textures'])

    def test_untouched_regions_exact(self):
        unchanged={e['uuid']:e for e in self.source['elements'] if not e['name'].startswith(PREFIXES)}
        actual={e['uuid']:e for e in self.doc['elements']}
        for key,value in unchanged.items():
            self.assertEqual(value,actual[key])

    def test_no_external_belly_or_shoulder_caps(self):
        self.assertFalse(any(e['name'].startswith(PREFIXES) for e in self.doc['elements']))
        self.assertEqual(len([e for e in self.doc['elements'] if e['name'].startswith('profile_')]),8)

    def test_underside_is_flush_not_external_shelf(self):
        es={e['name']:e for e in self.doc['elements']}
        for upper,lower in [('profile_ribcage','profile_breast_under'),('profile_abdomen','profile_abdomen_under')]:
            a,b=es[upper],es[lower]
            for axis in [0,2]:
                self.assertEqual(a['from'][axis],b['from'][axis])
                self.assertEqual(a['to'][axis],b['to'][axis])
            self.assertGreater(b['to'][1],a['from'][1])
            self.assertEqual(a['rotation'],b['rotation'])

    def test_ownership_and_bones(self):
        def flatten(doc):
            groups={}; children=[]
            def visit(g):
                groups[g['uuid']]={k:v for k,v in g.items() if k!='children'}
                for c in g['children']:
                    if isinstance(c,dict):visit(c)
                    else:children.append(c)
            for g in doc['outliner']:visit(g)
            return groups,children
        original,_=flatten(self.source); actual,children=flatten(self.doc)
        self.assertEqual(original,actual)
        self.assertEqual(self.source['groups'],self.doc['groups'])
        ids=[e['uuid'] for e in self.doc['elements']]
        self.assertEqual(set(ids),set(children))
        self.assertEqual(len(ids),len(children))
        self.assertEqual(len(ids),len(set(ids)))
        self.assertTrue(all(e['type']=='cube' for e in self.doc['elements']))

    def test_geometry_positive_no_fake_approval(self):
        for e in self.doc['elements']:
            self.assertTrue(all(a<b for a,b in zip(e['from'],e['to'])),e['name'])
        self.assertFalse(self.doc['umr_review']['production_ready'])


if __name__=='__main__':unittest.main(verbosity=2)
