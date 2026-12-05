package com.Momik.usless_mobs.client;

import com.Momik.usless_mobs.Usless_mobs;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.RabbitRenderer;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.animal.Rabbit;

/** The witch's rabbit decoy: an illusion, so it renders see-through in lilac with glowing magenta eyes. */
public final class WitchDecoyRenderer extends RabbitRenderer {
    private static final ResourceLocation TEXTURE = ResourceLocation.tryBuild(Usless_mobs.MODID, "textures/entity/witch_decoy.png");
    private static final ResourceLocation EYES = ResourceLocation.tryBuild(Usless_mobs.MODID, "textures/entity/witch_decoy_eyes.png");

    public WitchDecoyRenderer(EntityRendererProvider.Context context) {
        super(context);
        this.addLayer(new UmrEyesLayer<>(this, rabbit -> EYES));
    }

    @Override
    public ResourceLocation getTextureLocation(Rabbit rabbit) {
        return TEXTURE;
    }

    @Override
    protected RenderType getRenderType(Rabbit rabbit, boolean bodyVisible, boolean translucent, boolean glowing) {
        return RenderType.entityTranslucent(TEXTURE);
    }
}
