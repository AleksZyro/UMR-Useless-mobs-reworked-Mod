package net.mysith.silverfish;

import com.Momik.usless_mobs.registry.ModEntities;
import java.util.EnumMap;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.Difficulty;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.animal.Cow;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;
import net.mysith.silverfish.CorruptedSilverfishEntity.CrystalEffect;

/** Real server damage/effects. Controlled goal tests plus an unmodified selector integration case. */
@GameTestHolder("usless_mobs")
@PrefixGameTestTemplate(false)
public final class SilverfishAttackGameTests {
    private static final class RetaliatingCow extends Cow {
        RetaliatingCow(Level level) { super(EntityType.COW, level); }
        @Override public boolean hurt(net.minecraft.world.damagesource.DamageSource source, float amount) {
            boolean hit = super.hurt(source, amount);
            if (hit && source.getEntity() instanceof CorruptedSilverfishEntity attacker) {
                attacker.hurt(attacker.damageSources().generic(), 1);
            }
            return hit;
        }
    }

    private static final class Observed extends CorruptedSilverfishEntity {
        final EnumMap<CrystalEffect, Integer> effects = new EnumMap<>(CrystalEffect.class);
        Observed(Level level, boolean manual) {
            super(ModEntities.CORRUPTED_SILVERFISH.get(), level);
            if (manual) {
                for (var wrapped : goalSelector.getAvailableGoals().stream().toList()) {
                    goalSelector.removeGoal(wrapped.getGoal());
                }
                for (var wrapped : targetSelector.getAvailableGoals().stream().toList()) {
                    targetSelector.removeGoal(wrapped.getGoal());
                }
            }
        }
        @Override protected boolean emitCrystalEffect(CrystalEffect effect, Vec3 point) {
            boolean emitted = super.emitCrystalEffect(effect, point);
            if (emitted) effects.merge(effect, 1, Integer::sum);
            return emitted;
        }
        int count(CrystalEffect effect) { return effects.getOrDefault(effect, 0); }
    }

    private static Observed spawn(GameTestHelper h, boolean manual) {
        h.getLevel().getServer().setDifficulty(Difficulty.NORMAL, true);
        for (int x = 0; x < 8; x++) for (int z = 0; z < 8; z++) h.setBlock(x, 0, z, Blocks.STONE);
        Observed mob = new Observed(h.getLevel(), manual);
        mob.setPos(h.absoluteVec(new Vec3(2, 1, 3.5)));
        mob.setNoGravity(true);
        mob.setOnGround(true);
        h.assertTrue(h.getLevel().addFreshEntity(mob), "Silverfish spawn failed");
        return mob;
    }

    private static Cow target(GameTestHelper h, double x, double z) {
        Cow cow = h.spawn(EntityType.COW, new Vec3(x, 1, z));
        cow.setNoAi(true);
        cow.setNoGravity(true);
        cow.getAttribute(Attributes.MAX_HEALTH).setBaseValue(100);
        cow.getAttribute(Attributes.KNOCKBACK_RESISTANCE).setBaseValue(1);
        cow.setHealth(100);
        return cow;
    }

    private static void begin(GameTestHelper h, Observed mob, Cow target,
                              CorruptedSilverfishAttackGoal.Attack expected) {
        mob.setTarget(target);
        mob.setOnGround(true);
        h.assertTrue(mob.crystalAttackGoal().canUse(), "Special did not become eligible");
        mob.crystalAttackGoal().start();
        h.assertTrue(mob.crystalAttackGoal().activeAttack() == expected, "Wrong special selected");
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 180)
    public static void novaTelegraphSingleHitAndCooldown(GameTestHelper h) {
        var mob = spawn(h, true);
        var cow = target(h, 4.0, 3.5);
        h.runAtTickTime(1, () -> begin(h, mob, cow, CorruptedSilverfishAttackGoal.Attack.NOVA));
        h.runAtTickTime(16, () -> {
            mob.crystalAttackGoal().tick();
            h.assertTrue(cow.getHealth() == 100, "Damage before the 16-tick warning elapsed");
        });
        h.runAtTickTime(17, () -> {
            mob.crystalAttackGoal().tick();
            h.assertTrue(cow.getHealth() == 96, "Nova damage should be four once");
            h.assertTrue(cow.hasEffect(MobEffects.MOVEMENT_SLOWDOWN), "Nova slow absent");
            cow.invulnerableTime = 0;
            mob.crystalAttackGoal().tick();
            h.assertTrue(cow.getHealth() == 96 && mob.count(CrystalEffect.NOVA) == 1, "Nova repeated");
            mob.crystalAttackGoal().stop();
            h.assertTrue(!mob.crystalAttackGoal().canUse(), "Cooldown bypassed by stop");
        });
        h.runAtTickTime(160, () -> {
            mob.setOnGround(true);
            h.assertTrue(!mob.crystalAttackGoal().canUse(), "Nova cooldown expired early");
        });
        h.runAtTickTime(161, () -> {
            mob.setOnGround(true);
            h.assertTrue(mob.crystalAttackGoal().canUse(), "Nova cooldown never recovered");
            h.succeed();
        });
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 35)
    public static void novaRespectsCoverAndRange(GameTestHelper h) {
        var mob = spawn(h, true);
        var cow = target(h, 4.5, 3.5);
        h.runAtTickTime(1, () -> begin(h, mob, cow, CorruptedSilverfishAttackGoal.Attack.NOVA));
        h.runAtTickTime(2, () -> {
            for (int y = 1; y < 4; y++) for (int z = 2; z < 6; z++) h.setBlock(3, y, z, Blocks.STONE);
        });
        h.runAtTickTime(17, () -> {
            mob.crystalAttackGoal().tick();
            h.assertTrue(!mob.hasLineOfSight(cow) && cow.getHealth() == 100, "Nova hit through cover");
            h.assertTrue(!cow.hasEffect(MobEffects.MOVEMENT_SLOWDOWN), "Blocked target was slowed");
            h.succeed();
        });
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 35)
    public static void novaAllowsEscapeAndIgnoresBystanders(GameTestHelper h) {
        var mob = spawn(h, true);
        var cow = target(h, 4.5, 3.5);
        var bystander = target(h, 2, 5.5);
        h.runAtTickTime(1, () -> begin(h, mob, cow, CorruptedSilverfishAttackGoal.Attack.NOVA));
        h.runAtTickTime(2, () -> cow.setPos(h.absoluteVec(new Vec3(6.5, 1, 3.5))));
        h.runAtTickTime(17, () -> {
            mob.crystalAttackGoal().tick();
            h.assertTrue(cow.getHealth() == 100 && bystander.getHealth() == 100, "Escape/bystander filtering failed");
            h.succeed();
        });
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 35)
    public static void lungeHasFixedDirectionAndSingleContact(GameTestHelper h) {
        var mob = spawn(h, true);
        var cow = target(h, 6, 3.5);
        h.runAtTickTime(1, () -> begin(h, mob, cow, CorruptedSilverfishAttackGoal.Attack.LUNGE));
        h.runAtTickTime(4, () -> {
            mob.crystalAttackGoal().tick();
            h.assertTrue(cow.getHealth() == 100 && mob.count(CrystalEffect.LUNGE) == 0, "Lunge released early");
            cow.setPos(h.absoluteVec(new Vec3(4, 1, 5.5)));
        });
        h.runAtTickTime(5, () -> {
            mob.crystalAttackGoal().tick();
            h.assertTrue(Math.abs(mob.getDeltaMovement().x - .54) < .001 && Math.abs(mob.getDeltaMovement().z) < 0.001,
                    "Lunge homed onto the dodging target");
            h.assertTrue(cow.getHealth() == 100, "Lunge hit a target outside contact bounds");
            // Bring the victim into real contact; no replacement damage implementation.
            cow.setPos(mob.position().add(1.1, 0, 0));
            mob.crystalAttackGoal().tick();
            h.assertTrue(cow.getHealth() < 100, "Lunge contact did not damage");
            float health = cow.getHealth();
            cow.invulnerableTime = 0;
            mob.crystalAttackGoal().tick();
            h.assertTrue(cow.getHealth() == health, "Lunge double hit");
            h.succeed();
        });
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 35)
    public static void hurtAndTargetChangeInterrupt(GameTestHelper h) {
        var mob = spawn(h, true);
        var cow = target(h, 4.5, 3.5);
        var second = spawn(h, true);
        second.setPos(h.absoluteVec(new Vec3(2, 1, 6.5)));
        var other = target(h, 4.5, 6.5);
        h.runAtTickTime(1, () -> {
            begin(h, mob, cow, CorruptedSilverfishAttackGoal.Attack.NOVA);
            begin(h, second, other, CorruptedSilverfishAttackGoal.Attack.NOVA);
            mob.hurt(mob.damageSources().generic(), 1);
            second.setTarget(cow);
        });
        h.runAtTickTime(17, () -> {
            mob.crystalAttackGoal().tick();
            second.crystalAttackGoal().tick();
            h.assertTrue(mob.count(CrystalEffect.NOVA) == 0 && second.count(CrystalEffect.NOVA) == 0,
                    "Interrupted attack emitted a nova");
            h.assertTrue(cow.getHealth() == 100 && other.getHealth() == 100, "Interrupted attack dealt damage");
            h.succeed();
        });
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 35)
    public static void removedDeadAndNoAiCannotRelease(GameTestHelper h) {
        var mob = spawn(h, true);
        var cow = target(h, 4.5, 3.5);
        h.runAtTickTime(1, () -> {
            begin(h, mob, cow, CorruptedSilverfishAttackGoal.Attack.NOVA);
            mob.setNoAi(true);
            mob.crystalAttackGoal().tick();
            h.assertTrue(mob.crystalAttackGoal().activeAttack() == null, "NoAI did not cancel");
            mob.hurt(mob.damageSources().generic(), 100);
            mob.discard();
        });
        h.runAtTickTime(17, () -> {
            mob.crystalAttackGoal().tick();
            h.assertTrue(!mob.crystalAttackGoal().canUse() && cow.getHealth() == 100,
                    "Removed/dead mob attacked");
            h.succeed();
        });
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 35)
    public static void twoMobsKeepIndependentSpecials(GameTestHelper h) {
        var first = spawn(h, true);
        var second = spawn(h, true);
        second.setPos(h.absoluteVec(new Vec3(2, 1, 6.5)));
        var a = target(h, 4.5, 3.5);
        var b = target(h, 4.5, 6.5);
        h.runAtTickTime(1, () -> {
            begin(h, first, a, CorruptedSilverfishAttackGoal.Attack.NOVA);
            begin(h, second, b, CorruptedSilverfishAttackGoal.Attack.NOVA);
        });
        h.runAtTickTime(17, () -> {
            first.crystalAttackGoal().tick();
            second.crystalAttackGoal().tick();
            h.assertTrue(a.getHealth() == 96 && b.getHealth() == 96, "Per-mob damage differed");
            h.assertTrue(first.count(CrystalEffect.NOVA) == 1 && second.count(CrystalEffect.NOVA) == 1,
                    "Shared special state");
            h.succeed();
        });
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 50)
    public static void realAiSelectsSpecialBeforeMelee(GameTestHelper h) {
        var mob = spawn(h, false);
        var cow = target(h, 4.5, 3.5);
        mob.setNoGravity(false);
        mob.setTarget(cow);
        h.runAtTickTime(8, () -> {
            h.assertTrue(mob.count(CrystalEffect.CHARGE) == 1, "Real goal selector did not start special");
            h.assertTrue(cow.getHealth() == 100, "Melee ran during the special windup");
        });
        h.runAtTickTime(24, () -> {
            h.assertTrue(mob.count(CrystalEffect.NOVA) == 1 && cow.getHealth() == 96,
                    "Real AI nova did not hit exactly once");
            h.succeed();
        });
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 50)
    public static void realAiLungeMovesAndHits(GameTestHelper h) {
        var mob = spawn(h, false);
        var cow = target(h, 6, 3.5);
        Vec3 start = mob.position();
        mob.setNoGravity(false);
        mob.setTarget(cow);
        for (int tick : new int[]{5, 6, 10, 15, 19, 23}) {
            h.runAtTickTime(tick, () -> System.out.println("SILVERFISH_LEAP_TRACE tick=" + tick
                    + " displacement=" + mob.position().subtract(start) + " velocity=" + mob.getDeltaMovement()
                    + " ground=" + mob.onGround() + " hp=" + cow.getHealth() + " bites=" + mob.count(CrystalEffect.ATTACK)));
        }
        h.runAtTickTime(3, () -> {
            h.assertTrue(mob.crystalAttackGoal().isLunging() && mob.count(CrystalEffect.CHARGE) == 0 && cow.getHealth() == 100,
                    "Real lunge windup failed");
        });
        h.runAtTickTime(24, () -> {
            h.assertTrue(mob.count(CrystalEffect.LUNGE) == 1, "Real lunge never launched");
            h.assertTrue(mob.position().distanceToSqr(start) > 1, "No physical lunge displacement");
            h.assertTrue(cow.getHealth() == 97 && mob.count(CrystalEffect.ATTACK) == 1,
                    "Physical lunge did not deal one normal bite: hp=" + cow.getHealth()
                            + " bites=" + mob.count(CrystalEffect.ATTACK) + " displacement=" + mob.position().subtract(start));
            h.succeed();
        });
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 50)
    public static void realAiLungeCannotPassNewWall(GameTestHelper h) {
        var mob = spawn(h, false);
        var cow = target(h, 6, 3.5);
        mob.setNoGravity(false);
        mob.setTarget(cow);
        h.runAtTickTime(3, () -> {
            h.assertTrue(mob.crystalAttackGoal().isLunging() && mob.count(CrystalEffect.CHARGE) == 0, "Lunge did not start before cover");
            for (int y = 1; y < 4; y++) for (int z = 2; z < 6; z++) h.setBlock(3, y, z, Blocks.STONE);
        });
        h.runAtTickTime(24, () -> {
            h.assertTrue(mob.count(CrystalEffect.LUNGE) == 1 && cow.getHealth() == 100,
                    "Blocked lunge dealt damage");
            h.assertTrue(mob.getX() < h.absoluteVec(new Vec3(3, 1, 3.5)).x,
                    "Lunge crossed a solid wall");
            h.assertBlockPresent(Blocks.STONE, new net.minecraft.core.BlockPos(3, 1, 3));
            h.succeed();
        });
    }

    private static void checkRetaliation(GameTestHelper h, boolean lunge) {
        var mob = spawn(h, true);
        var cow = new RetaliatingCow(h.getLevel());
        cow.setPos(h.absoluteVec(new Vec3(lunge ? 6 : 4, 1, 3.5)));
        cow.setNoAi(true);
        cow.setNoGravity(true);
        h.assertTrue(h.getLevel().addFreshEntity(cow), "Retaliation fixture spawn failed");
        h.runAtTickTime(1, () -> begin(h, mob, cow, lunge
                ? CorruptedSilverfishAttackGoal.Attack.LUNGE : CorruptedSilverfishAttackGoal.Attack.NOVA));
        h.runAtTickTime(lunge ? 5 : 17, () -> {
            if (lunge) cow.setPos(mob.position().add(1.1, 0, 0));
            mob.crystalAttackGoal().tick();
            h.assertTrue(cow.getHealth() < cow.getMaxHealth() && mob.getHealth() < mob.getMaxHealth(),
                    "Real attack/counter-damage path was not executed");
            h.assertTrue(mob.crystalAttackGoal().activeAttack() == null, "Counter-damage did not interrupt");
            h.assertTrue(!cow.hasEffect(MobEffects.MOVEMENT_SLOWDOWN), "Cancelled nova applied a late slow");
            h.succeed();
        });
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 30)
    public static void lungeSurvivesSynchronousCounterDamage(GameTestHelper h) { checkRetaliation(h, true); }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 30)
    public static void novaStopsAfterSynchronousCounterDamage(GameTestHelper h) { checkRetaliation(h, false); }
}
