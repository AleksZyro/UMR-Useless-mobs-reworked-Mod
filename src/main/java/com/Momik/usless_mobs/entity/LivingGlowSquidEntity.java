package com.Momik.usless_mobs.entity;

import software.bernie.geckolib.core.animatable.instance.AnimatableInstanceCache;
import software.bernie.geckolib.util.GeckoLibUtil;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.GlowSquid;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;

/** Dedicated UMR glow squid; vanilla glow squids retain their vanilla model. */
public final class LivingGlowSquidEntity extends GlowSquid implements UmrBlockbenchMob {
    private final AnimatableInstanceCache geoCache = GeckoLibUtil.createInstanceCache(this);
    public LivingGlowSquidEntity(EntityType<? extends GlowSquid> type, Level level) {
        super(type, level);
    }

    public static AttributeSupplier.Builder createAttributes() {
        return GlowSquid.createAttributes()
                .add(Attributes.MAX_HEALTH, 16.0D);
    }

    @Override
    protected void dropCustomDeathLoot(DamageSource damageSource, int looting, boolean recentlyHit) {
        super.dropCustomDeathLoot(damageSource, looting, recentlyHit);
        int safeLooting = Math.max(0, looting);
        if (recentlyHit && this.random.nextFloat() < Math.min(0.80F, 0.40F + safeLooting * 0.10F)) {
            this.spawnAtLocation(new ItemStack(com.Momik.usless_mobs.registry.ModItems.GLOW_FLARE.get()));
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
        return "living_glow_squid";
    }

    @Override
    public boolean umrIsMoving(boolean geckoMoving) {
        // Swimmers and fliers move by impulse; GeckoLib's limb-swing test stays false.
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
        return com.Momik.usless_mobs.registry.ModSounds.LIVING_GLOW_SQUID_AMBIENT.get();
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
