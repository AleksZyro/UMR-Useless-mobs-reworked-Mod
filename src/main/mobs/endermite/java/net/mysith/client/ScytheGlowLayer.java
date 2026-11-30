package net.mysith.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.mysith.item.BalanceScytheItem;
import net.mysith.item.CelestialScytheItem;
import net.mysith.item.LivingScytheItem;
import net.mysith.item.ScytheItem;
import net.mysith.item.VoidboundScytheItem;
import software.bernie.geckolib.cache.object.BakedGeoModel;
import software.bernie.geckolib.renderer.GeoRenderer;
import software.bernie.geckolib.renderer.layer.AutoGlowingGeoLayer;

/**
 * Emissiver Glow der Schneide für celestial/living/balance/voidbound (Glowmasks aus
 * tools/item_art/build_scythes.py). Sith hat keine Glowmask und wird übersprungen -- damit GeckoLib
 * keine (leere) Glowmask laden muss (das würde mit "must have at least one pixel" crashen).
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
        if (animatable instanceof CelestialScytheItem
                || animatable instanceof LivingScytheItem
                || animatable instanceof BalanceScytheItem
                || animatable instanceof VoidboundScytheItem) {
            super.render(poseStack, animatable, bakedModel, renderType, bufferSource, buffer,
                    partialTick, packedLight, packedOverlay);
        }
    }
}
