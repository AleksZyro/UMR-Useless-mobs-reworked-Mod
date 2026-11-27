package net.mysith.client;

import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import net.mysith.silverfish.CorruptedSilverfishEntity;
import software.bernie.geckolib.model.GeoModel;
import software.bernie.geckolib.renderer.GeoEntityRenderer;

/** V07 geometry/atlas with V08 roll-and-curl death, and vanilla hurt/death overlay. */
public final class CorruptedSilverfishCuboidRenderer extends GeoEntityRenderer<CorruptedSilverfishEntity> {
    public CorruptedSilverfishCuboidRenderer(EntityRendererProvider.Context context) {
        super(context, new Model());
        this.withScale(CorruptedSilverfishEntity.MODEL_SCALE);
        this.shadowRadius = 0.43F;
    }

    @Override
    protected float getDeathMaxRotation(CorruptedSilverfishEntity entity) {
        return 0; // The authored clip rolls 180 degrees; never add vanilla's side flop.
    }

    @Override
    public boolean isShaking(CorruptedSilverfishEntity entity) {
        return entity.isInDirectSunlight();
    }

    private static final class Model extends GeoModel<CorruptedSilverfishEntity> {
        private static final ResourceLocation GEO = ResourceLocation.tryBuild("usless_mobs", "geo/silverfish_v07.geo.json");
        private static final ResourceLocation TEXTURE = ResourceLocation.tryBuild("usless_mobs", "textures/entity/silverfish_v06.png");
        private static final ResourceLocation ANIMATION = ResourceLocation.tryBuild("usless_mobs", "animations/silverfish_v08.animation.json");

        @Override public ResourceLocation getModelResource(CorruptedSilverfishEntity entity) { return GEO; }
        @Override public ResourceLocation getTextureResource(CorruptedSilverfishEntity entity) { return TEXTURE; }
        @Override public ResourceLocation getAnimationResource(CorruptedSilverfishEntity entity) { return ANIMATION; }
    }
}
