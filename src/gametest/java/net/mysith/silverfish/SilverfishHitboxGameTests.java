package net.mysith.silverfish;

import com.Momik.usless_mobs.registry.ModEntities;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.Difficulty;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;
import software.bernie.geckolib.core.animation.AnimationState;

@GameTestHolder("usless_mobs")
@PrefixGameTestTemplate(false)
public final class SilverfishHitboxGameTests {
    private static CorruptedSilverfishEntity spawn(GameTestHelper h) {
        h.getLevel().getServer().setDifficulty(Difficulty.NORMAL, true);
        for (int x = 0; x < 8; x++) for (int z = 0; z < 8; z++) h.setBlock(x, 0, z, Blocks.STONE);
        var mob = ModEntities.CORRUPTED_SILVERFISH.get().create(h.getLevel());
        mob.setNoAi(true);
        mob.setPos(h.absoluteVec(new Vec3(3.5, 1, 3.5)));
        h.assertTrue(h.getLevel().addFreshEntity(mob), "Spawn failed");
        return mob;
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 30)
    public static void partsRegisteredWithStableNetworkIds(GameTestHelper h) {
        var mob = spawn(h);
        var other = EntityType.COW.create(h.getLevel());
        for (int i = 0; i < mob.damageParts().length; i++) {
            var part = mob.damageParts()[i];
            h.assertTrue(part.getId() == mob.getId() + i + 1, "Part ID must follow parent ID");
            h.assertTrue(other.getId() != part.getId(), "Part ID collided with next entity");
            h.assertTrue(h.getLevel().getEntityOrPart(part.getId()) == part, "Server interaction lookup failed");
        }
        // Simulate the spawn-packet ID remap on an unregistered client-style instance.
        var replica = ModEntities.CORRUPTED_SILVERFISH.get().create(h.getLevel());
        replica.setId(mob.getId());
        for (int i = 0; i < replica.damageParts().length; i++) {
            h.assertTrue(replica.damageParts()[i].getId() == mob.damageParts()[i].getId(), "Client remap differs");
        }
        h.succeed();
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 30)
    public static void rotatedPartsFollowImmediatelyAndStayLow(GameTestHelper h) {
        var mob = spawn(h);
        for (float yaw : new float[]{0, 45, 90, 135, 180, 270}) {
            mob.yBodyRot = yaw;
            mob.setPos(mob.position());
            double radians = Math.toRadians(yaw);
            Vec3 expected = mob.position().add(-Math.sin(radians) * .50, 0, Math.cos(radians) * .50);
            h.assertTrue(mob.damageParts()[0].position().distanceTo(expected) < 1e-6, "Front did not rotate/teleport");
            h.assertTrue(mob.damageParts()[0].getBoundingBox().getYsize() <= .321, "Head box includes empty air");
            h.assertTrue(mob.damageParts()[0].getBoundingBox().intersects(mob.getBoundingBox()), "Gap between head and body");
            h.assertTrue(mob.damageParts()[1].getBoundingBox().intersects(mob.getBoundingBox()), "Gap between tail and body");
            h.assertTrue(Math.abs(mob.getBoundingBox().getYsize() - .50) < 1e-6, "Hitbox must cover core, not crystal tips");
            double oldWidth = Math.abs(Math.cos(radians)) * .99 + Math.abs(Math.sin(radians)) * 1.12;
            double oldLength = Math.abs(Math.sin(radians)) * .99 + Math.abs(Math.cos(radians)) * 1.12;
            var box = mob.getBoundingBox();
            h.assertTrue(box.getXsize() * box.getYsize() * box.getZsize() < oldWidth * oldLength * .81 * .38,
                    "Hitbox was not substantially reduced at this heading");
        }
        h.succeed();
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 30)
    public static void fitsOneBlockLaneAndRejectsWall(GameTestHelper h) {
        var mob = spawn(h);
        for (int z = 0; z < 8; z++) for (int y = 1; y <= 2; y++) {
            h.setBlock(2, y, z, Blocks.STONE);
            h.setBlock(4, y, z, Blocks.STONE);
        }
        mob.yBodyRot = 0;
        mob.setPos(h.absoluteVec(new Vec3(3.5, 1, 3.5)));
        var clearance = new CorruptedSilverfishClearance(mob);
        h.assertTrue(mob.getBbWidth() < 1, "Path node width must not round up to two blocks");
        h.assertTrue(Math.abs(mob.getBoundingBox().getXsize() - .72) < 1e-6, "Wrong core width");
        for (double z : new double[]{2.5, 3.0, 3.5, 4.0, 4.5, 5.0}) {
            mob.setPos(h.absoluteVec(new Vec3(3.5, 1, z)));
            h.assertTrue(h.getLevel().noCollision(mob, mob.getBoundingBox()), "Body collides in one-block lane");
            h.assertTrue(clearance.hasFullBodyClearance(clearance.fullBodyBounds()), "Head/tail blocks lane");
        }
        mob.setPos(mob.position().add(.20, 0, 0));
        h.assertTrue(!h.getLevel().noCollision(mob, mob.getBoundingBox()), "Body can enter the wall");
        h.succeed();
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 30)
    public static void onlyWalkingUsesFasterCadence(GameTestHelper h) {
        var mob = spawn(h);
        var controllers = mob.getAnimatableInstanceCache().<CorruptedSilverfishEntity>getManagerForId(mob.getId()).getAnimationControllers();
        var movement = controllers.get("movement");
        var action = controllers.get("action");
        for (boolean moving : new boolean[]{false, true, true, false, true, false}) {
            var state = new AnimationState<>(mob, 0, moving ? 1 : 0, 0, moving).withController(movement);
            movement.getStateHandler().handle(state);
            h.assertTrue(movement.getAnimationSpeed() == (moving ? 3 : 1), "Wrong walk/idle cadence");
            h.assertTrue(action.getAnimationSpeed() == 1, "Walk speed leaked into attack/hurt/death timing");
        }
        h.succeed();
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 60)
    public static void ordinaryNavigationMovesAcrossLevelFloor(GameTestHelper h) {
        var mob = spawn(h);
        mob.goalSelector.removeAllGoals(goal -> true);
        mob.targetSelector.removeAllGoals(goal -> true);
        mob.setNoAi(false);
        h.runAtTickTime(5, () -> {
            Vec3 target = h.absoluteVec(new Vec3(3.5, 1, 6.0));
            h.assertTrue(mob.getNavigation().moveTo(target.x, target.y, target.z, 1), "No path on open flat floor");
        });
        h.runAtTickTime(40, () -> {
            Vec3 start = h.absoluteVec(new Vec3(3.5, 1, 3.5));
            h.assertTrue(mob.position().distanceTo(start) > 1, "Navigation did not move the body");
            h.succeed();
        });
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 30)
    public static void partDebugInterpolationUsesRealPreviousPosition(GameTestHelper h) {
        var mob = spawn(h);
        h.runAtTickTime(4, () -> {
            for (var part : mob.damageParts()) {
                h.assertTrue(Math.abs(part.xOld - part.getX()) < .001, "F3+B interpolates part X from origin");
                h.assertTrue(Math.abs(part.yOld - part.getY()) < .001, "F3+B interpolates part Y underground");
                h.assertTrue(Math.abs(part.zOld - part.getZ()) < .001, "F3+B interpolates part Z from origin");
            }
            h.succeed();
        });
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 30)
    public static void headAndTailRayHitsDamageParentOnlyOnce(GameTestHelper h) {
        var mob = spawn(h);
        h.runAtTickTime(2, () -> {
            double y = mob.getY() + .2;
            var front = mob.damageParts()[0];
            var rear = mob.damageParts()[1];
            h.assertTrue(front.getBoundingBox().clip(new Vec3(mob.getX(), y, mob.getZ() + 2),
                    new Vec3(mob.getX(), y, mob.getZ() + .6)).isPresent(), "Head core cannot be picked");
            h.assertTrue(rear.getBoundingBox().clip(new Vec3(mob.getX(), y, mob.getZ() - 2),
                    new Vec3(mob.getX(), y, mob.getZ() - .6)).isPresent(), "Tail core cannot be picked");
            float hp = mob.getHealth();
            h.assertTrue(front.hurt(mob.damageSources().generic(), 2), "Head damage rejected");
            mob.invulnerableTime = 0; // Ensure dedup is actually tested, not just vanilla i-frames.
            h.assertTrue(!rear.hurt(mob.damageSources().generic(), 2), "Same hit applied twice");
            h.assertTrue(mob.getHealth() == hp - 2, "Wrong parent health after part hit");
        });
        h.runAtTickTime(4, () -> {
            mob.invulnerableTime = 0;
            h.assertTrue(mob.damageParts()[1].hurt(mob.damageSources().generic(), 1), "Later tail hit rejected");
            h.succeed();
        });
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 65)
    public static void fullDeathClipThenPartCleanup(GameTestHelper h) {
        var mob = spawn(h);
        int partId = mob.damageParts()[0].getId();
        h.runAtTickTime(2, () -> mob.hurt(mob.damageSources().genericKill(), 100));
        h.runAtTickTime(41, () -> {
            h.assertTrue(!mob.isRemoved(), "Removed before roll/curl and held-pose window");
            h.assertTrue(!mob.damageParts()[0].isPickable(), "Dead part is still pickable");
        });
        h.runAtTickTime(50, () -> {
            h.assertTrue(mob.isRemoved(), "Corpse was not removed");
            h.assertTrue(h.getLevel().getEntityOrPart(partId) == null, "Ghost part remained in server registry");
            h.succeed();
        });
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 30)
    public static void raysThroughDecorativeExtremitiesMiss(GameTestHelper h) {
        var mob = spawn(h);
        mob.yBodyRot = 0;
        mob.setPos(mob.position());
        for (Vec3 offset : new Vec3[]{new Vec3(0,.65,0), new Vec3(.46,.2,0)}) {
            Vec3 start = mob.position().add(offset).add(0,0,-2);
            Vec3 end = mob.position().add(offset).add(0,0,2);
            h.assertTrue(mob.getBoundingBox().clip(start,end).isEmpty(), "Decorative air still hits body");
            for (var part : mob.damageParts()) {
                h.assertTrue(part.getBoundingBox().clip(start,end).isEmpty(), "Decorative air still hits part");
            }
        }
        h.assertTrue(mob.getBoundingBox().clip(mob.position().add(0,.25,-2),
                mob.position().add(0,.25,2)).isPresent(), "Compact body became impossible to hit");
        h.succeed();
    }
}
