# UMR 1.0.0: Release-QA

Stand vom 30.11.2026. Worktree `corrupted-silverfish-v3`, Branch `feature/corrupted-silverfish-v3`.

- **JAR:** `release/1.0.0/usless_mobs-1.0.0.jar`, 7'472'476 Bytes (nach der Bereinigung vom 30.11.2026; vorher 22'508'944 Bytes, SHA-256 `19D20C1D…1A3A`).
- **SHA-256:** `A5085DAA24BEDDD31D5ABC351ED9A1CB02B50007AF42B00483433E6B1FBDDC0E`
- **Umgebung:** Minecraft 1.20.1, Forge 47.4.16. Pflicht sind GeckoLib 4.8.4 und TerraBlender 3.0.1.10, optional Curios und JEI.

## So wurde geprüft

Geprüft wurde im echten Client (`runClient`, Entwicklungsumgebung) mit dem Prüftreiber `ReleaseAuditQa`, der nur in der Entwicklungsumgebung läuft:

```
gradlew runClient -PumrQaRelease=20261130 -PumrQaExit=true                          # Repath aus
gradlew runClient -PumrQaRelease=20261130 -PumrQaReleaseRepath=true -PumrQaExit=true # Repath an
```

Jeder Lauf legt eine frische Welt an: normal, Überleben, Schwierigkeit «Normal», Seed 20261130. Der Treiber schreibt `RQA_`-Zeilen ins Log.

Logs liegen in `run/logs/`:
- `umr-rqa-core-run1.log`: erster Lauf, vor den Korrekturen
- `umr-rqa-core-run2.log`: Lauf mit den Korrekturen
- `umr-rqa-repath.log`

Screenshots liegen in `run/screenshots/umr-rqa-*.png`:
- Kreativ-Tabs: `umr-rqa-core-tab-*`
- Biome: `umr-rqa-core-biome-*`
- Kämpfe: `umr-rqa-core-fight-*`
- Repath: `umr-rqa-repath-*`

## Ergebnisse mit Repath aus (Lauf 2, Endstand)

| Prüfung | Ergebnis |
|---|---|
| Laden | Ohne Fehler. Die einzige UMR-Warnung ist «refmap could not be read», ein bekannter Hinweis der Entwicklungsumgebung. Die Release-JAR enthält die Refmap. |
| Datenpakete | `usless_mobs_repath` ist verfügbar, aber nicht ausgewählt (`repath_enabled=false`). |
| Rezepte | 13 UMR-Rezepte. Keines stellt einen Repath-Gegenstand her, keines braucht eine Repath-Zutat. |
| Fortschritte, Loot | 1 Fortschritt (`slime_hunter`) und 15 Loot-Tabellen. Im Log stehen keine Parse- oder Validierungsfehler. |
| Sprache | Alle 399 Schlüssel registrierter Inhalte sind in en_us und de_de vorhanden: Items, Blöcke, Entitäten, Effekte, Verzauberungen, Biome, Schadensarten, Tasten, Tabs und Untertitel. Es gibt kein «ß». |
| Sounds | Alle 170 Sound-Events haben einen sounds.json-Eintrag. Es gibt keine «missing sound»-Meldung für UMR. |
| Kreativ-Tabs | Drei UMR-Tabs: Items 6, Kampf 4, Mobs 44. Die Vanilla-Tabs zeigen 0 Repath-Gegenstände. |
| Beute | Getötet wurden 18 Kern-Mobs je 4-mal und 10 Vanilla-Mobs je 25-mal, alle vom Spieler. Dabei fiel **kein** Repath-Gegenstand. Der Naturkristall fiel bei Tintenfisch, Fledermaus und Eisbär nicht mehr. Die Kern-Drops kamen wie erwartet. |

### Natürliche Spawns

Der Spieler besuchte 12 Biome je etwa 25 bis 50 Sekunden, nachts. Gezählt wurde mit `FinalizeSpawn` (natürlich oder bei der Chunk-Erzeugung):

- Blauer Schleim: Sumpf und Dschungel
- Frost-Stray: Schneeebene und Eiszapfen
- Lebender Eisbär: Eiszapfen, beim Erzeugen der Chunks
- Lebende Fledermaus: in Höhlen überall
- Korallen-Ertrunkener: durch Umwandlung, 4-mal
- Lebender Kalmar: Ozeane
- Lebender Leuchtkalmar: Höhlenwasser, Grosse Unterwasserhöhle
- Lebender Axolotl: Grosse Unterwasserhöhle
- Ender-Schleim: End-Hochland, 9-mal
- Oktopus: warmer Ozean (in Lauf 1)
- Riesen-Leuchtkalmar: UMR-Tiefsee (in Lauf 1)

Verwurzelter Husk und Netz-Höhlenspinne wurden in der kurzen Stichprobe nicht beobachtet. Ihre Biome und Platzierungsregeln sind im Log bestätigt (`RQA_SPAWN_CONFIG`). Sie haben bewusst ein niedriges Gewicht neben Husk bzw. den Höhlenmonstern.

Ohne natürlichen Spawn bleiben diese Mobs, und zwar so gewollt:
- Korrumpierter Silberfisch: versteckt in Gestein
- Seelen-Endermilbe: Gateway-Perle
- Ozelot und Allay: werden angeworben bzw. umgewandelt
- Riesenkalmar: bewacht die Walruine

### Angriffe und Fähigkeiten

Jeder Mob wurde in einer Arena gegen den Spieler gespawnt. Der Spieler hatte Resistenz V, die Ereignisse zählen trotzdem.

- **Blauer Schleim:** 14 Treffer mit Schadensart `slimed` und Langsamkeit
- **Ender-Schleim:** Treffer mit Schwebe- und Schwäche-Effekt
- **Korrumpierter Silberfisch:** 7 Treffer mit Dunkelheit, Abbaulähmung und Langsamkeit
- **Frost-Stray:** Eispfeile, 4 Treffer, Langsamkeit
- **Netz-Höhlenspinne:** 6 Treffer mit Gift, Langsamkeit und Abbaulähmung
- **Korallen-Ertrunkener:** in Lauf 1 Nahkampf und 3 Wassergeschosse, in Lauf 2 nur Nahkampf
- **Verwurzelter Husk:** 5 Axthiebe
- **Lebende Fledermaus:** Biss mit Gift und Blindheit
- **Lebender Eisbär:** 7 Sprintangriffe
- **Seelen-Endermilbe:** 8 Treffer mit Verdorrung
- **Lebender Ozelot:** greift das vom Besitzer markierte Ziel an, 4 Treffer, das Ziel leuchtet
- **Lebender Axolotl:** Blasenstoss mit 3 Wassergeschossen gegen einen Ertrunkenen
- **Riesenkalmar:** Tinte (Dunkelheit), Griff mit 9 Schaden
- **Riesen-Leuchtkalmar:** Leuchtblitz (Blindheit, Leuchten) und Tinte
- **Lebender Kalmar und Leuchtkalmar:** wehren sich bei Treffern mit Tinte bzw. Blitz (Blindheit, Leuchten)
- **Oktopus:** zog sich in der Arena zurück und biss nicht. Sein Biss wirkt nur unter 3,2 Blöcken. Im Spiel ist er früher bestätigt (siehe UMR_V2_PLAN).
- **Hilfsseelen-Allay:** nur gespawnt, ohne Kampf. Er ist ein Begleiter.

## Ergebnisse mit Repath an

- Das Paket ist ausgewählt.
- Rezepte: 118, davon 105 Repath-Rezepte.
- Fortschritte: 25.
- Die Kreativ-Tabs zeigen 299 Repath-Einträge.
- Die Bosse King Slime, Celestial Slime, Void Reaper, Lebenswächter und Hexe des Lebens greifen an (Schleimstacheln, Tränke, Verdorrung, Schwebe).
- Kein Absturz, keine Fehler.

## Statische Prüfungen

- `python tools/verify_umr_project_truth.py`: PASS
- `pytest tools/tests -q -p no:cacheprovider`: 1020 bestanden, 165 übersprungen, 0 rot.
- `python tools/verify_release_jar.py release/1.0.0/usless_mobs-1.0.0.jar`: PASS mit 106 Pflichteinträgen.
- JAR-Inhalt:
  - keine `.md`-, `.bbmodel`-, Python- oder QA-Kandidaten-Dateien
  - der Manifest-Eintrag `MixinConfigs` ist vorhanden, dazu die Refmap
  - das Repath-Paket liegt unter `repath/` (154 Einträge)
  - `mods.toml` meldet Version 1.0.0 und die Lizenz GPL-3.0-only
- Die Entwicklungstreiber prüfen alle `!FMLEnvironment.production` und laufen nur mit ihrer `umr.qa.*`-Property. Betroffen sind `BlockbenchMobQa`, `BlockbenchItemQa`, `WorldgenStructureQa`, `UmrUiQa` und `ReleaseAuditQa`. `BackgroundVisualQa` ist neu ebenfalls an die Production-Prüfung gebunden.

## Bekannte Punkte

1. **JAR-Grösse:** Erledigt am 30.11.2026. Das alte Tripo-Mesh des Silberfischs (`corrupted_silverfish.png` 13 MB, `corrupted_silverfish.mesh` 6 MB) und verwaiste Assets sind entfernt; die JAR ist jetzt 7,5 MB gross. Nachprüfung siehe «Nachtrag Bereinigung» unten.
2. **Getestet nur in der Entwicklungsumgebung:** Die Release-JAR selbst lief nicht in einer echten Forge-Installation. Sie lief also weder im Launcher-Profil noch auf einem Dedicated Server. Sie ist nur inhaltlich geprüft.
3. **Zwei Spawns ohne Sichtung:** Verwurzelter Husk und Netz-Höhlenspinne erschienen in der Stichprobe nicht natürlich, siehe oben. Die Spawn-Gewichte sind eine erste Einstellung und sollten im Spiel abgestimmt werden.
4. **JEI:** JEI listet weiterhin alle registrierten Gegenstände. Repath-Gegenstände sind dort also auch ohne Repath sichtbar, aber ohne Rezept.
5. **Repath mitten im Spiel einschalten:** Wird Repath in einer laufenden Welt mit `/datapack enable` aktiviert, zeigen die Kreativ-Tabs die Repath-Gegenstände erst nach dem erneuten Betreten der Welt.
6. **Noch nicht gehört:** Andrins Hörprobe der eigenen Sounds steht noch aus (siehe UMR_V2_PLAN).
7. **Spielinhalt für später:** Bosse, Quests und Pfade (Repath) sind für später vorgesehen. Sie laufen, sind aber nicht abgestimmt.
## Nachtrag Bereinigung (30.11.2026)

Auf Andrins Anweisung wurden alle Tripo-Modelle und unnötigen Dateien entfernt (Commits `d85bd54`, `4497f66`, `92af6b8`, `03bab24` und der Doku-Commit danach). Die JAR wurde neu gebaut und ersetzt.

- `./gradlew build`: erfolgreich. `python tools/verify_release_jar.py`: PASS mit 102 Pflichteinträgen; das alte Mesh ist jetzt verboten statt Pflicht.
- `python tools/verify_umr_project_truth.py`: PASS (`legacy_tripo_mesh=removed`).
- `pytest tools/tests -q -p no:cacheprovider`: 916 bestanden, 2 übersprungen, 0 rot.
- Client-QA (`runClient`, `run-blockbench-mob-qa.ps1`) nach der Bereinigung: Corrupted Silverfish (idle, walk, attack, hurt, death), Oktopus (attack, ink), Netz-Höhlenspinne (attack, web_cast), Verwurzelter Husk (attack). Alle mit `BBQA_DONE`, 9 bis 11 Aufnahmen pro Mob, keine GeckoLib-, Textur- oder Animationsfehler im Log. Geprüft in der Entwicklungsumgebung, nicht mit der Release-JAR in einer echten Forge-Installation.
