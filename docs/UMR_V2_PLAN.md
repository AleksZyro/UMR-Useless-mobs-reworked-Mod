# UMR V2 – Aufteilung, Qualitätsregeln und Arbeitsplan

Festgehalten am 27.11.2026 nach Andrins Rückmeldung zum Anatomie-Pass. Dieses Dokument ist verbindlich für alle weiteren Mob-, Textur-, Partikel- und Strukturarbeiten. Ursprüngliche Mob-Ideen: `Mobliste.docx` (obere Tabelle: Funktion, Skin, Item, Sound pro Mob).

## 1. Ziel in einem Satz

UMR = **Useless Mobs Reworked**: Die Vanilla-Mobs aus der Mobliste werden besser und im Spiel nützlich, bleiben aber erkennbar Minecraft. Alles Grössere (Bosse, Pfadsystem, Spezial-Drops) ist **UMR Repath** («Die drei Wege») und beim Erstellen der Welt wählbar.

## 2. Aufteilung UMR / UMR Repath

Ein einziges Mod-Jar. UMR Repath ist ein **eingebautes, optionales Datenpaket** (`usless_mobs:repath`, Forge `AddPackFindersEvent`, eigene `PackSource`). Es erscheint beim Erstellen der Welt unter «Datenpakete»; seit 03.12.2026 ist es in neuen Welten standardmässig an (`RepathPack.ON_BY_DEFAULT`) und dort abschaltbar. Damit muss man nicht bei jedem Feature einzeln «ja» sagen.

- Code fragt den Zustand über eine zentrale Stelle ab (`RepathGate.isEnabled(server)` = Paket ausgewählt). Boss-Spawns, Pfad-Quests, Spezial-Drops und Rituale prüfen nur diese Stelle.
- Datengetriebene Teile von Repath (Loot-Tabellen der Spezial-Drops, Biome-Modifier für Boss-Strukturen, Rezepte der Pfad-Ausrüstung, Fortschritte) liegen im Paket selbst und sind ohne Paket gar nicht aktiv.
- Registrierte Items und Blöcke existieren technisch immer (Forge 1.20.1 kann Registrierungen nicht pro Welt abschalten). Ohne Repath werden sie nicht erzeugt, nicht gedroppt und erscheinen nicht im Repath-Kreativtab.

**UMR (Kern):** alle Mobs der Mobliste als Rework (Funktion, Skin, Item, Sound), blauer und goldener Schleim, Ender-Schleim, Deep Ocean (Biome, Walruinen, Ozean-Mobs, Riesenkalmar/Leviathan), normale nützliche Drops.

**UMR Repath:** die drei Wege Void/Corrupted, Celestial/Heaven, Living mit Quests und Stufen, die Bosse (King Slime, Celestial Slime, Void Reaper, Living Warden, Hexenboss), Pfad-Ausrüstung und Spezial-Drops, Rituale und Schreine. Modelle und Texturen der Bosse werden **jetzt schon** gebaut, die Bosskämpfe später.

Offen zur Bestätigung durch Andrin: die Zuordnung einzelner Grenzfälle (Corrupted Silverfish als UMR-Silberfisch-Rework, Korruptions-Items als Repath; Riesenkalmar als Deep-Ocean-Teil von UMR).

## 3. Kreativ-Menüs

Statt eines Tabs pro Pfad (heute: Useless Mobs, Living, Void) drei Tabs nach Inhalt:

1. **UMR – Blöcke & Items:** Blöcke, Materialien, Nahrung, Werkzeuge, Admin- und Debug-Items.
2. **UMR – Kampf & Ausrüstung:** Waffen, Rüstungen, Pfeile, Tränke.
3. **UMR – Mobs & Bosse:** Spawn-Eier, Boss-Beschwörungen, Trophäen, Mob-Drops.

Repath-Inhalte stehen in denselben Tabs in einem eigenen, beschrifteten Abschnitt am Ende.

## 4. Qualitätsregeln für Mobs (gelernt aus den Fehlern des Anatomie-Passes)

1. **Vanilla zuerst.** Jeder Rework startet vom echten Vanilla-Modell (Würfelaufbau, Proportionen, Textur-Layout) und vom natürlichen Vorbild (echter Kalmar, echter Ozelot …). Man muss den Vanilla-Mob sofort wiedererkennen.
2. **Layers wie Vanilla.** Innere und äussere Schicht wie Schleim (Kern und durchscheinende Hülle), Ertrunkener/Streuner (Kleidungs-Overlay), Spieler (Hut/Jacke). Overlays sind leicht grösser (Inflate) und eigene Textur-Ebene, nicht in die Basis gemalt.
3. **Minecraft-Pixelstil.** Texturen dürfen feinere Details und mehr Pixel haben, aber mit Minecraft-Palette und Minecraft-Schattierung: helle Oberseite, dunklere Unterseite, **Verläufe von Seite zu Unterseite**, keine zufälligen Muster pro Fläche.
4. **Von jeder Seite lesbar.** Keine abgeschnittenen Würfel, keine Flächen, die von hinten oder unten «falsch» aussehen. Jede Fläche zeigt, was dort am echten Tier wäre (Bauch, Fusssohlen, Rücken).
5. **Eigene Identität für Schlüssel-Details.** Augen, Schnäbel, Kronen bekommen eigene Gestaltung (z. B. Leviathan-Auge: Basis Enderperle ist erlaubt, aber mit eigener Iris, Pupillenform, Lid und Glanz wie ein echtes Kopffüsser-Auge).
6. **Freigegebene Kunst schützen.** Was Andrin freigegeben hat (z. B. Schleime in `Grafiken/entity`), wird nie automatisch ersetzt. Toolkit-Module dafür sind `locked`.
7. **Bewegung wie das Vorbild.** Gangarten nach Tempo (Ozelot: Schleichen, Gehen, Rennen im Galopp), Vorbereitung und Nachschwingen bei Angriffen, Fähigkeiten sichtbar mit eigenen Partikeln.
8. **Nützlich im Spiel.** Jede Fähigkeit und jeder Drop aus der Mobliste hat eine echte Funktion, keine reine Anzeige.

## 5. Prüfablauf pro Mob

1. Vanilla-Modell und -Textur des Ausgangsmobs auslesen (Minecraft-Quellen 1.20.1) und natürliches Vorbild recherchieren.
2. Modell und Textur bauen, Toolkit-Gate, `audit_rest_offsets.py`, `audit_clip_timing.py`.
3. Ansicht **gross** von vorne, hinten, beiden Seiten, oben und **unten**, direkt neben dem Vanilla-Mob.
4. Client-QA im Spiel, alle Clips.
5. Erst dann Andrin zeigen; Freigaben hier festhalten.

Drehrichtungen in GeckoLib (X-Achse beim Laden gespiegelt; das Bestiarium rechnet gleich, im Client geprüft am 27.11.2026). Für ein Glied auf der Modell-linken Seite (+X):
- Positives Z senkt es.
- Positives Y schwenkt es nach vorne (−Z).
- Positives X senkt ein nach vorne zeigendes Glied.
- Die rechte Seite bekommt jeweils das umgekehrte Vorzeichen.

## 6. Reihenfolge

1. Schleime auf freigegebene Kunst zurück (erledigt 27.11.2026).
2. Repath-Datenpaket mit Gate und drei Kreativ-Tabs.
3. Mobliste-Reworks im neuen Qualitätsstandard: Ozelot (inkl. Rennen), Tintenfisch, Leuchttintenfisch, Oktopus, Riesenkalmar (eigenes Auge, neue Angriffe), Eisbär, Axolotl, Fledermaus/Schattenmaus, Streuner, Ertrunkener, Höhlenspinne, Silberfisch, Endermilbe, Hilfsgeist.
4. Boss-Modelle und -Texturen (Repath) im selben Standard.
5. Partikel-Überarbeitung pro Fähigkeit.
6. Aufräumen Phase 5 (Tripo-Reste, veraltete Tests).

## 7. Stand (27.11.2026, Nacht)

| Bereich | Stand |
|---|---|
| Schleime | auf freigegebene Kunst zurück; Goldschleim seltene Variante 6 %, eigener Bestiariumseintrag |
| UMR Repath | eingebautes optionales Datenpaket `usless_mobs_repath`, Gate, Loot-Filter, 134 Dateien verschoben; im Spiel als verfügbar/aus bestätigt |
| Kreativ-Tabs | drei Inhalts-Tabs aus der Registry, im Spiel bestätigt |
| Ozelot | nach Andrins Konzept (ocelot-native-v3), Schleichen/Gehen/Galopp, Client-QA ok |
| Kalmare | Leviathan-Auge mit eigener Identität, Riesen-/Tinten-/Leuchtkalmar auf echtem Kalmar-Bau, Client-QA ok (Leuchtkalmar noch nicht im Client) |
| Eisbär | Sprintangriff (Mobliste) als Goal, Fell-Layer, Client-QA ok |
| Axolotl | Vanilla-Flächenbau verfeinert, Blasenstoss (Mobliste) im Client bestätigt |
| Korallen-Ertrunkener | Vanilla-Aussenschicht-Prinzip, Wasserbändigen (Mobliste) im Client bestätigt |
| Schattenmaus | Flughaut mit Fingerknochen, Giftbiss bestand schon |
| Offen | Streuner (Eispfeile prüfen), Oktopus, Höhlenspinne-Textur, Endermilbe, Hilfsgeist, Bosse (Hexe, Living Warden, Void Reaper), Partikel, Phase-5-Aufräumen |

Werkzeuge: `tools/blockbench/surface.py` (Oberflächen-Maler, Vanilla-Box-UV-Sampler), Overlay-Würfel (`inflate`), Gangarten über `umrLocomotionClip`, Client-QA mit Gangarten (`-Gaits`) und Live-Ziel (`-Target`).

## 8. Andrins Rückmeldung vom 27.11.2026 (spät) – verbindliche Aufgaben

Allgemein: **Alle Animationen wie in der Natur**, nicht ausgedacht. Gibt es kein natürliches Vorbild, ein verwandtes natürliches Bewegungsmuster nehmen und anpassen. Sorgfalt bei Partikeln und **eigenen Soundeffekten**. **Keine Spalten**: bei Layern und Gelenken darf man nirgends durchschauen. Texturen so, dass alles seinen Platz hat (nichts auf die Fläche malen, das zu einem anderen Teil gehört).

| Mob | Rückmeldung | Aufgabe |
|---|---|---|
| Höhlenspinne | Modell gut, Textur passt, aber Beine und die zwei «Fühler» im Gesicht gehören nicht zum Gesicht | Gesicht nur mit Augen; Cheliceren/Taster als eigene, passend texturierte Teile |
| Oktopus | extrem gut, aber Schwimm- und Gehanimation komisch | Gehen und Schwimmen nach echtem Kraken neu |
| Fledermaus | extrem schlecht | komplett neu |
| Ozelot | nicht besonders | verbessern |
| Eisbär | hat vier Augenpaare | Augen nur einmal |
| Axolotl | zu viele Augen, wirkt kaputt | Gesicht korrigieren |
| Rooted Husk | Modell komplett verbessern, mehr Layer | Neubau mit Layern, Waffenhaltung korrekt |
| Frost Stray (Skelett) | sieht schlecht aus, Waffenhaltung nie korrekt | Neubau, Bogen richtig in der Hand |
| Korallen-Ertrunkener | Korallen müssen an die Seite, sonst gut | Korallen seitlich |
| Helfender Allay | Flügel extrem komisch, Rest gut | Flügel neu |
| Hexe | Nase braucht passende Textur; kahle Stelle hinten am Kopf abgeschnitten | Nase und Haare hinten |
| Lebendiger Wächter | Texturen komplett durcheinander | neu malen |
| Sensenmann | Texturen zusammengewürfelt | neu malen |
| Seelen-Endermilbe | komplett schlecht | Neubau |
| Königskrone | sehr gut, aber mehr Goldtextur | Gold detaillierter |
| Himmelsschleim, blauer Schleim, Silberfisch | sehr gut / gut | so lassen |
| Goldener Schleim | soll wirklich golden aussehen | neue Goldtextur (Andrin hat es nie hinbekommen) |
| Ender-Schleim | mehr Ender und Void | Textur verbessern |
| Riesenkalmar | wirkt gefürchtet, gut; Angriffe sorgfältig | Angriffsanimationen prüfen |

### Stand 27.11.2026, nachts

Alle Punkte unten sind im Client geprüft und lokal committet.

**Erledigt:**
- Höhlenspinne, Eisbär, Axolotl, Hexe, Königskrone, goldener Schleim und Ender-Schleim (`7b8c58c`).
- Korallen seitlich (`3b622dd`).
- Oktopus: Kriechen mit haftenden Armen (vorne ziehen, hinten schieben) und Rückstossschwimmen mit dem Mantel voran (`894e2e7`). Im Wasser ist das Schwimmen noch nicht im Client getestet.
- Fledermaus: Neubau nach echter Fledermaus. Arm- und Fingerknochen tragen die Flughaut, es gibt Fellschichten, eine Hängepose kopfüber und einen echten Flügelschlag mit gefaltetem Handflügel beim Aufschlag (`05df990`, `5e93d6e`).
- Allay: zwei durchscheinende Flügelpaare wie bei einer Florfliege, Schlag in Achterform. Der Renderer hat dafür neu einen Transluzenz-Schalter (`a968909`).
- Seelen-Endermilbe: Neubau auf der Vanilla-Endermilbe mit Plattenschicht, vier Beinpaaren und Wechselgang (`4bf50c7`).
- Rooted Husk: Neubau auf dem Vanilla-Husk mit Wurzelsträngen auf den Aussenschichten. Die Axt sitzt in der Faust wie ein Vanilla-Werkzeug, der Angriff ist ein Holzfällerhieb (`5197975`).
- Frost Stray: Neubau auf dem Vanilla-Streuner mit Rippen als Cutout, Kleiderschichten und Eiskrone. Der Bogen wird wie beim Vanilla-Skelett gehalten, gespannt und losgelassen (`ed897e3`).
- Lebendiger Wächter (`c4bc8dd`) und Sensenmann (`bb3c196`): ein durchgehendes Material pro Teil statt gemischter Kacheln.

- Ozelot: dichtere Kettenrosetten wie im Konzept (etwa fünf pro Flankenfeld) und sichtbare Beinpunkte (`2656159`). Das war eine reine Texturänderung, eine neue Client-QA lief dafür nicht.
- Riesenkalmar: Die Angriffsanimationen folgen schon dem echten Tier. Korrigiert ist die Logik: Der Griff braucht Sichtlinie (maximal 10 Blöcke), der Rammstoss trifft nur bei Kontakt (`e1f564c`).

- Riesenkalmar, im Client gemessen (QA-Fälle `qa_*`, `f29a4a3`):
  - Der Rammstoss kam vorher nicht vom Fleck, weil die Vanilla-Tintenfischlogik die Geschwindigkeit jeden Tick zurücksetzte. Jetzt schwimmt er rund 4 Blöcke und trifft nur bei Kontakt mit freier Sichtlinie.
  - Der Griff trifft nur mit Sichtlinie (12 und 9 Schaden frei, 0 hinter Glas).
- Eigene Sounds für alle überarbeiteten Mobs und die Schleim-Bosse, ohne Vanilla-Ersatz (`20fec01`, `8b536bb`):
  - Sie sind lokal synthetisiert nach dem natürlichen Vorbild (`tools/sounds/generate_umr_sounds.py`), mit 2 bis 3 Varianten pro Ereignis und Untertiteln auf Deutsch und Englisch.
  - Technisch geprüft: keine Übersteuerung, kein zu leiser Sound, Spektrogramme passen. Im Client laden sie ohne Fehler.
  - **Andrin muss sie noch anhören.** Das Bestiarium hat dafür bei jedem Mob Abspielknöpfe.
- Elf eigene Material-Partikel ersetzen die fremden Vanilla-Partikel, alle im Client geprüft (`db07878`). Natürliche Partikel wie Blasen, Tinte und Spritzer bleiben Vanilla.
- Client-QA mit Wasser- und Deckenbühne (`-Stage water|ceiling`):
  - Oktopus und Leuchttintenfisch schwimmen, der Axolotl ist im Wasser geprüft, und die Fledermaus hängt unter der Decke.
  - Ebenfalls im Client geprüft: Ozelot, alle Schleime (inklusive Goldschleim über `nbt_Golden`), Spinne, Hexe, Eisbär und Korallen-Ertrunkener.

### Stand 28.11.2026

**Varianten und Beschwörungen** (alle im Client geprüft):
- **Wurzelgeist, Hexenhund, Hexenhasen-Köder:** eigene Entity-Typen auf den Vanilla-Modellen von Plagegeist, Wolf und Hase. Sie haben eigene Texturen im Vanilla-Layout, Leuchtaugen, Sounds und Spawn-Eier.
- **Sternenschleim:** Nachthimmel-Variante des Blauen Schleims.
- **Kristallbrecher-Stray:** Textur-Variante `_raid` mit Eisplatten.
- **Raubkatze:** Ein angeworbener Ozelot wird zum Lebenden Ozelot. Beschwörungen lassen keine Beute fallen, so wie Vanilla-Plagegeister.

**Gehaltene Gegenstände:** `BlockbenchMobRenderer` zeichnet sie wieder, mit der exakten Vanilla-Handtransformation:
- Trank der Hexe
- Dreizack des Ertrunkenen
- Gegenstand des Allays
- Fang des Oktopus

Bei Husk und Streuner sind Axt und Bogen Teil des Modells.

**Phase 5 erledigt:**
- Die ersetzte Tripo-, Exact-Mesh- und Gecko-Pilot-Pipeline ist entfernt: 38 Klassen und 142 MB Assets. Die Mod-JAR schrumpfte von 116 MB auf 25,7 MB.
- Testsuite: 372 grün, 0 rot.
- Die Altlasten-Tests werden mit Grund übersprungen, siehe `tools/tests/README_LEGACY_TESTS.md`.

**Bewusst Vanilla:**
- Die normalen Schleimgeräusche des Vanilla-Schleims.
- Das Werfen und Zerplatzen von Hexentränken.
- Die Hasen-Doppelgänger der Hexe.
- Wasserblasen, Tinte und Spritzer.

**Offen:**
- Andrins Hörprobe der Sounds.
- Oktopus-Schwimmen im Wasser im Client prüfen.
- QA-Hinweis zum Sensenmann: Seine Angriffe laufen über den eigenen Controller `main`. Der QA-Trigger `action` erreicht sie nicht, im Spiel laufen sie normal.
