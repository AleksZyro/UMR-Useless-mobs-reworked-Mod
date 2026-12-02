package com.Momik.usless_mobs.gametest;

import com.Momik.usless_mobs.registry.ModEntities;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.entity.monster.Slime;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

/**
 * The hurt-warp of the Ender Slime (and the Celestial Slime, which inherits it) dodged /kill about half the time.
 * Damage that bypasses invulnerability (/kill, the void) must always land. Ten slimes each: a 0.55 dodge chance
 * would let one survive with near certainty.
 */
@GameTestHolder("usless_mobs")
@PrefixGameTestTemplate(false)
public final class EnderSlimeKillGameTests {
    @GameTest(template = "umr_combat_empty", timeoutTicks = 40)
    public static void enderAndCelestialSlimesCannotWarpAwayFromKill(GameTestHelper helper) {
        for (int x = 0; x < 8; x++) for (int z = 0; z < 8; z++) helper.setBlock(x, 0, z, Blocks.STONE);
        for (int i = 0; i < 10; i++) {
            for (Slime slime : new Slime[]{
                    helper.spawn(ModEntities.ENDER_SCHLEIM.get(), new Vec3(2.5, 1, 2.5)),
                    helper.spawn(ModEntities.CELESTIAL_SLIME.get(), new Vec3(5.5, 1, 5.5))}) {
                slime.kill();
                helper.assertFalse(slime.isAlive(), slime.getType().getDescriptionId() + " survived /kill");
            }
        }
        helper.succeed();
    }
}
