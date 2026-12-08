package com.Momik.usless_mobs.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.HumanoidArm;

/**
 * Own swing motions and arm poses for the heavy UMR weapons (client only). Swords keep the vanilla swing (a quick
 * diagonal cut that fits a blade); the scythes reap in a wide horizontal arc and the battle axe chops from above.
 * Used from the items' IClientItemExtensions (applyForgeHandTransform for first person, getArmPose for third person).
 */
public final class WeaponAnimations {
    private WeaponAnimations() {}

    /** Loads this class (and with it the two arm poses) during client setup, before the first render. */
    public static void init() {
        if (SCYTHE_POSE == null || AXE_POSE == null) {
            throw new IllegalStateException("weapon arm poses missing");
        }
    }

    /** Both hands on the staff: the leading hand low in front, the other higher up the shaft. */
    public static final HumanoidModel.ArmPose SCYTHE_POSE = HumanoidModel.ArmPose.create("USLESS_MOBS_SCYTHE", true,
            (model, entity, arm) -> {
                boolean right = arm == HumanoidArm.RIGHT;
                var lead = right ? model.rightArm : model.leftArm;
                var support = right ? model.leftArm : model.rightArm;
                float side = right ? 1.0F : -1.0F;
                lead.xRot = -0.55F + model.head.xRot * 0.3F;
                lead.yRot = -0.25F * side;
                support.xRot = -1.05F + model.head.xRot * 0.3F;
                support.yRot = 0.55F * side;
            });

    /** The battle axe rests on the shoulder with both hands on the haft. */
    public static final HumanoidModel.ArmPose AXE_POSE = HumanoidModel.ArmPose.create("USLESS_MOBS_BATTLE_AXE", true,
            (model, entity, arm) -> {
                boolean right = arm == HumanoidArm.RIGHT;
                var lead = right ? model.rightArm : model.leftArm;
                var support = right ? model.leftArm : model.rightArm;
                float side = right ? 1.0F : -1.0F;
                lead.xRot = -0.75F;
                lead.yRot = -0.1F * side;
                support.xRot = -0.95F;
                support.yRot = 0.45F * side;
            });

    private static float ease(float t) {
        return t * t * (3.0F - 2.0F * t);
    }

    /** Vanilla's resting hand position (ItemInHandRenderer#applyItemArmTransform). */
    private static void base(PoseStack pose, HumanoidArm arm, float equip) {
        float side = arm == HumanoidArm.RIGHT ? 1.0F : -1.0F;
        pose.translate(side * 0.56F, -0.52F + equip * -0.6F, -0.72F);
    }

    /**
     * Scythe, first person: a wide reaping arc. The blade is drawn back to the outside, then sweeps across in front of
     * the player to the other side, the body leaning into it; it settles back at the end.
     */
    public static boolean scythe(PoseStack pose, HumanoidArm arm, float equip, float swing) {
        base(pose, arm, equip);
        if (swing > 0.0F) {
            float side = arm == HumanoidArm.RIGHT ? 1.0F : -1.0F;
            float arc = Mth.sin(swing * Mth.PI);
            float sweep = swing < 0.2F ? -ease(swing / 0.2F) * 0.35F : ease((swing - 0.2F) / 0.8F);   // wind-up, then the cut
            pose.translate(side * (-0.45F * sweep), -0.12F * arc, -0.15F * arc);
            pose.mulPose(Axis.YP.rotationDegrees(side * (35.0F - 115.0F * sweep)));
            pose.mulPose(Axis.ZP.rotationDegrees(side * -25.0F * arc));
        }
        return true;
    }

    /** Battle axe, first person: lifted over the shoulder, then chopped down in front. */
    public static boolean battleAxe(PoseStack pose, HumanoidArm arm, float equip, float swing) {
        base(pose, arm, equip);
        if (swing > 0.0F) {
            float side = arm == HumanoidArm.RIGHT ? 1.0F : -1.0F;
            float lift = swing < 0.3F ? ease(swing / 0.3F) : 1.0F - ease((swing - 0.3F) / 0.7F) * 1.6F;   // up, then past
            pose.translate(side * -0.1F * Mth.sin(swing * Mth.PI), 0.25F * lift, 0.0F);
            pose.mulPose(Axis.XP.rotationDegrees(45.0F * lift));
            pose.mulPose(Axis.ZP.rotationDegrees(side * 10.0F * Mth.sin(swing * Mth.PI)));
        }
        return true;
    }
}
