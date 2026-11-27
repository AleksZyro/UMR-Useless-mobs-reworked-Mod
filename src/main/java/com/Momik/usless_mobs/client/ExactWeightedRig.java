package com.Momik.usless_mobs.client;

import com.Momik.usless_mobs.entity.RootedHuskEntity;
import com.Momik.usless_mobs.entity.LivingOcelotEntity;
import com.Momik.usless_mobs.entity.WebCaveSpiderEntity;
import com.Momik.usless_mobs.entity.HelpingAllayEntity;
import com.Momik.usless_mobs.entity.FrostStrayEntity;
import com.Momik.usless_mobs.entity.CoralDrownedEntity;
import com.Momik.usless_mobs.entity.LivingAxolotlEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.server.packs.resources.ResourceManager;
import net.minecraft.world.entity.LivingEntity;

import java.io.IOException;
import java.util.List;

/** One shared mesh and pose instance for a renderer and all of its exact-mesh layers. */
final class ExactWeightedRig {
    private enum RigVariant {
        ROOTED_HUSK,
        OCELOT,
        WEB_CAVE_SPIDER,
        HELPING_ALLAY,
        FROST_STRAY,
        CORAL_DROWNED,
        AXOLOTL
    }

    private static final List<String> ROOTED_HUSK_BONES = List.of(
            "root", "pelvis", "spine_lower", "chest", "neck", "head",
            "upper_arm_left", "lower_arm_left", "hand_left",
            "upper_arm_right", "lower_arm_right", "hand_right", "axe_anchor",
            "thigh_left", "shin_left", "foot_left",
            "thigh_right", "shin_right", "foot_right");
    private static final List<String> OCELOT_BONES = List.of(
            "root", "pelvis", "spine_mid", "chest", "neck", "head", "jaw",
            "ear_left", "ear_right",
            "front_upper_left", "front_lower_left", "front_paw_left",
            "front_upper_right", "front_lower_right", "front_paw_right",
            "hind_thigh_left", "hind_shin_left", "hind_paw_left",
            "hind_thigh_right", "hind_shin_right", "hind_paw_right",
            "tail_base", "tail_mid", "tail_curve", "tail_tip", "tail_tip_end");
    private static final List<String> WEB_CAVE_SPIDER_BONES = List.of(
            "root", "body",
            "web_leg_0", "web_leg_1", "web_leg_2", "web_leg_3",
            "web_leg_4", "web_leg_5", "web_leg_6", "web_leg_7");
    private static final List<String> HELPING_ALLAY_BONES = List.of(
            "root", "body", "head", "right_arm", "item_anchor", "left_arm",
            "right_wing", "right_wing_tip", "left_wing", "left_wing_tip", "soul_core");
    private static final List<String> FROST_STRAY_BONES = List.of(
            "root", "body", "head",
            "upper_arm_right", "lower_arm_right", "hand_right", "bow_anchor_right",
            "upper_arm_left", "lower_arm_left", "hand_left", "bow_anchor_left",
            "thigh_right", "shin_right", "foot_right",
            "thigh_left", "shin_left", "foot_left");
    private static final List<String> CORAL_DROWNED_BONES = List.of(
            "root", "body", "head",
            "upper_arm_right", "lower_arm_right", "hand_right", "item_anchor_right",
            "upper_arm_left", "lower_arm_left", "hand_left", "item_anchor_left",
            "thigh_right", "shin_right", "foot_right",
            "thigh_left", "shin_left", "foot_left");
    private static final List<String> AXOLOTL_BONES = List.of(
            "root", "body", "head",
            "gill_upper_left", "gill_middle_left", "gill_lower_left",
            "gill_upper_right", "gill_middle_right", "gill_lower_right",
            "tail_base", "tail_mid", "tail_tip",
            "front_upper_left", "front_lower_left", "front_paw_left",
            "front_upper_right", "front_lower_right", "front_paw_right",
            "rear_upper_left", "rear_lower_left", "rear_paw_left",
            "rear_upper_right", "rear_lower_right", "rear_paw_right");

    private final RigVariant variant;
    private final ExactWeightedMobMesh mesh;
    private final ExactWeightedRigPose pose;

    private ExactWeightedRig(RigVariant variant, ExactWeightedMobMesh mesh) {
        this.variant = variant;
        this.mesh = mesh;
        this.pose = new ExactWeightedRigPose(mesh);
    }

    static ExactWeightedRig load(ResourceManager resourceManager,
                                 CustomMob3DModel.Variant variant) {
        RigVariant rigVariant = switch (variant) {
            case ROOTED_HUSK -> RigVariant.ROOTED_HUSK;
            case OCELOT -> RigVariant.OCELOT;
            case WEB_CAVE_SPIDER -> RigVariant.WEB_CAVE_SPIDER;
            case FROST_STRAY -> RigVariant.FROST_STRAY;
            case CORAL_DROWNED -> RigVariant.CORAL_DROWNED;
            case AXOLOTL -> RigVariant.AXOLOTL;
            default -> throw new IllegalArgumentException(
                    "Variant has no approved weighted Tripo rig: " + variant);
        };
        return load(resourceManager, rigVariant);
    }

    static ExactWeightedRig loadHelpingAllay(ResourceManager resourceManager) {
        return load(resourceManager, RigVariant.HELPING_ALLAY);
    }

    private static ExactWeightedRig load(ResourceManager resourceManager,
                                         RigVariant variant) {
        String mobName;
        List<String> bones;
        switch (variant) {
            case ROOTED_HUSK -> {
                mobName = "rooted_husk";
                bones = ROOTED_HUSK_BONES;
            }
            case OCELOT -> {
                mobName = "ocelot";
                bones = OCELOT_BONES;
            }
            case WEB_CAVE_SPIDER -> {
                mobName = "web_cave_spider";
                bones = WEB_CAVE_SPIDER_BONES;
            }
            case HELPING_ALLAY -> {
                mobName = "helping_allay";
                bones = HELPING_ALLAY_BONES;
            }
            case FROST_STRAY -> {
                mobName = "frost_stray";
                bones = FROST_STRAY_BONES;
            }
            case CORAL_DROWNED -> {
                mobName = "coral_drowned";
                bones = CORAL_DROWNED_BONES;
            }
            case AXOLOTL -> {
                mobName = "axolotl";
                bones = AXOLOTL_BONES;
            }
            default -> throw new IllegalStateException(
                    "Missing weighted rig resource for " + variant);
        }
        try {
            return new ExactWeightedRig(
                    variant, ExactWeightedMobMesh.load(resourceManager, mobName, bones));
        } catch (IOException exception) {
            throw new IllegalStateException(
                    "Unable to load weighted Tripo mesh for " + variant, exception);
        }
    }

    void update(LivingEntity entity, float limbSwing, float limbSwingAmount,
                float ageInTicks, float netHeadYaw, float headPitch,
                float attackProgress, float partialTicks) {
        switch (this.variant) {
            case ROOTED_HUSK -> {
                if (!(entity instanceof RootedHuskEntity husk)) {
                    throw new IllegalStateException("Rooted Husk rig used by " + entity.getType());
                }
                if (husk.isAxeAttacking()) attackProgress = husk.getAxeAttackProgress(partialTicks);
                this.pose.updateRootedHusk(limbSwing, limbSwingAmount, ageInTicks,
                        netHeadYaw, headPitch, attackProgress, husk.getMainArm());
            }
            case OCELOT -> {
                if (!(entity instanceof LivingOcelotEntity ocelot)) {
                    throw new IllegalStateException("Ocelot rig used by " + entity.getType());
                }
                this.pose.updateOcelot(limbSwing, limbSwingAmount, ageInTicks,
                        netHeadYaw, headPitch, ocelot.isSprinting(), !ocelot.onGround(),
                        ocelot.getActionState(), ocelot.getAttackProgress(partialTicks));
            }
            case WEB_CAVE_SPIDER -> {
                if (!(entity instanceof WebCaveSpiderEntity spider)) {
                    throw new IllegalStateException("Web Cave Spider rig used by " + entity.getType());
                }
                this.pose.updateWebCaveSpider(limbSwing, limbSwingAmount, ageInTicks,
                        Math.max(attackProgress, spider.getWebCastProgress(partialTicks)));
            }
            case HELPING_ALLAY -> {
                if (!(entity instanceof HelpingAllayEntity allay)) {
                    throw new IllegalStateException("Helping Allay rig used by " + entity.getType());
                }
                this.pose.updateHelpingAllay(ageInTicks, netHeadYaw, headPitch, allay.action());
            }
            case FROST_STRAY -> {
                if (!(entity instanceof FrostStrayEntity stray)) {
                    throw new IllegalStateException("Frost Stray rig used by " + entity.getType());
                }
                this.pose.updateFrostStray(limbSwing, limbSwingAmount,
                        netHeadYaw, headPitch,
                        stray.isAggressive() || stray.isIceVolleyCharging());
            }
            case CORAL_DROWNED -> {
                if (!(entity instanceof CoralDrownedEntity drowned)) {
                    throw new IllegalStateException("Coral Drowned rig used by " + entity.getType());
                }
                this.pose.updateCoralDrowned(limbSwing, limbSwingAmount, ageInTicks,
                        netHeadYaw, headPitch, drowned.isInWater(), drowned.isAggressive());
            }
            case AXOLOTL -> {
                if (!(entity instanceof LivingAxolotlEntity axolotl)) {
                    throw new IllegalStateException("Axolotl rig used by " + entity.getType());
                }
                this.pose.updateAxolotl(limbSwing, limbSwingAmount, ageInTicks,
                        netHeadYaw, headPitch, axolotl.isInWater(), attackProgress);
            }
        }
        BackgroundVisualQa.recordPose(entity, this.pose, ageInTicks);
    }

    void reset() {
        this.pose.reset();
    }

    void render(PoseStack poseStack, VertexConsumer buffer,
                int packedLight, int packedOverlay) {
        this.mesh.render(poseStack, buffer, packedLight, packedOverlay, this.pose.matrices());
    }

    void renderRestPose(PoseStack poseStack, VertexConsumer buffer,
                        int packedLight, int packedOverlay) {
        this.mesh.renderRestPose(poseStack, buffer, packedLight, packedOverlay);
    }

    void applyAnchor(PoseStack poseStack, String boneName) {
        int bone = this.mesh.boneIndex(boneName);
        if (bone < 0) {
            throw new IllegalArgumentException(
                    "Weighted " + this.variant + " rig has no anchor " + boneName);
        }
        this.pose.applyTo(poseStack, bone);
        poseStack.translate(
                this.mesh.pivotX(bone), this.mesh.pivotY(bone), this.mesh.pivotZ(bone));
    }
}
