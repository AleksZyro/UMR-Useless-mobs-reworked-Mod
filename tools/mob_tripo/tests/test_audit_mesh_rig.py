from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import tempfile


SCRIPT = Path(__file__).resolve().parents[2] / "skills/minecraft-tripo-rigging/scripts/audit_mesh_rig.py"
SPEC = importlib.util.spec_from_file_location("audit_mesh_rig", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(MODULE)


def _mesh(name: str, uuid: str, shared: tuple[float, float, float]):
    return {
        "name": name,
        "uuid": uuid,
        "type": "mesh",
        "vertices": {"a": list(shared), "b": [1, 0, 0], "c": [0, 1, 0]},
        "faces": {"face": {"vertices": ["a", "b", "c"]}},
    }


def test_nested_blockbench_groups_assign_one_owner_and_require_explicit_seams():
    document = {
        "elements": [_mesh("body_surface", "body-element", (0, 0, 0)), _mesh("arm_surface", "arm-element", (0, 0, 0))],
        "outliner": [{
            "name": "root", "uuid": "root", "children": [{
                "name": "body", "uuid": "body", "children": ["body-element", {
                    "name": "right_arm", "uuid": "right-arm", "children": ["arm-element"],
                }],
            }],
        }],
    }
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp) / "rig.bbmodel"
        path.write_text(json.dumps(document), encoding="utf-8")
        unsafe, faces = MODULE.audit(path, set())
        assert faces == 2
        assert unsafe == [("body", "right_arm", 3)]
        safe, _ = MODULE.audit(path, {("body", "right_arm")})
        assert safe == []


def test_uuid_only_outliner_nodes_resolve_names_from_blockbench_groups():
    document = {
        "elements": [
            _mesh("body_surface", "body-element", (0, 0, 0)),
            _mesh("leg_surface", "leg-element", (0, 0, 0)),
        ],
        "groups": [
            {"name": "root", "uuid": "root-group"},
            {"name": "body", "uuid": "body-group"},
            {"name": "leg_front_left", "uuid": "leg-group"},
        ],
        "outliner": [{
            "uuid": "root-group", "children": [{
                "uuid": "body-group", "children": [
                    "body-element",
                    {"uuid": "leg-group", "children": ["leg-element"]},
                ],
            }],
        }],
    }
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp) / "uuid-groups.bbmodel"
        path.write_text(json.dumps(document), encoding="utf-8")
        unsafe, faces = MODULE.audit(path, set())
        assert faces == 2
        assert unsafe == [("body", "leg_front_left", 3)]


def test_weighted_armature_mesh_is_audited_by_vertex_weights():
    mesh = _mesh("weighted_surface", "mesh-uuid", (0, 0, 0))
    prefix = "mesh-u:"
    document = {
        "elements": [
            mesh,
            {
                "name": "rig", "uuid": "armature-uuid", "type": "armature",
                "children": ["mesh-uuid", "body-bone"],
            },
            {
                "name": "body", "uuid": "body-bone", "type": "armature_bone",
                "children": ["arm-bone"],
                "origin": [0, 0, 0],
                "vertex_weights": {
                    prefix + "a": 0.5,
                    prefix + "b": 1.0,
                    prefix + "c": 1.0,
                },
            },
            {
                "name": "right_arm", "uuid": "arm-bone", "type": "armature_bone",
                "children": [],
                "origin": [0.5, 0, 0],
                "vertex_weights": {prefix + "a": 0.5},
            },
        ],
        "outliner": [{
            "uuid": "armature-uuid", "isOpen": True,
            "children": ["mesh-uuid", {
                "uuid": "body-bone", "isOpen": True,
                "children": [{"uuid": "arm-bone", "isOpen": True, "children": []}],
            }],
        }],
    }
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp) / "weighted.bbmodel"
        path.write_text(json.dumps(document), encoding="utf-8")
        unsafe, faces = MODULE.audit(path, set())
        assert faces == 1
        assert unsafe == []


def test_weighted_armature_treats_nested_blockbench_origins_as_absolute_coordinates():
    mesh = _mesh("weighted_surface", "mesh-uuid", (0, 0, 0))
    document = {
        "elements": [
            mesh,
            {
                "name": "rig", "uuid": "armature-uuid", "type": "armature",
                "children": ["mesh-uuid", "root-bone"],
            },
            {
                "name": "root", "uuid": "root-bone", "type": "armature_bone",
                "children": ["child-bone"], "origin": [1, 0, 0],
                "vertex_weights": {"mesh-u:a": 1.0, "mesh-u:b": 1.0, "mesh-u:c": 1.0},
            },
            {
                "name": "wing_tip", "uuid": "child-bone", "type": "armature_bone",
                "children": [], "origin": [1, 0, 0], "vertex_weights": {},
            },
        ],
        "outliner": [],
    }
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp) / "absolute-pivots.bbmodel"
        path.write_text(json.dumps(document), encoding="utf-8")
        unsafe, faces = MODULE.audit(path, set())
        assert faces == 1
        assert unsafe == []


def test_weighted_armature_rejects_unnormalized_vertex_weights():
    mesh = _mesh("weighted_surface", "mesh-uuid", (0, 0, 0))
    document = {
        "elements": [
            mesh,
            {"name": "rig", "uuid": "armature-uuid", "type": "armature", "children": ["mesh-uuid", "body-bone"]},
            {
                "name": "body", "uuid": "body-bone", "type": "armature_bone", "children": [],
                "origin": [0, 0, 0],
                "vertex_weights": {"mesh-u:a": 0.25, "mesh-u:b": 1.0, "mesh-u:c": 1.0},
            },
        ],
        "outliner": [{"uuid": "armature-uuid", "isOpen": True, "children": ["mesh-uuid"]}],
    }
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp) / "broken-weighted.bbmodel"
        path.write_text(json.dumps(document), encoding="utf-8")
        try:
            MODULE.audit(path, set())
        except ValueError as exc:
            assert "normalized armature weights" in str(exc)
        else:
            raise AssertionError("unnormalized weighted mesh was accepted")


def test_weighted_armature_rejects_absolute_pivot_outside_mesh_bounds():
    mesh = _mesh("weighted_surface", "mesh-uuid", (0, 0, 0))
    document = {
        "elements": [
            mesh,
            {
                "name": "rig", "uuid": "armature-uuid", "type": "armature",
                "children": ["mesh-uuid", "root-bone"],
            },
            {
                "name": "root", "uuid": "root-bone", "type": "armature_bone",
                "children": ["child-bone"], "origin": [0, 0, 0],
                "vertex_weights": {"mesh-u:a": 1.0, "mesh-u:b": 1.0, "mesh-u:c": 1.0},
            },
            {
                "name": "floating_child", "uuid": "child-bone", "type": "armature_bone",
                "children": [], "origin": [20, 0, 0], "vertex_weights": {},
            },
        ],
        "outliner": [],
    }
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp) / "floating-pivot.bbmodel"
        path.write_text(json.dumps(document), encoding="utf-8")
        try:
            MODULE.audit(path, set())
        except ValueError as exc:
            assert "pivot outside mesh bounds" in str(exc)
        else:
            raise AssertionError("floating armature pivot was accepted")
