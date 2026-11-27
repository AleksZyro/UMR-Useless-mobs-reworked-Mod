# Ozelot: bündiger Stirn-/Nasenübergang

## Neuer isolierter Formversuch

`Modelle/Exports/ocelot_nasal_transition_20260906_v1/` basiert auf dem unveränderten
Maul-/Kiefer-Kandidaten `ocelot_muzzle_surface_20260905_v2`. Hauptquelle, Frontbild
und Sechsansichtenblatt sind unverändert kopiert und per Hash geprüft. Nur der
Kopfbesitzer wurde neu gebaut; die übrigen 26 Teile einschliesslich Kiefer, Augen,
Nase, Ohren und Hals bleiben in Ruhe- und Displaypose objektgleich.

**Weiterhin needs-change, nicht 1:1.** Die gesamte Kopfreparatur ist nicht durch
einen einzelnen Übergang erledigt. Keine finale Felltextur, Animation, Modressource,
Hitbox oder Laufzeitintegration geändert. Im Hintergrund gebaut, keine sichtbare
Browser-/Minecraft-Steuerung.

## Beobachtung und Konstruktion

Im alten Modell ragte ein gesonderter rechteckiger Nasenwurzelbereich um 0.009
Einheiten über die frontale Schädelebene hinaus, Z=1.905..2.12. Er erscheint im
echten Dreiviertel- und Frontalrender als kleine aufgesetzte Kante. Die Frontquelle
belegt diese zusätzliche Extrusion nicht eindeutig: Farbe, Licht und Oberfläche
sind dort nicht vollständig trennbar. Referenzregion [96,70,24,52] im 182×174-Bild.
**Keine angeblich aus dem Bild gemessene Tiefe.**

`ocelot_nasal_transition.py` entfernt diesen zusätzlichen Rechteckkörper und lässt
den Nasenrücken bündig aus der vorhandenen Schädelebene entstehen. Ein vollständiges
verbundenes Keilvolumen beginnt oben bei X=2.075, Z=1.96 und läuft zur bisherigen
maximalen Projektion X=2.175. Hintere Flächen bleiben im Kopfvolumen eingebettet.
Kronenquerschnitte, Augenvertiefungen, Maulpolster und geschlossene Maulmitte erhalten.

## Tatsächlicher Vergleich

- Echte Vorher-/Nachher-Hauptbilder und Kopf-Front-/Profilbilder betrachtet. Die
  rechteckige Wurzelkante ist entfernt, die Nasenfläche geht zusammenhängender aus
  der Stirn hervor. Der Nasenrücken bleibt eine kantige Tiefenhypothese.
- Alle sechs registrierten Nachheransichten tatsächlich angesehen. Kopf/Wange/Kinn
  bleiben grob; Kinnprofil hakenartig, grosse Wangenflächen, Schulter-/Beinformen,
  Pfoten und Schwanz weiterhin offen. Keine globale Qualitätssteigerung behauptet.
- Kamera, Pose, Ausschnitt und Sichtbarkeit in jedem Vorher-/Nachher-Paar identisch;
  18 Bild-/Meshbindungen geprüft. Hauptansicht ist Displaypose, Registrierungssatz
  Ruhepose. Kameras weiterhin vorläufig, keine bestätigte Referenzkalibrierung.
- Die vier zuletzt verbesserten Kieferkonturzeilen bleiben exakt gleich:
  mittlerer lokaler Absolutfehler vor/nach jeweils 0.9375 Quellpixel. Die auslesbare
  vordere Kronenkontur x=738..770 bleibt ebenfalls erhalten. Diese lokalen Prüfungen
  beweisen keine vollständige Formtreue.

## Frische Prüfungen

- 104 fokussierte Modell-/Mess-/Erhaltungstests bestanden. Drei neue Konstruktionstests
  und ein Schutztest für den bei Kopfänderungen unveränderten Kiefer zuerst gescheitert,
  nach Implementierung bestanden.
- 14 eingebettete Kopf-/Kind-Pivotprüfungen in Ruhe-/Displaypose bestanden.
- Statischer GLB-Wiederimport: 27 Teile, 3140 Dreiecke, gleiche Namen/Eltern/Dreiecke,
  maximaler Weltpunktfehler etwa 4.16e−18. Keine Animation daraus ableiten.
- Kandidatenhash `after-parts.json`:
  `27baf79c8988a339b23328b0edb06ce78b3176fd02d034af0bfb79b97744102a`.
- Artefakte: `reference-display-pose.blend`, `.glb`, `camera-fit.json`,
  `muzzle-evidence.json` und `checks/static-export.json` im Kandidatenordner.

## Skill-Fortschritt

Installierter `minecraft-reference-modeling` auf Revision 8: Messpunkte müssen
dieselben vollständigen sichtbaren Merkmale umfassen; Pixelmitten statt gemischter
Index-/Mittelpunktsrechnung; lokale Segmentierungsstabilität; Materialkontrolle vor
dem Verformen aufgrund eines Farbfehlers; bereits passende Konturen erhalten.
Version 7 vor Änderung gesichert unter
`Modelle/Exports/reference_skill_20260906_v8/baseline-r7/`.
46 vorhandene Skripttests bestanden. Der offizielle Strukturprüfer konnte wegen
fehlendem PyYAML nicht starten. Unabhängige Verhaltenstests und ihre Grenzen werden
im Skill-Prüfprotokoll separat dokumentiert; keine trainierte 1:1-Fähigkeit.
