package net.mysith.client.particle;

import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.particle.Particle;
import net.minecraft.client.particle.ParticleProvider;
import net.minecraft.client.particle.ParticleRenderType;
import net.minecraft.client.particle.SpriteSet;
import net.minecraft.client.particle.TextureSheetParticle;
import net.minecraft.core.particles.SimpleParticleType;
import net.minecraft.util.Mth;

/**
 * Material particles of the reworked UMR mobs, each moving like what it is: splinters and ice
 * shards fall and tumble, spores and coral flecks drift, soul motes and void wisps rise, the bat's
 * echo is a ring that grows. Sprites are 4-frame pixel art (tools/visual_qa/build_umr_particles.py).
 */
public final class UmrMaterialParticle extends TextureSheetParticle {
    public enum Kind {
        ROOT_SPLINTER(.12F, .96F, 18, 8, .07F, false, true, false),
        MOSS_SPORE(.004F, .98F, 40, 20, .05F, false, false, false),
        FROST_SHARD(.1F, .95F, 16, 8, .06F, true, true, false),
        FROST_MIST(-.002F, .92F, 30, 10, .22F, false, false, false),
        CRIMSON_MOTE(-.02F, .94F, 24, 12, .06F, true, false, false),
        VOID_WISP(-.012F, .93F, 30, 12, .16F, true, false, false),
        CORAL_FLECK(.025F, .9F, 30, 14, .06F, false, true, false),
        ALLAY_MOTE(-.004F, .95F, 26, 12, .05F, true, false, false),
        ECHO_RING(0F, 1F, 12, 0, .2F, true, false, true),
        SILK_STRAND(.015F, .96F, 30, 10, .08F, false, false, false),
        FUR_TUFT(.05F, .93F, 16, 6, .06F, false, true, false);

        final float gravity, friction, size;
        final int lifetime, lifeJitter;
        final boolean glows, spins, ring;

        Kind(float gravity, float friction, int lifetime, int lifeJitter, float size, boolean glows, boolean spins, boolean ring) {
            this.gravity = gravity;
            this.friction = friction;
            this.lifetime = lifetime;
            this.lifeJitter = lifeJitter;
            this.size = size;
            this.glows = glows;
            this.spins = spins;
            this.ring = ring;
        }
    }

    private final SpriteSet sprites;
    private final Kind kind;
    private final float spin;
    private final float sway;

    private UmrMaterialParticle(ClientLevel level, double x, double y, double z, double vx, double vy, double vz,
                                SpriteSet sprites, Kind kind) {
        super(level, x, y, z);
        this.sprites = sprites;
        this.kind = kind;
        this.gravity = kind.gravity;
        this.friction = kind.friction;
        this.hasPhysics = kind.gravity > 0.03F;
        this.lifetime = kind.lifetime + (kind.lifeJitter > 0 ? random.nextInt(kind.lifeJitter) : 0);
        this.quadSize = kind.size * (0.75F + random.nextFloat() * 0.5F);
        this.xd = vx;
        this.yd = vy;
        this.zd = vz;
        this.roll = this.oRoll = kind.spins ? random.nextFloat() * Mth.TWO_PI : 0;
        this.spin = kind.spins ? (random.nextFloat() - .5F) * .45F : 0;
        this.sway = random.nextFloat() * Mth.TWO_PI;
        this.setSpriteFromAge(sprites);
    }

    @Override
    public void tick() {
        this.oRoll = this.roll;
        super.tick();
        this.roll += spin;
        if (kind == Kind.MOSS_SPORE || kind == Kind.SILK_STRAND || kind == Kind.VOID_WISP) {
            // drifting things wander a little on the air
            this.xd += Math.sin(age * .25F + sway) * .002;
            this.zd += Math.cos(age * .21F + sway) * .002;
        }
        float life = (float) age / lifetime;
        this.alpha = kind == Kind.ECHO_RING ? .7F * (1 - life) : Mth.clamp((1 - life) / .35F, 0, 1);
        this.setSpriteFromAge(sprites);
    }

    @Override
    public float getQuadSize(float partialTick) {
        float life = Mth.clamp((age + partialTick) / lifetime, 0, 1);
        return switch (kind) {
            case ECHO_RING -> .08F + .5F * life; // a small sound ring that opens and fades
            case FROST_MIST, VOID_WISP -> quadSize * (1 + 1.2F * life);
            case CRIMSON_MOTE, ALLAY_MOTE -> quadSize * (1 - .5F * life);
            default -> quadSize;
        };
    }

    @Override
    protected int getLightColor(float partialTick) {
        return kind.glows ? 0xF000F0 : super.getLightColor(partialTick);
    }

    @Override
    public ParticleRenderType getRenderType() {
        return ParticleRenderType.PARTICLE_SHEET_TRANSLUCENT;
    }

    public record Provider(SpriteSet sprites, Kind kind) implements ParticleProvider<SimpleParticleType> {
        @Override
        public Particle createParticle(SimpleParticleType type, ClientLevel level,
                                       double x, double y, double z, double vx, double vy, double vz) {
            return new UmrMaterialParticle(level, x, y, z, vx, vy, vz, sprites, kind);
        }
    }
}
