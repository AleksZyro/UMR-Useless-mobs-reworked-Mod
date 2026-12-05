package com.Momik.usless_mobs.entity;

import software.bernie.geckolib.core.animatable.instance.AnimatableInstanceCache;
import software.bernie.geckolib.util.GeckoLibUtil;
import java.util.UUID;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.util.Mth;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EntityDimensions;
import net.minecraft.world.entity.Pose;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.OcelotAttackGoal;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.animal.Ocelot;
import net.minecraft.world.level.Level;

/** Dedicated UMR jungle hunter; vanilla ocelots retain their vanilla model. */
public final class LivingOcelotEntity extends Ocelot implements UmrBlockbenchMob {
    private final AnimatableInstanceCache geoCache = GeckoLibUtil.createInstanceCache(this);
    public static final byte ACTION_IDLE = 0;
    public static final byte ACTION_POUNCE_BITE = 1;
    public static final byte ACTION_REAR_SCRATCH = 2;
    // Quick crouch and lunge: the bite lands after 5 ticks (the clip's bite key at 0.25 s).
    private static final int POUNCE_TICKS = 10;
    // Two paw contacts must be ten ticks apart for vanilla equal-hit immunity.
    // The 24-tick clip keeps them near the visible 30%/70% stroke peaks.
    private static final int SCRATCH_TICKS = 24;
    private static final EntityDataAccessor<Byte> ACTION_STATE =
            SynchedEntityData.defineId(LivingOcelotEntity.class, EntityDataSerializers.BYTE);
    private static final EntityDataAccessor<Integer> ACTION_TICKS =
            SynchedEntityData.defineId(LivingOcelotEntity.class, EntityDataSerializers.INT);
    private UUID attackTargetId;
    private int attackEffectEvents;
    private static final EntityDimensions NATIVE_REAR_DIMENSIONS = EntityDimensions.scalable(1.85F, 1.60F);
    private static final EntityDimensions NATIVE_BITE_DIMENSIONS = EntityDimensions.scalable(1.75F, 1.15F);

    private static boolean nativePilotDimensions() {
        return !net.minecraftforge.fml.loading.FMLEnvironment.production
                && Boolean.getBoolean("umr.qa.hidden") && Boolean.getBoolean("umr.qa.geckoIdle")
                && "ocelot".equals(System.getProperty("umr.qa.scene"))
                && "entity_state".equals(System.getProperty("umr.qa.geckoAttack"));
    }

    @Override public EntityDimensions getDimensions(Pose pose) {
        if (nativePilotDimensions()) {
            if (getActionState() == ACTION_REAR_SCRATCH) return NATIVE_REAR_DIMENSIONS;
            if (getActionState() == ACTION_POUNCE_BITE) return NATIVE_BITE_DIMENSIONS;
        }
        return super.getDimensions(pose);
    }

    @Override public void onSyncedDataUpdated(EntityDataAccessor<?> key) {
        super.onSyncedDataUpdated(key);
        if (nativePilotDimensions() && ACTION_STATE.equals(key)) refreshDimensions();
    }

    @Override public AABB getBoundingBoxForCulling() {
        // Tail affects visibility only, never physical collisions or damage reach.
        return nativePilotDimensions() ? super.getBoundingBoxForCulling().inflate(.75D,.05D,.75D)
                : super.getBoundingBoxForCulling();
    }

    public LivingOcelotEntity(EntityType<? extends Ocelot> type, Level level) {
        super(type, level);
    }

    @Override
    protected void registerGoals() {
        super.registerGoals();
        this.goalSelector.removeAllGoals(goal -> goal instanceof OcelotAttackGoal);
        this.goalSelector.addGoal(8, new OcelotAttackGoal(this) {
            @Override
            public void tick() {
                super.tick();
                LivingOcelotEntity hunter = LivingOcelotEntity.this;
                LivingEntity target = hunter.getTarget();
                // A wide mob's final path node can count as reached before its
                // paws can reach the target. Finish through normal MoveControl,
                // preserving collision, speed, goal priority and obstruction.
                if (target != null && target.isAlive() && hunter.getNavigation().isDone()
                        && hunter.distanceToSqr(target) < 9.0D && hunter.hasLineOfSight(target)
                        && !hunter.getBoundingBox().inflate(0.05D).intersects(target.getBoundingBox())) {
                    hunter.getMoveControl().setWantedPosition(
                            target.getX(), target.getY(), target.getZ(), 0.6D);
                }
            }
        });
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Ocelot.createAttributes()
                .add(Attributes.MAX_HEALTH, 24.0D)
                .add(Attributes.MOVEMENT_SPEED, 0.34D)
                .add(Attributes.ATTACK_DAMAGE, 5.0D);
    }

    @Override
    protected void defineSynchedData() {
        super.defineSynchedData();
        this.entityData.define(ACTION_STATE, ACTION_IDLE);
        this.entityData.define(ACTION_TICKS, 0);
    }

    @Override
    public void aiStep() {
        super.aiStep();
        if (!this.level().isClientSide) {
            tickAttackContacts();
        }
    }

    @Override
    public boolean doHurtTarget(Entity target) {
        boolean pounce = !this.onGround() || this.isSprinting() || this.random.nextBoolean();
        return pounce ? startPounceBite(target) : startRearScratch(target);
    }

    public boolean startPounceBite(Entity target) {
        if (nativePilotDimensions() && getActionState() == ACTION_IDLE
                && this.level().getBlockCollisions(this, NATIVE_BITE_DIMENSIONS.makeBoundingBox(position()))
                .iterator().hasNext()) return false;
        return startAttack(ACTION_POUNCE_BITE, POUNCE_TICKS, target);
    }

    public boolean startRearScratch(Entity target) {
        if (nativePilotDimensions() && this.level().getBlockCollisions(this, NATIVE_REAR_DIMENSIONS.makeBoundingBox(position()))
                .iterator().hasNext()) return startPounceBite(target);
        return startAttack(ACTION_REAR_SCRATCH, SCRATCH_TICKS, target);
    }

    private boolean startAttack(byte action, int duration, Entity target) {
        if (this.level().isClientSide || !canContact(target)) {
            return false;
        }
        if (getActionState() != ACTION_IDLE) {
            return true;
        }
        this.attackTargetId = target.getUUID();
        this.entityData.set(ACTION_STATE, action);
        this.entityData.set(ACTION_TICKS, duration);
        // The clip starts with the action, so its contact keys meet the hit ticks below.
        this.triggerAnim(UmrBlockbenchMob.ACTION, action == ACTION_POUNCE_BITE ? "pounce" : "attack");
        return true;
    }

    public byte getActionState() {
        return this.entityData.get(ACTION_STATE);
    }

    public int getAttackDurationTicks() {
        return switch (getActionState()) {
            case ACTION_POUNCE_BITE -> POUNCE_TICKS;
            case ACTION_REAR_SCRATCH -> SCRATCH_TICKS;
            default -> 0;
        };
    }

    /** Number of confirmed hit-effect emissions since this entity was spawned. */
    public int getAttackEffectEvents() {
        return attackEffectEvents;
    }

    public float getAttackProgress(float partialTicks) {
        byte action = getActionState();
        if (action == ACTION_IDLE) {
            return 0.0F;
        }
        int duration = getAttackDurationTicks();
        float remaining = this.entityData.get(ACTION_TICKS) - partialTicks;
        return Mth.clamp(1.0F - remaining / duration, 0.0F, 1.0F);
    }

    private void tickAttackContacts() {
        int remaining = this.entityData.get(ACTION_TICKS);
        byte action = getActionState();
        if (remaining <= 0 || action == ACTION_IDLE) {
            this.entityData.set(ACTION_STATE, ACTION_IDLE);
            this.entityData.set(ACTION_TICKS, 0);
            this.attackTargetId = null;
            return;
        }

        if (action == ACTION_POUNCE_BITE && remaining == 5) {
            hurtAttackTarget(1.0F);
        } else if (action == ACTION_REAR_SCRATCH && (remaining == 17 || remaining == 7)) {
            hurtAttackTarget(0.55F);
        }
        this.entityData.set(ACTION_TICKS, remaining - 1);
    }

    private void hurtAttackTarget(float damageScale) {
        if (!(this.level() instanceof ServerLevel serverLevel) || this.attackTargetId == null) {
            return;
        }
        Entity target = serverLevel.getEntity(this.attackTargetId);
        if (!canContact(target)) {
            return;
        }
        double attackDamage = this.getAttributeValue(Attributes.ATTACK_DAMAGE);
        if (!target.hurt(this.damageSources().mobAttack(this), (float) attackDamage * damageScale)) {
            return;
        }
        boolean scratch = getActionState() == ACTION_REAR_SCRATCH;
        serverLevel.sendParticles(
                scratch ? net.mysith.registry.ModParticles.FUR_TUFT.get() : net.mysith.registry.ModParticles.FUR_TUFT.get(),
                target.getX(), target.getY(0.6D), target.getZ(),
                scratch ? 1 : 4, 0.2D, 0.18D, 0.2D, 0.02D);
        serverLevel.playSound(
                null, target.blockPosition(),
                com.Momik.usless_mobs.registry.ModSounds.LIVING_OCELOT_POUNCE.get(),
                SoundSource.HOSTILE, scratch ? 0.6F : 0.9F,
                (scratch ? 1.25F : 1.0F) + (this.random.nextFloat() - 0.5F) * 0.1F);
        attackEffectEvents++;
    }

    private boolean canContact(Entity target) {
        // Short paw/jaw extension, not a multi-block radius or a hit through walls.
        return target != null && target.isAlive()
                && this.getBoundingBox().inflate(0.35D).intersects(target.getBoundingBox())
                && this.hasLineOfSight(target);
    }

    @Override
    public String umrAssetId() {
        return "living_ocelot";
    }

    /** The scratch / pounce clips start with the action (startAttack), not on the later hit. */
    @Override
    public boolean umrAutoAttackAnimation() {
        return false;
    }

    @Override
    public String[] umrAbilityClips() {
        return new String[] {"pounce"};
    }

    /** Vanilla ocelots crouch while stalking and sprint at chase speed; the model follows with gaits. */
    @Override
    public String umrLocomotionClip(boolean moving) {
        if (!moving) {
            return "idle";
        }
        if (this.isCrouching()) {
            return "sneak";
        }
        return this.isSprinting() ? "run" : "walk";
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return this.geoCache;
    }

    @Override
    protected net.minecraft.sounds.SoundEvent getAmbientSound() {
        return com.Momik.usless_mobs.registry.ModSounds.LIVING_OCELOT_AMBIENT.get();
    }

    @Override
    protected net.minecraft.sounds.SoundEvent getHurtSound(net.minecraft.world.damagesource.DamageSource source) {
        return com.Momik.usless_mobs.registry.ModSounds.LIVING_OCELOT_HURT.get();
    }

    @Override
    protected net.minecraft.sounds.SoundEvent getDeathSound() {
        return com.Momik.usless_mobs.registry.ModSounds.LIVING_OCELOT_DEATH.get();
    }
}
