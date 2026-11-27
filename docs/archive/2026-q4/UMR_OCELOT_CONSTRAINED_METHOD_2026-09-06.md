# Ozelot – recherchierte Methode und realer Rekonstruktionstest

## Ergebnis und ehrliche Grenze

Neuer separater Entwurf: `Modelle/Exports/ocelot_constrained_reference_20260906_v1/`.
Ein lokaler, datengetriebener Formabgleich ist implementiert und an den tatsächlichen Vorlagen ausgeführt. Das Modell ist **weiterhin nicht 1:1 und nicht freigegeben**. Der neue Abgleich verringert die sichtbare Silhouettenabweichung, kann aber mit einer begrenzten Koordinatenanpassung fehlende Wangen-, Stirn- oder Halsanatomie nicht erzeugen. Keine weitere reine Parameter-Patchserie als Lösung ausgeben.

Körper, acht Beinsegmente, vier Pfoten und Schwanz bleiben in diesem Methodenexperiment v6; sie sind weiterhin beanstandet und nicht als richtig geschützt. Keine Runtime-Datei, Originaltextur, Animation oder frühere Variante ersetzt. Es wurde nichts hochgeladen und kein kostenpflichtiger Dienst verwendet.

## Recherche und Auswahl

- [Mitsuba: Shape optimization](https://mitsuba.readthedocs.io/en/latest/src/inverse_rendering/shape_optimization.html) zeigt die Optimierung einer Geometrie aus mehreren Bildern sowie die Gefahr lokal verknäuelter Flächen bei naiven Vertex-Updates. Die Anleitung verwendet kontrollierte Referenzkameras und eine regularisierte Large-Steps-Darstellung. Sie bietet auch eine LLVM-AD-Variante. Hier wurde **nicht Mitsuba installiert oder dessen Algorithmus nachimplementiert**, sondern das Prinzip eines zusammenhängenden, begrenzten Formraums mit getrennten Kameradaten übernommen.
- [TripoSR: tatsächlicher Entrypoint](https://github.com/VAST-AI-Research/TripoSR/blob/main/run.py) hat einen CPU-Fallback; mehrere Eingabebilder werden einzeln verarbeitet. Das ist keine gemeinsame genaue Rekonstruktion unserer sechs Ansichten. Kein Generator installiert und keine Gewichte heruntergeladen.
- [Part-Based Modelling of Compound Scenes From Images, CVPR 2015](https://openaccess.thecvf.com/content_cvpr_2015/html/Hengel_Part-Based_Modelling_of_2015_CVPR_paper.html) motiviert Rekonstruktion über zusammengehörige 3D-Bauteile und mehrere Silhouetten. Das ist kein fertiger Minecraft-/Ozelot-Generator.
- [Consistency of Silhouettes and Their Duals, CVPR 2016](https://www.cv-foundation.org/openaccess/content_cvpr_2016/papers/Trager_Consistency_of_Silhouettes_CVPR_2016_paper.pdf) untersucht, wann Bildsilhouetten zu einer gemeinsamen 3D-Form passen. Unsere generierten Ansichten wurden damit **nicht als konsistent oder inkonsistent bewiesen**; dafür fehlen verifizierte Kamera-/Posendaten.

Context7-Aufruf wegen abgelaufener Anmeldung nicht möglich; frei zugängliche Primärquellen verwendet. Hardware lokal geprüft: Intel Iris Xe, rund 31.65 GiB RAM, keine NVIDIA-GPU in der Geräteabfrage, rund 99.6 GiB freier Platz zu Beginn. Kein CUDA-Verfahren für diese Hardware behauptet. NumPy/Pillow und vorhandenes Blender 4.5.9 genügen für den implementierten Versuch.

## Quellen und Vergleich

- Original: `reference-original.png`, 830×358, SHA-256 `a41ca1beb0f77d705b14fc0e9336a8267e2eea13a48a7f30f653d9ca613f8712`.
- Generierte Ansichten: `reference-sixview.png`, 1536×1024, SHA-256 `f9671b5ead5066cee9560f3e0f651a74afc79dbe14b448c249785f8c42b7d120`.
- Letzter abgelehnter Entwurf: `ocelot_whole_profile_20260906_v6/after-parts.json`, SHA-256 `db9d01775344fbbaadadf1728d1e7e38f14f7f3bd71e7972daa83b4e0ed7b160`.
- Neuer Entwurf: `after-parts.json`, SHA-256 `166b1add227b4c745a7d3fa4fa35cf0127effadacd2f32fb7a2b853b7cecf9b5`.
- X vorwärts, Z oben. V6-Kamera und Ruhe-/Display-Transformationen unverändert. Numerische Kamera geerbt, nicht neu kalibriert. Herkunft und Hyperparameter: `method-provenance.json` im Export.

## Was jetzt anders arbeitet

1. Alle Markierungen sind an echte Mesh-Vertices oder gewichtete Flächenzeugen gebunden. Grüne Irismittelpunkte werden aus klar deklarierten Ausschnitten der unveränderten Bilder bestimmt, ausdrücklich **nicht** als Grenzen der gesamten Augenöffnungen.
2. Ein NumPy-Solver minimiert Huber-robuste Punktfehler mit echten Parametergrenzen. Der Datenrang wird vor und ohne Prior geprüft. Die 10 Beobachtungen in zwei Ansichten bestimmen nur **6 von 12** Parameterrichtungen; FRONT allein nur 2 von 12. Keine eindeutige Form aus diesem Fit behaupten.
3. Eine gemeinsame monotone X/Z-Koordinatenabbildung wirkt auf ganze Kopf-, Augen-, Ohr-, Nasen-, Kiefer- und Halsteile. Y/Breite bleibt unverändert. Der hintere Halsansatz bleibt fest. Keine getrennten Bildverzerrungen pro Ansicht, keine gespaltenen Teile, keine projizierten Vorlagen als Material.
4. Der tatsächliche Vordergrund der Vorlage wird unter expliziter Grauhintergrund-Annahme ermittelt. Die Vereinigung aller projizierten Dreiecke des vollständigen opaken Modells liefert dessen Silhouette. Für eine binäre Gesamt-Silhouette ist keine Tiefensortierung nötig; sie würde erst für den vordersten Flächenbesitzer/Materialvergleich benötigt.
5. Ein begrenzter lokaler Suchlauf vergleicht zwei tatsächliche Bildfenster. Ein schmaler unsicherer Bildrand zählt nicht zur Optimierungsfunktion. Strenge Pixelabweichungen bleiben separat ausgewiesen. Das Verfahren beweist kein globales Optimum.
6. Der Rechen-Rasterizer wird gegen die echten Blender-RGBA-Bilder geprüft. Dadurch wird nicht nur eine mathematische Ersatzansicht bewertet.

## Messwerte – keine Gesamtähnlichkeit

| Messung | Vorher | Nachher |
| --- | ---: | ---: |
| Original: abweichende Vordergrundpixel im Fenster 165×150 | 2230 | 1846 |
| FRONT: abweichende Vordergrundpixel im Fenster 145×150 | 2235 | 1771 |
| Original: Punkt-RMS, 6 Entwicklungsmarkierungen | 4.82 px | 3.84 px |
| FRONT: Punkt-RMS, 4 Entwicklungsmarkierungen | 3.98 px | 1.83 px |

Alle Fit-Messungen sind Entwicklungsdaten. Es gibt **keine unabhängigen Holdouts**. Die Kamera ist eine Hypothese; eine Verschiebung um zwei Pixel verändert beim reinen Punkt-Fit einzelne Parameter um bis zu 0.02441 Modelleinheiten. Diese Sensitivität ist **kein** erneuter vollständiger Silhouettenlauf. Wangenhöhe und hintere Kronenhöhe erreichen im finalen Versuch eine Konstruktionsgrenze. Nicht daraus schliessen, dass diese Grenze die richtige Anatomie ist.

## Tatsächliche Sichtprüfung / Differenzprotokoll

| Region | Beobachtung im neuen echten Render | Status |
| --- | --- | --- |
| Augenlage | Vertikale Lage näher an den deklarierten Farbbeobachtungen; komplette Augenform damit nicht bestätigt | needs-change |
| Krone/Ohren | Kontur lokal angenähert; grosse Stirn-/Seitenflächen bleiben kastenförmig | needs-change |
| Wangen/Schnauze/Kinn | Flächige Backen, harte Übergänge und kleiner unterer Kieferabschluss entsprechen der Vorlage weiterhin nicht | needs-change |
| Hals | Zusammenhängend und eingebettet, aber sichtbarer Anschluss weiterhin nicht freigegeben | needs-change |
| Körper/Beine/Pfoten/Schwanz | Aus v6 übernommen, weiterhin vom Nutzer beanstandet | needs-change |
| Fell/Material | Nur diagnostische Farben; keine passende finale Textur | unverified |

Die Überlagerung ist ein Kontrollwerkzeug, kein Freigabebeweis. `vergleich.html` zeigt Original/vorher/nachher, tatsächliche Ganzkörperbilder und sechs Ruhepose-Kontrollen. Nur Original und FRONT gingen in diese Anpassung ein; die anderen vier Ansichten sind nicht passend optimiert.

## Prüfungen und Grenzen

- Abschliessend 17 fokussierte unittest-Tests bestanden, Sensitivitätsprotokoll erneut nachgerechnet und aktiver Projekt-Truth-Prüfer bestanden.
- Käfigtests zunächst rot wegen fehlendem Modul, dann grün; Tests für Identität, lineare Darstellung, Spiegelung, Grenzen, Eigentümerbindung und Quellschutz.
- Solver-Tests wurden zuerst durch fehlendes pytest blockiert und danach auf unittest umgestellt; keine rückwirkend vollständige Red-Green-Historie behaupten.
- Ein Fehler in der Sensitivitätsdiagnose wurde bei der Abschlussprüfung korrigiert: Vergleich jetzt Punkt-Fit gegen Punkt-Fit, nicht gegen den späteren Silhouetten-Fit. Regressionstest zuerst rot, danach grün. Modell und Bilder unverändert; Korrektur in `method-provenance.json` dokumentiert.
- 32 geschlossene verbundene Besitzer in Ruhe- und Displaypose geprüft; lokale Dreiecksorientierung erhalten; alle 62 statischen Besitzer-/Eltern-Pivotprüfungen bestanden.
- 12 Render-/Mesh-Bindungen geprüft. Projektion der tatsächlich erzeugten Mesh-Zeugen stimmt bis ca. 1.14e−13 px mit dem Fit überein.
- Rechenmaske gegen Blender-Deckkraft: 6/2 abweichende Pixel vorher und 3/2 nachher, unter beiden Kamerahypothesen.
- Statischer GLB-Wiederimport: 32 Teile, gleiche Eltern, 2418 Dreiecke, Weltpunktfehler 0.0.
- Vergleichsseite in separatem unsichtbarem Edge-Profil gerendert und Screenshot angesehen. Kein offenes Arbeitsfenster oder Minecraft fokussiert. DOM-Dump blieb leer; daraus keine bestandene DOM-/Reglerprüfung behaupten.
- Keine Blockbench-MCP-Verbindung verfügbar, keine Minecraft-/Animation-/Performanceprüfung in diesem Versuch. Keine Runtime-Freigabe.

## Prozesswissen für den Skill

Diese Erkenntnisse sind eine getestete Arbeitsmethode, **kein Training eines neuen KI-Modells**. Vor einer globalen Skill-Aufwertung muss das Verfahren eine neue Referenz ohne handangepasste Sonderregeln erfolgreich nachbauen. Jetzt ist lediglich nachgewiesen, dass begrenzte echte Kontur- und Punktoptimierung technisch funktioniert. Die gewünschte Formqualität ist nicht erreicht.

Die nächste Modellierungsmethode muss die noch fehlenden semantischen Flächen ausdrücken können; weitere Käfigverschiebungen derselben kastenförmigen Ausgangsgeometrie reichen nicht. Unverifizierte Kameras/Posen dürfen nicht durch erfundene Tiefenwerte kaschiert werden. Aus diesen generierten Bildern lässt sich kein immer korrektes 1:1-Verfahren garantieren.
