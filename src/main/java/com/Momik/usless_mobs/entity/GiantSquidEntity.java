package com.Momik.usless_mobs.entity;

import software.bernie.geckolib.core.animatable.instance.AnimatableInstanceCache;
import software.bernie.geckolib.util.GeckoLibUtil;
import com.Momik.usless_mobs.worldgen.WhaleRuinEncounterData;
import java.util.Comparator;
import javax.annotation.Nullable;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.world.DifficultyInstance;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.SpawnGroupData;
import net.minecraft.world.level.ServerLevelAccessor;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerBossEvent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.BossEvent;
import net.minecraft.world.Difficulty;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.animal.Squid;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

public class GiantSquidEntity extends Squid implements UmrBlockbenchMob {
    private final AnimatableInstanceCache geoCache = GeckoLibUtil.createInstanceCache(this);
    /** "Leuchtender Riesenkalmar": a bioluminescent variant (texture "_glow" with glowing photophores). */
    private static final EntityDataAccessor<Boolean> GLOWING_VARIANT =
            SynchedEntityData.defineId(GiantSquidEntity.class, EntityDataSerializers.BOOLEAN);
    private static final float GLOWING_VARIANT_CHANCE = 0.25F;
    private static final String GLOWING_KEY = "GlowingVariant";
    private static final String RUIN_ENCOUNTER_KEY = "RuinEncounterKey";
    private static final String RUIN_ORIGIN_KEY = "RuinOrigin";
    protected final ServerBossEvent bossEvent = new ServerBossEvent(
            Component.translatable("entity.usless_mobs.giant_squid"),
            BossEvent.BossBarColor.PURPLE,
            BossEvent.BossBarOverlay.NOTCHED_10);

    private String ruinEncounterKey = "";
    private BlockPos ruinOrigin = BlockPos.ZERO;
    private static final double TENTACLE_REACH = 10.0D;
    private int attackCooldown = 50;
    private int telegraphTicks;
    private Attack pendingAttack = Attack.NONE;
    private int attackSequence;
    private int dashTicks;
    private Vec3 dashVelocity = Vec3.ZERO;
    private boolean dashHit;

    public GiantSquidEntity(EntityType<? extends Squid> type, Level level) {
        super(type, level);
        this.xpReward = 120;
        if (persistentByDefault()) {
            this.setPersistenceRequired();
        }
    }

    /** Persistent from the start (ruin boss, spawn egg); natural variants decide in finalizeSpawn. */
    protected boolean persistentByDefault() {
        return true;
    }

    // attack sounds: the glow squid overrides them with its own (pitched) event family
    protected net.minecraft.sounds.SoundEvent grabSound() {
        return com.Momik.usless_mobs.registry.ModSounds.GIANT_SQUID_GRAB.get();
    }

    protected net.minecraft.sounds.SoundEvent telegraphSound() {
        return com.Momik.usless_mobs.registry.ModSounds.GIANT_SQUID_TELEGRAPH.get();
    }

    protected net.minecraft.sounds.SoundEvent currentSound() {
        return com.Momik.usless_mobs.registry.ModSounds.GIANT_SQUID_CURRENT.get();
    }

    protected net.minecraft.sounds.SoundEvent dashSound() {
        return com.Momik.usless_mobs.registry.ModSounds.GIANT_SQUID_DASH.get();
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Mob.createMobAttributes()
                .add(Attributes.MAX_HEALTH, 360.0D)
                .add(Attributes.ARMOR, 10.0D)
                .add(Attributes.ATTACK_DAMAGE, 13.0D)
                .add(Attributes.MOVEMENT_SPEED, 0.28D)
                .add(Attributes.FOLLOW_RANGE, 48.0D)
                .add(Attributes.KNOCKBACK_RESISTANCE, 0.75D);
    }

    @Override
    protected void customServerAiStep() {
        super.customServerAiStep();
        if (!(level() instanceof ServerLevel serverLevel)) {
            return;
        }
        bossEvent.setProgress(getHealth() / getMaxHealth());
        ServerPlayer target = nearestTarget(serverLevel);
        setAggressive(target != null); // synced: the client turns the arm crown to the prey (SquidHeading)
        if (target == null) {
            return;
        }
        tickDash(target);
        if (dashTicks <= 0) {
            moveTowardTarget(target);
        }
        if (telegraphTicks > 0) {
            telegraphTicks--;
            if (telegraphTicks == 4 && pendingAttack == Attack.GRAB) {
                // the tentacles shoot out at 1.1-1.3 s of the "grab" clip: the lash sounds with them
                serverLevel.playSound(null, blockPosition(), grabSound(),
                        SoundSource.HOSTILE, 1.7F, 0.7F);
            }
            if (telegraphTicks == 0) {
                executePendingAttack(serverLevel, target);
            }
            return;
        }
        if (attackCooldown > 0) {
            attackCooldown--;
            return;
        }
        beginNextAttack(serverLevel, target);
    }

    @Nullable
    private ServerPlayer nearestTarget(ServerLevel level) {
        return level.getEntitiesOfClass(ServerPlayer.class, getBoundingBox().inflate(48.0D),
                        player -> player.isAlive() && !player.isSpectator() && !player.isCreative())
                .stream().min(Comparator.comparingDouble(this::distanceToSqr)).orElse(null);
    }

    private void moveTowardTarget(LivingEntity target) {
        double desiredDistance = phase() == Phase.STALKING ? 15.0D : 8.0D;
        Vec3 delta = target.position().subtract(position());
        if (delta.lengthSqr() > desiredDistance * desiredDistance) {
            double speed = phase() == Phase.DESPERATION ? 0.075D : 0.045D;
            setDeltaMovement(getDeltaMovement().scale(0.88D).add(delta.normalize().scale(speed)));
            hurtMarked = true;
        }
    }

    private void beginNextAttack(ServerLevel level, ServerPlayer target) {
        Phase phase = phase();
        int selector = attackSequence++ % (phase.ordinal() + 2);
        if (selector == 0) {
            pendingAttack = Attack.INK;
            telegraphInk(level);
        } else if (selector == 1) {
            pendingAttack = Attack.GRAB;
            telegraphGrab(level, target);
        } else if (selector == 2) {
            pendingAttack = Attack.CURRENT;
            telegraphCurrent(level);
        } else {
            pendingAttack = Attack.DASH;
            telegraphDash(level, target);
        }
        telegraphTicks = phase == Phase.DESPERATION ? 16 : 26;
        if (pendingAttack != Attack.CURRENT) {
            // ink, grab and dash sound only at their action moment: a low wet gurgle warns at telegraph start
            // (the current pull has its own long swell from the first telegraph tick)
            level.playSound(null, blockPosition(), telegraphSound(),
                    SoundSource.HOSTILE, 1.8F, 1.0F);
        }
    }

    private void executePendingAttack(ServerLevel level, ServerPlayer target) {
        switch (pendingAttack) {
            case INK -> releaseInk(level);
            case GRAB -> tentacleGrab(level, target);
            case CURRENT -> applyCurrentPull(level);
            case DASH -> dashAt(target);
            default -> {
            }
        }
        pendingAttack = Attack.NONE;
        attackCooldown = attackCooldownForDifficulty();
    }

    private int attackCooldownForDifficulty() {
        Difficulty difficulty = level().getDifficulty();
        if (difficulty == Difficulty.HARD) {
            return phase() == Phase.DESPERATION ? 24 : 38;
        }
        if (difficulty == Difficulty.EASY) {
            return phase() == Phase.DESPERATION ? 48 : 70;
        }
        return phase() == Phase.DESPERATION ? 34 : 52;
    }

    protected void telegraphInk(ServerLevel level) {
        this.triggerAnim(UmrBlockbenchMob.ACTION, "ink");
        level.sendParticles(ParticleTypes.BUBBLE, getX(), getY(0.55D), getZ(),
                70, 2.4D, 1.2D, 2.4D, 0.04D);
        // the ink sound is a jet burst: it plays in releaseInk, on the mantle contraction at 1.3 s of the clip
    }

    private void telegraphGrab(ServerLevel level, LivingEntity target) {
        this.triggerAnim(UmrBlockbenchMob.ACTION, "grab");
        level.sendParticles(ParticleTypes.BUBBLE, target.getX(), target.getY(0.5D), target.getZ(),
                32, 1.2D, 1.2D, 1.2D, 0.02D);
        // the grab sound plays 4 ticks before the pull, when the tentacles shoot (customServerAiStep)
    }

    private void telegraphCurrent(ServerLevel level) {
        level.sendParticles(ParticleTypes.BUBBLE_COLUMN_UP, getX(), getY(), getZ(),
                90, 5.0D, 2.0D, 5.0D, 0.05D);
        level.playSound(null, blockPosition(), currentSound(),
                SoundSource.HOSTILE, 2.0F, 0.55F);
    }

    private void telegraphDash(ServerLevel level, LivingEntity target) {
        this.triggerAnim(UmrBlockbenchMob.ACTION, "attack"); // arms flare, tentacles shoot: a real squid's strike
        Vec3 line = target.position().subtract(position()).normalize();
        for (int i = 1; i <= 8; i++) {
            Vec3 p = position().add(line.scale(i * 1.5D));
            level.sendParticles(ParticleTypes.BUBBLE, p.x, p.y + 1.0D, p.z,
                    4, 0.25D, 0.25D, 0.25D, 0.01D);
        }
        // the dash whoosh plays in dashAt, with the jet at 1.3 s of the "attack" clip
    }

    protected void releaseInk(ServerLevel level) {
        level.playSound(null, blockPosition(), com.Momik.usless_mobs.registry.ModSounds.GIANT_SQUID_INK.get(),
                SoundSource.HOSTILE, 2.0F, 0.6F);
        AABB area = getBoundingBox().inflate(9.0D, 5.0D, 9.0D);
        for (ServerPlayer player : level.getEntitiesOfClass(ServerPlayer.class, area,
                player -> !player.isCreative() && !player.isSpectator())) {
            player.addEffect(new MobEffectInstance(MobEffects.DARKNESS, 100, 0));
            player.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 60, 0));
        }
        level.sendParticles(ParticleTypes.SQUID_INK, getX(), getY(0.5D), getZ(),
                180, 4.5D, 2.2D, 4.5D, 0.06D);
    }

    private void tentacleGrab(ServerLevel level, LivingEntity target) {
        // The tentacles reach about ten blocks and cannot pass through walls.
        if (distanceToSqr(target) > TENTACLE_REACH * TENTACLE_REACH || !hasLineOfSight(target)) {
            return;
        }
        Vec3 pull = position().subtract(target.position()).normalize().scale(0.9D);
        target.setDeltaMovement(target.getDeltaMovement().add(pull));
        target.hurtMarked = true;
        target.hurt(damageSources().mobAttack(this), scaledDamage(9.0F));
        target.addEffect(new MobEffectInstance(MobEffects.DIG_SLOWDOWN, 35, 1));
    }

    private void applyCurrentPull(ServerLevel level) {
        AABB area = getBoundingBox().inflate(18.0D, 8.0D, 18.0D);
        for (ServerPlayer player : level.getEntitiesOfClass(ServerPlayer.class, area,
                player -> !player.isCreative() && !player.isSpectator())) {
            Vec3 pull = position().subtract(player.position());
            if (pull.lengthSqr() > 0.1D) {
                player.setDeltaMovement(player.getDeltaMovement().add(pull.normalize().scale(0.48D)));
                player.hurtMarked = true;
            }
        }
    }

    private void dashAt(LivingEntity target) {
        Vec3 direction = target.position().subtract(position()).normalize();
        dashVelocity = direction.scale(0.9D);
        setDeltaMovement(dashVelocity);
        hurtMarked = true;
        dashTicks = 12; // the ram only hurts if the body actually reaches the player
        dashHit = false;
        // pitch 0.55: about 1.8 s, the 12 tick ram plus the glide of the "attack" clip
        level().playSound(null, blockPosition(), dashSound(),
                SoundSource.HOSTILE, 2.2F, 0.55F);
    }

    private void tickDash(LivingEntity target) {
        if (dashTicks <= 0) {
            return;
        }
        dashTicks--;
        // contact and a clear line: the ram cannot hit through glass or walls (measured in QA)
        if (!dashHit && getBoundingBox().inflate(0.3D).intersects(target.getBoundingBox()) && hasLineOfSight(target)) {
            dashHit = true;
            target.hurt(damageSources().mobAttack(this), scaledDamage(12.0F));
        }
    }

    private float scaledDamage(float base) {
        if (level().getDifficulty() == Difficulty.HARD) {
            return base * 1.25F;
        }
        if (level().getDifficulty() == Difficulty.EASY) {
            return base * 0.72F;
        }
        return base;
    }

    private Phase phase() {
        float health = getHealth() / getMaxHealth();
        if (health > 0.75F) {
            return Phase.STALKING;
        }
        if (health > 0.45F) {
            return Phase.HUNT;
        }
        if (health > 0.20F) {
            return Phase.RUIN_COLLAPSE;
        }
        return Phase.DESPERATION;
    }

    @Override
    public void startSeenByPlayer(ServerPlayer player) {
        super.startSeenByPlayer(player);
        bossEvent.addPlayer(player);
    }

    @Override
    public void stopSeenByPlayer(ServerPlayer player) {
        super.stopSeenByPlayer(player);
        bossEvent.removePlayer(player);
    }

    @Override
    public boolean removeWhenFarAway(double distanceToClosestPlayer) {
        return false;
    }

    @Override
    public void die(DamageSource source) {
        super.die(source);
        if (!ruinEncounterKey.isEmpty() && level() instanceof ServerLevel serverLevel) {
            WhaleRuinEncounterData.get(serverLevel.getServer()).markDefeated(ruinEncounterKey);
        }
    }

    public void setRuinEncounterKey(String key) {
        this.ruinEncounterKey = key == null ? "" : key;
    }

    public void setRuinOrigin(BlockPos origin) {
        this.ruinOrigin = origin.immutable();
    }

    @Override
    protected void defineSynchedData() {
        super.defineSynchedData();
        this.entityData.define(GLOWING_VARIANT, false);
    }

    public boolean isGlowingVariant() {
        return this.entityData.get(GLOWING_VARIANT);
    }

    public void setGlowingVariant(boolean glowing) {
        this.entityData.set(GLOWING_VARIANT, glowing);
    }

    @Override
    public SpawnGroupData finalizeSpawn(ServerLevelAccessor level, DifficultyInstance difficulty, MobSpawnType reason,
                                        @Nullable SpawnGroupData data, @Nullable CompoundTag tag) {
        SpawnGroupData result = super.finalizeSpawn(level, difficulty, reason, data, tag);
        if (tag == null || !tag.contains(GLOWING_KEY)) {
            setGlowingVariant(level.getRandom().nextFloat() < GLOWING_VARIANT_CHANCE);
        }
        return result;
    }

    @Override
    public void aiStep() {
        float bodyBefore = this.yBodyRot;
        super.aiStep();
        if (qaVictim == null) {
            SquidHeading.apply(this, bodyBefore, isAggressive());
        }
        if (dashTicks > 0 && !this.level().isClientSide) {
            // vanilla squid swimming resets the velocity every tick; keep the ram going (measured in QA)
            setDeltaMovement(dashVelocity);
            hurtMarked = true;
        }
        if (qaVictim != null && this.level() instanceof ServerLevel) {
            qaTick();
        }
        if (this.level().isClientSide && isGlowingVariant() && this.random.nextFloat() < 0.35F) {
            // drifting bioluminescent sparks around the mantle and arm crown
            this.level().addParticle(ParticleTypes.GLOW, this.getRandomX(1.2D), this.getRandomY(), this.getRandomZ(1.2D),
                    0.0D, 0.02D, 0.0D);
        }
    }

    @Override
    public boolean umrQaAction(String action) {
        if ("glow".equals(action)) {
            setGlowingVariant(true);
            return true;
        }
        if (action.startsWith("qa_") && this.level() instanceof ServerLevel level) {
            qaCombatCase(level, action.substring(3));
            return true;
        }
        return false;
    }

    // ---------------------------------------------------------------- development QA: measured combat cases
    private static final org.slf4j.Logger QA_LOG = com.mojang.logging.LogUtils.getLogger();
    @Nullable
    private LivingEntity qaVictim;
    private String qaCase = "";
    private float qaHealthBefore;
    private int qaTicks;
    private Vec3 qaStart = Vec3.ZERO;
    @Nullable
    private Vec3 qaHome;

    /**
     * Puts a villager in front of the squid and runs one attack against it; the damage is logged
     * as BBQA_SQUID. Cases: grab_open (in reach, clear water), grab_wall (behind the pool's glass),
     * dash_near (close, clear water) and dash_wall (behind glass: the ram cannot reach it).
     */
    private void qaCombatCase(ServerLevel level, String which) {
        if (qaVictim != null) {
            qaVictim.discard();
        }
        if (qaHome == null) {
            qaHome = position();
        }
        moveTo(qaHome.x, qaHome.y, qaHome.z, getYRot(), 0F); // every case starts from the same spot
        setDeltaMovement(Vec3.ZERO);
        dashTicks = 0;
        boolean wall = which.endsWith("wall");
        double distance = wall ? 7.5D : which.startsWith("grab") ? 5.0D : 4.5D;
        Vec3 forward = Vec3.directionFromRotation(0, getYRot());
        Vec3 at = position().add(forward.scale(distance));
        net.minecraft.world.entity.npc.Villager villager = EntityType.VILLAGER.create(level);
        if (villager == null) {
            return;
        }
        villager.moveTo(at.x, Math.floor(at.y), at.z, 0F, 0F);
        villager.setNoAi(true);
        villager.setNoGravity(true);
        level.addFreshEntity(villager);
        qaVictim = villager;
        qaCase = which;
        qaHealthBefore = villager.getHealth();
        qaTicks = 20;
        qaStart = position();
        if (which.startsWith("grab")) {
            tentacleGrab(level, villager);
        } else {
            setYRot((float) Math.toDegrees(Math.atan2(-(at.x - getX()), at.z - getZ())));
            dashAt(villager);
        }
    }

    private void qaTick() {
        tickDash(qaVictim);
        if (--qaTicks > 0) {
            return;
        }
        net.minecraft.world.phys.BlockHitResult sight = level().clip(new net.minecraft.world.level.ClipContext(
                new Vec3(getX(), getEyeY(), getZ()), new Vec3(qaVictim.getX(), qaVictim.getEyeY(), qaVictim.getZ()),
                net.minecraft.world.level.ClipContext.Block.COLLIDER, net.minecraft.world.level.ClipContext.Fluid.NONE, this));
        QA_LOG.info("BBQA_SQUID case={} distance={} lineOfSight={} blockedAt={} moved={} damage={}", qaCase,
                String.format(java.util.Locale.ROOT, "%.1f", distanceTo(qaVictim)), hasLineOfSight(qaVictim),
                sight.getType() == net.minecraft.world.phys.HitResult.Type.MISS ? "-"
                        : sight.getBlockPos().toShortString() + " " + level().getBlockState(sight.getBlockPos()).getBlock(),
                String.format(java.util.Locale.ROOT, "%.1f", position().distanceTo(qaStart)),
                String.format(java.util.Locale.ROOT, "%.1f", qaHealthBefore - qaVictim.getHealth()));
        qaVictim.discard();
        qaVictim = null;
    }

    @Override
    public String umrTextureVariant() {
        return isGlowingVariant() ? "_glow" : "";
    }

    @Override
    public void addAdditionalSaveData(CompoundTag tag) {
        super.addAdditionalSaveData(tag);
        tag.putBoolean(GLOWING_KEY, isGlowingVariant());
        tag.putString(RUIN_ENCOUNTER_KEY, ruinEncounterKey);
        tag.putLong(RUIN_ORIGIN_KEY, ruinOrigin.asLong());
    }

    @Override
    public void readAdditionalSaveData(CompoundTag tag) {
        super.readAdditionalSaveData(tag);
        setGlowingVariant(tag.getBoolean(GLOWING_KEY));
        ruinEncounterKey = tag.getString(RUIN_ENCOUNTER_KEY);
        if (tag.contains(RUIN_ORIGIN_KEY)) {
            ruinOrigin = BlockPos.of(tag.getLong(RUIN_ORIGIN_KEY));
        }
        if (hasCustomName()) {
            bossEvent.setName(getDisplayName());
        }
    }

    @Override
    protected void dropCustomDeathLoot(DamageSource damageSource, int looting, boolean recentlyHit) {
        super.dropCustomDeathLoot(damageSource, looting, recentlyHit);
        int safeLooting = Math.max(0, looting);
        if (!recentlyHit) return;
        dropBossLoot(safeLooting);
    }

    /** The boss drops (player kill only; looting already clamped to 0 or more). */
    protected void dropBossLoot(int safeLooting) {
        this.spawnAtLocation(new ItemStack(com.Momik.usless_mobs.registry.ModItems.GIANT_INK_HEART.get()));
        this.spawnAtLocation(new ItemStack(com.Momik.usless_mobs.registry.ModItems.GIANT_SQUID_TROPHY.get()));
        this.spawnAtLocation(new ItemStack(com.Momik.usless_mobs.registry.ModItems.PRESSURIZED_INK_SAC.get(),
                4 + this.random.nextInt(4 + safeLooting)));
    }

    private enum Phase {
        STALKING,
        HUNT,
        RUIN_COLLAPSE,
        DESPERATION
    }

    private enum Attack {
        NONE,
        INK,
        GRAB,
        CURRENT,
        DASH
    }

    @Override
    public String umrAssetId() {
        return "giant_squid";
    }

    @Override
    public String[] umrAbilityClips() {
        return new String[] {"grab", "ink"};
    }

    @Override
    public boolean umrAutoAttackAnimation() {
        // the grab pull and the ram deal mobAttack damage: an auto "attack" would cut the grab/attack clips
        return false;
    }

    @Override
    public String umrLocomotionClip(boolean moving) {
        // cruising and fleeing: mantle first ("walk"); hunting: arm crown first ("hunt"), see SquidHeading
        return moving ? (isAggressive() ? "hunt" : "walk") : "idle";
    }

    @Override
    public void triggerAnim(@Nullable String controllerName, String animName) {
        // a hit during a telegraph or the ram must not replace the attack clip with the short flinch
        if ("hurt".equals(animName) && (telegraphTicks > 0 || dashTicks > 0)) {
            return;
        }
        UmrBlockbenchMob.super.triggerAnim(controllerName, animName);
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
        return com.Momik.usless_mobs.registry.ModSounds.GIANT_SQUID_AMBIENT.get();
    }

    @Override
    protected net.minecraft.sounds.SoundEvent getHurtSound(net.minecraft.world.damagesource.DamageSource source) {
        return com.Momik.usless_mobs.registry.ModSounds.GIANT_SQUID_HURT.get();
    }

    @Override
    protected net.minecraft.sounds.SoundEvent getDeathSound() {
        return com.Momik.usless_mobs.registry.ModSounds.GIANT_SQUID_DEATH.get();
    }

    @Override
    protected net.minecraft.sounds.SoundEvent getSquirtSound() {
        return com.Momik.usless_mobs.registry.ModSounds.GIANT_SQUID_INK.get();
    }
}
