# Ozelot-Kopf: erster realer Rasterfit

Quelle: `C:/Users/Andrin/AppData/Local/Temp/codex-clipboard-059d1e06-46dc-400d-ae6c-e084a4dc6f5c.png`, 1536×1024, SHA-256 `f9671b5ead5066cee9560f3e0f651a74afc79dbe14b448c249785f8c42b7d120`.

Ausgangsgeometrie: Kopf und Nachfahren von `ocelot_reference_face`, nicht die Produktionsressource. 20 ganze geschlossene Komponenten. Kein Schwellenwertschnitt durch Gliedmassen. Kopfform wird im Autorenraum verändert, nicht während einer Animation.

## Verfahren und Grenzen

- Front, linke Seite und Draufsicht aus derselben unveränderten Quelle. Bekannte bisherige orthografische Registrierungen übernommen, **nicht unabhängig kalibriert**.
- Vorläufige farbbasierte Hintergrundmaske. Sie misst äussere Flächenabdeckung, keine inneren Gesichtskanten, Augenfarben oder Fellzeichnung. Nicht als freigegebene Segmentierung verwenden.
- Violett markierte Bereiche am Hals-/Schulteranschluss werden von der Zielfunktion ausgeschlossen. Fehlende Sichtbarkeit darf nicht zur Verformung des Kopfes zwingen.
- Fünf begrenzte Parameter: Breite, Höhe, Tiefe, Schnauzenreichweite, Ohrhöhe. Eine gemeinsame Geometrie für alle drei Ansichten. Keine Bildverzerrung.
- Änderung [1,1,1,1,1] → [1.066171875,1.0375,1.118125,0.925,0.9]. Suchabbruch wegen minimaler Schrittweite, **keine bewiesene globale Lösung**.

## Unterschiedsprotokoll

| Ansicht | Rasterverlust vorher | Nachher | Befund |
| --- | ---: | ---: | --- |
| Front | 0.07413 | 0.05865 | Schädelbreite näher, Ohren weiterhin abweichend |
| Links | 0.16385 | 0.16724 | Leicht schlechter; Stirn-/Schnauzenprofil bleibt falsch |
| Oben | 0.28857 | 0.17933 | Kopfvolumen näher, hinterer Anschluss unsicher |

Verlust ist symmetrische Maskendifferenz geteilt durch deren Vereinigung im als sichtbar deklarierten Bereich. Keine globale Ähnlichkeitszahl. Die Verbesserung des Mittelwerts verdeckt eine Verschlechterung links; daher **keine Formfreigabe**.

Ausgabe: `Modelle/Exports/ocelot_head_raster_20260904_v1/`. Eingabemodelle, Masken, Parametersatz und Vergleich sind gespeichert. Vorher-/Nachher-Rastervergleich tatsächlich angesehen. Separate Blender-Render liefern dieselben Kameras und dieselbe Beleuchtung für beide Kandidaten.

14 fokussierte Tests bestanden, inklusive eines zuerst gescheiterten Ausschlussmasken-Tests und eines zuerst gescheiterten Kopfkomponenten-Tests. Keine neue Textur, Animation, Blockbench-UI-, Minecraft- oder Performancefreigabe. Modressourcen unverändert.

## Tatsächliche räumliche Sichtprüfung

Blender-Hintergrundlauf erfolgreich beendet; `before-head.png`, `after-head.png` und `after-front.png` direkt angesehen. Gleiche Kamera/Beleuchtung für Vorher und Nachher. Der Kopf bleibt kastenförmig, Seitenwangen wirken aufgesetzt, Augen/Brauen wie aufgeklebte Blöcke. Dies ist trotz besserer Aussenmaske keine genügende Formverbesserung. `head-candidate.blend` und `.glb` sind separate Forschungsartefakte, nicht freigegebene Spielmodelle. Export-Wiederimport und Gelenkbewegungen wurden hier nicht geprüft.

Nächster notwendiger Schritt: Kalibrierung und sichtbare innere Formkanten, insbesondere Schnauzenansatz/Stirn, statt weitere reine Gesamtskalierung. Aussenmasken können ein flaches Gesicht nicht vollständig korrigieren. Originalreferenzen bleiben unverändert; ungeprüfte Kameraabweichung nicht als nachgewiesenen Widerspruch der Bilder ausgeben.
