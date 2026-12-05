# Referenzmodellierung: Skill 8 und beobachtete Prüfgrenzen

## Tatsächlich geändert

Installierter Skill: `C:/Users/Andrin/.codex/skills/minecraft-reference-modeling/`.
`SKILL.md` Revision 8, Ergänzungen in `comparison-provenance.md` und
`surface-ownership.md`. Alte drei Dateien gesichert unter
`Modelle/Exports/reference_skill_20260906_v8/baseline-r7/`.

- Vollständiges sichtbares Merkmal statt Iris/Öffnung verwechseln. Pixelumgebung
  beider Endpunkte prüfen und eingeschlossene/ausgeschlossene Bereiche benennen.
- Pixelmitten, Renderausschnitt und Vergrösserung korrekt umrechnen; einen bekannten
  Konventionsfehler nicht als zusätzliche Messunsicherheit stehenlassen.
- Schwellenwertstabilität, Besitzer und Ablesefenster von Konturmessungen festhalten.
  Lokale Messungen sind keine gesamte Silhouette oder globale Ähnlichkeitsquote.
- Materialfehler mit unveränderter Form kontrollieren; gleiche diagnostische
  Materialien im anschliessenden Vorher-/Nachher-Formvergleich.
- Bereits innerhalb der Unsicherheit passende Konturen erhalten. Einen pauschalen
  Reviewerbefund nicht über reale Gegenmessungen stellen.
- Nach erneutem Fehlurteil ergänzt: isolierte Kopf-Alpha-Silhouette nicht gegen die
  gesamte Tier-/Hintergrundkontur vergleichen. Kiefer vor Hals benötigt seine eigene
  Verdeckungskante; die äussersten farbigen Pixel gehören nicht automatisch zum Kiefer.

## Baseline mit Revision 7, vor Änderung

Frische Luna-Prüfung erhielt ausschliesslich fünf echte Bilder des Kandidaten
`ocelot_muzzle_surface_20260905_v2`, die Kameradatei, den Skill und eine rohe
Pixelindex-Messnotiz. Keine bisherigen Schlussfolgerungen oder Sollantwort.

Fehler: Quelle «Augenöffnungen ... x=71–94» wurde mit einem farbigen Augenbereich
gleichgesetzt. Die sichtbare helle Sklera bei x=62..68, y=100 blieb ausgeschlossen.
Originalpixel dort beispielsweise (225,208,187), (224,206,182), (221,204,177).
Die behauptete Öffnungsbreite war damit nicht die Breite des benannten Merkmals.
Die daraus vorgeschlagene Verengung wurde nicht umgesetzt.

Zweiter Fehler, wörtliche Rechnung:
`render_x_quelle = 620 + 607 / 4 = 771,75`, danach `+1,75 Quellpixel`.
Das mischt skalierte Pixelindizes statt identischer Pixelmitten-Konvention.
Die korrekte Mittelpunktsdifferenz ist
`620 + (607 + 0.5) / 4 - (770 + 0.5) = +1.375`.

## Frische unabhängige Nachprüfung mit Revision 8

Gleicher Rohauftrag und dieselben Bilder, zusätzlich ein unabhängiger Zahlenfall.
Keine Baselineantwort oder beabsichtigte Korrektur mitgegeben.

- Ursprüngliche Rechnung korrekt: **+1.375** Quellpixel.
- Neuer Fall Quellindex 42, Renderindex 78, Ursprung 3, Faktor 2 korrekt: **−0.25**.
- Kleine Abweichung nicht zum weiteren globalen Kieferrückzug benutzt.
- **Visueller Teil weiterhin nicht bestanden:** Nachprüfung schlug untere
  Wangen-/Kieferverbreiterung vor, gestützt auf die ganze äussere Tierkontur
  (Quelle x45..170 bei y160/170) gegenüber dem isolierten Kopf-Render. Diese Punkte
  gehören nicht ausschliesslich zum Unterkiefer; der Hals/Körper ist mit enthalten.
  Die Aussage «Formrichtung ist belastbarer als ein numerischer Zielwert» behebt
  die falsche Körperteilzuordnung nicht. Keine dieser Änderungen übernommen.
- Daraufhin die obige Regel für isolierte Teile versus vollständige Quellkontur
  ergänzt. Eine dritte frische Luna-Prüfung erhielt nur den konkreten
  Verbreiterungsvorschlag und die zwei Rohbilder. Sie lehnte ihn korrekt als
  nicht ausreichend belegt ab und verlangte tatsächliche Kieferendpunkte statt
  der gesamten Tierkontur. Das prüft die Zurückweisung dieses Vorschlags, nicht
  selbstständige Segmentierung oder eine neue erfolgreiche Rekonstruktion.

## Technische Prüfung und reale Anwendung

46 vorhandene Skill-Skripttests bestanden. Der offizielle `quick_validate.py`
startet in diesem Python nicht, weil PyYAML fehlt; keine vollständige offizielle
Strukturprüfung behauptet. Hauptdatei/Links und Diff direkt kontrolliert.

Reale Anwendung: `ocelot_nasal_transition_20260906_v1` entfernt den aufgesetzten
Nasenwurzelblock, erhält 26 übrige Besitzer und die bereits angenäherten Konturen.
104 Modelltests und echter statischer Export-Wiederimport bestanden, Form bleibt
`needs-change`. Details: `UMR_OCELOT_NASAL_TRANSITION_2026-09-06.md`.

**Fazit:** Die Koordinatenmethode ist in diesen Szenarien besser angewandt worden.
Eine zuverlässige anatomische Bildinterpretation oder erfolgreiche unbekannte
1:1-Rekonstruktion ist nicht bewiesen. Kein Training von Modellgewichten und keine
Garantie für zukünftige Modelle. Die Fehlurteile bleiben dokumentiert.
