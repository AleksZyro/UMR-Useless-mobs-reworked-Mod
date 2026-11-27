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

## Übrige Mobs (Laufzeit heute)

Alle folgenden Mobs laufen noch als Tripo-Mesh mit eigenem Mesh-Renderer und 4096-px-Textur (0 Cubes). Sie werden laut Plan einzeln durch Blockbench-Modelle ersetzt.

| Mob | Laufzeit-Dreiecke | Rig |
|---|---|---|
| frost_stray | 98’103 | Weighted-Rig |
| coral_drowned | 102’563 | Weighted-Rig, segmentiert |
| living_axolotl | 98’535 | Weighted-Rig, 24 Bones |
| living_polar_bear | 84’682 | ungewichtete Regionen |
| living_ocelot, rooted_husk, helping_allay | siehe `*.report.json` | Weighted-Rig |
| living_squid, living_glow_squid, giant_squid, octopus, living_bat, witch_boss, living_boss | siehe `*.report.json` | Tripo-Mesh |

**Blockbench-Cuboid (neu):** web_cave_spider (Pilot, 27.11.2026; 25 Bones, 24 Cubes, 64 px, Glowmask, Massstab 0,7). Client-QA: `tools/visual_qa/run-blockbench-mob-qa.ps1 -Mob <id>`.

GeckoLib: void_reaper, soul_endermite, king_schleim, celestial_slime. Vanilla-Slime-Renderer: blauer_schleim, ender_schleim.

Entwicklungs-Pilotrenderer (`GeckoIdlePilotRenderer`, `GeckoHuskPilotRenderer`, `BackgroundVisualQa`) sind nur ausserhalb von Production und mit `umr.qa.*`-Properties aktiv. Sie fallen mit dem Ersatz von Ozelot und Husk weg.

## Offene technische Punkte

- Ignorierte Ordner im Worktree: `run` 1,6 GB, `bin`, `tmp`, `.codex-tmp`, `quality-packs`.
- Git meldet viele unerreichbare lose Objekte; `git gc` bei Gelegenheit.
