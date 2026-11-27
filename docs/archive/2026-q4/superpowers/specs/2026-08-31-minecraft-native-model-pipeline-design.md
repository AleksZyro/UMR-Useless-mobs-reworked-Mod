# UMR – Minecraft-native Qualitäts-Pipeline

Stand: 31. August 2026

## Ziel

UMR ersetzt sichtbar verzogene oder rückwärts laufende Tripo-Runtime-Rigs durch kontrollierte Minecraft-native Blockbench-Modelle. Die Produktionsqualität soll mit etablierten grossen Content-Mods vergleichbar sein: klar lesbare Silhouetten, natürliche Animationen, passende Hitboxen, eigenständige Kämpfe, gute Geräusche und stabile Performance.

## Verbindliche Entscheidung

Gewählt ist Variante A:

`Konzept/Mehransicht -> Minecraft-native Blockbench-Geometrie -> explizite Bones und Pivots -> GeckoLib-Animation -> automatisierte Verträge -> echter Clienttest`

KI-3D-Generatoren dürfen Referenzen oder Rohentwürfe erzeugen. Automatisch gewichtete Dreiecksmeshes sind keine freigegebene Release-Basis. Ein bestehendes Tripo-Modell bleibt nur aktiv, bis sein Minecraft-nativer Ersatz das vollständige Qualitäts-Gate bestanden hat.

## Werkzeugauswahl

### Produktionswerkzeuge

- Blockbench 5.1.6 als Modell-, UV-, Bone- und Animationseditor.
- Offizielles GeckoLib-Blockbench-Format als Runtime-Export.
- Blockbench MCP nur bei laufendem Blockbench und aktivem lokalem Plugin.
- Offizielle Blockbench-Plugins: Reference Models, Plaster, Optimize, Duplicate Bone Renamer, Animation Sliders und Bakery.
- Bestehende Python-Audits für Ressourcen, Achsen, Hitboxen, Texturen und Release-Verträge.

### Bedingte Werkzeuge

- Blender nur für Referenzimport, Achsenanalyse oder manuelle Reparatur komplexer Quellen. Die Minecraft-native Endgeometrie bleibt in Blockbench.
- Tripo/Meshy nur für Konzept oder Referenz. Kein direkter Runtime-Import ohne manuelle Neuaufteilung und vollständiges Gate.

### Nicht freigegeben

- Automatisches Weight-Painting als alleiniger Qualitätsnachweis.
- Mixamo für Tiere, zusätzliche Gliedmassen, Flügel oder Schwänze.
- Generatoren ohne klare Lizenz, aktuelle Wartung oder reproduzierbaren Export.
- Neue Tools ohne konkreten Einsatz, Messwert und Deinstallationsweg.

## Modellvertrag

Jeder Mob besitzt:

- eine dokumentierte lokale Vorderachse;
- einen Root-Bone und eine eindeutige Hierarchie;
- eigene starre Bones für jedes unabhängig bewegte Körperteil;
- Pivots an anatomisch sinnvollen Gelenken;
- keine Geometrie, die gleichzeitig zwei starre Körperteile überbrückt;
- dokumentierte sichtbare Grösse, Bodenhöhe, Schatten- und Hitboxmasse;
- höchstens die für seine Silhouette nötige Geometrie und Texturauflösung.

Humanoide erhalten mindestens getrennten Kopf, Hals, Rumpf, Ober-/Unterarme, Hände, Ober-/Unterschenkel und Füsse. Tiere erhalten getrennte Beine, Pfoten, Ohren, Kiefer und nötige Schwanzsegmente. Waffen besitzen Handanker und werden nicht an einer festen Welt- oder Körperposition gerendert.

## Animationsvertrag

Pflichtanimationen sind Idle, Fortbewegung, Angriff, Treffer und Tod. Je nach Mob kommen Schwimmen, Fliegen, Spezialangriff, Beschwörung oder Interaktion hinzu.

Jede Animation muss:

- in der Ruhepose ohne Sprung beginnen und enden;
- an Extremframes ohne Lücken, Spaltungen oder Körperdurchdringung bestehen;
- Geschwindigkeit, Gewicht und Körperbau des Mobs berücksichtigen;
- sichtbaren Trefferzeitpunkt und serverseitigen Schaden synchronisieren;
- gehaltene Gegenstände durch den korrekten Handanker bewegen;
- bei deaktivierter KI und bei realer KI korrekt aussehen.

## Qualitäts-Gate

Ein Modell gilt erst als freigegeben, wenn alle sechs Stufen bestanden sind:

1. Orthografische Front-, Rück-, Seiten- und Draufsicht in Blockbench.
2. Bone-, Pivot-, UV- und eindeutige Namensprüfung.
3. Frame-Prüfung aller Animationen inklusive Extremposen.
4. Automatische Achsen-, Grössen-, Hitbox-, Ressourcen- und Regressionsprüfungen.
5. Echter Forge-Client mit `F3+B`, Bewegung, Angriff, Waffe und Bodenberührung.
6. Vergleichsaufnahme vor/nachher und explizite visuelle Freigabe.

Grüne Strukturtests ersetzen keine sichtbare Clientprüfung.

## Pilotfolge

1. Rooted Husk beweist humanoide Hierarchie, freien Kopf/Hals, einzelne Hände/Füsse, Axtanker und Nahkampfangriff.
2. Living Ocelot beweist vier unabhängige Beine, Ohren, Kiefer, Schwanz, korrekte Vorderachse, Sprungbiss und Kratzangriff.
3. Erst nach Freigabe beider Piloten beginnt die Serienmigration weiterer Mobs.

## Texturschutz

- Handgemachte Texturen werden nicht pauschal durch Bild-KI ersetzt.
- Runtime-PNG, UV-Deklaration und freigegebene Referenz müssen mechanisch zusammenpassen.
- Einzelpixel-Artefakte, Texture-Sheets und falsche Auflösungen werden durch Tests erkannt.
- Jede Reparatur bewahrt eine referenzierte Quelle und erhält einen Vorher-/Nachher-Nachweis.

## Performance

- Keine per Frame neu erzeugten temporären Meshdaten.
- Entfernte Modelle verwenden vereinfachte Animation oder statische LOD, ohne Silhouettenbruch.
- Verdeckte Cuboid-Flächen dürfen erst nach visueller Prüfung entfernt werden.
- Texturgrösse wird nach sichtbarem Nutzen gewählt; 4K ist keine automatische Qualitätsanforderung.
- Vor und nach jeder Optimierung werden Renderzeit, Speicher und Clientstabilität verglichen.

## Agentenrouting

- Hauptagent/Sol: Architektur, riskante Rendereränderungen, Endabnahme.
- Terra high: klar abgegrenzte Code-Slices und Testimplementierung, falls ausdrücklich freigegeben.
- Luna high: Inventare, Quellenvergleich, repetitive Audits, Kontaktbögen und unabhängige Verifikation.
- Kein Agent darf gleichzeitig dieselben Produktionsdateien ändern.

## Abgrenzung

Diese Spezifikation betrifft zuerst Basis-UMR. Further Endgame bleibt getrennt und wird erst nach Abschluss der Mob-Reworks erweitert.

