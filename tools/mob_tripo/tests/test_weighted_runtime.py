import numpy as np
import pytest

from tools.mob_tripo.weighted_runtime import RIG_SPECS, build_weighted_rig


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


def test_husk_limbs_hands_and_head_do_not_cross_ownership(rooted_husk_rig):
    _assert_disjoint(rooted_husk_rig, "upper_arm_left", "upper_arm_right")
    _assert_disjoint(rooted_husk_rig, "thigh_left", "thigh_right")
    _assert_disjoint(rooted_husk_rig, "head", "chest")
    _assert_single_owner(rooted_husk_rig, "hand_left")
    _assert_single_owner(rooted_husk_rig, "hand_right")
