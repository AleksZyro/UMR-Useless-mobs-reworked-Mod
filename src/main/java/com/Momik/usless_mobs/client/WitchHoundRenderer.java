package com.Momik.usless_mobs.client;

import com.Momik.usless_mobs.Usless_mobs;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.WolfRenderer;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.animal.Wolf;

/** The witch's hunting hound: the vanilla wolf model in charcoal-violet fur with acid-green eyes. */
public final class WitchHoundRenderer extends WolfRenderer {
    private static final ResourceLocation TEXTURE = ResourceLocation.tryBuild(Usless_mobs.MODID, "textures/entity/witch_hound.png");
    private static final ResourceLocation EYES = ResourceLocation.tryBuild(Usless_mobs.MODID, "textures/entity/witch_hound_eyes.png");

    public WitchHoundRenderer(EntityRendererProvider.Context context) {
        super(context);
        this.addLayer(new UmrEyesLayer<>(this, wolf -> EYES));
    }

    @Override
    public ResourceLocation getTextureLocation(Wolf wolf) {
        return TEXTURE;
    }
}
