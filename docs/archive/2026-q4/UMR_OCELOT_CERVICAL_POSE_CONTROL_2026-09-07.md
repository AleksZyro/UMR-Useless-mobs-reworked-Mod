# Ozelot: vorderer Rumpf und separate Hals-Haltungskontrolle

Stand: 7. September 2026. **Formprobe, weiterhin needs-change. Keine 1:1-, Animations- oder Runtime-Freigabe.**

## Aktuelle Artefakte

Kanonischer Worktree: `C:/Users/Andrin/Desktop/Projekte/UMR/slime/.worktrees/corrupted-silverfish-v3`.

- `Modelle/Exports/ocelot_anterior_torso_20260907_v1`: ganze vordere Rumpfkern-Verbindung neu gefasst; nur `body` verändert.
- `Modelle/Exports/ocelot_neck_pose_control_20260907_v1`: gleiche Ruhegeometrie, nur die Hals-Haltung verändert. Das ist die neueste diagnostische Darstellungsfassung, nicht ein freigegebenes Modell.
- Vorstufen `ocelot_mandible_profile_20260907_v1` und `ocelot_cervical_transition_20260907_v1` sind erhalten. Die hängenden frontalen Halsenden wurden dort reduziert; Brustkeil und eine Naht im Original-Blickwinkel blieben bestehen.

## Tatsächliche Befunde und Änderungen

| Bereich | Befund | Kontrolle / Ergebnis |
| --- | --- | --- |
| Vorderer Rumpfkern | Der übernommene Kern endete bei X=1.0 mit Halbbreite 0.45; der Hals ist dort schmaler. | Vollständige letzte Querschnittsschleife auf X=1.12 im Halsansatz geführt, 0.92-fach eingezogen. Hintere 40 Kernvertices sowie übrige Besitzer erhalten. Breite Rumpfkante im Render reduziert. Verdeckte Tiefe bleibt eine Konstruktionshypothese. |
| Halsnaht hinter dem Kopf | Gemeinsamer Ruhe-Querschnitt allein verhinderte die Naht nicht. Der Hals hatte im Display eine zusätzliche Drehung relativ zum Rumpf. | Ganze Halsgeometrie mit der starren Rumpftransformation dargestellt; Kopf, Augen, Ohren und alle übrigen Weltpositionen unverändert. Die schmale senkrechte Naht verschwindet im betrachteten Original-Render. Kein Beweis für alle Ansichten oder bewegte Gelenke. |
| Untere Brust | Der schräge hängende Brustkeil bleibt sichtbar. | Nicht als repariert markieren. Frühere reine Tiefenscherung erzeugte einen anderen Überstand und wird nicht übernommen. Eine passende Brustform muss mit Vorderbeinpose und Überdeckung zusammen geprüft werden. |
| Kopf, Beine, Pfoten, Schwanz | Gesamtes Tier bleibt deutlich von der Vorlage verschieden. | Keine Zustimmung aus lokalen Halsfortschritten ableiten. Keine abschliessende Felltextur oder Animation begonnen. |

Die Halskontrolle verändert **keine Ruheform**. Nur der vollständige `neck`-Besitzer erhält die Rumpftransformation. Der Kopf behält seine Weltlage durch eine kompensierende relative Gelenklage. Es entsteht dadurch noch kein getesteter Animationsclip.

## Prüfungen

- Sechs fokussierte Python-Tests frisch bestanden: vier für die Kern-Verjüngung, zwei für nichtmutierende starre Halskontrolle. Der erste Lauf vor Implementierung scheiterte an einem fehlenden Modul, nicht an einer nachgewiesenen Geometrie-Assertion; dies ist kein vollständig belegter TDD-Zyklus.
- Anterior-Kandidat: 14 native Blender-Aufnahmen; Original-Ganzkörper sowie alle sechs Ruheansichten persönlich angesehen. 62 statische Besitzer-/Eltern-Pivotprüfungen bestanden.
- Hals-Haltungskontrolle: vier native Vorher/Nachher-Aufnahmen bei gleicher Kamera. 31 statische Display-Gelenkverbindungen innerhalb beider zugehöriger Volumen. 31 übrige Besitzer unverändert.
- Blender 4.5.9 LTS: echter GLB-Export und Wiederimport, 32 Meshes, gleiche Elternhierarchie und Dreiecksanzahl. Symmetrischer Weltpunktmengenfehler 0.0, UV-Fehler maximal 2.9802322387695312e-08. Keine Behauptung identischer Vertex-Indizes nach Export.
- GLB-JSON unabhängig gelesen: 32 Mesh-Namen entsprechen exakt `after-parts.json`; kein Boden-Mesh. Artefakt-Hashes in `pose-export.json` und `roundtrip-report-v3.json` stimmen mit den Dateien überein.
- `exported-whole.png` und `after-whole.png` sind **nicht pixelidentisch**: 111 abweichende Pixel / 254 Kanalwerte bei 1692 × 748; maximale Kanalabweichung 172. Ursache nicht abschliessend untersucht. Sie dürfen nicht als identische Capture-Dateien deklariert werden.
- `source-size-model.png`: zusätzlich direkt mit Blender bei 830 × 358 gerendert, nicht aus einem bestehenden Bild zugeschnitten oder verzerrt. **Der Schwanz berührt darin links den Bildrand; diese Rasterprobe ist als vollständiger Konturvergleich ungeeignet.** Für die Gesamtvorschau `exported-whole.png` mit unverändertem 8-Pixel-Kamerarand verwenden. Die physische Kamera der generierten Vorlage ist weiterhin nicht bestätigt.

Die sechs Ruheansichten des Anterior-Kandidaten zeigen die gleiche unveränderte Ruhegeometrie der Halskontrolle. Sie sind **keine sechs neu gerenderten Display-Haltungen**. Rest, Display und Animation bleiben getrennt.

## Provenienz

Neueste Darstellungsfassung:

| Datei | SHA-256 |
| --- | --- |
| `rest-parts.json` | `1c2f7477fd62f592b7836d2936ed5147be1f838a5a45a774d082bd505c9b2075` |
| `after-parts.json` | `4d0c2afe2476bc922a4dbf1ea6deceea58c12960a78f82f1996af3a945446677` |
| `camera-fit.json` | `7f61223abd52ea7eb3a05040cba044afb84a50738ca567b1202ad2f808f28e47` |
| `reference-display-pose.blend` | `1774fa143a6bfbcfc2bf395462288ba1711a068132360d5ede1665bc52d62800` |
| `reference-display-pose.glb` | `960a2bdc6d5a6463942c3679d76e56481fdf5105f96bf84c7935dda551ee4914` |

`current_display_pose_override` in `camera-fit.json` dokumentiert die tatsächliche Halskontrolle. Frühere verschachtelte Posebeschreibungen sind Herkunftsangaben, nicht die letzte Halsmatrix. Kamera-Zahlen und Referenzbilder blieben unverändert.

Die ursprüngliche `blender_neck_pose_control.py` im Export bleibt als Build-Snapshot erhalten. `rebuild_neck_pose_control.py` ergänzt für neue, leere Zielordner die korrigierte Posebeschreibung; es wurde nicht als zweiter Build dieses Kandidaten ausgeführt.

## Skill-Auswertung

`minecraft-reference-modeling` bleibt Revision 12. Ein begrenzter unabhängiger Luna-Rohfalltest las nur fünf Anterior-Artefakte, ohne Kenntnis des späteren Hals-Kontrollergebnisses. Er hielt Material, Überdeckung und Pose als mögliche Ursachen offen und schlug eine Besitzer-/Clay-Kontrolle vor. Er wies die spezifische zusätzliche Halsdrehung nicht selbst nach. Das ist eine begrenzte Verfahrensprüfung, kein nachgewiesenes allgemeines Modellierungsvermögen.

Die vorhandenen Regeln zur Trennung von Pose und Form wurden angewendet. Keine redundante Skill-Erweiterung nur für eine neue Versionsnummer; keine Behauptung eines Trainings der Modellgewichte oder einer Immer-richtig-Garantie.

## Grenzen und nächster Formschritt

Der Brustkeil bleibt ungelöst. Die Vorlage ist ein generiertes Bild; ihre Nebenansichten sind nicht als vollständig konsistenter kalibrierter Bildsatz belegt. Unterer Brustrand, Vorderbeinüberdeckung und tatsächliche Haltung müssen gemeinsam verglichen werden. Die Modellbrust nicht aufgrund einer unklaren Fellkante pauschal kürzen und nicht noch einmal die verworfene reine Tiefenscherung übernehmen.

Keine Änderungen an Spielressourcen, keine Veröffentlichung, kein Minecraft-Fokus und kein Ersatz bestehender Blender-Benutzereinstellungen. Das Gesamtziel bleibt aktiv.
