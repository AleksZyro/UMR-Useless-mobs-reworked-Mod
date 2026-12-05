# Ozelot: Hals-/Brustkontrolle und verworfene Überkorrektur

Status: **needs-change, nicht 1:1, keine Runtime-Promotion.** Das Gesamtziel
bleibt aktiv. Diese Arbeit ersetzt keine Minecraft-Ressource oder Felltextur.
Alle Prüfungen liefen im Hintergrund, ohne App-Fokus oder Zwischenablage.

## Tatsächliche Formänderung

Beide isolierten Kandidaten unter `Modelle/Exports/` stammen direkt aus
`ocelot_front_paw_dorsum_20260907_v1`, nicht voneinander:

- `ocelot_throat_chest_20260907_v1`: ganzer Hals tiefer aufgebaut; ergänztes
  unteres Brustvolumen gehört dem Körper, nicht dem beweglichen Hals.
- `ocelot_throat_chest_20260907_v2`: an der Originalansicht orientierter Hals;
  fünf geordnete geschlossene Querschnitte statt überlappender Hals-Booleans.
  Der vordere Abschluss des zusätzlichen Körper-Brustvolumens liegt höher.

Jeweils nur `body` und `neck` geändert. 30 übrige Besitzer, Eltern, Pivots,
Kamera und bisherige starre Referenzpose erhalten. Der alte ganze Körper ist
Basis des Körper-Unions, kein neuer konvexer Ersatz des gesamten Rumpfs.
32 hintere Kontrollvertices bleiben bis auf Blender-Float-Rundung erhalten
(maximaler nächster-Vertex-Abstand `1.2850296964856152e-7`). Das beweist keine
unveränderte sichtbare Oberfläche oder korrekte Anatomie.

Die erste V2-Erzeugung scheiterte an einer degenerierten Boolean-Fläche und
erzeugte keine Kandidatdateien. Blender lieferte dabei trotz Python-Traceback
Exitcode 0. Weitere Aufrufe verwenden `--python-exit-code 1`; der erfolgreiche
V2-Aufbau verwendet einen zusammenhängenden Hals-Loft. V1 bewahrt seine
ursprünglichen Konstruktionsskripte; die heutige Standardkonstruktion ist wegen
dieser Methodenänderung nicht bytegleich mit V1.

## Korrigierte Diagnose

Die vorige pauschale Vermutung „Hals zu lang, kürzen“ war nicht belegt. An den
drei tatsächlich sichtbaren unteren Halsstellen fehlte der Baseline Volumen:
ihre Kontur endete 17–40 Quellenpixel oberhalb der Originalvorlage.

Eine weitere Falle: In der Baseline-Front füllte der dahinterliegende Schwanz
einen Bereich unter dem Körper. Die Gesamt-Alpha-Hülle konnte deshalb nicht
belegen, dass dort Brustvolumen existiert. Tatsächliche tiefengeprüfte
Besitzer-Farbrender trennen jetzt Körper, Hals, Kopf, Kiefer, Beine und Schwanz.
Die Quellen-Brustkontur darf wiederum nicht aus der hellen Fellfläche abgeleitet
werden. Farbe, Oberfläche und sichtbarer Besitzer bleiben verschiedene Befunde.

## Reale Konturen bei unveränderten Vergleichskameras

Quelle: `reference-original.png` (830×358) und `reference-sixview.png`
(1536×1024). Pixelzentren `i+0.5`; der nächste Renderpixel liegt in X um
`+0.25` Quellenpixel versetzt. Rot-minus-Blau-Schwellen 8/12/20 und Render-Alpha
96/128/192. Nur die untere Kontur wird interpretiert; obere Schnittstellen
werden nicht als Messung ausgegeben. Manuelle Quellenunsicherheit ca. 2 px
im Original und 3 px in den generierten Seitenansichten.

Signierter unterer Randversatz, Render minus Quelle, in Quellenpixeln:

| Ansicht / Spalte | Baseline | V1 | V2 |
| --- | --- | --- | --- |
| Original 650.5 | −40.25…−39.25 | +22.25…+23.75 | −4.25…−3.25 |
| Original 660.5 | −32.75…−31.75 | +18.25…+19.25 | −3.25…−1.75 |
| Original 670.5 | −18.25…−16.75 | +29.25…+30.25 | +3.75…+5.25 |
| Links 510.5 | −44.75…−43.25 | −0.75…+0.25 | −21.25…−19.75 |
| Links 520.5 | −44.75…−44.25 | +1.25 | −14.25…−13.75 |
| Links 530.5 | −45.75 | +9.75 | −11.75 |
| Rechts 940.5 | −44.75…−44.25 | +8.75 | −10.25 |
| Rechts 960.5 | −43.25…−42.75 | −0.25 | −22.25 |

V1 passt die Seiten lokal besser, überschiesst aber das Original deutlich.
V2 reduziert die Originalabweichung, **löst den Nebenansichten-Konflikt nicht**.
Keine globale Ähnlichkeitszahl, unabhängige Holdout-Prüfung oder bestätigte
Kamerarekonstruktion. Original ist Displaypose; die sechs anderen Vergleiche
benutzen die Ruhepose. Unterschiedliche generierte Posen und provisorische
Registrierungen sind nicht als bewiesene geometrische Unmöglichkeit auszugeben.

V2-Bericht: `throat-contour-review-v2.json`, 22 Zeilen, 16 gültige und 6 bewusst
erhaltene ungültige Verdeckungskontrollen. Original 630.5/640.5 und Rechts 920.5
schneiden Vorderläufe an; sie sind keine Halsmessung. Der erhaltene ältere
`throat-contour-review.json` hat zu enge Seitenfenster und meldet dort fehlende
Baselinekonturen. Diese alten Ausfälle nicht als Formmessung verwenden.

## Verschlechterung und offene Formentscheidung

Die zusätzliche Körperbrust wirkt in Front und Original schräg weiterhin wie
eine hängende Platte. Der gleichfarbige Hals-/Körper-Kontrollrender reduziert
die Materialtrennung, beseitigt diesen Eindruck aber nicht. Die Grundform ist
damit ausdrücklich nicht freigegeben.

Die echte zentrale Quellen-Unterkante vorne liegt ungefähr bei y=306.5,
Kernbereich x=196.5…215.5 (Antialias-Rand ca. 193.5…217.5). Sie ist kurz und
flach, nicht der Beleg für einen spitzen Kegel. Der eigene tiefengeprüfte
V2-Körperpass endet nach seiner deklarierten Frontkamera bei y=303.125,
x=186.125…227.875. Das sind verschiedene Höhen unter noch provisorischer
Registrierung; keine automatische Verjüngung aus der hellen Fellzeichnung.

Auch die schräge „Platte“ darf nicht pauschal als Fläche vor Hintergrund
gewertet werden: Bei Kontrollzeilen 210.5/220.5/230.5/240.5 liegt unter dem
sichtbaren roten Körper in der Originalquelle farbiges Tier, nicht neutraler
Hintergrund. Falsche Überdeckung des hinteren Vorderlaufs bzw. unpassende
Flächenaufteilung ist getrennt von der äusseren Hülle zu prüfen. Ein lokaler
Konturgewinn rechtfertigt keine grössere unbelegte Brustmasse.

Nächster Formschritt: registrierte Brust-Endkontur und Körper-/Beinüberdeckung
gemeinsam prüfen, dann das zusammenhängende Brustprofil rekonstruieren. Nicht
erneut nur Halslänge skalieren oder die helle Fellfläche extrudieren. Schädel,
Stirn, Augenöffnungen, Schnauze, Ohren, Beine, Pfoten und Schwanz bleiben offen.

## Frische Verifikation

- 25 relevante Unit-Tests bestanden: Halsaufbau, erhaltene Besitzer/Pivots,
  geordneter Loft, Schädel/Nasen-Konstruktion, Pfoten-Baseline und Konturmessung.
  Ein erster Sammelaufruf enthielt zwei falsche Testmodulnamen; nach Abgleich mit
  tatsächlichen Dateien lief die vollständige Auswahl erfolgreich.
- Beide Kandidaten: je 14 echte Standardcaptures, 62 statische Pivotprüfungen.
- 40 Bild-/Mesh-Hashbindungen kontrolliert: 28 Standardcaptures plus je drei
  Besitzerkontrollen der Baseline, V1 und V2 sowie drei V2-Materialkontrollen.
- Main hat V2 als Ganzes, alle sechs Ruheansichten, die aufgehellte statische
  Display-Unterseite sowie Besitzer-/Materialkontrollen tatsächlich angesehen.
- V2-GLB-Wiederimport: 32 Besitzer, 2776 Dreiecke, gleiche Namen/Eltern/
  Flächenzahlen, Weltvertexfehler 0.0. Bericht und Artefakthashes frisch gebunden.
- Nicht geprüft oder freigegeben: Bewegung, natürliche Animation, Blockbench,
  Minecraft, Hitboxen, Performance, finale Textur, globale Referenztreue.

```text
after-parts.json 7bebc50498341f7fb4c84601739b17c0b00ec0e049645fbb4ccbe405cc24d153
reference-display-pose.blend ee255c6ad9fcede67f74357c769051a101a167030ee18d6a4135ee7b6a1ba3ca
reference-display-pose.glb 9d738836064e81e409aeffaf38b9cfbd962c67aa5a82da45279b07114b194397
```

Der Referenzmodellierungs-Skill wurde angewandt; keine Trainings- oder
100%-Garantie. Die hier korrigierten Diagnosefehler bleiben als überprüfbare
Gegenbeispiele für weitere Workflow-Verbesserung erhalten. **Gesamtziel aktiv.**
