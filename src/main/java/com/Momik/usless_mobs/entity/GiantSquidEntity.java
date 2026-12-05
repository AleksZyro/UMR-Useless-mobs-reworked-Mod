package com.Momik.usless_mobs.entity;

import software.bernie.geckolib.core.animatable.instance.AnimatableInstanceCache;
import software.bernie.geckolib.util.GeckoLibUtil;
import com.Momik.usless_mobs.registry.ModSounds;
import com.Momik.usless_mobs.worldgen.WhaleRuinEncounterData;
import java.util.ArrayList;
import java.util.EnumMap;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import javax.annotation.Nullable;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.Mth;
import net.minecraft.world.DifficultyInstance;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.SpawnGroupData;
import net.minecraft.world.level.ServerLevelAccessor;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerBossEvent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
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
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/**
 * Riesenkalmar (Giant Squid): the whale-ruin boss. UMR core, works without Repath.
 *
 * <p><b>Movement.</b> While it hunts, the squid steers itself through the 3D water (the vanilla squid
 * goals only drive it when no prey is near): it circles the prey at a phase radius and a slowly
 * changing depth, closes in before an attack, retreats into the depths after inking and re-emerges
 * fast. Every goal point is moved into open water; a collision flips the circling direction, and a
 * squid that makes no progress picks a free water spot. Stranded, it flops towards the nearest water.
 *
 * <p><b>Phases</b> (by health): STALKING (100-66 %), HUNT (66-33 %), FRENZY (under 33 %). Each change
 * is a 2.5 s roar ("roar" clip, invulnerable) with an ink shockwave and a new boss bar text/colour.
 * Under 12 % it uses its desperation move once (maelstrom: a huge vortex with fast slams, then it is
 * exhausted and takes more damage). Later phases add attacks, shorten cooldowns, chain combos, and
 * the frenzy telegraphs in 0.7 s instead of 1.3 s ("_fast" clips).
 *
 * <p><b>Attacks</b> (every one telegraphed by clip, sound and particles; damage is the Normal value,
 * vanilla scales mob attacks on players by difficulty): ink cloud, tentacle grab (9) with beak crush
 * (2+2+13, escape by dealing damage), current pull, ram (12), tentacle slam on a marked ring (11),
 * sweep through a frontal arc (10), whirlpool vortex, ink abyss with ambush rams, surface breach (10).
 * No attack breaks or places blocks (so mobGriefing is never needed).
 */
public class GiantSquidEntity extends Squid implements UmrBlockbenchMob {
    private final AnimatableInstanceCache geoCache = GeckoLibUtil.createInstanceCache(this);
    /** "Leuchtender Riesenkalmar": a bioluminescent variant (texture "_glow" with glowing photophores). */
    private static final EntityDataAccessor<Boolean> GLOWING_VARIANT =
            SynchedEntityData.defineId(GiantSquidEntity.class, EntityDataSerializers.BOOLEAN);
    /** Boss phase for the client (frenzy tint): 0 stalking, 1 hunt, 2 frenzy. */
    private static final EntityDataAccessor<Integer> BOSS_PHASE =
            SynchedEntityData.defineId(GiantSquidEntity.class, EntityDataSerializers.INT);
    private static final float GLOWING_VARIANT_CHANCE = 0.25F;
    private static final String GLOWING_KEY = "GlowingVariant";
    private static final String RUIN_ENCOUNTER_KEY = "RuinEncounterKey";
    private static final String RUIN_ORIGIN_KEY = "RuinOrigin";
    private static final String PHASE_KEY = "BossPhase";
    private static final String DESPERATION_KEY = "DesperationUsed";

    public static final float HUNT_THRESHOLD = 0.66F;
    public static final float FRENZY_THRESHOLD = 0.33F;
    public static final float DESPERATION_THRESHOLD = 0.12F;
    /** "roar" clip: 2.5 s, the ink shockwave bursts at 1.4 s. */
    public static final int TRANSITION_TICKS = 50;
    private static final int TRANSITION_BURST_AT = TRANSITION_TICKS - 28;
    /** Attack clips release at 1.3 s; the frenzy "_fast" clips at 0.7 s. */
    private static final int TELEGRAPH = 26;
    private static final int TELEGRAPH_FAST = 14;
    private static final int BREACH_TELEGRAPH = 20;
    private static final int CRUSH_TICKS = 30;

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
    private Attack lastAttack = Attack.NONE;
    private Attack followUp = Attack.NONE;
    private int followUpDelay;
    private int dashTicks;
    private Vec3 dashVelocity = Vec3.ZERO;
    private boolean dashHit;

    // phases
    private int phaseIndex;
    private int transitionTicks;
    private boolean desperationUsed;
    private boolean desperationPending;
    private int desperationSlams;
    private int exhaustedTicks;

    // targeting (multiplayer: threat by damage dealt, decays)
    private final Map<UUID, Float> threat = new HashMap<>();
    @Nullable
    private LivingEntity combatTarget;
    private int retargetTicks;

    // movement
    private Move move = Move.ORBIT;
    private int moveTicks;
    private float orbitAngle;
    private int orbitDir = 1;
    private int flipCooldown;
    private Vec3 steerVelocity = Vec3.ZERO;
    private boolean steering;
    private Vec3 movePoint = Vec3.ZERO;
    private Vec3 progressFrom = Vec3.ZERO;
    private int stuckCount;
    private int flopCooldown;
    private Vec3 flopVelocity = Vec3.ZERO;
    @Nullable
    private Vec3 waterHome;
    private int waterSearchTicks;
    private int airborneGrace;

    // attack state
    private Vec3 attackMark = Vec3.ZERO;
    private Vec3 sweepDir = Vec3.ZERO;
    private float slamRadius = 3.5F;
    @Nullable
    private LivingEntity held;
    private int heldTicks;
    private float holdDamage;
    private int vortexTicks;
    private int vortexMax;
    private Vec3 vortexCenter = Vec3.ZERO;
    private double vortexRadius;
    private double vortexPull;
    private int abyssTicks;
    private Vec3 abyssCenter = Vec3.ZERO;
    private int breachTicks;
    private Vec3 breachVelocity = Vec3.ZERO;
    private boolean breachHit;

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

    // ------------------------------------------------------------------ sounds (the glow squid overrides them)
    protected SoundEvent grabSound() {
        return ModSounds.GIANT_SQUID_GRAB.get();
    }

    protected SoundEvent telegraphSound() {
        return ModSounds.GIANT_SQUID_TELEGRAPH.get();
    }

    protected SoundEvent currentSound() {
        return ModSounds.GIANT_SQUID_CURRENT.get();
    }

    protected SoundEvent dashSound() {
        return ModSounds.GIANT_SQUID_DASH.get();
    }

    protected SoundEvent roarSound() {
        return ModSounds.GIANT_SQUID_ROAR.get();
    }

    protected SoundEvent slamSound() {
        return ModSounds.GIANT_SQUID_SLAM.get();
    }

    protected SoundEvent vortexSound() {
        return ModSounds.GIANT_SQUID_VORTEX.get();
    }

    protected SoundEvent crushSound() {
        return ModSounds.GIANT_SQUID_CRUSH.get();
    }

    protected SoundEvent sweepSound() {
        return ModSounds.GIANT_SQUID_SWEEP.get();
    }

    protected SoundEvent breachSound() {
        return ModSounds.GIANT_SQUID_BREACH.get();
    }

    protected SoundEvent flopSound() {
        return ModSounds.GIANT_SQUID_FLOP.get();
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

    // ================================================================== phases
    public enum Phase {
        STALKING,
        HUNT,
        FRENZY;

        public static Phase forHealth(float fraction) {
            return fraction > HUNT_THRESHOLD ? STALKING : fraction > FRENZY_THRESHOLD ? HUNT : FRENZY;
        }
    }

    public Phase phase() {
        return Phase.values()[Mth.clamp(level().isClientSide ? entityData.get(BOSS_PHASE) : phaseIndex, 0, 2)];
    }

    public boolean isPhaseTransitioning() {
        return transitionTicks > 0;
    }

    public boolean isDesperationUsed() {
        return desperationUsed;
    }

    public BossEvent.BossBarColor bossBarColor() {
        return bossEvent.getColor();
    }

    public Component bossBarName() {
        return bossEvent.getName();
    }

    /** Boss bar colour per phase; the glow squid has its own light-coloured set. */
    protected BossEvent.BossBarColor phaseColor(Phase phase) {
        return switch (phase) {
            case STALKING -> BossEvent.BossBarColor.PURPLE;
            case HUNT -> BossEvent.BossBarColor.PINK;
            case FRENZY -> BossEvent.BossBarColor.RED;
        };
    }

    protected Component baseBossName() {
        return hasCustomName() ? getDisplayName() : Component.translatable(getType().getDescriptionId());
    }

    private void refreshBossBar() {
        Phase phase = Phase.values()[phaseIndex];
        String suffix = desperationPending || desperationSlams > 0 ? "desperation"
                : phase == Phase.HUNT ? "hunt" : phase == Phase.FRENZY ? "frenzy" : "";
        bossEvent.setName(suffix.isEmpty() ? baseBossName()
                : Component.translatable("boss.usless_mobs.giant_squid." + suffix, baseBossName()));
        bossEvent.setColor(phaseColor(phase));
        bossEvent.setDarkenScreen(phase == Phase.FRENZY);
        bossEvent.setOverlay(phase == Phase.STALKING ? BossEvent.BossBarOverlay.NOTCHED_10
                : phase == Phase.HUNT ? BossEvent.BossBarOverlay.NOTCHED_12 : BossEvent.BossBarOverlay.NOTCHED_20);
    }

    private void updatePhase(ServerLevel level) {
        float fraction = getHealth() / getMaxHealth();
        int wanted = Phase.forHealth(fraction).ordinal();
        if (wanted > phaseIndex) {
            phaseIndex = wanted;
            entityData.set(BOSS_PHASE, phaseIndex);
            startTransition(level, false);
        } else if (phaseIndex == Phase.FRENZY.ordinal() && !desperationUsed && fraction <= DESPERATION_THRESHOLD) {
            desperationUsed = true;
            startTransition(level, true);
        }
    }

    private void startTransition(ServerLevel level, boolean desperation) {
        transitionTicks = TRANSITION_TICKS;
        desperationPending = desperation;
        cancelTelegraph();
        releaseHeld(false);
        followUp = Attack.NONE;
        steerVelocity = Vec3.ZERO;
        setDeltaMovement(Vec3.ZERO);
        refreshBossBar();
        triggerAnim(UmrBlockbenchMob.ACTION, "roar");
        level.playSound(null, blockPosition(), roarSound(), SoundSource.HOSTILE, 3.0F, desperation ? 0.8F : 1.0F);
        level.sendParticles(ParticleTypes.BUBBLE, getX(), getY(0.5D), getZ(), 80, 3.0D, 1.5D, 3.0D, 0.1D);
    }

    private void tickTransition(ServerLevel level) {
        transitionTicks--;
        if (transitionTicks % 4 == 0) {
            level.sendParticles(ParticleTypes.BUBBLE_COLUMN_UP, getX(), getY(0.3D), getZ(), 12, 2.5D, 0.5D, 2.5D, 0.05D);
        }
        if (transitionTicks == TRANSITION_BURST_AT) {
            phaseBurst(level);
        }
        if (transitionTicks == 0) {
            attackCooldown = 20;
            if (desperationPending) {
                startMaelstrom(level);
            }
        }
    }

    /** The roar's climax: an ink shockwave throws everyone near back and darkens their view. */
    protected void phaseBurst(ServerLevel level) {
        level.playSound(null, blockPosition(), ModSounds.GIANT_SQUID_INK.get(), SoundSource.HOSTILE, 2.6F, 0.5F);
        shockwave(level, 10.0D, 1.4D);
        level.sendParticles(ParticleTypes.SQUID_INK, getX(), getY(0.5D), getZ(), 260, 5.0D, 2.5D, 5.0D, 0.12D);
        level.sendParticles(ParticleTypes.SONIC_BOOM, getX(), getY(0.5D), getZ(), 1, 0.0D, 0.0D, 0.0D, 0.0D);
        for (LivingEntity victim : victims(getBoundingBox().inflate(10.0D, 6.0D, 10.0D))) {
            victim.addEffect(new MobEffectInstance(MobEffects.DARKNESS, 60, 0));
        }
    }

    protected void shockwave(ServerLevel level, double radius, double strength) {
        for (LivingEntity victim : victims(getBoundingBox().inflate(radius, radius * 0.6D, radius))) {
            Vec3 away = victim.position().subtract(position()).multiply(1, 0, 1);
            Vec3 push = (away.lengthSqr() < 0.01D ? new Vec3(1, 0, 0) : away.normalize()).scale(strength);
            victim.setDeltaMovement(victim.getDeltaMovement().add(push.x, 0.4D, push.z));
            victim.hurtMarked = true;
        }
    }

    /** Desperation (once, under 12 %): a huge vortex while fast slams fall on the prey, then exhaustion. */
    private void startMaelstrom(ServerLevel level) {
        desperationPending = false;
        desperationSlams = 4;
        refreshBossBar();
        startVortex(level, 150, 18.0D, 0.034D);
        followUp = Attack.SLAM;
        followUpDelay = 20;
    }

    // ================================================================== main tick
    @Override
    public void aiStep() {
        float bodyBefore = this.yBodyRot;
        super.aiStep();
        if (qaVictim == null && !qaBoss) {
            SquidHeading.apply(this, bodyBefore, isAggressive());
        }
        if (!this.level().isClientSide && this.level() instanceof ServerLevel serverLevel && isAlive()) {
            steering = false;
            if (qaVictim != null && !qaBoss) {
                qaTick();
            } else if (qaBoss) {
                qaBossTick(serverLevel);
            } else if (!isNoAi()) {
                bossTick(serverLevel);
            }
            applyMotion();
        }
        if (this.level().isClientSide && isGlowingVariant() && this.random.nextFloat() < 0.35F) {
            // drifting bioluminescent sparks around the mantle and arm crown
            this.level().addParticle(ParticleTypes.GLOW, this.getRandomX(1.2D), this.getRandomY(), this.getRandomZ(1.2D),
                    0.0D, 0.02D, 0.0D);
        }
    }

    /** Vanilla squid swimming sets the velocity every tick: the boss's own steering, ram and breach win. */
    private void applyMotion() {
        if (dashTicks > 0 && !isInWaterOrBubble()) {
            // a ram that carries the body out of the water ends there: tickDash (which counts it down) does not
            // run while stranded, so the dash velocity would otherwise be re-applied forever (fight QA 01.12.2026:
            // the squid flew 200 blocks off in a straight line)
            dashTicks = 0;
        }
        if (isInWaterOrBubble()) {
            flopVelocity = Vec3.ZERO; // a later stranding must not inherit an old flop direction
        }
        if (dashTicks > 0) {
            setDeltaMovement(dashVelocity);
        } else if (breachTicks > 0) {
            setDeltaMovement(breachVelocity);
        } else if (steering && isInWaterOrBubble()) {
            setDeltaMovement(steerVelocity);
        }
    }

    private void bossTick(ServerLevel level) {
        bossEvent.setProgress(getHealth() / getMaxHealth());
        tickEffects(level);
        if (transitionTicks > 0) {
            tickTransition(level);
            return;
        }
        updatePhase(level);
        if (transitionTicks > 0) {
            return;
        }
        if (airborneGrace > 0) {
            airborneGrace--;
        }
        if (!isInWaterOrBubble() && airborneGrace <= 0 && breachTicks <= 0) {
            setAggressive(false);
            tickStranded(level);
            return;
        }
        if (isInWaterOrBubble() && airborneGrace > 0 && airborneGrace < 25) {
            airborneGrace = 0; // back in the water after a breach: splash down
            level.sendParticles(ParticleTypes.SPLASH, getX(), getY(1.0D), getZ(), 120, 3.0D, 0.6D, 3.0D, 0.3D);
            level.playSound(null, blockPosition(), breachSound(), SoundSource.HOSTILE, 2.0F, 0.7F);
        }
        LivingEntity target = selectTarget(level);
        setAggressive(target != null); // synced: the client turns the arm crown to the prey (SquidHeading)
        if (target == null) {
            telegraphTicks = 0;
            pendingAttack = Attack.NONE;
            return;
        }
        tickDash(target);
        tickBreach(target);
        if (dashTicks <= 0 && breachTicks <= 0) {
            steer(level, target);
        }
        if (telegraphTicks > 0) {
            tickTelegraph(level, target);
            return;
        }
        if (held != null || exhaustedTicks > 0) {
            exhaustedTicks = Math.max(0, exhaustedTicks - 1);
            return;
        }
        if (dashTicks > 0 || breachTicks > 0) {
            return;
        }
        if (followUp != Attack.NONE) {
            if (--followUpDelay <= 0) {
                Attack next = followUp;
                followUp = Attack.NONE;
                begin(level, target, next);
            }
            return;
        }
        if (attackCooldown > 0) {
            attackCooldown--;
            return;
        }
        Attack next = chooseAttack(target);
        if (next != Attack.NONE) {
            begin(level, target, next);
        }
    }

    /** Lasting effects run even during telegraphs and transitions. */
    private void tickEffects(ServerLevel level) {
        if (flipCooldown > 0) {
            flipCooldown--;
        }
        tickHeld(level);
        tickVortex(level);
        tickAbyss(level);
        tickSpecial(level);
        if (exhaustedTicks > 0 && exhaustedTicks % 10 == 0) {
            level.sendParticles(ParticleTypes.BUBBLE, getX(), getY(0.6D), getZ(), 6, 1.5D, 0.6D, 1.5D, 0.01D);
        }
    }

    // ================================================================== targeting
    @Nullable
    private LivingEntity selectTarget(ServerLevel level) {
        if (--retargetTicks > 0 && combatTarget != null && combatTarget.isAlive() && isValidTarget(combatTarget)
                && distanceToSqr(combatTarget) < 48.0D * 48.0D) {
            return combatTarget;
        }
        retargetTicks = 40;
        threat.replaceAll((id, value) -> value * 0.9F);
        threat.values().removeIf(value -> value < 0.5F);
        LivingEntity best = null;
        double bestScore = -1.0D;
        for (Player player : level.getEntitiesOfClass(Player.class, getBoundingBox().inflate(48.0D),
                GiantSquidEntity::isValidPrey)) {
            double score = threat.getOrDefault(player.getUUID(), 0.0F) + (48.0D - distanceTo(player)) * 0.5D
                    + (player == combatTarget ? 5.0D : 0.0D) + (player.isInWater() ? 4.0D : 0.0D);
            if (score > bestScore) {
                bestScore = score;
                best = player;
            }
        }
        combatTarget = best;
        return best;
    }

    private static boolean isValidPrey(Player player) {
        return player.isAlive() && !player.isSpectator() && !player.isCreative();
    }

    private boolean isValidTarget(LivingEntity entity) {
        return !(entity instanceof Player player) || isValidPrey(player);
    }

    /** Everyone an area attack can hit: survival players (and the QA victim in development QA). */
    protected List<LivingEntity> victims(AABB area) {
        List<LivingEntity> out = new ArrayList<>(level().getEntitiesOfClass(Player.class, area, GiantSquidEntity::isValidPrey));
        if (qaVictim != null && qaVictim.isAlive() && area.intersects(qaVictim.getBoundingBox())) {
            out.add(qaVictim);
        }
        return out;
    }

    // ================================================================== movement
    private enum Move {
        ORBIT,
        CLOSE_IN,
        RETREAT,
        EMERGE,
        HOVER
    }

    private double maxSpeed() {
        double base = switch (phase()) {
            case STALKING -> 0.18D;
            case HUNT -> 0.22D;
            case FRENZY -> 0.27D;
        };
        if (move == Move.EMERGE) {
            base = 0.34D;
        } else if (move == Move.RETREAT) {
            base = 0.26D;
        }
        return base * getAttributeValue(Attributes.MOVEMENT_SPEED) / 0.28D;
    }

    private double orbitRadius() {
        return switch (phase()) {
            case STALKING -> 13.0D;
            case HUNT -> 10.5D;
            case FRENZY -> 8.5D;
        };
    }

    private void setMove(Move next, int ticks) {
        move = next;
        moveTicks = ticks;
    }

    private void steer(ServerLevel level, LivingEntity target) {
        steering = true;
        if (moveTicks > 0 && --moveTicks == 0) {
            setMove(move == Move.RETREAT ? Move.EMERGE : Move.ORBIT, move == Move.RETREAT ? 40 : 0);
        }
        Move current = move;
        if (telegraphTicks > 0 || held != null || vortexTicks > 0 || exhaustedTicks > 0) {
            current = Move.HOVER;
        } else if (current == Move.ORBIT && attackCooldown < 25 && followUp == Attack.NONE) {
            current = Move.CLOSE_IN; // keep distance during the cooldown, come in shortly before striking
        }
        if (pendingAttack == Attack.BREACH && telegraphTicks > 0) {
            current = Move.EMERGE; // dive under the marked prey
        }
        Vec3 goal = switch (current) {
            case ORBIT -> {
                double radius = orbitRadius();
                orbitAngle += (float) (orbitDir * maxSpeed() / radius);
                double depth = 3.0D * Math.sin(tickCount * 0.021D) - 1.5D;
                yield target.position().add(Math.cos(orbitAngle) * radius, depth, Math.sin(orbitAngle) * radius);
            }
            case CLOSE_IN, EMERGE -> pendingAttack == Attack.BREACH && telegraphTicks > 0
                    ? attackMark.add(0, -7.0D, 0)
                    : target.position().add(position().subtract(target.position()).multiply(1, 0, 1).normalize().scale(6.5D))
                            .add(0, -1.0D, 0);
            case RETREAT -> movePoint;
            case HOVER -> position();
        };
        goal = waterify(level, goal);
        Vec3 to = goal.subtract(position());
        double max = current == Move.HOVER ? 0.0D : maxSpeed();
        Vec3 want = to.lengthSqr() < 0.36D ? Vec3.ZERO : to.normalize().scale(Math.min(max, to.length() * 0.3D));
        steerVelocity = steerVelocity.scale(0.8D).add(want.scale(0.2D));
        if (current == Move.HOVER) {
            // a faint drift towards the prey turns the arm crown to it (SquidHeading reads the velocity)
            Vec3 face = target.position().subtract(position()).multiply(1, 0, 1);
            if (face.lengthSqr() > 0.01D) {
                steerVelocity = steerVelocity.scale(0.6D).add(face.normalize().scale(0.012D));
            }
        }
        checkStuck(level, to.length(), current);
    }

    /** Collisions flip the circling direction; no progress for a while picks a free water spot. */
    private void checkStuck(ServerLevel level, double distanceToGoal, Move current) {
        if ((horizontalCollision || verticalCollision) && flipCooldown <= 0 && current == Move.ORBIT) {
            orbitDir = -orbitDir;
            orbitAngle += orbitDir * 0.6F;
            flipCooldown = 30;
        }
        if (tickCount % 20 != 0) {
            return;
        }
        boolean wantsToMove = current != Move.HOVER && distanceToGoal > 3.0D;
        if (wantsToMove && position().distanceTo(progressFrom) < 0.8D) {
            stuckCount++;
            if (stuckCount >= 2) {
                Vec3 free = freeWaterNear(level, 10);
                if (free != null) {
                    movePoint = free;
                    setMove(Move.RETREAT, 30);
                }
                orbitDir = -orbitDir;
                stuckCount = 0;
            }
        } else {
            stuckCount = 0;
        }
        progressFrom = position();
    }

    private boolean isOpenWater(Level level, Vec3 feet) {
        return level.getFluidState(BlockPos.containing(feet.x, feet.y + 0.5D, feet.z)).is(FluidTags.WATER)
                && level.getFluidState(BlockPos.containing(feet.x, feet.y + 2.5D, feet.z)).is(FluidTags.WATER);
    }

    /** Moves a goal into open water: down first (the squid prefers the depths), then up a little. */
    private Vec3 waterify(ServerLevel level, Vec3 goal) {
        if (isOpenWater(level, goal)) {
            return goal;
        }
        for (int dy = 1; dy <= 10; dy++) {
            Vec3 down = goal.add(0, -dy, 0);
            if (isOpenWater(level, down)) {
                return down;
            }
            if (dy <= 4 && isOpenWater(level, goal.add(0, dy, 0))) {
                return goal.add(0, dy, 0);
            }
        }
        Vec3 half = position().add(goal.subtract(position()).scale(0.5D));
        return isOpenWater(level, half) ? half : position();
    }

    @Nullable
    private Vec3 freeWaterNear(ServerLevel level, int radius) {
        for (int i = 0; i < 24; i++) {
            Vec3 p = position().add((random.nextDouble() - 0.5D) * 2 * radius, (random.nextDouble() - 0.6D) * 8.0D,
                    (random.nextDouble() - 0.5D) * 2 * radius);
            if (isOpenWater(level, p) && level.noCollision(this, getBoundingBox().move(p.subtract(position())))) {
                return p;
            }
        }
        return null;
    }

    /** Out of the water: flop towards the nearest water in strong hops. */
    private void tickStranded(ServerLevel level) {
        cancelTelegraph();
        releaseHeld(false);
        if (--waterSearchTicks <= 0 || waterHome == null) {
            waterSearchTicks = 20;
            waterHome = nearestWater(level);
        }
        if (onGround()) {
            if (--flopCooldown <= 0) {
                Vec3 dir = waterHome == null ? Vec3.directionFromRotation(0, random.nextFloat() * 360F)
                        : waterHome.subtract(position()).multiply(1, 0, 1);
                dir = dir.lengthSqr() < 0.01D ? new Vec3(1, 0, 0) : dir.normalize();
                flopVelocity = dir.scale(0.42D);
                setDeltaMovement(flopVelocity.x, 0.5D, flopVelocity.z);
                hurtMarked = true;
                flopCooldown = 14;
                level.playSound(null, blockPosition(), flopSound(), SoundSource.HOSTILE, 1.6F, 0.8F + random.nextFloat() * 0.2F);
                level.sendParticles(ParticleTypes.SPLASH, getX(), getY(), getZ(), 30, 2.0D, 0.2D, 2.0D, 0.2D);
            }
        } else {
            Vec3 v = getDeltaMovement();
            setDeltaMovement(flopVelocity.x, v.y, flopVelocity.z);
        }
    }

    @Nullable
    private Vec3 nearestWater(ServerLevel level) {
        BlockPos origin = blockPosition();
        BlockPos best = null;
        double bestDistance = Double.MAX_VALUE;
        for (BlockPos pos : BlockPos.betweenClosed(origin.offset(-12, -4, -12), origin.offset(12, 2, 12))) {
            if (level.getFluidState(pos).is(FluidTags.WATER)) {
                double d = pos.distSqr(origin);
                if (d < bestDistance) {
                    bestDistance = d;
                    best = pos.immutable();
                }
            }
        }
        return best == null ? null : Vec3.atCenterOf(best);
    }

    // ================================================================== attack choice
    protected enum Attack {
        NONE,
        INK,
        GRAB,
        CURRENT,
        DASH,
        SLAM,
        SWEEP,
        VORTEX,
        ABYSS,
        BREACH,
        LURE,
        MINES
    }

    /** Weighted attack pool per phase; the glow squid swaps the abyss for mines and adds the lure. */
    protected void fillAttackPool(Phase phase, Map<Attack, Integer> pool) {
        pool.put(Attack.GRAB, 3);
        pool.put(Attack.DASH, phase == Phase.FRENZY ? 3 : 2);
        pool.put(Attack.INK, phase == Phase.STALKING ? 2 : 1);
        pool.put(Attack.SLAM, phase == Phase.FRENZY ? 3 : 2);
        pool.put(Attack.CURRENT, 1);
        if (phase != Phase.STALKING) {
            pool.put(Attack.SWEEP, 3);
            pool.put(Attack.VORTEX, 2);
            pool.put(Attack.ABYSS, phase == Phase.HUNT ? 2 : 1);
            pool.put(Attack.BREACH, 3);
        }
    }

    protected boolean inRange(Attack attack, LivingEntity target) {
        double d = distanceTo(target);
        return switch (attack) {
            case GRAB -> d <= TENTACLE_REACH && hasLineOfSight(target);
            case SWEEP -> d <= 9.0D;
            case INK -> d <= 12.0D;
            case DASH -> d >= 4.0D && d <= 20.0D && hasLineOfSight(target);
            case SLAM -> d <= 16.0D;
            case CURRENT -> d <= 18.0D;
            case VORTEX -> d <= 16.0D && vortexTicks <= 0 && target.isInWater();
            case ABYSS -> d <= 14.0D && abyssTicks <= 0;
            case BREACH -> d <= 20.0D && breachTarget(target);
            default -> false;
        };
    }

    /** Prey at the surface (head above water or in a boat) with deep water below. */
    private boolean breachTarget(LivingEntity target) {
        boolean atSurface = target.getVehicle() != null || (target.isInWater() && !target.isEyeInFluid(FluidTags.WATER));
        if (!atSurface || !(level() instanceof ServerLevel level)) {
            return false;
        }
        return isOpenWater(level, target.position().add(0, -6.0D, 0));
    }

    private Attack chooseAttack(LivingEntity target) {
        Map<Attack, Integer> pool = new EnumMap<>(Attack.class);
        fillAttackPool(phase(), pool);
        int total = 0;
        List<Attack> options = new ArrayList<>();
        List<Integer> weights = new ArrayList<>();
        for (Map.Entry<Attack, Integer> entry : pool.entrySet()) {
            if (entry.getKey() == lastAttack && pool.size() > 1 || !inRange(entry.getKey(), target)) {
                continue;
            }
            options.add(entry.getKey());
            weights.add(entry.getValue());
            total += entry.getValue();
        }
        if (total == 0) {
            return Attack.NONE;
        }
        int roll = random.nextInt(total);
        for (int i = 0; i < options.size(); i++) {
            roll -= weights.get(i);
            if (roll < 0) {
                return options.get(i);
            }
        }
        return options.get(0);
    }

    private boolean fast() {
        return phase() == Phase.FRENZY;
    }

    /** Clip of an attack; the frenzy uses the "_fast" variant (release at 0.7 s). */
    protected String clip(String name) {
        return fast() ? name + "_fast" : name;
    }

    private int telegraphFor(Attack attack) {
        return switch (attack) {
            case GRAB, DASH, INK, SLAM, SWEEP -> fast() ? TELEGRAPH_FAST : TELEGRAPH;
            case BREACH -> BREACH_TELEGRAPH;
            default -> TELEGRAPH;
        };
    }

    protected void begin(ServerLevel level, LivingEntity target, Attack attack) {
        pendingAttack = attack;
        telegraphTicks = telegraphFor(attack);
        if (abyssTicks > 0 && attack == Attack.DASH) {
            telegraphTicks = TELEGRAPH_FAST; // ambush from the ink: only the eyes give it away
        }
        switch (attack) {
            case INK -> telegraphInk(level);
            case GRAB -> telegraphGrab(level, target);
            case CURRENT -> telegraphCurrent(level);
            case DASH -> telegraphDash(level, target);
            case SLAM -> telegraphSlam(level, target);
            case SWEEP -> telegraphSweep(level, target);
            case VORTEX -> telegraphVortex(level);
            case ABYSS -> telegraphAbyss(level);
            case BREACH -> telegraphBreach(level, target);
            default -> telegraphSpecial(level, attack, target);
        }
        if (attack != Attack.CURRENT && attack != Attack.BREACH) {
            // a low wet gurgle warns at telegraph start; the action sound plays on the release key
            level.playSound(null, blockPosition(), telegraphSound(), SoundSource.HOSTILE, 1.8F, fast() ? 1.2F : 1.0F);
        }
    }

    private void cancelTelegraph() {
        telegraphTicks = 0;
        pendingAttack = Attack.NONE;
    }

    private void tickTelegraph(ServerLevel level, LivingEntity target) {
        telegraphTicks--;
        int window = telegraphFor(pendingAttack);
        if (telegraphTicks == 4 && pendingAttack == Attack.GRAB) {
            // the tentacles shoot out 0.2 s before the pull: the lash sounds with them
            level.playSound(null, blockPosition(), grabSound(), SoundSource.HOSTILE, 1.7F, 0.7F);
        }
        switch (pendingAttack) {
            case SLAM -> {
                if (telegraphTicks % 3 == 0) {
                    ring(level, attackMark, slamRadius, telegraphTicks < window / 2 ? 32 : 20);
                }
            }
            case SWEEP -> {
                if (telegraphTicks % 3 == 0) {
                    sweepArc(level, telegraphTicks < window / 2);
                }
            }
            case BREACH -> {
                if (telegraphTicks % 2 == 0) {
                    level.sendParticles(ParticleTypes.BUBBLE_COLUMN_UP, attackMark.x, attackMark.y - 2.0D, attackMark.z,
                            14, 0.8D, 2.0D, 0.8D, 0.05D);
                }
            }
            case VORTEX -> {
                if (telegraphTicks % 2 == 0) {
                    spiral(level, position(), 4.0D + (window - telegraphTicks) * 0.25D, 3);
                }
            }
            case DASH -> {
                if (abyssTicks > 0 && telegraphTicks % 2 == 0) {
                    Vec3 forward = target.position().subtract(position()).normalize();
                    Vec3 side = new Vec3(-forward.z, 0, forward.x).scale(1.2D);
                    for (Vec3 eye : new Vec3[] {position().add(side), position().subtract(side)}) {
                        level.sendParticles(ParticleTypes.GLOW, eye.x, getY(0.55D), eye.z, 2, 0.05D, 0.05D, 0.05D, 0.0D);
                    }
                }
            }
            default -> tickSpecialTelegraph(level, pendingAttack, telegraphTicks);
        }
        if (telegraphTicks == 0) {
            execute(level, target);
        }
    }

    private void execute(ServerLevel level, LivingEntity target) {
        Attack attack = pendingAttack;
        pendingAttack = Attack.NONE;
        lastAttack = attack;
        attackCooldown = attackCooldownForDifficulty();
        switch (attack) {
            case INK -> {
                releaseInk(level);
                movePoint = retreatPoint(level, target);
                setMove(Move.RETREAT, 50);
            }
            case GRAB -> {
                if (tentacleGrab(level, target) && phase() != Phase.STALKING) {
                    startHold(level, target);
                }
            }
            case CURRENT -> {
                applyCurrentPull(level);
                if (phase() != Phase.STALKING) {
                    queueFollowUp(Attack.SWEEP, 6); // pulled in, then swept away
                }
            }
            case DASH -> {
                dashAt(target);
                if (phase() == Phase.FRENZY && abyssTicks <= 0) {
                    queueFollowUp(Attack.SWEEP, 14);
                }
            }
            case SLAM -> {
                slamImpact(level);
                if (desperationSlams > 0) {
                    if (--desperationSlams > 0) {
                        queueFollowUp(Attack.SLAM, 12);
                    } else {
                        refreshBossBar();
                        exhaustedTicks = 80; // spent: no attacks, +30 % damage taken
                        vortexTicks = Math.min(vortexTicks, 10);
                    }
                } else if (phase() == Phase.FRENZY && lastSlamWasSingle) {
                    lastSlamWasSingle = false;
                    queueFollowUp(Attack.SLAM, 8); // double slam
                } else {
                    lastSlamWasSingle = true;
                }
            }
            case SWEEP -> sweepImpact(level);
            case VORTEX -> startVortex(level, phase() == Phase.FRENZY ? 100 : 80, 14.0D, phase() == Phase.FRENZY ? 0.03D : 0.022D);
            case ABYSS -> startAbyss(level);
            case BREACH -> startBreach(level);
            default -> executeSpecial(level, attack, target);
        }
    }

    private boolean lastSlamWasSingle = true;

    protected void queueFollowUp(Attack attack, int delay) {
        followUp = attack;
        followUpDelay = delay;
    }

    private Vec3 retreatPoint(ServerLevel level, LivingEntity target) {
        Vec3 away = position().subtract(target.position()).multiply(1, 0, 1);
        away = away.lengthSqr() < 0.01D ? new Vec3(1, 0, 0) : away.normalize();
        return waterify(level, target.position().add(away.scale(20.0D)).add(0, -8.0D, 0));
    }

    private int attackCooldownForDifficulty() {
        Difficulty difficulty = level().getDifficulty();
        int base = difficulty == Difficulty.HARD ? 44 : difficulty == Difficulty.EASY ? 80 : 60;
        return switch (phase()) {
            case STALKING -> base;
            case HUNT -> base * 4 / 5;
            case FRENZY -> base * 3 / 5;
        };
    }

    /** Damage of a hit: base (Normal) times the phase (x1.0 / x1.1 / x1.2); vanilla adds the difficulty. */
    protected float phaseDamage(float base) {
        return base * (1.0F + 0.1F * phase().ordinal());
    }

    protected boolean strike(LivingEntity victim, float base) {
        return victim.hurt(damageSources().mobAttack(this), phaseDamage(base));
    }

    // ================================================================== existing attacks
    protected void telegraphInk(ServerLevel level) {
        this.triggerAnim(UmrBlockbenchMob.ACTION, clip("ink"));
        level.sendParticles(ParticleTypes.BUBBLE, getX(), getY(0.55D), getZ(),
                70, 2.4D, 1.2D, 2.4D, 0.04D);
        // the ink sound is a jet burst: it plays in releaseInk, on the mantle contraction (release key)
    }

    private void telegraphGrab(ServerLevel level, LivingEntity target) {
        this.triggerAnim(UmrBlockbenchMob.ACTION, clip("grab"));
        level.sendParticles(ParticleTypes.BUBBLE, target.getX(), target.getY(0.5D), target.getZ(),
                32, 1.2D, 1.2D, 1.2D, 0.02D);
    }

    private void telegraphCurrent(ServerLevel level) {
        level.sendParticles(ParticleTypes.BUBBLE_COLUMN_UP, getX(), getY(), getZ(),
                90, 5.0D, 2.0D, 5.0D, 0.05D);
        level.playSound(null, blockPosition(), currentSound(),
                SoundSource.HOSTILE, 2.0F, 0.55F);
    }

    private void telegraphDash(ServerLevel level, LivingEntity target) {
        this.triggerAnim(UmrBlockbenchMob.ACTION, abyssTicks > 0 ? "attack_fast" : clip("attack"));
        Vec3 line = target.position().subtract(position()).normalize();
        for (int i = 1; i <= 8; i++) {
            Vec3 p = position().add(line.scale(i * 1.5D));
            level.sendParticles(ParticleTypes.BUBBLE, p.x, p.y + 1.0D, p.z,
                    4, 0.25D, 0.25D, 0.25D, 0.01D);
        }
    }

    protected void releaseInk(ServerLevel level) {
        level.playSound(null, blockPosition(), ModSounds.GIANT_SQUID_INK.get(),
                SoundSource.HOSTILE, 2.0F, 0.6F);
        for (LivingEntity victim : victims(getBoundingBox().inflate(9.0D, 5.0D, 9.0D))) {
            victim.addEffect(new MobEffectInstance(MobEffects.DARKNESS, 100, 0));
            victim.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 60, 0));
        }
        level.sendParticles(ParticleTypes.SQUID_INK, getX(), getY(0.5D), getZ(),
                180, 4.5D, 2.2D, 4.5D, 0.06D);
    }

    /** The tentacles reach about ten blocks and cannot pass through walls. True when they hit. */
    private boolean tentacleGrab(ServerLevel level, LivingEntity target) {
        if (distanceToSqr(target) > TENTACLE_REACH * TENTACLE_REACH || !hasLineOfSight(target)) {
            return false;
        }
        Vec3 pull = position().subtract(target.position()).normalize().scale(0.9D);
        target.stopRiding();
        target.setDeltaMovement(target.getDeltaMovement().add(pull));
        target.hurtMarked = true;
        strike(target, 9.0F);
        target.addEffect(new MobEffectInstance(MobEffects.DIG_SLOWDOWN, 35, 1));
        return true;
    }

    private void applyCurrentPull(ServerLevel level) {
        for (LivingEntity victim : victims(getBoundingBox().inflate(18.0D, 8.0D, 18.0D))) {
            Vec3 pull = position().subtract(victim.position());
            if (pull.lengthSqr() > 0.1D) {
                victim.setDeltaMovement(victim.getDeltaMovement().add(pull.normalize().scale(0.48D)));
                victim.hurtMarked = true;
            }
        }
    }

    private void dashAt(LivingEntity target) {
        Vec3 direction = target.position().subtract(position()).normalize();
        dashVelocity = direction.scale(0.9D);
        setDeltaMovement(dashVelocity);
        hurtMarked = true;
        dashTicks = 12; // the ram only hurts if the body actually reaches the prey
        dashHit = false;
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
            strike(target, 12.0F);
        }
    }

    // ================================================================== beak crush (grab follow-up, hunt and frenzy)
    private void startHold(ServerLevel level, LivingEntity target) {
        held = target;
        heldTicks = CRUSH_TICKS;
        holdDamage = 0.0F;
        triggerAnim(UmrBlockbenchMob.ACTION, "crush");
    }

    private float escapeThreshold() {
        return getMaxHealth() * 0.04F; // 14.4 for the giant squid: two or three good hits free the prey
    }

    private void tickHeld(ServerLevel level) {
        if (held == null) {
            return;
        }
        if (!held.isAlive() || held.distanceTo(this) > 12.0D || held instanceof Player p && !isValidPrey(p)) {
            releaseHeld(false);
            return;
        }
        heldTicks--;
        Vec3 dir = held.position().subtract(position()).multiply(1, 0, 1);
        dir = dir.lengthSqr() < 0.01D ? Vec3.directionFromRotation(0, yBodyRot) : dir.normalize();
        Vec3 beak = position().add(dir.scale(3.6D)).add(0, 1.0D, 0);
        held.setDeltaMovement(beak.subtract(held.position()).scale(0.45D));
        held.hurtMarked = true;
        held.fallDistance = 0.0F;
        if (heldTicks == 20 || heldTicks == 10) {
            strike(held, 2.0F); // the beak chews
            level.sendParticles(ParticleTypes.BUBBLE, beak.x, beak.y, beak.z, 10, 0.4D, 0.4D, 0.4D, 0.05D);
        }
        if (heldTicks == 5) {
            level.playSound(null, blockPosition(), crushSound(), SoundSource.HOSTILE, 2.2F, 0.85F);
        }
        if (heldTicks <= 0) {
            strike(held, 13.0F);
            held.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 80, 0));
            level.sendParticles(ParticleTypes.DAMAGE_INDICATOR, held.getX(), held.getY(0.6D), held.getZ(), 8, 0.3D, 0.3D, 0.3D, 0.1D);
            Vec3 fling = dir.scale(1.1D);
            held.setDeltaMovement(fling.x, 0.4D, fling.z);
            releaseHeld(false);
        }
    }

    private void releaseHeld(boolean escaped) {
        if (held == null) {
            return;
        }
        if (escaped && level() instanceof ServerLevel level) {
            // fought free: the squid recoils and needs a moment
            attackCooldown += 30;
            heldTicks = 0;
            held.hurtMarked = true;
            level.sendParticles(ParticleTypes.SQUID_INK, getX(), getY(0.5D), getZ(), 40, 1.5D, 1.0D, 1.5D, 0.05D);
            held = null;
            UmrBlockbenchMob.super.triggerAnim(UmrBlockbenchMob.ACTION, "hurt");
            return;
        }
        held = null;
        heldTicks = 0;
    }

    // ================================================================== tentacle slam (ring)
    private void telegraphSlam(ServerLevel level, LivingEntity target) {
        attackMark = target.position();
        slamRadius = desperationSlams > 0 ? 4.5F : phase() == Phase.FRENZY ? 4.5F : 3.5F;
        triggerAnim(UmrBlockbenchMob.ACTION, desperationSlams > 0 ? "slam_fast" : clip("slam"));
        ring(level, attackMark, slamRadius, 24);
    }

    private void ring(ServerLevel level, Vec3 centre, double radius, int points) {
        for (int i = 0; i < points; i++) {
            double a = 2 * Math.PI * i / points;
            level.sendParticles(ParticleTypes.SQUID_INK, centre.x + Math.cos(a) * radius, centre.y + 0.3D,
                    centre.z + Math.sin(a) * radius, 1, 0.05D, 0.05D, 0.05D, 0.0D);
        }
        level.sendParticles(ParticleTypes.BUBBLE_COLUMN_UP, centre.x, centre.y + 0.3D, centre.z, 4, 0.4D, 0.2D, 0.4D, 0.02D);
    }

    private void slamImpact(ServerLevel level) {
        level.playSound(null, BlockPos.containing(attackMark), slamSound(), SoundSource.HOSTILE, 2.8F, 0.9F);
        level.sendParticles(ParticleTypes.EXPLOSION, attackMark.x, attackMark.y + 0.5D, attackMark.z, 3, 1.2D, 0.3D, 1.2D, 0.0D);
        level.sendParticles(ParticleTypes.SQUID_INK, attackMark.x, attackMark.y + 0.5D, attackMark.z, 90, slamRadius * 0.6D, 0.6D, slamRadius * 0.6D, 0.08D);
        level.sendParticles(ParticleTypes.BUBBLE, attackMark.x, attackMark.y + 1.0D, attackMark.z, 80, slamRadius * 0.7D, 1.0D, slamRadius * 0.7D, 0.15D);
        AABB area = new AABB(attackMark, attackMark).inflate(slamRadius, 0, slamRadius).expandTowards(0, 4.0D, 0).expandTowards(0, -2.0D, 0);
        for (LivingEntity victim : victims(area)) {
            Vec3 off = victim.position().subtract(attackMark).multiply(1, 0, 1);
            if (off.length() > slamRadius + victim.getBbWidth() * 0.5D) {
                continue;
            }
            strike(victim, 11.0F);
            Vec3 push = off.lengthSqr() < 0.01D ? Vec3.ZERO : off.normalize().scale(0.9D);
            victim.setDeltaMovement(victim.getDeltaMovement().add(push.x, 0.55D, push.z));
            victim.hurtMarked = true;
            victim.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 50, 1));
        }
    }

    // ================================================================== multi-tentacle sweep (frontal arc)
    private static final double SWEEP_RANGE = 9.5D;
    private static final double SWEEP_HALF_ANGLE = Math.toRadians(75.0D);

    private void telegraphSweep(ServerLevel level, LivingEntity target) {
        Vec3 to = target.position().subtract(position()).multiply(1, 0, 1);
        sweepDir = to.lengthSqr() < 0.01D ? Vec3.directionFromRotation(0, yBodyRot) : to.normalize();
        triggerAnim(UmrBlockbenchMob.ACTION, clip("sweep"));
        sweepArc(level, false);
    }

    private void sweepArc(ServerLevel level, boolean dense) {
        int steps = dense ? 14 : 8;
        double base = Math.atan2(sweepDir.z, sweepDir.x);
        for (int i = 0; i <= steps; i++) {
            double a = base - SWEEP_HALF_ANGLE + 2 * SWEEP_HALF_ANGLE * i / steps;
            for (double r : new double[] {5.0D, SWEEP_RANGE}) {
                level.sendParticles(ParticleTypes.BUBBLE, getX() + Math.cos(a) * r, getY(0.45D), getZ() + Math.sin(a) * r,
                        2, 0.1D, 0.3D, 0.1D, 0.0D);
            }
        }
    }

    private void sweepImpact(ServerLevel level) {
        level.playSound(null, blockPosition(), sweepSound(), SoundSource.HOSTILE, 2.6F, 0.8F);
        Vec3 sideways = new Vec3(sweepDir.z, 0, -sweepDir.x); // the arms sweep from the squid's right to its left
        for (LivingEntity victim : victims(getBoundingBox().inflate(SWEEP_RANGE, 3.0D, SWEEP_RANGE))) {
            Vec3 off = victim.position().subtract(position());
            Vec3 flat = off.multiply(1, 0, 1);
            if (flat.length() > SWEEP_RANGE || Math.abs(off.y) > 3.5D || flat.lengthSqr() < 0.01D
                    || Math.acos(Mth.clamp(flat.normalize().dot(sweepDir), -1.0D, 1.0D)) > SWEEP_HALF_ANGLE) {
                continue;
            }
            strike(victim, 10.0F);
            Vec3 push = sideways.scale(1.2D).add(flat.normalize().scale(0.4D));
            victim.setDeltaMovement(victim.getDeltaMovement().add(push.x, 0.3D, push.z));
            victim.hurtMarked = true;
        }
        sweepArc(level, true);
    }

    // ================================================================== whirlpool vortex
    private void telegraphVortex(ServerLevel level) {
        triggerAnim(UmrBlockbenchMob.ACTION, "vortex");
    }

    private void startVortex(ServerLevel level, int ticks, double radius, double pull) {
        vortexTicks = vortexMax = ticks;
        vortexCenter = position();
        vortexRadius = radius;
        vortexPull = pull;
        level.playSound(null, blockPosition(), vortexSound(), SoundSource.HOSTILE, 2.8F, 0.9F);
        if (pendingAttack == Attack.NONE && !"vortex".equals(lastClip)) {
            triggerAnim(UmrBlockbenchMob.ACTION, "vortex");
        }
    }

    private String lastClip = "";

    private void tickVortex(ServerLevel level) {
        if (vortexTicks <= 0) {
            return;
        }
        vortexTicks--;
        if (vortexTicks % 2 == 0) {
            spiral(level, vortexCenter, vortexRadius * 0.8D, 4);
        }
        if (vortexTicks > 0 && (vortexMax - vortexTicks) % 60 == 0) {
            level.playSound(null, BlockPos.containing(vortexCenter), vortexSound(), SoundSource.HOSTILE, 2.4F, 0.9F);
        }
        for (LivingEntity victim : victims(new AABB(vortexCenter, vortexCenter).inflate(vortexRadius, 6.0D, vortexRadius))) {
            if (!victim.isInWater()) {
                continue; // climbing out of the water escapes the whirlpool
            }
            Vec3 d = vortexCenter.add(0, 1.0D, 0).subtract(victim.position());
            double dist = d.multiply(1, 0, 1).length();
            if (dist > vortexRadius) {
                continue;
            }
            Vec3 radial = dist < 0.3D ? Vec3.ZERO : d.multiply(1, 0, 1).normalize().scale(vortexPull * (1.0D - 0.5D * dist / vortexRadius));
            Vec3 tangent = dist < 0.3D ? Vec3.ZERO : new Vec3(-d.z, 0, d.x).normalize().scale(vortexPull * 0.7D);
            victim.setDeltaMovement(victim.getDeltaMovement().add(radial).add(tangent).add(0, Mth.clamp(d.y, -1, 1) * vortexPull * 0.5D, 0));
            victim.hurtMarked = true;
            if (dist < 3.5D && vortexTicks % 15 == 0) {
                strike(victim, 3.0F); // the beak grinds in the eye of the whirlpool
            }
        }
    }

    private void spiral(ServerLevel level, Vec3 centre, double radius, int arms) {
        double spin = tickCount * 0.35D;
        for (int arm = 0; arm < arms; arm++) {
            for (int k = 1; k <= 10; k++) {
                double r = radius * k / 10.0D;
                double a = spin + arm * 2 * Math.PI / arms + k * 0.35D;
                double x = centre.x + Math.cos(a) * r;
                double z = centre.z + Math.sin(a) * r;
                level.sendParticles(ParticleTypes.BUBBLE, x, centre.y + 0.6D + k * 0.15D, z, 3, 0.15D, 0.25D, 0.15D, 0.0D);
                if (k % 3 == 0) {
                    level.sendParticles(ParticleTypes.BUBBLE_COLUMN_UP, x, centre.y + 0.5D, z, 1, 0.1D, 0.1D, 0.1D, 0.02D);
                }
            }
        }
        level.sendParticles(ParticleTypes.BUBBLE_COLUMN_UP, centre.x, centre.y + 0.5D, centre.z, 3, 0.5D, 0.5D, 0.5D, 0.05D);
    }

    // ================================================================== ink abyss (darkness field, ambush rams)
    private void telegraphAbyss(ServerLevel level) {
        triggerAnim(UmrBlockbenchMob.ACTION, "abyss");
        level.sendParticles(ParticleTypes.SQUID_INK, getX(), getY(0.5D), getZ(), 40, 1.5D, 1.0D, 1.5D, 0.02D);
    }

    private void startAbyss(ServerLevel level) {
        abyssTicks = 160;
        abyssCenter = position();
        level.playSound(null, blockPosition(), ModSounds.GIANT_SQUID_ABYSS.get(), SoundSource.HOSTILE, 2.8F, 0.8F);
        movePoint = abyssCenter;
        setMove(Move.RETREAT, 20);
        attackCooldown = 20; // first ambush soon
    }

    private void tickAbyss(ServerLevel level) {
        if (abyssTicks <= 0) {
            return;
        }
        abyssTicks--;
        if (abyssTicks % 4 == 0) {
            level.sendParticles(ParticleTypes.SQUID_INK, abyssCenter.x, abyssCenter.y + 1.5D, abyssCenter.z, 45, 5.0D, 2.5D, 5.0D, 0.01D);
        }
        if (abyssTicks % 10 == 0) {
            for (LivingEntity victim : victims(new AABB(abyssCenter, abyssCenter).inflate(10.0D, 5.0D, 10.0D))) {
                if (victim.position().distanceTo(abyssCenter) <= 10.0D) {
                    victim.addEffect(new MobEffectInstance(MobEffects.BLINDNESS, 30, 0));
                    victim.addEffect(new MobEffectInstance(MobEffects.DARKNESS, 40, 0));
                }
            }
        }
        if (abyssTicks % 30 == 0 && telegraphTicks <= 0 && combatTarget != null && dashTicks <= 0
                && combatTarget.position().distanceTo(abyssCenter) <= 12.0D && distanceTo(combatTarget) >= 4.0D) {
            begin(level, combatTarget, Attack.DASH); // a ram out of the dark
        }
    }

    // ================================================================== surface breach
    private void telegraphBreach(ServerLevel level, LivingEntity target) {
        attackMark = target.position();
        triggerAnim(UmrBlockbenchMob.ACTION, "breach");
        level.playSound(null, BlockPos.containing(attackMark), currentSound(), SoundSource.HOSTILE, 1.8F, 0.8F);
    }

    private void startBreach(ServerLevel level) {
        Vec3 to = attackMark.add(0, 2.0D, 0).subtract(position());
        breachVelocity = new Vec3(to.x * 0.08D, Math.max(0.9D, to.y * 0.12D), to.z * 0.08D);
        breachTicks = 12;
        breachHit = false;
        airborneGrace = 40;
        hurtMarked = true;
        level.playSound(null, blockPosition(), breachSound(), SoundSource.HOSTILE, 2.6F, 0.9F);
    }

    private void tickBreach(LivingEntity target) {
        if (breachTicks <= 0) {
            return;
        }
        breachTicks--;
        if (!breachHit && getBoundingBox().inflate(0.5D).intersects(target.getBoundingBox())) {
            breachHit = true;
            target.stopRiding();
            strike(target, 10.0F);
            target.setDeltaMovement(target.getDeltaMovement().add(0, 1.1D, 0));
            target.hurtMarked = true;
        }
        if (level() instanceof ServerLevel level && !isInWater()) {
            level.sendParticles(ParticleTypes.SPLASH, getX(), getY(), getZ(), 20, 2.5D, 0.3D, 2.5D, 0.2D);
        }
    }

    // ================================================================== hooks for the glow squid
    protected void telegraphSpecial(ServerLevel level, Attack attack, LivingEntity target) {
    }

    protected void tickSpecialTelegraph(ServerLevel level, Attack attack, int ticksLeft) {
    }

    protected void executeSpecial(ServerLevel level, Attack attack, LivingEntity target) {
    }

    protected void tickSpecial(ServerLevel level) {
    }

    // ================================================================== damage, bars, persistence
    @Override
    public boolean hurt(DamageSource source, float amount) {
        if (transitionTicks > 0 && !source.is(net.minecraft.tags.DamageTypeTags.BYPASSES_INVULNERABILITY)) {
            if (level() instanceof ServerLevel level && source.getEntity() != null) {
                level.sendParticles(ParticleTypes.BUBBLE, getX(), getY(0.6D), getZ(), 10, 2.0D, 1.0D, 2.0D, 0.05D);
            }
            return false; // roaring: the mantle is armoured by the ink burst
        }
        if (exhaustedTicks > 0) {
            amount *= 1.3F; // exhausted after the maelstrom: the punish window
        }
        boolean hurt = super.hurt(source, amount);
        if (hurt && source.getEntity() instanceof Player player) {
            threat.merge(player.getUUID(), amount, Float::sum);
        }
        if (hurt && held != null) {
            holdDamage += amount;
            if (holdDamage >= escapeThreshold()) {
                releaseHeld(true);
            }
        }
        return hurt;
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
        releaseHeld(false);
        vortexTicks = 0;
        abyssTicks = 0;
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
        this.entityData.define(BOSS_PHASE, 0);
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

    /** Frenzy: the skin flushes dark red with a slow pulse (client side, from the synced phase). */
    @Override
    public int umrRenderTint(float partialTick) {
        if (phase() != Phase.FRENZY || isDeadOrDying()) {
            return 0xFFFFFFFF;
        }
        float pulse = 0.5F + 0.5F * Mth.sin((tickCount + partialTick) * 0.25F);
        int gb = (int) (200 + 30 * pulse);
        return 0xFF000000 | 0xFF << 16 | gb << 8 | gb;
    }

    @Override
    public void triggerAnim(@Nullable String controllerName, String animName) {
        // a hit during a telegraph, ram, roar or crush must not replace the clip with the short flinch
        if ("hurt".equals(animName) && (telegraphTicks > 0 || dashTicks > 0 || transitionTicks > 0 || held != null
                || breachTicks > 0 || vortexTicks > 0)) {
            return;
        }
        if (!"hurt".equals(animName)) {
            lastClip = animName;
        }
        UmrBlockbenchMob.super.triggerAnim(controllerName, animName);
    }

    // ---------------------------------------------------------------- development QA
    private static final org.slf4j.Logger QA_LOG = com.mojang.logging.LogUtils.getLogger();
    @Nullable
    private LivingEntity qaVictim;
    private String qaCase = "";
    private float qaHealthBefore;
    private int qaTicks;
    private Vec3 qaStart = Vec3.ZERO;
    @Nullable
    private Vec3 qaHome;
    private boolean qaBoss;
    private Vec3 qaVictimStart = Vec3.ZERO;

    @Override
    public boolean umrQaAction(String action) {
        if ("glow".equals(action)) {
            setGlowingVariant(true);
            return true;
        }
        if (action.startsWith("wait")) { // QA: keep the running ability going (wait_<name> captures)
            return true;
        }
        if (action.startsWith("qa_") && this.level() instanceof ServerLevel level) {
            qaCombatCase(level, action.substring(3));
            return true;
        }
        if (action.startsWith("boss_") && this.level() instanceof ServerLevel level) {
            return qaBossCase(level, action.substring(5));
        }
        return false;
    }

    /**
     * Boss QA (BlockbenchMobQa, AI off): a sturdy villager 7 blocks in front of the squid is the prey and
     * one ability runs on it with the real telegraph, clip, sound, particles and damage; the result is
     * logged as BBQA_SQUID_BOSS. Cases: slam, sweep, vortex, abyss, breach, grab (hunt: grab + crush),
     * dash, ink, current, phase2, phase3, desperation and the glow squid's lure and mines.
     */
    private boolean qaBossCase(ServerLevel level, String which) {
        if (qaHome == null) {
            qaHome = position();
        }
        qaFinishBoss();
        qaBoss = true;
        setMovementVector(0.0F, 0.0F, 0.0F); // the harness's walk leaves a vanilla swim vector behind
        net.minecraft.world.entity.npc.Villager villager = EntityType.VILLAGER.create(level);
        if (villager == null) {
            return false;
        }
        Vec3 forward = Vec3.directionFromRotation(0, getYRot());
        Vec3 at = qaHome.add(forward.scale("breach".equals(which) ? 0.0D : 7.0D)).add(0, "breach".equals(which) ? 6.5D : 0.5D, 0);
        villager.getAttribute(Attributes.MAX_HEALTH).setBaseValue(400.0D);
        villager.setHealth(400.0F);
        villager.moveTo(at.x, at.y, at.z, 0F, 0F);
        villager.setNoAi(true);
        villager.setNoGravity(true);
        level.addFreshEntity(villager);
        qaVictim = villager;
        qaCase = which;
        qaHealthBefore = villager.getHealth();
        qaVictimStart = villager.position();
        qaTicks = 90;
        combatTarget = villager;
        switch (which) {
            case "phase2" -> {
                setHealth(getMaxHealth() * 0.6F);
                phaseIndex = 1;
                entityData.set(BOSS_PHASE, 1);
                startTransition(level, false);
            }
            case "phase3" -> {
                setHealth(getMaxHealth() * 0.3F);
                phaseIndex = 2;
                entityData.set(BOSS_PHASE, 2);
                startTransition(level, false);
            }
            case "desperation" -> {
                setHealth(getMaxHealth() * 0.1F);
                phaseIndex = 2;
                entityData.set(BOSS_PHASE, 2);
                desperationUsed = true;
                startTransition(level, true);
                qaTicks = 200;
            }
            default -> {
                Attack attack;
                try {
                    attack = Attack.valueOf(which.toUpperCase(java.util.Locale.ROOT));
                } catch (IllegalArgumentException e) {
                    return false;
                }
                if (attack == Attack.GRAB && phaseIndex == 0) {
                    phaseIndex = 1; // show the crush follow-up
                    entityData.set(BOSS_PHASE, 1);
                }
                begin(level, villager, attack);
            }
        }
        return true;
    }

    private void qaBossTick(ServerLevel level) {
        bossEvent.setProgress(getHealth() / getMaxHealth());
        tickEffects(level);
        if (transitionTicks > 0) {
            tickTransition(level);
        }
        if (qaVictim != null) {
            tickDash(qaVictim);
            tickBreach(qaVictim);
            if (telegraphTicks > 0) {
                tickTelegraph(level, qaVictim);
            } else if (followUp != Attack.NONE && --followUpDelay <= 0) {
                Attack next = followUp;
                followUp = Attack.NONE;
                begin(level, qaVictim, next);
            }
        }
        if (--qaTicks <= 0) {
            qaFinishBoss();
        }
    }

    private void qaFinishBoss() {
        if (qaVictim != null) {
            QA_LOG.info("BBQA_SQUID_BOSS mob={} case={} phase={} damage={} victimMoved={} squidMoved={}", umrAssetId(), qaCase,
                    Phase.values()[phaseIndex], String.format(java.util.Locale.ROOT, "%.1f", qaHealthBefore - qaVictim.getHealth()),
                    String.format(java.util.Locale.ROOT, "%.1f", qaVictim.position().distanceTo(qaVictimStart)),
                    String.format(java.util.Locale.ROOT, "%.1f", qaHome == null ? 0 : position().distanceTo(qaHome)));
            qaVictim.discard();
            qaVictim = null;
        }
        qaBoss = false;
        cancelTelegraph();
        releaseHeld(false);
        followUp = Attack.NONE;
        vortexTicks = 0;
        abyssTicks = 0;
        dashTicks = 0;
        breachTicks = 0;
        transitionTicks = 0;
        qaResetSpecial();
        if (qaHome != null) {
            moveTo(qaHome.x, qaHome.y, qaHome.z, getYRot(), 0F);
            setDeltaMovement(Vec3.ZERO);
        }
    }

    protected void qaResetSpecial() {
    }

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
        tag.putInt(PHASE_KEY, phaseIndex);
        tag.putBoolean(DESPERATION_KEY, desperationUsed);
    }

    @Override
    public void readAdditionalSaveData(CompoundTag tag) {
        super.readAdditionalSaveData(tag);
        setGlowingVariant(tag.getBoolean(GLOWING_KEY));
        ruinEncounterKey = tag.getString(RUIN_ENCOUNTER_KEY);
        if (tag.contains(RUIN_ORIGIN_KEY)) {
            ruinOrigin = BlockPos.of(tag.getLong(RUIN_ORIGIN_KEY));
        }
        phaseIndex = Mth.clamp(tag.getInt(PHASE_KEY), 0, 2);
        entityData.set(BOSS_PHASE, phaseIndex);
        desperationUsed = tag.getBoolean(DESPERATION_KEY);
        refreshBossBar();
    }

    @Override
    public void setCustomName(@Nullable Component name) {
        super.setCustomName(name);
        refreshBossBar();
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

    @Override
    public String umrAssetId() {
        return "giant_squid";
    }

    @Override
    public String[] umrAbilityClips() {
        return new String[] {"grab", "ink", "slam", "sweep", "vortex", "abyss", "breach", "crush", "roar",
                "attack_fast", "grab_fast", "ink_fast", "slam_fast", "sweep_fast"};
    }

    @Override
    public boolean umrAutoAttackAnimation() {
        // the grab pull and the ram deal mobAttack damage: an auto "attack" would cut the grab/attack clips
        return false;
    }

    @Override
    public String umrLocomotionClip(boolean moving) {
        if (!isInWaterOrBubble() && !isDeadOrDying()) {
            return "flop"; // stranded: limp arms, the mantle heaves
        }
        // cruising and fleeing: mantle first ("walk"); hunting: arm crown first ("hunt"), see SquidHeading
        return moving ? (isAggressive() ? "hunt" : "walk") : "idle";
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
    protected SoundEvent getAmbientSound() {
        return ModSounds.GIANT_SQUID_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return ModSounds.GIANT_SQUID_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return ModSounds.GIANT_SQUID_DEATH.get();
    }

    @Override
    protected SoundEvent getSquirtSound() {
        return ModSounds.GIANT_SQUID_INK.get();
    }
}
