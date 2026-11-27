# UMR-Kern und Further-Endgame-Trennung

## Status und Vorrang

Diese Spezifikation legt die verbindliche Reihenfolge für Useless Mobs Reworked fest. Sie hat Vorrang vor Plänen, die True-Rüstungen, Kronen, Altäre, Arenen, Endgame-Questlines oder neue Tripo-Ausrüstung unmittelbar in den derzeitigen Spielablauf einbauen.

Die vorhandene Arbeit wird nicht gelöscht. Endgame-Modelle, Referenzbilder, Rezepte, Klassen und Entwürfe bleiben erhalten, werden aber bis zur eigenen Endgame-Phase nicht weiter ausgebaut oder als Voraussetzung des Basis-UMR verwendet.

## Produktziel

UMR ist zuerst eine Mod über vollständig überarbeitete Mobs. Jeder Mob soll auch ohne zusätzliche Progression interessant sein: eigenständige KI, natürliche Bewegung, passende Animationen, lesbare Angriffe, individuelle Sounds, visuelle Effekte, sinnvolle Beute und kontrollierte Leistung.

Das optionale Further Endgame ist eine spätere Erweiterung auf diesem stabilen Fundament. Es darf weder für die Basis-Mobs erforderlich sein noch deren normale Funktion ersetzen.

## Zwei klar getrennte Ebenen

### Basis-UMR

Basis-UMR ist immer aktiv und enthält:

- überarbeitete Mobs mit eigenen Verhaltensweisen;
- natürliche und nachvollziehbare Spawns;
- korrekte Modelle, Texturen, Grössen, Hitboxen und Blickrichtungen;
- unabhängige, geschlossene Animationen ohne schwebende oder gespaltene Teile;
- lesbare Kampfankündigungen, Trefferfenster und Abklingzeiten;
- mobtypische Sounds, Partikel und Statuswirkungen;
- normale, thematisch passende Beute;
- gewöhnliche Advancements zum Entdecken und Verstehen der Mobs;
- eine vollständige Spielerfahrung ohne Altäre, True-Ausrüstung, Kronenprogression, Arenadimensionen oder Endgame-Questline.

### Further Endgame

Further Endgame wird später als weltgebundene Option umgesetzt und enthält:

- zusätzliche Endgame-Beute aus bestehenden Mobs;
- einen eigenen Endgame-Advancement-Tab;
- NPCs, Tokens, Questlines, Lore-Bücher und Altäre;
- Ausrichtungen und Umwandlungen von Grundausrüstung;
- True Void, True Celestial, True Living beziehungsweise Mystic und die spätere Balance-Stufe;
- Kampf- und Königskronen;
- schwierige Strukturen wie das abgestürzte, schleimüberzogene End-Kampfschiff;
- mehrphasige Endgame-Bosse;
- zeitlich begrenzte Arenadimensionen mit sicherer Rückkehr;
- zusätzliche Drachen- und Spätspielanforderungen.

Diese Systeme werden in der aktuellen Phase dokumentiert, aber nicht fertig implementiert.

## Aktueller technischer Bestand

Der aktive Worktree registriert derzeit folgende zentrale Kreaturen und Gegner:

- Blue Slime;
- King Slime;
- Ender Slime;
- Celestial Slime;
- Corrupted Silverfish;
- Living Boss;
- Frost Stray;
- Web Cave Spider;
- Coral Drowned;
- Octopus;
- Witch Boss;
- Helping Allay;
- Living Squid;
- Giant Squid;
- Living Glow Squid;
- Living Polar Bear;
- Living Axolotl;
- Living Ocelot;
- Living Bat;
- Rooted Husk;
- Soul Endermite;
- Void Reaper.

Projektile und reine Darstellungseinheiten wie Slime Spike und Scythe Item Entity sind keine eigenständigen Mob-Reworks, werden aber zusammen mit ihren Besitzern geprüft.

Die Existenz einer Klasse oder Registry-Eintragung entscheidet noch nicht, ob ein Mob zum Basis-UMR oder späteren Endgame gehört. Witch Boss, Living Boss, Giant Squid, Void Reaper und andere grosse Bosskandidaten bleiben erhalten, werden aber vor der Endgame-Phase nicht als verpflichtender Basisfortschritt eingesetzt.

## Aktuelle Arbeitsgrenze

Die nächste Implementierungsphase bearbeitet ausschliesslich den Basis-UMR-Kern. Für jeden registrierten Mob wird eine identische Qualitätsmatrix abgearbeitet:

1. Spawnregeln, Biome, Häufigkeit und Despawn;
2. Abmessungen, Hitbox, Augenhöhe und Bodenkontakt;
3. Quellmodell, Textur, Vorderachse und Laufzeitskalierung;
4. Bones, Gelenke, geschlossene Übergänge und Animationszyklen;
5. Idle-, Lauf-, Schwimm-, Flug-, Angriffs-, Treffer- und Todesanimationen;
6. Navigation, Zielauswahl, Gruppenverhalten und Rückkehrlogik;
7. Angriffe, Telegraphen, Schadensfenster, Abklingzeiten und Gegenstrategien;
8. Sounds, Partikel und Statuswirkungen;
9. normale Beute und seltene, aber nicht endgamepflichtige Belohnungen;
10. Serverkosten, Renderkosten, Partikellimits und Distanzreduktion;
11. Singleplayer- und Multiplayer-Verhalten;
12. automatisierte Tests und reale Client-Abnahme.

Ein Mob gilt nicht als fertig, wenn nur sein Standbild gut aussieht. Er muss sich im echten Client korrekt bewegen, kämpfen, sterben, despawnen und Beute erzeugen.

## Slime-Ausrüstung im Basis-UMR

Geeignete grössere Slime-Varianten können wie ausgerüstete Vanilla-Gegner selten sichtbare Ausrüstung tragen. Das System bleibt ein Mob-Rework und ist keine globale Stufenprogression.

Verbindliche Regeln:

- gewöhnliche geeignete Varianten verwenden ausschliesslich Leder, Kettenrüstung oder Eisen;
- grosse beziehungsweise seltene Golden-Slime-Varianten verwenden Gold oder sehr selten Diamant;
- Netherite und True-Ausrüstung kommen in diesem System nicht vor;
- mögliche Handgegenstände sind Schwert, Axt oder Harke;
- Ausrüstung ist nicht garantiert und vollständige Sets bleiben aussergewöhnlich;
- Mobgrösse, Variante, lokale Schwierigkeit und Welt-Schwierigkeitsgrad beeinflussen die Auswahl;
- Verzauberungen verwenden die tatsächliche Enchantability des Materials;
- Gold erhält dadurch häufiger und stärkere Verzauberungen als Diamant;
- Verzauberungen müssen für das jeweilige Item zulässig sein;
- Dropchancen bleiben getrennt von der sichtbaren Ausrüstungswahrscheinlichkeit und verhindern zuverlässiges Farmen mächtiger Sets;
- sämtliche Gewichte und Obergrenzen liegen in einer daten- oder konfigurationsgestützten Tabelle und werden mit Simulationen statt Einzeltests abgestimmt.

## Beute ohne Further Endgame

Jeder Mob erhält eine vollständige Basisbeute mit mindestens einem nachvollziehbaren Zweck. Endgame-Tokens, Altarstoffe, True-Aufwertungen und Questschlüssel werden im Basis-Modus nicht ausgegeben.

Falls ein vorhandener Mob derzeit überwiegend Endgame-Material dropt, erhält er eine alternative Basisbeute. Die normale Beute darf das Vanilla-Balancing nicht durch massenhaft Diamanten, Goldblöcke oder verzauberte Ausrüstung umgehen.

## Advancements und Quests

Basis-UMR darf gewöhnliche Advancements besitzen, beispielsweise für das Entdecken eines seltenen Mobs, das Überleben eines Spezialangriffs oder das Sammeln einer charakteristischen Basisbeute.

Der separate Endgame-Advancement-Tab gehört ausschliesslich zum aktivierten Further Endgame. Solange diese Erweiterung nicht implementiert ist, darf er weder den aktuellen Fortschritt bestimmen noch als Voraussetzung für Basisinhalte dienen.

NPCs, grosse Questketten, Altäre und Lore-Fortschritt werden erst zusammen mit Further Endgame umgesetzt. Kleine Basis-Hinweise oder Bestiary-artige Einträge dürfen später unabhängig davon existieren.

## Zukünftige Weltoption

Further Endgame wird später pro Welt ausgewählt:

- Singleplayer erhält eine Auswahl im Welterstellungsablauf;
- Multiplayer erhält eine eindeutige Servereinstellung vor dem ersten Weltstart;
- die Auswahl wird als versionierter Weltzustand gespeichert;
- ein späteres Umschalten erfordert einen administrativen, validierten Migrationsvorgang;
- Inhalte werden nie durch blosses Ändern einer Clientoption aktiviert;
- Registry-Einträge, die Minecraft technisch beim Start benötigt, dürfen registriert bleiben, aber ihre Spawns, Ticker, Loot-Injektionen, Trigger und Weltgenerierung bleiben im deaktivierten Modus vollständig inaktiv;
- das Deaktivieren entfernt niemals bereits vorhandene Blöcke, Items oder Spielerdaten;
- unbekannte oder alte Welten starten sicher im Basis-Modus, bis eine Migration ausdrücklich bestätigt wurde.

Diese Option wird erst in der Further-Endgame-Phase implementiert.

## Leistungsgrenzen

Basis-UMR darf nicht durch dauerhafte Fernsuchen, unlimitierte Partikel oder teure Modellberechnungen pro Frame belasten.

- KI-Suchen verwenden begrenzte Radien und gestaffelte Intervalle;
- Partikel besitzen pro Mob und Gebiet feste Budgets;
- Sounds werden serverseitig nicht in jedem Tick ausgelöst;
- Meshes und Texturen werden zwischengespeichert;
- Animationen erzeugen keine grossen temporären Objekte pro Frame;
- Spezialangriffe besitzen Abklingzeiten und maximale gleichzeitig aktive Effekte;
- Spawnzahlen berücksichtigen Mobkategorie und regionale Dichte;
- deaktivierte Endgame-Systeme besitzen keine aktiven Ticker, Spawnprüfungen oder Loot-Hooks.

## Asset- und Tripo-Stopp

Die laufende Erzeugung neuer Rüstungs-, Kronen-, Waffen- und Werkzeugreferenzen wird pausiert. Dies umfasst auch die geplanten sechs Tripo-Ansichten.

Vorhandene Dateien bleiben unverändert erhalten. Die bereits vorbereiteten Balance-, True-Void-, True-Celestial- und True-Living-Rüstungsbilder sowie die Balance-Axt werden nicht gelöscht. Der Bat Wing wird in der Basis-Mob-Politur später als separates 2D-Itembild überarbeitet, aber nicht vor der Mob- und Dropprüfung vorgezogen.

## Dokumentation des späteren Endgames

Parallel zur Basisarbeit entsteht ein nicht ausführbarer Endgame-Backlog. Er dokumentiert:

- Herkunft jedes Grundmaterials und jedes Ausrüstungsteils;
- Abhängigkeiten zwischen Mobs, Strukturen, NPCs, Altären und Bossen;
- Quest- und Advancement-Reihenfolge;
- Regeln für Ausrichtungen, Umwandlungen und erhaltene Fähigkeiten;
- End-Kampfschiff, Arenen und Rückkehrsicherheit;
- Bossphasen, Gruppen-Skalierung und Belohnungen;
- Lore, Bücher und visuelle Sprache;
- Migration und Aktivierung pro Welt.

Dieser Backlog ist keine Autorisierung, die Systeme während der Basisphase bereits zu aktivieren.

## Verifikation

Die Basisphase wird mit folgenden Nachweisen abgeschlossen:

- Registry-zu-Mob-Inventar ohne fehlende Kreaturen;
- automatisierte Verträge für Dimensionen, Spawnregeln, Loot und Ressourcenzuordnung;
- Modell- und Animationsprüfungen für jeden Mob;
- Simulation der Slime-Ausrüstungs- und Verzauberungsverteilung;
- sauberer Build und vollständiger Release-JAR-Test;
- echter Clienttest in Singleplayer und lokalem Multiplayer;
- Performancevergleich mit vielen gleichzeitig geladenen Mobs;
- Kontaktbilder beziehungsweise kurze Aufnahmen der Bewegungs- und Kampfabnahme;
- keine Abhängigkeit der Basis-Mobs von deaktivierten Endgame-Daten.

## Reihenfolge

1. Aktuellen Mob-, Spawn-, Loot-, Animations- und Effektbestand vollständig inventarisieren.
2. Releaseblocker wie kaputte Modelle, falsche Achsen, Hitboxen und fehlende Ressourcen beheben.
3. Jeden Basis-Mob einzeln spielerisch und technisch abschliessen.
4. Gemeinsame Spawn-, Drop-, Ausrüstungs-, Sound- und Leistungsregeln abstimmen.
5. Basis-Advancements ergänzen und den Release vollständig prüfen.
6. Erst danach einen separaten, vom Benutzer erneut freizugebenden Further-Endgame-Umsetzungsplan erstellen.
