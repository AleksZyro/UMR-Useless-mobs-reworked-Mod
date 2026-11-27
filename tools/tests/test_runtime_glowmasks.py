"""GeckoLib's AutoGlowingGeoLayer throws while registering a glowmask whose size differs from the
base texture (the client crashes when the mob renders). Every runtime glowmask must match."""
from pathlib import Path

from PIL import Image

ENTITY = Path(__file__).resolve().parents[2] / "src/main/resources/assets/usless_mobs/textures/entity"


def test_every_glowmask_matches_its_texture_size():
    mismatched = []
    for glow in ENTITY.glob("*_glowmask.png"):
        base = glow.with_name(glow.name.replace("_glowmask", ""))
        if base.exists():
            with Image.open(glow) as g, Image.open(base) as b:
                if g.size != b.size:
                    mismatched.append(f"{glow.name} {g.size} vs {b.name} {b.size}")
    assert not mismatched, mismatched
