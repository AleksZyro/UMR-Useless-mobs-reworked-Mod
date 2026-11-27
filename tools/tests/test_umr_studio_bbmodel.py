from pathlib import Path

import pytest

from tools.umr_studio.inspect_bbmodel import BBModelError, inspect_file


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "Modelle/Exports/ocelot_v2/minecraft_native/ocelot Minecraft Native Cuboid Source.bbmodel"
QA_SOURCE = ROOT / "Modelle/Exports/ocelot_v2/minecraft_native/ocelot Minecraft Native Rigid Rig QA Refined.bbmodel"


def test_native_ocelot_bbmodel_contract_is_dependency_free():
    result = inspect_file(SOURCE)
    assert result["element_count"] == 261
    # The empty runtime root has no cuboid owner; UMSKIN1 adds that root later.
    assert result["rig_bone_count"] == 25
    assert result["resolution"] == {"width": 64, "height": 64}
    assert result["texture_dimensions"] == {"width": 64, "height": 64}
    assert result["uv_bounds"]["min"] == [2.0, 2.0]
    assert result["animation_count"] == 0


def test_grouped_native_qa_bbmodel_keeps_the_same_mesh_contract():
    result = inspect_file(QA_SOURCE)
    assert result["element_count"] == 261
    assert result["rig_bone_count"] == 25
    assert result["outliner_groups"] >= 26


def test_bbmodel_rejects_missing_file_as_a_real_error():
    with pytest.raises(FileNotFoundError):
        inspect_file(SOURCE.with_name("missing.bbmodel"))
