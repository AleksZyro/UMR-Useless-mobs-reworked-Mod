# UMR – aktive Projekt-Wahrheit

Neu geschrieben am 27. November 2026. Kurz halten (unter 300 Zeilen): Hier steht nur der **aktuelle** Stand. Arbeitsschritte und Status der Mobs stehen in [UMR_BLOCKBENCH_NEUAUFBAU_PLAN.md](UMR_BLOCKBENCH_NEUAUFBAU_PLAN.md), nicht hier.

Das vollständige bisherige Journal (2529 Zeilen, Juni bis November 2026) liegt unverändert unter [archive/2026-q4/UMR_ACTIVE_PROJECT_STATE_JOURNAL_bis_2026-11-27.md](archive/2026-q4/UMR_ACTIVE_PROJECT_STATE_JOURNAL_bis_2026-11-27.md). Belege und Kandidaten von dort liegen ausserhalb des Repos in `Desktop\Projekte\UMR-Archiv\2026-11-27\` (siehe `MANIFEST.csv`).

## Vor jeder Arbeit

```powershell
python tools/verify_umr_project_truth.py
git branch --show-current
git status --short
```

- Kanonischer Worktree: `slime/.worktrees/corrupted-silverfish-v3`, Branch `feature/corrupted-silverfish-v3`.
- Version: Minecraft 1.20.1, Forge 47.4.16, GeckoLib 4.8.4, Curios 5.10.0.
- Uncommittete Arbeit nie zurücksetzen oder überschreiben. Verworfenes wird archiviert, nicht gelöscht.
- Den Minecraft-Client nicht ohne Rückfrage bei Andrin starten, neu laden oder schliessen (Regel «Noch nicht neu starten» aus dem Oktober).

## Richtung

- Ab 27.11.2026 gilt: Runtime-Modelle sind nur noch **Blockbench-Cuboid-Modelle** (GeckoLib) oder Java-JSON. Das löst die frühere Tripo-Mesh-Pipeline-Entscheidung ab. Details und Styleguide im Plan.
- Neue Tripo-, Mesh- oder Bild-zu-3D-Kandidaten werden nicht mehr erzeugt.

## Aktiver Corrupted Silverfish

- Renderer: `CorruptedSilverfishRenderer.createRenderer` liefert `CorruptedSilverfishCuboidRenderer` (GeckoLib-Cuboid).
- Aktiv: Animation V08, Geometrie V07, Textur `silverfish_v06.png`. Prüfer-Signatur: 23 Bones, 69 Cubes, 414 Quads, 828 Dreiecke, Textur 256 × 128, Scale 0,90, Death 44 Ticks.
- Menschlich freigegeben (Belege im Archiv-Journal): Augen V06 («So passt es»), Rückenformation A, Biss («Der Biss passt»), Death-Endpose von A («Passt so»). Keine Freigabe für ganze Form im Client.
- Geschützter Altvertrag: Das frühere Tripo-Mesh (8 Bones, 0 Cubes, 7 Mesh-Regionen, 101,723 Dreiecke, 4096 × 4096 Textur) bleibt als Ressource erhalten und wird vom Prüfer als `legacy_preserved` kontrolliert. Entfernen erst in Phase 5 des Plans zusammen mit Prüfer und Tests.

## Übrige Mobs (Laufzeit heute, Stand 27.11.2026 abends)

Alle übrigen Mobs laufen als **Blockbench-Cuboid-Modelle (GeckoLib)** aus dem Toolkit `tools/blockbench/` (ein Modul pro Mob unter `tools/blockbench/mobs/`, Build mit `python tools/blockbench/build_mob.py <id> --install`). Texturen: HD-Dichte 2 mit Codex-Materialstudie (`Modelle/Blockbench/<id>/material/`), auf 32 Farben quantisiert, binäres Alpha, optional Glowmask.

- `BlockbenchMobRenderer` (Massstab, Schatten in `ClientModEvents`): living_boss 2,0 · frost_stray · coral_drowned · octopus · witch_boss · helping_allay · living_squid 0,7 · giant_squid 1,6 · living_glow_squid · living_polar_bear · living_axolotl · living_ocelot · living_bat · rooted_husk.
- Eigene GeckoLib-Renderer mit denselben Toolkit-Assets: web_cave_spider (0,7), void_reaper, soul_endermite, king_schleim (Krone verbatim, UV auf normierter Ecke 60/64..1 für `KingSlimeCrownUv`), celestial_slime.
- Vanilla-Slime-Renderer: blauer_schleim, ender_schleim.

Pflichtprüfungen nach jedem Mob-Build: Gate (`asset_gate.py`, läuft im Build), `python tools/blockbench/audit_rest_offsets.py` (Clips dürfen die Ruherotation nicht doppelt enthalten, GeckoLib addiert sie; Module mit vollen Posen setzen `clips_absolute`), `python tools/blockbench/audit_clip_timing.py` (jede Spur endet am Clipende; der Build normalisiert kurze Zyklen automatisch), danach Client-QA `tools/visual_qa/run-blockbench-qa-batch.ps1`.

Bekannte rote Tests (nicht durch die Blockbench-Modelle verursacht, Bereinigung in Phase 5): alte Tripo-/Pilot-Pipelines (Ozelot-/Husk-Authoring, Pose-Replay, offizieller Export, UMR-Studio), deren Quelldateien im Archiv liegen; 5 scipy-Importfehler; `test_giant_squid_boss` (alter Exact-Mesh-Vertrag). Offen zur Entscheidung durch Andrin: `test_approved_slime_textures` schützt die freigegebene Schleim-Pixelart in `Grafiken/entity`, die Laufzeittexturen sind inzwischen HD.

Entwicklungs-Pilotrenderer (`GeckoIdlePilotRenderer`, `GeckoHuskPilotRenderer`, `BackgroundVisualQa`) sind nur ausserhalb von Production und mit `umr.qa.*`-Properties aktiv. Sie fallen mit dem Ersatz von Ozelot und Husk weg.

## Offene technische Punkte

- Ignorierte Ordner im Worktree: `run` 1,6 GB, `bin`, `tmp`, `.codex-tmp`, `quality-packs`.
- Git meldet viele unerreichbare lose Objekte; `git gc` bei Gelegenheit.
