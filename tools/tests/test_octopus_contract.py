import json
import unittest
from hashlib import sha256
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OCTOPUS = ROOT / "Modelle/Exports/octopus_v1"
ENTITY = ROOT / "src/main/java/com/Momik/usless_mobs/entity/OctopusEntity.java"
ENTITIES = ROOT / "src/main/java/com/Momik/usless_mobs/registry/ModEntities.java"
RENDERER = ROOT / "src/main/java/com/Momik/usless_mobs/client/OctopusRenderer.java"
EXACT_LAYER = ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactMobMeshLayer.java"
SOUNDS_JAVA = ROOT / "src/main/java/com/Momik/usless_mobs/registry/ModSounds.java"
SOUNDS_JSON = ROOT / "src/main/resources/assets/usless_mobs/sounds.json"
ASSETS = ROOT / "src/main/resources/assets/usless_mobs"


class OctopusContract(unittest.TestCase):
    def test_approved_octopus_source_is_archived_and_hashed(self):
        provenance_path = OCTOPUS / "review/source_provenance.json"
        provenance = json.loads(provenance_path.read_text(encoding="utf-8"))
        source = (provenance_path.parent / provenance["source_glb"]).resolve()

        self.assertEqual("Tripo Multi-View Builder", provenance["generator"])
        self.assertEqual("4096x4096", provenance["texture_quality"])
        self.assertTrue(provenance["approved"])
        self.assertEqual(sha256(source.read_bytes()).hexdigest(), provenance["source_sha256"])
        self.assertEqual("-Z", provenance["approved_front_axis"])

    def test_octopus_syncs_and_persists_visual_action_state(self):
        source = ENTITY.read_text(encoding="utf-8")

        self.assertIn("EntityDataAccessor<Byte> ACTION_STATE", source)
        self.assertIn("EntityDataAccessor<Boolean> SQUEEZING", source)
        self.assertIn("this.entityData.define(ACTION_STATE, ACTION_IDLE)", source)
        self.assertIn('tag.putByte("OctopusAction", getActionState())', source)
        self.assertIn('tag.putBoolean("OctopusSqueezing", isSqueezing())', source)
        self.assertIn('setActionState(tag.getByte("OctopusAction"))', source)

    def test_octopus_has_eight_arm_ambush_camouflage_squeeze_and_object_behaviour(self):
        entity = ENTITY.read_text(encoding="utf-8")
        registry = ENTITIES.read_text(encoding="utf-8")

        self.assertIn("beginAmbush", entity)
        self.assertIn("beginCamouflage", entity)
        self.assertIn("updateSqueezing", entity)
        self.assertIn("interactWithNearbyObject", entity)
        self.assertIn("refreshDimensions()", entity)
        self.assertIn("getDimensions(Pose pose)", entity)
        self.assertIn("EntityDimensions.scalable(0.62F, 0.48F)", entity)
        self.assertIn(".sized(1.50F, 1.40F)", registry)
        self.assertIn('tag.putInt("OctopusCarriedTicks", carriedObjectTicks)', entity)
        self.assertIn('carriedObjectTicks = tag.getInt("OctopusCarriedTicks")', entity)
        self.assertIn("AABB normalProbe", entity)
        self.assertIn("this.level().noCollision(this, normalProbe)", entity)
        self.assertIn("dropCarriedObject();\n        super.dropCustomDeathLoot", entity)

    def test_octopus_renderer_is_the_blockbench_model_with_all_action_clips(self):
        events = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ClientModEvents.java").read_text(encoding="utf-8")
        clips = json.loads((ROOT / "src/main/resources/assets/usless_mobs/animations/octopus.animation.json")
                           .read_text(encoding="utf-8"))["animations"]
        self.assertIn('new BlockbenchMobRenderer<>(context, "octopus"', events)
        for clip in ("walk", "swim", "camo", "grab", "squeeze", "ink"):
            self.assertIn(f"animation.octopus.{clip}", clips)

    def test_carried_object_keeps_the_visible_holding_pose_until_it_is_dropped(self):
        entity = ENTITY.read_text(encoding="utf-8")

        self.assertIn("if (!this.getMainHandItem().isEmpty()) {\n                setActionState(ACTION_OBJECT);", entity)
        self.assertIn('HeldItemAnchor.carried("body"', entity)  # the catch stays visible until dropped

    def test_octopus_has_distinct_registered_sound_events_and_files(self):
        registry = SOUNDS_JAVA.read_text(encoding="utf-8")
        manifest = json.loads(SOUNDS_JSON.read_text(encoding="utf-8"))

        for event in (
            "octopus_ambient",
            "octopus_ink",
            "octopus_grab",
            "octopus_camouflage",
            "octopus_squeeze",
        ):
            self.assertIn(event.upper(), registry)
            self.assertIn(event, manifest)
            for entry in manifest[event]["sounds"]:
                sound_name = entry["name"] if isinstance(entry, dict) else entry
                self.assertTrue(sound_name.startswith("usless_mobs:"))
                sound_name = sound_name.removeprefix("usless_mobs:")
                self.assertTrue((ASSETS / "sounds" / f"{sound_name}.ogg").is_file())

if __name__ == "__main__":
    unittest.main()
