package net.mysith.silverfish;

import java.util.EnumSet;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.Mth;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.monster.Silverfish;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import net.mysith.registry.ModParticles;

/** Server-owned, interruptible specials. Vanilla melee resumes after recovery. */
final class CorruptedSilverfishAttackGoal extends Goal {
    enum Attack { LUNGE, NOVA }

    static final int LUNGE_WINDUP = 4;
    static final int LUNGE_CONTACT_END = 18;
    static final int LUNGE_DURATION = 28;
    static final int LUNGE_COOLDOWN = 120;
    static final double LUNGE_SPEED = 0.54;
    static final int NOVA_WINDUP = 16;
    static final int NOVA_DURATION = 30;
    static final int NOVA_COOLDOWN = 160;
    static final double NOVA_RADIUS = 3.0;

    private final CorruptedSilverfishEntity mob;
    private LivingEntity lockedTarget;
    private Attack attack;
    private Vec3 direction = Vec3.ZERO;
    private Vec3 origin = Vec3.ZERO;
    private long startedAt;
    private long nextLunge;
    private long nextNova;
    private long nextSpecial;
    private boolean released;
    private boolean contactAttempted;
    private boolean secondWarning;

    CorruptedSilverfishAttackGoal(CorruptedSilverfishEntity mob) {
        this.mob = mob;
        setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP));
    }

    @Override
    public boolean canUse() {
        if (!ready() || !mob.onGround() || mob.isInWaterOrBubble() || mob.isPassenger()
                || mob.level().getGameTime() < nextSpecial) return false;
        LivingEntity target = mob.getTarget();
        return validTarget(target) && mob.hasLineOfSight(target) && chooseAttack(target) != null;
    }

    private Attack chooseAttack(LivingEntity target) {
        double distance = mob.distanceToSqr(target);
        long now = mob.level().getGameTime();
        if (distance <= 2.75 * 2.75 && now >= nextNova) return Attack.NOVA;
        if (distance >= 2.25 * 2.25 && distance <= 4.0 * 4.0 && now >= nextLunge
                && Math.abs(target.getY() - mob.getY()) <= 1.0) return Attack.LUNGE;
        return null;
    }

    @Override
    public void start() {
        // Revalidate: target/state can change between the selector's canUse and start.
        if (!canUse()) return;
        lockedTarget = mob.getTarget();
        attack = chooseAttack(lockedTarget);
        startedAt = mob.level().getGameTime();
        origin = mob.position();
        direction = new Vec3(lockedTarget.getX() - mob.getX(), 0,
                lockedTarget.getZ() - mob.getZ()).normalize();
        released = false;
        contactAttempted = false;
        secondWarning = false;
        nextSpecial = startedAt + 50;
        if (attack == Attack.LUNGE) nextLunge = startedAt + LUNGE_COOLDOWN;
        else nextNova = startedAt + NOVA_COOLDOWN;
        stopNavigation();
        stopHorizontalMotion();
        faceLaunchDirection(false);
        if (attack == Attack.NOVA) {
            mob.emitCrystalEffect(CorruptedSilverfishEntity.CrystalEffect.CHARGE, mob.getBoundingBox().getCenter());
            showRing(12);
        }
    }

    @Override
    public boolean canContinueToUse() {
        return attack != null && ready() && lockedTarget == mob.getTarget()
                && validTarget(lockedTarget) && !mob.isInWaterOrBubble() && !mob.isPassenger()
                && mob.level().getGameTime() - startedAt < duration()
                // Never turn the existing escape teleport into an attacking teleport.
                && mob.position().distanceToSqr(origin) < 64;
    }

    @Override
    public boolean requiresUpdateEveryTick() { return true; }

    @Override
    public void tick() {
        if (!canContinueToUse()) { stop(); return; }
        long elapsed = mob.level().getGameTime() - startedAt;
        stopNavigation();
        faceLaunchDirection(attack == Attack.LUNGE && elapsed >= LUNGE_WINDUP);
        mob.getLookControl().setLookAt(mob.getX() + direction.x * 4, mob.getEyeY(),
                mob.getZ() + direction.z * 4, 30.0F, 30.0F);
        if (attack == Attack.NOVA || elapsed < LUNGE_WINDUP) stopHorizontalMotion();
        if (attack == Attack.NOVA && !secondWarning && elapsed >= 6) {
            secondWarning = true;
            showRing(12);
        }
        if (attack == Attack.NOVA) {
            if (!released && elapsed >= NOVA_WINDUP) {
                released = true;
                releaseNova();
            }
        } else {
            if (!released && elapsed >= LUNGE_WINDUP) {
                released = true;
                // Spider-like ballistic hop, without inherited sideways momentum or homing.
                // Ground friction consumes the first frame; 0.54 reaches the 4-block target
                // with this mob's compact body, while retaining the spider's 0.4 vertical arc.
                mob.setDeltaMovement(direction.scale(LUNGE_SPEED).add(0, 0.4, 0));
                mob.hasImpulse = true;
                mob.emitCrystalEffect(CorruptedSilverfishEntity.CrystalEffect.LUNGE,
                        mob.getBoundingBox().getCenter());
            }
            if (released && elapsed <= LUNGE_CONTACT_END && !contactAttempted
                    && mob.getBoundingBox().inflate(0.65, 0.3, 0.65).intersects(lockedTarget.getBoundingBox())
                    && mob.hasLineOfSight(lockedTarget)) {
                contactAttempted = true;
                // Retaliation (e.g. thorns) can synchronously hurt us and clear lockedTarget.
                LivingEntity victim = lockedTarget;
                if (mob.doHurtTarget(victim) && attack != null && ready()) knockBack(victim, 0.65);
            }
            // Never freeze a jump in mid-air. Vanilla gravity/collision owns the arc.
            if (elapsed > LUNGE_CONTACT_END && mob.onGround()) stopHorizontalMotion();
        }
    }

    private void releaseNova() {
        mob.triggerAnim("action", "attack");
        mob.emitCrystalEffect(CorruptedSilverfishEntity.CrystalEffect.NOVA, mob.getBoundingBox().getCenter());
        showRing(16);
        for (LivingEntity victim : mob.level().getEntitiesOfClass(LivingEntity.class,
                mob.getBoundingBox().inflate(NOVA_RADIUS, 1.5, NOVA_RADIUS))) {
            if ((victim != lockedTarget && !(victim instanceof Player)) || !validTarget(victim)
                    || mob.distanceToSqr(victim) > NOVA_RADIUS * NOVA_RADIUS
                    || !mob.hasLineOfSight(victim)) continue;
            if (victim.hurt(mob.damageSources().mobAttack(mob), 4.0F)) {
                if (attack != Attack.NOVA || !ready()) return;
                victim.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 40, 0), mob);
                knockBack(victim, 0.65);
            }
        }
    }

    private void knockBack(LivingEntity target, double strength) {
        target.knockback(strength, mob.getX() - target.getX(), mob.getZ() - target.getZ());
    }

    private boolean ready() {
        return mob.level() instanceof ServerLevel && mob.isAlive() && !mob.isRemoved() && !mob.isNoAi();
    }

    private boolean validTarget(LivingEntity target) {
        return target != null && target != mob && target.level() == mob.level() && target.isAlive()
                && !target.isRemoved() && !(target instanceof Silverfish) && !target.isSpectator()
                && !(target instanceof Player player && player.isCreative())
                && !mob.isAlliedTo(target) && mob.canAttack(target);
    }

    private int duration() { return attack == Attack.NOVA ? NOVA_DURATION : LUNGE_DURATION; }

    private void stopHorizontalMotion() {
        mob.setDeltaMovement(0, mob.getDeltaMovement().y, 0);
    }

    private void stopNavigation() {
        mob.getNavigation().stop();
        // PathNavigation.stop alone leaves MoveControl's previous waypoint active.
        mob.getMoveControl().setWantedPosition(mob.getX(), mob.getY(), mob.getZ(), 0);
        mob.setSpeed(0);
    }

    private void faceLaunchDirection(boolean exact) {
        float targetYaw = (float) (Math.atan2(-direction.x, direction.z) * Mth.RAD_TO_DEG);
        float yaw = exact ? targetYaw : Mth.approachDegrees(mob.getYRot(), targetYaw, 60);
        mob.setYRot(yaw);
        mob.setYBodyRot(yaw);
        mob.setYHeadRot(yaw);
    }

    private void showRing(int points) {
        if (mob.isInvisible() || !(mob.level() instanceof ServerLevel level)) return;
        for (int index = 0; index < points; index++) {
            double angle = Math.PI * 2 * index / points;
            level.sendParticles(ModParticles.SILVERFISH_RUNE.get(), mob.getX() + Math.cos(angle) * NOVA_RADIUS,
                    mob.getY() + 0.12, mob.getZ() + Math.sin(angle) * NOVA_RADIUS,
                    1, 0, 0, 0, 0);
        }
    }

    @Override
    public void stop() {
        if (attack != null) {
            stopNavigation();
            if (mob.onGround()) stopHorizontalMotion();
        }
        attack = null;
        lockedTarget = null;
        // Deliberately retain cooldowns on interruption, target loss and death.
    }

    Attack activeAttack() { return attack; }

    boolean isLunging() { return attack == Attack.LUNGE; }
}
