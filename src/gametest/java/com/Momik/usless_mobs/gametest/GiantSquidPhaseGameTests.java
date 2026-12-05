package com.Momik.usless_mobs.gametest;

import com.Momik.usless_mobs.entity.GiantGlowSquidEntity;
import com.Momik.usless_mobs.entity.GiantSquidEntity;
import com.Momik.usless_mobs.registry.ModEntities;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.network.chat.contents.TranslatableContents;
import net.minecraft.world.BossEvent;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

/**
 * Giant squid boss phases: health thresholds switch STALKING -> HUNT -> FRENZY once each, every switch is
 * a roar during which the squid takes no damage, the boss bar text and colour follow the phase, and the
 * desperation move (maelstrom) fires once under 12 %. The glow squid inherits all of it with its own colours.
 */
@GameTestHolder("usless_mobs")
@PrefixGameTestTemplate(false)
public final class GiantSquidPhaseGameTests {
    @GameTest(template = "umr_combat_empty", timeoutTicks = 260)
    public static void giantSquidPhasesSwitchWithRoarAndBossBar(GameTestHelper helper) {
        run(helper, false,
                BossEvent.BossBarColor.PINK, BossEvent.BossBarColor.RED);
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 260)
    public static void giantGlowSquidInheritsThePhases(GameTestHelper helper) {
        run(helper, true, BossEvent.BossBarColor.GREEN, BossEvent.BossBarColor.WHITE);
    }

    private static void run(GameTestHelper helper, boolean glow, BossEvent.BossBarColor huntColor, BossEvent.BossBarColor frenzyColor) {
        // a glass-walled pool: the squid stays in water (stranded it would flop off the test floor)
        for (int x = 0; x < 8; x++) for (int z = 0; z < 8; z++) {
            helper.setBlock(x, 0, z, Blocks.STONE);
            boolean wall = x == 0 || z == 0 || x == 7 || z == 7;
            for (int y = 1; y <= 4; y++) helper.setBlock(x, y, z, wall ? Blocks.GLASS : Blocks.WATER);
        }
        GiantSquidEntity squid = glow
                ? helper.spawn(ModEntities.GIANT_GLOW_SQUID.get(), new Vec3(4, 1.1, 4))
                : helper.spawn(ModEntities.GIANT_SQUID.get(), new Vec3(4, 1.1, 4));
        helper.assertTrue(glow == squid instanceof GiantGlowSquidEntity, "Wrong entity class");
        helper.runAtTickTime(3, () -> {
            helper.assertTrue(squid.phase() == GiantSquidEntity.Phase.STALKING, "Full health must be STALKING");
            squid.setHealth(squid.getMaxHealth() * 0.6F);
        });
        helper.runAtTickTime(6, () -> {
            helper.assertTrue(squid.phase() == GiantSquidEntity.Phase.HUNT, "60 % must switch to HUNT");
            helper.assertTrue(squid.isPhaseTransitioning(), "Phase change must roar");
            float before = squid.getHealth();
            squid.hurt(helper.getLevel().damageSources().generic(), 20.0F);
            helper.assertTrue(squid.getHealth() == before, "Health changed during the roar");
            helper.assertTrue(squid.bossBarColor() == huntColor, "Hunt colour " + squid.bossBarColor());
            helper.assertTrue(squid.bossBarName().getContents() instanceof TranslatableContents t
                    && t.getKey().equals("boss.usless_mobs.giant_squid.hunt"), "Hunt boss bar text");
        });
        helper.runAtTickTime(6 + GiantSquidEntity.TRANSITION_TICKS + 2, () -> {
            helper.assertFalse(squid.isPhaseTransitioning(), "Roar must end");
            helper.assertTrue(squid.isInWater(), "Squid left the pool");
            // vanilla Squid.hurt returns false without an attacking mob, so measure the health instead
            float before = squid.getHealth();
            squid.hurt(helper.getLevel().damageSources().generic(), 5.0F);
            helper.assertTrue(squid.getHealth() < before, "Damage again after the roar");
            squid.setHealth(squid.getMaxHealth() * 0.3F);
        });
        helper.runAtTickTime(6 + GiantSquidEntity.TRANSITION_TICKS + 6, () -> {
            helper.assertTrue(squid.phase() == GiantSquidEntity.Phase.FRENZY, "30 % must switch to FRENZY");
            helper.assertTrue(squid.isPhaseTransitioning(), "Frenzy must roar");
            helper.assertTrue(squid.bossBarColor() == frenzyColor, "Frenzy colour " + squid.bossBarColor());
        });
        int later = 6 + 2 * GiantSquidEntity.TRANSITION_TICKS + 10;
        helper.runAtTickTime(later, () -> {
            helper.assertFalse(squid.isPhaseTransitioning(), "Frenzy roar must end");
            helper.assertFalse(squid.isDesperationUsed(), "No desperation above 12 %");
            squid.setHealth(squid.getMaxHealth() * 0.1F);
        });
        helper.runAtTickTime(later + 4, () -> {
            helper.assertTrue(squid.isDesperationUsed(), "Desperation must fire under 12 %");
            helper.assertTrue(squid.isPhaseTransitioning(), "Desperation starts with a roar");
            helper.assertTrue(squid.phase() == GiantSquidEntity.Phase.FRENZY, "Phase never goes back");
            helper.succeed();
        });
    }
}
