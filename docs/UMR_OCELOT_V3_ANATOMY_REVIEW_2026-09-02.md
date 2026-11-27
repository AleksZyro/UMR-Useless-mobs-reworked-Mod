# Ozelot v3 – erster nativer Anatomie-/Fellkandidat

## Tatsächlich umgesetzt

`tools/mob_tripo/ocelot_anatomy_v3.py` baut einen getrennten Kandidaten auf dem unveränderten v2-Quellgenerator auf. Die äusseren Schulter-/Hüftplatten, Rückenauflagen und aufgesetzten Rosettenwürfel wurden entfernt. Neun abgestufte Brust-, Rippen-, Taillen- und Beckenmassen ersetzen den bisherigen Rumpf. Gesicht, Ohren, Kiefer und dreiteilige Beine behalten ihre bisherigen unabhängigen Bone-Zuordnungen.

Die neue 256×256-Pixeltextur wird deterministisch als native Pixelgrafik aufgebaut; die bereits mit ChatGPT generierte Anatomievorlage dient als Designreferenz, nicht als direkt importiertes Texturatlas. Erster Versuch hatte dieselben Rosetten auf fast allen Körperteilen. Nach Sichtprüfung wurden Kopf-/Beinmarkierungen und Schwanzmaterial getrennt: kleinere Kopfmarken, längliche Beinflecken und vorhandene Schwanzbänder. Die Generation ersetzt keine bestehenden Kandidatenverzeichnisse.

| Eigenschaft | v2-Referenz | v3-Fellkandidat |
| --- | ---: | ---: |
| Starre Bones | 26 | 26 |
| Dreiecke | 3’132 | 1’368 |
| Textur | 64×64-Palette | 256×256-Atlas |

Weniger Dreiecke sind kein gemessener FPS-Gewinn. Grössere Textur oder mehr Farben sind ebenfalls kein Qualitätsnachweis.

## Dateien und sichere Probe

- Erster Versuch: `Modelle/Exports/ocelot_v3/anatomy_candidate/`.
- Aktueller geprüfter Kandidat: `Modelle/Exports/ocelot_v3/anatomy_fur_candidate/` mit `ocelot-source.bbmodel`, `ocelot-rig-review.bbmodel`, `ocelot.skinmesh`, `ocelot.png`.
- Mesh-SHA256: `DBCEA84F9F1E05287F47ACBDDF7ABAE0DDAC01BFD4ACE391C2F5955FF1F41BFB`.
- Textur-SHA256: `BFC339BC78117A0C979E1C7253AA82BF89C24DAB17E2C856A62AAD3DB53FCD21`.
- Beide echten Testläufe: `Modelle/Exports/model_qa/ocelot-v3-anatomy-20260902/` und `Modelle/Exports/model_qa/ocelot-v3-fur-20260902/`.

Der bestehende Runner akzeptiert nun explizite projektinterne `OcelotCandidate`- und `OcelotTexture`-Pfade. Standardkandidat bleibt v2. Quell- und Buildtexturen werden unabhängig gesichert, die gebaute Textur wird gegen den Kandidatenhash geprüft und anschliessend zusammen mit den Meshes wiederhergestellt. Ein isolierter Fehler-Test übt beide Restorefälle einschliesslich eines von Fake-Gradle bereits ersetzten Build-PNG aus.

## Verifikation

Beide unsichtbaren Clientläufe erfolgreich: erster 1m 16s, zweiter 1m 19s. Je 42 Bilder und 42 Pose-Dateien bestehen die Matrix-/Frame-Metadatenprüfung mit null Tick-Abstand. Neuer Fellkandidat: maximaler Matrixfehler 2.304501563327177e-07. Der Runner bestätigt Originalwiederherstellung. Die Quelltextur ist erneut bytegleich mit dem Backup (`4491EE68D09D5D9942F50699058C36F8CCD42780223AB7FFEF63AB14E27E8B69`).

75 fokussierte Tests bestehen, darunter v2-Exportgleichheit, starre Einzelzuordnung, Textur-/UV-Gültigkeit, statische Körperzentrierung und Abdeckung durch die vorhandene 1.70×1.15-Hitbox. Zwei bestehende Pillow-Warnungen. Der ursprüngliche neue Test auf eine beliebige Anzahl von mehr als 60 Farben wurde als ungeeigneter Qualitätstest durch räumliche Prüfungen auf nicht-einfarbige Fellflächen ersetzt; die Palette wurde nicht künstlich zum Bestehen vergrössert.

## Sichturteil: Verbesserung, noch keine Freigabe

Tatsächlich betrachtet: erster Kandidat vorne, seitlich im Stand, Lauf 140, Kratzen 221; zweiter Kandidat Seitenstand und Kratzen 221. Alte äussere dunkle Platten und gleichmässiges Streifenraster sind weg; Taille lesbarer, Schwanz wieder gebändert. Die Unterteilung bleibt im gezeigten Kratzframe zusammenhängend. Kein Beweis für alle Gelenkextreme oder vollständige Kampfqualität.

**Weiterhin zu kantig:** Brust/Becken erscheinen noch als grosse rechteckige Massen. Hals-/Wangenübergang und Pfoten sind zu grob; Rosetten sind noch schematisch. Der generierte Entwurf ist qualitativ nicht vollständig erreicht. Keine automatische Übernahme, kein Release/Push, keine Blockbench-Editorfreigabe.

Nächster fachlicher Schritt: anatomisch angewinkelte, vollständig starre Körper-/Gliedmassenstücke und subtilere Übergänge. Vor Verwendung von Cube-Rotationen deren Export im vorhandenen `rigid_cuboid_runtime.py` ausdrücklich prüfen; nicht voraussetzen, dass der bisherige achsenparallele Exporter sie erhält. Die Gruppen und Pivots müssen Editor und Laufzeit weiterhin übereinstimmend abbilden.
