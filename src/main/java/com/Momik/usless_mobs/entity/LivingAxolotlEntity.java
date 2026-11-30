package com.Momik.usless_mobs.entity;

import software.bernie.geckolib.core.animatable.instance.AnimatableInstanceCache;
import software.bernie.geckolib.util.GeckoLibUtil;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.memory.MemoryModuleType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.animal.axolotl.Axolotl;
import net.minecraft.world.level.Level;

/**
 * Dedicated UMR axolotl; vanilla axolotls retain their vanilla model.
 * Mobliste "Blasenstoss": while it hunts (vanilla brain attack target) and the prey is 2.5-10
 * blocks away in sight, it spits a water bolt (2 damage, short slowness) every 3 seconds.
 */
public final class LivingAxolotlEntity extends Axolotl implements UmrBlockbenchMob {
    private static final int BUBBLE_COOLDOWN = 60;
    private final AnimatableInstanceCache geoCache = GeckoLibUtil.createInstanceCache(this);
    private int bubbleCooldown = 20;
    public LivingAxolotlEntity(EntityType<? extends Axolotl> type, Level level) {
        super(type, level);
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Axolotl.createAttributes()
                .add(Attributes.MAX_HEALTH, 20.0D)
                .add(Attributes.MOVEMENT_SPEED, 0.24D);
    }

    @Override
    public void aiStep() {
        super.aiStep();
        if (this.level().isClientSide) {
            return;
        }
        if (this.bubbleCooldown > 0) {
            this.bubbleCooldown--;
            return;
        }
        LivingEntity target = this.getBrain().getMemory(MemoryModuleType.ATTACK_TARGET).orElse(null);
        if (target == null || !target.isAlive() || !this.hasLineOfSight(target)) {
            return;
        }
        double distance = this.distanceToSqr(target);
        if (distance > 6.25D && distance < 100.0D) {
            this.triggerAnim(UmrBlockbenchMob.ACTION, "bubble");
            WaterShotProjectile shot = new WaterShotProjectile(this.level(), this, 2.0F, 40);
            shot.setPos(this.getX(), this.getEyeY() - 0.1D, this.getZ());
            this.level().addFreshEntity(shot.aimAt(target, 1.1F));
            this.playSound(com.Momik.usless_mobs.registry.ModSounds.LIVING_AXOLOTL_BUBBLE.get(), 0.9F, 0.9F + this.random.nextFloat() * 0.2F);
            this.bubbleCooldown = BUBBLE_COOLDOWN;
        }
    }

    @Override
    public String[] umrAbilityClips() {
        return new String[] {"bubble"};
    }

    @Override
    public String umrLocomotionClip(boolean moving) {
        if (this.isPlayingDead()) {
            return "play_dead"; // vanilla play-dead (synced): lies on its side, limp, gills folded
        }
        if (this.isInWater() && !this.onGround()) {
            return "swim"; // an axolotl in open water floats with tucked legs, even when it hangs still
        }
        return moving ? "walk" : "idle";
    }

    @Override
    public double umrLocomotionSpeed(String clip, float limbSwingAmount) {
        if ("play_dead".equals(clip)) {
            return 1.0D;
        }
        if ("swim".equals(clip)) {
            // drifting: a slow, lazy tail beat; swimming: the full beat
            return this.getDeltaMovement().lengthSqr() > 1.0E-3D ? 1.0D : 0.35D;
        }
        return UmrBlockbenchMob.super.umrLocomotionSpeed(clip, limbSwingAmount);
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

    @Override
    protected net.minecraft.sounds.SoundEvent getAmbientSound() {
        return com.Momik.usless_mobs.registry.ModSounds.LIVING_AXOLOTL_AMBIENT.get();
    }

    @Override
    protected net.minecraft.sounds.SoundEvent getHurtSound(net.minecraft.world.damagesource.DamageSource source) {
        return com.Momik.usless_mobs.registry.ModSounds.LIVING_AXOLOTL_HURT.get();
    }

    @Override
    protected net.minecraft.sounds.SoundEvent getDeathSound() {
        return com.Momik.usless_mobs.registry.ModSounds.LIVING_AXOLOTL_DEATH.get();
    }
}
