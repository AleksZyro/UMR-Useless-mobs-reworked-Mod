package com.Momik.usless_mobs.compat.curios;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.EntityModel;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import top.theillusivec4.curios.api.SlotContext;
import top.theillusivec4.curios.api.client.ICurioRenderer;

/**
 * Draws a worn bear-claw necklace as its 16x16 item sprite hanging flat on the chest
 * (cord at the neck, claws over the sternum), following the body bone (sneaking, swimming).
 */
public class BearclawNecklaceCurioRenderer implements ICurioRenderer {

    @Override
    public <T extends LivingEntity, M extends EntityModel<T>> void render(
            ItemStack stack, SlotContext slotContext, PoseStack matrixStack,
            RenderLayerParent<T, M> renderLayerParent, MultiBufferSource renderTypeBuffer,
            int light, float limbSwing, float limbSwingAmount, float partialTicks,
            float ageInTicks, float netHeadYaw, float headPitch) {

        LivingEntity entity = slotContext.entity();
        matrixStack.pushPose();
        if (renderLayerParent.getModel() instanceof HumanoidModel<?> humanoid) {
            humanoid.body.translateAndRotate(matrixStack);
        }
        // model space: +y down, -z forward. Sprite centre 4 px below the neck, just in front of the
        // chest (or of a chestplate, which sits about one pixel further out).
        boolean chestplate = !entity.getItemBySlot(EquipmentSlot.CHEST).isEmpty();
        matrixStack.translate(0.0D, 0.25D, chestplate ? -0.205D : -0.145D);
        matrixStack.mulPose(Axis.ZP.rotationDegrees(180.0F));
        matrixStack.scale(0.5F, 0.5F, 0.5F);
        Minecraft.getInstance().getItemRenderer().renderStatic(
                stack, ItemDisplayContext.FIXED, light, OverlayTexture.NO_OVERLAY,
                matrixStack, renderTypeBuffer, entity.level(), entity.getId());
        matrixStack.popPose();
    }
}
