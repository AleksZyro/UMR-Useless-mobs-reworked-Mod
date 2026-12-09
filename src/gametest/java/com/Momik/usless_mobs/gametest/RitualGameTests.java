package com.Momik.usless_mobs.gametest;

import com.Momik.usless_mobs.event.KingSlimeAdvancements;
import com.Momik.usless_mobs.item.KrakenCallItem;
import com.Momik.usless_mobs.registry.ModBlocks;
import com.Momik.usless_mobs.registry.ModEntities;
import com.Momik.usless_mobs.registry.ModItems;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

/**
 * The seven boss rituals through the real player entry (Item#use / Item#useOn with a survival player), each in its own
 * batch so no other test's boss counts as a nearby fight:
 * success, refusal without any cost (too narrow / wrong water / too bright) and two players in the same tick (one boss).
 * Offerings are fixtures given to the test player.
 */
@GameTestHolder("usless_mobs")
@PrefixGameTestTemplate(false)
public final class RitualGameTests {

    // ---------- helpers ----------

    /** Bosses left by earlier batches (they can swim or walk out of their test box) would count as a nearby fight. */
    static void clearBosses(GameTestHelper helper) {
        Vec3 c = helper.absoluteVec(new Vec3(8, 4, 8));
        AABB area = new AABB(c, c).inflate(com.Momik.usless_mobs.ritual.BossRitual.ENCOUNTER_RADIUS + 16);
        for (EntityType<?> type : com.Momik.usless_mobs.ritual.BossRitual.bossTypes()) {
            helper.getLevel().getEntities(type, area, e -> true).forEach(e -> e.discard());
        }
    }

    private static ServerPlayer player(GameTestHelper helper, Item summoner, Item... offerings) {
        ServerPlayer player = TestPlayers.survival(helper);
        player.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(summoner));
        for (Item offering : offerings) {
            player.getInventory().add(new ItemStack(offering));
        }
        return player;
    }

    private static void floor(GameTestHelper helper, int size, Block block) {
        for (int x = 0; x < size; x++) for (int z = 0; z < size; z++) helper.setBlock(x, 0, z, block);
    }

    private static void useOn(GameTestHelper helper, Player player, BlockPos rel) {
        BlockPos abs = helper.absolutePos(rel);
        player.getMainHandItem().getItem().useOn(new UseOnContext(player, InteractionHand.MAIN_HAND,
                new BlockHitResult(Vec3.atCenterOf(abs).add(0, 0.5, 0), Direction.UP, abs, false)));
    }

    private static void lookDownAt(GameTestHelper helper, Player player, BlockPos rel, double height) {
        Vec3 p = helper.absoluteVec(new Vec3(rel.getX() + 0.5, rel.getY() + height, rel.getZ() + 0.5));
        player.moveTo(p.x, p.y, p.z, 0.0F, 90.0F);
    }

    /** Bosses of {@code type} inside this test's arena (16 x 16, plus a little room above). */
    private static int count(GameTestHelper helper, EntityType<?> type) {
        AABB arena = new AABB(helper.absoluteVec(new Vec3(-1, -1, -1)), helper.absoluteVec(new Vec3(17, 18, 17)));
        // multipart bosses (the queen) also list their parts under the boss type: count the bosses only
        return helper.getLevel().getEntities(type, arena, e -> e.isAlive() && !(e instanceof net.minecraftforge.entity.PartEntity)).size();
    }

    private static int offerings(Player player, Item item) {
        int n = 0;
        for (int i = 0; i < player.getInventory().getContainerSize(); i++) {
            ItemStack s = player.getInventory().getItem(i);
            if (s.is(item)) n += s.getCount();
        }
        return n;
    }

    private static void cleanUp(GameTestHelper helper, EntityType<?> type) {
        Vec3 c = helper.absoluteVec(new Vec3(8, 4, 8));
        helper.getLevel().getEntities(type, new AABB(c, c).inflate(24), e -> true).forEach(e -> e.discard());
    }

    private static void ceiling(GameTestHelper helper, int size, int y) {
        for (int x = 0; x < size; x++) for (int z = 0; z < size; z++) helper.setBlock(x, y, z, Blocks.STONE);
    }

    // ---------- 1 King Slime ----------

    @GameTest(template = "umr_arena_16", batch = "umr_ritual_king", timeoutTicks = 40)
    public static void kingSlimeRitualThroughThePlayer(GameTestHelper helper) {
        clearBosses(helper);
        floor(helper, 16, Blocks.STONE);
        BlockPos altar = new BlockPos(8, 1, 8);
        helper.setBlock(altar, ModBlocks.GOLDENER_SCHLEIMBLOCK.get());
        ServerPlayer first = player(helper, ModItems.KING_SLIME_SPAWNER.get());
        ServerPlayer second = player(helper, ModItems.KING_SLIME_SPAWNER.get());
        lookDownAt(helper, first, altar, 2.0);
        lookDownAt(helper, second, altar, 2.0);

        ModItems.KING_SLIME_SPAWNER.get().use(first.level(), first, InteractionHand.MAIN_HAND);
        helper.assertFalse(first.getMainHandItem().isEmpty(), "locked before the first Nether visit, nothing consumed");

        KingSlimeAdvancements.markNetherVisited(first);   // fixture: what NetherVisitTracker records on the way back
        KingSlimeAdvancements.markNetherVisited(second);
        ceiling(helper, 16, 3);
        ModItems.KING_SLIME_SPAWNER.get().use(first.level(), first, InteractionHand.MAIN_HAND);
        helper.assertTrue(count(helper, ModEntities.KING_SCHLEIM.get()) == 0, "no room under a low ceiling");
        helper.assertFalse(first.getMainHandItem().isEmpty(), "a refused ritual keeps the summoner");

        ceiling(helper, 16, 15);
        for (int x = 0; x < 16; x++) for (int z = 0; z < 16; z++) helper.setBlock(x, 3, z, Blocks.AIR);
        clearBosses(helper);
        ModItems.KING_SLIME_SPAWNER.get().use(first.level(), first, InteractionHand.MAIN_HAND);
        ModItems.KING_SLIME_SPAWNER.get().use(second.level(), second, InteractionHand.MAIN_HAND);
        helper.assertTrue(count(helper, ModEntities.KING_SCHLEIM.get()) == 1, "two players in one tick: exactly one King Slime, got "
                + count(helper, ModEntities.KING_SCHLEIM.get()) + " (last refusal " + com.Momik.usless_mobs.ritual.BossRitual.lastFailure + ")");
        helper.assertTrue(first.getMainHandItem().isEmpty(), "the first summoner is consumed");
        helper.assertFalse(second.getMainHandItem().isEmpty(), "the second player keeps the summoner");
        cleanUp(helper, ModEntities.KING_SCHLEIM.get());
        cleanUp(helper, ModEntities.BLAUER_SCHLEIM.get());
        helper.succeed();
    }

    // ---------- 2 Silverfish Queen ----------

    @GameTest(template = "umr_arena_16", batch = "umr_ritual_queen", timeoutTicks = 40)
    public static void queenRitualThroughThePlayer(GameTestHelper helper) {
        clearBosses(helper);
        floor(helper, 16, Blocks.STONE);
        BlockPos stone = new BlockPos(8, 0, 8);
        ServerPlayer first = player(helper, ModItems.CORRUPTED_LURE.get());
        ServerPlayer second = player(helper, ModItems.CORRUPTED_LURE.get());

        helper.setBlock(new BlockPos(3, 0, 3), Blocks.DIRT);
        useOn(helper, first, new BlockPos(3, 0, 3));
        helper.assertFalse(first.getMainHandItem().isEmpty(), "dirt is the wrong ground, nothing consumed");

        ceiling(helper, 16, 2);
        useOn(helper, first, stone);
        helper.assertTrue(count(helper, ModEntities.CORRUPTED_SILVERFISH_QUEEN.get()) == 0, "no room under a one-block ceiling");
        helper.assertFalse(first.getMainHandItem().isEmpty(), "a refused lure is kept");

        for (int x = 0; x < 16; x++) for (int z = 0; z < 16; z++) helper.setBlock(x, 2, z, Blocks.AIR);
        clearBosses(helper);
        useOn(helper, first, stone);
        useOn(helper, second, stone);
        helper.assertTrue(count(helper, ModEntities.CORRUPTED_SILVERFISH_QUEEN.get()) == 1, "exactly one queen, got " + count(helper, ModEntities.CORRUPTED_SILVERFISH_QUEEN.get())
                + " (last refusal " + com.Momik.usless_mobs.ritual.BossRitual.lastFailure + ")");
        helper.assertTrue(first.getMainHandItem().isEmpty() && !second.getMainHandItem().isEmpty(), "only the first lure is used");
        cleanUp(helper, ModEntities.CORRUPTED_SILVERFISH_QUEEN.get());
        cleanUp(helper, ModEntities.CORRUPTED_SILVERFISH.get());
        helper.succeed();
    }

    // ---------- 3 Living Warden ----------

    @GameTest(template = "umr_arena_16", batch = "umr_ritual_living", timeoutTicks = 40)
    public static void livingWardenRitualThroughThePlayer(GameTestHelper helper) {
        clearBosses(helper);
        floor(helper, 16, Blocks.STONE);
        BlockPos moss = new BlockPos(8, 1, 8);
        BlockPos rooted = new BlockPos(3, 1, 3);
        helper.setBlock(moss, Blocks.MOSS_BLOCK);
        helper.setBlock(rooted, Blocks.ROOTED_DIRT);
        ServerPlayer first = player(helper, ModItems.NATURE_CRYSTAL.get(), ModItems.LIVING_TISSUE.get());
        useOn(helper, first, moss);
        helper.assertTrue(count(helper, ModEntities.LIVING_BOSS.get()) == 0 && !first.getMainHandItem().isEmpty()
                && offerings(first, ModItems.LIVING_TISSUE.get()) == 1, "without a frost core nothing happens and nothing is taken");

        first.getInventory().add(new ItemStack(ModItems.FROST_CORE.get()));
        ceiling(helper, 16, 3);
        useOn(helper, first, moss);
        helper.assertTrue(count(helper, ModEntities.LIVING_BOSS.get()) == 0, "the warden needs room");
        helper.assertTrue(!first.getMainHandItem().isEmpty() && offerings(first, ModItems.FROST_CORE.get()) == 1
                && offerings(first, ModItems.LIVING_TISSUE.get()) == 1, "a refused ritual keeps crystal and offerings");

        for (int x = 0; x < 16; x++) for (int z = 0; z < 16; z++) helper.setBlock(x, 3, z, Blocks.AIR);
        ServerPlayer second = player(helper, ModItems.NATURE_CRYSTAL.get(), ModItems.LIVING_TISSUE.get(), ModItems.FROST_CORE.get());
        useOn(helper, first, rooted);   // rooted dirt is the second valid ground
        useOn(helper, second, moss);
        helper.assertTrue(count(helper, ModEntities.LIVING_BOSS.get()) == 1, "exactly one warden");
        helper.assertTrue(first.getMainHandItem().isEmpty() && offerings(first, ModItems.FROST_CORE.get()) == 0
                && offerings(first, ModItems.LIVING_TISSUE.get()) == 0, "the successful ritual takes crystal, tissue and core once");
        helper.assertTrue(!second.getMainHandItem().isEmpty() && offerings(second, ModItems.FROST_CORE.get()) == 1,
                "the second player keeps everything");
        cleanUp(helper, ModEntities.LIVING_BOSS.get());
        cleanUp(helper, ModEntities.ROOT_SPIRIT.get());
        helper.succeed();
    }

    // ---------- 4 Witch Boss ----------

    @GameTest(template = "umr_arena_16", batch = "umr_ritual_witch", timeoutTicks = 40)
    public static void witchRitualThroughThePlayer(GameTestHelper helper) {
        clearBosses(helper);
        floor(helper, 16, Blocks.STONE);
        BlockPos stand = new BlockPos(8, 1, 8);
        helper.setBlock(stand, Blocks.BREWING_STAND);
        ServerPlayer first = player(helper, ModItems.NATURE_CRYSTAL.get(), ModItems.SHADOWTOOTH.get(), ModItems.GLOW_FLARE.get());
        useOn(helper, first, stand);
        helper.assertTrue(count(helper, ModEntities.WITCH_BOSS.get()) == 0 && offerings(first, ModItems.SHADOWTOOTH.get()) == 1,
                "without axolotl gills nothing happens and nothing is taken");

        first.getInventory().add(new ItemStack(ModItems.AXOLOTL_GILLS.get()));
        ceiling(helper, 16, 3);
        useOn(helper, first, stand);
        helper.assertTrue(count(helper, ModEntities.WITCH_BOSS.get()) == 0 && offerings(first, ModItems.GLOW_FLARE.get()) == 1,
                "the witch needs headroom; offerings stay");

        for (int x = 0; x < 16; x++) for (int z = 0; z < 16; z++) helper.setBlock(x, 3, z, Blocks.AIR);
        ServerPlayer second = player(helper, ModItems.NATURE_CRYSTAL.get(), ModItems.SHADOWTOOTH.get(), ModItems.GLOW_FLARE.get(),
                ModItems.AXOLOTL_GILLS.get());
        useOn(helper, first, stand);
        useOn(helper, second, stand);
        helper.assertTrue(count(helper, ModEntities.WITCH_BOSS.get()) == 1, "exactly one witch");
        helper.assertTrue(first.getMainHandItem().isEmpty() && offerings(first, ModItems.AXOLOTL_GILLS.get()) == 0
                && !second.getMainHandItem().isEmpty() && offerings(second, ModItems.AXOLOTL_GILLS.get()) == 1, "costs only once");
        cleanUp(helper, ModEntities.WITCH_BOSS.get());
        cleanUp(helper, ModEntities.WITCH_HOUND.get());
        cleanUp(helper, ModEntities.WITCH_DECOY.get());
        helper.succeed();
    }

    // ---------- 5 Void Reaper ----------

    @GameTest(template = "umr_arena_16", batch = "umr_ritual_void", timeoutTicks = 200)
    public static void voidReaperRitualThroughThePlayer(GameTestHelper helper) {
        clearBosses(helper);
        floor(helper, 16, Blocks.STONE);
        BlockPos altar = new BlockPos(8, 1, 8);
        helper.setBlock(altar, Blocks.CRYING_OBSIDIAN);
        EntityType<?> reaper = net.mysith.registry.ModEntities.VOID_REAPER.get();
        ServerPlayer first = player(helper, net.mysith.registry.ModItems.VOID_SUMMONER.get());
        ServerPlayer second = player(helper, net.mysith.registry.ModItems.VOID_SUMMONER.get());

        helper.setBlock(new BlockPos(3, 1, 3), Blocks.OBSIDIAN);
        useOn(helper, first, new BlockPos(3, 1, 3));
        helper.assertFalse(first.getMainHandItem().isEmpty(), "plain obsidian is no altar");

        ceiling(helper, 16, 3);
        useOn(helper, first, altar);
        helper.assertTrue(count(helper, reaper) == 0 && !first.getMainHandItem().isEmpty(), "too narrow: nothing used");
        helper.assertTrue(helper.getLevel().getBlockState(helper.absolutePos(altar)).is(Blocks.CRYING_OBSIDIAN),
                "the altar is only drained by a successful summoning");

        for (int x = 0; x < 16; x++) for (int z = 0; z < 16; z++) helper.setBlock(x, 3, z, Blocks.AIR);
        clearBosses(helper);
        useOn(helper, first, altar);
        helper.setBlock(new BlockPos(5, 1, 5), Blocks.CRYING_OBSIDIAN);
        useOn(helper, second, new BlockPos(5, 1, 5));   // a second altar right next to the announced arrival
        helper.assertTrue(count(helper, reaper) == 0 && !first.getMainHandItem().isEmpty(),
                "during the warning nothing appears and nothing is used yet");
        helper.runAfterDelay(com.Momik.usless_mobs.ritual.VoidReaperWarning.WARNING_TICKS + 5, () -> {
            helper.assertTrue(count(helper, reaper) == 1, "exactly one reaper after the warning, got " + count(helper, reaper));
            helper.assertTrue(first.getMainHandItem().isEmpty() && !second.getMainHandItem().isEmpty(), "only the first summoner is used");
            helper.assertTrue(helper.getLevel().getBlockState(helper.absolutePos(altar)).is(Blocks.OBSIDIAN), "the altar is drained on arrival");

            // a block put into the spot during the warning: the ritual falls apart without cost
            helper.setBlock(new BlockPos(5, 1, 5), Blocks.CRYING_OBSIDIAN);
            cleanUp(helper, reaper);
            useOn(helper, second, new BlockPos(5, 1, 5));
            helper.setBlock(new BlockPos(5, 2, 5), Blocks.STONE);
            helper.runAfterDelay(com.Momik.usless_mobs.ritual.VoidReaperWarning.WARNING_TICKS + 5, () -> {
                helper.assertTrue(count(helper, reaper) == 0 && !second.getMainHandItem().isEmpty()
                        && helper.getLevel().getBlockState(helper.absolutePos(new BlockPos(5, 1, 5))).is(Blocks.CRYING_OBSIDIAN),
                        "a blocked arrival costs nothing and leaves the altar charged");
                helper.succeed();
            });
        });
    }

    // ---------- 6 / 7 the krakens ----------

    /** A glass basin of inner size {@code inner}×{@code inner}, {@code depth} water blocks deep, optionally roofed. */
    private static BlockPos basin(GameTestHelper helper, int inner, int depth, boolean roof) {
        int lo = 8 - inner / 2 - 1, hi = lo + inner + 1;
        for (int x = lo; x <= hi; x++) for (int z = lo; z <= hi; z++) {
            helper.setBlock(x, 0, z, Blocks.STONE);
            boolean wall = x == lo || z == lo || x == hi || z == hi;
            for (int y = 1; y <= depth; y++) helper.setBlock(x, y, z, wall ? Blocks.GLASS : Blocks.WATER);
            if (roof) helper.setBlock(x, depth + 1, z, Blocks.STONE);
        }
        return new BlockPos(8, depth, 8);
    }

    private static void callAt(GameTestHelper helper, Player player, BlockPos surface) {
        lookDownAt(helper, player, surface, 1.4);
        player.getMainHandItem().getItem().use(player.level(), player, InteractionHand.MAIN_HAND);
    }

    @GameTest(template = "umr_arena_16", batch = "umr_ritual_kraken_shallow", timeoutTicks = 40)
    public static void callOfTheDeepRefusesShallowNarrowWater(GameTestHelper helper) {
        clearBosses(helper);
        BlockPos shallow = basin(helper, 8, 3, false);
        ServerPlayer player = player(helper, ModItems.KRAKEN_CALL.get());
        callAt(helper, player, shallow);
        helper.assertTrue(count(helper, ModEntities.GIANT_SQUID.get()) == 0 && !player.getMainHandItem().isEmpty(),
                "a three-block glass basin is too shallow and costs nothing");
        // a 1x1 shaft twelve blocks deep: deep enough, but no room to swim
        for (int x = 0; x < 16; x++) for (int z = 0; z < 16; z++) for (int y = 0; y <= 13; y++) helper.setBlock(x, y, z, Blocks.STONE);
        for (int y = 1; y <= 12; y++) helper.setBlock(8, y, 8, Blocks.WATER);
        callAt(helper, player, new BlockPos(8, 12, 8));
        helper.assertTrue(count(helper, ModEntities.GIANT_SQUID.get()) == 0 && !player.getMainHandItem().isEmpty(),
                "a 1x1 shaft is refused without cost");
        helper.assertTrue(KrakenCallItem.MIN_DEPTH >= 8, "the call needs at least eight blocks of water");
        helper.succeed();
    }

    @GameTest(template = "umr_arena_16", batch = "umr_ritual_kraken", timeoutTicks = 40)
    public static void callOfTheDeepInOpenDeepWater(GameTestHelper helper) {
        clearBosses(helper);
        BlockPos surface = basin(helper, 12, 10, false);
        ServerPlayer first = player(helper, ModItems.KRAKEN_CALL.get());
        ServerPlayer second = player(helper, ModItems.KRAKEN_CALL.get());
        clearBosses(helper);
        callAt(helper, first, surface);
        callAt(helper, second, surface);
        helper.assertTrue(count(helper, ModEntities.GIANT_SQUID.get()) == 1, "exactly one giant squid, got "
                + count(helper, ModEntities.GIANT_SQUID.get()));
        helper.assertTrue(first.getMainHandItem().isEmpty() && !second.getMainHandItem().isEmpty(), "only the first call is used");
        cleanUp(helper, ModEntities.GIANT_SQUID.get());
        helper.succeed();
    }

    @GameTest(template = "umr_arena_16", batch = "umr_ritual_glow_kraken", timeoutTicks = 160)
    public static void glowingCallNeedsDarkWater(GameTestHelper helper) {
        clearBosses(helper);
        // the test arenas lie deep under the test world's terrain, so "bright" is made with light blocks:
        // sea lanterns as the basin floor light the water where the kraken would rise
        BlockPos open = basin(helper, 12, 8, false);
        for (int x = 2; x <= 13; x++) for (int z = 2; z <= 13; z++) helper.setBlock(x, 0, z, Blocks.SEA_LANTERN);
        ServerPlayer player = player(helper, ModItems.GLOW_KRAKEN_CALL.get());
        helper.runAfterDelay(40, () -> {   // let the light engine spread the lantern light
            clearBosses(helper);
            BlockPos abs = helper.absolutePos(open);
            int top = helper.getLevel().getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING, abs.getX(), abs.getZ());
            String probe = "surface y " + abs.getY() + ", heightmap " + top + ", isDay " + helper.getLevel().isDay()
                    + ", skyDarken " + helper.getLevel().getSkyDarken() + ", time " + helper.getLevel().getDayTime();
            callAt(helper, player, open);
            helper.assertTrue(count(helper, ModEntities.GIANT_GLOW_SQUID.get()) == 0 && !player.getMainHandItem().isEmpty(),
                    "a brightly lit pool is refused without cost: squids " + count(helper, ModEntities.GIANT_GLOW_SQUID.get())
                    + ", call kept " + !player.getMainHandItem().isEmpty() + ", " + probe
                    + " (last refusal " + com.Momik.usless_mobs.ritual.BossRitual.lastFailure + ")");
            darkChamber(helper, player);
        });
    }

    private static void darkChamber(GameTestHelper helper, ServerPlayer player) {
        // a closed underwater chamber: stone floor, walls and roof, twelve blocks of water; the caller swims inside
        for (int x = 1; x <= 14; x++) for (int z = 1; z <= 14; z++) for (int y = 0; y <= 14; y++) {
            boolean shell = x == 1 || z == 1 || x == 14 || z == 14 || y == 0 || y >= 13;
            helper.setBlock(x, y, z, shell ? Blocks.STONE : Blocks.WATER);
        }
        helper.runAfterDelay(40, () -> {   // let the light engine darken the chamber
            clearBosses(helper);
            Vec3 eye = helper.absoluteVec(new Vec3(8.5, 10.2, 8.5));
            player.moveTo(eye.x, eye.y, eye.z, 0.0F, 90.0F);
            player.getMainHandItem().getItem().use(player.level(), player, InteractionHand.MAIN_HAND);
            helper.assertTrue(count(helper, ModEntities.GIANT_GLOW_SQUID.get()) == 1, "the closed chamber is dark enough, got "
                    + count(helper, ModEntities.GIANT_GLOW_SQUID.get()));
            helper.assertTrue(player.getMainHandItem().isEmpty(), "the call is used");
            cleanUp(helper, ModEntities.GIANT_GLOW_SQUID.get());
            helper.succeed();
        });
    }

    // ---------- offerings on the altars (real right clicks through ServerPlayerGameMode) ----------

    private static net.minecraft.world.InteractionResult rightClick(GameTestHelper helper, ServerPlayer player, BlockPos rel) {
        BlockPos abs = helper.absolutePos(rel);
        return player.gameMode.useItemOn(player, helper.getLevel(), player.getMainHandItem(), InteractionHand.MAIN_HAND,
                new BlockHitResult(Vec3.atCenterOf(abs).add(0, 0.5, 0), Direction.UP, abs, false));
    }

    private static int offeringsOn(GameTestHelper helper, BlockPos rel) {
        return com.Momik.usless_mobs.ritual.RitualOfferings.at(helper.getLevel(), helper.absolutePos(rel)).size();
    }

    @GameTest(template = "umr_arena_16", batch = "umr_ritual_living_offerings", timeoutTicks = 60)
    public static void livingAltarShowsOfferingsAndTheCrystalStartsTheFight(GameTestHelper helper) {
        clearBosses(helper);
        floor(helper, 16, Blocks.STONE);
        BlockPos moss = new BlockPos(8, 1, 8);
        helper.setBlock(moss, Blocks.MOSS_BLOCK);
        ServerPlayer first = TestPlayers.survival(helper);
        ServerPlayer second = TestPlayers.survival(helper);

        first.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(ModItems.LIVING_TISSUE.get(), 2));
        rightClick(helper, first, moss);
        rightClick(helper, first, moss);
        helper.assertTrue(offeringsOn(helper, moss) == 1 && first.getMainHandItem().getCount() == 1,
                "one tissue lies on the altar (shown as an item display), a second is refused");

        first.setItemInHand(InteractionHand.MAIN_HAND, ItemStack.EMPTY);
        first.setShiftKeyDown(true);
        rightClick(helper, first, moss);
        first.setShiftKeyDown(false);
        helper.assertTrue(offeringsOn(helper, moss) == 0 && offerings(first, ModItems.LIVING_TISSUE.get()) == 1, "taken back by its owner");

        first.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(ModItems.LIVING_TISSUE.get()));
        rightClick(helper, first, moss);
        second.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(ModItems.FROST_CORE.get()));
        rightClick(helper, second, moss);
        helper.assertTrue(offeringsOn(helper, moss) == 2, "two players laid tissue and frost core together");
        first.setItemInHand(InteractionHand.MAIN_HAND, ItemStack.EMPTY);
        first.setShiftKeyDown(true);
        rightClick(helper, first, moss);   // takes back only its own: the tissue
        first.setShiftKeyDown(false);
        helper.assertTrue(offeringsOn(helper, moss) == 1 && com.Momik.usless_mobs.ritual.RitualOfferings.has(helper.getLevel(),
                helper.absolutePos(moss), ModItems.FROST_CORE.get()), "a player cannot take another player's offering");
        // saved with the world: the display keeps altar, owner and item in its saved data
        var display = com.Momik.usless_mobs.ritual.RitualOfferings.at(helper.getLevel(), helper.absolutePos(moss)).get(0);
        var saved = display.saveWithoutId(new net.minecraft.nbt.CompoundTag()).getCompound("ForgeData");
        helper.assertTrue(saved.contains(com.Momik.usless_mobs.ritual.RitualOfferings.ITEM_KEY)
                && saved.contains(com.Momik.usless_mobs.ritual.RitualOfferings.ALTAR_KEY), "offering data is saved with the entity");

        first.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(ModItems.LIVING_TISSUE.get()));
        rightClick(helper, first, moss);
        first.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(ModItems.NATURE_CRYSTAL.get()));
        rightClick(helper, first, moss);
        helper.assertTrue(count(helper, ModEntities.LIVING_BOSS.get()) == 1, "the crystal starts the fight");
        helper.assertTrue(offeringsOn(helper, moss) == 0 && first.getMainHandItem().isEmpty(), "offerings and crystal are used once");
        cleanUp(helper, ModEntities.LIVING_BOSS.get());
        cleanUp(helper, ModEntities.ROOT_SPIRIT.get());
        helper.succeed();
    }

    @GameTest(template = "umr_arena_16", batch = "umr_ritual_witch_offerings", timeoutTicks = 60)
    public static void brewingStandTakesOfferingsButStillBrews(GameTestHelper helper) {
        clearBosses(helper);
        floor(helper, 16, Blocks.STONE);
        BlockPos stand = new BlockPos(8, 1, 8);
        helper.setBlock(stand, Blocks.BREWING_STAND);
        ServerPlayer player = TestPlayers.survival(helper);

        player.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(net.minecraft.world.item.Items.BLAZE_POWDER));
        rightClick(helper, player, stand);
        helper.assertTrue(player.containerMenu instanceof net.minecraft.world.inventory.BrewingStandMenu,
                "an ordinary item still opens the brewing stand");
        player.closeContainer();
        helper.assertTrue(offeringsOn(helper, stand) == 0, "brewing items are no offerings");

        for (Item offering : new Item[]{ModItems.SHADOWTOOTH.get(), ModItems.GLOW_FLARE.get(), ModItems.AXOLOTL_GILLS.get()}) {
            player.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(offering));
            rightClick(helper, player, stand);
        }
        helper.assertTrue(offeringsOn(helper, stand) == 3 && !(player.containerMenu instanceof net.minecraft.world.inventory.BrewingStandMenu),
                "three offerings lie on the stand and no menu opened");
        player.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(ModItems.NATURE_CRYSTAL.get()));
        rightClick(helper, player, stand);
        helper.assertTrue(count(helper, ModEntities.WITCH_BOSS.get()) == 1, "the crystal on the stand calls the witch (not the brewing menu)");
        helper.assertTrue(offeringsOn(helper, stand) == 0 && player.getMainHandItem().isEmpty(), "offerings and crystal are used once");
        cleanUp(helper, ModEntities.WITCH_BOSS.get());
        cleanUp(helper, ModEntities.WITCH_HOUND.get());
        cleanUp(helper, ModEntities.WITCH_DECOY.get());
        helper.succeed();
    }
}
