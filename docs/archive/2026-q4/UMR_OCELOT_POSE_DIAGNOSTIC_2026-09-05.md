# Ozelot: Kamera-/Posenfehler korrigiert, Form weiterhin nicht freigegeben

## Konkreter Fortschritt

In `ocelot_reference_pose.py` wurden Ohren als Kamerapunkte verwendet und der Kopf **danach** zusätzlich gedreht. Der Kameravergleich bezog sich damit nicht mehr auf die tatsächlich gezeigte Kopfhaltung. `build_display_pose` führt die vollständige starre Vergleichspose nun **vor** der Kamerapunktextraktion aus und verwendet dieselbe Reihenfolge beim finalen Aufbau. Der Integrationstest ruft das echte `main` auf und vergleicht die eingespeisten Kamera-Fitpunkte mit den anschliessend gespeicherten Geometriepunkten.

Das kalibriert die ursprüngliche Kamera nicht nachträglich und beweist keine richtige Anatomie. Alte Ausgaben wurden nicht überschrieben. Die alte Vergleichspipeline bleibt ein freier Kamerafit auf einer expliziten Posenhypothese; die neue, getrennte Diagnose steht in `ocelot_pose_diagnostic.py`.

## Starrkörperdiagnose statt weiterer Formverzerrung

`fixed_rigid_pose.py` optimiert genau drei Rotationsfreiheitsgrade bei festem Pivot und unveränderter Kamera. Keine Translation, Skalierung, Spiegelung, individuelle Augen-/Ohrenverschiebung oder Vertex-Verformung. Leicht skalierte Initialmatrizen werden abgelehnt. Fit und ausgeschlossene Punkte sind getrennt; Rohpixelreste bleiben sichtbar, auch bei gewichteter Optimierung. Numerischer Abbruch und Konvergenz werden explizit gemeldet. Konvergenz ist keine Formfreigabe.

Zwei bestehende, abgelehnte Ruheformen wurden ohne Geometrieänderung untersucht:

- v2: hohe, nicht abgeschrägte Stirn.
- v3: nach vorne abfallende Stirnfläche.

Interne Dateien: `Modelle/Exports/ocelot_fixed_pose_audit_20260905_v1/`. Die beiden Unterordner `v2` und `v3` bezeichnen die bisherigen Formen, keine freigegebenen neuen Modellversionen. Beide verwenden exakt dieselbe übernommene globale Kamera. Kein separater Kopf-Kamerafit.

Die Bildpunkte sind wiederverwendete, näherungsweise Entwicklungsmarkierungen aus `ocelot_camera_observations.py`, am unveränderten Original in nativer Auflösung betrachtet. Unsicherheit 3–4 Quellpixel. Auch Stirn und Kinn sind **keine unabhängigen Holdouts**, weil sie bereits frühere Konstruktionen beeinflusst haben. Iris-Markierung und Modellpunkt beziehen sich auf die grüne Iris-/Pupillenregion ohne Augenweiss. Es wurde keine neue hochpräzise automatische Bildanalyse vorgetäuscht.

## Gemessener Befund

| Prüfung | Vorher | Nach starrer Anpassung |
| --- | ---: | ---: |
| Fünf Entwicklungs-Fitpunkte, Punkt-RMS | 6.355 px | 3.891 px |
| v2: ausgeschlossene Stirn-/Kinnpunkte, Punkt-RMS | 18.110 px | 14.913 px |
| v3: ausgeschlossene Stirn-/Kinnpunkte, Punkt-RMS | 6.365 px | 6.515 px |
| v3: nahe Stirnecke | 0.721 px | 5.554 px |
| v3: ferne Stirnecke | 6.438 px | 9.209 px |

**Disposition: nicht übernehmen.** Die etwa 5.37° zusätzliche starre Drehung verbessert Augen-/Nasenpunkte, aber nicht die gesamte Kopfform. V2 bleibt an der Stirn deutlich unpassend. V3 verschlechtert die ausgeschlossenen Diagnostikpunkte insgesamt leicht. Weder das Fit-Ergebnis noch eine kleinere Fehlerzahl belegen 1:1-Ähnlichkeit.

Eine reproduzierbare Empfindlichkeitsprüfung stört Markierungen in 32 Durchläufen (Seed 5019). Die resultierenden Rotationen weichen etwa 0.6–4.4° voneinander ab; elf Durchläufe melden keine numerische Konvergenz. Diese Ergebnisse werden nicht verborgen und sind **kein statistisches Konfidenzintervall**. Unbekannte Kamera, Form und Zuordnungsfehler sind darin nicht abgedeckt.

## Tatsächliche visuelle und technische Prüfung

- Vier echte Blender-Kopf-Renderings: beide Formen vorher/nachher, gleiche Kamera und Beleuchtung. Zusätzlich Ganzkörper vorher/nachher von v3 und sechs Kontrollansichten der starren Pose. Keine Referenzprojektion, kein nachträglich bearbeitetes Modellbild und keine neue Felltextur.
- Gerenderte Kopfansichten sowie Front-/Seitenkontrolle betrachtet: vereinfachte Gesichtsebenen, angehängt wirkender Kiefer, einfache Ohren und grobe Körper-/Pfotenformen bleiben sichtbar. Die sechs Kontrollansichten sind keine Anpassung an die Sechsansichten-Referenz. Nicht alle Kontrollbilder wurden in diesem Durchgang einzeln visuell bewertet.
- Blender-Kameraprojektion gegen numerische Projektion geprüft: maximale Abweichung unter 0.0001 Quellpixel. Das beweist die Übereinstimmung beider Projektionsimplementierungen, nicht die richtige Referenzkamera.
- Alle sieben Kopfbesitzer gemeinsam starr bewegt, zwanzig übrige Besitzer unverändert. Maximale inverse Rekonstruktionsabweichung der Kopfvertices etwa `1.33e-15`. Ruhegeometrie unverändert. Alle geprüften Gelenkpivots liegen in Besitzer und Elterngeometrie.
- Tatsächlicher statischer Blender→GLB→Blender-Wiederimport: 27 Teile, gleiche Eltern/Dreiecke, 3836 Dreiecke, maximaler Weltpunktfehler 0.0.
- 61 fokussierte Unit-/Integrationstests bestanden. Neue Tests zunächst fehlschlagend ausgeführt, danach implementiert bzw. korrigiert. Keine Minecraft-, Hitbox-, Performance- oder Animationsprüfung.
- Die Browser-Messansicht konnte nicht geprüft werden: Screenshot-Zeitüberschreitung, danach lokaler Dateiaufruf im In-App-Browser durch URL-Richtlinie blockiert. Keine Browserumgehung oder sichtbare neue Benutzer-Vorschau. Weitere Prüfungen erfolgten über lokale Dateien und Hintergrund-Blender.

## Datenbindung und Schutz

- Originalreferenz SHA-256: `a41ca1beb0f77d705b14fc0e9336a8267e2eea13a48a7f30f653d9ca613f8712`.
- v3 diagnostische Vergleichspose SHA-256: `d0804386395771ae7f3c40759fa5cdd48263dfcf9cf84575d0363b36c108e599`.
- Diagnostisches GLB SHA-256: `eb8834468ff3b5e40950d19b677093384f259db97823ea635a7e5b58c421d1b2`.
- Quellen, Kameradaten, verwendete Punkte, Unsicherheiten und Abbrüche stehen bei den Ausgaben. Konstruktion und Solver als Quellkopien beigefügt.
- Keine Modressource, Animation, handgemachte Textur oder frühere Modellversion ersetzt. Kein Commit, Push oder Release.

## Nächste Formarbeit: verbindliche Einschränkung

Keine weitere freie Kopfdrehung oder Stirn-Abschrägung allein als Lösung präsentieren. Erforderlich sind belastbare, semantisch gleiche Konturpunkte des **gesamten** Schädels und zusammenhängender Gesichtsebenen, getrennt von Fellzeichnung und Licht, plus eine offengelegte globale Kamera-/Posenhypothese. Anschliessend muss eine tatsächliche Geometrieänderung mehrere Ansichten verbessern, ohne Augen-/Ohrenbesitzer zu zerlegen. Der heutige Durchgang korrigiert Vergleichswerkzeuge und verwirft eine unzureichende Posenkorrektur; er liefert noch keine referenzgleiche neue Form und keinen zuverlässig trainierten 1:1-Skill.
