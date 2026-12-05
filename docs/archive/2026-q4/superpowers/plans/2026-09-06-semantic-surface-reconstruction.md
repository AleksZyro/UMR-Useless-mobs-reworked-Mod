# Referenzgebundene anatomische Flächen – aktiver Aufbauplan

> Ausführung im bestehenden kanonischen Worktree, schrittweise mit Tests und unabhängiger Luna-Bildprüfung. Kein Commit fremder Arbeit, keine Laufzeitübernahme.

**Ziel:** Ozelot nach den freigegebenen Referenzen rekonstruieren. Die Zustimmung vom 6. September 2026 gilt dem zuvor vorgeschlagenen kontrollierten Flächenaufbau. Das aktive Gesamtziel bleibt offen, solange sichtbare Ablehnungen bestehen.

**Architektur:** Ein explizites Netz semantischer Eckpunkte ersetzt den gemeinsamen X/Z-Käfig. Korrespondierende Bildpunkte liefern unabhängige XYZ-Schätzungen unter festgehaltenen, vorläufigen Kameras. Ganze verbundene Regionen werden aus diesen Punkten konstruiert; verdeckte Flächen sind deklarierte Hypothesen. Technische Tests, Bildübereinstimmung und Rigprüfung bleiben getrennt.

**Werkzeuge:** Python/NumPy für die lineare Mehransichtenschätzung; bestehender Blender-Renderer im Hintergrund; vorhandener GLB-Prüfer. Kein Download, Cloud-Upload oder Fokuswechsel.

## 1. Aussagekräftige Formbeobachtungen

- [ ] Innere Kopfgrenzen auf unveränderten Quellen prüfen: Augenöffnung samt Sclera, Braue, Maulpolster, Wangen, Kinn, Ohrwurzel. Unsicherheit und Kantenklasse protokollieren.
- [ ] `tools/free_mesh/test_semantic_surface_fit.py`: zuerst bekannte 3D-Punkte aus zwei synthetischen Ansichten zurückgewinnen, einansichtige Tiefe als unbestimmt ablehnen und widersprüchliche Beobachtungen sichtbar melden. Ausführen mit `python -B -m unittest tools.free_mesh.test_semantic_surface_fit -v`.
- [ ] `tools/free_mesh/semantic_surface_fit.py`: nur beobachtbare lineare Eckpunktschätzung und Residuen; keine automatische Kamerakalibrierung und keine Ähnlichkeitsbehauptung.

## 2. Kopf-/Hals-Neubau

- [ ] `tools/free_mesh/ocelot_semantic_surface.py`: Kopfnetz aus benannten Flächenecken, unabhängigen seitlichen/depth-Koordinaten und geschlossenen Anschlussflächen. Vollständige Ohr-/Augen-/Kieferbesitzer. Kein Pixelhöhenfeld und keine globale Käfigverformung.
- [ ] Neue Dateien ausschliesslich unter `Modelle/Exports/ocelot_semantic_surface_20260906_v1/`; verweigere Überschreiben. Quellen/Altmodell/Posentransform und Kameras unverändert beilegen.
- [ ] Ganze Kopf-/Halsregion tatsächlich neu rendern: Originalansicht, Front, beide Seiten, oben, unten, hinten. Jeden Capture an Mesh, Pose und Kamera binden.
- [ ] Gegenseitige Durchdringung, Anschlussstellen, vollständige Augen sowie Wangen-/Maulkanten ansehen. Keine Formfreigabe aus Umrisszahlen allein.

## 3. Fortlaufende Zielschritte

- [ ] Bei belastbarer lokaler Verbesserung dasselbe kontrollierte Verfahren auf Körper/Schultern, Vorder-/Hinterläufe, Pfoten und Schwanz anwenden. Bisher unveränderte abgelehnte Teile bleiben ausdrücklich offen.
- [ ] Nach Formprüfung UV/Textur, dann echte Gelenkbewegungsproben und Export prüfen; keine fehlende Form durch Textur kaschieren.
- [ ] Nachweisbare Gegenbeispiele und Grenzen in den Referenzskill übernehmen, mit einem anderen Fall prüfen. Skilländerung ist kein Modelltraining.
- [ ] Ziel erst nach tatsächlichem vollständigem Vergleich und erforderlicher Prüfung schliessen. Keine pauschale Garantie aus sechs Bildern oder automatischen Tests ableiten.

## Ausgangsbefund

Abgelehnt: `ocelot_constrained_reference_20260906_v1`. Nur zwölf X/Z-Käfigparameter, Breite fixiert, zwei Kopffenster; innere Gesichtskanten nicht geprüft. Entfernen beider Augen und Nase im Arbeitsspeicher änderte die beiden opaken Aussenmasken um null Pixel. Daraus folgt keine Aussage über alle übrigen Landmark-Prüfungen. Neue Konstruktion und innere Beobachtungen sind erforderlich.

## Ausführungsstand

- [x] XYZ-Helfer mit beobachtetem Rot/Grün-Testzyklus implementiert.
- [x] Ganze Kopf-/Halskonstruktion gebaut, Materialfehler und anschliessend Planarität/Nasenpivot mit Regressionen korrigiert.
- [x] Tatsächliche Vorher/Nachher- und sechs Ruheansichten sowie Besitzerbilder gerendert; GLB statisch wieder eingelesen.
- [x] Rohschätzung gegen Endgeometrie abgegrenzt, finale Augenpunkte neu projiziert; Quelle/14 Capturebindungen geprüft.
- [x] Skill 9 eng ergänzt und frisch gegengeprüft: nur teilweise erfolgreicher Methodentest.
- [ ] Sichtbare Hauptabweichungen beseitigen. v3 bleibt nicht freigegeben; weitere kleine Patchserie ist nicht ausreichend.

Die offenen Originalschritte bleiben offen, auch wenn technische Teilaufgaben bestanden sind. Ausführlicher Befund: `docs/UMR_OCELOT_SEMANTIC_SURFACE_2026-09-06.md`.
