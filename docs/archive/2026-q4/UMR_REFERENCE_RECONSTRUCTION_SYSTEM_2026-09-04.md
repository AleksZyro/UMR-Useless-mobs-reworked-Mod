# Referenz-Rekonstruktion: Methodenentscheidung und Versuchsaufbau

Aktueller Status: CPU-Punktoptimierer, begrenzter Mehransichten-Silhouettenfit und Sichtbarkeits-/Tiefenkern implementiert; vollständiges bildbasiertes Rekonstruktionssystem weiterhin offen. Der reale Ozelot-Silhouettenfit verbessert nicht alle Ansichten und kann innere Gesichtstiefe nicht bestimmen. Neueste Methodenprüfung: `docs/UMR_OCELOT_PRECISION_METHOD_2026-09-04.md`. Die folgenden Abschnitte dokumentieren den ursprünglichen Versuchsstand, nicht den aktuellen vollständigen Umfang. Keine 1:1-Zusage.

## Implementierter erster Kern

`tools/free_mesh/inverse_fit.py`: NumPy-basierte gedämpfte numerische Least-Squares-Anpassung, orthografische Projektion, lokale Rangprüfung und symmetrischer Konturabstand. Keine zusätzliche Installation. Echte Kameraparameter (Winkel, einheitlicher Massstab, Bildverschiebung), keine X/Y-Bildverzerrung. Rangdefizite, leere und nichtendliche Beobachtungen werden abgewiesen. Globale Skalierung muss durch bekannte Länge verankert werden.

Test-first: zuerst drei wegen fehlendem Kern gescheiterte Tests; danach fünf inklusive zunächst fehlschlagendem Test für nicht identifizierbare Parameter. Insgesamt 13 fokussierte Tests inklusive bisheriger Modelltests bestanden.

Reproduzierbarer Benchmark: `python -m tools.free_mesh.run_inverse_fit_benchmark OUTPUT_NEUER_ORDNER`, benötigt NumPy. Zehn Läufe, vier Kameras, zwei Formparameter, bekannte Längenverankerung, unabhängig formulierte synthetische Projektionen und drei nicht angepasste Kontrollpunkte. Bericht: `Modelle/Exports/inverse_fit_benchmark_20260904_v1/report.json`. Laufzeit 2.66 s; ohne Rauschen Kontrollfehler kleiner als 2.4e-9 Pixel; bei 0.15 px normalverteiltem Rauschen maximal 0.1845 px. Diese Zahlen gelten nur für den synthetischen Quader mit bekannten Punktzuordnungen, nicht für den Ozelot oder unbekannte Bilder.

Offen: Raster-/Silhouettenoptimierung, perspektivische Kameras, robuste Ausreisserbehandlung, echte Bildannotationen, Formgrenzen/Volumenerhalt, Mitsuba/LLVM-Test, Texturoptimierung und Anwendung auf den Ozelot. Konturabstand ist vorhanden, aber noch nicht mit einem Rasterrenderer in den Optimierer integriert. Verrauschte Läufe erreichen bisher das Iterationslimit; dies nicht als bewiesene Konvergenz ausgeben. Keine Runtime-Ressourcen geändert.

## Nachgeprüfte Grundlagen

- Mitsuba 3 Shape optimization: https://mitsuba.readthedocs.io/en/stable/src/inverse_rendering/shape_optimization.html — Optimierung echter Meshgeometrie gegen mehrere Referenzrender. CUDA- und LLVM-Differenzierungsvarianten im Beispiel. Warnt ausdrücklich vor verwickelten Meshes bei naiver Vertexoptimierung; verwendet Large Steps und Remeshing.
- NVIDIA nvdiffrec: https://github.com/NVlabs/nvdiffrec — gemeinsame Optimierung von Geometrie, Material und Licht; CUDA, PyTorch und grosse NVIDIA-GPU vorgesehen. NVIDIA Source Code License beachten, nicht pauschal als frei verwendbare MIT-Bibliothek behandeln.
- InstantMesh: https://github.com/TencentARC/InstantMesh — Einzelbildgenerator, Apache-2.0, empfiehlt CUDA/PyTorch. Möglicher Initialisierungskandidat, kein belegter pixelgenauer Rekonstruktor oder fertiges Minecraft-Rig.
- TRELLIS.2: https://github.com/microsoft/TRELLIS.2 — laut README Linux getestet und mindestens 24 GB NVIDIA-Speicher erforderlich. Nicht ungeprüft auf diesem Windows-Rechner installieren.
- Instant Meshes: https://github.com/wjakob/instant-meshes — Retopologie bestehender Geometrie, nicht mit Tencent InstantMesh verwechseln. Repariert keine falsche Silhouette aus einem Bild.

## Lokale Bestandsaufnahme

Blender vorhanden unter `C:/Users/Andrin/Desktop/Projekte/UMR/.tools/b459/blender.exe`. Gebündeltes Python findet NumPy, aber kein SciPy, PyTorch, Mitsuba oder OpenCV. `nvidia-smi` nicht im PATH. CIM-Abfrage der Grafikkarte verweigert; GPU unbekannt, nicht als fehlend interpretieren. Keine Installation oder Modellgewichte heruntergeladen.

## Warum der bisherige Versuch nicht genügt

Manuelle Profile und zwei skalare Kopfparameter rekonstruieren weder Gesamtgeometrie noch Kameras. Die HTML-Überlagerung ist nur Darstellung. Der quantitative Kopf-Fit verwendet unbestätigte Kameras; sein Fehler darf nicht als reine Geometrieabweichung gelten. Ein weiterer Skilltext allein liefert keine neue Rekonstruktionsfähigkeit.

## Vorgeschlagenes lokales System

1. Unveränderte Quellen mit Hashes sichern. Je Ansicht sichtbare Silhouette, innere Konturen und korrespondierende Punkte separat annotieren. Unsichtbares nicht als gemessen behandeln; Schatten nicht zur Körperkontur zählen.
2. Orthografische und perspektivische Kamerahypothesen gegen räumlich verteilte Punkte prüfen. Ein einheitlicher Bildmassstab je Kamera, keine freie X/Y-Bildverzerrung. Mehrere Punkte zur unabhängigen Kontrolle zurückhalten. Widerspruch der Vorlage erst nach Kameraprüfung behaupten.
3. CPU-Prototyp für robuste gemeinsame Kameraparameter und symmetrische geschlossene Körperquerschnitte. Zuerst synthetische Referenzen mit bekannter Geometrie/Kamera: Wiedergewinnung muss nachweislich funktionieren, bevor das System am Ozelot bewertet wird.
4. Silhouettenabstand in beiden Richtungen und Landmarkenfehler je Ansicht auswerten. Danach parametrische Formoptimierung abwechselnd mit Kameraparametern. Verbesserung einer Ansicht darf Verschlechterung anderer nicht verstecken; Vorher/Nachher je Region behalten.
5. Mitsuba-LLVM als Kandidat für differenzierbare Feinanpassung isoliert testen. Kantigkeit, Symmetrie, Volumen und feste Gelenkbereiche beschränken. Keine freie Optimierung aller Vertices ohne Formschutz; keine vorgeschobene Animation bei ungeprüften Nähten.
6. Texturen erst nach brauchbarer Geometrie: UV-Zuordnung, Materialfarben von Schatten trennen, separate sichtbare/erschlossene Flächen. Kein beleuchtetes Ganzbild als fertige Textur aufkleben.
7. Ganze geschlossene Komponenten für Bones; echte Gelenkproben, Export-Wiederimport und Minecraft-Prüfung separat. Erst dann Referenzmodellierungs-Skill aus tatsächlich erfolgreichen Schritten ergänzen.

## Entscheidungstore

- CPU-Synthetiktest scheitert: Optimierer/Kameras korrigieren, keine weitere Ozelot-Version als Erfolg ausgeben.
- Mitsuba-Installation/LLVM nicht verfügbar: isolierter CPU-Parametermodell-Test bleibt möglich; keine Berechtigungssperre umgehen und keine Cloud automatisch nutzen.
- Quellen bleiben inkonsistent: Abweichungen anzeigen und dominante Ansicht ausdrücklich festlegen. Kein Versprechen exakter Gleichheit in allen Ansichten.
- Modell visuell verworfen: Formfreigabe bleibt offen, unabhängig von Tests/Polygonzahl.

Dieser Plan ist ein Forschungs-/Entwicklungsweg, kein Beweis, dass das gewünschte identische Modell damit bereits erreichbar ist.
