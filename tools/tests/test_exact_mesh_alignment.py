from pathlib import Path
import re

from tools.mob_tripo.exact_runtime import decode_mesh


ROOT = Path(__file__).resolve().parents[2]
MESH_ROOT = ROOT / "src/main/resources/assets/usless_mobs/meshes/entity/custom3d"


def _bounds(name: str):
    parts = decode_mesh((MESH_ROOT / f"{name}.mesh").read_bytes())
    positions = [corner[0] for part in parts.values() for face in part["faces"] for corner in face]
    return tuple(min(p[axis] for p in positions) for axis in range(3)), tuple(
        max(p[axis] for p in positions) for axis in range(3)
    )


def test_every_exact_mesh_uses_vanilla_floor_without_double_translation():
    source = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactMobMeshLayer.java").read_text()
    allay = (ROOT / "src/main/java/com/Momik/usless_mobs/client/HelpingAllayExactLayer.java").read_text()

    # LivingEntityRenderer already applies Minecraft's standard 24-pixel floor
    # transform. Translating by maxY again lifts the complete model into the air;
    # scaled meshes instead compensate only the scale around that 1.5-block floor.
    assert "poseStack.translate(0F, -this.mesh.maxY(), 0F);" not in source
    assert "poseStack.translate(0F, -this.mesh.maxY(), 0F);" not in allay
    assert "float floorScaleY = modelScale;" in source
    assert "floorScaleY *= 0.55F;" in source
    assert "poseStack.translate(0F, 1.5F / floorScaleY - 1.5F, 0F);" in source
    assert "float modelScale = 1.35F;" in allay
    assert "poseStack.translate(0F, 1.5F / modelScale - 1.5F, 0F);" in allay

    for mesh_path in MESH_ROOT.glob("*.mesh"):
        _, maximum = _bounds(mesh_path.stem)
        assert abs(maximum[1] - 24.0) < 0.001, (
            mesh_path.stem,
            maximum[1],
            "exact meshes must retain Minecraft's vanilla Y=24 floor",
        )


def test_squid_hitbox_contains_the_scaled_exact_mesh():
    minimum, maximum = _bounds("squid")
    scale = 1.80
    visible_width = max(maximum[0] - minimum[0], maximum[2] - minimum[2]) * scale / 16
    visible_height = (maximum[1] - minimum[1]) * scale / 16
    entities = (ROOT / "src/main/java/com/Momik/usless_mobs/registry/ModEntities.java").read_text()

    assert visible_width < 2.60
    assert visible_height < 1.30
    assert ".sized(2.60F, 1.30F)" in entities


def test_glow_squid_hitbox_contains_the_scaled_exact_mesh():
    minimum, maximum = _bounds("glow_squid")
    scale = 1.15
    visible_width = max(maximum[0] - minimum[0], maximum[2] - minimum[2]) * scale / 16
    visible_height = (maximum[1] - minimum[1]) * scale / 16
    entities = (ROOT / "src/main/java/com/Momik/usless_mobs/registry/ModEntities.java").read_text()

    assert visible_width <= 1.45
    assert visible_height <= 1.80
    assert ".sized(1.45F, 1.80F)" in entities


def test_continuous_exact_meshes_have_no_unweighted_per_region_rotation():
    source = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactMobMeshLayer.java").read_text()
    assert "case LIVING_BOSS, WEB_CAVE_SPIDER, OCTOPUS, SQUID, GLOW_SQUID," in source
    assert "WITCH_BOSS, LIVING_BAT, ROOTED_HUSK, POLAR_BEAR, FROST_STRAY," in source
    assert "CORAL_DROWNED -> true" in source
    assert "AXOLOTL, OCELOT -> true" in source
    assert "if (usesRigidRootAnimation())" in source

    allay = (ROOT / "src/main/java/com/Momik/usless_mobs/client/HelpingAllayExactLayer.java").read_text()
    # One whole-model yaw aligns the approved +Z source front. There must be no
    # additional unweighted per-region rotations in this layer.
    assert allay.count("poseStack.mulPose(") == 1
    assert "rotationDegrees(HELPING_ALLAY_MODEL_YAW)" in allay


def test_helping_allay_uses_weighted_action_wing_arm_head_and_core_deformation():
    pose = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactWeightedRigPose.java").read_text()
    rig = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactWeightedRig.java").read_text()
    layer = (ROOT / "src/main/java/com/Momik/usless_mobs/client/HelpingAllayExactLayer.java").read_text()

    assert "void updateHelpingAllay(" in pose
    assert "ALLAY_RIGHT_WING" in pose
    assert "ALLAY_RIGHT_WING_TIP" in pose
    assert "ALLAY_RIGHT_ARM" in pose
    assert "ALLAY_HEAD" in pose
    assert "ALLAY_SOUL_CORE" in pose
    assert "allay.action()" in rig
    assert "this.weightedRig.render(" in layer
    assert "BonePose animation = BonePose.ZERO;" not in layer


def test_squid_uses_continuous_surface_swim_deformation_without_region_rotation():
    mesh = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactMobMesh.java").read_text()
    layer = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactMobMeshLayer.java").read_text()

    assert "void renderSquidBone(" in mesh
    assert "deformSquidVertex(" in mesh
    assert "float tipWeight" in mesh
    assert "this.mesh.renderSquidBone(" in layer
    assert "entity.isInWater()" in layer
    assert "case LIVING_BOSS, WEB_CAVE_SPIDER, OCTOPUS, SQUID, GLOW_SQUID," in layer


def test_octopus_uses_continuous_eight_arm_action_deformation():
    mesh = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactMobMesh.java").read_text()
    layer = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactMobMeshLayer.java").read_text()

    assert "void renderOctopusBone(" in mesh
    assert "deformOctopusVertex(" in mesh
    assert "float tentacleTipWeight" in mesh
    assert "OctopusEntity.ACTION_GRAB" in mesh
    assert "OctopusEntity.ACTION_INK" in mesh
    assert "this.mesh.renderOctopusBone(" in layer


def test_octopus_squeezed_visuals_fit_the_synchronised_small_hitbox():
    layer = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactMobMeshLayer.java").read_text()

    assert "poseStack.scale(0.49F, 0.55F, 0.49F)" in layer


def test_witch_boss_uses_seam_safe_humanoid_deformation():
    layer = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactMobMeshLayer.java").read_text()

    assert "|| this.variant == CustomMob3DModel.Variant.WITCH_BOSS" in layer
    assert "this.mesh.renderHumanoidBone(" in layer


def test_living_bat_uses_seam_safe_wing_and_tip_deformation():
    mesh = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactMobMesh.java").read_text()
    layer = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactMobMeshLayer.java").read_text()

    assert "void renderBatBone(" in mesh
    assert "deformBatVertex(" in mesh
    assert "float wingTipWeight" in mesh
    assert "this.mesh.renderBatBone(" in layer
    assert "bat.isResting()" in layer


def test_rooted_husk_uses_seam_safe_humanoid_walk_and_attack_deformation():
    mesh = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactMobMesh.java").read_text()
    layer = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactMobMeshLayer.java").read_text()

    assert "void renderHumanoidBone(" in mesh
    assert "|| this.variant == CustomMob3DModel.Variant.ROOTED_HUSK)" in layer
    assert "entity instanceof RootedHuskEntity husk && husk.isAggressive()" in layer


def test_rooted_husk_runtime_front_and_held_weapon_share_the_correct_forward_axis():
    mesh_layer = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactMobMeshLayer.java").read_text()
    item_layer = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactHeldItemLayer.java").read_text()

    # Negative-Z native sources already match LivingEntityRenderer's frame.
    # Mesh and hand anchor must use the same orientation.
    assert "case OCELOT, ROOTED_HUSK -> 0F;" in mesh_layer
    assert "case ROOTED_HUSK -> 0F;" in item_layer
    assert "poseStack.mulPose(Axis.YP.rotationDegrees(modelYaw));" in item_layer
    assert "if (modelYaw != 0F && this.weightedRig == null)" in item_layer
    assert "poseStack.mulPose(Axis.YP.rotationDegrees(-modelYaw));" in item_layer
    assert 'this.weightedRig.applyAnchor(poseStack, "axe_anchor")' in item_layer
    assert "if (weightedHuskGrip)" in item_layer
    assert "poseStack.translate((leftHand ? -1.0F : 1.0F) / 16.0F, 0.0F, 0.0F);" in item_layer
    assert "this.rigPose.rootedHuskMainHand(poseStack, arm)" in item_layer
    assert "void rootedHuskMainHand(PoseStack poseStack, HumanoidArm arm)" in (
        ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactRigPose.java"
    ).read_text()


def test_glow_squid_uses_vertical_continuous_tentacle_deformation():
    mesh = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactMobMesh.java").read_text()
    layer = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactMobMeshLayer.java").read_text()

    assert "void renderGlowSquidBone(" in mesh
    assert "deformGlowSquidVertex(" in mesh
    assert "this.mesh.renderGlowSquidBone(" in layer
    assert "CustomMob3DModel.Variant.GLOW_SQUID" in layer


def test_polar_bear_uses_continuous_walk_deformation_without_split_seams():
    mesh = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactMobMesh.java").read_text()
    layer = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactMobMeshLayer.java").read_text()

    assert "void renderQuadrupedBone(" in mesh
    assert "deformQuadrupedVertex(" in mesh
    assert "float pawWeight" in mesh
    assert "this.mesh.renderQuadrupedBone(" in layer
    assert "CustomMob3DModel.Variant.POLAR_BEAR" in layer


def test_living_boss_uses_continuous_quadruped_walk_deformation_without_split_seams():
    mesh = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactMobMesh.java").read_text()
    layer = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactMobMeshLayer.java").read_text()

    assert "void renderQuadrupedBone(" in mesh
    assert "deformQuadrupedVertex(" in mesh
    assert "this.mesh.renderQuadrupedBone(" in layer
    assert "this.variant == CustomMob3DModel.Variant.LIVING_BOSS" in layer


def test_frost_stray_uses_continuous_humanoid_deformation_and_regenerated_forward_axis():
    mesh = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactMobMesh.java").read_text()
    layer = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactMobMeshLayer.java").read_text()

    assert "void renderHumanoidBone(" in mesh
    assert "deformHumanoidVertex(" in mesh
    assert "this.mesh.renderHumanoidBone(" in layer
    assert "case FROST_STRAY -> 180F" not in layer


def test_frost_stray_visible_arms_follow_its_aggressive_bow_pose():
    mesh = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactMobMesh.java").read_text()
    layer = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactMobMeshLayer.java").read_text()
    pose = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactRigPose.java").read_text()

    assert "entity instanceof AbstractSkeleton skeleton && skeleton.isAggressive()" in layer
    assert "renderFrostStrayBone(" in mesh
    assert "this.bowBlend = aimingBow ? 1.0F : 0.0F;" in pose
    assert "entity.getTicksUsingItem()" not in pose
    assert "frostStrayMainHand(" in pose
    assert "FROST_STRAY_HAND_X = 0.18F" in pose
    assert "side * FROST_STRAY_HAND_X, 0.78F" in pose


def test_frost_stray_ice_volley_keeps_the_visible_mesh_and_bow_in_the_aiming_pose():
    entity = (ROOT / "src/main/java/com/Momik/usless_mobs/entity/FrostStrayEntity.java").read_text()
    pose = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactRigPose.java").read_text()

    assert "EntityDataAccessor<Boolean> ICE_VOLLEY_CHARGING" in entity
    assert "this.entityData.define(ICE_VOLLEY_CHARGING, false);" in entity
    assert "this.entityData.set(ICE_VOLLEY_CHARGING, true);" in entity
    assert "this.entityData.set(ICE_VOLLEY_CHARGING, false);" in entity
    assert "boolean isIceVolleyCharging()" in entity
    assert "frost.isIceVolleyCharging()" in pose


def test_web_cave_spider_uses_continuous_eight_leg_walk_deformation():
    mesh = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactMobMesh.java").read_text()
    layer = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactMobMeshLayer.java").read_text()

    assert "void renderSpiderBone(" in mesh
    assert "deformSpiderVertex(" in mesh
    assert "float legTipWeight" in mesh
    assert "this.mesh.renderSpiderBone(" in layer
    assert "this.variant == CustomMob3DModel.Variant.WEB_CAVE_SPIDER" in layer


def test_living_boss_and_web_cave_spider_expose_seam_safe_melee_telegraphs():
    mesh = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactMobMesh.java").read_text()
    layer = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactMobMeshLayer.java").read_text()

    assert "float attackProgress = entity.getAttackAnim(partialTicks);" in layer
    assert "entity instanceof Ravager ravager && ravager.getAttackTick() > 0" in layer
    assert "1.0F - (ravager.getAttackTick() - partialTicks) / 10.0F" in layer
    assert "renderSpiderBone(bone, poseStack, buffer, materialLight, overlay," in layer
    assert "this.rigPose, attackProgress" in layer
    assert "limbSwing, limbSwingAmount, netHeadYaw, headPitch, attackProgress," in layer
    assert "float attackProgress" in mesh
    assert "float attackLunge = Mth.sin(Mth.sqrt(attackProgress) * Mth.PI);" in mesh
    assert "float biteWeight" in mesh
    assert "float bossLungeWeight" in mesh


def test_ocelot_rigid_surface_shows_attacks_without_stretching_seams():
    layer = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactMobMeshLayer.java").read_text()
    pose = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactWeightedRigPose.java").read_text()

    assert "this.weightedRig.update(" in layer
    assert "updateOcelot(" in pose
    assert "OCELOT_JAW" in pose
    assert "OCELOT_FRONT_PAW_LEFT" in pose


def test_coral_drowned_uses_continuous_humanoid_swim_deformation():
    mesh = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactMobMesh.java").read_text()
    layer = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactMobMeshLayer.java").read_text()

    assert "void renderHumanoidBone(" in mesh
    assert "boolean swimming" in mesh
    assert "CustomMob3DModel.Variant.CORAL_DROWNED" in layer
    assert "entity.isInWater()" in layer
    assert "case CORAL_DROWNED -> 90F" not in layer
    assert "case CORAL_DROWNED -> -90F" not in layer


def test_coral_drowned_visible_arms_follow_its_aggressive_attack_pose():
    mesh = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactMobMesh.java").read_text()
    layer = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactMobMeshLayer.java").read_text()
    pose = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactRigPose.java").read_text()

    assert "boolean aggressiveMelee" in mesh
    assert "aggressiveMelee" in pose
    assert "humanoidArmAngle(" in pose
    assert "rigPose.humanoidArmAngle(" in mesh
    assert "entity instanceof CoralDrownedEntity drowned && drowned.isAggressive()" in layer


def test_axolotl_uses_the_reviewed_weighted_rig_and_positive_z_front():
    layer = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactMobMeshLayer.java").read_text()
    renderer = (ROOT / "src/main/java/com/Momik/usless_mobs/client/LivingAxolotlRenderer.java").read_text()
    rig = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactWeightedRig.java").read_text()

    assert "CustomMob3DModel.Variant.AXOLOTL,\n                CustomMobModelLayers.AXOLOTL_MINECRAFT_NATIVE_TEXTURE, weightedRig" in renderer
    assert 'case AXOLOTL -> RigVariant.AXOLOTL;' in rig
    assert "this.weightedRig.update(" in layer
    assert "this.weightedRig.render(" in layer
    # This reviewed Tripo export has its broad face and gills on +Z, whereas
    # Minecraft model geometry faces local -Z before LivingEntityRenderer yaw.
    assert "case AXOLOTL -> 180F" in layer


def test_axolotl_gill_field_reaches_the_regenerated_external_fronds():
    source = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactMobMesh.java").read_text()
    parts = decode_mesh((MESH_ROOT / "axolotl.mesh").read_bytes())
    positions = [
        tuple(coordinate / 16.0 for coordinate in corner[0])
        for part in parts.values()
        for face in part["faces"]
        for corner in face
    ]

    def clamp(value):
        return max(0.0, min(1.0, value))

    # The regenerated model's external gill/frond silhouette occupies the
    # upper lateral rear of the body. The runtime field must strongly reach
    # those surfaces while excluding the face and the feet.
    weights = [
        clamp((abs(x) - 0.24) / 0.08)
        * clamp((z - 0.08) / 0.08)
        * clamp((0.34 - z) / 0.08)
        * clamp((1.28 - y) / 0.10)
        for x, y, z in positions
    ]

    strongly_animated = [
        position for position, weight in zip(positions, weights) if weight >= 0.75
    ]
    assert max(weights) == 1.0
    assert len(strongly_animated) >= len(positions) * 0.05
    assert all(position[2] > 0.15 for position in strongly_animated)
    assert all(position[1] < 1.22 for position in strongly_animated)
    assert "(Math.abs(x) - 0.24F) / 0.08F" in source
    assert "(z - 0.08F) / 0.08F" in source
    assert "(0.34F - z) / 0.08F" in source
    assert "(1.28F - y) / 0.10F" in source


def test_ocelot_has_independent_rigid_leg_tail_head_and_pounce_bones():
    rig = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactWeightedRig.java").read_text()
    pose = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactWeightedRigPose.java").read_text()
    layer = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactMobMeshLayer.java").read_text()

    assert '"ear_left", "ear_right"' in rig
    assert '"front_upper_left", "front_lower_left", "front_paw_left"' in rig
    assert '"tail_base", "tail_mid", "tail_curve", "tail_tip", "tail_tip_end"' in rig
    assert "setOcelotLeg(" in pose
    assert "setOcelotAttack(" in pose
    assert "supportWeight" in pose
    assert "OCELOT_TAIL_CURVE" in pose
    assert "OCELOT_TAIL_TIP_END" in pose
    assert "this.weightedRig.render(" in layer
    assert "CustomMob3DModel.Variant.OCELOT" in layer


def test_runtime_loader_accepts_verified_high_detail_tripo_regions():
    source = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactMobMesh.java").read_text()
    glow_report = __import__("json").loads(
        (MESH_ROOT / "glow_squid.report.json").read_text(encoding="utf-8")
    )
    largest_verified_region = max(glow_report["bones"].values())

    assert 50_000 <= largest_verified_region <= 110_000
    assert "MAX_FACES_PER_BONE = 1_000_000" in source


def test_legacy_unweighted_mesh_dimensions_and_registry_values():
    # This covers only .mesh fallbacks. Native/weighted candidates require their
    # own decoded .skinmesh body-origin checks; this is not their visual gate.
    # Minecraft hitboxes are square in X/Z, so width must cover the longer
    # horizontal visual axis. Values mirror the renderer scales and registry.
    contracts = {
        "living_boss": (1.35, 3.70, 2.95),
        "web_cave_spider": (1.80, 1.30, 0.56),
        "octopus": (1.40, 1.50, 1.40),
        "witch_boss": (1.00, 1.15, 1.95),
        "helping_allay": (1.35, 0.95, 0.90),
        "squid": (1.80, 2.60, 1.30),
        "glow_squid": (1.15, 1.45, 1.80),
        "living_bat": (1.60, 0.90, 0.65),
        "rooted_husk": (1.10, 1.10, 2.15),
        "polar_bear": (1.00, 1.90, 1.40),
        "frost_stray": (1.00, 1.10, 1.95),
        "coral_drowned": (1.00, 1.40, 1.95),
        "axolotl": (1.00, 1.60, 0.65),
        "ocelot": (1.00, 1.70, 1.15),
    }
    registry_names = {
        "squid": "living_squid",
        "glow_squid": "living_glow_squid",
        "polar_bear": "living_polar_bear",
        "axolotl": "living_axolotl",
        "ocelot": "living_ocelot",
    }

    entities = (ROOT / "src/main/java/com/Momik/usless_mobs/registry/ModEntities.java").read_text()

    for name, (scale, hitbox_width, hitbox_height) in contracts.items():
        minimum, maximum = _bounds(name)
        visual_width = max(maximum[0] - minimum[0], maximum[2] - minimum[2]) * scale / 16
        visual_height = (maximum[1] - minimum[1]) * scale / 16
        assert visual_width <= hitbox_width + 0.01, (name, visual_width, hitbox_width)
        assert visual_height <= hitbox_height + 0.01, (name, visual_height, hitbox_height)

        registry_name = registry_names.get(name, name)
        registry_match = re.search(
            rf'ENTITY_TYPES\.register\("{registry_name}"[\s\S]*?\.sized\(([0-9.]+)F, ([0-9.]+)F\)',
            entities,
        )
        assert registry_match is not None, (name, "missing registered entity dimensions")
        assert float(registry_match.group(1)) == hitbox_width, (name, registry_match.group(1), hitbox_width)
        assert float(registry_match.group(2)) == hitbox_height, (name, registry_match.group(2), hitbox_height)


def test_web_cave_spider_has_distinct_elite_scale_hitbox_and_shadow():
    layer = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactMobMeshLayer.java").read_text()
    entities = (ROOT / "src/main/java/com/Momik/usless_mobs/registry/ModEntities.java").read_text()
    renderer = (ROOT / "src/main/java/com/Momik/usless_mobs/client/WebCaveSpiderRenderer.java").read_text()

    assert "case WEB_CAVE_SPIDER -> 1.80F;" in layer
    assert ".sized(1.30F, 0.56F)" in entities
    assert "this.shadowRadius = 0.65F;" in renderer


def test_living_boss_has_boss_scale_matching_hitbox_and_shadow():
    layer = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactMobMeshLayer.java").read_text()
    entities = (ROOT / "src/main/java/com/Momik/usless_mobs/registry/ModEntities.java").read_text()
    renderer = (ROOT / "src/main/java/com/Momik/usless_mobs/client/LivingBossRenderer.java").read_text()

    assert "case LIVING_BOSS -> 1.35F;" in layer
    assert ".sized(3.70F, 2.95F)" in entities
    assert "this.shadowRadius = 1.45F;" in renderer


def test_exact_mesh_animation_uses_distance_lod_without_changing_near_geometry():
    layer = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactMobMeshLayer.java").read_text()
    lod = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactAnimationLod.java").read_text()

    assert "NEAR_DISTANCE_SQUARED = 144.0D" in lod
    assert "MID_DISTANCE_SQUARED = 576.0D" in lod
    assert "entity.distanceToSqr(cameraPosition)" in layer
    assert "boolean animateSurface =" in layer
    assert "if (!animateSurface)" in layer
    assert "this.mesh.renderBone(bone, poseStack, buffer, materialLight, overlay);" in layer


def test_static_exact_mesh_renderer_reuses_its_face_normal_vector():
    mesh = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactMobMesh.java").read_text()
    render_bone = mesh[mesh.index("void renderBone("):mesh.index("void renderSquidBone(")]

    assert "Vector3f normal = this.renderScratch.normal;" in render_bone
    assert "new Vector3f" not in render_bone
    assert "normal.set(" in render_bone
    assert "normalMatrix.transform(normal);" in render_bone
    assert "normalMatrix.transform(new Vector3f(" not in render_bone


def test_exact_mesh_vertex_emission_does_not_allocate_per_vertex_vectors():
    mesh = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactMobMesh.java").read_text()
    emitters = mesh[mesh.index("private static void emitVertex("):mesh.index("private static int readIntLe(")]

    assert "new Vector4f" not in emitters
    assert "pose.m00()" in emitters
    assert "pose.m30()" in emitters


def test_animated_exact_mesh_reuses_face_normal_scratch_vectors():
    mesh = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactMobMesh.java").read_text()

    assert ".cross(new Vector3f" not in mesh
    assert "calculateFaceNormal(first, second, third, normal, edge);" in mesh
    assert "private static void calculateFaceNormal(" in mesh


def test_exact_mesh_deformation_writes_into_reused_vertex_vectors():
    mesh = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactMobMesh.java").read_text()
    deformation = mesh[mesh.index("private static void deformBatVertex("):mesh.index("private static MeshPart readPart(")]

    assert "private static Vector3f deform" not in deformation
    assert "return new Vector3f" not in deformation
    assert "Vector3f output" in deformation
