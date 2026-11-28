package com.Momik.usless_mobs.client;

import com.Momik.usless_mobs.entity.BlueSlimeEntity;
import com.Momik.usless_mobs.Usless_mobs;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.SlimeRenderer;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.monster.Slime;

public class BlueSlimeRenderer extends SlimeRenderer {

    private static final ResourceLocation BLUE_TEXTURE = ResourceLocation.tryBuild(Usless_mobs.MODID, "textures/entity/blauer_schleim.png");
    private static final ResourceLocation GOLD_TEXTURE = ResourceLocation.tryBuild(Usless_mobs.MODID, "textures/entity/goldener_schleim.png");
    private static final ResourceLocation STAR_TEXTURE = ResourceLocation.tryBuild(Usless_mobs.MODID, "textures/entity/star_schleim.png");
    private static final ResourceLocation STAR_EYES = ResourceLocation.tryBuild(Usless_mobs.MODID, "textures/entity/star_schleim_eyes.png");

    public BlueSlimeRenderer(EntityRendererProvider.Context context) {
        super(context);
        this.addLayer(new SlimeEquipmentLayer(this));
        this.addLayer(new UmrEyesLayer<>(this, slime -> slime instanceof BlueSlimeEntity blue && blue.isStar() ? STAR_EYES : null));
    }

    @SuppressWarnings("unchecked")
    public static EntityRenderer<BlueSlimeEntity> createRenderer(EntityRendererProvider.Context context) {
        return (EntityRenderer<BlueSlimeEntity>) (EntityRenderer<?>) new BlueSlimeRenderer(context);
    }

    @Override
    public ResourceLocation getTextureLocation(Slime slime) {
        if (slime instanceof BlueSlimeEntity blueSlime && blueSlime.isStar()) {
            return STAR_TEXTURE;
        }
        if (slime instanceof BlueSlimeEntity blueSlime && blueSlime.isGolden()) {
            return GOLD_TEXTURE;
        }

        return BLUE_TEXTURE;
    }
}
