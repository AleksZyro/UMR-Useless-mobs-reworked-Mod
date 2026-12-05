package com.Momik.usless_mobs.gametest;

import com.Momik.usless_mobs.allegiance.AllegiancePath;
import com.Momik.usless_mobs.compat.curios.BearclawNecklaceCurio;
import com.Momik.usless_mobs.compat.curios.PathCrownCurio;
import com.Momik.usless_mobs.item.PathCrownItem;
import com.Momik.usless_mobs.registry.ModEffects;
import com.Momik.usless_mobs.registry.ModItems;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Zombie;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;
import top.theillusivec4.curios.api.SlotContext;

/**
 * Worn gear does what its tooltip says: the three True Path full sets (aura + their combat bonus: void life steal,
 * celestial fall damage -60 %, living thorns; both on a player that really takes damage), the path crowns (aura only with the matching path), the bearclaw
 * necklace berserk under 30 % health, and the mod's own potion effects (Elasticity, Golden Flow, Reaper's Mark).
 */
@GameTestHolder("usless_mobs")
@PrefixGameTestTemplate(false)
public final class GearEffectGameTests {

    private static void floor(GameTestHelper helper) {
        for (int x = 0; x < 8; x++) for (int z = 0; z < 8; z++) helper.setBlock(x, 0, z, Blocks.STONE);
    }

    private static void effect(GameTestHelper helper, LivingEntity entity, MobEffect effect, int amplifier) {
        helper.assertTrue(entity.hasEffect(effect), "missing " + effect.getDescriptionId());
        helper.assertTrue(entity.getEffect(effect).getAmplifier() == amplifier,
                effect.getDescriptionId() + " level " + (entity.getEffect(effect).getAmplifier() + 1));
    }

    private static ServerPlayer wearing(GameTestHelper helper, Item helmet, Item chest, Item legs, Item boots) {
        floor(helper);
        ServerPlayer player = TestPlayers.survival(helper);
        player.setItemSlot(EquipmentSlot.HEAD, new ItemStack(helmet));
        player.setItemSlot(EquipmentSlot.CHEST, new ItemStack(chest));
        player.setItemSlot(EquipmentSlot.LEGS, new ItemStack(legs));
        player.setItemSlot(EquipmentSlot.FEET, new ItemStack(boots));
        ItemStack worn = player.getItemBySlot(EquipmentSlot.CHEST);
        worn.getItem().inventoryTick(worn, player.level(), player, 38, false);   // the armour's own tick
        return player;
    }

    private static ServerPlayer vulnerable(GameTestHelper helper, Item helmet, Item chest, Item legs, Item boots) {
        ServerPlayer player = TestPlayers.vulnerable(helper);
        player.setItemSlot(EquipmentSlot.HEAD, new ItemStack(helmet));
        player.setItemSlot(EquipmentSlot.CHEST, new ItemStack(chest));
        player.setItemSlot(EquipmentSlot.LEGS, new ItemStack(legs));
        player.setItemSlot(EquipmentSlot.FEET, new ItemStack(boots));
        return player;
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 20)
    public static void trueVoidSetGivesStrengthNightVisionAndLifeSteal(GameTestHelper helper) {
        ServerPlayer player = wearing(helper, ModItems.TRUE_VOID_HELMET.get(), ModItems.TRUE_VOID_CHESTPLATE.get(),
                ModItems.TRUE_VOID_LEGGINGS.get(), ModItems.TRUE_VOID_BOOTS.get());
        effect(helper, player, MobEffects.DAMAGE_BOOST, 0);
        effect(helper, player, MobEffects.NIGHT_VISION, 0);
        player.setHealth(10.0F);
        Zombie zombie = helper.spawn(EntityType.ZOMBIE, new Vec3(4.5, 1, 4.5));
        zombie.setNoAi(true);
        zombie.hurt(helper.getLevel().damageSources().playerAttack(player), 10.0F);
        helper.assertTrue(player.getHealth() > 10.0F, "10 % life steal must heal, health " + player.getHealth());
        helper.succeed();
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 20)
    public static void trueCelestialSetGivesSpeedJumpAndSoftFalls(GameTestHelper helper) {
        ServerPlayer player = wearing(helper, ModItems.TRUE_CELESTIAL_HELMET.get(), ModItems.TRUE_CELESTIAL_CHESTPLATE.get(),
                ModItems.TRUE_CELESTIAL_LEGGINGS.get(), ModItems.TRUE_CELESTIAL_BOOTS.get());
        effect(helper, player, MobEffects.MOVEMENT_SPEED, 0);
        effect(helper, player, MobEffects.JUMP, 0);
        // a real fall on a player that takes damage: 10 damage must arrive as 4 (60 % less; fall ignores armour)
        ServerPlayer faller = vulnerable(helper, ModItems.TRUE_CELESTIAL_HELMET.get(), ModItems.TRUE_CELESTIAL_CHESTPLATE.get(),
                ModItems.TRUE_CELESTIAL_LEGGINGS.get(), ModItems.TRUE_CELESTIAL_BOOTS.get());
        float before = faller.getHealth();
        helper.assertTrue(faller.hurt(helper.getLevel().damageSources().fall(), 10.0F), "the fall must hurt at all");
        float lost = before - faller.getHealth();
        helper.assertTrue(Math.abs(lost - 4.0F) < 0.01F, "fall damage must drop by 60 %, lost " + lost);
        helper.succeed();
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 20)
    public static void trueLivingSetGivesResistanceAndThorns(GameTestHelper helper) {
        ServerPlayer player = wearing(helper, ModItems.TRUE_LIVING_HELMET.get(), ModItems.TRUE_LIVING_CHESTPLATE.get(),
                ModItems.TRUE_LIVING_LEGGINGS.get(), ModItems.TRUE_LIVING_BOOTS.get());
        effect(helper, player, MobEffects.DAMAGE_RESISTANCE, 0);
        // a real zombie hit on a player that takes damage: 12 % of it goes back to the zombie
        ServerPlayer target = vulnerable(helper, ModItems.TRUE_LIVING_HELMET.get(), ModItems.TRUE_LIVING_CHESTPLATE.get(),
                ModItems.TRUE_LIVING_LEGGINGS.get(), ModItems.TRUE_LIVING_BOOTS.get());
        Zombie zombie = helper.spawn(EntityType.ZOMBIE, new Vec3(4.5, 1, 4.5));
        zombie.setNoAi(true);
        float zombieBefore = zombie.getHealth();
        helper.assertTrue(target.hurt(helper.getLevel().damageSources().mobAttack(zombie), 10.0F),
                "the zombie hit must land (difficulty " + helper.getLevel().getDifficulty() + ")");
        helper.assertTrue(zombie.getHealth() < zombieBefore, "12 % thorns must hurt the attacker");
        helper.succeed();
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 20)
    public static void pathCrownsGiveTheirAuraOnlyOnTheirPath(GameTestHelper helper) {
        floor(helper);
        Object[][] crowns = {
                {ModItems.ROYAL_VOID_CROWN.get(), PathCrownItem.Path.VOID, AllegiancePath.VOID, MobEffects.DAMAGE_BOOST},
                {ModItems.ROYAL_CELESTIAL_CROWN.get(), PathCrownItem.Path.CELESTIAL, AllegiancePath.CELESTIAL, MobEffects.MOVEMENT_SPEED},
                {ModItems.ROYAL_LIVING_CROWN.get(), PathCrownItem.Path.LIVING, AllegiancePath.LIVING, MobEffects.REGENERATION}};
        for (Object[] c : crowns) {
            ItemStack crown = new ItemStack((Item) c[0]);
            PathCrownCurio curio = new PathCrownCurio(crown, (PathCrownItem.Path) c[1]);
            MobEffect aura = (MobEffect) c[3];
            ServerPlayer stranger = TestPlayers.survival(helper);   // no path chosen
            curio.curioTick(new SlotContext("crown", stranger, 0, false, true));
            helper.assertFalse(stranger.hasEffect(aura), c[0] + " must not work without its path");
            ServerPlayer follower = TestPlayers.survival(helper);
            follower.getPersistentData().putString("UslessMobs_FinalAllegiance", ((AllegiancePath) c[2]).name());
            helper.assertTrue(com.Momik.usless_mobs.allegiance.AllegianceUtil.hasPath(follower, (AllegiancePath) c[2]),
                    "allegiance key changed: update the test");
            curio.curioTick(new SlotContext("crown", follower, 0, false, true));
            helper.assertTrue(follower.hasEffect(aura), c[0] + " must give " + aura.getDescriptionId());
        }
        helper.succeed();
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 20)
    public static void bearclawNecklaceBerserksUnderThirtyPercent(GameTestHelper helper) {
        floor(helper);
        BearclawNecklaceCurio necklace = new BearclawNecklaceCurio(new ItemStack(ModItems.BEARCLAW_NECKLACE.get()));
        ServerPlayer healthy = TestPlayers.survival(helper);
        necklace.curioTick(new SlotContext("bearclaw_necklace", healthy, 0, false, true));
        helper.assertFalse(healthy.hasEffect(MobEffects.DAMAGE_BOOST), "no berserk at full health");
        ServerPlayer hurt = TestPlayers.survival(helper);
        hurt.setHealth(hurt.getMaxHealth() * 0.25F);
        necklace.curioTick(new SlotContext("bearclaw_necklace", hurt, 0, false, true));
        effect(helper, hurt, MobEffects.DAMAGE_BOOST, 0);
        effect(helper, hurt, MobEffects.DAMAGE_RESISTANCE, 0);
        effect(helper, hurt, MobEffects.MOVEMENT_SPEED, 0);
        helper.succeed();
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 20)
    public static void ownPotionEffectsWork(GameTestHelper helper) {
        floor(helper);
        ServerPlayer player = TestPlayers.survival(helper);
        double speed = player.getAttributeValue(Attributes.MOVEMENT_SPEED);
        player.addEffect(new MobEffectInstance(ModEffects.ELASTICITY.get(), 200, 0));
        helper.assertTrue(player.getAttributeValue(Attributes.MOVEMENT_SPEED) > speed, "Elasticity must speed up");
        player.fallDistance = 10.0F;
        ModEffects.ELASTICITY.get().applyEffectTick(player, 0);
        helper.assertTrue(player.fallDistance < 10.0F, "Elasticity must soften falls");

        player.removeAllEffects();
        player.addEffect(new MobEffectInstance(ModEffects.GOLDEN_FLOW.get(), 200, 0));
        helper.assertTrue(player.getAttributeValue(Attributes.LUCK) >= 1.0D, "Golden Flow must add luck");
        player.setSecondsOnFire(5);
        ModEffects.GOLDEN_FLOW.get().applyEffectTick(player, 0);
        helper.assertFalse(player.isOnFire(), "Golden Flow must put out fire");

        Zombie zombie = helper.spawn(EntityType.ZOMBIE, new Vec3(4.5, 1, 4.5));
        zombie.setNoAi(true);
        float before = zombie.getHealth();
        net.mysith.registry.ModEffects.REAPERS_MARK.get().applyEffectTick(zombie, 0);
        helper.assertTrue(zombie.getHealth() < before, "Reaper's Mark must hurt");
        helper.succeed();
    }
}
