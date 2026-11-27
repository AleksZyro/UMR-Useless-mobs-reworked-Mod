from pathlib import Path

import pytest

from tools.umr_studio.inspect_umskin1 import UMSKINError, inspect_file, inspect_umskin1


ROOT = Path(__file__).resolve().parents[2]
OCelot_MESH = ROOT / "Modelle/Exports/ocelot_v2/minecraft_native/ocelot.skinmesh"


def test_native_ocelot_umskin1_is_dependency_free_and_well_formed():
    result = inspect_file(OCelot_MESH)
    assert result["format"] == "UMSKIN1"
    assert result["bone_count"] == 26
    assert result["vertex_count"] > 6000
    assert result["triangle_count"] > 3000
    assert result["weights_normalized"] is True
    assert result["positive_influence_counts"] == [1]
    assert 0.0 <= result["uv_bounds"]["min"][0] <= result["uv_bounds"]["max"][0] <= 1.0
    assert 0.0 <= result["uv_bounds"]["min"][1] <= result["uv_bounds"]["max"][1] <= 1.0


def test_umskin1_rejects_truncation():
    with pytest.raises(UMSKINError):
        inspect_umskin1(OCelot_MESH.read_bytes()[:-1])
