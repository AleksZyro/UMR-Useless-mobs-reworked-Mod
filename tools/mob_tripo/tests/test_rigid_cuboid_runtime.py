import json
from pathlib import Path

import numpy as np
import pytest

from tools.mob_tripo.rigid_cuboid_runtime import (
    ROOTED_HUSK_BONES,
    build_grouped_bbmodel,
    classify_rooted_husk,
    embedded_texture,
    load_rigid_cuboid_bbmodel,
)
from tools.mob_tripo.weighted_runtime import decode_umskin1, encode_umskin1


ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "Modelle/Exports/rooted_husk_v1/blockbench/rooted_husk Tripo Cubes.bbmodel"


@pytest.mark.parametrize("horizontal_scale,vertical_scale", [(1.0, 1.0), (1.2, 1.3)])
def test_recentering_preserves_joint_and_empty_hand_anchor_offsets(tmp_path, horizontal_scale, vertical_scale):
    """Moving a source and all its pivots must not change the exported rig."""
    faces = {name: {"texture": 0, "uv": [0, 0, 4, 4]}
             for name in ("north", "south", "east", "west", "up", "down")}
    document = {"resolution": {"width": 16, "height": 16}, "elements": [
        {"type": "cube", "from": [-2, 4, -1], "to": [2, 8, 1],
         "rig_bone": "arm", "faces": faces}
    ]}
    bones = (("root", None, (0, 24, 0)), ("arm", "root", (0, 16, 0)),
             ("item_anchor", "arm", (0, 20, -1)))
    source = tmp_path / "rig.bbmodel"
    source.write_text(json.dumps(document))
    baseline = load_rigid_cuboid_bbmodel(source, "probe", bones, lambda _: "arm",
                                         horizontal_scale=horizontal_scale, vertical_scale=vertical_scale)
    shift = np.array([7.5, 0.0, -3.25])
    for cube in document["elements"]:
        cube["from"] = (np.array(cube["from"]) + shift).tolist()
        cube["to"] = (np.array(cube["to"]) + shift).tolist()
    moved_bones = tuple((name, parent, tuple(np.array(pivot) + shift)) for name, parent, pivot in bones)
    source.write_text(json.dumps(document))
    translated = load_rigid_cuboid_bbmodel(source, "probe", moved_bones, lambda _: "arm",
                                           horizontal_scale=horizontal_scale, vertical_scale=vertical_scale)
    np.testing.assert_allclose(translated.positions, baseline.positions, atol=1e-6)
    np.testing.assert_allclose(translated.pivots, baseline.pivots, atol=1e-6)
    np.testing.assert_array_equal(translated.uvs, baseline.uvs)
    np.testing.assert_array_equal(translated.bone_indices, baseline.bone_indices)


def test_rooted_husk_cuboids_are_hard_split_into_anatomical_bones():
    rig = load_rigid_cuboid_bbmodel(
        SOURCE, "rooted_husk", ROOTED_HUSK_BONES, classify_rooted_husk,
        horizontal_scale=1.2, vertical_scale=1.3,
    )
    decoded = decode_umskin1(encode_umskin1(rig))

    assert decoded.bone_names == tuple(bone[0] for bone in ROOTED_HUSK_BONES)
    assert len(decoded.positions) == 645 * 6 * 4
    assert len(decoded.triangles) == 645 * 6 * 2
    np.testing.assert_allclose(decoded.weights[:, 0], 1.0)
    np.testing.assert_allclose(decoded.weights[:, 1:], 0.0)
    assert set(decoded.bone_indices[:, 0]) >= {
        decoded.bone_names.index("head"),
        decoded.bone_names.index("upper_arm_left"),
        decoded.bone_names.index("hand_right"),
        decoded.bone_names.index("thigh_left"),
        decoded.bone_names.index("foot_right"),
    }
    np.testing.assert_allclose(decoded.positions.min(axis=0), [-7.8, -7.2, -4.2], atol=1e-5)
    np.testing.assert_allclose(decoded.positions.max(axis=0), [7.8, 24.0, 4.2], atol=1e-5)


def test_rooted_husk_rigid_pilot_extracts_the_reviewed_palette_png():
    payload = embedded_texture(SOURCE)
    assert payload.startswith(b"\x89PNG\r\n\x1a\n")
    assert len(payload) > 100


def test_blockbench_qa_project_exposes_the_same_rigid_hierarchy(tmp_path: Path):
    output = tmp_path / "qa.bbmodel"
    build_grouped_bbmodel(SOURCE, output, ROOTED_HUSK_BONES, classify_rooted_husk)
    document = json.loads(output.read_text(encoding="utf-8"))

    def flatten(group):
        yield group
        for child in group["children"]:
            if isinstance(child, dict):
                yield from flatten(child)

    groups = list(flatten(document["outliner"][0]))
    assert [group["name"] for group in groups] == [bone[0] for bone in ROOTED_HUSK_BONES]
    assigned = [child for group in groups for child in group["children"] if isinstance(child, str)]
    assert len(assigned) == 645
    assert len(set(assigned)) == 645


def test_source_uses_small_rigid_cuboids_instead_of_a_stretching_skin():
    document = json.loads(SOURCE.read_text(encoding="utf-8"))
    cubes = [element for element in document["elements"] if element.get("type") == "cube"]
    assert cubes
    sizes = np.asarray(
        [np.asarray(cube["to"], dtype=float) - np.asarray(cube["from"], dtype=float) for cube in cubes]
    )
    assert np.all(sizes > 0.0)
    np.testing.assert_array_less(sizes.max(axis=0), [5.0, 3.0, 4.0])
    assert np.count_nonzero(np.all(sizes == [1.0, 1.0, 1.0], axis=1)) >= 490


def test_rooted_husk_renderer_uses_the_minecraft_native_palette():
    source = (ROOT / "src/main/java/com/Momik/usless_mobs/client/RootedHuskRenderer.java").read_text()
    layers = (ROOT / "src/main/java/com/Momik/usless_mobs/client/CustomMobModelLayers.java").read_text()
    assert "ROOTED_HUSK_MINECRAFT_NATIVE_TEXTURE" in source
    assert 'texture("textures/entity/custom3d/minecraft_native/rooted_husk.png")' in layers
