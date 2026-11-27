# Offizieller GeckoLib-Geometrieweg: Export und tatsächliches Baking

## Ergebnis

Beide vorhandenen Cuboid-Piloten wurden mit den **tatsächlich installierten Blockbench-Exportfunktionen** serialisiert und anschliessend von GeckoLib **4.8.3** selbst deserialisiert und in `GeoBone`/`GeoCube`/`GeoQuad` aufgebaut. Keine nachgeschriebene GeckoLib-Baker-Simulation und kein handbearbeitetes `.geo.json`.

- Ozelot: 26 Bones, 113 Cuboids, 2’712 aufgebaute Quad-Vertices.
- Rooted Husk: 19 Bones, 645 Cuboids, 15’480 aufgebaute Quad-Vertices.
- **8 Python-Prüfungen:** vollständige Quell-/Exportzuordnung, Abmessungen, Pivots, Ruhedrehungen, UV-Rechtecke und anschliessend deren Eckwertmengen im echten GeckoLib-Bake; Original-PNGs bytegleich; Schutz vor überschriebenen Ausgaben und verloren gehenden Meshes.

**Noch keine Produktionsfreigabe:** kein `.animation.json`-Export, keine gemeinsame Animationsquelle, kein sichtbarer Test dieses normalen GeckoLib-Renderwegs, kein Editor-UI-Test. Gleiche UV-Eckwertmengen beweisen noch nicht ihre Zuordnung zu jeder räumlichen Ecke. Quellmodellrahmen sind nicht automatisch die zuletzt skalierte/zentrierte Custom-Runtime; insbesondere Husk-Skalierung muss bei der Integration ausdrücklich berücksichtigt werden. Sichtbare Culling-Grenzen wurden im Export bewusst nicht berechnet. Das Gesamt-Gate bleibt offen.

## Werkzeuge und Quellen

`tools/visual_qa/blockbench_geckolib_export.mjs` liest das installierte Blockbench 5.1.6 `app.asar` und führt dessen `compileCube`, `compileGroup`, `getFormatVersion` und Bedrock-`compile` sowie den installierten GeckoLib-`onBedrockCompile`-Hook aus. Ein schmaler Adapter stellt die geprüften Gruppen/Cuboids bereit; der vollständige Editor/Projektlader läuft dabei **nicht**. Nicht unterstützte freie Meshes, Box-UV, Inflate/Rescale/Stretch und gedrehte UVs werden abgewiesen; die Anzahl exportierter Cuboids muss vollständig stimmen.

Quell-SHA256 Blockbench-Sourcemap: `3d47ca6d821694ef0747cd9832c658fc9f9e9cb6e6f7d391274b3a5d4839b10b`.
Installierter GeckoLib-Plugin-SHA256: `55d29fb29a888bcc60a8f1250c945e2835883add69f1aa4007ff7c7bf994b30f`.

`tools/visual_qa/GeckoLibGeometryProbe.java` verwendet `JsonUtil.GEO_GSON`, `GeometryTree.fromModel` und `BakedModelFactory.DEFAULT_FACTORY` aus der vorhandenen Bibliothek. `geckolib-export-probe.gradle` ist ein opt-in Init-Skript mit eigenen Prüftasks ausserhalb aller Produktions-Source-Sets. Kein Client/GLFW/Fokusstart.

Der erste Lauf scheiterte an `com/eliotlash/mclib/math/IValue`: Forge lädt normalerweise die in GeckoLib enthaltene Jar-in-Jar-Abhängigkeit. Der isolierte Prüflauf extrahiert deshalb ausschliesslich das vorhandene `META-INF/jarjar/mclib-20.jar` nach `build/qa-geckolib-export/nested/` und nimmt es in seinen eigenen Classpath auf. Keine neue Abhängigkeit heruntergeladen, kein System-/Bibliotheks-JAR verändert. Danach Ozelot erfolgreich in 16s, Husk erfolgreich in 20s.

Context7 wurde versucht, lieferte aber einen abgelaufenen OAuth-Token. Grundlage waren stattdessen die versionstreuen lokalen Originalquellen aus dem installierten GeckoLib-4.8.3-Sources-JAR und Blockbench/Plugin.

## Artefakte

Alles unter `Modelle/Exports/geckolib_pipeline_probe/`:

- `ocelot.geo.json` und identisches `ocelot.png` aus `ocelot_v3/generated_fur_v2_candidate/`.
- `rooted_husk.geo.json` und identisches `rooted_husk.png` aus `rooted_husk_v1/pivot_frame_candidate/`.
- `ocelot.baked.json`, `rooted_husk.baked.json`: Daten aus der tatsächlich ausgeführten Bibliothek; kein Renderbild und kein Animationsnachweis.

Geo-JSON-SHA256: Ozelot `449C6AC12F54C6481B346B7B02A763996CD235033E6033CC0656EC195BEA4B1E`; Husk `F281297B73C0D098AB66A5A36238CCFF054ECCBE346F76E9F3589B60D9D22A80`.

## Grenze des verjüngten Mesh-Experiments

Der offizielle Blockbench-Codec serialisiert `Cube`, Locator/NullObject und TextureMesh, aber keine freien `Mesh`-Elemente. GeckoLibs Rohdatenklasse enthält zwar ein `poly_mesh`-Feld; der **Builtin-Baker konstruiert daraus jedoch keine sichtbare Geometrie**, sondern verarbeitet `bone.cubes()`. Ein erfolgreiches Parsen allein wäre deshalb ein falscher Vollständigkeitsnachweis. Der neue Exporter verweigert den freien Taper-Kandidaten vor jeder Ausgabe. Die verbesserte Form bleibt Referenz; eine Übernahme muss den festgelegten Exportweg und die visuelle Qualität gleichzeitig erfüllen, nicht einfach fehlende Teile hinnehmen.

## Nächste Gates

1. Texturzuordnung pro räumlicher Ecke zwischen tatsächlicher Blockbench-Vorschau und GeckoLib prüfen, nicht nur UV-Rechtecke.
2. Quell-/Runtime-Rahmen und Skalierung angleichen; einfache asymmetrische Orientierungskontrolle.
3. Gemeinsame Produktions-Animationsquelle mit Idle/Walk/Attack/Hurt/Death und tatsächlicher GeckoLib-Wiedergabe. Diagnose-Replays sind kein Ersatz.
4. Gewünschte Silhouette in den regulären Modellweg übertragen und erst danach sichtbare Abnahme, inklusive Hitbox, Waffen und Extremposen.

Keine Produktionsressourcen ausgetauscht, kein Push, kein Release, keine Aufhebung der noch offenen Qualitäts-Gates.
