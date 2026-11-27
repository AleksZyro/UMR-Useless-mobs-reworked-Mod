"""Narrow reference-fit invariants; visual fidelity remains a separate review."""
import math
import unittest
from ocelot_reference_fit import build,reference_stance
from ocelot_detailed_study import build as previous
from review_ocelot_reference_fur import mapped_model


class ReferenceFitTests(unittest.TestCase):
    def test_rotated_shoulders_keep_whole_cube_sizes(self):
        old={e['name']:e for e in previous()['elements']}
        for e in build()['elements']:
            if e['name'].startswith(('shoulder_','thigh_')):
                for i in range(3):
                    self.assertAlmostEqual(e['to'][i]-e['from'][i],old[e['name']]['to'][i]-old[e['name']]['from'][i])
                self.assertNotEqual(e['rotation'],old[e['name']]['rotation'])

    def test_stance_soles_are_on_ground(self):
        d=reference_stance(build());groups={}
        def visit(g):
            groups[g['name']]=g
            for c in g['children']:
                if isinstance(c,dict):visit(c)
        visit(d['outliner'][0])
        parts={e['name']:e for e in d['elements']}
        for kind in ['front','hind']:
            h=groups[kind+'_left_upper'];p=groups[kind+'_left_paw'];pad=parts[kind+'_left_paw_pad']
            a=math.radians(h['rotation'][0]);hy,hz=h['origin'][1:];py,pz=p['origin'][1:]
            bottom=hy+(py-hy)*math.cos(a)-(pz-hz)*math.sin(a)+pad['from'][1]-py
            self.assertAlmostEqual(bottom,0)
            self.assertEqual(h['rotation'][0]+p['rotation'][0],0)

    def test_mapped_uvs_stay_in_atlas(self):
        for e in mapped_model()['elements']:
            for f in e['faces'].values():
                u,v,x,y=f['uv']
                self.assertTrue(0<=u<x<=256 and 0<=v<y<=256,e['name'])


if __name__=='__main__':unittest.main()
