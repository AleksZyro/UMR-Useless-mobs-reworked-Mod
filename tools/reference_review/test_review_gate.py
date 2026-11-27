import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from review_gate import review_manifest


class ReviewGateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "asset.bbmodel").write_bytes(b"asset")
        (self.root / "reference.png").write_bytes(b"reference")
        (self.root / "candidate.png").write_bytes(b"candidate")
        (self.root / "side.png").write_bytes(b"side")

    def tearDown(self):
        self.tmp.cleanup()

    def sha(self, name):
        return hashlib.sha256((self.root / name).read_bytes()).hexdigest()

    def manifest(self):
        return {
            "asset": {"path": "asset.bbmodel", "sha256": self.sha("asset.bbmodel")},
            "required_views": ["front", "side"],
            "views": [
                {"id": "front", "asset_sha256": self.sha("asset.bbmodel"), "reference": {"path": "reference.png", "sha256": self.sha("reference.png")}, "candidate": {"path": "candidate.png", "sha256": self.sha("candidate.png")}, "camera_verified": True, "pose_verified": True},
                {"id": "side", "asset_sha256": self.sha("asset.bbmodel"), "reference": {"path": "reference.png", "sha256": self.sha("reference.png")}, "candidate": {"path": "side.png", "sha256": self.sha("side.png")}, "camera_verified": True, "pose_verified": True},
            ],
            "required_regions": ["silhouette", "face"],
            "regions": [
                {"id": "silhouette", "status": "reviewed", "evidence": "matched contour endpoints"},
                {"id": "face", "status": "reviewed", "evidence": "front close-up inspected"},
            ],
            "unresolved_user_objections": [],
            "user_form_approved": True,
        }

    def test_complete_manifest_can_advance(self):
        result = review_manifest(self.manifest(), self.root)
        self.assertTrue(result["can_advance"])
        self.assertFalse(result["guarantees_visual_correctness"])
        self.assertEqual(result["blockers"], [])

    def test_known_rejection_blocks_despite_test_counts(self):
        manifest = self.manifest()
        manifest["regions"][0]["evidence"] = "182 tests passed"
        manifest["regions"][0]["status"] = "needs-change"
        result = review_manifest(manifest, self.root)
        self.assertFalse(result["can_advance"])
        self.assertTrue(any("silhouette" in blocker for blocker in result["blockers"]))

    def test_missing_view_and_region_are_blockers(self):
        manifest = self.manifest()
        manifest["views"] = manifest["views"][:1]
        manifest["regions"] = manifest["regions"][:1]
        result = review_manifest(manifest, self.root)
        self.assertFalse(result["can_advance"])
        self.assertTrue(any("view 'side'" in blocker for blocker in result["blockers"]))
        self.assertTrue(any("region 'face'" in blocker for blocker in result["blockers"]))

    def test_stale_hash_is_invalid(self):
        manifest = self.manifest()
        manifest["asset"]["sha256"] = "0" * 64
        with self.assertRaises(ValueError):
            review_manifest(manifest, self.root)

    def test_non_boolean_is_invalid(self):
        manifest = self.manifest()
        manifest["views"][0]["camera_verified"] = 1
        with self.assertRaises(ValueError):
            review_manifest(manifest, self.root)

    def test_duplicate_ids_are_invalid(self):
        manifest = self.manifest()
        manifest["required_views"] = ["front", "front"]
        with self.assertRaises(ValueError):
            review_manifest(manifest, self.root)

    def test_unverified_camera_blocks(self):
        manifest = self.manifest()
        manifest["views"][0]["camera_verified"] = False
        result = review_manifest(manifest, self.root)
        self.assertFalse(result["can_advance"])
        self.assertTrue(any("camera" in blocker for blocker in result["blockers"]))

    def test_unknown_status_is_invalid(self):
        manifest = self.manifest()
        manifest["regions"][0]["status"] = "maybe"
        with self.assertRaises(ValueError):
            review_manifest(manifest, self.root)

    def test_cli_exit_codes_and_json_output(self):
        path = self.root / "manifest.json"
        path.write_text(json.dumps(self.manifest()), encoding="utf-8")
        completed = subprocess.run([sys.executable, "-B", "review_gate.py", str(path)], cwd=Path(__file__).parent, capture_output=True, text=True)
        self.assertEqual(completed.returncode, 0)
        self.assertTrue(json.loads(completed.stdout)["can_advance"])

    def test_absolute_original_path_does_not_require_copying_the_source(self):
        manifest = self.manifest()
        manifest['views'][0]['reference']['path'] = str(self.root/'reference.png')
        self.assertTrue(review_manifest(manifest, self.root)['can_advance'])

    def test_non_string_status_is_invalid_without_crashing(self):
        for invalid in [[], {}, True, None]:
            manifest = self.manifest()
            manifest['regions'][0]['status'] = invalid
            with self.assertRaises(ValueError):
                review_manifest(manifest, self.root)

    def test_a_front_capture_cannot_also_count_as_the_side_capture(self):
        manifest = self.manifest()
        manifest['views'][1]['candidate'] = manifest['views'][0]['candidate'].copy()
        self.assertFalse(review_manifest(manifest, self.root)['can_advance'])

    def test_stale_render_asset_binding_is_invalid(self):
        manifest = self.manifest()
        manifest['views'][0]['asset_sha256'] = '0'*64
        with self.assertRaises(ValueError):
            review_manifest(manifest, self.root)

    def test_open_objection_and_missing_approval_block_separately(self):
        for key, value in [('user_form_approved', False), ('unresolved_user_objections', ['head still distorted'])]:
            manifest = self.manifest()
            manifest[key] = value
            self.assertFalse(review_manifest(manifest, self.root)['can_advance'])


if __name__ == "__main__":
    unittest.main()
