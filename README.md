# UMR – Useless Mobs Reworked

**Deutsch** | [English](README_EN.md)

[![Build](https://github.com/AleksZyro/UMR-Useless-mobs-reworked-Mod/actions/workflows/build.yml/badge.svg)](https://github.com/AleksZyro/UMR-Useless-mobs-reworked-Mod/actions/workflows/build.yml)
[![Minecraft 1.20.1](https://img.shields.io/badge/Minecraft-1.20.1-62b47a)](https://www.minecraft.net/)
[![Forge 47.4.16](https://img.shields.io/badge/Forge-47.4.16-e04e14)](https://files.minecraftforge.net/)
[![License: GPL-3.0](https://img.shields.io/badge/License-GPL--3.0-blue.svg)](LICENSE)

UMR ist eine Minecraft-Forge-Mod für 1.20.1, die übersehene Vanilla-Mobs zu eigenständigen Begegnungen mit neuer KI, Bosskämpfen, Progression, Ausrüstung und hoch detaillierten Custom-Modellen ausbaut.

> **Status:** 1.0.0. Spielbar, und alle Pfade sind per GameTest durchspielbar. Laut letztem Bericht bestehen 102 GameTests und alle Python-Tests. Ein ausführlicher Spieltest mit menschlichen Spielern und das Balancing stehen noch aus. Änderungen stehen im [CHANGELOG](CHANGELOG.md).

## Projektidee

Statt immer neue Kreaturen hinzuzufügen, verbessert UMR bereits vorhandene Mobs. Dadurch soll sich die Mod weiterhin wie Minecraft anfühlen, während Begegnungen abwechslungsreicher und nützlicher werden.

## Zusammenarbeit

UMR ist ein Zweierteam-Projekt (siehe «Entwickler»). Änderungen werden über GitHub-Issues, Branches und Pull Requests geplant und geprüft; die Commit- und PR-Historie macht die Beiträge nachvollziehbar. Das gemeinsame offizielle Repository ist [AleksZyro/UMR-Useless-mobs-reworked-Mod](https://github.com/AleksZyro/UMR-Useless-mobs-reworked-Mod).

## Ziele

- Java und Minecraft-Modding praktisch anwenden
- Gameplay-Ideen strukturiert entwickeln und testen
- Modelle und Texturen in eine technische Pipeline integrieren
- professionelle Zusammenarbeit mit Git und GitHub üben
- ein nachvollziehbares Teamprojekt für Bewerbungen aufbauen

## Höhepunkte

- mehrere Slime-Varianten und der mehrphasige King-Slime-Boss
- Corrupted Silverfish als GeckoLib-Cuboid-Modell mit eigenen Bewegungen, Angriffen und Todesanimation
- Living Boss und Witch Boss mit Spezialangriffen, Beschwörungen und Schwierigkeitsprofilen
- eigene Varianten von Allay, Squid, Glow Squid, Oktopus, Eisbär, Axolotl, Ozelot, Fledermaus und Husk
- Frost Stray, Coral Drowned und Web Cave Spider mit eigenen Modellen, Sounds und Effekten
- Ausrüstungs-, Kronen-, Talisman- und Progressionssysteme
- vier Pfade (Void, Celestial, Living, Balance) bis zur True-Ausrüstung und Pfadkrone, beschwörbare Bosse inklusive Riesenkalmaren und Silverfish Queen, Orts-Kompass und Pfad-Erfolge (Datenpaket «UMR Repath», in neuen Welten standardmässig aktiv)
- eigene Schwerter, Sensen und Rüstungen pro Set; die Voidbound-Sense mit dem echten End-Portal-Shader
- optionaler Curios-Slot für Kronen sowie JEI im Entwicklungssetup

Die Mod registriert eigene Entitäten; Vanilla-Renderer werden für diese Varianten nicht global ersetzt.

## Modell- und Renderpipeline

Alle Mobs sind Blockbench-Cuboid-Modelle (GeckoLib) oder Java-Modelle im Minecraft-Stil:

**Mob-Modul in `tools/blockbench/mobs/` → `build_mob.py` (Geometrie, Animationen, Textur, Gate) → GeckoLib-Renderer**

Die frühere Tripo-/Exact-Mesh-Pipeline wurde vollständig entfernt (November 2026); ihre Dateien liegen nur noch in der Git-Historie.

## Voraussetzungen

- Minecraft Java Edition 1.20.1
- Minecraft Forge 47.4.16
- GeckoLib 4.8.4
- TerraBlender 3.0.1.10
- Curios 5.10 oder neuer: optional
- JEI 15.20 oder neuer: optional

## Installation

1. Forge 47.4.16 für Minecraft 1.20.1 installieren.
2. GeckoLib 4.8.4, TerraBlender 3.0.1.10 und die aktuelle UMR-JAR in den `mods`-Ordner legen.
3. Optional Curios und JEI ergänzen.
4. Minecraft mit dem passenden Forge-Profil starten. Nur die normale UMR-JAR verwenden, keine Quellen- oder Prüfpakete.

Vorhandene Testwelten behalten die technische Mod-ID **usless_mobs**. Diese absichtlich unveränderte ID schützt gespeicherte Registry-Daten, obwohl der sichtbare Name korrigiert wurde.

## Aus dem Quellcode bauen

Benötigt werden Git und Java 17.

    git clone https://github.com/AleksZyro/UMR-Useless-mobs-reworked-Mod.git
    cd UMR-Useless-mobs-reworked-Mod
    ./gradlew build

Unter Windows:

    .\gradlew.bat build

Das erzeugte Mod-Artefakt liegt anschliessend unter **build/libs/**.

## Qualitätssicherung

    python tools/verify_umr_project_truth.py
    python -m pytest -q
    .\gradlew.bat clean build

Automatisch prüfbar sind unter anderem Registrierungen, Ressourcen, Mesh-/Texturverträge, Hitboxen, Bossprofile und der Forge-Build. Die vollständige manuelle Matrix für Client, Server, Modelle und Kompatibilität steht in [docs/QA_CHECKLIST.md](docs/QA_CHECKLIST.md).

## Technik

- Java 17
- Minecraft Forge 1.20.1 / ForgeGradle
- GeckoLib 4
- Gradle 8.8 Wrapper
- Python-basierte Asset-, Mesh- und Regressionstests
- optionale Curios- und JEI-Integration
- GitHub Actions für Pull-Request-Prüfungen

## Projektstruktur

- **src/main/java/** – gemeinsame Modlogik, Registrierungen, KI und Renderer
- **src/main/mobs/** – ältere featurebezogene Quellsets
- **src/main/resources/** – Laufzeitressourcen
- **Modelle/Exports/** – nachvollziehbare Modellquellen und Review-Artefakte
- **tools/** – Konvertierung, Validierung und Regressionstests
- **docs/** – aktive Projektwahrheit, Spezifikationen und QA

Generierte Modellartefakte werden nicht wie handgeschriebener Business-Code behandelt. Änderungen an aktiven Laufzeit-Meshes müssen über die dokumentierte Pipeline und die Projektwahrheitsprüfung nachgewiesen werden.

## Entwicklung und Beiträge

Der Entwicklungsablauf, Commit-Konventionen und die Anforderungen für visuelle Änderungen stehen in [CONTRIBUTING.md](CONTRIBUTING.md). Änderungen werden in [CHANGELOG.md](CHANGELOG.md) dokumentiert.

## Entwickler

- Andrin Maag
- Aleksandar Nikolic

## Lizenz

UMR steht unter der [GNU General Public License v3.0](LICENSE) (GPL-3.0-only).
