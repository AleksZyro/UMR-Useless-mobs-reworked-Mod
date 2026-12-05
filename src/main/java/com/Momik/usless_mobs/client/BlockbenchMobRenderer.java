package com.Momik.usless_mobs.client;

import com.Momik.usless_mobs.entity.UmrBlockbenchMob;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.Mob;
import software.bernie.geckolib.core.object.Color;
import software.bernie.geckolib.model.GeoModel;
import software.bernie.geckolib.renderer.GeoEntityRenderer;
import software.bernie.geckolib.renderer.layer.AutoGlowingGeoLayer;

/**
 * Shared renderer for Blockbench cuboid mobs: {@code geo/<id>.geo.json},
 * {@code textures/entity/<id>.png} (+ optional {@code _glowmask}), {@code animations/<id>.animation.json}.
 */
public class BlockbenchMobRenderer<T extends Mob & UmrBlockbenchMob> extends GeoEntityRenderer<T> {
    public BlockbenchMobRenderer(EntityRendererProvider.Context context, String id, float scale, float shadowRadius) {
        super(context, new Model<>(id));
        this.withScale(scale);
        this.shadowRadius = shadowRadius;
        // Only mobs whose build produced a glowmask get the emissive layer.
        ResourceLocation glowmask = ResourceLocation.tryBuild("usless_mobs", "textures/entity/" + id + "_glowmask.png");
        if (context.getResourceManager().getResource(glowmask).isPresent()) {
            this.addRenderLayer(new PulsingGlowLayer<>(this));
        }
        this.addRenderLayer(new HeldItemLayer<>(this));
    }

    /** GeckoLib's emissive glowmask layer with the mob's {@link UmrBlockbenchMob#umrGlowAlpha} (default 1). */
    private static final class PulsingGlowLayer<T extends Mob & UmrBlockbenchMob> extends AutoGlowingGeoLayer<T> {
        PulsingGlowLayer(GeoEntityRenderer<T> renderer) {
            super(renderer);
        }

        @Override
        public void render(com.mojang.blaze3d.vertex.PoseStack poseStack, T animatable, software.bernie.geckolib.cache.object.BakedGeoModel bakedModel,
                           RenderType renderType, MultiBufferSource bufferSource, com.mojang.blaze3d.vertex.VertexConsumer buffer,
                           float partialTick, int packedLight, int packedOverlay) {
            float alpha = Math.max(0.0F, Math.min(1.0F, animatable.umrGlowAlpha(partialTick)));
            if (alpha >= 1.0F) {
                super.render(poseStack, animatable, bakedModel, renderType, bufferSource, buffer, partialTick, packedLight, packedOverlay);
                return;
            }
            if (alpha <= 0.0F) {
                return;
            }
            RenderType emissive = getRenderType(animatable);
            getRenderer().reRender(bakedModel, poseStack, bufferSource, animatable, emissive,
                    bufferSource.getBuffer(emissive), partialTick, net.minecraft.client.renderer.LightTexture.FULL_SKY,
                    net.minecraft.client.renderer.texture.OverlayTexture.NO_OVERLAY, 1, 1, 1, alpha);
        }
    }

    /**
     * Draws the main-hand item (the witch's potion, a drowned's trident, what the allay carries, the
     * octopus' catch) at the bone the mob names in {@link UmrBlockbenchMob#umrHeldItemAnchor()}.
     */
    private static final class HeldItemLayer<T extends Mob & UmrBlockbenchMob> extends software.bernie.geckolib.renderer.layer.BlockAndItemGeoLayer<T> {
        HeldItemLayer(GeoEntityRenderer<T> renderer) {
            super(renderer);
        }

        @Override
        protected net.minecraft.world.item.ItemStack getStackForBone(software.bernie.geckolib.cache.object.GeoBone bone, T animatable) {
            UmrBlockbenchMob.HeldItemAnchor anchor = animatable.umrHeldItemAnchor();
            if (anchor == null || !anchor.bone().equals(bone.getName())) {
                return null;
            }
            net.minecraft.world.item.ItemStack stack = animatable.getMainHandItem();
            return stack.isEmpty() ? null : stack;
        }

        @Override
        protected net.minecraft.world.item.ItemDisplayContext getTransformTypeForStack(software.bernie.geckolib.cache.object.GeoBone bone,
                net.minecraft.world.item.ItemStack stack, T animatable) {
            return animatable.umrHeldItemAnchor().hand()
                    ? net.minecraft.world.item.ItemDisplayContext.THIRD_PERSON_RIGHT_HAND
                    : net.minecraft.world.item.ItemDisplayContext.GROUND;
        }

        @Override
        protected void renderStackForBone(com.mojang.blaze3d.vertex.PoseStack pose, software.bernie.geckolib.cache.object.GeoBone bone,
                net.minecraft.world.item.ItemStack stack, T animatable, MultiBufferSource buffers, float partialTick, int light, int overlay) {
            UmrBlockbenchMob.HeldItemAnchor a = animatable.umrHeldItemAnchor();
            if (a.hand()) {
                // vanilla renders living models in a space flipped by scale(-1, -1, 1); GeckoLib does not,
                // so first undo that flip (180 deg about Z), then vanilla ItemInHandLayer's own turns
                pose.mulPose(com.mojang.math.Axis.ZP.rotationDegrees(180.0F));
                pose.mulPose(com.mojang.math.Axis.XP.rotationDegrees(-90.0F));
                pose.mulPose(com.mojang.math.Axis.YP.rotationDegrees(180.0F));
            }
            pose.translate(a.x() / 16.0F, a.y() / 16.0F, a.z() / 16.0F);
            pose.scale(a.scale(), a.scale(), a.scale());
            super.renderStackForBone(pose, bone, stack, animatable, buffers, partialTick, light, overlay);
        }
    }

    @Override
    public Color getRenderColor(T animatable, float partialTick, int packedLight) {
        return new Color(animatable.umrRenderTint(partialTick));
    }

    @Override
    public RenderType getRenderType(T animatable, ResourceLocation texture, MultiBufferSource bufferSource, float partialTick) {
        // Fading mobs (octopus camouflage) and see-through parts need a translucent pass; everything else stays cutout.
        return animatable.umrTranslucent() || (animatable.umrRenderTint(partialTick) >>> 24) < 255
                ? RenderType.entityTranslucent(texture)
                : super.getRenderType(animatable, texture, bufferSource, partialTick);
    }

    @Override
    protected float getDeathMaxRotation(T entity) {
        return 0; // Every Blockbench mob authors its own death clip.
    }

    private static final class Model<T extends Mob & UmrBlockbenchMob> extends GeoModel<T> {
        private final ResourceLocation geo;
        private final String id;
        private final ResourceLocation texture;
        private final java.util.Map<String, ResourceLocation> variants = new java.util.HashMap<>();
        private final ResourceLocation animation;

        Model(String id) {
            this.id = id;
            this.geo = ResourceLocation.tryBuild("usless_mobs", "geo/" + id + ".geo.json");
            this.texture = ResourceLocation.tryBuild("usless_mobs", "textures/entity/" + id + ".png");
            this.animation = ResourceLocation.tryBuild("usless_mobs", "animations/" + id + ".animation.json");
        }

        @Override public ResourceLocation getModelResource(T entity) { return this.geo; }
        @Override public ResourceLocation getTextureResource(T entity) {
            String variant = entity.umrTextureVariant();
            return variant.isEmpty() ? this.texture : this.variants.computeIfAbsent(variant,
                    v -> ResourceLocation.tryBuild("usless_mobs", "textures/entity/" + this.id + v + ".png"));
        }
        @Override public ResourceLocation getAnimationResource(T entity) { return this.animation; }
    }
}
