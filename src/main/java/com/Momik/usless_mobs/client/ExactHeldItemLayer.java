package com.Momik.usless_mobs.client;

import com.Momik.usless_mobs.entity.HelpingAllayEntity;
import com.Momik.usless_mobs.entity.OctopusEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.EntityModel;
import net.minecraft.client.renderer.ItemInHandRenderer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.HumanoidArm;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;

/** Renders held items from anchors defined by the visible exact-mesh pose. */
final class ExactHeldItemLayer<T extends LivingEntity, M extends EntityModel<T>>
        extends RenderLayer<T, M> {
    private static final float HELPING_ALLAY_MODEL_YAW = 180.0F;
    private final ItemInHandRenderer itemRenderer;
    private final CustomMob3DModel.Variant variant;
    private final boolean helpingAllay;
    private final ExactWeightedRig weightedRig;
    private final ExactRigPose rigPose = new ExactRigPose();

    ExactHeldItemLayer(RenderLayerParent<T, M> parent, ItemInHandRenderer itemRenderer,
                       CustomMob3DModel.Variant variant) {
        super(parent);
        this.itemRenderer = itemRenderer;
        this.variant = variant;
        this.helpingAllay = false;
        this.weightedRig = null;
        if (variant != CustomMob3DModel.Variant.FROST_STRAY
                && variant != CustomMob3DModel.Variant.CORAL_DROWNED
                && variant != CustomMob3DModel.Variant.WITCH_BOSS
                && variant != CustomMob3DModel.Variant.ROOTED_HUSK
                && variant != CustomMob3DModel.Variant.OCTOPUS) {
            throw new IllegalArgumentException("Missing exact held-item anchor for " + variant);
        }
    }

    ExactHeldItemLayer(RenderLayerParent<T, M> parent, ItemInHandRenderer itemRenderer,
                       CustomMob3DModel.Variant variant, ExactWeightedRig weightedRig) {
        super(parent);
        if (variant != CustomMob3DModel.Variant.ROOTED_HUSK
                && variant != CustomMob3DModel.Variant.FROST_STRAY
                && variant != CustomMob3DModel.Variant.CORAL_DROWNED) {
            throw new IllegalArgumentException("Missing weighted item anchor for " + variant);
        }
        this.itemRenderer = itemRenderer;
        this.variant = variant;
        this.helpingAllay = false;
        this.weightedRig = weightedRig;
    }

    ExactHeldItemLayer(RenderLayerParent<T, M> parent, ItemInHandRenderer itemRenderer) {
        super(parent);
        this.itemRenderer = itemRenderer;
        this.variant = null;
        this.helpingAllay = true;
        this.weightedRig = null;
    }

    ExactHeldItemLayer(RenderLayerParent<T, M> parent, ItemInHandRenderer itemRenderer,
                       ExactWeightedRig weightedRig) {
        super(parent);
        this.itemRenderer = itemRenderer;
        this.variant = null;
        this.helpingAllay = true;
        this.weightedRig = weightedRig;
    }

    @Override
    public void render(PoseStack poseStack, MultiBufferSource bufferSource, int packedLight,
                       T entity, float limbSwing, float limbSwingAmount, float partialTicks,
                       float ageInTicks, float netHeadYaw, float headPitch) {
        ItemStack item = entity.getMainHandItem();
        ItemStack offhandItem = entity.getOffhandItem();
        if (entity.isInvisible()) {
            return;
        }
        if (item.isEmpty()) {
            if (offhandItem.isEmpty()) {
                return;
            }
        }

        var cameraPosition = Minecraft.getInstance().gameRenderer.getMainCamera().getPosition();
        ExactAnimationLod animationLod = ExactAnimationLod.at(entity.distanceToSqr(cameraPosition));
        float poseAge = animationLod == ExactAnimationLod.FAR
                ? 0.0F : animationLod.continuousAge(ageInTicks);
        float poseLimbSwing = animationLod == ExactAnimationLod.FAR ? 0.0F : limbSwing;
        float poseLimbAmount = animationLod == ExactAnimationLod.FAR ? 0.0F : limbSwingAmount;
        if (this.helpingAllay) {
            if (!(entity instanceof HelpingAllayEntity allay)) {
                throw new IllegalStateException("Helping Allay item anchor used by " + entity.getType());
            }
            if (this.weightedRig != null) {
                if (animationLod == ExactAnimationLod.FAR) {
                    this.weightedRig.reset();
                } else {
                    this.weightedRig.update(allay, poseLimbSwing, poseLimbAmount,
                            poseAge, netHeadYaw, headPitch, 0.0F, partialTicks);
                }
            } else {
                this.rigPose.updateHelpingAllay(poseAge, netHeadYaw, headPitch, allay.action());
            }
        } else {
            if (this.weightedRig != null) {
                if (animationLod == ExactAnimationLod.FAR) {
                    this.weightedRig.reset();
                } else {
                    this.weightedRig.update(entity, poseLimbSwing, poseLimbAmount,
                            poseAge, netHeadYaw, headPitch,
                            entity.getAttackAnim(partialTicks), partialTicks);
                }
            } else {
                this.rigPose.updateFor(this.variant, entity, poseLimbSwing, poseLimbAmount,
                        poseAge, netHeadYaw, headPitch);
            }
            if (this.variant == CustomMob3DModel.Variant.OCTOPUS
                    && entity instanceof OctopusEntity octopus) {
                this.rigPose.updateOctopus(poseAge, octopus.isInWater(),
                        octopus.getActionState(), octopus.isSqueezing());
            }
        }

        HumanoidArm mainArm = entity.getMainArm();
        HumanoidArm oppositeArm = mainArm == HumanoidArm.LEFT
                ? HumanoidArm.RIGHT : HumanoidArm.LEFT;
        renderHeldItem(poseStack, bufferSource, packedLight, entity, item, mainArm,
                poseAge, poseLimbAmount, partialTicks);
        renderHeldItem(poseStack, bufferSource, packedLight, entity, offhandItem, oppositeArm,
                poseAge, poseLimbAmount, partialTicks);
    }

    private void renderHeldItem(PoseStack poseStack, MultiBufferSource bufferSource,
                                int packedLight, T entity, ItemStack item,
                                HumanoidArm arm, float poseAge, float poseLimbAmount,
                                float partialTicks) {
        if (item.isEmpty()) {
            return;
        }
        boolean leftHand = arm == HumanoidArm.LEFT;
        boolean weightedHuskGrip = this.variant == CustomMob3DModel.Variant.ROOTED_HUSK
                && this.weightedRig != null;
        ItemDisplayContext displayContext = leftHand
                ? ItemDisplayContext.THIRD_PERSON_LEFT_HAND
                : ItemDisplayContext.THIRD_PERSON_RIGHT_HAND;

        poseStack.pushPose();
        if (this.helpingAllay) {
            float modelScale = 1.35F;
            poseStack.scale(modelScale, modelScale, modelScale);
            poseStack.mulPose(Axis.YP.rotationDegrees(HELPING_ALLAY_MODEL_YAW));
            poseStack.translate(0F, 1.5F / modelScale - 1.5F, 0F);
            ExactHurtPose.applyHelpingAllay(poseStack, entity, partialTicks);
            ExactDeathPose.applyHelpingAllay(poseStack, entity, partialTicks);
            poseStack.translate(0F, Mth.sin(poseAge * 0.12F) * 0.012F, 0F);
            if (this.weightedRig != null) {
                this.weightedRig.applyAnchor(poseStack, "item_anchor");
            } else {
                this.rigPose.helpingAllayMainHand(poseStack, arm);
            }
            float itemScale = 0.7F / modelScale;
            poseStack.scale(itemScale, itemScale, itemScale);
        } else {
            float modelScale = exactModelScale();
            float floorScaleY = modelScale;
            poseStack.scale(modelScale, modelScale, modelScale);
            float modelYaw = exactModelYaw();
            if (modelYaw != 0F) {
                poseStack.mulPose(Axis.YP.rotationDegrees(modelYaw));
            }
            if (entity instanceof OctopusEntity octopus && octopus.isSqueezing()) {
                poseStack.scale(0.49F, 0.55F, 0.49F);
                floorScaleY *= 0.55F;
            }
            poseStack.translate(0F, 1.5F / floorScaleY - 1.5F, 0F);
            ExactHurtPose.apply(poseStack, this.variant, entity, partialTicks);
            ExactDeathPose.apply(poseStack, this.variant, entity, partialTicks);
            if (this.weightedRig == null) {
                poseStack.translate(0F, exactRootYOffset(poseLimbAmount), 0F);
            }
            switch (this.variant) {
                case CORAL_DROWNED -> {
                    if (this.weightedRig != null) {
                        this.weightedRig.applyAnchor(poseStack,
                                leftHand ? "item_anchor_left" : "item_anchor_right");
                    } else {
                        this.rigPose.coralDrownedMainHand(poseStack, arm);
                    }
                }
                case WITCH_BOSS -> this.rigPose.coralDrownedMainHand(poseStack, arm);
                case ROOTED_HUSK -> {
                    if (this.weightedRig != null) {
                        this.weightedRig.applyAnchor(poseStack, "axe_anchor");
                    } else {
                        this.rigPose.rootedHuskMainHand(poseStack, arm);
                    }
                }
                case FROST_STRAY -> {
                    if (this.weightedRig != null) {
                        this.weightedRig.applyAnchor(poseStack,
                                leftHand ? "bow_anchor_left" : "bow_anchor_right");
                    } else {
                        this.rigPose.frostStrayMainHand(poseStack, arm);
                    }
                }
                case OCTOPUS -> this.rigPose.octopusMainHand(poseStack);
                default -> throw new IllegalStateException("Missing exact held-item transform for " + this.variant);
            }
            if (modelYaw != 0F && this.weightedRig == null) {
                // Keep the rotated hand endpoint, but restore Minecraft's local item-forward
                // frame so the generic third-person offset does not move the weapon behind
                // source meshes whose exported front axis needed a 180-degree correction.
                poseStack.mulPose(Axis.YP.rotationDegrees(-modelYaw));
            }
        }
        poseStack.mulPose(Axis.XP.rotationDegrees(-90.0F));
        poseStack.mulPose(Axis.YP.rotationDegrees(180.0F));
        if (weightedHuskGrip) {
            // The weighted anchor already is the grip point. Reapplying the
            // vanilla shoulder-to-hand offset would lift the axe ten pixels
            // above the complete hand chain.
            poseStack.translate((leftHand ? -1.0F : 1.0F) / 16.0F, 0.0F, 0.0F);
            // Preserve handheld.json's own third-person yaw. An extra 90-degree
            // turn cancels it and lays the axe blade flat instead of upright.
        } else {
            poseStack.translate((leftHand ? -1.0F : 1.0F) / 16.0F, 0.125F, -0.625F);
        }
        this.itemRenderer.renderItem(entity, item, displayContext, leftHand,
                poseStack, bufferSource, packedLight);
        poseStack.popPose();
    }

    private float exactRootYOffset(float limbSwingAmount) {
        return switch (this.variant) {
            case FROST_STRAY -> Mth.abs(this.rigPose.walkCos()) * 0.014F * limbSwingAmount;
            case CORAL_DROWNED -> this.rigPose.rootSin()
                    * (this.rigPose.inWater() ? 0.018F : 0.006F);
            case WITCH_BOSS -> this.rigPose.rootSin() * 0.008F;
            case ROOTED_HUSK -> this.rigPose.rootSin() * 0.004F;
            case OCTOPUS -> this.rigPose.rootSin()
                    * (this.rigPose.inWater() ? 0.019F : 0.006F);
            default -> 0.0F;
        };
    }

    private float exactModelScale() {
        return switch (this.variant) {
            case OCTOPUS -> 1.40F;
            case ROOTED_HUSK -> 1.10F;
            default -> 1.0F;
        };
    }

    private float exactModelYaw() {
        return switch (this.variant) {
            case ROOTED_HUSK -> 0F;
            default -> 0F;
        };
    }
}
