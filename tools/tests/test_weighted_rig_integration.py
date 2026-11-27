from pathlib import Path
import re

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
JAVA_ROOT = ROOT / "src/main/java/com/Momik/usless_mobs/client"
ENTITY_ROOT = ROOT / "src/main/java/com/Momik/usless_mobs/entity"


def _source(name: str) -> str:
    return (JAVA_ROOT / name).read_text(encoding="utf-8")


def test_weighted_loader_validates_format_and_has_no_inner_loop_allocations():
    source = _source("ExactWeightedMobMesh.java")

    assert "new byte[]{'U', 'M', 'S', 'K', 'I', 'N', '1', 0}" in source
    assert "MAX_INFLUENCES = 4" in source
    assert "Math.abs(weightSum - 1.0F) > 0.0001F" in source
    assert "static ExactWeightedMobMesh load(" in source
    assert "void render(" in source
    assert "int boneIndex(String boneName)" in source
    assert "float[] skinnedVertices" in source
    assert "skinAllVertices(boneMatrices);" in source
    render_loop = source[source.index("for (int triangle = 0;") :]
    assert "new Vector" not in render_loop
    assert "new Matrix" not in render_loop
    assert "skinVertex(" not in render_loop


def test_weighted_pose_has_independent_husk_limbs_ocelot_legs_and_ears():
    source = _source("ExactWeightedRigPose.java")

    for name in (
        "HUSK_UPPER_ARM_LEFT",
        "HUSK_UPPER_ARM_RIGHT",
        "HUSK_THIGH_LEFT",
        "HUSK_THIGH_RIGHT",
        "OCELOT_FRONT_UPPER_LEFT",
        "OCELOT_FRONT_UPPER_RIGHT",
        "OCELOT_HIND_THIGH_LEFT",
        "OCELOT_HIND_THIGH_RIGHT",
        "OCELOT_EAR_LEFT",
        "OCELOT_EAR_RIGHT",
    ):
        assert name in source
    assert "void updateRootedHusk(" in source
    assert "void updateOcelot(" in source
    assert "void applyTo(PoseStack poseStack, int boneIndex)" in source
    assert "Matrix4f[] matrices()" in source


def test_renderers_share_one_weighted_rig_and_husk_item_uses_axe_anchor():
    rig = _source("ExactWeightedRig.java")
    mesh_layer = _source("ExactMobMeshLayer.java")
    item_layer = _source("ExactHeldItemLayer.java")
    husk_renderer = _source("RootedHuskRenderer.java")
    ocelot_renderer = _source("LivingOcelotRenderer.java")
    pose = _source("ExactWeightedRigPose.java")

    assert "static ExactWeightedRig load(" in rig
    assert "void render(" in rig
    assert "void applyAnchor(PoseStack poseStack, String boneName)" in rig
    assert "this.weightedRig.render(" in mesh_layer
    assert 'this.weightedRig.applyAnchor(poseStack, "axe_anchor")' in item_layer
    assert "ExactWeightedRig weightedRig = ExactWeightedRig.load(" in husk_renderer
    assert "ExactWeightedRig weightedRig = ExactWeightedRig.load(" in ocelot_renderer
    assert "weightedRig));" in husk_renderer
    assert "weightedRig));" in ocelot_renderer
    assert "void reset()" in pose


def test_weighted_husk_axe_keeps_the_same_forward_frame_as_the_visible_mesh():
    item_layer = _source("ExactHeldItemLayer.java")

    assert "if (modelYaw != 0F && this.weightedRig == null)" in item_layer
    assert 'this.weightedRig.applyAnchor(poseStack, "axe_anchor")' in item_layer
    assert "boolean weightedHuskGrip" in item_layer
    assert "if (weightedHuskGrip)" in item_layer
    assert "poseStack.translate((leftHand ? -1.0F : 1.0F) / 16.0F, 0.0F, 0.0F);" in item_layer
    assert "poseStack.mulPose(Axis.YP.rotationDegrees(90.0F));" not in item_layer


def test_husk_axe_blade_stays_vertical_in_the_resting_hand():
    from tools.mob_tripo.weighted_pose_audit import _rotation_xyz
    source = _source("ExactHeldItemLayer.java")
    grip = source.split("if (weightedHuskGrip) {", 1)[1].split("} else {", 1)[0]
    extra_yaw = sum(float(v) for v in re.findall(r"Axis.YP.rotationDegrees\(([-0-9.]+)F\)", grip))
    # Verified in vanilla 1.20.1 assets/minecraft/models/item/handheld.json:
    # thirdperson_righthand rotation = [0, -90, 55]. Iron axe inherits it.
    generic_hand = _rotation_xyz(tuple(np.deg2rad([-90, 180, 0])))
    extra = _rotation_xyz(tuple(np.deg2rad([0, extra_yaw, 0])))
    vanilla_item = _rotation_xyz(tuple(np.deg2rad([0, -90, 55])))
    blade_normal = (generic_hand @ extra @ vanilla_item)[:3, :3] @ [0., 0., 1.]
    # A vertical blade has a horizontal normal. The old extra yaw laid it flat.
    assert abs(blade_normal[1]) < 1e-6, blade_normal


def test_rooted_husk_equips_an_axe_and_uses_swing_progress_for_the_attack_pose():
    entity = (ENTITY_ROOT / "RootedHuskEntity.java").read_text(encoding="utf-8")
    rig = _source("ExactWeightedRig.java")
    pose = _source("ExactWeightedRigPose.java")

    assert "populateDefaultEquipmentSlots(" in entity
    assert "this.setLeftHanded(false);" in entity
    assert "EquipmentSlot.MAINHAND" in entity
    assert "Items.IRON_AXE" in entity
    assert "husk.isAggressive()" not in rig
    assert "attackProgress, husk.getMainArm()" in rig
    assert "float attackProgress" in pose
    assert "Mth.sin(Mth.clamp(attackProgress, 0.0F, 1.0F) * Mth.PI)" in pose


def test_ocelot_exposes_synced_pounce_bite_and_rear_scratch_animation():
    entity = (ENTITY_ROOT / "LivingOcelotEntity.java").read_text(encoding="utf-8")
    rig = _source("ExactWeightedRig.java")

    assert "ACTION_POUNCE_BITE" in entity
    assert "ACTION_REAR_SCRATCH" in entity
    assert "EntityDataAccessor<Byte> ACTION_STATE" in entity
    assert "EntityDataAccessor<Integer> ACTION_TICKS" in entity
    assert "boolean doHurtTarget(Entity target)" in entity
    assert "float getAttackProgress(float partialTicks)" in entity
    assert "public boolean startPounceBite(Entity target)" in entity
    assert "public boolean startRearScratch(Entity target)" in entity
    assert "tickAttackContacts()" in entity
    assert "remaining == 5" in entity
    assert "remaining == 17 || remaining == 7" in entity
    assert "ocelot.getActionState()" in rig
    assert "ocelot.getAttackProgress(partialTicks)" in rig


def test_ocelot_rear_scratch_braces_both_hind_legs_and_alternates_complete_front_paws():
    pose = _source("ExactWeightedRigPose.java")
    scratch = pose[pose.index("else if (state == ATTACK_REAR_SCRATCH)") : pose.index("private void setOcelotEars")]

    assert "scratchPhase" in scratch
    assert "leftScratch" in scratch
    assert "rightScratch" in scratch
    for bone in (
        "OCELOT_SPINE_MID",
        "OCELOT_FRONT_UPPER_LEFT", "OCELOT_FRONT_UPPER_RIGHT",
        "OCELOT_HIND_THIGH_LEFT", "OCELOT_HIND_SHIN_LEFT", "OCELOT_HIND_PAW_LEFT",
        "OCELOT_HIND_THIGH_RIGHT", "OCELOT_HIND_SHIN_RIGHT", "OCELOT_HIND_PAW_RIGHT",
    ):
        assert bone in scratch
    assert "-contact * 0.44F - leftScratch * 0.18F" in scratch
    assert "rotateZ(this.OCELOT_FRONT_UPPER_LEFT, -contact * 0.18F)" in scratch
    assert "rotateZ(this.OCELOT_FRONT_UPPER_RIGHT, contact * 0.18F)" in scratch
    assert "rotateX(this.OCELOT_FRONT_LOWER_LEFT" not in scratch
    assert "rotateX(this.OCELOT_FRONT_PAW_LEFT" not in scratch
    assert "rotateX(this.OCELOT_FRONT_LOWER_RIGHT" not in scratch
    assert "rotateX(this.OCELOT_FRONT_PAW_RIGHT" not in scratch


def test_web_cave_spider_uses_reviewed_weighted_mesh_and_eight_independent_legs():
    rig = _source("ExactWeightedRig.java")
    pose = _source("ExactWeightedRigPose.java")
    renderer = _source("WebCaveSpiderRenderer.java")
    skin = ROOT / "src/main/resources/assets/usless_mobs/meshes/entity/custom3d/weighted/web_cave_spider.skinmesh"

    assert skin.read_bytes().startswith(b"UMSKIN1\0")
    assert '"root", "body",' in rig
    for index in range(8):
        assert f'"web_leg_{index}"' in rig
        assert f'SPIDER_LEG_{index}' in pose
    assert "void updateWebCaveSpider(" in pose
    assert "spider.getWebCastProgress(partialTicks)" in rig
    assert "ExactWeightedRig weightedRig = ExactWeightedRig.load(" in renderer
    assert "weightedRig));" in renderer


def test_ocelot_runtime_yaw_matches_negative_z_source_direction():
    layer = _source("ExactMobMeshLayer.java")
    yaw_switch = layer[layer.index("float modelYaw = switch") : layer.index("if (modelYaw != 0F)")]

    # Ocelot is negative-Z, unlike the positive-Z axolotl source.
    assert "case OCELOT, ROOTED_HUSK -> 0F;" in yaw_switch


def test_positive_z_axolotl_and_allay_sources_are_rotated_into_minecraft_forward():
    mesh_layer = _source("ExactMobMeshLayer.java")
    allay_layer = _source("HelpingAllayExactLayer.java")
    item_layer = _source("ExactHeldItemLayer.java")

    assert "case AXOLOTL -> 180F;" in mesh_layer
    assert "HELPING_ALLAY_MODEL_YAW = 180.0F" in allay_layer
    assert "rotationDegrees(HELPING_ALLAY_MODEL_YAW)" in allay_layer
    assert "HELPING_ALLAY_MODEL_YAW = 180.0F" in item_layer
    assert "rotationDegrees(HELPING_ALLAY_MODEL_YAW)" in item_layer


def test_helping_allay_uses_reviewed_weighted_mesh_with_independent_action_bones():
    rig = _source("ExactWeightedRig.java")
    pose = _source("ExactWeightedRigPose.java")
    renderer = _source("HelpingAllayRenderer.java")
    layer = _source("HelpingAllayExactLayer.java")
    item_layer = _source("ExactHeldItemLayer.java")
    skin = ROOT / "src/main/resources/assets/usless_mobs/meshes/entity/custom3d/weighted/helping_allay.skinmesh"

    assert skin.read_bytes().startswith(b"UMSKIN1\0")
    for bone in (
        '"root"', '"body"', '"head"', '"right_arm"', '"left_arm"',
        '"right_wing"', '"right_wing_tip"', '"left_wing"', '"left_wing_tip"',
        '"soul_core"', '"item_anchor"',
    ):
        assert bone in rig
    for field in (
        "ALLAY_HEAD", "ALLAY_RIGHT_ARM", "ALLAY_LEFT_ARM",
        "ALLAY_RIGHT_WING", "ALLAY_RIGHT_WING_TIP",
        "ALLAY_LEFT_WING", "ALLAY_LEFT_WING_TIP", "ALLAY_SOUL_CORE",
    ):
        assert field in pose
    assert "void updateHelpingAllay(" in pose
    assert "allay.action()" in rig
    assert "ExactWeightedRig.loadHelpingAllay(" in renderer
    assert "this.weightedRig.update(" in layer
    assert "this.weightedRig.render(" in layer
    assert 'this.weightedRig.applyAnchor(poseStack, "item_anchor")' in item_layer


def test_frost_stray_uses_segmented_weighted_limbs_and_shared_bow_anchor():
    rig = _source("ExactWeightedRig.java")
    pose = _source("ExactWeightedRigPose.java")
    renderer = _source("FrostStrayRenderer.java")
    item_layer = _source("ExactHeldItemLayer.java")
    skin = ROOT / "src/main/resources/assets/usless_mobs/meshes/entity/custom3d/weighted/frost_stray.skinmesh"

    assert skin.read_bytes().startswith(b"UMSKIN1\0")
    for bone in (
        '"root"', '"body"', '"head"',
        '"upper_arm_right"', '"lower_arm_right"', '"hand_right"',
        '"upper_arm_left"', '"lower_arm_left"', '"hand_left"',
        '"thigh_right"', '"shin_right"', '"foot_right"',
        '"thigh_left"', '"shin_left"', '"foot_left"',
        '"bow_anchor_right"', '"bow_anchor_left"',
    ):
        assert bone in rig
    for field in (
        "FROST_HEAD", "FROST_UPPER_ARM_RIGHT", "FROST_LOWER_ARM_RIGHT",
        "FROST_HAND_RIGHT", "FROST_UPPER_ARM_LEFT", "FROST_LOWER_ARM_LEFT",
        "FROST_HAND_LEFT", "FROST_THIGH_RIGHT", "FROST_SHIN_RIGHT",
        "FROST_FOOT_RIGHT", "FROST_THIGH_LEFT", "FROST_SHIN_LEFT", "FROST_FOOT_LEFT",
    ):
        assert field in pose
    assert "void updateFrostStray(" in pose
    assert "ExactWeightedRig weightedRig = ExactWeightedRig.load(" in renderer
    assert renderer.count("weightedRig));") == 2
    assert 'leftHand ? "bow_anchor_left" : "bow_anchor_right"' in item_layer


def test_coral_drowned_uses_segmented_weighted_swim_rig_and_hand_anchor():
    rig = _source("ExactWeightedRig.java")
    pose = _source("ExactWeightedRigPose.java")
    renderer = _source("CoralDrownedRenderer.java")
    item_layer = _source("ExactHeldItemLayer.java")
    skin = ROOT / "src/main/resources/assets/usless_mobs/meshes/entity/custom3d/weighted/coral_drowned.skinmesh"

    assert skin.read_bytes().startswith(b"UMSKIN1\0")
    assert 'case CORAL_DROWNED -> RigVariant.CORAL_DROWNED;' in rig
    assert "void updateCoralDrowned(" in pose
    for field in (
        "CORAL_HEAD", "CORAL_UPPER_ARM_RIGHT", "CORAL_LOWER_ARM_RIGHT",
        "CORAL_HAND_RIGHT", "CORAL_UPPER_ARM_LEFT", "CORAL_LOWER_ARM_LEFT",
        "CORAL_HAND_LEFT", "CORAL_THIGH_RIGHT", "CORAL_SHIN_RIGHT",
        "CORAL_FOOT_RIGHT", "CORAL_THIGH_LEFT", "CORAL_SHIN_LEFT", "CORAL_FOOT_LEFT",
    ):
        assert field in pose
    assert "drowned.isInWater()" in rig
    assert "drowned.isAggressive()" in rig
    assert "ExactWeightedRig weightedRig = ExactWeightedRig.load(" in renderer
    assert renderer.count("weightedRig));") == 2
    assert 'leftHand ? "item_anchor_left" : "item_anchor_right"' in item_layer


def test_axolotl_uses_positive_z_weighted_head_four_leg_chains_tail_and_gills():
    rig = _source("ExactWeightedRig.java")
    pose = _source("ExactWeightedRigPose.java")
    renderer = _source("LivingAxolotlRenderer.java")
    skin = ROOT / "src/main/resources/assets/usless_mobs/meshes/entity/custom3d/weighted/axolotl.skinmesh"

    assert skin.read_bytes().startswith(b"UMSKIN1\0")
    assert 'case AXOLOTL -> RigVariant.AXOLOTL;' in rig
    assert "void updateAxolotl(" in pose
    for field in (
        "AXOLOTL_HEAD", "AXOLOTL_TAIL_BASE", "AXOLOTL_TAIL_MID", "AXOLOTL_TAIL_TIP",
        "AXOLOTL_FRONT_UPPER_LEFT", "AXOLOTL_FRONT_LOWER_LEFT", "AXOLOTL_FRONT_PAW_LEFT",
        "AXOLOTL_FRONT_UPPER_RIGHT", "AXOLOTL_FRONT_LOWER_RIGHT", "AXOLOTL_FRONT_PAW_RIGHT",
        "AXOLOTL_REAR_UPPER_LEFT", "AXOLOTL_REAR_LOWER_LEFT", "AXOLOTL_REAR_PAW_LEFT",
        "AXOLOTL_REAR_UPPER_RIGHT", "AXOLOTL_REAR_LOWER_RIGHT", "AXOLOTL_REAR_PAW_RIGHT",
        "AXOLOTL_GILL_UPPER_LEFT", "AXOLOTL_GILL_MIDDLE_LEFT", "AXOLOTL_GILL_LOWER_LEFT",
        "AXOLOTL_GILL_UPPER_RIGHT", "AXOLOTL_GILL_MIDDLE_RIGHT", "AXOLOTL_GILL_LOWER_RIGHT",
    ):
        assert field in pose
    assert "axolotl.isInWater()" in rig
    assert "ExactWeightedRig weightedRig = ExactWeightedRig.load(" in renderer
    assert "AXOLOTL_MINECRAFT_NATIVE_TEXTURE, weightedRig" in renderer
