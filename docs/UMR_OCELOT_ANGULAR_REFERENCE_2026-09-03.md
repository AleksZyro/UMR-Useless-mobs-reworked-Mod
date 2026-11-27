# Kantiger Ozelot nach Bildkonturen – 3. September 2026

## Auftrag / Stand

Nutzer lehnt den facettierten grauen Free-Mesh-v3 ab und verlangt mehr Ecken
und möglichst 1:1 dieselbe Form wie im Referenzbild. Bestehender kostenloser
Blender-Pilot bleibt freigegeben; keine finale Form-/Animationsfreigabe.

Aktueller separater Kandidat:
`Modelle/Exports/ocelot_traced_form_20260903_v4/`.
Editierbar: `ocelot-rest.blend`, `ocelot-reference-pose.blend`,
`ocelot-review-scene.blend`; Export `ocelot-rest.glb`.
Keine Produktionsressource geändert, keine Textur erzeugt oder ersetzt,
kein Minecraft-Build, keine Animation, kein Commit/Push/Release.

## Referenz / konkrete Methode

Unverändertes Original: `C:/Users/Andrin/AppData/Local/Temp/codex-clipboard-05714308-4553-432f-9e30-9a2e62261e3a.png`.
830 × 358 Pixel, SHA256
`2d70b339938272b3a1f335fead9e54a7d06786ecbfce037daaa4039e86ced371`.
Verworfener Vorläufer: `Modelle/Exports/ocelot_free_form_20260903_v3/`.

Der Referenzmodellierungs-Skill führte nach weiteren zu groben Winkelversuchen
zum Methodenwechsel: sichtbare nahe Konturen von Hand in Originalpixeln ablesen
und als ebene 3D-Profile aufbauen, statt überall dasselbe abgeschrägte Volumen
zu verwenden. Profilpunkte stehen ausführbar in
`tools/free_mesh/ocelot_traced_geometry.py` und im erzeugten `form-report.json`.
Die Datei enthält keine Bildtextur und projiziert keine Konzeptgrafik auf die Haut.

| Region | Beobachtete Punkte / Kontur in Originalpixeln | Umsetzung / offene Frage |
|---|---|---|
| Rumpf | obere Linie ungefähr (295,75), (379,82), (552,83); Bauch (369,185), (521,192) | Flache Flanke, gezielte Knicke; Tiefe nur angenommen |
| Schulter | (554,74), (582,64), (625,76), (573,211), (531,203) | Schräge ganze Masse statt Allzweck-Facetten; ferner Anschluss noch zu kantig |
| Hinterbein | (289,74), (365,82), (364,189), (302,242), (256,230) | Breite Keule und deutlicher Knick; verdeckte Seite symmetrisch erschlossen |
| Kopf | (647,67), (715,73), (715,135), (692,149), (646,135) | Rechteckigere Stirn/Wange; Augen danach körperfest und symmetrisch auf Front gesetzt |
| Schnauze | (715,111), (746,115), (746,154), (713,153) | Eigene kantige Masse; Zentrierung aus zusätzlicher Frontansicht korrigiert |
| Pfoten | vorne etwa (518,283) bis (573,311), hinten (254,284) bis (326,310) | Breite Profile; Sohlen anschliessend in 3D abgeflacht, daher nicht exakt auf jeder Bildkante |
| Schwanz | sichtbare Mittellinie von (249,136) über (166,188) bis (10,198) | Vierkantsegmente; verdeckter Ansatz nach Seitenprüfung bis in Rumpf verlängert |

Punktmarkierung ungefähr ±4 Pixel; kein automatischer Bildtreuewert.
Verdeckte Punkte/Tiefen sind keine gemessene Anatomie. Die Kamera ist eine
gewählte orthografische Rekonstruktionsbasis (25°/12°, Roll über dokumentierte
Basisvektoren, 110 Pixel pro Einheit), **keine nachgewiesene Originalkamera**.
Der inverse Projektions-Test bestätigt nur die Mathematik der deklarierten
Punkte. Er beweist weder die Richtigkeit der Tiefen noch globale Ähnlichkeit.

## Iterationen und echte Fehler

- `ocelot_angular_form_20260903_v1/v2/v3`: ganze kantige Körperteile und
  rechteckige Schwanzsegmente. Kopf/Schultern verschoben; dennoch keine exakte
  Kontur. Diese Kandidaten bleiben erhalten, nicht als Abschluss behandelt.
- `ocelot_traced_form_20260903_v1/v2`: nähere sichtbare Profile, aber Seitenansicht
  deckt getrennten Schwanzansatz auf; Front zeigt versetzte Schnauze. Kleine
  Knöchellücken und abgeschnittene Seitenaufnahme ebenfalls gefunden.
- `ocelot_traced_form_20260903_v3`: Schwanzwurzel bis in Körper verlängert,
  Kopf/Schnauze/Kiefer/Nase auf Y=0 zentriert, beide Augen auf Stirnfront,
  Knöchel-Höhenbereiche überlappend. Seitenkamera weiter gerahmt. Ganze Teile
  bleiben unabhängig; keine Laufzeit-Verformung oder Gewichtung eingeführt.
- `ocelot_traced_form_20260903_v4`: Ohrwurzel nach der echten Kopf-Nahaufnahme
  nach unten in den Schädel verlängert; frühere Variante mit sichtbarem Spalt
  erhalten. Alle anderen Profile, Materialien und Kameras unverändert.

## Prüfung / Grenzen

21 enge unittest-Prüfungen bestanden: bisherige und neue Profile, geschlossene
Flächenkanten, Elternhierarchie, Ruhe-Sohlen, Gesichtssymmetrie, Frontaugen,
Schwanzansatz-/Knöchelhöhenbereiche, deklarierte Projektionsinverse.
Die neuen Prüfungen sind Strukturtests, kein behaupteter Red-Green-Beweis
für bildgetreue Qualität oder kollisionsfreie Animationen.

Tatsächlicher Blender-GLB-Reimport des v4: 30 Meshteile, gleiche Namen/Eltern
und Dreieckszahlen je Teil; Weltpunktmengenabweichung maximal 0.0.
Messdatei: `roundtrip-report.json`. Das ist ein Ruhepose-Nachweis.

Echte v3-Renderansichten: `three-quarter.png`, `front.png`, `side.png`,
`rear.png`, `head.png`. Referenzwinkel, Front und Seite geprüft:
mehr rechteckige Flächen und deutlichere Knie-/Schulterprofile; Schwanz jetzt
in Seitenansicht angeschlossen, Schnauze/Frontaugen zentriert.
**Noch offen:** feinere Wangen/Schnauze/Zehen, Ohrstellung/-grösse, die über
den Rücken ragenden fernen Keulen-/Schulterteile in der Darstellungsphase,
korrekte verdeckte Anatomie und endgültige Nutzerabnahme. Noch kein 1:1-Ergebnis.
Animationen, Fell/UVs, Gelenkbewegungen, Spielintegration und Leistung ungetestet.
