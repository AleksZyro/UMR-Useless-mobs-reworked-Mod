# Exakte Tripo-Rüstungen und -Waffen

## Status und Vorrang

Diese Spezifikation ersetzt für Rüstungs- und Waffenmodelle die geometrischen Grenzen der älteren Dokumente `2026-08-16-armor-graphics-and-silverfish-leg-animation-design.md` und `2026-08-17-all-armor-skin-system-design.md`. Insbesondere gilt nicht mehr, dass bestehende Würfelgeometrie, Bone-Zuordnung oder Itemmodell-Elemente unverändert bleiben müssen.

Die Doppelform-, Rezept- und Curio-Anforderungen aus `2026-08-18-dual-form-curio-crowns-design.md` bleiben bestehen. Lediglich ihre bisherige Würfelmodell-Umsetzung wird durch exakte Meshes ersetzt.

## Ziel

Alle sichtbaren Rüstungen, Kronen und Waffen verwenden dieselbe bewährte Asset-Methode wie die korrigierten Tripo-Mobs:

- das exportierte Tripo-Mesh ist die geometrische Quelle;
- dessen originale UV-Koordinaten und Texturzuordnung bleiben erhalten;
- das Modell wird nicht als angenäherte Sammlung von Blockbench-Würfeln neu gebaut;
- Optimierung, Rigging und Animation dürfen die sichtbare Form und Texturplatzierung nicht verändern;
- Inventar-, Hand-, Welt- und Spieleransicht werden separat abgestimmt und geprüft.

## Verbindliche Quellen

### Rüstungen

Die vorhandenen Tripo-Quellexporte unter `Modelle/Exports/armor_graphics_tripo/models` sind kanonisch. Der Bestand umfasst die vier vollständigen Familien True Void, True Celestial, True Living und Armor of Balance mit jeweils Helm, Brustplatte, Hose und Stiefeln. Fünfzehn Teile liegen als `tripo_highpoly.glb` vor; der True-Void-Helm liegt derzeit als `retopo_pilot.fbx` vor.

Die vorhandenen Dateien `*_tripo_cubes.bbmodel` sind nur historische Konvertierungsversuche. Sie dürfen weder Form noch UV-Aufteilung der neuen Laufzeitmodelle bestimmen.

### Kronen

Die Kampf- und Königsformen der Familien Void, Celestial, Living und Balance werden als echte Curio-Meshes behandelt. Vorhandene gute Exporte werden übernommen. Fehlende oder ungeeignete Quellen werden aus freigegebenen Mehransichtsreferenzen neu erstellt und aus Tripo exportiert.

### Waffen und Werkzeuge

Im aktuellen Bestand gibt es keine gleichwertigen Tripo-Quellexporte für die Waffen. Daher werden zuerst konsistente Mehransichtsreferenzen erstellt und danach echte texturierte Tripo-Modelle exportiert. Dies betrifft mindestens:

- die fünf Slime-Core-Schwerter;
- True Void Sword, True Celestial Sword und True Living Axe;
- Void-, Celestial-, Living- und Balance-Werkzeuge samt Schild;
- Sith-, Voidbound-, Celestial-, Living- und Balance-Sensen.

Die Registry wird vor der Umsetzung maschinell ausgewertet. Dadurch werden weitere tatsächlich registrierte Waffen einbezogen und reine Materialien, Talismane oder Spawn-Eier nicht versehentlich als Waffen behandelt.

## Asset-Pipeline

Für jedes Asset wird eine nachvollziehbare Kette gespeichert:

1. Konzept oder Mehransichtsreferenz;
2. unveränderter Tripo-Export;
3. normalisierte Arbeitskopie;
4. optimiertes Laufzeit-Mesh;
5. Rig-/Bone-Metadaten;
6. produktive Textur und Laufzeitressource;
7. automatisches sowie visuelles Prüfprotokoll.

Der Quellexport erhält eine Prüfsumme. Ein Konverter darf Positionen, Achsen, Skalierung und Mesh-Dichte normalisieren, aber UV-Inseln nicht neu anordnen. Falls eine Textur neu gebacken werden muss, wird ein visueller Vergleich mit dem Quellexport verpflichtend.

## Rüstungs-Rig

Rüstungen folgen dem Minecraft-Spielerskelett mit mindestens diesen unabhängigen Regionen:

- Kopf;
- Körper;
- linker und rechter Arm;
- linkes und rechtes Bein;
- linker und rechter Fuss, sofern die Stiefelform eine getrennte Bewegung benötigt.

Das Mesh wird nach räumlicher Zugehörigkeit segmentiert beziehungsweise gewichtet. Übergänge an Schulter, Hüfte, Knie und Stiefelrand müssen bei Bewegung geschlossen bleiben. Starre dekorative Teile dürfen einem Bone fest zugeordnet werden; verformbare Übergänge verwenden Gewichte oder eine nahtsichere Vertex-Zuordnung.

Die Laufzeit übernimmt Kopfrotation, Arm- und Beinbewegungen sowie Spielerposen vom originalen `HumanoidModel`. Sichtbare Prüfposen sind Idle, Gehen, Sprinten, Schleichen, Springen, Schwimmen, Angreifen, Blocken, Benutzen eines Gegenstands und Bogenhaltung.

Rüstung verändert die Spieler-Hitbox nicht. Körperferne Ornamente dürfen weder scheinbar schweben noch sich beim Animieren vom tragenden Teil lösen.

## Waffen-Rendering

Waffen verwenden ihr echtes Mesh in der Hand und als fallengelassenes Item. Für jede Waffe werden eigene Transformationen für folgende Kontexte festgelegt:

- rechte und linke Hand in der dritten Person;
- rechte und linke Hand in der ersten Person;
- Inventar/GUI;
- Boden;
- Itemrahmen beziehungsweise feste Darstellung.

Griffachse, Handposition und Vorwärtsrichtung werden aus dem Mesh bestimmt, nicht geraten. Sensen, Schilde und grosse Äxte erhalten separate Halteprofile. Waffen dürfen Hand oder Unterarm nicht sichtbar durchschneiden. Die Angriffsanimation bleibt mit Minecrafts Handbewegung synchron.

## Inventarsymbole

Das echte Laufzeit-Mesh und das Inventarsymbol sind getrennte Darstellungen desselben Designs. Für komplexe Modelle darf ein sauberes, pixelartiges 2D-Symbol aus einer festgelegten Dreiviertelansicht gerendert oder generiert werden. Das Symbol ersetzt niemals das Mesh in Hand, Welt oder am Spieler.

## Kronen und Curios

Kronen folgen der Kopfrotation und werden über den Curio-Slot `crown` gerendert. Ohne Helm liegen sie auf dem Kopf; mit Helm verwenden sie den bewährten Slime-Kronen-Offset und rutschen nach oben. Kampf- und Königsform erhalten getrennt feinjustierbare Offsets. Ring, Spitzen, Edelsteine und Seitenornamente müssen geometrisch verbunden sein.

Die bestehenden Umwandlungsregeln bleiben erhalten: eine Kampfkrone, ein Netheritebarren und sieben Diamanten ergeben die entsprechende Königsform; die Rückwandlung bleibt kostenlos.

## Qualität und Leistung

Die sichtbare Qualität des Tripo-Exports bleibt erhalten, aber Rohmodelle werden nicht ungeprüft direkt pro Spieler und Frame gerendert. Für jedes Asset gelten:

- keine fehlenden oder verschobenen UVs;
- keine schwebenden Fremdteile;
- keine invertierten Flächen oder falsche Vorderseite;
- keine unnötigen doppelten oder vollständig verdeckten Flächen;
- zusammengefasste Materialien und möglichst wenige Renderaufrufe;
- begrenzte Laufzeit-Mesh-Dichte anhand eines visuellen Vergleichs, nicht anhand eines pauschalen Würfelersatzes;
- Distanz- beziehungsweise Detailreduktion nur, wenn sie im normalen Spielabstand nicht sichtbar schadet;
- Texturen werden nur dann verkleinert, wenn die Materialdetails im Vergleich erhalten bleiben.

Mesh- und Texturdaten werden wiederverwendet und nicht pro Entity oder Renderaufruf neu geladen. Animationen dürfen keine dauernden grossen Speicherallokationen verursachen.

## Reihenfolge

### Pilot

Zuerst werden das vollständige Armor-of-Balance-Set und eine repräsentative Waffe umgesetzt. Der Pilot muss die komplette Kette beweisen: UV-treuer Import, Rigging, Animation, korrekte Handhaltung, Inventardarstellung und vertretbare Leistung.

### Serienumsetzung

Nach bestandenem Pilot folgen ohne weitere Designänderung:

1. True Void;
2. True Celestial;
3. True Living;
4. verbleibende Einzelrüstungen wie Corrupted Crystal und Schleimreaktor;
5. alle Kronenformen;
6. sämtliche registrierten Waffen-, Werkzeug-, Schild- und Sensenfamilien.

Fehlt für ein Asset ein brauchbarer Tripo-Export, wird es nicht durch ein Würfelmodell ersetzt. Stattdessen wird eine passende Mehransichtsreferenz erzeugt und ein neuer texturierter Export verlangt beziehungsweise erstellt.

## Automatisierte Prüfung

Die Tests prüfen mindestens:

- Vollständigkeit der Registry-zu-Asset-Zuordnung;
- vorhandene Quell- und Produktionsdateien;
- unveränderte Quellexport-Prüfsummen;
- gültige Mesh-Indizes, Normalen, UVs und Texturpfade;
- keine UV-Koordinaten ausserhalb des vorgesehenen Bereichs;
- erwartete Bone-Namen und zulässige Vertex-Zuordnungen;
- linke und rechte Körperregionen sind unabhängig bewegbar;
- keine ungebundenen Mesh-Inseln ausser ausdrücklich erlaubten Effekten;
- alle benötigten Item-Display-Kontexte besitzen Transformationen;
- Curio-Registrierung und Helm-Offset;
- keine fehlenden Ressourcen im fertigen JAR;
- deterministische Konvertierung;
- Performancebudgets für Dreiecke, Materialien, Renderaufrufe und Texturspeicher.

## Visuelle Abnahme

Jedes Asset wird zuerst in Blockbench oder einem gleichwertigen lokalen Mesh-Viewer gegen den originalen Tripo-Export verglichen. Anschliessend erfolgt die Prüfung im echten Forge-Client.

Für Rüstungen werden Vorder-, Rück- und Seitenansicht sowie alle relevanten Spielerposen aufgenommen. Für Waffen werden beide Hände, erste und dritte Person, GUI, Boden und Angriff geprüft. Kronen werden ohne Helm und mit Helm kontrolliert.

Ein Asset gilt nur als fertig, wenn:

- Form und Textur dem Tripo-Quellexport entsprechen;
- alle Körperteile unabhängig und natürlich folgen;
- nichts schwebt, gespalten oder falsch ausgerichtet ist;
- Waffen korrekt gegriffen werden;
- keine violett-schwarzen Fehlertexturen auftreten;
- der Build, die fokussierten Tests und der vollständige Release-JAR-Test bestehen;
- ein Clientvergleich keine deutliche zusätzliche Ruckelbelastung zeigt.

## Nichtziele

- Keine Änderung der Kampfwerte, Rezepte oder Spezialfähigkeiten ausser den bereits vereinbarten Kronenumwandlungen.
- Keine automatische Veröffentlichung oder GitHub-Freigabe innerhalb dieses Arbeitspakets.
- Keine Ersetzung guter Tripo-Geometrie durch Minecraft-Würfel nur zur einfacheren Konvertierung.
