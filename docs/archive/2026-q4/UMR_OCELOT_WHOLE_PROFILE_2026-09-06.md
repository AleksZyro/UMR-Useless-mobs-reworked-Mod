# Ozelot: vollständige beanstandete Regionen neu aufgebaut

## Ergebnis und Grenze

**Needs-change. Das verlangte 1:1 ist nicht erreicht.** Neue Studien unter
`Modelle/Exports/ocelot_whole_profile_20260906_v1` bis `v6`.
Die letzte Fassung v6 enthält den Kopf-/Halsstand v5, neue zusammenhängende
Pfoten mit flachen vorderen Kerben und einen neu aufgebauten Schwanz.
Keine Modressource, handgemachte Textur, Animation oder alte Exportfassung ersetzt.
Kein Minecraft-/Blockbench-Fenster aktiviert, keine Eingabe in das Spiel eingefügt.

Die bisherigen Kopfgrundfehler sind mit der neuen Flächenkonstruktion nicht
zuverlässig gelöst. Nach mehreren tatsächlichen Renderprüfungen wird diese
Kopf-Rezeptserie nicht als weitere erfolgreiche 1:1-Rekonstruktion fortgeschrieben.
Das Stop-/Neubewertungskriterium des Skills `minecraft-reference-modeling` greift.
Es liegt keine Nutzerfreigabe vor. Keine Animation oder finale Felltextur begonnen.

## Quellen und Trennung

- Dominante Originalvorlage, 830×358:
  `reference-original.png`, SHA-256
  `a41ca1beb0f77d705b14fc0e9336a8267e2eea13a48a7f30f653d9ca613f8712`.
- Frontansicht, 182×174: `reference-face.png`, SHA-256
  `cf97d6bd7c1a388b7484748213827d95b83f6fec216920b37b0a41cef0588797`.
- Ergänzendes generiertes Blatt, 1536×1024: `reference-sixview.png`, SHA-256
  `f9671b5ead5066cee9560f3e0f651a74afc79dbe14b448c249785f8c42b7d120`.
- Unveränderter verworfener Ausgangsstand:
  `ocelot_nasal_transition_20260906_v1/after-parts.json`, SHA-256
  `27baf79c8988a339b23328b0edb06ce78b3176fd02d034af0bfb79b97744102a`.
- Referenzkamera bleibt vorläufig. Die Sechsansichten sind keine verifizierte
  konsistente Vermessung. Ruhe- und Displaypose sind unterschiedliche Artefakte.
- Vorher/Nachher-Ganzkörper verwenden dieselbe gespeicherte Kamera und Pose,
  gemeinsamen Ausschnitt `[-64,-32,958,422]`, Faktor 2, 1916×844 Pixel.
  Keine anisotrope Bildverformung, Referenzprojektion oder Bildretusche.
- `after-rest-*.png` zeigt ausdrücklich die Ruhepose. Diese sechs Bilder sind
  **kein erfolgreicher Anpassungsnachweis an alle sechs Referenzbilder**.

## Tatsächlicher Umbau

| Region | Änderung | Tatsächlicher Befund / offene Grenze |
| --- | --- | --- |
| Ganzer Kopf | Durchgehendes semantisches Flächennetz, geschlossener Schädel, Augenvertiefungen, verbundene Maulflächen; keine weitere CSG-Naseneinzelkorrektur | Weiterhin zu vereinfachte grosse Wangen-/Stirnflächen. Augen-/Gesichtswirkung nicht referenzgleich. |
| Kiefer/Maul | Neuer vollständiger Besitzer; exponierte seitliche Halteleiste entfernt, untere Maulflächen reichen in v5 tiefer, kurze sichtbare Kinnkante; Nasenrücken als flache Mitte statt Spitze | Frontwirkung verändert, Profil und Übergang sind weiterhin nicht überzeugend bzw. nicht 1:1. |
| Hals/Nacken | Ganze Querschnittskette statt alter rechteckiger Platte, Anschluss zwischen Brust und Hinterkopf | Sichtbar kantiger/dominanter Anschluss bleibt. Verdeckte Tiefe ist eine Autorenannahme. |
| Ohren | Zwei geschlossene Besitzer mit korrekt unterteilter innerer Farbfläche; keine rosa Dreiecksfläche über den Rand | Eigene Besitzer und Oberflächen technisch erhalten; Form-/Ansatzfreigabe fehlt. |
| Schwanz | Elf kurze rechteckige, geschlossene Kettenglieder statt sechs alter Teile; Kamera-Inversion repariert, Kurve und Dicke anhand echter Renderkonturen angepasst | Lokale sichtbare Kontur näher; verdeckter Ansatz und Tiefe nicht rekonstruiert. Keine Gesamtfreigabe. |
| Vier Pfoten | Neuer zusammenhängender Fersen-/Ballen-/Vorderfussaufbau, in v6 zwei flache Kerben an der Vorderseite, kein getrenntes Zehenstück | Kerbentiefe 0.012 lokale Einheiten ist eine Konstruktionshypothese, keine aus Farbgrenzen gewonnene Tiefe. Form weiterhin zu prüfen. |

32 vollständige Besitzer nach Integration. Körper und die acht bisherigen
Ober-/Unterschenkel bleiben unverändert; das erklärt sie ausdrücklich **nicht**
für richtig. Die vier Pfoten werden getrennt von den alten Beinformen bewertet.
Luna-Teilaufgaben wurden am tatsächlichen Code und an eigenen Tests überprüft.

## Fehler, die bei der Prüfung aufgefallen sind

- Erste Schwanzfunktion ignorierte die gespeicherte Rotationsmatrix/Translation.
  Roter Regressionstest und korrigierte inverse Kameraprojektion.
- Erste Schwanzpunkte und starke Spitzenverjüngung waren nicht vorlagentreu.
  Reale Pixelkonturen überprüft; eine konstruierte Punktprojektion ist kein
  Renderkontur-Nachweis.
- `declared_source_points_px` war als Bezeichnung irreführend: Punkte enthielten
  bereits Autoren-/Renderanpassungen. In v6 getrennt als `authored_control_points_px`
  und `control_projection_roundtrip_px`, Rolle `construction_roundtrip_not_image_fit`.
- Kopf v1: tiefe Brauenhöhlen, sichtbare Kieferhaltefläche und falsche diagonale
  Ohr-/Halsfarben. In den Folgefassungen korrigiert; diese Einzelreparaturen lösen
  die Gesamtform ausdrücklich nicht.
- Grünmasken an den Augen umfassen nur Pigment, nicht die vollständige Öffnung
  einschliesslich sichtbarem Weiss. Daraus wurde keine vermeintlich bewiesene
  neue Augenbreite übernommen. Registrierung bleibt ebenfalls unsicher.
- Eine Schwanzmessung bei Quellspalte x=249 enthielt auch das Hinterbein.
  Diese Spalte wurde aus dem Schwanzvergleich ausgeschlossen.

## Lokale Schwanzdiagnose, nicht Formfreigabe

Für v5 (gleiche Schwanzgeometrie wie v6) tatsächliche Quell-/Renderpixelmitten.
Quellmaske `R-B > 12`, zusätzliche Sichtprüfung und Schwellwertvariation;
Kandidat Alpha >128. Die Quellmaskierung kann dunkle Randpixel verlieren.
Markierungsunsicherheit ungefähr 2 Pixel; Kamera weiterhin vorläufig.
Entwicklungsspalten bereits zum Anpassen genutzt, keine unabhängigen Holdouts.
Kandidatenspalte liegt durch die Abtastung um 0.25 Quellpixel versetzt.

| Quellspalte | Quelle oben/unten | Kandidat oben/unten |
| --- | --- | --- |
| 10 | 183.5 / 215.5 | 182.75 / 216.75 |
| 37 | 183.5 / 217.5 | 183.25 / 217.75 |
| 67 | 184.5 / 217.5 | 183.75 / 217.75 |
| 99 | 181.5 / 217.5 | 182.25 / 216.25 |
| 130 | 175.5 / 211.5 | 175.75 / 210.75 |
| 159 | 164.5 / 202.5 | 164.25 / 203.25 |
| 184 | 150.5 / 190.5 | 150.25 / 190.75 |
| 207 | 134.5 / 179.5 | 135.75 / 178.25 |
| 228 | 120.5 / 165.5 | 117.75 / 165.75 |

Keine Prozentzahl für Ähnlichkeit und keine Verallgemeinerung auf Kopf, Pfoten,
andere Ansichten, Texturen oder Bewegung.

## Prüfungen

- Frisch 15 fokussierte Unittests bestanden: vier Kopf-, vier Schwanz- und sieben
  Pfotentests. Technische Konstruktions-/Quellschutztests, keine Schönheitsbewertung.
- v5: 18 tatsächliche Capture-Hashes geprüft; Original-, Front- und Sechsansichten-
  Hash unverändert. 62 Besitzer-/Eltern-Pivotprüfungen bestanden, in beiden Posen.
  Hauptansicht, Kopf und alle sechs Ruheansichten angesehen.
- v6: alle 18 Capture-/Meshbindungen und ursprünglichen Quellhashes frisch geprüft;
  64 Strukturprüfungen (32 Besitzer × zwei Posen) und 62 Besitzer-/Eltern-
  Pivotprüfungen bestanden. Pfotennahbild und sechs zusätzliche tatsächliche
  Display-Kontrollansichten angesehen. Oberflächenkerben sichtbar, keine
  getrennten Zehenstücke. Das bestätigt keine natürliche Bewegung oder 1:1-Form.
- v6 statischer GLB-Wiederimport bestanden: 32 Teile, 2418 Dreiecke,
  gleiche Namen/Eltern/Dreiecke, maximaler Weltpunktfehler 0.0.
  Beleg: `ocelot_whole_profile_20260906_v6/checks/static-export.json`.
  `after-parts.json` SHA-256:
  `db9d01775344fbbaadadf1728d1e7e38f14f7f3bd71e7972daa83b4e0ed7b160`.
  `reference-display-pose.glb` SHA-256:
  `f3e32479c006039989cf5a590a569a1c4209156be8bce2aa4fef0a8774eb6022`.
- Projekt-Wahrheit erneut bestanden. Die dortigen 101723 Dreiecke gehören zur
  aktiven Silverfish-Laufzeitressource, nicht zu diesem Ozelot-Entwurf.
- Nicht geprüft: laufende Animationen, Ingame-Achsen, Hitbox, Waffen, Framerate.
  Kein GLB-Export allein kann diese Eigenschaften freigeben.

## Weitere Arbeit nur mit geändertem Vorgehen

Keine nächste Nasen-/Kinnkorrektur allein als Antwort auf eine Gesamtbeanstandung.
Die bestehende Vergleichspose und Kamera müssen von Formannahmen getrennt
validiert werden; neue semantische Flächen brauchen unabhängige sichtbare
Referenzkanten. Die jetzige automatische/prozedurale Nachmodellierung hat ihre
1:1-Fähigkeit nicht gezeigt. Weder ein weiterer Dateiname noch mehr Skillregeln
oder grüne Strukturtests beheben diese Grenze.
