package com.Momik.usless_mobs.client;

import com.Momik.usless_mobs.entity.CoralDrownedEntity;
import net.minecraft.client.model.geom.ModelLayers;
import net.minecraft.client.renderer.entity.DrownedRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.monster.Zombie;

public class CoralDrownedRenderer extends DrownedRenderer {
    public CoralDrownedRenderer(EntityRendererProvider.Context context) {
        super(context);
        this.model = new CoralDrownedModel<>(context.bakeLayer(ModelLayers.DROWNED));
        this.layers.clear();
        ExactWeightedRig weightedRig = ExactWeightedRig.load(
                context.getResourceManager(), CustomMob3DModel.Variant.CORAL_DROWNED);
        this.addLayer(new ExactHeldItemLayer<>(this, context.getItemInHandRenderer(),
                CustomMob3DModel.Variant.CORAL_DROWNED, weightedRig));
        this.addLayer(new ExactMobMeshLayer<>(this, context.getResourceManager(),
                CustomMob3DModel.Variant.CORAL_DROWNED,
                CustomMobModelLayers.CORAL_DROWNED_EXACT_TEXTURE, weightedRig));
    }

    @Override
    public ResourceLocation getTextureLocation(Zombie entity) {
        if (entity instanceof CoralDrownedEntity) {
            return CustomMobModelLayers.TRANSPARENT_BASE_TEXTURE;
        }
        return super.getTextureLocation(entity);
    }
}
