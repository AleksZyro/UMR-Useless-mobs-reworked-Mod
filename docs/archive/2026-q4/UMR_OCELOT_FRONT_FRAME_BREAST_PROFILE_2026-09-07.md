# Ozelot: Frontabgleich und vollständiges unteres Brustprofil

## Ergebnis und offene Form

Isolierte Prüffassung: `Modelle/Exports/ocelot_breast_profile_20260907_v1/` im aktiven Desktop-Worktree. **Needs-change, nicht 1:1; keine Runtime-Promotion.**

Eine einzelne tatsächliche Frontkontur ist jetzt näher an der Vorlage. Das ganze Tier ist damit ausdrücklich nicht freigegeben. Im echten Ganzkörperbild bleiben Hals und Brust zu plattenartig; Schulter-/Beinanschlüsse, Kopf/Gesichtsflächen, Pfoten und Schwanz sind weiterhin offene Regionen. Alle sechs Ruheansichten wurden angesehen, nicht lediglich konstruktive Tests ausgeführt. Keine neue Textur, Animation, Blockbench- oder Minecraft-Prüfung behaupten.

## Erst Kamera, dann Körper

Die Kamerakontrolle `ocelot_front_frame_20260907_v1` enthält die unveränderten Ruhe-Meshbytes aus `ocelot_throat_chest_20260907_v2`. Nur eine gemeinsame Frontskalierung und Translation wurden angepasst. Keine Änderung an Modell, Pose oder Rotation; keine separate Streckung einzelner Körperteile.

- Rotation bleibt `[[0,1,0],[0,0,1],[1,0,0]]`.
- Skalierung `124` → `128.7419576389379`.
- Translation `[207,-397]` → `[206.5,-404.3283049710055]`.
- Entwicklungspunkte: zwei äussere Ohrkanten, beide Ohrhöhen und beide vorderen Sohlenhöhen, jeweils konservativ 2 Quellpixel Unsicherheit. Vier horizontale Pfotengrenzen waren aus diesem Kamera-Fit ausgeschlossen.
- Tatsächlicher 3×-Owner-Render: ausgeschlossene Pfotenbreiten-Endpunkte liegen ca. −0.67, −1.00, +2.00, +1.67 Quellpixel neben den Quellenmarkierungen. Ohrhöhe ca. +0.33, Sohlenhöhe ca. −0.33 Pixel. Das stützt den lokalen Frontabgleich, nicht die physische Erzeugerkamera oder die anderen fünf Ansichten.

Die neue Frontkamera gilt auch für beide Vorher-/Nachher-Kopf-Frontaufnahmen und die Ruhe-Front des neuen Brustentwurfs. Originalkamera und übrige Ruhekameras unverändert. Alle Formmesspunkte bleiben Entwicklungspunkte; keine unabhängige finale Validierung behaupten.

## Abtastfehler nicht als Anatomie behandeln

Am letzten belegten Pixelrand des alten Brustvolumens liefert der 3×-Render je nach Alphathreshold ungefähr 25 oder 43 Quellpixel Breite. Die gewählte letzte Zeile wechselt dabei. Diese instabile Messung ist erhalten; sie rechtfertigt nicht, nur den passenden Threshold auszuwählen.

Zwei echte 12×-Render mit unveränderter Geometrie, Pose, Kamera und vollständigen Tiefen-Verdeckern wurden erzeugt: einmal nur untere Brust, einmal der gesamte Frontbereich. Beide liefern vorher ca. 43.1–43.3 Pixel Breite bei y=307.125. Die Quelle zeigt einen kurzen Kernrand von x=196.5 bis 215.5 bei y=306.5 (19 Pixel); die Antialias-Übergangszone ist etwa 24 Pixel breit. Die Höhe war somit bereits innerhalb der Quellenunsicherheit. **Keine weitere pauschale Absenkung der Brust.**

Die lokale Verengungsabsicht bestand den deklarativen `width_change_gate.py` als `proposal_evidence_consistent`, nicht als anatomische Freigabe. Vollständige Quelldaten, Kamerabezug und Unsicherheiten stehen in `ocelot_front_frame_20260907_v1/breast-width-proposal.json`.

## Tatsächlicher neuer Aufbau

Nur `body` wurde ersetzt, 31 andere vollständige Besitzer einschliesslich Hals, Kopf und Gliedmassen blieben in Ruhe- und Displaypose identisch. Alle Eltern und Pivots erhalten. Der unveränderte ursprüngliche Rumpfkern stammt aus dem in V2 hashgebundenen `ocelot_front_paw_dorsum_20260907_v1/rest-parts.json`; die alte hängende Brust wurde nicht einfach mit einem zusätzlichen Körper überlagert.

Ein geordneter, geschlossener 4×8-Loft ersetzt den unteren Brustzusatz. Er besitzt eine kurze flache Endkante statt eines Punkts. Mindesthöhe Z=0.755 bleibt erhalten; Querschnitte und verdeckte Tiefe sind weiterhin Konstruktionshypothesen. Ein echter Mesh-Boolean verbindet diesen Loft mit dem Rumpfkern. Ein Convex-Hull-Ersatz würde eingezogene Querschnitte verfälschen und wird für diesen Operand nicht verwendet.

Tatsächlich gemessene letzte Owner-Zeile, alle Werte in Quellpixeln:

| Threshold | Vorher Breite | Nachher Breite | Nachher y |
| --- | ---: | ---: | ---: |
| 96 | 43.250 | 20.583 | 307.125 |
| 128 | 43.250 | 20.417 | 307.125 |
| 192 | 43.083 | 20.583 | 307.042 |

Quell-/Bild-/Meshhashes, Endpunkte und exakte Detektionsregel: `breast-width-review.json` im neuen Entwurfsordner. Dies bestätigt die lokale Veränderung; der längs verlaufende Hals-/Brustübergang bleibt sichtbar zu beurteilen.

Die bisherigen Halskonturen sind durch die Körperänderung nicht verbessert: drei Originalspalten weiterhin ca. 2–5 Pixel Abweichung, fünf gültige Seitenkontrollen weiterhin ca. 10–22 Pixel zu hoch. `throat-contour-review-v2.json` enthält alle 16 gültigen und 6 ungültigen Zeilen, einschliesslich abgeschnittener Quellenkontrollen. Nicht aus den gültigen Spalten eine ganze Halsfreigabe ableiten.

Zusätzliche, noch nicht anatomisch freigegebene Fehlstellenkontrolle im Original: Bei x=630/635 bleibt die Quell-Foregroundfolge von y=150 bis 274 zusammenhängend; der aktuelle Render hat dort Unterbrechungen (ca. y=227–238 bzw. 214–247). Die Ursache muss anhand der fernen Vorderbeinkette, ihrer Pose und der Hals-/Brustverdeckung bestimmt werden. Nicht automatisch Brustvolumen in diesen Bereich auffüllen. Der einfache R−B-Kontrast der Quelle ist keine automatische Teilezuordnung.

## Prüfungen und Integrität

- Frische neun fokussierte Python-Module: zunächst 36 Tests bestanden; danach zwei konkrete Regressionen ergänzt (andere Kamera, tatsächliche Lofttopologie). Vollständiger Nachlauf **38 Tests bestanden**. Keine Testzahl als Bildähnlichkeit ausgeben.
- Native Blender-Regression: L-Prisma mit echter konkaver Mesh-Union, analytisches Volumen 3.081; gemessen `3.080999972105028`, geschlossen und verbunden. Separater Hull-Kontrollkörper 3.5. Blender 4.5.9 LTS mit `--python-exit-code 1`, Exit 0.
- 24 tatsächliche Capture-/Meshbindungen der Frontkontrolle und des neuen Brustentwurfs frisch nachgerechnet; Quellreferenzen und alter Rumpfkern unverändert, Frontkameras konsistent.
- Alle sechs gespeicherten Threshold-Messzeilen aus `breast-width-review.json` anschliessend unabhängig aus den gebundenen PNGs neu berechnet: `BREAST_WIDTH_REPORT_RECALCULATED_PASS`.
- 62 statische eingebettete Pivotprüfungen beim Bau; kein Bewegungsnachweis.
- Statischer GLB-Wiederimport: 32 Besitzer, 2750 Dreiecke, Eltern-/Dreieckszahlen identisch, maximaler Weltpunktfehler 0.0. Kein Animations-/Minecraft-Nachweis.
- `after-parts.json`: `18405de8bafbf94a38f5f27fc67ca561ecda43d06f51408d5bb7da0af525d7ba`.
- `rest-parts.json`: `f41a7ba44f2db0baaef68bbccfae5dc005fc28f41d2d46d8acc6019eafdf13ad`.
- GLB: `32a9ce88922f1103d5b5fdc9359cb575eb91e03f672bec2db7eb7d8c78ee9473`.

Blender erzeugte alle Bilder im Hintergrund. Keine Fenster fokussiert, keine Zwischenablage benutzt, keine Original-/Runtime-Datei ersetzt, nichts veröffentlicht.

## Präzisierung des Referenzskills

`minecraft-reference-modeling/references/comparison-provenance.md` präzisiert nun den belegten letzten-Zeilen-Fall: Alphaänderung kann auf eine andere Zeile einer schrägen Fläche springen; dann Geometrie/Kamera/Pose/Owner erhalten und wirklich dichter rendern, nicht das PNG vergrössern. Alpha allein beweist keine andere Fellfarbe oder anatomische Teilfläche.

Vorheriger Skill und Referenztext gesichert unter `skill-before-sampling/` im neuen Export. Einstiegspunkt, Revision 10, übrige Regeln und automatische Auswahl bleiben unverändert. Strukturvalidator: `Skill is valid!`.

Luna-Baseline an anderem Tatzenfall: verweigerte korrekt eine unbelegte Verbreiterung, behandelte die zwei höheren Thresholds aber bereits als belastbar und vermutete eine anders gefärbte Teilfläche; keine echte dichtere Renderkontrolle vorgeschlagen. Deshalb nur eine enge Präzisierung, kein kompletter neuer Workflow.

Frischer Luna-Gegenfall an einer Ohrspitze: fordert echtes höher aufgelöstes Rendering bei unverändertem Mesh/Owner/Kamera. Der erste Testprompt liess die Werteinheit offen; der Agent rechnete die bereits normalisierten Werte irrtümlich nochmals um. Nach ausdrücklicher Einheitenklarstellung korrekt: lokal stabile Kante nicht weiter verschmälern, keine Gesamtfreigabe. Dies ist ein begrenzter Verhaltensnachweis, **kein Training der Modellgewichte und keine 100-%- oder Generalisierungsgarantie**.

## Nächster notwendiger Formschritt

Nicht weiter diese inzwischen lokal passende kurze Brustkante verengen oder absenken. Stattdessen die ganze Hals-/Brust-/ferne-Vorderbein-Verbindung im Original und beiden Profilen auflösen: tatsächliche negative Räume, Pose und überdeckende Besitzer gemeinsam prüfen. Die weiterhin abgelehnten Kopf-, Bein-, Pfoten- und Schwanzregionen bleiben im Gesamtziel; sie gelten nicht als richtig, nur weil sie in diesem Kontrollschritt unverändert waren.
