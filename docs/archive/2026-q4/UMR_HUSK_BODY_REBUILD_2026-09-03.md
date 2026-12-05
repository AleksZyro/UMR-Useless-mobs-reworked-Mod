# Husk: gegliederter Brustkorb und geschlossene Rumpfgelenke

## Modelländerung

`Modelle/Exports/geckolib_husk_body_candidate/rooted_husk` ergänzt den
vorherigen Kopfkandidaten um neue Geometrie in `pelvis`, `spine_lower`,
`chest` und `neck`. 42 Rumpf-Cuboids: breiterer Brustkorb, drei Rippenpaare
mit Seiten-/Rückverlauf, Schlüsselbein, Brustbein, schmale Taille, Beckenkanten,
Halssehnen und sparsame kreuzende Wurzelstränge. Gesichtsreferenz und Stil
bleiben der vorhandene Rooted-Husk-Entwurf.

Kopf, Arme, Beine, Hände/Füsse, alle Pivots/Bones, Hand-Anker, PNG und
Idle-Clip bleiben unverändert. Insgesamt 490 statt 554 Cuboids des
Kopfkandidaten beziehungsweise 645 der ersten nativen Baseline, 19 Bones.
Die 418 noch vorhandenen alten Gliedmassen-Cuboids sind damit nicht pauschal
qualitätsgeprüft oder neu gebaut. Keine gemessene FPS-Verbesserung behaupten.

## Gelenke und Tests

Die Körperkerne überlappen sich um die Drehpunkte für `spine_lower`,
`chest`, `neck` und `head`. Der unabhängige Innenabstands-Test fordert
mindestens 0,2 Modellpixel auf beiden Gelenkseiten. Pro neuem Body-Bone
bilden die vollständigen Cuboids eine zusammenhängende Kontaktkomponente.
Das verhindert einen leeren Pivot-Anschluss, beweist aber noch nicht alle
animierten Silhouetten, Durchdringungen oder extremen Winkel.

Schutztests für alle übrigen Elemente, Pivots, PNG/Clips und QA-Optionen;
zunächst sieben erwartete Fehler, dann erfolgreich. Nach der separaten
Overlay-Ergänzung bestehen 151 fokussierte Tests. Die installierten
Originalexportfunktionen erzeugten Geo- und Animationsressourcen erfolgreich.

## Isolierter Prüfpfad

Nur `-Mob rooted_husk -HeadStudy -BodyStudy` lädt den Kandidaten.
Vorige Kandidaten bleiben ohne diese Kombination reproduzierbar. Die
letzte Frontaufnahme wird ohne Hitbox-Linien aufgenommen; Seiten/Rücken
behalten die Hitbox-Prüfung. Der tatsächliche Overlay-Zustand wird je
Snapshot festgehalten und nach dem Lauf wiederhergestellt.

## Weiter offen

Echter unsichtbarer Clientlauf `rooted-husk-gecko-body-20260903` erfolgreich
in 1m 23s: zwölf frische, framegebundene Bilder, 19 Bones und fünf erwartete
bewegte Tracks. Front ohne Overlay und Seite 60 angesehen: Rippen/Taille
sind räumlich lesbar, keine getrennten Rumpfteile in diesen Ruheaufnahmen.
Die Materialwirkung bleibt flächig, Arm-/Beingeometrie grob. Das ist ein
Zwischenschritt, keine Freigabe als hochwertige fertige Figur.
Elf Aufnahmen mit Hitbox, genau die Front ohne; Wiederherstellung im Log
bestätigt. Vorab-Eingaben und gebaute Ressourcen bytegleich gesichert.

Keine neue Blockbench-Editor-UI-Prüfung oder Produktionsfreigabe.
Flächige Materialwirkung und Gliedmassenqualität, unabhängige Kopfbewegung,
offizielle Lauf-/Angriffs-/Treffer-/Todesclips, Gesamt-Hitbox und Kampfkontakt
bleiben Gegenstand der nächsten Arbeiten. Kein Commit, Push oder Release.
