package com.Momik.usless_mobs.client;

/** UV conversion only; never modifies the shared body atlas or baked vertices. */
public final class KingSlimeCrownUv {
    private KingSlimeCrownUv() { }

    public static float remap(float uv) {
        // Crown faces use pixels 60..64 of the 64px body atlas.
        // DynamicGeoEntityRenderer subsequently multiplies UV by 64/16 for
        // crown_band.png, so emit 0..16/64 here to reach the full 0..1 band.
        return (uv * 64.0F - 60.0F) / 4.0F * (16.0F / 64.0F);
    }
}
