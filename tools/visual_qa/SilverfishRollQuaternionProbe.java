import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import com.google.gson.GsonBuilder;
import org.joml.Vector4f;
import java.nio.file.*;
import java.util.*;

/** Real installed Axis/PoseStack near-pi control, not a replacement renderer. */
public class SilverfishRollQuaternionProbe {
    public static void main(String[] args) throws Exception {
        List<Map<String,Object>> rows=new ArrayList<>();
        for(double degrees:new double[]{0,90,170,177,179,179.7,179.97,180}) {
            double angle=Math.toRadians(degrees);
            Vector4f wanted=new Vector4f((float)(-10*Math.sin(angle)),(float)(10*Math.cos(angle)),0,1);
            PoseStack single=new PoseStack();single.mulPose(Axis.ZP.rotation((float)angle));
            Vector4f a=new Vector4f(0,10,0,1).mul(single.last().pose());
            PoseStack split=new PoseStack();split.mulPose(Axis.ZP.rotation((float)(angle/2)));split.mulPose(Axis.ZP.rotation((float)(angle/2)));
            Vector4f b=new Vector4f(0,10,0,1).mul(split.last().pose());
            rows.add(Map.of("degrees",degrees,"single_error",a.distance(wanted),"two_half_error",b.distance(wanted),
                "single_X",a.x,"split_X",b.x,"expected_X",wanted.x));
        }
        Files.writeString(Path.of(args[0]),new GsonBuilder().setPrettyPrinting().create().toJson(Map.of(
            "actual_Axis_PoseStack",true,"vector_author_pixels",List.of(0,10,0),"rows",rows,
            "scope","Installed float Quaternion/PoseStack control; does not by itself approve a full creature or live controller.")),StandardOpenOption.CREATE_NEW);
        System.out.println("ACTUAL_QUATERNION_CONTROL_DONE");
    }
}
