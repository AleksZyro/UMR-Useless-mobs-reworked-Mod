package com.Momik.usless_mobs.client;

import com.Momik.usless_mobs.entity.EnderSlimeEntity;
import com.Momik.usless_mobs.Usless_mobs;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.SlimeRenderer;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.monster.Slime;

public class EnderSlimeRenderer extends SlimeRenderer {

    private static final ResourceLocation TEXTURE = ResourceLocation.tryBuild(Usless_mobs.MODID, "textures/entity/ender_schleim.png");
    private static final ResourceLocation EYES = ResourceLocation.tryBuild(Usless_mobs.MODID, "textures/entity/ender_schleim_eyes.png");
    private static final ResourceLocation SHELL_EYES = ResourceLocation.tryBuild(Usless_mobs.MODID, "textures/entity/ender_schleim_shell_eyes.png");

    public EnderSlimeRenderer(EntityRendererProvider.Context context) {
        super(context);
        // Before the vanilla outer shell: the translucent shell writes depth, so eyes drawn after it would be hidden.
        this.layers.add(0, new UmrEyesLayer<>(this, slime -> EYES));
        // After the shell: glow drawn on the shell surface in front of the inner eyes.
        this.addLayer(new SlimeShellEyesLayer<>(this, context.getModelSet(), SHELL_EYES));
    }

    @SuppressWarnings("unchecked")
    public static EntityRenderer<EnderSlimeEntity> createRenderer(EntityRendererProvider.Context context) {
        return (EntityRenderer<EnderSlimeEntity>) (EntityRenderer<?>) new EnderSlimeRenderer(context);
    }

    @Override
    public ResourceLocation getTextureLocation(Slime slime) {
        return TEXTURE;
    }
}
