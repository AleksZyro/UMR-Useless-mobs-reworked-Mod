# Generiertes Ozelot-Fell: zwei geprüfte Kandidaten

## Ergebnis und Grenze

Zwei Vorlagen mit dem eingebauten ChatGPT-Bildgenerator erstellt und separat am bestehenden Kopf-/Anatomiekandidaten im echten unsichtbaren Client geprüft. **Keine Gesamtfreigabe und keine permanente Übernahme.** v1 zeigt zu viel gelbe Mikrovariation und dichte Zeichnung; v2 wirkt ruhiger, ist aber auf Kopf und Beinen teilweise wieder sehr flächig. Der bestehende blockige Brust-/Halsumriss und plattenartige Wangen-/Rückenübergänge bleiben deutlich sichtbar. Texturpolitur ersetzt keine bessere Anatomie.

Der Minecraft-Bildgenerierungs-Workflow hat die Arbeit auf getrennte Entwürfe, Originalerhalt und Sichtprüfung statt automatischer Übernahme ausgerichtet. Kein Tripo-Aufruf, keine externe Blockbench-Webseite, kein UI-Fokus, keine Eingabe oder Zwischenablagenutzung.

## Reproduzierbare Artefakte

- Vorlagen und vollständige Prompts: `Modelle/References/ocelot-native-v3/ocelot-fur-swatches-v1.png`, `ocelot-fur-swatches-v2.png` und gleichnamige Markdown-Dateien.
- Paketierung: `tools/mob_tripo/pack-ocelot-generated-fur.ps1`. Kopiert vorhandene Bildpunkte mit Centre-of-pixel/Nearest-Neighbour aus sechs Feldern in die 24 bestehenden Atlasfelder. Kein programmatisches Malen/Färben. Geschützte Palette und unbenutzte Atlasbereiche unverändert. Kein Laufzeitpfad als Ausgabe verwendet.
- Ausgang: `Modelle/Exports/ocelot_v3/head_cranium_candidate/`.
- Kandidaten: `Modelle/Exports/ocelot_v3/generated_fur_candidate/` und `generated_fur_v2_candidate/`, jeweils PNG, identisches Runtime-Mesh und beide Blockbench-Dateien mit aktualisiertem eingebettetem PNG.
- Unverändertes Mesh-SHA256: `B2BEE073F1D03176C0DF038705D7342D666FDEA091FCC391A700184AE04755F1`; 26 Bones, 1’356 Dreiecke. Keine Änderung an Geometrie, UVs oder Animationen.
- PNG v1 SHA256: `F7D5F9CA326D80ED955898D3086BFE98F51421E87CAF37F960527DBC8734CC3D`.
- PNG v2 SHA256: `52F1670AEA4D125ED6667F76C5196F1ED703B93594149538EFDCF57A783705C0`.

## Prüfungen

Die ersten Tests scheiterten zunächst am fehlenden Skript, danach blockierte die Windows-PowerShell-Ausführungsrichtlinie. Vor weiterer Ausführung wurde eine explizite Freigabe für die prozessbezogene Ausnahme eingeholt. Keine systemweite Richtlinienänderung.

- **7 Paketierungstests bestehen:** beide Vorlagen, pixelgenaue Zuordnung aller 24 Felder, Geometrie-/UV-/Bone-/Gesichtspalette unverändert, beide eingebetteten Texturen exakt passend, Ausgangskandidat unverändert, Überschreiben bestehender Ausgaben verhindert, falsches Bildformat vor Ausgabe abgewiesen.
- **40 Geometrie-/Gelenk-/Rotationsprüfungen bestehen:** `test_ocelot_head_anatomy.py`, `test_ocelot_limb_anatomy.py`, `test_ocelot_angled_anatomy.py`, `test_cuboid_cohesion.py`, `test_cuboid_rotation.py`.
- v1 Echtlauf: `Modelle/Exports/model_qa/ocelot-generated-fur-20260902/`, BUILD SUCCESSFUL in 3m 49s, 48 Aufnahmen/Snapshots, maximaler Matrixfehler `2.0740963876941798e-07`, Tickabstand 0.
- v2 Echtlauf: `Modelle/Exports/model_qa/ocelot-generated-fur-v2-20260902/`, BUILD SUCCESSFUL in 1m 42s, 48 Aufnahmen/Snapshots, maximaler Matrixfehler `2.2375469872076836e-07`, Tickabstand 0.
- Beide Runner endeten erfolgreich und bestätigten `QA_ORIGINALS_RESTORED`. Source-Mesh danach unabhängig geprüft: `BC946ED1F4DE541C9071D0F77E7026F8E082A1E9E79B9F85793FC25D25A270B7`; Source-PNG: `4491EE68D09D5D9942F50699058C36F8CCD42780223AB7FFEF63AB14E27E8B69`.
- `git diff --check` ohne Fehler; bestehende Git-Zeilenendenwarnungen. Neue ungetrackte Dateien werden von diesem Befehl nicht erfasst.

Visuell tatsächlich betrachtet: v1 Viertel-Nahansicht und Seitenstand; v2 Viertel-Nahansicht, Front-Nahansicht, Seitenstand, Bissframe 411 und Kratzframe 221. Vergleich zusätzlich mit vorherigem Viertel-/Seitenbild. Nicht alle 96 Aufnahmen einzeln gesichtet. Unterschiedliche Standphasen/Kameralagen erlauben keinen pixelgenauen Vorher-nachher-Vergleich. Sichtbar ist ein geöffneter Kiefer im Biss und eine ausgestreckte Pfote im Kratzframe; das ist **kein Nachweis durchgehend natürlicher Animationen**.

Die internen Frame-/Poseprüfungen sind keine unabhängige PNG-Pixelidentitätsprüfung; Auditorfelder `visual_approval=false` und `exact_frame_binding_verified=false` bleiben korrekt. Kein FPS-Benchmark, kein Blockbench-UI-Review, kein Push/Release.

## Nächster sinnvoller Schritt

Geometrie statt weiterer pauschaler Texturwechsel: Hals/Brust/Wangen an die gewünschte anatomische Silhouette annähern, dann Übergänge beim Kopfheben und Kratzen erneut aus denselben Ansichten prüfen. Harte dunkle/helle Anschlusslinien nicht durch Fell überdecken; ihre geometrische Ursache prüfen. UV-Übergänge und Musterwiederholung bleiben ebenfalls offen.
