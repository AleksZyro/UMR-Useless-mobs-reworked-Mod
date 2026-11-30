from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


class UmrProjectTruthContractTests(unittest.TestCase):
    def test_persistent_context_files_exist_and_name_the_runtime_truth(self) -> None:
        agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        state = (ROOT / "docs" / "UMR_ACTIVE_PROJECT_STATE.md").read_text(encoding="utf-8")

        for text in (agents, state):
            self.assertIn("verify_umr_project_truth.py", text)
        self.assertIn("feature/corrupted-silverfish-v3", state)
        self.assertIn("Geometrie V07", state)
        self.assertIn("Animation V08", state)
        self.assertIn("Tripo-Mesh", state)

    def test_verifier_accepts_the_active_runtime(self) -> None:
        result = subprocess.run(
            [sys.executable, "tools/verify_umr_project_truth.py", "--root", str(ROOT)],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        fields = result.stdout.split()
        self.assertIn("UMR_PROJECT_TRUTH_PASS", fields)
        self.assertIn("active=V08", fields)
        self.assertIn("geometry=V07", fields)
        self.assertIn("triangles=828", fields)
        self.assertIn("cubes=69", fields)
        self.assertIn("legacy_tripo_mesh=removed", fields)

    def test_removed_tripo_mesh_is_not_a_runtime_resource(self) -> None:
        assets = ROOT / "src/main/mobs/endermite/resources/assets/usless_mobs"
        self.assertFalse((assets / "meshes/entity/corrupted_silverfish.mesh").exists())
        self.assertFalse((assets / "textures/entity/corrupted_silverfish.png").exists())
        self.assertFalse((ROOT / "src/main/mobs/endermite/java/net/mysith/client/CorruptedSilverfishMesh.java").exists())


if __name__ == "__main__":
    unittest.main()
