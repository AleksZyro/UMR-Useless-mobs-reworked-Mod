package com.Momik.usless_mobs.client;

import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.model.SlimeModel;
import net.minecraft.client.model.geom.EntityModelSet;
import net.minecraft.client.model.geom.ModelLayers;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.LivingEntity;

/**
 * Full-bright glow on the vanilla outer slime shell (same model and pose as SlimeOuterLayer), so eyes
 * read as glowing through the translucent jelly. Must be added after the shell layer: RenderType.eyes
 * depth-tests LEQUAL against the shell's own depth and lands exactly on its surface.
 */
public final class SlimeShellEyesLayer<T extends LivingEntity> extends RenderLayer<T, SlimeModel<T>> {
    private final SlimeModel<T> model;
    private final ResourceLocation texture;

    public SlimeShellEyesLayer(RenderLayerParent<T, SlimeModel<T>> parent, EntityModelSet models, ResourceLocation texture) {
        super(parent);
        this.model = new SlimeModel<>(models.bakeLayer(ModelLayers.SLIME_OUTER));
        this.texture = texture;
    }

    @Override
    public void render(PoseStack pose, MultiBufferSource buffers, int light, T entity, float limbSwing, float limbSwingAmount,
                       float partialTick, float ageInTicks, float netHeadYaw, float headPitch) {
        if (entity.isInvisible()) {
            return;
        }
        this.getParentModel().copyPropertiesTo(this.model);
        this.model.prepareMobModel(entity, limbSwing, limbSwingAmount, partialTick);
        this.model.setupAnim(entity, limbSwing, limbSwingAmount, ageInTicks, netHeadYaw, headPitch);
        this.model.renderToBuffer(pose, buffers.getBuffer(RenderType.eyes(this.texture)), 0xF000F0,
                OverlayTexture.NO_OVERLAY, 1.0F, 1.0F, 1.0F, 1.0F);
    }
}
