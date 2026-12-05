# Ozelot: Konturvolumen und Kopf-Tiefenstudie

Stand: 5. September 2026. **Form: needs-change. Keine Nutzerfreigabe.**

## Quellen und Trennung

Kanonischer Worktree: `C:/Users/Andrin/Desktop/Projekte/UMR/slime/.worktrees/corrupted-silverfish-v3`.

Ausgang: `Modelle/Exports/ocelot_reference_pose_20260905_v3`. Aktuell: `Modelle/Exports/ocelot_head_depth_pose_20260905_v1`.

- Unveränderte schräge Originalvorlage: `reference-original.png`, 830 × 358, SHA-256 `a41ca1beb0f77d705b14fc0e9336a8267e2eea13a48a7f30f653d9ca613f8712`.
- `rest-parts.json`: vollständige Ruhegeometrie, SHA-256 `c2321aeed962096ff183cea6ef51c394bd0eeb1d3d4f934fe5ef9e5fd0132e6f`.
- `after-parts.json`: starre Vergleichspose, SHA-256 `9b3b25d1dcf18a67c84e85bad89bed3caafcfaeecf3f77a07ae5195583ddd88a`.
- `reference-display-pose.blend` / `.glb`: tatsächliches Modell, kein Referenzbild als Geometrie. Keine Laufzeitressource ersetzt.
- `vergleich.html`: letzter Kopf-Schritt unter gleicher Kamera; `ansichten/sichtpruefung.html`: Kopf-Nahvergleich und echte Kontrollansichten. Die Sechsansichten-Kameras rahmen das Modell automatisch und sind nicht als Referenzkalibrierung ausgegeben.

## Änderungen und beobachtete Grenzen

| Region | Beobachteter Fehler | Änderung | Befund |
| --- | --- | --- | --- |
| Schulter / Oberschenkel | Breite, fast bis zum Gelenk gleichförmige Seitenplatten | Vollständige oktagonale Querschnitte senkrecht zum anatomischen X/Z-Verlauf; wenige gemessene Profilstationen, verbundene Volumen | Schrägkontur deutlich näher. Obere Enden stehen in Seiten-/Draufsicht noch kantig ab. |
| Unterbeine / Pfoten | Grobe lange Schuhe; alter unabhängiger Posenübertrag löst einen fernen Fuss vom Bein | Neue Längsvolumen und kurze ganze Pfoten; Kind-Pivots über den Elterntransport abgeleitet, ferne Zweiknochen-IK neu gelöst | Vier Gelenkketten verbunden, vier Sohlen auf Z=0. Zehenprofil, Vorderpfotenlage und natürliche Bewegung noch offen. |
| Hals / Rumpf | Halsunterseite hängt unter dem Gesicht; Rücken/Bauch zu massiv | Ansteigende geschlossene Halsunterseite; kleine Rückenabsenkung/Bauchanhebung; Hals-Pivot in Körperüberschneidung verlegt | Schrägkontur näher, kein abgetrennter Kopf. Frontal bleibt der Brust-/Schulterübergang grob. |
| Gesamter Kopf | Zu grosse projizierte Stirn-/Schädeltiefe; nur Yaw verschiebt Augen und Nase falsch | Ruhe-X der gesamten Kopf-Hierarchie auf 0.8; alle frontalen Y/Z-Abstände erhalten. Danach +12° starre Yaw-Drehung | Schrägkontur und ferne Iris näher. Stirn/Wangen bleiben grosse Facetten, Kiefer aufgesetzt, Ohren nicht exakt. Keine Kopf-Freigabe. |
| Schwanz / Fell | Schwanzkontur und fehlende Zeichnung | Unverändert | Weiter offen. Keine finale Texturarbeit über die Formmängel gelegt. |

Die erste Beinzwischenfassung `ocelot_contour_volumes_20260905_v1` ist wegen des losgelösten fernen Pfotenanschlusses verworfen, bleibt als Negativbeleg erhalten. V2 korrigiert die Gelenkkette. Hals- und Kopfversuche bauen ausschliesslich darauf auf.

## Messung, nicht Ähnlichkeitsversprechen

Alle Schrägbilder verwenden dieselbe deklarierte Kamera. Echte Blender-Projektion gegen die vorhandenen Kamera-Kontrollpunkte geprüft (<0.001 Quellpixel). Diese Prüfung bestätigt den Renderer, nicht die unbekannte Originalkamera.

Read-only Diagnose: Farbrand-Floodfill aus `diagnose_reference_contours.foreground`; Modell-Alpha nach 2×2-Mittelung mit Schwelle >127 in Originalkoordinaten. Renderursprung −64/−64; keine Änderung oder Verformung des Referenzbildes.

| Kandidat | Silhouetten-IoU-Verlust, kleiner ist besser |
| --- | ---: |
| Referenzpose v3, Ausgang | 0.220199 |
| Konturvolumen v2 | 0.135754 |
| Halsübergang v1 | 0.128551 |
| Kopf-Tiefenstudie v1 | 0.121537 |

Kopf-ROI (x628:811, y22:174): Halsstand 0.190686 → Kopfstudie 0.151686. ROI enthält überlappende Hals-/Schulterbereiche. Beide Werte sind nur Konturdiagnostik, keine vollständige Kopf- oder Materialbewertung.

Iriszentren aus der Schrägvorlage: ungefähr (724,105) und (756,102), Unsicherheit ±4 px. Der neue projizierte 3D-Mittelpunkt liegt bei (726.51,102.19) und (755.94,101.18). Diese Punkte sind Entwicklungsdaten, keine unabhängigen Holdouts; sichtbare Rasterzentroiden und verdeckte Flächen bleiben gesondert zu prüfen. Ohrblock-Mittelpunkt, oberer Eckpunkt und Mesh-Schwerpunkt sind ausdrücklich nicht gleichgesetzt.

## Frische technische Prüfung

- 36 Tests: `test_ocelot_reference_pose`, `test_ocelot_longitudinal_limbs`, `test_ocelot_reference_profiles`, `test_orthographic_landmark_fit`, `test_ocelot_contour_volumes`, `test_ocelot_neck_transition`, `test_ocelot_head_depth_study`.
- Regression für fernen Pfotenanschluss schlug zuerst fehl; danach bestanden tatsächliche Punkt-in-Mesh-Prüfungen an jedem Bein-Kindpivot. Nicht nur AABB-Überdeckung.
- Positive geschlossene neue Bein-/Halsvolumen; spiegelgleiche Ruhebeine; keine gestreckten Display-Teile. Kopf-Unterknoten wie Iris, Ohrinnenfläche und Mundlinie vollständig mittransformiert.
- Echter Hintergrund-Blender/GLB-Wiederimport der neuen Kopfstudie: 41 Teile, gleiche Eltern und Dreiecke, maximaler Weltpunktfehler 0.0.
- Acht weitere PNGs gerendert und tatsächlich visuell angesehen: vorne, hinten, links, rechts, oben, unten, schräger Kopf und frontaler Ruhe-Kopf. Vollkörperprojektionen mechanisch auf vollständige Einrahmung aller Vertices geprüft. Unteransicht ist dunkel beleuchtet und kein Materialfreigabe-Bild.

Nicht geprüft/freigegeben: natürliche Bewegungsclips, extreme Gelenkrotationen des neuen Aufbaus, Blockbench-Editor, Minecraft-Renderer/Hitbox/Bodenkontakt im Spiel, FPS, finale Textur, Übereinstimmung mit allen generierten Referenzen. Keine Veröffentlichung, kein Commit oder Push.

## Reproduzierbare Werkzeuge

- `tools/free_mesh/ocelot_contour_volumes.py`: ganze Beinmassen, korrekter Elterntransport, Boden-IK.
- `tools/free_mesh/ocelot_neck_transition.py`: Hals-/Rumpfkontur.
- `tools/free_mesh/ocelot_head_depth_study.py`: getrennte Ruhe-Tiefe und starre Kopfpose.
- `tools/free_mesh/blender_reference_pose_review.py`: fester Kamera-Vergleich, modellreiner Export, `--page-only` ohne Bildüberschreiben.
- `tools/free_mesh/blender_ocelot_shape_audit.py`: acht reine Kontrollbilder; keine Farbprojektion und keine neue Formbehauptung.

Der Referenzmodellierungs-Skill hat hier die Änderung von flachen Seitenplatten zu vollständigen Längsvolumen und die getrennte Prüfung von Form, Pose und Material ausgelöst. Er wurde in diesem Durchgang nicht als trainiert oder allgemein zuverlässig erklärt. Die offenen sichtbaren Fehler bleiben wichtiger als grüne technische Tests.
