# Ozelot: geschlossene Formteile statt aufgesetzter Platten

## Ergebnis

Ein neuer **separater Anatomie-Prüfkandidat** ersetzt 17 bisherige Cuboids durch fünf handgebaute, geschlossene und verjüngte Mesh-Teile für Becken, Rumpf, Brust, Hals und Schädel. Die restlichen Cuboids, die generierte Felltextur v2, alle 26 Autor-Pivots und die vorhandenen Animationen bleiben unverändert. Jeder vollständige Formteil gehört genau einem Bone; keine Auto-Gewichtung und keine Aufteilung einzelner Dreiecke zwischen Gliedmassen.

Die tatsächlichen Spielbilder zeigen weniger plattenartige Wangen/Rücken, einen schmaleren Hals und eine deutlichere Taille. **Keine ästhetische Gesamtfreigabe:** Beine/Pfoten weiterhin kantig, Augen sehr einfach, Musterwechsel zwischen Seiten und oberen Facetten sichtbar. Bewegungsqualität nicht anhand einzelner Bilder als abgeschlossen behandeln.

## Artefakte

- Generator: `tools/mob_tripo/ocelot_tapered_anatomy.py`.
- Grundlage: `Modelle/Exports/ocelot_v3/generated_fur_v2_candidate/ocelot-source.bbmodel`.
- Neuer Kandidat: `Modelle/Exports/ocelot_v3/tapered_anatomy_candidate/`, 101 Elemente (96 Cuboids + 5 Meshes), 26 Bones, 1’388 Dreiecke.
- Mesh-SHA256: `6FFD20A98F3C7B6FCF19D545D2C38FEBCE4747A6C6F24843BF44A1429AF48F69`.
- PNG unverändert: `52F1670AEA4D125ED6667F76C5196F1ED703B93594149538EFDCF57A783705C0`.

## Exportvertrag und Editor-Nachweis

`rigid_cuboid_runtime.py` unterstützt zusätzlich einen bewusst engen Vertrag für native Free-Model-Meshes: explizite Dreiecke, endliche Vertex-UVs, genau ein expliziter Bone, identische lokale Ruhetransformation, flache Schattierung und eine Textur. Rotierte/verschobene Mesh-Ursprünge, glatte Schattierung, Quads, fehlende UVs, degenerierte Dreiecke und fehlende Besitzer werden abgewiesen. Bestehende Cuboid-Exporte behalten ihren bisherigen Pfad.

Die installierten Originalquellen von Blockbench 5.1.6 wurden gelesen. `blockbench_native_mesh_oracle.mjs` führt dessen echte `MeshPreviewController.updateGeometry`, `updateUV` und `MeshFace.getNormal` mit installiertem Three.js aus. Alle fünf neuen Formteile stimmen in Positionen, Dreiecksindizes und UVs überein. Nur Dreiecksgesichter werden verwendet; keine ungetestete Quad-Sortierung. Keine Editor-UI gestartet, kein Upload und kein behaupteter visueller Blockbench-Test.

**Offenes Produktions-Gate:** Das ist ein Free-Model/UMSKIN1-Anatomieexperiment, kein regulärer GeckoLib-`.geo.json`-Export. Die gewählte Produktionsspezifikation verlangt weiterhin den offiziellen GeckoLib-Export und eine gemeinsame Editor-/Runtime-Animationsquelle. Der installierte GeckoLib-Pluginformatblock verwendet den Bedrock-Codec und deklariert keine Mesh-Unterstützung; eine verlustfreie direkte Übernahme dieser Formteile ist nicht nachgewiesen. Der bisherige Diagnose-Replayer akzeptiert zudem nur unrotierte Cuboids. Diese Einschränkungen wurden nicht umgangen oder aus den Erfolgskriterien gestrichen. Vor Produktion muss die Form in den vorgesehenen Export-/Animationsweg übertragen und erneut geprüft werden; keine automatische Formatumwandlung oder Promotion.

## Prüfungen und echte Laufzeit

- Zuerst scheiterte der Mesh-Vertrag, weil der alte Export Meshes übersprang. Danach besteht der neue Vertrag mit Negativfällen.
- **54 Tests bestanden:** bisherige Kopf-/Bein-/Rotations-/Kohäsionsprüfungen plus nativer Mesh-Export und neue Anatomieprüfungen.
- Jede neue Schale: nicht degenerierte Dreiecke, positives orientiertes Volumen, paarweise entgegengesetzte Kanten, Eulerzahl 2. Keine offenen Kanten.
- 19 Nicht-Schwanz-Gelenke besitzen auf Eltern- und Kindseite mindestens 0,2 Modellpixel gemeinsame Innenkugel. Mesh-Innenlage über Raumwinkelsumme und Mindestabstand zu Dreiecken geprüft, nicht nur Bounding-Boxen. Root/Becken und vorhandene Schwanzkette sind von diesem neuen Anschluss-Gate ausgenommen.
- Alle exportierten Dreiecke haben genau einen starren Bone; UVs endlich/im Atlas; statischer Körper innerhalb der bisherigen 1,70 × 1,15-Hitbox. Keine neue FPS-Behauptung.
- Echter unsichtbarer Lauf: `Modelle/Exports/model_qa/ocelot-tapered-anatomy-20260902/`, BUILD SUCCESSFUL in 1m 41s, 48 aktuelle Bild-/Posepaare, Tickabstand 0, maximaler Matrixfehler `2.477782977284432e-07`.
- Visuell betrachtet: `head-detail-quarter`, `side-idle`, `head-detail-bite-411`, `side-scratch-221`. Nicht sämtliche 48 Bilder einzeln gesichtet. Biss/Kratzen sind erkennbare Posen, kein Nachweis natürlich durchgehender Animationen.
- Runner erfolgreich beendet und Originale wiederhergestellt. Source-Mesh erneut SHA256 `BC946ED1F4DE541C9071D0F77E7026F8E082A1E9E79B9F85793FC25D25A270B7`, Source-PNG `4491EE68D09D5D9942F50699058C36F8CCD42780223AB7FFEF63AB14E27E8B69`.
- Keine Produktionsübernahme, kein Release/Push, keine Tastatur-/Zwischenablagen-/Fokussteuerung. Die internen Matrix-/Frameprüfungen bleiben von visueller Abnahme und unabhängiger PNG-Frame-Identität getrennt.

## Weiterarbeit

Die neue Silhouette dient als geprüfte Formreferenz. Export-/Animationskompatibilität nicht zugunsten einer hübscheren Vorschau überspringen. Zusätzlich Bein-/Pfotenformen, schmalere Augen und kontinuierlichere Fell-UVs verbessern; danach vollständige Bewegungs-/Extremframeprüfung und offizielles Editor-Gate.
