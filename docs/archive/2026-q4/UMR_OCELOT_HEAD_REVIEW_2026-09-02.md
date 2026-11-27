# Ozelot-Kopf, Kiefer und Ohren – 2. September 2026

## Tatsächlicher Neuaufbau

`tools/mob_tripo/ocelot_head_anatomy.py` baut einen weiteren getrennten Kandidaten aus dem Bein-/UV-Entwurf. Die bereits vorhandene ChatGPT-Bauvorlage wurde erneut betrachtet; keine neue Grafik generiert. Schädel, eingesetzte Schläfen, angewinkelte Wangen, kompakte Schnauze, kleine Nase, kürzere Schnurrhaare sowie abgestufte rundlicher wirkende Ohren ersetzen die alten Kopfstücke. Beide Ohren behalten eigene Bones und erhalten einen hellen Fleck auf ihrer Rückseite. Augen sitzen an der Vorderseite; Kiefer und Kinn bleiben unabhängig vom Kopf.

Die ersten Tests am alten Modell bestätigten: Kiefergeometrie liegt 0,8 Modellpixel unterhalb ihres Pivots; beide Ohrpivots liegen 0,25 Pixel oberhalb des Schädels. Die neue Geometrie deckt die vier Kopf-/Kiefer-/Ohranschlüsse jeweils mit mindestens 0,2 Pixel gemeinsamer Innenkugel. Nur Anschlussgeometrie, kein pauschaler Animationsqualitätsnachweis. Die Kopftranslation beim Biss ist davon nicht automatisch abgedeckt und bleibt visuell zu prüfen.

Hals, Rumpf, Beine, Schwanz, Atlasbytes und Autor-Bone-Pivots wurden nicht verändert. Die kürzere Schnauze verändert die Exportzentrierung: daraus folgende gemeinsame Koordinatenverschiebung von Runtime-Geometrie und Pivots ist beabsichtigt, nicht als Bytegleichheit zum alten Runtime-Rig ausgeben. 26 Bones, 114 Cuboids, 1’368 Dreiecke.

## Prüfung gegen schwebende Gesichtsteile

Neue lokale Hilfsfunktion `tools/mob_tripo/cuboid_cohesion.py` bestimmt die Kontaktkomponenten gedrehter Quader mit dem Separating-Axis-Theorem. Sechs Flächennormalen und neun Kreuzproduktachsen vermeiden falsche Verbindungen nur aufgrund überlappender achsenparalleler Bounding-Boxen. Toleranz 1e-8 Modellpixel; ein echter Abstand von 1e-5 bleibt getrennt. Ungültige oder volumenlose Quader werden abgewiesen.

Der gesamte Kopf, der Kiefer und jedes Ohr bestehen jeweils aus genau einer Kontaktkomponente. Dies ist mehr als die gleiche Bone-Beschriftung: Die Bestandteile berühren/überlappen sich geometrisch. Es ist keine verschmolzene Mesh-Oberfläche und kein Nachweis gegen Z-Fighting, ungeeignete Form oder fehlerhafte UVs beliebiger fremder Modelle. Der Import bleibt auf die bereits geprüften Cuboid-Transformationen beschränkt.

## Evidenz

- Kandidat: `Modelle/Exports/ocelot_v3/head_anatomy_candidate/` mit Quelle, gruppierter Blockbench-Reviewdatei, PNG und Skinmesh.
- Skinmesh-SHA256: `887DAD8E7B3702FFDDFD24BCAB8AF73DBE05A368E92348452FA3F0071FC19EB8`.
- Unsichtbarer echter Clientlauf: `Modelle/Exports/model_qa/ocelot-v3-head-20260902/`, `BUILD SUCCESSFUL in 1m 11s`.
- 42 Bilder und 42 rendergebundene Pose-Dateien, null Tick-Abstand. Maximaler Matrixfehler `2.2172775684253798e-07`.
- 94 fokussierte Tests bestanden; zwei bestehende Pillow-Abkündigungswarnungen. Enthalten: bestehende Export-/Ozelot-/Runner-Prüfungen, Kopfanschlüsse, kompakte Nasen-/Kinnmasse, Schutz anderer Körperteile, Determinismus und geometrische Kontaktkomponenten.
- Quell-/Buildressourcen durch Runner wiederhergestellt. Quell-Mesh danach `BC946ED1F4DE541C9071D0F77E7026F8E082A1E9E79B9F85793FC25D25A270B7`, Quell-PNG `4491EE68D09D5D9942F50699058C36F8CCD42780223AB7FFEF63AB14E27E8B69` wie zuvor.

Keine Eingaben, Zwischenablage- oder Fokussteuerung; separate Testweltkopie. Kein Push/Release, keine dauerhafte Übernahme und keine Blockbench-UI-Abnahme. Die generierte Reviewdatei allein ist keine Editorfreigabe.

## Sichturteil, ausdrücklich vorläufig

Betrachtete Original-Spielaufnahmen: Frontalstand, Seitenstand, seitliche Kopfbewegung, Biss 193, Kratzen 221 und rückwärtige Kopf-/Hitboxansicht. Gesicht deutlich kürzer, keine lange rosa Nasen-/Kinnsilhouette mehr; Kiefer öffnet sich im Bissbild als eigenes Teil. Kein losgelöstes Gesicht in dieser Bildauswahl sichtbar.

**Keine endgültige Modellfreigabe:** Kopfdetails sind in der Frontalaufnahme zu klein für eine gründliche Materialprüfung. Bessere Nahaufnahmen sind nötig. Hals/Rumpf wirken weiterhin segmentiert, Fellflächen teils einheitlich, Rosetten schematisch; die Qualität der Bauvorlage ist noch nicht vollständig erreicht. Gelenkvolumen und 42 Metadatensamples ersetzen weder vollständigen Bewegungssichtreview noch saubere Körperübergänge. `visual_approval` und `exact_frame_binding_verified` bleiben false. Keine FPS-Aussage.

Nächster Schritt: opt-in Nahaufnahmeprüfung ohne Fokuszugriff, danach gemeinsame Hals-/Rumpf-/Fellpolitur. Die übrigen Teile des Gesamtziels bleiben offen.
