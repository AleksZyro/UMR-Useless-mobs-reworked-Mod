package com.Momik.usless_mobs.repath;

import com.Momik.usless_mobs.Usless_mobs;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.packs.PackType;
import net.minecraft.server.packs.PathPackResources;
import net.minecraft.server.packs.repository.Pack;
import net.minecraft.server.packs.repository.PackSource;
import net.minecraftforge.event.AddPackFindersEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.ModList;
import net.minecraftforge.fml.common.Mod;

import java.nio.file.Path;

/**
 * UMR Repath ships as a built-in, optional data pack. It shows up on the "Data Packs" page of the
 * Create World screen and is off by default, so a world chooses Repath once instead of per feature.
 * Code asks {@link #isEnabled(MinecraftServer)}; data (special loot, boss structures, path recipes)
 * lives inside the pack itself under {@code repath/}.
 */
@Mod.EventBusSubscriber(modid = Usless_mobs.MODID, bus = Mod.EventBusSubscriber.Bus.MOD)
public final class RepathPack {
    private RepathPack() {}

    public static final String PACK_ID = "usless_mobs_repath";

    /** Not added automatically: the player opts in when creating the world (or via /datapack enable). */
    private static final PackSource SOURCE = PackSource.create(
            name -> Component.translatable("pack.nameAndSource", name,
                    Component.translatable("pack.source.usless_mobs").withStyle(ChatFormatting.GOLD)), false);

    @SubscribeEvent
    public static void addPackFinders(AddPackFindersEvent event) {
        if (event.getPackType() != PackType.SERVER_DATA) {
            return;
        }
        Path root = ModList.get().getModFileById(Usless_mobs.MODID).getFile().findResource("repath");
        event.addRepositorySource(consumer -> {
            Pack pack = Pack.readMetaAndCreate(PACK_ID, Component.translatable("pack.usless_mobs.repath.title"), false,
                    id -> new PathPackResources(id, root, true), PackType.SERVER_DATA, Pack.Position.TOP, SOURCE);
            if (pack != null) {
                consumer.accept(pack);
            }
        });
    }

    /** True when the world was created with (or later enabled) the UMR Repath data pack. */
    public static boolean isEnabled(MinecraftServer server) {
        return server != null && server.getPackRepository().getSelectedIds().contains(PACK_ID);
    }
}
