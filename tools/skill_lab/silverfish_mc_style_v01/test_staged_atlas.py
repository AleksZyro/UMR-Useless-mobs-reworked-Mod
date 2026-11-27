"""Regression gate for the revised skill helper; original producer stays frozen."""
import base64
import copy
import importlib.util
import io
from pathlib import Path
import sys
import unittest

sys.dont_write_bytecode = True
from PIL import Image
from test_optimize_atlas import AtlasTests, fixture
import test_optimize_atlas

ROOT = Path(__file__).resolve().parents[3]
API = ROOT / 'docs/research/iceandfire-corpus-20261011/skill-revisions/v18-review/icefire-creature-modeling/scripts/compact_owned_atlas.py'
spec = importlib.util.spec_from_file_location('staged_atlas', API)
api = importlib.util.module_from_spec(spec)
spec.loader.exec_module(api)
# Exercise all five existing cases against the revised helper as well.
test_optimize_atlas.compact = api.compact
test_optimize_atlas.pack = api.pack


class ContainerTests(unittest.TestCase):
    def test_reject_animated_png_without_mutation(self):
        frames = [Image.new('RGBA', (32, 32), colour) for colour in ('red', 'blue')]
        for default_image in (False, True):
            stream = io.BytesIO()
            frames[0].save(stream, format='PNG', save_all=True,
                           append_images=frames[1:], duration=100, loop=0,
                           default_image=default_image)
            with Image.open(io.BytesIO(stream.getvalue())) as decoded:
                self.assertTrue(decoded.is_animated)
                self.assertEqual(decoded.n_frames, 2)
            document = fixture()
            document['textures'][0]['source'] = 'data:image/png;base64,' + base64.b64encode(stream.getvalue()).decode()
            before = copy.deepcopy(document)
            with self.subTest(default_image=default_image), self.assertRaisesRegex(ValueError, 'Static PNG only'):
                api.compact(document)
            self.assertEqual(document, before)

    def test_reject_mislabelled_non_png(self):
        stream = io.BytesIO()
        Image.new('RGB', (32, 32), 'red').save(stream, format='JPEG')
        document = fixture()
        document['textures'][0]['source'] = 'data:image/png;base64,' + base64.b64encode(stream.getvalue()).decode()
        before = copy.deepcopy(document)
        with self.assertRaisesRegex(ValueError, 'Decoded image must be PNG'):
            api.compact(document)
        self.assertEqual(document, before)


if __name__ == '__main__':
    unittest.main()
