# Changelog

Alle wichtigen Änderungen an Useless Mobs Reworked werden hier dokumentiert. Das Projekt verwendet Semantic Versioning, solange dies mit den Minecraft-/Forge-Kompatibilitätsgrenzen vereinbar ist.

## [Unreleased] – Survival-Update (Branch `feature/survival-update`)

Alle Details, Übersichten und offenen Punkte stehen in [docs/UMR_SURVIVAL_UPDATE.md](docs/UMR_SURVIVAL_UPDATE.md).

### Bossrituale
- **Gemeinsame Prüfung für alle sieben Beschwörungen:** Sie prüft Platz für die echte Hitbox und ob in 48 Blöcken schon ein Kampf läuft. Bei Ablehnung gibt es einen Grund auf Deutsch und Englisch, und nichts wird verbraucht. Zwei Spieler im selben Tick erzeugen genau einen Boss.
- **Ruf der Tiefe:** Er braucht jetzt 8 Blöcke tiefes, offenes Wasser rund um die Kalmar-Hitbox. Der leuchtende Ruf braucht zusätzlich Dunkelheit.
- **Silberfisch-Königin:** Sie gibt mindestens 9 Splitter, also einen Kristall. Ihre Brut gibt nur noch Chitin.

### Spawns
- **Blauer Schleim:** nur noch in Sumpf und Mangrovensumpf. Goldene Variante 12 % nahe Schleimhöhlen, geteilte Kinder würfeln nie neu.
- **Ender-Schleim:** bevorzugt an Void-Schreinen.
- **Frost-Stray und Eisbär:** passendere Biome.
- **Korallen-Ertrunkener:** wird einmal beim Spawn entschieden. 20 % an warmen Riffen, 8 % an Ozeanruinen, sonst nie.
- **Platzierungen:** Kalmare unter der Oberflächenschicht, Oktopus am Grund, Leuchtkalmar nur in Seen, Fledermaus-Kolonien in grossen Kammern, Netz-Spinnen an Spinnweben.
- **Korrumpierter Silberfisch:** Ein befallener Block ist ein Nest mit 3 bis 5 Tieren. Der erste Schlag auf einen Wirt warnt mit Klang und Staub.
- **Seelen-Endermilbe:** Der erste Gateway-Transfer bringt sicher eine, danach gelten 5 Minuten Abklingzeit pro Spieler.

### Drops und friedliche Quellen
- **Keine Doppel-Drops mehr** bei den UMR-Unterklassen.
- **Frost-Stray:** Jeder Spieler-Kill gibt einen Frostkern.
- **Bosshelfer:** Sie geben keine Items und keine XP mehr. Der Wurzelgeist hinterlässt ein kurzes Heilfeld.
- **Neue Quellen:**
  - Der Oktopus tauscht seinen getragenen Gegenstand gegen Fisch.
  - Axolotl-Zucht gibt Kiemen.
  - Eisbären verlieren einmal pro Tag eine Klaue.
  - Goldene Schleimbälle ergeben einen Schleimkern.
  - Der erste Blaue beziehungsweise goldene Ball schaltet das passende Rezept frei.
- **Wurfnetz:** Webdrüse plus Faden. Es fesselt kurz und kann nicht dauerhaft festhalten.
- **Riesentintenherz:** Es bringt dem Ortskompass auf Wunsch Walruinen bei.
- **Hinweise:** Der gebundene Ozelot zeigt den nächsten Lebenshain. Der Hilfsseelen-Allay zeigt seine Restzeit mit drei Partikelformen.

### Nachtrag 08.12.2026
- **Altäre:** Opfergaben werden sichtbar auf Altar und Braustand gelegt und lassen sich zurücknehmen. Der Naturkristall auf dem Braustand öffnet nicht mehr das Braumenü, ein echter Fehler.
- **Void Reaper:** 2 Sekunden Vorwarnung vor seinem Erscheinen; ein Ritual, das in der Zeit zerfällt, kostet nichts.
- **King Slime:** Das Schleim-Ereignis kündigt eine Herausforderung an. Nach einem verlorenen Kampf gibt es einmal die Beschwörung zurück.
- **Hexe:** Der Tod eines Hundes unterbricht ihren Zauber, höchstens alle 10 Sekunden. 2–3 Trugbilder zeigen ein Erkennungsmerkmal, und ein Treffer auf die echte Hexe öffnet ein Angriffsfenster. Der erste Sieg schaltet das Rezept des Lebenskristalls frei.
- **Leuchttrophäe:** Im Rahmen macht sie Wesen im Wasser sichtbar.
- **Spawn-Messung:** in 3 Seeds; danach sind die Spawn-Gewichte erhöht.
- **Waffen:**
  - Haltung in erster und dritter Person neu eingestellt;
  - eigene Schwünge für Sense und Kampfaxt, Armhaltung mit beiden Händen;
  - eigener Schwung- und Treffer-Sound für jede der 17 Waffen, auch für die fünf Sensen (Schleim, Glut, Leere, Sternenfunken, Holz und Laub, Flüstern; kein Metallklang);
  - Treffer-Partikel pro Set.

### Tests
- **Neue GameTests:**
  - `RitualGameTests`: 8 Tests, alle sieben Bosse über die echte Spieler-Benutzung.
  - `SurvivalRulesGameTests`: Spawnregeln, Drops, friedliche Quellen, Wurfnetz, Gateway-Abklingzeit, Kompass.

## [1.0.0] – Nachtrag 2026-12-06

### Ausbau des Hauptmods
- **Fortschrittsbaum «Useless Mobs Reworked»:** 16 eigene Fortschritte für die überarbeiteten Mobs und die Tiefsee. Dazu gehören Blauer und Goldener Schleim, Naturrelikte, die Bärenklaue, Frost-Stray, Verwurzelter Husk, Korallen-Ertrunkener, die Netz-Höhlenspinne, der Ruf der Tiefe, beide Riesenkalmare und «Herr der Tiefe» mit beiden Trophäen. Bisher hatten fast nur die Repath-Inhalte Fortschritte.
- **Riesentintenherz:** Bisher war der Bossdrop der Riesenkalmare ohne Nutzen. Jetzt ist es ein Relikt: Rechtsklick gibt 5 Minuten Meereskraft und Nachtsicht sowie 1 Minute Gunst des Delfins. Das Herz wird verbraucht, die Abklingzeit beträgt 60 s.
- **Herkunft und Nutzen:** 27 Materialien, Blöcke und Trophäen zeigen mit Shift, woher sie kommen und wofür sie gut sind, auch die bisher versteckten Rechtsklick-Fähigkeiten von Frostkern, Webdrüse und Korallenschuppe. JEI zeigt denselben Text als Info-Seite.
- **Überprüfung:** GameTests `wildsAdvancementsAreLoaded` und `theGiantInkHeartGivesALongDive`, Python-Test `test_item_hints_and_wilds.py`.

## [1.0.0] – Nachtrag 2026-12-05

### Waffen und Rüstung
- **Schwerter:** jedes Set mit eigener Form (Ranken-Dao, Sägerücken-Langschwert, Jian mit Schmetterlings-Parierstange, Flügel-Ritterschwert mit Sternknauf, Kristall-Claymore mit Radknauf). Massive extrudierte Silhouetten statt dünner Flächen, gestufte Spitzen, Materialmuster auf allen Flächen.
- **Sensen:** eigene Klinge, Zacken, Stab und Griff pro Set. Sith blutig und dunkel, Void mit Sternenfeld, Himmel mit Lichtstreifen, Leben mit Moos und Holz. Die Voidbound-Sense zeigt den echten End-Portal-Shader.
- **Rüstungen und Kronen:** neue Materialtexturen in doppelter Dichte. Gleich liegende Flächen (Flimmern) wurden entfernt.

### Effekte
- **Jian:** Seine Treffer wechseln zwischen Licht (heilt 1,5 Herzen) und Schatten (+4 Schaden, Schwäche II).
- **Behoben:** «Kein Rückstoss» der Schleimkern-Schwerter, Lücken in der Talisman-Wirkung, das Todesmal (markierte Feinde nehmen jetzt von jedem Angreifer mehr Schaden), falsche Tooltips.
- Alle Effekte von Waffen, Rüstungen, Kronen, Talismanen und Tränken sind mit GameTests belegt.

### Bosse und Pfade
- **Jeder Boss** ist beschwörbar. Neu: **Ruf der Tiefe** und **Leuchtender Ruf der Tiefe** für die Riesenkalmare, die **Silverfish Queen** mit dem Verderbten Köder.
- **UMR Repath** ist in neuen Welten jetzt standardmässig aktiv. In alten Welten: `/datapack enable "usless_mobs_repath"`.
- **Die Balance-Vorlage** droppt auf jeder Schwierigkeit und lässt sich verdoppeln. Verderbte Splitter droppen mit 12 %.
- **Lebenshain:** wird jetzt zuverlässig generiert. Der **Himmelsturm** ist häufiger.
- **Orts-Kompass:** zeigt zum nächsten Pfad-Ort.
- **Pfad-Erfolge:** jeder Pfad hat eigene Advancements.
- **Überprüfung:** Jeder Pfad läuft als GameTest vom ersten Material bis zum kompletten True-Set und zur Pfadkrone durch.
- **Übersicht:** `docs/UMR_PFADE_UEBERSICHT.md`.

### Werkzeuge
- **Arsenal:** 3D-Viewer für alle Waffen, Werkzeuge, Rüstungen und Blöcke mit echten Spielwerten (`Modelle/Blockbench/arsenal/`).
- **Weitere Hilfen:** `ItemStatsGameTests` gibt die Werte aus dem laufenden Spiel aus, dazu ein Bosskampf-QA mit voller KI und Prüfer für überlappende Geometrie.

## [1.0.0] – 2026-11-30

Erste spielbare Version von **UMR (Kern)**. Die Bosse, die drei Wege und die Pfad-Ausrüstung stecken im eingebauten Datenpaket **UMR Repath**. Es war in dieser Fassung standardmässig aus (seit dem Nachtrag vom 05.12.2026 ist es in neuen Welten an). Ohne Repath erscheinen dessen Gegenstände weder als Beute noch in den Kreativ-Tabs.

### Überarbeitete Mobs

Jeder Mob hat ein eigenes Blockbench-Modell mit Animationen, eigene Sounds und Untertitel auf Deutsch und Englisch.

- **Blauer Schleim:** springt Gegner an und hat mehr Leben und Schaden. Er lebt in Sumpf, Mangrovensumpf, Dschungel und Pilzinsel. Selten erscheint er als **Goldener Schleim** (6 %), dazu gibt es den **Sternenschleim**. Beute: Blauer und Goldener Schleimball, Schleimkern.
- **Ender-Schleim:** lebt im End und lässt Void-Schleimbälle und Enderperlen fallen.
- **Korrumpierter Silberfisch:** versteckt sich in befallenem Gestein und ruft mit dem Schwarmruf weitere Silberfische. Beute: Korrumpiertes Chitin, Silberstaub, befallene Steinfragmente.
- **Seelen-Endermilbe:** erscheint, wenn man im End eine Enderperle durch ein Gateway wirft.
- **Frost-Stray:** schiesst Eispfeile, die einfrieren und stark verlangsamen. Er lebt in verschneiten Biomen und taucht auch bei Überfällen auf. Beute: Frostkern, Eispfeile.
- **Netz-Höhlenspinne:** fesselt mit dem Netzschuss. Sie lebt in Tropfstein- und üppigen Höhlen. Beute: Webdrüse, lebendes Gewebe.
- **Korallen-Ertrunkener:** schleudert Wassergeschosse («Wasserbändigen»). Etwa jeder achte Ertrunkene im Wasser wird zu einem Korallen-Ertrunkenen. Beute: Korallenschuppen.
- **Verwurzelter Husk:** schlägt mit der Axt zu wie ein Holzfäller und lebt in der Wüste.
- **Lebende Fledermaus (Schattenmaus):** hat einen giftigen Biss und lebt in Höhlen. Beute: Fledermausflügel, Schattenzahn.
- **Lebender Eisbär:** greift im Sprint an. Er lebt in Schneeebenen, Eiszapfen-Gebieten und vereisten Ozeanen. Beute: Bärenklaue und selten die Bärenklauen-Halskette, mit eigenem Curios-Slot.
- **Lebender Ozelot (Raubkatze):** Einen Ozelot wirbt man mit Kabeljau oder Lachs an. Danach jagt er Monster, die einen angreifen oder die man selbst angreift.
- **Hilfsseelen-Allay:** Ein Allay wird mit dem Seelen-Amethyst zum Begleiter. Er deckt Gefahren auf, schirmt ab, heilt und schenkt Hilfsseelen.
- **Lebender Kalmar, Lebender Leuchtkalmar, Oktopus, Lebender Axolotl:**
  - Der Kalmar beisst und stösst Tinte aus. Der Leuchtkalmar blitzt grell auf und beschenkt einen, wenn man ihn mit Leuchttintenbeuteln füttert.
  - Der Oktopus tarnt sich in der Farbe des Bodens und packt Gegenstände.
  - Der Axolotl greift mit dem Blasenstoss an.
  - Beute: Tentakel, Leuchtfackel, Axolotl-Kiemen.

Die normalen Vanilla-Tintenfische, Leuchttintenfische, Eisbären, Axolotl und Ertrunkenen haben ebenfalls einfache neue Fähigkeiten und Drops.

### Deep Ocean

- Zwei neue Biome fügen sich über TerraBlender in die normale Oberwelt ein: **Deep Ocean** und die **Grosse Unterwasserhöhle**.
- **Walruinen** mit dem **Riesenkalmar** als Wächter. Er packt nur mit freier Sicht zu und rammt nur bei Kontakt. Beute: Riesentintenherz, Drucktintenbeutel, Trophäe.
- **Versunkene Knochenruinen** mit Fischskeletten, Truhen und Archäologie-Beute.
- **Leviathan-Gräber** in der Grossen Unterwasserhöhle.
- Der **Riesen-Leuchtkalmar** lebt in der Tiefsee und in der Grossen Unterwasserhöhle. Er hat pulsierende Leuchtorgane und einen grellen Leuchtblitz. Beute: Trophäe, Riesentintenherz, Leuchtfackeln.

### Gegenstände und Blöcke

- **Blöcke:** Blauer und Goldener Schleimblock.
- **Werkzeuge:**
  - Schleim-Kompass, der Slime-Chunks findet.
  - Leuchtköder-Angel, die nahe am Wasser Glück gibt.
  - Silberfackel, Silberstaub-Bombe und Befallener Köder für die Silberfisch-Jagd.
- **Verbrauchsgegenstände:**
  - Axolotl-Kiemen geben Wasseratmung, Delfin-Tempo und etwas Heilung.
  - Fledermausflügel geben langsamen Fall und Nachtsicht.
  - Der Schattenzahn macht kurz unsichtbar.
  - Die Leuchtfackel markiert Angreifer.
- **Kampf:** Eispfeil und Bärenklauen-Halskette mit Berserker-Effekt unter 30 % Leben.
- **Kreativ-Tabs:** drei Tabs nach Inhalt: «Blöcke & Items», «Kampf & Ausrüstung», «Mobs & Bosse».

### Behoben für 1.0.0

- Die überarbeiteten Mobs erscheinen jetzt natürlich in ihren Biomen. Vorher kamen Lebender Kalmar, Leuchtkalmar, Axolotl, Eisbär, Fledermaus, Oktopus, Frost-Stray, Netz-Höhlenspinne, Verwurzelter Husk und Ender-Schleim nur über Spawn-Eier ins Spiel.
- Ohne UMR Repath fallen keine Repath-Gegenstände mehr als Beute. Das betraf zum Beispiel den Naturkristall von Tintenfischen, Fledermäusen und Eisbären.
- Ohne UMR Repath zeigen die Kreativ-Tabs keine Repath-Gegenstände mehr.
- Die Rezepte für Korrumpierten Kristall, Kristall-Beinschutz und Korruptions-Resonator gehören jetzt zu UMR Repath.
- Die Bärenklauen-Halskette braucht statt des Naturkristalls (Repath) jetzt einen Frostkern.
- Deutsche Texte: Umschreibungen wie «fuer» und «Staerke» sind durch echte Umlaute ersetzt.

### Technisch

- Entwicklungs-Prüftreiber sind in der veröffentlichten JAR wirkungslos. Dazu gehören `BlockbenchMobQa`, `BlockbenchItemQa`, `WorldgenStructureQa`, `BackgroundVisualQa`, `UmrUiQa` und der neue `ReleaseAuditQa`.
- Die JAR-Prüfung `tools/verify_release_jar.py` folgt jetzt der Blockbench-Laufzeit statt der entfernten Tripo-Meshes.

Die folgenden Abschnitte sammeln die technischen Vorarbeiten seit 1.0.0-alpha.2. Einiges davon ist durch spätere Umbauten überholt, zum Beispiel die Tripo-Meshes, die durch Blockbench-Modelle ersetzt wurden.

### Fixed

- Dependabot no longer proposes isolated Gradle or ForgeGradle major upgrades that cannot build together; compatible minor, patch, and security updates remain enabled.
- GitHub Actions cancels superseded builds for the same branch or pull request instead of producing multiple obsolete 276 MB artifacts in parallel.

### Changed

- Acht übergrosse Tripo-Laufzeitmeshes UV-erhaltend auf Silverfish-nahe 84’682–102’845 Dreiecke optimiert; die 14 aktiven Exact-Meshes sinken zusammen von 6’228’107 auf 1’362’210 Dreiecke, während die vollständigen GLB-Quellen und 4K-Texturen erhalten bleiben.
- Client-Renderer, Modell-Layer, Tastenbelegung und Item-Properties aus dem gemeinsamen Mod-Einstiegspunkt in eine strikt clientseitige Eventklasse ausgelagert
- Entity-Attribute und Spawnplatzierungen aus dem Mod-Einstiegspunkt in eine gemeinsame Mod-Eventklasse ausgelagert
- Braurezepte in eine eigene Registry-Hilfsklasse ausgelagert
- Inhalte der Vanilla-Creative-Tabs in eine eigene Mod-Eventklasse ausgelagert
- GitHub Actions auf Node-24-basierte Versionen aktualisiert

### Added

- monatliche Dependabot-Prüfungen für Gradle und GitHub Actions
- Regressionstest gegen versehentliche Client-Klassenverknüpfungen im Dedicated-Server-Einstiegspunkt

## [1.0.0-alpha.2] – 2026-08-24

### Changed

- sichtbaren Modnamen, Autoren und Lizenzmetadaten vereinheitlicht
- Dependency-Versionen in gradle.properties zentralisiert
- zeitabhängigen Manifest-Eintrag für besser reproduzierbare Builds entfernt

### Fixed

- Backup-Datei aus dem produktiven Java-Quellbaum entfernt
- UTF-8-Verarbeitung für expandierte Mod-Ressourcen festgelegt
- Netzwerkpakete auf ihre erlaubte Richtung begrenzt und clientseitige Death-Mark-Werte validiert

## [1.0.0-alpha.1] – 2026-08-24

### Added

- dedizierte UMR-Entitäten, Bosskampfsysteme und Progression
- Corrupted Silverfish mit GeckoLib-Rig und exaktem 4K-Laufzeit-Mesh
- Exact-Mesh-Pipeline für zahlreiche Tripo-Modelle
- eigene Modelle, Texturen, Sounds, Effekte, Spawn-Eier und Hitboxverträge
- Python-Regressionsprüfungen und vollständiger Forge-Build

### Known issues

- Alpha-Stand: abschliessende visuelle QA und Balancing bleiben vor einem stabilen Release erforderlich

[1.0.0]: https://github.com/AleksZyro/UMR-Useless-mobs-reworked-Mod/compare/v1.0.0-alpha.2...v1.0.0
[1.0.0-alpha.2]: https://github.com/AleksZyro/UMR-Useless-mobs-reworked-Mod/compare/v1.0.0-alpha.1...v1.0.0-alpha.2
[1.0.0-alpha.1]: https://github.com/AleksZyro/UMR-Useless-mobs-reworked-Mod/releases/tag/v1.0.0-alpha.1
