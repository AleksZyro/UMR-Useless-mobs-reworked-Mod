package com.Momik.usless_mobs.gametest;

import com.Momik.usless_mobs.entity.BlueSlimeEntity;
import com.Momik.usless_mobs.event.OceanMobSpawnHandler;
import com.Momik.usless_mobs.registry.ModEntities;
import com.Momik.usless_mobs.registry.ModItems;
import com.Momik.usless_mobs.world.FeatureSites;
import com.Momik.usless_mobs.world.SurvivalSpawnRules;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

/**
 * Survival update rules that are not rituals: golden slime chance and inheritance, placement conditions (positive and
 * negative cases), the coral drowned decision, guaranteed or de-duplicated drops and the queen's brood loot.
 */
@GameTestHolder("usless_mobs")
@PrefixGameTestTemplate(false)
public final class SurvivalRulesGameTests {

    /** Kills {@code living} as {@code player} and returns the items it dropped (then removes them). */
    static java.util.Map<Item, Integer> killForDrops(GameTestHelper helper, ServerPlayer player, LivingEntity living) {
        DamageSource source = helper.getLevel().damageSources().playerAttack(player);
        living.setLastHurtByPlayer(player);
        living.invulnerableTime = 0;
        living.hurt(source, living.getMaxHealth() * 4.0F + 100.0F);
        if (!living.isDeadOrDying() && !living.isRemoved()) {
            living.die(source);
        }
        java.util.Map<Item, Integer> drops = new java.util.HashMap<>();
        AABB box = living.getBoundingBox().inflate(4.0D);
        for (ItemEntity drop : helper.getLevel().getEntitiesOfClass(ItemEntity.class, box)) {
            drops.merge(drop.getItem().getItem(), drop.getItem().getCount(), Integer::sum);
            drop.discard();
        }
        living.discard();
        return drops;
    }

    // ---------- golden slime ----------

    @GameTest(template = "umr_combat_empty", timeoutTicks = 20)
    public static void goldenChanceDoublesNearARecordedSlimeCave(GameTestHelper helper) {
        ServerLevel level = helper.getLevel();
        // a record far away from every real test area, so the site compass tests never see it
        BlockPos cave = new BlockPos(30_000, -40, 30_000);
        FeatureSites.get(level.getServer()).add(FeatureSites.Site.SLIME_CAVE, cave);
        helper.assertTrue(SurvivalSpawnRules.goldenChance(level, cave.offset(20, 0, 20)) == SurvivalSpawnRules.GOLDEN_CHANCE_SLIME_CAVE,
                "12 % within 48 blocks of a slime cave");
        helper.assertTrue(SurvivalSpawnRules.goldenChance(level, cave.offset(200, 0, 0)) == SurvivalSpawnRules.GOLDEN_CHANCE,
                "6 % elsewhere");
        helper.succeed();
    }

    private static BlueSlimeEntity slime(GameTestHelper helper, boolean golden, int size) {
        BlueSlimeEntity slime = ModEntities.BLAUER_SCHLEIM.get().create(helper.getLevel());
        Vec3 p = helper.absoluteVec(new Vec3(4.5, 1, 4.5));
        slime.moveTo(p.x, p.y, p.z, 0, 0);
        CompoundTag tag = new CompoundTag();
        slime.saveWithoutId(tag);
        tag.putBoolean("Golden", golden);
        tag.putInt("Size", size - 1);
        slime.load(tag);
        helper.getLevel().addFreshEntity(slime);
        return slime;
    }

    private static void splitAndCheck(GameTestHelper helper, boolean golden) {
        BlueSlimeEntity parent = slime(helper, golden, 4);
        helper.assertTrue(parent.isGolden() == golden, "fixture variant");
        parent.setHealth(0.0F);
        parent.remove(Entity.RemovalReason.KILLED);
        var children = helper.getLevel().getEntitiesOfClass(BlueSlimeEntity.class, parent.getBoundingBox().inflate(4.0D), e -> e != parent);
        helper.assertTrue(!children.isEmpty(), "the slime splits");
        for (BlueSlimeEntity child : children) {
            helper.assertTrue(child.isGolden() == golden, "children inherit the parent's variant and never roll again");
            child.discard();
        }
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 20)
    public static void splitSlimesInheritTheVariantWithoutANewRoll(GameTestHelper helper) {
        for (int i = 0; i < 20; i++) {   // 20 normal splits: a hidden 6 % roll per child would show up
            splitAndCheck(helper, false);
        }
        splitAndCheck(helper, true);
        helper.succeed();
    }

    // ---------- placement conditions ----------

    @GameTest(template = "umr_arena_16", timeoutTicks = 20)
    public static void placementConditionsAcceptAndRefuse(GameTestHelper helper) {
        ServerLevel level = helper.getLevel();
        // living bat: tall chamber yes, low ceiling no
        helper.setBlock(2, 4, 2, Blocks.STONE);
        helper.assertTrue(SurvivalSpawnRules.tallChamber(level, helper.absolutePos(new BlockPos(6, 1, 6)), 5), "open chamber");
        helper.assertFalse(SurvivalSpawnRules.tallChamber(level, helper.absolutePos(new BlockPos(2, 1, 2)), 5), "low ceiling");
        // web cave spider outside dripstone caves: only at a web nest
        helper.setBlock(12, 1, 12, Blocks.COBWEB);
        helper.assertTrue(SurvivalSpawnRules.nearCobweb(level, helper.absolutePos(new BlockPos(11, 1, 11))), "cobweb nest");
        helper.assertFalse(SurvivalSpawnRules.nearCobweb(level, helper.absolutePos(new BlockPos(3, 1, 12))), "no web");
        // octopus near the floor, glow squid only in a lake (needs water three blocks each way)
        for (int x = 4; x <= 11; x++) for (int z = 4; z <= 11; z++) for (int y = 1; y <= 8; y++) helper.setBlock(x, y, z, Blocks.WATER);
        helper.assertTrue(SurvivalSpawnRules.nearSeaFloor(level, helper.absolutePos(new BlockPos(7, 2, 7))), "just above the floor");
        helper.assertFalse(SurvivalSpawnRules.nearSeaFloor(level, helper.absolutePos(new BlockPos(7, 7, 7))), "open water far above the floor");
        helper.assertTrue(SurvivalSpawnRules.inLargeWater(level, helper.absolutePos(new BlockPos(7, 4, 7)), 3), "lake");
        helper.assertFalse(SurvivalSpawnRules.inLargeWater(level, helper.absolutePos(new BlockPos(5, 4, 5)), 3), "next to the shore");
        // coral drowned: coral close by is a reef, the plains test world is no warm ocean -> never
        helper.setBlock(9, 1, 9, Blocks.BRAIN_CORAL_BLOCK);
        helper.assertTrue(OceanMobSpawnHandler.coralNearby(level, helper.absolutePos(new BlockPos(7, 3, 7))), "coral nearby");
        helper.assertFalse(OceanMobSpawnHandler.coralNearby(level, helper.absolutePos(new BlockPos(1, 12, 1))), "no coral");
        helper.assertTrue(OceanMobSpawnHandler.coralChance(level, helper.absolutePos(new BlockPos(7, 3, 7))) == 0.0F,
                "coral blocks outside a warm ocean biome do not make a reef");
        helper.succeed();
    }

    // ---------- drops ----------

    @GameTest(template = "umr_combat_empty", timeoutTicks = 40)
    public static void everyFrostStrayKillYieldsAFrostCore(GameTestHelper helper) {
        ServerPlayer player = TestPlayers.survival(helper);
        for (int i = 0; i < 10; i++) {
            LivingEntity stray = helper.spawn(ModEntities.FROST_STRAY.get(), new Vec3(4.5, 1, 4.5));
            int cores = killForDrops(helper, player, stray).getOrDefault(ModItems.FROST_CORE.get(), 0);
            helper.assertTrue(cores >= 1 && cores <= 2, "frost stray kill " + i + " gave " + cores + " frost cores");
        }
        helper.succeed();
    }

    /** The Living Glow Squid drops at most one glow flare itself; the vanilla glow squid rule must not add a second. */
    @GameTest(template = "umr_combat_empty", timeoutTicks = 60)
    public static void livingMobsDoNotDropTheirMaterialTwice(GameTestHelper helper) {
        ServerPlayer player = TestPlayers.survival(helper);
        for (int i = 0; i < 25; i++) {
            LivingEntity squid = helper.spawn(ModEntities.LIVING_GLOW_SQUID.get(), new Vec3(4.5, 2, 4.5));
            int flares = killForDrops(helper, player, squid).getOrDefault(ModItems.GLOW_FLARE.get(), 0);
            helper.assertTrue(flares <= 1, "living glow squid kill " + i + " dropped " + flares + " glow flares");
        }
        for (int i = 0; i < 25; i++) {
            LivingEntity bat = helper.spawn(ModEntities.LIVING_BAT.get(), new Vec3(4.5, 2, 4.5));
            int wings = killForDrops(helper, player, bat).getOrDefault(ModItems.BAT_WING.get(), 0);
            helper.assertTrue(wings <= 1, "living bat kill " + i + " dropped " + wings + " bat wings");
        }
        helper.succeed();
    }

    @GameTest(template = "umr_combat_empty", batch = "umr_queen_brood", timeoutTicks = 60)
    public static void queenBroodGivesOnlyChitinAndTheQueenPaysACrystal(GameTestHelper helper) {
        RitualGameTests.clearBosses(helper);
        ServerPlayer player = TestPlayers.survival(helper);
        net.mysith.silverfish.CorruptedSilverfishQueenEntity queen = helper.spawn(ModEntities.CORRUPTED_SILVERFISH_QUEEN.get(), new Vec3(4.5, 1, 4.5));
        net.minecraft.world.entity.monster.Zombie target = helper.spawn(EntityType.ZOMBIE, new Vec3(1.5, 1, 1.5));
        queen.setTarget(target);
        queen.hatchBrood(helper.getLevel());
        var brood = helper.getLevel().getEntitiesOfClass(net.mysith.silverfish.CorruptedSilverfishEntity.class,
                queen.getBoundingBox().inflate(6.0D), e -> !(e instanceof net.mysith.silverfish.CorruptedSilverfishQueenEntity));
        helper.assertTrue(!brood.isEmpty(), "the queen hatched brood");
        for (var silverfish : brood) {
            var drops = killForDrops(helper, player, silverfish);
            helper.assertTrue(drops.getOrDefault(ModItems.CORRUPTED_SHARD.get(), 0) == 0
                    && drops.getOrDefault(ModItems.SILVER_DUST.get(), 0) == 0, "brood drops no shards or dust: " + drops);
        }
        int shards = killForDrops(helper, player, queen).getOrDefault(ModItems.CORRUPTED_SHARD.get(), 0);
        helper.assertTrue(shards >= 9, "a won queen fight pays at least one crystal (9 shards), got " + shards);
        target.discard();
        helper.succeed();
    }

    // ---------- peaceful sources ----------

    @GameTest(template = "umr_combat_empty", timeoutTicks = 20)
    public static void theOctopusTradesWhatItCarriesForAFish(GameTestHelper helper) {
        ServerPlayer player = TestPlayers.survival(helper);
        com.Momik.usless_mobs.entity.OctopusEntity octopus = helper.spawn(ModEntities.OCTOPUS.get(), new Vec3(4.5, 1, 4.5));
        octopus.setNoAi(true);
        player.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.COD, 2));
        helper.assertTrue(octopus.interact(player, net.minecraft.world.InteractionHand.MAIN_HAND) != net.minecraft.world.InteractionResult.SUCCESS
                        && player.getMainHandItem().getCount() == 2, "an empty-handed octopus does not take the fish");

        octopus.setItemSlot(net.minecraft.world.entity.EquipmentSlot.MAINHAND, new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.GOLD_INGOT));
        for (int i = 0; i < 36; i++) {   // a full inventory: the reward lands at the player's feet
            if (i != player.getInventory().selected) player.getInventory().setItem(i, new net.minecraft.world.item.ItemStack(net.minecraft.world.item.Items.DIRT, 64));
        }
        octopus.interact(player, net.minecraft.world.InteractionHand.MAIN_HAND);
        octopus.interact(player, net.minecraft.world.InteractionHand.MAIN_HAND);   // a second click in the same tick
        helper.assertTrue(player.getMainHandItem().getCount() == 1, "exactly one fish is used, left " + player.getMainHandItem().getCount());
        helper.assertTrue(octopus.getMainHandItem().isEmpty(), "the carry slot is empty after the trade");
        int gold = helper.getLevel().getEntitiesOfClass(ItemEntity.class, player.getBoundingBox().inflate(3.0D),
                e -> e.getItem().is(net.minecraft.world.item.Items.GOLD_INGOT)).stream().mapToInt(e -> e.getItem().getCount()).sum();
        helper.assertTrue(gold == 1, "exactly the carried gold ingot is handed over, found " + gold);
        helper.getLevel().getEntitiesOfClass(ItemEntity.class, player.getBoundingBox().inflate(3.0D)).forEach(Entity::discard);
        var deathDrops = killForDrops(helper, player, octopus);
        helper.assertTrue(deathDrops.getOrDefault(net.minecraft.world.item.Items.GOLD_INGOT, 0) == 0, "the traded item does not drop again on death");
        helper.succeed();
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 20)
    public static void breedingAxolotlsGiveOnePairOfGills(GameTestHelper helper) {
        ServerPlayer player = TestPlayers.survival(helper);
        for (int x = 0; x < 8; x++) for (int z = 0; z < 8; z++) { helper.setBlock(x, 0, z, Blocks.STONE); helper.setBlock(x, 1, z, Blocks.WATER); }
        var a = helper.spawn(EntityType.AXOLOTL, new Vec3(3.5, 1, 3.5));
        var b = helper.spawn(ModEntities.LIVING_AXOLOTL.get(), new Vec3(4.5, 1, 4.5));
        a.setInLove(player);
        b.setInLove(player);
        helper.getLevel().getEntitiesOfClass(ItemEntity.class, a.getBoundingBox().inflate(4.0D)).forEach(Entity::discard);
        a.spawnChildFromBreeding(helper.getLevel(), b);
        int gills = helper.getLevel().getEntitiesOfClass(ItemEntity.class, a.getBoundingBox().inflate(2.0D),
                e -> e.getItem().is(ModItems.AXOLOTL_GILLS.get())).stream().mapToInt(e -> e.getItem().getCount()).sum();
        helper.assertTrue(gills == 1, "one breeding, one pair of gills, got " + gills);
        helper.succeed();
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 20)
    public static void anAdultPolarBearShedsAtMostOneClawPerDay(GameTestHelper helper) {
        com.Momik.usless_mobs.entity.LivingPolarBearEntity bear = helper.spawn(ModEntities.LIVING_POLAR_BEAR.get(), new Vec3(4.5, 1, 4.5));
        bear.setNoAi(true);
        long now = helper.getLevel().getGameTime();
        bear.getPersistentData().putLong(com.Momik.usless_mobs.entity.LivingPolarBearEntity.NEXT_SHED_KEY, now - 1);
        helper.assertTrue(bear.shedClaw(), "the bear sheds a claw when its time has come");
        helper.assertFalse(bear.shedClaw(), "not again on the same day");
        helper.assertTrue(bear.getPersistentData().getLong(com.Momik.usless_mobs.entity.LivingPolarBearEntity.NEXT_SHED_KEY)
                >= now + com.Momik.usless_mobs.entity.LivingPolarBearEntity.SHED_INTERVAL - 1, "next claw a day later, saved on the bear");
        helper.succeed();
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 20)
    public static void goldenSlimeballsMakeASlimeCoreButNeverBack(GameTestHelper helper) {
        var recipes = helper.getLevel().getRecipeManager();
        var recipe = recipes.byKey(new net.minecraft.resources.ResourceLocation("usless_mobs", "schleimkern_from_golden_slimeballs"));
        helper.assertTrue(recipe.isPresent(), "the recipe is loaded (UMR Repath)");
        helper.assertTrue(recipe.get().getResultItem(helper.getLevel().registryAccess()).is(ModItems.SCHLEIMKERN.get()), "it makes a slime core");
        for (var r : recipes.getRecipes()) {
            boolean usesCore = r.getIngredients().stream().anyMatch(i -> i.test(new net.minecraft.world.item.ItemStack(ModItems.SCHLEIMKERN.get())));
            helper.assertFalse(usesCore && r.getResultItem(helper.getLevel().registryAccess()).is(ModItems.GOLDENER_SCHLEIMBALL.get()),
                    "no recipe turns a slime core back into golden slimeballs: " + r.getId());
        }
        helper.succeed();
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 20)
    public static void helpingAllayStagesAndOcelotDirections(GameTestHelper helper) {
        var stage = com.Momik.usless_mobs.entity.HelpingAllayEntity.class;
        helper.assertTrue(com.Momik.usless_mobs.entity.HelpingAllayEntity.supportStage(8 * 60 * 20)
                == com.Momik.usless_mobs.entity.HelpingAllayEntity.SupportStage.STRONG, "eight minutes left: strong");
        helper.assertTrue(com.Momik.usless_mobs.entity.HelpingAllayEntity.supportStage(2 * 60 * 20)
                == com.Momik.usless_mobs.entity.HelpingAllayEntity.SupportStage.FADING, "two minutes: fading");
        helper.assertTrue(com.Momik.usless_mobs.entity.HelpingAllayEntity.supportStage(30 * 20)
                == com.Momik.usless_mobs.entity.HelpingAllayEntity.SupportStage.ENDING, "half a minute: ending");
        helper.assertTrue(com.Momik.usless_mobs.entity.HelpingAllayEntity.supportStage(0)
                == com.Momik.usless_mobs.entity.HelpingAllayEntity.SupportStage.OVER, "over");
        BlockPos o = BlockPos.ZERO;
        helper.assertTrue(com.Momik.usless_mobs.event.SurvivalRewardsHandler.groveHint(helper.getLevel(), new BlockPos(-29_000, 70, -29_000)).isEmpty(),
                "no grove hint without a recorded grove nearby");
        helper.succeed();
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 40)
    public static void bossHelpersAreNotFarmable(GameTestHelper helper) {
        ServerPlayer player = TestPlayers.survival(helper);
        for (int i = 0; i < 15; i++) {
            for (EntityType<? extends LivingEntity> type : java.util.List.<EntityType<? extends LivingEntity>>of(
                    ModEntities.WITCH_HOUND.get(), ModEntities.WITCH_DECOY.get())) {
                LivingEntity helperMob = helper.spawn(type, new Vec3(4.5, 1, 4.5));
                var drops = killForDrops(helper, player, helperMob);
                helper.assertTrue(drops.isEmpty(), type.getDescriptionId() + " dropped " + drops);
            }
        }
        LivingEntity spirit = helper.spawn(ModEntities.ROOT_SPIRIT.get(), new Vec3(4.5, 2, 4.5));
        var drops = killForDrops(helper, player, spirit);
        helper.assertTrue(drops.isEmpty(), "root spirit dropped " + drops);
        boolean heal = !helper.getLevel().getEntitiesOfClass(net.minecraft.world.entity.AreaEffectCloud.class,
                new AABB(helper.absoluteVec(new Vec3(4.5, 1, 4.5)), helper.absoluteVec(new Vec3(4.5, 1, 4.5))).inflate(4.0D)).isEmpty();
        helper.assertTrue(heal, "a defeated root spirit leaves a healing patch");
        helper.succeed();
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 20)
    public static void gatewayMiteCooldownIsPerPlayerAndSaved(GameTestHelper helper) {
        ServerPlayer first = TestPlayers.survival(helper);
        ServerPlayer second = TestPlayers.survival(helper);
        ServerLevel level = helper.getLevel();
        helper.assertTrue(net.mysith.event.SoulEndermiteSpawnHandler.takeGatewayMite(level, first), "first gateway transfer: a mite");
        helper.assertFalse(net.mysith.event.SoulEndermiteSpawnHandler.takeGatewayMite(level, first), "then five minutes nothing");
        helper.assertTrue(net.mysith.event.SoulEndermiteSpawnHandler.takeGatewayMite(level, second), "another player has an own cooldown");
        CompoundTag saved = first.saveWithoutId(new CompoundTag());
        helper.assertTrue(saved.getCompound("ForgeData").getCompound(net.minecraft.world.entity.player.Player.PERSISTED_NBT_TAG)
                .contains(net.mysith.event.SoulEndermiteSpawnHandler.NEXT_GATEWAY_MITE_KEY), "the cooldown is saved with the player");
        CompoundTag persisted = first.getPersistentData().getCompound(net.minecraft.world.entity.player.Player.PERSISTED_NBT_TAG);
        persisted.putLong(net.mysith.event.SoulEndermiteSpawnHandler.NEXT_GATEWAY_MITE_KEY, level.getGameTime() - 1);
        helper.assertTrue(net.mysith.event.SoulEndermiteSpawnHandler.takeGatewayMite(level, first), "after the cooldown: a mite again");
        helper.succeed();
    }

    @GameTest(template = "umr_arena_16", batch = "umr_web_net", timeoutTicks = 80)
    public static void theWebNetBindsBrieflyAndCannotChainLock(GameTestHelper helper) {
        RitualGameTests.clearBosses(helper);
        for (int x = 0; x < 16; x++) for (int z = 0; z < 16; z++) helper.setBlock(x, 0, z, Blocks.STONE);
        var recipe = helper.getLevel().getRecipeManager().byKey(new net.minecraft.resources.ResourceLocation("usless_mobs", "web_net"));
        helper.assertTrue(recipe.isPresent() && recipe.get().getResultItem(helper.getLevel().registryAccess()).getCount() == 2,
                "web gland + four string make two nets");

        ServerPlayer player = TestPlayers.survival(helper);
        net.minecraft.world.entity.monster.Zombie zombie = helper.spawn(EntityType.ZOMBIE, new Vec3(8.5, 1, 4.5));
        zombie.setNoAi(true);
        Vec3 from = helper.absoluteVec(new Vec3(3.5, 1, 4.5));
        player.moveTo(from.x, from.y, from.z, -90.0F, 0.0F);   // facing +x, at the zombie
        player.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, new net.minecraft.world.item.ItemStack(ModItems.WEB_NET.get(), 3));
        ModItems.WEB_NET.get().use(helper.getLevel(), player, net.minecraft.world.InteractionHand.MAIN_HAND);
        helper.assertTrue(player.getMainHandItem().getCount() == 2, "a throw uses one net");
        helper.assertTrue(player.getCooldowns().isOnCooldown(ModItems.WEB_NET.get()), "short cooldown after a throw");
        helper.runAfterDelay(20, () -> {
            var slow = zombie.getEffect(net.minecraft.world.effect.MobEffects.MOVEMENT_SLOWDOWN);
            helper.assertTrue(slow != null && slow.getAmplifier() == 3, "the thrown net binds the zombie (Slowness IV), got " + slow);
            long now = helper.getLevel().getGameTime();
            helper.assertFalse(com.Momik.usless_mobs.entity.WebNetProjectile.bind(zombie, now),
                    "a second net while it shakes the first off does nothing (no chain lock by several players)");
            helper.assertTrue(com.Momik.usless_mobs.entity.WebNetProjectile.bind(zombie, now
                    + com.Momik.usless_mobs.entity.WebNetProjectile.BIND_TICKS + com.Momik.usless_mobs.entity.WebNetProjectile.SHAKE_OFF_TICKS + 1),
                    "after the shake-off time a net binds again");
            LivingEntity boss = helper.spawn(ModEntities.CORRUPTED_SILVERFISH_QUEEN.get(), new Vec3(12.5, 1, 12.5));
            helper.assertTrue(com.Momik.usless_mobs.entity.WebNetProjectile.bind(boss, now), "a boss can be netted");
            var bossSlow = boss.getEffect(net.minecraft.world.effect.MobEffects.MOVEMENT_SLOWDOWN);
            helper.assertTrue(bossSlow.getAmplifier() == 1 && bossSlow.getDuration() <= com.Momik.usless_mobs.entity.WebNetProjectile.BOSS_BIND_TICKS,
                    "bosses only briefly (Slowness II, 1.5 s)");
            boss.discard();
            zombie.discard();
            helper.succeed();
        });
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 20)
    public static void theInkHeartTeachesTheSiteCompassWhaleRuins(GameTestHelper helper) {
        ServerPlayer player = TestPlayers.survival(helper);
        net.minecraft.world.item.ItemStack compass = new net.minecraft.world.item.ItemStack(ModItems.SITE_COMPASS.get());
        player.setItemInHand(net.minecraft.world.InteractionHand.OFF_HAND, compass);
        player.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, new net.minecraft.world.item.ItemStack(ModItems.GIANT_INK_HEART.get(), 2));
        helper.assertTrue(FeatureSites.Site.CELESTIAL_SPIRE.next(false) == FeatureSites.Site.SLIME_CAVE, "whale ruins are skipped without the upgrade");
        ModItems.GIANT_INK_HEART.get().use(helper.getLevel(), player, net.minecraft.world.InteractionHand.MAIN_HAND);
        helper.assertTrue(com.Momik.usless_mobs.item.SiteCompassItem.findsWhaleRuins(player.getOffhandItem()), "the compass is upgraded");
        helper.assertTrue(player.getMainHandItem().getCount() == 1, "the heart is used for it");
        helper.assertFalse(player.hasEffect(net.minecraft.world.effect.MobEffects.CONDUIT_POWER), "the upgrade replaces the dive, not both");
        helper.assertTrue(FeatureSites.Site.CELESTIAL_SPIRE.next(true) == FeatureSites.Site.WHALE_RUIN, "an upgraded compass can pick whale ruins");
        ModItems.GIANT_INK_HEART.get().use(helper.getLevel(), player, net.minecraft.world.InteractionHand.MAIN_HAND);
        helper.assertTrue(player.getMainHandItem().getCount() == 0 && player.hasEffect(net.minecraft.world.effect.MobEffects.CONDUIT_POWER),
                "an already upgraded compass leaves the heart to its dive");
        helper.succeed();
    }

    /** The web cave spider's placement rule accepts a dark spot at a web nest and refuses one without a web. */
    @GameTest(template = "umr_arena_16", batch = "umr_web_spider_spawn", timeoutTicks = 60)
    public static void webCaveSpiderSpawnsAtAWebNest(GameTestHelper helper) {
        for (int x = 0; x < 16; x++) for (int z = 0; z < 16; z++) for (int y = 0; y < 8; y++) {
            boolean shell = x == 0 || z == 0 || x == 15 || z == 15 || y == 0 || y == 7;
            helper.setBlock(x, y, z, shell ? Blocks.STONE : Blocks.AIR);
        }
        helper.setBlock(4, 2, 4, Blocks.COBWEB);
        helper.runAfterDelay(30, () -> {
            ServerLevel level = helper.getLevel();
            BlockPos nest = helper.absolutePos(new BlockPos(4, 1, 5));
            BlockPos bare = helper.absolutePos(new BlockPos(11, 1, 11));
            var type = ModEntities.WEB_CAVE_SPIDER.get();
            boolean dark = net.minecraft.world.entity.monster.Monster.isDarkEnoughToSpawn(level, nest, level.random);
            boolean atNest = net.minecraft.world.entity.SpawnPlacements.checkSpawnRules(type, level, net.minecraft.world.entity.MobSpawnType.NATURAL, nest, level.random);
            boolean atBare = net.minecraft.world.entity.SpawnPlacements.checkSpawnRules(type, level, net.minecraft.world.entity.MobSpawnType.NATURAL, bare, level.random);
            helper.assertTrue(atNest, "a dark web nest must accept the spider (dark=" + dark + ", block light=" +
                    level.getBrightness(net.minecraft.world.level.LightLayer.BLOCK, nest) + ", sky=" + level.getBrightness(net.minecraft.world.level.LightLayer.SKY, nest) + ")");
            helper.assertFalse(atBare, "no web, outside dripstone caves: refused");
            helper.succeed();
        });
    }
}
