# Ozelot: native Brust-, Rumpf- und Halsformen

## Separater Kandidat

`Modelle/Exports/geckolib_body_candidate/ocelot` wird reproduzierbar durch
`tools/visual_qa/author_ocelot_body.py` aus dem aufrechteren Laufkandidaten
erzeugt. Bestehende Ausgabeordner werden nicht überschrieben.

Elf Rumpf-/Hals-Cuboids wurden durch 36 verbundene Cuboids ersetzt:
abgeschrägte Brust, Rippenkorb, schmalere Taille, Becken, Kragen und geneigter
Hals. Insgesamt 138 Cuboids und 26 Bones. Die Drehpunkte von `spine_mid`
und `chest` liegen jetzt in den tatsächlichen Anschlussbereichen.
Beine, Kopf, Ohren, Kiefer, Schwanz, Textur und die vier Clips sind unverändert.
Geo und Animation wurden mit den installierten Original-Exportfunktionen
erzeugt. Kein frei verformtes Mesh und keine neue Vertex-Verformung.

## Prüfung des Laufens

Echter unsichtbarer Clientlauf `ocelot-gecko-body-20260903` erfolgreich in
1m 12s. Zwölf Aufnahmen mit gemeinsamen Render-/Capture-Metadaten;
Vorab-Eingabesicherung und Vergleich mit gebauten Ressourcen vorhanden.
18 bewegte Tracks, 180 kontrollierte bodengeprüfte Vorwärtsschritte.
94 fokussierte Tests bestanden vor Erweiterung der Idle-Prüfung.

Seitenbild bei Tick 60, Front und Gegenansicht tatsächlich betrachtet.
Die abgeschrägten Rumpfkanten sind sichtbar, in diesen Bildern keine
abgetrennten Füsse. Die Seitenkontur bleibt allerdings lang und schematisch,
Kopf und Fell sind noch nicht auf dem gewünschten Qualitätsniveau.
Einzelbilder beweisen weder ruckelfreie Übergänge noch völlige Z-Fighting-Freiheit.

Mechanisch geprüft: geschlossene Kontaktkomponenten der vier Körper-Bones,
acht Gelenke mit mindestens 0,2 Modellpixel gemeinsamer Innenkugel und
statische Nicht-Schwanz-Geometrie innerhalb der bestehenden Hitboxgrenzen.
Das ist keine vollständige dynamische Kollisions- oder Pixelkontaktprüfung.

## Grenzen

Keine ästhetische Freigabe. Kein Blockbench-Editor-UI-Test, keine Übernahme
in die normalen Spielressourcen, kein Commit/Push/Release. Start/Stop,
Angriffe, variable Laufgeschwindigkeit und die weiteren Mobs bleiben offen.
Für die bewegten Brust-/Hals-Bones im Idle ist `-BodyStudy` jetzt ohne `-Walk` zulässig.
Laufprüfungen dieses Kandidaten verlangen weiterhin `-WalkStyle upright`.

## Tatsächlicher Ruhe-Test

`ocelot-gecko-body-idle-20260903` erfolgreich in 1m 10s: zwölf neue Bilder,
26 Bones und zehn bewegte Tracks, darunter Brust, Hals und Kopf. Archivierte
Eingaben stimmen mit den gebauten QA-Ressourcen überein; Cleanup bestätigt.
Seitenbild bei Tick 60 betrachtet: keine offenen Hals-/Brustspalten sichtbar;
der andere Mob über dem Rücken steht im Hintergrund und gehört nicht zum Rig.
Keine Fehler-/Fatal-/Exception-Treffer in den beiden gespeicherten Clientlogs.
Vier ausgeführte Parameterkombinationen sichern die Auswahl vor Weltzugriff ab;
die neue Idle-Kombination scheiterte vor der Änderung wie erwartet.

Abschliessend 99 fokussierte Tests bestanden; Diff-Whitespace-Prüfung ohne
Fehler. Normales Ozelot-Mesh und PNG weiterhin auf den vorab bekannten Hashes
`BC946ED1F4DE541C9071D0F77E7026F8E082A1E9E79B9F85793FC25D25A270B7`
und `4491EE68D09D5D9942F50699058C36F8CCD42780223AB7FFEF63AB14E27E8B69`.
