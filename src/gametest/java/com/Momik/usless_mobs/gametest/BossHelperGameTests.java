package com.Momik.usless_mobs.gametest;

import com.Momik.usless_mobs.entity.WitchBossEntity;
import com.Momik.usless_mobs.event.KingSlimeRetry;
import com.Momik.usless_mobs.item.KingSlimeSpawnerItem;
import com.Momik.usless_mobs.registry.ModBlocks;
import com.Momik.usless_mobs.registry.ModEntities;
import com.Momik.usless_mobs.registry.ModItems;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.animal.Rabbit;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

/** Witch helpers (hound interruption, readable decoys) and the King Slime's second try after a lost fight. */
@GameTestHolder("usless_mobs")
@PrefixGameTestTemplate(false)
public final class BossHelperGameTests {

    @GameTest(template = "umr_arena_16", batch = "umr_helper_witch", timeoutTicks = 40)
    public static void aSlainHoundBreaksHerSpellButOnlyNowAndThen(GameTestHelper helper) {
        RitualGameTests.clearBosses(helper);
        for (int x = 0; x < 16; x++) for (int z = 0; z < 16; z++) helper.setBlock(x, 0, z, Blocks.STONE);
        ServerPlayer player = TestPlayers.survival(helper);
        WitchBossEntity witch = helper.spawn(ModEntities.WITCH_BOSS.get(), new Vec3(8.5, 1, 8.5));
        witch.setNoAi(true);
        witch.beginTestSpell(player);
        helper.assertTrue(witch.isPreparingSpell(), "fixture: a spell is being prepared");
        helper.assertTrue(witch.houndSlain() && !witch.isPreparingSpell(), "a fallen hound breaks the spell");
        witch.beginTestSpell(player);
        helper.assertFalse(witch.houndSlain(), "a second hound right after does not: the group cannot lock her");
        helper.assertTrue(witch.isPreparingSpell(), "the second spell goes on");

        // decoys: hitting the real witch among them pops them and opens her up
        for (int i = 0; i < 2; i++) {
            Rabbit decoy = helper.spawn(ModEntities.WITCH_DECOY.get(), new Vec3(4.5 + i * 2, 1, 4.5));
            decoy.getPersistentData().putBoolean(WitchBossEntity.DECOY_KEY, true);
            decoy.getPersistentData().putInt(WitchBossEntity.DECOY_TICKS_KEY, WitchBossEntity.DECOY_TICKS);
            decoy.getPersistentData().putUUID(WitchBossEntity.DECOY_OWNER_KEY, witch.getUUID());
        }
        witch.invulnerableTime = 0;
        witch.hurt(helper.getLevel().damageSources().playerAttack(player), 2.0F);
        helper.assertTrue(witch.revealTicks() > 0, "spotting the real witch gives an attack window");
        helper.assertTrue(helper.getLevel().getEntitiesOfClass(Rabbit.class, witch.getBoundingBox().inflate(16),
                r -> r.isAlive() && r.getPersistentData().hasUUID(WitchBossEntity.DECOY_OWNER_KEY)).isEmpty(), "her decoys are gone");
        helper.assertTrue(WitchBossEntity.DECOY_TICKS >= 80 && WitchBossEntity.DECOY_TICKS <= 120, "decoys stand four to six seconds");
        witch.discard();
        helper.succeed();
    }

    @GameTest(template = "umr_arena_16", batch = "umr_helper_king_retry", timeoutTicks = 40)
    public static void aLostKingFightGivesTheSummonerBackOnce(GameTestHelper helper) {
        RitualGameTests.clearBosses(helper);
        for (int x = 0; x < 16; x++) for (int z = 0; z < 16; z++) helper.setBlock(x, 0, z, Blocks.STONE);
        BlockPos altar = new BlockPos(8, 1, 8);
        helper.setBlock(altar, ModBlocks.GOLDENER_SCHLEIMBLOCK.get());
        ServerPlayer caller = TestPlayers.survival(helper);
        ServerPlayer other = TestPlayers.survival(helper);
        LivingEntity king = KingSlimeSpawnerItem.ritual(helper.getLevel(), helper.absolutePos(altar), caller);
        helper.assertTrue(king != null, "fixture: the King Slime is summoned by the caller");
        helper.assertTrue(KingSlimeRetry.onCallerDefeated(helper.getLevel(), other) == 0, "another player's death changes nothing");
        helper.assertTrue(king.isAlive(), "the king stays");
        helper.assertTrue(KingSlimeRetry.onCallerDefeated(helper.getLevel(), caller) == 1 && !king.isAlive(),
                "the caller fell: the King Slime retreats");
        helper.assertTrue(KingSlimeRetry.giveRetry(caller), "after respawning the caller gets the summoner back");
        int summoners = 0;
        for (int i = 0; i < caller.getInventory().getContainerSize(); i++) {
            if (caller.getInventory().getItem(i).is(ModItems.KING_SLIME_SPAWNER.get())) summoners += caller.getInventory().getItem(i).getCount();
        }
        helper.assertTrue(summoners == 1, "exactly one summoner, got " + summoners);
        helper.assertFalse(KingSlimeRetry.giveRetry(caller), "only once per lost fight");
        RitualGameTests.clearBosses(helper);
        helper.getLevel().getEntitiesOfClass(com.Momik.usless_mobs.entity.BlueSlimeEntity.class,
                new net.minecraft.world.phys.AABB(helper.absolutePos(altar)).inflate(20)).forEach(e -> e.discard());
        helper.succeed();
    }

    @GameTest(template = "umr_arena_16", timeoutTicks = 20)
    public static void theGlowTrophyRevealsOnlyNearbyCreaturesInWater(GameTestHelper helper) {
        for (int x = 2; x <= 13; x++) for (int z = 2; z <= 6; z++) for (int y = 1; y <= 3; y++) helper.setBlock(x, y, z, Blocks.WATER);
        LivingEntity near = helper.spawn(ModEntities.LIVING_SQUID.get(), new Vec3(4.5, 2, 4.5));
        LivingEntity far = helper.spawn(ModEntities.LIVING_SQUID.get(), new Vec3(4.5, 2, 4.5));
        far.moveTo(helper.absoluteVec(new Vec3(4.5, 2, 4.5)).add(30, 0, 0));
        LivingEntity dry = helper.spawn(net.minecraft.world.entity.EntityType.ZOMBIE, new Vec3(4.5, 1, 10.5));
        int lit = com.Momik.usless_mobs.event.SurvivalRewardsHandler.glowAround(helper.getLevel(), helper.absoluteVec(new Vec3(4.5, 2, 4.5)));
        helper.assertTrue(near.hasEffect(net.minecraft.world.effect.MobEffects.GLOWING), "a creature in water nearby glows");
        helper.assertFalse(far.hasEffect(net.minecraft.world.effect.MobEffects.GLOWING), "nothing beyond twelve blocks");
        helper.assertFalse(dry.hasEffect(net.minecraft.world.effect.MobEffects.GLOWING), "nothing out of the water");
        helper.assertTrue(lit >= 1, "lit " + lit);
        near.discard(); far.discard(); dry.discard();
        helper.succeed();
    }
}
