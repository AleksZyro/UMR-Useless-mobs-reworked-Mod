# Ozelot: vom Umrissvergleich zum sichtbaren Oberflächenvergleich

## Ergebnis und Grenze

Ein konkreter blinder Fleck ist nachgewiesen und ein neuer Sichtbarkeitskern ist
implementiert. Noch keine automatische Rekonstruktion, keine neue Modellversion
und keine 1:1-Freigabe. Die Form des Kandidaten bleibt vom Nutzer verworfen.

Der Referenzmodellierungs-Skill veranlasst hier einen Methodenwechsel statt einer
weiteren Änderung derselben fünf globalen Masse. Originalbilder, Kandidat und
Minecraft-Ressourcen werden nicht ersetzt. Keine Cloud, Installation oder neuen
Modellgewichte; NumPy aus der vorhandenen lokalen Laufzeit genügt für den Test.

## Nachgewiesener Fehler des bisherigen Messverfahrens

Quelle des getesteten Kopfes: `tools/free_mesh/ocelot_integrated_face.py`.
Der alte Rastervergleich verwendet nur binäre Silhouetten. In einer **rein im
Speicher ausgeführten Störung** wurden acht Schädelpunkte und 48 Augen-/Iris-/
Pupillenpunkte um 0.08 Modell-Einheiten nach innen verschoben. Das ist ein
diagnostischer Eingriff, kein aus der Bildvorlage gemessener Sollwert.

Bei 256×256 Pixeln bleiben Vorder-, Seiten- und Draufsicht-Silhouetten identisch.
Der neue Z-Puffer liefert dagegen folgende Änderungen sichtbarer Oberflächen:

| Ansicht | Geänderte Maskenpixel | Tiefenänderung >0.01 Einheiten | Normalenänderung >0.01 |
| --- | ---: | ---: | ---: |
| Vorne | 0 | 4813 Pixel | 2371 Pixel |
| Links | 0 | 11 Pixel | 455 Pixel |
| Oben | 0 | 0 Pixel | 0 Pixel |

Die Draufsicht enthält für diese lokale Vertiefung keine sichtbare Information.
Das darf nicht als bestandene Tiefenrekonstruktion gewertet werden. Die Bilder
selbst enthalten **keine bekannten Tiefen- oder Normalenwerte**: Der neue Kern
berechnet diese aus dem Kandidaten, er liest sie nicht automatisch aus dem Bild.

## Neue, überprüfte Forschungsgrundlagen

- **Differentiable Stereopsis**, Goel/Gkioxari/Malik: gemeinsame Optimierung von
  Form und Kameras, Texturübertragung zwischen Ansichten. Der Ansatz passt zum
  bisherigen ungelösten Kamera-/Formproblem. Die veröffentlichte Implementierung
  erwartet Bilder mit initialen Kamera-Intrinsics/-Extrinsics; sie ist kein
  fertiger Importer für ein unkalibriertes Minecraft-Konzeptblatt.
  [Paper](https://arxiv.org/abs/2110.05472),
  [Code](https://github.com/shubham-goel/ds),
  [Eingabeformat](https://github.com/shubham-goel/ds/blob/main/doc/RUN.md).
- **Continuous Remeshing for Inverse Rendering**, Profactor: offener MIT-Code mit
  PyTorch und pytorch_scatter; optional nvdiffrast. Als späterer Mesh-Verfeinerer
  interessant, aber keine automatische Kamerakalibrierung oder Garantie für
  kantige, separat animierbare Glieder. Vor Einsatz müssten markierte Formkanten
  und Bauteilgrenzen geschützt werden. Nicht installiert oder am Ozelot getestet.
  [Originalprojekt](https://github.com/Profactor/continuous-remeshing).

Diese Quellen belegen Methoden, nicht erreichbare 1:1-Qualität dieses Ozelots.
Context7 war wegen abgelaufener Anmeldung nicht verfügbar; deshalb wurden die
Originalveröffentlichungen und Original-Repositories direkt geprüft.

## Eigener Ausbau: konkrete Reihenfolge und Abnahmekriterien

1. **Bildbeobachtungen vervollständigen.** Jede der sechs Originalansichten
   bekommt unveränderte Quellkoordinaten, sichtbare Masken, echte Formknicke,
   Augen-/Nasen-/Mundmerkmale und getrennte Farbgrenzen. Kein dunkler Fellfleck
   wird allein wegen seiner Farbe zu einem aufgesetzten Meshteil. Verdeckte oder
   mehrdeutige Stellen bleiben ausdrücklich unbestimmt. Bisherige Polygone nicht
   ungeprüft als Wahrheit übernehmen.
2. **Kameras und Form gemeinsam prüfen.** Räumlich verteilte, eindeutig
   korrespondierende Punkte benutzen; Skalierungsfreiheit verankern und andere
   Punkte zur Kontrolle zurückhalten. Orthografische Hypothese erst prüfen,
   bei belegter Perspektive ein perspektivisches Modell verwenden. Keine
   getrennte X/Y-Streckung und keine eigene Bildkamera für jede Körperregion.
3. **Sichtbare innere Merkmale in den Fehler aufnehmen.** Neuer Z-Puffer bestimmt,
   ob eine Kante/ein Punkt überhaupt zu sehen ist. Nur sichtbare anatomische
   Kanten mit der Vorlage vergleichen. Augenöffnung, Schnauzenvorsprung,
   Stirnknick, Ohröffnung und Kiefer als eigene begrenzte Formparameter zulassen.
   Tiefenparameter ohne Beobachtung nicht als identifiziert ausgeben.
4. **Lokale Form zuerst, Aussehen getrennt.** Kleine ebene Flächen und feste
   Knickkanten statt eines pauschal abgerundeten Quaders. Geschlossene Bauteile
   und spätere Knochenzuordnung erhalten. Nach Formprüfung UVs/Markierungen
   kontrolliert anpassen. Eine temporäre Farbpassung darf Beleuchtungsfehler
   nicht als neue Erhebung in die Geometrie einbauen; kein beleuchtetes
   Komplettbild als fertige Spieltextur aufkleben.
5. **Jede Ansicht einzeln abnehmen.** Registrierte echte Render neben die
   unveränderten Bilder stellen. Ein besserer Mittelwert darf keine schlechtere
   Seite verstecken. Gegenprobe mit synthetischen Mehransichten und bekannten
   Kameras, danach reales Ozelot-Gesicht, dann ganzer Körper. Rig, Animation und
   Minecraft bleiben separate spätere Prüfungen.

Das ist eine Weiterentwicklung des vorhandenen Systems, kein behaupteter neuer
KI-Algorithmus. Pixelidentität in einer Ansicht wäre keine Garantie für korrekte
Tiefe, Rückseite oder Animation. Eine gleichzeitige Übereinstimmung aller Bilder
darf erst nach der Kameraprüfung beurteilt werden; ein Widerspruch zwischen den
generierten Ansichten ist derzeit **nicht nachgewiesen**.

## Implementierter Umfang und Wiederholung

`tools/free_mesh/surface_visibility.py`: orthografische, undurchsichtige,
zweiseitige Dreiecke; Z-Puffer, sichtbare Bauteil-Labels und flache, zur Kamera
orientierte Oberflächennormalen. Keine Perspektive, Licht-/Texturanpassung,
Differenzierbarkeit oder automatische Merkmalskorrespondenzen. Bei koplanaren
Überlappungen entscheidet die erste Fläche; solche Fälle nicht als zuverlässige
Bauteilzuordnung benutzen.

Fünf neue Tests erst wegen fehlender Funktion fehlgeschlagen, nach Implementierung
bestanden: Verdeckung/Triangelreihenfolge, analytische Tiefe geneigter Flächen,
Kamerarichtung/ausserhalb des Bildes, ungültige Eingaben und der echte
Ozelot-Kopf mit diagnostisch veränderter Augenpartie.

Unabhängige Luna-Codeprüfung fand zusätzlich einen Fehler bei skalaren/leeren
Rastergrössen. Ein sechster Regressionstest reproduzierte ihn; Eingabeprüfung
korrigiert. Der gemeinsame enge Prüflauf umfasst jetzt 21 Tests, nicht eine
visuelle Qualitätsbewertung.

Aus dem aktiven Worktree mit der NumPy-fähigen Laufzeit:

```powershell
& 'C:/Users/Andrin/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe' -B -m unittest tools.free_mesh.test_surface_visibility -v
```

Der letzte Test reproduziert den blinden Fleck auf dem wirklichen Kandidaten.
Er beweist die zusätzliche Unterscheidungsfähigkeit, nicht eine bessere Form.
Kein neuer Render, keine Änderung am geöffneten Vergleich, keine Form-,
Textur-, Animations-, Runtime- oder Performance-Freigabe in diesem Schritt.
