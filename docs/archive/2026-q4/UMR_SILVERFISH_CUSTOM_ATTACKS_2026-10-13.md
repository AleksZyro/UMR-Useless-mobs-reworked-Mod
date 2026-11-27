# Silberfisch: eigene Kristall-Attacken

Auftrag: «mache costum attaken». Zwei zusätzliche echte Server-Attacken, kein neues Modell, kein Texturwechsel und kein Deployment. Minecraft 1.20.1 / Forge 47.4.16 / GeckoLib 4.8.4.

## Verhalten

| Attacke | Auslösung | Vorwarnung | Wirkung | Abklingzeit ab Start |
| --- | --- | --- | --- | --- |
| Kristall-Sprungbiss | Sichtbares Ziel in 2,25–5,5 Blöcken, höchstens ein Block Höhenunterschied; Boden, nicht im Wasser/als Passagier | 10 Ticks / 0,5 s, Kristallton und markierte feste Sprungrichtung | Physischer Sprung mit Vanilla-Kollision; während Tick 10–18 höchstens ein Kontaktversuch auf das ursprüngliche Ziel. Normaler Bissschaden (Basis 3), vorhandene Biss-Debuffs und zusätzlicher Rückstoss | 120 Ticks / 6 s |
| Kristall-Schockwelle | Sichtbares Ziel höchstens 2,75 Blöcke entfernt, gleiche Bodenbedingungen | 16 Ticks / 0,8 s, Kristallton und zweimaliger Ring mit Radius 3 | Einmalig 4 Rohschaden, 40 Ticks Langsamkeit I und Rückstoss; nur ursprüngliches Ziel sowie angreifbare Spieler im 3D-Radius 3 mit Sichtlinie | 160 Ticks / 8 s |

Sekunden gelten bei 20 TPS. Beide Spezialattacken teilen zusätzlich 50 Ticks Startsperre. Schockwelle hat im Überschneidungsbereich Vorrang. Der normale Nahkampfbiss bleibt während der Spezial-Abklingzeiten erhalten; während Vorbereitung/Aktion/Erholung sperrt das höher priorisierte Goal Bewegung/Blick/Sprung gegen den Vanilla-Nahkampf. Gesamtdauer 28 bzw. 30 Ticks.

Seitliches Ausweichen verändert die einmal festgelegte Sprungrichtung nicht. Schaden am Silberfisch, Zielwechsel/-verlust, Tod, Entfernung, NoAI, Wasser, Passagierstatus oder die bestehende Flucht-Teleportation brechen ab; Abbruch setzt die Abklingzeiten nicht zurück. Nach Speichern/Neuladen werden keine vorbereiteten Attacken fortgesetzt; Cooldowns sind wie das Goal nur für die geladene Entity-Instanz gespeichert.

Keine Blockzerstörung, keine Explosion, keine neuen Projektile oder Registrierungen. Silberfische, Verbündete, kreative und zuschauende Spieler sind ausgeschlossen. Unbeteiligte Tiere sind keine zusätzlichen Schockwellen-Ziele. Geblockter/abgewiesener Schaden wendet auch keinen neuen Debuff/Rückstoss an. Jeder Mob hat eigenen Zustand und eigene Cooldowns.

## Darstellung und Grenzen

Serverseitige Vanilla-Sound-/Partikelpakete, bestehende GeckoLib-Attackentrigger und normale Entity-Bewegung. Keine neuen Custom-Netzwerkpakete, keine Client-Klassen im gemeinsamen Kampfcode. Das entspricht der vorhandenen [Forge-1.20.1-Entity-Synchronisierung](https://docs.minecraftforge.net/en/1.20.1/networking/entities/); der konkrete Goal-Lebenszyklus wurde zusätzlich im lokalen gemappten 1.20.1-JAR geprüft.

Maximal 70 neue Partikel für eine vollständige Schockwelle bzw. 33 für einen erfolgreichen Sprungbiss, zusätzlich zur unveränderten Aura/Schrittlogik. Keine persistenten Partikel-Entities. Unsichtbarkeit unterdrückt die neuen Partikel, Silent wird vom vorhandenen Soundpfad beachtet. Keine gemessene FPS-Aussage.

Der bestehende Runtime-Attackclip wird beim Treffer/Schockwellenauslösen ausgelöst; keine neuen Keyframes, keine behauptete Übereinstimmung des sichtbaren Kieferkontakts mit dem Schadenstick. Das akzeptierte sparsame V06-Modell bleibt ein separater Kandidat, die tatsächliche Runtime weiterhin das durch den Projektprüfer bestätigte Tripo-Modell. Kein Modell-/Textur-/Renderer-/Clip-Austausch.

## Verifikation

- Erster vollständiger Build mit acht neuen Tests: alle 24 erforderlichen GameTests bestanden.
- Review anhand lokaler Vanilla-Bytecodes fand: `Mob` initialisiert Goals nur serverseitig. Abbruch beim Tod deshalb null-sicher gemacht, ohne Client-Klassen zu laden.
- Zweiter vollständiger Lauf: 26 Tests bestanden. Danach reentranten Abbruch durch sofortigen Rückschaden abgesichert: Referenz vor dem Schadensaufruf lokal gehalten, keine verspäteten Nova-Debuffs nach Abbruch.
- Finaler `clean build runGameTestServer`: alle 28 erforderlichen Tests bestanden, Exit 0, 1 min 12 s; Server beendet. Zwölf neue Attackentests plus 16 vorhandene Tests. Drei neue Tests nutzen den echten unveränderten Goal-Selector; die übrigen steuern das echte Goal in einer Serverwelt kontrolliert. Zwei Gegenangriffs-Fixtures führen tatsächlichen Schaden in beide Richtungen aus. Fertiges Mod-JAR enthält AttackGoal, aber keine GameTest-Klassen.
- Getestet: Vorwarnzeit, einzelner Treffer, Schockwellen-Cooldown, Deckung, Entkommen, unbeteiligte Tiere, feste Sprungrichtung, Kontaktgrenze, Treffer-/Zielwechsel-Abbruch, NoAI/Tod/Entfernung, zwei unabhängige Mobs, echte KI-Auswahl, physischer Sprungtreffer und eine während der Vorbereitung errichtete Wand. Keine Dummy-Schadensimplementierung.
- 30 vorhandene Vanilla-OGG-Dateien einschliesslich neuem Amethyst-Chime gegen Assetindex/SHA-1 geprüft. Projekt-Truth vor/nach bestanden.
- Erster Build lud trotz `--offline` Vanilla-Sprachassets nach; zweiter Lauf hatte `downloadAssets UP-TO-DATE`. Keine zusätzliche Bibliothek installiert.
- Client-Sicht-/Hörprüfung, Mehrspieler-Empfang und Spielbalance mit echten Spielern bleiben offen. Kein Release-/Modellfreigabe-Pass aus Server-Tests ableiten.

Testbefehl im kanonischen Worktree:

```powershell
& 'C:/Program Files/Eclipse Adoptium/jdk-17.0.20.101-hotspot/bin/java.exe' `
  '-Dorg.gradle.java.home=C:/Program Files/Eclipse Adoptium/jdk-17.0.20.101-hotspot' `
  '-classpath' 'gradle/wrapper/gradle-wrapper.jar' 'org.gradle.wrapper.GradleWrapperMain' `
  '--offline' '--no-daemon' '-I' 'tools/visual_qa/silverfish-attacks-test.gradle' `
  'clean' 'build' 'runGameTestServer'
& tools/visual_qa/Test-SilverfishSoundAssets.ps1
```

Isolierte Testwelt und Logs: `output/silverfish-custom-attacks-20261013/`. Vorige Entity, Projektstand und Manifest dort unter `before/` gesichert. Vorige Belege werden im Kandidatenmanifest erhalten, die veränderte Entity-Referenz auf den aktuellen SHA aktualisiert. Gameplay bleibt wegen fehlendem Client-Pass `in_progress`, Promotion blockiert.

Finale SHA-256:

- AttackGoal: `caeb5bc7a74282c9e6410226b349bf764b090181b0393e7f5adc4ef8f7cf83cd`
- Entity: `21c9d0d71d863efa7a9e2ca572be7afca8fb6ab7ece386f2582897802e6d90cd`
- Neue GameTests: `49ba5a5f38c3f7608d79d1db9c89b2fd70fc4b2ac0ce9a63bfdfa3bdd26062c9`
- Finales Build-/Testlog `build-and-gametest-3.log`: `b08a967f9448b3441d9c85361969e07732c8646ad48f71b8ccddacd2fd5c5c2a`
- Gebautes, nicht installiertes JAR: `6a24b73d5832ab7f31370def78290d683552e2d4d1258e9f2b6d1aa536482758`, 115'999'897 Bytes.

Manuelle Client-Abnahme: Beide Spezialattacken in einer Testwelt provozieren; Vorwarnung sehen/hören, seitlich ausweichen bzw. Radius verlassen, Wanddeckung nutzen, während Vorbereitung zurückschlagen; Silent/Invisible, Creative/Spectator und zwei Spieler prüfen. Bestehendes V06-Modell nicht nebenbei promoten.
