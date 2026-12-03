package com.Momik.usless_mobs.gametest;

import com.Momik.usless_mobs.registry.ModItems;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.monster.Zombie;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

/**
 * Every weapon's on-hit effects as its tooltip promises them (wielder without a full set): the effects land on the
 * target or the wielder with the stated strength. Plus "Kein Rückstoss" of the slime core swords and the reaper
 * scythes' kill heal and soul stacks.
 */
@GameTestHolder("usless_mobs")
@PrefixGameTestTemplate(false)
public final class WeaponEffectGameTests {

    // the target is a pig: zombies are undead and immune to poison, so poison weapons could not be checked on them
    private record Hit(ServerPlayer player, net.minecraft.world.entity.animal.Pig target) {}

    private static Hit hit(GameTestHelper helper, Item weapon) {
        for (int x = 0; x < 8; x++) for (int z = 0; z < 8; z++) helper.setBlock(x, 0, z, Blocks.STONE);
        ServerPlayer player = TestPlayers.survival(helper);
        player.setHealth(10.0F);
        ItemStack stack = new ItemStack(weapon);
        player.setItemInHand(InteractionHand.MAIN_HAND, stack);
        net.minecraft.world.entity.animal.Pig pig = helper.spawn(EntityType.PIG, new Vec3(4.5, 1, 4.5));
        pig.setNoAi(true);
        weapon.hurtEnemy(stack, pig, player);
        return new Hit(player, pig);
    }

    private static void effect(GameTestHelper helper, LivingEntity entity, MobEffect effect, int amplifier, String who) {
        helper.assertTrue(entity.hasEffect(effect), who + " lacks " + effect.getDescriptionId());
        helper.assertTrue(entity.getEffect(effect).getAmplifier() == amplifier,
                who + " " + effect.getDescriptionId() + " level " + (entity.getEffect(effect).getAmplifier() + 1));
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 20)
    public static void schleimkernSchwertSlowsAndWeakens(GameTestHelper helper) {
        Hit h = hit(helper, ModItems.SCHLEIMKERN_SCHWERT.get());
        effect(helper, h.target(), MobEffects.MOVEMENT_SLOWDOWN, 1, "target");
        effect(helper, h.target(), MobEffects.WEAKNESS, 0, "target");
        helper.succeed();
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 20)
    public static void netheriteSlimeCoreSwordGivesStrongSlowAndWeakness(GameTestHelper helper) {
        Hit h = hit(helper, ModItems.NETHERITE_SLIME_CORE_SWORD.get());
        effect(helper, h.target(), MobEffects.MOVEMENT_SLOWDOWN, 2, "target");
        effect(helper, h.target(), MobEffects.WEAKNESS, 1, "target");
        helper.succeed();
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 20)
    public static void voidExcaliburSlowsWeakensAndWithers(GameTestHelper helper) {
        Hit h = hit(helper, ModItems.VOID_SLIME_CORE_SWORD.get());
        effect(helper, h.target(), MobEffects.MOVEMENT_SLOWDOWN, 1, "target");
        effect(helper, h.target(), MobEffects.WEAKNESS, 1, "target");
        effect(helper, h.target(), MobEffects.WITHER, 0, "target");
        helper.succeed();
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 20)
    public static void celestialExcaliburMarksAndShields(GameTestHelper helper) {
        Hit h = hit(helper, ModItems.CELESTIAL_SLIME_CORE_SWORD.get());
        effect(helper, h.target(), MobEffects.GLOWING, 0, "target");
        effect(helper, h.player(), MobEffects.ABSORPTION, 0, "wielder");
        helper.succeed();
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 20)
    public static void trueVoidSwordDrainsLife(GameTestHelper helper) {
        Hit h = hit(helper, ModItems.TRUE_VOID_SWORD.get());
        effect(helper, h.target(), MobEffects.WITHER, 1, "target");
        effect(helper, h.target(), MobEffects.WEAKNESS, 0, "target");
        helper.assertTrue(h.player().getHealth() > 10.0F, "life drain must heal the wielder, health " + h.player().getHealth());
        helper.succeed();
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 20)
    public static void trueCelestialSwordLightsSlowsAndHastens(GameTestHelper helper) {
        Hit h = hit(helper, ModItems.TRUE_CELESTIAL_SWORD.get());
        effect(helper, h.target(), MobEffects.GLOWING, 0, "target");
        effect(helper, h.target(), MobEffects.MOVEMENT_SLOWDOWN, 0, "target");
        effect(helper, h.player(), MobEffects.MOVEMENT_SPEED, 0, "wielder");
        helper.succeed();
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 20)
    public static void trueLivingAxePoisonsAndHeals(GameTestHelper helper) {
        Hit h = hit(helper, ModItems.TRUE_LIVING_AXE.get());
        effect(helper, h.target(), MobEffects.POISON, 1, "target");
        effect(helper, h.player(), MobEffects.REGENERATION, 0, "wielder");
        helper.succeed();
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 20)
    public static void voidboundScytheWithersIIAndDarkens(GameTestHelper helper) {
        Hit h = hit(helper, net.mysith.registry.ModItems.VOIDBOUND_SCYTHE.get());
        effect(helper, h.target(), MobEffects.WITHER, 1, "target");
        effect(helper, h.target(), MobEffects.DARKNESS, 0, "target");
        helper.succeed();
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 20)
    public static void celestialScytheMarksWeakensAndShields(GameTestHelper helper) {
        Hit h = hit(helper, net.mysith.registry.ModItems.CELESTIAL_SCYTHE.get());
        effect(helper, h.target(), MobEffects.GLOWING, 0, "target");
        effect(helper, h.target(), MobEffects.WEAKNESS, 0, "target");
        effect(helper, h.player(), MobEffects.ABSORPTION, 0, "wielder");
        helper.succeed();
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 20)
    public static void balanceScytheJoinsThePaths(GameTestHelper helper) {
        Hit h = hit(helper, net.mysith.registry.ModItems.BALANCE_SCYTHE.get());
        effect(helper, h.target(), MobEffects.WITHER, 0, "target (void pressure)");
        effect(helper, h.target(), MobEffects.GLOWING, 0, "target (celestial mark)");
        effect(helper, h.player(), MobEffects.REGENERATION, 0, "wielder (living recovery)");
        helper.succeed();
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 20)
    public static void livingScytheHealsTheWielder(GameTestHelper helper) {
        Hit h = hit(helper, net.mysith.registry.ModItems.LIVING_SCYTHE.get());
        helper.assertTrue(h.player().getHealth() > 10.0F, "living scythe must heal, health " + h.player().getHealth());
        effect(helper, h.player(), MobEffects.REGENERATION, 0, "wielder");
        effect(helper, h.target(), MobEffects.POISON, 0, "target");
        helper.succeed();
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 20)
    public static void reaperScytheKillHealsAndStacksSouls(GameTestHelper helper) {
        for (int x = 0; x < 8; x++) for (int z = 0; z < 8; z++) helper.setBlock(x, 0, z, Blocks.STONE);
        ServerPlayer player = TestPlayers.survival(helper);
        player.setHealth(10.0F);
        player.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(net.mysith.registry.ModItems.SITH_SCYTHE.get()));
        Zombie zombie = helper.spawn(EntityType.ZOMBIE, new Vec3(4.5, 1, 4.5));
        zombie.hurt(helper.getLevel().damageSources().playerAttack(player), 1000.0F);
        helper.assertFalse(zombie.isAlive(), "zombie must die");
        helper.assertTrue(player.getHealth() >= 10.5F, "a scythe kill heals 0.5, health " + player.getHealth());
        helper.assertTrue(player.getPersistentData().getInt("MysithSoulStacks") == 1, "a scythe kill adds a soul stack");
        helper.succeed();
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 20)
    public static void slimeCoreSwordsKeepTheTargetClose(GameTestHelper helper) {
        for (int x = 0; x < 8; x++) for (int z = 0; z < 8; z++) helper.setBlock(x, 0, z, Blocks.STONE);
        Item[] noKnockback = {ModItems.NETHERITE_SLIME_CORE_SWORD.get(), ModItems.VOID_SLIME_CORE_SWORD.get(),
                ModItems.CELESTIAL_SLIME_CORE_SWORD.get(), ModItems.BALANCE_SLIME_CORE_SWORD.get()};
        for (Item weapon : noKnockback) {
            double push = push(helper, weapon);
            helper.assertTrue(push < 1.0E-4, weapon + " must not knock back, pushed " + push);
        }
        helper.assertTrue(push(helper, Items.IRON_SWORD) > 0.05, "control: an iron sword knocks back");
        helper.succeed();
    }

    private static double push(GameTestHelper helper, Item weapon) {
        ServerPlayer player = TestPlayers.survival(helper);
        player.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(weapon));
        Zombie zombie = helper.spawn(EntityType.ZOMBIE, new Vec3(4.5, 1, 4.5));
        zombie.setNoAi(true);
        zombie.setDeltaMovement(Vec3.ZERO);
        zombie.hurt(helper.getLevel().damageSources().playerAttack(player), 1.0F);
        Vec3 v = zombie.getDeltaMovement();
        zombie.discard();
        return Math.hypot(v.x, v.z);
    }
}
