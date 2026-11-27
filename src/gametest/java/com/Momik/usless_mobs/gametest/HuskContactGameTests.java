package com.Momik.usless_mobs.gametest;

import com.Momik.usless_mobs.entity.RootedHuskEntity;
import com.Momik.usless_mobs.registry.ModEntities;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.Difficulty;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.animal.Cow;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

/** Real server ticks and damage, isolated from target selection/navigation. */
@GameTestHolder("usless_mobs")
@PrefixGameTestTemplate(false)
public final class HuskContactGameTests {
    private enum Change { NONE, TARGET, NO_AI, DISTANCE, WALL, REMOVED, KILLED }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 40)
    public static void delayedSingleHit(GameTestHelper helper) { run(helper, Change.NONE); }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 40)
    public static void targetChanged(GameTestHelper helper) { run(helper, Change.TARGET); }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 40)
    public static void aiDisabled(GameTestHelper helper) { run(helper, Change.NO_AI); }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 40)
    public static void targetMovedAway(GameTestHelper helper) { run(helper, Change.DISTANCE); }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 40)
    public static void wallBlocksContact(GameTestHelper helper) { run(helper, Change.WALL); }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 40)
    public static void targetRemoved(GameTestHelper helper) { run(helper, Change.REMOVED); }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 40)
    public static void attackerKilled(GameTestHelper helper) { run(helper, Change.KILLED); }

    private static Cow target(GameTestHelper helper, double x) {
        Cow cow = helper.spawn(EntityType.COW, new Vec3(x, 1, 4.5));
        cow.setNoAi(true);
        cow.setNoGravity(true);
        cow.getAttribute(Attributes.MAX_HEALTH).setBaseValue(100);
        cow.getAttribute(Attributes.KNOCKBACK_RESISTANCE).setBaseValue(1);
        cow.setHealth(100);
        return cow;
    }

    private static void run(GameTestHelper helper, Change change) {
        helper.getLevel().getServer().setDifficulty(Difficulty.NORMAL, true);
        for (int x = 0; x < 8; x++) for (int z = 0; z < 8; z++) {
            helper.setBlock(x, 0, z, Blocks.STONE);
        }
        RootedHuskEntity husk = helper.spawn(ModEntities.ROOTED_HUSK.get(), new Vec3(3.7, 1, 4.5));
        husk.goalSelector.removeAllGoals(goal -> true);
        husk.targetSelector.removeAllGoals(goal -> true);
        husk.setNoGravity(true);
        husk.getAttribute(Attributes.MOVEMENT_SPEED).setBaseValue(0);
        husk.setItemSlot(EquipmentSlot.MAINHAND, new ItemStack(Items.IRON_AXE));
        Cow original = target(helper, 5.1);
        Cow alternative = target(helper, 6.8);
        husk.setTarget(original);
        helper.runAtTickTime(5, () -> {
            helper.assertTrue(husk.hasLineOfSight(original), "Fixture must start with clear sight");
            helper.assertTrue(husk.doHurtTarget(original), "Fixture must start an axe windup");
            helper.assertTrue(husk.isAxeAttacking(), "Windup was not activated");
            helper.assertTrue(original.getHealth() == 100, "Damage happened before windup");
        });
        helper.runAtTickTime(7, () -> {
            switch (change) {
                case TARGET -> husk.setTarget(alternative);
                case NO_AI -> husk.setNoAi(true);
                case DISTANCE -> original.setPos(helper.absoluteVec(new Vec3(7, 1, 4.5)));
                case WALL -> {
                    // Narrow collision post fits BETWEEN both bodies, so this
                    // checks sight without introducing suffocation damage.
                    for (int y = 1; y <= 3; y++) helper.setBlock(4, y, 4, Blocks.IRON_BARS);
                    helper.assertTrue(!husk.hasLineOfSight(original), "Wall fixture did not block sight");
                }
                case REMOVED -> original.discard();
                case KILLED -> husk.kill();
                default -> { }
            }
        });
        helper.runAtTickTime(10, () -> {
            helper.assertTrue(original.getHealth() == 100, "Early damage before contact phase");
            if (change == Change.NO_AI) husk.setNoAi(false);
        });
        helper.runAtTickTime(22, () -> {
            float expected = change == Change.NONE ? 89 : 100;
            helper.assertTrue(original.getHealth() == expected,
                    change + ": expected health " + expected + " but got " + original.getHealth());
            helper.assertTrue(alternative.getHealth() == 100, "Old windup transferred damage to new target");
            helper.assertTrue(original.hasEffect(MobEffects.HUNGER) == (change == Change.NONE),
                    "Hunger effect did not follow the successful contact");
            if (change != Change.KILLED) helper.assertTrue(!husk.isAxeAttacking(), "Windup did not finish/cancel");
            helper.succeed();
        });
    }
}
