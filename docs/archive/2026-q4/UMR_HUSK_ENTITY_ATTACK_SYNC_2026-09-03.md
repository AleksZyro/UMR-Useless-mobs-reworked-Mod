# Husk: echte Angriffe mit synchronisierter nativer Axtanimation

## Änderung

Der ausdrückliche Entwicklungsmodus `-AttackStudy axe_entity` verbindet den
vorhandenen einmaligen Zwölf-Tick-Clip mit `RootedHuskEntity.AXE_TICKS`.
Der neue öffentliche Dauer-Getter gibt dieselbe vorhandene Dauer zurück;
Schaden, Kontaktprüfung und Abbruchlogik wurden nicht neu berechnet.

Der Controller übernimmt während der laufenden passenden Angriffsanimation
den synchronisierten Mob-Fortschritt. GeckoLib behält seine Interpolation,
Initialisierung und Idle-Uhr. Der bisherige `axe_strike`-Vorschauloop bleibt
getrennt. Aufnahme-Metadaten unterscheiden beide ausdrücklich.

Nur der vollständige native Husk-Kandidat mit HeadStudy/BodyStudy/LimbStudy
ist zugelassen. MaterialStudy bleibt ausgeschlossen. Normale Spielrenderer,
Produktionsmodelle und Texturen bleiben unverändert.

## Tatsächliche Clientprüfung

- Der erste Sandbox-Versuch scheiterte beim Gradle-Download vor Minecraft.
- Mit genehmigtem Benutzer-Cachezugriff: `rooted-husk-gecko-entity-v2-20260903`
  erfolgreich, zwölf aktuelle Aufnahmen und gesicherte Originaleingaben.
- Zweiter Lauf `rooted-husk-gecko-contact-20260903` erfolgreich, 1m 25s,
  ebenfalls zwölf Aufnahmen. Ressourcen nach dem Build hashverglichen,
  Szene aufgeräumt und Hitboxanzeige wiederhergestellt.
- Je Lauf drei echte Treffer: jeweils 10,824 Schaden gegen den gepanzerten
  Vanilla-Husk als Ziel. Serverfortschritt jeweils 0,6666666, also Tick 8/12.
  Endgesundheit 967,5281; kein künstliches Auslösen von Schaden.
- Laufende Clip-Zeit passt in den gespeicherten Frames bis 0,00001 Tick zum
  Mob-Zustand. Animierte Bone-Rotationen stimmen innerhalb 0,000002 Radiant
  mit den interpolierten Autoren-Keyframes überein. Je Frame ein Axt-Aufruf
  am rechten Handanker.

Die Gegenseiten wurden tatsächlich angesehen: erste Serie 65/68/178/122,
Kontaktserie 69/179. In den Kontaktbildern steht die Klinge am Kopfbereich
des Ziels und dessen Trefferreaktion ist sichtbar. Die Armteile bleiben in
diesen Bildern verbunden, Füsse bleiben am Boden. Kein zusätzlicher
Renderer-Flip erforderlich für diese stehende Angriffsausrichtung.

Wichtig: Dateinummern sind keine Animationszeit. Kontaktbild 69 liegt bei
Controller-Tick etwa 8,00 und 179 bei 8,08. Bild 119 liegt dagegen noch bei
7,00. Netzwerk-/Tick-Reihenfolge schwankt; Metadaten sind für die Phasenzuordnung
massgebend, nicht die geplante Aufnahmezeit. Initialisierungsframes können
noch auf Tick null stehen.

## Wiederholung

Abschlussprüfungen: 169 fokussierte Python-Tests bestanden. Der echte
GameTestServer besteht alle neun registrierten Pflichtfälle (sieben
Husk-Kontakt-/Abbruchfälle und zwei Ozelot-Dimensionsfälle im normalen Modus).
Build erfolgreich in 1m 1s. Das frische Protokoll ist als `gametest.log`
in der Kontaktserie gesichert, SHA-256
`1BE15943B92B8CADF38A769A7C416C68B82E0998C488627AEB7565F43D0E924D`.
Der Projekt-Wahrheitscheck besteht ebenfalls. Die beiden früher blockierten
Materialpaketierungstests sind nicht Bestandteil dieser Python-Auswahl.

```powershell
& tools/visual_qa/run-gecko-idle-review.ps1 -ReviewName unique-husk-entity-review -Mob rooted_husk -HeadStudy -BodyStudy -LimbStudy -AttackStudy axe_entity
```

`tools/tests/test_husk_entity_attack.py` prüft Parametergrenzen, einmalige
Zustandsanbindung und beide gesicherten Echtläufe einschliesslich
Autoreninterpolation, drei Treffern und zwei tatsächlichen Kontaktframes.

## Nicht als fertig ausgeben

Kontrollierte Angriffe auf ein stehendes Ziel, keine autonome Kampf-KI,
kein Multiplayer-Test und keine dreidimensionale Durchdringungsprüfung.
Die vollständige Rückkehr zur Idle-Pose ist in dieser Bildserie noch nicht
enthalten. Start-/Abbruchübergänge, Lauf/Hurt/Death, Handgriff-Weltmatrix,
bewegliche Ziele, allgemeine Vorwärtsnavigation und Modell-/Texturqualität
bleiben offene Qualitäts-Gates. Keine Blockbench-UI-Prüfung.

Die gesperrte Materialpaketierung wurde weder ausgeführt noch umgangen.
Kein Commit, Push, Release oder Austausch der normalen Spielmodelle.
