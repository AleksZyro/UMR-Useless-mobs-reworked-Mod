package com.Momik.usless_mobs.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.Momik.usless_mobs.item.PathTalismanItem;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import software.bernie.geckolib.cache.object.GeoBone;
import software.bernie.geckolib.renderer.GeoItemRenderer;

public class TalismanRenderer extends GeoItemRenderer<PathTalismanItem> {
    private ItemDisplayContext currentContext = ItemDisplayContext.NONE;

    public TalismanRenderer() {
        super(new TalismanModel());
        addRenderLayer(new TalismanGlowLayer(this));
    }

    /** True im Inventar-GUI -- dort soll der Glow nicht über das Icon rendern. */
    public boolean isGuiContext() {
        return currentContext == ItemDisplayContext.GUI;
    }

    @Override
    public void renderByItem(ItemStack stack, ItemDisplayContext displayContext, PoseStack poseStack,
                             MultiBufferSource bufferSource, int packedLight, int packedOverlay) {
        this.currentContext = displayContext;
        super.renderByItem(stack, displayContext, poseStack, bufferSource, packedLight, packedOverlay);
    }

    /**
     * Im Inventar und im Rahmen steht das Amulett still und frontal (lesbar wie ein Vanilla-Icon);
     * in der Hand und am Boden dreht es sich weiter an der Schnur.
     */
    @Override
    public void renderRecursively(PoseStack poseStack, PathTalismanItem animatable, GeoBone bone, RenderType renderType,
                                  MultiBufferSource bufferSource, VertexConsumer buffer, boolean isReRender,
                                  float partialTick, int packedLight, int packedOverlay,
                                  float red, float green, float blue, float alpha) {
        if (currentContext == ItemDisplayContext.GUI || currentContext == ItemDisplayContext.FIXED) {
            bone.setRotX(0);
            bone.setRotY(0);
            bone.setRotZ(0);
        }
        super.renderRecursively(poseStack, animatable, bone, renderType, bufferSource, buffer, isReRender,
                partialTick, packedLight, packedOverlay, red, green, blue, alpha);
    }
}
