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

    private RawAnimation umrClip(String clip, boolean loop) {
        String name = "animation." + umrAssetId() + "." + clip;
        return loop ? RawAnimation.begin().thenLoop(name) : RawAnimation.begin().thenPlay(name);
    }

    @Override
    default void registerControllers(AnimatableManager.ControllerRegistrar controllers) {
        java.util.Map<String, RawAnimation> loops = new java.util.HashMap<>();
        RawAnimation death = RawAnimation.begin().thenPlayAndHold("animation." + umrAssetId() + ".death");
        controllers.add(new AnimationController<>(this, "movement", 3, state -> {
            if (state.getAnimatable() instanceof net.minecraft.world.entity.LivingEntity living && living.isDeadOrDying()) {
                return PlayState.STOP;
            }
            String clip = umrLocomotionClip(umrIsMoving(state.isMoving()));
            state.getController().setAnimationSpeed(umrLocomotionSpeed(clip, state.getLimbSwingAmount()));
            return state.setAndContinue(loops.computeIfAbsent(clip, name -> umrClip(name, true)));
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
