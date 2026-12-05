import com.google.gson.*;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.lang.reflect.Field;
import java.util.*;
import software.bernie.geckolib.cache.object.*;
import software.bernie.geckolib.core.animatable.GeoAnimatable;
import software.bernie.geckolib.core.animatable.instance.*;
import software.bernie.geckolib.core.animatable.model.*;
import software.bernie.geckolib.core.animation.*;
import software.bernie.geckolib.core.object.PlayState;
import software.bernie.geckolib.loading.object.BakedAnimations;
import software.bernie.geckolib.util.JsonUtil;

/** Actual installed controller/processor/renderer with controlled actor inputs and a synthetic clock.
 * No manual per-frame bone resets, no replacement interpolation, no client/world/network execution. */
public final class GeckoLibControllerProbe {
    public static abstract class Actor implements GeoAnimatable {
        boolean dead, moving;
        double tick;
        String selected;
        final AnimatableInstanceCache cache = new InstancedAnimatableInstanceCache(this);
        public boolean isDeadOrDying() { return dead; }
        @Override public AnimatableInstanceCache getAnimatableInstanceCache() { return cache; }
        @Override public double getTick(Object related) { return tick; }
    }
    static final class FixtureActor extends Actor {
        @Override public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {
            controllers.add(new AnimationController<>(this, "fixture", 2, state -> selected == null ? PlayState.STOP
                : state.setAndContinue(RawAnimation.begin().then(selected, Animation.LoopType.DEFAULT))));
        }
    }
    static final class Model implements CoreGeoModel<Actor> {
        final BakedGeoModel baked;
        final BakedAnimations clips;
        final AnimationProcessor<Actor> processor = new AnimationProcessor<>(this);
        Model(BakedGeoModel baked, BakedAnimations clips) {
            this.baked=baked; this.clips=clips; processor.setActiveModel(baked);
        }
        @Override public CoreBakedGeoModel getBakedGeoModel(String location) { return baked; }
        @Override public AnimationProcessor<Actor> getAnimationProcessor() { return processor; }
        @Override public Animation getAnimation(Actor actor,String name) { return clips.animations().get(name); }
        @Override public void handleAnimations(Actor actor,long id,AnimationState<Actor> state) {
            throw new UnsupportedOperationException("Probe calls core processor directly; no client frame clock");
        }
    }
    static String hash(byte[] bytes) throws Exception {
        return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(bytes));
    }
    static Map<String,Object> boneValues(Model model) {
        Map<String,Object> values=new TreeMap<>();
        for(var b:model.processor.getRegisteredBones()) {
            float[] v={b.getRotX(),b.getRotY(),b.getRotZ(),b.getPosX(),b.getPosY(),b.getPosZ(),b.getScaleX(),b.getScaleY(),b.getScaleZ()};
            for(float number:v)if(!Float.isFinite(number))throw new AssertionError("Nonfinite bone");
            values.put(b.getName(),v);
        }
        return values;
    }
    static Map<String,Object> controllerValues(AnimationController<Actor> controller) throws Exception {
        Map<String,Object> value=new LinkedHashMap<>();
        value.put("name",controller.getName()); value.put("state",controller.getAnimationState().name());
        value.put("speed",controller.getAnimationSpeed()); value.put("triggered",controller.isPlayingTriggeredAnimation());
        value.put("clip",controller.getCurrentAnimation()==null?null:controller.getCurrentAnimation().animation().name());
        value.put("finished",controller.hasAnimationFinished());
        for(String name:List.of("tickOffset","transitionLength")) {
            Field field=AnimationController.class.getDeclaredField(name); field.setAccessible(true);
            value.put(name,field.get(controller)); // Read-only observation; never mutate controller internals.
        }
        return value;
    }
    public static void main(String[] args) throws Exception {
        if(args.length!=4)throw new IllegalArgumentException("geometry animation plan new-output");
        Path output=Path.of(args[3]); if(Files.exists(output))throw new FileAlreadyExistsException(output.toString());
        byte[] geo=Files.readAllBytes(Path.of(args[0])),anim=Files.readAllBytes(Path.of(args[1])),plan=Files.readAllBytes(Path.of(args[2]));
        var config=JsonParser.parseString(new String(plan,StandardCharsets.UTF_8)).getAsJsonObject();
        var clips=JsonUtil.GEO_GSON.fromJson(JsonParser.parseString(new String(anim,StandardCharsets.UTF_8)).getAsJsonObject().get("animations"),BakedAnimations.class);
        Map<String,Object> sequences=new LinkedHashMap<>(); int frames=0;
        for(var entry:config.getAsJsonArray("runs")) {
            var request=entry.getAsJsonObject(); String name=request.get("name").getAsString();
            Actor actor=switch(config.get("policy").getAsString()) {
                case "fixture" -> new FixtureActor(); case "silverfish" -> new SilverfishControllerFixture();
                default -> throw new IllegalArgumentException("Unknown policy");
            };
            Model model=new Model(GeckoLibRenderMathProbe.bake(new String(geo,StandardCharsets.UTF_8)),clips);
            AnimatableManager<Actor> manager=actor.cache.<Actor>getManagerForId(0);
            Map<String,Object> rest=boneValues(model); List<Object> samples=new ArrayList<>();
            double step=request.get("step").getAsDouble(),end=request.get("end_tick").getAsDouble();
            if(!(step>0&&step<=1&&end>0&&end<=10000))throw new AssertionError("Bad schedule");
            int eventIndex=0; var events=request.getAsJsonArray("events");
            for(int index=0;index<=Math.round(end/step);index++) {
                double tick=index*step; actor.tick=tick;
                List<Object> dispatched=new ArrayList<>();
                while(eventIndex<events.size()&&events.get(eventIndex).getAsJsonObject().get("tick").getAsDouble()<=tick+1e-9) {
                    var event=events.get(eventIndex++).getAsJsonObject();
                    if(Math.abs(event.get("tick").getAsDouble()-tick)>1e-9)throw new AssertionError("Off-grid event");
                    if(event.has("dead"))actor.dead=event.get("dead").getAsBoolean();
                    if(event.has("moving"))actor.moving=event.get("moving").getAsBoolean();
                    if(event.has("selected"))actor.selected=event.get("selected").isJsonNull()?null:event.get("selected").getAsString();
                    if(event.has("trigger")) {
                        boolean accepted=manager.getAnimationControllers().get("action").tryTriggerAnimation(event.get("trigger").getAsString());
                        if(!accepted)throw new AssertionError("Unregistered trigger");
                    }
                    if(event.has("force_reset")&&event.get("force_reset").getAsBoolean())manager.getAnimationControllers().get("fixture").forceAnimationReset();
                    dispatched.add(event);
                }
                var state=new AnimationState<Actor>(actor,0,actor.moving?1:0,(float)(tick-Math.floor(tick)),actor.moving);
                state.animationTick=tick; model.processor.preAnimationSetup(actor,tick);
                model.processor.tickAnimation(actor,model,manager,tick,state,true);
                manager.updatedAt(tick);
                Map<String,Object> sample=new LinkedHashMap<>();
                sample.put("tick",tick); sample.put("moving",actor.moving); sample.put("dead",actor.dead);
                sample.put("events",dispatched); sample.put("bones",boneValues(model));
                List<Object> controllers=new ArrayList<>();
                for(var controller:manager.getAnimationControllers().values())controllers.add(controllerValues(controller));
                sample.put("controllers",controllers);
                for(var capture:request.getAsJsonArray("capture_ticks"))if(Math.abs(capture.getAsDouble()-tick)<1e-9)
                    sample.put("render",GeckoLibRenderMathProbeV02.capture(model.baked));
                samples.add(sample); frames++;
            }
            if(eventIndex!=events.size())throw new AssertionError("Undispatched events");
            if(sequences.put(name,Map.of("request",request,"rest",rest,"samples",samples))!=null)throw new AssertionError("Duplicate sequence");
        }
        Path jar=Path.of(AnimationController.class.getProtectionDomain().getCodeSource().getLocation().toURI());
        Map<String,Object> report=new LinkedHashMap<>();report.put("schema","geckolib_actual_controller_v1");
        report.put("input_sha256",Map.of("geometry",hash(geo),"animation",hash(anim),"plan",hash(plan)));
        report.put("geckolib_jar",jar.toString());report.put("geckolib_jar_sha256",hash(Files.readAllBytes(jar)));
        Map<String,String> classes=new LinkedHashMap<>();
        for(Class<?> type:List.of(GeckoLibControllerProbe.class,SilverfishControllerFixture.class))
            try(var stream=type.getResourceAsStream(type.getSimpleName()+".class")){classes.put(type.getName(),hash(stream.readAllBytes()));}
        report.put("producer_class_sha256",classes); report.put("runs",sequences);
        report.put("scope","actual library parser/controller/processor/renderer; source-copied predicates, controlled flags/triggers/clock; NOT entity/network/GeoModel client clock/FPS");
        report.put("bone_vector","rotation radians XYZ, offset author units XYZ, scale XYZ; parser signs, not author rotation signs");
        Files.writeString(output,new GsonBuilder().serializeNulls().create().toJson(report),StandardOpenOption.CREATE_NEW);
        System.out.println("ACTUAL_CONTROLLER_CAPTURE runs="+sequences.size()+" frames="+frames);
    }
}
