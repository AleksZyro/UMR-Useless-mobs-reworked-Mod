# Referenzmodellierungs-Skill: Revision 3, Übung und Grenzen

Stand: 4. September 2026. Nutzerauftrag: Skill verbessern und trainieren.
Hier wurde ein lokaler Arbeitsablauf überarbeitet und getestet, kein KI-Modell
nachtrainiert. Die Fähigkeit zur selbständigen 1:1-Rekonstruktion ist **nicht**
nachgewiesen. Ozelot-Geometrie, Originalbilder und Minecraft-Ressourcen bleiben
in diesem Durchgang unverändert.

## Installierter Stand und Sicherung

- Skill: `C:/Users/Andrin/.codex/skills/minecraft-reference-modeling/SKILL.md`,
  Metadatenrevision 3; Aufruf `$minecraft-reference-modeling`.
- Alter Stand vollständig vor Änderung gesichert unter
  `Modelle/Exports/reference_skill_training_20260904_v3/baseline-skill/`.
- Ergänzung: `references/surface-ownership.md`, Verknüpfungen in Hauptanleitung,
  Abnahme- und Iterationsvorlage. Vorhandenen Skill erweitert, keine Dublette.
- Metadatei `agents/openai.yaml` war Windows-1252 statt UTF-8. Nach Sicherung
  ohne Textänderung nach UTF-8 konvertiert und YAML erneut gelesen.

## Aus beobachteten Fehlern abgeleitet

1. Die ganze Kopfkontur berücksichtigen, nicht nur Augen/Nase. Silhouette,
   Verdeckung, tatsächlichen Oberflächenknick und Farbgrenze unterscheiden.
2. Vor Farbprojektion die sichtbaren Bildteile zuordnen: Ohrpixel gehören nicht
   automatisch zur Stirn, auch wenn das UV-Rechteck sie umfasst. Hintergrund und
   unklare Übergänge bleiben eigene Kategorien.
3. Eine Dreiviertelansicht des Kandidaten ersetzt keine seitliche Referenz.
   Aus einer Frontvorlage lässt sich zu grosse räumliche Tiefe nicht bestätigen.
4. Iris, ganze Augenöffnung und Augenhöhle sind unterschiedliche Messobjekte.
   Aussagen wie «zu breit» benötigen dieselben Merkmale, eine gemeinsame
   Ausrichtung, markierte Endpunkte und eine Unsicherheit.
5. Vom Autor gewählte Grenzwerte dürfen keine sichtbar falsche Form erzwingen.
   Beispiel: Ein technischer Ohrbreiten-Test darf keine falschen Trapezohren
   rechtfertigen. Anatomische Belege und Exportinvarianten getrennt halten.

## Verhaltensprüfung: ausdrücklich noch nicht bestanden

Drei frische Luna-Prüfer erhielten denselben Auftrag: installierten Skill lesen,
Originalcrop und drei v2-Kopfansichten tatsächlich ansehen, genau den nächsten
Modellierungsschritt mit Bildbeleg benennen, keine Dateien ändern. Keine alten
Projektberichte oder Schlussfolgerungen wurden als Antwortvorlage mitgegeben.

Original: `C:/Users/Andrin/AppData/Local/Temp/codex-clipboard-7e164648-3e07-40fa-ae57-1ca96f86d826.png`.
Kandidaten: `registered-front.png`, `after-front.png`, `registered-head.png` unter
`Modelle/Exports/ocelot_profile_head_20260904_v2/`.

- **Vor Änderung (Revision 2):** Aussage, die Dreiviertelansicht bestätige einen
  «zu tiefen, quaderartigen Kopfkörper». Diese relative Tiefenbewertung ist mit
  der alleinigen Frontreferenz nicht belegt. Quellbildteil-Zuordnung übersehen.
- **Erster Wiederholungstest:** Die nicht verifizierte Tiefe wurde nun korrekt
  eingeschränkt. Stattdessen wurden seitlich zu breite Augenöffnungen behauptet,
  ohne entsprechende Grenzpunkte in Original und Kandidat zu messen.
- **Nach zusätzlicher Semantik-/Messregel:** Erneut ungemessene Augenverengung
  empfohlen. Behauptung, ein Clay-Render belege schon den Geometriefehler.
  Clay belegt das Vorhandensein von Geometrie, nicht deren Abweichung von der
  Vorlage. Daher weiterhin kein verlässlicher visueller Prüfentscheid.

Keine dieser ungeprüften Empfehlungen wurde in die Geometrie übernommen.
Als Konsequenz kam zusätzlich eine maschinell prüfbare Messschranke hinzu.
Nach deren Ergänzung wurde keine weitere visuelle Generalisierungsprüfung
behauptet. Auch ein weiterer regelkonformer Text wäre noch kein gebautes Modell.

## Tatsächliche neue Prüfwerkzeuge

Alle Hilfen sind lokal, lesend und auf Python-Standardbibliotheken begrenzt.

- `scripts/projection_ownership.py`: prüft originale PNG-Bytes/Abmessungen,
  manuell beschriftete Regionen und tatsächliche Quellkoordinaten einzelner
  UV-Stichproben. Meldet falschen Besitzer, Überlappungen, Randunsicherheit und
  fehlende Beschriftung. Wählt bei Konflikten nicht willkürlich eine Region.
- `scripts/width_change_gate.py`: prüft einen geplanten Breitenwechsel anhand
  gleicher deklarierter Merkmale und gemessener Endpunkte. Fehlende Messdaten,
  verwechselte Merkmale, unklare Ausrichtung, Unsicherheit oder falsche
  Änderungsrichtung führen zu einem nicht erfolgreichen Prüfstatus.
- Beide Werkzeuge erklären weder Form noch Material für freigegeben. Sie können
  falsch benannte oder erfundene Markierungen nicht selbst erkennen und sperren
  keinen Editor. Tatsächliche markierte Bilder müssen weiterhin geprüft werden.

## Reale Ozelot-Stichprobe

Reproduzierbare Eingaben und Berichte liegen unter
`Modelle/Exports/reference_skill_training_20260904_v3/`.
`make_cases.py` liest vorhandene Kopfgeometrie und das unveränderte Originalbild;
es ersetzt keine Bilder oder Modelle. Bestehende Ergebnisdateien werden nicht
überschrieben. Die Kamera ist weiterhin vorläufig.

| Kandidat | Stichproben | Falsche Quellregion | Unsicher | CLI-Status |
| --- | ---: | ---: | ---: | --- |
| Kopf v2 | 64 | 6 | 18 | 3 / needs_change |
| Kopf v4 | 72 | 0 | 28 | 4 / needs_review |

Nur obere Gesichtsflächen-Mittelpunkte gegen ausgewählte manuelle Innenregionen.
Keine vollständige Gesichtssegmentierung. Andere Topologie und Stichprobenzahl:
kein globaler Prozentvergleich und kein Beleg einer vollständig richtigen v4.
Die unsicheren Punkte bleiben offen. Beide Berichte: `shape_approved: false`.

Originalcrop: 182×174 Pixel, SHA-256
`cf97d6bd7c1a388b7484748213827d95b83f6fec216920b37b0a41cef0588797`.
Die Eingaben enthalten zusätzlich den Hash der jeweiligen Kandidatengeometrie.

## Verifikation

- 18 unterschiedliche automatisierte Tests bestanden: zehn zur Quellregion,
  acht zur Breitenänderung. Fehlende Module zunächst rot; nach Implementierung
  grün. Ein Test fand eine irreführende Kalibrierungsbestätigung, die korrigiert
  wurde. Synthetische Fixtures belegen Werkzeuglogik, nicht Bildähnlichkeit.
- Eine separate Luna-Codeprüfung fand fehlende Endpunkt-/Transformangaben im
  Breitenbericht. Mit zuerst fehlgeschlagenem Regressionstest ergänzt: Berichte
  enthalten nun Originalpunkte, transformierte Kandidatenpunkte, Bildhashes und
  die als Deklaration gekennzeichnete Ausrichtung. Kein behaupteter visueller Test.
- Echte CLI-Aufrufe der v2-/v4-Eingaben bestätigen die obigen Statuscodes.
- Offizieller `skill-creator/scripts/quick_validate.py`: `Skill is valid!`.
  Dafür PyYAML 6.0.3 in einer isolierten uv-Umgebung verwendet; keine Änderung
  der globalen Python-Installation oder Projektabhängigkeiten.
- 11 Skill-Textdateien als UTF-8 lesbar; sechs lokale Markdown-Verweise gültig;
  YAML-Kurzbeschreibung 56 Zeichen. Beide neuen Hilfen besitzen eine CLI-Hilfe.
- Projekt-Wahrheitsprüfer erneut bestanden. Dessen Silverfish-Ressourcenwerte
  sind ausdrücklich kein Nachweis für ein verbessertes Ozelot-Modell.

## Noch erforderlich

Eine neue, unabhängige Referenz mit sichtbaren Markierungen tatsächlich nachbauen,
mit gleichen Kameras vergleichen und vom Nutzer bewerten lassen. Erst daran lässt
sich feststellen, ob der verbesserte Ablauf auch bessere Modelle liefert. Bis
dahin bleibt der Skill experimentell; keine finale Textur-/Animationsfreigabe,
kein Runtime-Austausch und kein Commit, Push oder Release aus diesem Durchgang.
