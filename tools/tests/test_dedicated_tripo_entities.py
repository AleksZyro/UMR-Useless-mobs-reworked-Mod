import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
JAVA = ROOT / "src/main/java/com/Momik/usless_mobs"
ASSETS = ROOT / "src/main/resources/assets/usless_mobs"
CLIENT_EVENTS = JAVA / "client/ClientModEvents.java"


class DedicatedTripoEntityContract(unittest.TestCase):
    def test_every_exact_vanilla_subclass_has_its_own_registry_id_and_spawn_egg(self):
        entities = (JAVA / "registry/ModEntities.java").read_text(encoding="utf-8")
        items = (JAVA / "registry/ModItems.java").read_text(encoding="utf-8")
        setup = CLIENT_EVENTS.read_text(encoding="utf-8")

        for java_name, base_name, registry_name, constant, egg in (
            ("LivingBatEntity", "Bat", "living_bat", "LIVING_BAT", "LIVING_BAT_SPAWN_EGG"),
            ("RootedHuskEntity", "Husk", "rooted_husk", "ROOTED_HUSK", "ROOTED_HUSK_SPAWN_EGG"),
        ):
            with self.subTest(entity=java_name):
                source = (JAVA / f"entity/{java_name}.java").read_text(encoding="utf-8")
                self.assertIn(f"class {java_name} extends {base_name}", source)
                self.assertIn(f'register("{registry_name}"', entities)
                self.assertIn(f"ModEntities.{constant}.get()", setup)
                self.assertIn(egg, items)

        self.assertNotIn("registerEntityRenderer(EntityType.BAT", setup)
        self.assertNotIn("registerEntityRenderer(EntityType.HUSK", setup)
if __name__ == "__main__":
    unittest.main()
