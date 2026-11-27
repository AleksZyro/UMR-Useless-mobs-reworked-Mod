package com.Momik.usless_mobs.client;

import com.Momik.usless_mobs.Usless_mobs;
import com.Momik.usless_mobs.registry.ModCreativeTabs;
import com.Momik.usless_mobs.repath.RepathPack;
import com.mojang.logging.LogUtils;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.gui.screens.inventory.CreativeModeInventoryScreen;
import net.minecraft.server.MinecraftServer;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.GameType;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.loading.FMLEnvironment;
import org.slf4j.Logger;

import java.lang.reflect.Method;
import java.util.ArrayDeque;
import java.util.List;
import java.util.Queue;
import java.util.stream.Collectors;

/**
 * Development-only UI QA ({@code -Dumr.qa.ui=true}): logs whether the UMR Repath pack is offered and
 * selected, logs the content of the three creative tabs and screenshots each of them to
 * {@code run/screenshots/umr-uiqa-<tab>.png}.
 */
@Mod.EventBusSubscriber(modid = Usless_mobs.MODID, value = Dist.CLIENT, bus = Mod.EventBusSubscriber.Bus.FORGE)
public final class UmrUiQa {
    private static final Logger LOGGER = LogUtils.getLogger();
    private static final boolean ENABLED = !FMLEnvironment.production && Boolean.getBoolean("umr.qa.ui");
    private static final boolean EXIT = Boolean.getBoolean("umr.qa.exit");
    private static final Queue<String> captures = new ArrayDeque<>();
    private static int ticks;

    private UmrUiQa() {}

    @SubscribeEvent
    public static void onClientTick(TickEvent.ClientTickEvent event) {
        if (!ENABLED || event.phase != TickEvent.Phase.END) return;
        Minecraft minecraft = Minecraft.getInstance();
        MinecraftServer server = minecraft.getSingleplayerServer();
        if (minecraft.player == null || server == null) return;
        ticks++;
        if (ticks == 40) {
            var repo = server.getPackRepository();
            LOGGER.info("UIQA_PACKS available={} selected={} repath_enabled={}",
                    repo.getAvailableIds().contains(RepathPack.PACK_ID), repo.getSelectedIds(), RepathPack.isEnabled(server));
            for (ModCreativeTabs.Section section : ModCreativeTabs.Section.values()) {
                List<ItemStack> items = ModCreativeTabs.itemsFor(section);
                LOGGER.info("UIQA_TAB {} count={} items={}", section, items.size(), items.stream()
                        .map(s -> s.getItem().builtInRegistryHolder().key().location().getPath()).collect(Collectors.joining(",")));
            }
            server.execute(() -> server.getPlayerList().getPlayers().get(0).setGameMode(GameType.CREATIVE));
        }
        List<CreativeModeTab> tabs = List.of(ModCreativeTabs.ITEMS_TAB.get(), ModCreativeTabs.COMBAT_TAB.get(), ModCreativeTabs.MOBS_TAB.get());
        for (int i = 0; i < tabs.size(); i++) {
            int at = 60 + i * 20;
            if (ticks == at) {
                if (!(minecraft.screen instanceof CreativeModeInventoryScreen)) {
                    minecraft.setScreen(new CreativeModeInventoryScreen(minecraft.player,
                            minecraft.player.connection.enabledFeatures(), true));
                }
                select(minecraft, tabs.get(i));
            } else if (ticks == at + 8) {
                captures.add(ModCreativeTabs.Section.values()[i].name().toLowerCase());
            }
        }
        if (ticks == 60 + tabs.size() * 20 + 10) {
            LOGGER.info("UIQA_DONE");
            if (EXIT) minecraft.stop();
        }
    }

    private static void select(Minecraft minecraft, CreativeModeTab tab) {
        try {
            Method method = CreativeModeInventoryScreen.class.getDeclaredMethod("selectTab", CreativeModeTab.class);
            method.setAccessible(true);
            method.invoke(minecraft.screen, tab);
        } catch (ReflectiveOperationException exception) {
            LOGGER.error("UIQA_FAILED selectTab", exception);
        }
    }

    @SubscribeEvent
    public static void onRenderTick(TickEvent.RenderTickEvent event) {
        if (!ENABLED || event.phase != TickEvent.Phase.END) return;
        String name = captures.poll();
        if (name == null) return;
        Minecraft minecraft = Minecraft.getInstance();
        String file = "umr-uiqa-" + name + ".png";
        Screenshot.grab(minecraft.gameDirectory, file, minecraft.getMainRenderTarget(),
                message -> LOGGER.info("UIQA_CAPTURE file=screenshots/{}", file));
    }
}
