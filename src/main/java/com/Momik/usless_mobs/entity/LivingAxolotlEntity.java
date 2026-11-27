package com.Momik.usless_mobs.entity;

import software.bernie.geckolib.core.animatable.instance.AnimatableInstanceCache;
import software.bernie.geckolib.util.GeckoLibUtil;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.animal.axolotl.Axolotl;
import net.minecraft.world.level.Level;

/** Dedicated UMR axolotl; vanilla axolotls retain their vanilla model. */
public final class LivingAxolotlEntity extends Axolotl implements UmrBlockbenchMob {
    private final AnimatableInstanceCache geoCache = GeckoLibUtil.createInstanceCache(this);
    public LivingAxolotlEntity(EntityType<? extends Axolotl> type, Level level) {
        super(type, level);
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Axolotl.createAttributes()
                .add(Attributes.MAX_HEALTH, 20.0D)
                .add(Attributes.MOVEMENT_SPEED, 0.24D);
    }

    @Override
    public String umrAssetId() {
        return "living_axolotl";
    }

    @Override
    public boolean umrIsMoving(boolean geckoMoving) {
        // Swimmers and fliers move by impulse; GeckoLib's limb-swing test stays false.
        return this.getDeltaMovement().lengthSqr() > 1.0E-4D;
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return this.geoCache;
    }
}
