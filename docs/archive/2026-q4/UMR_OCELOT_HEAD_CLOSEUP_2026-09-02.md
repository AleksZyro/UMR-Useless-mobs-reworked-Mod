# Echte Kopf-Nahaufnahmen und Schädelkorrektur

## Neue opt-in Prüfmöglichkeit

`run-pilot-review.ps1 -HeadDetail -Mobs ocelot` ergänzt die normale Prüfung um sechs Nahaufnahmen. Neuer Gradle-Schalter `umrQaHeadDetail`; neue Kamerasequenz in `BackgroundVisualQa`, nur explizit aktiviert. Unzulässige Kombinationen mit Husk oder Kampf-QA werden vor Weltkopien abgewiesen. Der Render-FOV beträgt temporär 22 statt 50 Grad; die gespeicherte FOV-Option wird nicht verändert. Verletzung/Tod und Cleanup folgen nach Rückkehr zur Ganzkörperkamera, um 90 Prüfticks verschoben.

Der Runner verlangt alle sechs zusätzlichen Namen und den Kameramarker in deren aktueller Pose-Datei. Seine Fehler-Wiederherstellung wird jetzt mit/ohne Textur und mit/ohne Nahmodus ausgeführt. Die alte Stringprüfung auf ausschliesslich `setFOV(50)` wurde auf die explizite 22/50-Unterscheidung aktualisiert; die Prüfungen gegen Schreiben der Nutzer-FOV bleiben bestehen.

## Neue sichtbare Erkenntnis und Modellkorrektur

Erster Nahreview: `Modelle/Exports/model_qa/ocelot-head-detail-20260902/`, unveränderter vorheriger Kopfkandidat. Alle sechs Detailbilder betrachtet. Die Schädeldecke wirkte deutlich wie mehrere übereinanderliegende Platten. Kein ästhetischer Freigabenachweis trotz geometrisch zusammenhängender Komponenten.

`ocelot_head_anatomy.py` wurde anschliessend gezielt korrigiert: Hauptschädel bis zu den Ohransätzen erweitert, Stirn höher gezogen, separate Deckplatte entfernt. Der neue Regressionstest verlangte zunächst vergeblich einen direkt die Ohrpivots deckenden Schädel ohne Zusatzplatte. Jetzt besteht er. Keine Änderung an Animation, Bone-Pivots, Atlas, restlicher Anatomie oder aktivem Mod-Mesh.

Neuer separater Kandidat: `Modelle/Exports/ocelot_v3/head_cranium_candidate/`. 113 Cuboids, 1’356 Dreiecke, 26 Bones. Skinmesh-SHA256 `B2BEE073F1D03176C0DF038705D7342D666FDEA091FCC391A700184AE04755F1`. Der vorige Kopfkandidat bleibt archiviert und unverändert.

## Verifikation

- Beide unsichtbaren Echtläufe erfolgreich, je 48 PNGs und 48 Begleitmatrizen. Zweiter Lauf `ocelot-head-cranium-detail-20260902` endet mit `BUILD SUCCESSFUL in 1m 46s`.
- Erster Poseaudit: maximaler Matrixfehler `2.3337224573259305e-07`; zweiter `2.18563065389199e-07`. Beide null Render-/Capture-Tick-Abstand, 48 gemeinsame Frame-IDs.
- Erste Kameramarkerprüfung: sechs Detailbilder true, 42 normale Bilder false; auch Verletzung und beide Todesbilder wieder false. Dies sind interne Metadaten, kein unabhängiger PNG-Identitätsbeweis.
- 100 fokussierte Modell-/Runner-/QA-Tests bestanden, zwei vorhandene Pillow-Warnungen. Separate Matrix-/Snapshot-/Husk-Proben-Suite mit überlappender Abdeckung: 91 Tests bestanden. Nicht zu einer Zahl unterschiedlicher Tests addieren.
- Beide Runner bestätigen unabhängige Originalwiederherstellung. Quell-Mesh danach erneut `BC946ED1F4DE541C9071D0F77E7026F8E082A1E9E79B9F85793FC25D25A270B7`, Quell-PNG `4491EE68D09D5D9942F50699058C36F8CCD42780223AB7FFEF63AB14E27E8B69`.

## Sichturteil

Beim korrigierten Kandidaten wurden Front, Viertelansicht und Biss 408 betrachtet. Die zusätzliche Schädelplatte ist sichtbar weg; Ohranschlüsse, Nase, Augen und Kiefer sind ausreichend gross erkennbar. Keine losgelösten Gesichtsteile in diesen Bildern, Kiefer beim Biss geöffnet. Andere Bilder des korrigierten Satzes nicht pauschal als visuell geprüft ausgeben.

**Weiterhin keine Gesamtfreigabe:** Stirn-/Schädelkontur bleibt kantig, Wangen und Rumpf wirken segmentiert, Fellflächen und Augen sind noch recht flach. Die Nahbilder zeigen ausserdem fremde Weltentitys im Hintergrund; die Szenenumgebung ist nicht vollständig isoliert. Es wurden keine Bilder retuschiert und keine neue KI-Grafik generiert. Kein Blockbench-UI-Nachweis, kein FPS-Benchmark, kein Release/Push oder dauerhafte Kandidatenübernahme.

Nächste Qualitätsarbeit: gemeinsame Material-/Fellpolitur und Hals-/Rumpfübergänge anhand dieser aussagekräftigeren Aufnahmen. Das vollständige UMR-/Tool-/Konten-App-Ziel bleibt offen.
