package com.Momik.usless_mobs.event;

import com.Momik.usless_mobs.Usless_mobs;
import com.Momik.usless_mobs.entity.BlueSlimeEntity;
import com.Momik.usless_mobs.entity.CelestialSlimeEntity;
import com.Momik.usless_mobs.entity.CoralDrownedEntity;
import com.Momik.usless_mobs.entity.EnderSlimeEntity;
import com.Momik.usless_mobs.entity.FrostStrayEntity;
import com.Momik.usless_mobs.entity.HelpingAllayEntity;
import com.Momik.usless_mobs.entity.GiantGlowSquidEntity;
import com.Momik.usless_mobs.entity.GiantSquidEntity;
import com.Momik.usless_mobs.entity.KingSlimeEntity;
import com.Momik.usless_mobs.entity.LivingAxolotlEntity;
import com.Momik.usless_mobs.entity.LivingBatEntity;
import com.Momik.usless_mobs.entity.LivingBossEntity;
import com.Momik.usless_mobs.entity.LivingGlowSquidEntity;
import com.Momik.usless_mobs.entity.LivingOcelotEntity;
import com.Momik.usless_mobs.entity.LivingPolarBearEntity;
import com.Momik.usless_mobs.entity.LivingSquidEntity;
import com.Momik.usless_mobs.entity.OctopusEntity;
import com.Momik.usless_mobs.entity.RootedHuskEntity;
import com.Momik.usless_mobs.entity.WebCaveSpiderEntity;
import com.Momik.usless_mobs.entity.WitchBossEntity;
import com.Momik.usless_mobs.registry.ModEntities;
import net.minecraft.world.entity.SpawnPlacements;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraftforge.event.entity.EntityAttributeCreationEvent;
import net.minecraftforge.event.entity.SpawnPlacementRegisterEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.mysith.silverfish.CorruptedSilverfishEntity;

@Mod.EventBusSubscriber(modid = Usless_mobs.MODID, bus = Mod.EventBusSubscriber.Bus.MOD)
public final class CommonModEvents {
    private CommonModEvents() {
    }

    @SubscribeEvent
    public static void registerAttributes(EntityAttributeCreationEvent event) {
        event.put(ModEntities.BLAUER_SCHLEIM.get(), BlueSlimeEntity.createAttributes().build());
        event.put(ModEntities.KING_SCHLEIM.get(), KingSlimeEntity.createAttributes().build());
        event.put(ModEntities.ENDER_SCHLEIM.get(), EnderSlimeEntity.createAttributes().build());
        event.put(ModEntities.CELESTIAL_SLIME.get(), CelestialSlimeEntity.createAttributes().build());
        event.put(ModEntities.CORRUPTED_SILVERFISH.get(), CorruptedSilverfishEntity.createAttributes().build());
        event.put(ModEntities.CORRUPTED_SILVERFISH_QUEEN.get(), net.mysith.silverfish.CorruptedSilverfishQueenEntity.createQueenAttributes().build());
        event.put(ModEntities.LIVING_BOSS.get(), LivingBossEntity.createAttributes().build());
        event.put(ModEntities.FROST_STRAY.get(), FrostStrayEntity.createAttributes().build());
        event.put(ModEntities.WEB_CAVE_SPIDER.get(), WebCaveSpiderEntity.createAttributes().build());
        event.put(ModEntities.CORAL_DROWNED.get(), CoralDrownedEntity.createAttributes().build());
        event.put(ModEntities.OCTOPUS.get(), OctopusEntity.createAttributes().build());
        event.put(ModEntities.WITCH_BOSS.get(), WitchBossEntity.createAttributes().build());
        event.put(ModEntities.HELPING_ALLAY.get(), HelpingAllayEntity.createAttributes().build());
        event.put(ModEntities.LIVING_SQUID.get(), LivingSquidEntity.createAttributes().build());
        event.put(ModEntities.GIANT_SQUID.get(), GiantSquidEntity.createAttributes().build());
        event.put(ModEntities.GIANT_GLOW_SQUID.get(), GiantGlowSquidEntity.createAttributes().build());
        event.put(ModEntities.LIVING_GLOW_SQUID.get(), LivingGlowSquidEntity.createAttributes().build());
        event.put(ModEntities.LIVING_POLAR_BEAR.get(), LivingPolarBearEntity.createAttributes().build());
        event.put(ModEntities.LIVING_AXOLOTL.get(), LivingAxolotlEntity.createAttributes().build());
        event.put(ModEntities.LIVING_OCELOT.get(), LivingOcelotEntity.createAttributes().build());
        event.put(ModEntities.LIVING_BAT.get(), LivingBatEntity.createAttributes().build());
        event.put(ModEntities.ROOT_SPIRIT.get(), net.minecraft.world.entity.monster.Vex.createAttributes().build());
        event.put(ModEntities.WITCH_HOUND.get(), net.minecraft.world.entity.animal.Wolf.createAttributes().build());
        event.put(ModEntities.WITCH_DECOY.get(), net.minecraft.world.entity.animal.Rabbit.createAttributes().build());
        event.put(ModEntities.ROOTED_HUSK.get(), RootedHuskEntity.createAttributes().build());
    }

    /** The reworked mobs extend their vanilla model; its spawn rule is typed to the vanilla entity type. */
    @SuppressWarnings("unchecked")
    private static <T extends net.minecraft.world.entity.Entity> net.minecraft.world.entity.EntityType<T> castType(
            net.minecraft.world.entity.EntityType<?> type) {
        return (net.minecraft.world.entity.EntityType<T>) type;
    }

    @SubscribeEvent
    public static void registerSpawnPlacements(SpawnPlacementRegisterEvent event) {
        event.register(ModEntities.BLAUER_SCHLEIM.get(),
                SpawnPlacements.Type.ON_GROUND,
                Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,
                BlueSlimeEntity::checkBlueSlimeSpawnRules,
                SpawnPlacementRegisterEvent.Operation.OR);
        event.register(ModEntities.KING_SCHLEIM.get(),
                SpawnPlacements.Type.ON_GROUND,
                Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,
                KingSlimeEntity::checkKingSlimeSpawnRules,
                SpawnPlacementRegisterEvent.Operation.OR);
        event.register(ModEntities.ENDER_SCHLEIM.get(),
                SpawnPlacements.Type.ON_GROUND,
                Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,
                EnderSlimeEntity::checkEnderSlimeSpawnRules,
                SpawnPlacementRegisterEvent.Operation.OR);
        event.register(ModEntities.CELESTIAL_SLIME.get(),
                SpawnPlacements.Type.ON_GROUND,
                Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,
                CelestialSlimeEntity::checkCelestialSlimeSpawnRules,
                SpawnPlacementRegisterEvent.Operation.OR);
        event.register(ModEntities.CORRUPTED_SILVERFISH.get(),
                SpawnPlacements.Type.ON_GROUND,
                Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,
                CorruptedSilverfishEntity::checkCorruptedSilverfishSpawnRules,
                SpawnPlacementRegisterEvent.Operation.OR);
        event.register(ModEntities.FROST_STRAY.get(),
                SpawnPlacements.Type.ON_GROUND,
                Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,
                net.minecraft.world.entity.monster.Monster::checkMonsterSpawnRules,
                SpawnPlacementRegisterEvent.Operation.OR);
        event.register(ModEntities.WEB_CAVE_SPIDER.get(),
                SpawnPlacements.Type.ON_GROUND,
                Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,
                // dripstone caves anywhere; elsewhere underground (lush caves, mineshafts) only at a visible web nest
                (type, level, reason, pos, random) -> net.minecraft.world.entity.monster.Monster.checkMonsterSpawnRules(type, level, reason, pos, random)
                        && (reason != net.minecraft.world.entity.MobSpawnType.NATURAL
                            || level.getBiome(pos).is(net.minecraft.world.level.biome.Biomes.DRIPSTONE_CAVES)
                            || com.Momik.usless_mobs.world.SurvivalSpawnRules.nearCobweb(level, pos)),
                SpawnPlacementRegisterEvent.Operation.OR);
        event.register(ModEntities.CORAL_DROWNED.get(),
                SpawnPlacements.Type.IN_WATER,
                Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,
                CoralDrownedEntity::checkCoralDrownedSpawnRules,
                SpawnPlacementRegisterEvent.Operation.OR);
        // Natural spawns of the reworked list mobs (biomes: data/usless_mobs/forge/biome_modifier/*_spawns.json).
        // Each uses its vanilla model's placement rule; without a placement entry water mobs would be
        // checked as ON_GROUND and never spawn in water.
        event.register(ModEntities.LIVING_SQUID.get(),
                SpawnPlacements.Type.IN_WATER,
                Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,
                // open ocean below the bright top layer (4 to 40 blocks under sea level)
                (type, level, reason, pos, random) -> reason != net.minecraft.world.entity.MobSpawnType.NATURAL
                        || com.Momik.usless_mobs.world.SurvivalSpawnRules.belowSurfaceLayer(level, pos, 4, 40),
                SpawnPlacementRegisterEvent.Operation.OR);
        event.register(ModEntities.OCTOPUS.get(),
                SpawnPlacements.Type.IN_WATER,
                Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,
                // near rocks, reef edges and seagrass on the sea floor
                (type, level, reason, pos, random) -> reason != net.minecraft.world.entity.MobSpawnType.NATURAL
                        || com.Momik.usless_mobs.world.SurvivalSpawnRules.nearSeaFloor(level, pos),
                SpawnPlacementRegisterEvent.Operation.OR);
        event.register(ModEntities.LIVING_GLOW_SQUID.get(),
                SpawnPlacements.Type.IN_WATER,
                Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,
                // dark cave lakes, not puddles: three water blocks in every direction
                (type, level, reason, pos, random) -> net.minecraft.world.entity.GlowSquid
                        .checkGlowSquideSpawnRules(type, level, reason, pos, random)
                        && (reason != net.minecraft.world.entity.MobSpawnType.NATURAL || com.Momik.usless_mobs.world.SurvivalSpawnRules.inLargeWater(level, pos, 3)),
                SpawnPlacementRegisterEvent.Operation.OR);
        event.register(ModEntities.LIVING_AXOLOTL.get(),
                SpawnPlacements.Type.IN_WATER,
                Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,
                // vanilla wants clay below; the Big Underwater Cave has none, so any cave water below sea level
                (type, level, reason, pos, random) -> level.getFluidState(pos).is(net.minecraft.tags.FluidTags.WATER)
                        && pos.getY() < level.getSeaLevel() - 8,
                SpawnPlacementRegisterEvent.Operation.OR);
        event.register(ModEntities.LIVING_POLAR_BEAR.get(),
                SpawnPlacements.Type.ON_GROUND,
                Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,
                (type, level, reason, pos, random) -> net.minecraft.world.entity.animal.PolarBear.checkPolarBearSpawnRules(
                        castType(type), level, reason, pos, random),
                SpawnPlacementRegisterEvent.Operation.OR);
        event.register(ModEntities.LIVING_BAT.get(),
                SpawnPlacements.Type.ON_GROUND,
                Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,
                // colonies in large dark chambers: five blocks of air above the spawn point
                (type, level, reason, pos, random) -> net.minecraft.world.entity.ambient.Bat.checkBatSpawnRules(
                        castType(type), level, reason, pos, random)
                        && (reason != net.minecraft.world.entity.MobSpawnType.NATURAL || com.Momik.usless_mobs.world.SurvivalSpawnRules.tallChamber(level, pos, 5)),
                SpawnPlacementRegisterEvent.Operation.OR);
        event.register(ModEntities.ROOTED_HUSK.get(),
                SpawnPlacements.Type.ON_GROUND,
                Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,
                net.minecraft.world.entity.monster.Monster::checkMonsterSpawnRules,
                SpawnPlacementRegisterEvent.Operation.OR);
        event.register(ModEntities.GIANT_GLOW_SQUID.get(),
                SpawnPlacements.Type.IN_WATER,
                Heightmap.Types.OCEAN_FLOOR,
                GiantGlowSquidEntity::checkGiantGlowSquidSpawnRules,
                SpawnPlacementRegisterEvent.Operation.OR);
    }
}
