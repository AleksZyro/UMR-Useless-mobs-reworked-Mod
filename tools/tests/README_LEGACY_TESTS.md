# Altlasten-Tests

Am 28.11.2026 wurde die ersetzte Tripo-Pipeline aus dem Spielcode entfernt (Commit `f0ef134`):
Exact-Mesh-Renderer, Weighted-Rig, custom3d-Meshes und -Texturen, Gecko-Pilot-Renderer und die alten
Renderer der einzelnen Mobs. Die Mobs laufen seither über die Blockbench-Modelle (`BlockbenchMobRenderer`).

Am 30.11.2026 folgte auf Andrins Anweisung («entferne alle unnötigen Dateien, dazu gehören alle Tripo-Modelle»)
die vollständige Bereinigung:
- das alte Tripo-Mesh des Corrupted Silverfish (4K-Textur, `corrupted_silverfish.mesh`) aus der Mod-JAR
- alle Tripo-Exporte in `Modelle/Exports`
- die Pipeline-Werkzeuge (`tools/mob_tripo`, `tools/living_boss_tripo`, `tools/corrupted_silverfish_v3`–`v5`,
  `tools/ocelot_direct`, `tools/umr_studio`, `tools/web_cave_spider_v2`, die Tripo-Teile von `tools/armor_graphics`)
- die Gecko-Pilot-Authoring- und Audit-Skripte in `tools/visual_qa`
- alle Tests, die nur diese entfernten Teile prüften

Gemischte Testdateien behalten ihre aktuellen Spielregel-Tests (Wächter-Telegraph, Riesenkalmar-Boss,
Husk-Angriffstiming, Spawn-Eier, Silverfish-Kampf und -Tod); nur die übersprungenen Altlasten-Tests darin
wurden gelöscht.

In `legacy_pipeline_tests.txt` steht nur noch eine einzelne Parametrisierung, deren Belegdateien archiviert
wurden. `conftest.py` überspringt sie mit einem sichtbaren Grund.

Wiederherstellen: Code und Tests aus der Git-Historie holen, z. B. `git show ff7678a:<pfad>`
(Stand vor der Bereinigung).
