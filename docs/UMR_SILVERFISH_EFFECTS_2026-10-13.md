# Silberfisch: Sounds und Partikel

Auftrag: «mache sounds und partikelä». Implementiert in der echten Forge-Entity, nicht nur in einer Blender-Vorschau. Minecraft 1.20.1 / Forge 47.4.16 / GeckoLib 4.8.4. Modell, Textur und Animationsdateien unverändert; der V06-Kandidat ist weiterhin nicht als Runtime-Modell eingesetzt. Keine Installation oder Veröffentlichung des gebauten JARs.

## Effektvertrag

| Auslöser | Sound | Partikel | Begrenzung |
| --- | --- | --- | --- |
| Tatsächlicher Schritt-Hook | Leises Silberfisch-Krabbeln + Amethystschritt | 2 kleine Amethystsplitter am Boden | Mindestens 4 Ticks Abstand |
| Erfolgreicher Biss | Bestehender tiefer Silberfischlaut + Kristallklick | 6 violette Staubpartikel + 3 Splitter am Ziel | Mindestens 4 Ticks Abstand; kein Effekt bei abgewiesenem Schaden |
| Überlebter Treffer | Bestehender Verletzungslaut + hellerer Kristallklick | 6 Staubpartikel + 4 Splitter am Körper | Mindestens 4 Ticks Abstand; kein zusätzlicher Trefferburst bei tödlichem Schaden |
| Tod | Bestehender Todeslaut + Kristallbruch | 14 Staubpartikel + 10 Splitter | Einmal beim tatsächlichen Übergang zum Tod |

Die bestehende leise Aura bleibt bei vier Partikeln pro 16 Ticks; unterschiedliche Entity-IDs verteilen die Emissionen. Keine Aura/Schritte nach dem Tod. Unsichtbarkeit unterdrückt die neuen Partikel, `Silent` unterdrückt Sounds. Bereits ausgesendete Vanilla-Partikel laufen normal aus; keine eigenen Timer oder Partikel-Entities bleiben zurück. Bestehende Flucht-/Schwarm-Effekte bleiben erhalten. Schadenswerte und Angriffsintervall wurden nicht verändert; die bestehende sofortige Schadensauslösung wurde nicht an den sichtbaren V06-Bisskontakt verschoben.

Serverseitige `sendParticles`/Entity-Sounds verwenden Vanilla-Pakete, keine neuen Registry-Einträge oder Custom-Pakete. Grundlage: [Forge-Partikel](https://docs.minecraftforge.net/en/1.20.1/gameeffects/particles/) und [Forge-Sounds](https://docs.minecraftforge.net/en/1.20.1/gameeffects/sounds/). Die Soundliste ist eine Zufallsauswahl, kein Layer-Mixer: Hurt/Attack/Death enthalten jetzt jeweils den Basislaut, der Kristall-Akzent wird separat ausgelöst. Vorhandene Vanilla-Audiodateien werden referenziert, keine heruntergeladenen Fremdaufnahmen oder KI-Sounds.

## Verifikation

- `compileJava compileGametestJava processResources`: bestanden.
- `clean build runGameTestServer`: bestanden, alle **16** erforderlichen GameTests, davon fünf neue Silberfisch-Tests. Vollständiger Log: `output/silverfish-effects-20261013/build-and-gametest.log`.
- Neue Fälle: Treffer-/Biss-Erfolg und Abklingzeit, einmaliger Tod/Entfernung, Schrittbudget/Silent, unabhängige Budgets zweier Mobs. Test-Subclass beobachtet die tatsächlich aufgerufenen Effekt-/Soundpfade und führt die Server-Implementierung aus; keine Behauptung empfangener Client-Pakete oder gehörter Sounds.
- Isolierte Testwelt unter `output/silverfish-effects-20261013/gametest`; bestehende Spiel- und Testwelten nicht verwendet. Server beendet.
- `tools/visual_qa/Test-SilverfishSoundAssets.ps1` prüft Soundverweise und echte lokale OGG-SHA-1 gegen den Vanilla-Assetindex.
- Projekt-Wahrheitscheck weiterhin bestanden: bisheriges Runtime-Mesh 8 Bones / 101723 Dreiecke / 4096². V06-BBMODEL weiterhin SHA `67d4c24a8edb36c5311e288b73b43e4d52c37523a8d318a86d23954914dadf2e`.
- `git diff --check` für die beiden Produktionsänderungen bestanden. Fremde Ozelot-Arbeit nicht verändert.

Reproduktion mit installiertem Java 17 (persistentes `JAVA_HOME` ist veraltet):

```powershell
& 'C:/Program Files/Eclipse Adoptium/jdk-17.0.20.101-hotspot/bin/java.exe' '-Dorg.gradle.java.home=C:/Program Files/Eclipse Adoptium/jdk-17.0.20.101-hotspot' '-classpath' 'gradle/wrapper/gradle-wrapper.jar' 'org.gradle.wrapper.GradleWrapperMain' '--offline' '--no-daemon' '-I' 'tools/visual_qa/silverfish-effects-test.gradle' 'clean' 'build' 'runGameTestServer'
```

ForgeGradle hat trotz `--offline` fehlende Vanilla-Sprachassets geladen; der Lauf war deshalb nicht vollständig netzwerkfrei. Keine neue Mod-Abhängigkeit installiert.

## Noch offen

Kein echter Client-Sicht-/Hörtest, keine Mehrspieler-Empfangsprüfung oder FPS-Messung. Schritt-Cadence bei echter Navigation, Lautstärke/Mischung, Partikelpositionen an der endgültigen Runtime-Form und sichtbarer Bisskontakt müssen im Client geprüft werden. Gameplay-Gesamtstufe bleibt `in_progress`, keine visuelle Freigabe aus Server-Tests ableiten.
