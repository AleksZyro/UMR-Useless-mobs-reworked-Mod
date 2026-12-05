"""Focused original-preservation and closed-backplate contracts, not a visual approval."""
import importlib.util
import itertools
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT/'Modelle/Exports/umr-studio/corrupted-silverfish/mc-animation-v06-20261013'
CANDIDATE = BASE.parent/'mc-backplate-v07-20261013'


def load(path):
    return json.loads(path.read_text(encoding='utf8'))


@unittest.skipUnless(BASE.is_dir(), 'local Silverfish evidence (Modelle/Exports/umr-studio) is not in this checkout')
class SilverfishV07Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.old = load(BASE/'model/silverfish-animated.bbmodel')
        cls.new = load(CANDIDATE/'model/silverfish-backplate.bbmodel')
        spec = importlib.util.spec_from_file_location('v06_animation', ROOT/'tools/skill_lab/silverfish_animation_v06/build.py')
        cls.build = importlib.util.module_from_spec(spec); spec.loader.exec_module(cls.build)

    def test_only_four_plate_depths_changed(self):
        self.assertEqual({k:v for k,v in self.old.items() if k != 'elements'},
                         {k:v for k,v in self.new.items() if k != 'elements'})
        changed = []
        for old,new in zip(self.old['elements'], self.new['elements']):
            if old == new: continue
            changed.append(new['name'])
            self.assertEqual({k:v for k,v in old.items() if k not in ('from','to')},
                             {k:v for k,v in new.items() if k not in ('from','to')})
            self.assertEqual(old['from'][:2], new['from'][:2])
            self.assertEqual(old['to'][:2], new['to'][:2])
        self.assertEqual(set(changed), {'segment_1_shell_left','segment_1_shell_right',
                                        'segment_2_shell_left','segment_2_shell_right'})
        self.assertEqual(len(self.new['elements']), 69)

    def test_plate_owners_have_no_relative_motion_in_any_clip(self):
        for clip in self.new['animations']:
            for animator in clip['animators'].values():
                if animator['name'] in ('segment_1','segment_2'):
                    for key in animator['keyframes']:
                        self.assertTrue(all(float(key['data_points'][0][a]) == 0 for a in 'xyz'))

    def test_actual_oriented_plate_solids_cover_the_previous_gap(self):
        # Vertical rays through the previously open transverse strip. Slab intersection
        # uses exact inverse rigid transforms, not overlapping unrotated/AABB bounds.
        oracle = self.build.oracle
        def covered(doc, x, z):
            for part in doc['elements']:
                if part['name'] not in ('segment_1_shell_left','segment_1_shell_right',
                                        'segment_2_shell_left','segment_2_shell_right'): continue
                matrix = oracle.pivot_matrix(part['origin'], part['rotation'])
                def inverse(p):
                    return [sum(matrix[j][i]*(p[j]-matrix[j][3]) for j in range(3)) for i in range(3)]
                start, end = inverse([x,20,z]), inverse([x,0,z])
                low,high = 0.,1.
                for axis in range(3):
                    delta=end[axis]-start[axis]
                    if abs(delta)<1e-12:
                        if not part['from'][axis] <= start[axis] <= part['to'][axis]: high=-1; break
                    else:
                        a=(part['from'][axis]-start[axis])/delta
                        b=(part['to'][axis]-start[axis])/delta
                        low,high=max(low,min(a,b)),min(high,max(a,b))
                if high >= low: return True
            return False
        points=list(itertools.product([i/20 for i in range(-75,76)], [i/100 for i in range(-40,16)]))
        previous_holes=sum(not covered(self.old,x,z) for x,z in points)
        remaining_holes=sum(not covered(self.new,x,z) for x,z in points)
        self.assertGreater(previous_holes,100)
        self.assertEqual(remaining_holes,0)

    def test_changed_plate_poses_remain_inside_scaled_body(self):
        skeleton = self.build.motion.bones(self.new)
        parts=[p for p in self.new['elements'] if '_shell_' in p['name']]
        for clip in self.build.parse(self.new).values():
            for step in range(round(clip['duration']*40)+1):
                transforms=self.build.matrices(skeleton,clip['tracks'],step/40)
                for part in parts:
                    static=self.build.oracle.pivot_matrix(part['origin'],part['rotation'])
                    transform=self.build.oracle.multiply(transforms[part['rig_bone']],static)
                    for point in itertools.product(*zip(part['from'],part['to'])):
                        x,y,z=[v*.9/16 for v in self.build.oracle.point(transform,point)]
                        self.assertLess(abs(x),.495)
                        self.assertLess(y,.81)
                        self.assertLess(abs(z),.56)


if __name__ == '__main__': unittest.main()
