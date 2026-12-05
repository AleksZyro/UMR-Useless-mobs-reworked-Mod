# Ozelot: übermässige Laufbeugung reduziert

## Befund und Änderung

Die erste starre Laufbahn war um die alte Knöchelposition zentriert. Diese liegt
beim vorhandenen Modell vor Schulter/Hüfte: vorne 0,75, hinten 1,4 Modellpixel.
Die zusätzliche vordere Schrittauslenkung erforderte dadurch eine vergleichsweise
starke Körperabsenkung. Das führte trotz korrekter starrer Gelenke und
rechnerischem Bodenkontakt zur sichtbar stark gebeugten Haltung.

Der separate Stil `upright` in `author_ocelot_walk.py` zentriert die Schrittbahn
auf die Z-Koordinate des oberen Gelenks. Körperabsenkung 0,18 statt 0,6 Pixel,
Vertikalvariation 0,02 statt 0,04, Pfotenhub 0,65 statt 0,9. Schrittlänge,
Standphasenanteil, Laufdauer und passende Vorwärtsgeschwindigkeit unverändert.
Die Standphasenprüfung misst in jeder der vier Beinketten über 25 Prozent
weniger durchschnittliche Untergelenkrotation. Dies ist eine Verbesserung des
vorhandenen Rigs, keine wissenschaftlich vermessene Ozelot-Ganganalyse.

Die Recherche fand die offiziellen Artseiten von
[San Diego Zoo](https://animals.sandiegozoo.org/animals/ocelot) und
[Smithsonian STRI](https://biogeodb.stri.si.edu/bioinformatics/dfm/metas/view/35412).
Die dort verlinkten Referenzbilder liessen sich nicht abrufen. Es wird deshalb
keine aus diesen Bildern abgeleitete Anatomie- oder Winkelmessung behauptet.
Entscheidungsgrundlage sind die lokalen Gelenkkoordinaten, Kinematik und
tatsächlich betrachteten Clientbilder.

## Erhaltene Quellen und Integration

- Separater Kandidat: `Modelle/Exports/geckolib_walk_upright_candidate/ocelot`.
- Ursprünglicher Laufkandidat und Produktionsmodelle nicht überschrieben.
- Geo-Dateien beider Laufkandidaten bytegleich:
  `449C6AC12F54C6481B346B7B02A763996CD235033E6033CC0656EC195BEA4B1E`.
- PNGs bytegleich:
  `52F1670AEA4D125ED6667F76C5196F1ED703B93594149538EFDCF57A783705C0`.
- Offizielle Exportfunktionen erzeugen weiterhin vier Clips; geometrisch
  unverändert 113 Cuboids und 26 Bones.
- Runner verlangt ausdrücklich `-Walk -WalkStyle upright`; ohne diese Auswahl
  bleiben die bisherigen Kandidaten und ihre Prüfwege erhalten.

## Tatsächliche Prüfung

`ocelot-gecko-upright-walk-20260903` endet unsichtbar mit
`BUILD SUCCESSFUL in 1m 16s`. Zwölf frische Aufnahmen und Snapshots, archivierte
Vorab-Eingaben stimmen mit den gebauten QA-Ressourcen überein. Kein Fokus- oder
Eingabezugriff. Das neue Renderbild bei Tick 60 und die Gegenansicht wurden
betrachtet. Beine wirken aufrechter und bleiben in diesen Bildern verbunden.
Der erste Seitenframe enthält einen anderen Mob im Hintergrund am Schwanz;
das ist keine zusätzliche Modellkomponente. Die Gegenansicht ist dort frei.
Zwischen verschiedenen Läufen ist die exakte Controllerphase nicht festgelegt;
diese Bilder sind kein phasengleicher Pixelvergleich.

77 gezielte Tests bestehen: alte und neue Laufbahn, Idle, Export, Snapshots und
QA-Schutzregeln. Die neue Laufzeitprüfung bestätigt erneut 180 Vorwärtsschritte
mit passender Distanz und Bodenkontakt sowie 18 bewegte Tracks. Die 48 aus den
lokalen Laufzeitsnapshots rekonstruierten Pfoten bleiben innerhalb von
0,04 Pixel Bodentoleranz und höchstens 0,73 Pixel Hub einschliesslich Toleranz.
Keine vollständigen Weltmatrizen oder Pixelkontaktprüfung behaupten.

## Weiter offen

Rumpf, Hals-/Kopfübergang und Fell bleiben schematisch. Eine weitere reine
Gelenkwinkeländerung löst die geometrische Qualität nicht. Start/Stop-Clips
sind vorhanden, aber weiterhin nicht zustandsabhängig angeschlossen oder
visuell freigegeben; variable Geschwindigkeit, KI, Angriffe und die übrigen
Pilot-Gates bleiben offen. Kein Blockbench-UI-Test, keine Gesamtfreigabe,
keine dauerhafte Modellübernahme, kein Commit/Push/Release.
