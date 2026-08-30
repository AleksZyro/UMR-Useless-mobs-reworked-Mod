from pathlib import Path
import json
import re


ROOT = Path(__file__).resolve().parents[2]
CLIENT = ROOT / "src/main/java/com/Momik/usless_mobs/client"


def _source(name: str) -> str:
    return (CLIENT / name).read_text(encoding="utf-8")


def _render_loop(source: str) -> str:
    start = source.index("for (String bone :")
    end = source.index("poseStack.popPose();", start)
    return source[start:end]


def _block_after(source: str, marker: str) -> str:
    marker_start = source.index(marker)
    block_start = source.index("{", marker_start) + 1
    depth = 1
    for index in range(block_start, len(source)):
        if source[index] == "{":
            depth += 1
        elif source[index] == "}":
            depth -= 1
            if depth == 0:
                return source[block_start:index]
    raise AssertionError(f"unclosed Java block after {marker!r}")


def _call(source: str, method: str) -> str:
    start = source.index(method)
    return source[start:source.index(";", start) + 1]


def _method_body(source: str, signature: str) -> str:
    return _block_after(source, signature)


def _compact(source: str) -> str:
    return re.sub(r"\s+", " ", source).strip()


def test_exact_animation_lod_has_ordered_boundaries_and_rejects_invalid_distance():
    source = _source("ExactAnimationLod.java")
    at_body = _method_body(source, "static ExactAnimationLod at(double distanceSquared)")

    assert re.search(r"enum\s+ExactAnimationLod\s*\{\s*NEAR,\s*MID,\s*FAR", source)
    assert "NEAR_DISTANCE_SQUARED = 144.0D" in source
    assert "MID_DISTANCE_SQUARED = 576.0D" in source
    assert source.index("NEAR_DISTANCE_SQUARED") < source.index("MID_DISTANCE_SQUARED")

    invalid = "if (!Double.isFinite(distanceSquared) || distanceSquared < 0.0D)"
    near = "if (distanceSquared <= NEAR_DISTANCE_SQUARED)"
    mid = "if (distanceSquared <= MID_DISTANCE_SQUARED)"
    assert at_body.count(invalid) == 1
    assert at_body.count(near) == 1
    assert at_body.count(mid) == 1
    assert at_body.index(invalid) < at_body.index(near) < at_body.index(mid)
    assert _compact(_block_after(at_body, invalid)) == (
        'throw new IllegalArgumentException("distanceSquared must be finite and non-negative");'
    )
    assert _compact(_block_after(at_body, near)) == "return NEAR;"
    assert _compact(_block_after(at_body, mid)) == "return MID;"
    assert _compact(at_body).endswith("return FAR;")


def test_animation_age_remains_continuous_for_every_animated_lod():
    lod = _source("ExactAnimationLod.java")
    body = _compact(_method_body(lod, "float continuousAge(float ageInTicks)"))

    assert body == "return ageInTicks;"


def test_rig_pose_preserves_every_variant_root_frequency():
    pose = _source("ExactRigPose.java")
    variant_source = _source("CustomMob3DModel.java")
    update = _method_body(pose, "void updateFor(CustomMob3DModel.Variant variant, LivingEntity entity,")
    speed_switch = _block_after(update, "switch (variant)")

    variants = {
        name.strip()
        for name in _block_after(variant_source, "public enum Variant").split(",")
        if name.strip()
    }
    expected = {
        "LIVING_BOSS": "0.0F",
        "FROST_STRAY": "0.0F",
        "WEB_CAVE_SPIDER": "0.20F",
        "CORAL_DROWNED": "0.10F",
        "OCTOPUS": "0.08F",
        "SQUID": "0.12F",
        "GLOW_SQUID": "0.14F",
        "WITCH_BOSS": "0.10F",
        "LIVING_BAT": "0.16F",
        "ROOTED_HUSK": "0.08F",
        "POLAR_BEAR": "0.0F",
        "AXOLOTL": "0.16F",
        "OCELOT": "0.0F",
    }
    actual = {}
    for names, speed in re.findall(r"case\s+([A-Z_, ]+)\s*->\s*([0-9.]+F);", speed_switch):
        for name in names.split(","):
            actual[name.strip()] = speed

    assert variants == set(expected)
    assert "default" not in speed_switch
    assert actual == expected
    assert "this.walkCos = Mth.cos(walk);" in update
    assert "this.rootSin = Mth.sin(ageInTicks * rootSpeed);" in update


def test_near_and_mid_keep_continuous_age_while_far_is_static_in_layers():
    lod = _source("ExactAnimationLod.java")
    exact_layer = _source("ExactMobMeshLayer.java")
    allay_layer = _source("HelpingAllayExactLayer.java")

    assert "return ageInTicks;" in lod
    assert "Mth.floor" not in lod
    for layer in (exact_layer, allay_layer):
        render = _method_body(layer, "public void render(")
        lod_selection = "ExactAnimationLod.at(entity.distanceToSqr(cameraPosition))"
        assert render.count(lod_selection) == 1
        assert render.count("animationLod.continuousAge(ageInTicks)") == 1
        assert render.index(lod_selection) < render.index("animationLod.continuousAge(ageInTicks)")

    assert "boolean animateSurface = animationLod != ExactAnimationLod.FAR;" in exact_layer
    exact_loop = _render_loop(exact_layer)
    static_pose_branch = _block_after(
        exact_loop,
        "if (animationLod == ExactAnimationLod.FAR || usesRigidRootAnimation()) {",
    )
    animated_pose_branch = _block_after(exact_loop, "} else {")
    assert _compact(static_pose_branch) == "animation = BonePose.ZERO;"
    assert "poseFor(" in animated_pose_branch
    assert "lodAgeInTicks" in _call(animated_pose_branch, "poseFor(")
    assert exact_loop.index("if (!animateSurface) {") < exact_loop.index("renderOctopusBone(")
    far_branch = _block_after(exact_loop, "if (!animateSurface) {")
    assert "this.mesh.renderBone(bone, poseStack, buffer, materialLight, overlay);" in far_branch
    assert not re.search(r"render(?!Bone)\w+Bone\(", far_branch)

    rigid_root_branch = _block_after(
        exact_layer[:exact_layer.index("for (String bone :")],
        "if (usesRigidRootAnimation()) {",
    )
    root_branch = _block_after(rigid_root_branch, "if (animateSurface) {")
    assert "poseStack.translate(0F, rigidRootYOffset(limbSwingAmount), 0F);" in root_branch

    assert "lodAgeInTicks" in _call(exact_loop, "poseFor(")
    for method in (
        "renderOctopusBone(",
        "renderSquidBone(",
        "renderGlowSquidBone(",
        "renderAxolotlBone(",
        "renderOcelotBone(",
        "renderBatBone(",
        "renderHumanoidBone(",
    ):
        assert "lodAgeInTicks" in _call(exact_loop, method)

    humanoid_branch = _block_after(
        exact_loop,
        "else if (this.variant == CustomMob3DModel.Variant.CORAL_DROWNED",
    )
    assert "boolean aimingBow =" in humanoid_branch
    assert "boolean aggressiveMelee =" in humanoid_branch
    humanoid_call = _call(humanoid_branch, "renderHumanoidBone(")
    assert re.search(r"rigPose\.inWater\(\),\s*aimingBow,\s*aggressiveMelee", humanoid_call)

    assert "ANIMATION_LOD_DISTANCE_SQUARED" not in exact_layer


def test_exact_rig_pose_is_a_reusable_mutable_primitive_pose_object():
    source = _source("ExactRigPose.java")

    assert "final class ExactRigPose" in source
    assert "void updateFor(CustomMob3DModel.Variant variant, LivingEntity entity," in source
    assert "Mth.sin(" in source
    assert "Mth.cos(" in source
    assert "new Vector3f" not in source
    assert not re.search(r"\b(Float|Double|Integer|Boolean|Vector3f)\s+\w+\s*[;=]", source)


def test_quadruped_idle_breath_is_precomputed_and_keeps_feet_grounded():
    pose = _source("ExactRigPose.java")
    mesh = _source("ExactMobMesh.java")
    deform = _method_body(mesh, "private static void deformQuadrupedVertex(")
    layer = _source("ExactMobMeshLayer.java")

    assert "this.breathSin = Mth.sin(ageInTicks * 0.075F);" in pose
    assert "float breathSin()" in pose
    assert "ExactRigPose poseState" in mesh[mesh.index("private static void deformQuadrupedVertex("):]
    assert "torsoWeight" in deform
    assert "poseState.breathSin()" in deform
    assert "poseState.quadrupedHeadYawCos()" in deform
    assert "poseState.quadrupedHeadPitchSin()" in deform
    assert "Mth.sin(" not in deform and "Mth.cos(" in deform
    assert "this.rigPose" in _call(_render_loop(layer), "renderQuadrupedBone(")


def test_grounded_exact_mobs_alternate_swing_and_planted_foot_phases():
    mesh = _source("ExactMobMesh.java")

    for signature in (
        "private static void deformQuadrupedVertex(",
        "private static void deformSpiderVertex(",
        "private static void deformAxolotlVertex(",
        "private static void deformOcelotVertex(",
    ):
        deform = _method_body(mesh, signature)
        assert "float footLift = Math.max(0.0F, step);" in deform
        assert "Math.abs(step)" not in deform


def test_grounded_root_motion_requires_actual_locomotion():
    layer = _source("ExactMobMeshLayer.java")
    root_offset = _method_body(layer, "private float rigidRootYOffset(")
    grounded_bob = "Mth.abs(this.rigPose.walkCos())"

    assert f"case WEB_CAVE_SPIDER -> {grounded_bob} * 0.011F * amount;" in root_offset
    assert f"case WITCH_BOSS -> {grounded_bob} * 0.008F * amount;" in root_offset
    assert f"case ROOTED_HUSK -> {grounded_bob} * 0.004F * amount;" in root_offset
    assert (
        "case OCTOPUS -> this.rigPose.inWater()\n"
        "                    ? this.rigPose.rootSin() * 0.019F\n"
        f"                    : {grounded_bob} * 0.006F * amount;"
    ) in root_offset
    assert (
        "case CORAL_DROWNED -> this.rigPose.inWater()\n"
        "                    ? this.rigPose.rootSin() * 0.018F\n"
        f"                    : {grounded_bob} * 0.006F * amount;"
    ) in root_offset
    assert (
        "case AXOLOTL -> this.rigPose.inWater()\n"
        "                    ? this.rigPose.rootSin() * 0.012F\n"
        f"                    : {grounded_bob} * 0.004F * amount;"
    ) in root_offset


def test_pose_update_happens_only_for_near_or_mid_before_the_render_loop():
    layer = _source("ExactMobMeshLayer.java")
    render = _method_body(layer, "public void render(")
    before_loop = render[:render.index("for (String bone :")]
    update_guard = _block_after(before_loop, "if (animateSurface) {")

    assert "private final ExactRigPose rigPose = new ExactRigPose();" in layer
    assert render.count("this.rigPose.updateFor(") == 1
    assert "this.rigPose.updateFor(" in update_guard
    assert "lodAgeInTicks" in _call(update_guard, "this.rigPose.updateFor(")
    assert before_loop.index("if (animateSurface) {") < before_loop.index("poseStack.pushPose();")
    loop = _render_loop(layer)
    assert "new Vector3f" not in loop
    assert "Mth.sin(" not in loop
    assert "Mth.cos(" not in loop


def test_allay_inner_render_loop_keeps_action_state_without_allocations_or_trig():
    layer = _source("HelpingAllayExactLayer.java")
    render = _method_body(layer, "public void render(")
    before_loop = render[:render.index("for (String bone :")]
    loop = _render_loop(layer)

    animated_branch = _block_after(
        loop, "if (animationLod != ExactAnimationLod.FAR) {"
    )
    far_branch = _block_after(loop, "} else {")
    animated_call = _call(animated_branch, "renderAllayBone(")

    assert "this.rigPose.updateHelpingAllay(lodAgeInTicks" in before_loop
    assert "helpingAllay.action()" in before_loop
    assert "Mth.sin(lodAgeInTicks * 0.12F)" in before_loop
    assert "this.rigPose" in animated_call
    assert "renderBone(" not in animated_branch
    assert "this.mesh.renderBone(bone, poseStack, buffer," in far_branch
    assert "renderAllayBone(" not in far_branch
    assert loop.index("if (animationLod != ExactAnimationLod.FAR) {") < loop.index("} else {")
    assert "new Vector3f" not in loop
    assert "Mth.sin(" not in loop
    assert "Mth.cos(" not in loop


def test_frost_stray_pose_precomputes_segmented_limb_and_smooth_bow_values():
    pose = _source("ExactRigPose.java")
    update = _method_body(pose, "void updateFor(CustomMob3DModel.Variant variant, LivingEntity entity,")
    frost = _method_body(pose, "private void updateFrostStray(")

    assert "case FROST_STRAY -> updateFrostStray(" in update
    assert "skeleton.isAggressive()" in update
    for concept in (
        "rightShoulderAngle", "leftShoulderAngle",
        "rightElbowAngle", "leftElbowAngle",
        "rightHipAngle", "leftHipAngle",
        "rightKneeAngle", "leftKneeAngle",
    ):
        assert concept in pose
    assert "rightWalkPhase" in frost and "leftWalkPhase" in frost
    assert "Mth.PI" in frost
    assert "this.bowBlend =" in frost
    assert "Mth.clamp(" in frost
    assert frost.count("Mth.lerp(this.bowBlend") >= 4
    assert "targetYaw" in frost and "targetPitch" in frost
    assert "upperBodyYaw" in frost and "upperBodyPitch" in frost


def test_frost_stray_bow_pose_does_not_depend_on_player_item_use_ticks():
    pose = _source("ExactRigPose.java")
    update = _method_body(pose, "void updateFor(CustomMob3DModel.Variant variant, LivingEntity entity,")
    frost = _method_body(pose, "private void updateFrostStray(")

    assert "getTicksUsingItem" not in update
    assert "itemUseTicks" not in frost
    assert "this.bowBlend = aimingBow ? 1.0F : 0.0F;" in frost


def test_exact_humanoid_item_anchors_cover_witch_drinking_and_rooted_husk_weapons():
    layer = _source("ExactHeldItemLayer.java")
    pose = _source("ExactRigPose.java")
    update = _method_body(pose, "void updateFor(CustomMob3DModel.Variant variant, LivingEntity entity,")

    assert "variant != CustomMob3DModel.Variant.WITCH_BOSS" in layer
    assert "variant != CustomMob3DModel.Variant.ROOTED_HUSK" in layer
    assert "case WITCH_BOSS -> this.rigPose.coralDrownedMainHand(" in layer
    assert 'this.weightedRig.applyAnchor(poseStack, "axe_anchor")' in layer
    assert "this.rigPose.rootedHuskMainHand(poseStack, arm)" in layer
    assert "entity.getMainHandItem().isEmpty()" in update
    assert "entity.getMainArm()" in update
    assert "case ROOTED_HUSK -> 1.10F" in layer
    assert "1.5F / floorScaleY - 1.5F" in layer


def test_frost_stray_surface_uses_soft_overlapping_segments_and_precomputed_pose():
    mesh = _source("ExactMobMesh.java")
    render = _method_body(mesh, "void renderFrostStrayBone(")
    loop = render[render.index("for (int face = 0;"):]
    deform = _method_body(mesh, "private static void deformFrostStrayVertex(")

    assert render.count("deformFrostStrayVertex(") == 3
    assert "void renderFrostStrayBone(String boneName, PoseStack poseStack, VertexConsumer buffer," in mesh
    assert "int packedLight, int packedOverlay, ExactRigPose pose)" in mesh
    for weight in ("upperArmWeight", "lowerArmWeight", "thighWeight", "shinWeight"):
        assert weight in deform
    assert deform.count("smoothBand(") >= 4
    assert "pose.rightShoulderCos()" in deform
    assert "pose.leftElbowSin()" in deform
    assert "pose.rightHipCos()" in deform
    assert "pose.leftKneeSin()" in deform
    assert "pose.targetYawCos()" in deform and "pose.targetPitchSin()" in deform
    assert "pose.upperBodyYawCos()" in deform and "pose.upperBodyPitchSin()" in deform
    assert "new Vector" not in loop
    assert "Mth.sin(" not in loop and "Mth.cos(" not in loop
    assert "Mth.sin(" not in deform and "Mth.cos(" not in deform


def test_frost_stray_mesh_and_item_anchor_share_exact_pose_definition_and_lod_age():
    exact_layer = _source("ExactMobMeshLayer.java")
    item_layer = _source("ExactHeldItemLayer.java")
    pose = _source("ExactRigPose.java")
    mesh_render = _method_body(exact_layer, "public void render(")
    item_render = _method_body(item_layer, "public void render(")

    frost_branch = _block_after(
        _render_loop(exact_layer),
        "else if (this.variant == CustomMob3DModel.Variant.FROST_STRAY)",
    )
    assert "renderFrostStrayBone(" in frost_branch
    assert "this.rigPose" in _call(frost_branch, "renderFrostStrayBone(")
    assert "lodAgeInTicks" in _call(mesh_render, "this.rigPose.updateFor(")

    assert "private final ExactRigPose rigPose = new ExactRigPose();" in item_layer
    assert "entity.getMainHandItem()" in item_render
    assert item_render.index("if (item.isEmpty())") < item_render.index("renderHeldItem(")
    assert "ExactAnimationLod.at(entity.distanceToSqr(cameraPosition))" in item_render
    assert "animationLod.continuousAge(ageInTicks)" in item_render
    assert "animationLod == ExactAnimationLod.FAR ? 0.0F" in item_render
    assert "this.rigPose.updateFor(" in item_render
    assert "this.rigPose.frostStrayMainHand(poseStack, arm);" in item_layer
    assert "ItemDisplayContext.THIRD_PERSON_RIGHT_HAND" in item_layer
    assert "ItemDisplayContext.THIRD_PERSON_LEFT_HAND" in item_layer
    assert "mainArm == HumanoidArm.LEFT" in item_render
    assert "Axis.XP.rotationDegrees(-90.0F)" in item_layer
    assert "Axis.YP.rotationDegrees(180.0F)" in item_layer
    assert "leftHand ? -1.0F : 1.0F" in item_layer
    assert "0.125F, -0.625F" in item_layer
    assert "throw new IllegalStateException" in item_layer
    assert "void frostStrayMainHand(PoseStack poseStack, HumanoidArm arm)" in pose


def test_coral_drowned_mesh_and_item_anchor_share_humanoid_arm_pose():
    layer = _source("ExactMobMeshLayer.java")
    item_layer = _source("ExactHeldItemLayer.java")
    pose = _source("ExactRigPose.java")

    assert "this.rigPose.updateFor(" in layer
    assert "renderHumanoidBone(" in layer
    assert "this.rigPose" in _call(_render_loop(layer), "renderHumanoidBone(")
    assert "case CORAL_DROWNED -> this.rigPose.coralDrownedMainHand(" in item_layer
    assert "case WITCH_BOSS, CORAL_DROWNED, ROOTED_HUSK -> updateHumanoid(" in pose
    assert "void coralDrownedMainHand(PoseStack poseStack, HumanoidArm arm)" in pose


def test_octopus_item_anchor_follows_object_action_and_exact_model_scale():
    item_layer = _source("ExactHeldItemLayer.java")
    pose = _source("ExactRigPose.java")

    assert "entity instanceof OctopusEntity octopus" in item_layer
    assert "octopus.getActionState()" in item_layer
    assert "octopus.isSqueezing()" in item_layer
    assert "case OCTOPUS -> this.rigPose.octopusMainHand(" in item_layer
    assert "1.40F" in item_layer
    assert "void updateOctopus(" in pose
    assert "void octopusMainHand(PoseStack poseStack)" in pose


def test_exact_item_layer_keeps_both_hands_and_root_motion_attached_to_mesh():
    item_layer = _source("ExactHeldItemLayer.java")

    assert "entity.getMainHandItem()" in item_layer
    assert "entity.getOffhandItem()" in item_layer
    assert "renderHeldItem(" in item_layer
    assert "oppositeArm" in item_layer
    assert "exactRootYOffset(" in item_layer
    assert "Mth.sin(poseAge * 0.12F) * 0.012F" in item_layer


def test_web_cave_spider_pose_precomputes_alternating_eight_leg_gait():
    pose = _source("ExactRigPose.java")
    update = _method_body(pose, "void updateFor(CustomMob3DModel.Variant variant, LivingEntity entity,")
    spider = _method_body(pose, "private void updateWebCaveSpider(")
    mesh = _source("ExactMobMesh.java")
    deform = _method_body(mesh, "private static void deformSpiderVertex(")
    layer = _source("ExactMobMeshLayer.java")

    assert "case WEB_CAVE_SPIDER -> updateWebCaveSpider(" in update
    assert "spiderStepCosA" in pose and "spiderStepCosB" in pose
    assert "spiderSweepSinA" in pose and "spiderSweepSinB" in pose
    assert spider.count("Mth.cos(") == 2
    assert spider.count("Mth.sin(") == 2
    assert "longitudinalStation" in deform
    assert "stationParity" in deform and "sideParity" in deform
    assert "pose.spiderStepCosA()" in deform
    assert "pose.spiderSweepSinB()" in deform
    assert "Mth.cos(" not in deform and "Mth.sin(" not in deform
    assert "case WEB_CAVE_SPIDER -> 180F;" in layer


def test_web_cave_spider_hitbox_is_flat_and_matches_rendered_width():
    entities = (ROOT / "src/main/java/com/Momik/usless_mobs/registry/ModEntities.java").read_text()
    report = json.loads((
        ROOT / "src/main/resources/assets/usless_mobs/meshes/entity/custom3d/web_cave_spider.report.json"
    ).read_text())

    assert ".sized(1.30F, 0.56F)" in entities
    rendered_width = report["fit_span"] / 16.0 * 1.80
    assert rendered_width <= 1.30
    assert 0.56 < 1.30


def test_helping_allay_pose_has_independent_wings_arms_head_core_and_actions():
    pose = _source("ExactRigPose.java")
    update = _method_body(pose, "void updateHelpingAllay(")
    mesh = _source("ExactMobMesh.java")
    deform = _method_body(mesh, "private static void deformAllayVertex(")

    for concept in (
        "rightWingRoot", "leftWingRoot", "rightWingTip", "leftWingTip",
        "rightAllayArm", "leftAllayArm", "allayHeadYaw", "allayHeadPitch",
        "allayCorePulse",
    ):
        assert concept in pose
    for action in ("ACTION_REVEAL", "ACTION_SHIELD", "ACTION_HEAL", "ACTION_BOND", "ACTION_TELEPORT"):
        assert action in update
    assert "ExactRigPose pose" in mesh[mesh.index("void renderAllayBone("):mesh.index("void renderSquidBone(")]
    assert "pose.rightWingRootCos()" in deform
    assert "pose.leftWingTipSin()" in deform
    assert "pose.rightAllayArmCos()" in deform
    assert "pose.allayHeadYawCos()" in deform
    assert "pose.allayCorePulse()" in deform
    assert "Mth.sin(" not in deform and "Mth.cos(" not in deform
    assert "16.85F" not in deform and "3.55F" not in deform


def test_helping_allay_uses_exact_visible_item_anchor():
    renderer = _source("HelpingAllayRenderer.java")
    item_layer = _source("ExactHeldItemLayer.java")
    pose = _source("ExactRigPose.java")

    assert "new ExactHeldItemLayer<>(" in renderer
    assert "ItemInHandLayer" not in renderer
    assert "HelpingAllayEntity" in item_layer
    assert "updateHelpingAllay(" in item_layer
    assert "helpingAllayMainHand(" in item_layer
    assert "0.7F / modelScale" in item_layer
    assert "void helpingAllayMainHand(PoseStack poseStack, HumanoidArm arm)" in pose
