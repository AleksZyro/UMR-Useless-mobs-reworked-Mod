"""Contracts for the Deep Ocean bone structures: Sunken Bone Ruin and Leviathan Grave."""
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
JAVA = ROOT / "src/main/java/com/Momik/usless_mobs"
DATA = ROOT / "src/main/resources/data/usless_mobs"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def load(path: Path):
    return json.loads(read(path))


def test_structures_and_pieces_are_registered():
    registry = read(JAVA / "worldgen/ModStructures.java")
    for token in (
        'register("sunken_bone_ruin"', "SunkenBoneRuinStructure.CODEC", "SunkenBoneRuinPiece::new",
        'register("leviathan_grave"', "LeviathanGraveStructure.CODEC", "LeviathanGravePiece::new",
        "SUNKEN_BONE_RUIN_KEY", "LEVIATHAN_GRAVE_KEY",
    ):
        assert token in registry


def test_structures_target_only_their_umr_biome():
    ruin = load(DATA / "worldgen/structure/sunken_bone_ruin.json")
    grave = load(DATA / "worldgen/structure/leviathan_grave.json")
    assert ruin["biomes"] == "#usless_mobs:has_structure/sunken_bone_ruin"
    assert ruin["step"] == "surface_structures"
    assert grave["biomes"] == "#usless_mobs:has_structure/leviathan_grave"
    assert grave["step"] == "underground_structures"
    assert load(DATA / "tags/worldgen/biome/has_structure/sunken_bone_ruin.json")["values"] == [
        "usless_mobs:deep_ocean"]
    assert load(DATA / "tags/worldgen/biome/has_structure/leviathan_grave.json")["values"] == [
        "usless_mobs:big_underwater_cave"]


def test_rarity_is_spread_and_ruins_keep_away_from_the_whale_ruin():
    ruins = load(DATA / "worldgen/structure_set/sunken_bone_ruins.json")["placement"]
    graves = load(DATA / "worldgen/structure_set/leviathan_graves.json")["placement"]
    for placement in (ruins, graves):
        assert placement["type"] == "minecraft:random_spread"
        assert placement["spacing"] > placement["separation"] >= 8
    assert ruins["exclusion_zone"]["other_set"] == "usless_mobs:ancient_whale_ruins"
    salts = {ruins["salt"], graves["salt"],
             load(DATA / "worldgen/structure_set/ancient_whale_ruins.json")["placement"]["salt"]}
    assert len(salts) == 3


def test_pieces_rest_on_the_floor_stay_flooded_and_clip_to_the_chunk():
    ruin = read(JAVA / "worldgen/SunkenBoneRuinPiece.java")
    grave = read(JAVA / "worldgen/LeviathanGravePiece.java")
    assert "Heightmap.Types.OCEAN_FLOOR_WG" in ruin
    assert "UnderwaterStates.bone" in ruin and "Blocks.SUSPICIOUS_SAND" in ruin
    assert "CHEST_LOOT" in ruin and "Blocks.SEA_PICKLE" in read(JAVA / "worldgen/UnderwaterStates.java")
    assert "Blocks.KELP" in ruin and "Blocks.GOLD_BLOCK" in ruin
    # Leviathan: carved water chamber, sealed shell, deterministic floor for every chunk.
    assert "Blocks.WATER" in grave and "needsSeal" in grave and "FluidTags.LAVA" in grave
    assert "floorAt(" in grave and "buildSkull" in grave and "traceRib" in grave
    assert "Blocks.CALCITE" in grave and "Blocks.POINTED_DRIPSTONE" in read(JAVA / "worldgen/UnderwaterStates.java")
    for source in (ruin, grave):
        assert "chunkBox.isInside" in source
        # concurrency: no mutable state on the shared piece
        assert "private final class Builder" in source
        assert "RandomSource.create(seed" in source


def test_leviathan_length_and_chamber_stay_below_the_sea_floor():
    structure = read(JAVA / "worldgen/LeviathanGraveStructure.java")
    assert "MIN_LENGTH = 32" in structure and "MAX_LENGTH = 60" in structure
    assert "oceanFloor - roof - 14" in structure
    assert "context.validBiome().test" in structure


def test_giant_glow_squid_is_spawned_lazily_by_id():
    spawner = read(JAVA / "worldgen/StructureResidentSpawner.java")
    grave = read(JAVA / "worldgen/LeviathanGravePiece.java")
    assert '"giant_glow_squid"' in spawner
    assert "EntityType.byString" in spawner
    assert "setPersistenceRequired" in spawner
    assert "StructureResidentSpawner.GIANT_GLOW_SQUID" in grave


def test_bone_ruin_gold_wakes_the_giant_squid():
    handler = read(JAVA / "event/WhaleRuinEncounterHandler.java")
    assert "ANCIENT_WHALE_RUIN_KEY" in handler
    assert "SUNKEN_BONE_RUIN_KEY" in handler


def test_loot_tables_exist_and_use_only_core_items():
    tables = [
        DATA / "loot_tables/chests/sunken_bone_ruin.json",
        DATA / "loot_tables/archaeology/sunken_bone_ruin.json",
        DATA / "loot_tables/archaeology/leviathan_grave.json",
    ]
    repath_markers = ("celestial_", "void_", "living_", "true_", "king_slime", "schleimkern", "corrupt")
    for table in tables:
        data = load(table)
        for pool in data["pools"]:
            for entry in pool["entries"]:
                name = entry.get("name", "")
                if name.startswith("usless_mobs:"):
                    assert not any(m in name for m in repath_markers), name
