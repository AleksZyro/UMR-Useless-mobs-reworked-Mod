package com.Momik.usless_mobs.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import com.Momik.usless_mobs.entity.BlueSlimeEntity;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.SlimeModel;
import net.minecraft.client.renderer.entity.ItemRenderer;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.monster.Slime;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;

public class SlimeEquipmentLayer extends RenderLayer<Slime, SlimeModel<Slime>> {

    private static final int MIN_SLIME_SIZE_FOR_EQUIPMENT = 3;

    public SlimeEquipmentLayer(RenderLayerParent<Slime, SlimeModel<Slime>> parent) {
        super(parent);
    }

    @Override
    public void render(PoseStack poseStack, MultiBufferSource bufferSource, int packedLight, Slime slime, float limbSwing, float limbSwingAmount, float partialTicks, float ageInTicks, float netHeadYaw, float headPitch) {
        if (!(slime instanceof BlueSlimeEntity)) {
            return;
        }
        if (slime.getSize() < MIN_SLIME_SIZE_FOR_EQUIPMENT) {
            return;
        }

        ItemStack mainhand = slime.getItemBySlot(EquipmentSlot.MAINHAND);
        ItemStack helmet   = slime.getItemBySlot(EquipmentSlot.HEAD);
        ItemStack chest    = slime.getItemBySlot(EquipmentSlot.CHEST);
        ItemStack legs     = slime.getItemBySlot(EquipmentSlot.LEGS);
        ItemStack feet     = slime.getItemBySlot(EquipmentSlot.FEET);

        if (mainhand.isEmpty() && helmet.isEmpty() && chest.isEmpty() && legs.isEmpty() && feet.isEmpty()) {
            return;
        }

        ItemRenderer itemRenderer = Minecraft.getInstance().getItemRenderer();
        float scale = equipmentScale(slime);

        // Die Rüstung liegt als lesbare, feste Silhouette auf der Vorderseite.
        // Keine zeitabhängige Rotation: Ausrüstung bewegt sich mit dem Slime statt um ihn herum.
        renderArmorBadge(poseStack, bufferSource, packedLight, itemRenderer, slime,
                helmet, 0.0F, 0.72F, -0.43F, scale);
        renderArmorBadge(poseStack, bufferSource, packedLight, itemRenderer, slime,
                chest, 0.0F, 0.42F, -0.47F, scale);
        renderArmorBadge(poseStack, bufferSource, packedLight, itemRenderer, slime,
                legs, 0.0F, 0.12F, -0.47F, scale);
        renderArmorBadge(poseStack, bufferSource, packedLight, itemRenderer, slime,
                feet, 0.0F, -0.18F, -0.43F, scale);
        renderHeldWeapon(poseStack, bufferSource, packedLight, itemRenderer, slime,
                mainhand, 0.54F, 0.32F, -0.12F, scale * 1.12F);
    }

    private static float equipmentScale(Slime slime) {
        return Mth.clamp(0.48F + slime.getSize() * 0.025F, 0.55F, 0.64F);
    }

    private void renderArmorBadge(PoseStack poseStack, MultiBufferSource bufferSource, int packedLight,
                                  ItemRenderer renderer, Slime slime, ItemStack stack,
                                  float xOffset, float yOffset, float zOffset, float scale) {
        if (stack.isEmpty()) {
            return;
        }

        poseStack.pushPose();
        poseStack.translate(xOffset, yOffset, zOffset);
        poseStack.mulPose(Axis.YP.rotationDegrees(180.0F));
        poseStack.scale(scale, scale, scale);
        renderer.renderStatic(stack, ItemDisplayContext.FIXED, packedLight, OverlayTexture.NO_OVERLAY,
                poseStack, bufferSource, slime.level(), slime.getId());
        poseStack.popPose();
    }

    private void renderHeldWeapon(PoseStack poseStack, MultiBufferSource bufferSource, int packedLight,
                                  ItemRenderer renderer, Slime slime, ItemStack stack,
                                  float xOffset, float yOffset, float zOffset, float scale) {
        if (stack.isEmpty()) {
            return;
        }

        poseStack.pushPose();
        poseStack.translate(xOffset, yOffset, zOffset);
        poseStack.mulPose(Axis.XP.rotationDegrees(-18.0F));
        poseStack.mulPose(Axis.ZP.rotationDegrees(-28.0F));
        poseStack.scale(scale, scale, scale);
        renderer.renderStatic(stack, ItemDisplayContext.THIRD_PERSON_RIGHT_HAND, packedLight,
                OverlayTexture.NO_OVERLAY, poseStack, bufferSource, slime.level(), slime.getId());
        poseStack.popPose();
    }
}
