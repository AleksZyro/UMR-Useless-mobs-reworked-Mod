# UMR – Survival-Update (Dezember 2026)

Branch `feature/survival-update`, Basis: offizielles `main` (`32db947`). Minecraft 1.20.1, Forge 47.4.16, Java 17, GeckoLib 4.8.4, Mod-ID `usless_mobs`.

Zahlen sind gekennzeichnet:
- **konfiguriert:** steht so im Code oder in einer JSON-Datei;
- **berechnet:** aus Dropchancen und Rezepten hergeleitet;
- **GameTest:** in einem automatischen Test mit vorbereiteten Items (Fixtures) geprüft;
- **gemessen:** im echten Spiel beobachtet (Abschnitt «Spawn-Messung»).

## Was sich geändert hat

### Bossrituale (alle sieben)

Neu ist die gemeinsame Prüfung `ritual/BossRitual`. Sie läuft serverseitig, bevor etwas verbraucht wird.

1. **Kampf in der Nähe:** Kämpft im Umkreis von 48 Blöcken bereits ein Boss, wird das Ritual abgelehnt. Grund: «Hier kämpft bereits eine Gruppe». Gruppen, die weiter entfernt sind, kämpfen unabhängig.
2. **Platz:** Die echte Hitbox des Bosses wird an der Erscheinungsstelle geprüft. Grund: «zu eng».
3. **Kalmare:** Sie brauchen mindestens **8 Blöcke tiefes**, zusammenhängendes Wasser. Um die Hitbox herum muss 1 Block freies Wasser liegen, an den Seiten und oben. Ein 1×1-Schacht und ein flaches Glasbecken werden abgelehnt.
4. **Leuchtender Kalmar:** Er verlangt zusätzlich dunkles Wasser. Offenes Wasser unter Tageshimmel gilt immer als zu hell, sonst zählt das gemessene Licht. Grund: «zu hell».
5. **Zwei Spieler im selben Tick:** Der Server verarbeitet die Benutzungen nacheinander. Die zweite sieht den ersten Boss und wird abgelehnt. Kosten fallen genau einmal an.

Weitere Änderungen an den Bossen:
- **Lebenswächter und Hexenboss** bekommen jetzt `finalizeSpawn` wie die anderen Bosse.
- **Silberfisch-Königin:**
  - Ein Sieg gibt **mindestens 9 Splitter**, also einen Korrumpierten Kristall (konfiguriert 9 + 0–2, mit Plünderung mehr).
  - Ihre Brut gibt **nur Chitin**, keine Splitter und keinen Staub. Einen Kampf endlos offen zu halten, lohnt sich damit nicht mehr.
- **King Slime:**
  - Der erste Nether-Besuch wird zusätzlich in den Spielerdaten gespeichert (`NetherVisitTracker`). Der Fortschritt «Betritt den Nether» schaltet weiterhin frei.
  - **Ankündigung:** Das tägliche Schleim-Kill-Ereignis lässt den King nicht mehr selbst erscheinen. Es kündigt eine Herausforderung an und gibt die Beschwörung. Den Kampf startet der Spieler bewusst am goldenen Block.
  - **Rückkampf:** Ein Kampf gilt als gescheitert, wenn der Spieler, der den King gerufen hat, in 64 Blöcken stirbt, solange der King lebt. Der King zieht sich dann zurück, ohne Beute. Der Spieler bekommt die Beschwörung nach dem Respawn einmal zurück; das ist in den Spielerdaten gespeichert und übersteht einen Neustart. Weglaufen ist kein Scheitern und gibt nichts zurück. Ein absichtlicher Abbruch bringt also kein Material.
- **Lebenswächter-Altar:** Lebendes Gewebe und Frostkern werden per Rechtsklick auf Moos oder Wurzelerde gelegt. Sie schweben sichtbar als Item-Displays über dem Block, mit Kompost- beziehungsweise Schneeflocken-Partikeln. Der Naturkristall startet erst dann den Kampf.
  - Wer schleicht und mit leerer Hand klickt, nimmt die eigene, zuletzt gelegte Opfergabe zurück. Fremde Opfergaben kann niemand nehmen.
  - Zwei Spieler können zusammen legen. Die Displays werden mit der Welt gespeichert und überstehen einen Neustart.
  - Wer die Zutaten im Inventar trägt, kann das Ritual weiterhin auch ohne Legen auslösen.
- **Hexen-Braustand:** Schattenzahn, Leuchtfackel und Axolotl-Kiemen werden genauso gelegt.
  - Alle anderen Items und eine leere Hand öffnen den Braustand wie gewohnt. Brauen berührt die Opfergaben nie.
  - **Behobener Fehler:** Der Naturkristall auf einem Braustand öffnete im echten Spiel das Braumenü, statt das Ritual auszulösen. Die Tests hatten das Item direkt aufgerufen und den Fehler deshalb nicht gesehen.
  - Der erste Sieg über die Hexe (oder der erste Trank des Lebens) schaltet das Rezept des Lebenskristalls frei, der den Trank braucht.
- **Void Reaper:** Nach einem gültigen Ritual wird die Stelle 2 Sekunden lang markiert (Portal- und Seelenflammen-Säule, Ton), erst dann erscheint der Reaper.
  - Während der Warnung wird nichts verbraucht. Beschwörer und Altar werden erst bei der Ankunft genutzt.
  - Ein Block in der Stelle, ein abgebauter Altar, ein entladener Chunk oder ein Rufer ohne Beschwörer lassen das Ritual kostenlos zerfallen, mit einer Meldung.
  - Eine laufende Warnung zählt als Kampf, deshalb kann dort kein zweites Ritual starten. Ein Neustart während der 2 Sekunden bricht ab, ohne dass etwas verbraucht wird.

### Drops

- **Keine Doppel-Drops mehr:** Der globale Drop-Handler gab UMR-Unterklassen dasselbe Material ein zweites Mal. Betroffen waren Fledermaus, Oktopus, Leuchtkalmar, Kalmare und der Verwurzelte Husk.
- **Lebende Fledermaus:** Ihre eigene Flügelchance ist jetzt 50 % (+7 % pro Plünderungsstufe). Vorher waren es 12 % plus die doppelten Vanilla-45 %.
- **Frost-Stray:** Jeder Spieler-Kill gibt mindestens einen Frostkern, mit Plünderung manchmal zwei. Vanilla-Streuner behalten ihre 18 %.
- **Bosshelfer** (Wurzelgeist, Hexenhund, Trugbild): Sie geben keine Items und keine XP mehr. Vorher konnten Hund und Trugbild als «Tiere» einen Naturkristall abwerfen.
- **Wurzelgeist:** Ein vom Spieler besiegter Wurzelgeist hinterlässt 6 Sekunden lang ein kleines Heilfeld (Regeneration II). Es wirkt auf alle, die darin stehen, auch auf den Boss.
- **Hexenhund:** In den frühen Phasen kommt ein Hund, in der Schlussphase höchstens zwei. Stirbt ein Hund, bricht der Zauber ab, den die Hexe gerade vorbereitet, aber höchstens alle 10 Sekunden. Eine Gruppe kann sie also nicht dauerhaft unterbrechen.
- **Trugbild:** 2 Trugbilder, in der Schlussphase 3, stehen 5 Sekunden lang um den Angreifer. Ihr Erkennungsmerkmal ist ein violetter Wirbel über dem Kopf. Wer die echte Hexe trifft, lässt alle Trugbilder platzen: Sie leuchtet auf und ist 1,5 Sekunden lang betäubt, das ist das Angriffsfenster.
- **Leuchttrophäe:** In einem Rahmen macht sie Wesen im Wasser bis 12 Blöcke weit 3 Sekunden lang sichtbar. Sie wirkt alle 2 Sekunden und nur bei Rahmen bis 32 Blöcke um einen Spieler. Für «platziert» nutzt sie den Rahmen, einen eigenen Block gibt es nicht.

### Spawns

| Mob | Vorher | Jetzt (konfiguriert) |
|---|---|---|
| Blauer Schleim | Sumpf, Mangrove, Dschungel (3), Pilzinsel | nur Sumpf und Mangrovensumpf (Gewicht 42, 1–3). Dschungel gestrichen: Kein Pfad braucht ihn, der Lebenshain hängt nicht vom Schleim ab. |
| Goldener Schleim | 6 % | 6 %, nahe einer gespeicherten Schleimhöhle (48 Blöcke) 12 %. Geteilte Kinder erben die Variante und würfeln nie neu. |
| Ender-Schleim | Gewicht 5 überall im End | Gewicht 8. Abseits bekannter Void-Schreine (128 Blöcke) fallen 70 % der Versuche weg. |
| Frost-Stray | dazu Frozen Peaks | Schneeebene, Eiszapfen, gefrorener Fluss (Gewicht 20, 1–2). Verschneite Hänge selten (Gewicht 6, einzeln). |
| Verwurzelter Husk | Gewicht 20 | Gewicht 12: grob 13 % der Husk-Begegnungen in der Wüste (berechnet gegen Vanilla-Husk 80) |
| Netz-Höhlenspinne | Tropfstein- und üppige Höhlen | Tropfsteinhöhlen (25). Sonst unterirdisch (6) nur an einem Spinnennetz innerhalb von 2 Blöcken (Minenschächte, eingesponnene Stellen). |
| Korallen-Ertrunkener | 12 % jedes Ertrunkenen beim Betreten der Welt (jedes Laden neu) | Einmal beim natürlichen Spawn entschieden: 20 % in warmen oder lauwarmen Meeren mit Korallen in der Nähe, 8 % an Ozeanruinen, sonst nie. |
| Lebender Kalmar | Oberflächenschicht | 4 bis 40 Blöcke unter dem Meeresspiegel |
| Oktopus | Oberfläche warmer Meere | Nahe am Grund: Boden, Seegras oder Koralle bis 3 Blöcke unterhalb |
| Lebender Leuchtkalmar | jedes Höhlenwasser | nur in Seen mit 3 Blöcken Wasser in jede Richtung |
| Lebende Fledermaus | 1–2 überall | Kolonien von 2–4, nur mit 5 Blöcken Luft darüber (grosse Kammern) |
| Lebender Eisbär | Schneeebene, Eiszapfen, gefrorene Meere | Packeis, gefrorene Meere, verschneiter Strand |
| Korrumpierter Silberfisch | ein Tier pro Wirtsblock | Ein befallener Block ist ein **Nest mit 3–5 Tieren**, Gestein bleibt bei einem Tier. Der erste Schlag auf einen Wirt klingt und leckt violetten Staub (Warnung). |
| Seelen-Endermilbe | jede Gateway-Perle | Erster echter Gateway-Transfer immer eine Milbe, dann 5 Minuten Abklingzeit pro Spieler (gespeichert, übersteht Tod und Neustart). Enderman-Teleport bleibt 1 : 200'000. |

### Friedliche Quellen und neue Funktionen

- **Oktopus:** Tauscht den getragenen Gegenstand gegen Kabeljau, Lachs oder Tropenfisch. Der Fisch wird genau einmal verbraucht, der Trageplatz wird zuerst geleert. Bei vollem Inventar landet der Gegenstand vor den Füssen.
- **Axolotl-Zucht:** Ein Paar Kiemen pro erfolgreicher Zucht (`BabyEntitySpawnEvent`, feuert einmal pro Zucht).
- **Eisbär:** Ein erwachsener Lebender Eisbär verliert höchstens einmal pro Spieltag eine Bärenklaue. Die Zeit wird am Bären gespeichert, der Item-Drop verschwindet nach 5 Minuten.
- **Schleimkern:** 8 goldene Schleimbälle plus 1 Goldbarren ergeben einen Schleimkern (Repath). Es gibt kein Rückrezept, also keinen Duplikationskreislauf (GameTest).
- **Rezeptfreischaltung:** Der erste Blaue Schleimball schaltet die Chronik aller Pfade frei, der erste goldene das Schleimkern-Rezept.
- **Wurfnetz:** Webdrüse plus 4 Fäden ergeben 2 Netze.
  - Ein Treffer gibt 3 Sekunden Langsamkeit IV und Schwäche, bei Bossen 1,5 Sekunden Langsamkeit II.
  - Danach ist das Ziel 5 Sekunden netzfrei, damit mehrere Spieler niemanden dauerhaft festhalten können.
  - Ein Fehlwurf verbraucht das Netz. Die Abklingzeit beträgt 1 Sekunde.
- **Riesentintenherz:**
  - Allein benutzt: Tauchgang wie bisher.
  - Mit dem Ortskompass in der anderen Hand: Der Kompass kann danach auch **Walruinen** suchen.
  - Woher der Kompass die Ruinen kennt: Ruinen werden beim Generieren gespeichert, ältere über die Strukturverweise der geladenen Chunks. Dabei wird kein Chunk geladen oder erzeugt.
- **Lebender Ozelot:** Ein gebundener Ozelot zeigt alle 5 Minuten die Richtung zu einem bekannten Lebenshain bis 320 Blöcke an. Die vorhandene Warnung vor Gegnern bleibt.
- **Hilfsseelen-Allay:** Die Restzeit ist an drei Stufen erkennbar:
  - mehr als 3 Minuten: weisse Sterne steigen auf, zweimal pro Sekunde;
  - 1 bis 3 Minuten: orange Sterne fallen, einmal pro Sekunde;
  - letzte Minute: flackernde Funken, viermal pro Sekunde.
  Die Stufen unterscheiden sich in Bewegung und Takt, nicht nur in der Farbe. Die Partikel erscheinen auch bei der Einstellung «Minimal», das ist im Client geprüft.
- **Leuchtkalmar:** Die friedliche Leuchtfackel gab es schon. Man verfüttert einen Leuchttintenbeutel, danach gilt pro Tier eine Abklingzeit von 5 Minuten, gespeichert über die Spielzeit.

## Übersicht 1: Mobs und Varianten

| Mob / Variante | Lebensraum oder Auslöser | Gruppe / Häufigkeit | wichtigste Drops / friedliche Funktion | Nutzen | Nachweis |
|---|---|---|---|---|---|
| Blauer Schleim | Sumpf, Mangrovensumpf, nachts (Monsterregeln); Schleimhöhlen | 1–3, Gewicht 42 (konfiguriert) | Blaue Bälle (kleinste Stufe) | Blauer Block, King-Slime-Beschwörung, Chronik | Datei; Rezeptfreischaltung (JSON) |
| Goldener Schleim | Variante des Blauen | 6 % / 12 % an Schleimhöhlen (konfiguriert) | goldene Bälle, 5 % Schleimkern | Goldblock, Kompasse, Schleimkern-Rezept | GameTest (Chance, Vererbung bei 21 Teilungen) |
| Sternenschleim, Schleim-Diener des King Slime | Variante / Boss-Beschwörung | – | wie Blauer Schleim; Diener mit Rollen-Tag | – | unverändert |
| Ender-Schleim | äussere End-Inseln, bevorzugt an Void-Schreinen | 1–2, Gewicht 8, 30 % abseits (konfiguriert) | Void-Bälle, selten Void-Talisman und Bruchstück-Block | Void-Beschwörer, Netherit-Schwert, Chronik | Datei |
| Celestial Slime | Spawner im Himmelsturm, Dunkler Kristall, Treue-Quest | – | Himmelskristall, Vitalitätsvorlage | Celestial-Pfad | bestehende Pfad-GameTests |
| King Slime | Ritual | – | Netherit-Schleimkern, Reaktor- und Balance-Vorlage, Bälle | Repath | Ritual-GameTest |
| Korrumpierter Silberfisch | Wirtsblöcke unter Tage; Nester in befallenen Blöcken | 1 / Nest 3–5 (konfiguriert) | Chitin 1–3, Staub 58 %, Fragment 30 %, Splitter 12 % | Lockruf, Resonator, Köder, Fackel, Bombe | Datei |
| Silberfisch-Königin | Ritual | – | 9–11 Splitter, Staub | Korrumpierter Kristall | GameTest |
| Seelen-Endermilbe | erster Gateway-Transfer, dann 5 min Abklingzeit; Enderman 1 : 200'000 | 1 | Seelensplitter (JEI-Info vorhanden) | Seelenkristall, Sense | GameTest (Gateway, Abklingzeit) |
| Frost-Stray | Schneeebene, Eiszapfen, gefrorener Fluss; selten Hänge | 1–2 | ≥ 1 Frostkern, Eispfeile | Halskette, Lebenswächter-Ritual, Rechtsklick-Frost | GameTest (10 Kills) |
| Verwurzelter Husk | Wüste nachts | 1–2, ca. 13 % der Husks (berechnet) | Gewebe 1–3, 12 % Naturkristall | Living-Pfad | Datei, Doppel-Drop-Fix |
| Netz-Höhlenspinne | Tropfsteinhöhlen; sonst an Netzen | 1–2 | Webdrüse, Gewebe | Wurfnetz, Flächenfessel | GameTest (Platzierung, Netz) |
| Korallen-Ertrunkener | warme Meere mit Korallen, Ozeanruinen | 20 % / 8 % der Ertrunkenen (konfiguriert) | Korallenschuppen, Naturkristall | Tauchhilfe | GameTest (Korallen-Erkennung, kein Riff im Nicht-Ozean) |
| Lebender Kalmar | offene Ozeane, 4–40 Blöcke tief | 1–2, Gewicht 2 | Drucktinte 1–2 | Ruf der Tiefe (4 Drucktinte: 2–4 Begegnungen, berechnet) | Datei |
| Lebender Leuchtkalmar | Seen in üppigen Höhlen und Tropfsteinhöhlen | 1–2 | Leuchtfackel; friedlich per Leuchttinte | Hexenritual, Leuchtruf, Allay | GameTest (kein Doppel-Drop) |
| Oktopus | warme Meere am Grund | 1 | Tentakel, Tinte, getragenes Objekt | Tausch gegen Fisch | GameTest (leer, voll, doppelt, Tod) |
| Lebender Axolotl | üppige Höhlen | 1–2 | Kiemen; friedlich durch Zucht | Tauchrelikt, Hexenritual | GameTest (eine Belohnung pro Zucht) |
| Lebender Eisbär | Packeis, gefrorene Meere, verschneiter Strand | 1–2, Gewicht 1 | Bärenklauen; friedlich 1 pro Tag | Halskette | GameTest |
| Lebender Ozelot | angeworbener Ozelot (Kabeljau, Lachs, Naturkristall) | 1 | – | Kampfhelfer, Lebenshain-Hinweis | GameTest (Hinweis ohne Hain leer) |
| Lebende Fledermaus | grosse dunkle Kammern | 2–4 | Flügel 50 %, Schattenzahn wie Vanilla | Relikte, Hexenritual | GameTest (kein Doppel-Drop) |
| Hilfsseelen-Allay | Allay plus Seelen-Amethyst | – | Hilfe 8 min, Leuchtfackel verlängert | Begleiter | GameTest (Stufen) |
| Lebenswächter, Hexenboss, Void Reaper, Riesenkalmare | Ritual / Struktur | – | siehe Übersicht 2 | – | Ritual-GameTests |
| Wurzelgeist, Hexenhund, Trugbild | nur in Bosskämpfen | Obergrenzen aus dem Schwierigkeitsprofil | keine Items, keine XP; Wurzelgeist: Heilfeld | – | GameTest |

## Übersicht 2: Bosse

| Boss | Voraussetzungen | Opfergaben | gültiger Ort | Wiederholbarkeit | Schutz bei Fehlschlag | Belohnung | bestandener Test |
|---|---|---|---|---|---|---|---|
| King Slime | erster Nether-Besuch | Beschwörung des King Slime (Rezept nur im Nether, oder als Herausforderung aus dem Schleim-Ereignis) | auf einem goldenen Schleimblock, Platz für die Hitbox | beliebig, Block bleibt; nach dem Tod des Rufers einmal die Beschwörung zurück | nichts verbraucht; Gründe: gesperrt, falscher Block, zu eng, Kampf in der Nähe | Netherit-Schleimkern, Reaktor- und Balance-Vorlage | `kingSlimeRitualThroughThePlayer`, `aLostKingFightGivesTheSummonerBackOnce` |
| Silberfisch-Königin | – | Verderbter Lockruf (4 Fragmente, 4 Staub, Enderauge) | tiefer Stein unter Y 40 (Oberwelt), Platz | beliebig | nichts verbraucht | 9–11 Splitter | `queenRitualThroughThePlayer`, `queenBroodGivesOnlyChitin…` |
| Lebenswächter | – | Naturkristall plus Lebendes Gewebe plus Frostkern, sichtbar auf den Altar gelegt (oder getragen) | Moos oder Wurzelerde, Platz | beliebig | Kristall und Opfergaben bleiben | Lebenskern, Gewebe, Kristallblock | `livingWardenRitualThroughThePlayer`, `livingAltarShowsOfferings…` |
| Hexenboss | – | Naturkristall plus Schattenzahn, Leuchtfackel, Axolotl-Kiemen, sichtbar auf den Braustand gelegt (oder getragen) | Braustand, Platz | beliebig | alles bleibt | Trank des Lebens u. a. | `witchRitualThroughThePlayer`, `brewingStandTakesOfferingsButStillBrews`, `aSlainHoundBreaksHerSpell…` |
| Void Reaper | – | Void-Beschwörer | weinender Obsidian, Platz; 2 Sekunden Vorwarnung, erst dann Verbrauch und Obsidian | beliebig; Sensen-Einmaligkeit unverändert | Beschwörer und Altar bleiben | Void-Kristall, Kern, Vorlage, Sense | `voidReaperRitualThroughThePlayer` |
| Riesenkalmar | – | Ruf der Tiefe (4 Drucktinte, 4 Tinte, Nautilusschale) | offenes Wasser ≥ 8 tief plus 1 Block Schwimmraum | beliebig; Walruine einmal pro Ruine (gespeichert) | nichts verbraucht; flach, Schacht, Glasbecken abgelehnt | Herz, Trophäe, Drucktinte | `callOfTheDeepInOpenDeepWater`, `callOfTheDeepRefusesShallowNarrowWater` |
| Riesen-Leuchtkalmar | – | Leuchtender Ruf der Tiefe | wie oben plus dunkel (kein Tageshimmel, Licht ≤ 7) | beliebig | nichts verbraucht; heller Pool abgelehnt | Herz, Leuchttrophäe | `glowingCallNeedsDarkWater` |

## Offen

- **Server:** Ein Dedicated Server mit zwei echten Spielern fehlt, das braucht zwei Clients. Mehrspieler-Fälle (zwei Spieler im selben Tick, fremde Opfergaben, getrennte Abklingzeiten) sind mit zwei Testspielern in GameTests belegt.
- **«Herr der Tiefe»:** Mit einem echten Spieler im Client geprüft (`SurvivalQa`). Nach der Leuchttrophäe allein ist der Fortschritt nicht erreicht, nach beiden Trophäen schon. Die umgekehrte Reihenfolge ist nicht gespielt. Sie folgt aber aus den zwei unabhängigen UND-Kriterien (JSON-Test). Forge-FakePlayer in GameTests können keine Fortschritte erhalten.
- **Hexenhütte:** Ein Rezepthinweis in der Hexenhütte fehlt. Vanilla-Hexenhütten haben keine Truhe, und dafür eine neue Struktur zu bauen, wäre teuer.
- **Survival-Wege:** Die zwei zusammenhängenden Wege sind nur als Pfad-GameTests mit echten Rezepten und Drops belegt, nicht als gespielter Survival-Lauf. Gemeint sind Sumpf → King Slime und Kalmar → Riesenkalmar.

## Waffen: Haltung, Animationen, Effekte, Sounds (8. Dezember 2026)

**Haltung** (im Client geprüft, `run-blockbench-mob-qa.ps1 -Mob player`):
- **Schwerter und Kampfaxt, erste Person:** Sie sind jetzt so gross wie ein Vanilla-Schwert. Vorher füllten sie bis zu einem Drittel des Bildes. Die Kampfaxt ist etwas kleiner, wegen ihres breiten Kopfs. Quelle: `tools/item_art/sword_refpack.py` (`FIRST_PERSON_SCALE`) und `refpack_kit.tilted_display(fp_scale=…)`.
- **Schwerter, dritte Person:** Haltung und Grösse bleiben wie von dir freigegeben, sie entsprechen der Vanilla-Haltung.
- **Sense, erste Person:** Der Stab kommt unten rechts aus der Hand, die Klinge biegt oben zur Mitte. Vorher schwebte die Sense mitten im Bild.
- **Sense, dritte Person:** Der Stab reicht nicht mehr in den Boden. Quelle: `tools/item_art/build_scythes.py` (`HANDS`).

**Animationen** (`client/WeaponAnimations`):
- **Sense:** In der ersten Person holt sie aus und mäht in einem weiten Bogen quer vor dem Spieler durch. In der dritten Person halten beide Hände den Stab.
- **Kampfaxt:** In der ersten Person wird sie über die Schulter gehoben und von oben geschlagen. In der dritten Person liegt sie mit beiden Händen schräg erhoben.
- **Schwerter:** Sie behalten den schnellen Vanilla-Diagonalschnitt.
- Die Armhaltungen werden beim Client-Start angemeldet. Später angemeldet, brachten sie den Client zum Absturz, das ist im Client geprüft.

**Sounds** (lokal synthetisiert, `tools/sounds/generate_umr_sounds.py`, ohne reine Töne gemäss Sound-Vorgabe):
- **Schwung:** Klinge (3 Varianten), schwere Waffe (3 Varianten).
- **Treffer pro Set:** Void (Sog und dumpfer Schlag), Himmel (Luft und feine Funken), Leben (Holz und Laub), Schleim (nasser Klatsch), Balance (tiefer Schlag und Funken).
- Die geborgten Vanilla-Sounds der wahren Schwerter sind entfernt.
- Die Sensen behalten ihre eigenen Mäh-Sounds.

**Effekte:** Jeder Treffer mit einer UMR-Klinge oder der Kampfaxt zeigt eine kleine Partikelwolke im Set-Stil (`item/WeaponFx`). Die vorhandenen Effekte der Schwerter bleiben.

**Geprüft (8. Dezember 2026, «prüfe alle Waffen»):**
- **Im Client:** Alle 21 Waffen wurden in der Hand aufgenommen (`run/screenshots/weapons_all`), jeweils in erster Person in Ruhe und mitten im Schwung sowie in der dritten Person von vorne und von der Seite. Die Schilde zusätzlich beim Blocken.
  - Schwerter, Kampfaxt, Pfad-Äxte und alle fünf Sensen sitzen korrekt.
  - Die Schilde liegen wie in Vanilla in der Nebenhand.
- **GameTest `everyWeaponHitsAndKeepsItsSwing`:** Alle 17 Nahkampfwaffen (Schwerter, Kampfaxt, Pfad-Äxte, Sensen) verletzen einen Zombie, und kein Schwung-Sound schluckt den Angriff.
- **Neu:** Die vier Pfad-Äxte haben jetzt ebenfalls Schwung-Sound und Treffer-Effekt.

**Offen:** Die Sounds sind technisch geprüft (Lautheit, keine Töne), aber nicht angehört. Die Schwünge sind nur als Einzelbilder aus der Mitte geprüft, nicht als Bewegung.

## Client-QA (8. Dezember 2026)

Lauf: `tools/visual_qa/run-survival-qa.ps1`, Treiber `client/SurvivalQa`, nur in der Entwicklung, in einer Wegwerf-Kopie von «New World (3)». Die Screenshots liegen in `run/screenshots/umr-svqa-*.png`.

**Im Client bestätigt:**
- **Allay:** Die drei Restzeit-Stufen sind sichtbar. Der erste Versuch mit Funkeln und Rauch war bei der Partikel-Einstellung «Minimal» unsichtbar. Darum werden jetzt Partikeltypen genutzt, die Minecraft immer zeigt.
- **Wurfnetz:** Die Textur ist in Hand, Hotbar und Flug zu sehen. Der Treffer bindet den Zombie (Langsamkeit IV, im Log).
- **Meldungen:** Die Ritual-Ablehnung «zu flach» erscheint in der Aktionsleiste. Die Kompass-Meldung erscheint, und der Kompass ist aufgewertet.
- **Heilfeld:** entsteht, eine Wolke im Log.
- **Wirts-Warnung:** Die Partikel erscheinen.

**Grenze:** Der Client lief auf Englisch, die deutschen Texte habe ich nicht im Bild gesehen. Die Sternchen der Stufen «stark» und «Ende» sind sich in der Farbe ähnlich. Sie unterscheiden sich in Bewegung und Takt.

## Spawn-Messung (gemessen, 8. Dezember 2026)

Lauf: `tools/visual_qa/run-spawn-measure.ps1`, Treiber `client/SpawnMeasureQa`. In drei Welten mit je eigenem Seed besucht ein Spieler im Kreativmodus vier Orte und steht dort je 2,5 Minuten (3000 Ticks) still. Gezählt werden alle natürlichen Spawns (`FinalizeSpawn` mit Grund NATURAL) bis 128 Blöcke um ihn.

**Grenzen der Messung:** Der Spieler sucht nicht aktiv, sondern steht. Die Mob-Obergrenze füllt sich schnell mit Vanilla-Monstern, dann spawnt nichts mehr. Der Radius von 128 Blöcken reicht teils in Nachbar-Biome. Korallen-Ertrunkene entstehen durch Umwandlung und werden deshalb hier nicht gezählt.

| Ort | Seed −8409…5753 | Seed 6099…2846 | Seed −3397…6087 |
|---|---|---|---|
| Sumpf, Nacht | kein Blauer Schleim (1 Vanilla-Schleim) | kein Blauer Schleim; 1 Lebende Fledermaus | **2 Blaue Schleime** (erster nach 43 s); 3 Lebende Fledermäuse |
| warmer Ozean | 1 Lebender Kalmar, 1 Oktopus (nach 124 s) | 5 Lebende Axolotl, 1 Lebender Leuchtkalmar (Höhle darunter) | keine UMR-Wassermobs |
| Wüste, Nacht | 1 Verwurzelter Husk (nach 2 s), 1 Husk | 1 Lebende Fledermaus, 1 Husk | 1 Lebende Fledermaus |
| Tropfsteinhöhlen | keine Netz-Höhlenspinne | keine Spawns (Punkt im Gestein) | keine Netz-Höhlenspinne |

**Folgerung:** Blauer Schleim und Netz-Höhlenspinne waren zu selten, Kalmar und Oktopus eher knapp. Darum wurden die Gewichte erhöht (konfiguriert):
- Blauer Schleim: 42 → 70;
- Netz-Höhlenspinne in Tropfsteinhöhlen: 25 → 60;
- Lebender Kalmar: 2 → 4;
- Oktopus: 3 → 5.

**Zweite Messung nach der Änderung** (gleiche Orte und Seeds, gemessen):

| UMR-Mob | Seed −8409…5753 | Seed 6099…2846 | Seed −3397…6087 |
|---|---|---|---|
| Blauer Schleim (Sumpf, Nacht) | 3, erster nach 6 s | 2, erster nach 36 s | 3, erster nach 41 s |
| Lebender Kalmar | 1 (Nachbarozean) | – | 1 im Ozean, 2 am Wüstenort (Küste) |
| Verwurzelter Husk (Wüste) | – | 1 | – |
| Lebende Fledermaus | – | 3 + 5 | 3 + 2 |

**Ergebnis:**
- **Blauer Schleim:** jetzt in allen drei Seeds, nach Sekunden statt Minuten. Das Ziel «nach 5–8 Minuten Suche» ist für einen stehenden Spieler damit eher übertroffen.
- **Netz-Höhlenspinne:** weiterhin kein Spawn. Eine gezielte Messung mit Zählung der Platzierungsversuche (`SPAWNQA_PLACEMENT`) zeigt den Grund. Der Spawner versuchte die Spinne in 2,5 Minuten nur 2- bzw. 5-mal, bei rund 200 Monster-Spawns, denn um den Messpunkt liegt grösstenteils normales Untergrund-Biom. Einmal war die Regel erfüllt, aber der Platz für die 1,3 Blöcke breite Spinne fehlte. Die Regel selbst belegt der GameTest `webCaveSpiderSpawnsAtAWebNest`. Wie oft man ihr in echten Tropfsteinhöhlen begegnet, ist damit nicht gemessen.

## Berechnete Aufwände

- **Lockruf für die Königin:** Er braucht 4 befallene Steinfragmente (30 % pro Tier) und 4 Silberstaub (58 % pro Tier, je 1–2). Erwartet sind rund **14 normale Korrumpierte Silberfische** und ein Enderauge, also etwa 3–4 Nester (berechnet). Es gibt keinen Kreislauf, denn der Lockruf braucht nichts von der Königin.
- **Korrumpierter Kristall:**
  - vorher: 9 Splitter bei 12 % pro Tier, also rund 75 Tiere;
  - jetzt: 1 Königin, also rund 14 Tiere plus 1 Enderauge (berechnet).
- **Balance-Kristall:** Er braucht einen Korrumpierten und einen Dunklen Kristall. Der Dunkle Kristall braucht wieder einen Korrumpierten. Das sind 2 Königinnen, also rund 28 Tiere plus 2 Enderaugen, statt rund 150 Tiere (berechnet).
- **Ruf der Tiefe:** Er braucht 4 Drucktinte. Ein Lebender Kalmar gibt 1–2 (Durchschnitt 1,5), Gruppen sind 1–2 gross. Das ergibt **2–3 Begegnungen** (berechnet).
- **Schleimkern aus Gold:** Er braucht 8 goldene Bälle. Ein goldener Schleim zerfällt in 2–4 Kinder mit je 1–3 Bällen, also rund 1–2 goldene Schleime pro Kern (berechnet).
