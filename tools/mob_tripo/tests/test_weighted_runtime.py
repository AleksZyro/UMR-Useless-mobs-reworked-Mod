import hashlib
import json
from dataclasses import replace
from pathlib import Path
import subprocess
import sys

import numpy as np
import pytest

from tools.mob_tripo.exact_mesh_to_bbmodel import validate_document
from tools.mob_tripo.weighted_runtime import (
    RIG_SPECS,
    RigSpec,
    build_report,
    build_weighted_rig,
    decode_umskin1,
    encode_umskin1,
    export_weighted,
)
from tools.mob_tripo.rigged_glb import PreflightError, VerifiedSkin
from tools.mob_tripo.weighted_runtime_to_bbmodel import build_document


def test_weighted_bbmodel_converter_is_directly_invokable_from_project_root():
    script = Path("tools/mob_tripo/weighted_runtime_to_bbmodel.py")
    result = subprocess.run(
        [sys.executable, str(script), "--help"],
        cwd=Path(__file__).resolve().parents[3],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert "rooted_husk" in result.stdout


def test_weighted_runtime_exporter_is_directly_invokable_from_project_root():
    script = Path("tools/mob_tripo/weighted_runtime.py")
    result = subprocess.run(
        [sys.executable, str(script), "--help"],
        cwd=Path(__file__).resolve().parents[3],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert "rooted_husk" in result.stdout


@pytest.fixture(scope="module")
def rooted_husk_rig():
    return build_weighted_rig("rooted_husk")


@pytest.fixture(scope="module")
def ocelot_rig():
    return build_weighted_rig("ocelot")


def _influence(rig, bone_name):
    bone_index = rig.bone_names.index(bone_name)
    return np.any(
        (rig.bone_indices == bone_index) & (rig.weights > 1.0e-6),
        axis=1,
    )


def _assert_disjoint(rig, first, second):
    assert not np.any(_influence(rig, first) & _influence(rig, second))


def _assert_single_owner(rig, bone_name):
    mask = rig.bone_indices[:, 0] == rig.bone_names.index(bone_name)
    assert np.any(mask), f"No vertices are owned by {bone_name}"
    np.testing.assert_allclose(rig.weights[mask, 0], 1.0, atol=1.0e-6)
    np.testing.assert_allclose(rig.weights[mask, 1:], 0.0, atol=1.0e-6)


def test_rooted_husk_has_independent_limbs_hands_head_and_axe_anchor():
    names = tuple(bone.name for bone in RIG_SPECS["rooted_husk"].bones)

    assert names == (
        "root",
        "pelvis",
        "spine_lower",
        "chest",
        "neck",
        "head",
        "upper_arm_left",
        "lower_arm_left",
        "hand_left",
        "upper_arm_right",
        "lower_arm_right",
        "hand_right",
        "axe_anchor",
        "thigh_left",
        "shin_left",
        "foot_left",
        "thigh_right",
        "shin_right",
        "foot_right",
    )


def test_ocelot_has_four_independent_leg_chains_and_two_ears():
    names = tuple(bone.name for bone in RIG_SPECS["ocelot"].bones)

    assert names == (
        "root",
        "pelvis",
        "spine_mid",
        "chest",
        "neck",
        "head",
        "jaw",
        "ear_left",
        "ear_right",
        "front_upper_left",
        "front_lower_left",
        "front_paw_left",
        "front_upper_right",
        "front_lower_right",
        "front_paw_right",
        "hind_thigh_left",
        "hind_shin_left",
        "hind_paw_left",
        "hind_thigh_right",
        "hind_shin_right",
        "hind_paw_right",
        "tail_base",
        "tail_mid",
        "tail_tip",
    )


def test_every_vertex_has_normalized_finite_weights(rooted_husk_rig, ocelot_rig):
    for rig in (rooted_husk_rig, ocelot_rig):
        assert rig.weights.shape == (len(rig.positions), 4)
        assert rig.bone_indices.shape == (len(rig.positions), 4)
        assert np.isfinite(rig.weights).all()
        assert (rig.weights >= 0.0).all()
        np.testing.assert_allclose(rig.weights.sum(axis=1), 1.0, atol=1.0e-6)


def test_ocelot_limbs_ears_and_paws_do_not_cross_ownership(ocelot_rig):
    _assert_disjoint(ocelot_rig, "ear_left", "ear_right")
    _assert_disjoint(ocelot_rig, "front_upper_left", "front_upper_right")
    _assert_disjoint(ocelot_rig, "hind_thigh_left", "hind_thigh_right")
    _assert_disjoint(ocelot_rig, "front_upper_left", "hind_thigh_left")
    _assert_disjoint(ocelot_rig, "front_upper_right", "hind_thigh_right")
    for paw in (
        "front_paw_left",
        "front_paw_right",
        "hind_paw_left",
        "hind_paw_right",
    ):
        _assert_single_owner(ocelot_rig, paw)


def test_ocelot_jaw_ears_and_tail_are_effective_independent_bones(ocelot_rig):
    assert np.count_nonzero(_influence(ocelot_rig, "jaw")) >= 100
    _assert_single_owner(ocelot_rig, "jaw")
    _assert_disjoint(ocelot_rig, "jaw", "head")
    for bone_name in ("ear_left", "ear_right", "tail_base", "tail_mid", "tail_tip"):
        assert np.any(_influence(ocelot_rig, bone_name)), bone_name


def test_husk_axe_anchor_has_no_body_geometry(rooted_husk_rig):
    assert not np.any(_influence(rooted_husk_rig, "axe_anchor"))


def test_husk_limbs_hands_and_head_do_not_cross_ownership(rooted_husk_rig):
    _assert_disjoint(rooted_husk_rig, "upper_arm_left", "upper_arm_right")
    _assert_disjoint(rooted_husk_rig, "thigh_left", "thigh_right")
    _assert_disjoint(rooted_husk_rig, "head", "chest")
    _assert_disjoint(rooted_husk_rig, "head", "neck")
    _assert_single_owner(rooted_husk_rig, "head")
    _assert_single_owner(rooted_husk_rig, "hand_left")
    _assert_single_owner(rooted_husk_rig, "hand_right")


def test_umskin1_round_trip_is_deterministic(ocelot_rig):
    first = encode_umskin1(ocelot_rig)
    second = encode_umskin1(build_weighted_rig("ocelot"))

    assert first == second
    assert first.startswith(b"UMSKIN1\0")
    decoded = decode_umskin1(first)
    assert decoded.bone_names == ocelot_rig.bone_names
    np.testing.assert_array_equal(decoded.triangles, ocelot_rig.triangles)
    np.testing.assert_array_equal(decoded.bone_indices, ocelot_rig.bone_indices)
    np.testing.assert_allclose(decoded.positions, ocelot_rig.positions, atol=1.0e-6)
    np.testing.assert_allclose(decoded.uvs, ocelot_rig.uvs, atol=1.0e-6)
    np.testing.assert_allclose(decoded.weights, ocelot_rig.weights, atol=1.0e-6)


@pytest.mark.parametrize(
    ("fixture_name", "expected_triangles"),
    (("rooted_husk_rig", 95854), ("ocelot_rig", 101058)),
)
def test_export_preserves_source_surface_and_uvs(
    request, fixture_name, expected_triangles
):
    rig = request.getfixturevalue(fixture_name)
    report = build_report(rig)

    assert len(rig.triangles) == rig.source_triangles == expected_triangles
    assert report["source_triangles"] == expected_triangles
    assert report["output_triangles"] == expected_triangles
    assert report["discarded_triangles"] == 0
    assert report["uv_sha256"] == hashlib.sha256(rig.uvs.tobytes()).hexdigest()


def test_blockbench_qa_uses_same_hierarchy_pivots_and_vertex_weights(ocelot_rig):
    source_vertices = ocelot_rig.triangles[0]
    tiny_rig = replace(
        ocelot_rig,
        positions=ocelot_rig.positions[source_vertices],
        uvs=ocelot_rig.uvs[source_vertices],
        bone_indices=ocelot_rig.bone_indices[source_vertices],
        weights=ocelot_rig.weights[source_vertices],
        triangles=np.asarray(((0, 1, 2),), dtype=np.int32),
        source_triangles=1,
    )
    texture = Path(
        "src/main/resources/assets/usless_mobs/textures/entity/custom3d/exact/ocelot.png"
    )

    document = build_document(tiny_rig, texture)
    stats = validate_document(document)

    assert stats == {"meshes": 1, "bones": 24, "vertices": 3, "triangles": 1}
    assert document["meta"]["umr_weighted_rig"] == build_report(tiny_rig)
    bone_names = {
        element["name"]
        for element in document["elements"]
        if element.get("type") == "armature_bone"
    }
    assert bone_names == set(ocelot_rig.bone_names)

    bones = {
        element["name"]: element
        for element in document["elements"]
        if element.get("type") == "armature_bone"
    }
    absolute_origins = []
    for index, name in enumerate(ocelot_rig.bone_names):
        local = np.asarray(bones[name]["origin"], dtype=np.float64)
        parent = ocelot_rig.parents[index]
        absolute = local if parent < 0 else absolute_origins[parent] + local
        absolute_origins.append(absolute)
        expected = np.asarray(
            (
                ocelot_rig.pivots[index, 0],
                24.0 - ocelot_rig.pivots[index, 1],
                ocelot_rig.pivots[index, 2],
            )
        )
        np.testing.assert_allclose(absolute, expected, atol=1.0e-6)


def test_weighted_export_writes_matching_mesh_and_report(tmp_path, ocelot_rig):
    mesh_path = tmp_path / "ocelot.skinmesh"
    report_path = tmp_path / "ocelot.report.json"

    report = export_weighted("ocelot", mesh_path, report_path)

    assert decode_umskin1(mesh_path.read_bytes()).bone_names == ocelot_rig.bone_names
    assert json.loads(report_path.read_text(encoding="utf-8")) == report
    assert report["output_triangles"] == 101058


def test_approved_legacy_specs_mark_heuristic_fallback_explicitly():
    assert RIG_SPECS["rooted_husk"].allow_heuristic_fallback is True
    assert RIG_SPECS["ocelot"].allow_heuristic_fallback is True
    assert RIG_SPECS["rooted_husk"].rigged_source is None
    assert RIG_SPECS["ocelot"].rigged_source is None


def test_new_spec_without_verified_skin_or_explicit_fallback_is_rejected(monkeypatch):
    locked = RigSpec(
        source=Path("candidate.glb"),
        front_axis="-Z",
        fit_axis=1,
        fit_span=24.0,
        bones=RIG_SPECS["rooted_husk"].bones,
    )
    monkeypatch.setitem(RIG_SPECS, "locked_candidate", locked)
    build_weighted_rig.cache_clear()
    try:
        with pytest.raises(ValueError, match="heuristic fallback is not approved"):
            build_weighted_rig("locked_candidate")
    finally:
        build_weighted_rig.cache_clear()


def test_verified_skin_is_preflighted_before_legacy_classifier(monkeypatch):
    verified = RigSpec(
        source=Path("visual-source.glb"),
        rigged_source=Path("rigged-source.glb"),
        front_axis="-Z",
        fit_axis=1,
        fit_span=24.0,
        bones=RIG_SPECS["rooted_husk"].bones,
    )
    monkeypatch.setitem(RIG_SPECS, "verified_candidate", verified)
    build_weighted_rig.cache_clear()

    def reject_candidate(*args, **kwargs):
        raise PreflightError("verified skin rejected")

    monkeypatch.setattr(
        "tools.mob_tripo.weighted_runtime.load_verified_skin", reject_candidate
    )
    try:
        with pytest.raises(PreflightError, match="verified skin rejected"):
            build_weighted_rig("verified_candidate")
    finally:
        build_weighted_rig.cache_clear()


def test_verified_skin_weights_are_used_without_loading_legacy_mesh(monkeypatch):
    contract = RIG_SPECS["rooted_husk"]
    verified = RigSpec(
        source=Path("must-not-load.glb"),
        rigged_source=Path("approved-rig.glb"),
        front_axis="-Z",
        fit_axis=1,
        fit_span=24.0,
        bones=contract.bones,
    )
    monkeypatch.setitem(RIG_SPECS, "verified_success", verified)
    names = tuple(bone.name for bone in contract.bones)
    parents = tuple(-1 if bone.parent is None else names.index(bone.parent) for bone in contract.bones)
    authored = VerifiedSkin(
        bone_names=names,
        parents=parents,
        bind_positions=np.asarray(
            [[index * 0.01, index * 0.02, index * 0.03] for index in range(len(names))],
            dtype=np.float32,
        ),
        positions=np.asarray(
            [[0.0, 0.0, 0.0], [1.0, 2.0, 0.5], [-1.0, 1.0, -0.5]],
            dtype=np.float32,
        ),
        uvs=np.asarray([[0.0, 0.0], [1.0, 0.0], [0.0, 1.0]], dtype=np.float32),
        triangles=np.asarray([[0, 1, 2]], dtype=np.int32),
        bone_indices=np.asarray([[0, 1, 0, 0]] * 3, dtype=np.uint8),
        weights=np.asarray([[0.75, 0.25, 0.0, 0.0]] * 3, dtype=np.float32),
    )
    monkeypatch.setattr(
        "tools.mob_tripo.weighted_runtime.load_verified_skin",
        lambda path: authored,
    )
    monkeypatch.setattr(
        "tools.mob_tripo.weighted_runtime.load_glb",
        lambda path: pytest.fail("legacy mesh loader must not run"),
    )
    build_weighted_rig.cache_clear()
    try:
        rig = build_weighted_rig("verified_success")
    finally:
        build_weighted_rig.cache_clear()

    assert rig.weight_source == "verified_glb_skin"
    np.testing.assert_array_equal(rig.bone_indices, authored.bone_indices)
    np.testing.assert_array_equal(rig.weights, authored.weights)
    assert rig.source_triangles == 1
