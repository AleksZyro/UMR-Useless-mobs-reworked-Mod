package com.Momik.usless_mobs.gametest;

import com.Momik.usless_mobs.item.SiteCompassItem;
import com.Momik.usless_mobs.registry.ModItems;
import com.Momik.usless_mobs.world.FeatureSites;
import com.Momik.usless_mobs.world.FeatureSites.Site;
import java.util.Optional;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.levelgen.feature.ConfiguredFeature;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

/**
 * The Ortskompass: a placed world feature records itself in {@link FeatureSites}, the compass points to it, sneak +
 * use switches the site, and an End site asked for in the Overworld gives no target.
 */
@GameTestHolder("usless_mobs")
@PrefixGameTestTemplate(false)
public final class SiteCompassGameTests {

    @GameTest(template = "umr_combat_empty", batch = "umr_site_compass", timeoutTicks = 40)
    public static void aPlacedSlimeCaveIsFoundByTheSiteCompass(GameTestHelper helper) {
        for (int x = 0; x < 8; x++) for (int z = 0; z < 8; z++) for (int y = 0; y < 4; y++) helper.setBlock(x, y, z, Blocks.STONE);
        ServerLevel level = helper.getLevel();
        BlockPos origin = helper.absolutePos(new BlockPos(4, 1, 4));
        ConfiguredFeature<?, ?> cave = level.registryAccess().registryOrThrow(Registries.CONFIGURED_FEATURE)
                .get(new ResourceLocation("usless_mobs", "slime_cave"));
        helper.assertTrue(cave != null, "configured feature usless_mobs:slime_cave missing");
        helper.assertTrue(cave.place(level, level.getChunkSource().getGenerator(), level.getRandom(), origin),
                "the slime cave did not place on solid stone");

        FeatureSites sites = FeatureSites.get(level.getServer());
        Optional<BlockPos> recorded = sites.nearest(Site.SLIME_CAVE, origin);
        // the test world persists: an earlier run may already have recorded a cave here (sites within 32 blocks merge)
        int merge = FeatureSites.MERGE_DISTANCE;
        helper.assertTrue(recorded.isPresent() && recorded.get().distSqr(origin) < (double) merge * merge,
                "the placement was not recorded: " + recorded);
        BlockPos site = recorded.get();

        ServerPlayer player = TestPlayers.survival(helper);
        ItemStack compass = new ItemStack(ModItems.SITE_COMPASS.get());
        player.setItemInHand(InteractionHand.MAIN_HAND, compass);
        compass.use(level, player, InteractionHand.MAIN_HAND);
        helper.assertTrue(compass.hasTag() && compass.getTag().getInt("TargetX") == site.getX()
                && compass.getTag().getInt("TargetZ") == site.getZ(), "the compass must aim at the cave " + site + ", tag " + compass.getTag());

        player.getCooldowns().removeCooldown(compass.getItem());
        player.setShiftKeyDown(true);
        compass.use(level, player, InteractionHand.MAIN_HAND);
        helper.assertTrue(SiteCompassItem.site(compass) == Site.LIVING_GROVE, "sneak + use must switch to the next site");
        helper.assertFalse(compass.getTag().contains("TargetX"), "switching clears the old target");

        compass.getTag().putString(SiteCompassItem.SITE_TAG, Site.VOID_SHRINE.key());
        player.setShiftKeyDown(false);
        compass.use(level, player, InteractionHand.MAIN_HAND);
        helper.assertFalse(compass.getTag().contains("TargetX"), "an End site has no target in the Overworld");
        helper.succeed();
    }
}
