from tools.mob_tripo.weighted_runtime import RIG_SPECS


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
