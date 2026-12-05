import json
from pathlib import Path
import unittest
from audit_export_channels import audit

DATA = Path(__file__).resolve().parents[3] / 'docs/research/iceandfire-corpus-20261011/animation-channel-audit-20261013'


class ChannelAuditTests(unittest.TestCase):
    def setUp(self):
        self.doc = json.loads((DATA / 'asymmetric-channels.bbmodel').read_bytes())
        self.export = (DATA / 'asymmetric-channels.animation.json').read_bytes()
        self.report = json.loads((DATA / 'asymmetric-baked.json').read_bytes())

    def test_actual_export_and_parser(self):
        result = audit(self.doc, self.export, self.report)
        self.assertEqual(result['component_comparisons'], 10854)

    def test_reject_hold_collapsed_to_once(self):
        self.report['clips']['animation.channel_fixture.hold']['loop_type'] = 'false'
        with self.assertRaisesRegex(ValueError, 'Loop mode'):
            audit(self.doc, self.export, self.report)

    def test_reject_wrong_position_sign(self):
        self.report['clips']['animation.channel_fixture.hold']['bones']['parent']['samples'][100]['position'][0] *= -1
        with self.assertRaisesRegex(ValueError, 'Channel differs'):
            audit(self.doc, self.export, self.report)

    def test_reject_zero_scale_default(self):
        self.report['clips']['animation.channel_fixture.hold']['bones']['parent']['samples'][80]['scale'] = [0, 0, 0]
        with self.assertRaisesRegex(ValueError, 'Channel differs'):
            audit(self.doc, self.export, self.report)

    def test_reject_missing_scale_track(self):
        self.report['clips']['animation.channel_fixture.hold']['bones']['child']['keyframe_counts']['scale'] = [0, 0, 0]
        with self.assertRaisesRegex(ValueError, 'Channel presence'):
            audit(self.doc, self.export, self.report)

    def test_reject_key_only_sampling(self):
        bone = self.report['clips']['animation.channel_fixture.hold']['bones']['child']
        bone['samples'] = bone['samples'][::5]
        with self.assertRaisesRegex(ValueError, 'Sample gap'):
            audit(self.doc, self.export, self.report)

    def test_reject_stale_export(self):
        with self.assertRaisesRegex(ValueError, 'Stale export'):
            audit(self.doc, self.export + b' ', self.report)

    def test_reject_unimplemented_easing(self):
        animator = next(iter(self.doc['animations'][0]['animators'].values()))
        animator['keyframes'][1]['easing'] = 'easeInOutSine'
        with self.assertRaisesRegex(ValueError, 'linear'):
            audit(self.doc, self.export, self.report)


if __name__ == '__main__':
    unittest.main()
