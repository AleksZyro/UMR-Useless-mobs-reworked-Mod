package com.Momik.usless_mobs.client;

import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.HuskRenderer;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.monster.Zombie;

public class RootedHuskRenderer extends HuskRenderer {
    public RootedHuskRenderer(EntityRendererProvider.Context context) {
        super(context);
        this.layers.clear();
        ExactWeightedRig weightedRig = ExactWeightedRig.load(
                context.getResourceManager(), CustomMob3DModel.Variant.ROOTED_HUSK);
        this.addLayer(new ExactHeldItemLayer<>(this, context.getItemInHandRenderer(),
                CustomMob3DModel.Variant.ROOTED_HUSK, weightedRig));
        this.addLayer(new ExactMobMeshLayer<>(this, context.getResourceManager(),
                CustomMob3DModel.Variant.ROOTED_HUSK,
                CustomMobModelLayers.ROOTED_HUSK_MINECRAFT_NATIVE_TEXTURE, weightedRig));
    }

    @Override
    public ResourceLocation getTextureLocation(Zombie entity) {
        return CustomMobModelLayers.TRANSPARENT_BASE_TEXTURE;
    }
}
