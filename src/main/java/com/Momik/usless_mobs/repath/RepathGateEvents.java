package com.Momik.usless_mobs.repath;

import com.Momik.usless_mobs.Usless_mobs;
import com.mojang.serialization.Codec;
import net.minecraftforge.common.loot.IGlobalLootModifier;
import net.minecraftforge.event.entity.living.LivingDropsEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

/** Runtime side of the UMR / UMR Repath split for drops that code spawns directly on death. */
@Mod.EventBusSubscriber(modid = Usless_mobs.MODID)
public final class RepathGateEvents {
    private RepathGateEvents() {}

    public static final DeferredRegister<Codec<? extends IGlobalLootModifier>> LOOT_MODIFIERS =
            DeferredRegister.create(ForgeRegistries.Keys.GLOBAL_LOOT_MODIFIER_SERIALIZERS, Usless_mobs.MODID);

    public static final RegistryObject<Codec<? extends IGlobalLootModifier>> STRIP_REPATH_ITEMS =
            LOOT_MODIFIERS.register("strip_repath_items", StripRepathLootModifier.CODEC);

    /** Death drops added in Java (spawnAtLocation, drops.add) bypass loot tables; filter them here last. */
    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void onLivingDrops(LivingDropsEvent event) {
        if (event.getEntity().level().isClientSide || RepathPack.isEnabled(event.getEntity().getServer())) {
            return;
        }
        event.getDrops().removeIf(drop -> StripRepathLootModifier.isRepathStack(drop.getItem()));
    }
}
