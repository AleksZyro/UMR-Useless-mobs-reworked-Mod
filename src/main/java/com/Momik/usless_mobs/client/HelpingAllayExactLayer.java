package com.Momik.usless_mobs.client;

import com.Momik.usless_mobs.entity.HelpingAllayEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.AllayModel;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.server.packs.resources.ResourceManager;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.animal.allay.Allay;

public final class HelpingAllayExactLayer extends RenderLayer<Allay, AllayModel> {
    private static final float HELPING_ALLAY_MODEL_YAW = 180.0F;
    private final ExactWeightedRig weightedRig;

    public HelpingAllayExactLayer(RenderLayerParent<Allay, AllayModel> parent, ResourceManager resourceManager) {
        this(parent, resourceManager, ExactWeightedRig.loadHelpingAllay(resourceManager));
    }

    HelpingAllayExactLayer(RenderLayerParent<Allay, AllayModel> parent,
                           ResourceManager resourceManager, ExactWeightedRig weightedRig) {
        super(parent);
        this.weightedRig = weightedRig;
    }

    @Override
    public void render(
            PoseStack poseStack,
            MultiBufferSource bufferSource,
            int packedLight,
            Allay entity,
            float limbSwing,
            float limbSwingAmount,
            float partialTicks,
            float ageInTicks,
            float netHeadYaw,
            float headPitch) {
        if (entity.isInvisible() || !(entity instanceof HelpingAllayEntity helpingAllay)) {
            return;
        }

        VertexConsumer buffer = bufferSource.getBuffer(
                RenderType.entityCutoutNoCull(CustomMobModelLayers.HELPING_ALLAY_EXACT_TEXTURE));
        int overlay = LivingEntityRenderer.getOverlayCoords(helpingAllay, 0.0F);
        var cameraPosition = Minecraft.getInstance().gameRenderer.getMainCamera().getPosition();
        ExactAnimationLod animationLod = ExactAnimationLod.at(entity.distanceToSqr(cameraPosition));
        float lodAgeInTicks = animationLod.continuousAge(ageInTicks);
        poseStack.pushPose();
        float modelScale = 1.35F;
        poseStack.scale(modelScale, modelScale, modelScale);
        poseStack.mulPose(Axis.YP.rotationDegrees(HELPING_ALLAY_MODEL_YAW));
        poseStack.translate(0F, 1.5F / modelScale - 1.5F, 0F);
        ExactHurtPose.applyHelpingAllay(poseStack, helpingAllay, partialTicks);
        ExactDeathPose.applyHelpingAllay(poseStack, helpingAllay, partialTicks);
        if (animationLod != ExactAnimationLod.FAR) {
            poseStack.translate(0F, Mth.sin(lodAgeInTicks * 0.12F) * 0.012F, 0F);
        }
        if (animationLod != ExactAnimationLod.FAR) {
            this.weightedRig.update(helpingAllay, limbSwing, limbSwingAmount,
                    lodAgeInTicks, netHeadYaw, headPitch, 0.0F, partialTicks);
            this.weightedRig.render(poseStack, buffer, LightTexture.FULL_BRIGHT, overlay);
        } else {
            this.weightedRig.renderRestPose(poseStack, buffer, LightTexture.FULL_BRIGHT, overlay);
        }
        poseStack.popPose();
    }
}
