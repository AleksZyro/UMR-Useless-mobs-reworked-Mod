# Silberfisch: eigene Kristalleffekte und Sounds

## Ergebnis und Grenze

Eigene Client-Partikel und 16 selbst synthetisierte OGG-Dateien für den Corrupted Silverfish implementiert. Keine umgestimmten Vanilla-Aufnahmen als Ersatz. Minecraft wurde auf den ausdrücklichen Wunsch «Noch nicht neu starten» **nicht** geschlossen, neu gestartet oder neu geladen. Der laufende Client verwendet weiterhin die bisherige Version; die neuen Registrierungen benötigen den nächsten Clientstart. Kein Sicht-, Hör-, Ressourcen-Reload- oder Mehrspieler-Pass für die neuen Effekte behauptet.

Kanonischer Worktree: `slime/.worktrees/corrupted-silverfish-v3`. Minecraft 1.20.1, Forge 47.4.16, offizielle 1.20.1-Mappings, GeckoLib 4.8.4, Java 17. Der UMR-Gameplay-Skill bestimmt die Trennung: Schaden und Auslöser bleiben auf dem Server, Darstellung ausschliesslich auf dem Client, Freigabe bleibt ohne echten Clientnachweis offen.

## Eigene Gestaltung

- `silverfish_shard`: kleine kantige violett-magenta Kristallsplitter mit heller Kante, Schwerkraft und Drehung. Vier Animationsframes, davon zwei bewusst identische Seitenansichten für die Folge breit–Seite–Kante–Seite.
- `silverfish_spark`: kleine auslaufende Kristallfunken für Aura, Kontakte, Flucht und Sprungspur.
- `silverfish_rune`: flache gezackte Bodenmarkierung mit wanderndem Lichtkern. Verwendet die bestehenden Vorwarnpositionen und den echten Nova-Radius von drei Blöcken.
- `silverfish_pulse`: flache, expandierende und zerbrechende achteckige Schockwelle. Rein visuell; der Schaden bleibt zum bestehenden Auslösezeitpunkt sofort im bestehenden Radius wirksam.

Je vier eigene Pixel-Sprites, 16×16; nur die Schockwelle 32×32. Gemeinsamer normaler transparenter Partikelatlas, kein eigener Renderpass, kein zusätzliches Entity pro Partikel. Splitter höchstens 20 Ticks, Funken 18, Runen 12, Schockwelle 8. Partikellimit nicht umgangen. Aura auf zwei Funken je 16 Ticks reduziert, bestehende vier-Tick-Grenzen für Schritt-/Kontaktbursts erhalten. Sprungspur alle zwei Ticks während des kurzen Kontaktfensters. Das ist ein begrenztes Design, kein gemessener FPS-Pass.

Zehn Soundereignisse mit 16 Varianten: Ambient 3, Treffer 2, Biss 2, Flucht 1, Tod 1, Schritte 3, Aufladen 1, Sprung 1, Nova 1, Panik 1. Originale mathematische Mischung aus kurzen Chitinimpulsen, körnigem Rascheln, metallisch-kristallinen Resonanzen und Luftbewegung; keine externen Samples. Mono, 44,1 kHz, OGG/Vorbis, zusammen 119236 Bytes. Vorbis verlustbehaftet; dekodierte Spitzen und RMS zusätzlich geprüft, nicht nur Dateiendungen. Lautstärke und Klangwirkung im Spiel bleiben subjektiv ungeprüft.

Produzent: `tools/visual_qa/build_silverfish_custom_fx.py`, mit lokal vorhandenem NumPy/Pillow und Blenders vorhandener libsndfile-DLL. Keine neue Abhängigkeit installiert, kein kostenpflichtiger Dienst. Vorschau `output/silverfish-custom-fx-20261013/custom-sounds-preview.wav` enthält die erste Ambient-, Todes-, Auflade-, Sprung- und Nova-Variante in der Profilreihenfolge des Generators. Keine simulierte Ingame-Aufnahme.

## Integration und unverändertes Verhalten

Registrierungen in `net.mysith.registry.ModParticles` und `ModSounds`; Provider nur im vorhandenen `Dist.CLIENT`-Subscriber `ClientSetup`. `SilverfishCrystalParticle` ist eine echte `TextureSheetParticle`-Implementierung. Servercode referenziert keine Clientklassen. Bestehende Minecraft-Partikelpakete transportieren nur die registrierten Typen und Positionen.

`CorruptedSilverfishEntity` ersetzt Amethyst-/Sculk-/Dust-Layer durch eigene Assets. Schritte, Biss, Flucht, Aufladen, Sprung, Nova und Panik verwenden eigene Ereignisse. Treffer und Tod laufen einmal über die bestehenden `LivingEntity`-Soundhooks; der visuelle Emitter spielt diese nicht nochmals. Vanilla-Todesrauch entfällt. Tageslicht-Schwäche/Verlangsamung behalten ihre Wirkung, zeigen aber keine normalen Trankblasen mehr. Fremde Trankeffekte und die gerufenen normalen Vanilla-Silberfische sind nicht global verändert.

`CorruptedSilverfishAttackGoal` ersetzt ausschliesslich Vorwarnpartikel und ergänzt die kurze Sprungspur. Schaden, Cooldowns, Abbruchbedingungen, Linienprüfung, Hitbox, Bewegung und Animationscontroller unverändert. Unsichtbare Mobs senden keine eigenen visuellen Bursts; Silent wird von den Soundhooks respektiert. Keine neuen Spezialpakete oder dauerhaften Effektaufgaben.

V07-Modell/Geo, V06-Mob-Atlas und alle Clips bleiben SHA-exakt unverändert; neue Partikelbilder sind separate, ausdrücklich beauftragte Ressourcen. Keine Ozelot-Ressource verändert. Alle nicht zum Silberfisch gehörenden `sounds.json`-Definitionen semantisch identisch zur Ausgangssicherung.

## Prüfung

- `clean build runGameTestServer`: erfolgreich, alle 37 erforderlichen Forge-Servertests bestanden. Umfasst Schaden/Kontakt, Unterbrechungen, Hitbox/Navigation, Tod/Entfernung, Silent, pro-Mob-Budgets und dedizierte Registrierung ohne Clientklassen.
- Finales `build`: erfolgreich nach einer reinen Einrückungskorrektur. Kein Clientstart.
- Erneuter finaler Servertestlauf: alle 37 Tests bestanden, jetzt zusätzlich mit der ausdrücklichen Prüfung, dass der erste Treffer und der Tod exakt einmal ihren jeweiligen eigenen Sound auslösen. `final-gametest.log`; Clientprozess 31408 lief danach weiterhin seit 17:26:31 Ortszeit.
- 26 gezielte Python-Tests bestanden: eigene Audioverweise/Vorbis-Header, Sprite-/Provider-Verträge, unveränderte Modellressourcen und Rückenplatten, positive und absichtlich fehlende JAR-Ressourcen.
- Tatsächlicher JAR-Vertrag: 90 erforderliche Einträge vorhanden; keine GameTests oder Client-QA-Helfer im Produktions-JAR.
- Alle 16 OGGs erneut vollständig dekodiert; 32 erzeugte Binärassets anhand ihrer SHA-256 geprüft und byteexakt mit dem JAR verglichen; alle vier Partikelbeschreibungen ebenfalls im JAR rückgelesen. Siehe `asset-readback.json` mit Pegeln und JAR-Hash.
- Projekt-Wahrheitscheck bestanden: V07, 23 Bones, 69 Cuboids, 414 Quads, 828 Dreiecke, 256×128, Skala 0,90, Körperbreite 0,99, Gang 3×. Das ist kein neuer visueller Laufnachweis.
- Erste neue Python-Probe: drei falsche Testannahmen zu Ressourcenwurzel, lokalem Variablennamen und absichtlich wiederholtem Seitenframe erkannt und berichtigt; kein fehlerhafter Mod-Build daraus abgeleitet. Finale Probe ohne Warnungen bestanden. Gradle meldet bestehende Deprecations; keine allgemeine Warnungsfreiheit behauptet.

Belege unter `output/silverfish-custom-fx-20261013/`: `before/`, `generated-assets.json`, `asset-readback.json`, `build-and-gametest.log`, `final-build.log`, `final-gametest.log`, `python-tests.log`. Die ursprüngliche Entity-Datei wird als historische Rig-Evidenz unter `before/` erhalten, nicht still auf einen neuen Hash umgedeutet. Neues Gameplay-/Client-QA-Manifest weiterhin `in_progress`, Promotion blockiert.

Reproduktion aus dem kanonischen Worktree (PowerShell; kein Clientstart):

```powershell
& 'C:/Program Files/Eclipse Adoptium/jdk-17.0.20.101-hotspot/bin/java.exe' '-Dorg.gradle.java.home=C:/Program Files/Eclipse Adoptium/jdk-17.0.20.101-hotspot' '-classpath' 'gradle/wrapper/gradle-wrapper.jar' 'org.gradle.wrapper.GradleWrapperMain' '--offline' '--no-daemon' '-I' 'tools/visual_qa/silverfish-custom-fx-test.gradle' 'clean' 'build' 'runGameTestServer'
python -m pytest -q tools/corrupted_silverfish_v5/tests/test_sound_identity.py tools/tests/test_silverfish_custom_fx.py tools/tests/test_verify_release_jar.py tools/tests/test_silverfish_v07.py
python tools/verify_release_jar.py build/libs/usless_mobs-1.0.0-alpha.3.jar
python tools/verify_umr_project_truth.py
```

Nach ausdrücklicher Neustartfreigabe offen: echter Forge-Client mit allen vier Partikelprovidern, Soundlautstärke/Distanz und Varianten anhören, Vorwarn-/Kontaktlesbarkeit im Kampf prüfen, flache Effekte auf Stufen/Hängen beobachten, Ressourcen-Reload und Mehrspielerempfang testen. Der ältere Nachweis für natürliches Gehen bleibt ebenfalls offen. Kein Modell- oder Skin-Neuentwurf dafür notwendig.
