package com.Momik.usless_mobs.entity;

import com.Momik.usless_mobs.registry.ModEntities;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.projectile.ThrowableProjectile;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.HitResult;

/**
 * Small water bolt shared by the Mobliste water attacks: the axolotl's "Blasenstoss" and the coral
 * drowned's "Wasserbändigen". Pure particles (rendered with the vanilla no-op renderer): a stream
 * of splash and bubble particles, a splash burst on impact. Damage and slowness come from the
 * shooter; it also douses burning targets.
 */
public class WaterShotProjectile extends ThrowableProjectile {
    private float damage = 2.0F;
    private int slowTicks = 40;

    public WaterShotProjectile(EntityType<? extends WaterShotProjectile> type, Level level) {
        super(type, level);
    }

    public WaterShotProjectile(Level level, LivingEntity owner, float damage, int slowTicks) {
        super(ModEntities.WATER_SHOT.get(), owner, level);
        this.damage = damage;
        this.slowTicks = slowTicks;
    }

    /** Aim at the target's chest and launch; returns the shot for chaining. */
    public WaterShotProjectile aimAt(LivingEntity target, float speed) {
        double dx = target.getX() - this.getX();
        double dy = target.getY(0.5D) - this.getY();
        double dz = target.getZ() - this.getZ();
        this.shoot(dx, dy + Math.sqrt(dx * dx + dz * dz) * 0.06D, dz, speed, 1.5F);
        return this;
    }

    @Override
    protected void defineSynchedData() {
    }

    @Override
    protected float getGravity() {
        return 0.012F;  // a pressurised jet: almost straight, sags a little at range
    }

    @Override
    public void tick() {
        super.tick();
        if (this.level() instanceof ServerLevel server) {
            server.sendParticles(ParticleTypes.SPLASH, this.getX(), this.getY(), this.getZ(), 3, 0.06D, 0.06D, 0.06D, 0.0D);
            server.sendParticles(this.isInWater() ? ParticleTypes.BUBBLE : ParticleTypes.FALLING_WATER,
                    this.getX(), this.getY(), this.getZ(), 2, 0.08D, 0.08D, 0.08D, 0.02D);
            if (this.tickCount > 40) {
                this.discard();
            }
        }
    }

    @Override
    protected void onHitEntity(EntityHitResult result) {
        super.onHitEntity(result);
        Entity hit = result.getEntity();
        Entity owner = this.getOwner();
        if (hit == owner) {
            return;
        }
        hit.hurt(this.damageSources().mobProjectile(this, owner instanceof LivingEntity living ? living : null), this.damage);
        hit.clearFire();
        if (hit instanceof LivingEntity living && this.slowTicks > 0) {
            living.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, this.slowTicks, 0));
        }
    }

    @Override
    protected void onHit(HitResult result) {
        super.onHit(result);
        if (this.level() instanceof ServerLevel server) {
            server.sendParticles(ParticleTypes.SPLASH, this.getX(), this.getY(), this.getZ(), 24, 0.3D, 0.2D, 0.3D, 0.1D);
            server.sendParticles(ParticleTypes.BUBBLE_POP, this.getX(), this.getY(), this.getZ(), 8, 0.2D, 0.2D, 0.2D, 0.02D);
            server.playSound(null, this.getX(), this.getY(), this.getZ(), com.Momik.usless_mobs.registry.ModSounds.WATER_SHOT_SPLASH.get(), SoundSource.HOSTILE, 0.6F, 1.1F);
            this.discard();
        }
    }
}
