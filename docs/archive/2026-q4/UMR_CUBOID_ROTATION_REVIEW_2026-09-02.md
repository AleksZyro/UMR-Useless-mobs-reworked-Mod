# Cuboid-Drehungen und angewinkelter Ozelot – 2. September 2026

## Nachgewiesener Exportfehler

`rigid_cuboid_runtime.py` ignorierte bisher Cube-`rotation` und `origin`. Vier Vergleichstests gegen das lokal installierte Blockbench 5.1.6 scheiterten vor der Änderung; fünf weitere Tests zeigten nicht abgewiesene ungültige Koordinaten. Die Drehung wird jetzt vor Y-Spiegelung, Zentrierung und Skalierung um den Quellursprung gebacken. Jeder Würfel bleibt vollständig bei einem Bone. UVs, Dreiecksreihenfolge und Gewichte bleiben erhalten. Editor-Gruppierung und Runtime verwenden denselben gedrehten Mittelpunkt für die optionale Klassifikation.

Die Reihenfolge `T(origin) Rz Ry Rx T(-origin)` wurde aus den lokalen Quellen `js/outliner/types/cube.js`, `js/outliner/outliner.js`, `js/io/format.ts` und `js/formats/generic.ts` im installierten `app.asar` ermittelt. `tools/visual_qa/blockbench_cuboid_oracle.mjs` führt die tatsächliche Preview-Transformmethode mit dem mitgelieferten Three.js aus. Das ist ein unabhängiger numerischer Vergleich, **kein gestarteter Blockbench-Editor und keine visuelle Editorabnahme**. Keine Uploads oder Netzwerkzugriffe.

Rotierte Quellen werden derzeit nur im geprüften Free-Format akzeptiert; Rescale, Inflate und Stretch bei gedrehten Würfeln werden ausdrücklich abgewiesen. Das behebt nicht automatisch andere, bisher nicht unterstützte Formatmerkmale wie Face-UV-Rotation. Kein allgemeiner verlustfreier Import beliebiger Blockbench-Projekte behauptet.

## Separater Anatomieentwurf

`tools/mob_tripo/ocelot_angled_anatomy.py` baut auf dem vorherigen Fellkandidaten auf. Sechs Hals-/Brust-/Rückenstücke erhalten gezielte feste Modellwinkel; die breiten weissen Halsseitenplatten entfallen. Gesicht, Ohren, Beine, Pfoten, Schwanz, Textur und Bone-Pivots bleiben unverändert. 26 Bones, 112 Cuboids, 1’344 Dreiecke. Keine FPS-Aussage.

- Kandidat: `Modelle/Exports/ocelot_v3/angled_anatomy_candidate/` mit Quelle, gruppierter Reviewdatei, Skinmesh und PNG.
- Mesh-SHA256: `F0D14E9A083527616FB6C1FF3146C7E5994119D3206E872ADFA38919751A0A92`.
- Echter unsichtbarer Clientlauf: `Modelle/Exports/model_qa/ocelot-v3-angled-20260902/`, `BUILD SUCCESSFUL in 1m 10s`.
- 42 Bilder und 42 rendergebundene Snapshots, null Tick-Abstand, maximaler Matrixfehler `2.398390580027332e-07`.
- Quell-/Buildmodell und Textur durch Runner unabhängig wiederhergestellt. Quell-Mesh danach `BC946ED1F4DE541C9071D0F77E7026F8E082A1E9E79B9F85793FC25D25A270B7`, Quell-PNG `4491EE68D09D5D9942F50699058C36F8CCD42780223AB7FFEF63AB14E27E8B69`, jeweils wie vorher.
- Kein Minecraft-Fokus, keine Tastatur-/Zwischenablageeingaben, keine bestehende Welt verändert. Kein Push/Release oder dauerhafte Kandidatenübernahme.

## Prüfung und ehrliches Sichturteil

71 fokussierte Tests bestehen, zwei bestehende Pillow-Warnungen. Enthalten: numerischer Blockbench-Vergleich für einzelne und kombinierte Drehungen, unveränderte UVs/Gewichte und Kantenlängen, gedrehte Mittelpunktklassifikation, abgewiesene ungültige/ungestützte Eingaben, unveränderter v2-Export, Ozelot-Anatomie, Hintergrund-QA und Wiederherstellung. Projekt-Wahrheitscheck besteht. Der erste manuelle Poseaudit-Aufruf verwendete falsche CLI-Argumente; der anschliessende korrekte Aufruf besteht und liefert die obigen Werte.

Tatsächlich betrachtet: vorheriger Fellkandidat Seitenstand, neuer Kandidat Seitenstand und Kratzen 221. Hals wirkt ohne die seitlichen hellen Platten weniger aufgesetzt; die Rückenlinie besitzt nun geneigte Flächen. Im betrachteten Kratzbild kein neu abgetrenntes Körperstück erkennbar. **Keine Gesamtfreigabe:** Beine/Pfoten und Kopf bleiben kantig; noch kein vollständiger Gelenkextrem-/Rundumreview. 42 vorhandene Aufnahmen bedeuten nicht, dass alle visuell geprüft sind. Interne Frame-IDs sind kein unabhängiger Pixelidentitätsnachweis; `visual_approval` und `exact_frame_binding_verified` bleiben false.

Nächster Schritt: wirkliche Anatomieüberarbeitung der Beine/Pfoten und des Kopfes mit abgedeckten Gelenkanschlüssen, dann erneute Lauf-/Angriffsprüfung. Der technische Exportfix allein erreicht die geforderte Modellqualität nicht.
