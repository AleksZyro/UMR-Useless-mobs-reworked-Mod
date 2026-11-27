# Ozelot: Referenz und echte Formstudie

## Aktueller Nachbau v0.5: Haltung, Schulterwinkel und Fellvorschau

v0.4 vom Nutzer erneut als nicht bildgetreu abgelehnt. Neue separate Variante unter `Modelle/Exports/ocelot_reference_refinement_20260903_113415_461560/reference-fur-preview-113841_303326/ocelot.bbmodel`.

| Unveränderte Referenz | Tatsächliche Blockbench-Aufnahme v0.5 |
| --- | --- |
| ![Vorlage](../Modelle/References/ocelot-native-v3/ocelot-anatomy-concept-v1.png) | ![Nachbau](../Modelle/Exports/ocelot_reference_refinement_20260903_113415_461560/reference-fur-preview-113841_303326/three-quarter.png) |

- Schulterkappen als ganze Cuboids um −19° geneigt, Keulen um −7°. Zusammengesetzte Drehungen erhalten die Kantenlängen. Nasenrücken verkürzt, Schnauze leicht angehoben. Schwanzlänge ab Ansatz auf 78 % der v0.4-Länge reduziert, Querabmessungen nicht gestreckt.
- Separate statische Konzept-Haltung: ferne Vorder-/Hinterbeinkette um 14°/22° vorversetzt, Pfoten gegengedreht und gemessenen Sohlenversatz korrigiert. Kein Laufclip und kein Nachweis natürlicher Animation. Grauvergleich ist weiterhin Neutralhaltung, nicht dieselbe Pose wie das Fellbild.
- Helle Brust/Bauchpartie erweitert, obere Körperflächen angepasst. Übergänge bleiben sichtbar kastenförmig; die helle Unterseite wirkt noch zu abgesetzt. Diese Änderung ist **keine Formfreigabe**.
- Vorhandenen generierten Fellatlas `Modelle/Exports/ocelot_v3/generated_fur_v2_candidate/ocelot.png` unverändert wiederverwendet. Provisorische UV-Projektion für Fell, Gesicht und Beine, abwechselnde dunkle Schwanzsegmente. Keine neue KI-Generierung und keine Übermalung der Originaltextur. Das Bild trifft weder die genaue Fleckenverteilung noch Farbvariation der Vorlage; einzelne Flecken sind angeschnitten/verzogen und UV-Nähte sichtbar.
- Echte Aufnahmen von Dreiviertel, Front, Seite, Rücken und Kopf erstellt; Ganzkörper-Dreiviertel/Seite sowie Kopf der ersten Fassung und Front/Rücken der letzten Fassung angesehen. Die neue Fellkamera rahmt den aktuellen Körper grösser ein; nicht als pixelgenau mit der Konzeptkamera oder vorherigen Serie übereinstimmend ausgeben.
- 16 enge Tests bestanden (13 bestehende, drei neue für Grössenerhalt ganzer Schulterteile, Sohlenlage und UV-Grenzen). Tatsächlicher Projekt-Export erhält Cuboid-Geometrie bis 0,0001. Die Original-PNG-Datei ist unverändert; Blockbench kodiert das eingebettete PNG neu, dessen dekodierte RGBA-Pixel sind identisch. Ein erster unzulässiger Bytegleichheits-Check fiel genau wegen dieser Neukodierung durch und wurde durch Pixelvergleich ersetzt.

**Weiter offen:** genaue Kopf-/Schulterkontur, weichere Rumpfanschlüsse, Bildfarben, Fleckenlayout und texturierte Rundungen. Weiter nur eine unfertige Referenzstudie, keine 1:1-Rekonstruktion, keine Produktionsänderung oder Animationsfreigabe. Die klar sichtbaren Restabweichungen dürfen nicht durch einen Testzähler als erledigt dargestellt werden.

## Historischer Nachbau v0.4: längerer Körper und anatomische Details

Nutzer verlangt längeren Körper und genauere Schulter-, Gesichts-, Pfoten-, Bauch-, Bein-, Schnauzen-, Rücken- und Schwanzformen. Separate Arbeitskopien unter `Modelle/Exports/ocelot_reference_refinement_20260903_112613_114887/`: `after.bbmodel` mit neutralem Prüfmaterial und `colour-study.bbmodel` mit fünf vorläufigen Farbflächen. Keine Spielressource ersetzt.

| Unveränderte Konzeptvorlage | Echter Editor, Form und vorläufige Farbflächen |
| --- | --- |
| ![Vorlage](../Modelle/References/ocelot-native-v3/ocelot-anatomy-concept-v1.png) | ![v0.4](../Modelle/Exports/ocelot_reference_refinement_20260903_112613_114887/colour-study-three-quarter.png) |

| Vorige Form v0.3 | Neue Form v0.4, gleiche Kamera und Vergrösserung |
| --- | --- |
| ![Vorher](../Modelle/Exports/ocelot_reference_refinement_20260903_112613_114887/before-three-quarter.png) | ![Nachher](../Modelle/Exports/ocelot_reference_refinement_20260903_112613_114887/after-three-quarter.png) |

- Hüfte samt Hinterbeinen um fünf Modellpixel nach hinten versetzt und den Bauchraum neu aufgebaut. Keine globale Längsstreckung von Kopf oder Gliedmassen. Brustkorb, Bauch, Lende, Brustunterseite und Hals haben getrennte Konturen.
- Schulter-/Keulenkappen aus abgeschrägten vollständigen Cuboids, kleinere anschliessende Armabschnitte; weiterhin erkennbare kantige Übergänge. Pfoten mit niedriger Sohle, abgeschrägtem Spann und drei ausgeformten Zehen je Pfote.
- Kopf mit Schläfen/Stirn, Augenrahmen, Augen/Pupillen/Augenwinkeln, Brauen, Wangen, Nasenrücken, zwei Schnauzenhälften, Nase und geschlossenem Kieferanschluss. [Echte Nahaufnahme](../Modelle/Exports/ocelot_reference_refinement_20260903_112613_114887/head-detail-colour.png). Gesicht bleibt schematisch; keine fertige Fell-/Gesichtstextur.
- Sieben statt fünf vollständige Schwanzabschnitte, verjüngt und mit engeren Stützpunkten in der Biegung. 28 Gruppen, 259 Cuboids insgesamt. Mehr Cuboids sind kein Qualitäts- oder FPS-Nachweis; Optimierung und Bewegungsprüfung fehlen.
- Ursprüngliche v0.3-Quelle und deren neun Tests bleiben erhalten; vier neue v0.4-Strukturtests. Alle 13 bestanden, drei beteiligte Skripte kompilieren. Tatsächlicher Blockbench-Projektexport hält Geometrie innerhalb 0,0001; Farb- und Graufassung sind geometrisch identisch. Ein Atlas mit fünf unterschiedlichen UV-Bereichen, im Export geprüft. Originalreferenz, alter Ausgangskandidat und v0.3-Reviewdatei hashgeschützt.
- Erster Vergleich schnitt den verlängerten Schwanz ab: verworfen, neue Serie mit mehr Rand für beide identischen Kameras. Erste Mehrmaterialvorschau färbte wegen modellweiter Texture-Zuweisung alles dunkel; verworfen und durch einen gemeinsamen UV-Farbatlas ersetzt. Diese Fehlversuche bleiben historische Diagnose, keine gültigen Ergebnisbilder.
- Fünf Richtungen je Grau-Vorher/Grau-Nachher/Farbstudie erfasst. Endfassung in Dreiviertel-, Rücken-, Gegenseiten- und Kopf-Nahansicht angesehen; Front und andere Seite der unmittelbar vorherigen Fassung angesehen. Keine Animation oder Laufzeitintegration.

**Offen:** Rücken-/Schulter-/Keulenübergänge weiterhin zu stufig gegenüber der Vorlage, grosse Flächen noch einfach. Fellflecken, Schwanzringe und endgültige UVs fehlen. Konzeptpose/-kamera sind nicht exakt nachgestellt. Bewegungsanschlüsse und Performance ungeprüft. Nicht 1:1, nicht produktionsreif; weder Release noch globale Skill-Änderung.

Lektion: Beim Verlängern eines Kandidaten müssen beide Vergleichskameras genug gemeinsamen Bildraum behalten. Für das GeckoLib-Einformat eine gemeinsame Farbpalette mit UV-Zuweisungen verwenden; eine erfolgreiche Material-Toolantwort allein belegt keine getrennten Materialien.

## Historischer Nachbau v0.3: Beine und Ohren – 3. September 2026

Nutzerfeedback: «die beine sind komisch und ohren sind nicht beim bild». Die vorige Form ist damit nicht freigegeben. Gezielt Beine und Ohren überarbeitet; Kopf, Hals, Rumpf und Schwanz geometrisch unverändert.

Separate Arbeitskopie: `Modelle/Exports/ocelot_reference_refinement_20260903_105038_470138/after.bbmodel` (90 Cuboids, 26 Gruppen). Keine Spielressource ersetzt.

| Unveränderte Vorlage | Tatsächlicher Blockbench-Nachbau, graues Prüfmaterial |
| --- | --- |
| ![Referenz](../Modelle/References/ocelot-native-v3/ocelot-anatomy-concept-v1.png) | ![Aktuell](../Modelle/Exports/ocelot_reference_refinement_20260903_105038_470138/after-three-quarter.png) |

| Verworfene v0.2 | Überarbeitete v0.3, identische Kamera und Skalierung |
| --- | --- |
| ![Vorher](../Modelle/Exports/ocelot_reference_refinement_20260903_105038_470138/before-three-quarter.png) | ![Nachher](../Modelle/Exports/ocelot_reference_refinement_20260903_105038_470138/after-three-quarter.png) |

- Die dreifach gestuften Unterschenkel durch jeweils eine geschlossene, aufrechte Form ersetzt. Pfoten bleiben eigenständig; die Position folgt dem unteren Beinanschluss.
- Sichtbaren Hinterlaufknick nach hinten verlegt. Eine breitere, annähernd senkrechte Keule geht in den angewinkelten Abschnitt über. Die Kontur folgt der oberen Konzeptansicht; sie ist keine vollständige anatomische Rekonstruktion eines Katzenbeins. Eine im Editor entdeckte Kerbe am Knick mit einer vollständig dem Oberbein zugeordneten Abdeckung geschlossen.
- Ohren verbreitert und flacher aufgebaut: geschlossene Rückseite, Rand und vertiefte Innenfläche. Beide Ohren bleiben eigenständige Bones. [Echte Detailaufnahme](../Modelle/Exports/ocelot_reference_refinement_20260903_105038_470138/ear-detail-clay.png). Keine fertige dunkle Rand-/rosa Innentextur vorhanden.
- Neun fokussierte Strukturtests bestanden, darunter ungestufte Unterschenkel, vertiefte Ohrfläche und unveränderte geschützte Körperregionen. Beide Hilfsskripte kompilieren. Tatsächlicher Blockbench-Import, fünf Vergleichsansichten und Projekt-Export erfolgt; geometrischer Roundtrip innerhalb 0,0001 geprüft. Originalreferenz, Ausgangskandidat und vorheriges Review unverändert (Hashes im `evidence.json`).
- Im Editor Dreiviertel, Front, Seite und Ohrdetail der letzten Fassung angesehen; Rücken/Gegenseite ebenfalls erfasst. Die unmittelbar vorherige Fassung wurde auch von hinten und der Gegenseite angesehen. Kein Bewegungs- oder Laufzeittest dieser Studie.

**Weiter offen:** Schulter-/Keulenflächen sind noch plattig; Oberbeinübergänge bleiben grob. Die neutralen, symmetrischen Standbeine sind nicht die asymmetrische Pose des Konzepts. Ohrform und Silhouette sind noch nicht vom Nutzer bestätigt. Augen/Fell, finale UVs, Gelenkabdeckung bei Bewegung und Animationen fehlen. Konzeptkamera nicht exakt rekonstruiert. Kein «1:1»- oder Qualitätsnachweis durch Tests.

Lektion für die nächste Skill-Verfeinerung: Mehr gestufte Einzelquader erzeugen nicht automatisch bessere Anatomie. Die Richtung sichtbarer Gelenke und eine zusammenhängende Kontur müssen zuerst stimmen. Bei Ohren zählt die erkennbare Rand-/Innenform, nicht nur Breite und Höhe. Neue Regel hier dokumentiert; installierten Skill in diesem Schritt nicht verändert.

## Historischer Nachbau v0.2 – 3. September 2026

Separate Arbeitskopie: `Modelle/Exports/ocelot_reference_refinement_20260903_103129_626942/after.bbmodel`.

| Vorher, echte Editoraufnahme | Nachher, gleiche Kameraposition und Vergrösserung |
| --- | --- |
| ![Vorher](../Modelle/Exports/ocelot_reference_refinement_20260903_103129_626942/before-three-quarter.png) | ![Nachher](../Modelle/Exports/ocelot_reference_refinement_20260903_103129_626942/after-three-quarter.png) |

- Schädel samt Kopf-Pivots um zwei Modellpixel abgesenkt, Hals um einen. Ohren verkürzt und nach aussen versetzt.
- Schädelbreite von 6,2 auf 7,5 Pixel erhöht; breitere Schnauze und Unterkiefer. Kopf-/Schulterbreite nähert sich damit der Frontvorlage an; kein universelles Anatomiemass.
- Breitere, leicht gestufte Ober-/Unterschenkel und Pfoten. Hinterlaufknick tiefer und weiter vorne. Alle Formteile bleiben vollständige Cuboids auf einem Bone.
- Sichtprüfung entdeckte trotz vertikal bestandenem Anschluss noch eine 1,2-Pixel-Kerbe hinter dem Kiefer. Auch den räumlichen Halsanschluss korrigiert und als Regression geschützt.
- Echter Blockbench-Stand: 92 Cuboids, 26 Gruppen, neutrales Prüfmaterial. Export erhält Positionen/Ursprünge/Drehungen innerhalb von 0,0001; diese Toleranz berücksichtigt Blockbenchs dezimale Rundung. Keine Laufzeitfreigabe.
- Sechs gezielte Tests bestehen. Fünf Richtungen je Vorher/Nachher aufgenommen. Dreiviertel/Front der jüngsten Serie angesehen; beide Seiten und Rücken der unmittelbar vorherigen schmaleren Kopffassung ebenfalls angesehen. Kein vollständiger Bewegungstest.
- Nach einem Blockbench-Neustart schnitt der alte feste Zoom Bilder ab. Die neue Aufnahme bestimmt den Ausschnitt aus tatsächlich projizierten Cube-Vertices und übernimmt denselben Zoom in die Nachher-Aufnahme. `evidence.json` protokolliert Kameras, Zoom und geschützte Dateihashes. Die Konzeptkamera ist weiterhin **nicht exakt rekonstruiert**.

**Weiter offen:** plattige Schulterübergänge, zu gleichförmige Flanke, Schnauzen-/Wangenkontur, Gelenkabdeckungen in Bewegung und Fell-/Augentextur. Kein endgültiges Qualitätsurteil, keine Animation oder Produktionsübernahme. Originalreferenz und bisheriger Spielkandidat sind unverändert.

Lektion für die nächste Skill-Verfeinerung: Anschlussprüfungen müssen alle drei Achsen berücksichtigen; nach Fenster-/Viewportwechseln darf kein fester Kamera-Zoom vorausgesetzt werden. Vorher/Nachher brauchen trotzdem dieselbe Projektion und Skalierung.

## Historischer Ausgangspunkt v0.1

Status: **unfertiger, nicht freigegebener Nachbau**. Keine Produktionsressource wurde ersetzt.

## Direkter Vergleich

Die Kameras sind noch nicht exakt angeglichen. Daher kein prozentualer Ähnlichkeitswert.

| Unveränderte Konzeptvorlage | Tatsächlicher Blockbench-Export, neutrale Oberfläche |
| --- | --- |
| ![Vorlage](../Modelle/References/ocelot-native-v3/ocelot-anatomy-concept-v1.png) | ![Formstudie](../Modelle/Exports/ocelot_reference_study_20260903_v3/clay-three-quarter.png) |

Die Vorlage enthält drei leicht widersprüchliche Perspektiven. Die obere Ansicht ist die Hauptreferenz; verdeckte Flächen bleiben Annahmen.

## Noch sichtbare Abweichungen

- Kopf und Ohren stehen zu hoch; der Übergang zum Hals ist zu blockartig.
- Der Brustkorb läuft noch zu gleichförmig in den Bauch über.
- Unterschenkel wirken wie Stäbe; Schulter und Hinterkeule brauchen die breite, geschwungene Silhouette der Vorlage.
- Schnauze und Unterkiefer sind zu kantig; hinter dem Unterkiefer ist eine sichtbare Lücke.
- Pfoten, Schwanzverjüngung und Gelenkabdeckungen sind noch nicht ausreichend ausgearbeitet.
- Fellzeichnung, Augen, finale UVs und Animationen fehlen vollständig. Grau ist nur Prüfmaterial.

## Erste Bezugspunkte

Manuell aus der 1402 × 1122 Pixel grossen Vorlage abgelesene, ungefähre Punkte der oberen Ansicht; keine automatisch gemessene Kontur. Ursprung links oben, Toleranz etwa 10 Pixel. Keine 3D-Koordinaten daraus behaupten.

| Bezugspunkt | x | y |
| --- | ---: | ---: |
| Nasenspitze | 1256 | 221 |
| Schädeloberkante, ohne Ohren | 1150 | 112 |
| Schulteroberkante | 976 | 116 |
| Hüftoberkante | 556 | 127 |
| Sichtbarer Vorderellbogen | 902 | 346 |
| Sichtbarer Hinterlauf-Knick | 476 | 381 |
| Vorderpfoten-Sohle | 902 | 511 |
| Hinterpfoten-Sohle | 506 | 506 |
| Schwanzansatz | 490 | 172 |
| Schwanzspitze | 68 | 334 |

Diese Punkte müssen für einen belastbaren Vergleich mit übereinstimmender Kamera erneut präzisiert werden. Der bisherige Nachbau erfüllt dieses Prüftor noch nicht.

## Dateien und überprüfter Umfang

- Editierbare Arbeitskopie: `Modelle/Exports/ocelot_reference_study_20260903_v3/ocelot-clay-review.bbmodel`.
- Echte Editorbilder: `clay-three-quarter.png`, `clay-side.png` im gleichen Ordner.
- Frühere leere oder angeschnittene Bilder sind Fehlversuche, keine Freigabebelege.
- Reproduktionsskript: `tools/visual_qa/ocelot_reference_study.py`; neuer eindeutiger Ausgabeordner, flaches Prüfmaterial, reduzierte Kamera-Vergrösserung. Die letzte Skriptanpassung wurde noch nicht komplett erneut ausgeführt; ihre Einzelschritte wurden zuvor im Editor benutzt.
- Vorlagen-SHA256: `7577f7007e8195e0f4f9b6e5c9e56c94ecf75eb1e0793a93207cd88e31fe7d74`.
- Unveränderter Ausgangskandidat-SHA256: `5ef5a5df881f2e8e2e531c31b6ab0bae9d42c28875fdce0cdf1f65676ea5061e`.
- Einlesen, Screenshot und `.bbmodel`-Export im echten Blockbench geprüft. Keine Animation, kein GeckoLib-Laufzeitexport und kein Spieltest dieser Formstudie.

## Wiederverwendbarer Skill

`minecraft-reference-modeling` bleibt experimentell. Er verlangt feste Referenzen, einen echten Bild-/Modellvergleich, starre anatomische Bones und getrennte Abnahmen für Form, Textur, Bewegung und Laufzeit. Er ist kein trainierter Bild-zu-3D-Generator. Nächster Schritt: Kamera ausrichten und die oben genannten anatomischen Abweichungen korrigieren; erst danach Textur und Animation.
