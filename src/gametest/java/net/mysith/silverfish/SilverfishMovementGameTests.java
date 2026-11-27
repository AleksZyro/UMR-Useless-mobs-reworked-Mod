package net.mysith.silverfish;

import com.Momik.usless_mobs.registry.ModEntities;
import java.util.ArrayList;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.LightLayer;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.Difficulty;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.control.BodyRotationControl;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;
import net.mysith.silverfish.CorruptedSilverfishEntity.CrystalEffect;

@GameTestHolder("usless_mobs")
@PrefixGameTestTemplate(false)
public final class SilverfishMovementGameTests {
    @GameTest(template = "umr_combat_empty", timeoutTicks = 30)
    public static void idleHeadTrackingCannotOscillateWholeBody(GameTestHelper h) {
        var mob = ModEntities.CORRUPTED_SILVERFISH.get().create(h.getLevel());
        mob.setYRot(0);
        mob.yBodyRot = 0;
        mob.yHeadRot = 80;
        // Execute the actual inherited Minecraft controller as a regression witness:
        // it turns the body away from the heading Silverfish restores each tick.
        new BodyRotationControl(mob).clientTick();
        h.assertTrue(Math.abs(mob.yBodyRot) > 1, "Old controller conflict was not reproduced");
        System.out.println("SILVERFISH_YAW_WITNESS inherited_body=" + mob.yBodyRot + " entity=" + mob.getYRot());
        for (float heading : new float[]{0, 80, -90, 179, -179}) {
            mob.setYRot(heading);
            for (int tick = 0; tick < 35; tick++) {
                mob.yBodyRot = mob.yBodyRotO = heading; // Silverfish's start-of-tick heading.
                mob.yHeadRot = heading + (tick % 2 == 0 ? 80 : -80);
                mob.tickHeadTurn(heading, 0);
                h.assertTrue(mob.yBodyRot == heading, "Head tracking shakes the entire insect");
            }
        }
        h.succeed();
    }

    private static CorruptedSilverfishEntity spawn(GameTestHelper h) {
        h.getLevel().getServer().setDifficulty(Difficulty.NORMAL, true);
        for (int x = 0; x < 8; x++) for (int z = 0; z < 8; z++) h.setBlock(x, 0, z, Blocks.STONE);
        var mob = ModEntities.CORRUPTED_SILVERFISH.get().create(h.getLevel());
        mob.goalSelector.removeAllGoals(goal -> true);
        mob.targetSelector.removeAllGoals(goal -> true);
        mob.setPos(h.absoluteVec(new Vec3(3.5, 1, 3.5)));
        h.assertTrue(h.getLevel().addFreshEntity(mob), "Spawn failed");
        return mob;
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 30)
    public static void leapFacesForwardInEightDirections(GameTestHelper h) {
        var mobs = new ArrayList<CorruptedSilverfishEntity>();
        var directions = new ArrayList<Vec3>();
        h.runAtTickTime(1, () -> {
            for (int index = 0; index < 8; index++) {
                var mob = spawn(h);
                mob.setNoGravity(true);
                mob.setOnGround(true);
                Vec3 direction = new Vec3(Math.sin(index * Math.PI / 4), 0, Math.cos(index * Math.PI / 4));
                var victim = h.spawn(EntityType.COW, new Vec3(3.5 + direction.x * 3, 1, 3.5 + direction.z * 3));
                victim.setNoAi(true);
                victim.setNoGravity(true);
                mob.setTarget(victim);
                mob.setYRot(137); // Deliberately unrelated old waypoint heading.
                mob.getMoveControl().setWantedPosition(mob.getX() + 4, mob.getY(), mob.getZ() - 3, 1);
                h.assertTrue(mob.crystalAttackGoal().canUse(), "Leap not eligible");
                mob.crystalAttackGoal().start();
                mobs.add(mob);
                directions.add(direction);
            }
        });
        h.runAtTickTime(5, () -> {
            for (int i = 0; i < mobs.size(); i++) {
                var mob = mobs.get(i);
                mob.setDeltaMovement(.3, 0, -.2); // Old sideways momentum must not survive takeoff.
                mob.crystalAttackGoal().tick();
                Vec3 expected = directions.get(i);
                Vec3 velocity = mob.getDeltaMovement();
                h.assertTrue(velocity.subtract(expected.scale(.54).add(0, .4, 0)).length() < .001,
                        "Launch has sideways drift or wrong spider arc: " + i);
                Vec3 forward = Vec3.directionFromRotation(0, mob.yBodyRot);
                h.assertTrue(forward.dot(expected) > .9999, "Body faces sideways during leap: " + i);
                h.assertTrue(Math.abs(mob.getYRot() - mob.yHeadRot) < .001, "Head/entity heading differs");
            }
            h.succeed();
        });
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 30)
    public static void jumpAndBiteAreSoundOnlyButNovaKeepsParticles(GameTestHelper h) {
        for (CrystalEffect effect : new CrystalEffect[]{CrystalEffect.ATTACK, CrystalEffect.LUNGE}) {
            h.assertTrue(effect.dust == 0 && effect.chips == 0, "Ordinary attack still emits pixels");
            h.assertTrue(effect.sound.get().getLocation().getNamespace().equals("usless_mobs"), "Custom sound lost");
        }
        h.assertTrue(CrystalEffect.NOVA.dust > 0 && CrystalEffect.NOVA.chips > 0, "Circle attack lost its effects");
        h.succeed();
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 30)
    public static void rotatingInOneBlockLaneDoesNotGrowCore(GameTestHelper h) {
        var mob = spawn(h);
        for (int z = 0; z < 8; z++) for (int y = 1; y <= 2; y++) {
            h.setBlock(2, y, z, Blocks.STONE);
            h.setBlock(4, y, z, Blocks.STONE);
        }
        for (int yaw = 0; yaw < 360; yaw += 15) {
            mob.yBodyRot = yaw;
            mob.setPos(mob.position());
            h.assertTrue(h.getLevel().noCollision(mob, mob.getBoundingBox()), "Turning grows core into wall: " + yaw);
            h.assertTrue(Math.abs(mob.getBoundingBox().getXsize() - .72) < .0001, "Variable collision width");
        }
        h.succeed();
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 30)
    public static void clearanceDoesNotBrakeAirborneHeadNearWall(GameTestHelper h) {
        var mob = spawn(h);
        mob.setYBodyRot(-90);
        mob.setPos(h.absoluteVec(new Vec3(2.5, 1, 3.5)));
        for (int y = 1; y <= 3; y++) h.setBlock(3, y, 3, Blocks.STONE);
        var clearance = new CorruptedSilverfishClearance(mob);
        h.assertTrue(!clearance.hasFullBodyClearance(clearance.fullBodyBounds()), "Fixture lacks head overlap");
        h.assertTrue(h.getLevel().noCollision(mob, mob.getBoundingBox()), "Fixture core is inside wall");
        mob.setOnGround(false);
        Vec3 launch = new Vec3(.4, .4, 0);
        mob.setDeltaMovement(launch);
        clearance.tick();
        h.assertTrue(mob.getDeltaMovement().equals(launch), "Clearance erased jump velocity");
        h.succeed();
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 30)
    public static void supportedCoreCanOverhangAtAPathEdge(GameTestHelper h) {
        var mob = spawn(h);
        mob.setYBodyRot(0);
        mob.setOnGround(true);
        h.setBlock(3, 0, 4, Blocks.AIR);
        var clearance = new CorruptedSilverfishClearance(mob);
        h.assertTrue(clearance.hasSafeBodySupport(), "Head overhang rejects a supported core");
        Vec3 velocity = new Vec3(0, 0, .2);
        mob.setDeltaMovement(velocity);
        clearance.tick();
        h.assertTrue(mob.getDeltaMovement().equals(velocity), "Edge overhang brakes navigation");
        h.succeed();
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 120)
    public static void navigationClimbsOneBlockStep(GameTestHelper h) {
        var mob = spawn(h);
        for (int x = 0; x < 8; x++) for (int z = 4; z < 8; z++) h.setBlock(x, 1, z, Blocks.STONE);
        h.runAtTickTime(5, () -> {
            Vec3 goal = h.absoluteVec(new Vec3(3.5, 2, 6.5));
            h.assertTrue(mob.getNavigation().moveTo(goal.x, goal.y, goal.z, 1), "No path up a step");
        });
        h.runAtTickTime(90, () -> {
            Vec3 goal = h.absoluteVec(new Vec3(3.5, 2, 6.5));
            h.assertTrue(mob.position().distanceTo(goal) < .9, "Stopped at step instead of following path: " + mob.position());
            h.succeed();
        });
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 150)
    public static void navigationTurnsAroundSolidWall(GameTestHelper h) {
        var mob = spawn(h);
        mob.setPos(h.absoluteVec(new Vec3(1.5, 1, 3.5)));
        for (int z = 2; z <= 5; z++) for (int y = 1; y <= 3; y++) h.setBlock(3, y, z, Blocks.STONE);
        h.runAtTickTime(5, () -> {
            Vec3 goal = h.absoluteVec(new Vec3(5.5, 1, 3.5));
            h.assertTrue(mob.getNavigation().moveTo(goal.x, goal.y, goal.z, 1), "No route around wall");
        });
        h.runAtTickTime(120, () -> {
            Vec3 goal = h.absoluteVec(new Vec3(5.5, 1, 3.5));
            h.assertTrue(mob.position().distanceTo(goal) < 1, "Did not follow route around wall: " + mob.position());
            h.assertTrue(h.getLevel().noCollision(mob, mob.getBoundingBox()), "Body entered wall");
            h.succeed();
        });
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 40)
    public static void sunlightRequiresDayOpenSkyAndDryWeather(GameTestHelper h) {
        var mob = spawn(h);
        mob.setNoAi(true);
        mob.setNoGravity(true);
        var level = h.getLevel();
        int x = mob.blockPosition().getX();
        int z = mob.blockPosition().getZ();
        int surface = Math.max(level.getHeight(Heightmap.Types.MOTION_BLOCKING, x, z),
                level.getHeight(Heightmap.Types.MOTION_BLOCKING, x + 1, z));
        // This project's GameTest arena is underground (-59), under generated terrain.
        // Test actual sunlight above that terrain, not in a shaft that water can refill.
        Vec3 sunny = new Vec3(mob.getX(), Math.max(128, surface + 4), mob.getZ());
        mob.setPos(sunny);
        level.setBlockAndUpdate(BlockPos.containing(sunny).offset(1, 2, 0), Blocks.STONE.defaultBlockState());
        level.setBlockAndUpdate(BlockPos.containing(sunny).offset(2, 0, 0), Blocks.GLOWSTONE.defaultBlockState());
        System.out.println("SILVERFISH_SUN_FIXTURE surface=" + surface + " sunny=" + sunny);
        h.runAtTickTime(20, () -> checkSunlight(h, mob, sunny));
    }

    private static void checkSunlight(GameTestHelper h, CorruptedSilverfishEntity mob, Vec3 sunny) {
        var level = h.getLevel();
        long time = level.getDayTime();
        float rain = level.getRainLevel(1);
        try {
            level.setRainLevel(0);
            level.setDayTime(6000);
            level.updateSkyBrightness();
            h.assertTrue(mob.hasDirectSunlight(), "Open noon sky not recognised: sky=" + level.dimensionType().hasSkyLight()
                    + " day=" + level.isDay() + " time=" + level.getDayTime() + " darkness=" + level.getSkyDarken()
                    + " rain=" + level.isRaining() + " water=" + mob.isInWaterOrBubble()
                    + " skyVisible=" + level.canSeeSky(mob.blockPosition()) + " skyLight=" + level.getBrightness(LightLayer.SKY, mob.blockPosition())
                    + " height=" + level.getHeight(Heightmap.Types.MOTION_BLOCKING, mob.blockPosition().getX(), mob.blockPosition().getZ())
                    + " pos=" + mob.position());
            mob.aiStep();
            h.assertTrue(mob.isInDirectSunlight(), "Server did not set synchronised sunlight flag");
            mob.setPos(sunny.add(1, 0, 0));
            h.assertTrue(!mob.hasDirectSunlight(), "Roof/artificial light treated as sunlight");
            mob.aiStep();
            h.assertTrue(!mob.isInDirectSunlight(), "Shade did not clear sunlight flag");
            mob.setPos(sunny);
            level.setDayTime(18000);
            level.updateSkyBrightness();
            h.assertTrue(!mob.hasDirectSunlight(), "Open night sky treated as sunlight");
            level.setDayTime(6000);
            level.setRainLevel(1);
            level.updateSkyBrightness();
            h.assertTrue(!mob.hasDirectSunlight(), "Rain treated as direct sunlight");
            level.setRainLevel(0);
            level.updateSkyBrightness();
            mob.aiStep();
            mob.hurt(mob.damageSources().genericKill(), 100);
            h.assertTrue(!mob.isInDirectSunlight(), "Corpse still shakes in sunlight");
            h.succeed();
        } finally {
            level.setDayTime(time);
            level.setRainLevel(rain);
            level.updateSkyBrightness();
            level.removeBlock(BlockPos.containing(sunny).offset(1, 2, 0), false);
            level.removeBlock(BlockPos.containing(sunny).offset(2, 0, 0), false);
        }
    }
}
