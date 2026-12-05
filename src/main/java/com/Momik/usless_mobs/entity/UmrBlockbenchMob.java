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

    /**
     * Texture variant suffix (client side), e.g. {@code "_glow"} or {@code "_camo"}: the renderer then uses
     * {@code textures/entity/<id><suffix>.png}. Empty = the base texture.
     */
    default String umrTextureVariant() {
        return "";
    }

    /**
     * Development QA hook: start an ability by name the way the AI would (e.g. the octopus
     * "camouflage"). Returns false when the mob has no such ability; QA then only plays the clip.
     */
    default boolean umrQaAction(String action) {
        return false;
    }

    /**
     * Where the main-hand item is drawn: a bone of the model plus an offset (model pixels) and a scale.
     * {@code hand}: held in a fist exactly like vanilla's ItemInHandLayer (the offset is then in the
     * item's grip space); otherwise carried (shown like a dropped item, e.g. in front of the allay's chest).
     * Null = the held item is never drawn (a weapon that is part of the model: husk axe, stray bow).
     */
    record HeldItemAnchor(String bone, float x, float y, float z, float scale, boolean hand) {
        public static HeldItemAnchor fist(String bone) {
            // vanilla grip offset (1, 2, -10)/16 is measured from the shoulder; the hand bone sits 12 px lower
            return new HeldItemAnchor(bone, 1.0F, 2.0F, 2.0F, 1.0F, true);
        }

        public static HeldItemAnchor carried(String bone, float x, float y, float z, float scale) {
            return new HeldItemAnchor(bone, x, y, z, scale, false);
        }
    }

    default HeldItemAnchor umrHeldItemAnchor() {
        return null;
    }

    /** True for mobs with see-through parts (e.g. the allay's insect wings): renders in the translucent pass. */
    default boolean umrTranslucent() {
        return false;
    }

    /** ARGB tint the renderer multiplies the model with (client side); alpha below 255 renders translucent. */
    default int umrRenderTint(float partialTick) {
        return 0xFFFFFFFF;
    }

    /**
     * Opacity of the emissive glowmask layer (client side), 0..1; mobs pulse their photophores with it.
     * Default 1 = the glowmask always at full strength.
     */
    default float umrGlowAlpha(float partialTick) {
        return 1.0F;
    }

    /**
     * Looping clip for the movement controller. Default: {@code walk} while moving, else {@code idle}.
     * Mobs with gaits override this (e.g. {@code sneak} while crouching, {@code run} while sprinting).
     */
    default String umrLocomotionClip(boolean moving) {
        return moving ? "walk" : "idle";
    }

    /**
     * Playback speed of the locomotion clip from the limb swing amount, so feet do not slide:
     * 1.0 at {@code reference}, clamped to 0.6..1.6. Idle always plays at 1.0.
     */
    default double umrLocomotionSpeed(String clip, float limbSwingAmount) {
        if ("idle".equals(clip)) {
            return 1.0D;
        }
        double reference = "run".equals(clip) ? 0.9D : "sneak".equals(clip) ? 0.25D : 0.45D;
        return Math.max(0.6D, Math.min(1.6D, limbSwingAmount / reference));
    }

    /**
     * Ground speed in blocks per second that the planted feet of a locomotion clip sweep back at
     * playback rate 1.0 (stance stride / stance time * render scale / 16). When positive, the clip
     * plays at the entity's measured horizontal speed / this value (see {@link UmrGait}), clamped to
     * {@link #umrLocomotionRateLimits}; 0 = the limb-swing rule of {@link #umrLocomotionSpeed}.
     */
    default double umrClipGroundSpeed(String clip) {
        return 0.0D;
    }

    /** {min, max} playback rate of a ground-speed-matched locomotion clip. */
    default double[] umrLocomotionRateLimits(String clip) {
        return new double[] {0.5D, 2.0D};
    }

    /**
     * Animation for a locomotion clip; default: the clip looped. Override for clips with an intro,
     * e.g. {@code thenPlay(intro).thenLoop(clip)}.
     */
    default RawAnimation umrLocomotionAnimation(String clip) {
        return umrClip(clip, true);
    }

    /**
     * True: one-shot actions (attack, hurt, abilities) play on the locomotion controller (named
     * {@link #ACTION}) instead of a second controller, so GeckoLib blends into the action AND back
     * into the loop afterwards. With two controllers the loop takes the bones back in one frame when
     * an action ends (a wing pop on fliers whose loops never pause).
     */
    default boolean umrActionsBlendIntoLoop() {
        return false;
    }

    /**
     * Animation a triggered ability plays; default: the clip {@code <ability>} once. Override for
     * chained abilities, e.g. a charge that plays {@code <x>_intro} and then loops {@code <x>_hold}
     * for as long as the entity's telegraph lasts.
     */
    default RawAnimation umrAbilityAnimation(String ability) {
        return umrClip(ability, false);
    }

    private RawAnimation umrClip(String clip, boolean loop) {
        String name = "animation." + umrAssetId() + "." + clip;
        return loop ? RawAnimation.begin().thenLoop(name) : RawAnimation.begin().thenPlay(name);
    }

    @Override
    default void registerControllers(AnimatableManager.ControllerRegistrar controllers) {
        java.util.Map<String, RawAnimation> loops = new java.util.HashMap<>();
        RawAnimation death = RawAnimation.begin().thenPlayAndHold("animation." + umrAssetId() + ".death");
        boolean merged = umrActionsBlendIntoLoop();
        double[] locomotionRate = {1.0D};
        java.util.List<AnimationController<UmrBlockbenchMob>> self = new java.util.ArrayList<>(1);
        AnimationController<UmrBlockbenchMob> movement = new AnimationController<>(this, merged ? ACTION : "movement", 3, state -> {
            if (state.getAnimatable() instanceof net.minecraft.world.entity.LivingEntity living && living.isDeadOrDying()) {
                return merged ? state.setAndContinue(death) : PlayState.STOP;
            }
            String clip = umrLocomotionClip(umrIsMoving(state.isMoving()));
            double ground = umrClipGroundSpeed(clip);
            double rate;
            if (ground > 0.0D && state.getAnimatable() instanceof net.minecraft.world.entity.Entity entity) {
                double[] limits = umrLocomotionRateLimits(clip);
                rate = UmrGait.rate(entity, state.getPartialTick(), ground, limits[0], limits[1]);
            } else {
                rate = umrLocomotionSpeed(clip, state.getLimbSwingAmount());
            }
            locomotionRate[0] = rate;
            return state.setAndContinue(loops.computeIfAbsent(clip, this::umrLocomotionAnimation));
        });
        self.add(movement);
        // triggered one-shots (merged mode) always play at their authored rate
        movement.setAnimationSpeedHandler(animatable -> self.get(0).isPlayingTriggeredAnimation() ? 1.0D : locomotionRate[0]);
        AnimationController<UmrBlockbenchMob> action = merged ? movement : new AnimationController<>(this, ACTION, 2, state ->
                state.getAnimatable() instanceof net.minecraft.world.entity.LivingEntity living && living.isDeadOrDying()
                        ? state.setAndContinue(death) : PlayState.STOP);
        action.triggerableAnim("attack", umrClip("attack", false))
                .triggerableAnim("hurt", umrClip("hurt", false))
                .triggerableAnim("death", death);
        for (String ability : umrAbilityClips()) {
            action.triggerableAnim(ability, umrAbilityAnimation(ability));
        }
        controllers.add(movement);
        if (!merged) {
            controllers.add(action);
        }
    }
}
