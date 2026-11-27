import com.google.gson.*;
import com.eliotlash.mclib.math.IValue;
import java.nio.file.*;
import java.security.MessageDigest;
import java.util.*;
import software.bernie.geckolib.core.animation.Animation;
import software.bernie.geckolib.core.keyframe.*;
import software.bernie.geckolib.loading.object.BakedAnimations;
import software.bernie.geckolib.util.JsonUtil;

/** GeckoLib 4 parser and easing evaluation; the resolved patch comes from the project dependency. */
public class GeckoLibAnimationProbe {
    private static double evaluate(List<Keyframe<IValue>> frames, double tick) {
        double cursor = 0;
        for (Keyframe<IValue> frame : frames) {
            if (tick <= cursor + frame.length()) {
                if (frame.length() == 0) return frame.endValue().get();
                double result = frame.easingType().apply(new AnimationPoint(frame, tick-cursor,
                        frame.length(), frame.startValue().get(), frame.endValue().get()));
                if (!Double.isFinite(result)) throw new AssertionError("Nonfinite sample");
                return result;
            }
            cursor += frame.length();
        }
        return frames.isEmpty() ? 0 : frames.get(frames.size()-1).endValue().get();
    }
    private static double[] sample(KeyframeStack<Keyframe<IValue>> stack, double tick) {
        return new double[]{evaluate(stack.xKeyframes(),tick), evaluate(stack.yKeyframes(),tick),
                evaluate(stack.zKeyframes(),tick)};
    }
    public static void main(String[] args) throws Exception {
        Path output = Path.of(args[1]);
        if (Files.exists(output)) throw new IllegalArgumentException("Never overwrite evidence");
        byte[] source = Files.readAllBytes(Path.of(args[0]));
        JsonObject json = JsonParser.parseString(new String(source, java.nio.charset.StandardCharsets.UTF_8)).getAsJsonObject();
        JsonObject entries = json.getAsJsonObject("animations");
        BakedAnimations baked = JsonUtil.GEO_GSON.fromJson(entries, BakedAnimations.class);
        if (!baked.animations().keySet().equals(entries.keySet())) throw new AssertionError("Lost animation");
        Map<String,Object> clips = new TreeMap<>();
        for (Animation animation : baked.animations().values()) {
            if (!Double.isFinite(animation.length()) || animation.length() <= 0 || animation.length() > 200)
                throw new AssertionError("Unexpected probe duration");
            Map<String,Object> bones = new TreeMap<>();
            for (BoneAnimation bone : animation.boneAnimations()) {
                List<Map<String,Object>> samples = new ArrayList<>();
                for (double tick=0; tick<=animation.length(); tick+=.5) {
                    samples.add(Map.of("tick",tick,"rotation",sample(bone.rotationKeyFrames(),tick),
                            "position",sample(bone.positionKeyFrames(),tick)));
                }
                bones.put(bone.boneName(), samples);
            }
            clips.put(animation.name(), Map.of("length_ticks",animation.length(),
                    "loop",animation.loopType()==Animation.LoopType.LOOP,"bones",bones));
        }
        Files.writeString(output, new Gson().toJson(Map.of("clips",clips,
                "source_sha256",HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(source)),
                "scope","actual_geckolib_parser_and_easing_not_controller_or_renderer")), StandardOpenOption.CREATE_NEW);
        System.out.println("GECKOLIB_ANIMATION_PASS clips="+clips.size());
    }
}
