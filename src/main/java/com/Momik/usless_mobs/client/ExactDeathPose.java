package com.Momik.usless_mobs.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;

/** Lightweight root transforms that give exact meshes a readable death motion. */
final class ExactDeathPose {
    private ExactDeathPose() {
    }

    static void apply(PoseStack poseStack, CustomMob3DModel.Variant variant,
                      LivingEntity entity, float partialTicks) {
        float progress = progress(entity, partialTicks);
        if (progress <= 0.0F) {
            return;
        }

        switch (variant) {
            case LIVING_BOSS, POLAR_BEAR, OCELOT -> {
                poseStack.translate(0.0F, progress * 0.10F, 0.0F);
                poseStack.mulPose(Axis.ZP.rotationDegrees(progress * 7.0F));
                poseStack.scale(1.0F + progress * 0.035F,
                        1.0F - progress * 0.10F,
                        1.0F + progress * 0.035F);
            }
            case WEB_CAVE_SPIDER -> {
                poseStack.translate(0.0F, progress * 0.09F, 0.0F);
                poseStack.scale(1.0F + progress * 0.09F,
                        1.0F - progress * 0.38F,
                        1.0F + progress * 0.09F);
            }
            case OCTOPUS, SQUID, GLOW_SQUID, AXOLOTL -> {
                poseStack.mulPose(Axis.YP.rotationDegrees(progress * 28.0F));
                poseStack.mulPose(Axis.ZP.rotationDegrees(progress * 10.0F));
                poseStack.scale(1.0F - progress * 0.09F,
                        1.0F + progress * 0.06F,
                        1.0F - progress * 0.09F);
            }
            case FROST_STRAY, CORAL_DROWNED, WITCH_BOSS, ROOTED_HUSK -> {
                poseStack.translate(0.0F, progress * 0.13F, 0.0F);
                poseStack.mulPose(Axis.ZP.rotationDegrees(progress * -9.0F));
                poseStack.scale(1.0F + progress * 0.025F,
                        1.0F - progress * 0.13F,
                        1.0F + progress * 0.025F);
            }
            case LIVING_BAT -> {
                poseStack.translate(0.0F, progress * 0.16F, 0.0F);
                poseStack.mulPose(Axis.YP.rotationDegrees(progress * 46.0F));
                poseStack.mulPose(Axis.ZP.rotationDegrees(progress * 18.0F));
                poseStack.scale(1.0F, 1.0F - progress * 0.16F, 1.0F);
            }
        }
    }

    static void applyHelpingAllay(PoseStack poseStack, LivingEntity entity,
                                  float partialTicks) {
        float progress = progress(entity, partialTicks);
        if (progress <= 0.0F) {
            return;
        }
        poseStack.translate(0.0F, progress * 0.18F, 0.0F);
        poseStack.mulPose(Axis.YP.rotationDegrees(progress * 38.0F));
        poseStack.mulPose(Axis.ZP.rotationDegrees(progress * -16.0F));
        poseStack.scale(1.0F - progress * 0.08F,
                1.0F - progress * 0.12F,
                1.0F - progress * 0.08F);
    }

    private static float progress(LivingEntity entity, float partialTicks) {
        float progress = Mth.clamp((entity.deathTime + partialTicks) / 20.0F,
                0.0F, 1.0F);
        return progress * progress * (3.0F - 2.0F * progress);
    }
}
