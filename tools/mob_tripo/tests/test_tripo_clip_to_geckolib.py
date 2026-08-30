import json
import math
from pathlib import Path

import pytest

from tools.mob_tripo.tripo_clip_to_geckolib import (
    ClipConversionError,
    convert_clip,
    convert_glb_clip,
    load_attachment_contracts,
    quaternion_to_euler_xyz_degrees,
    validate_attachment_hierarchies,
)
from tools.mob_tripo.weighted_runtime import RIG_SPECS
from tools.mob_tripo.tests.test_rigged_glb import _write_glb


def _rotation_x(degrees: float) -> list[float]:
    half = math.radians(degrees) / 2.0
    return [math.sin(half), 0.0, 0.0, math.cos(half)]


def test_quaternion_is_normalized_and_converted_to_xyz_degrees():
    assert quaternion_to_euler_xyz_degrees([0.0, 0.0, 0.0, 2.0]) == pytest.approx(
        [0.0, 0.0, 0.0], abs=1.0e-6
    )
    assert quaternion_to_euler_xyz_degrees(_rotation_x(90.0)) == pytest.approx(
        [90.0, 0.0, 0.0], abs=1.0e-5
    )


def test_converts_mapping_time_scale_loop_and_in_place_root():
    source = {
        "name": "Walk",
        "channels": [
            {
                "bone": "mixamorig:Hips",
                "path": "translation",
                "times": [0.0, 1.0],
                "values": [[2.0, 0.25, -3.0], [8.0, 0.5, 4.0]],
            },
            {
                "bone": "mixamorig:Head",
                "path": "rotation",
                "times": [0.0, 1.0],
                "values": [[0.0, 0.0, 0.0, 1.0], _rotation_x(30.0)],
            },
        ],
    }

    result = convert_clip(
        source,
        bone_mapping={"mixamorig:Hips": "root", "mixamorig:Head": "head"},
        target_bones={"root", "head"},
        animation_name="animation.umr.walk",
        time_scale=0.5,
        loop=True,
        root_bone="root",
    )

    animation = result["animations"]["animation.umr.walk"]
    assert result["format_version"] == "1.8.0"
    assert animation["loop"] is True
    assert animation["animation_length"] == 0.5
    assert animation["bones"]["root"]["position"] == {
        "0.0": {"vector": [0.0, 0.25, 0.0]},
        "0.5": {"vector": [0.0, 0.5, 0.0]},
    }
    assert animation["bones"]["head"]["rotation"]["0.5"]["vector"] == pytest.approx(
        [30.0, 0.0, 0.0], abs=1.0e-5
    )


def test_rejects_unknown_mapping_missing_target_and_invalid_samples():
    channel = {
        "name": "Idle",
        "channels": [
            {
                "bone": "Unknown",
                "path": "rotation",
                "times": [0.0],
                "values": [[0.0, 0.0, 0.0, 1.0]],
            }
        ],
    }
    with pytest.raises(ClipConversionError, match="mapping"):
        convert_clip(channel, bone_mapping={}, target_bones={"root"})
    with pytest.raises(ClipConversionError, match="target bone"):
        convert_clip(
            channel,
            bone_mapping={"Unknown": "missing"},
            target_bones={"root"},
        )

    channel["channels"][0]["bone"] = "Root"
    channel["channels"][0]["times"] = [0.0, 1.0]
    with pytest.raises(ClipConversionError, match="sample count"):
        convert_clip(
            channel,
            bone_mapping={"Root": "root"},
            target_bones={"root"},
        )


def test_attachment_contracts_cover_weapon_hands_bite_particles_and_projectile():
    path = Path("Modelle/Exports/model_qa/attachment_contracts.json")
    document = load_attachment_contracts(path)

    kinds = {
        attachment["kind"]
        for contract in document["contracts"].values()
        for attachment in contract["attachments"]
    }
    assert {
        "held_item",
        "hand",
        "bite",
        "particle_origin",
        "projectile_origin",
    } <= kinds
    assert document["contracts"]["rooted_husk"]["attachments"][-1] == {
        "id": "axe",
        "kind": "held_item",
        "bone": "axe_anchor",
        "parent": "hand_right",
        "translation": [0.0, 0.0, 0.0],
        "rotation": [0.0, 0.0, 0.0],
    }


def test_attachment_loader_rejects_duplicates_and_invalid_vectors(tmp_path: Path):
    path = tmp_path / "contracts.json"
    path.write_text(
        json.dumps(
            {
                "schema_version": 1,
                "contracts": {
                    "mob": {
                        "attachments": [
                            {
                                "id": "hand",
                                "kind": "hand",
                                "bone": "hand_right",
                                "translation": [0, 0],
                                "rotation": [0, 0, 0],
                            },
                            {
                                "id": "hand",
                                "kind": "hand",
                                "bone": "hand_left",
                                "translation": [0, 0, 0],
                                "rotation": [0, 0, 0],
                            },
                        ]
                    }
                },
            }
        ),
        encoding="utf-8",
    )

    with pytest.raises(ClipConversionError, match="translation|duplicate"):
        load_attachment_contracts(path)


def test_pilot_attachment_contracts_match_the_authored_rig_hierarchies():
    document = load_attachment_contracts(
        Path("Modelle/Exports/model_qa/attachment_contracts.json")
    )
    hierarchies = {
        "rooted_husk": {
            bone.name: bone.parent for bone in RIG_SPECS["rooted_husk"].bones
        },
        "living_ocelot": {
            bone.name: bone.parent for bone in RIG_SPECS["ocelot"].bones
        },
    }

    validate_attachment_hierarchies(document, hierarchies)


def test_attachment_hierarchy_rejects_missing_bones_and_wrong_parents():
    document = {
        "schema_version": 1,
        "contracts": {
            "mob": {
                "attachments": [
                    {
                        "id": "weapon",
                        "kind": "held_item",
                        "bone": "axe_anchor",
                        "parent": "wrong_hand",
                        "translation": [0.0, 0.0, 0.0],
                        "rotation": [0.0, 0.0, 0.0],
                    }
                ]
            }
        },
    }
    hierarchy = {
        "mob": {"root": None, "hand_right": "root", "axe_anchor": "hand_right"}
    }

    with pytest.raises(ClipConversionError, match="parent mismatch"):
        validate_attachment_hierarchies(document, hierarchy)

    document["contracts"]["mob"]["attachments"][0]["bone"] = "missing_anchor"
    with pytest.raises(ClipConversionError, match="missing bone"):
        validate_attachment_hierarchies(document, hierarchy)


def test_reads_validated_glb_clip_and_maps_it_to_geckolib(tmp_path: Path):
    result = convert_glb_clip(
        _write_glb(tmp_path / "animated.glb", clip_name="idle"),
        clip_name="idle",
        bone_mapping={"head": "head"},
        target_bones={"head"},
        animation_name="animation.umr.idle",
        loop=True,
    )

    animation = result["animations"]["animation.umr.idle"]
    assert animation["loop"] is True
    assert animation["animation_length"] == 1.0
    assert set(animation["bones"]) == {"head"}
    assert animation["bones"]["head"]["rotation"]["0.0"]["vector"] == [
        0.0,
        0.0,
        0.0,
    ]


def test_rejects_unknown_glb_clip(tmp_path: Path):
    with pytest.raises(ClipConversionError, match="clip"):
        convert_glb_clip(
            _write_glb(tmp_path / "animated.glb", clip_name="walk"),
            clip_name="idle",
            bone_mapping={"head": "head"},
            target_bones={"head"},
        )
