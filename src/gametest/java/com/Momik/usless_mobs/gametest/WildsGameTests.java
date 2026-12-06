package com.Momik.usless_mobs.gametest;

import com.Momik.usless_mobs.registry.ModItems;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

/** The UMR core advancement tab (usless_mobs:wilds/*) and the Giant Ink Heart, which used to be a drop without a use. */
@GameTestHolder("usless_mobs")
@PrefixGameTestTemplate(false)
public final class WildsGameTests {
    private static final String[] WILDS = {"root", "blue_slime", "golden_slime", "nature_relic", "all_relics", "bear_claw",
            "bearclaw_necklace", "web_cave_spider", "frost_stray", "rooted_husk", "coral_drowned", "tentacle",
            "kraken_call", "giant_squid", "giant_glow_squid", "lord_of_the_deep"};

    @GameTest(template = "umr_combat_empty", timeoutTicks = 20)
    public static void wildsAdvancementsAreLoaded(GameTestHelper helper) {
        for (String name : WILDS) {
            ResourceLocation id = new ResourceLocation("usless_mobs", "wilds/" + name);
            helper.assertTrue(helper.getLevel().getServer().getAdvancements().getAdvancement(id) != null, "advancement missing: " + id);
        }
        helper.succeed();
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 20)
    public static void theGiantInkHeartGivesALongDive(GameTestHelper helper) {
        ServerPlayer player = TestPlayers.survival(helper);
        player.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(ModItems.GIANT_INK_HEART.get(), 2));
        ModItems.GIANT_INK_HEART.get().use(player.level(), player, InteractionHand.MAIN_HAND);

        MobEffectInstance conduit = player.getEffect(MobEffects.CONDUIT_POWER);
        helper.assertTrue(conduit != null && conduit.getDuration() > 290 * 20, "conduit power for about 5 minutes, got " + conduit);
        helper.assertTrue(player.hasEffect(MobEffects.NIGHT_VISION), "night vision");
        helper.assertTrue(player.hasEffect(MobEffects.DOLPHINS_GRACE), "dolphin's grace");
        helper.assertTrue(player.getMainHandItem().getCount() == 1, "one heart is consumed, left " + player.getMainHandItem().getCount());
        helper.assertTrue(player.getCooldowns().isOnCooldown(ModItems.GIANT_INK_HEART.get()), "cooldown after use");

        ModItems.GIANT_INK_HEART.get().use(player.level(), player, InteractionHand.MAIN_HAND);
        helper.assertTrue(player.getMainHandItem().getCount() == 1, "no second use during the cooldown");
        helper.succeed();
    }
}
