from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "blockbench"))

import make_templates  # noqa: E402

TEMPLATE_DIR = ROOT / "Modelle" / "Blockbench" / "vorlagen"


class BlockbenchTemplateContractTests(unittest.TestCase):
    def test_committed_files_match_the_generator(self) -> None:
        for name in make_templates.TEMPLATES:
            geo, anim = make_templates.build(name)
            folder = TEMPLATE_DIR / name
            self.assertEqual(json.loads((folder / f"umr_template_{name}.geo.json").read_text(encoding="utf-8")), geo, name)
            self.assertEqual(json.loads((folder / f"umr_template_{name}.animation.json").read_text(encoding="utf-8")), anim, name)
            self.assertTrue((folder / f"umr_template_{name}.bbmodel").is_file(), name)

    def test_styleguide_rules(self) -> None:
        for name in make_templates.TEMPLATES:
            geo, _ = make_templates.build(name)
            desc = geo["minecraft:geometry"][0]
            bones = desc["bones"]
            cubes = [c for b in bones for c in b.get("cubes", [])]
            # Rig first: at least one bone per two cubes (Mowzie guideline).
            self.assertGreaterEqual(len(bones) * 2, len(cubes), name)
            # No sub-pixel cubes, power-of-two texture between 64 and 256.
            self.assertTrue(all(v >= 1 and float(v).is_integer() for c in cubes for v in c["size"]), name)
            size = desc["description"]["texture_width"]
            self.assertIn(size, (64, 128, 256), name)
            # snake_case names, sides as _left/_right with mirrored pivots.
            by_name = {b["name"]: b for b in bones}
            for bname, bone in by_name.items():
                self.assertRegex(bname, r"^[a-z][a-z0-9_]*$")
                if "_left" in bname:
                    right = by_name[bname.replace("_left", "_right")]
                    self.assertGreater(bone["pivot"][0], 0, bname)
                    self.assertEqual(right["pivot"], [-bone["pivot"][0], *bone["pivot"][1:]], bname)

    def test_box_uvs_do_not_overlap(self) -> None:
        for name in make_templates.TEMPLATES:
            geo, _ = make_templates.build(name)
            desc = geo["minecraft:geometry"][0]
            rects = []
            for bone in desc["bones"]:
                for c in bone.get("cubes", []):
                    sx, sy, sz = c["size"]
                    u, v = c["uv"]
                    rects.append((u, v, u + 2 * (sx + sz), v + sy + sz))
            size = desc["description"]["texture_width"]
            for i, a in enumerate(rects):
                self.assertLessEqual(a[2], size, name)
                self.assertLessEqual(a[3], size, name)
                for b in rects[i + 1:]:
                    overlap = a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
                    self.assertFalse(overlap, (name, a, b))

    def test_model_faces_negative_z(self) -> None:
        for name in make_templates.TEMPLATES:
            geo, _ = make_templates.build(name)
            bones = {b["name"]: b for b in geo["minecraft:geometry"][0]["bones"]}
            head = bones.get("head")
            if head and "cubes" in head:
                head_z = head["cubes"][0]["origin"][2]
                self.assertLess(head_z, 0, name)


if __name__ == "__main__":
    unittest.main()
