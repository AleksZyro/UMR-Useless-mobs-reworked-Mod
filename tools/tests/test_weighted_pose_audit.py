import math

import numpy as np
from pathlib import Path

from tools.mob_tripo.weighted_pose_audit import audit_pose, rigidify_component_weights
from tools.mob_tripo.weighted_runtime import DecodedWeightedRig, decode_umskin1


ROOT = Path(__file__).resolve().parents[2]
WEIGHTED_ROOT = ROOT / "src/main/resources/assets/usless_mobs/meshes/entity/custom3d/weighted"


def _rig(bone_indices: np.ndarray, weights: np.ndarray) -> DecodedWeightedRig:
    return DecodedWeightedRig(
        bone_names=("root", "limb"),
        parents=(-1, 0),
        pivots=np.asarray(((0.0, 0.0, 0.0), (1.0, 0.0, 0.0)), dtype=np.float32),
        positions=np.asarray(
            ((1.0, 0.0, 0.0), (2.0, 0.0, 0.0), (1.0, 1.0, 0.0)),
            dtype=np.float32,
        ),
        uvs=np.zeros((3, 2), dtype=np.float32),
        triangles=np.asarray(((0, 1, 2),), dtype=np.uint32),
        bone_indices=bone_indices.astype(np.uint8),
        weights=weights.astype(np.float32),
    )


def test_rigidly_weighted_triangle_keeps_its_shape():
    result = audit_pose(
        _rig(
            np.asarray(((1, 0, 0, 0),) * 3),
            np.asarray(((1.0, 0.0, 0.0, 0.0),) * 3),
        ),
        {"limb": (0.0, 0.0, math.pi / 2.0)},
    )

    assert result.max_edge_stretch_ratio < 1.00001
    assert result.max_edge_compression_ratio < 1.00001
    assert result.collapsed_triangle_fraction == 0.0


def test_incompatible_hard_weights_are_reported_as_severe_deformation():
    result = audit_pose(
        _rig(
            np.asarray(((0, 1, 0, 0), (1, 0, 0, 0), (0, 1, 0, 0))),
            np.asarray(((1.0, 0.0, 0.0, 0.0),) * 3),
        ),
        {"limb": (0.0, 0.0, math.pi / 2.0)},
    )

    assert max(result.max_edge_stretch_ratio, result.max_edge_compression_ratio) >= 1.4
    assert result.severe_edge_fraction > 0.0
    assert result.collapsed_triangle_fraction > 0.0


def test_component_rigidification_keeps_every_connected_surface_on_one_bone():
    source = _rig(
        np.asarray(((0, 1, 0, 0), (1, 0, 0, 0), (0, 1, 0, 0))),
        np.asarray(((1.0, 0.0, 0.0, 0.0),) * 3),
    )

    rigid = rigidify_component_weights(source)
    result = audit_pose(rigid, {"limb": (0.0, 0.0, math.pi / 2.0)})

    assert np.all(rigid.bone_indices[:, 0] == rigid.bone_indices[0, 0])
    assert np.all(rigid.weights[:, 0] == 1.0)
    assert result.max_edge_stretch_ratio < 1.00001
    assert result.collapsed_triangle_fraction == 0.0


def test_component_rigidification_uses_average_ownership_not_one_outlier_vertex():
    source = _rig(
        np.asarray(((0, 1, 0, 0), (0, 1, 0, 0), (1, 0, 0, 0))),
        np.asarray(((0.80, 0.20, 0.0, 0.0), (0.80, 0.20, 0.0, 0.0), (1.0, 0.0, 0.0, 0.0))),
    )

    rigid = rigidify_component_weights(source)

    assert np.all(rigid.bone_indices[:, 0] == 0)


def test_active_voxel_mesh_pieces_cannot_be_split_across_animation_bones():
    for path in sorted(WEIGHTED_ROOT.glob("*.skinmesh")):
        rig = decode_umskin1(path.read_bytes())
        assert np.all(rig.weights[:, 0] == 1.0), path.name
        assert np.all(rig.weights[:, 1:] == 0.0), path.name
        dominant = rig.bone_indices[:, 0]
        assert np.all(dominant[rig.triangles[:, 0]] == dominant[rig.triangles[:, 1]]), path.name
        assert np.all(dominant[rig.triangles[:, 1]] == dominant[rig.triangles[:, 2]]), path.name
        represented = {rig.bone_names[int(value)] for value in np.unique(dominant)}
        assert "body" in represented or "chest" in represented, path.name
        if "head" in rig.bone_names:
            assert "head" in represented, path.name
        visible_bones = {
            name for name in rig.bone_names
            if name != "root" and "anchor" not in name
        }
        assert visible_bones <= represented, path.name
