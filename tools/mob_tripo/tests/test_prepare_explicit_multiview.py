from pathlib import Path
import tempfile
import unittest

from PIL import Image, ImageDraw

from tools.mob_tripo.prepare_explicit_multiview import (
    normalize_individual_views,
    normalize_studio_views,
    prepare_explicit_views,
)


class PrepareExplicitMultiviewTests(unittest.TestCase):
    def test_extracts_complete_uneven_views_with_shared_scale_and_transparency(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "sheet.png"
            output = root / "views"
            sheet = Image.new("RGB", (600, 500), (253, 253, 253))
            draw = ImageDraw.Draw(sheet)
            for y in range(0, 500, 20):
                for x in range(0, 600, 20):
                    if (x // 20 + y // 20) % 2:
                        draw.rectangle((x, y, x + 19, y + 19), fill=(247, 247, 247))

            subjects = {
                "front": ((30, 30, 129, 229), (180, 70, 20)),
                "left": ((190, 40, 519, 219), (190, 80, 30)),
                "back": ((40, 270, 149, 469), (200, 90, 40)),
                "right": ((180, 280, 529, 459), (210, 100, 50)),
            }
            for box, colour in subjects.values():
                draw.rectangle(box, fill=colour)
            sheet.save(source)

            crops = {
                "front": (10, 10, 160, 250),
                "left": (170, 10, 550, 250),
                "back": (10, 250, 170, 490),
                "right": (170, 250, 550, 490),
            }
            outputs = prepare_explicit_views(source, output, crops, canvas_size=512, padding=24)

            self.assertEqual(set(outputs), set(subjects))
            visible_sizes = {}
            for name, (_, colour) in subjects.items():
                with Image.open(outputs[name]) as image:
                    self.assertEqual(image.mode, "RGBA")
                    self.assertEqual(image.size, (512, 512))
                    self.assertEqual(image.getpixel((0, 0))[3], 0)
                    alpha_box = image.getchannel("A").getbbox()
                    self.assertIsNotNone(alpha_box)
                    visible_sizes[name] = (alpha_box[2] - alpha_box[0], alpha_box[3] - alpha_box[1])
                    centre = ((alpha_box[0] + alpha_box[2]) // 2, (alpha_box[1] + alpha_box[3]) // 2)
                    self.assertEqual(image.getpixel(centre)[:3], colour)

            # Every view receives exactly the same scale factor.
            self.assertAlmostEqual(visible_sizes["front"][1] / 200, visible_sizes["left"][1] / 180, delta=0.02)
            self.assertAlmostEqual(visible_sizes["left"][0] / 330, visible_sizes["right"][0] / 350, delta=0.02)

    def test_normalizes_individual_views_with_one_canvas_scale_and_centre(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            inputs = {}
            for name, size, box in (
                ("front", (200, 300), (60, 50, 140, 250)),
                ("back", (300, 220), (100, 40, 200, 180)),
            ):
                image = Image.new("RGB", size, (240, 240, 240))
                ImageDraw.Draw(image).rectangle(box, fill=(40, 90, 30))
                path = root / f"{name}.png"
                image.save(path)
                inputs[name] = path

            outputs = normalize_individual_views(
                inputs,
                root / "normalized",
                canvas_size=512,
                padding=32,
            )

            boxes = {}
            for name, path in outputs.items():
                with Image.open(path) as image:
                    self.assertEqual(image.mode, "RGBA")
                    self.assertEqual(image.size, (512, 512))
                    boxes[name] = image.getchannel("A").getbbox()
            for box in boxes.values():
                self.assertLessEqual(abs((box[0] + box[2]) / 2.0 - 256.0), 1.0)
                self.assertLessEqual(abs((box[1] + box[3]) / 2.0 - 256.0), 1.0)
            front_height = boxes["front"][3] - boxes["front"][1]
            back_height = boxes["back"][3] - boxes["back"][1]
            self.assertAlmostEqual(front_height / back_height, 200 / 140, delta=0.03)

    def test_normalizes_studio_views_without_background_mask_artifacts_and_can_mirror(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            inputs = {}
            for name, size, box in (
                ("front", (160, 240), (55, 35, 105, 205)),
                ("left", (320, 240), (20, 75, 300, 175)),
                ("right", (320, 240), (0, 75, 180, 175)),
            ):
                image = Image.new("RGB", size, (238, 239, 241))
                ImageDraw.Draw(image).rectangle(box, fill=(205, 125, 20))
                path = root / f"{name}.png"
                image.save(path)
                inputs[name] = path

            outputs = normalize_studio_views(
                inputs,
                root / "normalized_studio",
                canvas_size=512,
                padding=16,
                mirror_from={"right": "left"},
            )

            with Image.open(outputs["front"]) as front, Image.open(outputs["left"]) as left, Image.open(
                outputs["right"]
            ) as right:
                self.assertEqual(front.mode, "RGBA")
                self.assertEqual(front.size, (512, 512))
                self.assertEqual(front.getpixel((0, 0)), (238, 239, 241, 255))
                self.assertEqual(left.tobytes(), right.transpose(Image.Transpose.FLIP_LEFT_RIGHT).tobytes())


if __name__ == "__main__":
    unittest.main()
