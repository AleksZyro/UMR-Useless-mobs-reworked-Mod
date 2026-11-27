# Ozelot: Gesicht, schmalere Form und Pfoten

## Auftrag und Ergebnis

Nutzer lehnt Gesicht, schmale/feine Form und Pfoten des Traced-v4 ab.
Neuer separater Kandidat: `Modelle/Exports/ocelot_fine_form_20260903_v5/`.
Noch keine Referenz-/Nutzerfreigabe, keine Textur, Animation oder Spielintegration.
Originale, ältere Kandidaten, Runtime und Referenzbild unverändert.

## Geänderte Konstruktion

Die Referenzmodellierungs-Regel gegen wiederholte generische Platten führte
zu neuen Querschnitten statt weiterer Details auf der alten Grundform:

- Schädel aus unterschiedlich breiten Querschnitten; kürzerer Vorsprung vor
  der Stirn, zwei niedrige Schnauzenpolster, schmalere Nase, flacher Unterkiefer.
  Augen sind dünne Frontflächen statt hervortretender schwarzer Würfel.
  Versuch mit aufgesetzten Brauen-/Wangenleisten verworfen und erhalten.
- Rumpf quer schmaler, Taille stärker eingezogen; Rumpflänge/XZ-Profil und
  Schwanz unverändert. Hals und Beine ebenfalls geringere Tiefe, keine globale
  Skalierung oder Bildverformung.
- Oberbeine aus fünf horizontalen Querschnitten: schmalere Anschlüsse und
  breiterer Muskelbereich statt konstanter extrudierter Plattentiefe.
- Vier neue Pfoten: niedriger Ballen, Ferse und drei leicht abgestufte Zehen,
  alle geschlossen und dem jeweiligen Pfoten-Bone zugeordnet. Maximale Höhe
  0,20 Autoreneinheiten, gemeinsame ebene Sohlen bei Z=0.

Quellen: `tools/free_mesh/ocelot_fine_geometry.py`,
`tools/free_mesh/blender_ocelot_fine.py`. Gemeinsamer Renderer akzeptiert nun
explizit einen Builder und zusätzliche Quellen zur Sicherung; Standard bleibt
der bisherige Traced-Builder. Alle verwendeten Quellen im Exportverzeichnis
zum Laufstart gesichert, samt Hashes in `form-report.json`.

## Vergleich und Fehlerkorrekturen

Referenz weiterhin die unveränderte 830×358-Ozelot-Grafik
`codex-clipboard-05714308-4553-432f-9e30-9a2e62261e3a.png`.
Referenzpunkte/Kameraannahmen stehen im vorigen Bericht
`UMR_OCELOT_ANGULAR_REFERENCE_2026-09-03.md`.

Vorher `ocelot_traced_form_20260903_v4/three-quarter.png`, nachher
`ocelot_fine_form_20260903_v5/three-quarter.png` unter identischer
Referenz-Vergleichskamera, Auflösung, Beleuchtung und gleichem Standpose-Verfahren.
Geänderte Pivots/Beinmassen können die errechnete ferne Standpose beeinflussen;
deshalb kein exakt identischer Pose-/Pixelvergleich behauptet.

v3 erzeugte durch zugespitzte Oberbeinenden Knie-Lücken. v4 erfasste nur die
oberste Ecke der schrägen Unterschenkelwurzel. v5 umschliesst beide oberen Ecken
und reicht unter deren niedrigste Höhe; die Frontansicht bestätigt geschlossene
Knie in dieser statischen Pose. Frühere Fehlversuche nicht gelöscht.

## Verifikation

- 28 fokussierte unittest-Tests bestanden. Darunter Körperlängenerhalt,
  geringere Quertiefen, ganze geschlossene Flächenschalen, symmetrisches Gesicht,
  dünne Augen, flache Dreizehen-Pfoten und umschlossene Knie-Wurzelbereiche.
- Tatsächlicher Blender→GLB→Blender-Roundtrip von v5 bestanden: 30 Teile,
  gleiche Namen/Eltern/Dreieckszahlen, Weltpunktmengenfehler 0.0 in Ruhepose.
- Graue Modellressourcen, kein finaler Fellatlas. Mehrere geschlossene
  überlappende Schalen dürfen zu einem starren Teil gehören; kein Beleg für
  eine einzige wasserdichte Gesamthaut oder fehlerfreie bewegte Gelenke.
- Kein Minecraft-Start, keine FPS-Messung, kein Produktionsbuild/Commit/Push.

## Offen

Der Kandidat ist schmaler und die Pfoten sind gegliedert, aber weiterhin kein
belegter 1:1-Nachbau. Wangen-/Stirncharakter, Schnauzenpolster, Ohrenstellung und
ferne Schulter-/Keulenkonturen bleiben visuell zu beurteilen. Finales Fell/UVs,
Bewegungsprüfung und Integration warten auf Formfreigabe. Strukturtests oder
erfolgreicher Export ersetzen diese nicht.
