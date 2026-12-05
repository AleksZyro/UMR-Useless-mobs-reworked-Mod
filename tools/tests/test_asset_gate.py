from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "blockbench"))

import asset_gate  # noqa: E402


def geo(bones: list[dict], size: int = 64) -> dict:
    return {"minecraft:geometry": [{
        "description": {"identifier": "geometry.t", "texture_width": size, "texture_height": size},
        "bones": bones,
    }]}


def cube(*size: float) -> dict:
    return {"origin": [0, 0, 0], "size": list(size), "uv": [0, 0]}


class AssetGateTests(unittest.TestCase):
    def run_gate(self, model: dict, image: Image.Image | None = None, *extra: str) -> int:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "m.geo.json"
            path.write_text(json.dumps(model), encoding="utf-8")
            args = [str(path)]
            if image is not None:
                png = Path(tmp) / "t.png"
                image.save(png)
                args += ["--texture", str(png)]
            return asset_gate.main([*args, *extra])

    def test_clean_model_passes(self) -> None:
        model = geo([{"name": "body", "cubes": [cube(4, 4, 4)]},
                     {"name": "leg_left", "cubes": [cube(1, 3, 1)]},
                     {"name": "leg_right", "cubes": [cube(1, 3, 1)]}])
        image = Image.new("RGBA", (64, 64), (0, 0, 0, 255))
        image.paste((255, 255, 255, 255), (0, 0, 64, 32))
        self.assertEqual(self.run_gate(model, image), 0)

    def test_planes_are_allowed_but_subpixel_cubes_fail(self) -> None:
        self.assertEqual(self.run_gate(geo([{"name": "fin", "cubes": [cube(4, 0, 2)]}])), 0)
        self.assertEqual(self.run_gate(geo([{"name": "spike", "cubes": [cube(0.5, 2, 1)]}])), 1)

    def test_names_must_be_snake_case_and_paired(self) -> None:
        self.assertEqual(self.run_gate(geo([{"name": "Leg_0_-1"}])), 1)
        self.assertEqual(self.run_gate(geo([{"name": "arm_left"}])), 1)

    def test_rig_ratio_is_only_a_warning(self) -> None:
        model = geo([{"name": "body", "cubes": [cube(1, 1, 1)] * 5}])
        self.assertEqual(self.run_gate(model), 0)

    def test_texture_size_and_contrast(self) -> None:
        model = geo([{"name": "body", "cubes": [cube(4, 4, 4)]}])
        flat = Image.new("RGBA", (64, 64), (120, 110, 100, 255))
        self.assertEqual(self.run_gate(model, flat), 1)  # muddy
        big = Image.new("RGBA", (512, 512), (0, 0, 0, 255))
        big.paste((255, 255, 255, 255), (0, 0, 512, 256))
        self.assertEqual(self.run_gate(model, big), 1)
        self.assertEqual(self.run_gate(model, big, "--boss"), 0)


if __name__ == "__main__":
    unittest.main()
