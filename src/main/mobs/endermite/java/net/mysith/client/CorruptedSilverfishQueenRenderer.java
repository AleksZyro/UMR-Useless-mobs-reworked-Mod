package net.mysith.client;

import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import net.mysith.silverfish.CorruptedSilverfishEntity;
import net.mysith.silverfish.CorruptedSilverfishQueenEntity;
import software.bernie.geckolib.model.GeoModel;
import software.bernie.geckolib.renderer.GeoEntityRenderer;

/** The queen: the corrupted silverfish geometry and animation, scaled up, with the royal recolour of its atlas. */
public final class CorruptedSilverfishQueenRenderer extends GeoEntityRenderer<CorruptedSilverfishQueenEntity> {
    public CorruptedSilverfishQueenRenderer(EntityRendererProvider.Context context) {
        super(context, new Model());
        this.withScale(CorruptedSilverfishEntity.MODEL_SCALE * CorruptedSilverfishQueenEntity.SCALE);
        this.shadowRadius = 0.43F * CorruptedSilverfishQueenEntity.SCALE;
    }

    @Override
    protected float getDeathMaxRotation(CorruptedSilverfishQueenEntity entity) {
        return 0;
    }

    private static final class Model extends GeoModel<CorruptedSilverfishQueenEntity> {
        private static final ResourceLocation GEO = ResourceLocation.tryBuild("usless_mobs", "geo/silverfish_v07.geo.json");
        private static final ResourceLocation TEXTURE = ResourceLocation.tryBuild("usless_mobs", "textures/entity/silverfish_queen.png");
        private static final ResourceLocation ANIMATION = ResourceLocation.tryBuild("usless_mobs", "animations/silverfish_v08.animation.json");

        @Override public ResourceLocation getModelResource(CorruptedSilverfishQueenEntity entity) { return GEO; }
        @Override public ResourceLocation getTextureResource(CorruptedSilverfishQueenEntity entity) { return TEXTURE; }
        @Override public ResourceLocation getAnimationResource(CorruptedSilverfishQueenEntity entity) { return ANIMATION; }
    }
}
