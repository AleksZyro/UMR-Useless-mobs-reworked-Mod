import base64
import copy
import unittest
from PIL import Image
from optimize_atlas import compact, pack, png


def fixture():
    image = Image.new('RGBA', (32, 32), (20, 30, 40, 255))
    image.putpixel((3, 3), (240, 10, 99, 255))
    faces = {f: {'uv': [2, 2, 6, 6], 'texture': 0} for f in ('north', 'east', 'south', 'west', 'up', 'down')}
    cube = {'uuid': 'a', 'type': 'cube', 'faces': faces, 'from': [0, 0, 0], 'to': [4, 4, 4],
            'material_role': 'chitin', 'surface_region': 'body'}
    return {'resolution': {'width': 32, 'height': 32}, 'elements': [cube], 'outliner': [], 'animations': [],
            'textures': [{'width': 32, 'height': 32, 'source': 'data:image/png;base64,'+base64.b64encode(png(image)).decode()}]}


class AtlasTests(unittest.TestCase):
    def test_exact_pixels_and_no_input_mutation(self):
        source = fixture()
        before = copy.deepcopy(source)
        result, atlas, report = compact(source, sizes=((16, 16),))
        self.assertEqual(source, before)
        self.assertEqual(report['unique_blocks'], 1)
        self.assertTrue(report['ordered_face_and_gutter_pixels_exact'])
        self.assertEqual(atlas.getpixel((3, 3)), (240, 10, 99, 255))
        self.assertEqual(result['resolution'], {'width': 16, 'height': 16})

    def test_material_boundary_and_private_head(self):
        source = fixture()
        other = copy.deepcopy(source['elements'][0]); other.update(uuid='b', material_role='armor', surface_region='armor')
        head = copy.deepcopy(other); head.update(uuid='c', material_role='head', surface_region='head')
        source['elements'] += [other, head]
        _, _, report = compact(source, sizes=((32, 32),))
        self.assertEqual(report['unique_blocks'], 8)
        self.assertEqual(sum(len(b['members']) == 1 for b in report['blocks']), 6)

    def test_reject_unsupported_and_insufficient_gutter(self):
        for field, value in [('uv', [1, 2, 6, 6]), ('uv', [2.5, 2, 6, 6]), ('uv', [6, 2, 2, 6]), ('rotation', 90), ('texture', 1)]:
            source = fixture(); source['elements'][0]['faces']['north'][field] = value
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                compact(source)

    def test_bin_overflow_is_not_downsampled(self):
        with self.assertRaises(ValueError):
            compact(fixture(), sizes=((4, 4),))

    def test_deterministic_nonoverlapping_pack(self):
        blocks = [{'id': i, 'size': size} for i, size in enumerate([(9, 5), (4, 7), (3, 3), (5, 5)])]
        for order in ('area', 'height', 'width'):
            self.assertIsNotNone(pack(blocks, (16, 16), order))
            self.assertEqual(pack(blocks, (16, 16), order), pack(blocks, (16, 16), order))


if __name__ == '__main__':
    unittest.main()
