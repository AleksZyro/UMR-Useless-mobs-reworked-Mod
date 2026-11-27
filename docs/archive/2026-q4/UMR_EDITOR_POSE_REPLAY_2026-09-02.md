# Blockbench-Replay der echten Pilotposen

## Externe Editorprüfung: Datenfreigabe ausstehend

Eine separate unsichtbare Chrome-Sitzung konnte am 2. September die offizielle
Blockbench-Webapp öffnen. Der anschliessende Import der lokalen Ozelot-Datei
wurde jedoch vor Ausführung durch die Sicherheitsprüfung abgelehnt: Für den
Zugriff des externen Webeditors auf nicht öffentliche Projektdateien fehlt die
ausdrückliche Datenfreigabe. **Keine Modelldatei wurde importiert/übertragen.**
Die eigens gestartete Browsersitzung wurde danach geschlossen. Nicht über andere
Dateiwege, Skripte oder indirekte Uploads umgehen. Vor erneutem Webimport die
ausdrückliche Zustimmung abwarten. Die Desktop-/Editorfreigabe bleibt offen.

## Ergebnis und Grenze

Die Dateien unter `Modelle/Exports/model_qa/pose-export-fixed-20260902/editor/`
enthalten je einen Clip `qa.captured_combat_replay` mit 89 echten Laufzeitsamples:

- `ocelot Captured Combat Replay.bbmodel`
- `rooted_husk Captured Combat Replay.bbmodel`

Sie sind separate **Free-Model-Reviewkopien**, keine GeckoLib-Produktionsmodelle.
Öffnen in Blockbench, in den Animationsmodus wechseln und den genannten Clip
wählen. Nur diesen Clip abspielen. Die eingebettete Textur bleibt erhalten.
Blockbench war bei der Prüfung nicht gestartet; der tatsächliche Dateiimport,
die UI-Wiedergabe und die visuelle Qualität sind deshalb noch nicht bestätigt.
Es wurde kein Fenster fokussiert und keine Eingabe automatisiert.

Die Samples sind Kampfaufzeichnungen mit dynamischem Kopftracking, keine
getrennten, geschlossenen Idle-/Lauf-/Angriffsclips. Zwischen Samples interpoliert
die Vorschau linear. Diese Zwischenbilder sind nicht gegen die Java-Kurve
verifiziert. Die Aufzeichnung enthält weder Entity-/Layer-Transformationen noch
das gehaltene Item; der leere `axe_anchor` wird hingegen vollständig geprüft.
Auch die vorher dokumentierte Ein-Tick-Differenz zum Aufnahmeaufruf bleibt offen.

## Geprüfte Koordinaten

Runtime-Bone-Matrizen arbeiten in Blöcken und Y-down. Die Reviewgeometrie wird
direkt aus dem Kandidaten auf Modellpixel/Y-up abgebildet:

`editor = diag(16, -16, 16) * runtime + (0, 24, 0)`.

Die ursprünglichen Reviewquellen wurden beim Runtime-Export unterschiedlich
skaliert: Husk horizontal 1,2 und vertikal 1,3; zusätzlich existieren
Zentrierungsversätze. Einfach dieselben Drehwinkel auf die unskalierten Quellen
zu schreiben wäre daher falsch. Die neuen Kopien verwenden die tatsächlichen
Kandidatenmasse für sämtliche vollständigen Cuboids und Pivots. Bone-Zuordnung,
Texturen und UVs bleiben unverändert; UVs werden zusätzlich gegen das Skinmesh
verglichen. Originaldateien und Runtime-Ressourcen werden nicht überschrieben.

## Unabhängige Nachweise

`tools/visual_qa/blockbench_pose_replay.py` erzeugt die Kopien und rekonstruiert
anschliessend jede Hierarchiematrix aus den geschriebenen ZYX-Euler-/Positionskeys.
Alle Vertices und auch geometriefreie Anker werden gegen die gespeicherten
Java-Matrizen geprüft. Maximale Vertexabweichung:

- Ozelot: `5.3015299770198254e-06` Modellpixel, 6264 Vertices × 89 Samples.
- Husk: `4.379441874924339e-06` Modellpixel, 15480 Vertices × 89 Samples.

`tools/visual_qa/verify_blockbench_replay.mjs` verwendet zusätzlich Three.js r129
und die unveränderten `BoneAnimator.displayRotation`-/`displayPosition`-Methoden
aus dem installierten Blockbench 5.1.6. Die Dateien werden nur gelesen; keine
Plugins, Profildaten oder Anwendungen werden verändert/gestartet. Das prüft die
Animator-Mathematik, **nicht** Blockbenchs Projektloader oder UI.

Quellnachweis: `app.asar`, `dist/bundle.js.map`, SHA-256
`3d47ca6d821694ef0747cd9832c658fc9f9e9cb6e6f7d391274b3a5d4839b10b`.
Relevante mitgelieferte Quellen: `js/animations/timeline_animators.js`,
`js/io/format.ts`, `js/formats/generic.ts`, `js/outliner/types/group.js`.
Free-Model verwendet den Default `ZYX`; Positionskanäle haben direkte Vorzeichen.
Die maximale unabhängig berechnete Matrixabweichung beträgt beim Ozelot
`7.329432483160758e-06`, beim Husk `4.378276246441715e-06`.

41 fokussierte Tests bestehen. Gezielte Negativtests erkennen falsche
UVs, verschobene Posen, einen verschobenen leeren Axtanker und NaN-Kanäle.
Kein neuer Java-Build nötig oder ausgeführt: Dieser Schritt ändert ausschliesslich
Offline-Werkzeuge, Tests, Reviewdateien und Dokumentation.

## Nächster Produktionsschritt

1. Reviewdateien tatsächlich in Blockbench laden und Bewegungen/Extremposen prüfen.
2. Saubere, getrennte Clips mit einer gemeinsamen Editor-/Runtime-Quelle erzeugen;
   die Aufzeichnung nicht als fertige wiederverwendbare Animation deklarieren.
3. Offiziellen GeckoLib-Export und Pilotintegration prüfen, inklusive Waffenanker,
   Entity-/Layer-Bewegungen, Trefferzeitpunkt und Bodenhöhe.
4. Erneuter echter Clientvergleich vor einer dauerhaften Kandidatenübernahme.

Weitere Zielteile bleiben aktiv: Textur-/Itemzuordnung, vollständige Toolchain-
Freigabe, AgentLoop/Codex-Konten-Integration und Duplikatinventar. Die ausstehende
Schreibfreigabe für die externe AgentLoop-Quelle und der fehlende OneDrive-
Clouddateianbieter wurden mit diesem Schritt nicht gelöst.
