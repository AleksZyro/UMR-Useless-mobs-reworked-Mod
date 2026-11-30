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

/**
 * Riesen-Leuchtkalmar (Giant Glow Squid): the bioluminescent deep-sea sibling of {@link GiantSquidEntity}.
 * It keeps the giant squid's boss fight (telegraphed grab, current pull, ram, phases) and replaces the ink
 * cloud with a glow flash modelled on Taningia danae, which blinds prey with its arm-tip photophores:
 * luminous ink, Glowing (the prey stays marked), a short Blindness and Darkness. UMR core, no Repath needed.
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
        if (chargeTicks > 0) {
            float build = 1.0F - chargeTicks / (float) CHARGE_TICKS;
            return 0.55F + 0.45F * (0.5F + 0.5F * Mth.sin(t * (0.5F + 1.3F * build)));
        }
        float breathe = 0.5F + 0.5F * Mth.sin(t * 0.12F);
        return (isAggressive() ? 0.6F : 0.4F) + 0.4F * breathe;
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
