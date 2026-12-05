# Living Ocelot V2 – hochwertiges Minecraft-natives Modell

## Freigegebene Richtung

Der Living Ocelot wird auf Basis der bereits gewählten Minecraft-nativen Pipeline neu aufgebaut. Die funktionierende lokale Vorderachse `-Z`, die eigene Entität, Hitbox und Angriffssynchronisation bleiben erhalten. Ersetzt werden die zu kastenförmige Silhouette, die zu gross wirkende Front, die geraden Beine, die steifen Pfoten, der dreiteilige Schwanz und die groben quadratischen Flecken.

## Geometrie und Rig

- 220 bis 300 vollständige Cuboids, ohne deformierbare Meshflächen.
- 26 starre Bones: Root, vier Rumpf-/Halsstufen, Kopf, Kiefer, zwei Ohren, vier unabhängige dreiteilige Beine und fünf Schwanzglieder.
- Breite Brust und Schulterblätter, schmalere Taille, kräftiges Becken und sichtbare Hüften.
- Kleinerer Kopf mit Stirn, Wangen, Schnauze, Kinn und schmaleren Augen.
- Nach unten verjüngte Beine, grössere Vorderpfoten und vollständige Zehen.
- Geschwungene Rücken-/Bauchlinie und fünfteiliger, ansteigender Ringelschwanz.

## Textur

Die bestehende orange-cremefarbene UMR-Identität bleibt. Eine gepolsterte 64×64-Palette liefert mindestens 22 klar unterscheidbare Töne. Kleinere Rosetten, Gesichtsstreifen, heller Bauch und Schwanzringe folgen der Anatomie; keine zufälligen Streupixel oder grossen Kachelquadrate.

## Animation

Laufen verwendet eine feline Vierbein-Gangart mit sichtbarer Stütz- und Schwungphase. Oberbein, Unterbein und Pfote rotieren getrennt, ohne Cuboids zu strecken. Der Sprungbiss faltet Hinterbeine, streckt Vorderbeine und öffnet den Kiefer zum bestehenden Trefferframe. Beim Kratzen richtet sich der Körper über gebeugten Hinterbeinen auf und schlägt abwechselnd mit vollständigen Vorderbeinketten. Ohren, Kopf und fünf Schwanzglieder bleiben unabhängig.

## Qualitäts-Gate

Automatische Verträge prüfen Cuboidzahl, Proportionen, Bone-Hierarchie, Luftspalten, starre Gewichte, Vorderachse, Textur und Animationsanschlüsse. Danach folgen ein aus der echten Blockbench-Quelle gerenderter Kontaktbogen und die opt-in Hintergrund-QA im Forge-Client für Ruhe- und Angriffsbild. Der bisherige Runtime-Stand bleibt bis zum bestandenen Gate als Vergleich erhalten.
