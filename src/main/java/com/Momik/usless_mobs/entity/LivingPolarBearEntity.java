package com.Momik.usless_mobs.entity;

import software.bernie.geckolib.core.animatable.instance.AnimatableInstanceCache;
import software.bernie.geckolib.util.GeckoLibUtil;
import com.Momik.usless_mobs.registry.ModSounds;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.animal.PolarBear;
import net.minecraft.world.level.Level;

import java.util.EnumSet;

/**
 * Dedicated UMR polar bear; vanilla polar bears keep their vanilla model.
 * Mobliste "Sprintangriff": from 5-12 blocks the bear gallops at its target and slams into it
 * (1.5x damage, strong knockback), then needs {@link #CHARGE_COOLDOWN} ticks to recover.
 */
public final class LivingPolarBearEntity extends PolarBear implements UmrBlockbenchMob {
    private static final int CHARGE_COOLDOWN = 160;
    private static final int CHARGE_MAX_TICKS = 50;
    private final AnimatableInstanceCache geoCache = GeckoLibUtil.createInstanceCache(this);
    private int chargeCooldown = 60;
    private int lastRearTick = -100;
    public LivingPolarBearEntity(EntityType<? extends PolarBear> type, Level level) {
        super(type, level);
    }

    @Override
    protected void registerGoals() {
        super.registerGoals();
        this.goalSelector.addGoal(0, new ChargeGoal());
    }

    public static final String NEXT_SHED_KEY = "usless_mobs.NextClawShed";
    /** One in-game day between two shed claws of the same bear; a dropped claw despawns after five minutes. */
    public static final long SHED_INTERVAL = 24000L;

    /**
     * Peaceful claw source: an adult bear rubbing on ice loses a claw now and then. The next allowed time is stored
     * on the bear, so reloading its chunk never brings a claw early, and at most one claw per bear and day can lie around.
     */
    public boolean shedClaw() {
        long now = this.level().getGameTime();
        long next = this.getPersistentData().getLong(NEXT_SHED_KEY);
        if (next == 0L) {
            this.getPersistentData().putLong(NEXT_SHED_KEY, now + SHED_INTERVAL / 2 + this.random.nextInt((int) (SHED_INTERVAL / 2)));
            return false;
        }
        if (now < next) {
            return false;
        }
        this.getPersistentData().putLong(NEXT_SHED_KEY, now + SHED_INTERVAL);
        this.spawnAtLocation(new net.minecraft.world.item.ItemStack(com.Momik.usless_mobs.registry.ModItems.BEAR_CLAW.get()));
        return true;
    }

    @Override
    public void aiStep() {
        super.aiStep();
        if (!this.level().isClientSide && !this.isBaby() && this.tickCount % 200 == 0) {
            shedClaw();
        }
        if (this.chargeCooldown > 0) {
            this.chargeCooldown--;
        }
    }

    /** The rearing paw strike starts when the bear stands up for its warning (~10 ticks before the hit). */
    @Override
    public void setStanding(boolean standing) {
        if (standing && !this.isStanding() && !this.level().isClientSide) {
            this.lastRearTick = this.tickCount;
            this.triggerAnim(UmrBlockbenchMob.ACTION, "attack");
        }
        super.setStanding(standing);
    }

    @Override
    public boolean doHurtTarget(net.minecraft.world.entity.Entity target) {
        boolean hit = super.doHurtTarget(target);
        if (hit && !this.level().isClientSide && this.tickCount - this.lastRearTick > 15) {
            this.triggerAnim(UmrBlockbenchMob.ACTION, "attack"); // hit without a warning stand
        }
        return hit;
    }

    @Override
    public boolean umrAutoAttackAnimation() {
        return false; // see setStanding / doHurtTarget; the charge impact plays "charge"
    }

    @Override
    public String[] umrAbilityClips() {
        return new String[] {"charge"};
    }

    @Override
    public String umrLocomotionClip(boolean moving) {
        if (!moving) {
            return "idle";
        }
        return this.isSprinting() ? "run" : "walk";
    }

    /**
     * Planted paws: walk 12.5 px stride / 0.33 s stance = 37.9 px/s, run (gallop) 13 px / 0.065 s =
     * 200 px/s at render scale 1.0. Ground speed = 43.17 * speed^2 b/s: wander 0.27 -> 3.15 b/s (walk
     * x1.33), melee chase 0.27 * 1.25 -> 4.92 b/s (walk x2.08), charge 0.27 * 1.3 (sprinting) * 2.1
     * -> 23.4 b/s (run x1.87).
     */
    @Override
    public double umrClipGroundSpeed(String clip) {
        return switch (clip) {
            case "walk" -> 37.9D / 16.0D;
            case "run" -> 200.6D / 16.0D;
            default -> 0.0D;
        };
    }

    @Override
    public double[] umrLocomotionRateLimits(String clip) {
        return "run".equals(clip) ? new double[] {0.6D, 2.0D} : new double[] {0.5D, 2.2D};
    }

    /** Gallop at the target and slam into it once; ends on impact, on timeout or when the target is lost. */
    private final class ChargeGoal extends Goal {
        private int ticks;
        private boolean hit;

        ChargeGoal() {
            this.setFlags(EnumSet.of(Goal.Flag.MOVE, Goal.Flag.LOOK));
        }

        private LivingEntity target() {
            LivingEntity target = LivingPolarBearEntity.this.getTarget();
            return target != null && target.isAlive() ? target : null;
        }

        @Override
        public boolean canUse() {
            LivingEntity target = this.target();
            if (target == null || LivingPolarBearEntity.this.chargeCooldown > 0 || LivingPolarBearEntity.this.isBaby()) {
                return false;
            }
            double distance = LivingPolarBearEntity.this.distanceToSqr(target);
            return distance > 25.0D && distance < 144.0D && LivingPolarBearEntity.this.hasLineOfSight(target);
        }

        @Override
        public boolean canContinueToUse() {
            return !this.hit && this.ticks > 0 && this.target() != null;
        }

        @Override
        public void start() {
            this.ticks = CHARGE_MAX_TICKS;
            this.hit = false;
            LivingPolarBearEntity.this.setSprinting(true);
        }

        @Override
        public void stop() {
            LivingPolarBearEntity.this.setSprinting(false);
            LivingPolarBearEntity.this.chargeCooldown = CHARGE_COOLDOWN;
            LivingPolarBearEntity.this.getNavigation().stop();
        }

        @Override
        public boolean requiresUpdateEveryTick() {
            return true;
        }

        @Override
        public void tick() {
            LivingEntity target = this.target();
            if (target == null) {
                return;
            }
            this.ticks--;
            LivingPolarBearEntity bear = LivingPolarBearEntity.this;
            bear.getLookControl().setLookAt(target, 30.0F, 30.0F);
            bear.getNavigation().moveTo(target, 2.1D);
            double reach = bear.getBbWidth() * 0.5D + target.getBbWidth() * 0.5D + 0.9D;
            if (bear.distanceToSqr(target) <= reach * reach) {
                this.hit = true;
                bear.triggerAnim(UmrBlockbenchMob.ACTION, "charge");
                bear.playSound(ModSounds.POLAR_BEAR_CHARGE.get(), 1.2F, bear.getVoicePitch()); // roar on the slam key
                float damage = (float) bear.getAttributeValue(Attributes.ATTACK_DAMAGE) * 1.5F;
                if (target.hurt(bear.damageSources().mobAttack(bear), damage)) {
                    float yaw = bear.getYRot() * Mth.DEG_TO_RAD;
                    target.knockback(1.4D, Mth.sin(yaw), -Mth.cos(yaw));
                    bear.doEnchantDamageEffects(bear, target);
                }
            }
        }
    }

    public static AttributeSupplier.Builder createAttributes() {
        return PolarBear.createAttributes()
                .add(Attributes.MAX_HEALTH, 36.0D)
                .add(Attributes.ATTACK_DAMAGE, 7.0D)
                .add(Attributes.MOVEMENT_SPEED, 0.27D);
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return ModSounds.POLAR_BEAR_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return ModSounds.POLAR_BEAR_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return ModSounds.POLAR_BEAR_DEATH.get();
    }

    @Override
    public String umrAssetId() {
        return "living_polar_bear";
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return this.geoCache;
    }
}
