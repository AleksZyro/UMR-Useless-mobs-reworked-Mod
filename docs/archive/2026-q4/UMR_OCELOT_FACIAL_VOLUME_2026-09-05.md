# Ozelot v13 – Form- und Prozessprüfung

## Quelle und Vergleich

- Unveränderte Gesichtsreferenz: `Modelle/Exports/ocelot_integrated_head_20260905_v13/reference-face.png`, 182 × 174, SHA-256 `cf97d6bd7c1a388b7484748213827d95b83f6fec216920b37b0a41cef0588797`.
- Sechsansichten-Vorlage: gleicher Ordner, `reference-sixview.png`, 1536 × 1024, SHA-256 `f9671b5ead5066cee9560f3e0f651a74afc79dbe14b448c249785f8c42b7d120`.
- Ursprüngliche Dreiviertelreferenz im Nutzercrop `C:/Users/Andrin/AppData/Local/Temp/codex-clipboard-884b85e6-5c9c-484d-ab50-9d4206924145.png` direkt betrachtet. Dient als zusätzliche Formbeobachtung, keine bestätigte gemeinsame Kamera.
- Vorher: v10 als neu gerenderte Kontrolle `Modelle/Exports/ocelot_v10_control_20260905_v1/`.
- Nachher: v13 unter `Modelle/Exports/ocelot_integrated_head_20260905_v13/`. `formvergleich.html` zeigt Front, Kopf schräg und Gesamtkörper nebeneinander.
- Aufgelöster Kandidat: `Modelle/Exports/ocelot_facial_volume_20260905_v3/after-parts.json`, SHA-256 `1bdfd687a60b3ae4578e9a842df2ecd0cdc49c4f138ae917818efc1a7e9542de`.

## Beobachtungen und Änderungen

| Region | Ausgangsfehler / Beleg | Änderung | Ergebnis / offen |
| --- | --- | --- | --- |
| Gesicht | V10-Schädel endet bei X=2.18; Augen beginnen davor bei X=2.214. Keine Augenhöhle, sichtbare aufgesetzte Platten. | Zusammenhängende Schale mit zwei Orbitzellen; Augen um 0.062 nach innen, Y/Z unverändert; Brauen und Brücke als Oberflächenbereiche. | Echte Vertiefung in Front und schrägem Render sichtbar. Exakte Tiefe weiterhin konstruiert, nicht aus dem Bild rekonstruiert. |
| Schädel | Weitgehend ebener Kasten, grosse durchgehende Seitenfläche. | Krone, seitliche Übergänge und untere Wange aus wenigen semantischen Reihen; Relief endet an einer gemeinsamen Schläfenebene. | Weniger aufgesetzt; seitliche Silhouette und Flächen bleiben zu vereinfacht. |
| Ohren | Grosser Teil der alten Ohrinnenfläche im Schädel verdeckt. | Geschlossene Ohrmuschel und eigene Innenfläche; Frontkontur grob beibehalten. | Innenflächen tatsächlich frontal sichtbar. Exakte Ohrform und sichtbare Fläche nicht freigegeben. |
| Pfoten | Fünf Kasteninseln pro Pfote und kurze Vorderpfotenspitze. | Ein geschlossenes Volumen; abgeflachte Spitze, ausgeformter Knöchelanschluss. | V11-Anschlusslücke im Render und Test gefunden, in v12 korrigiert. V13 verlängert die Vorderpfote. Feine Zehen bleiben offen. |
| Vorderpfotenlänge | Rechte Referenzspitze etwa u=953–955, alter Kandidat u=934 in derselben vorläufigen Projektion u=820+100·X; Ableseunsicherheit etwa 2 px. | Spitze X=1.35; ursprüngliche Eltern und Pivots bleiben. | Kurzer Stiefel-Eindruck reduziert. Keine Kamerakalibrierung behauptet. |

Die Referenzfarben enthalten Beleuchtung und verdeckte/mehrdeutige Oberflächen. Die Projektionsbilder bleiben gesonderte Diagnostik. Die einfarbigen Formbilder verwenden auf beiden Kandidaten dieselben Materialien und Kameras. Cream-Farben auf Pfoten dienen nur zur Orientierung.

## Tatsächliche Prüfungen

- 18 fokussierte Python-Tests bestehen, davon fünf für die neue Konstruktion. Geprüft: geschlossene Kanten, zusammenhängender Schädel/Pfoten, gültige Eltern, geschützte übrige Besitzer, echte Augenvertiefung, Überdeckung der vollständigen unteren Vorderbein-Kante.
- Blender 4.5.9 LTS, EEVEE im Hintergrund mit vier Threads. Sechs registrierte Ansichten sowie ganze und vergrösserte Formbilder erzeugt und betrachtet.
- `integrated-roundtrip-report.json`: 41 Meshes, gleiche Hierarchie/Dreiecke, Weltpunktfehler 0.0, Prüf-Boden ausgeschlossen.
- `Modelle/Exports/ocelot_integrated_rig_probe_20260905_v3/rig-technical-report.json`: technischer Clip transportiert die starren Gelenke; Roundtripfehler 9.70e-7 und interne Formabweichung 4.61e-7. Das ist kein natürlicher Lauf-/Angriffsclip.
- Die mittlere Silhouettenabweichung ist mit 0.16152 gegenüber 0.16001 geringfügig schlechter. Vorder-, Hinter- und Seitenansichten verbessern sich leicht; Ober-/Unteransicht verschlechtern sich. Werte sind vorläufige Rasterdiagnostik und keine Qualitätsprozente.
- Der Renderer lädt nur die ausdrücklich angegebene vollständige Snapshot-Datei. Ein Aufruf ohne `--parts` wird vor Ausgabe abgewiesen. `--expected-sha256` kann eine versehentlich veränderte Quelle abweisen. Jeder Renderordner enthält `resolved-parts.json` und den Quellenhash.

## Weiterhin offen

Form: nicht freigegeben. Exakte Schädel-/Schnauzen-/Zehenform bleibt unzureichend angenähert. UV/Fell: keine finale Textur. Rig: technischer Transport geprüft, natürliche Bewegung nicht. Runtime/Hitbox/Performance: in diesem Durchgang nicht geprüft oder geändert. Blockbench war nicht als Steuerungswerkzeug verfügbar; die Prüfung erfolgte in Blender. Kein Commit, Push oder Release.

Nächste Formarbeit muss Ober-/Unterkonturen und Schädelseiten aus den Vorlagen genauer abstimmen. Noch mehr Gesichtsdetails allein lösen die verbleibenden grossen Formunterschiede nicht.
