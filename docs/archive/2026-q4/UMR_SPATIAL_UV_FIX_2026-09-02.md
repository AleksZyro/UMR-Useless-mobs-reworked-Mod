# Räumliche UV-Zuordnung korrigiert

## Nachgewiesene Ursache

`rigid_cuboid_runtime.py` verwendete auf allen sechs Cube-Seiten dieselbe
Reihenfolge der UV-Ecken. Die räumlichen Vertex-Reihenfolgen sind jedoch je
Seite verschieden. Das spiegelte bzw. drehte das Material gegenüber Blockbench.
Auch die Rotation eines Face-UV-Rechtecks wurde bisher ignoriert.

Der neue Offline-Prüfer `tools/visual_qa/blockbench_cube_uv_oracle.mjs` führt
die tatsächlichen installierten Blockbench-5.1.6-Methoden `BufferGeometry.setShape`
und `CubePreviewController.updateUV` mit dem installierten Three.js aus.
Kein UI-Aufruf, kein Upload. Vergleich in unrotierten Autor-Koordinaten;
V wird zwischen Three- und Bildursprung umgerechnet. Parent-/Animationsmatrizen
sind nicht Bestandteil dieses UV-Prüfers.

- Acht Tests mit asymmetrischem Rechteck, umgekehrtem Rechteck und allen vier
  Vierteldrehungen scheiterten vor dem Fix an den UVs, nicht an der Geometrie.
- Nach dem Fix stimmen die Werte an jeder räumlichen Ecke überein.
- Die bestehenden tatsächlichen GeckoLib-Bake-Dateien beider Piloten stimmen
  ebenfalls mit dem neuen Blockbench-Prüfer überein: 113 Ozelot- und 645
  Husk-Cuboids, insgesamt 18’192 Face-Vertices. Diese Prüfung verwendet die
  vorher erzeugten realen Bake-Dateien; kein neuer Java-Bake in diesem Schritt.
- Die offiziellen Exporte mussten nicht korrigiert werden. Der Fehler lag im
  zusätzlichen UMSKIN1-Export. Keine Textur wurde übermalt oder neu generiert.

## Separater Kandidat und echter Spieltest

`Modelle/Exports/ocelot_v3/uv_corrected_candidate/` enthält den UV-korrigierten
Ozelot auf Basis von `generated_fur_v2_candidate`. Geometrie, Indices, Pivots,
Bone-Hierarchie und Gewichte sind arraygenau unverändert. PNG und BBModel-Dateien
sind unveränderte Kopien. 2’034 von 2’712 Vertex-UVs geändert; 26 Bones,
1’356 Dreiecke. Der Generator verweigert vorhandene Zielordner und bricht vor
Ausgabe bei einer Geometrieabweichung ab.

Mesh-SHA256: `b7c5a4b67601467398eed6557eaa63f7c215c1accecc5c4805f3ca2aec5caa1f`.

Echter unsichtbarer Minecraft-Lauf:
`Modelle/Exports/model_qa/ocelot-uv-corrected-20260902/`.
Build erfolgreich in 2m 1s; 48 aktuelle Bilder mit zugehörigen Renderdaten;
Tick-Abstand null, maximaler Bone-Matrixfehler 0,000000234. Runner bestätigt
`QA_ORIGINALS_RESTORED`. Kein Fokuswechsel, keine Zwischenablage benutzt.

Visuell angesehen: Kopf-Viertelansicht, Gegenansicht und Bissframe 411.
Die Texturkorrektur ist keine Anatomieverbesserung: kastenförmiger Körper,
stufenförmiger Hals/Kopf, einfache grosse Augen und sichtbare Materialübergänge
bleiben. Keine ästhetische Gesamtfreigabe. Alle 48 Bilder wurden technisch,
nicht alle visuell geprüft. Interne Frame-IDs sind kein unabhängiger Pixelbeweis;
`visual_approval` und `exact_frame_binding_verified` bleiben false.

## Verifikation und Fortsetzung

97 fokussierte Python-Tests bestehen; zwei bestehende Pillow-Deprecation-Warnungen.
Verwendet: Python 3.11 mit prozesslokalem `PYTHONPATH=.codex-tmp/pydeps`.
Der erste Versuch mit Python 3.9 zeigte zusätzlich einen nicht unterstützten
`zip(strict=True)`-Test; unter der passenden Umgebung besteht er unverändert.
Ein alter Bytegleichheitstest wurde auf unveränderte Geometrie/Bones und die
bewusste UV-Abweichung angepasst: historische Review-Dateien werden nicht
überschrieben, um alte Screenshots weiterhin reproduzieren zu können.
Der neue Kandidat besitzt einen eigenen Bytegleichheits-/Schutztest.

Weiter offen: gemeinsamer offizieller GeckoLib-Animationsweg, Skalierungs- und
Rendererintegration, Culling-Grenzen, echte Blockbench-UI-Sichtprüfung und höhere
Modellqualität. Keine dauerhafte Modellübernahme, kein Push/Release, keine
FPS-Behauptung. Der Husk erhält keinen unkontrollierten Neu-Export; seine
offiziellen räumlichen UVs sind geprüft, sein neuer Clientlauf steht aus.
