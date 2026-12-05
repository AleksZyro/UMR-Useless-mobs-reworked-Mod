# UMR vollständiger Qualitätsdurchgang

## Ziel

Der aktive Forge-1.20.1-Modstand wird funktional, visuell und technisch überprüft und nur dort verändert, wo ein mechanischer Test oder eine Sichtprüfung eine echte Lücke zeigt. Bereits verifizierte Tripo-Meshes, UVs, 4K-Quellen und gute 3D-Items bleiben unverändert.

## Vorgehen

1. **Funktions- und Progressionsintegrität:** Jede registrierte Überlebensbelohnung muss einen erreichbaren Herstellungs-, Beute- oder Entitätspfad besitzen. Angriffe, Zustände, Cooldowns, Synchronisierung, Lokalisierung und Registrierungen erhalten Regressionstests.
2. **Eindeutige Itemidentität:** Verschiedene wichtige Items dürfen nicht nur durch Namen oder Glitzern unterscheidbar sein. Nachgewiesene Wiederverwendungen erhalten eigene transparente Minecraft-Icons oder eigene Modelltexturen. KI-generierte Bilder dienen als hochwertige Konzeptquelle; die ausgelieferten Icons werden auf Lesbarkeit in der Inventargrösse geprüft.
3. **Performance ohne Qualitätsverlust:** Optimiert werden nur gemessene Hotpaths. Die bestehenden 2K-Laufzeit-/4K-Qualitätstexturen, Meshbudgets und Animations-LOD-Verträge bleiben erhalten.
4. **Releasevertrauen:** Vollständige Python-Suite, Java-Kompilierung, Forge-Build und JAR-Inhaltsprüfung müssen abschliessend grün sein.

## Erste belegte Lücken

- `living_axe`, `living_pickaxe`, `living_shovel`, `living_hoe` und `living_shield` sind registriert und im Kreativtab sichtbar, besitzen aber keinen vollständigen Überlebens-Erwerbspfad. `true_living_axe` verlangt sogar die nicht herstellbare `living_axe` als Basis.
- Mehrere eigenständige Fortschrittsitems verweisen auf dieselbe Basistexur, darunter erwachte Kristalle, Vitalitätsvorlagen, Living-/Nature-Kristalle und mehrere Schleimkern-Schwerter.
- Mehrere identische Rüstungs-Schmiederezepte sind unter zwei IDs vorhanden. Sie werden zunächst durch einen Vertrag dokumentiert; Dateien werden wegen bestehender Benutzerarbeit nicht ungeprüft gelöscht.

## Qualitätsgrenzen

- Keine automatische Ersetzung eines funktionierenden 3D- oder Tripo-Assets.
- Keine neuen Cloud-/API-Abhängigkeiten im Mod.
- Keine hochauflösende Grafik ohne Prüfung bei 16-, 32- und 64-Pixel-Anzeigegrösse.
- Keine Gameplayänderung ohne zuerst fehlgeschlagenen Regressionstest.
- Keine Behauptung über einen Release ohne frischen Build und JAR-Prüfung.

