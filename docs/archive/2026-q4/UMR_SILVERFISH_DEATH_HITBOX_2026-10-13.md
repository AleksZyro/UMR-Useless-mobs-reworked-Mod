# Silberfisch: Rückenlage, eingezogene Beine und kompakte Hitbox

Andrins Auftrag vom 13. Oktober: beim Tod umdrehen und die Beine wie in der angehängten Aufnahme einziehen; deutlich kleinere Hitbox. Als Todesanimation verstanden und vor der Arbeit ausdrücklich so angekündigt. Frühere Anweisung «Noch nicht neu starten» bleibt gültig.

## Änderung

- Neues V08-Animationsasset und eigener BB-Kandidat. Der Death-Clip dreht den Root auf 180°, klappt die sechs zweigeteilten Beine ein, lässt sie zweimal kurz zucken und hält danach still. Dauer 1.8 Sekunden, serverseitige Entfernung nach 44 Ticks: 2 Übergang + 36 Clip + 6 Endpose. Keine zusätzliche Vanilla-Seitwärtsdrehung.
- Körper-Hitbox von 0.99 × 0.81 × 1.12 auf 0.72 × 0.50 × 0.90 Blöcke reduziert (Breite × Höhe × Länge), rund 64 % weniger Volumen bei axialer Ausrichtung. Kopf-/Hinterteilboxen ebenfalls von 0.52 × 0.44 auf 0.38 × 0.32, Abstand zum Mittelpunkt von 0.585 auf 0.50. Sie überlappen den Körper weiterhin. Dekorative Extremitäten sind bewusst nicht vollständig treffbar. Die Kollisions- und Wegfindungsabmessungen verwenden die kleineren Werte ebenfalls.
- Modellskala 0.90, V07-Geometrie, 23 Bones, 69 Cuboids/414 Quads, V06-Pixelatlas/UVs sowie Idle, Walk, Attack und Hurt unverändert. Frühere V06-Animation als historische Ressource erhalten, keine alte Datei überschrieben. Eigene Sounds/Partikel unverändert.

## Evidenz

Kandidat: `Modelle/Exports/umr-studio/corrupted-silverfish/mc-death-curl-v08-20261013`.

- Offizieller installierter Blockbench-/GeckoLib-Exporter verwendet; kein Blockbench-UI-Import behauptet. Ein expliziter, nachvollziehbarer BB-Animationsstand, daraus der neue JSON-Export. Runtime-Renderer verweist auf `silverfish_v08.animation.json`.
- Echte GeckoLib-4.8.4-Controller-/Processor-/Renderersequenz: 233 Vierteltick-Samples, 48 Geometrieaufnahmen/79488 Vertexzeilen. Exakt kopierte und erneut mit der Entity verglichene Controllerregistrierung; kontrollierte Flags/Trigger/Uhr, keine vollständige Entity oder Client-Uhr. Death unterbricht Attack, erreicht Hold und hält vor der Entfernung dieselbe Endpose.
- 49 echte PNGs vollständig dekodiert, mehrere Vorher-/Zwischen-/Endposen persönlich angesehen. Dichte Prüfung von 361 interpolierten Autorenposen gegen den Boden. Vorschau `preview/death-roll-preview.gif`; sie wiederholt den Einmalclip nur zur Betrachtung.
- Alle 38 Forge-Servertests bestanden, einschliesslich gedrehter kompakter Hitboxen, verfehlter dekorativer Bereiche, echter Treffer, Navigation, Angriffe, Einmal-Sounds und Todes-/Part-Cleanup. Isolierte neue Testwelt unter `output/silverfish-death-v08-20261013/gametest`; keine Nutzerwelt verwendet. Gradle-Build erfolgreich. Vollständige Logs unter `evidence/`.

## Gefundene Prüfgrenze

Der unveränderte ältere ideale Euler-Vertexprüfer schlug bei beinahe 180° zunächst fehl: maximal 0.000336912 Autorenunits, UV null. Die installierte JOML-1.10.5-Quaternionrechnung verwendet gerundetes Float-`sin(halfAngle)` und `cosFromSin`; der Fehler tritt dabei vor der Matrixmultiplikation auf. Bytecode gelesen und mit `QuaternionWitness.java` gegen das echte JAR reproduziert. Der separate passende Float-Quaternion-Prüfpfad erreicht bei **unverändertem Grenzwert 2e-5** maximal 3.277e-6 Autorenunits, UV null. Die ursprüngliche ideale Fehlprobe bleibt in `final-geometry.json` ausdrücklich fehlgeschlagen; kein Produktionscode zur Umgehung geändert. Ein absichtlich verschobener Vertex bleibt ein Fehler. Ein eigener Test hatte zunächst den falschen Encoding-Namen `utf8-sig`; auf `utf-8-sig` korrigiert, Fehlprotokoll erhalten.

## Noch offen

Kein Minecraft-Neustart, kein Reload, keine Installation und kein F3+B-/Sicht-/Hör-/Netzwerk-/FPS-Pass. Das laufende Spiel verwendet weiterhin seinen bisher geladenen Stand. Der neue Stand ist im lokalen Entwicklungsprojekt vorbereitet; Release-/Kandidatenfreigabe bleibt ausstehend. Der UMR-Rig-Skill führte zur Trennung von unverändertem Rig, einzelnem Death-Clip und echter Controllerprüfung; der QA-Skill lässt den ungetesteten Client ausdrücklich offen.
