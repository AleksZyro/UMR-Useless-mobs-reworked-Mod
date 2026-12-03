package net.mysith.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.mysith.item.ScytheItem;
import software.bernie.geckolib.cache.object.BakedGeoModel;
import software.bernie.geckolib.renderer.layer.GeoRenderLayer;

/**
 * Draws the scythe's "portal" bone (only the Voidbound scythe has one: inner blade panels and staff panels,
 * written by tools/item_art/build_scythes.py) with the vanilla end portal shader, so those panels look and move
 * exactly like the End portal block: a screen-space starfield, not a painted texture. The magenta edge, spikes,
 * rings and head stay normal textured geometry around them.
 */
public class ScythePortalLayer extends GeoRenderLayer<ScytheItem> {
    public ScythePortalLayer(ScytheRenderer renderer) {
        super(renderer);
    }

    @Override
    public void render(PoseStack poseStack, ScytheItem animatable, BakedGeoModel bakedModel, RenderType renderType,
                       MultiBufferSource bufferSource, VertexConsumer buffer, float partialTick, int packedLight,
                       int packedOverlay) {
        if (bakedModel.getBone("portal").isEmpty() || !(getRenderer() instanceof ScytheRenderer renderer)) {
            return;
        }
        RenderType portal = RenderType.endPortal();
        renderer.portalPass = true;
        try {
            getRenderer().reRender(bakedModel, poseStack, bufferSource, animatable, portal,
                    bufferSource.getBuffer(portal), partialTick, packedLight, packedOverlay, 1.0F, 1.0F, 1.0F, 1.0F);
        } finally {
            renderer.portalPass = false;
        }
    }
}
