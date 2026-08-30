import json
from pathlib import Path

import numpy as np

from tools.mob_tripo.bbmodel_weighted_runtime import load_weighted_bbmodel
from tools.mob_tripo.weighted_runtime import decode_umskin1, encode_umskin1


def test_weighted_bbmodel_import_preserves_hierarchy_geometry_uvs_and_weights(tmp_path: Path):
    mesh_uuid = "abcdef00-0000-0000-0000-000000000000"
    vertices = {
        "v0": [0.0, 24.0, 0.0],
        "v1": [1.0, 24.0, 0.0],
        "v2": [0.0, 23.0, 0.0],
    }
    document = {
        "resolution": {"width": 16, "height": 16},
        "elements": [
            {
                "type": "mesh",
                "uuid": mesh_uuid,
                "vertices": vertices,
                "faces": {
                    "face": {
                        "vertices": ["v0", "v1", "v2"],
                        "uv": {"v0": [0, 0], "v1": [16, 0], "v2": [0, 16]},
                    }
                },
            },
            {
                "type": "armature_bone",
                "name": "root",
                "uuid": "root-id",
                "origin": [0.0, 24.0, 0.0],
                "children": ["body-id"],
                "vertex_weights": {},
            },
            {
                "type": "armature_bone",
                "name": "body",
                "uuid": "body-id",
                "origin": [0.5, 23.5, 0.0],
                "children": [],
                "vertex_weights": {
                    "abcdef:v0": 1.0,
                    "abcdef:v1": 1.0,
                    "abcdef:v2": 1.0,
                },
            },
        ],
    }
    source = tmp_path / "weighted.bbmodel"
    source.write_text(json.dumps(document), encoding="utf-8")

    rig = load_weighted_bbmodel(source, "test_mob")
    decoded = decode_umskin1(encode_umskin1(rig))

    assert decoded.bone_names == ("root", "body")
    assert decoded.parents == (-1, 0)
    np.testing.assert_allclose(decoded.pivots[1], [0.5, 0.5, 0.0])
    np.testing.assert_allclose(decoded.positions, [[0, 0, 0], [1, 0, 0], [0, 1, 0]])
    np.testing.assert_allclose(decoded.uvs, [[0, 0], [1, 0], [0, 1]])
    np.testing.assert_array_equal(decoded.triangles, [[0, 1, 2]])
    np.testing.assert_array_equal(decoded.bone_indices[:, 0], [1, 1, 1])
    np.testing.assert_allclose(decoded.weights[:, 0], [1, 1, 1])


def test_weighted_bbmodel_import_rejects_missing_vertex_influences(tmp_path: Path):
    document = {
        "resolution": {"width": 16, "height": 16},
        "elements": [
            {
                "type": "mesh",
                "uuid": "abcdef00-0000-0000-0000-000000000000",
                "vertices": {"v0": [0, 24, 0], "v1": [1, 24, 0], "v2": [0, 23, 0]},
                "faces": {
                    "f": {
                        "vertices": ["v0", "v1", "v2"],
                        "uv": {"v0": [0, 0], "v1": [16, 0], "v2": [0, 16]},
                    }
                },
            },
            {
                "type": "armature_bone",
                "name": "root",
                "uuid": "root-id",
                "origin": [0, 24, 0],
                "children": [],
                "vertex_weights": {},
            },
        ],
    }
    source = tmp_path / "broken.bbmodel"
    source.write_text(json.dumps(document), encoding="utf-8")

    try:
        load_weighted_bbmodel(source, "broken")
    except ValueError as exception:
        assert "influence" in str(exception).lower()
    else:
        raise AssertionError("unweighted vertices must be rejected")
