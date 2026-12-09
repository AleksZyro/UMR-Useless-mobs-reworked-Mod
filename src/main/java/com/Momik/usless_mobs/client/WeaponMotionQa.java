package com.Momik.usless_mobs.client;

import com.Momik.usless_mobs.Usless_mobs;
import com.mojang.logging.LogUtils;
import java.util.ArrayDeque;
import java.util.Queue;
import net.minecraft.client.CameraType;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.block.Blocks;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.loading.FMLEnvironment;
import net.minecraftforge.registries.ForgeRegistries;
import org.slf4j.Logger;

/**
 * Development-only swing QA ({@code -Dumr.qa.weaponmotion=id,id,...}): for every weapon it shows the swing as a frame
 * sequence (one screenshot per client tick) in first person, from behind and from the front (vanilla F5 cameras):
 * {@code run/screenshots/umr-wmqa-<item>-<view>-<frame>.png}.
 */
@Mod.EventBusSubscriber(modid = Usless_mobs.MODID, value = Dist.CLIENT, bus = Mod.EventBusSubscriber.Bus.FORGE)
public final class WeaponMotionQa {
    private static final Logger LOGGER = LogUtils.getLogger();
    private static final String[] ITEMS = System.getProperty("umr.qa.weaponmotion", "").isBlank()
            ? new String[0] : System.getProperty("umr.qa.weaponmotion").split(",");
    private static final boolean ENABLED = !FMLEnvironment.production && ITEMS.length > 0;
    private static final boolean EXIT = Boolean.getBoolean("umr.qa.exit");
    private static final CameraType[] VIEWS = {CameraType.FIRST_PERSON, CameraType.THIRD_PERSON_BACK, CameraType.THIRD_PERSON_FRONT};
    private static final String[] VIEW_NAMES = {"fp", "back", "front"};
    public static final int FRAMES = 8;
    private static final int SWING = 35;
    private static final int CHARGE = 50;
    private static final int RELEASE = CHARGE + 40;
    private static final java.util.Set<Integer> CHARGE_SHOTS = java.util.Set.of(2, 6, 12, 25, 38);
    private static final int PER_VIEW = 105;   // the swing waits until the attack cooldown after the item swap is over (no equip dip)
    private static final Queue<String> captures = new ArrayDeque<>();
    private static int ticks;

    private WeaponMotionQa() {}

    @SubscribeEvent
    public static void onClientTick(TickEvent.ClientTickEvent event) {
        if (!ENABLED || event.phase != TickEvent.Phase.END) return;
        Minecraft mc = Minecraft.getInstance();
        MinecraftServer server = mc.getSingleplayerServer();
        if (mc.player == null || server == null) return;
        ticks++;
        if (ticks == 40) {
            mc.options.hideGui = true;
            server.execute(() -> setup(server));
            return;
        }
        int t = ticks - 60;
        if (t < 0) return;
        int perItem = PER_VIEW * VIEWS.length;
        int item = t / perItem;
        if (item >= ITEMS.length) {
            if (t == ITEMS.length * perItem + 10) {
                LOGGER.info("WMQA_DONE");
                mc.options.setCameraType(CameraType.FIRST_PERSON);
                mc.options.fov().set(70);
                if (EXIT) mc.stop();
            }
            return;
        }
        int view = (t % perItem) / PER_VIEW;
        int step = t % PER_VIEW;
        String id = ITEMS[item].trim();
        if (step == 0) {
            mc.options.setCameraType(VIEWS[view]);
            mc.options.hideGui = view != 0;   // the first-person hand is only drawn with the GUI on
            mc.options.fov().set(view == 0 ? 70 : 30);   // third person: zoomed in on the player
            server.execute(() -> hold(server, id));
        } else if (step == SWING) {
            mc.player.swing(InteractionHand.MAIN_HAND);
            captures.add(id + "-" + VIEW_NAMES[view] + "-0");
        } else if (step > SWING && step <= SWING + FRAMES) {
            captures.add(id + "-" + VIEW_NAMES[view] + "-" + (step - SWING));
        } else if (step == CHARGE) {
            // Hold right click: items with a use action (the scythe's charge) show their charging pose.
            mc.player.getCooldowns().removeCooldown(mc.player.getMainHandItem().getItem());
            mc.options.keyUse.setDown(true);
            mc.gameMode.useItem(mc.player, InteractionHand.MAIN_HAND);
        } else if (step > CHARGE && step < RELEASE && CHARGE_SHOTS.contains(step - CHARGE)) {
            captures.add(id + "-" + VIEW_NAMES[view] + "-c" + (step - CHARGE));
        } else if (step == RELEASE) {
            mc.options.keyUse.setDown(false);
        } else if (step > RELEASE && step <= RELEASE + FRAMES) {
            captures.add(id + "-" + VIEW_NAMES[view] + "-r" + (step - RELEASE));
        }
    }

    @SubscribeEvent
    public static void onRenderTick(TickEvent.RenderTickEvent event) {
        if (!ENABLED || event.phase != TickEvent.Phase.END) return;
        String name = captures.poll();
        if (name == null) return;
        Minecraft mc = Minecraft.getInstance();
        String file = "umr-wmqa-" + name.replace(':', '_') + ".png";
        Screenshot.grab(mc.gameDirectory, file, mc.getMainRenderTarget(), m -> { });
    }

    private static void setup(MinecraftServer server) {
        ServerPlayer player = server.getPlayerList().getPlayers().get(0);
        var level = player.serverLevel();
        level.setDayTime(6000);
        level.setWeatherParameters(6000, 0, false, false);
        player.setGameMode(GameType.CREATIVE);
        BlockPos base = BlockPos.containing(player.getX(), 200, player.getZ());
        for (int x = -6; x <= 6; x++) for (int z = -6; z <= 6; z++) {
            level.setBlockAndUpdate(base.offset(x, -1, z), Blocks.SMOOTH_STONE.defaultBlockState());
            for (int y = 0; y < 5; y++) level.setBlockAndUpdate(base.offset(x, y, z), Blocks.AIR.defaultBlockState());
        }
        player.connection.teleport(base.getX() + 0.5D, base.getY(), base.getZ() + 0.5D, 0.0F, 10.0F);
    }

    private static void hold(MinecraftServer server, String id) {
        ServerPlayer player = server.getPlayerList().getPlayers().get(0);
        var item = ForgeRegistries.ITEMS.getValue(ResourceLocation.tryParse(id.contains(":") ? id : Usless_mobs.MODID + ":" + id));
        player.getInventory().selected = 0;
        player.getInventory().setItem(0, new ItemStack(item));
        player.setItemInHand(InteractionHand.OFF_HAND, ItemStack.EMPTY);
        player.getCooldowns().removeCooldown(item);
    }
}
