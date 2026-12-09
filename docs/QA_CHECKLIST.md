# UMR Release-QA

Diese Matrix trennt automatische Prüfungen von manueller Laufzeit- und Sichtprüfung.

## Automatisch vor jedem Pull Request

- [ ] python tools/verify_umr_project_truth.py
- [ ] python -m pytest -q
- [ ] ./gradlew clean build --no-daemon
- [ ] keine leeren oder syntaktisch ungültigen Laufzeitressourcen
- [ ] keine fehlenden Registry-, Renderer-, Textur- oder Meshverträge
- [ ] keine Zugangsdaten oder privaten Schlüssel

## Client

- [ ] neues Singleplayer-Spiel startet
- [ ] vorhandene Testwelt lädt
- [ ] Creative-Inventar und Spawn-Eier funktionieren
- [ ] UMR-Befehle funktionieren
- [ ] Speichern und Rückkehr ins Hauptmenü ohne Crash

## Dedicated Server

- [ ] Server startet ohne Client-only-Classloading-Fehler
- [ ] Client kann beitreten und verlassen
- [ ] Packet-Richtungen und serverseitige Wertevalidierung geprüft
- [ ] Chunk-Unload/-Reload und Save/Reload geprüft

## Mobs und Bosse

- [ ] Spawn-Bedingungen und Spawn-Eier
- [ ] Verfolgung, Navigation und Spezialangriffe
- [ ] Schwierigkeit Easy/Normal/Hard
- [ ] Drops und Progression
- [ ] Tod und Entfernung aller temporären Helfer
- [ ] Bossbar, Sounds und Partikeleffekte

## Modelle

- [ ] Vorderseite stimmt mit der Blickrichtung überein
- [ ] Textur und UVs stimmen mit der freigegebenen Quelle überein
- [ ] Skalierung und Hitbox passen
- [ ] Bodenmodelle schweben nicht und sinken nicht ein
- [ ] Lauf-, Schwimm-, Flug- und Angriffsanimationen bewegen die richtigen Teile
- [ ] keine offenen Schnitte, sichtbaren Regionswürfel oder Z-Fighting-Flächen
- [ ] mindestens Vorder-, Seiten-, Bewegungs- und F3+B-Nachweis gespeichert

## Kompatibilität

- [ ] GeckoLib-Version entspricht `gradle.properties` (aktuelle Baseline: 4.8.4)
- [ ] ohne Curios
- [ ] mit Curios 5.10+
- [ ] ohne JEI
- [ ] mit JEI 15.20+

## Survival-Update (manuell, offen)

Automatisch belegt sind die Regeln in `RitualGameTests` und `SurvivalRulesGameTests`. Im echten Spiel steht noch aus:

- [ ] jede Ablehnungsmeldung eines Rituals erscheint auf Deutsch und Englisch in der Aktionsleiste (Englisch «zu flach» geprüft)
- [x] Hilfsseelen-Allay: die drei Restzeit-Stufen sind ohne Farbunterscheidung erkennbar (Client-QA 08.12.2026)
- [x] Wurfnetz: Textur, Flugbahn, Spinnweben-Partikel beim Treffer (Client-QA 08.12.2026)
- [x] Wurzelgeist-Heilfeld ist sichtbar und heilt (Client-QA 08.12.2026)
- [x] erster Schlag auf einen korrumpierten Wirt: Partikel sichtbar (Client-QA 08.12.2026; Klang nicht angehört)
- [ ] Ortskompass mit Riesentintenherz: Walruine wählbar und gefunden
- [ ] Dedicated Server mit zwei Spielern: Ritual gleichzeitig, Gateway-Abklingzeit getrennt, Oktopus-Tausch
- [ ] Begegnungszeiten mit drei festen Seeds (Sumpf bei Nacht, Ozean, Höhlen, End-Inseln)
