import com.google.gson.*;
import com.eliotlash.mclib.math.IValue;
import java.nio.file.*;
import java.security.MessageDigest;
import java.util.*;
import software.bernie.geckolib.core.animation.Animation;
import software.bernie.geckolib.core.keyframe.*;
import software.bernie.geckolib.loading.object.BakedAnimations;
import software.bernie.geckolib.util.JsonUtil;

/** Exact loop identity and all numeric channels from the installed GeckoLib parser.
 * Sampling uses its easing implementation, not its live controller/reset/blend clock.
 */
public final class GeckoLibChannelProbe {
    private static String hash(byte[] bytes) throws Exception {
        return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(bytes));
    }

    private static double evaluate(List<Keyframe<IValue>> frames, double tick, double fallback) {
        double cursor = 0;
        for (Keyframe<IValue> frame : frames) {
            if (tick <= cursor + frame.length()) {
                double value = frame.length() == 0 ? frame.endValue().get()
                    : frame.easingType().apply(new AnimationPoint(frame, tick - cursor, frame.length(),
                        frame.startValue().get(), frame.endValue().get()));
                if (!Double.isFinite(value)) throw new AssertionError("Nonfinite channel sample");
                return value;
            }
            cursor += frame.length();
        }
        double value = frames.isEmpty() ? fallback : frames.get(frames.size() - 1).endValue().get();
        if (!Double.isFinite(value)) throw new AssertionError("Nonfinite channel endpoint");
        return value;
    }

    private static double[] sample(KeyframeStack<Keyframe<IValue>> stack, double tick, double fallback) {
        return new double[]{evaluate(stack.xKeyframes(), tick, fallback),
            evaluate(stack.yKeyframes(), tick, fallback), evaluate(stack.zKeyframes(), tick, fallback)};
    }

    private static int[] count(KeyframeStack<Keyframe<IValue>> stack) {
        return new int[]{stack.xKeyframes().size(), stack.yKeyframes().size(), stack.zKeyframes().size()};
    }

    public static void main(String[] args) throws Exception {
        if (args.length != 2) throw new IllegalArgumentException("animation.json new-report.json required");
        Path output = Path.of(args[1]);
        if (Files.exists(output)) throw new IllegalArgumentException("Never overwrite evidence");
        byte[] source = Files.readAllBytes(Path.of(args[0]));
        JsonObject entries = JsonParser.parseString(new String(source, java.nio.charset.StandardCharsets.UTF_8))
            .getAsJsonObject().getAsJsonObject("animations");
        BakedAnimations baked = JsonUtil.GEO_GSON.fromJson(entries, BakedAnimations.class);
        if (!baked.animations().keySet().equals(entries.keySet())) throw new AssertionError("Lost animation");
        Map<String, Object> clips = new TreeMap<>();
        int sampleCount = 0;
        for (Animation animation : baked.animations().values()) {
            double length = animation.length();
            if (!Double.isFinite(length) || length <= 0 || length > 200)
                throw new AssertionError("Probe supports finite clips up to 10 seconds");
            Map<String, Object> bones = new TreeMap<>();
            for (BoneAnimation bone : animation.boneAnimations()) {
                List<Map<String, Object>> samples = new ArrayList<>();
                int steps = (int)Math.ceil(length / 0.1);
                for (int i = 0; i <= steps; i++) {
                    double tick = Math.min(i * 0.1, length);
                    samples.add(Map.of("tick", tick,
                        "rotation", sample(bone.rotationKeyFrames(), tick, 0),
                        "position", sample(bone.positionKeyFrames(), tick, 0),
                        "scale", sample(bone.scaleKeyFrames(), tick, 1)));
                    sampleCount++;
                }
                bones.put(bone.boneName(), Map.of("samples", samples, "keyframe_counts", Map.of(
                    "rotation", count(bone.rotationKeyFrames()),
                    "position", count(bone.positionKeyFrames()), "scale", count(bone.scaleKeyFrames()))));
            }
            clips.put(animation.name(), Map.of("length_ticks", length,
                "loop_type", animation.loopType().getId(), "bones", bones));
        }
        Path dependency = Path.of(Animation.class.getProtectionDomain().getCodeSource().getLocation().toURI());
        Map<String, Object> report = new LinkedHashMap<>();
        report.put("schema", "geckolib_numeric_channels_v1");
        report.put("source_sha256", hash(source));
        report.put("geckolib_jar", dependency.toString());
        report.put("geckolib_jar_sha256", hash(Files.readAllBytes(dependency)));
        try (var stream = GeckoLibChannelProbe.class.getResourceAsStream("GeckoLibChannelProbe.class")) {
            report.put("probe_class_sha256", hash(stream.readAllBytes()));
        }
        report.put("max_sample_step_ticks", 0.1);
        report.put("rotation_units", "radians");
        report.put("clips", clips);
        report.put("scope", "actual_parser_and_easing; defaults for absent channels are diagnostic identity values, not controller reset proof");
        report.put("not_verified", List.of("bone-space renderer transforms", "hold/reset after clip in live controller",
            "blending", "model geometry", "Minecraft client", "aesthetic quality"));
        Files.writeString(output, new GsonBuilder().setPrettyPrinting().create().toJson(report), StandardOpenOption.CREATE_NEW);
        System.out.println("GECKOLIB_CHANNEL_CAPTURE_PASS clips=" + clips.size() + " bone_samples=" + sampleCount);
    }
}
