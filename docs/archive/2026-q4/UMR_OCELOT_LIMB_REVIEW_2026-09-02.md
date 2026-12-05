# Ozelot-Beine und Pfoten – 2. September 2026

## Umsetzung

Separater Generator `tools/mob_tripo/ocelot_limb_anatomy.py`, aufbauend auf dem angewinkelten Anatomieentwurf. Alle vier Beine neu als vollständig starre Teile aufgebaut: breite proximale Muskelmassen, schmalere Schäfte, geneigte Unterschenkel und abgedeckte Knie-/Knöchelgelenke. Niedrige Sohlen, erhöhte Fersen, geneigte Pfotenoberseiten und drei integrierte Zehen ersetzen die hohen hellen Pfotenquader. Aufgesetzte Knöchel-/Beinmarkierungsplatten entfallen. Kopf, Ohren, Schwanz, Rumpf, Texturbytes und alle 26 Bone-Pivots unverändert.

Vor Umsetzung scheiterten vier Anschlussprüfungen: Die eigene Oberbeingrenze endete jeweils 0,15 Modellpixel vor dem Schulter-/Hüftdrehpunkt. Das ist kein alleiniger Beweis einer sichtbaren Lücke, aber kein verlässlicher gedeckter Drehpunkt. Im neuen Kandidaten liegt um jeden der zwölf Beinanschlüsse ein Radius von mindestens 0,2 Modellpixeln vollständig innerhalb je eines Würfels beider beteiligter Bones. Inverse Cube-Rotationen werden beim Test berücksichtigt. Das beweist örtlich gemeinsamen Innenraum bei reinen Gelenkdrehungen; nicht allgemeine Kollisionsfreiheit, Bodenkontakt oder ästhetische Qualität.

Erster Spielreview zeigte unterschiedlich gestreckte Flecken auf kleinen Teilen. Neuer UV-Test scheiterte etwa an 30 statt 9,84 gewünschten Texeln auf einer schmalen Fläche. Jetzt werden die Limb-Atlasfelder mit vier Texeln pro Modellpixel, auf ganze Texel gerundet, zugeschnitten. Atlasbytes unverändert; kein neues KI-Bild und keine Bearbeitung der Screenshots.

## Kandidaten und reale Tests

- Erster Beinentwurf: `Modelle/Exports/ocelot_v3/limb_anatomy_candidate/`, Mesh `295FC3F4AC6C335513E9FB8D2306C7B160B546145476ED97C4FDA0D4C76760C7`.
- Aktueller UV-Entwurf: `Modelle/Exports/ocelot_v3/limb_fur_density_candidate/`, Mesh `5974E2365F892B3AF5DF0107F9D8BB81F49CE7F95C339BC7DB632EBBC46890BF`.
- Beide enthalten Quelle, gruppierte `.bbmodel`-Reviewdatei, PNG und Skinmesh. Je 108 Cuboids, 1’296 Dreiecke, 26 Bones. Weniger Dreiecke sind kein FPS-Benchmark.
- Geometrie, Dreiecke, Gewichte, Bone-Indizes und Pivots zwischen beiden Versionen bytegleich als decodierte Arrays; ausschliesslich UVs verschieden.
- Unsichtbare Clientläufe `ocelot-v3-limbs-20260902` (1m 20s) und `ocelot-v3-limb-fur-20260902` (1m 13s), beide erfolgreich, je 42 Bilder mit aktuellen Begleitmatrizen. Separate neue Weltkopien, kein Fokus-/Eingabezugriff.
- Aktueller Poseaudit: null Tick-Abstand, 42 gemeinsame Frame-IDs, maximaler Matrixfehler `2.1389381013592335e-07`.
- Für alle 42 Samples × zwölf Gelenke wurden derselbe Pivot mit Eltern- und Kind-Weltmatrix transformiert. Grösste Abweichung `3.2667018830468013e-06` Modellpixel; entspricht Float-Rundung, keine relevante Gelenktranslation in diesen Samples.
- Runner bestätigt unabhängige Wiederherstellung aller Quell-/Buildressourcen. Quell-Mesh danach `BC946ED1F4DE541C9071D0F77E7026F8E082A1E9E79B9F85793FC25D25A270B7`, Quell-PNG `4491EE68D09D5D9942F50699058C36F8CCD42780223AB7FFEF63AB14E27E8B69` wie vor der Probe.

78 fokussierte Tests bestehen, zwei vorhandene Pillow-Abkündigungswarnungen. Enthalten: zwölf Anschlussvolumen, unabhängige Einzelzuordnung, Beinprofil, konsistente Texeldichte, geschützte andere Körperteile, Determinismus, Standhitbox sowie bestehende Rotations-/Ozelot-/Runner-Verträge. Kein Release/Push, keine dauerhafte Modellübernahme.

## Sichtprüfung und Grenzen

Erster Kandidat betrachtet: Seitenstand, Gegenansicht mit Hitbox, Lauf 132 und 148, Kratzen 221. Zweiter Kandidat: Seitenstand, Lauf 148, Kratzen 221 und Frontalstand. In diesen Bildern keine getrennten Bein-/Pfotenstücke sichtbar; bessere Ober-/Unterschenkeldifferenzierung und niedrigere Pfoten. Endgültige Bone-Abnahme im Blockbench-Editor weiterhin offen; keine Editor-UI benutzt.

**Keine ästhetische Freigabe:** Kopf und Rumpf bleiben grob; die geringere Fellverzerrung führt bei den gewählten Ausschnitten teilweise zu zu einheitlichen goldenen Beinflächen. Pfotensilhouette und Gang brauchen weiteren Feinschliff. Ein fremder Husk aus der kopierten Welt ist im Hintergrund zweier neuer Bilder sichtbar; diese Umgebung ist nicht vollständig isoliert. Die Prüfung umfasst nicht jedes Zwischenbild, Unebenheiten, Körperkollisionen oder einen vollständigen natürlichen Gang. Interne Frame-IDs sind weiterhin kein unabhängiger PNG-Identitätsbeweis.

Nächste Qualitätsarbeit: anatomischer Kopf-/Wangen-/Schnauzenaufbau, zusammenhängendere Körperübergänge und besser platzierte Fellmarkierungen bei beibehaltener Texeldichte. Danach vollständiger Bewegungssichtreview statt Freigabe allein aufgrund grüner Tests.
