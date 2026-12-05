package com.Momik.usless_mobs.entity;

import software.bernie.geckolib.core.animatable.instance.AnimatableInstanceCache;
import software.bernie.geckolib.util.GeckoLibUtil;
import com.Momik.usless_mobs.registry.ModSounds;
import java.util.UUID;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.util.Mth;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.DifficultyInstance;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Husk;
import net.minecraft.world.entity.monster.Zombie;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;

/** Dedicated UMR rooted husk; vanilla husks remain visually unchanged. */
public final class RootedHuskEntity extends Husk implements UmrBlockbenchMob {
    private final AnimatableInstanceCache geoCache = GeckoLibUtil.createInstanceCache(this);
    private static final int AXE_DURATION = 12;
    private static final int AXE_CONTACT_REMAINING = 4;
    /**
     * The swing whoosh starts with the swing (tick 0) and plays on a miss too; its air peaks at about
     * 0.29 s at pitch 0.95, just before contact. The chop is a short crack (peak within 0.02 s) that only plays in
     * applyAxeHit, at contact (tick 8, clip 0.30 s after the 2-tick blend), when the hit really lands.
     */
    private static final int AXE_SWING_SOUND_REMAINING = AXE_DURATION;
    private static final EntityDataAccessor<Integer> AXE_TICKS =
            SynchedEntityData.defineId(RootedHuskEntity.class, EntityDataSerializers.INT);
    private UUID axeTargetId;

    public RootedHuskEntity(EntityType<? extends Husk> type, Level level) {
        super(type, level);
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Zombie.createAttributes()
                .add(Attributes.MAX_HEALTH, 32.0D)
                .add(Attributes.ARMOR, 5.0D);
    }

    @Override
    protected void defineSynchedData() {
        super.defineSynchedData();
        this.entityData.define(AXE_TICKS, 0);
    }

    public boolean isAxeAttacking() {
        return this.entityData.get(AXE_TICKS) > 0;
    }

    public int getAxeAttackDurationTicks() {
        return AXE_DURATION;
    }

    public float getAxeAttackProgress(float partialTicks) {
        if (!isAxeAttacking()) return 0.0F;
        return Mth.clamp(1.0F - (this.entityData.get(AXE_TICKS) - partialTicks) / AXE_DURATION, 0.0F, 1.0F);
    }

    @Override
    public void aiStep() {
        super.aiStep();
        if (!this.level().isClientSide) tickAxeContact();
    }

    @Override
    protected void populateDefaultEquipmentSlots(RandomSource random, DifficultyInstance difficulty) {
        super.populateDefaultEquipmentSlots(random, difficulty);
        this.setLeftHanded(false);
        this.setItemSlot(EquipmentSlot.MAINHAND, new ItemStack(Items.IRON_AXE));
        this.setDropChance(EquipmentSlot.MAINHAND, 0.025F);
    }

    @Override
    public boolean doHurtTarget(Entity target) {
        if (this.level().isClientSide || !this.isAlive() || this.isNoAi() || !canAxeContact(target)) return false;
        if (isAxeAttacking()) return true;
        this.axeTargetId = target.getUUID();
        this.entityData.set(AXE_TICKS, AXE_DURATION);
        this.triggerAnim(UmrBlockbenchMob.ACTION, "attack");
        return true;
    }

    private void tickAxeContact() {
        int remaining = this.entityData.get(AXE_TICKS);
        if (remaining <= 0) return;
        Entity target = this.axeTargetId != null && this.level() instanceof ServerLevel server
                ? server.getEntity(this.axeTargetId) : null;
        if (!this.isAlive() || this.isNoAi() || target == null || !target.isAlive() || this.getTarget() != target) {
            this.entityData.set(AXE_TICKS, 0);
            this.axeTargetId = null;
            return;
        }
        if (remaining == AXE_SWING_SOUND_REMAINING) playSwingSound();
        if (remaining == AXE_CONTACT_REMAINING && canAxeContact(target)) applyAxeHit(target);
        this.entityData.set(AXE_TICKS, remaining - 1);
        if (remaining == 1) this.axeTargetId = null;
    }

    private boolean canAxeContact(Entity target) {
        return target instanceof LivingEntity && target.isAlive()
                && this.getBoundingBox().inflate(0.45D).intersects(target.getBoundingBox())
                && this.hasLineOfSight(target);
    }

    private boolean applyAxeHit(Entity target) {
        boolean hurt = super.doHurtTarget(target);
        if (!hurt || !(target instanceof LivingEntity living)) {
            return hurt;
        }
        playChopSound(target);

        living.addEffect(new MobEffectInstance(MobEffects.HUNGER, 180, 1), this);
        living.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 70, 0), this);
        if (this.getHealth() < this.getMaxHealth()) {
            this.heal(1.0F);
        }
        if (this.level() instanceof ServerLevel serverLevel) {
            serverLevel.sendParticles(
                    net.mysith.registry.ModParticles.ROOT_SPLINTER.get(),
                    living.getX(), living.getY(0.65D), living.getZ(),
                    10, 0.3D, 0.3D, 0.3D, 0.01D);
        }
        return true;
    }

    private void playSwingSound() {
        this.level().playSound(null, this.blockPosition(), ModSounds.ROOTED_HUSK_SWING.get(), SoundSource.HOSTILE, 0.8F, 0.95F);
    }

    private void playChopSound(Entity target) {
        this.level().playSound(null, target.blockPosition(), ModSounds.ROOTED_HUSK_CHOP.get(), SoundSource.HOSTILE, 0.8F, 0.85F);
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return ModSounds.ROOTED_HUSK_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return ModSounds.ROOTED_HUSK_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return ModSounds.ROOTED_HUSK_DEATH.get();
    }

    @Override
    protected void dropCustomDeathLoot(DamageSource damageSource, int looting, boolean recentlyHit) {
        super.dropCustomDeathLoot(damageSource, looting, recentlyHit);
        int safeLooting = Math.max(0, looting);
        if (!recentlyHit) return;
        this.spawnAtLocation(new net.minecraft.world.item.ItemStack(
                com.Momik.usless_mobs.registry.ModItems.LIVING_TISSUE.get(), 1 + this.random.nextInt(2 + safeLooting)));
        if (this.random.nextFloat() < Math.min(0.40F, 0.12F + safeLooting * 0.04F)) {
            this.spawnAtLocation(new net.minecraft.world.item.ItemStack(
                    com.Momik.usless_mobs.registry.ModItems.NATURE_CRYSTAL.get()));
        }
    }

    @Override
    public String umrAssetId() {
        return "rooted_husk";
    }

    @Override
    public boolean umrAutoAttackAnimation() {
        return false; // attack is triggered at swing start below
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return this.geoCache;
    }
}
