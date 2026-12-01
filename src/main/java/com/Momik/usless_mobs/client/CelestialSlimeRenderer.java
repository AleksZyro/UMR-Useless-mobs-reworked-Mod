package com.Momik.usless_mobs.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.Momik.usless_mobs.entity.CelestialSlimeEntity;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.MultiBufferSource;
import software.bernie.geckolib.cache.object.BakedGeoModel;
import software.bernie.geckolib.renderer.GeoEntityRenderer;
import software.bernie.geckolib.renderer.layer.AutoGlowingGeoLayer;

public class CelestialSlimeRenderer extends GeoEntityRenderer<CelestialSlimeEntity> {

    public CelestialSlimeRenderer(EntityRendererProvider.Context context) {
        super(context, new CelestialSlimeModel());
        this.shadowRadius = 0.7F;
        // glowing stars on the outer jelly (celestial_slime_glowmask.png)
        this.addRenderLayer(new AutoGlowingGeoLayer<>(this));
    }

    public static EntityRenderer<CelestialSlimeEntity> createRenderer(EntityRendererProvider.Context context) {
        return new CelestialSlimeRenderer(context);
    }

    @Override
    public void preRender(PoseStack poseStack, CelestialSlimeEntity entity, BakedGeoModel model, MultiBufferSource bufferSource,
                          VertexConsumer buffer, boolean isReRender, float partialTick, int packedLight, int packedOverlay,
                          float red, float green, float blue, float alpha) {
        this.shadowRadius = Math.max(0.45F, entity.getSize() * 0.35F);
        if (!isReRender) {
            // the glow layer re-runs preRender inside the already scaled pose; scaling again would draw the
            // glow copy size-times too big
            float scale = entity.getSize() * 0.5F;
            poseStack.scale(scale, scale, scale);
        }
        super.preRender(poseStack, entity, model, bufferSource, buffer, isReRender, partialTick, packedLight, packedOverlay, red, green, blue, alpha);
    }

    @Override
    protected float getDeathMaxRotation(CelestialSlimeEntity entity) {
        return 0; // The Blockbench death clip animates the fall; no vanilla side flop.
    }
}
