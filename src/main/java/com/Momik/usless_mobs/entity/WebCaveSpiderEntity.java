package com.Momik.usless_mobs.entity;

import com.Momik.usless_mobs.registry.ModSounds;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.AreaEffectCloud;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.monster.CaveSpider;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import software.bernie.geckolib.animatable.GeoEntity;
import software.bernie.geckolib.core.animatable.instance.AnimatableInstanceCache;
import software.bernie.geckolib.core.animation.AnimatableManager;
import software.bernie.geckolib.core.animation.AnimationController;
import software.bernie.geckolib.core.animation.RawAnimation;
import software.bernie.geckolib.core.object.PlayState;
import software.bernie.geckolib.util.GeckoLibUtil;

public class WebCaveSpiderEntity extends CaveSpider implements GeoEntity {
    private static final RawAnimation IDLE_ANIM = RawAnimation.begin().thenLoop("animation.web_cave_spider.idle");
    private static final RawAnimation WALK_ANIM = RawAnimation.begin().thenLoop("animation.web_cave_spider.walk");
    private static final RawAnimation ATTACK_ANIM = RawAnimation.begin().thenPlay("animation.web_cave_spider.attack");
    private static final RawAnimation WEB_CAST_ANIM = RawAnimation.begin().thenPlay("animation.web_cave_spider.web_cast");
    private static final RawAnimation HURT_ANIM = RawAnimation.begin().thenPlay("animation.web_cave_spider.hurt");
    private static final RawAnimation DEATH_ANIM = RawAnimation.begin().thenPlayAndHold("animation.web_cave_spider.death");
    private static final int WEB_CAST_ANIMATION_TICKS = 12;
    private static final EntityDataAccessor<Integer> WEB_CAST_SEQUENCE =
            SynchedEntityData.defineId(WebCaveSpiderEntity.class, EntityDataSerializers.INT);
    private int webShotCooldown = 50;
    private int webTrapCooldown = 95;
    private int webCastAnimationTicks;
    private int observedWebCastSequence;
    private final AnimatableInstanceCache geoCache = GeckoLibUtil.createInstanceCache(this);
    /** Blocks per second the walk's planted claws cover at playback rate 1.0 (web_cave_spider_anim.walk). */
    private static final double WALK_GROUND_SPEED = 72.0D * 0.7D / 16.0D;

    public WebCaveSpiderEntity(EntityType<? extends CaveSpider> entityType, Level level) {
        super(entityType, level);
        this.xpReward = 9;
    }

    public static AttributeSupplier.Builder createAttributes() {
        return CaveSpider.createAttributes()
                .add(Attributes.MAX_HEALTH, 22.0D)
                .add(Attributes.ATTACK_DAMAGE, 4.0D)
                .add(Attributes.MOVEMENT_SPEED, 0.34D);
    }

    @Override
    protected void defineSynchedData() {
        super.defineSynchedData();
        this.entityData.define(WEB_CAST_SEQUENCE, 0);
    }

    @Override
    public void aiStep() {
        super.aiStep();
        if (this.level().isClientSide) {
            syncClientWebCast();
        }
        if (this.webCastAnimationTicks > 0) {
            this.webCastAnimationTicks--;
        }
        if (this.level().isClientSide) {
            return;
        }
        if (this.horizontalCollision && this.getTarget() != null && this.tickCount % 20 == 0) {
            this.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SPEED, 35, 1));
        }
        if (this.webShotCooldown > 0) {
            this.webShotCooldown--;
        }
        if (this.webTrapCooldown > 0) {
            this.webTrapCooldown--;
        }

        LivingEntity target = this.getTarget();
        if (target == null || !target.isAlive() || this.distanceToSqr(target) > 12.0D * 12.0D || !this.hasLineOfSight(target)) {
            return;
        }

        if (this.webTrapCooldown <= 0 && this.distanceToSqr(target) >= 3.0D * 3.0D) {
            createWebTrap(target);
            this.webTrapCooldown = this.level().getDifficulty() == net.minecraft.world.Difficulty.HARD ? 145 : 185;
            return;
        }

        if (this.webShotCooldown > 0) {
            return;
        }

        target.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 120, 3));
        target.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 90, 0));
        target.addEffect(new MobEffectInstance(MobEffects.DIG_SLOWDOWN, 100, 1));
        if (target instanceof Player player) {
            player.setSprinting(false);
        }
        triggerWebCastAnimation();
        if (this.level() instanceof ServerLevel serverLevel) {
            serverLevel.sendParticles(net.mysith.registry.ModParticles.SILK_STRAND.get(),
                    target.getX(), target.getY(0.6D), target.getZ(),
                    18, 0.35D, 0.35D, 0.35D, 0.03D);
            serverLevel.playSound(null, target.blockPosition(), ModSounds.WEB_CAVE_SPIDER_CAST.get(), SoundSource.HOSTILE, 1.0F, 0.8F);
        }
        this.webShotCooldown = this.level().getDifficulty() == net.minecraft.world.Difficulty.HARD ? 90 : 120;
    }

    private void createWebTrap(LivingEntity target) {
        triggerWebCastAnimation();
        AreaEffectCloud cloud = new AreaEffectCloud(this.level(), target.getX(), target.getY(), target.getZ());
        cloud.setOwner(this);
        cloud.setRadius(2.45F);
        cloud.setRadiusPerTick(-0.012F);
        cloud.setWaitTime(14);
        cloud.setDuration(125);
        cloud.setParticle(net.mysith.registry.ModParticles.SILK_STRAND.get());
        cloud.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 130, 3));
        cloud.addEffect(new MobEffectInstance(MobEffects.DIG_SLOWDOWN, 115, 1));
        cloud.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 100, 0));
        this.level().addFreshEntity(cloud);

        if (this.level() instanceof ServerLevel serverLevel) {
            serverLevel.sendParticles(net.mysith.registry.ModParticles.SILK_STRAND.get(),
                    target.getX(), target.getY(0.15D), target.getZ(),
                    30, 1.05D, 0.08D, 1.05D, 0.02D);
            serverLevel.playSound(null, target.blockPosition(), ModSounds.WEB_CAVE_SPIDER_CAST.get(), SoundSource.HOSTILE, 1.0F, 0.9F);
        }
    }

    private void triggerWebCastAnimation() {
        this.webCastAnimationTicks = WEB_CAST_ANIMATION_TICKS;
        this.entityData.set(WEB_CAST_SEQUENCE, this.entityData.get(WEB_CAST_SEQUENCE) + 1);
        this.triggerAnim("action", "web_cast");
    }

    @Override
    public boolean doHurtTarget(Entity target) {
        boolean hurt = super.doHurtTarget(target);
        if (hurt && !this.level().isClientSide) {
            this.triggerAnim("action", "attack");
        }
        return hurt;
    }

    @Override
    public boolean hurt(DamageSource source, float amount) {
        boolean hurt = super.hurt(source, amount);
        if (hurt && !this.level().isClientSide && !this.isDeadOrDying()) {
            this.triggerAnim("action", "hurt");
        }
        return hurt;
    }

    @Override
    public void die(DamageSource source) {
        boolean wasDead = this.dead;
        super.die(source);
        if (!this.level().isClientSide && !wasDead && this.dead) {
            this.triggerAnim("action", "death");
        }
    }

    private void syncClientWebCast() {
        int sequence = this.entityData.get(WEB_CAST_SEQUENCE);
        if (sequence != this.observedWebCastSequence) {
            this.observedWebCastSequence = sequence;
            this.webCastAnimationTicks = WEB_CAST_ANIMATION_TICKS;
        }
    }

    public float getWebCastProgress(float partialTicks) {
        if (this.webCastAnimationTicks <= 0) {
            return 0.0F;
        }
        return net.minecraft.util.Mth.clamp(
                1.0F - (this.webCastAnimationTicks - partialTicks) / WEB_CAST_ANIMATION_TICKS,
                0.0F, 1.0F);
    }

    @Override
    public SoundEvent getAmbientSound() {
        return ModSounds.WEB_CAVE_SPIDER_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return ModSounds.WEB_CAVE_SPIDER_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return ModSounds.WEB_CAVE_SPIDER_DEATH.get();
    }

    @Override
    protected void dropCustomDeathLoot(DamageSource damageSource, int looting, boolean recentlyHit) {
        super.dropCustomDeathLoot(damageSource, looting, recentlyHit);
        int safeLooting = Math.max(0, looting);
        this.spawnAtLocation(new ItemStack(com.Momik.usless_mobs.registry.ModItems.LIVING_TISSUE.get(), 1 + this.random.nextInt(1 + Math.max(1, safeLooting + 1))));
        if (recentlyHit && this.random.nextFloat() < Math.min(0.75F, 0.35F + safeLooting * 0.08F)) {
            this.spawnAtLocation(new ItemStack(com.Momik.usless_mobs.registry.ModItems.WEB_GLAND.get()));
        }
    }

    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {
        controllers.add(new AnimationController<>(this, "movement", 3, state -> {
            if (this.isDeadOrDying()) return PlayState.STOP;
            // Planted claws: the walk sweeps them back at 9 px / 0.125 s = 72 model px/s, at render
            // scale 0.7 3.15 blocks/s at rate 1.0. Play it at the measured ground speed (wander
            // 0.34 * 0.8 -> 3.19 b/s = x1.01, chase 0.34 -> 4.99 b/s = x1.58).
            state.getController().setAnimationSpeed(state.isMoving()
                    ? com.Momik.usless_mobs.entity.UmrGait.rate(this, state.getPartialTick(), WALK_GROUND_SPEED, 0.6D, 2.2D) : 1.0D);
            return state.setAndContinue(state.isMoving() ? WALK_ANIM : IDLE_ANIM);
        }));
        controllers.add(new AnimationController<>(this, "action", 2, state -> this.isDeadOrDying()
                ? state.setAndContinue(DEATH_ANIM)
                : PlayState.STOP)
                .triggerableAnim("attack", ATTACK_ANIM)
                .triggerableAnim("web_cast", WEB_CAST_ANIM)
                .triggerableAnim("hurt", HURT_ANIM)
                .triggerableAnim("death", DEATH_ANIM));
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return this.geoCache;
    }
}