# Husk-Axtkontakt: echte Server-Regressionsprüfung

## Ergebnis

Am 2. September 2026 liefen **sieben erforderliche GameTests erfolgreich** auf
Minecraft 1.20.1 / Forge 47.4.16 / Java 17.0.20.1. `runGameTestServer` endete mit
`BUILD SUCCESSFUL in 1m 24s`. Der Server speicherte und beendete sich selbst.

Gesicherter Log: `Modelle/Exports/model_qa/husk-contact-gametests-20260902/server.log`.
SHA-256: `7B3C9AD710B295440798CC105652480B4C6B2581B41009958351F283E0A02BB9`.
Zeilen 190/191 bestätigen sieben abgeschlossene/bestandene Pflichtprüfungen;
Zeile 203 bestätigt das Serverende.

## Tatsächlich geprüfte Fälle

- **Normaler Treffer:** Angriff bei Testtick 5 gestartet, sofort und bei Tick 10
  weiterhin 100 Zielgesundheit; bei Tick 22 genau 89 und Hunger-Effekt.
- **Zielwechsel während des Ausholens:** weder das ursprüngliche noch das neue
  Ziel erleidet Schaden durch den alten Angriff.
- **KI vorübergehend deaktiviert:** NoAI bei Tick 7, wieder aktiviert bei Tick
  10; der abgebrochene Angriff wird nicht nachträglich ausgeführt.
- **Ziel ausser Reichweite bewegt:** kein verspäteter Treffer und kein Hunger.
- **Sichtlinie blockiert:** schmale Eisenstäbe zwischen den Körpern blockieren
  nachweislich die Sicht, ohne ein Ziel in einen Vollblock einzuschliessen.
  Der ausstehende Schlag verursacht keinen Schaden/Hunger.
- **Ziel entfernt:** kein nachträglicher Schaden/Effekt am entfernten Objekt.
- **Angreifer getötet:** kein verzögerter Treffer nach dem Tod.

Diese Fälle bestätigen den bereits implementierten Kontaktpfad; es wurde kein
weiterer Gameplayfehler gefunden und deshalb keine neue Schadenslogik verändert.

## Umfang und Grenzen

Die Testklasse erzeugt echte registrierte Husk- und Kuh-Entitäten und verwendet
normale Server-Ticks, Ausrüstung, Gesundheit und Effekte. Die Kuh hat 100 Leben,
keine eigene KI/Gravitation und Knockback-Resistenz. Beim Husk sind Ziele und
Navigation entfernt; ein einziger Angriff wird über `doHurtTarget` angefordert.
Der Schaden wird nicht künstlich ausgelöst, sondern muss durch die normale
verzögerte `RootedHuskEntity.aiStep`-Logik entstehen.

Das ist ein isolierter Kontakt-/Abbruchtest. Er bestätigt weder natürliche
Zielauswahl/Navigation noch bewegte Kampfanimationen, Spielerbalancing oder
Waffenpositionen. Die Kontaktphase 2/3 stammt aus den separat dokumentierten
Client-Kampfproben; dieser GameTest prüft das zeitliche Fenster und Endergebnis,
nicht noch einmal den exakten Renderframe.

## Isolation und Reproduktion

- Java: `src/gametest/java/com/Momik/usless_mobs/gametest/HuskContactGameTests.java`.
- Leere SNBT-Vorlage: `src/gametest/structures/umr_combat_empty.snbt`.
- Separates Gradle-Source-Set `gametest`, nur im `gameTestServer` eingebunden.
- Eigene Arbeitswelt unter `run-gametest/`, in Git ignoriert. Keine vorhandene
  Spielwelt kopiert, verändert oder gelöscht; keinerlei Fenster-/Tastatursteuerung.
- Der aktuelle JAR-Build enthält **null Testklassen/Teststrukturen**, aber genau
  einen `RootedHuskEntity.class`-Eintrag. JAR-SHA-256:
  `741745897519FDE2772E2632EAA38F48CC2FDFC23859F694260DE29AEAD5816B`.
  Dieser lokale Packaging-Test ist keine Releasefreigabe; nichts veröffentlicht.

```powershell
$env:JAVA_HOME='C:/Program Files/Eclipse Adoptium/jdk-17.0.20.101-hotspot'
.\gradlew.bat runGameTestServer '-Dorg.gradle.java.home=C:/Program Files/Eclipse Adoptium/jdk-17.0.20.101-hotspot' --offline --console=plain
```

Der Sandbox-Versuch konnte den Gradle-Cache nicht benutzen. Mit bestätigtem
normalem lokalen Cachezugriff und explizitem Java-Pfad kompilierten die Tests.
Der erste Start im leeren Testordner protokollierte eine fehlende
`server.properties`, legte danach die Standarddatei an und führte alle Tests
erfolgreich aus. Deshalb wird der Log nicht als vollständig fehlerfrei bezeichnet.
Die bestehenden Gradle-9-Abkündigungshinweise bleiben bestehen.

41 fokussierte Python-Tests (Kontaktvertrag, Layout, Hintergrund-QA,
Pose-Snapshots und Blockbench-Replay) sowie der Projekt-Wahrheitscheck bestehen.
Die Layoutprüfung ist ausdrücklich nur strukturell; der oben gesicherte echte
Serverlauf ist der Verhaltensnachweis.

Die APIs wurden gegen die lokalen offiziellen 1.20.1-Quellen geprüft; ergänzende
Referenz: [Forge Game Tests](https://docs.minecraftforge.net/en/1.20.x/misc/gametest/).
