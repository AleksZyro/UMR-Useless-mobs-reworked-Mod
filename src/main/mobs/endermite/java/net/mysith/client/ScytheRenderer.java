package net.mysith.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import net.mysith.item.ScytheItem;
import software.bernie.geckolib.cache.object.BakedGeoModel;
import software.bernie.geckolib.cache.object.GeoBone;
import software.bernie.geckolib.renderer.GeoItemRenderer;

public class ScytheRenderer extends GeoItemRenderer<ScytheItem> {
    private ItemDisplayContext currentContext = ItemDisplayContext.NONE;

    public ScytheRenderer() {
        super(new ScytheModel());
        // Kein Sonder-Shader: die Klingen sind normale Pixel-Texturen.
        // Emissiver Glow für sith/voidbound/celestial/living (eigener Layer überspringt
        // balance -> kein Glowmask-Load dafür, kein Crash).
        addRenderLayer(new ScytheGlowLayer(this));
        // Voidbound: the "portal" bone (blade body and staff panels) is drawn with the vanilla end portal shader.
        addRenderLayer(new ScythePortalLayer(this));
    }

    /** True while ScythePortalLayer re-renders the model: only the "portal" bone draws then, and only then. */
    boolean portalPass = false;

    @Override
    public void renderCubesOfBone(PoseStack poseStack, GeoBone bone, VertexConsumer buffer, int packedLight,
                                  int packedOverlay, float red, float green, float blue, float alpha) {
        if (portalPass != "portal".equals(bone.getName())) {
            return;
        }
        super.renderCubesOfBone(poseStack, bone, buffer, packedLight, packedOverlay, red, green, blue, alpha);
    }

    /** True im Inventar-GUI -- dort soll der Glow nicht über das Icon rendern. */
    public boolean isGuiContext() {
        return currentContext == ItemDisplayContext.GUI;
    }

    @Override
    public void renderByItem(ItemStack stack, ItemDisplayContext displayContext, PoseStack poseStack,
                             MultiBufferSource bufferSource, int packedLight, int packedOverlay) {
        this.currentContext = displayContext;
        super.renderByItem(stack, displayContext, poseStack, bufferSource, packedLight, packedOverlay);
    }

    // Vor dem Hauptpass: blade-Bone verstecken, wenn sie stattdessen per Portal-Layer kommt.
    // Wichtig, da die Scythe-Familie dieselbe Sith-Silhouette nutzt -> jedes Mal
    // explizit setzen.
    @Override
    public void preRender(PoseStack poseStack, ScytheItem animatable, BakedGeoModel model,
                          MultiBufferSource bufferSource, VertexConsumer buffer, boolean isReRender,
                          float partialTick, int packedLight, int packedOverlay,
                          float red, float green, float blue, float alpha) {
        GeoBone blade = model.getBone("blade").orElse(null);
        if (blade != null) {
            blade.setHidden(false);
        }
        super.preRender(poseStack, animatable, model, bufferSource, buffer, isReRender,
                partialTick, packedLight, packedOverlay, red, green, blue, alpha);
    }
}
