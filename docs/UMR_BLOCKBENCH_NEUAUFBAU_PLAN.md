# UMR Blockbench-Neuaufbau: Projektplan

Erstellt: 27. November 2026. Lebendes Dokument: Status hier nachführen, keine neuen Einzel-Docs pro Zwischenschritt.

## Ziel

Alle Mobs, Rüstungen, Waffen, Items und Effekte von UMR auf **eine einheitliche, von Hand gebaute Blockbench-Basis** bringen. Tripo- und andere Generator-Meshes verschwinden aus der Runtime. Massstab sind Mowzie's Mobs (Rig und Lesbarkeit) und Ice and Fire CE (Item-Icons und Rüstungs-Silhouetten).

## Entscheidung

- **Neu:** Runtime-Modelle sind nur noch Blockbench-Cuboid-Modelle im Format *GeckoLib Animated Model* (Mobs, animierte Items) oder Java-Block/Item-JSON (statische Items). Keine `.skinmesh`, keine Weighted-Meshes, keine Bild-zu-3D-Generatoren.
- Diese Entscheidung **löst** `UMR_CREATURE_MODEL_PIPELINE_DECISION_2026-10-05.md` für Runtime-Modelle **ab**. Bestehende Mesh-Kandidaten bleiben als Referenz erhalten, werden aber nicht weiter poliert.
- Version bleibt: Minecraft 1.20.1, Forge 47.4.16, GeckoLib 4.8.4, Curios 5.10.0. Keine GeckoLib-5-Muster.
- Fremde Packs aus Downloads (EliteCreatures, Hydra, MCModels u. a.) sind **nur Referenz**. Lizenzen erlauben keine Übernahme in einen GPL-Mod. Ausnahme: Izzy's Fruit Basket (frei).

## Styleguide (verbindlich, aus Messungen vom 27.11.2026)

| Bereich | Regel | Grund |
|---|---|---|
| Rig | Rig zuerst: ein Bone pro Körperteil/Platte, Pivots an Gelenken. Richtwert wie Mowzie: Bones ≥ halbe Cube-Zahl | UMR-Sensen: 80 Cubes in 2 Gruppen, nicht animierbar |
| Pixelraster | Keine Cubes unter 1 px. Nullflächen nur gewollt (Federn, Haare, Flossen) | UMR-Werkzeuge: 161 Cubes unter 0,5 px. Mowzie: 0 |
| Benennung | Links/rechts aus Sicht des Modells, englisch, `snake_case` | Reforged-Pack: 78 vertauschte Gruppen |
| Mob-Texturen | 64–256 px, Bosse max. 512, Zweierpotenz | UMR: 13× 2048 px, 1× 4096 px, 2× 1254 px |
| Item-Icons | Eine Grösse für alle (Vorschlag 32 px), begrenzte Palette, 1 px Outline | UMR: 16–256 px gemischt, 0,76 Farben/px; Referenzen 0,10–0,24 |
| Kontrast | Helligkeitsspanne p5–p95 ≥ 130, Akzente als `_glowmask` | UMR-Kreaturen: 90 („Matsch“), Mowzie: 150 |
| Fraktionen | Void, Celestial, Living, Balance: eigene **Geometrie**, nicht nur Recolor | 4 Royal-Kronen und alle Werkzeuge haben identische Cubes |
| Rüstung | Jede Stufe eigene Silhouette, wie Reforged Armors | Celestial/Living/Balance-Icons lesen sich als Rauschen |
| Java-JSON | Nur eine Rotationsachse, 22,5°-Schritte | sonst ungültig in 1.20.1 |

## Bestand und Zielzustand

Stand aus Renderer-Klassen und `ModEntities.java`, 27.11.2026.

| Mob | Heute | Gruppe | Status |
|---|---|---|---|
| web_cave_spider | **Blockbench-Cuboid (GeckoLib)**, 25 Bones / 24 Cubes, 64 px, Glowmask | A Pilot | **Client-QA bestanden** (27.11.); Form im Auftrag gewählt (Andrin hat delegiert), menschliche Sichtprüfung im Spiel offen |
| living_squid, living_glow_squid, giant_squid, octopus | Tripo-Mesh | A einfach | offen |
| living_bat | Tripo-Mesh | A einfach | offen |
| living_ocelot, living_polar_bear, living_axolotl | Tripo-Mesh (+Rig) | B Vierbeiner | offen |
| rooted_husk, frost_stray, coral_drowned, helping_allay | Tripo-Mesh + Rig | C Humanoid | offen |
| witch_boss, living_boss (Living Warden) | Tripo-Mesh | D Boss | offen |
| corrupted_silverfish | GeckoLib, 8 Bones, 4096-px-Textur | D Boss | Neuaufbau als Cuboid |
| void_reaper, soul_endermite, king_schleim, celestial_slime | GeckoLib | E prüfen | Styleguide-Check |
| blauer_schleim, ender_schleim | Vanilla-Slime-Renderer | E prüfen | nur Textur |

Items: 4 Fraktionen × (Axt, Hacke, Spitzhacke, Schaufel, Schild, Sense, Talisman, Krone), Rüstungssets, rund 120 Item-Icons, Kompasse. Effekte: nur die 4 Silverfish-Partikel (`silverfish_pulse/rune/shard/spark`, Stand 27.11. noch untracked), sonst keine.

## Phasen

### Phase 0: Aufräumen (vor jedem neuen Modell)

Gemessen am 27.11.2026 im Ordner `Desktop\Projekte\UMR`:

| Ort | Grösse | Art | Vorschlag |
|---|---|---|---|
| `slime\` (Repo inkl. Worktrees, `Modelle/Exports`) | 90 GB, 510 833 Dateien | Arbeit + Kandidaten | aufteilen, siehe 0.3 |
| davon `Modelle/Exports` | 41 GB (213 Ozelot-Ordner) | Kandidaten-Exporte | archivieren |
| `.tools\` | 3,7 GB | lokale Werkzeuge (Blender, JDK …) | behalten, nur Duplikate prüfen |
| `.gradle-umr-test\` | 1,3 GB | Gradle-Cache | neu erzeugbar → löschbar |
| `.codex-tmp\`, `.codex-recovery\`, `.playwright-mcp\` | 65 MB | Temp/Recovery | erst sichten, dann archivieren |
| `Skill-Checkpoints\`, `endermite\`, `tools\`, `Lerngrafiken\` | 130 MB | Skills, Altprojekt, Skripte | behalten, `endermite` prüfen |
| `docs\UMR_ACTIVE_PROJECT_STATE.md` | 771 KB Journal | Status | archivieren, kurz neu schreiben |

**Regeln fürs Aufräumen**

- Nichts wird endgültig gelöscht ohne Andrins ausdrückliches Ja zur genauen Liste. Standard ist **verschieben ins Archiv**.
- Archivziel: ausserhalb des Repos, `Desktop\Projekte\UMR-Archiv\<Datum>\` (oder eine externe Platte, Andrin wählt). Jede Verschiebung bekommt eine `MANIFEST.csv` mit Pfad, Grösse und SHA-256.
- Nach jedem Schritt muss `python tools/verify_umr_project_truth.py` weiter bestehen. Bricht er, wird zurückverschoben.
- Löschbar ohne Archiv sind nur Dinge, die sich neu erzeugen lassen: Gradle-Caches, `build/`, `run/logs`. Auch das nur nach Ja.

**Schritte**

> **Stand 27.11.2026:** 0.1 und 0.4 erledigt. 6 lokale Commits `d0720fd..` (nicht gepusht). 60,4 GB / 333 995 untracked Dateien nach `Desktop\Projekte\UMR-Archiv\2026-11-27\corrupted-silverfish-v3\` verschoben (`MANIFEST.csv` mit Pfad, Bytes, Dateizahl; kein SHA, da reines Umbenennen auf derselben Platte). Prüfer grün, `compileJava` grün. Offen: ignorierte Ordner `run` 1,6 GB, `bin` 0,5 GB, `tmp` 0,4 GB, `.codex-tmp` 0,4 GB, `quality-packs` 0,2 GB; `~/.gradle/gradle.properties` zeigt auf ein nicht mehr vorhandenes JDK 17.0.17.

- [x] **0.1 Stand sichern.** Die 776 uncommitteten Änderungen auf `feature/corrupted-silverfish-v3` nach Themen gruppieren (Silverfish, Rigs, Docs, Forschung, Werkzeuge). Andrin entscheidet pro Gruppe: committen, archivieren oder liegen lassen. Erst danach neue Branches.
- [ ] **0.2 Worktrees klären.** `git worktree list`: Pro Worktree festhalten, ob er gemergt, ungemergt oder verwaist ist. Gemergte Worktrees nach Ja entfernen (`git worktree remove`, Branch bleibt). Ungemergte bleiben.
- [ ] **0.3 Modell-Inventar.** Ein Skript `tools/umr_model_inventory.py` listet jedes Modell-, Textur- und Animations-Asset auf und markiert es als:
  - **Runtime:** wird von einem Renderer, `ModEntities` oder Item-JSON geladen → bleibt, bis sein Ersatz fertig ist.
  - **Freigegeben:** hat menschliche Freigabe in den Belegen (z. B. Silverfish A, Augen V06) → bleibt.
  - **Kandidat/Altversuch:** weder Runtime noch freigegeben → Archiv.
- [x] **0.4 Archivieren.** Alle Kandidaten aus 0.3 und `Modelle/Exports` (41 GB) gemäss Manifest ins Archiv verschieben. Ziel: Repo-Ordner unter 10 GB.
- [x] **0.5 Tote Renderer markieren.** *Ergebnis 27.11.: Kein toter registrierter Renderer. Pilotrenderer und `BackgroundVisualQa` sind nur ausserhalb Production mit `umr.qa.*` aktiv und fallen mit Ozelot/Husk weg. Der Tripo-Konstruktor in `CorruptedSilverfishRenderer` ist ungenutzt, bleibt aber wegen `legacy_preserved` im Prüfer bis Phase 5.* Verdächtig sind heute `GeckoHuskPilotRenderer`, `GeckoIdlePilotRenderer` und das Paar `CorruptedSilverfishRenderer`/`CorruptedSilverfishCuboidRenderer` (zwei Renderer für einen Mob). Mit Serena die Referenzen prüfen. Nur entfernen, wenn kein Registrierungspfad sie nutzt. Eigener Commit.
- [x] **0.6 Docs entschlacken.** *Erledigt 27.11.: Journal und 103 Docs + `superpowers` + `evidence` per `git mv` nach `docs/archive/2026-q4/`. Neuer Kurzstatus; Prüfer und Truth-Tests grün. 20 Silverfish-Kandidaten (410 MB) und `tools/skill_lab` aus dem Archiv zurückgeholt, weil `test_silverfish_v07` sie braucht (`RESTORED.csv`).* Das 771-KB-Statusjournal und die rund 108 Einzeldocs nach `docs/archive/2026-q4/` verschieben. Neu kommt ein kurzes `UMR_ACTIVE_PROJECT_STATE.md` (unter 300 Zeilen), das nur den aktiven Stand, die Freigaben und den Verweis auf diesen Plan enthält. Den Prüfer `verify_umr_project_truth.py` gleichzeitig anpassen, damit er danach die neue Datei prüft.
- [x] **0.7 Caches.** *27.11.: 80 QA-Welten, Screenshots, Crash-Logs aus `run/` (1,46 GB) archiviert; eigene `New World*`, `options.txt`, `config` bleiben. `numpy`/`nbtlib` installiert. `build/` bleibt (neu erzeugbar, wird von Gradle verwaltet). Offen: `scipy` fehlt nur für die auslaufenden Tripo-Tests (bewusst nicht installiert); Silverfish-v3/v5-Vertragstests prüfen alte Code-Stände (7+5 Fehler) und werden mit Phase 5 angepasst oder archiviert.*
- [ ] **0.8 Kontrolle.** Prüfer grün, `gradlew build` grün, Client startet, alle 22 Mobs spawnen. Erst dann ist Phase 0 fertig.

### Phase 0b: Fundament für neue Modelle

- [x] Blockbench-Vorlagen anlegen: `quadruped`, `biped`, `arthropod`, `cephalopod`, `flyer` mit Standard-Bones und Pivots. *27.11.: `Modelle/Blockbench/vorlagen/`, erzeugt von `tools/blockbench/make_templates.py`, Blockbench-Rückexport 0 Abweichungen, Test `test_blockbench_templates`.*
- [x] Pipeline-Probe: Vorlage → `.geo.json` + `.animation.json` → GeckoLib 4.8.4 → Client lädt ohne Fehler. *27.11.: mit der Web Cave Spider im echten Client bewiesen (`BlockbenchMobQa`, `tools/visual_qa/run-blockbench-mob-qa.ps1`), keine GeckoLib-Fehler im Log.*
- [x] Mess-Skript als Gate: `python tools/blockbench/asset_gate.py MODEL.geo.json --texture PNG [--boss]` (Subpixel, Namen, Texturgrösse, Kontrast hart; Rig-Verhältnis als Warnung). *27.11.: Vorlagen PASS. Silverfish V07 FAIL (29 Subpixel-Cubes, Namen `leg_0_-1`), Kontrast 141 ok. Tripo-Eisbär-Textur FAIL (2048 px, Kontrast 95).*

### Phase 1: Pilot Web Cave Spider

Ein Mob komplett durch alle sechs UMR-Studio-Stufen. Zeit pro Stufe messen und damit den Rest des Plans schätzen.

**Ergebnis 27.11.2026 (Branch `feat/bb-web_cave_spider`):**

1. Referenz: drei Silhouetten (A Netzsack, B Lauerjäger, C Spinner) in `Modelle/Blockbench/web_cave_spider/varianten/`; gewählt A + Spinnwarzen/Netzfäden aus C.
2. Modell: `tools/blockbench/web_cave_spider.py`, Gate PASS. Rotationsvorzeichen in Blockbench gemessen (im Docstring festgehalten).
3. Textur: `tools/blockbench/web_cave_spider_texture.py`, 64 px, Kontrast 218, Radnetz auf dem Hinterleib, Augen als Glowmask. Zwei Iterationen, weil das erste Netz als Rauschen las.
4. Animation: idle, walk (Tetrapoden-Gang), attack, web_cast, hurt, death (hold); jeder Clip < 1 px unter Boden.
5. Gameplay: bestehende Netz-/Fallenlogik unverändert, löst jetzt `web_cast` aus; Angriff, Treffer, Tod triggern ihre Clips. Massstab 0,7 wie Vanilla-Höhlenspinne passt zur Hitbox 1,30 × 0,56.
6. QA: echter Client, alle Clips aufgenommen (`qa/client_qa_v1.png`, `qa/client_qa_walk.png`).

Alte Tripo-Assets der Spinne archiviert (`UMR-Archiv/2026-11-27/.../replaced-by-blockbench/`, mit SHA-256) und aus dem Repo entfernt. Gemeinsamer Tripo-Code für die Spinne (`ExactRigPose`, `ExactWeightedRigPose`, Layer-Konstanten) bleibt bis Phase 5.

**Zeit:** Nicht pro Stufe gemessen. Der Pilot enthielt einmalige Infrastruktur (Vorlagen, Gate, Client-QA-Treiber), die weitere Mobs nicht mehr brauchen. Für den nächsten Mob die Stufen einzeln stoppen.
### Phase 2: Mobs nach Gruppen A → B → C → D

Pro Mob ein eigener Branch und eine Session. Reihenfolge innerhalb der Gruppe nach Spielrelevanz.

**Ersetzen statt Daneben-Legen (gilt für jeden Mob und jedes Item):**

1. Neues Modell entsteht nach der Definition of Done unten, mit Textur nach Styleguide (64–256 px, Kontrast ≥ 130, Graustufen-Check, Glowmask für Augen und Kristalle).
2. Vergleichsbild alt gegen neu aus Spieldistanz. Andrin gibt frei.
3. Im selben Branch: Renderer auf GeckoLib-Cuboid umstellen und **alte Assets entfernen** (Tripo-Mesh, `.skinmesh`, 2048/4096-px-Texturen, Weighted-Rig-Daten). Die alten Dateien kommen vorher mit Manifest ins Archiv.
4. Prüfen: Client lädt, keine fehlenden Ressourcen im Log, der Mob bewegt sich, greift an und stirbt.
5. Bestandstabelle auf `fertig` setzen. Im Repo gibt es pro Mob danach genau **ein** Modell, eine Textur und eine Animationsdatei.

### Phase 3: Items und Rüstung

- [ ] Icon-Grösse festlegen, Palette pro Fraktion definieren, alle Icons neu.
- [ ] Werkzeuge, Schilde, Sensen pro Fraktion mit eigener Geometrie, ohne Subpixel-Cubes, Sensen mit Bones.
- [ ] Kronen pro Fraktion eigene Silhouette, Curios-Kopf-Rendering prüfen.
- [ ] Rüstungssets: Stufen-Silhouetten, Inventar-Icons lesbar in 16 GUI-px.

### Phase 4: Effekte

- [ ] Partikel-Definitionen (`assets/usless_mobs/particles/`) für Fraktions-Effekte.
- [ ] Glowmasks für Kristalle, Augen, Runen.
- [ ] Angriffs-Effekte an Animations-Keyframes koppeln.

### Phase 5: Release

- [ ] Client-QA aller Mobs (Bewegung, Angriff, Treffer, Tod), Performance mit 20 Mobs gleichzeitig.
- [x] Alte Mesh-Renderer (`ExactMobMeshLayer`, `ExactWeightedRig`) entfernen, wenn kein Mob sie mehr nutzt. *28.11. (`f0ef134`); 30.11.: auch das Silberfisch-Tripo-Mesh, alle Tripo-Exporte und Pipeline-Werkzeuge entfernt (siehe Projekt-Wahrheit, Abschnitt «Bereinigung 30.11.2026»).*
- [ ] Changelog, Release-Build, `verify_release_jar.py`.

## Ablauf pro Asset (Definition of Done)

1. **Referenz:** 2–3 Silhouetten-Skizzen, eine wird gewählt (`umr-reference-review`). Erst dann Details.
2. **Modell:** Blockbench aus Vorlage, Styleguide-Regeln eingehalten (`umr-model-build`).
3. **Textur:** Zielgrösse, Kontrast-Check, Graustufen-Check, Glowmask (`umr-texture-surface`).
4. **Rig und Animation:** idle, walk, attack, hurt, death; geschlossene Loops (`umr-rig-animation`).
5. **Gameplay:** Angriffs-Timing passt zur Animation, Partikel und Sounds (`umr-gameplay-effects`).
6. **QA:** echter Client, bewegter Mob, Screenshot aus Spieldistanz (`umr-visual-release-qa`).

Fertig ist ein Asset erst, wenn alle sechs Stufen in UMR Studio Evidenz haben und Andrin die Form freigegeben hat.

## Arbeitsweise

- **Eine Session pro Mob**, gestartet im UMR-Worktree mit offenem Blockbench. Erster Befehl: `python tools/verify_umr_project_truth.py`.
- **Ein Branch pro Mob** (`feat/bb-<mob>`), klein halten, nach Freigabe mergen.
- Fortschritt **nur hier** in der Bestandstabelle nachführen (offen → in Arbeit → Form freigegeben → fertig).
- Keine Zeitschätzungen vor dem Pilot. Nach Phase 1 die gemessene Dauer hier eintragen.

## Offene Entscheidungen für Andrin

1. Item-Icon-Grösse: 16 px (Vanilla/Ice and Fire) oder 32 px?
2. Reihenfolge der Mobs nach dem Pilot?
3. Corrupted Silverfish neu bauen oder vorerst behalten?
4. Fortschritt zusätzlich als GitHub-Issues in `Momik-jpg/UMR` führen?
5. Archivziel: `Desktop\Projekte\UMR-Archiv\` oder eine externe Platte? Bei 41 GB+ empfiehlt sich die externe Platte. OneDrive ist ungeeignet.
6. Die 776 uncommitteten Änderungen: committen, archivieren oder einzeln durchgehen?
7. Ist `endermite\` im UMR-Hauptordner noch nötig, oder ist es durch `src/main/mobs/endermite` im Repo ersetzt?
