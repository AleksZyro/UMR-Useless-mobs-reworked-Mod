# Base-UMR-Mob-Audit

Mobs: 22 · Pass: 208 · Review: 78 · Fail: 0

`review` bedeutet, dass eine echte Client- oder Gameplay-Abnahme fehlt; es ist kein automatischer Fehler.

Dieser Bericht prüft ausschliesslich Basis-UMR. Further-Endgame-Rüstungen, Kronen, Altäre, Quests und Arena-Dimensionen sind bewusst pausiert.

Verifizierte Basis: `UMR_PROJECT_TRUTH_PASS` · 90 fokussierte Basis-UMR-, Mob-Qualitäts- und Release-Vertragstests · `SLIME_EQUIPMENT_SIM_PASS`.

Balancing-Evidenz: `Modelle/Exports/model_qa/slime_equipment_distribution.json`.

## blauer_schleim

Track: `slime` · Rolle: `hostile`

- **registry: PASS** — src/main/java/com/Momik/usless_mobs/registry/ModEntities.java
- **renderer: PASS** — src/main/java/com/Momik/usless_mobs/client/ClientModEvents.java
- **attributes: PASS** — src/main/java/com/Momik/usless_mobs/event/CommonModEvents.java
- **localization: PASS** — src/main/resources/assets/usless_mobs/lang/de_de.json; src/main/resources/assets/usless_mobs/lang/en_us.json
- **spawn_egg: PASS** — src/main/resources/assets/usless_mobs/models/item/blauer_schleim_spawn_egg.json
- **dimensions: PASS** — width=2.04 height=2.04
- **model: PASS** — src/main/java/com/Momik/usless_mobs/client/ClientModEvents.java; vanilla/inherited model
- **texture: REVIEW** — real-client UV and material review required
- **animation: PASS** — src/main/java/com/Momik/usless_mobs/entity/BlueSlimeEntity.java
- **combat: PASS** — src/main/java/com/Momik/usless_mobs/entity/BlueSlimeEntity.java
- **sounds: PASS** — src/main/java/com/Momik/usless_mobs/entity/BlueSlimeEntity.java
- **drops: PASS** — src/main/java/com/Momik/usless_mobs/entity/BlueSlimeEntity.java
- **performance: PASS** — src/main/java/com/Momik/usless_mobs/client/ClientModEvents.java

## king_schleim

Track: `slime` · Rolle: `boss_candidate`

- **registry: PASS** — src/main/java/com/Momik/usless_mobs/registry/ModEntities.java
- **renderer: PASS** — src/main/java/com/Momik/usless_mobs/client/ClientModEvents.java
- **attributes: PASS** — src/main/java/com/Momik/usless_mobs/event/CommonModEvents.java
- **localization: PASS** — src/main/resources/assets/usless_mobs/lang/de_de.json; src/main/resources/assets/usless_mobs/lang/en_us.json
- **spawn_egg: PASS** — src/main/resources/assets/usless_mobs/models/item/king_schleim_spawn_egg.json
- **dimensions: PASS** — width=2.04 height=2.04
- **model: REVIEW** — real-client silhouette and orientation review required
- **texture: REVIEW** — real-client UV and material review required
- **animation: REVIEW** — real-client motion review required
- **combat: PASS** — src/main/java/com/Momik/usless_mobs/entity/KingSlimeEntity.java
- **sounds: PASS** — src/main/java/com/Momik/usless_mobs/entity/KingSlimeEntity.java
- **drops: PASS** — src/main/java/com/Momik/usless_mobs/entity/KingSlimeEntity.java
- **performance: REVIEW** — client render and server tick budget review required

## ender_schleim

Track: `slime` · Rolle: `hostile`

- **registry: PASS** — src/main/java/com/Momik/usless_mobs/registry/ModEntities.java
- **renderer: PASS** — src/main/java/com/Momik/usless_mobs/client/ClientModEvents.java
- **attributes: PASS** — src/main/java/com/Momik/usless_mobs/event/CommonModEvents.java
- **localization: PASS** — src/main/resources/assets/usless_mobs/lang/de_de.json; src/main/resources/assets/usless_mobs/lang/en_us.json
- **spawn_egg: PASS** — src/main/resources/assets/usless_mobs/models/item/ender_schleim_spawn_egg.json
- **dimensions: PASS** — width=2.04 height=2.04
- **model: PASS** — src/main/java/com/Momik/usless_mobs/client/ClientModEvents.java; vanilla/inherited model
- **texture: REVIEW** — real-client UV and material review required
- **animation: PASS** — src/main/java/com/Momik/usless_mobs/entity/EnderSlimeEntity.java
- **combat: PASS** — src/main/java/com/Momik/usless_mobs/entity/EnderSlimeEntity.java
- **sounds: PASS** — src/main/java/com/Momik/usless_mobs/entity/EnderSlimeEntity.java
- **drops: PASS** — src/main/java/com/Momik/usless_mobs/entity/EnderSlimeEntity.java
- **performance: PASS** — src/main/java/com/Momik/usless_mobs/client/ClientModEvents.java

## celestial_slime

Track: `slime` · Rolle: `hostile`

- **registry: PASS** — src/main/java/com/Momik/usless_mobs/registry/ModEntities.java
- **renderer: PASS** — src/main/java/com/Momik/usless_mobs/client/ClientModEvents.java
- **attributes: PASS** — src/main/java/com/Momik/usless_mobs/event/CommonModEvents.java
- **localization: PASS** — src/main/resources/assets/usless_mobs/lang/de_de.json; src/main/resources/assets/usless_mobs/lang/en_us.json
- **spawn_egg: PASS** — src/main/resources/assets/usless_mobs/models/item/celestial_slime_spawn_egg.json
- **dimensions: PASS** — width=2.04 height=2.04
- **model: REVIEW** — real-client silhouette and orientation review required
- **texture: REVIEW** — real-client UV and material review required
- **animation: REVIEW** — real-client motion review required
- **combat: PASS** — src/main/java/com/Momik/usless_mobs/entity/CelestialSlimeEntity.java
- **sounds: PASS** — src/main/java/com/Momik/usless_mobs/entity/CelestialSlimeEntity.java
- **drops: PASS** — src/main/java/com/Momik/usless_mobs/entity/CelestialSlimeEntity.java
- **performance: REVIEW** — client render and server tick budget review required

## corrupted_silverfish

Track: `endermite` · Rolle: `hostile`

- **registry: PASS** — src/main/java/com/Momik/usless_mobs/registry/ModEntities.java
- **renderer: PASS** — src/main/java/com/Momik/usless_mobs/client/ClientModEvents.java
- **attributes: PASS** — src/main/java/com/Momik/usless_mobs/event/CommonModEvents.java
- **localization: PASS** — src/main/resources/assets/usless_mobs/lang/de_de.json; src/main/resources/assets/usless_mobs/lang/en_us.json
- **spawn_egg: PASS** — src/main/mobs/endermite/resources/assets/usless_mobs/models/item/corrupted_silverfish_spawn_egg.json
- **dimensions: PASS** — width=1.1 height=0.92
- **model: REVIEW** — real-client silhouette and orientation review required
- **texture: REVIEW** — real-client UV and material review required
- **animation: REVIEW** — real-client motion review required
- **combat: PASS** — src/main/mobs/endermite/java/net/mysith/silverfish/CorruptedSilverfishEntity.java
- **sounds: PASS** — src/main/mobs/endermite/java/net/mysith/silverfish/CorruptedSilverfishEntity.java
- **drops: PASS** — src/main/mobs/endermite/java/net/mysith/silverfish/CorruptedSilverfishEntity.java
- **performance: REVIEW** — client render and server tick budget review required

## living_boss

Track: `boss_candidate` · Rolle: `boss_candidate`

- **registry: PASS** — src/main/java/com/Momik/usless_mobs/registry/ModEntities.java
- **renderer: PASS** — src/main/java/com/Momik/usless_mobs/client/ClientModEvents.java
- **attributes: PASS** — src/main/java/com/Momik/usless_mobs/event/CommonModEvents.java
- **localization: PASS** — src/main/resources/assets/usless_mobs/lang/de_de.json; src/main/resources/assets/usless_mobs/lang/en_us.json
- **spawn_egg: PASS** — src/main/resources/assets/usless_mobs/models/item/living_boss_spawn_egg.json
- **dimensions: PASS** — width=3.7 height=2.95
- **model: REVIEW** — real-client silhouette and orientation review required
- **texture: REVIEW** — real-client UV and material review required
- **animation: PASS** — real-client motion review required
- **combat: PASS** — src/main/java/com/Momik/usless_mobs/entity/LivingBossEntity.java
- **sounds: PASS** — src/main/java/com/Momik/usless_mobs/entity/LivingBossEntity.java
- **drops: PASS** — src/main/java/com/Momik/usless_mobs/entity/LivingBossEntity.java
- **performance: REVIEW** — client render and server tick budget review required

## frost_stray

Track: `land` · Rolle: `hostile`

- **registry: PASS** — src/main/java/com/Momik/usless_mobs/registry/ModEntities.java
- **renderer: PASS** — src/main/java/com/Momik/usless_mobs/client/ClientModEvents.java
- **attributes: PASS** — src/main/java/com/Momik/usless_mobs/event/CommonModEvents.java
- **localization: PASS** — src/main/resources/assets/usless_mobs/lang/de_de.json; src/main/resources/assets/usless_mobs/lang/en_us.json
- **spawn_egg: PASS** — src/main/resources/assets/usless_mobs/models/item/frost_stray_spawn_egg.json
- **dimensions: PASS** — width=1.1 height=1.95
- **model: REVIEW** — real-client silhouette and orientation review required
- **texture: REVIEW** — real-client UV and material review required
- **animation: PASS** — real-client motion review required
- **combat: PASS** — src/main/java/com/Momik/usless_mobs/entity/FrostStrayEntity.java
- **sounds: PASS** — src/main/java/com/Momik/usless_mobs/entity/FrostStrayEntity.java
- **drops: PASS** — src/main/java/com/Momik/usless_mobs/entity/FrostStrayEntity.java
- **performance: REVIEW** — client render and server tick budget review required

## web_cave_spider

Track: `land` · Rolle: `hostile`

- **registry: PASS** — src/main/java/com/Momik/usless_mobs/registry/ModEntities.java
- **renderer: PASS** — src/main/java/com/Momik/usless_mobs/client/ClientModEvents.java
- **attributes: PASS** — src/main/java/com/Momik/usless_mobs/event/CommonModEvents.java
- **localization: PASS** — src/main/resources/assets/usless_mobs/lang/de_de.json; src/main/resources/assets/usless_mobs/lang/en_us.json
- **spawn_egg: PASS** — src/main/resources/assets/usless_mobs/models/item/web_cave_spider_spawn_egg.json
- **dimensions: PASS** — width=1.3 height=0.56
- **model: REVIEW** — real-client silhouette and orientation review required
- **texture: REVIEW** — real-client UV and material review required
- **animation: PASS** — real-client motion review required
- **combat: PASS** — src/main/java/com/Momik/usless_mobs/entity/WebCaveSpiderEntity.java
- **sounds: PASS** — src/main/java/com/Momik/usless_mobs/entity/WebCaveSpiderEntity.java
- **drops: PASS** — src/main/java/com/Momik/usless_mobs/entity/WebCaveSpiderEntity.java
- **performance: REVIEW** — client render and server tick budget review required

## coral_drowned

Track: `water` · Rolle: `hostile`

- **registry: PASS** — src/main/java/com/Momik/usless_mobs/registry/ModEntities.java
- **renderer: PASS** — src/main/java/com/Momik/usless_mobs/client/ClientModEvents.java
- **attributes: PASS** — src/main/java/com/Momik/usless_mobs/event/CommonModEvents.java
- **localization: PASS** — src/main/resources/assets/usless_mobs/lang/de_de.json; src/main/resources/assets/usless_mobs/lang/en_us.json
- **spawn_egg: PASS** — src/main/resources/assets/usless_mobs/models/item/coral_drowned_spawn_egg.json
- **dimensions: PASS** — width=1.4 height=1.95
- **model: REVIEW** — real-client silhouette and orientation review required
- **texture: REVIEW** — real-client UV and material review required
- **animation: PASS** — real-client motion review required
- **combat: PASS** — src/main/java/com/Momik/usless_mobs/entity/CoralDrownedEntity.java
- **sounds: PASS** — src/main/java/com/Momik/usless_mobs/entity/CoralDrownedEntity.java
- **drops: PASS** — src/main/java/com/Momik/usless_mobs/entity/CoralDrownedEntity.java
- **performance: REVIEW** — client render and server tick budget review required

## octopus

Track: `water` · Rolle: `hostile`

- **registry: PASS** — src/main/java/com/Momik/usless_mobs/registry/ModEntities.java
- **renderer: PASS** — src/main/java/com/Momik/usless_mobs/client/ClientModEvents.java
- **attributes: PASS** — src/main/java/com/Momik/usless_mobs/event/CommonModEvents.java
- **localization: PASS** — src/main/resources/assets/usless_mobs/lang/de_de.json; src/main/resources/assets/usless_mobs/lang/en_us.json
- **spawn_egg: PASS** — src/main/resources/assets/usless_mobs/models/item/octopus_spawn_egg.json
- **dimensions: PASS** — width=1.5 height=1.4
- **model: REVIEW** — real-client silhouette and orientation review required
- **texture: REVIEW** — real-client UV and material review required
- **animation: PASS** — real-client motion review required
- **combat: PASS** — src/main/java/com/Momik/usless_mobs/entity/OctopusEntity.java
- **sounds: PASS** — src/main/java/com/Momik/usless_mobs/entity/OctopusEntity.java
- **drops: PASS** — src/main/java/com/Momik/usless_mobs/entity/OctopusEntity.java
- **performance: REVIEW** — client render and server tick budget review required

## witch_boss

Track: `boss_candidate` · Rolle: `boss_candidate`

- **registry: PASS** — src/main/java/com/Momik/usless_mobs/registry/ModEntities.java
- **renderer: PASS** — src/main/java/com/Momik/usless_mobs/client/ClientModEvents.java
- **attributes: PASS** — src/main/java/com/Momik/usless_mobs/event/CommonModEvents.java
- **localization: PASS** — src/main/resources/assets/usless_mobs/lang/de_de.json; src/main/resources/assets/usless_mobs/lang/en_us.json
- **spawn_egg: PASS** — src/main/resources/assets/usless_mobs/models/item/witch_boss_spawn_egg.json
- **dimensions: PASS** — width=1.15 height=1.95
- **model: REVIEW** — real-client silhouette and orientation review required
- **texture: REVIEW** — real-client UV and material review required
- **animation: PASS** — real-client motion review required
- **combat: PASS** — src/main/java/com/Momik/usless_mobs/entity/WitchBossEntity.java
- **sounds: PASS** — src/main/java/com/Momik/usless_mobs/entity/WitchBossEntity.java
- **drops: PASS** — src/main/java/com/Momik/usless_mobs/entity/WitchBossEntity.java
- **performance: REVIEW** — client render and server tick budget review required

## helping_allay

Track: `utility` · Rolle: `utility`

- **registry: PASS** — src/main/java/com/Momik/usless_mobs/registry/ModEntities.java
- **renderer: PASS** — src/main/java/com/Momik/usless_mobs/client/ClientModEvents.java
- **attributes: PASS** — src/main/java/com/Momik/usless_mobs/event/CommonModEvents.java
- **localization: PASS** — src/main/resources/assets/usless_mobs/lang/de_de.json; src/main/resources/assets/usless_mobs/lang/en_us.json
- **spawn_egg: PASS** — src/main/resources/assets/usless_mobs/models/item/helping_allay_spawn_egg.json
- **dimensions: PASS** — width=0.95 height=0.9
- **model: REVIEW** — real-client silhouette and orientation review required
- **texture: REVIEW** — real-client UV and material review required
- **animation: PASS** — real-client motion review required
- **combat: REVIEW** — no explicit combat token found
- **sounds: PASS** — src/main/java/com/Momik/usless_mobs/entity/HelpingAllayEntity.java
- **drops: REVIEW** — no explicit drop token found
- **performance: REVIEW** — client render and server tick budget review required

## living_squid

Track: `water` · Rolle: `passive`

- **registry: PASS** — src/main/java/com/Momik/usless_mobs/registry/ModEntities.java
- **renderer: PASS** — src/main/java/com/Momik/usless_mobs/client/ClientModEvents.java
- **attributes: PASS** — src/main/java/com/Momik/usless_mobs/event/CommonModEvents.java
- **localization: PASS** — src/main/resources/assets/usless_mobs/lang/de_de.json; src/main/resources/assets/usless_mobs/lang/en_us.json
- **spawn_egg: PASS** — src/main/resources/assets/usless_mobs/models/item/living_squid_spawn_egg.json
- **dimensions: PASS** — width=2.6 height=1.3
- **model: REVIEW** — real-client silhouette and orientation review required
- **texture: REVIEW** — real-client UV and material review required
- **animation: PASS** — real-client motion review required
- **combat: REVIEW** — no explicit combat token found
- **sounds: REVIEW** — no explicit sound token found
- **drops: PASS** — src/main/java/com/Momik/usless_mobs/entity/LivingSquidEntity.java
- **performance: REVIEW** — client render and server tick budget review required

## giant_squid

Track: `boss_candidate` · Rolle: `boss_candidate`

- **registry: PASS** — src/main/java/com/Momik/usless_mobs/registry/ModEntities.java
- **renderer: PASS** — src/main/java/com/Momik/usless_mobs/client/ClientModEvents.java
- **attributes: PASS** — src/main/java/com/Momik/usless_mobs/event/CommonModEvents.java
- **localization: PASS** — src/main/resources/assets/usless_mobs/lang/de_de.json; src/main/resources/assets/usless_mobs/lang/en_us.json
- **spawn_egg: PASS** — src/main/resources/assets/usless_mobs/models/item/giant_squid_spawn_egg.json
- **dimensions: PASS** — width=5.8 height=3.2
- **model: PASS** — src/main/java/com/Momik/usless_mobs/client/ClientModEvents.java; vanilla/inherited model
- **texture: PASS** — 
- **animation: PASS** — src/main/java/com/Momik/usless_mobs/entity/GiantSquidEntity.java
- **combat: PASS** — src/main/java/com/Momik/usless_mobs/entity/GiantSquidEntity.java
- **sounds: PASS** — src/main/java/com/Momik/usless_mobs/entity/GiantSquidEntity.java
- **drops: PASS** — src/main/java/com/Momik/usless_mobs/entity/GiantSquidEntity.java
- **performance: PASS** — src/main/java/com/Momik/usless_mobs/client/ClientModEvents.java

## living_glow_squid

Track: `water` · Rolle: `passive`

- **registry: PASS** — src/main/java/com/Momik/usless_mobs/registry/ModEntities.java
- **renderer: PASS** — src/main/java/com/Momik/usless_mobs/client/ClientModEvents.java
- **attributes: PASS** — src/main/java/com/Momik/usless_mobs/event/CommonModEvents.java
- **localization: PASS** — src/main/resources/assets/usless_mobs/lang/de_de.json; src/main/resources/assets/usless_mobs/lang/en_us.json
- **spawn_egg: PASS** — src/main/resources/assets/usless_mobs/models/item/living_glow_squid_spawn_egg.json
- **dimensions: PASS** — width=1.45 height=1.8
- **model: REVIEW** — real-client silhouette and orientation review required
- **texture: REVIEW** — real-client UV and material review required
- **animation: PASS** — real-client motion review required
- **combat: REVIEW** — no explicit combat token found
- **sounds: REVIEW** — no explicit sound token found
- **drops: PASS** — src/main/java/com/Momik/usless_mobs/entity/LivingGlowSquidEntity.java
- **performance: REVIEW** — client render and server tick budget review required

## living_polar_bear

Track: `land` · Rolle: `passive`

- **registry: PASS** — src/main/java/com/Momik/usless_mobs/registry/ModEntities.java
- **renderer: PASS** — src/main/java/com/Momik/usless_mobs/client/ClientModEvents.java
- **attributes: PASS** — src/main/java/com/Momik/usless_mobs/event/CommonModEvents.java
- **localization: PASS** — src/main/resources/assets/usless_mobs/lang/de_de.json; src/main/resources/assets/usless_mobs/lang/en_us.json
- **spawn_egg: PASS** — src/main/resources/assets/usless_mobs/models/item/living_polar_bear_spawn_egg.json
- **dimensions: PASS** — width=1.9 height=1.4
- **model: REVIEW** — real-client silhouette and orientation review required
- **texture: REVIEW** — real-client UV and material review required
- **animation: PASS** — real-client motion review required
- **combat: REVIEW** — no explicit combat token found
- **sounds: PASS** — src/main/java/com/Momik/usless_mobs/entity/LivingPolarBearEntity.java
- **drops: REVIEW** — no explicit drop token found
- **performance: REVIEW** — client render and server tick budget review required

## living_axolotl

Track: `water` · Rolle: `passive`

- **registry: PASS** — src/main/java/com/Momik/usless_mobs/registry/ModEntities.java
- **renderer: PASS** — src/main/java/com/Momik/usless_mobs/client/ClientModEvents.java
- **attributes: PASS** — src/main/java/com/Momik/usless_mobs/event/CommonModEvents.java
- **localization: PASS** — src/main/resources/assets/usless_mobs/lang/de_de.json; src/main/resources/assets/usless_mobs/lang/en_us.json
- **spawn_egg: PASS** — src/main/resources/assets/usless_mobs/models/item/living_axolotl_spawn_egg.json
- **dimensions: PASS** — width=1.35 height=0.65
- **model: REVIEW** — real-client silhouette and orientation review required
- **texture: REVIEW** — real-client UV and material review required
- **animation: PASS** — real-client motion review required
- **combat: REVIEW** — no explicit combat token found
- **sounds: REVIEW** — no explicit sound token found
- **drops: REVIEW** — no explicit drop token found
- **performance: REVIEW** — client render and server tick budget review required

## living_ocelot

Track: `land` · Rolle: `passive`

- **registry: PASS** — src/main/java/com/Momik/usless_mobs/registry/ModEntities.java
- **renderer: PASS** — src/main/java/com/Momik/usless_mobs/client/ClientModEvents.java
- **attributes: PASS** — src/main/java/com/Momik/usless_mobs/event/CommonModEvents.java
- **localization: PASS** — src/main/resources/assets/usless_mobs/lang/de_de.json; src/main/resources/assets/usless_mobs/lang/en_us.json
- **spawn_egg: PASS** — src/main/resources/assets/usless_mobs/models/item/living_ocelot_spawn_egg.json
- **dimensions: PASS** — width=1.45 height=0.9
- **model: REVIEW** — real-client silhouette and orientation review required
- **texture: REVIEW** — real-client UV and material review required
- **animation: PASS** — real-client motion review required
- **combat: REVIEW** — no explicit combat token found
- **sounds: REVIEW** — no explicit sound token found
- **drops: REVIEW** — no explicit drop token found
- **performance: REVIEW** — client render and server tick budget review required

## living_bat

Track: `land` · Rolle: `passive`

- **registry: PASS** — src/main/java/com/Momik/usless_mobs/registry/ModEntities.java
- **renderer: PASS** — src/main/java/com/Momik/usless_mobs/client/ClientModEvents.java
- **attributes: PASS** — src/main/java/com/Momik/usless_mobs/event/CommonModEvents.java
- **localization: PASS** — src/main/resources/assets/usless_mobs/lang/de_de.json; src/main/resources/assets/usless_mobs/lang/en_us.json
- **spawn_egg: PASS** — src/main/resources/assets/usless_mobs/models/item/living_bat_spawn_egg.json
- **dimensions: PASS** — width=0.9 height=0.65
- **model: REVIEW** — real-client silhouette and orientation review required
- **texture: REVIEW** — real-client UV and material review required
- **animation: PASS** — real-client motion review required
- **combat: PASS** — src/main/java/com/Momik/usless_mobs/entity/LivingBatEntity.java
- **sounds: PASS** — src/main/java/com/Momik/usless_mobs/entity/LivingBatEntity.java
- **drops: PASS** — src/main/java/com/Momik/usless_mobs/entity/LivingBatEntity.java
- **performance: REVIEW** — client render and server tick budget review required

## rooted_husk

Track: `land` · Rolle: `hostile`

- **registry: PASS** — src/main/java/com/Momik/usless_mobs/registry/ModEntities.java
- **renderer: PASS** — src/main/java/com/Momik/usless_mobs/client/ClientModEvents.java
- **attributes: PASS** — src/main/java/com/Momik/usless_mobs/event/CommonModEvents.java
- **localization: PASS** — src/main/resources/assets/usless_mobs/lang/de_de.json; src/main/resources/assets/usless_mobs/lang/en_us.json
- **spawn_egg: PASS** — src/main/resources/assets/usless_mobs/models/item/rooted_husk_spawn_egg.json
- **dimensions: PASS** — width=1.1 height=2.15
- **model: REVIEW** — real-client silhouette and orientation review required
- **texture: REVIEW** — real-client UV and material review required
- **animation: PASS** — real-client motion review required
- **combat: PASS** — src/main/java/com/Momik/usless_mobs/entity/RootedHuskEntity.java
- **sounds: PASS** — src/main/java/com/Momik/usless_mobs/entity/RootedHuskEntity.java
- **drops: PASS** — src/main/java/com/Momik/usless_mobs/entity/RootedHuskEntity.java
- **performance: REVIEW** — client render and server tick budget review required

## soul_endermite

Track: `endermite` · Rolle: `hostile`

- **registry: PASS** — src/main/mobs/endermite/java/net/mysith/registry/ModEntities.java
- **renderer: PASS** — src/main/mobs/endermite/java/net/mysith/client/ClientSetup.java
- **attributes: PASS** — src/main/mobs/endermite/java/net/mysith/event/CommonModEvents.java
- **localization: PASS** — src/main/resources/assets/usless_mobs/lang/de_de.json; src/main/resources/assets/usless_mobs/lang/en_us.json
- **spawn_egg: PASS** — src/main/resources/assets/usless_mobs/models/item/soul_endermite_spawn_egg.json
- **dimensions: PASS** — width=0.4 height=0.3
- **model: REVIEW** — real-client silhouette and orientation review required
- **texture: REVIEW** — real-client UV and material review required
- **animation: REVIEW** — real-client motion review required
- **combat: PASS** — src/main/mobs/endermite/java/net/mysith/entity/SoulEndermite.java
- **sounds: PASS** — src/main/mobs/endermite/java/net/mysith/entity/SoulEndermite.java
- **drops: PASS** — src/main/mobs/endermite/java/net/mysith/entity/SoulEndermite.java
- **performance: REVIEW** — client render and server tick budget review required

## void_reaper

Track: `boss_candidate` · Rolle: `boss_candidate`

- **registry: PASS** — src/main/mobs/endermite/java/net/mysith/registry/ModEntities.java
- **renderer: PASS** — src/main/mobs/endermite/java/net/mysith/client/ClientSetup.java
- **attributes: PASS** — src/main/mobs/endermite/java/net/mysith/event/CommonModEvents.java
- **localization: PASS** — src/main/resources/assets/usless_mobs/lang/de_de.json; src/main/resources/assets/usless_mobs/lang/en_us.json
- **spawn_egg: PASS** — ritual:void_summoner
- **dimensions: PASS** — width=0.7 height=2
- **model: REVIEW** — real-client silhouette and orientation review required
- **texture: REVIEW** — real-client UV and material review required
- **animation: REVIEW** — real-client motion review required
- **combat: PASS** — src/main/mobs/endermite/java/net/mysith/entity/VoidReaperEntity.java
- **sounds: PASS** — src/main/mobs/endermite/java/net/mysith/entity/VoidReaperEntity.java
- **drops: PASS** — src/main/mobs/endermite/java/net/mysith/entity/VoidReaperEntity.java
- **performance: REVIEW** — client render and server tick budget review required
