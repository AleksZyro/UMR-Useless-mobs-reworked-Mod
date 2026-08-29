package com.Momik.usless_mobs.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;

/** Cheap root-level recoil shared by exact meshes and their held items. */
final class ExactHurtPose {
    private ExactHurtPose() {
    }

    static void apply(PoseStack poseStack, CustomMob3DModel.Variant variant,
                      LivingEntity entity, float partialTicks) {
        float impulse = impulse(entity, partialTicks);
        if (impulse <= 0.0F) {
            return;
        }
        float side = (entity.getId() & 1) == 0 ? 1.0F : -1.0F;

        switch (variant) {
            case LIVING_BOSS, POLAR_BEAR, OCELOT -> {
                poseStack.translate(0.0F, impulse * 0.025F, -impulse * 0.055F);
                poseStack.mulPose(Axis.ZP.rotationDegrees(side * impulse * 3.5F));
                poseStack.scale(1.0F + impulse * 0.018F,
                        1.0F - impulse * 0.028F,
                        1.0F + impulse * 0.012F);
            }
            case WEB_CAVE_SPIDER -> {
                poseStack.translate(side * impulse * 0.025F, impulse * 0.018F,
                        -impulse * 0.045F);
                poseStack.mulPose(Axis.YP.rotationDegrees(side * impulse * 5.0F));
                poseStack.scale(1.0F + impulse * 0.025F,
                        1.0F - impulse * 0.055F,
                        1.0F + impulse * 0.020F);
            }
            case OCTOPUS, SQUID, GLOW_SQUID, AXOLOTL -> {
                poseStack.translate(side * impulse * 0.022F, 0.0F, -impulse * 0.035F);
                poseStack.mulPose(Axis.YP.rotationDegrees(side * impulse * 7.0F));
                poseStack.mulPose(Axis.ZP.rotationDegrees(side * impulse * 3.0F));
            }
            case FROST_STRAY, CORAL_DROWNED, WITCH_BOSS, ROOTED_HUSK -> {
                poseStack.translate(side * impulse * 0.018F, impulse * 0.025F,
                        -impulse * 0.055F);
                poseStack.mulPose(Axis.XP.rotationDegrees(-impulse * 5.0F));
                poseStack.mulPose(Axis.ZP.rotationDegrees(side * impulse * 5.5F));
            }
            case LIVING_BAT -> {
                poseStack.translate(side * impulse * 0.025F, impulse * 0.035F,
                        -impulse * 0.035F);
                poseStack.mulPose(Axis.YP.rotationDegrees(side * impulse * 9.0F));
                poseStack.scale(1.0F - impulse * 0.035F,
                        1.0F + impulse * 0.025F,
                        1.0F - impulse * 0.035F);
            }
        }
    }

    static void applyHelpingAllay(PoseStack poseStack, LivingEntity entity,
                                  float partialTicks) {
        float impulse = impulse(entity, partialTicks);
        if (impulse <= 0.0F) {
            return;
        }
        float side = (entity.getId() & 1) == 0 ? 1.0F : -1.0F;
        poseStack.translate(side * impulse * 0.025F, impulse * 0.035F,
                -impulse * 0.045F);
        poseStack.mulPose(Axis.YP.rotationDegrees(side * impulse * 8.0F));
        poseStack.mulPose(Axis.ZP.rotationDegrees(side * impulse * 6.0F));
    }

    private static float impulse(LivingEntity entity, float partialTicks) {
        if (entity.isDeadOrDying()) {
            return 0.0F;
        }
        float remaining = Mth.clamp((entity.hurtTime - partialTicks) / 10.0F,
                0.0F, 1.0F);
        return remaining * remaining * (3.0F - 2.0F * remaining);
    }
}
