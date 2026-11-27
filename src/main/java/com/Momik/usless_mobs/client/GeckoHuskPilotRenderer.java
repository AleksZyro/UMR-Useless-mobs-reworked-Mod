package com.Momik.usless_mobs.client;

import com.Momik.usless_mobs.entity.RootedHuskEntity;
import com.Momik.usless_mobs.registry.ModEntities;
import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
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
import software.bernie.geckolib.renderer.layer.BlockAndItemGeoLayer;
import software.bernie.geckolib.util.GeckoLibUtil;

/** Hidden development gate for the second native pilot; no production switch. */
public final class GeckoHuskPilotRenderer extends GeoReplacedEntityRenderer<RootedHuskEntity, GeckoHuskPilotRenderer.Pilot> {
    private int axeDraws;
    static final double WALK_BLOCKS_PER_TICK = 5.2D / .625D / 20D / 16D * 1.32D;
    static boolean walkPreview() {
        return enabled() && Boolean.getBoolean("umr.qa.geckoWalk");
    }
    static boolean attackPreview() {
        return enabled() && "axe_strike".equals(System.getProperty("umr.qa.geckoAttack"));
    }
    static boolean entityStateReview() {
        return enabled() && ("axe_entity".equals(System.getProperty("umr.qa.geckoAttack")) || recoveryReview() || combinedReview());
    }
    static boolean combinedReview() {
        return enabled() && "axe_combined".equals(System.getProperty("umr.qa.geckoAttack"));
    }
    static boolean recoveryReview() {
        return enabled() && "axe_recovery".equals(System.getProperty("umr.qa.geckoAttack"));
    }
    static boolean enabled() {
        return !FMLEnvironment.production && Boolean.getBoolean("umr.qa.geckoIdle")
                && Boolean.getBoolean("umr.qa.hidden")
                && "rooted_husk".equals(System.getProperty("umr.qa.scene"));
    }

    public GeckoHuskPilotRenderer(EntityRendererProvider.Context context) {
        super(context,new Model(),new Pilot());
        if (!enabled()) throw new IllegalStateException("Husk pilot requires hidden development QA");
        this.shadowRadius=.5F;
        addRenderLayer(new BlockAndItemGeoLayer<Pilot>(this) {
            @Override protected ItemStack getStackForBone(GeoBone bone,Pilot pilot) {
                return "axe_anchor".equals(bone.getName()) ? getCurrentEntity().getMainHandItem() : null;
            }
            @Override protected void renderStackForBone(PoseStack stack,GeoBone bone,ItemStack item,
                    Pilot pilot,MultiBufferSource buffers,float partialTick,int light,int overlay) {
                if (item.isEmpty()) return;
                // The official layer has already placed us on the hand's child
                // anchor. Apply item orientation only, never a shoulder offset.
                stack.mulPose(Axis.XP.rotationDegrees(-90));
                stack.mulPose(Axis.YP.rotationDegrees(180));
                stack.translate(1D/16D,0,0);
                Minecraft.getInstance().getItemRenderer().renderStatic(getCurrentEntity(),item,
                        ItemDisplayContext.THIRD_PERSON_RIGHT_HAND,false,stack,buffers,
                        getCurrentEntity().level(),light,overlay,getCurrentEntity().getId());
                axeDraws++;
            }
        });
    }

    @Override protected void applyRotations(Pilot pilot,PoseStack stack,float age,float yaw,float partialTick) {
        super.applyRotations(pilot,stack,age,yaw,partialTick);
        axeDraws=0;
        // Preserve the author's proportions: 24px -> 1.98 blocks high,
        // 13px -> 1.0725 blocks wide. Do not stretch Y to fill the hitbox.
        // Both the geometry and the held item inherit this one frame.
        stack.scale(1.32F,1.32F,1.32F);
        stack.translate(.5D/16D,0,-.5D/16D);
    }

    @Override public void renderFinal(PoseStack stack,Pilot pilot,BakedGeoModel model,
            MultiBufferSource buffers,VertexConsumer buffer,float partialTick,int light,int overlay,
            float red,float green,float blue,float alpha) {
        super.renderFinal(stack,pilot,model,buffers,buffer,partialTick,light,overlay,red,green,blue,alpha);
        JsonObject data=new JsonObject(); JsonArray bones=new JsonArray();
        for (GeoBone bone:model.topLevelBones()) append(bones,bone);
        data.add("bones",bones);
        data.addProperty("renderer","GeoReplacedEntityRenderer");
        data.addProperty("clip",attackPreview() ? "animation.rooted_husk.axe_strike" : "animation.rooted_husk.idle");
        if (attackPreview()) data.addProperty("playback_scope","attack_preview_loop_not_gameplay");
        if (entityStateReview() || walkPreview()) {
            var controller = (ObservedController) pilot.getAnimatableInstanceCache()
                    .<Pilot>getManagerForId(getInstanceId(pilot)).getAnimationControllers().get("idle");
            var current = controller.getCurrentAnimation();
            data.addProperty("clip", current == null ? "none" : current.animation().name());
            data.addProperty("controller_tick", controller.observedTick);
            data.addProperty("controller_state", controller.getAnimationState().name());
            data.addProperty("entity_attack_active", getCurrentEntity().isAxeAttacking());
            data.addProperty("entity_attack_progress", getCurrentEntity().getAxeAttackProgress(partialTick));
            data.addProperty("entity_attack_duration", getCurrentEntity().getAxeAttackDurationTicks());
            data.addProperty("entity_body_yaw", getCurrentEntity().yBodyRot);
            data.addProperty("playback_scope", walkPreview() ? "walk_loop_controlled_motion" : "entity_state_not_preview_loop");
            if (combinedReview()) data.addProperty("playback_scope","native_locomotion_and_attack");
            if (walkPreview()) {
                var entity = getCurrentEntity();
                data.addProperty("locomotion_moving", controller.walking);
                data.addProperty("pose_blend_weight",controller.poseBlendWeight);
                data.addProperty("render_entity_x", net.minecraft.util.Mth.lerp(partialTick, entity.xOld, entity.getX()));
                data.addProperty("render_entity_y", net.minecraft.util.Mth.lerp(partialTick, entity.yOld, entity.getY()));
                data.addProperty("render_entity_z", net.minecraft.util.Mth.lerp(partialTick, entity.zOld, entity.getZ()));
            }
        }
        data.addProperty("axe_draws",axeDraws);
        data.addProperty("axe_anchor","axe_anchor");
        data.addProperty("hitboxes_visible",Minecraft.getInstance().getEntityRenderDispatcher().shouldRenderHitBoxes());
        BackgroundVisualQa.recordGeckoPose(getCurrentEntity(),data,getCurrentEntity().tickCount+partialTick);
    }

    private static void append(JsonArray result,GeoBone bone) {
        JsonObject data=new JsonObject(); data.addProperty("name",bone.getName());
        JsonArray rotation=new JsonArray();
        rotation.add(bone.getRotX());rotation.add(bone.getRotY());rotation.add(bone.getRotZ());
        data.add("rotation",rotation);
        JsonArray position=new JsonArray();
        position.add(bone.getPosX());position.add(bone.getPosY());position.add(bone.getPosZ());
        data.add("position",position);result.add(data);
        for (GeoBone child:bone.getChildBones()) append(result,child);
    }

    static final class Pilot implements GeoReplacedEntity {
        private static final RawAnimation IDLE=RawAnimation.begin().thenLoop("animation.rooted_husk.idle");
        private static final RawAnimation ATTACK=RawAnimation.begin().thenLoop("animation.rooted_husk.axe_strike");
        private static final RawAnimation STRIKE=RawAnimation.begin().thenPlay("animation.rooted_husk.axe_strike");
        private static final RawAnimation WALK=RawAnimation.begin().thenLoop("animation.rooted_husk.walk");
        private final AnimatableInstanceCache cache=GeckoLibUtil.createInstanceCache(this);
        @Override public EntityType<?> getReplacingEntityType(){return ModEntities.ROOTED_HUSK.get();}
        @Override public AnimatableInstanceCache getAnimatableInstanceCache(){return cache;}
        @Override public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {
            controllers.add(new ObservedController(this));
        }
    }

    /** Real synced attack clock; retain GeckoLib's own interpolation and idle time. */
    static final class ObservedController extends AnimationController<Pilot> {
        private double observedTick;
        private double syncedTick = -1;
        private final VisualAttackClock visualAttackClock = new VisualAttackClock();
        private String syncedClip = "";
        private double walkTick;
        private double previousWalkX = Double.NaN, previousWalkZ;
        private double lastWalkMovementTime = -1E9;
        private boolean walking;
        private boolean attacking;
        private int poseMode;
        private float poseBlendWeight = 1;
        private double walkBlendStartAge = -1E9;
        private int walkBlendDuration;
        private java.util.Map<String, BonePose> blendFrom = java.util.Map.of();
        private final java.util.Map<String, BonePose> lastRenderedPose = new java.util.HashMap<>();
        ObservedController(Pilot pilot) {
            super(pilot, "idle", 0, state -> {
                if (combinedReview()) {
                    var controller = (ObservedController)state.getController();
                    controller.transitionLength(0);
                    state.setAnimation(controller.attacking ? Pilot.STRIKE : controller.walking ? Pilot.WALK : Pilot.IDLE);
                } else if (entityStateReview() && state.getData(DataTickets.ENTITY) instanceof RootedHuskEntity entity) {
                    // Return from a cancelled/finished strike over 250ms rather
                    // than snapping torso/upper arms while other bones reset.
                    // Never delay the attack's server-synchronised contact clock.
                    state.getController().transitionLength(entity.isAxeAttacking() ? 0 : 5);
                    state.setAnimation(entity.isAxeAttacking() ? Pilot.STRIKE : Pilot.IDLE);
                } else if (walkPreview()) {
                    boolean walking = ((ObservedController)state.getController()).walking;
                    // Blend against the moving sampled gait in the model hook,
                    // not GeckoLib's fixed first key (which would jump at exit).
                    state.getController().transitionLength(0);
                    state.setAnimation(walking ? Pilot.WALK : Pilot.IDLE);
                } else {
                    state.setAnimation(attackPreview() ? Pilot.ATTACK : walkPreview() ? Pilot.WALK : Pilot.IDLE);
                }
                return PlayState.CONTINUE;
            });
        }
        @Override public void process(CoreGeoModel<Pilot> model, AnimationState<Pilot> state,
                java.util.Map<String, CoreGeoBone> bones, java.util.Map<String, BoneSnapshot> snapshots,
                double seekTime, boolean crashWhenCantFindBone) {
            syncedTick = -1;
            syncedClip = "";
            attacking = false;
            if (entityStateReview() && state.getData(DataTickets.ENTITY) instanceof RootedHuskEntity entity
                    && entity.isAxeAttacking()) {
                attacking = true;
                syncedTick = entity.getAxeAttackProgress(state.getPartialTick()) * entity.getAxeAttackDurationTicks();
                if (combinedReview()) syncedTick = visualAttackClock.sample(syncedTick,
                        entity.tickCount+state.getPartialTick(),entity.getAxeAttackDurationTicks());
                syncedClip = "animation.rooted_husk.axe_strike";
            }
            if (!attacking) visualAttackClock.reset();
            if (walkPreview() && state.getData(DataTickets.ENTITY) instanceof RootedHuskEntity entity) {
                // Use the same interpolated entity frame as the renderer. A free
                // running loop drops overshoot when wrapping, causing foot slide.
                double x = net.minecraft.util.Mth.lerp(state.getPartialTick(), entity.xOld, entity.getX());
                double z = net.minecraft.util.Mth.lerp(state.getPartialTick(), entity.zOld, entity.getZ());
                double age = entity.tickCount + state.getPartialTick();
                double advance = 0;
                if (Double.isFinite(previousWalkX)) {
                    double dx = x-previousWalkX, dz = z-previousWalkZ;
                    var forward = net.minecraft.world.phys.Vec3.directionFromRotation(0, entity.yBodyRot);
                    // Rebase a teleport; do not turn it into hundreds of steps.
                    if (Math.hypot(dx,dz) < 1D) {
                        advance = Math.max(0,dx*forward.x+dz*forward.z);
                        if (advance > 1E-6) lastWalkMovementTime = age;
                    }
                }
                previousWalkX = x; previousWalkZ = z;
                boolean moving = age-lastWalkMovementTime < 1.5D;
                int nextMode = attacking ? 2 : moving ? 1 : 0;
                if (nextMode != poseMode) {
                    if (nextMode == 1) walkTick = 0;
                    walkBlendStartAge = age;
                    walkBlendDuration = moving ? 3 : 5;
                    if (attacking) walkBlendDuration = 2;
                    blendFrom = new java.util.HashMap<>(lastRenderedPose);
                    poseMode = nextMode;
                }
                walking = moving;
                if (walking && !attacking) {
                    walkTick += advance/WALK_BLOCKS_PER_TICK;
                    syncedTick = walkTick % 20D;
                    syncedClip = "animation.rooted_husk.walk";
                }
            }
            super.process(model, state, bones, snapshots, seekTime, crashWhenCantFindBone);
        }
        @Override protected double adjustTick(double tick) {
            observedTick = super.adjustTick(tick);
            if (syncedTick >= 0 && getAnimationState() == State.RUNNING && currentAnimation != null
                    && currentAnimation.animation().name().equals(syncedClip)) {
                observedTick = syncedTick;
            }
            return observedTick;
        }
    }

    private record BonePose(float x, float y, float z, float px, float py, float pz) {
        static BonePose read(GeoBone bone) {
            return new BonePose(bone.getRotX(),bone.getRotY(),bone.getRotZ(),bone.getPosX(),bone.getPosY(),bone.getPosZ());
        }
        void apply(GeoBone bone) {
            bone.setRotX(x); bone.setRotY(y); bone.setRotZ(z);
            bone.setPosX(px); bone.setPosY(py); bone.setPosZ(pz);
        }
        BonePose toward(BonePose end, float t) {
            return new BonePose(x+(end.x-x)*t,y+(end.y-y)*t,z+(end.z-z)*t,
                    px+(end.px-px)*t,py+(end.py-py)*t,pz+(end.pz-pz)*t);
        }
    }

    static final class Model extends GeoModel<Pilot> {
        private static final java.util.Set<String> IDLE_TRACKS = java.util.Set.of(
                "chest","neck","head","upper_arm_left","upper_arm_right");
        private static final java.util.Set<String> ATTACK_TRACKS = java.util.Set.of(
                "chest","neck","head","upper_arm_left","upper_arm_right",
                "lower_arm_left","lower_arm_right","hand_right");
        private static final ResourceLocation GEOMETRY=ResourceLocation.fromNamespaceAndPath("usless_mobs","geo/qa/rooted_husk.geo.json");
        private static final ResourceLocation TEXTURE=ResourceLocation.fromNamespaceAndPath("usless_mobs","textures/qa/rooted_husk.png");
        private static final ResourceLocation ANIMATION=ResourceLocation.fromNamespaceAndPath("usless_mobs","animations/qa/rooted_husk.animation.json");
        @Override public ResourceLocation getModelResource(Pilot pilot){return GEOMETRY;}
        @Override public ResourceLocation getTextureResource(Pilot pilot){return TEXTURE;}
        @Override public ResourceLocation getAnimationResource(Pilot pilot){return ANIMATION;}
        @Override public void setCustomAnimations(Pilot pilot, long instanceId, AnimationState<Pilot> state) {
            super.setCustomAnimations(pilot, instanceId, state);
            if (!walkPreview() || !(state.getData(DataTickets.ENTITY) instanceof RootedHuskEntity entity)) return;
            var controller = (ObservedController)pilot.getAnimatableInstanceCache()
                    .<Pilot>getManagerForId(instanceId).getAnimationControllers().get("idle");
            double age = entity.tickCount + state.getPartialTick();
            float t = controller.walkBlendDuration == 0 ? 1 : (float)Math.max(0,Math.min(1,
                    (age-controller.walkBlendStartAge)/controller.walkBlendDuration));
            float weight = t*t*(3-2*t);
            controller.poseBlendWeight = weight;
            GeoBone root = getBone("root").orElseThrow();
            blend(root,controller,weight);
            // Fixed authored human leg lengths: hip y=10, knee y=5,
            // ankle y=1/z=-.5. Correct only the whole rig's vertical support;
            // no vertices or limb lengths are changed.
            double lowest = Math.min(sole("left",root),sole("right",root));
            if (lowest < 0) root.setPosY(root.getPosY()-(float)lowest);
            remember(root,controller.lastRenderedPose);
        }
        private double sole(String side,GeoBone root) {
            double a=getBone("thigh_"+side).orElseThrow().getRotX();
            double b=getBone("shin_"+side).orElseThrow().getRotX();
            return 9+root.getPosY()-5*Math.cos(a)-4*Math.cos(a+b)+.5*Math.sin(a+b);
        }
        private void blend(GeoBone bone,ObservedController controller,float weight) {
            boolean neutral = controller.attacking ? !ATTACK_TRACKS.contains(bone.getName())
                    : !controller.walking && !IDLE_TRACKS.contains(bone.getName());
            BonePose target = neutral
                    ? new BonePose(0,0,0,0,0,0) : BonePose.read(bone);
            controller.blendFrom.getOrDefault(bone.getName(),target).toward(target,weight).apply(bone);
            for (GeoBone child:bone.getChildBones()) blend(child,controller,weight);
        }
        private void remember(GeoBone bone,java.util.Map<String,BonePose> poses) {
            poses.put(bone.getName(),BonePose.read(bone));
            for (GeoBone child:bone.getChildBones()) remember(child,poses);
        }
    }
}
