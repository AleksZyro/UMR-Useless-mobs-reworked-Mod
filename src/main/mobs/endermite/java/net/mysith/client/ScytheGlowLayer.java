package net.mysith.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.mysith.item.BalanceScytheItem;
import net.mysith.item.ScytheItem;
import software.bernie.geckolib.cache.object.BakedGeoModel;
import software.bernie.geckolib.renderer.GeoRenderer;
import software.bernie.geckolib.renderer.layer.AutoGlowingGeoLayer;

/**
 * Emissiver Glow der Sensen (Glowmasks aus tools/item_art/build_scythes.py): Sith karmesinrote Schneide,
 * Voidbound magenta Schneide + Auge, Celestial Stern im Kopf, Living Kristallschneide + Gemmen.
 * Balance leuchtet nicht und hat keine Glowmask -- sie wird übersprungen, damit GeckoLib keine (fehlende)
 * Glowmask laden muss (das würde mit "must have at least one pixel" crashen).
 */
public class ScytheGlowLayer extends AutoGlowingGeoLayer<ScytheItem> {
    public ScytheGlowLayer(GeoRenderer<ScytheItem> renderer) {
        super(renderer);
    }

    @Override
    public void render(PoseStack poseStack, ScytheItem animatable, BakedGeoModel bakedModel,
                       RenderType renderType, MultiBufferSource bufferSource, VertexConsumer buffer,
                       float partialTick, int packedLight, int packedOverlay) {
        if (getRenderer() instanceof ScytheRenderer sr && sr.isGuiContext()) {
            return; // im Inventar-Icon kein Glow-Overlay
        }
        if (!(animatable instanceof BalanceScytheItem)) {
            super.render(poseStack, animatable, bakedModel, renderType, bufferSource, buffer,
                    partialTick, packedLight, packedOverlay);
        }
    }
}
