package com.Momik.usless_mobs.gametest;

import com.Momik.usless_mobs.allegiance.AllegiancePath;
import com.Momik.usless_mobs.allegiance.AllegianceUtil;
import com.Momik.usless_mobs.registry.ModBlocks;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.level.block.Block;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

/**
 * One survival run per path, from the first material to the True gear and the path crown (see {@link PathChain}:
 * real recipes and smithing, real kills of mobs and bosses with their real drops, real chest loot of the world
 * features, the void crystal's blood awakening, the living raid, the Balanced Crown and the altar). Each run has its
 * own batch: it kills and clears mobs around its arena. The altars allow every path once per world, so each path
 * test chooses a different one.
 */
@GameTestHolder("usless_mobs")
@PrefixGameTestTemplate(false)
public final class PathRunGameTests {
    private static final org.slf4j.Logger LOGGER = com.mojang.logging.LogUtils.getLogger();

    private static void report(String path, PathChain chain) {
        LOGGER.info("PATHRUN path={} {} steps={}", path, chain.summary(), String.join(" > ", chain.log));
    }

    private static void expect(GameTestHelper helper, PathChain chain, String... items) {
        for (String item : items) {
            helper.assertTrue(chain.has(item), "the run ended without " + item + " (" + chain.summary() + ")");
        }
    }

    private static void crownAndAltar(GameTestHelper helper, PathChain chain, Block altar, AllegiancePath path,
                                      String combatCrown, String template, String royal, String royalBack) {
        chain.balancedCrown();
        chain.chooseAtAltar(altar);
        helper.assertTrue(AllegianceUtil.hasPath(chain.player, path), "the altar must set the " + path + " path");
        expect(helper, chain, combatCrown);
        helper.assertTrue(chain.count(template) >= 4, "the altar gives four " + template + ", got " + chain.count(template));
        chain.craft(royal);
        expect(helper, chain, royal);
        chain.craft(royalBack);
        expect(helper, chain, combatCrown);
    }

    private static final String[] PIECES = {"helmet", "chestplate", "leggings", "boots"};
    private static final net.minecraft.world.entity.EquipmentSlot[] SLOTS = {net.minecraft.world.entity.EquipmentSlot.HEAD,
            net.minecraft.world.entity.EquipmentSlot.CHEST, net.minecraft.world.entity.EquipmentSlot.LEGS,
            net.minecraft.world.entity.EquipmentSlot.FEET};

    /** All four True pieces of the path, smithed from Armor of Balance, worn together: the set's own aura must start. */
    private static void fullTrueSet(GameTestHelper helper, PathChain chain, String path, String awakened,
                                    net.minecraft.world.effect.MobEffect bonus) {
        for (String piece : PIECES) {
            String item = "true_" + path + "_" + piece;
            if (!chain.has(item)) {
                chain.smith(item + "_smithing", "true_" + path + "_template", "armor_of_balance_" + piece, awakened);
            }
        }
        net.minecraft.server.level.ServerPlayer wearer = chain.player;
        for (int i = 0; i < PIECES.length; i++) {
            wearer.setItemSlot(SLOTS[i], chain.take("true_" + path + "_" + PIECES[i]));
        }
        net.minecraft.world.item.ItemStack chest = wearer.getItemBySlot(net.minecraft.world.entity.EquipmentSlot.CHEST);
        chest.getItem().inventoryTick(chest, wearer.level(), wearer, 38, false);
        helper.assertTrue(wearer.hasEffect(bonus), "the full True " + path + " set must give " + bonus.getDescriptionId());
        for (net.minecraft.world.entity.EquipmentSlot slot : SLOTS) {
            chain.add(wearer.getItemBySlot(slot));
            wearer.setItemSlot(slot, net.minecraft.world.item.ItemStack.EMPTY);
        }
        wearer.removeAllEffects();
        expect(helper, chain, "true_" + path + "_helmet", "true_" + path + "_chestplate", "true_" + path + "_leggings", "true_" + path + "_boots");
    }

    @GameTest(template = "umr_combat_empty", batch = "umr_path_void", timeoutTicks = 200)
    public static void voidPathFromSlimeCoreToReaperKing(GameTestHelper helper) {
        PathChain chain = new PathChain(helper);
        chain.smith("true_void_sword_smithing", "true_void_template", "void_slime_core_sword", "living_core");
        chain.smith("true_void_chestplate_smithing", "true_void_template", "armor_of_balance_chestplate", "awakened_void_crystal");
        expect(helper, chain, "true_void_sword", "true_void_chestplate");
        fullTrueSet(helper, chain, "void", "awakened_void_crystal", net.minecraft.world.effect.MobEffects.DAMAGE_BOOST);
        crownAndAltar(helper, chain, ModBlocks.VOID_ALTAR.get(), AllegiancePath.VOID,
                "void_reaper_king", "true_void_template", "royal_void_crown", "royal_void_crown_combat");
        report("void", chain);
        helper.succeed();
    }

    @GameTest(template = "umr_combat_empty", batch = "umr_path_celestial", timeoutTicks = 200)
    public static void celestialPathFromCelestialSlimeToGodKing(GameTestHelper helper) {
        PathChain chain = new PathChain(helper);
        chain.smith("true_celestial_sword_smithing", "true_celestial_template", "celestial_slime_core_sword", "living_core");
        chain.smith("true_celestial_helmet_smithing", "true_celestial_template", "armor_of_balance_helmet", "awakened_celestial_crystal");
        expect(helper, chain, "true_celestial_sword", "true_celestial_helmet");
        fullTrueSet(helper, chain, "celestial", "awakened_celestial_crystal", net.minecraft.world.effect.MobEffects.MOVEMENT_SPEED);
        crownAndAltar(helper, chain, ModBlocks.CELESTIAL_ALTAR.get(), AllegiancePath.CELESTIAL,
                "god_king", "true_celestial_template", "royal_celestial_crown", "royal_celestial_crown_combat");
        report("celestial", chain);
        helper.succeed();
    }

    @GameTest(template = "umr_combat_empty", batch = "umr_path_living", timeoutTicks = 200)
    public static void livingPathFromTissueToLivingKing(GameTestHelper helper) {
        PathChain chain = new PathChain(helper);
        chain.smith("living_axe_smithing", "true_living_template", "minecraft:netherite_axe", "awakened_living_crystal");
        chain.smith("true_living_axe_smithing", "true_living_template", "living_axe", "living_core");
        chain.smith("true_living_boots_smithing", "true_living_template", "armor_of_balance_boots", "awakened_living_crystal");
        chain.smith("true_living_leggings_smithing", "true_living_template", "armor_of_balance_leggings", "awakened_living_crystal");
        expect(helper, chain, "true_living_axe", "true_living_boots", "true_living_leggings");
        fullTrueSet(helper, chain, "living", "awakened_living_crystal", net.minecraft.world.effect.MobEffects.DAMAGE_RESISTANCE);
        crownAndAltar(helper, chain, ModBlocks.LIVING_ALTAR.get(), AllegiancePath.LIVING,
                "living_king", "true_living_template", "royal_living_crown", "royal_living_crown_combat");
        report("living", chain);
        helper.succeed();
    }

    /** The Balance gear: catalyst and Balance template turn path gear into Balance gear (sword and scythe). */
    @GameTest(template = "umr_combat_empty", batch = "umr_path_balance", timeoutTicks = 200)
    public static void balancePathGearFromCatalystAndTemplate(GameTestHelper helper) {
        PathChain chain = new PathChain(helper);
        chain.smith("balance_slime_core_sword_smithing", "balance_upgrade_template", "celestial_slime_core_sword", "balance_catalyst");
        chain.craft("sith_scythe");
        chain.smith("voidbound_scythe_smithing", "void_vitality_template", "sith_scythe", "awakened_void_crystal");
        chain.smith("balance_scythe_smithing", "balance_upgrade_template", "voidbound_scythe", "balance_catalyst");
        // a second Balance template without a second King: the duplication recipe
        chain.need("balance_upgrade_template", 1);
        int before = chain.count("balance_upgrade_template");
        chain.craft("balance_upgrade_template_duplizieren");
        helper.assertTrue(chain.count("balance_upgrade_template") == before + 1, "duplication must turn one template into two");
        expect(helper, chain, "balance_slime_core_sword", "balance_scythe");
        report("balance", chain);
        helper.succeed();
    }
}
