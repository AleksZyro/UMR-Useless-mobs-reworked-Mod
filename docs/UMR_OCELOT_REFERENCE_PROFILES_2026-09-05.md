# Ozelot v15 – vollständige Beinprofile statt schmaler Unterschenkel

## Geltungsbereich

Isolierter Formkandidat, keine Freigabe und kein Runtime-Wechsel. Benutzerziel
bleibt die Referenz, nicht bloss ein technisch gültiges Katzenmodell.
`minecraft-reference-modeling` angewendet: Originale unverändert, Profile vor
Detailarbeit, reale Kontrollrender, Form/Material/Animation getrennt. Keine
Skilländerung oder Behauptung einer 1:1-Fähigkeit in diesem Durchgang.

- Ausgang: `ocelot_facial_volume_20260905_v3/after-parts.json`, SHA-256
  `1bdfd687a60b3ae4578e9a842df2ecd0cdc49c4f138ae917818efc1a7e9542de`.
- Quelle: `tools/free_mesh/ocelot_reference_profiles.py`.
- Aufgelöster neuer Stand: `Modelle/Exports/ocelot_reference_profiles_20260905_v2/after-parts.json`,
  SHA-256 `cfc4bef0f641315832d04b654cb1cd70a580b7763162fa3a289abd28c3ddef57`.
- Tatsächliche Render/Exporte: `Modelle/Exports/ocelot_integrated_head_20260905_v15/`.
- Vergleich: dort `formvergleich.html`; frühere v13/v14-Fassungen bleiben erhalten.
- Die 1536×1024-Sechsansichten-Vorlage und 182×174-Gesichtsreferenz behalten ihre
  bereits dokumentierten Hashes `f9671b5e…` und `cf97d6bd…`.

## Unterschiede und Korrekturen

| Region | Bildbeobachtung | Änderung | Tatsächlicher Befund |
| --- | --- | --- | --- |
| Vorderer Unterschenkel | Rechte Vorlage bei Originalzeile 760: u=881…929; v13 u=890…915. Ableseunsicherheit etwa 2 px. | Geschlossenes vollständiges Profil, keine Schwellenzerteilung; Seitenmasse folgen der Vorlage. | Breite in der Seitenansicht korrigiert. Räumliche Querschnitte wirken noch zu plattenartig. |
| Hinterbein | Vorlage an Zeile 738: u=638…715; v13 u=655…676. Knick und grosser Teil des Volumens fehlten. | Alle vier vollständigen Ober-/Unterschenkel und Pfoten neu konstruiert; untere Pivots in den Anschlussbereich versetzt. | Seitlich deutlich näher; endgültige Anatomie und Bewegungsanschlüsse nicht freigegeben. |
| Schnauzenreichweite | Linke Vorlage endet etwa u=405, rechte u=1063; beides entspricht X=2.43. v13/v14 etwa X=2.505. | Nur X>2.18 an allen Kopfbesitzern monoton verkürzt, Y/Z unverändert. | Linke/rechte Überlänge reduziert; keine verbesserte Frontform oder Kamerakalibrierung daraus ableiten. |
| Schädel/Wangen | Im tatsächlichen schrägen Formrender weiterhin kastenförmiger Schädel und schwacher Übergang zum Maul. | Keine unbelegten zusätzlichen Wangenplatten aus Fellfarbgrenzen gebaut. | Offen; exakte räumliche Rekonstruktion nicht erreicht. |
| Körper/Torso/Schwanz | Oben/unten bestehen Breiten- und Poseabweichungen. | Gegenüber v13 unverändert. | Offen; orthografische Registrierung der generierten Bilder unbestätigt. |

Die geometrischen Tiefen, verdeckten Gelenke und Querschnitte sind weiterhin
konstruiert. Die ursprüngliche Schrägvorlage zeigt kompaktere Pfoten und stärker
artikulierte Beine als der neue Formrender. Kamera, Pose und Fell beeinflussen
diesen Vergleich; er ist keine kalibrierte Massmessung. Ein unabhängiger lesender
Luna-Review bestätigt diese verbleibenden visuellen Mängel.

## Konturdiagnostik

Dasselbe Modell wird ohne ansichtsspezifische Formänderung in sechs vorhandenen
Kameras gerendert. IoU-Verlust ist eine Rasterkonturdiagnose, keine
Ähnlichkeitsquote oder Freigabe. Kameras, Posen und Segmentierung unbestätigt.

| Ansicht | v13 | v15 |
| --- | ---: | ---: |
| Vorne | 0.06488 | 0.06673 |
| Links | 0.18051 | 0.09605 |
| Oben | 0.19191 | 0.18277 |
| Hinten | 0.11963 | 0.12250 |
| Rechts | 0.17957 | 0.09372 |
| Unten | 0.23263 | 0.21832 |
| Mittel | 0.16152 | 0.13002 |

Seiten klar verbessert, Front/Hinten leicht verschlechtert. Die v14-Fassung vor
der Schnauzenverkürzung hatte Mittelwert 0.12933; deren Seiten waren schlechter,
Oben/Unten besser. Dies zeigt, weshalb nicht nur ein Mittelwert optimiert wird.

## Prüfungen und Grenzen

- Blender 4.5.9 LTS, Hintergrund/EEVEE, vier Threads. Tatsächliche sechs Ansichten,
  unverdeckte Form-Dreiviertelansicht sowie Front-/Schräg-Kopf geprüft.
- 41 vollständige Besitzer. Neuer Testsatz prüft geschlossene gerichtete Kanten,
  gleiche Hierarchie, geschützten Körper/Schwanz, unveränderte frontale Augenlage,
  gemessenen Schienbeinrand und Schnauzenspitze. Der Anschluss-Boundingboxtest ist
  ausdrücklich kein Nachweis einer vollständigen Meshüberdeckung in Bewegung.
- Tatsächlich ausgeführt: sechs `test_ocelot_reference_profiles`-Tests und drei
  Konturmetriktests, alle neun bestanden. Projekt-Wahrheitsprüfung bestanden.
  19 lokale Vergleichsziele vorhanden, 24 PNGs vollständig decodiert;
  Originalreferenz-Kopie per SHA-256 identisch. Keine Browser-UI-Prüfung behauptet.
- Statischer GLB-Wiederimport: 41 Teile, Eltern/Dreiecke identisch, maximaler
  Weltpunktfehler 0.0. Keine Bodenfläche im GLB.
  GLB 191’372 Bytes, Blender-Datei 945’736 Bytes.
- Separater technischer Bewegungsversuch:
  `Modelle/Exports/ocelot_integrated_rig_probe_20260905_v4/rig-technical-report.json`.
  23 bewegte Nodes, ein Diagnoseclip, Roundtripfehler 9.70e-7 und maximale interne
  Distanzänderung 4.61e-7; Quelldatei unverändert, keine eingebetteten Bilder.
- Dies testet starren Gelenktransport, keine natürliche Gangart, Kampfanimation,
  Hitbox, Minecraft-Laufzeit oder FPS. Blockbench-MCP nicht verfügbar.
- Keine finale Textur; Referenzprojektionen bleiben getrennte, fehlerhafte
  Farbdiagnostik. Keine Veröffentlichung, kein Commit und keine Mod-Ersetzung.

## Nächster belegbarer Schritt

Nicht weitere allgemeine Bevel-Extrusionen als fertige Anatomie ausgeben.
Räumliche Bein-/Pfotenquerschnitte und den vollständigen Schädel gegen bestätigte
Korrespondenzen prüfen. Die Referenzen müssen hinsichtlich Kamera/Pose getrennt
bleiben; ein passend gefärbtes Seitenrender darf die unpassende Schrägform nicht
verdecken. Form bleibt `needs-change`.
