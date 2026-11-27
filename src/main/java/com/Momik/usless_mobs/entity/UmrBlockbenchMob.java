package com.Momik.usless_mobs.entity;

import software.bernie.geckolib.animatable.GeoEntity;
import software.bernie.geckolib.core.animation.AnimatableManager;
import software.bernie.geckolib.core.animation.AnimationController;
import software.bernie.geckolib.core.animation.RawAnimation;
import software.bernie.geckolib.core.object.PlayState;

/**
 * A mob rebuilt as a Blockbench cuboid model (see docs/UMR_BLOCKBENCH_NEUAUFBAU_PLAN.md).
 * Clips live in {@code animations/<id>.animation.json} as {@code animation.<id>.<clip>}:
 * {@code idle} and {@code walk} loop on the movement controller; {@code attack}, {@code hurt},
 * {@code death} and every {@link #umrAbilityClips()} entry are triggerable on "action".
 * Hurt, death and melee attacks are triggered by {@link UmrMobAnimationEvents}.
 */
public interface UmrBlockbenchMob extends GeoEntity {
    String ACTION = "action";

    /** Asset id, e.g. {@code living_squid}. */
    String umrAssetId();

    /** Extra triggerable clips for this mob's abilities, e.g. {@code ink}. */
    default String[] umrAbilityClips() {
        return new String[0];
    }

    /** False when the entity triggers {@code attack} itself (e.g. at swing start, before the hit lands). */
    default boolean umrAutoAttackAnimation() {
        return true;
    }

    /** Whether the movement controller should play {@code walk}; default: GeckoLib's moving test. */
    default boolean umrIsMoving(boolean geckoMoving) {
        return geckoMoving;
    }

    private RawAnimation umrClip(String clip, boolean loop) {
        String name = "animation." + umrAssetId() + "." + clip;
        return loop ? RawAnimation.begin().thenLoop(name) : RawAnimation.begin().thenPlay(name);
    }

    @Override
    default void registerControllers(AnimatableManager.ControllerRegistrar controllers) {
        RawAnimation idle = umrClip("idle", true);
        RawAnimation walk = umrClip("walk", true);
        RawAnimation death = RawAnimation.begin().thenPlayAndHold("animation." + umrAssetId() + ".death");
        controllers.add(new AnimationController<>(this, "movement", 3, state -> {
            if (state.getAnimatable() instanceof net.minecraft.world.entity.LivingEntity living && living.isDeadOrDying()) {
                return PlayState.STOP;
            }
            return state.setAndContinue(umrIsMoving(state.isMoving()) ? walk : idle);
        }));
        AnimationController<UmrBlockbenchMob> action = new AnimationController<>(this, ACTION, 2, state ->
                state.getAnimatable() instanceof net.minecraft.world.entity.LivingEntity living && living.isDeadOrDying()
                        ? state.setAndContinue(death) : PlayState.STOP);
        action.triggerableAnim("attack", umrClip("attack", false))
                .triggerableAnim("hurt", umrClip("hurt", false))
                .triggerableAnim("death", death);
        for (String ability : umrAbilityClips()) {
            action.triggerableAnim(ability, umrClip(ability, false));
        }
        controllers.add(action);
    }
}
