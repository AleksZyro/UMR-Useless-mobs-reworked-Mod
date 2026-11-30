# Untracked und ignorierte Dateien: Bereinigungskandidaten

Stand 30.11.2026, Worktree `slime/.worktrees/corrupted-silverfish-v3`, nach den Bereinigungs-Commits.
Nichts davon wurde gelöscht: Diese Dateien sind nicht in Git, eine Löschung wäre endgültig.
Quelle: `git status --porcelain --ignored --untracked-files=normal`; Grössen rekursiv gemessen.

| Einstufung | Summe |
|---|---|
| Kandidat (unnötig, löschbar nach Andrins OK) | 1'577.8 MB |
| Behalten / erst fragen | 442.6 MB |
| Behalten (gebraucht) | 1'586.5 MB |
| **Total untracked + ignoriert** | **3'606.9 MB** |

| Einstufung | Pfad | Grösse | Dateien | Git | Begründung |
|---|---|---:|---:|---|---|
| candidate | `tmp/` | 441.8 MB | 14 | ignored | Scratch: alte Tripo-Validierungsmeshes (`tmp/model_validation`, custom3d), `release-alpha2-ci` mit alter 276-MB-Alpha-JAR, PDF-Seiten einer Ozelot-Recherche. |
| candidate | `.codex-tmp/` | 433.8 MB | 7414 | ignored | Codex-Arbeitsordner (Zwischenstände früherer Sitzungen). |
| candidate | `Modelle/Exports/web_cave_spider_v1/` | 304.5 MB | 1 | ignored | Rest des entfernten Tripo-Exports: `Web Cave Spider Tripo Mesh Exact.bbmodel` (ignoriert, daher nicht mit `git rm` entfernt). |
| candidate | `bin/` | 180.3 MB | 1247 | ignored | IDE-Kompilat (Eclipse/VS Code), jederzeit neu erzeugbar. |
| candidate | `quality-packs/` | 170.1 MB | 15 | ignored | `UMR-Exact-4K`-Ressourcenpaket mit 4K-Texturen der entfernten Tripo-Exact-Meshes (custom3d); CI packt es nicht mehr. |
| candidate | `run-gametest/` | 24.0 MB | 94 | ignored | Spielordner alter GameTest-Läufe; neu erzeugbar. |
| candidate | `tools/tests/__pycache__/` | 3.8 MB | 209 | ignored | Python-Cache, neu erzeugbar. |
| candidate | `tools/mob_tripo/` | 2.4 MB | 154 | ignored | Ignorierte Reste (`__pycache__`, Ausgaben) der entfernten Pipeline-Werkzeuge; der Ordner ist sonst leer. |
| candidate | `Modelle/Exports/geckolib_idle_candidate/` | 2.3 MB | 10 | untracked | Gecko-Pilot-Kandidat (Ozelot/Husk); die Pilot-Pipeline und ihre Skripte wurden entfernt. |
| candidate | `Modelle/Exports/geckolib_attack_candidate/` | 1.6 MB | 5 | untracked | Gecko-Pilot-Kandidat (Ozelot/Husk); die Pilot-Pipeline und ihre Skripte wurden entfernt. |
| candidate | `Modelle/Exports/geckolib_head_candidate/` | 1.3 MB | 4 | untracked | Gecko-Pilot-Kandidat (Ozelot/Husk); die Pilot-Pipeline und ihre Skripte wurden entfernt. |
| candidate | `Modelle/Exports/geckolib_husk_body_candidate/` | 1.2 MB | 4 | untracked | Gecko-Pilot-Kandidat (Ozelot/Husk); die Pilot-Pipeline und ihre Skripte wurden entfernt. |
| candidate | `tools/corrupted_silverfish_v3/` | 1.2 MB | 40 | ignored | Ignorierte Reste (`__pycache__`, Ausgaben) der entfernten Pipeline-Werkzeuge; der Ordner ist sonst leer. |
| candidate | `Modelle/Exports/geckolib_walk_candidate/` | 1.1 MB | 5 | untracked | Gecko-Pilot-Kandidat (Ozelot/Husk); die Pilot-Pipeline und ihre Skripte wurden entfernt. |
| candidate | `Modelle/Exports/geckolib_body_candidate/` | 0.9 MB | 4 | untracked | Gecko-Pilot-Kandidat (Ozelot/Husk); die Pilot-Pipeline und ihre Skripte wurden entfernt. |
| candidate | `Modelle/Exports/geckolib_husk_walk_candidate/` | 0.9 MB | 4 | untracked | Gecko-Pilot-Kandidat (Ozelot/Husk); die Pilot-Pipeline und ihre Skripte wurden entfernt. |
| candidate | `Modelle/Exports/geckolib_walk_upright_candidate/` | 0.8 MB | 4 | untracked | Gecko-Pilot-Kandidat (Ozelot/Husk); die Pilot-Pipeline und ihre Skripte wurden entfernt. |
| candidate | `tools/armor_graphics/tests/__pycache__/` | 0.8 MB | 24 | ignored | Python-Cache, neu erzeugbar. |
| candidate | `.tmp/` | 0.6 MB | 2 | ignored | Scratch. |
| candidate | `Modelle/Exports/geckolib_husk_attack_candidate/` | 0.5 MB | 4 | untracked | Gecko-Pilot-Kandidat (Ozelot/Husk); die Pilot-Pipeline und ihre Skripte wurden entfernt. |
| candidate | `Modelle/Exports/geckolib_husk_material_candidate/` | 0.5 MB | 4 | untracked | Gecko-Pilot-Kandidat (Ozelot/Husk); die Pilot-Pipeline und ihre Skripte wurden entfernt. |
| candidate | `Modelle/Exports/geckolib_husk_limb_candidate/` | 0.5 MB | 4 | untracked | Gecko-Pilot-Kandidat (Ozelot/Husk); die Pilot-Pipeline und ihre Skripte wurden entfernt. |
| candidate | `tools/corrupted_silverfish_v5/` | 0.4 MB | 35 | ignored | Ignorierte Reste (`__pycache__`, Ausgaben) der entfernten Pipeline-Werkzeuge; der Ordner ist sonst leer. |
| candidate | `tools/visual_qa/__pycache__/` | 0.4 MB | 45 | ignored | Python-Cache, neu erzeugbar. |
| candidate | `.pytest_cache/` | 0.3 MB | 5 | ignored | Python-Cache, neu erzeugbar. |
| candidate | `run-octopus.out.log` | 0.2 MB | 1 | ignored | Alte Konsolen-Logs von runClient-Läufen. |
| candidate | `tools/umr_studio/` | 0.2 MB | 23 | ignored | Ignorierte Reste (`__pycache__`, Ausgaben) der entfernten Pipeline-Werkzeuge; der Ordner ist sonst leer. |
| candidate | `tools/armor_graphics/__pycache__/` | 0.2 MB | 13 | ignored | Python-Cache, neu erzeugbar. |
| candidate | `Modelle/Exports/model_qa/ocelot-native-dimensions-20260903/` | 0.2 MB | 3 | ignored | Belege der entfernten Gecko-Pilot-/Native-Ozelot-Prüfung. |
| candidate | `plugins/umr-studio/scripts/__pycache__/` | 0.1 MB | 5 | ignored | Python-Cache, neu erzeugbar. |
| candidate | `plugins/umr-studio/tests/__pycache__/` | 0.1 MB | 5 | ignored | Python-Cache, neu erzeugbar. |
| candidate | `tools/living_boss_tripo/` | 0.1 MB | 12 | ignored | Ignorierte Reste (`__pycache__`, Ausgaben) der entfernten Pipeline-Werkzeuge; der Ordner ist sonst leer. |
| candidate | `tools/skill_lab/cavebird_v01/__pycache__/` | 0.1 MB | 6 | ignored | Python-Cache, neu erzeugbar. |
| candidate | `tools/__pycache__/` | 0.1 MB | 11 | ignored | Python-Cache, neu erzeugbar. |
| candidate | `tools/umr_core/__pycache__/` | 0.1 MB | 8 | ignored | Python-Cache, neu erzeugbar. |
| candidate | `tools/corrupted_silverfish_v4/` | 0.1 MB | 9 | ignored | Ignorierte Reste (`__pycache__`, Ausgaben) der entfernten Pipeline-Werkzeuge; der Ordner ist sonst leer. |
| candidate | `tools/web_cave_spider_v2/` | 0.1 MB | 5 | ignored | Ignorierte Reste (`__pycache__`, Ausgaben) der entfernten Pipeline-Werkzeuge; der Ordner ist sonst leer. |
| candidate | `tools/skill_lab/silverfish_crystal_facets_v01/__pycache__/` | 0.1 MB | 2 | ignored | Python-Cache, neu erzeugbar. |
| candidate | `tools/skill_lab/silverfish_v26/__pycache__/` | 0.0 MB | 3 | ignored | Python-Cache, neu erzeugbar. |
| candidate | `tools/skill_lab/controller_v01/__pycache__/` | 0.0 MB | 3 | ignored | Python-Cache, neu erzeugbar. |
| candidate | `tools/skill_lab/renderer_channel_v01/__pycache__/` | 0.0 MB | 3 | ignored | Python-Cache, neu erzeugbar. |
| candidate | `tools/skill_lab/silverfish_mc_style_v01/__pycache__/` | 0.0 MB | 3 | ignored | Python-Cache, neu erzeugbar. |
| candidate | `tools/umr_core/tests/__pycache__/` | 0.0 MB | 6 | ignored | Python-Cache, neu erzeugbar. |
| candidate | `tools/skill_lab/silverfish_mc_profile_v02/__pycache__/` | 0.0 MB | 1 | ignored | Python-Cache, neu erzeugbar. |
| candidate | `Modelle/Exports/model_qa/husk-contact-gametests-20260902/` | 0.0 MB | 1 | ignored | Belege der entfernten Gecko-Pilot-/Native-Ozelot-Prüfung. |
| candidate | `tools/skills/minecraft-tripo-rigging/scripts/__pycache__/` | 0.0 MB | 2 | ignored | Python-Cache, neu erzeugbar. |
| candidate | `tools/skill_lab/silverfish_animation_v06/__pycache__/` | 0.0 MB | 1 | ignored | Python-Cache, neu erzeugbar. |
| candidate | `tools/skill_lab/silverfish_mc_fit_v03/__pycache__/` | 0.0 MB | 1 | ignored | Python-Cache, neu erzeugbar. |
| candidate | `tools/item_art/tests/__pycache__/` | 0.0 MB | 4 | ignored | Python-Cache, neu erzeugbar. |
| candidate | `tools/skill_lab/animation_channel_v01/__pycache__/` | 0.0 MB | 2 | ignored | Python-Cache, neu erzeugbar. |
| candidate | `tools/skill_lab/reference-modeling-v2/__pycache__/` | 0.0 MB | 1 | ignored | Python-Cache, neu erzeugbar. |
| candidate | `skills/icefire-creature-modeling/scripts/__pycache__/` | 0.0 MB | 1 | ignored | Python-Cache, neu erzeugbar. |
| candidate | `tools/skill_lab/reference-modeling-v2/minecraft-reference-modeling/scripts/__pycache__/` | 0.0 MB | 1 | ignored | Python-Cache, neu erzeugbar. |
| candidate | `tools/skill_lab/silverfish_body_proof_v01/__pycache__/` | 0.0 MB | 1 | ignored | Python-Cache, neu erzeugbar. |
| candidate | `tools/texture_qa/__pycache__/` | 0.0 MB | 1 | ignored | Python-Cache, neu erzeugbar. |
| candidate | `run.err.log` | 0.0 MB | 1 | ignored | Alte Konsolen-Logs von runClient-Läufen. |
| candidate | `Modelle/Exports/armor_graphics_tripo/` | 0.0 MB | 1 | ignored | Rest des entfernten Tripo-Exports (`.pilot-export-url.txt`). |
| candidate | `run.out.log` | 0.0 MB | 1 | ignored | Alte Konsolen-Logs von runClient-Läufen. |
| candidate | `Modelle/Exports/corrupted_silverfish_v3/` | 0.0 MB | 1 | ignored | Rest des entfernten V3-Kandidaten (`.candidate-sha256.lock`). |
| candidate | `logs/` | 0.0 MB | 2 | ignored | Alte Logs. |
| candidate | `run-octopus.err.log` | 0.0 MB | 1 | ignored | Alte Konsolen-Logs von runClient-Läufen. |
| keep/ask | `Modelle/Exports/umr-studio/` | 430.0 MB | 1517 | untracked | Silberfisch-Iterationen (Okt. 2026). `corrupted-silverfish/mc-animation-v06-20261013` braucht `test_silverfish_v07`; v06/v07/v08 nutzen die aktiven `tools/visual_qa/silverfish_*`-Skripte; die übrigen Ordner werden von `tools/skill_lab` referenziert. Nicht löschen ohne Entscheid. |
| keep/ask | `Modelle/References/ocelot-native-v3/` | 4.1 MB | 6 | untracked | Referenz-/Konzeptmaterial (Andrins Arbeit oder Studien). Nicht löschen ohne Rückfrage. |
| keep/ask | `Modelle/Exports/slime_texture_review/` | 1.9 MB | 3 | untracked | Review-Bilder der Schleimtexturen; mögliche Freigabe-Belege. |
| keep/ask | `Modelle/References/husk-native-materials/` | 1.8 MB | 2 | untracked | Referenz-/Konzeptmaterial (Andrins Arbeit oder Studien). Nicht löschen ohne Rückfrage. |
| keep/ask | `Modelle/References/ocelot-real-head-v01-20261023/` | 1.6 MB | 2 | untracked | Referenz-/Konzeptmaterial (Andrins Arbeit oder Studien). Nicht löschen ohne Rückfrage. |
| keep/ask | `Modelle/References/ocelot-six-views-v1/` | 1.4 MB | 2 | untracked | Referenz-/Konzeptmaterial (Andrins Arbeit oder Studien). Nicht löschen ohne Rückfrage. |
| keep/ask | `Modelle/Exports/umr-studio/corrupted-silverfish/mc-death-curl-v08-20261013/evidence/gametest.log` | 0.2 MB | 1 | ignored | Log-/Klassen-Belege innerhalb der Silberfisch-Iterationen (siehe `Modelle/Exports/umr-studio/`). |
| keep/ask | `Modelle/Exports/umr-studio/corrupted-silverfish/icefire-v01-20261011/evidence/geckolib-render-math-javap-v01.log` | 0.1 MB | 1 | ignored | Log-/Klassen-Belege innerhalb der Silberfisch-Iterationen (siehe `Modelle/Exports/umr-studio/`). |
| keep/ask | `Modelle/Blockbench/void_reaper/material/codex.log` | 0.1 MB | 1 | ignored | Log der Codex-Materialstudie zum Mob (Herkunftsbeleg der Textur). |
| keep/ask | `Modelle/Blockbench/web_cave_spider/material/codex.log` | 0.1 MB | 1 | ignored | Log der Codex-Materialstudie zum Mob (Herkunftsbeleg der Textur). |
| keep/ask | `Modelle/Blockbench/coral_drowned/material/codex.log` | 0.1 MB | 1 | ignored | Log der Codex-Materialstudie zum Mob (Herkunftsbeleg der Textur). |
| keep/ask | `Modelle/Exports/umr-studio/corrupted-silverfish/icefire-v01-20261011/evidence/__pycache__/` | 0.1 MB | 2 | ignored | Log-/Klassen-Belege innerhalb der Silberfisch-Iterationen (siehe `Modelle/Exports/umr-studio/`). |
| keep/ask | `Modelle/Blockbench/living_bat/material/codex.log` | 0.1 MB | 1 | ignored | Log der Codex-Materialstudie zum Mob (Herkunftsbeleg der Textur). |
| keep/ask | `Modelle/Blockbench/living_glow_squid/material/codex.log` | 0.1 MB | 1 | ignored | Log der Codex-Materialstudie zum Mob (Herkunftsbeleg der Textur). |
| keep/ask | `Modelle/Blockbench/living_axolotl/material/codex.log` | 0.1 MB | 1 | ignored | Log der Codex-Materialstudie zum Mob (Herkunftsbeleg der Textur). |
| keep/ask | `Modelle/Blockbench/living_polar_bear/material/codex.log` | 0.1 MB | 1 | ignored | Log der Codex-Materialstudie zum Mob (Herkunftsbeleg der Textur). |
| keep/ask | `Modelle/Blockbench/witch_boss/material/codex.log` | 0.1 MB | 1 | ignored | Log der Codex-Materialstudie zum Mob (Herkunftsbeleg der Textur). |
| keep/ask | `Modelle/Blockbench/octopus/material/codex.log` | 0.1 MB | 1 | ignored | Log der Codex-Materialstudie zum Mob (Herkunftsbeleg der Textur). |
| keep/ask | `Modelle/Blockbench/helping_allay/material/codex.log` | 0.1 MB | 1 | ignored | Log der Codex-Materialstudie zum Mob (Herkunftsbeleg der Textur). |
| keep/ask | `Modelle/Blockbench/king_slime/material/codex.log` | 0.1 MB | 1 | ignored | Log der Codex-Materialstudie zum Mob (Herkunftsbeleg der Textur). |
| keep/ask | `Modelle/Blockbench/living_boss/material/codex.log` | 0.1 MB | 1 | ignored | Log der Codex-Materialstudie zum Mob (Herkunftsbeleg der Textur). |
| keep/ask | `Modelle/Blockbench/celestial_slime/material/codex.log` | 0.1 MB | 1 | ignored | Log der Codex-Materialstudie zum Mob (Herkunftsbeleg der Textur). |
| keep/ask | `Modelle/Exports/umr-studio/corrupted-silverfish/icefire-v25-two-facet-flanks-20261012/evidence/cpu-v01/checker/classes/` | 0.1 MB | 7 | ignored | Log-/Klassen-Belege innerhalb der Silberfisch-Iterationen (siehe `Modelle/Exports/umr-studio/`). |
| keep/ask | `Modelle/Exports/umr-studio/corrupted-silverfish/icefire-v25-two-facet-flanks-20261012/evidence/cpu-v01/colour/classes/` | 0.1 MB | 7 | ignored | Log-/Klassen-Belege innerhalb der Silberfisch-Iterationen (siehe `Modelle/Exports/umr-studio/`). |
| keep/ask | `Modelle/Exports/umr-studio/corrupted-silverfish/icefire-v25-two-facet-flanks-20261012/evidence/cpu-v01/checker/nested/` | 0.1 MB | 1 | ignored | Log-/Klassen-Belege innerhalb der Silberfisch-Iterationen (siehe `Modelle/Exports/umr-studio/`). |
| keep/ask | `Modelle/Exports/umr-studio/corrupted-silverfish/icefire-v25-two-facet-flanks-20261012/evidence/cpu-v01/colour/nested/` | 0.1 MB | 1 | ignored | Log-/Klassen-Belege innerhalb der Silberfisch-Iterationen (siehe `Modelle/Exports/umr-studio/`). |
| keep/ask | `Modelle/Blockbench/rooted_husk/material/codex.log` | 0.0 MB | 1 | ignored | Log der Codex-Materialstudie zum Mob (Herkunftsbeleg der Textur). |
| keep/ask | `Modelle/Blockbench/frost_stray/material/codex.log` | 0.0 MB | 1 | ignored | Log der Codex-Materialstudie zum Mob (Herkunftsbeleg der Textur). |
| keep/ask | `Modelle/Blockbench/soul_endermite/material/codex.log` | 0.0 MB | 1 | ignored | Log der Codex-Materialstudie zum Mob (Herkunftsbeleg der Textur). |
| keep/ask | `Modelle/Blockbench/living_ocelot/material/codex.log` | 0.0 MB | 1 | ignored | Log der Codex-Materialstudie zum Mob (Herkunftsbeleg der Textur). |
| keep/ask | `Modelle/Blockbench/living_squid/material/codex.log` | 0.0 MB | 1 | ignored | Log der Codex-Materialstudie zum Mob (Herkunftsbeleg der Textur). |
| keep/ask | `Modelle/Exports/umr-studio/corrupted-silverfish/icefire-v01-20261011/evidence/minecraft-posestack-vertexconsumer-javap-v01.log` | 0.0 MB | 1 | ignored | Log-/Klassen-Belege innerhalb der Silberfisch-Iterationen (siehe `Modelle/Exports/umr-studio/`). |
| keep/ask | `Modelle/References/ocelot-anatomy-20261113/` | 0.0 MB | 3 | untracked | Referenz-/Konzeptmaterial (Andrins Arbeit oder Studien). Nicht löschen ohne Rückfrage. |
| keep/ask | `Modelle/Exports/umr-studio/corrupted-silverfish/icefire-v25-two-facet-flanks-20261012/evidence/actual-render-lit-checker-v01.stdout.log` | 0.0 MB | 1 | ignored | Log-/Klassen-Belege innerhalb der Silberfisch-Iterationen (siehe `Modelle/Exports/umr-studio/`). |
| keep/ask | `Modelle/Exports/umr-studio/corrupted-silverfish/icefire-v25-two-facet-flanks-20261012/evidence/actual-render-lit-colour-v01.stdout.log` | 0.0 MB | 1 | ignored | Log-/Klassen-Belege innerhalb der Silberfisch-Iterationen (siehe `Modelle/Exports/umr-studio/`). |
| keep/ask | `Modelle/Exports/umr-studio/corrupted-silverfish/mc-death-curl-v08-20261013/evidence/python-tests-final.log` | 0.0 MB | 1 | ignored | Log-/Klassen-Belege innerhalb der Silberfisch-Iterationen (siehe `Modelle/Exports/umr-studio/`). |
| keep/ask | `Modelle/Exports/umr-studio/corrupted-silverfish/icefire-v25-two-facet-flanks-20261012/evidence/actual-render-unlit-checker-v01.stdout.log` | 0.0 MB | 1 | ignored | Log-/Klassen-Belege innerhalb der Silberfisch-Iterationen (siehe `Modelle/Exports/umr-studio/`). |
| keep/ask | `Modelle/Exports/umr-studio/corrupted-silverfish/icefire-v25-two-facet-flanks-20261012/evidence/actual-render-unlit-colour-v01.stdout.log` | 0.0 MB | 1 | ignored | Log-/Klassen-Belege innerhalb der Silberfisch-Iterationen (siehe `Modelle/Exports/umr-studio/`). |
| keep/ask | `Modelle/Exports/umr-studio/corrupted-silverfish/icefire-v01-20261011/evidence/geckolib-render-math-v01.log` | 0.0 MB | 1 | ignored | Log-/Klassen-Belege innerhalb der Silberfisch-Iterationen (siehe `Modelle/Exports/umr-studio/`). |
| keep/ask | `Modelle/Exports/umr-studio/corrupted-silverfish/mc-death-curl-v08-20261013/evidence/build.log` | 0.0 MB | 1 | ignored | Log-/Klassen-Belege innerhalb der Silberfisch-Iterationen (siehe `Modelle/Exports/umr-studio/`). |
| keep/ask | `Modelle/Exports/umr-studio/corrupted-silverfish/icefire-v01-20261011/evidence/geckolib-diagnostic-poses-v02.log` | 0.0 MB | 1 | ignored | Log-/Klassen-Belege innerhalb der Silberfisch-Iterationen (siehe `Modelle/Exports/umr-studio/`). |
| keep/ask | `Modelle/Exports/umr-studio/corrupted-silverfish/icefire-v01-20261011/evidence/geckolib-render-math-v02.log` | 0.0 MB | 1 | ignored | Log-/Klassen-Belege innerhalb der Silberfisch-Iterationen (siehe `Modelle/Exports/umr-studio/`). |
| keep/ask | `Modelle/Exports/umr-studio/corrupted-silverfish/icefire-v01-20261011/evidence/geckolib-animation-v01.log` | 0.0 MB | 1 | ignored | Log-/Klassen-Belege innerhalb der Silberfisch-Iterationen (siehe `Modelle/Exports/umr-studio/`). |
| keep/ask | `Modelle/Exports/umr-studio/corrupted-silverfish/icefire-v01-20261011/evidence/geckolib-geometry-v02.log` | 0.0 MB | 1 | ignored | Log-/Klassen-Belege innerhalb der Silberfisch-Iterationen (siehe `Modelle/Exports/umr-studio/`). |
| keep/ask | `Modelle/Exports/umr-studio/corrupted-silverfish/icefire-v25-two-facet-flanks-20261012/evidence/actual-cpu-checker-v01.stdout.log` | 0.0 MB | 1 | ignored | Log-/Klassen-Belege innerhalb der Silberfisch-Iterationen (siehe `Modelle/Exports/umr-studio/`). |
| keep/ask | `Modelle/Exports/umr-studio/corrupted-silverfish/icefire-v25-two-facet-flanks-20261012/evidence/actual-cpu-colour-v01.stdout.log` | 0.0 MB | 1 | ignored | Log-/Klassen-Belege innerhalb der Silberfisch-Iterationen (siehe `Modelle/Exports/umr-studio/`). |
| keep/ask | `Modelle/Exports/umr-studio/corrupted-silverfish/icefire-v25-two-facet-flanks-20261012/evidence/actual-render-lit-checker-v01.stderr.log` | 0.0 MB | 1 | ignored | Log-/Klassen-Belege innerhalb der Silberfisch-Iterationen (siehe `Modelle/Exports/umr-studio/`). |
| keep/ask | `Modelle/Exports/umr-studio/corrupted-silverfish/icefire-v25-two-facet-flanks-20261012/evidence/actual-render-lit-colour-v01.stderr.log` | 0.0 MB | 1 | ignored | Log-/Klassen-Belege innerhalb der Silberfisch-Iterationen (siehe `Modelle/Exports/umr-studio/`). |
| keep/ask | `Modelle/Exports/umr-studio/corrupted-silverfish/icefire-v25-two-facet-flanks-20261012/evidence/actual-official-checker-animation-v01.stdout.log` | 0.0 MB | 1 | ignored | Log-/Klassen-Belege innerhalb der Silberfisch-Iterationen (siehe `Modelle/Exports/umr-studio/`). |
| keep/ask | `Modelle/Exports/umr-studio/corrupted-silverfish/icefire-v25-two-facet-flanks-20261012/evidence/actual-official-colour-animation-v01.stdout.log` | 0.0 MB | 1 | ignored | Log-/Klassen-Belege innerhalb der Silberfisch-Iterationen (siehe `Modelle/Exports/umr-studio/`). |
| keep/ask | `Modelle/Exports/umr-studio/corrupted-silverfish/icefire-v25-two-facet-flanks-20261012/evidence/actual-render-unlit-checker-v01.stderr.log` | 0.0 MB | 1 | ignored | Log-/Klassen-Belege innerhalb der Silberfisch-Iterationen (siehe `Modelle/Exports/umr-studio/`). |
| keep/ask | `Modelle/Exports/umr-studio/corrupted-silverfish/icefire-v25-two-facet-flanks-20261012/evidence/actual-render-unlit-colour-v01.stderr.log` | 0.0 MB | 1 | ignored | Log-/Klassen-Belege innerhalb der Silberfisch-Iterationen (siehe `Modelle/Exports/umr-studio/`). |
| keep/ask | `Modelle/Exports/umr-studio/corrupted-silverfish/icefire-v01-20261011/evidence/geckolib-geometry-v01.log` | 0.0 MB | 1 | ignored | Log-/Klassen-Belege innerhalb der Silberfisch-Iterationen (siehe `Modelle/Exports/umr-studio/`). |
| keep/ask | `Modelle/Exports/umr-studio/corrupted-silverfish/icefire-v25-two-facet-flanks-20261012/evidence/actual-official-checker-geometry-v01.stdout.log` | 0.0 MB | 1 | ignored | Log-/Klassen-Belege innerhalb der Silberfisch-Iterationen (siehe `Modelle/Exports/umr-studio/`). |
| keep/ask | `Modelle/Exports/umr-studio/corrupted-silverfish/icefire-v25-two-facet-flanks-20261012/evidence/actual-official-colour-geometry-v01.stdout.log` | 0.0 MB | 1 | ignored | Log-/Klassen-Belege innerhalb der Silberfisch-Iterationen (siehe `Modelle/Exports/umr-studio/`). |
| keep/ask | `Modelle/Exports/umr-studio/corrupted-silverfish/mc-death-curl-v08-20261013/evidence/python-tests-retry.log` | 0.0 MB | 1 | ignored | Log-/Klassen-Belege innerhalb der Silberfisch-Iterationen (siehe `Modelle/Exports/umr-studio/`). |
| keep/ask | `Modelle/Exports/umr-studio/corrupted-silverfish/mc-death-curl-v08-20261013/evidence/python-tests.log` | 0.0 MB | 1 | ignored | Log-/Klassen-Belege innerhalb der Silberfisch-Iterationen (siehe `Modelle/Exports/umr-studio/`). |
| keep/ask | `Modelle/Exports/umr-studio/corrupted-silverfish/icefire-v01-20261011/evidence/geckolib-diagnostic-parity-v02.log` | 0.0 MB | 1 | ignored | Log-/Klassen-Belege innerhalb der Silberfisch-Iterationen (siehe `Modelle/Exports/umr-studio/`). |
| keep/ask | `Modelle/Exports/umr-studio/corrupted-silverfish/icefire-v01-20261011/evidence/geckolib-parity-v01.log` | 0.0 MB | 1 | ignored | Log-/Klassen-Belege innerhalb der Silberfisch-Iterationen (siehe `Modelle/Exports/umr-studio/`). |
| keep/ask | `Modelle/Exports/umr-studio/corrupted-silverfish/icefire-v25-two-facet-flanks-20261012/evidence/actual-cpu-checker-v01.stderr.log` | 0.0 MB | 1 | ignored | Log-/Klassen-Belege innerhalb der Silberfisch-Iterationen (siehe `Modelle/Exports/umr-studio/`). |
| keep/ask | `Modelle/Exports/umr-studio/corrupted-silverfish/icefire-v25-two-facet-flanks-20261012/evidence/actual-cpu-colour-v01.stderr.log` | 0.0 MB | 1 | ignored | Log-/Klassen-Belege innerhalb der Silberfisch-Iterationen (siehe `Modelle/Exports/umr-studio/`). |
| keep/ask | `Modelle/Exports/umr-studio/corrupted-silverfish/icefire-v25-two-facet-flanks-20261012/evidence/actual-official-checker-animation-v01.stderr.log` | 0.0 MB | 1 | ignored | Log-/Klassen-Belege innerhalb der Silberfisch-Iterationen (siehe `Modelle/Exports/umr-studio/`). |
| keep/ask | `Modelle/Exports/umr-studio/corrupted-silverfish/icefire-v25-two-facet-flanks-20261012/evidence/actual-official-checker-geometry-v01.stderr.log` | 0.0 MB | 1 | ignored | Log-/Klassen-Belege innerhalb der Silberfisch-Iterationen (siehe `Modelle/Exports/umr-studio/`). |
| keep/ask | `Modelle/Exports/umr-studio/corrupted-silverfish/icefire-v25-two-facet-flanks-20261012/evidence/actual-official-colour-animation-v01.stderr.log` | 0.0 MB | 1 | ignored | Log-/Klassen-Belege innerhalb der Silberfisch-Iterationen (siehe `Modelle/Exports/umr-studio/`). |
| keep/ask | `Modelle/Exports/umr-studio/corrupted-silverfish/icefire-v25-two-facet-flanks-20261012/evidence/actual-official-colour-geometry-v01.stderr.log` | 0.0 MB | 1 | ignored | Log-/Klassen-Belege innerhalb der Silberfisch-Iterationen (siehe `Modelle/Exports/umr-studio/`). |
| keep | `run/` | 1'354.2 MB | 6029 | ignored | Entwicklungs-Spielordner. Die QA-Harness braucht `run/saves/New World (3)`. Ausdünnbar: alte `run/screenshots`, `run/logs`, `run/saves/umr-bbqa-*`. |
| keep | `build/` | 182.7 MB | 15737 | ignored | Gradle-Build-Ausgabe; neu erzeugbar, wird für den Build/runClient gebraucht. |
| keep | `release/1.0.0/usless_mobs-1.0.0.jar` | 22.5 MB | 1 | ignored | Neu gebaute Release-JAR 1.0.0 (gitignored). |
| keep | `.gradle/` | 17.5 MB | 25 | ignored | Gradle-Cache des Projekts. |
| keep | `Modelle/Blockbench/item_gallery/data/` | 4.3 MB | 2 | ignored | Generierte Item-Galerie (`tools/visual_qa/build_item_gallery.py`), neu erzeugbar. |
| keep | `.serena/` | 2.1 MB | 11 | ignored | Agenten-/Werkzeugkonfiguration (Skills, Serena, Superpowers). |
| keep | `.superpowers/` | 2.0 MB | 11 | ignored | Agenten-/Werkzeugkonfiguration (Skills, Serena, Superpowers). |
| keep | `Modelle/Blockbench/item_gallery/tex/` | 1.2 MB | 249 | ignored | Generierte Item-Galerie (`tools/visual_qa/build_item_gallery.py`), neu erzeugbar. |
| keep | `.agents/` | 0.0 MB | 3 | ignored | Agenten-/Werkzeugkonfiguration (Skills, Serena, Superpowers). |
| keep | `.codex/` | 0.0 MB | 1 | untracked | Codex-Projektkonfiguration (`config.toml`). |
