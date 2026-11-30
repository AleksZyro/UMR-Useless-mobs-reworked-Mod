package com.Momik.usless_mobs.entity;

import software.bernie.geckolib.core.animatable.instance.AnimatableInstanceCache;
import software.bernie.geckolib.util.GeckoLibUtil;
import com.Momik.usless_mobs.registry.ModSounds;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ambient.Bat;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.level.Level;

/** Dedicated UMR living bat; it no longer replaces every vanilla bat. */
public final class LivingBatEntity extends Bat implements UmrBlockbenchMob {
    private final AnimatableInstanceCache geoCache = GeckoLibUtil.createInstanceCache(this);
    private static final int ECHO_ATTACK_COOLDOWN_TICKS = 80;

    private int echoAttackCooldown;

    public LivingBatEntity(EntityType<? extends Bat> type, Level level) {
        super(type, level);
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Bat.createAttributes()
                .add(Attributes.MAX_HEALTH, 12.0D);
    }

    @Override
    public void aiStep() {
        super.aiStep();
        if (!(this.level() instanceof ServerLevel serverLevel)) {
            return;
        }
        if (this.echoAttackCooldown > 0) {
            this.echoAttackCooldown--;
            return;
        }

        Player player = serverLevel.getNearestPlayer(this, 2.4D);
        if (player == null || player.getAbilities().instabuild) {
            return;
        }

        this.echoAttackCooldown = ECHO_ATTACK_COOLDOWN_TICKS;
        this.triggerAnim(ACTION, "attack");
        boolean night = isNight(serverLevel);
        player.hurt(this.damageSources().mobAttack(this), night ? 3.0F : 2.0F);
        player.addEffect(new MobEffectInstance(MobEffects.POISON, 45, 0));
        if (night) {
            player.addEffect(new MobEffectInstance(MobEffects.BLINDNESS, 45, 0));
            player.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 80, 0));
        }
        serverLevel.sendParticles(
                net.mysith.registry.ModParticles.ECHO_RING.get(),
                player.getX(), player.getY(0.55D), player.getZ(),
                night ? 5 : 3, 0.2D, 0.2D, 0.2D, 0.0D); // a few echo rings, not a cloud
        serverLevel.playSound(
                null,
                player.blockPosition(),
                ModSounds.LIVING_BAT_BITE.get(),
                SoundSource.HOSTILE,
                0.8F,
                0.9F); // snap transient at ~0.25 s = the jaw snap of the attack clip
    }

    private static boolean isNight(ServerLevel level) {
        long time = level.getDayTime() % 24000L;
        return time >= 13000L && time <= 23000L;
    }

    @Override
    public SoundEvent getAmbientSound() {
        return ModSounds.LIVING_BAT_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return ModSounds.LIVING_BAT_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return ModSounds.LIVING_BAT_DEATH.get();
    }

    @Override
    protected void dropCustomDeathLoot(DamageSource damageSource, int looting, boolean recentlyHit) {
        super.dropCustomDeathLoot(damageSource, looting, recentlyHit);
        int safeLooting = Math.max(0, looting);
        if (recentlyHit && this.random.nextFloat() < Math.min(0.40F, 0.12F + safeLooting * 0.04F)) {
            this.spawnAtLocation(new net.minecraft.world.item.ItemStack(
                    com.Momik.usless_mobs.registry.ModItems.BAT_WING.get()));
        }
    }

    /** The wings never stop: one-shots blend in and back out on the wingbeat controller (no pop). */
    @Override
    public boolean umrActionsBlendIntoLoop() {
        return true;
    }

    @Override
    public String umrAssetId() {
        return "living_bat";
    }

    @Override
    public boolean umrAutoAttackAnimation() {
        return false; // the bite is triggered in aiStep when it lands
    }

    @Override
    public String umrLocomotionClip(boolean moving) {
        // a resting bat hangs head down from the ceiling; flying: level flight or hovering
        return this.isResting() ? "roost" : moving ? "walk" : "idle";
    }

    @Override
    public double umrLocomotionSpeed(String clip, float limbSwingAmount) {
        return 1.0D; // wingbeats keep their natural rate, a flyer has no limb swing to match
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
