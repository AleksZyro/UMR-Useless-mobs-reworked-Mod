from __future__ import annotations

import importlib.util
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[3]
MODULE_PATH = ROOT / "tools" / "armor_graphics" / "exact_asset_contract.py"
BALANCE_ROOT = ROOT / "Modelle" / "Exports" / "armor_graphics_tripo" / "models" / "armor_of_balance"
TEXTURED_FIXTURE = (
    ROOT
    / "Modelle"
    / "Exports"
    / "frost_stray_v1"
    / "source"
    / "frost_stray_textured_4k.glb"
)


def load_module():
    spec = importlib.util.spec_from_file_location("exact_asset_contract", MODULE_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError("Could not load exact equipment source contract")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def test_geometry_only_balance_export_is_rejected():
    module = load_module()
    report = module.inspect_glb(BALANCE_ROOT / "helmet" / "tripo_highpoly.glb")

    assert report.has_positions
    assert report.has_normals
    assert not report.has_texcoord_0
    assert not report.accepted
    assert any("TEXCOORD_0" in error for error in report.errors)


def test_known_textured_tripo_fixture_is_accepted():
    module = load_module()
    report = module.inspect_glb(TEXTURED_FIXTURE)

    assert report.accepted, report.errors
    assert report.image_count == 1
    assert report.texture_width == 4096
    assert report.texture_height == 4096
    assert len(report.sha256) == 64


def test_require_textured_source_reports_all_missing_contract_fields():
    module = load_module()

    try:
        module.require_textured_source(BALANCE_ROOT / "boots" / "tripo_highpoly.glb")
    except ValueError as exc:
        message = str(exc)
    else:
        raise AssertionError("geometry-only Tripo export was accepted")

    assert "Rejected exact source" in message
    assert "TEXCOORD_0" in message
