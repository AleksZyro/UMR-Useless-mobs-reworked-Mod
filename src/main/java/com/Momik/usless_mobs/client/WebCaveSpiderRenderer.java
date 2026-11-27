package com.Momik.usless_mobs.client;

import com.Momik.usless_mobs.entity.WebCaveSpiderEntity;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import software.bernie.geckolib.model.GeoModel;
import software.bernie.geckolib.renderer.GeoEntityRenderer;
import software.bernie.geckolib.renderer.layer.AutoGlowingGeoLayer;

/** Blockbench cuboid model (UMR rebuild pilot); eyes glow via the _glowmask texture. */
public final class WebCaveSpiderRenderer extends GeoEntityRenderer<WebCaveSpiderEntity> {
    // Same scale as vanilla's cave spider: keeps the 1.30 x 0.56 hitbox around the rendered body.
    private static final float MODEL_SCALE = 0.7F;

    public WebCaveSpiderRenderer(EntityRendererProvider.Context context) {
        super(context, new Model());
        this.withScale(MODEL_SCALE);
        this.shadowRadius = 0.6F;
        this.addRenderLayer(new AutoGlowingGeoLayer<>(this));
    }

    @Override
    protected float getDeathMaxRotation(WebCaveSpiderEntity entity) {
        return 0; // The authored death clip flips the spider; never add vanilla's side flop.
    }

    private static final class Model extends GeoModel<WebCaveSpiderEntity> {
        private static final ResourceLocation GEO = ResourceLocation.tryBuild("usless_mobs", "geo/web_cave_spider.geo.json");
        private static final ResourceLocation TEXTURE = ResourceLocation.tryBuild("usless_mobs", "textures/entity/web_cave_spider.png");
        private static final ResourceLocation ANIMATION = ResourceLocation.tryBuild("usless_mobs", "animations/web_cave_spider.animation.json");

        @Override public ResourceLocation getModelResource(WebCaveSpiderEntity entity) { return GEO; }
        @Override public ResourceLocation getTextureResource(WebCaveSpiderEntity entity) { return TEXTURE; }
        @Override public ResourceLocation getAnimationResource(WebCaveSpiderEntity entity) { return ANIMATION; }
    }
}
