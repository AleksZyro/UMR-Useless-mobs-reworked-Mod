package net.mysith.silverfish;

import net.minecraft.core.BlockPos;
import java.util.function.Supplier;
import net.minecraft.network.chat.Component;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.util.RandomSource;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.DifficultyInstance;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.monster.Silverfish;
import net.minecraft.world.entity.SpawnGroupData;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.ServerLevelAccessor;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.AABB;
import net.minecraftforge.entity.PartEntity;
import net.mysith.registry.ModSounds;
import net.mysith.registry.ModParticles;
import software.bernie.geckolib.animatable.GeoEntity;
import software.bernie.geckolib.core.animatable.instance.AnimatableInstanceCache;
import software.bernie.geckolib.core.animation.AnimatableManager;
import software.bernie.geckolib.core.animation.AnimationController;
import software.bernie.geckolib.core.animation.RawAnimation;
import software.bernie.geckolib.core.object.PlayState;
import software.bernie.geckolib.util.GeckoLibUtil;

public class CorruptedSilverfishEntity extends Silverfish implements GeoEntity {
    /** Persistent tag on silverfish hatched by the queen. */
    public static final String BROOD_TAG = "usless_mobs.QueenBrood";

    // Visual size stays unchanged; decorative legs/crystal tips are not the damage volume.
    public static final float MODEL_SCALE = 0.90F;
    // Compact body core requested by Andrin; keep head/tail damage parts overlapping it.
    public static final float BODY_WIDTH = 0.72F;
    public static final float BODY_HEIGHT = 0.50F;
    // A stable square core matches vanilla path nodes; head/tail remain separate hit parts.
    private static final EntityDataAccessor<Boolean> IN_DIRECT_SUNLIGHT = SynchedEntityData.defineId(
            CorruptedSilverfishEntity.class, EntityDataSerializers.BOOLEAN);
    private static final float PART_WIDTH = 0.38F;
    private static final float PART_HEIGHT = 0.32F;
    private static final double PART_FRONT_OFFSET = 0.50D;
    private static final double PART_REAR_OFFSET = 0.50D;
    public static final int DEATH_REMOVAL_TICKS = 44;
    public static final double WALK_ANIMATION_SPEED = 3.0D;
    private static final RawAnimation IDLE_ANIM = RawAnimation.begin().thenLoop("animation.corrupted_silverfish.idle");
    private static final RawAnimation WALK_ANIM = RawAnimation.begin().thenLoop("animation.corrupted_silverfish.walk");
    private static final RawAnimation ATTACK_ANIM = RawAnimation.begin().thenPlay("animation.corrupted_silverfish.attack");
    private static final RawAnimation HURT_ANIM = RawAnimation.begin().thenPlay("animation.corrupted_silverfish.hurt");
    private static final RawAnimation DEATH_ANIM = RawAnimation.begin().thenPlayAndHold("animation.corrupted_silverfish.death");
    private boolean panicBurstUsed = false;
    private int swarmCallCooldown = 80;
    private final AnimatableInstanceCache geoCache = GeckoLibUtil.createInstanceCache(this);
    private final CorruptedSilverfishPart frontPart;
    private final CorruptedSilverfishPart rearPart;
    private final CorruptedSilverfishPart[] damageParts;
    private final CorruptedSilverfishClearance clearance;
    private CorruptedSilverfishAttackGoal crystalAttackGoal;
    private int lastPartDamageTick = Integer.MIN_VALUE;
    private int lastPartDamageAttackerId = Integer.MIN_VALUE;
    private float lastPartDamageAmount = Float.NaN;
    private long nextAttackEffectTick;
    private long nextHurtEffectTick;
    private long nextStepEffectTick;

    protected enum CrystalEffect {
        STEP(0, 2, ModSounds.CORRUPTED_SILVERFISH_STEP, 0.24F, 0.98F),
        ATTACK(0, 0, ModSounds.CORRUPTED_SILVERFISH_ATTACK, 0.72F, 0.98F),
        HURT(6, 4, ModSounds.CORRUPTED_SILVERFISH_HURT, 0.70F, 1.0F),
        DEATH(14, 10, ModSounds.CORRUPTED_SILVERFISH_DEATH, 0.85F, 1.0F),
        CHARGE(4, 2, ModSounds.CORRUPTED_SILVERFISH_CHARGE, 0.65F, 1.0F),
        LUNGE(0, 0, ModSounds.CORRUPTED_SILVERFISH_LUNGE, 0.75F, 1.0F),
        NOVA(12, 12, ModSounds.CORRUPTED_SILVERFISH_NOVA, 0.90F, 1.0F);

        final int dust;
        final int chips;
        final Supplier<SoundEvent> sound;
        final float volume;
        final float pitch;

        CrystalEffect(int dust, int chips, Supplier<SoundEvent> sound, float volume, float pitch) {
            this.dust = dust;
            this.chips = chips;
            this.sound = sound;
            this.volume = volume;
            this.pitch = pitch;
        }
    }

    public CorruptedSilverfishEntity(EntityType<? extends Silverfish> entityType, Level level) {
        super(entityType, level);
        this.frontPart = new CorruptedSilverfishPart(this, "front", PART_WIDTH, PART_HEIGHT);
        this.rearPart = new CorruptedSilverfishPart(this, "rear", PART_WIDTH, PART_HEIGHT);
        this.damageParts = new CorruptedSilverfishPart[]{this.frontPart, this.rearPart};
        // Same reserved-ID scheme as Forge's EnderDragon, including client spawn-packet remapping.
        this.setId(ENTITY_COUNTER.getAndAdd(this.damageParts.length + 1) + 1);
        this.clearance = new CorruptedSilverfishClearance(this);
        this.xpReward = 8;
    }

    @Override
    public void setId(int id) {
        super.setId(id);
        if (this.damageParts != null) {
            for (int index = 0; index < this.damageParts.length; index++) {
                this.damageParts[index].setId(id + index + 1);
            }
        }
    }

    @Override
    protected AABB makeBoundingBox() {
        double half = BODY_WIDTH / 2.0D;
        return new AABB(getX() - half, getY(), getZ() - half,
                getX() + half, getY() + BODY_HEIGHT, getZ() + half);
    }

    @Override
    protected void defineSynchedData() {
        super.defineSynchedData();
        this.entityData.define(IN_DIRECT_SUNLIGHT, false);
    }

    public boolean isInDirectSunlight() {
        return this.isAlive() && !this.isRemoved() && this.entityData.get(IN_DIRECT_SUNLIGHT);
    }

    boolean hasDirectSunlight() {
        return this.level().dimensionType().hasSkyLight() && this.level().isDay()
                && !this.level().isRaining() && !this.isInWaterOrBubble()
                && this.level().canSeeSky(BlockPos.containing(this.getX(), this.getEyeY(), this.getZ()));
    }

    @Override
    protected float tickHeadTurn(float targetYaw, float distance) {
        // Silverfish.tick resets body yaw to entity yaw before every LivingEntity tick.
        // Mob's idle head-follow controller would then turn it away again, repeatedly
        // interpolating between those two headings. This rigid insect follows its actual
        // movement/attack heading; head look changes must not oscillate the whole body.
        this.yBodyRot = this.getYRot();
        return distance;
    }

    @Override
    public void setPos(double x, double y, double z) {
        super.setPos(x, y, z);
        if (this.damageParts != null) updateDamageParts();
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Monster.createMonsterAttributes()
                .add(Attributes.MAX_HEALTH, 14.0D)
                .add(Attributes.ATTACK_DAMAGE, 3.0D)
                .add(Attributes.MOVEMENT_SPEED, 0.32D)
                .add(Attributes.FOLLOW_RANGE, 24.0D);
    }

    @Override
    protected void registerGoals() {
        super.registerGoals();
        this.crystalAttackGoal = new CorruptedSilverfishAttackGoal(this);
        this.goalSelector.addGoal(2, this.crystalAttackGoal);
    }

    CorruptedSilverfishAttackGoal crystalAttackGoal() {
        return this.crystalAttackGoal;
    }

    private void cancelCrystalAttack() {
        // Mob only calls registerGoals on the logical server.
        if (this.crystalAttackGoal != null) this.crystalAttackGoal.stop();
    }

    @SuppressWarnings("unchecked")
    public static boolean checkCorruptedSilverfishSpawnRules(EntityType<CorruptedSilverfishEntity> entityType, LevelAccessor level, MobSpawnType spawnType, BlockPos pos, RandomSource random) {
        if (!(level instanceof ServerLevelAccessor serverLevel)) {
            return false;
        }

        return Monster.checkMonsterSpawnRules((EntityType<? extends Monster>) (EntityType<?>) entityType, serverLevel, spawnType, pos, random);
    }

    @Override
    @SuppressWarnings("deprecation")
    public SpawnGroupData finalizeSpawn(ServerLevelAccessor level, DifficultyInstance difficulty, MobSpawnType spawnType, SpawnGroupData spawnGroupData, net.minecraft.nbt.CompoundTag dataTag) {
        SpawnGroupData data = super.finalizeSpawn(level, difficulty, spawnType, spawnGroupData, dataTag);
        this.setPersistenceRequired();
        return data;
    }

    @Override
    public Component getTypeName() {
        return Component.translatable("entity.usless_mobs.corrupted_silverfish");
    }

    @Override
    public boolean doHurtTarget(Entity target) {
        if (this.level().isClientSide || !this.isAlive() || this.isRemoved()) {
            return false;
        }
        boolean hurt = super.doHurtTarget(target);
        if (hurt) {
            // The hop itself is the attack pose; do not stack the ground strike on it.
            if (this.crystalAttackGoal == null || !this.crystalAttackGoal.isLunging()) {
                this.triggerAnim("action", "attack");
            }
            if (this.level().getGameTime() >= this.nextAttackEffectTick) {
                this.nextAttackEffectTick = this.level().getGameTime() + 4;
                this.emitCrystalEffect(CrystalEffect.ATTACK, target.getBoundingBox().getCenter());
            }
        }
        if (hurt && target instanceof LivingEntity living) {
            living.addEffect(new MobEffectInstance(MobEffects.DIG_SLOWDOWN, 70, 0));
            if (this.level().getMaxLocalRawBrightness(this.blockPosition()) <= 4) {
                living.addEffect(new MobEffectInstance(MobEffects.DARKNESS, 45, 0));
            }
        }
        return hurt;
    }

    @Override
    public void aiStep() {
        // Preserve previous-tick positions for interpolated F3+B boxes.
        for (CorruptedSilverfishPart part : this.damageParts) {
            part.xOld = part.xo = part.getX();
            part.yOld = part.yo = part.getY();
            part.zOld = part.zo = part.getZ();
        }
        super.aiStep();
        this.setBoundingBox(this.makeBoundingBox());
        updateDamageParts();

        if (this.level().isClientSide || !this.isAlive() || this.isRemoved()) {
            return;
        }
        this.clearance.tick();
        this.entityData.set(IN_DIRECT_SUNLIGHT, this.hasDirectSunlight());

        if (!this.isInvisible() && (this.tickCount + this.getId()) % 16 == 0
                && this.level() instanceof ServerLevel serverLevel) {
            serverLevel.sendParticles(ModParticles.SILVERFISH_SPARK.get(), this.getX(), this.getY(0.65D), this.getZ(),
                    2, 0.16D, 0.10D, 0.16D, 0.0D);
        }
        if (this.swarmCallCooldown > 0) {
            this.swarmCallCooldown--;
        }

        if (this.isInDirectSunlight() && this.tickCount % 60 == 0) {
            this.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 80, 0, false, false, true));
            this.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 80, 0, false, false, true));
        }

        if (!this.panicBurstUsed && this.getHealth() <= this.getMaxHealth() * 0.35F) {
            this.panicBurstUsed = true;
            this.panicBurst();
        }
    }

    @Override
    public boolean hurt(DamageSource source, float amount) {
        boolean hurt = super.hurt(source, amount);
        if (hurt && !this.level().isClientSide && !this.isDeadOrDying()) {
            this.cancelCrystalAttack();
            this.triggerAnim("action", "hurt");
            if (this.level().getGameTime() >= this.nextHurtEffectTick) {
                this.nextHurtEffectTick = this.level().getGameTime() + 4;
                this.emitCrystalEffect(CrystalEffect.HURT, this.getBoundingBox().getCenter());
            }
        }
        if (hurt && !this.level().isClientSide && this.isAlive()
                && this.swarmCallCooldown <= 0 && source.getEntity() instanceof LivingEntity attacker) {
            callSwarm(attacker);
            this.swarmCallCooldown = 150 + this.random.nextInt(60);
        }
        return hurt;
    }

    private void updateDamageParts() {
        double yawRadians = Math.toRadians(this.yBodyRot);
        double forwardX = -Math.sin(yawRadians);
        double forwardZ = Math.cos(yawRadians);
        this.frontPart.setPos(
                this.getX() + forwardX * PART_FRONT_OFFSET,
                this.getY(),
                this.getZ() + forwardZ * PART_FRONT_OFFSET);
        this.rearPart.setPos(
                this.getX() - forwardX * PART_REAR_OFFSET,
                this.getY() + 0.04D,
                this.getZ() - forwardZ * PART_REAR_OFFSET);
    }

    @Override
    protected void tickDeath() {
        // 2 transition + 36 roll/curl ticks + 6 held-pose ticks before server removal.
        ++this.deathTime;
        if (this.deathTime >= DEATH_REMOVAL_TICKS && !this.level().isClientSide && !this.isRemoved()) {
            // The custom death fracture was emitted once in die(); no vanilla smoke puff.
            this.remove(Entity.RemovalReason.KILLED);
        }
    }

    boolean hurtFromPart(CorruptedSilverfishPart part, DamageSource source, float amount) {
        Entity attacker = source.getEntity();
        int attackerId = attacker == null ? Integer.MIN_VALUE : attacker.getId();
        if (this.tickCount == this.lastPartDamageTick
                && attackerId == this.lastPartDamageAttackerId
                && Float.compare(amount, this.lastPartDamageAmount) == 0) {
            return false;
        }

        boolean hurt = this.hurt(source, amount);
        if (hurt) {
            this.lastPartDamageTick = this.tickCount;
            this.lastPartDamageAttackerId = attackerId;
            this.lastPartDamageAmount = amount;
        }
        return hurt;
    }

    @Override
    public boolean isMultipartEntity() {
        return true;
    }

    @Override
    public PartEntity<?>[] getParts() {
        return this.damageParts;
    }

    CorruptedSilverfishPart[] damageParts() {
        return this.damageParts;
    }

    void onCorruptionEscape(Vec3 departure, Vec3 arrival) {
        this.cancelCrystalAttack();
        if (!(this.level() instanceof ServerLevel serverLevel)) {
            return;
        }
        if (!this.isInvisible()) {
            serverLevel.sendParticles(ModParticles.SILVERFISH_SHARD.get(), departure.x, departure.y + 0.35D, departure.z,
                    18, 0.4D, 0.2D, 0.4D, 0.03D);
            serverLevel.sendParticles(ModParticles.SILVERFISH_SPARK.get(), arrival.x, arrival.y + 0.35D, arrival.z,
                    16, 0.35D, 0.2D, 0.35D, 0.025D);
        }
        this.playSound(ModSounds.CORRUPTED_SILVERFISH_ESCAPE.get(), 1.0F, 0.85F);
    }

    @Override
    public void die(DamageSource source) {
        this.cancelCrystalAttack();
        boolean wasDead = this.dead;
        super.die(source);
        if (!this.level().isClientSide && !wasDead && this.dead) {
            this.triggerAnim("action", "death");
            this.emitCrystalEffect(CrystalEffect.DEATH, this.getBoundingBox().getCenter());
        }
    }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        if (!(this.level() instanceof ServerLevel) || !this.isAlive() || this.isRemoved()
                || this.level().getGameTime() < this.nextStepEffectTick) {
            return;
        }
        this.nextStepEffectTick = this.level().getGameTime() + 4;
        // The movement hook supplies cadence; do not emit footsteps from an idle timer.
        this.emitCrystalEffect(CrystalEffect.STEP, this.position().add(0, 0.08D, 0));
    }

    /** Vanilla packets only: no client classes, scheduled tasks or persistent particle entities. */
    protected boolean emitCrystalEffect(CrystalEffect effect, Vec3 position) {
        if (!(this.level() instanceof ServerLevel serverLevel) || this.isRemoved()) {
            return false;
        }
        // LivingEntity already plays our registered hurt/death event; never double it.
        if (effect != CrystalEffect.HURT && effect != CrystalEffect.DEATH) {
            this.playSound(effect.sound.get(), effect.volume, effect.pitch + this.random.nextFloat() * 0.06F);
        }
        if (!this.isInvisible()) {
            double spread = effect == CrystalEffect.DEATH ? 0.35D : 0.16D;
            if (effect.dust > 0) {
                serverLevel.sendParticles(ModParticles.SILVERFISH_SPARK.get(), position.x, position.y, position.z,
                        effect.dust, spread, spread * 0.5D, spread, 0.015D);
            }
            // A zero-count Minecraft packet emits one directed particle, not none.
            if (effect.chips > 0) {
                serverLevel.sendParticles(ModParticles.SILVERFISH_SHARD.get(),
                        position.x, position.y, position.z, effect.chips,
                        spread, 0.08D, spread, effect == CrystalEffect.DEATH ? 0.08D : 0.035D);
            }
            if (effect == CrystalEffect.NOVA) {
                serverLevel.sendParticles(ModParticles.SILVERFISH_PULSE.get(), getX(), getY() + .06, getZ(),
                        1, 0, 0, 0, 0);
            }
        }
        return true;
    }

    private void panicBurst() {
        if (!(this.level() instanceof ServerLevel serverLevel)) {
            return;
        }

        if (!this.isInvisible()) serverLevel.sendParticles(ModParticles.SILVERFISH_SHARD.get(), this.getX(), this.getY(0.5D), this.getZ(),
                18, 0.45D, 0.25D, 0.45D, 0.03D);
        this.playSound(ModSounds.CORRUPTED_SILVERFISH_PANIC.get(), 0.85F, 1.0F);

        callSwarm(this.getTarget());
    }

    private void callSwarm(LivingEntity target) {
        if (!(this.level() instanceof ServerLevel serverLevel)) {
            return;
        }

        int helpers = 1 + (this.random.nextFloat() < 0.45F ? 1 : 0);
        for (int index = 0; index < helpers; index++) {
            Silverfish helper = EntityType.SILVERFISH.create(this.level());
            if (helper == null) {
                continue;
            }

            helper.moveTo(this.getX() + (this.random.nextDouble() - 0.5D), this.getY(), this.getZ() + (this.random.nextDouble() - 0.5D),
                    this.random.nextFloat() * 360.0F, 0.0F);
            if (target != null) {
                helper.setTarget(target);
            }
            this.level().addFreshEntity(helper);
        }
        if (!this.isInvisible()) serverLevel.sendParticles(ModParticles.SILVERFISH_SPARK.get(), this.getX(), this.getY(0.35D), this.getZ(),
                10 + helpers * 6, 0.35D, 0.18D, 0.35D, 0.03D);
    }

    @Override
    protected void dropCustomDeathLoot(DamageSource damageSource, int looting, boolean recentlyHit) {
        super.dropCustomDeathLoot(damageSource, looting, recentlyHit);

        int safeLooting = Math.max(0, looting);
        if (this.getPersistentData().getBoolean(BROOD_TAG)) {
            // the queen's brood: one chitin only, so keeping her fight open never beats winning it
            this.spawnAtLocation(new ItemStack(com.Momik.usless_mobs.registry.ModItems.CORRUPTED_CHITIN.get()));
            return;
        }
        int chitin = 1 + this.random.nextInt(2) + (safeLooting > 0 && this.random.nextFloat() < Math.min(0.85F, 0.35F * safeLooting) ? 1 : 0);
        this.spawnAtLocation(new ItemStack(com.Momik.usless_mobs.registry.ModItems.CORRUPTED_CHITIN.get(), chitin));

        if (this.random.nextFloat() < cappedDropChance(0.58F, 0.08F, safeLooting, 0.90F)) {
            this.spawnAtLocation(new ItemStack(com.Momik.usless_mobs.registry.ModItems.SILVER_DUST.get(), 1 + this.random.nextInt(2)));
        }

        if (this.random.nextFloat() < cappedDropChance(0.30F, 0.05F, safeLooting, 0.70F)) {
            this.spawnAtLocation(new ItemStack(com.Momik.usless_mobs.registry.ModItems.INFESTED_STONE_FRAGMENT.get()));
        }

        if (this.random.nextFloat() < cappedDropChance(0.10F, 0.03F, safeLooting, 0.35F)) {
            this.spawnAtLocation(new ItemStack(this.random.nextBoolean() ? Items.RAW_IRON : Items.RAW_COPPER));
        }

        // 12 % (+3 % per Looting level, at most 30 %): at 5 % a single Balance catalyst (18 shards) took ~350 kills
        float shardChance = cappedDropChance(0.12F, 0.03F, safeLooting, 0.30F);
        if (this.random.nextFloat() < shardChance) {
            this.spawnAtLocation(new ItemStack(com.Momik.usless_mobs.registry.ModItems.CORRUPTED_SHARD.get()));
        }
    }

    private static float cappedDropChance(float baseChance, float perLootingLevel, int looting, float cap) {
        return Math.min(cap, baseChance + perLootingLevel * looting);
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return ModSounds.CORRUPTED_SILVERFISH_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return ModSounds.CORRUPTED_SILVERFISH_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return ModSounds.CORRUPTED_SILVERFISH_DEATH.get();
    }

    @Override
    public boolean isSensitiveToWater() {
        return false;
    }

    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {
        controllers.add(new AnimationController<>(this, "movement", 3, state -> {
            if (this.isDeadOrDying()) return PlayState.STOP;
            boolean walking = state.isMoving();
            // Fixed per clip: GeckoLib 4.8.4 changes phase if speed varies mid-clip.
            // Idle and the independent action controller must retain their authored timing.
            state.getController().setAnimationSpeed(walking ? WALK_ANIMATION_SPEED : 1.0D);
            return state.setAndContinue(walking ? WALK_ANIM : IDLE_ANIM);
        }));
        controllers.add(new AnimationController<>(this, "action", 2, state -> this.isDeadOrDying()
                ? state.setAndContinue(DEATH_ANIM)
                : PlayState.STOP)
                .triggerableAnim("attack", ATTACK_ANIM)
                .triggerableAnim("hurt", HURT_ANIM)
                .triggerableAnim("death", DEATH_ANIM));
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return this.geoCache;
    }
}
