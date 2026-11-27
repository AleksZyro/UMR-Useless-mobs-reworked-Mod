package net.mysith.silverfish;

import com.Momik.usless_mobs.registry.ModEntities;
import java.util.ArrayList;
import java.util.EnumMap;
import java.util.List;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.sounds.SoundEvent;
import net.mysith.registry.ModSounds;
import net.mysith.registry.ModParticles;
import net.minecraft.world.Difficulty;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.animal.Cow;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;
import net.mysith.silverfish.CorruptedSilverfishEntity.CrystalEffect;

/** Real Forge server/damage/packet paths; this does not assert client audio or pixels. */
@GameTestHolder("usless_mobs")
@PrefixGameTestTemplate(false)
public final class SilverfishEffectsGameTests {
    private static final class ObservedSilverfish extends CorruptedSilverfishEntity {
        final EnumMap<CrystalEffect, Integer> effects = new EnumMap<>(CrystalEffect.class);
        final List<SoundEvent> sounds = new ArrayList<>();
        Vec3 lastEffectPosition;

        ObservedSilverfish(Level level) { super(ModEntities.CORRUPTED_SILVERFISH.get(), level); }

        @Override
        protected boolean emitCrystalEffect(CrystalEffect effect, Vec3 position) {
            boolean sent = super.emitCrystalEffect(effect, position);
            if (sent) {
                effects.merge(effect, 1, Integer::sum);
                lastEffectPosition = position;
            }
            return sent;
        }

        @Override
        public void playSound(SoundEvent sound, float volume, float pitch) {
            if (sounds != null && !isSilent()) sounds.add(sound);
            super.playSound(sound, volume, pitch);
        }

        int count(CrystalEffect effect) { return effects.getOrDefault(effect, 0); }
        void step() { playStepSound(blockPosition().below(), Blocks.STONE.defaultBlockState()); }
    }

    private static ObservedSilverfish spawn(GameTestHelper helper, double x) {
        helper.getLevel().getServer().setDifficulty(Difficulty.NORMAL, true);
        for (int bx = 0; bx < 8; bx++) for (int bz = 0; bz < 8; bz++) {
            helper.setBlock(bx, 0, bz, Blocks.STONE);
        }
        var mob = new ObservedSilverfish(helper.getLevel());
        mob.setPos(helper.absoluteVec(new Vec3(x, 1, 3.5)));
        mob.setNoAi(true);
        mob.setNoGravity(true);
        helper.assertTrue(helper.getLevel().addFreshEntity(mob), "Fixture spawn failed");
        return mob;
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 30)
    public static void hurtOnceAndCooldownRecovers(GameTestHelper helper) {
        var mob = spawn(helper, 3.5);
        helper.runAtTickTime(1, () -> {
            helper.assertTrue(mob.hurt(mob.damageSources().generic(), 1), "First hit rejected");
            helper.assertTrue(mob.sounds.stream().filter(s -> s == ModSounds.CORRUPTED_SILVERFISH_HURT.get()).count() == 1,
                    "One real hit must play exactly one custom hurt sound");
            helper.assertTrue(!mob.hurt(mob.damageSources().generic(), 1), "Invulnerability hit accepted");
            mob.invulnerableTime = 0;
            helper.assertTrue(mob.hurt(mob.damageSources().generic(), 1), "Second real damage rejected");
            helper.assertTrue(mob.count(CrystalEffect.HURT) == 1, "Duplicate hurt burst");
        });
        helper.runAtTickTime(6, () -> {
            mob.invulnerableTime = 0;
            helper.assertTrue(mob.hurt(mob.damageSources().generic(), 1), "Later damage rejected");
            helper.assertTrue(mob.count(CrystalEffect.HURT) == 2, "Hurt cooldown did not recover");
            helper.assertTrue(mob.sounds.contains(ModSounds.CORRUPTED_SILVERFISH_HURT.get()), "Custom crystal hit sound absent");
            helper.succeed();
        });
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 30)
    public static void attackOnlyOnSuccessfulDamage(GameTestHelper helper) {
        var mob = spawn(helper, 3.5);
        Cow target = helper.spawn(EntityType.COW, new Vec3(4.5, 1, 3.5));
        target.setNoAi(true);
        target.setNoGravity(true);
        target.getAttribute(Attributes.MAX_HEALTH).setBaseValue(100);
        target.getAttribute(Attributes.KNOCKBACK_RESISTANCE).setBaseValue(1);
        target.setHealth(100);
        helper.runAtTickTime(1, () -> {
            target.setInvulnerable(true);
            helper.assertTrue(!mob.doHurtTarget(target), "Invulnerable target was damaged");
            helper.assertTrue(mob.count(CrystalEffect.ATTACK) == 0, "Miss emitted contact burst");
            target.setInvulnerable(false);
            helper.assertTrue(mob.doHurtTarget(target), "Contact failed");
            helper.assertTrue(mob.lastEffectPosition.distanceTo(target.getBoundingBox().getCenter()) < 0.001,
                    "Contact particles are not on the target");
            target.invulnerableTime = 0;
            mob.doHurtTarget(target);
            helper.assertTrue(mob.count(CrystalEffect.ATTACK) == 1, "Attack burst was not bounded");
        });
        helper.runAtTickTime(6, () -> {
            target.invulnerableTime = 0;
            mob.doHurtTarget(target);
            helper.assertTrue(mob.count(CrystalEffect.ATTACK) == 2, "Attack cooldown did not recover");
            helper.succeed();
        });
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 30)
    public static void deathIsSingleAndRemovalStopsEffects(GameTestHelper helper) {
        var mob = spawn(helper, 3.5);
        helper.runAtTickTime(1, () -> {
            mob.hurt(mob.damageSources().generic(), 100);
            mob.die(mob.damageSources().generic());
            mob.step();
            helper.assertTrue(mob.count(CrystalEffect.DEATH) == 1, "Death burst repeated or missing");
            helper.assertTrue(mob.count(CrystalEffect.HURT) == 0, "Lethal hit also emitted hurt burst");
            helper.assertTrue(mob.count(CrystalEffect.STEP) == 0, "Corpse emitted footsteps");
            helper.assertTrue(mob.sounds.contains(ModSounds.CORRUPTED_SILVERFISH_DEATH.get()), "Custom death crack absent");
            helper.assertTrue(mob.sounds.stream().filter(s -> s == ModSounds.CORRUPTED_SILVERFISH_DEATH.get()).count() == 1,
                    "Death sound played more than once");
            mob.discard();
            helper.assertTrue(!mob.emitCrystalEffect(CrystalEffect.HURT, mob.position()), "Removed mob emitted effects");
            helper.succeed();
        });
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 30)
    public static void stepsAreBoundedAndRespectSilence(GameTestHelper helper) {
        var mob = spawn(helper, 3.5);
        helper.runAtTickTime(1, () -> {
            helper.assertTrue(mob.count(CrystalEffect.STEP) == 0, "Idle mob emitted footsteps");
            for (int i = 0; i < 20; i++) mob.step();
            helper.assertTrue(mob.count(CrystalEffect.STEP) == 1, "Footstep rate limit failed");
            helper.assertTrue(mob.sounds.contains(ModSounds.CORRUPTED_SILVERFISH_STEP.get()), "Custom scuttle sound absent");
            helper.assertTrue(mob.sounds.size() == 1, "Footstep layers played twice");
        });
        helper.runAtTickTime(6, () -> {
            mob.setSilent(true);
            mob.sounds.clear();
            mob.step();
            helper.assertTrue(mob.count(CrystalEffect.STEP) == 2, "Step cooldown did not recover");
            helper.assertTrue(mob.sounds.isEmpty(), "Silent mob made a sound");
            helper.succeed();
        });
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 30)
    public static void multipleMobsHaveIndependentBudgets(GameTestHelper helper) {
        var first = spawn(helper, 2.0);
        var second = spawn(helper, 5.5);
        helper.runAtTickTime(1, () -> {
            first.hurt(first.damageSources().generic(), 1);
            second.hurt(second.damageSources().generic(), 1);
            helper.assertTrue(first.count(CrystalEffect.HURT) == 1 && second.count(CrystalEffect.HURT) == 1,
                    "Effects share a global cooldown");
            helper.succeed();
        });
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 30)
    public static void customEffectsResolveWithoutClientClasses(GameTestHelper helper) {
        var mob = spawn(helper, 3.5);
        helper.assertTrue(ModParticles.SILVERFISH_SHARD.get() != null && ModParticles.SILVERFISH_SPARK.get() != null
                && ModParticles.SILVERFISH_RUNE.get() != null && ModParticles.SILVERFISH_PULSE.get() != null,
                "Custom particle registry missing on dedicated server");
        for (CrystalEffect effect : CrystalEffect.values()) {
            helper.assertTrue(effect.sound.get().getLocation().getNamespace().equals("usless_mobs"),
                    "Effect still points at a vanilla sound");
        }
        helper.runAtTickTime(1, () -> {
            mob.emitCrystalEffect(CrystalEffect.CHARGE, mob.position());
            mob.emitCrystalEffect(CrystalEffect.LUNGE, mob.position());
            mob.emitCrystalEffect(CrystalEffect.NOVA, mob.position());
            helper.assertTrue(mob.sounds.size() == 3, "Special effect sound duplicated or absent");
            helper.assertTrue(mob.sounds.stream().allMatch(sound -> sound.getLocation().getNamespace().equals("usless_mobs")),
                    "Vanilla sound leaked into specials");
            helper.succeed();
        });
    }
}
