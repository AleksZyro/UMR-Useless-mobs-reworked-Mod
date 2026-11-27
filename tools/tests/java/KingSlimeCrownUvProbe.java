import com.Momik.usless_mobs.client.KingSlimeCrownUv;

public class KingSlimeCrownUvProbe {
    public static void main(String[] args) {
        for (int step = 0; step <= 32; step++) {
            float pixel = 60.0F + step / 8.0F;
            float emitted = KingSlimeCrownUv.remap(pixel / 64.0F) * 64.0F / 16.0F;
            if (Math.abs(emitted - (pixel - 60.0F) / 4.0F) > 0.00001F) {
                throw new AssertionError("Incorrect UV at " + pixel);
            }
        }
        System.out.println("CROWN_UV_PASS");
    }
}
