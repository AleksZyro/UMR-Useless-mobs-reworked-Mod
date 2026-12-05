import com.google.gson.*;
import com.eliotlash.mclib.math.IValue;
import java.nio.file.*;
import java.security.MessageDigest;
import java.util.*;
import software.bernie.geckolib.cache.object.*;
import software.bernie.geckolib.core.animation.Animation;
import software.bernie.geckolib.core.keyframe.*;
import software.bernie.geckolib.loading.object.BakedAnimations;
import software.bernie.geckolib.util.JsonUtil;

/** Actual installed parser/easing and recursive renderer. Explicit diagnostic application;
 * not AnimationProcessor, controller clocks, blends, GPU shading or a Minecraft client. */
public final class GeckoLibRenderedChannelProbe {
    static String hash(byte[] b) throws Exception {
        return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));
    }
    static double evaluate(List<Keyframe<IValue>> frames, double tick, double fallback) {
        double cursor=0;
        for (var f:frames) {
            if (tick<=cursor+f.length()) return f.length()==0 ? f.endValue().get()
                : f.easingType().apply(new AnimationPoint(f,tick-cursor,f.length(),f.startValue().get(),f.endValue().get()));
            cursor+=f.length();
        }
        return frames.isEmpty()?fallback:frames.get(frames.size()-1).endValue().get();
    }
    static float[] vector(KeyframeStack<Keyframe<IValue>> s,double tick,double fallback) {
        float[] v={(float)evaluate(s.xKeyframes(),tick,fallback),(float)evaluate(s.yKeyframes(),tick,fallback),
                   (float)evaluate(s.zKeyframes(),tick,fallback)};
        for(float n:v)if(!Float.isFinite(n))throw new AssertionError("Nonfinite channel");
        return v;
    }
    public static void main(String[] args) throws Exception {
        if(args.length!=4)throw new IllegalArgumentException("geometry animation schedule new-output");
        Path out=Path.of(args[3]);if(Files.exists(out))throw new FileAlreadyExistsException(out.toString());
        byte[] geo=Files.readAllBytes(Path.of(args[0])),anim=Files.readAllBytes(Path.of(args[1])),plan=Files.readAllBytes(Path.of(args[2]));
        BakedGeoModel model=GeckoLibRenderMathProbe.bake(new String(geo,java.nio.charset.StandardCharsets.UTF_8));
        var clips=JsonUtil.GEO_GSON.fromJson(JsonParser.parseString(new String(anim,java.nio.charset.StandardCharsets.UTF_8))
            .getAsJsonObject().getAsJsonObject("animations"),BakedAnimations.class);
        Map<String,GeoBone> bones=new LinkedHashMap<>();
        for(var b:model.topLevelBones())GeckoLibRenderMathProbe.collect(b,bones);
        Map<String,float[]> rest=new LinkedHashMap<>();
        for(var b:bones.values())rest.put(b.getName(),new float[]{b.getRotX(),b.getRotY(),b.getRotZ(),b.getPosX(),b.getPosY(),b.getPosZ(),b.getScaleX(),b.getScaleY(),b.getScaleZ()});
        Map<String,Object> poses=new LinkedHashMap<>();
        for(var entry:JsonParser.parseString(new String(plan,java.nio.charset.StandardCharsets.UTF_8)).getAsJsonArray()) {
            var config=entry.getAsJsonObject();String label=config.get("label").getAsString();
            if(poses.containsKey(label))throw new AssertionError("Duplicate pose");
            for(var b:bones.values()) {
                var r=rest.get(b.getName()); b.updateRotation(r[0],r[1],r[2]);b.updatePosition(r[3],r[4],r[5]);b.updateScale(r[6],r[7],r[8]);
            }
            double time=config.get("seconds").getAsDouble();
            if(!Double.isFinite(time)||time<0)throw new AssertionError("Bad sample time");
            Set<String> enabled=new HashSet<>();for(var c:config.getAsJsonArray("channels"))enabled.add(c.getAsString());
            if(!Set.of("position","rotation","scale").containsAll(enabled))throw new AssertionError("Unknown channel");
            if(!config.get("clip").isJsonNull()) {
                var clip=clips.animations().get(config.get("clip").getAsString());
                if(clip==null||time*20>clip.length()+1e-6)throw new AssertionError("Missing clip or out-of-range time");
                for(var tr:clip.boneAnimations()) {
                    var b=bones.get(tr.boneName());if(b==null)throw new AssertionError("Missing bone");var r=rest.get(tr.boneName());
                    if(enabled.contains("rotation")){var v=vector(tr.rotationKeyFrames(),time*20,0);b.updateRotation(r[0]+v[0],r[1]+v[1],r[2]+v[2]);}
                    if(enabled.contains("position")){var v=vector(tr.positionKeyFrames(),time*20,0);b.updatePosition(v[0],v[1],v[2]);}
                    if(enabled.contains("scale")){var v=vector(tr.scaleKeyFrames(),time*20,1);b.updateScale(v[0],v[1],v[2]);}
                }
            }
            poses.put(label,Map.of("request",config,"render",GeckoLibRenderMathProbeV02.capture(model)));
        }
        Path jar=Path.of(Animation.class.getProtectionDomain().getCodeSource().getLocation().toURI());
        Map<String,Object> result=new LinkedHashMap<>();
        result.put("schema","geckolib_rendered_channels_v1");
        result.put("input_sha256",Map.of("geometry",hash(geo),"animation",hash(anim),"schedule",hash(plan)));
        result.put("geckolib_jar",jar.toString());result.put("geckolib_jar_sha256",hash(Files.readAllBytes(jar)));
        try(var stream=GeckoLibRenderedChannelProbe.class.getResourceAsStream("GeckoLibRenderedChannelProbe.class")) {result.put("probe_class_sha256",hash(stream.readAllBytes()));}
        result.put("diagnostic_poses",poses);
        result.put("scope","actual recursive GeoRenderer/PoseStack XYZUV; explicitly set/reset channels, NOT AnimationProcessor/controller/client");
        result.put("vertex_space","model render blocks, multiply XYZ by16 for author units; normalized UV");
        Files.writeString(out,new GsonBuilder().serializeNulls().create().toJson(result),StandardOpenOption.CREATE_NEW);
        System.out.println("RENDERED_CHANNEL_CAPTURE_PASS poses="+poses.size()+" bones="+bones.size());
    }
}
