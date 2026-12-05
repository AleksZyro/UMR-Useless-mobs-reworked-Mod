# Ozelot: verbundener Kopf – Ergebnis nicht referenzgleich

## Ergebnis und Grenzen

Der Nutzer verlangt weiterhin eine 1:1-Nachbildung ohne weitere Zwischenpräsentationen. Dieser Durchgang erreicht das **nicht**. Drei isolierte Bauversuche wurden tatsächlich als 3D-Geometrie gebaut, gerendert und geprüft. Keiner ist als Form, Textur, Animation oder Minecraft-Ressource freigegeben. Die bestehende Mod und ältere Arbeitsstände wurden nicht durch diese Dateien ersetzt. Kein fertiges Modell oder perfekter Rekonstruktions-Skill wurde behauptet.

Neuester interner Bauversuch: `Modelle/Exports/ocelot_connected_head_20260905_v3/`. Die vorhandene Referenzdatei blieb unverändert. Die Gegenüberstellungen wurden nur im getrennten Hintergrund-Prüfbrowser betrachtet, nicht als neue sichtbare Benutzer-Vorschau geöffnet. Der fehlgeschlagene Qualitätsanspruch darf nicht durch die folgenden technischen Prüfergebnisse überdeckt werden.

## Tatsächlich andere Konstruktion

- `orthogonal_solid.py`: exakte Anordnung der Koordinatenebenen der selbst definierten 3D-Boxen; gemeinsame Randvertices, keine Innenflächen innerhalb derselben Vereinigung. **Exakt bezeichnet die Boxenoperation, nicht die Rekonstruktion des Referenzbildes.**
- `planar_clip.py`: Begrenzung eines geschlossenen Körpers durch eine Ebene, nur mit einer einzelnen konvexen Schnittkappe. Nicht als allgemeine Boolesche Operation geeignet. Der restliche Körper darf Augenvertiefungen haben; diese werden nicht geglättet.
- `ocelot_connected_head.py`: alte Kopfmeshes vollständig durch einen verbundenen Schädel mit integrierter Oberlippe ersetzt. Sieben vollständige Teile: Schädel, Unterkiefer, Nase, zwei Augen, zwei Ohren. Bewegliche Teile überschneiden sich bewusst im Gelenkbereich. Das ist **kein** global verschmolzener Einteilkopf.
- Augenfarben und helle Fellzonen sind Materialbereiche auf den jeweiligen vollständigen Körpern, keine ausgeschnittenen Farbflecken-Meshes. Diese flachen Prüffarben sind keine fertige Felltextur.
- Die übrigen zwanzig Teile, die Kamera und die starre Vergleichspose wurden unverändert übernommen. Der Kopf wird mit derselben gemeinsamen Ruhe-zu-Vergleichs-Transformation bewegt; keine einzeln verschobenen Augen oder Ohren.

## Differenzprotokoll

| Versuch / Bereich | Tatsächlicher Befund | Änderung / verbleibender Mangel |
| --- | --- | --- |
| v1: Wangen, Augen | Erster neu gebauter Kopf hatte sichtbare Seitenstufen und zu tiefe Augenhöhlen; die ferne Iris wurde verdeckt. | Intern verworfen; diese Ergebnisse sind keine erfolgreiche Annäherung. |
| v2: Wangen, Augen | Zusätzliche Seitenplatten entfernt; flachere Aussparungen lassen die Augen sichtbar. | Breite ebene Stirn, flache Gesichtsaufteilung und hängender Kiefer bleiben sichtbar falsch. |
| v3: Schädeloberseite | Hoher waagrechter Stirnblock durch eine nach vorne abfallende, exakt planare Oberfläche ersetzt; hintere Schädeltiefe verkürzt. | Die Schrägansicht zeigt jetzt eine obere Schädelfläche, beweist aber keine identische Anatomie. Frontalproportionen weiterhin nicht als passend bewertet. |
| v3: Ohren | Vollständige Ohrmuscheln mit zurückliegender Innenfläche; Gelenkansätze nach dem Schädelumbau im Kopf eingebettet. | Form und Ansatz wirken weiterhin einfacher als die Vorlage; keine Formfreigabe. |
| v3: Gesicht, Nase, Kiefer | Verbundene Oberlippe statt alter einzelner Wangenblöcke; eigener geschlossener Unterkiefer. | Gesicht bleibt zu vereinfacht, Kiefer wirkt angehängt, Farbbereiche und Nasen-/Munddetails entsprechen nicht der fertigen Referenz. |
| Alle: Körper, Pfoten, Schwanz | Diese Geometrie wurde in diesem kontrollierten Kopfversuch nicht geändert. Sechs tatsächliche Ansichten wurden zusätzlich geprüft. | Plattenartige Schulter-/Hüftübergänge, grobe Pfoten und Schwanzform bleiben offen. Die fehlende Fellzeichnung ist ein zusätzlicher Mangel, nicht die alleinige Ursache. |

Die Originalkamera und die unterschiedlichen generierten Referenzposen sind nicht kalibriert. Daraus folgt weder, dass die Vorlage falsch ist, noch dass die selbst gewählten Kopfmasse stimmen. Die sichtbaren Abweichungen bleiben ausdrücklich ungelöst. Weitere Wiederholungen derselben Parameteränderungen sind kein belegter Weg zu einer garantierten 1:1-Rekonstruktion.

## Frische Verifikation

Aus dem kanonischen Worktree ausgeführt:

```text
python -B tools/verify_umr_project_truth.py
UMR_PROJECT_TRUTH_PASS branch=feature/corrupted-silverfish-v3 bones=8 cubes=0 regions=7 triangles=101723 texture=4096x4096

python -B -m unittest tools.free_mesh.test_orthogonal_solid tools.free_mesh.test_planar_clip tools.free_mesh.test_ocelot_connected_head tools.free_mesh.test_ocelot_reference_pose tools.free_mesh.test_ocelot_contour_volumes tools.free_mesh.test_ocelot_neck_transition tools.free_mesh.test_ocelot_head_depth_study tools.free_mesh.test_orthographic_landmark_fit
46 tests, OK
```

Die neuen Tests prüfen unter anderem geschlossene, zusammenhängende, planare Teilgeometrie, positives Volumen, echte Augenvertiefung, eingebettete Gelenkansätze, Symmetrie, unveränderte Nicht-Kopf-Teile und eine gemeinsame starre Kopftransformation. Zusätzliche Regressionen decken falsche Material-Fallbacks, Eingabeänderung beim Normalisieren einer Ebene, konkave Schnittkappen und ungültige Face-Indizes ab. Mehrere Regressionen wurden zunächst rot ausgeführt, danach korrigiert.

`blender_connected_head_review.py`: tatsächliche Blender-Renderings von vorher/nachher, Kopf und Körper sowie Front-/Seitenansicht der Ruhegeometrie; identische Vergleichskamera und Beleuchtung, keine projizierten Quellfarben.

`blender_connected_head_verify.py`: echter Blender→GLB→Blender-Wiederimport. **27 Teile**, gleiche Namen, Eltern und Dreieckszahlen, **3836 Dreiecke**, maximaler Weltpunktfehler **0.0**. Sechs zusätzliche tatsächliche Kontrollansichten im Unterordner `checks`; automatische vollständige Einrahmung, **nicht** Anpassung an die Sechsansichten-Referenz. Front, hinten, links, rechts, oben und unten visuell betrachtet. Keine Animation, Blockbench-Editorprüfung, Hitbox-, Minecraft- oder Leistungsprüfung.

## Datenbindung

- Referenz `reference-original.png`: `a41ca1beb0f77d705b14fc0e9336a8267e2eea13a48a7f30f653d9ca613f8712`
- v3 Ruhegeometrie `rest-parts.json`: `2924692fc578bbd7c25a922d83bdb03060cee6d5de92af12f2f3d997e91fc2e8`
- v3 Vergleichsgeometrie `after-parts.json`: `0eb0d1c0bcf2c6fd257bf2645d71bb9bb2e5d3a586c07ae68b39cd8e968e3491`
- v3 `.blend`: `2da3e1e001ecb2ec5760a1c9accca8249e32ec3d4067722bc8c30429748d71df`
- v3 `.glb`: `b76e62cebbc7acc38cd2219dfc99927dde3e754b4010ff16feeaacf4bc0188ed`

Prüfdateien: `render-report.json`, `checks/static-export.json`, `checks/six-views.json`. Die lokale Seite `interne-pruefung.html` ist ausdrücklich eine nicht freigegebene Diagnose, keine fertige Ausgabe an den Nutzer.

**Disposition:** `needs-change`. Ziel nicht erreicht; keine automatische Beförderung zu endgültiger Textur, Animation oder Modressource. Vorige Ablehnungen bleiben gültig.
