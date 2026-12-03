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
 * UMR Repath ships as a built-in data pack. It is on by default: a new world (Create World screen, dedicated server)
 * selects it automatically, and it can still be switched off on the "Data Packs" page or with /datapack disable.
 * Code asks {@link #isEnabled(MinecraftServer)}; data (special loot, boss structures, path recipes)
 * lives inside the pack itself under {@code repath/}.
 */
@Mod.EventBusSubscriber(modid = Usless_mobs.MODID, bus = Mod.EventBusSubscriber.Bus.MOD)
public final class RepathPack {
    private RepathPack() {}

    public static final String PACK_ID = "usless_mobs_repath";

    /** Added automatically (MinecraftServer#configurePackRepository selects new packs whose source says so). */
    public static final boolean ON_BY_DEFAULT = true;

    private static final PackSource SOURCE = PackSource.create(
            name -> Component.translatable("pack.nameAndSource", name,
                    Component.translatable("pack.source.usless_mobs").withStyle(ChatFormatting.GOLD)), ON_BY_DEFAULT);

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
