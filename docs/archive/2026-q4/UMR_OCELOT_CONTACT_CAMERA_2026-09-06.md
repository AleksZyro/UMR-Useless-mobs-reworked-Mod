# Ozelot: Bodenkontakt, Kamera und Schwanz – 6. September 2026

Status: **needs-change, nicht 1:1, keine Runtime-Freigabe**. Aktives Gesamtziel bleibt offen.

## Tatsächlich verändert

- `Modelle/Exports/ocelot_contact_camera_20260906_v1/`: Kontrollversuch mit vollständig bytegleichen Modell-/Ruhepose-Dateien. Nur eine gemeinsame orthografische Kamera, ein einheitlicher Massstab und Bildtranslation geändert. Keine Einzelteil-Skalierung und keine Referenzpixel verändert.
- `Modelle/Exports/ocelot_contact_tail_20260906_v1/`: anschliessend elf vollständige Schwanzbesitzer angepasst. Ansatzhöhe um 0.0364469613 Modelleinheiten versetzt; lokaler Querschnittszuwachs linear von 0 bis 0.0108521750 zur Spitze. Das ist eine begrenzte, teilweise verdeckte Formhypothese, keine aus mehreren Ansichten sicher rekonstruierte Anatomie.
- Schwanzbreite in Y, Mittellinienlängen und Besitzerhierarchie erhalten. Alle 21 anderen Besitzer, insbesondere Kopf, Hals, Körper, Beine und Pfoten, unverändert. **Diese unveränderten Regionen bleiben abgelehnt.**
- Originalvorlagen unverändert kopiert; Hintergrundarbeit ohne Minecraft-Fokus oder sichtbare neue Browsertabs. Keine Modressource ersetzt.

## Warum kein blinder Pfoten-Neuaufbau

Der vorherige Pfotensohlenversatz entstand zu einem erheblichen Teil unter der bisherigen Vergleichskamera. Ein Kamera-Kontrollversuch verringerte ihn ohne Beinverkürzung. Dies beweist weder die richtige Referenzkamera noch fertige Pfoten, sondern trennt zwei bisher vermischte Ursachen.

Gemessen wurden tatsächliche Alpha-Konturen an vorab festgehaltenen Bildspalten gegen die Farbkontrastkontur der Originalvorlage. Positive Y-Abweichung bedeutet zu tief im Bild. Das sind lokale Entwicklungsdaten, keine globale Ähnlichkeitszahl. Die Besitzerzuordnung erfolgt über visuell kontrollierte lokale Bildregionen, **nicht** über einen Pfoten-Owner-ID-Pass; deshalb nur ausgewählte untere Konturspalten, kein Nachweis der vollständigen Pfotenoberfläche.

| Region | Alte Kamera / unverändertes Ausgangsmodell | Neue Kamera + Schwanzkorrektur |
| --- | --- | --- |
| Nahe Vorderpfote, gültige Sohlenpunkte | +9.25 bis +12.25 px | +1.75 bis +3.75 px; Spalte 520.5 fehlt im Kandidaten und gilt nicht als Treffer |
| Ferne Vorderpfote | +7.75 bis +8.75 px | −1.25 bis +0.25 px |
| Nahe Hinterpfote | +0.75 bis +2.25 px | −2.75 bis −0.75 px; etwas verschlechtert |
| Ferne Hinterpfote | +3.25 bis +5.25 px | +0.25 bis +2.25 px |

Der reine Kamerawechsel verschlechterte die neun geprüften Schwanzspalten auf +1.75 bis +6.25 px. Die anschliessende Schwanzkorrektur bringt deren obere/untere Kanten auf −2.25 bis +2.25 px. Dies stellt die zuvor bereits nahe Hauptansichts-Kontur unter der neuen Kamerahypothese wieder her; es ist **kein Nachweis für den gesamten Schwanz aus allen Richtungen**. Quellenunsicherheit ungefähr 2 px, zusätzliche Samplingverschiebung 0.25 px ausdrücklich gespeichert. Keine Prozentangabe.

## Gefundener Messfehler und verbleibende Einschränkung

Der erste Bericht `measured-contact-contours.json` verwendete für den Schwanz ein Fenster bis exklusiv Y=218. Dieses schnitt Kandidatenkonturen nach dem Kamerawechsel ab; auch die Referenzunterkante bei X=37/67 war um 1/2 px abgeschnitten. **Diesen alten Bericht nicht als gültige Konturmessung verwenden.** Er bleibt als nachvollziehbarer Fehlversuch erhalten.

Korrigiert: `measured-contact-contours-v2.json` in beiden Entwurfsordnern. Messfenster bis Y=250, Randkontakt-/Fehlstellenprüfung für jede interpretierte Kante, drei Quellen- und drei Alpha-Schwellen. Fehlende Kandidatenpunkte bleiben mit Fehlerstatus enthalten. Der Gesamtbericht läuft weiter, ohne diese Punkte als Treffer zu zählen. Neue fünf Regressionstests prüfen dieses Verhalten einschliesslich eines durch Neben-Schwellen ungültigen Werts mit trotzdem vorhandener Hauptschwellen-Differenz. Der letztere Fall trat in diesen v2-Artefakten nicht auf; die nachgezogene Aggregatkorrektur verändert ihre berichteten Werte nicht.

Der vorhandene Schwanz-v1 wurde noch mit den Quellenzielen aus dem alten Bericht konstruiert. Seine unveränderte `tail-contact-source.py`-Momentaufnahme und Quellenhashes dokumentieren dies. **Die tatsächliche Nachmessung oben stammt hingegen aus dem korrigierten Bericht und bewertet die echte Geometrie gegen die vollständigen Quellenkonturen.** Das aktuelle Konstruktionsskript verlangt für weitere Läufe den korrigierten Bericht und gültige Schwanzspalten. Kein erneutes Verformen nur zur Jagd auf diese kleinen Restabweichungen unter ungesicherter Kamera.

## Prüfungen dieses Durchlaufs

- Projekt-Wahrheitscheck bestanden; aktiver Silverfish-Laufzeitstand nicht mit dem Ozelot-Entwurf verwechselt.
- 23 lokale Tests bestanden: neue Kamera-/Messfenster-/Schwanztests und bestehende Pfoten-/Schwanzprofiltests. Keine automatische Ähnlichkeitsfreigabe.
- 8 echte Kamera-Kontrollbilder und 14 Bilder des Schwanzentwurfs an Mesh-Hashes, Kameras, Pose, Crop und Dateihashes gebunden und diese Bindungen nachgeprüft.
- Ganzes neues Modell und alle sechs neuen Ruheansichten persönlich angesehen. Kopf-/Halsdetails, Körper und Beine bleiben sichtbar vom Ziel entfernt. Die Unterseite ist im generischen Ruhe-Renderer dunkel; daraus keine Detailfreigabe ableiten.
- 32 geschlossene Besitzer, 62 statische eingebettete Pivotprüfungen bestanden. Dies ersetzt keinen Bewegungs-/Kollisionstest.
- Tatsächlicher GLB-Wiederimport: 32 Teile, 2486 Dreiecke, gleiche Namen/Eltern, Weltpunktfehler 0.0. Keine UV-/Animations-/Minecraft-/Hitbox-/Performance-Freigabe.

Wichtige Artefakte im Schwanzentwurf:

- `after-parts.json`: `41e82ba56ef4131da744e2bd03d2ebc82937f55fb52be4ff87611ac0d2746ea9`
- `reference-display-pose.blend`: `9a7202c37bbdb2ed7e100bd0f5860d8e2f0347c93f72e0b6ee0b8332da318c80`
- `reference-display-pose.glb`: `2cad8805c7abfe92483a1b23dbab74ede2885bf47959d73ee240c69480d075a8`

## Skill und nächste Entscheidung

Referenzskill 10 gezielt präzisiert, nicht als trainiert oder neue 1:1-Fähigkeit ausgegeben: Quellen- und Kandidatenfenster getrennt prüfen, Randpixel nicht als Formkante ausgeben, Fehlstellen auch in Zusammenfassungen behalten. Vorherige betroffene Skill-Dateien unter `skill-v10-camera-baseline/` gesichert und gegen die Originalhashes geprüft. Luna beantwortete den nachgelagerten Lesetest mit abgeschnittenem Schwanz und fehlender Pfotenspalte korrekt und fand die zusätzliche Aggregatlücke, die anschliessend mit Test geschlossen wurde. Das ist ein enges Workflow-Szenario, kein Generalisierungsnachweis für Bild-zu-3D.

Die beiden Kameras bleiben nachvollziehbare Hypothesen. Bei weiterem Modellbau Kopf/Wangen/Schnauze/Hals sowie Körperprofile aus allen freigegebenen Ansichten bearbeiten; nicht weitere winzige Schwanzkorrekturen mit ungesicherter Kamera optimieren. Fehlende Pfotenspalte und verschlechterte nahe Hinterpfote bleiben im Ablehnungsprotokoll. Kein bestehendes Modell als akzeptiert umetikettieren.
