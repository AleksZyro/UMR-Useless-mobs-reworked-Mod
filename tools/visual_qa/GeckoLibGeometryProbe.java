import com.google.gson.Gson;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.*;
import software.bernie.geckolib.cache.object.*;
import software.bernie.geckolib.loading.json.raw.Model;
import software.bernie.geckolib.loading.object.*;
import software.bernie.geckolib.util.JsonUtil;

/** CPU-only actual GeckoLib parser/baker, outside all mod source sets. */
public class GeckoLibGeometryProbe {
    private static final List<Map<String,Object>> bones = new ArrayList<>();
    private static int cubeCount, vertexCount;
    private static void inspect(GeoBone bone) {
        Map<String,Object> record = new LinkedHashMap<>();
        record.put("name", bone.getName());
        record.put("pivot", new float[]{bone.getPivotX(),bone.getPivotY(),bone.getPivotZ()});
        List<Map<String,Object>> cubes = new ArrayList<>();
        for (GeoCube cube : bone.getCubes()) {
            cubeCount++;
            Map<String,Object> item = new LinkedHashMap<>();
            item.put("pivot", new double[]{cube.pivot().x,cube.pivot().y,cube.pivot().z});
            item.put("rotation", new double[]{cube.rotation().x,cube.rotation().y,cube.rotation().z});
            List<Map<String,Object>> quads = new ArrayList<>();
            for (GeoQuad quad : cube.quads()) {
                if (quad == null) continue;
                List<float[]> vertices = new ArrayList<>();
                for (GeoVertex vertex : quad.vertices()) {
                    float[] data={vertex.position().x(),vertex.position().y(),vertex.position().z(),vertex.texU(),vertex.texV()};
                    for (float number:data) if (!Float.isFinite(number)) throw new AssertionError("Nonfinite baked vertex");
                    vertices.add(data); vertexCount++;
                }
                quads.add(Map.of("direction",quad.direction().getName(),"vertices",vertices));
            }
            item.put("quads",quads);cubes.add(item);
        }
        record.put("cubes",cubes);bones.add(record);
        for (GeoBone child:bone.getChildBones()) inspect(child);
    }
    public static void main(String[] args) throws Exception {
        Path output=Path.of(args[1]);
        if (Files.exists(output)) throw new IllegalArgumentException("Never overwrite evidence");
        Model raw=JsonUtil.GEO_GSON.fromJson(Files.readString(Path.of(args[0])),Model.class);
        BakedGeoModel model=BakedModelFactory.DEFAULT_FACTORY.constructGeoModel(GeometryTree.fromModel(raw));
        for (GeoBone bone:model.topLevelBones()) inspect(bone);
        if(cubeCount==0||vertexCount==0)throw new AssertionError("Empty baked model");
        Files.writeString(output,new Gson().toJson(Map.of("bones",bones,"cubes",cubeCount,"vertices",vertexCount,
                "scope","actual_geckolib_geometry_bake_not_renderer_or_animation")),java.nio.file.StandardOpenOption.CREATE_NEW);
        System.out.println("GECKOLIB_BAKE_PASS bones="+bones.size()+" cubes="+cubeCount+" vertices="+vertexCount);
    }
}
