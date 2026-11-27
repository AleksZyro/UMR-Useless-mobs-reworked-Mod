# Ozelot: echter CPU-Rekonstruktionstest, keine Formfreigabe

Stand: 6. September 2026. Das aktive Referenzziel ist **nicht erreicht**.
Die Mod, Originalvorlagen und bisherigen Modellversuche wurden nicht ersetzt.
Kein Minecraft-Fokuswechsel, keine Zwischenvorschau geöffnet, kein Upload.

## Ergebnis und Entscheidung

Nach wiederholtem Scheitern der manuellen Kopf-/Flächenrezepte wurde tatsächlich
eine andere Methode installiert und ausgeführt: der freie Einzelbild-Generator
TripoSR mit einer lokal geprüften CPU-Oberflächenextraktion. Zwei vollständige
Meshes wurden erzeugt. **Als finale Minecraft-Geometrie verworfen.** Allenfalls
eine grobe Tiefen-/Volumenhypothese, keine vermessene Anatomie und kein Rig.

| Versuch | Tatsächliches Ergebnis | Beurteilung |
| --- | --- | --- |
| v1, grauer Originalhintergrund im Eingabetensor | 15'737 Vertices / 31'414 Dreiecke; zusätzliche graue Flächen um das Tier | Eingabeaufbereitung ungeeignet |
| v2, randverbundenen neutralen Hintergrund entfernt | 12'019 Vertices / 24'034 Dreiecke; grosse Hintergrundflächen weg | Körper erkennbar, aber Dellen, runde Ohren/Pfoten/Schnauze; nicht vorlagengetreu |
| v2, zusätzliche dunkler belichtete Clay-Kontrolle | Dasselbe Mesh, sechs neue echte Blender-Renders | Formfehler bleiben ohne Farben sichtbar; keine reine Texturstörung |

v2 hat zwei geschlossene Komponenten: Hauptkörper mit 24'018 Dreiecken und eine
kleine 16-Dreieck-Komponente mit negativem signiertem Volumen. `watertight=true`
ist damit ausdrücklich kein Nachweis eines einzigen sauberen Körpervolumens.
Es gibt keine anatomische Teilsegmentierung, Knochen, geprüften Minecraft-Achsen,
finalen UVs, Animationen oder Runtime-Freigabe.

Die sechs Farbrichtungen und sechs dunkleren Clay-Richtungen wurden angesehen.
Flanken, Rücken, Hals, Ohren, Schnauze, Pfoten und Schwanz bleiben `needs-change`.
Die Kameras rahmen das gesamte generierte Mesh ein, sind aber **nicht** auf die
Referenz kalibriert. Daraus kein Prozentwert für Ähnlichkeit und keine präzise
Proportionskorrektur ableiten. Das gefleckte Material stammt aus dem Netzwerk,
nicht aus einer nachträglichen Projektion der Originalvorlage.

## Artefakte und unveränderte Quellen

Alle Pfade relativ zum kanonischen Worktree:

- `Modelle/Exports/ocelot_triposr_cpu_20260906_v1/`
- `Modelle/Exports/ocelot_triposr_cpu_20260906_v2/`
- Jeweils `generated.ply`, `generated.glb`, `scene-code.pt`, `result.json`,
  Eingabebild, unveränderte `reference-original.png`, Runner-/Adapter-Snapshot.
- Beide `actual-renders/` enthalten jeweils zwölf echte Blender-Captures.
- v2 `clay-control/` enthält sechs weitere Captures mit Belichtung −2 EV;
  dort ist der Anteil vollständig weiss abgeschnittener deckender Modellpixel
  in allen sechs Bildern 0. Die ursprünglichen Clay-Captures waren teilweise
  überbelichtet und sind nicht der abschliessende Formkontrollsatz.

Original: 830×358 Pixel, SHA-256
`a41ca1beb0f77d705b14fc0e9336a8267e2eea13a48a7f30f653d9ca613f8712`.

v2 PLY: SHA-256
`3b4e0ab5aa64e2917fccd4bf4a0c73a0fe08495a67aa3a88e32734c74fcf2ee8`.

Vordergrundbbox der eingesetzten neutralen Hintergrundmaske: `[3,37,777,281]`.
Quadratischer Eingabetensor vor Netz-Resize: 977×977, Quellenrechteck
`[73,309,830,358]`, lange Belegung 777/977 ≈ 0.7953. Das lange Tier ist also
nicht nur ein winziges Detail im Quadrat. Die geringe Höhenbelegung beweist
keinen Seitenverhältnisfehler. Es wurde nicht anisotrop gestreckt.
Die Maske ist für diesen neutralen Hintergrund begrenzt geeignet, kein
allgemeiner Segmentierer; schwarze/neutralgraue Randteile bleiben eine Unsicherheit.

## Tatsächlich installierte freie lokale Ausführung

Isolierter Pfad: `C:/Users/Andrin/Desktop/Projekte/UMR/.tools/triposr-cpu-20260906`.
Python 3.11.9; torch 2.14.0+cpu, transformers 4.35.0, scikit-image 0.26.0,
trimesh 5.1.0. Keine CUDA-, rembg-, Gradio-, xatlas- oder torchmcubes-Installation.

- [Offizielle TripoSR-Quelle](https://github.com/VAST-AI-Research/TripoSR), MIT,
  Commit `107cefdc244c39106fa830359024f6a2f1c78871`.
- [Offizieller TripoSR-Checkpoint](https://huggingface.co/stabilityai/TripoSR),
  MIT-Modellkarte, öffentliche nicht gesperrte Revision
  `5b521936b01fbe1890f6f9baed0254ab6351c04a`.
- Checkpoint: 1'677'246'742 Bytes; geprüfter SHA-256
  `429e2c6b22a0923967459de24d67f05962b235f79cde6b032aa7ed2ffcd970ee`.
- Nur DINO-Konfiguration zusätzlich geladen, keine DINO-Gewichte:
  `facebook/dino-vitb16`, Revision `f205d5d8e640a89a2b8ef0369670dfc37cc07fc2`.
- [scikit-image marching_cubes](https://scikit-image.org/docs/stable/api/skimage.measure.html#skimage.measure.marching_cubes):
  CPU-Ersatz mit geprüftem XYZ-/Vorzeichen-/Orientierungsvertrag.

Vier explizite lokale Vendor-Anpassungen: rembg-Import erst bei optionaler
Nutzung; CPU-Isosurface-Adapter; lokale DINO-Konfiguration statt weiterer
Netzabfrage; `torch.load(..., weights_only=True)`. Der Runner erzwingt vor den
Modellimporten Offline-Modus und unterdrückt Telemetrie. Downloads erfolgten von
den offiziellen öffentlichen Quellen; Bilder blieben lokal. Keine gesperrten
Modellbedingungen akzeptiert und keine Zugangsdaten eingesetzt.

v2 gemessen: Modellladen 4.14 s, Inferenz 22.16 s, Extraktion bei Raster 192³
27.60 s. Das beweist lokale Ausführbarkeit, nicht Qualität. Die offizielle
Einzelbild-Schleife ist keine gemeinsame Mehransichten-Rekonstruktion.

## Nachweise und Grenzen

- Zehn fokussierte CPU-Adapter-/Eingabetests frisch bestanden.
- Asymmetrischer Testkörper und tatsächlicher Vendor-Adapter prüfen Achsen,
  Vorzeichen, Normierung, Orientierung sowie ungültige/fehlende Oberfläche.
- Direkter Scriptstart ausserhalb des Repositories nach bestätigtem Importfehler
  korrigiert und rot/grün geprüft; Modulstart und direkter Start lösen denselben
  Helper auf. Vorherige v1/v2-Läufe verwendeten den funktionierenden Modulstart.
- Originalpixel/Seitenverhältnis und neutrale Hintergrundbehandlung getestet.
- Tatsächlicher Vendor-Resize-Test: ein 2:1-Rechteck bleibt nach quadratischem
  Padding 2:1; ungepaddet durch den Netz-Resize wird es 1:1. Ein ungepaddetes
  rechteckiges Bild ist deshalb kein gültiger unverzerrter A/B-Kontrollzweig.
- 30 Capture-/Mesh-Hashbindungen, Quellenhashes, Bildgrössen und Framing-Flags
  mechanisch geprüft. Importierte Vertex-/Dreieckzahlen stimmen. Kein vollständiger
  Koordinaten-Roundtrip, keine Anatomieachsen-/Kamera-/Animationsfreigabe daraus.
- Projekt-Wahrheitsprüfer separat erneut ausgeführt; keine Runtime-Datei editiert.

## Skill 10 und weiterer sinnvoller Schritt

Der Referenzmodellierungs-Skill unterscheidet nun komplette Eingabepipelines,
lange Vordergrundbelegung, echte CPU-Adaptertests und materialunabhängige
Geometriefehler. Der offizielle Strukturprüfer und 46 vorhandene Skill-Helfertests
bestehen frisch. Ein neuer Luna-Szenariotest
erkennt die falschen Qualitäts-/Multi-View-Schlüsse, schlug zunächst aber einen
ungeeigneten ungepaddeten A/B-Zweig vor. Daraufhin wurden die Anleitung und der
Test des tatsächlichen Vendor-Resize ergänzt. **Keine nachgewiesene allgemeine
Rekonstruktionsfähigkeit und kein Training des Basismodells.**

`skill-v10-snapshot/` sichert den ersten v10-Stand vor der Resize-Präzisierung.
Der geplante v9-Dateisnapshot scheiterte vorab an Dateizugriffsrechten; er ist
**nicht** als vorhandene v9-Sicherung zu behandeln. Frühere v8-Sicherung bleibt
unverändert vorhanden. Die v10-Änderungen betreffen Revision und Methodenreferenz.

Keine weitere Auflösungs-/Glättungsserie als vermeintlichen Formfix starten.
Vor einem erneuten Gesamtmodell zuerst eine begrenzte, überprüfbare Kopf-/Pfoten-
Region aus durchgehenden eckigen Flächen mit bekannten Referenzprofilen und
expliziten Tiefenunsicherheiten lösen. Den generierten Körper höchstens als
ungeprüfte Tiefenhypothese nutzen, nicht zur neuen Referenz erklären. Erst ein
wirklich sichtbarer Formgewinn rechtfertigt die Übertragung auf andere Regionen.
