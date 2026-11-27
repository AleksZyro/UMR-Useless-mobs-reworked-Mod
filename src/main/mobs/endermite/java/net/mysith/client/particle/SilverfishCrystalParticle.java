package net.mysith.client.particle;

import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.Camera;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.particle.Particle;
import net.minecraft.client.particle.ParticleProvider;
import net.minecraft.client.particle.ParticleRenderType;
import net.minecraft.client.particle.SpriteSet;
import net.minecraft.client.particle.TextureSheetParticle;
import net.minecraft.core.particles.SimpleParticleType;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;

/** Owned pixel sprites; all modes share the normal translucent particle atlas batch. */
public final class SilverfishCrystalParticle extends TextureSheetParticle {
    public enum Kind { SHARD, SPARK, RUNE, PULSE }
    private final SpriteSet sprites;
    private final Kind kind;
    private final float spin;

    private SilverfishCrystalParticle(ClientLevel level, double x, double y, double z,
                                      double vx, double vy, double vz, SpriteSet sprites, Kind kind) {
        super(level, x, y, z);
        this.sprites = sprites;
        this.kind = kind;
        this.hasPhysics = kind == Kind.SHARD;
        this.gravity = kind == Kind.SHARD ? .16F : 0;
        this.friction = kind == Kind.SHARD ? .94F : .90F;
        this.lifetime = switch (kind) {
            case SHARD -> 14 + random.nextInt(7);
            case SPARK -> 12 + random.nextInt(7);
            case RUNE -> 12;
            case PULSE -> 8;
        };
        this.quadSize = switch (kind) {
            case SHARD -> .055F + random.nextFloat() * .035F;
            case SPARK -> .065F;
            case RUNE -> .22F;
            case PULSE -> 3.0F;
        };
        this.xd = flat() ? 0 : vx;
        this.yd = flat() ? 0 : vy + (kind == Kind.SHARD ? .045 : .008);
        this.zd = flat() ? 0 : vz;
        this.roll = this.oRoll = kind == Kind.SHARD ? random.nextFloat() * Mth.TWO_PI : 0;
        this.spin = (random.nextFloat() - .5F) * .5F;
        this.setSpriteFromAge(sprites);
    }

    private boolean flat() { return kind == Kind.RUNE || kind == Kind.PULSE; }

    @Override public void tick() {
        this.oRoll = this.roll;
        super.tick();
        if (kind == Kind.SHARD) this.roll += spin;
        this.alpha = Mth.clamp((lifetime - age) / (lifetime * .45F), 0, 1);
        this.setSpriteFromAge(sprites);
    }

    @Override public float getQuadSize(float partialTick) {
        float progress = Mth.clamp((age + partialTick) / lifetime, 0, 1);
        return kind == Kind.PULSE ? .25F + 2.75F * Math.min(1, progress * 2)
                : quadSize * (kind == Kind.SPARK ? 1 - .65F * progress : 1);
    }

    @Override protected int getLightColor(float partialTick) { return 0xF000F0; }

    @Override public ParticleRenderType getRenderType() {
        return ParticleRenderType.PARTICLE_SHEET_TRANSLUCENT;
    }

    @Override public void render(VertexConsumer vertices, Camera camera, float partialTick) {
        if (!flat()) { super.render(vertices, camera, partialTick); return; }
        Vec3 eye = camera.getPosition();
        float cx = (float)(Mth.lerp(partialTick, xo, x) - eye.x);
        float cy = (float)(Mth.lerp(partialTick, yo, y) - eye.y);
        float cz = (float)(Mth.lerp(partialTick, zo, z) - eye.z);
        float radius = getQuadSize(partialTick);
        // Horizontal world-space decal, not a camera-facing vanilla dust billboard.
        vertices.vertex(cx-radius, cy, cz-radius).uv(getU0(),getV0()).color(1,1,1,alpha).uv2(0xF000F0).endVertex();
        vertices.vertex(cx-radius, cy, cz+radius).uv(getU0(),getV1()).color(1,1,1,alpha).uv2(0xF000F0).endVertex();
        vertices.vertex(cx+radius, cy, cz+radius).uv(getU1(),getV1()).color(1,1,1,alpha).uv2(0xF000F0).endVertex();
        vertices.vertex(cx+radius, cy, cz-radius).uv(getU1(),getV0()).color(1,1,1,alpha).uv2(0xF000F0).endVertex();
    }

    public record Provider(SpriteSet sprites, Kind kind) implements ParticleProvider<SimpleParticleType> {
        @Override public Particle createParticle(SimpleParticleType type, ClientLevel level,
                double x, double y, double z, double vx, double vy, double vz) {
            return new SilverfishCrystalParticle(level, x, y, z, vx, vy, vz, sprites, kind);
        }
    }
}
