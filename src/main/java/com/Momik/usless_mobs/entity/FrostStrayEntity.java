package com.Momik.usless_mobs.entity;

import software.bernie.geckolib.core.animatable.instance.AnimatableInstanceCache;
import software.bernie.geckolib.util.GeckoLibUtil;
import com.Momik.usless_mobs.registry.ModSounds;
import java.util.UUID;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.monster.Stray;
import net.minecraft.world.entity.projectile.AbstractArrow;
import net.minecraft.world.entity.projectile.Arrow;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

public class FrostStrayEntity extends Stray implements UmrBlockbenchMob {
    private final AnimatableInstanceCache geoCache = GeckoLibUtil.createInstanceCache(this);
    private static final int ICE_VOLLEY_WARMUP_TICKS = 18;
    private static final EntityDataAccessor<Boolean> ICE_VOLLEY_CHARGING =
            SynchedEntityData.defineId(FrostStrayEntity.class, EntityDataSerializers.BOOLEAN);
    /** Kristallbrecher-Stray: the Living-Raid attacker, drawn with the ice-plated "_raid" texture. */
    private static final EntityDataAccessor<Boolean> CRYSTAL_BREAKER =
            SynchedEntityData.defineId(FrostStrayEntity.class, EntityDataSerializers.BOOLEAN);
    private int iceVolleyCooldown = 110;
    private int iceVolleyWarmup = 0;
    private UUID iceVolleyTargetId = null;

    public FrostStrayEntity(EntityType<? extends Stray> entityType, Level level) {
        super(entityType, level);
        this.xpReward = 12;
    }

    @Override
    protected void defineSynchedData() {
        super.defineSynchedData();
        this.entityData.define(ICE_VOLLEY_CHARGING, false);
        this.entityData.define(CRYSTAL_BREAKER, false);
    }

    public boolean isCrystalBreaker() {
        return this.entityData.get(CRYSTAL_BREAKER);
    }

    public void setCrystalBreaker(boolean crystalBreaker) {
        this.entityData.set(CRYSTAL_BREAKER, crystalBreaker);
    }

    @Override
    public String umrTextureVariant() {
        return isCrystalBreaker() ? "_raid" : "";
    }

    @Override
    public void addAdditionalSaveData(net.minecraft.nbt.CompoundTag tag) {
        super.addAdditionalSaveData(tag);
        tag.putBoolean("CrystalBreaker", isCrystalBreaker());
    }

    @Override
    public void readAdditionalSaveData(net.minecraft.nbt.CompoundTag tag) {
        super.readAdditionalSaveData(tag);
        setCrystalBreaker(tag.getBoolean("CrystalBreaker"));
    }

    public boolean isIceVolleyCharging() {
        return this.entityData.get(ICE_VOLLEY_CHARGING);
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Monster.createMonsterAttributes()
                .add(Attributes.MAX_HEALTH, 34.0D)
                .add(Attributes.MOVEMENT_SPEED, 0.25D)
                .add(Attributes.ATTACK_DAMAGE, 4.0D)
                .add(Attributes.FOLLOW_RANGE, 36.0D);
    }

    @Override
    protected AbstractArrow getArrow(ItemStack arrowStack, float velocity) {
        AbstractArrow arrow = super.getArrow(arrowStack, velocity);
        arrow.setBaseDamage(arrow.getBaseDamage() + 1.5D);
        if (arrow instanceof Arrow tippedArrow) {
            tippedArrow.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 220, 2));
            tippedArrow.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 120, 0));
        }
        return arrow;
    }

    @Override
    public void aiStep() {
        super.aiStep();
        if (!(this.level() instanceof ServerLevel serverLevel)) {
            return;
        }

        if (this.tickCount % 12 == 0) {
            serverLevel.sendParticles(net.mysith.registry.ModParticles.FROST_SHARD.get(),
                    this.getX(), this.getY(0.75D), this.getZ(),
                    4, 0.25D, 0.45D, 0.25D, 0.01D);
        }
        if (this.iceVolleyCooldown > 0) {
            this.iceVolleyCooldown--;
        }
        if (this.iceVolleyWarmup > 0) {
            tickIceVolley(serverLevel);
            return;
        }

        LivingEntity target = this.getTarget();
        if (target != null && target.isAlive() && this.iceVolleyCooldown <= 0
                && this.distanceToSqr(target) >= 6.0D * 6.0D && this.distanceToSqr(target) <= 25.0D * 25.0D
                && this.hasLineOfSight(target)) {
            startIceVolley(target, serverLevel);
        }
    }

    private void startIceVolley(LivingEntity target, ServerLevel serverLevel) {
        this.iceVolleyTargetId = target.getUUID();
        this.iceVolleyWarmup = ICE_VOLLEY_WARMUP_TICKS;
        this.entityData.set(ICE_VOLLEY_CHARGING, true);
        this.triggerAnim(UmrBlockbenchMob.ACTION, "volley");
        this.iceVolleyCooldown = this.level().getDifficulty() == net.minecraft.world.Difficulty.HARD ? 150 : 195;
        // the volley sound swells for ~1.1 s into its burst: at pitch 1.2 the burst lands on the release (18 ticks)
        serverLevel.playSound(null, this.blockPosition(), ModSounds.FROST_STRAY_VOLLEY.get(), SoundSource.HOSTILE, 0.9F, 1.2F);
    }

    private void tickIceVolley(ServerLevel serverLevel) {
        if (this.iceVolleyTargetId == null) {
            this.iceVolleyWarmup = 0;
            this.entityData.set(ICE_VOLLEY_CHARGING, false);
            return;
        }

        net.minecraft.world.entity.Entity entity = serverLevel.getEntity(this.iceVolleyTargetId);
        if (!(entity instanceof LivingEntity target) || !target.isAlive() || this.distanceToSqr(target) > 28.0D * 28.0D) {
            this.iceVolleyWarmup = 0;
            this.iceVolleyTargetId = null;
            this.entityData.set(ICE_VOLLEY_CHARGING, false);
            return;
        }

        if (this.iceVolleyWarmup % 3 == 0) {
            serverLevel.sendParticles(net.mysith.registry.ModParticles.FROST_SHARD.get(),
                    target.getX(), target.getY(0.9D), target.getZ(),
                    9, 0.45D, 0.6D, 0.45D, 0.02D);
            serverLevel.sendParticles(net.mysith.registry.ModParticles.FROST_MIST.get(),
                    this.getX(), this.getEyeY(), this.getZ(),
                    5, 0.18D, 0.18D, 0.18D, 0.02D);
        }

        this.iceVolleyWarmup--;
        if (this.iceVolleyWarmup <= 0) {
            shootIceVolley(target, serverLevel);
            this.iceVolleyTargetId = null;
            this.entityData.set(ICE_VOLLEY_CHARGING, false);
        }
    }

    private void shootIceVolley(LivingEntity target, ServerLevel serverLevel) {
        Vec3 origin = new Vec3(this.getX(), this.getEyeY() - 0.1D, this.getZ());
        Vec3 aim = target.getEyePosition().subtract(origin).normalize();
        Vec3 side = aim.cross(new Vec3(0.0D, 1.0D, 0.0D));
        if (side.lengthSqr() < 0.01D) {
            side = new Vec3(1.0D, 0.0D, 0.0D);
        } else {
            side = side.normalize();
        }

        int arrows = this.level().getDifficulty() == net.minecraft.world.Difficulty.HARD ? 5 : 3;
        double center = (arrows - 1) / 2.0D;
        for (int i = 0; i < arrows; i++) {
            double offset = (i - center) * 0.13D;
            Arrow arrow = new Arrow(this.level(), this);
            arrow.setPos(origin.x, origin.y, origin.z);
            arrow.setBaseDamage(arrow.getBaseDamage() + 1.0D);
            arrow.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 180, 2));
            arrow.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 100, 0));
            Vec3 direction = aim.add(side.scale(offset)).normalize();
            arrow.shoot(direction.x, direction.y + 0.03D, direction.z, 1.75F, 0.75F);
            this.level().addFreshEntity(arrow);
        }

        serverLevel.sendParticles(net.mysith.registry.ModParticles.FROST_SHARD.get(),
                this.getX(), this.getEyeY(), this.getZ(),
                18, 0.35D, 0.25D, 0.35D, 0.04D);
        // the arrows leave the string: a heavy, deep bowstring snap (the swell already peaks here)
        serverLevel.playSound(null, this.blockPosition(), ModSounds.FROST_STRAY_SHOOT.get(), SoundSource.HOSTILE, 1.0F, 0.75F);
    }

    @Override
    public boolean doHurtTarget(net.minecraft.world.entity.Entity target) {
        boolean hurt = super.doHurtTarget(target);
        if (hurt && target instanceof net.minecraft.world.entity.LivingEntity living) {
            living.setTicksFrozen(Math.max(living.getTicksFrozen(), 180));
            living.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 100, 2));
            this.playSound(ModSounds.FROST_STRAY_HURT.get(), 0.5F, 1.4F); // ice crackles on the frozen target
        }
        return hurt;
    }

    @Override
    public SoundEvent getAmbientSound() {
        return ModSounds.FROST_STRAY_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return ModSounds.FROST_STRAY_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return ModSounds.FROST_STRAY_DEATH.get();
    }

    @Override
    protected void dropCustomDeathLoot(DamageSource damageSource, int looting, boolean recentlyHit) {
        super.dropCustomDeathLoot(damageSource, looting, recentlyHit);
        int safeLooting = Math.max(0, looting);
        if (recentlyHit) {
            // guaranteed on a player kill; Looting adds a chance for a second core (vanilla strays: 18 %, LivingDropsHandler)
            int cores = 1 + (this.random.nextFloat() < Math.min(0.60F, safeLooting * 0.15F) ? 1 : 0);
            this.spawnAtLocation(new ItemStack(com.Momik.usless_mobs.registry.ModItems.FROST_CORE.get(), cores));
        }
        if (this.random.nextFloat() < Math.min(0.85F, 0.45F + safeLooting * 0.10F)) {
            this.spawnAtLocation(new ItemStack(com.Momik.usless_mobs.registry.ModItems.ICE_ARROW.get(), 2 + this.random.nextInt(3)));
        }
    }

    @Override
    public void performRangedAttack(net.minecraft.world.entity.LivingEntity target, float velocity) {
        super.performRangedAttack(target, velocity);
        // icy bowstring, on the release key (1.0 s) of the attack clip started with the draw
        this.playSound(ModSounds.FROST_STRAY_SHOOT.get(), 0.9F, 0.9F + this.random.nextFloat() * 0.2F);
    }

    /**
     * RangedBowAttackGoal starts drawing here and shoots 20 ticks later: the attack clip starts with the
     * draw so its release key (1.0 s) meets the arrow and the bowstring sound.
     */
    @Override
    public void startUsingItem(net.minecraft.world.InteractionHand hand) {
        super.startUsingItem(hand);
        if (!this.level().isClientSide && this.iceVolleyWarmup <= 0
                && this.getItemInHand(hand).getItem() instanceof net.minecraft.world.item.BowItem) {
            this.triggerAnim(UmrBlockbenchMob.ACTION, "attack");
        }
    }

    @Override
    public String umrAssetId() {
        return "frost_stray";
    }

    @Override
    public String[] umrAbilityClips() {
        return new String[] {"volley"};
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return this.geoCache;
    }
}
