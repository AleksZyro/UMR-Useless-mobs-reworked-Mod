# Tripo-Rigged-Mob-Migration – Implementierungsplan

> **Required sub-skill:** Use `executing-plans` to implement this plan task by task. The user explicitly requires inline execution without subagents.

**Goal:** Alle UMR-Mobs erhalten verlässlich getrennte, natürlich animierbare Körperteile, korrekte Waffenhaltung, passende Hitboxen und gute Laufzeit-Performance, ohne bereits funktionierende Modelle blind zu ersetzen.

**Architecture:** Tripo dient als Kandidaten-Generator für Form, Segmentierung, Quad-Retopologie, Textur und Ausgangs-Rig. Ein lokaler, deterministischer Import- und QA-Gate wandelt nur akzeptierte GLB/FBX-Kandidaten in UMR-Laufzeitdaten und Blockbench-Prüfmodelle um. Blockbench/GeckoLib bleiben die verbindliche Instanz für Bone-Hierarchie, Animation, Attachments und visuelle Abnahme. Aktive Ressourcen bleiben unverändert, bis ein Kandidat alle Gates bestanden hat.

**Tech Stack:** Python 3, pytest, glTF/GLB, Blockbench `.bbmodel`, GeckoLib, Java/NeoForge, Gradle, vorhandene Formate `UMSKIN1` und `UMRMESH1`.

## Verbindlicher Workflow

- Multi-View verwendet genau vier Eingaben: Front, Rückseite, links, rechts. Drei-Viertel-, Ober- und Unteransichten dienen nur der QA.
- Humanoide werden in sauberer T-Pose erzeugt; Vierbeiner in neutraler Standpose; Spinnen/Oktopoden mit symmetrisch ausgebreiteten Gliedmassen; aquatische Tiere gerade und unverkrümmt.
- `Generate in Parts` und Segmentation werden nur eingesetzt, wenn echte Bewegungsgelenke oder klar getrennte Accessoires nötig sind. Organische Körperflächen werden nicht unnötig zerschnitten.
- Reihenfolge in Tripo: Form → Segmentation/Part Completion → Quad-Retopo → Textur → Rig → Animationsvorschau → Export. Jede Geometrieänderung nach dem Rig macht das Rig ungültig.
- Export: GLB als primäres Archivformat, FBX nur als zusätzlicher Animations-Transfer; Bottom-Center-Pivot, einheitliche Vorwärtsachse, In-Place-Clips, keine OBJ/STL-Rigs.
- Zielbudget: normale Mobs ungefähr 15–30k Quads, Bosse 30–50k Quads; harte UMR-Obergrenze unter 110k Laufzeitdreiecken. Niedrigere Budgets haben Vorrang, sofern Silhouette und Textur erhalten bleiben.
- Kein aktiver Modell-, Textur- oder Rendererpfad wird überschrieben, bevor Quellhash, Bounds, UV/Textur, Bone-Hierarchie, Gewichte, Nähte, Animationen, Hitbox und Clientdarstellung grün sind.

## Modellklassen und Ziel-Rigs

| Klasse | Pilot | Mindest-Bones/Bewegung | Tripo-Rig |
|---|---|---|---|
| Humanoid | Rooted Husk | Kopf/Neck, Wirbelsäule, Ober-/Unterarme, Hände, Ober-/Unterschenkel, Füsse, Waffenanker | Biped |
| Vierbeiner | Ozelot | Kopf/Kiefer, einzelne Ohren, vier unabhängige 3-teilige Beine, 3-teiliger Schwanz | Quadruped |
| Grosser Vierbeiner | Eisbär/Living Boss | wie Vierbeiner plus Schulter-/Rückenmasse; korrekter Bodenkontakt | Quadruped + Blockbench-Politur |
| Achtbeiner | Cave Spider | acht unabhängige Bein-Ketten, Körper, Abdomen, Mandibeln | Octopod, sonst manuell |
| Oktopode | Oktopus | acht unabhängige Arm-Ketten, Mantel, Kopf, Augen | Octopod |
| Kalmar | Squid/Glow Squid/Giant Squid | acht Arme, zwei Fangtentakel, Mantel, Flossen | Aquatic/Octopod + manuell |
| Kleines Wassertier | Axolotl | vier Beine, Kopf, Kiemen, 3-teiliger Schwanz | Quadruped/Aquatic + manuell |
| Flugwesen | Helping Allay/Living Bat | Körper, Kopf, unabhängige Arme/Beine, einzelne Flügelketten | Biped/Custom |
| Segmenttier | Corrupted Silverfish | mehrere Körpersegmente und unabhängige Beinpaare | Hexapod/Serpentine + manuell |

## Task 1: Kandidatenmanifest und unveränderliche Provenienz

**Files:**
- Create: `tools/mob_tripo/tripo_migration_manifest.py`
- Create: `tools/mob_tripo/tests/test_tripo_migration_manifest.py`
- Create: `Modelle/Exports/model_qa/tripo_migration_manifest.json`

- [x] Zuerst Tests schreiben: eindeutige Mob-ID, Modellklasse, Referenzbilder, Tripo-Task-ID, Exportpfad, SHA-256, Status und aktive Zielressourcen sind Pflichtfelder.
- [x] Test ausführen und erwarteten Fehlschlag bestätigen: `python -m pytest tools/mob_tripo/tests/test_tripo_migration_manifest.py -q`.
- [x] Parser/Validator implementieren; unbekannte Felder tolerieren, aber fehlende Pflichtfelder, doppelte IDs, fehlende Dateien und ungültige Statuswerte ablehnen.
- [x] Initiales Manifest mit Rooted Husk und Ozelot als `references_ready` sowie allen übrigen aktiven Mobs als `not_started` erzeugen.
- [x] Test erneut ausführen und grünes Ergebnis sichern.

## Task 2: Rigged-GLB-Preflight statt heuristischer Blindzuordnung

**Files:**
- Create: `tools/mob_tripo/rigged_glb.py`
- Create: `tools/mob_tripo/tests/test_rigged_glb.py`
- Modify: `tools/mob_tripo/weighted_runtime.py`

- [x] Tests für GLB-Skins, Joint-Hierarchie, inverse Bind-Matrizen, normalisierte Top-4-Gewichte, Animationsclips, Texturauflösung, Bounds, Dreiecksbudget und endliche Werte schreiben.
- [x] Erwarteten Fehlschlag ausführen.
- [x] GLB-Inspektor implementieren, der einen maschinenlesbaren Bericht erzeugt und beschädigte oder ungeriggte Exporte klar ablehnt.
- [x] `weighted_runtime.py` so erweitern, dass ein vorhandenes verifiziertes Skin bevorzugt wird; die bisherige heuristische Gewichtung bleibt nur als expliziter Fallback und darf nicht stillschweigend aktiv werden.
- [x] Roundtrip- und bestehende Weighted-Runtime-Tests ausführen.

## Task 3: Animationsclip-Konvertierung und Attachment-Verträge

**Files:**
- Create: `tools/mob_tripo/tripo_clip_to_geckolib.py`
- Create: `tools/mob_tripo/tests/test_tripo_clip_to_geckolib.py`
- Create: `Modelle/Exports/model_qa/attachment_contracts.json`

- [x] Tests für Quaternion-/Euler-Konvertierung, Zeitskalierung, In-Place-Root, Looping, Bone-Namensmapping und fehlende Bones schreiben.
- [x] Konverter für Idle/Walk/Run/Hurt/Death und mob-spezifische Angriffe implementieren.
- [x] Attachment-Verträge für Bogen, Axt, Hände, Mund/Biss, Partikelursprung und Projektilursprung definieren.
- [x] Sicherstellen, dass Waffenanker sichtbare Geometrie nicht besitzen und Waffen der Hand folgen.

## Task 4: Rooted-Husk- und Ozelot-Pilotpakete

**Files:**
- Modify: `Modelle/Exports/rooted_husk_v2/tripo_multiview/TRIPO_USAGE.md`
- Modify: `Modelle/Exports/ocelot_v2/tripo_multiview/TRIPO_USAGE.md`
- Create: `Modelle/Exports/rooted_husk_v2/tripo_upload_manifest.json`
- Create: `Modelle/Exports/ocelot_v2/tripo_upload_manifest.json`

- [x] Front/Rückseite/links/rechts mechanisch auf gleiche Leinwand, Massstab, Mittelpunkt, Hintergrund und Blickhöhe prüfen.
- [x] Rooted Husk: alte organische Gestaltung bewahren; T-Pose, sauberer Hals, getrennte Hände und Beinabschnitte, keine Axt im Ausgangsmesh.
- [x] Ozelot: alte orange-goldene Gestaltung bewahren; neutrale Pose, getrennte Beine und Ohren, gerader Schwanz, keine Sprungpose.
- [x] Upload-Manifeste mit genauen vier Eingaben, QA-Ansichten, Prompt, Segmentierungsstufe, Retopo-Budget und Exportoptionen erzeugen.
- [x] Alle zehn vorhandenen Referenzbilder als QA-Set behalten; nicht als zehn Multi-View-Eingaben missverstehen.

## Task 5: Tripo-Piloten erzeugen und exportieren

**Files:**
- Create: `Modelle/Exports/rooted_husk_v2/tripo_export/`
- Create: `Modelle/Exports/ocelot_v2/tripo_export/`
- Modify: `Modelle/Exports/model_qa/tripo_migration_manifest.json`

- [ ] Rooted Husk mit Detailed-Segmentation, Part Completion und Quad-Retopo erzeugen; Körperteile nur an echten Gelenken trennen.
- [ ] Ozelot mit Balanced-Segmentation erzeugen; Körper, Kopf, Ohren, vier Beine und Schwanzketten prüfen.
- [ ] Texturen erst nach finaler Geometrie erzeugen; alte Farb- und Materialwirkung anhand der QA-Bilder vergleichen.
- [ ] Auto-Rig anwenden und mindestens Idle, Walk, Hurt sowie Angriffsvorschau prüfen.
- [ ] Rig-only GLB und animierte GLB/FBX exportieren; Task-ID, Parameter und Hashes im Manifest erfassen.
- [ ] Bei falscher Silhouette oder verbundenen Teilen Kandidat verwerfen statt im aktiven Spiel zu reparieren.

## Task 6: Blockbench- und automatische Pilot-QA

**Files:**
- Modify: `tools/mob_tripo/weighted_runtime_to_bbmodel.py`
- Modify: `tools/mob_tripo/audit_mesh_rig.py`
- Create: `Modelle/Exports/model_qa/rooted_husk_v2/`
- Create: `Modelle/Exports/model_qa/ocelot_v2/`

- [ ] Verifizierte GLB-Skins in `.bbmodel` mit vollständiger Hierarchie und Gewichten konvertieren.
- [ ] Blockbench-Ansichten Front/Seite/Oben/Perspektive sowie linkes und rechtes Schrittmaximum rendern.
- [ ] Rooted Husk: Kopf bewegt sich ohne Brust/Nackenverzerrung; beide Arme, Hände, Beine und Füsse bleiben geschlossen; Axt sitzt über `axe_anchor` in der Hand.
- [ ] Ozelot: einzelne Ohren, vier unabhängige Beine, keine gespaltenen Pfoten; Biss, Aufrichten/Kratzen und Landung sichtbar prüfen.
- [ ] Nähte, schwebende Komponenten, Rückwärtsausrichtung, Bodenhöhe und Bounds mechanisch prüfen.

## Task 7: Pilotintegration und Laufzeittest

**Files:**
- Modify: `src/main/java/com/Momik/usless_mobs/client/ExactWeightedMobMesh.java`
- Modify: passende Renderer/Entity-Klassen nur nach bestandenem QA-Gate
- Modify/Create: passende Java- und Python-Tests

- [ ] Neue Kandidaten parallel unter versionierten Namen einbinden; aktive Pfade noch nicht löschen.
- [ ] Lauf-, Idle-, Hurt-, Angriffs- und Todesanimation an tatsächliche Entity-Zustände koppeln.
- [ ] Hitbox aus Modellklasse und sichtbaren Bounds ableiten, horizontal ausrichten und Bodenkontakt prüfen.
- [ ] Distanz-LOD, Animations-Update-Rate und Mesh-Caching messen; keine per-Frame-Allokation oder wiederholte GLB-Dekodierung zulassen.
- [ ] `python -m pytest tools/mob_tripo/tests -q`, relevante Java-Tests und `.\gradlew.bat build` ausführen.
- [ ] Im echten Client beide Piloten von vorne/hinten/seitlich sowie in Bewegung, Angriff und Tod prüfen.
- [ ] Erst nach sichtbarer Abnahme aktive Ressourcen umschalten; vorherige Version als Rollback behalten.

## Task 8: Gestaffelte Migration aller Mobs

**Files:**
- Modify: `Modelle/Exports/model_qa/tripo_migration_manifest.json`
- Modify: jeweilige versionierte Modell-, Animations- und Rendererdateien

- [ ] Humanoide: Frost Stray, Coral Drowned, Witch Boss.
- [ ] Vierbeiner: Eisbär, Living Boss.
- [ ] Achtbeiner/Oktopoden: Cave Spider, Oktopus.
- [ ] Aquatische Tiere: Squid, Glow Squid, Axolotl, Giant Squid.
- [ ] Flugwesen: Helping Allay, Living Bat.
- [ ] Segmenttier: Corrupted Silverfish.
- [ ] Für jedes Mob exakt dieselben Gates wie bei den Piloten anwenden; keine Sammelfreigabe allein aufgrund grüner Unit-Tests.

## Task 9: Release-Gate

**Files:**
- Modify: `docs/UMR_ACTIVE_PROJECT_STATE.md`
- Modify: Release-Dokumentation und CI nur nach vollständigem Clienttest

- [ ] Manifest enthält für jedes veröffentlichte Modell verifizierte Hashes, Quelle, Bones, Clips, Bounds, Hitbox und QA-Belege.
- [ ] Keine Platzhalterbilder, fliegenden Gesichter, gespaltenen Füsse, rückwärts laufenden Tiere oder falsch gehaltenen Waffen.
- [ ] Performancevergleich mit identischer Mobanzahl dokumentieren; Regressionen bei FPS, Frame-Time und Speicher ablehnen.
- [ ] Clean Build und Installation in einer frischen Instanz testen.
- [ ] Erst danach Version/Release erstellen und pushen; nie einen ungeprüften Alpha-Stand als „100% funktionierend“ bezeichnen.

## Akzeptanzkriterien

- Jeder animierte sichtbare Körperteil gehört genau einer sinnvollen Bone-Kette und besitzt normalisierte Gewichte.
- Kopf, Hände/Pfoten, einzelne Beine, Ohren, Schwanz-/Tentakelsegmente und Waffenanker lassen sich unabhängig bewegen, ohne Mesh-Risse oder fremde Mitbewegung.
- Bewegungsrichtung, Bodenhöhe und Hitbox stimmen aus allen Hauptansichten.
- Lauf-, Angriff-, Hurt- und Todesbewegungen wirken natürlich und entsprechen der Anatomie des jeweiligen Mobs.
- Aktive Texturen liegen korrekt auf den Flächen und behalten die genehmigte Gestaltung.
- Kein Kandidat wird ohne automatischen Bericht, Blockbench-Bilder und echten Clienttest veröffentlicht.
