"""Asset and source contracts; these are not a substitute for a Forge client test."""
import hashlib
import json
from pathlib import Path

from PIL import Image
import pytest


ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "src/main/resources/assets/usless_mobs"
JAVA = ROOT / "src/main/mobs/endermite/java/net/mysith"
PARTICLES = ("shard", "spark", "rune", "pulse")


@pytest.mark.parametrize("kind", PARTICLES)
def test_custom_particle_has_registry_provider_and_four_visible_pixel_frames(kind):
    particle_id = "silverfish_" + kind
    registry = (JAVA / "registry/ModParticles.java").read_text()
    providers = (JAVA / "client/ClientSetup.java").read_text()
    assert f'PARTICLES.register("{particle_id}", () -> new SimpleParticleType(false))' in registry
    assert f"registerSpriteSet(ModParticles.{particle_id.upper()}.get()" in providers
    assert f"SilverfishCrystalParticle.Kind.{kind.upper()}" in providers
    assert "value = Dist.CLIENT" in providers
    description = json.loads((ASSETS / "particles" / f"{particle_id}.json").read_text())
    assert description["textures"] == [f"usless_mobs:{particle_id}_{frame}" for frame in range(4)]
    frame_hashes = set()
    for name in description["textures"]:
        path = ASSETS / "textures/particle" / (name.split(":", 1)[1] + ".png")
        with Image.open(path) as sprite:
            sprite.load()
            assert sprite.mode == "RGBA"
            assert sprite.size == ((32, 32) if kind == "pulse" else (16, 16))
            assert sprite.getchannel("A").getextrema() == (0, 255)
            assert len(sprite.getcolors(sprite.width * sprite.height)) > 2
            frame_hashes.add(hashlib.sha256(sprite.tobytes()).hexdigest())
    # Shards turn wide -> side -> edge -> side; the two side frames intentionally match.
    assert len(frame_hashes) == (3 if kind == "shard" else 4)


@pytest.mark.parametrize("name", ["CorruptedSilverfishEntity", "CorruptedSilverfishAttackGoal"])
def test_silverfish_uses_no_vanilla_visual_or_sound_aliases_or_client_imports(name):
    source = (JAVA / "silverfish" / f"{name}.java").read_text()
    for forbidden in ("SoundEvents", "ParticleTypes", "DustParticleOptions",
                      "BlockParticleOption", "net.minecraft.client."):
        assert forbidden not in source
    assert ".sendParticles(ModParticles.SILVERFISH_" in source


def test_sprite_renderer_shares_the_existing_atlas_batch_and_has_no_custom_gpu_resources():
    source = (JAVA / "client/particle/SilverfishCrystalParticle.java").read_text()
    assert "PARTICLE_SHEET_TRANSLUCENT" in source
    assert "setSpriteFromAge(sprites)" in source
    assert "case RUNE -> 12;" in source
    assert "case PULSE -> 8;" in source
    for forbidden in ("RenderSystem", "RenderTarget", "DynamicTexture", "glGen"):
        assert forbidden not in source


def test_approved_model_atlas_and_clips_remain_identical():
    expected = {
        "geo/silverfish_v07.geo.json": "4308ee11b2e25b899f83dbf11108322d98d95dcb15b4194df9ad18c59d9416bc",
        "textures/entity/silverfish_v06.png": "49cb47e45cd747b4c76e45135db24a116dd7f31ce13096a889d64fa0fe3ea487",
        "animations/silverfish_v06.animation.json": "7b88c2d52c8dac69ee2c53f759ebd3cbdc61fbcd2568be73734a10eb8cbf1116",
    }
    for relative, sha256 in expected.items():
        runtime = ROOT / "src/main/mobs/endermite/resources/assets/usless_mobs"
        assert hashlib.sha256((runtime / relative).read_bytes()).hexdigest() == sha256
