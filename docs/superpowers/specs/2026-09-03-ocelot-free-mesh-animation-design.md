# Ozelot: kostenloser lokaler Polygonmodell- und Animationspilot

## Auftrag und Freigabestand

Andrin hat am 3. September 2026 die vorgeschlagene Richtung bestätigt:
GeckoLib darf ersetzt werden; die Umsetzung soll kostenlos und animiert sein.
Diese Spezifikation konkretisiert den Auftrag für genau ein Ozelot.
Schriftliche Spezifikation durch Andrins anschliessendes «ok» freigegeben.
Umsetzung beginnt mit der lokalen Werkzeug-/Exportprobe. Noch kein neues
Ozelot-Modell und kein Rendererwechsel erfolgt.

## Kosten, Schutz und Abgrenzung

- Ausschliesslich lokal ausführbare kostenlose Werkzeuge. Kein Tripo-Abo,
  Cloud-GPU, API-Key, kostenpflichtiges Plugin oder neue Bildgenerierung.
  Dies verspricht keine Änderung der Kosten des bestehenden Codex-Kontos.
- Blender als Autorenwerkzeug; zuerst vorhandene Installation suchen und
  prüfen. Falls nötig offizielle portable Windows-Ausgabe im Projektwerkzeug-
  Verzeichnis beziehen, Herkunft/Prüfsumme/Lizenz vor Ausführung prüfen.
  Keine Systemrichtlinie ändern; Berechtigungssperren nicht umgehen.
- Kein Fensterfokus, keine Tastatur-/Zwischenablageautomatisierung. Lokale
  Hintergrundrenders und Dateien sind die erste Reviewoberfläche.
- Bestehende Spielressourcen, Welten, handgemalte Texturen, Modelle, offene
  Editorprojekte und uncommittete Arbeit erhalten. Kandidaten separat ablegen.
- Kein Commit fremder Änderungen, kein Push und kein Release. Kein Wechsel
  des gesamten Mod-Loaders und kein Neubau anderer Mobs oder des Endgames.

## Geprüfter Ausgangspunkt

- Kanonischer Worktree: `slime/.worktrees/corrupted-silverfish-v3`, Branch
  `feature/corrupted-silverfish-v3`; Projekt-Wahrheitscheck erfolgreich.
- `AGENTS.md`, lokaler Truth-Skill und `UMR_ACTIVE_PROJECT_STATE.md`
  vollständig gelesen. Historische Freigaben widerlegen die neueren
  visuellen Ablehnungen nicht.
- `gradle.properties`: Minecraft 1.20.1, Forge 47.4.16.
- Blender bisher weder im PATH noch unter den geprüften Standardpfaden
  gefunden. Das ist keine vollständige Installationsinventur.
- Referenz tatsächlich angesehen:
  `C:/Users/Andrin/AppData/Local/Temp/codex-clipboard-05714308-4553-432f-9e30-9a2e62261e3a.png`.
  SHA-256 `2d70b339938272b3a1f335fead9e54a7d06786ecbfce037daaa4039e86ced371`.
- Letzter verworfener Vergleich tatsächlich angesehen:
  `Modelle/Exports/ocelot_profile_trial_20260903_122431_528915/after-three-quarter.png`.
  SHA-256 `8eb16f99e6a6c10cdd152c96f4e14252ef36cf25ab64aa58cadf5b9109035838`.

## Architekturentscheidung

Gewählt: referenzgeführtes freies Polygonmodell in Blender, GLB als gemeinsame
Geometrie-/Material-/Animationsquelle. Der Minecraft-Anschluss erhält einen
isolierten Prüfpfad. Kein Umweg zurück zu einer reinen Cuboid-Approximation.

Alternative Tripo entfällt wegen des kostenlosen lokalen Auftrags. TRELLIS.2
ist keine verpflichtende Abhängigkeit: hoher Hardwarebedarf und keine
nachgewiesene Formtreue an dieser Vorlage. Fertige glTF-Mods werden nicht als
kompatibel angenommen; insbesondere ist ein Fabric-Loader kein Forge-Drop-in.

Vor einer grossen Modellarbeit muss eine kleine technische GLB-Probe den
Export/Reimport von Polygonformen, Textur und einem starr animierten Teil
belegen. Sie ist kein Ozelot und kein Qualitätsnachweis.

Für den Spielanschluss ist ein kleiner eigener GLB-Subset-Pfad vorgesehen:
indizierte Dreiecke, UVs, PNG-Albedo, benannte Transformknoten und gebackene
Translation-/Quaternion-Rotationstracks. Keine Vertexverformung, Morph-Targets,
PBR-Pflicht oder nichtuniformen animierten Skalierungen im ersten Pilot.
Unsupported Features, ungültige Indizes, Zyklen, externe Pfadtraversierung und
nichtendliche Werte müssen verständlich scheitern statt still zu verschwinden.
Im expliziten Prüfmodus ist der Lauf bei Importfehlern fehlgeschlagen; der
normale Spielrenderer bleibt unangetastet und wird nicht als Pilot ausgegeben.

## Formrekonstruktion

Die freigegebene Dreiviertelansicht ist die Hauptreferenz. Rückseite und
verdeckte Flächen sind ausdrücklich Modellannahmen, keine 1:1-Rekonstruktion.
Keine zehn unabhängig erfundenen KI-Ansichten als Geometriewahrheit benutzen.

Vor dem Bau sichtbare Landmarken und Konturen im Originalbild markieren:
Nase, Schädel, Ohren, Rücken, Schulter, Brust, Bauch, Hüfte, Beinknicke,
Pfotenauflagen, Schwanzwurzel und -spitze. Messunsicherheit dokumentieren.
Kamera und Referenzpose von Ruhepose und Anatomie trennen. Kein anisotropes
Strecken der Vergleichsbilder; Aufnahme komplett rahmen.

| Region | Sichtbarer Fehler des letzten Kandidaten | Neue Konstruktion |
| --- | --- | --- |
| Brust/Schulter | aufgesetzte rechteckige Platten | gemeinsam abgestimmte Querschnitte; schräge, geformte Muskelmasse |
| Bauch/Rücken | gleichförmiger Kasten | abgestufte Querschnitte für Brust, Taille, Becken und Rückenlinie |
| Beine/Pfoten | dünne Stäbe, abrupte Übergänge | eigene Vorder-/Hinterbeinanatomie, modellierter Knick, breite niedrige Pfoten |
| Kopf/Ohren | blockiger Schädel, wenig Tiefe | getrennte Stirn, Wangen, Schnauzenkontur und flache Ohrmuscheln |
| Schwanz | eckige grobe Richtungswechsel | mehrere geschlossene, abgestimmte und verjüngte Segmente |

Geometrie bleibt bewusst kantig/polygonal im Stil der Vorlage. Nicht alles
rund glätten und nicht für jede Region dieselbe abgeschrägte Box verwenden.
Zuerst graue Formansichten inklusive Nahaufnahmen; endgültige Fell-UVs und
Produktionsanimationen erst nach der Formfreigabe.

## Rig und verbindlicher Animationsumfang

Vollständige geschlossene Teile mit jeweils genau einem Transformknoten:
Rumpf/Becken, Brust, Hals, Kopf, Kiefer, linkes/rechtes Ohr, vier unabhängige
anatomische Beinketten mit separaten Pfoten und segmentierter Schwanz.
Gelenke innerhalb verdeckter Überlappungen; keine offenen Luftschnitte,
abgetrennten Zehen oder willkürlichen XYZ-Schwellwert-Zuweisungen.

Blender-Z-up, GLB-Y-up, Modellvorderseite und Minecraft-Achsen werden im
Exportvertrag explizit dokumentiert und mit asymmetrischer Testgeometrie
geprüft. Ursprung/Bodenkontakt und einheitliche Modellskalierung gelten für
Geometrie, Gelenke, Animationen und später Hitboxen gemeinsam.

Geplante echte Clips, nicht nur Standbilder:

- `idle`: dezente Körperbewegung, Kopf, Ohren und Schwanz; keine Skalierungsatmung.
- `walk_start`, `walk`, `walk_stop`: vierbeiniger Gang mit stabilen
  Stützphasen, freiem Pfotenhub und sanften Übergängen; kein Rückwärtslaufen.
- `bite`: Vorstoss, Kieferöffnung, Kontakt und Rückkehr.
- `scratch`: Abstützen auf Hinterbeinen und alternierende Vorderpfotenschläge.
- `hurt`: kurze Trefferreaktion ohne Auseinanderziehen.
- `death`: seitliches Absinken mit vollständiger Endpose, keine sofortige Loop-Rückkehr.

Für die spätere Gameplayanbindung bestehende Serverzustände und Kontaktzeiten
erneut aus dem Quellcode übernehmen; keinen zweiten Schadensablauf erfinden.
Abbruch, Zielverlust, Wiederholung und Start-/Stop-Übergänge getrennt testen.
Die Animationen müssen aus derselben GLB-Quelle in Vorschau und Spiel laufen;
keine nur ähnlich nachprogrammierten Java-Sinusbewegungen als Exporttreue verkaufen.

## Materialien und Leistung

Bestehende Fellquellen bleiben unverändert. Nach Formabnahme passende UV-Inseln
mit gleichmässiger Texeldichte, gezielten Rosetten, heller Schnauze/Bauch und
Schwanzringen erzeugen. Zunächst UV-Schachbrett prüfen. Kein komplettes bereits
beleuchtetes Konzeptbild als fertige Albedo auf die Figur projizieren.

Performance ist ein eigener Nachweis: gemeinsame gecachte Geometrie,
Pufferwiederverwendung, keine Meshrekonstruktion pro Bild, Culling und später
gemessene Distanzstufen. Keine FPS-Versprechen aufgrund niedriger Polygonzahlen.
Repräsentative Vergleichsszenen mit einem und mehreren Tieren, gleicher
Auflösung/Kamera/Hardware/Bewegung und Frametime-Messungen vor der Übernahme.

## Prüf- und Lieferreihenfolge

1. Kostenlose lokale Toolchain plus asymmetrische GLB-Exportprobe.
2. Separates Ozelot-Formmodell; echte Vorder-/Seiten-/Rück-/Dreiviertelrenders,
   Referenzüberlagerung und ehrliches Fehlerprotokoll. Nutzer-Formabnahme.
3. UVs/Material, Rig-Sweeps und sämtliche genannten Clips; tatsächliche Videos
   oder animierte Vorschau, nicht lediglich ein Kontaktbogen.
4. Isolierter Forge-Prüfrenderer: GLB und Clips laden; Kopfbewegung,
   Pfotenanschlüsse, Vorwärtsbewegung, Bodenkontakt, Schadenzeitpunkte,
   Hitbox/Culling und Ressourcen-Reload im echten Hintergrundclient prüfen.
5. Leistung vergleichen. Erst nach visueller und technischer Abnahme über
   dauerhafte Ozelot-Übernahme entscheiden; übrige Mobs behalten GeckoLib.

Pro Phase `.blend`, GLB, zugehörige Textur, Quellhashes, Prüfprotokoll und
echte Bilder/Clips getrennt archivieren. Fehlgeschlagene Kandidaten erhalten.
Strukturtests, Sichtprüfung, Nutzerfreigabe und Spieltest sind getrennte
Statusfelder. Wenn nach zwei Formkorrekturen derselbe Hauptfehler bleibt,
Konstruktion neu beurteilen und die Grenze offen melden, nicht weiter freigeben.

## Selbstprüfung dieser Spezifikation

- Umfang: ein animierter Ozelot-Pilot, keine gesamte Modmigration.
- Kostenlosigkeit und Fokus-/Dateischutz ausdrücklich festgelegt.
- Keine automatische Formtreue, Kompatibilität oder Bildrate versprochen.
- Neue Polygonkonstruktion statt Wiederholung des abgelehnten Kastenrezepts.
- Animationen und Minecraft-Anschluss enthalten, aber keine verfrühte
  Produktionsänderung vor Form-/Animations-/Laufzeitabnahme.
- Installationsinventur, Exportprobe, Modell und alle neuen Clips noch offen.

## Technische Quellen aus der vorangegangenen Recherche

- Blender glTF: https://docs.blender.org/manual/en/5.0/addons/import_export/scene_gltf2.html
- glTF 2.0: https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html
- Vergleich, keine gewählte Abhängigkeit: https://modrinth.com/mod/customgltf
- Vergleich, keine Installation: https://github.com/microsoft/TRELLIS.2

Diese Links belegen Format-/Werkzeugmöglichkeiten, keinen bestandenen lokalen
Export oder eine bereits erreichte Bildtreue.
