# Ozelot: kostenloser Polygon-/Animationspfad, 3. September 2026

## Ergebnis und Grenzen

Ein echter animierter Blender→GLB→Blender-Test besteht. Eine separate graue
Ozelot-Formstudie mit 30 ganzen Polygonteilen und 1256 Dreiecken ist vorhanden.
**Nicht fertig, nicht bildgetreu freigegeben und nicht in Minecraft integriert.**
Das Ozelot-GLB enthält ausdrücklich noch keine Animationen und keine Felltextur.
Lauf-, Kampf-, Hitbox-, Vorwärtsrichtungs- und FPS-Tests im Spiel stehen aus.

Die neue Darstellung erlaubt geformte Polygonquerschnitte statt immer weiterer
Quader. Das verbessert die technische Modellierbarkeit; es garantiert weder
automatischen 1:1-Nachbau noch Tripo-Parität. Die geforderte Referenzqualität ist
mit diesem Kandidaten noch nicht erreicht.

## Werkzeuge / Schutz

- Blender 4.5.9 LTS, Build `8bf95cbd38d1`, offizielles Windows-ZIP, GPL-Lizenz geprüft.
- ZIP-SHA256: `41da973b9bf95bb312cbeff4d1982feb13259b43c821686b9bafea4dfe5477cf`.
- Portable Installation im Workspace: `UmR/.tools/b459/blender.exe`.
  Ursprünglicher langer Extraktionspfad führte beim Export zu einem fehlenden
  Python-Modul bei 260 Zeichen Pfadlänge. Nur unsere portable Installation wurde
  in den kürzeren Pfad verschoben; ZIP/Prüfsumme und Fehlversuche bleiben erhalten.
- Ausschliesslich Hintergrundprozesse, kein Fensterfokus, keine Spielbefehle,
  keine bezahlten Dienste und keine Änderung von Systemrichtlinien.
- Keine Laufzeitressourcen, bestehenden Modelle oder staged Änderungen ersetzt;
  kein Commit, Push, Release oder neuer Minecraft-Build.

## Tatsächliche technische Prüfungen

`tools/free_mesh/` enthält Builder, Validator, Tests und Roundtrip-Prüfer.

1. Acht unittest-Tests bestanden; fehlende Implementierungen zuvor mit erwarteten
   Fehlern getestet. Prüfen ganze geschlossene Teile, anatomische Zuordnung,
   Ruhe-Bodenkontakt, Vorderseite im Autorenraum und fehlerhafte Messberichte.
2. Animierter Testkörper: `Modelle/Exports/free_mesh_probe_20260903_v3/`.
   Drei Teile, 28 Dreiecke, ein Clip; zehn Zeitpunkte einschliesslich Frame 13.5.
   Maximaler Weltpunktfehler `4.382562985972387e-07` bei Grenzwert `1e-5`.
   Maximale Änderung paarweiser Abstände im starren Teil `6.481419800863364e-08`.
   UV-Dreieckssignaturen und dekodierte Texturpixel stimmen überein.
   `probe-motion.gif` stammt aus 13 tatsächlich gerenderten Timeline-Frames.
   Start/Mitte/Ende und Original-/Import-Mittelbild angesehen; kontinuierliche
   GIF-Wiedergabe nicht unabhängig geprüft. Renderpixel sind laut
   `pixel-comparison.json` **nicht exakt identisch**; kein Pixelidentitätsanspruch.
3. v2-Testkörper scheiterte an Frame 13.5: Original-Bezierkurve und gebackene
   GLB-Spur wichen um 0.003666 ab. v3 verwendet explizite lineare
   Quaternion-Samples; Toleranz nicht gelockert.
4. Ozelot v3: echter Import der exportierten GLB-Datei in einem neuen
   Hintergrundprozess; 30 Namen, Elternbeziehungen und Dreieckszahlen pro Teil
   erhalten. Bidirektionaler Weltpunktmengenfehler maximal `0.0`.
   Das prüft die Ruhepose, **nicht Gelenkkollisionen während einer Animation**.
5. `verify_umr_project_truth.py`: PASS. Dessen 8 Bones / 101723 Dreiecke /
   4096×4096-Signatur gehört zum aktiven Corrupted Silverfish, nicht diesem Ozelot.

## Ozelot-Dateien

Verzeichnis: `Modelle/Exports/ocelot_free_form_20260903_v3/`.

- `ocelot-rest.blend`: ganze Teile und Hierarchie in symmetrischer Ruheform.
- `ocelot-rest.glb`: unanimierter Geometrieexport, 82748 Bytes.
- `ocelot-reference-pose.blend`: statische Standvariante mit versetzten fernen
  Pfoten; Zweiglied-IK bei unveränderter Schulter-/Hüftposition und Gliedlängen.
- `ocelot-review-scene.blend`: editierbare Dreiviertelszene mit Kamera und Licht.
- `three-quarter.png`, `side.png`, `front.png`, `rear.png`, `head.png`: echte
  Blender-Renders; alle fünf angesehen. Front und Rücken jetzt vollständig gerahmt.
- `form-report.json`, `roundtrip-report.json`: tatsächliche Messungen/Status.
- `ocelot_geometry_source.py`, `blender_ocelot_source.py`: Quellen vom Laufstart.

GLB-SHA256: `dcd9c7f9111f5c905b2347685238520f8c267016f2344d136f96622549c0f1f5`.
Geometriequellen-SHA256: `0bc0bef56d5631d3a1df9a7368c45e7d561105ddab883eced00c450d09df0b42`.
Autorenraum: +X nach vorne, Z nach oben. Blender-Roundtrip stimmt; die spätere
Umrechnung in Minecraft wurde hier nicht implementiert oder geprüft.

## Visuelle Bewertung / nächster Schritt

Referenz: `codex-clipboard-05714308-4553-432f-9e30-9a2e62261e3a.png`, unverändert.
SHA256: `2d70b339938272b3a1f335fead9e54a7d06786ecbfce037daaa4039e86ced371`.

Die v1/v2-Gelenkkappen blieben sichtbar plattig. Deshalb wurde in v3 nicht bloss
weiter detailliert: Der Rumpfquerschnitt selbst umfasst nun die breitere Hüfte
und Schulter. Die Silhouette ist trotzdem noch unzureichend:

- spitzige Schulter-/Keulenübergänge statt der ruhigen Referenzkontur;
- Kopf und Schnauze zu blockig/breit, Augen nur diagnostische Marker;
- Pfoten noch einfache keilförmige Volumen ohne passende Zehenkontur;
- Flanke zu gleichmässig, Kamera/Standpose nur Annäherung;
- keine kalibrierten Landmark- oder Silhouetten-Abweichungswerte vorhanden.

Nächste Arbeit ist das dokumentierte Kamera-/Landmark-Fitting und eine andere
Gelenkanschluss-Konstruktion anhand dieser Konturen, nicht weitere blinde
Detailwürfel. Keine Formfreigabe aus grünen Tests ableiten. Erst nach Formreview
folgen Fell/UVs und Idle, Start, Walk, Stop, Biss, Kratzen, Hurt, Death; danach
separater opt-in Forge-Renderer und echte Spiel-/Performanceprüfung.

Die Referenzmodellierungs-Skill-Regel hat den Darstellungswechsel und die
Trennung von Formfreigabe und Animationsfreigabe bestimmt. Der installierte
Skill selbst wurde in diesem Schritt nicht geändert.

Provenienzhinweis: Im v1-Render wurde der Quellenhash erst am Ende erfasst,
während die Quelle bereits für v2 geändert wurde. v1 daher nicht als
reproduzierbaren Quellenbeleg verwenden. v3 sichert Quellen vor dem Modellbau.
