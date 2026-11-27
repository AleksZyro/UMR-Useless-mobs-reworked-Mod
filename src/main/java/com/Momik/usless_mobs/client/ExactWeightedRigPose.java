package com.Momik.usless_mobs.client;

import com.Momik.usless_mobs.entity.HelpingAllayEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.HumanoidArm;
import org.joml.Matrix4f;

/** Hierarchical, allocation-free pose state for approved weighted Tripo rigs. */
final class ExactWeightedRigPose {
    private static final com.google.gson.Gson SNAPSHOT_JSON = new com.google.gson.Gson();
    private static final byte ATTACK_NONE = 0;
    private static final byte ATTACK_POUNCE_BITE = 1;
    private static final byte ATTACK_REAR_SCRATCH = 2;

    private final ExactWeightedMobMesh mesh;
    private final Matrix4f[] local;
    private final Matrix4f[] world;

    private final int HUSK_HEAD;
    private final int HUSK_CHEST;
    private final int HUSK_UPPER_ARM_LEFT;
    private final int HUSK_LOWER_ARM_LEFT;
    private final int HUSK_HAND_LEFT;
    private final int HUSK_UPPER_ARM_RIGHT;
    private final int HUSK_LOWER_ARM_RIGHT;
    private final int HUSK_HAND_RIGHT;
    private final int HUSK_THIGH_LEFT;
    private final int HUSK_SHIN_LEFT;
    private final int HUSK_FOOT_LEFT;
    private final int HUSK_THIGH_RIGHT;
    private final int HUSK_SHIN_RIGHT;
    private final int HUSK_FOOT_RIGHT;

    private final int OCELOT_PELVIS;
    private final int OCELOT_SPINE_MID;
    private final int OCELOT_CHEST;
    private final int OCELOT_HEAD;
    private final int OCELOT_JAW;
    private final int OCELOT_EAR_LEFT;
    private final int OCELOT_EAR_RIGHT;
    private final int OCELOT_FRONT_UPPER_LEFT;
    private final int OCELOT_FRONT_LOWER_LEFT;
    private final int OCELOT_FRONT_PAW_LEFT;
    private final int OCELOT_FRONT_UPPER_RIGHT;
    private final int OCELOT_FRONT_LOWER_RIGHT;
    private final int OCELOT_FRONT_PAW_RIGHT;
    private final int OCELOT_HIND_THIGH_LEFT;
    private final int OCELOT_HIND_SHIN_LEFT;
    private final int OCELOT_HIND_PAW_LEFT;
    private final int OCELOT_HIND_THIGH_RIGHT;
    private final int OCELOT_HIND_SHIN_RIGHT;
    private final int OCELOT_HIND_PAW_RIGHT;
    private final int OCELOT_TAIL_BASE;
    private final int OCELOT_TAIL_MID;
    private final int OCELOT_TAIL_CURVE;
    private final int OCELOT_TAIL_TIP;
    private final int OCELOT_TAIL_TIP_END;

    private final int SPIDER_BODY;
    private final int SPIDER_LEG_0;
    private final int SPIDER_LEG_1;
    private final int SPIDER_LEG_2;
    private final int SPIDER_LEG_3;
    private final int SPIDER_LEG_4;
    private final int SPIDER_LEG_5;
    private final int SPIDER_LEG_6;
    private final int SPIDER_LEG_7;

    private final int ALLAY_HEAD;
    private final int ALLAY_RIGHT_ARM;
    private final int ALLAY_LEFT_ARM;
    private final int ALLAY_RIGHT_WING;
    private final int ALLAY_RIGHT_WING_TIP;
    private final int ALLAY_LEFT_WING;
    private final int ALLAY_LEFT_WING_TIP;
    private final int ALLAY_SOUL_CORE;

    private final int FROST_HEAD;
    private final int FROST_UPPER_ARM_RIGHT;
    private final int FROST_LOWER_ARM_RIGHT;
    private final int FROST_HAND_RIGHT;
    private final int FROST_UPPER_ARM_LEFT;
    private final int FROST_LOWER_ARM_LEFT;
    private final int FROST_HAND_LEFT;
    private final int FROST_THIGH_RIGHT;
    private final int FROST_SHIN_RIGHT;
    private final int FROST_FOOT_RIGHT;
    private final int FROST_THIGH_LEFT;
    private final int FROST_SHIN_LEFT;
    private final int FROST_FOOT_LEFT;

    private final int CORAL_BODY;
    private final int CORAL_HEAD;
    private final int CORAL_UPPER_ARM_RIGHT;
    private final int CORAL_LOWER_ARM_RIGHT;
    private final int CORAL_HAND_RIGHT;
    private final int CORAL_UPPER_ARM_LEFT;
    private final int CORAL_LOWER_ARM_LEFT;
    private final int CORAL_HAND_LEFT;
    private final int CORAL_THIGH_RIGHT;
    private final int CORAL_SHIN_RIGHT;
    private final int CORAL_FOOT_RIGHT;
    private final int CORAL_THIGH_LEFT;
    private final int CORAL_SHIN_LEFT;
    private final int CORAL_FOOT_LEFT;

    private final int AXOLOTL_BODY;
    private final int AXOLOTL_HEAD;
    private final int AXOLOTL_TAIL_BASE;
    private final int AXOLOTL_TAIL_MID;
    private final int AXOLOTL_TAIL_TIP;
    private final int AXOLOTL_FRONT_UPPER_LEFT;
    private final int AXOLOTL_FRONT_LOWER_LEFT;
    private final int AXOLOTL_FRONT_PAW_LEFT;
    private final int AXOLOTL_FRONT_UPPER_RIGHT;
    private final int AXOLOTL_FRONT_LOWER_RIGHT;
    private final int AXOLOTL_FRONT_PAW_RIGHT;
    private final int AXOLOTL_REAR_UPPER_LEFT;
    private final int AXOLOTL_REAR_LOWER_LEFT;
    private final int AXOLOTL_REAR_PAW_LEFT;
    private final int AXOLOTL_REAR_UPPER_RIGHT;
    private final int AXOLOTL_REAR_LOWER_RIGHT;
    private final int AXOLOTL_REAR_PAW_RIGHT;
    private final int AXOLOTL_GILL_UPPER_LEFT;
    private final int AXOLOTL_GILL_MIDDLE_LEFT;
    private final int AXOLOTL_GILL_LOWER_LEFT;
    private final int AXOLOTL_GILL_UPPER_RIGHT;
    private final int AXOLOTL_GILL_MIDDLE_RIGHT;
    private final int AXOLOTL_GILL_LOWER_RIGHT;

    ExactWeightedRigPose(ExactWeightedMobMesh mesh) {
        this.mesh = mesh;
        this.local = new Matrix4f[mesh.boneCount()];
        this.world = new Matrix4f[mesh.boneCount()];
        for (int bone = 0; bone < mesh.boneCount(); bone++) {
            this.local[bone] = new Matrix4f();
            this.world[bone] = new Matrix4f();
        }
        this.HUSK_HEAD = mesh.boneIndex("head");
        this.HUSK_CHEST = mesh.boneIndex("chest");
        this.HUSK_UPPER_ARM_LEFT = mesh.boneIndex("upper_arm_left");
        this.HUSK_LOWER_ARM_LEFT = mesh.boneIndex("lower_arm_left");
        this.HUSK_HAND_LEFT = mesh.boneIndex("hand_left");
        this.HUSK_UPPER_ARM_RIGHT = mesh.boneIndex("upper_arm_right");
        this.HUSK_LOWER_ARM_RIGHT = mesh.boneIndex("lower_arm_right");
        this.HUSK_HAND_RIGHT = mesh.boneIndex("hand_right");
        this.HUSK_THIGH_LEFT = mesh.boneIndex("thigh_left");
        this.HUSK_SHIN_LEFT = mesh.boneIndex("shin_left");
        this.HUSK_FOOT_LEFT = mesh.boneIndex("foot_left");
        this.HUSK_THIGH_RIGHT = mesh.boneIndex("thigh_right");
        this.HUSK_SHIN_RIGHT = mesh.boneIndex("shin_right");
        this.HUSK_FOOT_RIGHT = mesh.boneIndex("foot_right");

        this.OCELOT_PELVIS = mesh.boneIndex("pelvis");
        this.OCELOT_SPINE_MID = mesh.boneIndex("spine_mid");
        this.OCELOT_CHEST = mesh.boneIndex("chest");
        this.OCELOT_HEAD = mesh.boneIndex("head");
        this.OCELOT_JAW = mesh.boneIndex("jaw");
        this.OCELOT_EAR_LEFT = mesh.boneIndex("ear_left");
        this.OCELOT_EAR_RIGHT = mesh.boneIndex("ear_right");
        this.OCELOT_FRONT_UPPER_LEFT = mesh.boneIndex("front_upper_left");
        this.OCELOT_FRONT_LOWER_LEFT = mesh.boneIndex("front_lower_left");
        this.OCELOT_FRONT_PAW_LEFT = mesh.boneIndex("front_paw_left");
        this.OCELOT_FRONT_UPPER_RIGHT = mesh.boneIndex("front_upper_right");
        this.OCELOT_FRONT_LOWER_RIGHT = mesh.boneIndex("front_lower_right");
        this.OCELOT_FRONT_PAW_RIGHT = mesh.boneIndex("front_paw_right");
        this.OCELOT_HIND_THIGH_LEFT = mesh.boneIndex("hind_thigh_left");
        this.OCELOT_HIND_SHIN_LEFT = mesh.boneIndex("hind_shin_left");
        this.OCELOT_HIND_PAW_LEFT = mesh.boneIndex("hind_paw_left");
        this.OCELOT_HIND_THIGH_RIGHT = mesh.boneIndex("hind_thigh_right");
        this.OCELOT_HIND_SHIN_RIGHT = mesh.boneIndex("hind_shin_right");
        this.OCELOT_HIND_PAW_RIGHT = mesh.boneIndex("hind_paw_right");
        this.OCELOT_TAIL_BASE = mesh.boneIndex("tail_base");
        this.OCELOT_TAIL_MID = mesh.boneIndex("tail_mid");
        this.OCELOT_TAIL_CURVE = mesh.boneIndex("tail_curve");
        this.OCELOT_TAIL_TIP = mesh.boneIndex("tail_tip");
        this.OCELOT_TAIL_TIP_END = mesh.boneIndex("tail_tip_end");
        this.SPIDER_BODY = mesh.boneIndex("body");
        this.SPIDER_LEG_0 = mesh.boneIndex("web_leg_0");
        this.SPIDER_LEG_1 = mesh.boneIndex("web_leg_1");
        this.SPIDER_LEG_2 = mesh.boneIndex("web_leg_2");
        this.SPIDER_LEG_3 = mesh.boneIndex("web_leg_3");
        this.SPIDER_LEG_4 = mesh.boneIndex("web_leg_4");
        this.SPIDER_LEG_5 = mesh.boneIndex("web_leg_5");
        this.SPIDER_LEG_6 = mesh.boneIndex("web_leg_6");
        this.SPIDER_LEG_7 = mesh.boneIndex("web_leg_7");
        this.ALLAY_HEAD = mesh.boneIndex("head");
        this.ALLAY_RIGHT_ARM = mesh.boneIndex("right_arm");
        this.ALLAY_LEFT_ARM = mesh.boneIndex("left_arm");
        this.ALLAY_RIGHT_WING = mesh.boneIndex("right_wing");
        this.ALLAY_RIGHT_WING_TIP = mesh.boneIndex("right_wing_tip");
        this.ALLAY_LEFT_WING = mesh.boneIndex("left_wing");
        this.ALLAY_LEFT_WING_TIP = mesh.boneIndex("left_wing_tip");
        this.ALLAY_SOUL_CORE = mesh.boneIndex("soul_core");
        this.FROST_HEAD = mesh.boneIndex("head");
        this.FROST_UPPER_ARM_RIGHT = mesh.boneIndex("upper_arm_right");
        this.FROST_LOWER_ARM_RIGHT = mesh.boneIndex("lower_arm_right");
        this.FROST_HAND_RIGHT = mesh.boneIndex("hand_right");
        this.FROST_UPPER_ARM_LEFT = mesh.boneIndex("upper_arm_left");
        this.FROST_LOWER_ARM_LEFT = mesh.boneIndex("lower_arm_left");
        this.FROST_HAND_LEFT = mesh.boneIndex("hand_left");
        this.FROST_THIGH_RIGHT = mesh.boneIndex("thigh_right");
        this.FROST_SHIN_RIGHT = mesh.boneIndex("shin_right");
        this.FROST_FOOT_RIGHT = mesh.boneIndex("foot_right");
        this.FROST_THIGH_LEFT = mesh.boneIndex("thigh_left");
        this.FROST_SHIN_LEFT = mesh.boneIndex("shin_left");
        this.FROST_FOOT_LEFT = mesh.boneIndex("foot_left");
        this.CORAL_BODY = mesh.boneIndex("body");
        this.CORAL_HEAD = mesh.boneIndex("head");
        this.CORAL_UPPER_ARM_RIGHT = mesh.boneIndex("upper_arm_right");
        this.CORAL_LOWER_ARM_RIGHT = mesh.boneIndex("lower_arm_right");
        this.CORAL_HAND_RIGHT = mesh.boneIndex("hand_right");
        this.CORAL_UPPER_ARM_LEFT = mesh.boneIndex("upper_arm_left");
        this.CORAL_LOWER_ARM_LEFT = mesh.boneIndex("lower_arm_left");
        this.CORAL_HAND_LEFT = mesh.boneIndex("hand_left");
        this.CORAL_THIGH_RIGHT = mesh.boneIndex("thigh_right");
        this.CORAL_SHIN_RIGHT = mesh.boneIndex("shin_right");
        this.CORAL_FOOT_RIGHT = mesh.boneIndex("foot_right");
        this.CORAL_THIGH_LEFT = mesh.boneIndex("thigh_left");
        this.CORAL_SHIN_LEFT = mesh.boneIndex("shin_left");
        this.CORAL_FOOT_LEFT = mesh.boneIndex("foot_left");
        this.AXOLOTL_BODY = mesh.boneIndex("body");
        this.AXOLOTL_HEAD = mesh.boneIndex("head");
        this.AXOLOTL_TAIL_BASE = mesh.boneIndex("tail_base");
        this.AXOLOTL_TAIL_MID = mesh.boneIndex("tail_mid");
        this.AXOLOTL_TAIL_TIP = mesh.boneIndex("tail_tip");
        this.AXOLOTL_FRONT_UPPER_LEFT = mesh.boneIndex("front_upper_left");
        this.AXOLOTL_FRONT_LOWER_LEFT = mesh.boneIndex("front_lower_left");
        this.AXOLOTL_FRONT_PAW_LEFT = mesh.boneIndex("front_paw_left");
        this.AXOLOTL_FRONT_UPPER_RIGHT = mesh.boneIndex("front_upper_right");
        this.AXOLOTL_FRONT_LOWER_RIGHT = mesh.boneIndex("front_lower_right");
        this.AXOLOTL_FRONT_PAW_RIGHT = mesh.boneIndex("front_paw_right");
        this.AXOLOTL_REAR_UPPER_LEFT = mesh.boneIndex("rear_upper_left");
        this.AXOLOTL_REAR_LOWER_LEFT = mesh.boneIndex("rear_lower_left");
        this.AXOLOTL_REAR_PAW_LEFT = mesh.boneIndex("rear_paw_left");
        this.AXOLOTL_REAR_UPPER_RIGHT = mesh.boneIndex("rear_upper_right");
        this.AXOLOTL_REAR_LOWER_RIGHT = mesh.boneIndex("rear_lower_right");
        this.AXOLOTL_REAR_PAW_RIGHT = mesh.boneIndex("rear_paw_right");
        this.AXOLOTL_GILL_UPPER_LEFT = mesh.boneIndex("gill_upper_left");
        this.AXOLOTL_GILL_MIDDLE_LEFT = mesh.boneIndex("gill_middle_left");
        this.AXOLOTL_GILL_LOWER_LEFT = mesh.boneIndex("gill_lower_left");
        this.AXOLOTL_GILL_UPPER_RIGHT = mesh.boneIndex("gill_upper_right");
        this.AXOLOTL_GILL_MIDDLE_RIGHT = mesh.boneIndex("gill_middle_right");
        this.AXOLOTL_GILL_LOWER_RIGHT = mesh.boneIndex("gill_lower_right");
        resetLocalTransforms();
        buildWorldMatrices();
    }

    void updateRootedHusk(float limbSwing, float amount, float ageInTicks,
                          float headYaw, float headPitch, float attackProgress,
                          HumanoidArm mainArm) {
        require(this.HUSK_HEAD, "rooted_husk");
        resetLocalTransforms();
        float phase = limbSwing * 0.6662F;
        setHumanoidLeg(this.HUSK_THIGH_LEFT, this.HUSK_SHIN_LEFT, this.HUSK_FOOT_LEFT,
                Mth.cos(phase) * amount);
        setHumanoidLeg(this.HUSK_THIGH_RIGHT, this.HUSK_SHIN_RIGHT, this.HUSK_FOOT_RIGHT,
                Mth.cos(phase + Mth.PI) * amount);
        setHuskArm(this.HUSK_UPPER_ARM_LEFT, this.HUSK_LOWER_ARM_LEFT, this.HUSK_HAND_LEFT,
                Mth.cos(phase + Mth.PI) * amount,
                mainArm == HumanoidArm.LEFT ? attackProgress : 0.0F);
        setHuskArm(this.HUSK_UPPER_ARM_RIGHT, this.HUSK_LOWER_ARM_RIGHT, this.HUSK_HAND_RIGHT,
                Mth.cos(phase) * amount,
                mainArm == HumanoidArm.RIGHT ? attackProgress : 0.0F);
        rotateX(this.HUSK_CHEST, Mth.sin(ageInTicks * 0.075F) * 0.015F);
        rotateHead(this.HUSK_HEAD, headYaw, headPitch, 0.55F, 0.42F);
        buildWorldMatrices();
    }

    void updateOcelot(float limbSwing, float amount, float ageInTicks,
                      float headYaw, float headPitch, boolean sprinting,
                      boolean airborne, byte attackState, float attackProgress) {
        require(this.OCELOT_HEAD, "ocelot");
        resetLocalTransforms();
        float phase = limbSwing * (sprinting ? 1.05F : 0.72F);
        float attackEnvelope = Mth.sin(Mth.clamp(attackProgress, 0.0F, 1.0F) * Mth.PI);
        float locomotionAmount = amount * (1.0F - attackEnvelope * 0.82F);
        setOcelotLeg(this.OCELOT_FRONT_UPPER_LEFT, this.OCELOT_FRONT_LOWER_LEFT,
                this.OCELOT_FRONT_PAW_LEFT, Mth.cos(phase), locomotionAmount, airborne);
        setOcelotLeg(this.OCELOT_HIND_THIGH_RIGHT, this.OCELOT_HIND_SHIN_RIGHT,
                this.OCELOT_HIND_PAW_RIGHT, Mth.cos(phase), locomotionAmount, airborne);
        setOcelotLeg(this.OCELOT_FRONT_UPPER_RIGHT, this.OCELOT_FRONT_LOWER_RIGHT,
                this.OCELOT_FRONT_PAW_RIGHT, Mth.cos(phase + Mth.PI), locomotionAmount, airborne);
        setOcelotLeg(this.OCELOT_HIND_THIGH_LEFT, this.OCELOT_HIND_SHIN_LEFT,
                this.OCELOT_HIND_PAW_LEFT, Mth.cos(phase + Mth.PI), locomotionAmount, airborne);
        float bodyCompression = Mth.abs(Mth.sin(phase)) * locomotionAmount;
        translate(this.OCELOT_SPINE_MID, 0.0F, bodyCompression * 0.018F, 0.0F);
        rotateX(this.OCELOT_CHEST, Mth.sin(phase) * locomotionAmount * 0.025F);
        rotateX(this.OCELOT_PELVIS, -Mth.sin(phase) * locomotionAmount * 0.018F);
        setOcelotAttack(attackState, attackProgress);
        setOcelotEars(ageInTicks, attackState, attackProgress);
        setOcelotTail(ageInTicks, amount, sprinting);
        rotateHead(this.OCELOT_HEAD, headYaw, headPitch, 0.55F, 0.38F);
        buildWorldMatrices();
    }

    void updateWebCaveSpider(float limbSwing, float amount, float ageInTicks,
                             float attackProgress) {
        require(this.SPIDER_BODY, "web_cave_spider");
        resetLocalTransforms();
        float gait = limbSwing * 1.45F;
        float cast = Mth.sin(Mth.clamp(attackProgress, 0.0F, 1.0F) * Mth.PI);
        float idle = Mth.sin(ageInTicks * 0.09F) * 0.018F;
        rotateX(this.SPIDER_BODY, idle - cast * 0.12F);

        setSpiderLeg(this.SPIDER_LEG_0, Mth.cos(gait), Mth.sin(gait), amount, -1.0F, cast);
        setSpiderLeg(this.SPIDER_LEG_1, Mth.cos(gait + Mth.PI), Mth.sin(gait + Mth.PI), amount, -1.0F, cast);
        setSpiderLeg(this.SPIDER_LEG_2, Mth.cos(gait), Mth.sin(gait), amount, -1.0F, cast);
        setSpiderLeg(this.SPIDER_LEG_3, Mth.cos(gait + Mth.PI), Mth.sin(gait + Mth.PI), amount, -1.0F, cast);
        setSpiderLeg(this.SPIDER_LEG_4, Mth.cos(gait + Mth.PI), Mth.sin(gait + Mth.PI), amount, 1.0F, cast);
        setSpiderLeg(this.SPIDER_LEG_5, Mth.cos(gait), Mth.sin(gait), amount, 1.0F, cast);
        setSpiderLeg(this.SPIDER_LEG_6, Mth.cos(gait + Mth.PI), Mth.sin(gait + Mth.PI), amount, 1.0F, cast);
        setSpiderLeg(this.SPIDER_LEG_7, Mth.cos(gait), Mth.sin(gait), amount, 1.0F, cast);
        buildWorldMatrices();
    }

    void updateHelpingAllay(float ageInTicks, float headYaw, float headPitch,
                            byte actionState) {
        require(this.ALLAY_HEAD, "helping_allay");
        resetLocalTransforms();
        float flapSpeed = actionState == HelpingAllayEntity.ACTION_TELEPORT ? 1.34F
                : actionState == HelpingAllayEntity.ACTION_SHIELD
                || actionState == HelpingAllayEntity.ACTION_HEAL ? 1.05F : 0.78F;
        float flapStrength = actionState == HelpingAllayEntity.ACTION_TELEPORT ? 1.05F
                : actionState == HelpingAllayEntity.ACTION_SHIELD
                || actionState == HelpingAllayEntity.ACTION_HEAL ? 0.86F : 0.62F;
        float rootFlap = Mth.sin(ageInTicks * flapSpeed) * flapStrength;
        float tipFlap = Mth.sin(ageInTicks * flapSpeed - 0.62F) * flapStrength * 0.54F;
        rotateY(this.ALLAY_RIGHT_WING, -rootFlap);
        rotateY(this.ALLAY_LEFT_WING, rootFlap);
        rotateY(this.ALLAY_RIGHT_WING_TIP, -tipFlap);
        rotateY(this.ALLAY_LEFT_WING_TIP, tipFlap);

        float rightArm;
        float leftArm;
        if (actionState == HelpingAllayEntity.ACTION_REVEAL) {
            rightArm = -1.08F;
            leftArm = -0.92F;
        } else if (actionState == HelpingAllayEntity.ACTION_SHIELD) {
            rightArm = -1.30F;
            leftArm = -1.18F;
        } else if (actionState == HelpingAllayEntity.ACTION_HEAL) {
            rightArm = -0.78F;
            leftArm = -0.64F;
        } else if (actionState == HelpingAllayEntity.ACTION_BOND) {
            rightArm = -0.62F;
            leftArm = -0.82F;
        } else if (actionState == HelpingAllayEntity.ACTION_TELEPORT) {
            rightArm = 0.34F;
            leftArm = 0.34F;
        } else {
            float idleArm = Mth.sin(ageInTicks * 0.10F) * 0.12F;
            rightArm = -idleArm;
            leftArm = idleArm;
        }
        rotateX(this.ALLAY_RIGHT_ARM, rightArm);
        rotateX(this.ALLAY_LEFT_ARM, leftArm);
        rotateHead(this.ALLAY_HEAD, headYaw, headPitch, 0.55F, 0.42F);

        float coreStrength = actionState == HelpingAllayEntity.ACTION_HEAL ? 0.30F
                : actionState == HelpingAllayEntity.ACTION_BOND ? 0.20F : 0.08F;
        float corePulse = Mth.sin(ageInTicks * 0.42F) * coreStrength;
        translate(this.ALLAY_SOUL_CORE, 0.0F, corePulse, corePulse * 0.35F);
        buildWorldMatrices();
    }

    void updateFrostStray(float limbSwing, float amount,
                          float headYaw, float headPitch, boolean aimingBow) {
        require(this.FROST_HEAD, "frost_stray");
        resetLocalTransforms();
        float phase = limbSwing * 0.6662F;
        float rightStep = Mth.cos(phase + Mth.PI) * amount;
        float leftStep = Mth.cos(phase) * amount;
        setHumanoidLeg(this.FROST_THIGH_RIGHT, this.FROST_SHIN_RIGHT,
                this.FROST_FOOT_RIGHT, rightStep);
        setHumanoidLeg(this.FROST_THIGH_LEFT, this.FROST_SHIN_LEFT,
                this.FROST_FOOT_LEFT, leftStep);

        float targetYaw = Mth.clamp(headYaw * Mth.DEG_TO_RAD, -0.70F, 0.70F);
        float targetPitch = Mth.clamp(headPitch * Mth.DEG_TO_RAD, -0.55F, 0.55F);
        if (aimingBow) {
            setFrostBowArm(this.FROST_UPPER_ARM_RIGHT, this.FROST_LOWER_ARM_RIGHT,
                    this.FROST_HAND_RIGHT, -1.47F + targetPitch * 0.72F,
                    targetYaw - 0.18F, -0.16F, 0.10F);
            setFrostBowArm(this.FROST_UPPER_ARM_LEFT, this.FROST_LOWER_ARM_LEFT,
                    this.FROST_HAND_LEFT, -1.30F + targetPitch * 0.72F,
                    targetYaw + 0.52F, 0.48F, -0.16F);
        } else {
            setFrostBowArm(this.FROST_UPPER_ARM_RIGHT, this.FROST_LOWER_ARM_RIGHT,
                    this.FROST_HAND_RIGHT, leftStep * 0.82F, 0.0F,
                    Math.max(0.0F, -leftStep) * 0.20F, 0.0F);
            setFrostBowArm(this.FROST_UPPER_ARM_LEFT, this.FROST_LOWER_ARM_LEFT,
                    this.FROST_HAND_LEFT, rightStep * 0.82F, 0.0F,
                    Math.max(0.0F, -rightStep) * 0.20F, 0.0F);
        }
        rotateHead(this.FROST_HEAD, headYaw, headPitch, 0.70F, 0.55F);
        buildWorldMatrices();
    }

    void updateCoralDrowned(float limbSwing, float amount, float ageInTicks,
                            float headYaw, float headPitch,
                            boolean swimming, boolean aggressive) {
        require(this.CORAL_HEAD, "coral_drowned");
        resetLocalTransforms();
        float phase = limbSwing * 0.6662F;
        float rightStep = swimming ? Mth.sin(ageInTicks * 0.16F + Mth.PI) * 0.34F
                : Mth.cos(phase + Mth.PI) * amount;
        float leftStep = swimming ? Mth.sin(ageInTicks * 0.16F) * 0.34F
                : Mth.cos(phase) * amount;
        setHumanoidLeg(this.CORAL_THIGH_RIGHT, this.CORAL_SHIN_RIGHT,
                this.CORAL_FOOT_RIGHT, rightStep);
        setHumanoidLeg(this.CORAL_THIGH_LEFT, this.CORAL_SHIN_LEFT,
                this.CORAL_FOOT_LEFT, leftStep);

        float rightArm = aggressive ? -1.28F + Mth.sin(ageInTicks * 0.18F) * 0.08F
                : swimming ? -1.05F + Mth.sin(ageInTicks * 0.12F) * 0.18F
                : leftStep * 0.82F;
        float leftArm = aggressive ? -1.28F + Mth.sin(ageInTicks * 0.18F + Mth.PI) * 0.08F
                : swimming ? -1.05F + Mth.sin(ageInTicks * 0.12F + Mth.PI) * 0.18F
                : rightStep * 0.82F;
        setFrostBowArm(this.CORAL_UPPER_ARM_RIGHT, this.CORAL_LOWER_ARM_RIGHT,
                this.CORAL_HAND_RIGHT, rightArm, 0.0F,
                swimming ? 0.22F : aggressive ? -0.30F : 0.0F, 0.0F);
        setFrostBowArm(this.CORAL_UPPER_ARM_LEFT, this.CORAL_LOWER_ARM_LEFT,
                this.CORAL_HAND_LEFT, leftArm, 0.0F,
                swimming ? 0.22F : aggressive ? -0.30F : 0.0F, 0.0F);
        if (swimming) {
            rotateX(this.CORAL_BODY, Mth.sin(ageInTicks * 0.08F) * 0.035F);
        }
        rotateHead(this.CORAL_HEAD, headYaw, headPitch, 0.55F, 0.42F);
        buildWorldMatrices();
    }

    void updateAxolotl(float limbSwing, float amount, float ageInTicks,
                       float headYaw, float headPitch, boolean inWater,
                       float attackProgress) {
        require(this.AXOLOTL_HEAD, "axolotl");
        resetLocalTransforms();

        float waterStrength = inWater ? 1.0F : 0.34F;
        float swimPhase = ageInTicks * (inWater ? 0.24F : 0.12F);
        float tailWave = Mth.sin(swimPhase) * (0.20F + amount * 0.10F) * waterStrength;
        rotateY(this.AXOLOTL_TAIL_BASE, tailWave * 0.62F);
        rotateY(this.AXOLOTL_TAIL_MID, Mth.sin(swimPhase - 0.58F)
                * (0.27F + amount * 0.12F) * waterStrength);
        rotateY(this.AXOLOTL_TAIL_TIP, Mth.sin(swimPhase - 1.08F)
                * (0.36F + amount * 0.14F) * waterStrength);
        rotateX(this.AXOLOTL_BODY, Mth.sin(ageInTicks * 0.08F) * 0.018F * waterStrength);

        float gait = limbSwing * 1.15F;
        float leftFront = inWater ? Mth.sin(swimPhase) * 0.62F
                : Mth.cos(gait) * amount;
        float rightFront = inWater ? Mth.sin(swimPhase + Mth.PI) * 0.62F
                : Mth.cos(gait + Mth.PI) * amount;
        setAxolotlLeg(this.AXOLOTL_FRONT_UPPER_LEFT, this.AXOLOTL_FRONT_LOWER_LEFT,
                this.AXOLOTL_FRONT_PAW_LEFT, leftFront, inWater);
        setAxolotlLeg(this.AXOLOTL_REAR_UPPER_RIGHT, this.AXOLOTL_REAR_LOWER_RIGHT,
                this.AXOLOTL_REAR_PAW_RIGHT, leftFront, inWater);
        setAxolotlLeg(this.AXOLOTL_FRONT_UPPER_RIGHT, this.AXOLOTL_FRONT_LOWER_RIGHT,
                this.AXOLOTL_FRONT_PAW_RIGHT, rightFront, inWater);
        setAxolotlLeg(this.AXOLOTL_REAR_UPPER_LEFT, this.AXOLOTL_REAR_LOWER_LEFT,
                this.AXOLOTL_REAR_PAW_LEFT, rightFront, inWater);

        setAxolotlGill(this.AXOLOTL_GILL_UPPER_LEFT, -1.0F, ageInTicks, 0.0F, waterStrength);
        setAxolotlGill(this.AXOLOTL_GILL_MIDDLE_LEFT, -1.0F, ageInTicks, 0.65F, waterStrength);
        setAxolotlGill(this.AXOLOTL_GILL_LOWER_LEFT, -1.0F, ageInTicks, 1.30F, waterStrength);
        setAxolotlGill(this.AXOLOTL_GILL_UPPER_RIGHT, 1.0F, ageInTicks, 0.0F, waterStrength);
        setAxolotlGill(this.AXOLOTL_GILL_MIDDLE_RIGHT, 1.0F, ageInTicks, 0.65F, waterStrength);
        setAxolotlGill(this.AXOLOTL_GILL_LOWER_RIGHT, 1.0F, ageInTicks, 1.30F, waterStrength);

        float bite = Mth.sin(Mth.sqrt(Mth.clamp(attackProgress, 0.0F, 1.0F)) * Mth.PI);
        translate(this.AXOLOTL_HEAD, 0.0F, -bite * 0.014F, bite * 0.085F);
        rotateHead(this.AXOLOTL_HEAD, headYaw, headPitch - bite * 8.0F, 0.38F, 0.26F);
        buildWorldMatrices();
    }

    com.google.gson.JsonObject snapshot() {
        var result = new com.google.gson.JsonObject();
        result.addProperty("coordinate_space", "runtime_model_blocks_y_down");
        result.addProperty("matrix_order", "column_major");
        var bones = new com.google.gson.JsonArray();
        for (int bone = 0; bone < this.mesh.boneCount(); bone++) {
            var value = new com.google.gson.JsonObject();
            value.addProperty("name", this.mesh.boneName(bone));
            value.addProperty("parent", this.mesh.parent(bone));
            value.add("pivot", SNAPSHOT_JSON.toJsonTree(new float[]{
                    this.mesh.pivotX(bone), this.mesh.pivotY(bone), this.mesh.pivotZ(bone)}));
            value.add("local", SNAPSHOT_JSON.toJsonTree(this.local[bone].get(new float[16])));
            value.add("world", SNAPSHOT_JSON.toJsonTree(this.world[bone].get(new float[16])));
            bones.add(value);
        }
        result.add("bones", bones);
        return result;
    }

    Matrix4f[] matrices() {
        return this.world;
    }

    void reset() {
        resetLocalTransforms();
        buildWorldMatrices();
    }

    void applyTo(PoseStack poseStack, int boneIndex) {
        if (boneIndex < 0 || boneIndex >= this.world.length) {
            throw new IllegalArgumentException("Unknown weighted pose bone index: " + boneIndex);
        }
        poseStack.mulPoseMatrix(this.world[boneIndex]);
    }

    private void resetLocalTransforms() {
        for (Matrix4f matrix : this.local) {
            matrix.identity();
        }
    }

    private void setHumanoidLeg(int thigh, int shin, int foot, float step) {
        float knee = Math.max(0.0F, -step) * 0.45F;
        rotateX(thigh, step * 0.88F);
        rotateX(shin, knee);
        rotateX(foot, -step * 0.22F - knee * 0.65F);
    }

    private void setHuskArm(int upper, int lower, int hand, float step,
                            float attackProgress) {
        float strike = huskAxeLift(attackProgress);
        float upperAngle = Mth.lerp(strike, step * 0.82F, -1.65F);
        float elbowAngle = Mth.lerp(strike, Math.max(0.0F, -step) * 0.25F, -0.65F);
        rotateX(upper, upperAngle);
        rotateX(lower, elbowAngle);
        rotateX(hand, Mth.lerp(strike, -elbowAngle * 0.35F, 0.22F));
    }

    private static float huskAxeLift(float progress) {
        // Slower anticipation, then a decisive downward chop at the server contact.
        float p = Mth.clamp(progress, 0.0F, 1.0F);
        float t = p < 0.35F ? p / 0.35F : 1.0F - (p - 0.35F) / (2.0F / 3.0F - 0.35F);
        t = Mth.clamp(t, 0.0F, 1.0F);
        return t * t * (3.0F - 2.0F * t);
    }

    private void setFrostBowArm(int upper, int lower, int hand,
                                float shoulderPitch, float shoulderYaw,
                                float elbowPitch, float wristPitch) {
        rotateY(upper, shoulderYaw);
        rotateX(upper, shoulderPitch);
        rotateX(lower, elbowPitch);
        rotateX(hand, wristPitch);
    }

    private void setOcelotLeg(int upper, int lower, int paw,
                              float phase, float amount, boolean airborne) {
        float step = phase * amount;
        float swingWeight = airborne ? 0.72F : Math.max(0.0F, phase) * amount;
        float supportWeight = airborne ? 0.0F : Math.max(0.0F, -phase) * amount;
        rotateX(upper, step * 0.62F - supportWeight * 0.08F);
        rotateX(lower, swingWeight * 0.68F + supportWeight * 0.12F - step * 0.12F);
        // Counter-rotation keeps the complete paw level through stance, then
        // folds the wrist/ankle only during the airborne swing phase.
        rotateX(paw, -swingWeight * 0.58F - step * 0.10F + supportWeight * 0.08F);
    }

    private void setSpiderLeg(int leg, float stridePhase, float liftPhase,
                              float amount, float side, float cast) {
        float stride = stridePhase * amount * 0.34F;
        float lift = Math.max(0.0F, liftPhase) * amount * 0.16F;
        rotateY(leg, stride);
        rotateZ(leg, side * (lift + cast * 0.10F));
    }

    private void setAxolotlLeg(int upper, int lower, int paw,
                               float stroke, boolean inWater) {
        float lift = Math.max(0.0F, stroke);
        rotateX(upper, stroke * (inWater ? 0.48F : 0.62F));
        rotateX(lower, -stroke * 0.18F + lift * (inWater ? 0.36F : 0.52F));
        rotateX(paw, -lift * (inWater ? 0.44F : 0.58F));
    }

    private void setAxolotlGill(int gill, float side, float ageInTicks,
                                float phase, float waterStrength) {
        float flutter = Mth.sin(ageInTicks * 0.31F + phase) * 0.10F * waterStrength;
        rotateZ(gill, side * flutter);
        rotateX(gill, Mth.cos(ageInTicks * 0.23F + phase) * 0.045F * waterStrength);
    }

    private void setOcelotAttack(byte state, float progress) {
        float contact = Mth.sin(Mth.clamp(progress, 0.0F, 1.0F) * Mth.PI);
        if (state == ATTACK_POUNCE_BITE) {
            rotateX(this.OCELOT_JAW, contact * 0.58F);
            rotateX(this.OCELOT_SPINE_MID, -contact * 0.14F);
            rotateX(this.OCELOT_CHEST, contact * 0.10F);
            rotateX(this.OCELOT_FRONT_UPPER_LEFT, -contact * 0.72F);
            rotateX(this.OCELOT_FRONT_LOWER_LEFT, contact * 0.20F);
            rotateX(this.OCELOT_FRONT_PAW_LEFT, contact * 0.18F);
            rotateX(this.OCELOT_FRONT_UPPER_RIGHT, -contact * 0.72F);
            rotateX(this.OCELOT_FRONT_LOWER_RIGHT, contact * 0.20F);
            rotateX(this.OCELOT_FRONT_PAW_RIGHT, contact * 0.18F);
            rotateX(this.OCELOT_HIND_THIGH_LEFT, contact * 0.64F);
            rotateX(this.OCELOT_HIND_SHIN_LEFT, -contact * 0.82F);
            rotateX(this.OCELOT_HIND_PAW_LEFT, contact * 0.34F);
            rotateX(this.OCELOT_HIND_THIGH_RIGHT, contact * 0.64F);
            rotateX(this.OCELOT_HIND_SHIN_RIGHT, -contact * 0.82F);
            rotateX(this.OCELOT_HIND_PAW_RIGHT, contact * 0.34F);
            translate(this.OCELOT_HEAD, 0.0F, contact * 0.035F, -contact * 0.055F);
        } else if (state == ATTACK_REAR_SCRATCH) {
            float scratchPhase = Mth.clamp(progress, 0.0F, 1.0F) * Mth.TWO_PI;
            float leftScratch = Math.max(0.0F, Mth.sin(scratchPhase)) * contact;
            float rightScratch = Math.max(0.0F, -Mth.sin(scratchPhase)) * contact;

            // Rise onto a broad, flexed hind-leg base while the two front paws
            // strike on opposite halves of the attack. Every rotation is
            // multiplied by contact so the pose closes cleanly at both ends.
            rotateX(this.OCELOT_PELVIS, contact * 0.18F);
            rotateX(this.OCELOT_SPINE_MID, -contact * 0.34F);
            rotateX(this.OCELOT_CHEST, -contact * 0.74F);
            translate(this.OCELOT_CHEST, 0.0F, -contact * 0.055F, contact * 0.025F);

            rotateX(this.OCELOT_HIND_THIGH_LEFT, contact * 0.46F);
            rotateX(this.OCELOT_HIND_SHIN_LEFT, -contact * 0.62F);
            rotateX(this.OCELOT_HIND_PAW_LEFT, contact * 0.24F);
            rotateX(this.OCELOT_HIND_THIGH_RIGHT, contact * 0.46F);
            rotateX(this.OCELOT_HIND_SHIN_RIGHT, -contact * 0.62F);
            rotateX(this.OCELOT_HIND_PAW_RIGHT, contact * 0.24F);

            rotateX(this.OCELOT_FRONT_UPPER_LEFT, -contact * 0.44F - leftScratch * 0.18F);
            rotateX(this.OCELOT_FRONT_UPPER_RIGHT, -contact * 0.44F - rightScratch * 0.18F);
            rotateZ(this.OCELOT_FRONT_UPPER_LEFT, -contact * 0.18F);
            rotateZ(this.OCELOT_FRONT_UPPER_RIGHT, contact * 0.18F);
        }
    }

    private void setOcelotEars(float ageInTicks, byte state, float progress) {
        float fold = state == ATTACK_NONE ? 0.0F
                : Mth.sin(Mth.clamp(progress, 0.0F, 1.0F) * Mth.PI) * 0.38F;
        rotateZ(this.OCELOT_EAR_LEFT, Mth.sin(ageInTicks * 0.11F) * 0.045F + fold);
        rotateZ(this.OCELOT_EAR_RIGHT, Mth.sin(ageInTicks * 0.11F + 1.7F) * -0.045F - fold);
    }

    private void setOcelotTail(float ageInTicks, float amount, boolean sprinting) {
        float speed = sprinting ? 0.22F : 0.12F;
        float strength = 0.12F + amount * 0.13F;
        rotateY(this.OCELOT_TAIL_BASE, Mth.sin(ageInTicks * speed) * strength * 0.46F);
        rotateY(this.OCELOT_TAIL_MID, Mth.sin(ageInTicks * speed - 0.32F) * strength * 0.64F);
        rotateY(this.OCELOT_TAIL_CURVE, Mth.sin(ageInTicks * speed - 0.64F) * strength * 0.82F);
        rotateY(this.OCELOT_TAIL_TIP, Mth.sin(ageInTicks * speed - 0.96F) * strength);
        rotateY(this.OCELOT_TAIL_TIP_END, Mth.sin(ageInTicks * speed - 1.24F) * strength * 1.08F);
        rotateX(this.OCELOT_TAIL_CURVE, Mth.sin(ageInTicks * 0.08F) * 0.035F);
        rotateX(this.OCELOT_TAIL_TIP_END, Mth.sin(ageInTicks * 0.08F - 0.8F) * 0.045F);
    }

    private void rotateHead(int head, float yaw, float pitch,
                            float maxYaw, float maxPitch) {
        rotateY(head, Mth.clamp(yaw * Mth.DEG_TO_RAD, -maxYaw, maxYaw));
        rotateX(head, Mth.clamp(pitch * Mth.DEG_TO_RAD, -maxPitch, maxPitch));
    }

    private void rotateX(int bone, float radians) {
        if (bone >= 0 && radians != 0.0F) {
            this.local[bone].rotateX(radians);
        }
    }

    private void rotateY(int bone, float radians) {
        if (bone >= 0 && radians != 0.0F) {
            this.local[bone].rotateY(radians);
        }
    }

    private void rotateZ(int bone, float radians) {
        if (bone >= 0 && radians != 0.0F) {
            this.local[bone].rotateZ(radians);
        }
    }

    private void translate(int bone, float x, float y, float z) {
        if (bone >= 0 && (x != 0.0F || y != 0.0F || z != 0.0F)) {
            this.local[bone].translate(x, y, z);
        }
    }

    private void buildWorldMatrices() {
        for (int bone = 0; bone < this.world.length; bone++) {
            int parent = this.mesh.parent(bone);
            if (parent < 0) {
                this.world[bone].identity();
            } else {
                this.world[bone].set(this.world[parent]);
            }
            float pivotX = this.mesh.pivotX(bone);
            float pivotY = this.mesh.pivotY(bone);
            float pivotZ = this.mesh.pivotZ(bone);
            this.world[bone]
                    .translate(pivotX, pivotY, pivotZ)
                    .mul(this.local[bone])
                    .translate(-pivotX, -pivotY, -pivotZ);
        }
    }

    private static void require(int bone, String rigName) {
        if (bone < 0) {
            throw new IllegalStateException("Weighted " + rigName + " pose has missing bones");
        }
    }
}
