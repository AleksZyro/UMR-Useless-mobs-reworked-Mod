package com.Momik.usless_mobs.client;

import com.Momik.usless_mobs.entity.UmrBlockbenchMob;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.Mob;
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
            this.addRenderLayer(new AutoGlowingGeoLayer<>(this));
        }
    }

    @Override
    protected float getDeathMaxRotation(T entity) {
        return 0; // Every Blockbench mob authors its own death clip.
    }

    private static final class Model<T extends Mob & UmrBlockbenchMob> extends GeoModel<T> {
        private final ResourceLocation geo;
        private final ResourceLocation texture;
        private final ResourceLocation animation;

        Model(String id) {
            this.geo = ResourceLocation.tryBuild("usless_mobs", "geo/" + id + ".geo.json");
            this.texture = ResourceLocation.tryBuild("usless_mobs", "textures/entity/" + id + ".png");
            this.animation = ResourceLocation.tryBuild("usless_mobs", "animations/" + id + ".animation.json");
        }

        @Override public ResourceLocation getModelResource(T entity) { return this.geo; }
        @Override public ResourceLocation getTextureResource(T entity) { return this.texture; }
        @Override public ResourceLocation getAnimationResource(T entity) { return this.animation; }
    }
}
