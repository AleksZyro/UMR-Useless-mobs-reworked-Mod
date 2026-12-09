package com.Momik.usless_mobs.event;

import com.Momik.usless_mobs.Usless_mobs;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.Level;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/** Remembers the first Nether visit per player (the King Slime summoner unlocks with it). */
@Mod.EventBusSubscriber(modid = Usless_mobs.MODID)
public final class NetherVisitTracker {
    private NetherVisitTracker() {}

    @SubscribeEvent
    public static void onChangedDimension(PlayerEvent.PlayerChangedDimensionEvent event) {
        if (event.getTo() == Level.NETHER && event.getEntity() instanceof ServerPlayer player) {
            KingSlimeAdvancements.markNetherVisited(player);
        }
    }
}
