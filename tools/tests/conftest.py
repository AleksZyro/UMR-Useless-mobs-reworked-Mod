"""Legacy test parking (see README_LEGACY_TESTS.md).

Phase 5 removed the Tripo exact-mesh / weighted-rig pipeline (commit f0ef134); the cleanup of 30.11.2026 then
deleted the remaining Tripo exports, pipeline tools and their tests. Only single parametrisations whose evidence
files were archived are still parked in legacy_pipeline_tests.txt; they are skipped here with a visible reason
instead of failing. Remove a line there to run a test again.
"""
from __future__ import annotations

from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent

REASONS = {
    "test_official_animation_export": "Blockbench desktop export candidates in Modelle/Exports (archived 27.11.2026)",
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
