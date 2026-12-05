package com.Momik.usless_mobs.client;

import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.VertexFormat;
import java.util.function.Function;
import net.minecraft.Util;
import net.minecraft.client.renderer.RenderStateShard;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.resources.ResourceLocation;

/**
 * Emissive pass for worn armour: {@link RenderType#eyes} (full bright, additive) plus the two states the armour
 * itself is drawn with ({@code armorCutoutNoCull}): no back-face culling and the view-offset Z layering. Without
 * the same layering the armour, which is pulled slightly towards the camera, hides its own glow mask.
 */
public final class ArmorGlowRenderType extends RenderType {
    private static final Function<ResourceLocation, RenderType> ARMOR_GLOW = Util.memoize(texture -> create(
            "usless_mobs_armor_glow", DefaultVertexFormat.NEW_ENTITY, VertexFormat.Mode.QUADS, 256, false, true,
            RenderType.CompositeState.builder()
                    .setShaderState(RENDERTYPE_EYES_SHADER)
                    .setTextureState(new RenderStateShard.TextureStateShard(texture, false, false))
                    .setTransparencyState(ADDITIVE_TRANSPARENCY)
                    .setWriteMaskState(COLOR_WRITE)
                    .setCullState(NO_CULL)
                    .setLayeringState(VIEW_OFFSET_Z_LAYERING)
                    .createCompositeState(false)));

    private ArmorGlowRenderType(String name, VertexFormat format, VertexFormat.Mode mode, int bufferSize,
                                boolean affectsCrumbling, boolean sortOnUpload, Runnable setup, Runnable clear) {
        super(name, format, mode, bufferSize, affectsCrumbling, sortOnUpload, setup, clear);
    }

    public static RenderType armorGlow(ResourceLocation texture) {
        return ARMOR_GLOW.apply(texture);
    }
}
