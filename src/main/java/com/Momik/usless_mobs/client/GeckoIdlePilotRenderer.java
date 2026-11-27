package com.Momik.usless_mobs.client;

import com.Momik.usless_mobs.entity.LivingOcelotEntity;
import com.Momik.usless_mobs.registry.ModEntities;
import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.EntityType;
import net.minecraftforge.fml.loading.FMLEnvironment;
import software.bernie.geckolib.animatable.GeoReplacedEntity;
import software.bernie.geckolib.cache.object.BakedGeoModel;
import software.bernie.geckolib.cache.object.GeoBone;
import software.bernie.geckolib.constant.DataTickets;
import software.bernie.geckolib.core.animatable.model.CoreGeoModel;
import software.bernie.geckolib.core.animatable.model.CoreGeoBone;
import software.bernie.geckolib.core.animation.AnimationState;
import software.bernie.geckolib.core.state.BoneSnapshot;
import software.bernie.geckolib.core.animatable.instance.AnimatableInstanceCache;
import software.bernie.geckolib.core.animation.AnimatableManager;
import software.bernie.geckolib.core.animation.AnimationController;
import software.bernie.geckolib.core.animation.RawAnimation;
import software.bernie.geckolib.core.object.PlayState;
import software.bernie.geckolib.model.GeoModel;
import software.bernie.geckolib.renderer.GeoReplacedEntityRenderer;
import software.bernie.geckolib.util.GeckoLibUtil;

/** Development-only integration gate, not an approved gameplay replacement. */
public final class GeckoIdlePilotRenderer extends GeoReplacedEntityRenderer<LivingOcelotEntity, GeckoIdlePilotRenderer.Pilot> {
    // Author body centre is Z=-4.105 pixels; same frame as the tested rigid candidate.
    static final double BODY_CENTER_OFFSET_Z = 4.105D / 16D;
    static final boolean WALK_QA = Boolean.getBoolean("umr.qa.geckoWalk");
    static final String ATTACK_QA = System.getProperty("umr.qa.geckoAttack", "none");
    static boolean entityStateReview() { return enabled() && "entity_state".equals(ATTACK_QA); }
    static boolean attackPreview() { return enabled() && !"none".equals(ATTACK_QA) && !"entity_state".equals(ATTACK_QA); }
    private static String selectedClip() {
        return attackPreview() ? "animation.ocelot." + ATTACK_QA
                : WALK_QA ? "animation.ocelot.walk" : "animation.ocelot.idle";
    }

    static boolean enabled() {
        return !FMLEnvironment.production && Boolean.getBoolean("umr.qa.geckoIdle")
                && Boolean.getBoolean("umr.qa.hidden")
                && "ocelot".equals(System.getProperty("umr.qa.scene"));
    }

    public GeckoIdlePilotRenderer(EntityRendererProvider.Context context) {
        super(context, new Model(), new Pilot());
        if (!enabled()) throw new IllegalStateException("Gecko pilot requires hidden development QA");
        if (!java.util.Set.of("none", "pounce_bite", "rear_scratch", "entity_state").contains(ATTACK_QA))
            throw new IllegalStateException("Unknown QA attack preview");
        this.shadowRadius = .5F;
    }

    @Override
    protected void applyRotations(Pilot pilot, PoseStack stack, float age, float yaw, float partialTick) {
        super.applyRotations(pilot, stack, age, yaw, partialTick);
        stack.translate(0, 0, BODY_CENTER_OFFSET_Z);
    }

    @Override
    public void renderFinal(PoseStack stack, Pilot pilot, BakedGeoModel model,
                            MultiBufferSource buffers, VertexConsumer buffer, float partialTick,
                            int light, int overlay, float red, float green, float blue, float alpha) {
        super.renderFinal(stack, pilot, model, buffers, buffer, partialTick, light, overlay, red, green, blue, alpha);
        JsonObject data = new JsonObject();
        JsonArray bones = new JsonArray();
        for (GeoBone bone : model.topLevelBones()) append(bones, bone);
        data.add("bones", bones);
        data.addProperty("renderer", "GeoReplacedEntityRenderer");
        data.addProperty("clip", selectedClip());
        if (entityStateReview()) {
            var controller = (ObservedController) pilot.getAnimatableInstanceCache()
                    .<Pilot>getManagerForId(getInstanceId(pilot)).getAnimationControllers().get("idle");
            var current = controller.getCurrentAnimation();
            data.addProperty("clip", current == null ? "none" : current.animation().name());
            data.addProperty("controller_tick", controller.observedTick);
            data.addProperty("controller_state", controller.getAnimationState().name());
            data.addProperty("entry_blend_weight", controller.entryBlendWeight);
            data.addProperty("entity_action", getCurrentEntity().getActionState());
            data.addProperty("entity_attack_progress", getCurrentEntity().getAttackProgress(partialTick));
            data.addProperty("entity_width", getCurrentEntity().getBbWidth());
            data.addProperty("entity_height", getCurrentEntity().getBbHeight());
            data.addProperty("playback_scope", "entity_state_not_preview_loop");
        }
        if (attackPreview()) data.addProperty("playback_scope", "attack_preview_loop_not_gameplay");
        BackgroundVisualQa.recordGeckoPose(getCurrentEntity(), data, getCurrentEntity().tickCount + partialTick);
    }

    private static void append(JsonArray result, GeoBone bone) {
        JsonObject data = new JsonObject();
        data.addProperty("name", bone.getName());
        JsonArray angles = new JsonArray();
        angles.add(bone.getRotX()); angles.add(bone.getRotY()); angles.add(bone.getRotZ());
        data.add("rotation", angles);
        JsonArray position = new JsonArray();
        position.add(bone.getPosX()); position.add(bone.getPosY()); position.add(bone.getPosZ());
        data.add("position", position);
        result.add(data);
        for (GeoBone child : bone.getChildBones()) append(result, child);
    }

    static final class Pilot implements GeoReplacedEntity {
        private static final RawAnimation IDLE = RawAnimation.begin().thenLoop("animation.ocelot.idle");
        private static final RawAnimation WALK = RawAnimation.begin().thenLoop("animation.ocelot.walk");
        // Repeat only in the hidden visual gate; authored attack clips stay once.
        private static final RawAnimation ATTACK_PREVIEW = RawAnimation.begin().thenLoop(selectedClip());
        private static final RawAnimation BITE = RawAnimation.begin().thenPlay("animation.ocelot.pounce_bite");
        private static final RawAnimation SCRATCH = RawAnimation.begin().thenPlay("animation.ocelot.rear_scratch");
        private final AnimatableInstanceCache cache = GeckoLibUtil.createInstanceCache(this);
        @Override public EntityType<?> getReplacingEntityType() { return ModEntities.LIVING_OCELOT.get(); }
        @Override public AnimatableInstanceCache getAnimatableInstanceCache() { return cache; }
        @Override public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {
            controllers.add(new ObservedController(this));
        }
    }

    /** Synchronises attack time only; original GeckoLib interpolation is retained. */
    static final class ObservedController extends AnimationController<Pilot> {
        private double observedTick;
        private double syncedTick = -1;
        private String syncedClip = "";
        private final VisualAttackClock visualAttackClock = new VisualAttackClock();
        private byte clockAction = LivingOcelotEntity.ACTION_IDLE;
        private double entryStartAge = -1E9;
        private float entryBlendWeight = 1;
        private java.util.Map<String, BonePose> entryFrom = java.util.Map.of();
        private final java.util.Map<String, BonePose> lastRenderedPose = new java.util.HashMap<>();
        ObservedController(Pilot pilot) {
            super(pilot, "idle", 0, state -> {
                if (entityStateReview() && state.getData(DataTickets.ENTITY) instanceof LivingOcelotEntity entity) {
                    state.setAnimation(switch (entity.getActionState()) {
                        case LivingOcelotEntity.ACTION_POUNCE_BITE -> Pilot.BITE;
                        case LivingOcelotEntity.ACTION_REAR_SCRATCH -> Pilot.SCRATCH;
                        default -> Pilot.IDLE;
                    });
                } else {
                    state.setAnimation(attackPreview() ? Pilot.ATTACK_PREVIEW : WALK_QA ? Pilot.WALK : Pilot.IDLE);
                }
                return PlayState.CONTINUE;
            });
        }
        @Override public void process(CoreGeoModel<Pilot> model, AnimationState<Pilot> state,
                java.util.Map<String, CoreGeoBone> bones, java.util.Map<String, BoneSnapshot> snapshots,
                double seekTime, boolean crashWhenCantFindBone) {
            syncedTick = -1;
            syncedClip = "";
            if (entityStateReview() && state.getData(DataTickets.ENTITY) instanceof LivingOcelotEntity entity
                    && entity.getActionState() != LivingOcelotEntity.ACTION_IDLE) {
                if (clockAction != entity.getActionState()) {
                    visualAttackClock.reset();
                    entryStartAge = entity.tickCount+state.getPartialTick();
                    entryFrom = new java.util.HashMap<>(lastRenderedPose);
                }
                clockAction = entity.getActionState();
                syncedTick = entity.getAttackProgress(state.getPartialTick()) * entity.getAttackDurationTicks();
                syncedTick = visualAttackClock.sample(syncedTick,entity.tickCount+state.getPartialTick(),
                        entity.getAttackDurationTicks());
                syncedClip = entity.getActionState() == LivingOcelotEntity.ACTION_REAR_SCRATCH
                        ? "animation.ocelot.rear_scratch" : "animation.ocelot.pounce_bite";
            } else {
                visualAttackClock.reset();
                clockAction = LivingOcelotEntity.ACTION_IDLE;
            }
            super.process(model, state, bones, snapshots, seekTime, crashWhenCantFindBone);
        }
        @Override protected double adjustTick(double tick) {
            observedTick = super.adjustTick(tick);
            // Keep zero-time queue loading/transitions and the idle clock intact.
            // Never seek the old clip using a newly received action's duration.
            if (syncedTick >= 0 && getAnimationState() == State.RUNNING && currentAnimation != null
                    && currentAnimation.animation().name().equals(syncedClip)) {
                observedTick = syncedTick;
            }
            return observedTick;
        }
    }

    private record BonePose(float x,float y,float z,float px,float py,float pz) {
        static BonePose read(GeoBone bone) {
            return new BonePose(bone.getRotX(),bone.getRotY(),bone.getRotZ(),
                    bone.getPosX(),bone.getPosY(),bone.getPosZ());
        }
        void blendTo(GeoBone bone,float weight) {
            bone.setRotX(x+(bone.getRotX()-x)*weight);
            bone.setRotY(y+(bone.getRotY()-y)*weight);
            bone.setRotZ(z+(bone.getRotZ()-z)*weight);
            bone.setPosX(px+(bone.getPosX()-px)*weight);
            bone.setPosY(py+(bone.getPosY()-py)*weight);
            bone.setPosZ(pz+(bone.getPosZ()-pz)*weight);
        }
    }

    static final class Model extends GeoModel<Pilot> {
        private static final ResourceLocation GEOMETRY = ResourceLocation.fromNamespaceAndPath("usless_mobs", "geo/qa/ocelot.geo.json");
        private static final ResourceLocation TEXTURE = ResourceLocation.fromNamespaceAndPath("usless_mobs", "textures/qa/ocelot.png");
        private static final ResourceLocation ANIMATION = ResourceLocation.fromNamespaceAndPath("usless_mobs", "animations/qa/ocelot.animation.json");
        @Override public ResourceLocation getModelResource(Pilot pilot) { return GEOMETRY; }
        @Override public ResourceLocation getTextureResource(Pilot pilot) { return TEXTURE; }
        @Override public ResourceLocation getAnimationResource(Pilot pilot) { return ANIMATION; }
        @Override public void setCustomAnimations(Pilot pilot,long instanceId,AnimationState<Pilot> state) {
            super.setCustomAnimations(pilot,instanceId,state);
            if (!entityStateReview() || !(state.getData(DataTickets.ENTITY) instanceof LivingOcelotEntity entity)) return;
            var controller=(ObservedController)pilot.getAnimatableInstanceCache()
                    .<Pilot>getManagerForId(instanceId).getAnimationControllers().get("idle");
            double elapsed=entity.tickCount+state.getPartialTick()-controller.entryStartAge;
            float t=controller.clockAction==LivingOcelotEntity.ACTION_IDLE ? 1
                    : (float)Math.max(0,Math.min(1,elapsed/2));
            controller.entryBlendWeight=t*t*(3-2*t);
            GeoBone root=getBone("root").orElseThrow();
            blendAndRemember(root,controller);
            if (controller.entryBlendWeight>0 && controller.entryBlendWeight<1) {
                preserveHindSupport(root);
                controller.lastRenderedPose.put("root",BonePose.read(root));
            }
        }
        private void preserveHindSupport(GeoBone root) {
            // Native candidate's fixed rest pivots, enforced by the rig test.
            // Move the whole rig only; never stretch or split a paw/leg.
            double pitch=getBone("pelvis").orElseThrow().getRotX();
            double dy=0,dz=0;
            for (String side:new String[]{"left","right"}) {
                double a=getBone("hind_thigh_"+side).orElseThrow().getRotX();
                double b=getBone("hind_shin_"+side).orElseThrow().getRotX();
                double y=10-4.3*Math.cos(a)+.6*Math.sin(a)-3.05*Math.cos(a+b)+.8*Math.sin(a+b)-14.4;
                double z=5.6-4.3*Math.sin(a)-.6*Math.cos(a)-3.05*Math.sin(a+b)-.8*Math.cos(a+b)-5.7;
                dy+=14.4+y*Math.cos(pitch)-z*Math.sin(pitch)+root.getPosY()-2.65;
                dz+=5.7+y*Math.sin(pitch)+z*Math.cos(pitch)+root.getPosZ()-4.2;
            }
            root.setPosY(root.getPosY()-(float)(dy/2));
            root.setPosZ(root.getPosZ()-(float)(dz/2));
        }
        private void blendAndRemember(GeoBone bone,ObservedController controller) {
            BonePose before=controller.entryFrom.get(bone.getName());
            if (before!=null && controller.entryBlendWeight<1)
                before.blendTo(bone,controller.entryBlendWeight);
            controller.lastRenderedPose.put(bone.getName(),BonePose.read(bone));
            for (GeoBone child:bone.getChildBones()) blendAndRemember(child,controller);
        }
    }
}
