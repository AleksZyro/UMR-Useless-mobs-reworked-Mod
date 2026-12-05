package com.Momik.usless_mobs.entity;

import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.animal.Squid;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import software.bernie.geckolib.core.animatable.instance.AnimatableInstanceCache;
import software.bernie.geckolib.util.GeckoLibUtil;

/** Dedicated UMR squid; vanilla squids keep their vanilla model and behaviour. */
public final class LivingSquidEntity extends Squid implements UmrBlockbenchMob {
    private final AnimatableInstanceCache geoCache = GeckoLibUtil.createInstanceCache(this);

    public LivingSquidEntity(EntityType<? extends Squid> type, Level level) {
        super(type, level);
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Squid.createAttributes()
                .add(Attributes.MAX_HEALTH, 14.0D);
    }

    @Override
    protected void dropCustomDeathLoot(DamageSource damageSource, int looting, boolean recentlyHit) {
        super.dropCustomDeathLoot(damageSource, looting, recentlyHit);
        int safeLooting = Math.max(0, looting);
        if (recentlyHit) {
            this.spawnAtLocation(new ItemStack(
                    com.Momik.usless_mobs.registry.ModItems.PRESSURIZED_INK_SAC.get(),
                    1 + this.random.nextInt(2 + safeLooting)));
        }
    }

    @Override
    public void aiStep() {
        float bodyBefore = this.yBodyRot;
        super.aiStep();
        SquidHeading.apply(this, bodyBefore, false); // peaceful: always mantle first
    }

    @Override
    public String umrAssetId() {
        return "living_squid";
    }

    @Override
    public boolean umrIsMoving(boolean geckoMoving) {
        // Squids swim by impulse; GeckoLib's limb-swing test stays false in water.
        return this.getDeltaMovement().lengthSqr() > 1.0E-4D;
    }

    @Override
    public String[] umrAbilityClips() {
        return new String[] {"ink"};
    }

    @Override
    public boolean hurt(DamageSource source, float amount) {
        boolean hurt = super.hurt(source, amount);
        if (hurt && !this.level().isClientSide && this.isAlive() && this.getLastHurtByMob() != null) {
            // vanilla squirts ink with the squirt sound right now: play the jet clip with it (replaces "hurt")
            this.triggerAnim(UmrBlockbenchMob.ACTION, "ink");
        }
        return hurt;
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return this.geoCache;
    }

    @Override
    protected net.minecraft.sounds.SoundEvent getAmbientSound() {
        return com.Momik.usless_mobs.registry.ModSounds.LIVING_SQUID_AMBIENT.get();
    }

    @Override
    protected net.minecraft.sounds.SoundEvent getHurtSound(net.minecraft.world.damagesource.DamageSource source) {
        return com.Momik.usless_mobs.registry.ModSounds.LIVING_SQUID_HURT.get();
    }

    @Override
    protected net.minecraft.sounds.SoundEvent getDeathSound() {
        return com.Momik.usless_mobs.registry.ModSounds.LIVING_SQUID_DEATH.get();
    }

    @Override
    protected net.minecraft.sounds.SoundEvent getSquirtSound() {
        return com.Momik.usless_mobs.registry.ModSounds.LIVING_SQUID_SQUIRT.get();
    }
}
