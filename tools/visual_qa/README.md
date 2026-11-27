# Unsichtbare Pilotprüfung

Nur im kanonischen UMR-Worktree und ohne parallelen Client/Build dieses Worktrees ausführen. Der geprüfte Startschutz unter `hidden_window_agent/` muss gebaut sein. Der Runner benutzt den lokalen Java-/Gradle-Stand, neue Weltkopien und temporäre Kandidatenressourcen; Mesh und optionales PNG werden unabhängig gesichert und nach dem Lauf hashgeprüft wiederhergestellt. Keine Tastatur-, Zwischenablage- oder Fokussteuerung.

## Ozelot mit zusätzlichen Kopf-Nahaufnahmen

```powershell
& tools/visual_qa/run-pilot-review.ps1 `
  -ReviewName 'unique-ocelot-head-review' -Mobs ocelot -HeadDetail `
  -OcelotCandidate 'Modelle/Exports/ocelot_v3/head_cranium_candidate/ocelot.skinmesh' `
  -OcelotTexture 'Modelle/Exports/ocelot_v3/head_cranium_candidate/ocelot.png'
```

`ReviewName` muss neu sein. `-HeadDetail` ist nur für den Ozelot ohne `-Combat` erlaubt; unzulässige Kombinationen werden vor Weltkopien abgewiesen. Standard bleibt die bisherige Prüfung ohne Detailmodus.

Der Nahmodus ergänzt die üblichen 42 Aufnahmen um sechs Bilder: vorne, Viertelansicht, Gegenseite sowie drei Bissphasen. Nur während dieser Sequenz erhält der Render-FOV 22 statt 50 Grad. Anschliessend kehrt die Kamera zur Ganzkörperansicht zurück; Verletzungs-/Todesbilder und Cleanup werden um 90 Prüfticks verschoben. Die gespeicherte FOV-Option wird nicht geschrieben.

Direkter Gradle-Schalter: `-PumrQaHeadDetail=true` reicht `umr.qa.headDetail` durch. Den Runner bevorzugen, weil er Kandidaten, erwartete Aufnahmen und Wiederherstellung kontrolliert. Er verlangt für jedes Detailbild den aktiven Kameramarker und für alle Bilder gemeinsame Render-/Capture-Frame-Metadaten.

Die Kopf-Zielposition ist ein ausdrücklich Ozelot-spezifischer Bildausschnitt, keine allgemeine Ermittlung aus beliebigen Bones. Metadaten beweisen keine Bildästhetik. Originalaufnahmen ansehen und die Poseprüfung zusätzlich ausführen:

```powershell
python -m tools.visual_qa.pose_snapshot --directory Modelle/Exports/model_qa/unique-ocelot-head-review --scene ocelot --candidate Modelle/Exports/ocelot_v3/head_cranium_candidate/ocelot.skinmesh --expected-count 48
```

Keine Produktionsfreigabe, automatisches Pushen oder Überschreiben alter Kandidaten. Der Modus ist kein Blockbench-UI-Test und kein FPS-Benchmark.

## Sichtbare Render-Performance für native Kandidaten

Für eine echte lokale Render-Messung (nicht für eine versteckte Fenster-
Simulation) den isolierten Performance-Runner verwenden:

```powershell
& tools/visual_qa/run-performance-review.ps1 `
  -ReviewName native-v92-perf-unique `
  -OcelotCandidate 'Modelle/Exports/umr-studio/ocelot/native-v92-high-cuff-flare-20260924/rig/ocelot.skinmesh' `
  -OcelotTexture 'Modelle/Exports/umr-studio/ocelot/native-v92-high-cuff-flare-20260924/surface/ocelot.png' `
  -Counts '1,16,64'
```

Der Runner startet einen sichtbaren Forge-Client, misst 90 Warmup- und 240
Render-Frames pro Count, schreibt Mittelwert/P50/P95/Min/Max in die Review-
Logs und prüft Cleanup, State-Restore sowie die Wiederherstellung der
Baseline-Hashes. `Counts` darf nur Werte von 1 bis 256 enthalten. Der Lauf
ist Performance-Evidenz für genau diese lokale Hardware-/Fensterkonfiguration
und ersetzt keine Form-, Rig- oder Hardware-Matrix-Freigabe. Der
Hidden-Window-Agent ist für diesen Modus absichtlich verboten.

## Offizieller GeckoLib-Laufzyklus des Ozelots

```powershell
& tools/visual_qa/run-gecko-idle-review.ps1 -ReviewName unique-gecko-walk-review -Walk
```

Der historische Skriptname bleibt erhalten. Ohne `-Walk` wird weiterhin der
Idle-Kandidat geladen, mit `-Walk` der separate `geckolib_walk_candidate`.
Beide Modi sichern vier Eingabedateien vor dem Clientstart und vergleichen
nachher die drei gebauten Ressourcen. Die normalen Mob-Ressourcen werden
nicht ausgetauscht. Der Walk-Modus testet nur den Loop mit kontrollierter
Vorwärtsbewegung, nicht die eigenständige KI oder Start-/Stop-Übergänge.

```powershell
python -m tools.visual_qa.audit_gecko_idle Modelle/Exports/model_qa/unique-gecko-walk-review Modelle/Exports/model_qa/unique-gecko-walk-review/inputs/ocelot.bbmodel --clip animation.ocelot.walk --kind gecko_walk
```

Der Auditor prüft tatsächliche lokale Bone-Winkel und Positionen innerhalb der
Autorenwerte, keine Weltmatrizen, Controllerphase oder ästhetische Qualität.

Aufrechtere Laufhaltung separat prüfen:

```powershell
& tools/visual_qa/run-gecko-idle-review.ps1 -ReviewName unique-upright-walk-review -Walk -WalkStyle upright
```

`-WalkStyle upright` ist nur zusammen mit `-Walk` zulässig. Standard bleibt
`baseline`; beide Varianten behalten dieselbe Geometrie, Textur und Schrittlänge.

Neue Rumpf-/Halsgeometrie getrennt in Ruhe und beim Laufen prüfen:

```powershell
& tools/visual_qa/run-gecko-idle-review.ps1 -ReviewName unique-body-idle-review -BodyStudy
& tools/visual_qa/run-gecko-idle-review.ps1 -ReviewName unique-body-walk-review -BodyStudy -Walk -WalkStyle upright
```

Beide laden `geckolib_body_candidate/ocelot` mit unveränderter Textur und
vier vorhandenen Clips. Ohne `-Walk` läuft ausschliesslich Idle. Der
Kandidat ist nicht visuell freigegeben und ersetzt keine Produktionsmodelle.

## Neue Angriffe als ausdrückliche Loop-Vorschau

```powershell
& tools/visual_qa/run-gecko-idle-review.ps1 -ReviewName unique-scratch-review -AttackStudy rear_scratch
& tools/visual_qa/run-gecko-idle-review.ps1 -ReviewName unique-bite-review -AttackStudy pounce_bite
```

Nicht mit `-Walk`, `-WalkStyle upright` oder `-BodyStudy` kombinieren.
Es wird der separate `geckolib_attack_candidate` geladen. Die einmaligen
Autorenclips laufen nur für diese Sichtprüfung wiederholt; keine Schadens-
oder KI-Synchronisation behaupten. Auditor: `--kind gecko_attack` und
`--clip animation.ocelot.rear_scratch` beziehungsweise `animation.ocelot.pounce_bite`.

## Zustandsabhängige Angriffe mit echten Schadenereignissen

```powershell
& tools/visual_qa/run-gecko-idle-review.ps1 -ReviewName unique-entity-attack-review -AttackStudy entity_state
```

Lädt denselben Angriffskandidaten, aber spielt Biss/Kratzen nach dem echten
Entity-Zustand einmalig ab. Drei kontrollierte Serverangriffe, zwölf Bilder
mit Präfix `gecko_entity`; vier erwartete Schadenereignisse. Kein autonomer
KI-Test. Die Prüfung in `tools/tests/test_gecko_entity_attack.py` vergleicht
die gesicherten aktuellen Belege mit Controllerphase, Autorenwerten und
Serverereignissen. Der Einzelclip-Auditor für Loop-Vorschauen passt nicht auf
diesen Ablauf mit mehreren Clips. Grenzen und letzter Befund stehen in
`docs/archive/2026-q4/UMR_OCELOT_ENTITY_ATTACK_SYNC_2026-09-03.md`.

Dieser native Entity-Prüfmodus testet jetzt zusätzlich die grössere Kratzbox
und den Biss als Ersatz bei zu niedriger Decke. Die normale Mod bleibt bei
ihren bisherigen Abmessungen. Serverprüfung beider Varianten:

```powershell
.\gradlew.bat runGameTestServer -PumrNativeDimensionsTest=true
.\gradlew.bat runGameTestServer
```

Nur nacheinander und ohne parallelen Client/Build starten. Details und offene
Biss-/Culling-Grenzen: `docs/archive/2026-q4/UMR_OCELOT_NATIVE_DIMENSIONS_2026-09-03.md`.

## Husk mit echter Axt am Hand-Bone

```powershell
& tools/visual_qa/run-gecko-idle-review.ps1 -ReviewName unique-husk-idle-review -Mob rooted_husk
python -m tools.visual_qa.audit_gecko_idle Modelle/Exports/model_qa/unique-husk-idle-review Modelle/Exports/model_qa/unique-husk-idle-review/inputs/rooted_husk.bbmodel --clip animation.rooted_husk.idle
```

Nur Idle; Lauf-/Körper-/Angriffsoptionen sind für diesen Mob noch nicht
angeschlossen und werden abgewiesen. Normaler Renderer und Produktionsassets
bleiben erhalten. Siehe `docs/archive/2026-q4/UMR_HUSK_GECKO_CLIENT_2026-09-03.md` für
visuelle Befunde und ausdrücklich nicht geprüfte Punkte.

Der separate Kopf-Neuaufbau wird nur mit zusätzlichem `-HeadStudy` geladen:

```powershell
& tools/visual_qa/run-gecko-idle-review.ps1 -ReviewName unique-husk-head-review -Mob rooted_husk -HeadStudy
```

Quelle: `geckolib_head_candidate/rooted_husk`, 554 Cuboids/19 Bones.
Gleicher Idle-Clip und gleiche PNG, nur Kopfgeometrie neu. Kein Freigabeschalter
für das normale Spiel. Die unveränderte Baseline bleibt ohne `-HeadStudy`
reproduzierbar. Ozelot akzeptiert diesen Schalter nicht.

Husk mit neuem Kopf **und** Rumpf:

```powershell
& tools/visual_qa/run-gecko-idle-review.ps1 -ReviewName unique-husk-body-review -Mob rooted_husk -HeadStudy -BodyStudy
```

Lädt `geckolib_husk_body_candidate/rooted_husk`; beim Husk benötigt
`-BodyStudy` ausdrücklich `-HeadStudy`. Kein Lauf-/Angriffsmodus möglich.
Die letzte Husk-Frontaufnahme ist jetzt ohne Hitbox-Overlay, elf übrige
Aufnahmen behalten es. `hitboxes_visible` hält den tatsächlichen Zustand
pro Frame fest; der ursprüngliche Zustand wird am Ende wiederhergestellt.

Komplett neu gegliederter Husk einschliesslich Armen/Beinen:

```powershell
& tools/visual_qa/run-gecko-idle-review.ps1 -ReviewName unique-husk-limbs-review -Mob rooted_husk -HeadStudy -BodyStudy -LimbStudy
```

Lädt `geckolib_husk_limb_candidate/rooted_husk` mit 126 Cuboids/19 Bones.
`-LimbStudy` benötigt beide vorherigen Studien-Schalter. Keine Änderung der
normalen Laufzeitmodelle; derzeit nur Idle-Sichtprüfung, keine Kampffreigabe.

## Husk-Axtclip als ausdrückliche Vorschau

```powershell
& tools/visual_qa/run-gecko-idle-review.ps1 -ReviewName unique-husk-axe-review -Mob rooted_husk -HeadStudy -BodyStudy -LimbStudy -AttackStudy axe_strike
```

Die Autorenanimation ist einmalig; ausschliesslich der Prüfcontroller
wiederholt sie zur Sichtprüfung. Kameraabstand 5,2 statt 3,8 Blöcke hält die
angehobene Axt im Bild. Zwölf Frames mit Präfix `gecko_attack`, acht bewegte
Tracks. Einzelclip-Audit: `--kind gecko_attack --clip animation.rooted_husk.axe_strike`.
Keine echte Schadenssynchronisation oder autonome Kampfprüfung behaupten.
Nicht mit der noch unvollständigen Materialstudie kombinieren.

## Husk-Axtclip mit tatsächlichem Angriffszustand

```powershell
& tools/visual_qa/run-gecko-idle-review.ps1 -ReviewName unique-husk-entity-review -Mob rooted_husk -HeadStudy -BodyStudy -LimbStudy -AttackStudy axe_entity
```

Zwölf Frames mit Präfix `gecko_entity`: drei kontrollierte echte Angriffe
auf einen stehenden, schadensfähigen Vanilla-Husk. Einmaliger Clip folgt
dem synchronisierten Mob-Fortschritt. `controller_tick` und
`entity_attack_progress` belegen die tatsächliche Phase; Dateinummern
sind wegen variabler Tick-/Paketreihenfolge kein Phasennachweis.
Kein autonomer KI-Test und keine Produktionsfreigabe.

Der Husk-Abbruch-/Rückkehrtest verwendet dieselben Voraussetzungen mit
`-AttackStudy axe_recovery`. Ein normaler Schlag, danach ein durch echten
Zielverlust abgebrochener Schlag. Zwölf Bilder und begrenzte per-Frame-
Protokolle im Clientlog; Auswertung mit
`python -m tools.visual_qa.audit_husk_recovery <Reviewverzeichnis>`.
Die Rückblendung zur Ruhe dauert fünf Ticks, ohne den Schlag zu verzögern.

## Husk-Laufprüfung

```powershell
& tools/visual_qa/run-gecko-idle-review.ps1 -ReviewName unique-husk-walk -Mob rooted_husk -HeadStudy -BodyStudy -LimbStudy -Walk
python -m tools.visual_qa.audit_husk_walk Modelle/Exports/model_qa/unique-husk-walk
```

Separater vollständiger Laufkandidat, ohne MaterialStudy/AttackStudy.
Die Phase folgt der interpolierten Vorwärtsstrecke. Zwölf Bilder und ein
begrenztes Renderprotokoll ermöglichen die Rekonstruktion der Standfüsse
im Weltbezug. Husk führt jetzt zwei Start-/Stop-Phasen mit 50/65 Schritten
aus; zusätzliche Auswertung über `python -m tools.visual_qa.audit_husk_locomotion <Reviewverzeichnis>`.
Keine autonome KI-/Gelände- oder Kampfübergangsfreigabe.
