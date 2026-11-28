"""Phase 5 (Andrin's plan, docs/UMR_V2_PLAN.md): the Tripo exact-mesh / weighted-rig pipeline and the Gecko
pilot capture sessions were replaced by the Blockbench toolkit and removed (commit f0ef134). Their tests check
code and evidence files that no longer exist. They are skipped here with a visible reason instead of failing;
see legacy_pipeline_tests.txt and README_LEGACY_TESTS.md. Remove a line there to run a test again.
"""
from __future__ import annotations

from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent

# Modules that cannot even be imported any more (they need the removed exact-mesh solver stack / scipy).
collect_ignore = ['test_exact_mesh_alignment.py', 'test_husk_body_authoring.py', 'test_husk_limb_authoring.py', 'test_ocelot_body_authoring.py', 'test_weighted_pose_audit.py']

REASONS = {
    "test_exact_": "removed Tripo exact-mesh pipeline (Phase 5, f0ef134)",
    "test_hybrid_rig_contract": "removed weighted/hybrid rig of the Tripo meshes (Phase 5, f0ef134)",
    "test_weighted_": "removed weighted rig of the Tripo meshes (Phase 5, f0ef134)",
    "test_remaining_mob_renderers": "old per-mob exact-mesh renderers replaced by BlockbenchMobRenderer (Phase 5)",
    "test_dedicated_tripo_entities": "Tripo-era renderer and egg layout; mobs now use BlockbenchMobRenderer (Phase 5)",
    "test_giant_squid_boss": "giant squid exact Tripo mesh replaced by the Blockbench model (Phase 5)",
    "test_pose_snapshot": "pose snapshots of the removed weighted rig (Phase 5)",
    "test_background_visual_qa": "Gecko pilot review scenes removed (Phase 5); other scenes stay tested",
    "test_native_pose_bounds": "capture evidence of the old native ocelot pilot (archived 27.11.2026)",
    "test_umr_project_truth": "custom3d mesh reports removed with the Tripo meshes (Phase 5)",
    "test_gecko_": "Gecko pilot capture sessions of 03.09.2026 (evidence archived 27.11.2026)",
    "test_husk_": "rooted husk Gecko pilot captures of 03.09.2026 (archived); the husk is a Blockbench mob now",
    "test_ocelot_": "ocelot Gecko pilot captures of 03.09.2026 (archived); the ocelot is a Blockbench mob now",
    "test_pilot_idle_authoring": "Gecko pilot candidates (archived 27.11.2026)",
    "test_blockbench_": "Blockbench desktop export candidates in Modelle/Exports (archived 27.11.2026)",
    "test_official_animation_export": "Blockbench desktop export candidates in Modelle/Exports (archived 27.11.2026)",
    "test_umr_studio_": "UMR Studio ocelot candidates in Modelle/Exports (archived 27.11.2026)",
    "test_silverfish_": "silverfish development evidence in output/ and docs/research (archived 27.11.2026)",
}

LEGACY = {line.strip() for line in (HERE / "legacy_pipeline_tests.txt").read_text(encoding="utf-8").splitlines()
          if line.strip() and not line.startswith("#")}


def _reason(node: str) -> str:
    module = node.split("::", 1)[0].rsplit("/", 1)[-1]
    return next((why for prefix, why in REASONS.items() if module.startswith(prefix)), "removed legacy pipeline")


def pytest_collection_modifyitems(config, items):
    for item in items:
        node = item.nodeid.split("tools/tests/", 1)[-1]
        if node in LEGACY:
            item.add_marker(pytest.mark.skip(reason="legacy: " + _reason(node)))
