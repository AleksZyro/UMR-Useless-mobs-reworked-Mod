from __future__ import annotations

import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "blockbench"))

import asset_gate  # noqa: E402
import web_cave_spider  # noqa: E402
import web_cave_spider_anim  # noqa: E402

ASSETS = ROOT / "src/main/resources/assets/usless_mobs"
SOURCE = ROOT / "Modelle/Blockbench/web_cave_spider"
JAVA = ROOT / "src/main/java/com/Momik/usless_mobs"


class WebCaveSpiderGeckoLibContract(unittest.TestCase):
    def test_runtime_assets_are_the_reviewed_blockbench_sources(self) -> None:
        pairs = {
            ASSETS / "geo/web_cave_spider.geo.json": SOURCE / "web_cave_spider.geo.json",
            ASSETS / "animations/web_cave_spider.animation.json": SOURCE / "web_cave_spider.animation.json",
            ASSETS / "textures/entity/web_cave_spider.png": SOURCE / "web_cave_spider.png",
            ASSETS / "textures/entity/web_cave_spider_glowmask.png": SOURCE / "web_cave_spider_glowmask.png",
        }
        for runtime, source in pairs.items():
            self.assertEqual(runtime.read_bytes(), source.read_bytes(), runtime.name)

    def test_sources_match_their_generators(self) -> None:
        # The runtime geo is the HD (density 2, per-face UV) build of the same skeleton, so compare
        # the rig (bone names, parents, pivots, rotations, cube boxes) rather than the UV layout.
        def rig(geo: dict) -> list:
            return [(b["name"], b.get("parent"), b["pivot"], b.get("rotation"),
                     [(c["origin"], c["size"]) for c in b.get("cubes", [])])
                    for b in geo["minecraft:geometry"][0]["bones"]]

        geo = web_cave_spider.to_geo(web_cave_spider.build_bones(web_cave_spider.VARIANTS["F"]),
                                     "geometry.web_cave_spider")
        source = json.loads((SOURCE / "web_cave_spider.geo.json").read_text(encoding="utf-8"))
        self.assertEqual(rig(source), rig(geo))
        anim = web_cave_spider_anim.build()
        source_anim = json.loads((SOURCE / "web_cave_spider.animation.json").read_text(encoding="utf-8"))
        self.assertEqual(source_anim["animations"], anim["animations"])

    def test_styleguide_gate_passes(self) -> None:
        code = asset_gate.main([str(ASSETS / "geo/web_cave_spider.geo.json"),
                                "--texture", str(ASSETS / "textures/entity/web_cave_spider.png"), "--max-size", "1024"])
        self.assertEqual(code, 0)

    def test_every_java_clip_exists_and_animated_bones_exist(self) -> None:
        entity = (JAVA / "entity/WebCaveSpiderEntity.java").read_text(encoding="utf-8")
        anim = json.loads((ASSETS / "animations/web_cave_spider.animation.json").read_text(encoding="utf-8"))
        geo = json.loads((ASSETS / "geo/web_cave_spider.geo.json").read_text(encoding="utf-8"))
        bones = {b["name"] for b in geo["minecraft:geometry"][0]["bones"]}
        used = set(re.findall(r'"(animation\.web_cave_spider\.[a-z_]+)"', entity))
        self.assertEqual(used, set(anim["animations"]))
        for clip in anim["animations"].values():
            self.assertLessEqual(set(clip["bones"]), bones)
        self.assertEqual(anim["animations"]["animation.web_cave_spider.death"]["loop"], "hold_on_last_frame")

    def test_entity_and_renderer_are_wired_for_geckolib(self) -> None:
        entity = (JAVA / "entity/WebCaveSpiderEntity.java").read_text(encoding="utf-8")
        renderer = (JAVA / "client/WebCaveSpiderRenderer.java").read_text(encoding="utf-8")
        self.assertIn("extends CaveSpider implements GeoEntity", entity)
        for trigger in ("attack", "web_cast", "hurt", "death"):
            self.assertIn(f'.triggerableAnim("{trigger}"', entity)
            self.assertIn(f'this.triggerAnim("action", "{trigger}")', entity)
        self.assertIn("extends GeoEntityRenderer<WebCaveSpiderEntity>", renderer)
        self.assertIn("new AutoGlowingGeoLayer<>(this)", renderer)
        self.assertIn("MODEL_SCALE = 0.7F", renderer)
        self.assertNotIn("ExactWeightedRig", renderer)
        self.assertFalse((ASSETS / "meshes/entity/custom3d/weighted/web_cave_spider.skinmesh").exists())

    def test_scaled_body_fits_the_hitbox(self) -> None:
        entities = (JAVA / "registry/ModEntities.java").read_text(encoding="utf-8")
        self.assertIn(".sized(1.30F, 0.56F)", entities)
        geo = json.loads((ASSETS / "geo/web_cave_spider.geo.json").read_text(encoding="utf-8"))
        body = [c for b in geo["minecraft:geometry"][0]["bones"]
                if b["name"] in ("body", "head", "abdomen") for c in b.get("cubes", [])]
        z0 = min(c["origin"][2] for c in body)
        z1 = max(c["origin"][2] + c["size"][2] for c in body)
        x_half = max(abs(c["origin"][0] + s) for c in body for s in (0, c["size"][0]))
        length, width = (z1 - z0) / 16 * 0.7, 2 * x_half / 16 * 0.7
        self.assertLessEqual(length, 1.30 + 0.05)
        self.assertLessEqual(width, 1.30)


if __name__ == "__main__":
    unittest.main()
