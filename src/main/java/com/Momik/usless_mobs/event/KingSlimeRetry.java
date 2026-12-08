package com.Momik.usless_mobs.event;

import com.Momik.usless_mobs.Usless_mobs;
import com.Momik.usless_mobs.entity.KingSlimeEntity;
import net.minecraft.ChatFormatting;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.event.entity.living.LivingDeathEvent;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/**
 * A lost King Slime fight and the cheaper second try.
 * <p>A fight counts as <b>failed</b> when the player who summoned the King Slime (by ritual) dies within
 * {@link #RANGE} blocks of it while it is alive. The King then retreats (it disappears, nothing drops) and the caller
 * gets the summoner back after respawning: a second try without crafting a new one. Walking away is no failure (the
 * King stays and nothing is returned), so breaking a fight off on purpose never pays anything back; dying costs the
 * inventory and the experience as usual. The pending return is stored with the player, so a restart keeps it.</p>
 */
@Mod.EventBusSubscriber(modid = Usless_mobs.MODID)
public final class KingSlimeRetry {
    public static final String CALLER_KEY = "usless_mobs.KingCaller";
    public static final String RETRY_KEY = "usless_mobs.KingRetry";
    public static final double RANGE = 64.0D;

    private KingSlimeRetry() {}

    @SubscribeEvent
    public static void onPlayerDeath(LivingDeathEvent event) {
        if (event.getEntity() instanceof ServerPlayer player && player.level() instanceof ServerLevel level) {
            onCallerDefeated(level, player);
        }
    }

    /** Returns how many King Slimes this player had summoned nearby (they retreat). */
    public static int onCallerDefeated(ServerLevel level, Player player) {
        int retreated = 0;
        for (KingSlimeEntity king : level.getEntitiesOfClass(KingSlimeEntity.class, player.getBoundingBox().inflate(RANGE),
                k -> k.isAlive() && k.getPersistentData().hasUUID(CALLER_KEY)
                        && k.getPersistentData().getUUID(CALLER_KEY).equals(player.getUUID()))) {
            level.sendParticles(ParticleTypes.ITEM_SLIME, king.getX(), king.getY(0.5D), king.getZ(), 60, 1.5D, 1.0D, 1.5D, 0.1D);
            king.discard();
            retreated++;
        }
        if (retreated > 0) {
            CompoundTag persisted = player.getPersistentData().getCompound(Player.PERSISTED_NBT_TAG);
            persisted.putBoolean(RETRY_KEY, true);
            player.getPersistentData().put(Player.PERSISTED_NBT_TAG, persisted);
        }
        return retreated;
    }

    @SubscribeEvent
    public static void onRespawn(PlayerEvent.PlayerRespawnEvent event) {
        if (event.getEntity() instanceof ServerPlayer player) {
            giveRetry(player);
        }
    }

    /** Hands the summoner back once, if a lost fight left one pending. */
    public static boolean giveRetry(Player player) {
        CompoundTag persisted = player.getPersistentData().getCompound(Player.PERSISTED_NBT_TAG);
        if (!persisted.getBoolean(RETRY_KEY)) {
            return false;
        }
        persisted.remove(RETRY_KEY);
        player.getPersistentData().put(Player.PERSISTED_NBT_TAG, persisted);
        ItemStack summoner = new ItemStack(com.Momik.usless_mobs.registry.ModItems.KING_SLIME_SPAWNER.get());
        if (!player.getInventory().add(summoner)) {
            player.drop(summoner, false);
        }
        player.displayClientMessage(Component.translatable("usless_mobs.message.king_retry").withStyle(ChatFormatting.GOLD), false);
        return true;
    }
}
