package com.Momik.usless_mobs.gametest;

import com.Momik.usless_mobs.event.AllegianceQuestHandler;
import com.Momik.usless_mobs.event.RabbitTransformationHandler;
import com.Momik.usless_mobs.item.PathTalismanItem;
import com.Momik.usless_mobs.registry.ModEffects;
import com.Momik.usless_mobs.registry.ModItems;
import com.Momik.usless_mobs.registry.ModPotions;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.animal.Pig;
import net.minecraft.world.entity.monster.Silverfish;
import net.minecraft.world.entity.monster.Slime;
import net.minecraft.world.entity.monster.Zombie;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.alchemy.Potion;
import net.minecraft.world.item.alchemy.PotionUtils;
import net.minecraft.world.item.alchemy.Potions;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.common.brewing.BrewingRecipeRegistry;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.living.LivingDeathEvent;
import net.minecraftforge.event.entity.player.AttackEntityEvent;
import net.minecraftforge.event.entity.player.PlayerInteractEvent;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

/**
 * The rest of the gear and effects as their tooltips promise them: crystal helmets, Rootstorm Boots, Slime Reactor,
 * Corrupted Crystal Leggings (and their set bonus with the reactor), King and Netherite King's Crown, Balanced Crown,
 * Armor of Balance, path talismans, the witch's Rabbit Form, the Death Mark enchantment and the brewing recipes.
 * Worn pieces run their own inventoryTick; player.tickCount is set where an effect runs on a rhythm.
 */
@GameTestHolder("usless_mobs")
@PrefixGameTestTemplate(false)
public final class WornGearGameTests {

    private static void floor(GameTestHelper helper) {
        for (int x = 0; x < 8; x++) for (int z = 0; z < 8; z++) helper.setBlock(x, 0, z, Blocks.STONE);
    }

    private static void effect(GameTestHelper helper, LivingEntity entity, MobEffect effect, int amplifier, String what) {
        helper.assertTrue(entity.hasEffect(effect), what + ": missing " + effect.getDescriptionId());
        helper.assertTrue(entity.getEffect(effect).getAmplifier() == amplifier,
                what + ": " + effect.getDescriptionId() + " level " + (entity.getEffect(effect).getAmplifier() + 1));
    }

    private static ServerPlayer player(GameTestHelper helper) {
        return TestPlayers.survival(helper);
    }

    private static void wear(ServerPlayer player, EquipmentSlot slot, Item item) {
        player.setItemSlot(slot, new ItemStack(item));
    }

    /** The worn piece's own tick, exactly as the inventory calls it. */
    private static void tick(ServerPlayer player, EquipmentSlot slot) {
        ItemStack worn = player.getItemBySlot(slot);
        worn.getItem().inventoryTick(worn, player.level(), player, 36 + slot.getIndex(), false);
    }

    private static void health(ServerPlayer player, float fraction) {
        player.setHealth(player.getMaxHealth() * fraction);
    }

    // ---- crystal helmets and Rootstorm Boots -------------------------------------------------------------------

    @GameTest(template = "umr_combat_empty", timeoutTicks = 20)
    public static void voidCrystalHelmetGuardsBelow35Percent(GameTestHelper helper) {
        floor(helper);
        ServerPlayer healthy = player(helper);
        wear(healthy, EquipmentSlot.HEAD, ModItems.VOID_CRYSTAL_HELMET.get());
        tick(healthy, EquipmentSlot.HEAD);
        helper.assertFalse(healthy.hasEffect(MobEffects.ABSORPTION), "no guard at full health");

        ServerPlayer hurt = player(helper);
        wear(hurt, EquipmentSlot.HEAD, ModItems.VOID_CRYSTAL_HELMET.get());
        health(hurt, 0.30F);
        tick(hurt, EquipmentSlot.HEAD);
        effect(helper, hurt, MobEffects.ABSORPTION, 1, "void guard");
        effect(helper, hurt, MobEffects.DAMAGE_RESISTANCE, 0, "void guard");
        hurt.removeAllEffects();
        tick(hurt, EquipmentSlot.HEAD);
        helper.assertFalse(hurt.hasEffect(MobEffects.ABSORPTION), "the void guard has a cooldown");
        helper.succeed();
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 20)
    public static void livingCrystalHelmetGuardsAndPairsWithRootBoots(GameTestHelper helper) {
        floor(helper);
        ServerPlayer alone = player(helper);
        wear(alone, EquipmentSlot.HEAD, ModItems.LIVING_CRYSTAL_HELMET.get());
        health(alone, 0.35F);
        tick(alone, EquipmentSlot.HEAD);
        effect(helper, alone, MobEffects.REGENERATION, 0, "living guard");
        effect(helper, alone, MobEffects.ABSORPTION, 0, "living guard");
        helper.assertFalse(alone.hasEffect(MobEffects.DAMAGE_RESISTANCE), "Resistance only with the Rootstorm Boots");

        ServerPlayer paired = player(helper);
        wear(paired, EquipmentSlot.HEAD, ModItems.LIVING_CRYSTAL_HELMET.get());
        wear(paired, EquipmentSlot.FEET, ModItems.LIVING_ROOT_BOOTS.get());
        health(paired, 0.35F);
        tick(paired, EquipmentSlot.HEAD);
        effect(helper, paired, MobEffects.DAMAGE_RESISTANCE, 0, "set bonus with the boots");
        helper.succeed();
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 20)
    public static void rootBootsOnNaturalBlocksFallsAndFrost(GameTestHelper helper) {
        floor(helper);
        ServerPlayer onStone = player(helper);
        wear(onStone, EquipmentSlot.FEET, ModItems.LIVING_ROOT_BOOTS.get());
        tick(onStone, EquipmentSlot.FEET);
        helper.assertFalse(onStone.hasEffect(MobEffects.JUMP), "no root bonus on stone");

        helper.setBlock(1, 0, 1, Blocks.GRASS_BLOCK);   // under the test player
        ServerPlayer onGrass = player(helper);
        wear(onGrass, EquipmentSlot.FEET, ModItems.LIVING_ROOT_BOOTS.get());
        wear(onGrass, EquipmentSlot.HEAD, ModItems.LIVING_CRYSTAL_HELMET.get());
        health(onGrass, 0.5F);
        onGrass.setTicksFrozen(100);
        onGrass.setOnGround(false);
        onGrass.setDeltaMovement(0.0D, -0.6D, 0.0D);
        onGrass.fallDistance = 12.0F;
        tick(onGrass, EquipmentSlot.FEET);
        effect(helper, onGrass, MobEffects.MOVEMENT_SPEED, 0, "natural blocks");
        effect(helper, onGrass, MobEffects.JUMP, 0, "natural blocks");
        effect(helper, onGrass, MobEffects.REGENERATION, 0, "root mending with the helmet");
        effect(helper, onGrass, MobEffects.SLOW_FALLING, 0, "falling");
        helper.assertTrue(onGrass.fallDistance <= 1.5F, "fall distance must be capped, is " + onGrass.fallDistance);
        helper.assertTrue(onGrass.getTicksFrozen() == 96, "frost must thaw, frozen " + onGrass.getTicksFrozen());
        helper.succeed();
    }

    // ---- Slime Reactor and Corrupted Crystal Leggings -----------------------------------------------------------

    @GameTest(template = "umr_combat_empty", timeoutTicks = 20)
    public static void slimeReactorElasticityGuardAndCrownSet(GameTestHelper helper) {
        floor(helper);
        ServerPlayer player = player(helper);
        wear(player, EquipmentSlot.CHEST, ModItems.SCHLEIMREAKTOR_BRUSTPANZER.get());
        player.fallDistance = 10.0F;
        player.setSecondsOnFire(5);
        health(player, 0.35F);
        player.tickCount = 160;
        tick(player, EquipmentSlot.CHEST);
        effect(helper, player, ModEffects.ELASTICITY.get(), 0, "reactor");
        effect(helper, player, ModEffects.GOLDEN_FLOW.get(), 0, "reactor");
        effect(helper, player, MobEffects.FIRE_RESISTANCE, 0, "reactor on fire");
        effect(helper, player, MobEffects.ABSORPTION, 0, "reactor guard");
        effect(helper, player, MobEffects.REGENERATION, 0, "reactor guard");
        helper.assertTrue(player.fallDistance <= 1.0F, "reactor caps the fall, is " + player.fallDistance);
        helper.assertFalse(player.hasEffect(MobEffects.DIG_SPEED), "Haste only with a crown");

        ServerPlayer crowned = player(helper);
        wear(crowned, EquipmentSlot.CHEST, ModItems.SCHLEIMREAKTOR_BRUSTPANZER.get());
        wear(crowned, EquipmentSlot.HEAD, ModItems.KING_SLIME_KRONE.get());
        crowned.tickCount = 120;
        tick(crowned, EquipmentSlot.CHEST);
        effect(helper, crowned, MobEffects.DIG_SPEED, 0, "crown set");
        effect(helper, crowned, MobEffects.DAMAGE_RESISTANCE, 0, "crown set");
        effect(helper, crowned, MobEffects.DAMAGE_BOOST, 0, "crown set strength pulse");
        helper.succeed();
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 20)
    public static void corruptedLeggingsUndergroundGuardAndSwarmAura(GameTestHelper helper) {
        floor(helper);
        helper.setBlock(1, 4, 1, Blocks.STONE);   // roof over the test player: "underground"
        Zombie zombie = helper.spawn(EntityType.ZOMBIE, new Vec3(3.5, 1, 3.5));
        zombie.setNoAi(true);
        Silverfish silverfish = helper.spawn(EntityType.SILVERFISH, new Vec3(2.5, 1, 1.5));
        silverfish.setNoAi(true);

        ServerPlayer player = player(helper);
        silverfish.setTarget(player);
        wear(player, EquipmentSlot.LEGS, ModItems.CORRUPTED_CRYSTAL_LEGGINGS.get());
        health(player, 0.35F);
        player.addEffect(new MobEffectInstance(MobEffects.DARKNESS, 200, 0));
        player.tickCount = 120;
        tick(player, EquipmentSlot.LEGS);
        effect(helper, player, MobEffects.MOVEMENT_SPEED, 0, "underground");
        effect(helper, player, MobEffects.DIG_SPEED, 0, "underground");
        effect(helper, player, MobEffects.ABSORPTION, 0, "crystal guard");
        effect(helper, player, MobEffects.REGENERATION, 0, "crystal guard");
        effect(helper, player, MobEffects.DAMAGE_RESISTANCE, 0, "crystal guard");
        helper.assertFalse(player.hasEffect(MobEffects.DARKNESS), "the guard clears Darkness");
        effect(helper, zombie, MobEffects.WEAKNESS, 0, "swarm aura on monsters");
        effect(helper, zombie, MobEffects.MOVEMENT_SLOWDOWN, 0, "swarm aura underground");
        effect(helper, silverfish, MobEffects.GLOWING, 0, "silverfish in the aura");
        helper.assertTrue(silverfish.getTarget() == null, "silverfish must lose the wearer");
        helper.succeed();
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 20)
    public static void corruptedLeggingsSetBonusWithReactor(GameTestHelper helper) {
        floor(helper);
        helper.setBlock(1, 4, 1, Blocks.STONE);
        ServerPlayer player = player(helper);
        wear(player, EquipmentSlot.LEGS, ModItems.CORRUPTED_CRYSTAL_LEGGINGS.get());
        wear(player, EquipmentSlot.CHEST, ModItems.SCHLEIMREAKTOR_BRUSTPANZER.get());
        health(player, 0.35F);
        player.tickCount = 120;
        tick(player, EquipmentSlot.LEGS);
        effect(helper, player, MobEffects.DIG_SPEED, 1, "set bonus Haste II");
        effect(helper, player, MobEffects.DAMAGE_RESISTANCE, 0, "set bonus Resistance I");
        effect(helper, player, MobEffects.ABSORPTION, 1, "stronger crystal guard");
        helper.assertTrue(player.getHealth() > player.getMaxHealth() * 0.35F, "set bonus healing pulse");
        helper.succeed();
    }

    // ---- King crowns ------------------------------------------------------------------------------------------

    @GameTest(template = "umr_combat_empty", timeoutTicks = 20)
    public static void kingSlimeCrownAuraGuardAndObedientSlimes(GameTestHelper helper) {
        floor(helper);
        Zombie zombie = helper.spawn(EntityType.ZOMBIE, new Vec3(3.5, 1, 3.5));
        zombie.setNoAi(true);
        Slime slime = helper.spawn(EntityType.SLIME, new Vec3(1.5, 1, 3.5));
        slime.setNoAi(true);
        ServerPlayer player = player(helper);
        slime.setTarget(player);
        wear(player, EquipmentSlot.HEAD, ModItems.KING_SLIME_KRONE.get());
        health(player, 0.25F);
        player.tickCount = 60;
        tick(player, EquipmentSlot.HEAD);
        effect(helper, player, ModEffects.GOLDEN_FLOW.get(), 0, "crown");
        effect(helper, player, MobEffects.MOVEMENT_SPEED, 0, "crown");
        effect(helper, player, MobEffects.JUMP, 0, "crown");
        helper.assertFalse(player.hasEffect(MobEffects.DAMAGE_RESISTANCE), "Resistance is the netherite crown's");
        effect(helper, player, MobEffects.ABSORPTION, 0, "crown guard at 30 %");
        effect(helper, player, MobEffects.REGENERATION, 0, "crown guard");
        effect(helper, zombie, MobEffects.MOVEMENT_SLOWDOWN, 1, "royal aura");
        effect(helper, zombie, MobEffects.WEAKNESS, 0, "royal aura");
        helper.assertTrue(slime.getTarget() == null, "slimes obey the crown");
        helper.succeed();
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 20)
    public static void netheriteKingsCrownIsStronger(GameTestHelper helper) {
        floor(helper);
        ServerPlayer player = player(helper);
        wear(player, EquipmentSlot.HEAD, ModItems.NETHERITE_KINGS_KRONE.get());
        health(player, 0.38F);
        player.setSecondsOnFire(5);
        player.addEffect(new MobEffectInstance(MobEffects.WITHER, 200, 0));
        player.tickCount = 240;
        tick(player, EquipmentSlot.HEAD);
        effect(helper, player, MobEffects.DAMAGE_RESISTANCE, 0, "netherite crown");
        effect(helper, player, MobEffects.MOVEMENT_SPEED, 0, "netherite crown");
        effect(helper, player, MobEffects.JUMP, 1, "netherite crown Jump II");
        effect(helper, player, MobEffects.ABSORPTION, 1, "netherite guard at 40 %");
        helper.assertFalse(player.isOnFire(), "fire safety");
        helper.assertFalse(player.hasEffect(MobEffects.WITHER), "periodic Wither cleansing");
        helper.succeed();
    }

    // ---- Balance ----------------------------------------------------------------------------------------------

    @GameTest(template = "umr_combat_empty", timeoutTicks = 20)
    public static void balancedCrownAuraAndGuard(GameTestHelper helper) {
        floor(helper);
        ServerPlayer player = player(helper);
        wear(player, EquipmentSlot.HEAD, ModItems.TRUE_CROWN.get());
        health(player, 0.30F);
        player.addEffect(new MobEffectInstance(MobEffects.WITHER, 200, 0));
        player.tickCount = 60;
        tick(player, EquipmentSlot.HEAD);
        effect(helper, player, MobEffects.DAMAGE_RESISTANCE, 1, "balanced aura");
        effect(helper, player, MobEffects.MOVEMENT_SPEED, 1, "balanced aura");
        effect(helper, player, MobEffects.DIG_SPEED, 1, "balanced aura");
        effect(helper, player, MobEffects.NIGHT_VISION, 0, "balanced aura");
        effect(helper, player, MobEffects.ABSORPTION, 2, "emergency recovery");
        effect(helper, player, MobEffects.REGENERATION, 1, "emergency recovery");
        effect(helper, player, MobEffects.FIRE_RESISTANCE, 0, "emergency recovery");
        helper.assertFalse(player.hasEffect(MobEffects.WITHER), "the crown cleanses Wither");
        helper.succeed();
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 20)
    public static void armorOfBalanceFullSetBonus(GameTestHelper helper) {
        floor(helper);
        ServerPlayer partial = player(helper);
        wear(partial, EquipmentSlot.CHEST, ModItems.ARMOR_OF_BALANCE_CHESTPLATE.get());
        tick(partial, EquipmentSlot.CHEST);
        helper.assertFalse(partial.hasEffect(MobEffects.DIG_SPEED), "no set bonus with one piece");

        ServerPlayer full = player(helper);
        wear(full, EquipmentSlot.HEAD, ModItems.ARMOR_OF_BALANCE_HELMET.get());
        wear(full, EquipmentSlot.CHEST, ModItems.ARMOR_OF_BALANCE_CHESTPLATE.get());
        wear(full, EquipmentSlot.LEGS, ModItems.ARMOR_OF_BALANCE_LEGGINGS.get());
        wear(full, EquipmentSlot.FEET, ModItems.ARMOR_OF_BALANCE_BOOTS.get());
        full.setHealth(10.0F);
        full.tickCount = 120;
        tick(full, EquipmentSlot.CHEST);
        effect(helper, full, MobEffects.DAMAGE_RESISTANCE, 0, "balance set");
        effect(helper, full, MobEffects.DIG_SPEED, 1, "balance set");
        effect(helper, full, MobEffects.MOVEMENT_SPEED, 0, "balance set");
        helper.assertTrue(Math.abs(full.getHealth() - 12.0F) < 0.01F, "1 heart every 6 s, health " + full.getHealth());
        helper.succeed();
    }

    // ---- talismans, Rabbit Form, Death Mark ---------------------------------------------------------------------

    @GameTest(template = "umr_combat_empty", timeoutTicks = 20)
    public static void talismansWorkOnTheirPathAndLastTheWholeInterval(GameTestHelper helper) {
        floor(helper);
        Object[][] talismans = {
                {ModItems.VOID_TALISMAN.get(), "VOID", MobEffects.DAMAGE_BOOST},
                {ModItems.CELESTIAL_TALISMAN.get(), "CELESTIAL", MobEffects.MOVEMENT_SPEED},
                {ModItems.LIVING_TALISMAN.get(), "LIVING", MobEffects.REGENERATION}};
        for (Object[] t : talismans) {
            MobEffect passive = (MobEffect) t[2];
            ServerPlayer stranger = player(helper);
            stranger.getInventory().add(new ItemStack((Item) t[0]));
            AllegianceQuestHandler.applyTalismans(stranger);
            helper.assertFalse(stranger.hasEffect(passive), t[0] + " must not work without its path");

            ServerPlayer follower = player(helper);
            follower.getPersistentData().putString("UslessMobs_FinalAllegiance", (String) t[1]);
            follower.getInventory().add(new ItemStack((Item) t[0]));
            AllegianceQuestHandler.applyTalismans(follower);
            effect(helper, follower, passive, 0, t[0].toString());
            // the handler runs every 100 ticks: the passive must not have gaps
            helper.assertTrue(follower.getEffect(passive).getDuration() > 100,
                    t[0] + " lasts only " + follower.getEffect(passive).getDuration() + " ticks");
        }
        helper.assertTrue(PathTalismanItem.PASSIVE_DURATION > 100, "talisman duration");
        helper.succeed();
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 20)
    public static void rabbitFormShrinksAndDisarmsUntilDeath(GameTestHelper helper) {
        floor(helper);
        ServerPlayer player = player(helper);
        player.onAddedToWorld();   // the form only counts for players in a world
        try {
            float normalWidth = player.getBbWidth();
            player.addEffect(new MobEffectInstance(ModEffects.RABBIT_FORM.get(), 400, 0));
            RabbitTransformationHandler.onPlayerTick(new TickEvent.PlayerTickEvent(TickEvent.Phase.END, player));
            helper.assertTrue(Math.abs(player.getBbWidth() - 0.45F) < 0.01F, "rabbit size, width " + player.getBbWidth());

            Zombie zombie = helper.spawn(EntityType.ZOMBIE, new Vec3(3.5, 1, 3.5));
            zombie.setNoAi(true);
            AttackEntityEvent attack = new AttackEntityEvent(player, zombie);
            MinecraftForge.EVENT_BUS.post(attack);
            helper.assertTrue(attack.isCanceled(), "a rabbit cannot attack");
            player.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(Items.BREAD));
            PlayerInteractEvent.RightClickItem use = new PlayerInteractEvent.RightClickItem(player, InteractionHand.MAIN_HAND);
            MinecraftForge.EVENT_BUS.post(use);
            helper.assertTrue(use.isCanceled(), "a rabbit cannot use items");

            RabbitTransformationHandler.onDeath(new LivingDeathEvent(player, helper.getLevel().damageSources().generic()));
            helper.assertFalse(player.hasEffect(ModEffects.RABBIT_FORM.get()), "death ends the rabbit form");
            helper.assertTrue(Math.abs(player.getBbWidth() - normalWidth) < 0.01F, "normal size again, width " + player.getBbWidth());
        } finally {
            player.onRemovedFromWorld();
        }
        helper.succeed();
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 20)
    public static void deathMarkMakesMarkedEnemiesTakeMore(GameTestHelper helper) {
        floor(helper);
        ItemStack marker = new ItemStack(Items.IRON_SWORD);
        marker.enchant(net.mysith.registry.ModEnchantments.DEATH_MARK.get(), 2);
        ServerPlayer reaper = player(helper);
        reaper.setItemInHand(InteractionHand.MAIN_HAND, marker);
        ServerPlayer ally = player(helper);   // empty hand

        Pig marked = helper.spawn(EntityType.PIG, new Vec3(3.5, 1, 3.5));
        marked.setNoAi(true);
        marked.hurt(helper.getLevel().damageSources().playerAttack(reaper), 5.0F);
        effect(helper, marked, net.mysith.registry.ModEffects.DEATH_MARK.get(), 1, "Death Mark II");
        helper.assertTrue(Math.abs(marked.getHealth() - 4.0F) < 0.01F, "the marking hit deals +20 %, health " + marked.getHealth());
        marked.invulnerableTime = 0;
        marked.hurt(helper.getLevel().damageSources().playerAttack(ally), 2.0F);
        helper.assertTrue(Math.abs(marked.getHealth() - 1.6F) < 0.01F, "another attacker also deals +20 %, health " + marked.getHealth());

        Pig unmarked = helper.spawn(EntityType.PIG, new Vec3(5.5, 1, 5.5));
        unmarked.setNoAi(true);
        unmarked.hurt(helper.getLevel().damageSources().playerAttack(ally), 2.0F);
        helper.assertTrue(Math.abs(unmarked.getHealth() - 8.0F) < 0.01F, "control: no bonus without the mark");
        helper.succeed();
    }

    // ---- brewing ----------------------------------------------------------------------------------------------

    private static void brews(GameTestHelper helper, Potion from, Item ingredient, Potion to, MobEffect effect) {
        ItemStack out = BrewingRecipeRegistry.getOutput(PotionUtils.setPotion(new ItemStack(Items.POTION), from), new ItemStack(ingredient));
        helper.assertTrue(PotionUtils.getPotion(out) == to, from.getName("") + " + " + ingredient + " must brew " + to.getName(""));
        helper.assertTrue(PotionUtils.getMobEffects(out).stream().anyMatch(i -> i.getEffect() == effect), to.getName("") + " carries its effect");
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 20)
    public static void brewingRecipesMakeTheOwnPotions(GameTestHelper helper) {
        brews(helper, Potions.AWKWARD, ModItems.BLAUER_SCHLEIMBALL.get(), ModPotions.ELASTICITY_POTION.get(), ModEffects.ELASTICITY.get());
        brews(helper, ModPotions.ELASTICITY_POTION.get(), Items.REDSTONE, ModPotions.LONG_ELASTICITY_POTION.get(), ModEffects.ELASTICITY.get());
        brews(helper, Potions.AWKWARD, ModItems.GOLDENER_SCHLEIMBALL.get(), ModPotions.GOLDEN_FLOW_POTION.get(), ModEffects.GOLDEN_FLOW.get());
        brews(helper, ModPotions.GOLDEN_FLOW_POTION.get(), Items.GLOWSTONE_DUST, ModPotions.STRONG_GOLDEN_FLOW_POTION.get(), ModEffects.GOLDEN_FLOW.get());
        helper.succeed();
    }
}
