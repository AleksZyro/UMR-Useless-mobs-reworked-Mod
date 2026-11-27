# Living Ocelot V2 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Den Living Ocelot als anatomisch lesbares, starres Minecraft-native-Modell mit natürlicher Gangart und zwei sauberen Angriffen neu aufbauen.

**Architecture:** Der deterministische Python-Generator bleibt die einzige Geometriequelle und erzeugt Blockbench-, Textur- und UMSKIN1-Artefakte. Java animiert ausschliesslich vollständige starre Bones; Tests und Hintergrundbilder sperren eine Veröffentlichung bei falscher Vorderachse, Spaltungen oder schwacher Silhouette.

**Tech Stack:** Python 3.11, Pillow, NumPy, Blockbench JSON, UMSKIN1, Forge 1.20.1, Java 17.

---

### Task 1: V2-Qualitätsverträge

- [x] Tests für 220–300 Cuboids, 26 Bones, Brust-/Taillen-/Beckenverhältnis, Pfotenbreite, fünf Schwanzglieder und Texturfarben ergänzen.
- [x] Tests ausführen und den erwarteten roten Zustand bestätigen.

### Task 2: V2-Geometrie und Textur

- [x] `tools/mob_tripo/minecraft_native_ocelot.py` auf die freigegebene Anatomie umbauen.
- [x] Blockbench-, UMSKIN1- und Texturartefakte in `Modelle/Exports/ocelot_v2/minecraft_native` erzeugen.
- [x] Kontaktbogen rendern und Front, Profil und Draufsicht prüfen.

### Task 3: Natürliche Bone-Animation

- [x] Java-Bone-Liste um zwei Schwanzglieder erweitern.
- [x] Laufzyklus mit Stütz-/Schwungphase und federnder Pfote implementieren.
- [x] Sprungbiss und Kratzangriff an die neue Anatomie anpassen.

### Task 4: Integration und Verifikation

- [x] Erst nach bestandener statischer V2-Prüfung die Runtime-Ressourcen ersetzen.
- [x] Fokussierte Python-Tests und Java-Kompilierung ausführen.
- [x] Kontaktbogen und opt-in Forge-Hintergrund-QA prüfen.
- [x] Projektwahrheit und vollständige Tests ausführen; keine Veröffentlichung ohne sichtbares Gate.
