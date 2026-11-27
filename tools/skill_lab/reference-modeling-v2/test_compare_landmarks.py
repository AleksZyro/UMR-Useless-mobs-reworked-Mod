"""Synthetic arithmetic/input tests; not aesthetic or modelling validation."""
import contextlib
import copy
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import struct
import tempfile
import unittest
import zlib

SCRIPT = Path(__file__).parent / "minecraft-reference-modeling/scripts/compare_landmarks.py"
spec = importlib.util.spec_from_file_location("landmarks", SCRIPT)
helper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)


def chunk(name, payload):
    return struct.pack(">I", len(payload)) + name + payload + struct.pack(">I", zlib.crc32(name+payload))


class LandmarkTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 64, 64, 8, 2, 0, 0, 0))
               + chunk(b"IDAT", zlib.compress((b"\0"+b"\0"*192)*64)) + chunk(b"IEND", b""))
        (self.base / "fixture.png").write_bytes(png)
        record = {"path": "fixture.png", "sha256": hashlib.sha256(png).hexdigest(),
                  "size": [64,64], "points": {"hip": [10,10], "nose": [40,10], "paw": [30,50]}}
        self.data = {"reference": copy.deepcopy(record), "candidate": copy.deepcopy(record),
                     "registration": {"scale": 1, "translation": [0,0]},
                     "alignment": {"camera_verified": True, "pose_verified": True,
                                   "evidence": "Synthetic fixture with identical camera and pose"},
                     "reference_height_px": 40, "marking_uncertainty_px": 1}

    def run_compare(self):
        return helper.compare(self.data, self.base)

    def test_identical_is_not_quality_approval(self):
        code, report = self.run_compare()
        self.assertEqual(code, 0)
        self.assertEqual(report["rms_error_px"], 0)
        self.assertIs(report["quality_approved"], False)

    def test_uniform_registration(self):
        self.data["candidate"]["points"] = {k: [(p[0]-2)/2, (p[1]-4)/2] for k,p in self.data["reference"]["points"].items()}
        self.data["registration"] = {"scale": 2, "translation": [2,4]}
        self.assertEqual(self.run_compare()[1]["rms_error_px"], 0)

    def test_known_offset_and_uncertainty(self):
        self.data["candidate"]["points"]["nose"] = [43,14]
        report = self.run_compare()[1]
        point = report["landmarks"]["nose"]
        self.assertEqual((point["dx_px"], point["dy_px"], point["error_px"]), (3,4,5))
        self.assertEqual(point["error_subject_heights"], 0.125)
        self.assertAlmostEqual(report["rms_error_px"], 5/(3**0.5))
        self.assertTrue(point["above_marking_uncertainty"])
        self.assertFalse(report["landmarks"]["hip"]["above_marking_uncertainty"])

    def test_uncertainty_boundary_inconclusive(self):
        self.data["candidate"]["points"]["nose"][0] += 1
        self.assertFalse(self.run_compare()[1]["landmarks"]["nose"]["above_marking_uncertainty"])

    def test_unverified_alignment_has_no_measurements(self):
        for flag in (False, "true", 1, None):
            with self.subTest(flag=flag):
                self.data["alignment"]["camera_verified"] = flag
                code, report = self.run_compare()
                self.assertEqual(code, 3)
                self.assertNotIn("landmarks", report)

    def test_evidence_required(self):
        self.data["alignment"]["evidence"] = " "
        self.assertEqual(self.run_compare()[0], 3)

    def test_stale_image_hash(self):
        self.data["reference"]["sha256"] = "0"*64
        with self.assertRaisesRegex(helper.InputError, "source changed"):
            self.run_compare()

    def test_wrong_dimensions(self):
        self.data["reference"]["size"] = [65,64]
        with self.assertRaisesRegex(helper.InputError, "size"):
            self.run_compare()

    def test_invalid_png_header(self):
        (self.base / "fixture.png").write_bytes(b"not a png")
        with self.assertRaisesRegex(helper.InputError, "PNG"):
            self.run_compare()

    def test_bad_numbers(self):
        for value in (True, float("nan"), float("inf"), -1, 0, 10**400):
            with self.subTest(value=str(value)[:20]):
                self.data["registration"]["scale"] = value
                with self.assertRaises(helper.InputError):
                    self.run_compare()

    def test_nonuniform_registration_rejected(self):
        self.data["registration"]["scale_x"] = 2
        with self.assertRaisesRegex(helper.InputError, "no warps"):
            self.run_compare()

    def test_collinear_or_missing_points(self):
        self.data["reference"]["points"]["paw"] = [25,10]
        with self.assertRaisesRegex(helper.InputError, "non-collinear"):
            self.run_compare()
        del self.data["reference"]["points"]["paw"]
        with self.assertRaises(helper.InputError):
            self.run_compare()

    def test_unmatched_names_reported(self):
        self.data["reference"]["points"]["ear"] = [41,5]
        self.assertEqual(self.run_compare()[1]["unmatched_reference"], ["ear"])

    def test_out_of_bounds(self):
        self.data["candidate"]["points"]["nose"] = [64,10]
        with self.assertRaisesRegex(helper.InputError, "outside"):
            self.run_compare()

    def test_cli_and_input_unchanged(self):
        manifest = self.base / "input.json"
        manifest.write_text(json.dumps(self.data), encoding="utf-8")
        before = manifest.read_bytes()
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = helper.main([str(manifest)])
        self.assertEqual(code, 0)
        self.assertIs(json.loads(output.getvalue())["quality_approved"], False)
        self.assertEqual(manifest.read_bytes(), before)

    def test_cli_missing_file_clean_error(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(helper.main([str(self.base / "missing.json")]), 2)

    def test_duplicate_keys_rejected(self):
        with self.assertRaisesRegex(helper.InputError, "duplicate"):
            json.loads('{"hip":1,"hip":2}', object_pairs_hook=helper.unique_object)

    def test_invalid_height_uncertainty(self):
        for field, value in (("reference_height_px", 65), ("reference_height_px", 0),
                             ("marking_uncertainty_px", -1)):
            with self.subTest(field=field, value=value):
                original = self.data[field]
                self.data[field] = value
                with self.assertRaises(helper.InputError):
                    self.run_compare()
                self.data[field] = original


if __name__ == "__main__":
    unittest.main(verbosity=2)
