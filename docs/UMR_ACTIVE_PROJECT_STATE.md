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
- Das frühere Tripo-Mesh (101,723 Dreiecke, 4096 × 4096 Textur, `corrupted_silverfish.mesh/.png/.geo/.animation`) wurde am 30.11.2026 auf Andrins Anweisung entfernt; das Spiel hat es nicht mehr geladen. Der Prüfer meldet `legacy_tripo_mesh=removed` und schlägt fehl, falls es wieder als Ressource auftaucht. `CorruptedSilverfishRenderer` ist nur noch die Factory.

## Übrige Mobs (Laufzeit heute, Stand 27.11.2026 abends)

Alle übrigen Mobs laufen als **Blockbench-Cuboid-Modelle (GeckoLib)** aus dem Toolkit `tools/blockbench/` (ein Modul pro Mob unter `tools/blockbench/mobs/`, Build mit `python tools/blockbench/build_mob.py <id> --install`). Texturen: HD-Dichte 2 mit Codex-Materialstudie (`Modelle/Blockbench/<id>/material/`), auf 32 Farben quantisiert, binäres Alpha, optional Glowmask.

- `BlockbenchMobRenderer` (Massstab, Schatten in `ClientModEvents`): living_boss 2,0 · frost_stray · coral_drowned · octopus · witch_boss · helping_allay · living_squid 0,7 · giant_squid 1,6 · living_glow_squid · living_polar_bear · living_axolotl · living_ocelot · living_bat · rooted_husk.
- Eigene GeckoLib-Renderer mit denselben Toolkit-Assets: web_cave_spider (0,7), void_reaper, soul_endermite, king_schleim (Krone verbatim, UV auf normierter Ecke 60/64..1 für `KingSlimeCrownUv`), celestial_slime.
- Slimes Runde 2 (2026-12-01, von Andrin gewählt): King = K1 (128×128-Atlas, eigene Bones face/eyes/mouth, Sternen-Textur, Krone unverändert mit eigener Textur), Celestial = C1 (128×128, Glowmask-Layer im `CelestialSlimeRenderer`). Freigegebene King-Textur liegt in `Grafiken/entity/king_slime_geo.png`; Kandidaten und Installer im lokalen Scratchpad `slimev2/`.
- Vanilla-Slime-Renderer: blauer_schleim, ender_schleim.

Pflichtprüfungen nach jedem Mob-Build: Gate (`asset_gate.py`, läuft im Build), `python tools/blockbench/audit_rest_offsets.py` (Clips dürfen die Ruherotation nicht doppelt enthalten, GeckoLib addiert sie; Module mit vollen Posen setzen `clips_absolute`), `python tools/blockbench/audit_clip_timing.py` (jede Spur endet am Clipende; der Build normalisiert kurze Zyklen automatisch), danach Client-QA `tools/visual_qa/run-blockbench-qa-batch.ps1`.

Testlage nach der Bereinigung vom 30.11.2026: `pytest tools/tests` ist grün (eine einzelne archivierte Parametrisierung bleibt in `legacy_pipeline_tests.txt` geparkt, siehe `tools/tests/README_LEGACY_TESTS.md`). Bekannte rote Tests ausserhalb von `tools/tests`, nicht durch die Bereinigung verursacht: `tools/armor_graphics/tests/test_curio_crowns.py` (2 Rezepttests), `tools/item_art/tests/test_export_generated_icons.py` (1), `tools/umr_core/tests` (3, Katalog 27 statt 22 Mobs). Entschieden 03.12.2026 («Schleim passt»): Die Schleime im Spiel sind freigegeben. `test_approved_slime_textures` hält die Laufzeittexturen (Blau, Gold, Ender, King K1 mit Krone, Celestial C1 mit Glowmask) per SHA-256 fest; die alte Pixel-Art in `Grafiken/entity` ist nicht mehr die Referenz.

`BackgroundVisualQa` und `ReleaseAuditQa` sind Entwicklungs-Treiber, nur ausserhalb von Production und mit `umr.qa.*`-Properties aktiv. Die Gecko-Pilotrenderer gibt es nicht mehr.

## Bereinigung 30.11.2026 («entferne alle unnötigen Dateien, dazu gehören alle Tripo-Modelle»)

- Mod-JAR 1.0.0: 22,5 MB → 7,5 MB (altes Silberfisch-Tripo-Mesh, verwaiste Assets wie `carnivoret_scythe.geo.json`, `carnivoret_base`, elf 3D-Item-Vorlagen, `trophy_base/trophy_slime`).
- Entfernt aus Git (wiederherstellbar über die Historie, Stand davor `ff7678a`): alle Tripo-Exporte in `Modelle/Exports`, `tools/mob_tripo`, `tools/living_boss_tripo`, `tools/corrupted_silverfish_v3`–`v5`, `tools/ocelot_direct`, `tools/umr_studio`, `tools/web_cave_spider_v2`, Tripo-Teile von `tools/armor_graphics`, die Gecko-Pilot-Skripte in `tools/visual_qa`, ersetzte Generator-Skripte im Wurzelordner und die zugehörigen Tests. Der Würfel-Rasterer für `render_worn_armor.py` liegt jetzt in `tools/armor_graphics/cube_renderer.py`.
- Behalten: `tools/skill_lab` (Herkunft der aktiven Silberfisch-V06/V08-Animation, von Tests genutzt), `silverfish_v06.geo/.animation` (gepinnte Quellen), `Modelle/Exports/armor_*`, `item_quality_review`, `model_qa`.
- Untracked/ignorierte Kandidaten wurden **nicht** gelöscht; Liste mit Grössen: `release/CLEANUP_UNTRACKED_CANDIDATES.md`.

## Waffen und Rüstungen (Alpha 1, 03.12.2026, eingebaut auf Andrins «eibauen»)

- Generatoren (Quelle der Laufzeitdateien): `tools/item_art/sword_refpack.py` (7 Schwerter + Kampfaxt als 3D-Doppelaxt), `build_scythes.py`/`scythe_art.py` (5 Sensen), `build_shields.py`, `build_tools.py`/`tool_grids.py` (Äxte im Vanilla-Rollenplan), `tools/armor_graphics/build_true_path_worn.py` (True-Path-Rüstung, Dichte 2: PNG 512 × 256 auf UV 256 × 128) und `build_hd_extras.py` (Kristallhelme, Wurzelstiefel, Schleimreaktor, Verderbnis-Beinschienen, getragene Kronen in Dichte 2). Gemeinsame Materialmuster: `tools/item_art/material_kit.py`.
- Prüfer: `tools/armor_graphics/audit_coplanar.py` und `tools/item_art/audit_geo_overlap.py` (gleich liegende Flächen = Flimmern; beide 0 sichtbare Paare).
- End-Portal: echter Shader nur in `ScythePortalLayer` (Voidbound-Sense). Item-Modelle dürfen ihn nicht nutzen (Forge verlangt NEW_ENTITY-Format für benannte Render-Typen; der Client stürzte ab). Die Void-Schwerter malen ein Sternenfeld.
- Balance-Krone (`true_crown`) bleibt eingefroren (nur vergrössert). Ingame-QA: `run-blockbench-mob-qa.ps1 -Mob player` mit 12 Fällen, 132 Bilder, ohne Fehler. Sicherung der Vorgänger-Dateien: `run/arsenal_proposal/runtime_backup_alpha1` (ignoriert).

## Offene technische Punkte

- Ignorierte Ordner im Worktree: `run` 1,6 GB, `bin`, `tmp`, `.codex-tmp`, `quality-packs`.
- Git meldet viele unerreichbare lose Objekte; `git gc` bei Gelegenheit.
