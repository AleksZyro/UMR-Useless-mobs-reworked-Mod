package com.Momik.usless_mobs.entity;

import software.bernie.geckolib.core.animatable.instance.AnimatableInstanceCache;
import software.bernie.geckolib.core.animation.RawAnimation;
import software.bernie.geckolib.util.GeckoLibUtil;
import com.Momik.usless_mobs.entity.boss.BossDifficultyProfile;
import com.Momik.usless_mobs.event.RabbitTransformationHandler;
import com.Momik.usless_mobs.registry.ModEffects;
import com.Momik.usless_mobs.registry.ModSounds;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerBossEvent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.util.Mth;
import net.minecraft.world.BossEvent;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.AreaEffectCloud;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.goal.RangedAttackGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.animal.Rabbit;
import net.minecraft.world.entity.animal.Wolf;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.monster.Vex;
import net.minecraft.world.entity.monster.Witch;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.ThrownPotion;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.alchemy.PotionUtils;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3f;

import javax.annotation.Nullable;
import java.util.ArrayList;
import java.util.EnumMap;
import java.util.EnumSet;
import java.util.HashMap;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.UUID;

/**
 * Hexe des Lebens (UMR Repath boss; spawn and drops stay behind RepathGate/RepathContent).
 *
 * <p>Boss fight (01.12.2026): three phases by health with a telegraphed transition, a desperation
 * ritual, mid-range movement (strafe, retreat, blink out of corners, levitation in phase 3) and a
 * scheduler that runs one telegraphed ability at a time. Every ability has a visible and audible
 * telegraph and a counterplay; damage and cooldowns go through {@link BossDifficultyProfile}. The boss
 * never changes blocks (mobGriefing is respected by not griefing at all). All area effects look up
 * every player in range, so the fight works in multiplayer.</p>
 *
 * <ul>
 *   <li>Phase 1 "Kräuterhexe" (&gt; 66 %): potion barrage, hex circle, polymorph bolt, curse brew,
 *       rotten brew, scare pulse, life brew.</li>
 *   <li>Phase 2 "Wurzelzorn" (66-33 %): + cauldron rain, life drain, thorny root prison, mirror
 *       images, root spirits, rabbit hunt.</li>
 *   <li>Phase 3 "Hexensabbat" (&lt; 33 %): levitates; bigger volleys, more circles, faster telegraphs.
 *       At 15 % once: the ritual of life (break it with damage or suffer the life nova).</li>
 * </ul>
 */
public class WitchBossEntity extends Witch implements UmrBlockbenchMob {
    private final AnimatableInstanceCache geoCache = GeckoLibUtil.createInstanceCache(this);
    public static final String DECOY_KEY = "UmrWitchBossDecoy";
    public static final String DECOY_TICKS_KEY = "UmrWitchBossDecoyTicks";
    public static final String ROOT_SPIRIT_KEY = "UmrWitchBossRootSpirit";
    public static final String ROOT_SPIRIT_TICKS_KEY = "UmrWitchBossRootSpiritTicks";
    public static final String HUNT_HOUND_KEY = "UmrWitchBossHuntHound";
    public static final String HUNT_OWNER_KEY = "UmrWitchBossHuntOwner";
    public static final String HUNT_HOUND_TICKS_KEY = "UmrWitchBossHuntTicks";
    private static final String PHASE_KEY = "UmrWitchPhase";
    private static final String RITUAL_DONE_KEY = "UmrWitchRitualDone";

    private static final EntityDataAccessor<Integer> DATA_PHASE =
            SynchedEntityData.defineId(WitchBossEntity.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Byte> DATA_FLAGS =
            SynchedEntityData.defineId(WitchBossEntity.class, EntityDataSerializers.BYTE);
    private static final byte FLAG_LEVITATING = 1;
    private static final byte FLAG_ILLUSION = 2;

    /** Phase thresholds (health fraction) and the ritual threshold. */
    static final float PHASE2_AT = 0.66F;
    static final float PHASE3_AT = 0.33F;
    static final float RITUAL_AT = 0.15F;
    /** Telegraph length factor per phase (index = phase): later phases warn faster. */
    private static final float[] TELEGRAPH_SCALE = {1.0F, 1.0F, 0.75F, 0.55F};
    /** Mid-range band per phase: {min, max} distance she keeps to her target. */
    private static final double[][] RANGE_BAND = {{7, 12}, {7, 12}, {8, 13}, {9, 14}};

    private final ServerBossEvent bossEvent = new ServerBossEvent(
            Component.translatable("entity.usless_mobs.witch_boss"),
            BossEvent.BossBarColor.PURPLE,
            BossEvent.BossBarOverlay.PROGRESS);

    private enum Ability {
        NONE, BARRAGE, RAIN, HEX, POLYMORPH, DRAIN, ROOTS, MIRROR,
        CURSE, ROTTEN, PULSE, LIFE_BREW, SPIRITS, HUNT, RITUAL
    }

    // ---------------------------------------------------------------- fight state (server)
    private final EnumMap<Ability, Integer> cooldowns = new EnumMap<>(Ability.class);
    private Ability ability = Ability.NONE;
    private int abilityTick;
    private int telegraph;
    private int abilityEnd;
    @Nullable
    private LivingEntity abilityTarget;
    private final List<Vec3> marks = new ArrayList<>();
    private int globalCooldown = 60;
    private int throwCooldown = 50;
    private int transitionTicks;
    private int pendingPhase;
    /** Life brews drunk in the current phase: capped so a steady melee player is not out-healed (fight QA 01.12.2026). */
    private int lifeBrewsThisPhase;
    static final int LIFE_BREWS_PER_PHASE = 2;
    private boolean ritualDone;
    private float channelDamage;
    private int stunTicks;
    private int noLevitateTicks;
    private int blinkCooldown;
    private int corneredTicks;
    private Vec3 stuckCheckPos = Vec3.ZERO;
    private int stuckCheckTick;
    private boolean wantsToMove;
    private int strafeDir = 1;
    private int strafeSwap = 80;
    private int repathTicks;
    private final List<HexZone> hexZones = new ArrayList<>();
    private final List<Bolt> bolts = new ArrayList<>();
    private final Map<UUID, Rooted> rooted = new HashMap<>();
    private final List<UUID> illusions = new ArrayList<>();
    // illusion state
    @Nullable
    private UUID illusionOwner;
    private int illusionTicks;
    private int illusionMimic = 40;

    private int huntTicks;
    private UUID huntTargetId;
    private int dodgeCooldown = 120;
    /**
     * Ticks until the gulp of the life brew. The "brew" clip (1.2 s, after the action controller's 2-tick
     * blend) lifts the flask to the mouth by 0.5 s and drinks until 0.9 s; the drink sound starts at tick 11
     * (clip 0.45 s), so its first swallow lands as the flask reaches the lips and the last one before 0.9 s.
     */
    private static final int DRINK_SOUND_DELAY = 11;
    private int drinkSoundTicks;
    // development QA (BlockbenchMobQa): abilities are started by hand against a villager
    private boolean qaMode;
    @Nullable
    private LivingEntity qaVictim;
    private static final org.slf4j.Logger QA_LOG = com.mojang.logging.LogUtils.getLogger();

    public WitchBossEntity(EntityType<? extends Witch> entityType, Level level) {
        super(entityType, level);
        this.xpReward = 80;
        this.setPersistenceRequired();
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Monster.createMonsterAttributes()
                .add(Attributes.MAX_HEALTH, 240.0D)
                .add(Attributes.ARMOR, 4.0D)
                .add(Attributes.MOVEMENT_SPEED, 0.31D)
                .add(Attributes.ATTACK_DAMAGE, 6.0D)
                .add(Attributes.FOLLOW_RANGE, 42.0D)
                .add(Attributes.KNOCKBACK_RESISTANCE, 0.45D);
    }

    private BossDifficultyProfile difficultyProfile() {
        return BossDifficultyProfile.forDifficulty(this.level().getDifficulty());
    }

    // ---------------------------------------------------------------- synced state
    @Override
    protected void defineSynchedData() {
        super.defineSynchedData();
        this.entityData.define(DATA_PHASE, 1);
        this.entityData.define(DATA_FLAGS, (byte) 0);
    }

    public int phase() {
        return this.entityData.get(DATA_PHASE);
    }

    private void setFlag(byte flag, boolean on) {
        byte flags = this.entityData.get(DATA_FLAGS);
        this.entityData.set(DATA_FLAGS, (byte) (on ? flags | flag : flags & ~flag));
    }

    public boolean isLevitating() {
        return (this.entityData.get(DATA_FLAGS) & FLAG_LEVITATING) != 0;
    }

    public boolean isIllusion() {
        return (this.entityData.get(DATA_FLAGS) & FLAG_ILLUSION) != 0;
    }

    @Override
    protected void registerGoals() {
        super.registerGoals(); // keeps the witch's raid/target goals her aiStep relies on
        // her own movement replaces the vanilla "walk up to 10 blocks and stand" ranged goal
        this.goalSelector.removeAllGoals(goal -> goal instanceof RangedAttackGoal || goal instanceof WaterAvoidingRandomStrollGoal);
        this.goalSelector.addGoal(2, new BossMovementGoal());
        this.goalSelector.addGoal(5, new WaterAvoidingRandomStrollGoal(this, 0.8D));
    }

    // ---------------------------------------------------------------- tick
    @Override
    public void aiStep() {
        super.aiStep();
        tickLevitationPhysics();
        if (this.level().isClientSide) {
            return;
        }
        blockVanillaHealingDrink();
        if (isIllusion()) {
            tickIllusion();
            return;
        }
        if (this.tickCount % 20 == 1) {
            syncDifficultyAttackDamage();
        }
        bossEvent.setProgress(Math.max(0.0F, this.getHealth() / this.getMaxHealth()));
        tickCooldowns();
        tickDrinkSound();
        tickRabbitHunt();
        tickHexZones();
        tickBolts();
        tickRooted();
        tickAura();
        if (!this.isAlive()) {
            return;
        }
        if (transitionTicks > 0) {
            tickTransition();
            return;
        }
        if (stunTicks > 0) {
            stunTicks--;
            if (this.tickCount % 4 == 0 && this.level() instanceof ServerLevel serverLevel) {
                serverLevel.sendParticles(ParticleTypes.CRIT, getX(), getY(1.15D), getZ(), 3, 0.3D, 0.1D, 0.3D, 0.0D);
            }
            return;
        }
        float health = this.getHealth() / this.getMaxHealth();
        int wanted = health > PHASE2_AT ? 1 : health > PHASE3_AT ? 2 : 3;
        if (wanted > phase() && !qaMode) {
            startTransition(wanted);
            return;
        }
        if (phase() >= 3 && !ritualDone && health < RITUAL_AT && ability != Ability.RITUAL && !qaMode) {
            startRitual();
        }
        if (ability != Ability.NONE) {
            tickAbility();
            return;
        }
        LivingEntity target = this.getTarget();
        if (qaMode || target == null || !target.isAlive()) {
            return;
        }
        if (globalCooldown > 0) {
            globalCooldown--;
        } else if (!chooseAbility(target)) {
            globalCooldown = 10;
        }
        if (ability == Ability.NONE && throwCooldown <= 0 && this.distanceToSqr(target) < 16.0D * 16.0D
                && this.hasLineOfSight(target)) {
            performRangedAttack(target, 1.0F);
            throwCooldown = difficultyProfile().cooldown(new int[] {50, 50, 42, 34}[phase()]);
        }
    }

    /** Vanilla Witch speed modifier while drinking (Witch.SPEED_MODIFIER_DRINKING_UUID is private). */
    private static final java.util.UUID VANILLA_DRINK_SPEED = java.util.UUID.fromString("5CD17E52-A79A-43D3-A529-90FDE04B181E");

    /**
     * The vanilla witch AI drinks a plain healing potion every ~2.5 s while hurt (about 1.5 HP/s). Fight QA
     * (01.12.2026) measured that this out-healed everything else she does and stalled the fight; her healing is
     * the telegraphed life brew (and curse / ritual) instead, so the vanilla healing drink is stopped as it starts.
     * Fire resistance, water breathing and the swiftness drink stay vanilla.
     */
    private void blockVanillaHealingDrink() {
        if (!this.isDrinkingPotion()
                || net.minecraft.world.item.alchemy.PotionUtils.getPotion(this.getMainHandItem()) != net.minecraft.world.item.alchemy.Potions.HEALING) {
            return;
        }
        this.setUsingItem(false);
        this.setItemSlot(net.minecraft.world.entity.EquipmentSlot.MAINHAND, net.minecraft.world.item.ItemStack.EMPTY);
        net.minecraft.world.entity.ai.attributes.AttributeInstance speed =
                this.getAttribute(net.minecraft.world.entity.ai.attributes.Attributes.MOVEMENT_SPEED);
        if (speed != null) {
            speed.removeModifier(VANILLA_DRINK_SPEED);
        }
    }

    private void tickCooldowns() {
        cooldowns.replaceAll((key, value) -> Math.max(0, value - 1));
        if (dodgeCooldown > 0) dodgeCooldown--;
        if (throwCooldown > 0) throwCooldown--;
        if (blinkCooldown > 0) blinkCooldown--;
        if (noLevitateTicks > 0) noLevitateTicks--;
        if (interruptCooldown > 0) interruptCooldown--;
        if (revealTicks > 0) revealTicks--;
    }

    /** At most one hound interruption per {@link #INTERRUPT_COOLDOWN}: a group cannot keep her from casting for good. */
    public static final int INTERRUPT_COOLDOWN = 200;
    public static final String DECOY_OWNER_KEY = "UmrWitchBossDecoyOwner";
    /** How long the decoys stand (5 s) and how long the attack window after spotting her lasts (1.5 s). */
    public static final int DECOY_TICKS = 100;
    public static final int REVEAL_TICKS = 30;
    private int interruptCooldown;
    private int revealTicks;

    /**
     * A hunt hound fell: if she is still preparing a spell (telegraph), it breaks off. Returns whether it did.
     */
    public boolean houndSlain() {
        if (interruptCooldown > 0 || ability == Ability.NONE || abilityTick >= telegraph) {
            return false;
        }
        cancelAbility("hurt");
        stunTicks = Math.max(stunTicks, 15);
        interruptCooldown = INTERRUPT_COOLDOWN;
        sound(ModSounds.WITCH_BOSS_SHRIEK.get(), 1.2F, 1.4F);
        return true;
    }

    public boolean isPreparingSpell() {
        return ability != Ability.NONE && abilityTick < telegraph;
    }

    /** Test hook: starts the telegraph of a spell against {@code target}. */
    public void beginTestSpell(LivingEntity target) {
        ability = Ability.BARRAGE;
        abilityTarget = target;
        abilityTick = 0;
        telegraph = 40;
        abilityEnd = 60;
    }

    public int revealTicks() {
        return revealTicks;
    }

    private boolean hasDecoys() {
        return !this.level().getEntitiesOfClass(Rabbit.class, this.getBoundingBox().inflate(24.0D),
                r -> r.isAlive() && r.getPersistentData().hasUUID(DECOY_OWNER_KEY)
                        && r.getPersistentData().getUUID(DECOY_OWNER_KEY).equals(this.getUUID())).isEmpty();
    }

    /** Whoever hits the real witch among her decoys pops them all and gets a short opening. */
    private void revealAmongDecoys() {
        if (!(this.level() instanceof ServerLevel level)) {
            return;
        }
        for (Rabbit decoy : level.getEntitiesOfClass(Rabbit.class, this.getBoundingBox().inflate(24.0D),
                r -> r.getPersistentData().hasUUID(DECOY_OWNER_KEY) && r.getPersistentData().getUUID(DECOY_OWNER_KEY).equals(this.getUUID()))) {
            level.sendParticles(ParticleTypes.POOF, decoy.getX(), decoy.getY(0.5D), decoy.getZ(), 12, 0.25D, 0.25D, 0.25D, 0.02D);
            decoy.discard();
        }
        this.removeEffect(MobEffects.INVISIBILITY);
        this.addEffect(new MobEffectInstance(MobEffects.GLOWING, 60, 0));
        cancelAbility("hurt");
        stunTicks = Math.max(stunTicks, REVEAL_TICKS);
        revealTicks = REVEAL_TICKS;
    }

    private boolean ready(Ability which) {
        return cooldowns.getOrDefault(which, 0) <= 0;
    }

    /** Telegraph ticks of an ability: shorter in later phases (easy keeps a little extra warning). */
    private int telegraphTicks(int base) {
        float scale = TELEGRAPH_SCALE[phase()] * (this.level().getDifficulty() == net.minecraft.world.Difficulty.EASY ? 1.2F : 1.0F);
        return Math.max(8, Mth.floor(base * scale));
    }

    // ---------------------------------------------------------------- ability scheduler
    private boolean chooseAbility(LivingEntity target) {
        int phase = phase();
        double distance = this.distanceTo(target);
        boolean sight = this.hasLineOfSight(target);
        boolean close = !victims(this.getBoundingBox().inflate(6.0D)).isEmpty();
        List<Ability> pool = new ArrayList<>();
        List<Integer> weights = new ArrayList<>();
        java.util.function.BiConsumer<Ability, Integer> offer = (a, w) -> {
            if (ready(a) && w > 0) {
                pool.add(a);
                weights.add(w);
            }
        };
        if (close) offer.accept(Ability.PULSE, 5);
        if (sight && distance < 22) offer.accept(Ability.BARRAGE, 3);
        if (distance < 24) offer.accept(Ability.HEX, 3);
        if (sight && distance < 20) offer.accept(Ability.POLYMORPH, 2);
        if (sight && distance < 12) offer.accept(Ability.CURSE, 2);
        if (distance < 16) offer.accept(Ability.ROTTEN, 2);
        if (this.getHealth() < this.getMaxHealth() * 0.82F && lifeBrewsThisPhase < LIFE_BREWS_PER_PHASE) offer.accept(Ability.LIFE_BREW, 2);
        if (phase >= 2) {
            if (distance < 24) offer.accept(Ability.RAIN, 3);
            if (sight && distance < 15) offer.accept(Ability.DRAIN, 2);
            if (distance < 20) offer.accept(Ability.ROOTS, 3);
            offer.accept(Ability.MIRROR, phase >= 3 ? 2 : 1);
            if (distance < 24) offer.accept(Ability.SPIRITS, 2);
            if (target instanceof ServerPlayer player && !RabbitTransformationHandler.isTransformed(player)
                    && huntTicks <= 0 && distance < 20) {
                offer.accept(Ability.HUNT, 1);
            }
        }
        int total = weights.stream().mapToInt(Integer::intValue).sum();
        if (total <= 0) {
            return false;
        }
        int roll = this.random.nextInt(total);
        for (int i = 0; i < pool.size(); i++) {
            roll -= weights.get(i);
            if (roll < 0) {
                startAbility(pool.get(i), target);
                return true;
            }
        }
        return false;
    }

    private void startAbility(Ability which, LivingEntity target) {
        if (!(this.level() instanceof ServerLevel level)) {
            return;
        }
        ability = which;
        abilityTarget = target;
        abilityTick = 0;
        marks.clear();
        channelDamage = 0.0F;
        BossDifficultyProfile profile = difficultyProfile();
        switch (which) {
            case BARRAGE -> {
                telegraph = telegraphTicks(24);
                abilityEnd = telegraph + 18;
                this.triggerAnim(ACTION, "barrage_charge");
                sound(ModSounds.WITCH_BOSS_BARRAGE.get(), 1.4F, 1.0F);
                cooldowns.put(which, difficultyProfile().cooldown(120));
            }
            case RAIN -> {
                telegraph = telegraphTicks(36);
                abilityEnd = telegraph + 22;
                marks.add(target.position());
                if (phase() >= 3) {
                    int extra = profile.rewardTier() >= 2 ? 2 : 1;
                    for (LivingEntity other : victims(this.getBoundingBox().inflate(20.0D))) {
                        if (extra <= 0) break;
                        if (other != target) {
                            marks.add(other.position());
                            extra--;
                        }
                    }
                }
                this.triggerAnim(ACTION, "rain_charge");
                sound(ModSounds.WITCH_BOSS_CAULDRON.get(), 1.8F, 1.0F);
                for (Vec3 mark : marks) {
                    level.playSound(null, mark.x, mark.y, mark.z, ModSounds.WITCH_BOSS_CAULDRON.get(), SoundSource.HOSTILE, 1.2F, 1.15F);
                }
                cooldowns.put(which, difficultyProfile().cooldown(200));
            }
            case HEX -> {
                telegraph = telegraphTicks(32);
                abilityEnd = telegraph + 12;
                double radius = new double[] {3.5D, 3.5D, 4.0D, 4.5D}[phase()];
                hexZones.add(new HexZone(groundAt(target.position()), radius, telegraph, 120));
                if (hexZones.size() > 2) hexZones.remove(0);
                this.triggerAnim(ACTION, "hex_charge");
                sound(ModSounds.WITCH_BOSS_HEX.get(), 1.5F, 1.0F);
                cooldowns.put(which, difficultyProfile().cooldown(160));
            }
            case POLYMORPH -> {
                telegraph = telegraphTicks(18);
                abilityEnd = telegraph + 8;
                this.triggerAnim(ACTION, "polymorph_charge");
                sound(ModSounds.WITCH_BOSS_POLYMORPH.get(), 1.3F, 1.0F);
                cooldowns.put(which, difficultyProfile().cooldown(220));
            }
            case DRAIN -> {
                telegraph = telegraphTicks(16);
                abilityEnd = telegraph + 50 + 12;
                this.triggerAnim(ACTION, "drain_charge");
                sound(ModSounds.WITCH_BOSS_DRAIN.get(), 1.6F, 1.0F);
                cooldowns.put(which, difficultyProfile().cooldown(240));
            }
            case ROOTS -> {
                telegraph = telegraphTicks(26);
                abilityEnd = telegraph + 14;
                marks.add(groundAt(target.position()));
                if (phase() >= 3) {
                    for (LivingEntity other : victims(this.getBoundingBox().inflate(20.0D))) {
                        if (other != target) {
                            marks.add(groundAt(other.position()));
                            break;
                        }
                    }
                }
                this.triggerAnim(ACTION, "roots_charge");
                for (Vec3 mark : marks) {
                    level.playSound(null, mark.x, mark.y, mark.z, ModSounds.WITCH_BOSS_ROOTS.get(), SoundSource.HOSTILE, 1.5F, 1.0F);
                }
                cooldowns.put(which, difficultyProfile().cooldown(220));
            }
            case MIRROR -> {
                telegraph = 10;
                abilityEnd = 22;
                this.triggerAnim(ACTION, "mirror");
                sound(ModSounds.WITCH_BOSS_MIRROR.get(), 1.4F, 1.0F);
                cooldowns.put(which, difficultyProfile().cooldown(phase() >= 3 ? 300 : 400));
            }
            case CURSE -> {
                telegraph = 8;
                abilityEnd = 20;
                this.triggerAnim(ACTION, "curse");
                cooldowns.put(which, difficultyProfile().cooldown(70));
            }
            case ROTTEN -> {
                telegraph = 4;
                abilityEnd = 14;
                this.triggerAnim(ACTION, "attack");
                cooldowns.put(which, difficultyProfile().cooldown(150));
            }
            case PULSE -> {
                // the crouch of the "pulse" clip is the warning: the scream lands at 0.3 s
                telegraph = 7;
                abilityEnd = 20;
                this.triggerAnim(ACTION, "pulse");
                cooldowns.put(which, difficultyProfile().cooldown(130));
            }
            case LIFE_BREW -> {
                telegraph = 25; // she backs off before she drinks
                abilityEnd = telegraph + 26;
                cooldowns.put(which, difficultyProfile().cooldown(185));
            }
            case SPIRITS -> {
                telegraph = 1;
                abilityEnd = 30;
                cooldowns.put(which, difficultyProfile().cooldown(190));
            }
            case HUNT -> {
                telegraph = 1;
                abilityEnd = 22;
                cooldowns.put(which, difficultyProfile().cooldown(340));
            }
            default -> {
            }
        }
        globalCooldown = profile.cooldown(new int[] {40, 40, 30, 22}[phase()]);
    }

    private void endAbility() {
        ability = Ability.NONE;
        abilityTarget = null;
        marks.clear();
    }

    /** Stops the running ability; a held charge pose is released with {@code clip} (or the hurt flinch). */
    private void cancelAbility(@Nullable String clip) {
        if (ability != Ability.NONE && abilityTick < abilityEnd) {
            this.triggerAnim(ACTION, clip == null ? "hurt" : clip);
        }
        endAbility();
    }

    private void tickAbility() {
        if (!(this.level() instanceof ServerLevel level)) {
            return;
        }
        LivingEntity target = abilityTarget;
        int t = abilityTick++;
        if (ability != Ability.RITUAL && (target == null || !target.isAlive() || target.isRemoved())) {
            cancelAbility(chargeRelease());
            return;
        }
        switch (ability) {
            case BARRAGE -> tickBarrage(level, target, t);
            case RAIN -> tickRain(level, t);
            case HEX -> {
                if (t == telegraph - 5) this.triggerAnim(ACTION, "hex_end");
            }
            case POLYMORPH -> tickPolymorph(level, target, t);
            case DRAIN -> tickDrain(level, target, t);
            case ROOTS -> tickRoots(level, t);
            case MIRROR -> {
                if (t == telegraph) castMirror(level, target);
            }
            case CURSE -> {
                if (t == telegraph && this.hasLineOfSight(target)) curseBrew(target);
            }
            case ROTTEN -> {
                if (t == telegraph) rottenBrew(target);
            }
            case PULSE -> {
                if (t == telegraph) scarePulse(target);
            }
            case LIFE_BREW -> {
                if (t == telegraph) lifeBrew();
            }
            case SPIRITS -> {
                if (t == telegraph) summonRootSpirits(target);
            }
            case HUNT -> {
                if (t == telegraph && target instanceof ServerPlayer player) startRabbitHunt(player);
            }
            case RITUAL -> tickRitual(level, t);
            default -> {
            }
        }
        if (ability != Ability.NONE && abilityTick >= abilityEnd) {
            if (ability == Ability.RITUAL) {
                finishRitual();
            }
            endAbility();
        }
    }

    @Nullable
    private String chargeRelease() {
        return switch (ability) {
            case BARRAGE -> "barrage_end";
            case RAIN -> "rain_end";
            case HEX -> "hex_end";
            case POLYMORPH -> "polymorph_end";
            case DRAIN -> "drain_end";
            case ROOTS -> "roots_end";
            default -> null;
        };
    }

    /** True while she stands still to cast (no strafing): the movement goal reads this. */
    private boolean rooted() {
        return transitionTicks > 0 || stunTicks > 0 || switch (ability) {
            case DRAIN, HEX, ROOTS, PULSE, RITUAL -> true;
            case RAIN -> abilityTick > 4;
            case LIFE_BREW -> abilityTick >= telegraph;
            default -> false;
        };
    }

    // ---------------------------------------------------------------- 1. potion barrage
    private int barrageCount() {
        BossDifficultyProfile profile = difficultyProfile();
        int count = phase() + 2 + (profile.rewardTier() - 1); // 3/4/5 on normal, one less on easy, one more on hard
        return Mth.clamp(count, 2, 6);
    }

    private void tickBarrage(ServerLevel level, LivingEntity target, int t) {
        if (t < telegraph && t % 2 == 0) {
            // the charge: brews fizz in her fists in the phase colour
            potionSparks(level, handPos(true), 3);
            potionSparks(level, handPos(false), 3);
        }
        if (t == telegraph) {
            this.triggerAnim(ACTION, "barrage_end");
        }
        int count = barrageCount();
        for (int i = 0; i < count; i++) {
            // the "barrage_end" clip flings at 0.10..0.58 s; one potion per fling, spread over its swings
            int release = telegraph + 3 + Math.round(i * 9.6F / Math.max(1, count - 1));
            if (t == release) {
                float spread = count == 1 ? 0.0F : (i / (float) (count - 1) - 0.5F) * 2.0F * (14.0F + 3.0F * count);
                throwBrew(target, barrageBrew(i, count), spread, i % 2 == 0);
            }
        }
    }

    private ItemStack barrageBrew(int index, int count) {
        BossDifficultyProfile profile = difficultyProfile();
        List<MobEffectInstance> effects = new ArrayList<>();
        boolean harm = phase() >= 2 && index == count / 2 && profile.rewardTier() >= 1;
        switch (harm ? 3 : index % 3) {
            case 0 -> effects.add(new MobEffectInstance(MobEffects.POISON, 100, 0));
            case 1 -> effects.add(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 80, 1));
            case 2 -> effects.add(new MobEffectInstance(MobEffects.WEAKNESS, 100, 0));
            default -> effects.add(new MobEffectInstance(MobEffects.HARM, 1, 0));
        }
        return brewStack(effects, harm ? 0x4E0F1E : phaseColour());
    }

    private ItemStack brewStack(List<MobEffectInstance> effects, int colour) {
        ItemStack stack = new ItemStack(Items.SPLASH_POTION);
        PotionUtils.setCustomEffects(stack, effects);
        stack.getOrCreateTag().putInt("CustomPotionColor", colour);
        return stack;
    }

    private void throwBrew(LivingEntity target, ItemStack brew, float yawOffset, boolean rightHand) {
        ThrownPotion potion = new ThrownPotion(this.level(), this);
        potion.setItem(brew);
        Vec3 lead = target.getDeltaMovement();
        double dx = target.getX() + lead.x * 6.0D - this.getX();
        double dy = target.getEyeY() - 1.1D - this.getY();
        double dz = target.getZ() + lead.z * 6.0D - this.getZ();
        double flat = Math.sqrt(dx * dx + dz * dz);
        double rad = Math.toRadians(yawOffset);
        double rx = dx * Math.cos(rad) - dz * Math.sin(rad);
        double rz = dx * Math.sin(rad) + dz * Math.cos(rad);
        potion.setXRot(potion.getXRot() + 20.0F);
        potion.shoot(rx, dy + flat * 0.2D, rz, 0.8F, 2.0F);
        this.level().addFreshEntity(potion);
        this.level().playSound(null, this.getX(), this.getY(), this.getZ(), ModSounds.WITCH_BOSS_THROW.get(),
                SoundSource.HOSTILE, 0.9F, 0.9F + this.random.nextFloat() * 0.25F);
        qaLog("barrage_throw", target, "yaw=" + Math.round(yawOffset) + " hand=" + (rightHand ? "right" : "left"));
    }

    // ---------------------------------------------------------------- 2. cauldron rain
    private void tickRain(ServerLevel level, int t) {
        if (t < telegraph && t % 3 == 0) {
            for (Vec3 mark : marks) {
                ring(level, mark.add(0, 0.15D, 0), 4.0D, 28, dust(1.4F), 1.0F);
                // a brewing cloud gathers where the potions will fall from
                Vec3 sky = dropPoint(mark);
                level.sendParticles(ParticleTypes.LARGE_SMOKE, sky.x, sky.y, sky.z, 6, 2.2D, 0.25D, 2.2D, 0.0D);
                level.sendParticles(ParticleTypes.WITCH, sky.x, sky.y, sky.z, 8, 2.2D, 0.25D, 2.2D, 0.0D);
                level.sendParticles(ParticleTypes.BUBBLE_POP, mark.x, mark.y + 0.2D, mark.z, 5, 2.0D, 0.05D, 2.0D, 0.01D);
            }
        }
        if (t == telegraph - 4) {
            this.triggerAnim(ACTION, "rain_end");
        }
        int perCircle = (phase() >= 3 ? 9 : 6) + (difficultyProfile().rewardTier() >= 2 ? 2 : 0);
        int harmful = difficultyProfile().rewardTier() == 0 ? 0 : (phase() >= 3 ? 2 : 1) + (difficultyProfile().rewardTier() >= 2 ? 1 : 0);
        if (t == telegraph) {
            for (Vec3 mark : marks) {
                level.playSound(null, mark.x, mark.y, mark.z, ModSounds.WITCH_BOSS_RAIN.get(), SoundSource.HOSTILE, 1.6F, 1.0F);
            }
        }
        if (t >= telegraph && t < telegraph + 10) {
            for (Vec3 mark : marks) {
                for (int n = 0; n < perCircle; n++) {
                    if (n * 10 / perCircle != t - telegraph) continue;
                    double a = this.random.nextDouble() * Math.PI * 2.0D;
                    double r = Math.sqrt(this.random.nextDouble()) * 3.6D;
                    Vec3 drop = dropPoint(mark).add(Math.cos(a) * r, 0, Math.sin(a) * r);
                    ThrownPotion potion = new ThrownPotion(level, drop.x, drop.y, drop.z);
                    potion.setOwner(this);
                    List<MobEffectInstance> effects = new ArrayList<>();
                    if (n < harmful) {
                        effects.add(new MobEffectInstance(MobEffects.HARM, 1, 0));
                    } else {
                        effects.add(switch (n % 3) {
                            case 0 -> new MobEffectInstance(MobEffects.POISON, 90, 1);
                            case 1 -> new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 70, 1);
                            default -> new MobEffectInstance(MobEffects.WEAKNESS, 100, 0);
                        });
                    }
                    potion.setItem(brewStack(effects, n < harmful ? 0x4E0F1E : phaseColour()));
                    potion.setDeltaMovement(0.0D, -0.35D, 0.0D);
                    level.addFreshEntity(potion);
                }
            }
            if (t == telegraph) {
                qaLog("rain", abilityTarget, "circles=" + marks.size() + " potions=" + perCircle + " harming=" + harmful);
            }
        }
    }

    /** Where the rain potions spawn: 8 blocks above the circle, or just under a ceiling. */
    private Vec3 dropPoint(Vec3 mark) {
        Vec3 from = mark.add(0, 1.0D, 0);
        HitResult hit = this.level().clip(new ClipContext(from, mark.add(0, 9.0D, 0), ClipContext.Block.COLLIDER,
                ClipContext.Fluid.NONE, this));
        double top = hit.getType() == HitResult.Type.MISS ? mark.y + 8.0D : hit.getLocation().y - 1.2D;
        return new Vec3(mark.x, Math.max(mark.y + 2.5D, top), mark.z);
    }

    // ---------------------------------------------------------------- 3. hex circle
    private static final class HexZone {
        final Vec3 centre;
        final double radius;
        final int telegraph;
        final int life;
        int age;

        HexZone(Vec3 centre, double radius, int telegraph, int life) {
            this.centre = centre;
            this.radius = radius;
            this.telegraph = telegraph;
            this.life = life;
        }
    }

    private void tickHexZones() {
        if (!(this.level() instanceof ServerLevel level) || hexZones.isEmpty()) {
            return;
        }
        Iterator<HexZone> it = hexZones.iterator();
        while (it.hasNext()) {
            HexZone zone = it.next();
            int age = zone.age++;
            if (age < zone.telegraph) {
                // the rune ring is drawn around the circle while she traces it, glyphs rise from the line
                if (age % 2 == 0) {
                    float drawn = (age + 1) / (float) zone.telegraph;
                    int points = 36;
                    for (int i = 0; i < points * drawn; i++) {
                        double a = Math.PI * 2.0D * i / points;
                        double x = zone.centre.x + Math.cos(a) * zone.radius;
                        double z = zone.centre.z + Math.sin(a) * zone.radius;
                        level.sendParticles(dust(1.2F), x, zone.centre.y + 0.1D, z, 1, 0, 0, 0, 0);
                    }
                    level.sendParticles(ParticleTypes.ENCHANT, zone.centre.x, zone.centre.y + 0.3D, zone.centre.z,
                            10, zone.radius * 0.6D, 0.1D, zone.radius * 0.6D, 0.4D);
                }
            } else if (age == zone.telegraph) {
                ring(level, zone.centre.add(0, 0.1D, 0), zone.radius, 48, dust(1.8F), 1.0F);
                level.sendParticles(ParticleTypes.WITCH, zone.centre.x, zone.centre.y + 0.4D, zone.centre.z,
                        60, zone.radius * 0.6D, 0.3D, zone.radius * 0.6D, 0.05D);
                level.playSound(null, zone.centre.x, zone.centre.y, zone.centre.z, ModSounds.WITCH_BOSS_HEX.get(),
                        SoundSource.HOSTILE, 1.4F, 0.7F);
            } else {
                if (age % 5 == 0) {
                    ring(level, zone.centre.add(0, 0.1D, 0), zone.radius, 30, dust(1.2F), 1.0F);
                    level.sendParticles(ParticleTypes.WITCH, zone.centre.x, zone.centre.y + 0.3D, zone.centre.z,
                            6, zone.radius * 0.5D, 0.15D, zone.radius * 0.5D, 0.01D);
                }
                if ((age - zone.telegraph) % 10 == 0) {
                    AABB box = new AABB(zone.centre, zone.centre).inflate(zone.radius, 2.0D, zone.radius);
                    for (LivingEntity victim : victims(box)) {
                        if (horizontalDistance(victim.position(), zone.centre) > zone.radius) continue;
                        victim.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 30, 1));
                        victim.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 30, 0));
                        if ((age - zone.telegraph) % 20 == 0) {
                            hurtVictim(victim, this.damageSources().indirectMagic(this, this), difficultyProfile().damage(1.5F), "hex");
                        }
                    }
                }
                if (age >= zone.telegraph + zone.life) {
                    it.remove();
                }
            }
        }
    }

    // ---------------------------------------------------------------- 4. polymorph bolt
    private static final class Bolt {
        Vec3 pos;
        Vec3 velocity;
        final LivingEntity target;
        int age;

        Bolt(Vec3 pos, Vec3 velocity, LivingEntity target) {
            this.pos = pos;
            this.velocity = velocity;
            this.target = target;
        }
    }

    private void tickPolymorph(ServerLevel level, LivingEntity target, int t) {
        if (t < telegraph && t % 2 == 0) {
            Vec3 hand = handPos(false);
            level.sendParticles(ParticleTypes.WITCH, hand.x, hand.y, hand.z, 3, 0.08D, 0.08D, 0.08D, 0.0D);
            level.sendParticles(dust(0.9F), hand.x, hand.y, hand.z, 2, 0.1D, 0.1D, 0.1D, 0.0D);
        }
        if (t == telegraph - 2) {
            this.triggerAnim(ACTION, "polymorph_end");
        }
        if (t == telegraph) {
            Vec3 hand = handPos(false);
            double speed = phase() >= 3 ? 0.65D : 0.5D;
            Vec3 aim = new Vec3(target.getX(), target.getY(0.5D), target.getZ()).subtract(hand).normalize().scale(speed);
            bolts.add(new Bolt(hand, aim, target));
            qaLog("polymorph_cast", target, "speed=" + speed);
        }
    }

    private void tickBolts() {
        if (!(this.level() instanceof ServerLevel level) || bolts.isEmpty()) {
            return;
        }
        Iterator<Bolt> it = bolts.iterator();
        while (it.hasNext()) {
            Bolt bolt = it.next();
            bolt.age++;
            if (bolt.target.isAlive()) {
                Vec3 want = new Vec3(bolt.target.getX(), bolt.target.getY(0.5D), bolt.target.getZ()).subtract(bolt.pos).normalize();
                double speed = bolt.velocity.length();
                bolt.velocity = bolt.velocity.normalize().scale(0.94D).add(want.scale(0.06D)).normalize().scale(speed);
            }
            Vec3 next = bolt.pos.add(bolt.velocity);
            HitResult wall = level.clip(new ClipContext(bolt.pos, next, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, this));
            LivingEntity hit = null;
            AABB sweep = new AABB(bolt.pos, next).inflate(0.35D);
            for (LivingEntity victim : victims(sweep)) {
                hit = victim;
                break;
            }
            level.sendParticles(ParticleTypes.WITCH, next.x, next.y, next.z, 2, 0.05D, 0.05D, 0.05D, 0.0D);
            level.sendParticles(dust(1.1F), next.x, next.y, next.z, 2, 0.06D, 0.06D, 0.06D, 0.0D);
            level.sendParticles(ParticleTypes.ENCHANT, next.x, next.y, next.z, 2, 0.1D, 0.1D, 0.1D, 0.2D);
            if (hit != null) {
                polymorphHit(level, hit);
                it.remove();
            } else if (wall.getType() != HitResult.Type.MISS || bolt.age > 70) {
                Vec3 at = wall.getType() != HitResult.Type.MISS ? wall.getLocation() : next;
                level.sendParticles(ParticleTypes.POOF, at.x, at.y, at.z, 10, 0.15D, 0.15D, 0.15D, 0.02D);
                qaLog("polymorph_fizzle", bolt.target, wall.getType() != HitResult.Type.MISS ? "wall" : "timeout");
                it.remove();
            } else {
                bolt.pos = next;
            }
        }
    }

    private void polymorphHit(ServerLevel level, LivingEntity victim) {
        int duration = new int[] {60, 60, 80, 100}[phase()];
        hurtVictim(victim, this.damageSources().indirectMagic(this, this), difficultyProfile().damage(2.0F), "polymorph");
        if (victim instanceof Player player) {
            if (!RabbitTransformationHandler.isTransformed(player)) {
                player.addEffect(new MobEffectInstance(ModEffects.RABBIT_FORM.get(), duration, 0, false, true, true));
                player.refreshDimensions();
            }
        } else {
            victim.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, duration, 1));
        }
        level.sendParticles(ParticleTypes.POOF, victim.getX(), victim.getY(0.5D), victim.getZ(), 30, 0.4D, 0.4D, 0.4D, 0.04D);
        level.sendParticles(ParticleTypes.WITCH, victim.getX(), victim.getY(0.5D), victim.getZ(), 20, 0.4D, 0.4D, 0.4D, 0.04D);
        level.playSound(null, victim.blockPosition(), ModSounds.WITCH_DECOY_AMBIENT.get(), SoundSource.HOSTILE, 1.2F, 1.0F);
        level.playSound(null, victim.blockPosition(), ModSounds.WITCH_BOSS_DODGE.get(), SoundSource.HOSTILE, 1.0F, 1.3F);
    }

    // ---------------------------------------------------------------- 5. life drain beam
    private void tickDrain(ServerLevel level, LivingEntity target, int t) {
        boolean inReach = this.distanceTo(target) <= 16.0D && this.hasLineOfSight(target);
        if (t % 2 == 0 && inReach) {
            beam(level, handPos(true).add(handPos(false)).scale(0.5D), target.getEyePosition().subtract(0, 0.3D, 0),
                    t < telegraph ? 0.6F : 1.3F, t < telegraph ? 0.25D : 0.4D);
        }
        int channel = t - telegraph;
        if (channel > 0 && channel <= 50 && channel % 10 == 0) {
            if (inReach) {
                float damage = difficultyProfile().damage(2.0F);
                if (hurtVictim(target, this.damageSources().indirectMagic(this, this), damage, "drain")) {
                    this.heal(damage * 1.25F);
                    level.sendParticles(ParticleTypes.HEART, getX(), getY(1.1D), getZ(), 1, 0.3D, 0.2D, 0.3D, 0.0D);
                }
            } else {
                qaLog("drain_miss", target, "lineOfSight=" + this.hasLineOfSight(target));
            }
        }
        if (channel == 50) {
            this.triggerAnim(ACTION, "drain_end");
        }
    }

    // ---------------------------------------------------------------- 6. thorny root prison
    private record Rooted(Vec3 centre, int until) {
    }

    private void tickRoots(ServerLevel level, int t) {
        if (t < telegraph && t % 2 == 0) {
            float progress = t / (float) telegraph;
            for (Vec3 mark : marks) {
                // the ground cracks in a closing ring; splinters and dirt jump out of it
                ring(level, mark.add(0, 0.05D, 0), 1.7D - 0.4D * progress, 16,
                        new BlockParticleOption(ParticleTypes.BLOCK, Blocks.ROOTED_DIRT.defaultBlockState()), 1.0F);
                level.sendParticles(net.mysith.registry.ModParticles.ROOT_SPLINTER.get(), mark.x, mark.y + 0.2D, mark.z,
                        4, 1.2D, 0.1D, 1.2D, 0.02D);
            }
        }
        if (t == telegraph - 2) {
            this.triggerAnim(ACTION, "roots_end");
        }
        if (t == telegraph) {
            int duration = phase() >= 3 ? 60 : 50;
            for (Vec3 mark : marks) {
                level.playSound(null, mark.x, mark.y, mark.z, ModSounds.WITCH_BOSS_ROOTS_SNAP.get(), SoundSource.HOSTILE, 1.6F, 1.0F);
                for (int i = 0; i < 12; i++) {
                    double a = Math.PI * 2.0D * i / 12;
                    for (double h = 0.0D; h < 2.2D; h += 0.35D) {
                        level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.MANGROVE_ROOTS.defaultBlockState()),
                                mark.x + Math.cos(a) * 0.9D, mark.y + h, mark.z + Math.sin(a) * 0.9D, 2, 0.05D, 0.05D, 0.05D, 0.0D);
                    }
                }
                AABB box = new AABB(mark, mark).inflate(1.6D, 2.0D, 1.6D);
                for (LivingEntity victim : victims(box)) {
                    if (horizontalDistance(victim.position(), mark) > 1.6D) continue;
                    rooted.put(victim.getUUID(), new Rooted(new Vec3(victim.getX(), victim.getY(), victim.getZ()), this.tickCount + duration));
                    victim.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, duration, 6, false, false, true));
                    hurtVictim(victim, this.damageSources().thorns(this), difficultyProfile().damage(3.0F), "roots_snap");
                }
            }
            if (rooted.isEmpty()) {
                qaLog("roots_dodged", abilityTarget, "marks=" + marks.size());
            }
        }
    }

    private void tickRooted() {
        if (!(this.level() instanceof ServerLevel level) || rooted.isEmpty()) {
            return;
        }
        Iterator<Map.Entry<UUID, Rooted>> it = rooted.entrySet().iterator();
        while (it.hasNext()) {
            Map.Entry<UUID, Rooted> entry = it.next();
            Entity entity = level.getEntity(entry.getKey());
            Rooted root = entry.getValue();
            if (!(entity instanceof LivingEntity victim) || !victim.isAlive() || this.tickCount >= root.until()) {
                if (entity != null) {
                    level.sendParticles(net.mysith.registry.ModParticles.ROOT_SPLINTER.get(), entity.getX(), entity.getY(0.3D),
                            entity.getZ(), 14, 0.4D, 0.3D, 0.4D, 0.05D);
                }
                it.remove();
                continue;
            }
            // the thorns hold: whoever slips more than half a block out of the cage is pulled back
            if (horizontalDistance(victim.position(), root.centre()) > 0.5D) {
                victim.teleportTo(root.centre().x, victim.getY(), root.centre().z);
            }
            int left = root.until() - this.tickCount;
            if (left % 20 == 0) {
                hurtVictim(victim, this.damageSources().thorns(this), difficultyProfile().damage(1.0F), "roots_thorns");
            }
            if (left % 4 == 0) {
                for (int i = 0; i < 6; i++) {
                    double a = Math.PI * 2.0D * i / 6 + this.tickCount * 0.1D;
                    level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.MANGROVE_ROOTS.defaultBlockState()),
                            root.centre().x + Math.cos(a) * 0.7D, victim.getY() + this.random.nextDouble() * 1.8D,
                            root.centre().z + Math.sin(a) * 0.7D, 1, 0.0D, 0.0D, 0.0D, 0.0D);
                }
            }
        }
    }

    // ---------------------------------------------------------------- 7. mirror images
    private void castMirror(ServerLevel level, LivingEntity target) {
        discardIllusions();
        int count = (phase() >= 3 ? 3 : 2) + (difficultyProfile().rewardTier() >= 2 ? 1 : 0);
        List<WitchBossEntity> spawned = new ArrayList<>();
        for (int i = 0; i < count; i++) {
            WitchBossEntity copy = com.Momik.usless_mobs.registry.ModEntities.WITCH_BOSS.get().create(level);
            if (copy == null) continue;
            double a = Math.PI * 2.0D * i / count + this.random.nextDouble() * 0.6D;
            double r = 4.0D + this.random.nextDouble() * 2.0D;
            copy.moveTo(this.getX(), this.getY(), this.getZ(), this.getYRot(), 0.0F);
            copy.makeIllusion(this);
            level.addFreshEntity(copy);
            if (!copy.randomTeleport(this.getX() + Math.cos(a) * r, this.getY() + 1.0D, this.getZ() + Math.sin(a) * r, false)) {
                copy.discard();
                continue;
            }
            copy.setTarget(target);
            illusions.add(copy.getUUID());
            spawned.add(copy);
            puff(level, copy.position());
        }
        puff(level, this.position());
        if (!spawned.isEmpty()) {
            // the swap: she takes one image's place and leaves it standing where she was
            WitchBossEntity swap = spawned.get(this.random.nextInt(spawned.size()));
            Vec3 mine = this.position();
            Vec3 theirs = swap.position();
            this.teleportTo(theirs.x, theirs.y, theirs.z);
            swap.teleportTo(mine.x, mine.y, mine.z);
            this.triggerAnim(ACTION, "blink");
        }
        qaLog("mirror", target, "illusions=" + spawned.size());
    }

    private void makeIllusion(WitchBossEntity owner) {
        setFlag(FLAG_ILLUSION, true);
        this.illusionOwner = owner.getUUID();
        this.illusionTicks = 200;
        this.xpReward = 0;
        this.entityData.set(DATA_PHASE, owner.phase());
        setFlag(FLAG_LEVITATING, owner.isLevitating());
        this.getAttribute(Attributes.MAX_HEALTH).setBaseValue(1.0D);
        this.setHealth(1.0F);
        if (owner.hasCustomName()) this.setCustomName(owner.getCustomName());
    }

    private void tickIllusion() {
        if (!(this.level() instanceof ServerLevel level)) {
            return;
        }
        Entity owner = illusionOwner == null ? null : level.getEntity(illusionOwner);
        if (--illusionTicks <= 0 || !(owner instanceof WitchBossEntity boss) || !boss.isAlive()) {
            popIllusion(null);
            return;
        }
        setFlag(FLAG_LEVITATING, boss.isLevitating());
        if (this.getTarget() == null) this.setTarget(boss.getTarget());
        if (--illusionMimic <= 0 && this.getTarget() != null) {
            // it mimics her throws: the arm and the sound, but no brew ever leaves its hand
            this.triggerAnim(ACTION, this.random.nextBoolean() ? "attack" : "curse");
            level.playSound(null, this.blockPosition(), ModSounds.WITCH_BOSS_THROW.get(), SoundSource.HOSTILE, 0.7F, 1.0F);
            illusionMimic = 40 + this.random.nextInt(30);
        }
    }

    private void popIllusion(@Nullable Entity attacker) {
        if (this.level() instanceof ServerLevel level) {
            puff(level, this.position());
            level.playSound(null, this.blockPosition(), ModSounds.WITCH_DECOY_DEATH.get(), SoundSource.HOSTILE, 1.0F, 0.8F);
            if (attacker instanceof LivingEntity living) {
                living.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 40, 0));
                level.playSound(null, this.blockPosition(), ModSounds.WITCH_BOSS_CACKLE.get(), SoundSource.HOSTILE, 0.8F, 1.3F);
            }
        }
        this.discard();
    }

    private void discardIllusions() {
        if (!(this.level() instanceof ServerLevel level)) {
            return;
        }
        for (UUID id : illusions) {
            if (level.getEntity(id) instanceof WitchBossEntity copy && copy.isIllusion()) {
                copy.popIllusion(null);
            }
        }
        illusions.clear();
    }

    // ---------------------------------------------------------------- phases and the ritual
    private void startTransition(int newPhase) {
        cancelAbility("phase");
        pendingPhase = newPhase;
        transitionTicks = 40;
        this.triggerAnim(ACTION, "phase");
        this.getNavigation().stop();
        sound(ModSounds.WITCH_BOSS_PHASE.get(), 2.2F, 1.0F);
        if (this.level() instanceof ServerLevel level) {
            level.sendParticles(ParticleTypes.WITCH, getX(), getY(1.0D), getZ(), 40, 0.5D, 0.8D, 0.5D, 0.05D);
        }
        qaLog("phase_start", null, "phase=" + newPhase);
    }

    private void tickTransition() {
        if (!(this.level() instanceof ServerLevel level)) {
            return;
        }
        int t = 40 - transitionTicks--;
        if (t < 11 && t % 2 == 0) {
            // she gathers: a swirl of the new colour is sucked into her
            float[] rgb = phaseRgb(pendingPhase);
            for (int i = 0; i < 8; i++) {
                double a = Math.PI * 2.0D * i / 8 + t * 0.3D;
                double r = 3.0D - t * 0.22D;
                level.sendParticles(new DustParticleOptions(new Vector3f(rgb[0], rgb[1], rgb[2]), 1.6F),
                        getX() + Math.cos(a) * r, getY(0.6D), getZ() + Math.sin(a) * r, 1, 0, 0, 0, 0);
            }
        }
        if (t == 11) {
            // the burst at 0.55 s of the "phase" clip: new colours, a shockwave that buys her space
            this.entityData.set(DATA_PHASE, pendingPhase);
            lifeBrewsThisPhase = 0;
            setFlag(FLAG_LEVITATING, pendingPhase >= 3);
            updateBossBar();
            ring(level, position().add(0, 0.2D, 0), 3.0D, 40, dust(2.0F), 1.0F);
            ring(level, position().add(0, 0.2D, 0), 5.5D, 56, dust(2.0F), 1.0F);
            level.sendParticles(phaseMote(), getX(), getY(1.0D), getZ(), 60, 1.2D, 1.0D, 1.2D, 0.1D);
            level.sendParticles(ParticleTypes.EXPLOSION, getX(), getY(0.5D), getZ(), 1, 0, 0, 0, 0);
            for (LivingEntity victim : victims(this.getBoundingBox().inflate(6.0D))) {
                Vec3 push = victim.position().subtract(position()).multiply(1, 0, 1).normalize().scale(1.1D).add(0, 0.45D, 0);
                victim.setDeltaMovement(victim.getDeltaMovement().add(push));
                victim.hurtMarked = true;
                hurtVictim(victim, this.damageSources().indirectMagic(this, this), difficultyProfile().damage(3.0F), "phase_shockwave");
            }
            for (Map.Entry<Ability, Integer> entry : cooldowns.entrySet()) {
                entry.setValue(Math.min(entry.getValue(), 60)); // the new phase opens with its new tricks
            }
            globalCooldown = 30;
            qaLog("phase_burst", null, "phase=" + pendingPhase);
        }
    }

    private void updateBossBar() {
        int phase = phase();
        bossEvent.setColor(phase >= 3 ? BossEvent.BossBarColor.RED : phase == 2 ? BossEvent.BossBarColor.GREEN : BossEvent.BossBarColor.PURPLE);
        bossEvent.setName(phase <= 1 ? this.getDisplayName()
                : Component.translatable("entity.usless_mobs.witch_boss.phase." + phase, this.getDisplayName()));
    }

    private float ritualBreakThreshold() {
        return this.getMaxHealth() * (0.09F + 0.03F * difficultyProfile().rewardTier());
    }

    private void startRitual() {
        cancelAbility("ritual_charge");
        ability = Ability.RITUAL;
        abilityTick = 0;
        telegraph = 120;
        abilityEnd = 140;
        channelDamage = 0.0F;
        abilityTarget = this.getTarget();
        setFlag(FLAG_LEVITATING, true);
        this.triggerAnim(ACTION, "ritual_charge");
        sound(ModSounds.WITCH_BOSS_RITUAL.get(), 2.4F, 1.0F);
        bossEvent.setDarkenScreen(true);
        bossEvent.setName(Component.translatable("entity.usless_mobs.witch_boss.ritual", this.getDisplayName()));
        qaLog("ritual_start", abilityTarget, "breakAt=" + Math.round(ritualBreakThreshold()));
    }

    private void tickRitual(ServerLevel level, int t) {
        if (t < telegraph) {
            if (t % 2 == 0) {
                for (int i = 0; i < 3; i++) {
                    double a = t * 0.25D + Math.PI * 2.0D * i / 3;
                    double r = 2.5D;
                    level.sendParticles(dust(1.6F), getX() + Math.cos(a) * r, getY() + 0.2D + (t % 40) * 0.06D,
                            getZ() + Math.sin(a) * r, 1, 0, 0, 0, 0);
                }
                level.sendParticles(phaseMote(), getX(), getY(1.0D), getZ(), 3, 0.6D, 0.6D, 0.6D, 0.02D);
            }
            if (t > 0 && t % 60 == 0) {
                sound(ModSounds.WITCH_BOSS_RITUAL.get(), 2.4F, 1.05F);
            }
            if (t >= 20 && t % 20 == 0) {
                // she draws life from everyone around her; hide behind a wall to stop the thread
                for (LivingEntity victim : victims(this.getBoundingBox().inflate(20.0D))) {
                    if (!this.hasLineOfSight(victim)) continue;
                    beam(level, position().add(0, 1.2D, 0), victim.getEyePosition().subtract(0, 0.3D, 0), 1.2F, 0.5D);
                    if (hurtVictim(victim, this.damageSources().indirectMagic(this, this), difficultyProfile().damage(1.5F), "ritual_drain")) {
                        this.heal(2.0F);
                    }
                }
            }
        }
        if (t == telegraph) {
            this.triggerAnim(ACTION, "ritual_end");
        }
        if (t == telegraph + 9) {
            lifeNova(level);
        }
    }

    private void lifeNova(ServerLevel level) {
        this.heal(this.getMaxHealth() * 0.15F);
        sound(ModSounds.WITCH_BOSS_NOVA.get(), 2.6F, 1.0F);
        level.sendParticles(ParticleTypes.EXPLOSION_EMITTER, getX(), getY(0.5D), getZ(), 1, 0, 0, 0, 0);
        for (double r = 2.0D; r <= 10.0D; r += 2.0D) {
            ring(level, position().add(0, 0.6D, 0), r, (int) (r * 10), dust(2.0F), 1.0F);
        }
        level.sendParticles(phaseMote(), getX(), getY(0.5D), getZ(), 120, 4.0D, 1.5D, 4.0D, 0.2D);
        for (LivingEntity victim : victims(this.getBoundingBox().inflate(10.0D))) {
            if (!this.hasLineOfSight(victim)) {
                qaLog("nova_blocked", victim, "behind cover");
                continue;
            }
            Vec3 push = victim.position().subtract(position()).multiply(1, 0, 1).normalize().scale(1.3D).add(0, 0.5D, 0);
            victim.setDeltaMovement(victim.getDeltaMovement().add(push));
            victim.hurtMarked = true;
            victim.addEffect(new MobEffectInstance(MobEffects.WITHER, 100, 0));
            hurtVictim(victim, this.damageSources().indirectMagic(this, this), difficultyProfile().damage(8.0F), "life_nova");
        }
    }

    private void finishRitual() {
        ritualDone = true;
        bossEvent.setDarkenScreen(false);
        updateBossBar();
    }

    private void breakRitual() {
        if (!(this.level() instanceof ServerLevel level)) {
            return;
        }
        this.triggerAnim(ACTION, "ritual_break_end");
        sound(ModSounds.WITCH_BOSS_SHRIEK.get(), 2.2F, 1.0F);
        level.sendParticles(ParticleTypes.POOF, getX(), getY(0.6D), getZ(), 40, 0.6D, 0.6D, 0.6D, 0.05D);
        level.sendParticles(ParticleTypes.CRIT, getX(), getY(1.0D), getZ(), 30, 0.5D, 0.5D, 0.5D, 0.2D);
        endAbility();
        finishRitual();
        stunTicks = 60;
        noLevitateTicks = 80; // she drops out of the air
        qaLog("ritual_broken", null, "damage=" + Math.round(channelDamage));
    }

    // ---------------------------------------------------------------- existing abilities (reworked timing)
    private void syncDifficultyAttackDamage() {
        var attackDamage = this.getAttribute(Attributes.ATTACK_DAMAGE);
        double scaledDamage = 6.0D * difficultyProfile().damageMultiplier();
        if (attackDamage != null && Math.abs(attackDamage.getBaseValue() - scaledDamage) > 0.001D) {
            attackDamage.setBaseValue(scaledDamage);
        }
    }

    private void tickDrinkSound() {
        if (drinkSoundTicks <= 0 || --drinkSoundTicks > 0 || !this.isAlive()) {
            return;
        }
        this.level().playSound(null, this.blockPosition(), ModSounds.WITCH_BOSS_DRINK.get(),
                SoundSource.HOSTILE, 1.0F, 1.0F);
    }

    private void startRabbitHunt(ServerPlayer player) {
        this.triggerAnim(UmrBlockbenchMob.ACTION, "curse");
        if (!(this.level() instanceof ServerLevel serverLevel)) {
            return;
        }
        BossDifficultyProfile profile = difficultyProfile();
        int duration = (7 + profile.rewardTier() * 2) * 20;
        // one hound in the early phases, at most two in the last (the profile's count is the upper limit)
        int houndCount = Math.min(profile.huntHoundCount(), phase() >= 2 ? 2 : 1);
        this.huntTicks = duration;
        this.huntTargetId = player.getUUID();

        player.addEffect(new MobEffectInstance(ModEffects.RABBIT_FORM.get(), duration, 0, false, true, true));
        player.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SPEED, duration, 1, false, false, true));
        player.addEffect(new MobEffectInstance(MobEffects.JUMP, duration, 1, false, false, true));
        player.refreshDimensions();

        for (int index = 0; index < houndCount; index++) {
            Wolf wolf = com.Momik.usless_mobs.registry.ModEntities.WITCH_HOUND.get().create(serverLevel);
            if (wolf == null) {
                continue;
            }
            double angle = Math.PI * 2.0D * index / houndCount;
            wolf.moveTo(this.getX() + Math.cos(angle) * 4.5D, this.getY(), this.getZ() + Math.sin(angle) * 4.5D,
                    this.random.nextFloat() * 360.0F, 0.0F);
            wolf.getPersistentData().putBoolean(HUNT_HOUND_KEY, true);
            wolf.getPersistentData().putUUID(HUNT_OWNER_KEY, this.getUUID());
            wolf.getPersistentData().putInt(HUNT_HOUND_TICKS_KEY, duration + 40);
            wolf.setCustomName(Component.translatable("entity.usless_mobs.witch_hound"));
            wolf.setTarget(player);
            wolf.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SPEED, duration, profile.rewardTier()));
            serverLevel.addFreshEntity(wolf);
        }

        serverLevel.sendParticles(ParticleTypes.POOF,
                player.getX(), player.getY(0.5D), player.getZ(), 42, 0.5D, 0.45D, 0.5D, 0.05D);
        serverLevel.sendParticles(ParticleTypes.WITCH,
                player.getX(), player.getY(0.5D), player.getZ(), 32, 0.6D, 0.5D, 0.6D, 0.04D);
        serverLevel.playSound(null, player.blockPosition(), ModSounds.WITCH_BOSS_CAST.get(),
                SoundSource.HOSTILE, 1.4F, 1.25F);
    }

    private void tickRabbitHunt() {
        if (this.huntTicks <= 0 || !(this.level() instanceof ServerLevel serverLevel)) {
            return;
        }
        this.huntTicks--;
        Player player = this.huntTargetId == null ? null : serverLevel.getPlayerByUUID(this.huntTargetId);
        if (player == null || !player.isAlive() || !RabbitTransformationHandler.isTransformed(player)) {
            finishRabbitHunt(player);
            return;
        }
        for (Wolf wolf : serverLevel.getEntitiesOfClass(Wolf.class, this.getBoundingBox().inflate(40.0D),
                candidate -> candidate.getPersistentData().getBoolean(HUNT_HOUND_KEY)
                        && candidate.getPersistentData().hasUUID(HUNT_OWNER_KEY)
                        && this.getUUID().equals(candidate.getPersistentData().getUUID(HUNT_OWNER_KEY)))) {
            wolf.setTarget(player);
        }
        if (this.huntTicks == 0) {
            finishRabbitHunt(player);
        }
    }

    private void finishRabbitHunt(Player player) {
        if (player != null) {
            RabbitTransformationHandler.clear(player);
        }
        if (this.level() instanceof ServerLevel serverLevel) {
            for (Wolf wolf : serverLevel.getEntitiesOfClass(Wolf.class, this.getBoundingBox().inflate(48.0D),
                    candidate -> candidate.getPersistentData().getBoolean(HUNT_HOUND_KEY)
                            && candidate.getPersistentData().hasUUID(HUNT_OWNER_KEY)
                            && this.getUUID().equals(candidate.getPersistentData().getUUID(HUNT_OWNER_KEY)))) {
                wolf.discard();
            }
        }
        this.huntTicks = 0;
        this.huntTargetId = null;
    }

    private void scarePulse(LivingEntity target) {
        if (!(this.level() instanceof ServerLevel serverLevel)) {
            return;
        }
        AABB area = this.getBoundingBox().inflate(8.0D);
        for (LivingEntity living : victims(area)) {
            living.addEffect(new MobEffectInstance(MobEffects.DARKNESS, 90, 0));
            living.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 120, 0));
            Vec3 push = living.position().subtract(position()).multiply(1, 0, 1).normalize().scale(0.9D).add(0, 0.35D, 0);
            living.setDeltaMovement(living.getDeltaMovement().add(push));
            living.hurtMarked = true;
            hurtVictim(living, this.damageSources().magic(), difficultyProfile().damage(4.5F), "scare_pulse");
        }
        serverLevel.sendParticles(ParticleTypes.SONIC_BOOM, target.getX(), target.getY(0.8D), target.getZ(), 1, 0.0D, 0.0D, 0.0D, 0.0D);
        ring(serverLevel, position().add(0, 0.8D, 0), 4.0D, 36, dust(1.6F), 1.0F);
        serverLevel.playSound(null, target.blockPosition(), ModSounds.WITCH_BOSS_CACKLE.get(), SoundSource.HOSTILE, 1.0F, 0.85F);
    }

    private void curseBrew(LivingEntity target) {
        target.addEffect(new MobEffectInstance(MobEffects.POISON, 7 * 20, 1));
        target.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 5 * 20, 1));
        hurtVictim(target, this.damageSources().magic(), difficultyProfile().damage(3.0F), "curse_brew");
        this.heal(this.getHealth() < this.getMaxHealth() * 0.5F ? 5.0F : 3.0F);
        if (this.level() instanceof ServerLevel serverLevel) {
            beam(serverLevel, handPos(false), target.getEyePosition(), 1.0F, 0.3D);
            serverLevel.sendParticles(ParticleTypes.WITCH, target.getX(), target.getY(0.8D), target.getZ(), 24, 0.35D, 0.35D, 0.35D, 0.05D);
            serverLevel.sendParticles(net.mysith.registry.ModParticles.MOSS_SPORE.get(), this.getX(), this.getY(1.0D), this.getZ(),
                    5, 0.25D, 0.35D, 0.25D, 0.02D);
        }
        this.level().playSound(null, this.blockPosition(), ModSounds.WITCH_BOSS_CAST.get(), SoundSource.HOSTILE, 0.9F, 1.1F);
    }

    private void rottenBrew(LivingEntity target) {
        if (!(this.level() instanceof ServerLevel serverLevel)) {
            return;
        }
        AreaEffectCloud cloud = new AreaEffectCloud(this.level(), target.getX(), target.getY(), target.getZ());
        cloud.setOwner(this);
        cloud.setRadius(3.0F);
        cloud.setRadiusPerTick(-0.015F);
        cloud.setDuration(90 + difficultyProfile().rewardTier() * 30);
        cloud.setWaitTime(18);
        cloud.setParticle(ParticleTypes.WITCH);
        cloud.addEffect(new MobEffectInstance(MobEffects.POISON, 80, 1));
        cloud.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 70, 1));
        cloud.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 80, 0));
        this.level().addFreshEntity(cloud);
        serverLevel.sendParticles(ParticleTypes.WITCH, target.getX(), target.getY(0.15D), target.getZ(), 42, 1.2D, 0.08D, 1.2D, 0.04D);
        this.level().playSound(null, this.blockPosition(), ModSounds.WITCH_BOSS_THROW.get(), SoundSource.HOSTILE, 0.9F, 0.95F);
        serverLevel.playSound(null, target.blockPosition(), ModSounds.WITCH_BOSS_BREW_BREAK.get(), SoundSource.HOSTILE, 1.0F, 0.85F);
    }

    private void lifeBrew() {
        this.triggerAnim(UmrBlockbenchMob.ACTION, "brew");
        if (!(this.level() instanceof ServerLevel serverLevel)) {
            return;
        }
        lifeBrewsThisPhase++;
        this.heal(6.0F + difficultyProfile().rewardTier() * 3.0F);
        this.addEffect(new MobEffectInstance(MobEffects.REGENERATION, 110, 1));
        this.addEffect(new MobEffectInstance(MobEffects.ABSORPTION, 140, 0));
        AABB area = this.getBoundingBox().inflate(5.0D);
        for (Vex spirit : this.level().getEntitiesOfClass(Vex.class, area,
                spirit -> spirit.isAlive() && spirit.getPersistentData().getBoolean(ROOT_SPIRIT_KEY))) {
            spirit.heal(4.0F);
            spirit.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE, 80, 0));
        }
        serverLevel.sendParticles(net.mysith.registry.ModParticles.MOSS_SPORE.get(), this.getX(), this.getY(1.0D), this.getZ(),
                16, 0.6D, 0.45D, 0.6D, 0.035D);
        serverLevel.sendParticles(ParticleTypes.WITCH, this.getX(), this.getY(0.45D), this.getZ(), 36, 1.0D, 0.25D, 1.0D, 0.035D);
        drinkSoundTicks = DRINK_SOUND_DELAY; // she gulps the brew down when the flask reaches her mouth
    }

    private void summonRootSpirits(LivingEntity target) {
        this.triggerAnim(UmrBlockbenchMob.ACTION, "summon");
        if (!(this.level() instanceof ServerLevel serverLevel)) {
            return;
        }
        int count = difficultyProfile().witchSpiritCount();
        for (int index = 0; index < count; index++) {
            Vex spirit = com.Momik.usless_mobs.registry.ModEntities.ROOT_SPIRIT.get().create(serverLevel);
            if (spirit == null) {
                continue;
            }
            double angle = (Math.PI * 2.0D / count) * index + this.random.nextDouble() * 0.4D;
            double x = this.getX() + Math.cos(angle) * 2.2D;
            double z = this.getZ() + Math.sin(angle) * 2.2D;
            spirit.moveTo(x, this.getY() + 0.35D, z, this.random.nextFloat() * 360.0F, 0.0F);
            spirit.setCustomName(Component.translatable("entity.usless_mobs.root_spirit"));
            spirit.getPersistentData().putBoolean(ROOT_SPIRIT_KEY, true);
            spirit.getPersistentData().putInt(ROOT_SPIRIT_TICKS_KEY, 20 * 18);
            spirit.setTarget(target);
            spirit.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE, 20 * 18, 0));
            serverLevel.addFreshEntity(spirit);
        }
        serverLevel.sendParticles(net.mysith.registry.ModParticles.MOSS_SPORE.get(), this.getX(), this.getY(0.6D), this.getZ(),
                48, 0.85D, 0.25D, 0.85D, 0.04D);
        serverLevel.playSound(null, this.blockPosition(), ModSounds.WITCH_BOSS_CAST.get(), SoundSource.HOSTILE, 1.0F, 0.65F);
    }

    /** The old hop away: a puff of smoke, a rabbit decoy where the attacker stands, a moment unseen. */
    private void rabbitDodge(LivingEntity target) {
        if (!(this.level() instanceof ServerLevel serverLevel)) {
            return;
        }
        Vec3 away = this.position().subtract(target.position()).multiply(1, 0, 1);
        if (away.lengthSqr() < 0.01D) {
            away = new Vec3(this.random.nextDouble() - 0.5D, 0.0D, this.random.nextDouble() - 0.5D);
        }
        away = away.normalize();
        // only to a free spot she could have stepped to: never through a wall or glass, never off a ledge
        // (fight QA 01.12.2026: an unchecked 4-block hop carried her through the arena wall and off the edge)
        Vec3 dest = null;
        Vec3[] directions = {away, away.yRot(0.8F), away.yRot(-0.8F)};
        search:
        for (double distance = 4.0D; distance >= 1.5D; distance -= 1.25D) {
            for (Vec3 direction : directions) {
                Vec3 candidate = this.position().add(direction.scale(distance));
                if (safeDodgeSpot(candidate)) {
                    dest = candidate;
                    break search;
                }
            }
        }
        if (dest != null) {
            this.teleportTo(dest.x, dest.y, dest.z);
        }
        this.addEffect(new MobEffectInstance(MobEffects.INVISIBILITY, 55, 0));
        this.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SPEED, 70, 2));

        // two decoys (three in the last phase) around the attacker for five seconds; their tell: a violet swirl
        // above the head (LivingMobReworkHandler.tickWitchDecoy). Hitting the real witch among them opens her up.
        int decoys = phase() >= 2 ? 3 : 2;
        for (int i = 0; i < decoys; i++) {
            Rabbit decoy = com.Momik.usless_mobs.registry.ModEntities.WITCH_DECOY.get().create(serverLevel);
            if (decoy == null) {
                continue;
            }
            double angle = Math.PI * 2.0D * i / decoys + this.random.nextDouble() * 0.5D;
            decoy.moveTo(target.getX() + Math.cos(angle) * 1.5D, target.getY(), target.getZ() + Math.sin(angle) * 1.5D,
                    this.random.nextFloat() * 360.0F, 0.0F);
            decoy.setCustomName(Component.translatable("entity.usless_mobs.witch_boss.decoy"));
            decoy.getPersistentData().putBoolean(DECOY_KEY, true);
            decoy.getPersistentData().putInt(DECOY_TICKS_KEY, DECOY_TICKS);
            decoy.getPersistentData().putUUID(DECOY_OWNER_KEY, this.getUUID());
            serverLevel.addFreshEntity(decoy);
        }
        serverLevel.sendParticles(ParticleTypes.POOF, this.getX(), this.getY(0.5D), this.getZ(), 28, 0.45D, 0.45D, 0.45D, 0.04D);
        serverLevel.playSound(null, this.blockPosition(), ModSounds.WITCH_BOSS_DODGE.get(), SoundSource.HOSTILE, 1.0F, 1.0F);
    }

    private boolean safeDodgeSpot(Vec3 candidate) {
        net.minecraft.world.phys.AABB box = this.getBoundingBox().move(candidate.subtract(this.position()));
        if (!this.level().noCollision(this, box)) {
            return false;
        }
        if (this.level().noCollision(this, box.expandTowards(0.0D, -3.0D, 0.0D))) {
            return false; // no ground within three blocks: a ledge
        }
        Vec3 eye = this.getEyePosition();
        Vec3 destEye = candidate.add(0.0D, this.getEyeHeight(), 0.0D);
        return this.level().clip(new net.minecraft.world.level.ClipContext(eye, destEye,
                net.minecraft.world.level.ClipContext.Block.COLLIDER, net.minecraft.world.level.ClipContext.Fluid.NONE, this))
                .getType() == net.minecraft.world.phys.HitResult.Type.MISS;
    }

    /** Blink: out of a corner (or when stuck) in a puff of smoke, to a spot 9-13 blocks from the target. */
    private boolean blink(@Nullable LivingEntity target) {
        if (!(this.level() instanceof ServerLevel level)) {
            return false;
        }
        Vec3 from = this.position();
        Vec3 anchor = target != null ? target.position() : from;
        for (int attempt = 0; attempt < 16; attempt++) {
            double a = this.random.nextDouble() * Math.PI * 2.0D;
            double r = 9.0D + this.random.nextDouble() * 4.0D;
            if (this.randomTeleport(anchor.x + Math.cos(a) * r, anchor.y + 3.0D, anchor.z + Math.sin(a) * r, false)) {
                // stay in the fight: in sight of the target and on (about) its level, never down a cliff or into a cave
                if (target != null && (!this.hasLineOfSight(target) || Math.abs(this.getY() - anchor.y) > 4.0D)) {
                    this.teleportTo(from.x, from.y, from.z);
                    continue;
                }
                puff(level, from);
                puff(level, this.position());
                level.playSound(null, from.x, from.y, from.z, ModSounds.WITCH_BOSS_DODGE.get(), SoundSource.HOSTILE, 1.2F, 0.9F);
                level.playSound(null, this.blockPosition(), ModSounds.WITCH_BOSS_DODGE.get(), SoundSource.HOSTILE, 1.0F, 1.1F);
                this.triggerAnim(ACTION, "blink");
                this.getNavigation().stop();
                blinkCooldown = 100;
                corneredTicks = 0;
                stuckCheckPos = this.position();
                qaLog("blink", target, String.format(java.util.Locale.ROOT, "moved=%.1f", from.distanceTo(this.position())));
                return true;
            }
        }
        return false;
    }

    // ---------------------------------------------------------------- movement
    /** Keeps mid range, strafes, retreats to brew, blinks out of corners; flies in phase 3. */
    private final class BossMovementGoal extends Goal {
        BossMovementGoal() {
            this.setFlags(EnumSet.of(Goal.Flag.MOVE));
        }

        @Override
        public boolean canUse() {
            LivingEntity target = getTarget();
            return target != null && target.isAlive();
        }

        @Override
        public boolean requiresUpdateEveryTick() {
            return true;
        }

        @Override
        public void stop() {
            getNavigation().stop();
            wantsToMove = false;
        }

        @Override
        public void tick() {
            LivingEntity target = getTarget();
            if (target == null) {
                return;
            }
            getLookControl().setLookAt(target, 30.0F, 30.0F);
            tickMovement(target);
        }
    }

    private void tickMovement(LivingEntity target) {
        if (!isIllusion() && rooted()) {
            this.getNavigation().stop();
            wantsToMove = false;
            return;
        }
        double distance = this.distanceTo(target);
        double[] band = RANGE_BAND[phase()];
        boolean retreatToBrew = ability == Ability.LIFE_BREW && abilityTick < telegraph;
        Vec3 toMe = this.position().subtract(target.position()).multiply(1, 0, 1);
        if (toMe.lengthSqr() < 0.01D) toMe = new Vec3(1, 0, 0);
        toMe = toMe.normalize();
        if (--strafeSwap <= 0 || this.horizontalCollision) {
            strafeDir = -strafeDir;
            strafeSwap = 60 + this.random.nextInt(40);
        }
        Vec3 goal;
        double speed;
        if (retreatToBrew || distance < band[0]) {
            goal = this.position().add(toMe.scale(6.0D)).add(toMe.yRot((float) Math.PI / 2 * strafeDir).scale(2.0D));
            speed = 1.15D;
        } else if (distance > band[1]) {
            goal = target.position().add(toMe.scale(band[1] - 1.0D));
            speed = 1.0D;
        } else {
            double keep = (band[0] + band[1]) * 0.5D;
            goal = target.position().add(toMe.yRot((float) Math.toRadians(28.0D * strafeDir)).scale(keep));
            speed = 0.9D;
        }
        wantsToMove = true;
        if (isLevitating() && !this.isNoAi()) {
            Vec3 delta = goal.subtract(this.position()).multiply(1, 0, 1);
            Vec3 push = delta.lengthSqr() > 0.04D ? delta.normalize().scale(0.035D * speed) : Vec3.ZERO;
            Vec3 v = this.getDeltaMovement();
            this.setDeltaMovement(Mth.clamp(v.x * 0.9D + push.x, -0.3D, 0.3D), v.y, Mth.clamp(v.z * 0.9D + push.z, -0.3D, 0.3D));
            this.getNavigation().stop();
        } else if (--repathTicks <= 0 || this.getNavigation().isDone()) {
            this.getNavigation().moveTo(goal.x, goal.y, goal.z, speed);
            repathTicks = 10;
        }
        if (isIllusion()) {
            return;
        }
        // cornered: a player keeps hugging her; stuck: she wants to move but does not get anywhere
        boolean crowded = !victims(this.getBoundingBox().inflate(3.5D)).isEmpty();
        corneredTicks = crowded ? corneredTicks + 1 : Math.max(0, corneredTicks - 2);
        if (this.tickCount - stuckCheckTick >= 40) {
            boolean stuck = wantsToMove && this.position().distanceTo(stuckCheckPos) < 0.4D && ability == Ability.NONE;
            stuckCheckPos = this.position();
            stuckCheckTick = this.tickCount;
            if (stuck && blinkCooldown <= 0) {
                blink(target);
                return;
            }
        }
        if (corneredTicks > 30 && blinkCooldown <= 0 && ability == Ability.NONE) {
            blink(target);
        }
    }

    /** Phase 3 (and the ritual): she floats 2.5 blocks over the ground (4 in the ritual), bobbing. */
    private void tickLevitationPhysics() {
        if (this.level().isClientSide) {
            return;
        }
        boolean fly = isLevitating() && noLevitateTicks <= 0 && this.isAlive();
        if (!fly) {
            if (this.isNoGravity() && !this.isNoAi()) {
                this.setNoGravity(false);
            } else if (this.isNoGravity() && this.isNoAi() && qaMode) {
                this.setNoGravity(false);
            }
            if (this.isNoAi() && qaMode && !this.onGround()) {
                Vec3 ground = groundAt(this.position());
                this.setPos(this.getX(), Math.max(ground.y, this.getY() - 0.25D), this.getZ());
            }
            return;
        }
        this.setNoGravity(true);
        this.fallDistance = 0.0F;
        double hover = ability == Ability.RITUAL ? 4.0D : 2.5D;
        Vec3 ground = groundAt(this.position());
        double want = ground.y + hover + Math.sin(this.tickCount * 0.08D) * 0.25D;
        HitResult ceiling = this.level().clip(new ClipContext(this.position().add(0, this.getBbHeight(), 0),
                this.position().add(0, this.getBbHeight() + hover + 1.0D, 0), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, this));
        if (ceiling.getType() != HitResult.Type.MISS) {
            want = Math.min(want, ceiling.getLocation().y - this.getBbHeight() - 0.3D);
        }
        double vy = Mth.clamp((want - this.getY()) * 0.15D, -0.2D, 0.2D);
        if (this.isNoAi()) {
            this.setPos(this.getX(), this.getY() + vy, this.getZ()); // QA: a NoAI mob does not travel
        } else {
            Vec3 v = this.getDeltaMovement();
            this.setDeltaMovement(v.x, vy, v.z);
        }
    }

    // ---------------------------------------------------------------- aura and helpers
    private void tickAura() {
        if (!(this.level() instanceof ServerLevel level) || this.tickCount % 4 != 0) {
            return;
        }
        // her brews breathe in the phase colour (the illusions have no aura: the tell for the swap)
        level.sendParticles(dust(0.8F), getX(), getY(0.55D), getZ(), 2, 0.35D, 0.3D, 0.35D, 0.0D);
        if (this.tickCount % 16 == 0) {
            level.sendParticles(phase() >= 2 ? phaseMote() : ParticleTypes.WITCH, getX(), getY(1.0D), getZ(), 8, 0.35D, 0.55D, 0.35D, 0.02D);
        }
        if (isLevitating() && this.tickCount % 8 == 0) {
            level.sendParticles(ParticleTypes.WITCH, getX(), getY() - 0.1D, getZ(), 4, 0.25D, 0.05D, 0.25D, 0.0D);
            level.sendParticles(dust(1.0F), getX(), getY() - 0.3D, getZ(), 3, 0.2D, 0.2D, 0.2D, 0.0D);
        }
    }

    private float[] phaseRgb(int phase) {
        return switch (phase) {
            case 2 -> new float[] {0.35F, 0.85F, 0.2F};
            case 3 -> new float[] {0.85F, 0.08F, 0.18F};
            default -> new float[] {0.62F, 0.25F, 1.0F};
        };
    }

    private int phaseColour() {
        float[] rgb = phaseRgb(phase());
        return ((int) (rgb[0] * 255) << 16) | ((int) (rgb[1] * 255) << 8) | (int) (rgb[2] * 255);
    }

    private DustParticleOptions dust(float size) {
        float[] rgb = phaseRgb(phase());
        return new DustParticleOptions(new Vector3f(rgb[0], rgb[1], rgb[2]), size);
    }

    private ParticleOptions phaseMote() {
        return switch (phase()) {
            case 2 -> net.mysith.registry.ModParticles.MOSS_SPORE.get();
            case 3 -> net.mysith.registry.ModParticles.CRIMSON_MOTE.get();
            default -> ParticleTypes.WITCH;
        };
    }

    private void potionSparks(ServerLevel level, Vec3 at, int count) {
        level.sendParticles(dust(0.9F), at.x, at.y, at.z, count, 0.12D, 0.12D, 0.12D, 0.0D);
        level.sendParticles(ParticleTypes.WITCH, at.x, at.y, at.z, 1, 0.1D, 0.1D, 0.1D, 0.0D);
    }

    private void ring(ServerLevel level, Vec3 centre, double radius, int points, ParticleOptions particle, float jitter) {
        for (int i = 0; i < points; i++) {
            double a = Math.PI * 2.0D * i / points;
            level.sendParticles(particle, centre.x + Math.cos(a) * radius, centre.y, centre.z + Math.sin(a) * radius,
                    1, 0.03D * jitter, 0.02D, 0.03D * jitter, 0.0D);
        }
    }

    private void beam(ServerLevel level, Vec3 from, Vec3 to, float size, double step) {
        Vec3 line = to.subtract(from);
        double length = line.length();
        Vec3 dir = line.normalize();
        DustParticleOptions particle = dust(size);
        for (double d = 0.0D; d <= length; d += step) {
            Vec3 p = from.add(dir.scale(d));
            level.sendParticles(particle, p.x, p.y, p.z, 1, 0.02D, 0.02D, 0.02D, 0.0D);
        }
    }

    private void puff(ServerLevel level, Vec3 at) {
        level.sendParticles(ParticleTypes.LARGE_SMOKE, at.x, at.y + 1.0D, at.z, 24, 0.4D, 0.7D, 0.4D, 0.03D);
        level.sendParticles(ParticleTypes.POOF, at.x, at.y + 1.0D, at.z, 20, 0.4D, 0.7D, 0.4D, 0.04D);
        level.sendParticles(ParticleTypes.WITCH, at.x, at.y + 1.0D, at.z, 12, 0.4D, 0.7D, 0.4D, 0.02D);
    }

    private Vec3 handPos(boolean right) {
        double yaw = Math.toRadians(this.yBodyRot);
        double side = right ? -0.45D : 0.45D;
        double fx = -Math.sin(yaw) * 0.45D;
        double fz = Math.cos(yaw) * 0.45D;
        double sx = Math.cos(yaw) * side;
        double sz = Math.sin(yaw) * side;
        return new Vec3(getX() + fx + sx, getY(0.62D), getZ() + fz + sz);
    }

    private Vec3 groundAt(Vec3 at) {
        HitResult hit = this.level().clip(new ClipContext(at.add(0, 0.5D, 0), at.add(0, -10.0D, 0),
                ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, this));
        return hit.getType() == HitResult.Type.MISS ? at : hit.getLocation();
    }

    private static double horizontalDistance(Vec3 a, Vec3 b) {
        double dx = a.x - b.x;
        double dz = a.z - b.z;
        return Math.sqrt(dx * dx + dz * dz);
    }

    /** Everyone her area abilities hit: survival players in the box and her current target. */
    private List<LivingEntity> victims(AABB box) {
        LivingEntity target = this.getTarget();
        return this.level().getEntitiesOfClass(LivingEntity.class, box, living -> living.isAlive() && living != this
                && !(living instanceof WitchBossEntity)
                && (living instanceof Player player ? !player.isCreative() && !player.isSpectator() : living == target));
    }

    private boolean hurtVictim(LivingEntity victim, DamageSource source, float amount, String what) {
        float before = victim.getHealth();
        boolean hit = victim.hurt(source, amount);
        qaLog(what, victim, String.format(java.util.Locale.ROOT, "amount=%.1f dealt=%.1f", amount, before - victim.getHealth()));
        return hit;
    }

    private void sound(SoundEvent event, float volume, float pitch) {
        this.level().playSound(null, this.getX(), this.getY(), this.getZ(), event, SoundSource.HOSTILE, volume, pitch);
    }

    private void qaLog(String what, @Nullable LivingEntity victim, String detail) {
        if (qaMode) {
            QA_LOG.info("BBQA_WITCH {} phase={} victim={} {}", what, phase(),
                    victim == null ? "-" : EntityType.getKey(victim.getType()).getPath(), detail);
        }
    }

    // ---------------------------------------------------------------- damage, death, save
    @Override
    public boolean hurt(DamageSource source, float amount) {
        if (isIllusion()) {
            if (!this.level().isClientSide && !this.isRemoved()) {
                popIllusion(source.getEntity());
            }
            return false;
        }
        boolean forced = source.is(DamageTypeTags.BYPASSES_INVULNERABILITY);
        if (transitionTicks > 0 && !forced) {
            if (this.level() instanceof ServerLevel level) {
                level.sendParticles(dust(1.4F), getX(), getY(0.6D), getZ(), 12, 0.5D, 0.6D, 0.5D, 0.0D);
            }
            return false; // the transition burst is short and loud: wait for it
        }
        float scaled = stunTicks > 0 && ritualDone ? amount * 1.3F : amount;
        boolean spotted = !this.level().isClientSide && source.getEntity() instanceof Player && hasDecoys();
        boolean hurt = super.hurt(source, scaled);
        if (hurt && spotted && this.isAlive()) {
            revealAmongDecoys();
            return true;
        }
        if (hurt && !this.level().isClientSide && this.isAlive()) {
            if (ability == Ability.RITUAL) {
                channelDamage += scaled;
                if (channelDamage >= ritualBreakThreshold()) {
                    breakRitual();
                }
            } else if (ability == Ability.DRAIN && abilityTick > telegraph) {
                channelDamage += scaled;
                if (channelDamage >= 10.0F) {
                    cancelAbility("hurt");
                    stunTicks = 30;
                    sound(ModSounds.WITCH_BOSS_SHRIEK.get(), 1.6F, 1.2F);
                    qaLog("drain_interrupted", null, "damage=" + Math.round(channelDamage));
                }
            } else if (dodgeCooldown <= 25 && ability == Ability.NONE && source.getEntity() instanceof LivingEntity attacker) {
                rabbitDodge(attacker);
                dodgeCooldown = difficultyProfile().cooldown(115);
            }
        }
        return hurt;
    }

    @Override
    public boolean causeFallDamage(float distance, float multiplier, DamageSource source) {
        return false; // she flies and blinks; a boss does not die to her own levitation
    }

    @Override
    public void die(DamageSource source) {
        if (!isIllusion()) {
            finishRabbitHunt(this.huntTargetId != null && this.level() instanceof ServerLevel serverLevel
                    ? serverLevel.getPlayerByUUID(this.huntTargetId)
                    : null);
            discardIllusions();
            hexZones.clear();
            bolts.clear();
            rooted.clear();
            bossEvent.setDarkenScreen(false);
        }
        setFlag(FLAG_LEVITATING, false);
        this.setNoGravity(false);
        super.die(source);
    }

    @Override
    public void remove(RemovalReason reason) {
        if (!this.level().isClientSide && !isIllusion()) {
            if (this.huntTargetId != null && this.level() instanceof ServerLevel serverLevel) {
                finishRabbitHunt(serverLevel.getPlayerByUUID(this.huntTargetId));
            }
            discardIllusions();
            if (qaVictim != null) {
                qaVictim.discard();
            }
        }
        super.remove(reason);
    }

    @Override
    public boolean shouldBeSaved() {
        return !isIllusion() && super.shouldBeSaved();
    }

    @Override
    protected boolean shouldDropLoot() {
        return !isIllusion() && super.shouldDropLoot();
    }

    @Override
    public void addAdditionalSaveData(CompoundTag tag) {
        super.addAdditionalSaveData(tag);
        tag.putInt(PHASE_KEY, phase());
        tag.putBoolean(RITUAL_DONE_KEY, ritualDone);
    }

    @Override
    public void readAdditionalSaveData(CompoundTag tag) {
        super.readAdditionalSaveData(tag);
        if (tag.contains(PHASE_KEY)) {
            this.entityData.set(DATA_PHASE, Mth.clamp(tag.getInt(PHASE_KEY), 1, 3));
            setFlag(FLAG_LEVITATING, phase() >= 3);
        }
        ritualDone = tag.getBoolean(RITUAL_DONE_KEY);
        updateBossBar();
    }

    @Override
    public void startSeenByPlayer(ServerPlayer player) {
        super.startSeenByPlayer(player);
        if (!isIllusion()) {
            bossEvent.addPlayer(player);
        }
    }

    @Override
    public void stopSeenByPlayer(ServerPlayer player) {
        super.stopSeenByPlayer(player);
        bossEvent.removePlayer(player);
    }

    @Override
    protected void dropCustomDeathLoot(DamageSource damageSource, int looting, boolean recentlyHit) {
        if (isIllusion()) {
            return;
        }
        super.dropCustomDeathLoot(damageSource, looting, recentlyHit);
        int safeLooting = Math.min(5, Math.max(0, looting));
        int rewardTier = difficultyProfile().rewardTier();
        this.spawnAtLocation(new ItemStack(com.Momik.usless_mobs.registry.ModItems.POTION_OF_LIFE.get(), 1 + rewardTier));
        if (this.random.nextFloat() < Math.min(0.95F, 0.35F + rewardTier * 0.18F + safeLooting * 0.08F)) {
            this.spawnAtLocation(new ItemStack(com.Momik.usless_mobs.registry.ModItems.NATURE_CRYSTAL.get(), 1 + rewardTier / 2));
        }
    }

    @Override
    public void performRangedAttack(net.minecraft.world.entity.LivingEntity target, float velocity) {
        if (isIllusion()) {
            return;
        }
        super.performRangedAttack(target, velocity);
        this.triggerAnim(UmrBlockbenchMob.ACTION, "attack");
    }

    // ---------------------------------------------------------------- rendering contract
    @Override
    public String umrAssetId() {
        return "witch_boss";
    }

    @Override
    public String[] umrAbilityClips() {
        return new String[] {"pulse", "summon", "brew", "curse", "phase", "blink", "mirror",
                "barrage_charge", "barrage_end", "rain_charge", "rain_end", "hex_charge", "hex_end",
                "polymorph_charge", "polymorph_end", "drain_charge", "drain_end", "roots_charge", "roots_end",
                "ritual_charge", "ritual_end", "ritual_break_end"};
    }

    @Override
    public RawAnimation umrAbilityAnimation(String ability) {
        if (ability.endsWith("_charge")) {
            // the wind-up, then the charge pose loops for as long as the server's telegraph lasts
            String base = "animation.witch_boss." + ability.substring(0, ability.length() - "_charge".length());
            return RawAnimation.begin().thenPlay(base + "_intro").thenLoop(base + "_hold");
        }
        return UmrBlockbenchMob.super.umrAbilityAnimation(ability);
    }

    @Override
    public String umrLocomotionClip(boolean moving) {
        return isLevitating() ? "hover" : moving ? "walk" : "idle";
    }

    @Override
    public String umrTextureVariant() {
        int phase = phase();
        return phase >= 3 ? "_p3" : phase == 2 ? "_p2" : "";
    }

    @Override
    public int umrRenderTint(float partialTick) {
        // the mirror images are a shade see-through and cold: readable for an attentive player
        return isIllusion() ? 0xC8DCD2FF : 0xFFFFFFFF;
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return this.geoCache;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return ModSounds.WITCH_BOSS_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return ModSounds.WITCH_BOSS_DEATH.get();
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return ModSounds.WITCH_BOSS_CACKLE.get();
    }

    @Override
    public HeldItemAnchor umrHeldItemAnchor() {
        return HeldItemAnchor.fist("hand_right"); // the potion she drinks, in her right fist
    }

    // ---------------------------------------------------------------- development QA
    /**
     * BlockbenchMobQa actions: {@code qa_<ability>} starts that ability against a sturdy villager
     * (logged as BBQA_WITCH); {@code qa_phase2}/{@code qa_phase3} play the transition;
     * {@code qa_ritual} starts the ritual, {@code qa_breakritual} hits her past its break threshold.
     */
    @Override
    public boolean umrQaAction(String action) {
        if (!action.startsWith("qa_") || !(this.level() instanceof ServerLevel level)) {
            return false;
        }
        qaMode = true;
        String what = action.substring(3);
        LivingEntity victim = qaVictim(level);
        if (victim == null) {
            return true;
        }
        this.setTarget(victim);
        switch (what) {
            case "phase2", "phase3" -> {
                int phase = what.charAt(5) - '0';
                this.entityData.set(DATA_PHASE, phase - 1);
                this.setHealth(this.getMaxHealth() * (phase == 2 ? 0.6F : 0.3F));
                startTransition(phase);
            }
            case "ritual" -> {
                this.entityData.set(DATA_PHASE, 3);
                this.setHealth(this.getMaxHealth() * 0.14F);
                ritualDone = false;
                startRitual();
            }
            case "breakritual" -> {
                if (ability == Ability.RITUAL) {
                    this.hurt(this.damageSources().generic(), ritualBreakThreshold() + 1.0F);
                }
            }
            case "blink" -> blink(victim);
            default -> {
                Ability which;
                try {
                    which = Ability.valueOf(what.toUpperCase(java.util.Locale.ROOT));
                } catch (IllegalArgumentException unknown) {
                    return false;
                }
                cancelAbility(null);
                int needed = switch (which) {
                    case RAIN, DRAIN, ROOTS, MIRROR, SPIRITS -> 2;
                    default -> 1;
                };
                if (phase() < needed) {
                    this.entityData.set(DATA_PHASE, needed);
                    updateBossBar();
                }
                setFlag(FLAG_LEVITATING, phase() >= 3);
                startAbility(which, victim);
            }
        }
        return true;
    }

    @Nullable
    private LivingEntity qaVictim(ServerLevel level) {
        if (qaVictim != null && qaVictim.isAlive()) {
            qaVictim.setHealth(qaVictim.getMaxHealth());
            qaVictim.removeAllEffects();
            return qaVictim;
        }
        net.minecraft.world.entity.npc.Villager villager = EntityType.VILLAGER.create(level);
        if (villager == null) {
            return null;
        }
        villager.moveTo(this.getX() + 5.0D, this.getY(), this.getZ() + 1.0D, 90.0F, 0.0F);
        villager.setNoAi(true);
        villager.getAttribute(Attributes.MAX_HEALTH).setBaseValue(400.0D);
        villager.setHealth(400.0F);
        villager.setPersistenceRequired();
        level.addFreshEntity(villager);
        qaVictim = villager;
        return villager;
    }
}
