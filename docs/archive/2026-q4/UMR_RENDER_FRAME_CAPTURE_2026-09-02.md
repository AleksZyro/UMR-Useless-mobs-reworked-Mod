# Bild und Pose im selben Renderdurchlauf

## Verifizierte Ursache

Die alte `BackgroundVisualQa.capture` schrieb während des Clientticks `lastPoseSnapshot` und rief sofort `Screenshot.grab` auf. Mehrere Ticks können zwischen Renderdurchläufen liegen. Der letzte Snapshot gehörte dadurch bei zwei Husk-Aufnahmen zum zwei beziehungsweise drei Ticks älteren Render.

Offizielle lokale Quellen wurden direkt aus dem installierten Forge-1.20.1-47.4.16-Quellarchiv gelesen (`forge-1.20.1-47.4.16_mapped_official_1.20.1-sources.jar`): `Minecraft.java`, um Zeile 1144, postet RenderTick START, ruft `GameRenderer.render` und danach RenderTick END auf; anschliessend wird der Hauptframebuffer auf den Bildschirm kopiert. `Screenshot.java`, um Zeile 38–90, liest auf dem Renderthread den Framebuffer synchron mit `takeScreenshot`, bevor der Dateischreibauftrag asynchron ausgeführt wird. Context7 war wegen abgelaufener Anmeldung nicht verwendbar.

## Änderung

- Der Clienttick meldet nur den gewünschten Aufnahmenamen an.
- RenderTick START erhöht eine Frame-ID und leert den alten Snapshot.
- Das Rendern des konkreten QA-Subjekts erfasst seine wirklichen Bone-Matrizen samt Frame-ID.
- RenderTick END schreibt Snapshot und Screenshot des gerade gerenderten Frames. Fehlt der Subjekt-Render, wird der Test abgebrochen, statt alte Daten einzusetzen. Mehrere ungerenderte Aufnahmeanforderungen werden ebenfalls abgewiesen.
- Metadaten enthalten `request_ready_tick`, `capture_ready_tick`, `render_ready_tick`, `capture_frame`, `render_frame` und `capture_stage=render_tick_end`. Pose-Schreibfehler brechen den Test ab.
- Der Runner verlangt gleiche Frame-IDs, gleiche Render-/Aufnahmeticks und die korrekte Renderphase. Der Python-Auditor prüft vorhandene Frame-Metadaten ebenfalls strikt; alte Evidenz ohne diese Felder wird nicht nachträglich als framegebunden ausgegeben.

Keine geänderten Modelldaten, Angriffskurven oder Lockerung der bisherigen Toleranzen. Die nicht gewichtete King-Materialszene kann weiterhin ohne Bone-Snapshot aufgenommen werden.

## Echter Clientnachweis

Evidenzordner: `Modelle/Exports/model_qa/same-frame-pilots-20260902/`.

| Szene | Bilder / Snapshots | Frame-Metadaten gültig | Maximaler Tick-Abstand | Maximaler Matrixfehler |
| --- | ---: | ---: | ---: | ---: |
| Ozelot | 42 / 42 | 42 | 0 | 2.2096985460504093e-07 |
| Rooted Husk | 39 / 39 | 39 | 0 | 1.7174118839037578e-07 |

Beide Gradle-Clientläufe endeten erfolgreich (je 1m 33s). Alle Anforderungen wurden im vorgesehenen Tick aufgenommen. Drei Husk-Axtgruppen bestehen den Fortschritts-Auditor. Die Server-/Render-Logs bestätigen Cleanup und Debug-Wiederherstellung. Beide Clients liefen mit dem vorab verifizierten Hidden-Window-Startschutz in neuen Weltkopien; kein Tastatur-, Zwischenablage- oder Fokuszugriff.

Gesicherte Quell-/Buildressourcen wurden durch den Runner wiederhergestellt. Quellhashes erneut gelesen: Ozelot `BC946ED1F4DE541C9071D0F77E7026F8E082A1E9E79B9F85793FC25D25A270B7`, Husk `137BC431FB1BD313A1F8DAF74A1E6510E028079EBBF333FE29BD0C453EF6D82E`.

76 fokussierte Tests bestehen, darunter zwei zuerst fehlschlagende Frame-/Phasenmutanten und der vor Änderung fehlschlagende Render-End-Vertrag. Zwei bestehende Pillow-Abkündigungswarnungen bleiben. Keine vollständige Mod-Test-/Releasefreigabe.

## Sichtprüfung und Grenzen

Betrachtet: Ozelot spätes Todesbild und seitlicher Kratzframe 221; Husk ursprünglicher Laufblick und spätes Todesbild. Figuren sind vorhanden; Ozelot bleibt plattenartig, keine ästhetische Freigabe. Der frühe Husk-Laufblick ist klein und ersetzt nicht die detaillierte Seitenreihe.

Die Frame-ID ist interne Instrumentierung, keine unabhängig aus PNG-Pixeln dekodierte Identität. Daher bleibt das konservative Auditorfeld `exact_frame_binding_verified=false`, während `frame_bound_samples` die nach den geprüften Hook-Verträgen gebundenen Aufnahmen zählt. Ebenso bleibt `visual_approval=false`: keine Überprüfung aller Zwischenframes, Waffen-/Entity-Transformationen oder Editorfreigabe aus diesen Zahlen ableiten.

Der nächste Modellschritt ist der native Ozelot-Nachbau nach der neuen Anatomievorlage: Silhouette und Fellflächen verbessern, ohne die unabhängigen Gelenke oder Vorderachse zu verlieren. Keine weitere pauschale Freigabe alter Kandidaten.
