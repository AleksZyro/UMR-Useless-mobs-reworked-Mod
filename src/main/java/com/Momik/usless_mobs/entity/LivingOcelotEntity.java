package com.Momik.usless_mobs.entity;

import java.util.UUID;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.util.Mth;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.animal.Ocelot;
import net.minecraft.world.level.Level;

/** Dedicated UMR jungle hunter; vanilla ocelots retain their vanilla model. */
public final class LivingOcelotEntity extends Ocelot {
    public static final byte ACTION_IDLE = 0;
    public static final byte ACTION_POUNCE_BITE = 1;
    public static final byte ACTION_REAR_SCRATCH = 2;
    private static final int POUNCE_TICKS = 10;
    private static final int SCRATCH_TICKS = 14;
    private static final EntityDataAccessor<Byte> ACTION_STATE =
            SynchedEntityData.defineId(LivingOcelotEntity.class, EntityDataSerializers.BYTE);
    private static final EntityDataAccessor<Integer> ACTION_TICKS =
            SynchedEntityData.defineId(LivingOcelotEntity.class, EntityDataSerializers.INT);
    private UUID attackTargetId;

    public LivingOcelotEntity(EntityType<? extends Ocelot> type, Level level) {
        super(type, level);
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
        if (this.level().isClientSide) {
            return false;
        }
        if (getActionState() != ACTION_IDLE) {
            return true;
        }
        boolean pounce = !this.onGround() || this.isSprinting() || this.random.nextBoolean();
        byte action = pounce ? ACTION_POUNCE_BITE : ACTION_REAR_SCRATCH;
        this.attackTargetId = target.getUUID();
        this.entityData.set(ACTION_STATE, action);
        this.entityData.set(ACTION_TICKS, pounce ? POUNCE_TICKS : SCRATCH_TICKS);
        return true;
    }

    public byte getActionState() {
        return this.entityData.get(ACTION_STATE);
    }

    public float getAttackProgress(float partialTicks) {
        byte action = getActionState();
        if (action == ACTION_IDLE) {
            return 0.0F;
        }
        int duration = action == ACTION_REAR_SCRATCH ? SCRATCH_TICKS : POUNCE_TICKS;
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
        } else if (action == ACTION_REAR_SCRATCH && (remaining == 9 || remaining == 4)) {
            hurtAttackTarget(0.55F);
        }
        this.entityData.set(ACTION_TICKS, remaining - 1);
    }

    private void hurtAttackTarget(float damageScale) {
        if (!(this.level() instanceof ServerLevel serverLevel) || this.attackTargetId == null) {
            return;
        }
        Entity target = serverLevel.getEntity(this.attackTargetId);
        if (target == null || !target.isAlive() || this.distanceToSqr(target) > 12.25D) {
            return;
        }
        double attackDamage = this.getAttributeValue(Attributes.ATTACK_DAMAGE);
        target.hurt(this.damageSources().mobAttack(this), (float) attackDamage * damageScale);
    }
}
