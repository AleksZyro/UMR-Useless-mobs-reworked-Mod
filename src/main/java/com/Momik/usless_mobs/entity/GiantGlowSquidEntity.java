package com.Momik.usless_mobs.entity;

import com.Momik.usless_mobs.Config;
import com.Momik.usless_mobs.registry.ModEntities;
import com.Momik.usless_mobs.registry.ModItems;
import com.Momik.usless_mobs.registry.ModSounds;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import javax.annotation.Nullable;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.BossEvent;
import net.minecraft.world.Difficulty;
import net.minecraft.world.DifficultyInstance;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.SpawnGroupData;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.animal.Squid;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.ServerLevelAccessor;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/**
 * Riesen-Leuchtkalmar (Giant Glow Squid): the bioluminescent deep-sea sibling of {@link GiantSquidEntity}.
 * It inherits the whole giant squid boss fight (movement, three phases, desperation, grab/crush, slam, sweep,
 * vortex, breach, ram) and replaces the ink with light, modelled on Taningia danae, which blinds prey with its
 * arm-tip photophores: the glow flash (luminous ink, Glowing, a short Blindness and Darkness), a flash
 * shockwave at every phase change, the luminous lure (whoever LOOKS at the squid is slowed and drawn in,
 * looking away breaks it) and bioluminescent mines instead of the ink abyss (glowing orbs that burst when
 * prey comes close). UMR core, no Repath needed.
 *
 * <p>Spawning: rare natural spawns in deep oceans and {@code usless_mobs:big_underwater_cave}
 * (biome modifier {@code giant_glow_squid_spawns}, rules in {@link #checkGiantGlowSquidSpawnRules});
 * structures call {@link #spawnNear(ServerLevel, BlockPos)} or list the entity in their spawn overrides.
 */
public class GiantGlowSquidEntity extends GiantSquidEntity {
    /** Entity events (client): the photophores flare during the flash telegraph and burn at the flash. */
    private static final byte CHARGE_EVENT = 110;
    private static final byte FLASH_EVENT = 111;
    private static final int CHARGE_TICKS = 26;
    private static final int FLASH_TICKS = 10;
    /** Next game time a natural spawn is allowed, per dimension (keeps the boss rare). */
    private static final Map<ResourceKey<Level>, Long> NEXT_NATURAL_SPAWN = new ConcurrentHashMap<>();

    private int chargeTicks;
    private int flashTicks;
    private int lureTicks;
    private final java.util.List<Mine> mines = new java.util.ArrayList<>();
    private static final int LURE_TICKS = 70;
    private static final int MINE_FUSE = 220;
    private static final int MINE_ARM = 20;
    private static final double MINE_TRIGGER = 1.8D;

    private static final class Mine {
        final Vec3 pos;
        int age;

        Mine(Vec3 pos) {
            this.pos = pos;
        }
    }

    public GiantGlowSquidEntity(EntityType<? extends Squid> type, Level level) {
        super(type, level);
        this.xpReward = 140;
        this.bossEvent.setName(Component.translatable("entity.usless_mobs.giant_glow_squid"));
        this.bossEvent.setColor(BossEvent.BossBarColor.BLUE); // vanilla's cyan-blue bar (there is no CYAN)
    }

    public static AttributeSupplier.Builder createAttributes() {
        // a slimmer hunter than the ruin giant: less health, a little faster
        return GiantSquidEntity.createAttributes()
                .add(Attributes.MAX_HEALTH, 300.0D)
                .add(Attributes.MOVEMENT_SPEED, 0.30D);
    }

    // ------------------------------------------------------------------ spawning
    /**
     * Natural spawn rule (registered in CommonModEvents): deep water only, peaceful never; natural and
     * chunk-generation spawns also need the config switch, the chance roll, no giant squid nearby and the
     * per-dimension cooldown. Spawn eggs, commands, spawners and structures only need the water.
     */
    public static boolean checkGiantGlowSquidSpawnRules(EntityType<GiantGlowSquidEntity> type, ServerLevelAccessor level,
                                                       MobSpawnType reason, BlockPos pos, RandomSource random) {
        if (level.getDifficulty() == Difficulty.PEACEFUL
                || !level.getFluidState(pos).is(FluidTags.WATER)
                || !level.getFluidState(pos.above(2)).is(FluidTags.WATER)) {
            return false;
        }
        if (reason != MobSpawnType.NATURAL && reason != MobSpawnType.CHUNK_GENERATION) {
            return true;
        }
        if (!Config.giantGlowSquidNaturalSpawns || pos.getY() > level.getSeaLevel() - 20
                || random.nextDouble() >= Config.giantGlowSquidSpawnChance) {
            return false;
        }
        ServerLevel server = level.getLevel();
        if (server.getGameTime() < NEXT_NATURAL_SPAWN.getOrDefault(server.dimension(), 0L)) {
            return false;
        }
        return noGiantSquidNear(level, pos, Config.giantGlowSquidExclusionRadius);
    }

    private static boolean noGiantSquidNear(ServerLevelAccessor level, BlockPos pos, int radius) {
        return level.getEntitiesOfClass(GiantSquidEntity.class, new AABB(pos).inflate(radius), GiantSquidEntity::isAlive)
                .isEmpty();
    }

    /**
     * For structures (leviathan and fish skeletons): spawns one Giant Glow Squid in water near
     * {@code origin} unless a giant squid already lives within {@code giantGlowSquid.exclusionRadius}.
     * The squid is persistent (a placed encounter). Returns null when nothing was spawned.
     */
    @Nullable
    public static GiantGlowSquidEntity spawnNear(ServerLevel level, BlockPos origin) {
        if (level.getDifficulty() == Difficulty.PEACEFUL
                || !noGiantSquidNear(level, origin, Config.giantGlowSquidExclusionRadius)) {
            return null;
        }
        BlockPos spot = null;
        for (int dy = 0; dy <= 12 && spot == null; dy++) {
            for (BlockPos candidate : new BlockPos[] {origin.above(dy), origin.below(dy)}) {
                if (level.getFluidState(candidate).is(FluidTags.WATER) && level.getFluidState(candidate.above(3)).is(FluidTags.WATER)) {
                    spot = candidate;
                    break;
                }
            }
        }
        if (spot == null) {
            return null;
        }
        GiantGlowSquidEntity squid = ModEntities.GIANT_GLOW_SQUID.get().create(level);
        if (squid == null) {
            return null;
        }
        squid.moveTo(spot.getX() + 0.5D, spot.getY() + 0.5D, spot.getZ() + 0.5D, level.random.nextFloat() * 360.0F, 0.0F);
        squid.finalizeSpawn(level, level.getCurrentDifficultyAt(spot), MobSpawnType.STRUCTURE, null, null);
        return level.addFreshEntity(squid) ? squid : null;
    }

    @Override
    protected boolean persistentByDefault() {
        return false; // natural spawns may despawn far from players; finalizeSpawn decides
    }

    @Override
    public SpawnGroupData finalizeSpawn(ServerLevelAccessor level, DifficultyInstance difficulty, MobSpawnType reason,
                                        @Nullable SpawnGroupData data, @Nullable CompoundTag tag) {
        SpawnGroupData result = super.finalizeSpawn(level, difficulty, reason, data, tag);
        setGlowingVariant(false); // its own entity and texture, not the giant squid's "_glow" variant
        if (reason == MobSpawnType.NATURAL || reason == MobSpawnType.CHUNK_GENERATION) {
            ServerLevel server = level.getLevel();
            NEXT_NATURAL_SPAWN.put(server.dimension(), server.getGameTime() + Config.giantGlowSquidSpawnCooldownTicks);
        } else {
            setPersistenceRequired(); // spawn egg, command, structure: a placed encounter stays
        }
        return result;
    }

    @Override
    public boolean removeWhenFarAway(double distanceToClosestPlayer) {
        return true; // only matters while not persistent (natural spawn nobody has fought yet)
    }

    @Override
    public boolean hurt(DamageSource source, float amount) {
        boolean hurt = super.hurt(source, amount);
        if (hurt && source.getEntity() instanceof Player) {
            setPersistenceRequired(); // a started fight never despawns
        }
        return hurt;
    }

    @Override
    protected void customServerAiStep() {
        super.customServerAiStep();
        if (isAggressive()) {
            this.noActionTime = 0; // hunting a player: no random despawn
        }
    }

    // ------------------------------------------------------------------ glow flash (replaces the ink cloud)
    @Override
    protected void telegraphInk(ServerLevel level) {
        super.telegraphInk(level); // "ink" clip: the mantle fills, the arm crown opens
        level.broadcastEntityEvent(this, CHARGE_EVENT);
        level.sendParticles(ParticleTypes.GLOW, getX(), getY(0.5D), getZ(), 40, 2.6D, 1.4D, 2.6D, 0.02D);
    }

    @Override
    protected void releaseInk(ServerLevel level) {
        level.playSound(null, blockPosition(), ModSounds.GIANT_GLOW_SQUID_FLASH.get(), SoundSource.HOSTILE, 2.4F, 1.0F);
        level.playSound(null, blockPosition(), ModSounds.GIANT_GLOW_SQUID_SQUIRT.get(), SoundSource.HOSTILE, 1.6F, 0.7F);
        level.broadcastEntityEvent(this, FLASH_EVENT);
        AABB area = getBoundingBox().inflate(10.0D, 6.0D, 10.0D);
        for (ServerPlayer player : level.getEntitiesOfClass(ServerPlayer.class, area,
                player -> !player.isCreative() && !player.isSpectator() && hasLineOfSight(player))) {
            // light, not ink: whoever saw the flash is blinded briefly and glows for the hunter
            player.addEffect(new MobEffectInstance(MobEffects.GLOWING, 200, 0));
            player.addEffect(new MobEffectInstance(MobEffects.BLINDNESS, 40, 0));
            player.addEffect(new MobEffectInstance(MobEffects.DARKNESS, 70, 0));
            player.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 40, 0));
        }
        level.sendParticles(ParticleTypes.FLASH, getX(), getY(0.6D), getZ(), 1, 0.0D, 0.0D, 0.0D, 0.0D);
        level.sendParticles(ParticleTypes.GLOW_SQUID_INK, getX(), getY(0.5D), getZ(), 180, 4.5D, 2.2D, 4.5D, 0.06D);
        level.sendParticles(ParticleTypes.GLOW, getX(), getY(0.5D), getZ(), 90, 5.0D, 2.5D, 5.0D, 0.04D);
    }

    @Override
    protected ParticleOptions getInkParticle() {
        return ParticleTypes.GLOW_SQUID_INK; // luminous ink when it flees after a hit
    }

    @Override
    public void handleEntityEvent(byte id) {
        if (id == CHARGE_EVENT) {
            chargeTicks = CHARGE_TICKS;
        } else if (id == FLASH_EVENT) {
            flashTicks = FLASH_TICKS;
            chargeTicks = 0;
        } else {
            super.handleEntityEvent(id);
        }
    }

    @Override
    public void aiStep() {
        super.aiStep();
        if (!this.level().isClientSide) {
            return;
        }
        if (chargeTicks > 0) {
            chargeTicks--;
        }
        if (flashTicks > 0) {
            flashTicks--;
        }
        if (isAlive() && this.random.nextFloat() < 0.4F) {
            // drifting bioluminescent motes around the mantle and the arm crown
            this.level().addParticle(ParticleTypes.GLOW, this.getRandomX(1.3D), this.getRandomY(), this.getRandomZ(1.3D),
                    0.0D, 0.015D, 0.0D);
        }
    }

    /** Photophore pulse: slow breathing glow, a fast flicker while the flash charges, full at the flash. */
    @Override
    public float umrGlowAlpha(float partialTick) {
        if (isDeadOrDying()) {
            return Math.max(0.0F, 0.8F - (this.deathTime + partialTick) / 30.0F);
        }
        float t = this.tickCount + partialTick;
        if (flashTicks > 0) {
            return 1.0F;
        }
        if (phase() == Phase.FRENZY) {
            return 0.75F + 0.25F * Mth.sin(t * 0.9F); // frenzy: the photophores flicker hard
        }
        if (chargeTicks > 0) {
            float build = 1.0F - chargeTicks / (float) CHARGE_TICKS;
            return 0.55F + 0.45F * (0.5F + 0.5F * Mth.sin(t * (0.5F + 1.3F * build)));
        }
        float breathe = 0.5F + 0.5F * Mth.sin(t * 0.12F);
        return (isAggressive() ? 0.6F : 0.4F) + 0.4F * breathe;
    }

    // ------------------------------------------------------------------ boss hooks: light instead of ink
    @Override
    protected BossEvent.BossBarColor phaseColor(Phase phase) {
        return switch (phase) {
            case STALKING -> BossEvent.BossBarColor.BLUE;
            case HUNT -> BossEvent.BossBarColor.GREEN;
            case FRENZY -> BossEvent.BossBarColor.WHITE;
        };
    }

    @Override
    protected void phaseBurst(ServerLevel level) {
        // the roar ends in a blinding flash shockwave instead of an ink burst
        level.broadcastEntityEvent(this, FLASH_EVENT);
        level.playSound(null, blockPosition(), ModSounds.GIANT_GLOW_SQUID_FLASH.get(), SoundSource.HOSTILE, 2.8F, 0.8F);
        shockwave(level, 10.0D, 1.4D);
        level.sendParticles(ParticleTypes.FLASH, getX(), getY(0.6D), getZ(), 1, 0.0D, 0.0D, 0.0D, 0.0D);
        level.sendParticles(ParticleTypes.GLOW_SQUID_INK, getX(), getY(0.5D), getZ(), 220, 5.0D, 2.5D, 5.0D, 0.1D);
        level.sendParticles(ParticleTypes.SONIC_BOOM, getX(), getY(0.5D), getZ(), 1, 0.0D, 0.0D, 0.0D, 0.0D);
        for (LivingEntity victim : victims(getBoundingBox().inflate(10.0D, 6.0D, 10.0D))) {
            victim.addEffect(new MobEffectInstance(MobEffects.GLOWING, 160, 0));
            victim.addEffect(new MobEffectInstance(MobEffects.BLINDNESS, 30, 0));
        }
    }

    @Override
    protected void fillAttackPool(Phase phase, Map<Attack, Integer> pool) {
        super.fillAttackPool(phase, pool);
        if (pool.remove(Attack.ABYSS) != null) {
            pool.put(Attack.MINES, 2);
        }
        pool.put(Attack.LURE, phase == Phase.STALKING ? 1 : 2);
    }

    @Override
    protected boolean inRange(Attack attack, LivingEntity target) {
        return switch (attack) {
            case LURE -> distanceTo(target) <= 18.0D && hasLineOfSight(target) && lureTicks <= 0;
            case MINES -> distanceTo(target) <= 16.0D && mines.isEmpty();
            default -> super.inRange(attack, target);
        };
    }

    @Override
    protected void telegraphSpecial(ServerLevel level, Attack attack, LivingEntity target) {
        if (attack == Attack.LURE) {
            triggerAnim(UmrBlockbenchMob.ACTION, "lure");
            level.broadcastEntityEvent(this, CHARGE_EVENT);
            level.playSound(null, blockPosition(), ModSounds.GIANT_GLOW_SQUID_LURE.get(), SoundSource.HOSTILE, 2.4F, 1.0F);
        } else if (attack == Attack.MINES) {
            triggerAnim(UmrBlockbenchMob.ACTION, "mines");
            level.broadcastEntityEvent(this, CHARGE_EVENT);
        }
    }

    @Override
    protected void tickSpecialTelegraph(ServerLevel level, Attack attack, int ticksLeft) {
        if (ticksLeft % 3 == 0) {
            level.sendParticles(ParticleTypes.GLOW, getX(), getY(0.5D), getZ(), attack == Attack.LURE ? 10 : 6,
                    2.5D, 1.2D, 2.5D, 0.01D);
        }
    }

    @Override
    protected void executeSpecial(ServerLevel level, Attack attack, LivingEntity target) {
        if (attack == Attack.LURE) {
            lureTicks = LURE_TICKS;
            level.broadcastEntityEvent(this, FLASH_EVENT);
        } else if (attack == Attack.MINES) {
            level.playSound(null, blockPosition(), ModSounds.GIANT_GLOW_SQUID_SQUIRT.get(), SoundSource.HOSTILE, 2.0F, 0.9F);
            int count = phase() == Phase.FRENZY ? 6 : 4;
            for (int i = 0; i < count; i++) {
                double a = 2 * Math.PI * i / count + random.nextDouble() * 0.6D;
                double r = 3.0D + random.nextDouble() * 3.5D;
                Vec3 p = target.position().add(Math.cos(a) * r, 0.5D + (random.nextDouble() - 0.5D) * 3.0D, Math.sin(a) * r);
                BlockPos at = BlockPos.containing(p);
                if (!level.getBlockState(at).getCollisionShape(level, at).isEmpty()) {
                    p = target.position().add(Math.cos(a) * r * 0.5D, 0.5D, Math.sin(a) * r * 0.5D);
                }
                mines.add(new Mine(p));
                level.sendParticles(ParticleTypes.GLOW_SQUID_INK, p.x, p.y, p.z, 12, 0.2D, 0.2D, 0.2D, 0.05D);
            }
        }
    }

    @Override
    protected void tickSpecial(ServerLevel level) {
        if (lureTicks > 0) {
            lureTicks--;
            Vec3 lure = new Vec3(getX(), getY(0.5D), getZ());
            for (LivingEntity victim : victims(getBoundingBox().inflate(18.0D, 8.0D, 18.0D))) {
                Vec3 toSquid = lure.subtract(victim.getEyePosition());
                // hypnosis needs the eyes: only prey looking at the lights is drawn in
                boolean looking = victim instanceof Player ? victim.getLookAngle().dot(toSquid.normalize()) >= 0.55D : true;
                if (toSquid.lengthSqr() < 1.0D || !looking || !hasLineOfSight(victim)) {
                    continue;
                }
                victim.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 15, 1));
                victim.setDeltaMovement(victim.getDeltaMovement().add(toSquid.normalize().scale(0.05D)));
                victim.hurtMarked = true;
                if (lureTicks % 3 == 0) {
                    for (int k = 1; k <= 4; k++) {
                        Vec3 dot = victim.getEyePosition().add(toSquid.scale(k / 5.0D));
                        level.sendParticles(ParticleTypes.GLOW, dot.x, dot.y, dot.z, 1, 0.05D, 0.05D, 0.05D, 0.0D);
                    }
                }
            }
            if (lureTicks % 5 == 0) {
                level.sendParticles(ParticleTypes.END_ROD, getX(), getY(0.5D), getZ(), 6, 2.5D, 1.0D, 2.5D, 0.01D);
            }
        }
        if (mines.isEmpty()) {
            return;
        }
        java.util.Iterator<Mine> iterator = mines.iterator();
        while (iterator.hasNext()) {
            Mine mine = iterator.next();
            mine.age++;
            if (mine.age % 4 == 0) {
                level.sendParticles(mine.age >= MINE_ARM ? ParticleTypes.END_ROD : ParticleTypes.GLOW,
                        mine.pos.x, mine.pos.y, mine.pos.z, 2, 0.1D, 0.1D, 0.1D, 0.0D);
                level.sendParticles(ParticleTypes.GLOW, mine.pos.x, mine.pos.y, mine.pos.z, 2, 0.3D, 0.3D, 0.3D, 0.0D);
            }
            if (mine.age >= MINE_FUSE) {
                level.sendParticles(ParticleTypes.GLOW, mine.pos.x, mine.pos.y, mine.pos.z, 8, 0.3D, 0.3D, 0.3D, 0.02D);
                iterator.remove();
                continue;
            }
            if (mine.age < MINE_ARM || victims(new AABB(mine.pos, mine.pos).inflate(MINE_TRIGGER)).isEmpty()) {
                continue;
            }
            level.playSound(null, BlockPos.containing(mine.pos), ModSounds.GIANT_GLOW_SQUID_MINE.get(), SoundSource.HOSTILE, 2.0F, 1.0F);
            level.sendParticles(ParticleTypes.FLASH, mine.pos.x, mine.pos.y, mine.pos.z, 1, 0.0D, 0.0D, 0.0D, 0.0D);
            level.sendParticles(ParticleTypes.GLOW_SQUID_INK, mine.pos.x, mine.pos.y, mine.pos.z, 40, 1.0D, 1.0D, 1.0D, 0.1D);
            for (LivingEntity victim : victims(new AABB(mine.pos, mine.pos).inflate(2.8D))) {
                strike(victim, 7.0F);
                victim.addEffect(new MobEffectInstance(MobEffects.GLOWING, 100, 0));
                victim.addEffect(new MobEffectInstance(MobEffects.BLINDNESS, 25, 0));
                Vec3 push = victim.position().subtract(mine.pos);
                if (push.lengthSqr() > 0.01D) {
                    victim.setDeltaMovement(victim.getDeltaMovement().add(push.normalize().scale(0.6D)));
                    victim.hurtMarked = true;
                }
            }
            iterator.remove();
        }
    }

    @Override
    protected void qaResetSpecial() {
        lureTicks = 0;
        mines.clear();
    }

    @Override
    public String[] umrAbilityClips() {
        String[] base = super.umrAbilityClips();
        String[] out = java.util.Arrays.copyOf(base, base.length + 2);
        out[base.length] = "lure";
        out[base.length + 1] = "mines";
        return out;
    }

    @Override
    protected SoundEvent roarSound() {
        return ModSounds.GIANT_GLOW_SQUID_ROAR.get();
    }

    @Override
    protected SoundEvent slamSound() {
        return ModSounds.GIANT_GLOW_SQUID_SLAM.get();
    }

    @Override
    protected SoundEvent vortexSound() {
        return ModSounds.GIANT_GLOW_SQUID_VORTEX.get();
    }

    @Override
    protected SoundEvent crushSound() {
        return ModSounds.GIANT_GLOW_SQUID_CRUSH.get();
    }

    @Override
    protected SoundEvent sweepSound() {
        return ModSounds.GIANT_GLOW_SQUID_SWEEP.get();
    }

    @Override
    protected SoundEvent breachSound() {
        return ModSounds.GIANT_GLOW_SQUID_BREACH.get();
    }

    @Override
    protected SoundEvent flopSound() {
        return ModSounds.GIANT_GLOW_SQUID_FLOP.get();
    }

    // ------------------------------------------------------------------ identity, sounds, loot
    @Override
    public String umrAssetId() {
        return "giant_glow_squid";
    }

    @Override
    public String umrTextureVariant() {
        return "";
    }

    @Override
    public boolean umrQaAction(String action) {
        if ("flash".equals(action) && this.level() instanceof ServerLevel level) {
            telegraphInk(level);
            releaseInk(level);
            return true;
        }
        return super.umrQaAction(action);
    }

    @Override
    protected SoundEvent grabSound() {
        return ModSounds.GIANT_GLOW_SQUID_GRAB.get();
    }

    @Override
    protected SoundEvent telegraphSound() {
        return ModSounds.GIANT_GLOW_SQUID_TELEGRAPH.get();
    }

    @Override
    protected SoundEvent currentSound() {
        return ModSounds.GIANT_GLOW_SQUID_CURRENT.get();
    }

    @Override
    protected SoundEvent dashSound() {
        return ModSounds.GIANT_GLOW_SQUID_DASH.get();
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return ModSounds.GIANT_GLOW_SQUID_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return ModSounds.GIANT_GLOW_SQUID_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return ModSounds.GIANT_GLOW_SQUID_DEATH.get();
    }

    @Override
    protected SoundEvent getSquirtSound() {
        return ModSounds.GIANT_GLOW_SQUID_SQUIRT.get();
    }

    /** Called by GiantSquidEntity.dropCustomDeathLoot only for player kills, with looting clamped. */
    @Override
    protected void dropBossLoot(int safeLooting) {
        this.spawnAtLocation(new ItemStack(ModItems.GIANT_GLOW_SQUID_TROPHY.get()));
        this.spawnAtLocation(new ItemStack(ModItems.GIANT_INK_HEART.get()));
        this.spawnAtLocation(new ItemStack(Items.GLOW_INK_SAC, 6 + this.random.nextInt(4 + safeLooting)));
        this.spawnAtLocation(new ItemStack(ModItems.GLOW_FLARE.get(), 2 + this.random.nextInt(2 + safeLooting)));
    }
}
