package com.Momik.usless_mobs.ritual;

import com.Momik.usless_mobs.Usless_mobs;
import java.util.ArrayList;
import java.util.Iterator;
import java.util.List;
import java.util.UUID;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/**
 * The Void Reaper's arrival is announced: after a valid summoning the spot above the crying obsidian is marked for
 * {@link #WARNING_TICKS} (a column of portal particles and soul flames, a low sound), then the reaper appears.
 * <ul>
 *   <li>Nothing is consumed during the warning. At the end the altar must still be crying obsidian, the spot still
 *   free, its chunk loaded and the caller online with a Void Summoner; only then the summoner is used, the altar
 *   drained and the reaper spawned.</li>
 *   <li>If a block is placed into the spot, the altar is broken, the chunk unloads or the caller left or dropped the
 *   summoner, the ritual falls apart without cost and the caller is told so.</li>
 *   <li>A pending arrival counts as a fight for {@link BossRitual#encounterActive}, so no second ritual starts there.</li>
 * </ul>
 * Pending arrivals live in memory only: a server restart during the two seconds simply cancels them (nothing was used).
 */
@Mod.EventBusSubscriber(modid = Usless_mobs.MODID)
public final class VoidReaperWarning {
    public static final int WARNING_TICKS = 40;

    /** {@code callerRef} also covers callers the player list does not know (Forge fake players). */
    record Pending(ResourceKey<Level> dimension, BlockPos altar, UUID caller, java.lang.ref.WeakReference<Player> callerRef, long due) {}

    private static final List<Pending> PENDING = new ArrayList<>();

    private VoidReaperWarning() {}

    public static void start(ServerLevel level, BlockPos altar, Player caller) {
        PENDING.add(new Pending(level.dimension(), altar.immutable(), caller.getUUID(), new java.lang.ref.WeakReference<>(caller),
                level.getGameTime() + WARNING_TICKS));
        level.playSound(null, altar, SoundEvents.RESPAWN_ANCHOR_CHARGE, SoundSource.HOSTILE, 1.2F, 0.5F);
        caller.displayClientMessage(Component.translatable("item.usless_mobs.void_summoner.warning").withStyle(ChatFormatting.DARK_PURPLE), true);
    }

    public static boolean pendingNear(ServerLevel level, Vec3 center, double radius) {
        for (Pending p : PENDING) {
            if (p.dimension() == level.dimension() && Vec3.atCenterOf(p.altar()).distanceToSqr(center) <= radius * radius) {
                return true;
            }
        }
        return false;
    }

    public static boolean pendingAt(ServerLevel level, BlockPos altar) {
        return PENDING.stream().anyMatch(p -> p.dimension() == level.dimension() && p.altar().equals(altar));
    }

    @SubscribeEvent
    public static void onServerTick(TickEvent.ServerTickEvent event) {
        if (event.phase != TickEvent.Phase.END || PENDING.isEmpty()) {
            return;
        }
        tick(event.getServer(), false);
    }

    /** Advances the warnings; {@code finishNow} completes every pending arrival at once (GameTests). */
    public static void tick(MinecraftServer server, boolean finishNow) {
        Iterator<Pending> it = PENDING.iterator();
        while (it.hasNext()) {
            Pending p = it.next();
            ServerLevel level = server.getLevel(p.dimension());
            if (level == null) {
                it.remove();
                continue;
            }
            BlockPos spot = p.altar().above();
            if (!finishNow && level.getGameTime() < p.due()) {
                if (level.isLoaded(spot) && level.getGameTime() % 4 == 0) {
                    level.sendParticles(ParticleTypes.PORTAL, spot.getX() + 0.5D, spot.getY() + 1.0D, spot.getZ() + 0.5D,
                            24, 0.4D, 1.2D, 0.4D, 0.3D);
                    level.sendParticles(ParticleTypes.SOUL_FIRE_FLAME, spot.getX() + 0.5D, spot.getY() + 0.1D, spot.getZ() + 0.5D,
                            6, 0.35D, 0.0D, 0.35D, 0.01D);
                }
                continue;
            }
            it.remove();
            complete(level, p);
        }
    }

    private static void complete(ServerLevel level, Pending p) {
        Player caller = level.getServer().getPlayerList().getPlayer(p.caller());
        if (caller == null) {
            Player ref = p.callerRef().get();
            caller = ref != null && !ref.isRemoved() ? ref : null;
        }
        BlockPos spot = p.altar().above();
        String failure = null;
        if (!level.isLoaded(p.altar())) {
            failure = "unloaded";
        } else if (!level.getBlockState(p.altar()).is(Blocks.CRYING_OBSIDIAN)) {
            failure = "altar";
        } else if (caller == null || caller.level() != level) {
            failure = "caller";
        }
        ItemStack summoner = caller == null ? ItemStack.EMPTY : findSummoner(caller);
        if (failure == null && summoner.isEmpty() && !caller.getAbilities().instabuild) {
            failure = "summoner";
        }
        net.mysith.entity.VoidReaperEntity reaper = failure == null ? net.mysith.registry.ModEntities.VOID_REAPER.get().create(level) : null;
        if (failure == null && reaper == null) {
            failure = "spawn";
        }
        if (failure == null) {
            reaper.moveTo(spot.getX() + 0.5D, spot.getY(), spot.getZ() + 0.5D, level.random.nextFloat() * 360.0F, 0.0F);
            reaper.finalizeSpawn(level, level.getCurrentDifficultyAt(spot), MobSpawnType.MOB_SUMMONED, null, null);
            if (!BossRitual.fits(level, reaper)) {
                failure = "blocked";
            }
        }
        if (failure != null) {
            if (caller != null) {
                caller.displayClientMessage(Component.translatable("item.usless_mobs.void_summoner.collapsed").withStyle(ChatFormatting.GRAY), true);
            }
            level.sendParticles(ParticleTypes.SMOKE, spot.getX() + 0.5D, spot.getY() + 0.5D, spot.getZ() + 0.5D, 18, 0.35D, 0.25D, 0.35D, 0.02D);
            com.mojang.logging.LogUtils.getLogger().debug("Void Reaper summoning at {} fell apart: {}", p.altar(), failure);
            return;
        }
        reaper.setPersistenceRequired();
        reaper.setTarget(caller);
        if (!level.addFreshEntity(reaper)) {
            return;
        }
        if (!caller.getAbilities().instabuild) {
            summoner.shrink(1);
        }
        level.setBlock(p.altar(), Blocks.OBSIDIAN.defaultBlockState(), 3);
        level.sendParticles(ParticleTypes.SCULK_SOUL, spot.getX() + 0.5D, spot.getY() + 1.0D, spot.getZ() + 0.5D, 80, 1.1D, 0.75D, 1.1D, 0.08D);
        level.playSound(null, spot, SoundEvents.WITHER_SPAWN, SoundSource.HOSTILE, 1.0F, 0.65F);
        caller.displayClientMessage(Component.translatable("item.usless_mobs.void_summoner.used"), true);
    }

    private static ItemStack findSummoner(Player player) {
        for (int i = 0; i < player.getInventory().getContainerSize(); i++) {
            ItemStack stack = player.getInventory().getItem(i);
            if (stack.is(net.mysith.registry.ModItems.VOID_SUMMONER.get())) {
                return stack;
            }
        }
        return ItemStack.EMPTY;
    }
}
