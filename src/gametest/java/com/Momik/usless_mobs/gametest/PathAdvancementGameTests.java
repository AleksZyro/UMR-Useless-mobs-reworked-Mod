package com.Momik.usless_mobs.gametest;

import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.resources.ResourceLocation;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

/** The path progression advancements load (a typo in an item id or parent would drop them silently). */
@GameTestHolder("usless_mobs")
@PrefixGameTestTemplate(false)
public final class PathAdvancementGameTests {
    private static final String[] PATHS = {"first_awakening", "three_awakenings", "corrupted_crystal", "silverfish_queen",
            "balance_catalyst", "balance_armor", "balanced_crown", "true_gear", "royal_crown", "site_compass"};

    @GameTest(template = "umr_combat_empty", timeoutTicks = 20)
    public static void pathAdvancementsAreLoaded(GameTestHelper helper) {
        for (String name : PATHS) {
            ResourceLocation id = new ResourceLocation("usless_mobs", "paths/" + name);
            helper.assertTrue(helper.getLevel().getServer().getAdvancements().getAdvancement(id) != null, "advancement missing: " + id);
        }
        helper.succeed();
    }
}
