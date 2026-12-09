package com.Momik.usless_mobs.gametest;

import com.Momik.usless_mobs.item.CorruptedLureItem;
import com.Momik.usless_mobs.registry.ModItems;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.monster.Zombie;
import net.minecraft.world.level.block.Blocks;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;
import net.mysith.silverfish.CorruptedSilverfishEntity;
import net.mysith.silverfish.CorruptedSilverfishQueenEntity;

/**
 * The Silberfisch-Königin: the lure is crafted from the common corrupted silverfish drops, calls her on deep stone,
 * she hatches brood up to her cap and her death always leaves 9 to 11 corrupted shards (one Corrupted Crystal).
 */
@GameTestHolder("usless_mobs")
@PrefixGameTestTemplate(false)
public final class SilverfishQueenGameTests {

    @GameTest(template = "umr_combat_empty", batch = "umr_silverfish_queen", timeoutTicks = 60)
    public static void theLureCallsTheQueenAndSheAlwaysDropsShards(GameTestHelper helper) {
        PathChain chain = new PathChain(helper);
        chain.need("corrupted_lure", 1);   // recipe: infested stone fragments, silver dust, ender eye

        BlockPos stone = helper.absolutePos(new BlockPos(4, 0, 6));
        helper.assertTrue(stone.getY() < CorruptedLureItem.MAX_Y, "the test floor must count as deep stone (y " + stone.getY() + ")");
        CorruptedSilverfishQueenEntity queen = CorruptedLureItem.summon(helper.getLevel(), stone, chain.player);
        helper.assertTrue(queen != null && queen.isAlive(), "the lure must call the queen");
        helper.assertTrue(queen.getMaxHealth() >= 90.0F, "the queen is a boss, health " + queen.getMaxHealth());

        Zombie target = helper.spawn(net.minecraft.world.entity.EntityType.ZOMBIE, new net.minecraft.world.phys.Vec3(2.5, 1, 2.5));
        queen.setTarget(target);
        int first = queen.hatchBrood(helper.getLevel());
        helper.assertTrue(first == 2, "she hatches two brood, got " + first);
        int total = first;
        for (int i = 0; i < 5; i++) total += queen.hatchBrood(helper.getLevel());
        helper.assertTrue(total == CorruptedSilverfishQueenEntity.BROOD_CAP, "brood stops at the cap, hatched " + total);
        helper.assertTrue(helper.getLevel().getEntitiesOfClass(CorruptedSilverfishEntity.class, queen.getBoundingBox().inflate(12),
                e -> !(e instanceof CorruptedSilverfishQueenEntity)).size() == CorruptedSilverfishQueenEntity.BROOD_CAP, "brood in the world");

        int before = chain.count("corrupted_shard");
        chain.killEntity(queen);
        int shards = chain.count("corrupted_shard") - before;
        helper.assertTrue(shards >= 9 && shards <= 12, "the queen drops 9 to 11 shards (plus a possible normal one), got " + shards);
        target.discard();
        helper.succeed();
    }

    @GameTest(template = "umr_combat_empty", batch = "umr_silverfish_queen", timeoutTicks = 20)
    public static void theLureRefusesShallowOrSoftGround(GameTestHelper helper) {
        helper.setBlock(1, 0, 1, Blocks.DIRT);
        ServerPlayer player = TestPlayers.survival(helper);
        helper.assertFalse(CorruptedLureItem.isDeepStone(helper.getLevel(), helper.absolutePos(new BlockPos(1, 0, 1))),
                "dirt is not deep stone");
        helper.succeed();
    }
}
