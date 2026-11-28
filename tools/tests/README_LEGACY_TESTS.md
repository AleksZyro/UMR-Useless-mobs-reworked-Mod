# Altlasten-Tests (Phase 5)

Am 28.11.2026 wurde die ersetzte Tripo-Pipeline entfernt (Commit `f0ef134`). Die Mobs laufen seither über die Blockbench-Modelle (`BlockbenchMobRenderer`).

Entfernt wurden:
- der Exact-Mesh-Renderer
- das Weighted-Rig
- die custom3d-Meshes und -Texturen
- die Gecko-Pilot-Renderer
- die alten Renderer der einzelnen Mobs

Die Mod-JAR schrumpfte dadurch von 116 MB auf 25,7 MB.

Die Tests in `legacy_pipeline_tests.txt` prüfen diesen entfernten Code oder Belegdateien, die nicht mehr vorhanden sind:
- Pilot-Aufnahmen vom 03.09.2026
- Blockbench-Exportkandidaten in `Modelle/Exports`
- Silberfisch-Belege in `output/` und `docs/research`

Diese Belege wurden am 27.11.2026 ins UMR-Archiv ausgelagert. Das Archiv wurde am 28.11.2026 auf Andrins Anweisung gelöscht.

`conftest.py` überspringt diese Tests mit einem sichtbaren Grund, damit sie nicht als scheinbare Regression erscheinen. Module, die sich nicht mehr importieren lassen, stehen in `collect_ignore`.

Gemischte Testdateien, die auch aktuelle Spielregeln prüfen, wurden auf den heutigen Stand gebracht. Die Spielregeln selbst laufen weiter:
- Wächter-Telegraph
- Netzwurf der Spinne
- Gegenstände von Allay und Oktopus
- Client-Registrierung

Wiederherstellen: Eine Zeile in `legacy_pipeline_tests.txt` entfernen und den Code aus `git show f0ef134^:<pfad>` zurückholen.
