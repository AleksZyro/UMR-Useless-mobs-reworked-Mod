# Base-UMR: nützlicher Mob-Loot und vollständige Kreaturenpolitur

## Ziel

Alle 22 Kreaturen des Basis-UMR sollen unabhängig vom späteren Further Endgame einen klaren spielerischen Zweck besitzen. Jede Kreatur erhält nachvollziehbare, erreichbare Beute mit mindestens einer unmittelbaren Verwendung. Gleichzeitig werden Bewegung, Kampfanimation, Spezialeffekte, Todesdarstellung, Bodenlage, Ausrichtung und Hitbox geprüft und bei Bedarf korrigiert.

Die Arbeit erweitert die normalen Minecraft-Mobs und ihre Begegnungen. Sie führt noch keine Altäre, Pfadwahl, True-Rüstungsprogression, Arena-Dimensionen, NPC-Questline oder verpflichtende Endgame-Tokens ein.

## Technische Grundlage

- Minecraft 1.20.1
- Forge 47.4.16
- Java 17
- GeckoLib 4.8.3
- Curios 5.10.0 für vorhandene optionale Accessoires
- vorhandene Tripo-Exact-Meshes und Hybrid-Rigs bleiben die sichtbare Grundlage

Bestehende, freigegebene Tripo-Modelle und ihre 4K-Texturen werden nicht durch vereinfachte Würfelmodelle ersetzt. Animationen verformen oder bewegen definierte Körperregionen beziehungsweise vorhandene GeckoLib-Knochen. Sichtbare Schnitte, doppelte Körperteile und frei schwebende Flächen sind nicht zulässig.

## Loot-Architektur

Der Hybridansatz ist verbindlich:

1. Jede normale Kreatur besitzt einen thematischen Basisdrop oder eine nicht tödliche Belohnung.
2. Der wichtigste Drop hat eine sofort verständliche aktive oder passive Funktion.
3. Höchstens ein bis zwei zusätzliche Rezepte vertiefen diesen Nutzen.
4. Bosse besitzen garantierte Identitätsbeute und mengenmässig mit der Schwierigkeit skalierende Zusatzbeute.
5. Looting beeinflusst gewöhnliche Materialmengen, aber keine garantierten Trophäen.
6. Seltene Kampfbeute wird nur bei Beteiligung eines Spielers ausgegeben.
7. Passive oder hilfreiche Kreaturen bieten nach Möglichkeit eine erneuerbare, nicht tödliche Bezugsquelle.
8. Basisdrops umgehen die Vanilla-Progression nicht durch häufige Diamanten, Netherite, Goldblöcke oder fertig verzauberte Ausrüstung.

Einfache Drops werden möglichst datengetrieben definiert. Java-Logik bleibt auf Zustands-, Schwierigkeits-, Spielerbeteiligungs- und Verhaltensbedingungen beschränkt. Dadurch bleiben Mengen und Chancen prüfbar, ohne Spezialmechaniken in unübersichtliche Loot-JSONs zu zwingen.

## Mobweise Beute und Funktion

### Schleimfamilie

- **Blauer Schleim:** Blaue Schleimbälle bleiben Grundlage für Sprungblöcke, Schleimkompass und Reparatur der Basis-Schleimausrüstung. Grosse oder ausgerüstete Varianten besitzen eine kleine Chance auf einen Schleimkern. Goldene Varianten geben passend Goldnuggets und goldene Schleimbälle, aber keine zuverlässig farmbaren Goldblöcke.
- **King Slime:** Garantiert Netherite-Schleimkern, Schmiedevorlage und Trophäe. Blaue und goldene Schleimbälle skalieren begrenzt mit Looting und Schwierigkeit. Krone und sichtbare Mob-Ausrüstung bleiben seltene, getrennte Würfe. Further-Endgame-Vorlagen werden nicht als normale Basisbeute ausgegeben.
- **Ender Slime:** Void-Schleimbälle erhalten einen kurzen, zielgerichteten Teleport mit Abklingzeit und Sicherheitsprüfung des Zielraums. Enderperlen bleiben selten. Pfad-Talismane und Endgame-Blöcke gehören nicht zur normalen Basisbeute.
- **Celestial Slime:** Celestial Crystal erzeugt als Verbrauchsitem einen kleinen Licht-, Reinigungs- und Heilimpuls. Celestial-Vitality-Vorlagen, Pfad-Talismane und Endgame-Blöcke bleiben für Further Endgame reserviert.

### Untergrund und Seelen

- **Corrupted Silverfish:** Chitin, Silberstaub, befallene Steinfragmente und Corrupted Shards bleiben erhalten. Corruption Resonator, Silver Flare, Silver Dust Bomb und Infested Bait werden durch vollständige Basisrezepte erreichbar. Chitin dient zusätzlich als Zutat für eine kurzlebige Schutzpaste; Silberstaub bleibt offensiv und detektororientiert.
- **Soul Endermite:** Soul Fragments bleiben die gemeinsame Basis für Soul Compass, Soul Codex, Soul Container und Soul Crystal. Die Rezepte müssen ohne Void-Reaper-Endgamebeute erreichbar beginnen und ihre stärkeren Stufen klar staffeln.
- **Void Reaper:** Garantiert Void Core und eine Trophäe, dazu Void Crystal und Soul Fragments. Basis-Soul-Werkzeuge dürfen daraus erreichbar sein. Vitality-/True-Vorlagen werden nicht als normaler Basisdrop ausgegeben.

### Landkreaturen

- **Frost Stray:** Ice Arrows bleiben der häufige Spezialdrop. Der seltene Frost Core löst mit Abklingzeit eine begrenzte Frostwelle aus und dient zum Herstellen weiterer Eispfeile. Er erzeugt kein dauerhaftes, grossflächiges Eis-Griefing.
- **Web Cave Spider:** Erhält eine Webdrüse. Diese kann als klebrige Wurffalle verwendet oder zu Fäden und Spinnennetzen verarbeitet werden. Living Tissue bleibt nur als seltener Sekundärdrop, damit die Spinne eine eigene Identität besitzt.
- **Living Polar Bear:** Bear Claw bleibt Grundlage der Bearclaw Necklace. Eine erneuerbare Bezugsquelle entsteht über eine seltene Belohnung nach erfolgreicher Fütterungs-/Schutzinteraktion; ein aggressiver, vom Spieler besiegter Bär kann ebenfalls eine Klaue fallen lassen.
- **Living Ocelot:** Shadowtooth behält Tarnung, Nachtsicht und Geschwindigkeit. Der bevorzugte Bezug erfolgt als seltene Jagd- oder Bindungsbelohnung; ein sicherer Todesdrop ist ausgeschlossen.
- **Living Bat:** Bat Wing behält Slow Falling, Nachtsicht und Luftschub. Die Flügelhaut wird selten beim natürlichen Quartierwechsel beziehungsweise als Höhlenfund erzeugt; Töten bleibt nur eine schlechtere Bezugsquelle.
- **Rooted Husk:** Living Tissue wird zur Wurzelsalbe für eine kleine Heilung mit kurzer Regeneration. Nature Crystal behält seine Naturinteraktionen und bleibt selten.

### Wasserkreaturen

- **Coral Drowned:** Coral Scales geben unter Wasser kurz Schutz und werden zu einem Korallenelixier mit Wasseratmung und begrenzter Resistenz verarbeitet. Nature Crystal bleibt selten.
- **Oktopus:** Rohe Tentakel sind essbar und können kurz Tarnung geben, behalten jedoch ein kontrolliertes Risiko. Ein Ofenrezept erzeugt sichere gekochte Tentakel. Tintenbeutel ergänzen die Beute, ohne den neuen Squid-Drop zu ersetzen.
- **Living Squid:** Erhält einen Drucktintenbeutel. Geworfen erzeugt er eine begrenzte Tintenwolke, die Gegner mit Darkness und Blindness stört, den Werfer aber nicht dauerhaft ausschaltet.
- **Giant Squid:** Garantiert Tintenherz und Trophäe. Das Tintenherz stellt eine starke, haltbare Unterwasserhilfe her, bleibt jedoch eine optionale Bossbelohnung und keine Voraussetzung des Basisfortschritts.
- **Living Glow Squid:** Glow Flare behält Nachtsicht, markiert angreifende Gegner und schwächt sie kurz. Die sichtbare Lichtwelle erhält eine klare Vorwarnung und blendet verbündete Spieler nicht.
- **Living Axolotl:** Axolotl Gills behalten Wasseratmung, Dolphin's Grace, Regeneration und kleine Heilung. Sie werden bevorzugt nach wiederholtem Füttern mit Tropenfisch bei mobgebundener Abklingzeit abgegeben. Töten ist keine zuverlässige Farmmethode.

### Unterstützer und Bosse

- **Helping Allay:** Helping Amethyst bleibt das exklusive Umwandlungsitem. Der gebundene Allay bringt nach erfolgreich ausgeführter Hilfe gelegentlich kleine thematische Geschenke. Helping-Soul-Fragmente entstehen durch Bindungsfortschritt, nicht durch Töten.
- **Living Boss:** Garantiert Living Core und Trophäe, dazu Living Tissue und schwierigkeitsabhängig Nature Crystal. Der Living Core erzeugt mit deutlicher Abklingzeit einen zeitlich begrenzten Wurzelschild. Pfad-Talismane und Endgame-Blöcke sind keine Basisbeute.
- **Witch Boss:** Potion of Life bleibt die unmittelbare Belohnung. Ein Hexensiegel erschliesst besondere, aber begrenzte Basis-Tränke. Es dient nicht als Questschlüssel für Further Endgame.

## Animationsstandard

Jeder Mob erhält einen expliziten Zustandsvertrag. Nicht jeder Mob braucht dieselben Clips, aber jede tatsächlich mögliche Aktion muss sichtbar lesbar sein.

### Grundzustände

- Idle beziehungsweise Schweben oder Schwimmen
- Vorwärtsbewegung mit korrekter Modellachse
- Angriff oder spezialisierte Interaktion
- Trefferreaktion, ohne jeden kleinen Treffer mit einer langen Blockieranimation zu beantworten
- Spezialfähigkeit mit klarer Vorwarnung, Aktivphase und Erholung
- einmalige Todessequenz

### Natürliche Bewegung

- Zweibeiner bewegen linkes Bein und rechten Arm gegenläufig. Füsse besitzen eine belastbare Standphase und gleiten nicht dauerhaft.
- Vierbeiner nutzen ein zur Geschwindigkeit passendes Gangmuster. Kopf, Wirbelsäule, Schultern, Hüfte und Schwanz folgen mit kleiner Verzögerung statt starr gemeinsam zu rotieren.
- Spinnen bewegen jedes Bein eigenständig in phasenversetzten Paaren. Die Vorwärtsachse muss mit Blickrichtung, Navigation und Angriff übereinstimmen.
- Flieger erzeugen Auftrieb sichtbar über Flügel, Körperneigung und sanfte Höhenkorrektur. Helping Allay und Bat dürfen nicht wie starre Figuren gleiten.
- Schwimmer bewegen Mantel, Schwanz, Flossen, Kiemen oder Tentakel wellenförmig entlang der Körperachse. Die Bewegung wird im Stillstand kleiner und bei Beschleunigung stärker.
- Schleime komprimieren vor dem Sprung, strecken sich beim Abheben und federn beim Aufprall nach. Krone und sichtbare Ausrüstung folgen dem Körper, ohne darin zu versinken.
- Bögen, Werkzeuge und getragene Gegenstände besitzen eigene Handanker. Beim Frost Stray folgen Bogenhand, Zughand, Schultern und Kopf gemeinsam dem Ziel.

Bei Exact-Meshes müssen die Regionsgewichte an Gelenken überlappen. Harte Schnitte zwischen Kopf und Hals, Schulter und Arm, Hüfte und Bein sowie Tentakelansätzen sind unzulässig. Rechenintensive Sinus-/Kosinuswerte werden pro Entitypose berechnet und nicht pro Vertex wiederholt.

## Spezialangriffe und Effekte

Jede Spezialfähigkeit folgt demselben Lesbarkeitsvertrag:

1. sichtbare und hörbare Vorwarnung;
2. serverseitig bestimmte Treffer- oder Wirkzone;
3. Effekt erst im angekündigten Zeitfenster;
4. eindeutige Erholungsphase;
5. Abklingzeit, die Dauerschleifen verhindert.

Partikel und Sounds passen zum Mob, werden aber begrenzt. Flächeneffekte senden keine Partikel pro Vertex oder pro Ziel und Tick. Kritische Formen wie Frostwelle, Tintenwolke, Lichtblitz, Wurzelangriff und Bossflächen erhalten wenige, gut erkennbare Rand- oder Richtungsindikatoren.

## Todesanimationen

Das Vanilla-Kippen wird nur verwendet, wenn es zum Mob passt. Jede neue Todessequenz bleibt kurz genug, um Kampf und Server nicht zu blockieren:

- Schleime verlieren Spannung, zerfliessen und lösen sich in wenige Tropfenpartikel auf.
- Zweibeiner verlieren zuerst die Waffenhaltung, knicken ein und zerfallen beziehungsweise sinken passend zu Frost, Koralle, Wurzeln oder Void.
- Spinnen ziehen die Beine nacheinander ein und sinken mit dem Körper auf den Boden.
- Schwimmer verlieren den Vortrieb, Tentakel oder Schwanz reagieren träge und der Körper sinkt leicht statt abrupt zu drehen.
- Flieger schlagen unregelmässig, verlieren Höhe und lösen sich erst nahe ihrer letzten Position auf.
- Bosse besitzen eine längere, aber begrenzte Abschlusssequenz mit einmaligem Sound, Trophäenmoment und verzögerter Lootausgabe.

Während der Todessequenz kann der Mob keinen Schaden mehr verursachen, kein neues Ziel wählen und keinen Spezialangriff starten. Loot wird genau einmal serverseitig erzeugt. Die Entity wird erst nach Ende der Sequenz entfernt. Ein Fallback verhindert dauerhaft festhängende tote Entities.

## Hitbox- und Bodenvertrag

Die Hitbox richtet sich nach der kampfrelevanten Silhouette, nicht nach einzelnen dünnen Hörnern, Flügelspitzen oder Tentakelenden.

- Breite, Höhe und Augenhöhe werden pro Entitytyp dokumentiert.
- Horizontale Tiere erhalten eine horizontale Box, die Körper und Hauptkopf abdeckt.
- Wasser- und Bodenkontakt werden aus Modellgrenzen, Renderer-Skalierung und Entitydimension gemeinsam kalibriert.
- Kein sichtbarer Hauptkörper darf dauerhaft ausserhalb der Trefferbox liegen.
- Dekorative Spitzen dürfen hinausragen, solange Nahkampf und Projektiltreffer fair bleiben.
- Grosse Bosse passen nicht in Einblocklöcher und ersticken nicht wegen einer zu kleinen Navigations- oder Kollisionsannahme.
- Posewechsel dürfen nur dann Dimensionen ändern, wenn dies spielerisch erforderlich ist; danach wird `refreshDimensions` kontrolliert ausgelöst.
- Spawn-Ei, natürlicher Spawn, Wasser, Hang, Stufe, Einblockkante und enger Raum werden pro Mob geprüft.

## Performance

- Serverlogik besitzt keine clientseitigen Renderer- oder Partikelklassen.
- KI-Suchen und Flächenprüfungen laufen nicht bei jedem Tick ohne Notwendigkeit.
- Partikelanzahl und Suchradius sind begrenzt und distanzabhängig.
- Exact-Mesh-Animationen verwenden vorhandenes LOD und quantisierte Posen.
- Unsichtbare oder weit entfernte Entities führen keine teure Vertexanimation aus.
- Texturen bleiben korrekt zugeordnet; eine Reduktion der Laufzeitlast verändert keine UVs.
- Todesanimationen erzeugen keine zusätzlichen dauerhaften Hilfsentities.

## Daten-, Code- und Testgrenzen

Die Umsetzung erfolgt familienweise in kleinen, überprüfbaren Paketen. Vor jeder Änderung wird der aktuelle sichtbare Renderer, die Entitydimension, die Dropmethode und die vorhandene Itemfunktion mechanisch erfasst.

Automatische Prüfungen müssen mindestens abdecken:

- alle 22 Katalogeinträge besitzen eine erreichbare Basisbelohnung;
- jeder mob-spezifische Rohstoff besitzt mindestens einen erreichbaren Nutzen;
- Further-Endgame-Items tauchen nicht in Basisdrops auf;
- Dropmengen, Looting und Schwierigkeitsstufen bleiben innerhalb definierter Grenzen;
- passive Belohnungen respektieren mobgebundene Abklingzeiten;
- jede Animation referenziert gültige Zustände, Knochen oder Exact-Mesh-Regionen;
- Bewegungsachse und Bein-/Flügel-/Tentakelphasen stimmen mit dem Entitytyp überein;
- Todeszustand sperrt KI, Angriff und doppelte Lootausgabe;
- registrierte Entitydimensionen und Renderer-Skalierungen besitzen dokumentierte Verhältnisgrenzen;
- Modell-, Textur-, Animations- und Soundpfade existieren im finalen JAR;
- der vollständige Projekt-Wahrheitsprüfer, die Python-Vertragstests, Java-Kompilierung und ein sauberer Gradle-Build bestehen.

Die visuelle Abnahme erfolgt zusätzlich im echten Client. Für jeden Mob werden Vorder-, Seiten- und Bewegungsansicht sowie mindestens eine Spezialaktion und die Todessequenz geprüft. Bosse werden auf Peaceful, Easy, Normal und Hard beziehungsweise auf ihre tatsächlich unterstützten Schwierigkeitsstufen kontrolliert. Ein Release gilt erst danach als geprüft.

## Reihenfolge

1. Katalog und Basis-/Endgame-Grenze korrigieren.
2. Loot-Erreichbarkeit und direkte Itemfunktionen familienweise umsetzen.
3. Slimes und bestehende GeckoLib-Mobs animieren und prüfen.
4. Land-Exact-Meshes samt Bogen- und Spinnenbewegung polieren.
5. Wasser- und Flug-Exact-Meshes polieren.
6. Todeszustand und Todesanimationen vereinheitlichen und mobweise gestalten.
7. Hitboxen, Augenhöhe, Bodenlage und Navigation im Client kalibrieren.
8. Partikel, Sounds und Spezialangriffe auf Lesbarkeit und Performance prüfen.
9. vollständige automatisierte Suite, sauberer Build und echte Client-Abnahme.

## Abnahmekriterien

Die Arbeit ist abgeschlossen, wenn jeder der 22 Basis-Mobs eine eigenständige Begegnung, nützliche erreichbare Beute, passende Bewegung, faire Spezialeffekte, eine funktionierende Todesdarstellung und eine zur sichtbaren Gestalt passende Hitbox besitzt. Keine Basisfunktion darf Further Endgame voraussetzen. Es dürfen keine schwebenden Fremdteile, rückwärts laufenden Modelle, aufgerissenen Körperregionen, dauerhaft schwebenden Landmobs, doppelt ausgegebenen Drops oder offensichtlichen Performance-Ausreisser verbleiben.
