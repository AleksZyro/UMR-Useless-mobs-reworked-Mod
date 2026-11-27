# Ozelot: Form, Kamera und Vergleichspose getrennt

Status: **needs-change**. Weder v17 noch dieser Versuch entspricht dem verlangten 1:1-Ergebnis. Kein Release und keine Änderung an geladenen Modressourcen.

## Referenzen und Kandidat

- Originalbild: `Modelle/Exports/ocelot_reference_pose_20260905_v3/reference-original.png`, 830×358, SHA-256 `a41ca1beb0f77d705b14fc0e9336a8267e2eea13a48a7f30f653d9ca613f8712`. Unverändert kopiert, nicht generiert oder verzerrt.
- Baseline: `Modelle/Exports/ocelot_longitudinal_limbs_20260905_v3/after-parts.json`, SHA-256 `ea5c5e711d1c65df408364eb77b17866678ac0e6ac24bf920ece7ba88576878f`.
- Neuer Ruhe-Pivot-Kandidat: `Modelle/Exports/ocelot_reference_pose_20260905_v3/rest-parts.json`, SHA-256 `dc173e94f3fb7fbb82f4be00a748194481174b3a91d20edc7c8c443616bdccf4`. Alle Vertices/Faces unverändert, vier obere Gelenkpunkte korrigiert.
- Separate Vergleichspose: `after-parts.json`, SHA-256 `fc7b6c74e4fe08447e9e2fd42a13cfbffc3e78a8c7e30e6ed70a50e547172198` im selben Ordner. Nicht als Ruhemodell oder fertige Animation importieren.

## Untersuchung

Ein unveränderter Ganzkörper-Fit an Schwanzende, Ohren und nahen Pfoten lief auf eine Kamera unterhalb des Modells hinaus. Mehrere plausible Initialisierungen änderten daran nichts. Das verwirft diesen Fit, beweist aber keine Inkonsistenz der generierten Vorlagen: Form, Pose und Korrespondenz sind nicht vollständig bestimmt.

Separater Versuch mit milder Körperabsenkung und nach hinten gesetzten nahen Pfoten erlaubt eine aufrechte Kamera. Zweiknochen-IK dreht vollständige Beinbesitzer; unerreichbare Ziele werden abgewiesen statt durch Streckung erreicht. Die ferne Pfotenposition wird nur horizontal angepasst; alle Sohlen bleiben horizontal auf Z=0. Die Absenkung und nahen Pfotenwerte sind eine erklärte Posenhypothese, keine rekonstruierte Anatomie.

Der erste Render zeigte aufragende obere Beinkanten. Die ursprünglichen Schulter-Pivots lagen auf Z=1.72 trotz Oberkante bis 2.20, Hüften auf Z=1.52 trotz Oberkante bis 2.04. Neuer Vorschlag: vorne X=.94/Z=1.98, hinten X=−1.32/Z=1.85, Y unverändert. Ray-Paritätstests prüfen jeden Punkt sowohl im oberen Bein als auch im Rumpf. Das allein bescheinigt keine schöne Oberfläche oder kollisionsfreie Animation.

Eine starre Kopf-Drehstudie (Raster X −12…4°, Y −12…12°, Z −35…−5°, jeweils 2°) ergab für vier erklärte Ohr-/Irispunkte den Versuch XYZ −6/−6/−27°. Alle Kopfbesitzer werden gemeinsam um den vorhandenen Kopf-Pivot gedreht. Korrespondenzen behalten ihre ursprünglichen Vertexindizes; ein gedrehter Ohrpunkt wird nicht durch die dann höchste Ecke ersetzt.

## Sichtbarer Restfehler

| Region | Prüfung am tatsächlichen Render | Status |
| --- | --- | --- |
| Blickrichtung | Beide Augen sichtbarer; Iris-Punktfehler in der angepassten Kamera von 34.66/23.62 auf 1.69/7.23 px | Posenversuch näher, kein Formnachweis |
| Ohren | Paarlage noch abweichend, Punktfehler 11.71/6.32 px | needs-change |
| Kopf/Schnauze | Weiter grober Schädel und vereinfachte Wangen-/Schnauzenflächen | needs-change |
| Schulter/Hüfte | Aufragende Oberkanten durch höhere Pivots reduziert, aber grosse plattenartige Massen bleiben | needs-change |
| Pfoten | Bodenlage technisch erhalten; Konturen und Zehen weiterhin grob | needs-change |
| Fell | Nur einfarbige Prüfmaterialien, keine finale Zeichnung | unverified |

Alle genannten Punkte wurden inzwischen für Kamera/Pose betrachtet oder angepasst und sind **Entwicklungsdaten**, keine unabhängige Validierung. Markierungsunsicherheiten stehen im `camera-fit.json` (3–5 px). Die Original-Sechsansichten wurden nicht durch diesen Versuch ersetzt oder als falsch erklärt.

## Tatsächlich ausgeführte Prüfungen

- 25 Tests: Referenzpose, Längsquerschnitte, Seitenprofile, orthografischer Kamerafit. Neue Tests zuerst fehlgeschlagen, dann bestanden.
- Maximale Änderung interner Vertexabstände über alle 41 Besitzer einschließlich Kopf: 6.66e−16.
- Blender-Projektion gegen die deklarierte Kamera: unter .001 Quellpixel. Render 1916×972, zusätzlicher unverzerrter Rand verhindert abgeschnittenen Schwanz. Vorher/Nachher identische Kamera und Materialien.
- Statischer Blender→GLB→Blender-Test: 41 Teile, gleiche Eltern und Dreieckszahlen, maximaler Weltpunktfehler 0.0. GLB SHA-256 `fae835e4a8a3e70e814bf2817177524855efc1a43bcfd8da2ae318175a99e9a7`.
- Drei PNGs vollständig decodiert; sechs lokale HTML-Ressourcen vorhanden. Hintergrund-Renderer benutzt, Minecraft nicht fokussiert.
- Projekt-Wahrheitsprüfer bestanden. Keine Animation, Hitbox, Laufzeit oder Übereinstimmung aller Ansichten bestätigt.

Die neue Methode trennt Posenprobleme von Mesh-Verzerrungen. Sie löst die verbleibende Formabweichung noch nicht. Eine nächste Formänderung benötigt echte Konturkorrespondenzen der noch falschen oberen Beinkörper und des ganzen Kopfes; keine beliebigen Detailwürfel und keine 1:1-Behauptung aus Punktfehlern.
