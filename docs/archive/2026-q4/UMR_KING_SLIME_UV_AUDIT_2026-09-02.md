# King-Slime-Materialprüfung – 2. September 2026

## Tatsächliche Ingame-Nachprüfung mit geschütztem Start

Der später im selben Arbeitstag abgeschlossene Lauf ersetzt die untenstehende
Aussage «noch nicht gestartet». Die Fenstersteuerung wurde zuvor mit einem
separaten Java-Vertragstest und einer echten GLFW/OpenGL-Probe geprüft; Details
unter `tools/visual_qa/hidden_window_agent/README.md`.

Der echte Client wurde mit `-PumrQaScene=king_material -PumrQaHidden=true
-PumrQaExit=true -PumrQaCombat=false` in der neuen Weltkopie
`king-material-hidden-20260902` gestartet. Offline-Gradle endet erfolgreich
nach 1m 29s; der Schutz meldet sich vor Forges erster GL-Fenstererzeugung.
Die Testentitäten werden entfernt, die ursprüngliche Kameraposition und
Debug-/Pause-Einstellungen wiederhergestellt und der Client beendet sich.

Gesicherte Dateien unter `Modelle/Exports/model_qa/king-material-hidden-20260902/`:

- `umr-qa-king_material-crown-front.png`
- `umr-qa-king_material-crown-quarter.png`
- `umr-qa-king_material-crown-rear.png`
- `client.log`, SHA-256 `3A82FCBB3804E14A9F0C532FCA6DCF56D98D929794A658C0262BDAD4B275DB1E`
- `options-before.txt`; identisch zum anschliessenden `run/options.txt`,
  SHA-256 `58BBCC9D6FBFA44126CBAD4AA8632AE13D4A5F4F89976C2438E4274804F29C5F`.

Verwendeter Agent-JAR: SHA-256
`C91F27F1C456227A0252DD58197B3F59FAE95DEA7CA807C72C60DAEA6F4634BA`.
Keine externen Uploads, keine Tastatur-/Zwischenablage-/Fokussteuerung.

**Sichtbarer Befund:** Krone goldfarben, Körper blau, kein goldener Body-Fleck
aus der vorherigen Texelüberlappung erkennbar. Schnee verdeckt Details und die
FOV-Regel schaltet erst vor der dritten Aufnahme auf 50°. Deshalb nur die
Materialtrennung bestätigt; keine umfassende Silhouetten-/Animationsfreigabe.
Kein Reload- oder Ressourcenpaketwechseltest, keine Spiel-FPS-Messung.

39 fokussierte Tests bestehen nach Einbindung des Schutzes in Gradle und den
Pilot-Runner (zwei bestehende Pillow-Warnungen). Der Wiederherstellungstest des
Runners simuliert weiterhin einen gescheiterten Client; seine Fake-Umgebung
enthält nun auch den erwarteten Agent-Dateipfad. Kein neuer Release oder Push.

## Folgeänderung: Materialtrennung implementiert, Ingame-Prüfung offen

Die nachfolgende ursprüngliche Diagnose beschreibt den Stand **vor** dieser
Renderer-Reparatur. `KingSlimeRenderer` verwendet nun GeckoLibs
`DynamicGeoEntityRenderer` und überschreibt die Textur ausschliesslich für den
Bone `crown` mit dem vorhandenen `textures/item/crown_band.png` (16×16).
Der Body bleibt bei seiner bisherigen Textur; keine Änderung an PNG oder GeoJSON.
Auch die Item-Krone bleibt unverändert.

`KingSlimeCrownUv.remap()` überträgt die Kronen-UVs 60..64 des 64er Atlas auf
das volle Bandmaterial. Die Rechnung berücksichtigt ausdrücklich die anschliessende
64/16-Skalierung in `DynamicGeoEntityRenderer.createVerticesOfQuad()`.
Geometrie, Normalen und ursprüngliche Baked-UVs bleiben unverändert. Remappte
Quads werden pro Baked-Modell wiederverwendet; der Cache wird bei Modellwechsel
geleert. Kein Neuanlegen aller Kronenvertices in jedem Frame, keine gemessene
FPS-Aussage.

API-Evidenz: Nur lesende `javap -c -p`-Prüfung der installierten offiziellen
`geckolib-forge-1.20.1-4.8.3.jar`, insbesondere `DynamicGeoEntityRenderer`,
`GeoQuad` und `GeoVertex`. Context7 scheiterte an abgelaufenem OAuth; der
Fallback-Webabruf lieferte keine Quelle und wurde nicht als Evidenz verwendet.

Neue Regressionstests bestätigen Rendererbindung, alle 36 unveränderten
Kronen-Face-UVs, das bestehende opake Goldmaterial und die opt-in Prüfszene.
Eine Java-Probe kompiliert und führt die tatsächliche Produktionsklasse aus:
33 UV-Stützpunkte landen nach der GeckoLib-Skalierung auf 0..1. Zwei fehlende
Implementierungen und die fehlende Prüfszene wurden vor den Änderungen als
Testfehler beobachtet.

Zusammen mit UV-/Slime-/Hintergrund-QA: **36 Tests bestanden**, zwei bestehende
Pillow-Warnungen. `compileJava --offline` endet mit `BUILD SUCCESSFUL in 18s`;
bekannte Gradle-Abkündigungshinweise bleiben. Projekt-Wahrheitscheck besteht.

SHA-256 vor und nach der Änderung identisch:

- `geo/king_slime.geo.json`: `0073C276825F1A305BD01F96FFD3D3D0D41EDF0CDD255F5A152241DA6F97E467`
- `textures/entity/king_slime_geo.png`: `825659B7022360000C0FBD60AF37190BA937DDA7123AE182FE2EEA5CC010B24E`
- `textures/item/crown_band.png`: `B89916D0B46CF5E77B618C24FC5E9CD16D92B62F4B08AA42A5BC5E4B6A1C17BB`

**Offen:** `umr.qa.scene=king_material` ist für Front-/Dreiviertel-/Rückansicht
vorbereitet (Grösse 8, NoAI, ohne Angriffs-/Todessequenz, anschliessendes Entfernen
der Testentitäten und Wiederherstellen der Kameraposition). Diese Szene wurde
noch nicht ausgeführt. Nur in einer separaten Testwelt verwenden: NoAI ist kein
generelles Abschalten sämtlicher eigener Boss-Ticklogik.
Im bisherigen Startpfad ist kein verifizierter Schutz gegen automatischen
Fensterfokus nachgewiesen. Deshalb kein neuer Clientstart, solange der
Hintergrundstart nicht abgesichert ist. Keine visuellen Bilder dieser Reparatur,
kein vollständiger Build/Release, kein Push. Ressourcenpakete mit abweichenden
Atlasdimensionen und Reload im echten Client sind ebenfalls noch nicht geprüft.

## Ergebnis

Die frühere 64×64-Auflösungs- und UV-Grenzprüfung war keine vollständige
Materialfreigabe. Der aktuelle King Slime benötigt weiterhin eine Kronenprüfung.
In diesem Schritt wurden **keine Runtime-Modelle oder Bilder verändert**.

Die gesicherte Quelle `Modelle/Exports/slime_texture_review/king_slime_geo_before_repair.png`
zeigt sechs blaue Flächen in einem 3×2-Raster, davon eine mit Gesicht. Die aktuelle
Textur enthält dieses Raster verkleinert. Die expliziten Body-Face-UVs passen zu
dieser Rasteraufteilung: Das gesamte Bild zu verkleinern ist hier nicht allein
ein Beweis für eine falsche Flächenzuordnung. Die Qualität der Verkleinerung
und die sichtbare Orientierung sind damit noch nicht freigegeben.

Anders bei `crown`: Alle 36 Flächen der sechs Kronen-Cuboids verwenden
`uv=[60,60], uv_size=[4,4]`. Von diesen 16 Texeln sind 12 blau-dominant;
kein Texel erfüllt den dokumentierten Gold-Farbheuristiktest. 12 Texel werden
gleichzeitig vom Body benutzt. Vier liegen ausserhalb der Body-Abdeckung.
Gold auf diese Stelle zu malen würde damit auch den Körper verändern.

Der registrierte `KingSlimeRenderer` ist ein `GeoEntityRenderer` mit
`KingSlimeModel`, das `textures/entity/king_slime_geo.png` lädt. Er fügt keine
separate Kronenschicht hinzu. Die existierende `KingCrownLayer` ist eine alte
Vanilla-Slime-Schicht und wird im untersuchten Java-Quellcode nicht instanziiert.
Ihre Anwesenheit ist deshalb kein Nachweis einer zusätzlich korrekt gerenderten
Item-Krone.

## Neue reproduzierbare Prüfung

```powershell
$env:PYTHONPATH='.;.codex-tmp/pydeps'
python -m tools.texture_qa.geo_uv_material_audit src/main/resources/assets/usless_mobs/geo/king_slime.geo.json src/main/resources/assets/usless_mobs/textures/entity/king_slime_geo.png
python -m pytest tools/tests/test_geo_uv_material_audit.py tools/tests/test_approved_slime_textures.py -q
```

`geo_uv_material_audit` liest ausschliesslich Dateien. Es unterstützt explizite
Per-Face-UVs inklusive negativer UV-Grössen, dedupliziert wiederholte Flächen,
meldet überlappende Texel zwischen Bones und weist falsche Dimensionen,
nicht-endliche Koordinaten, UVs ausserhalb des Atlas und nicht unterstützte
Box-UVs zurück. Farben sind Heuristiken, keine automatische Materialerkennung.
Die Texelabdeckung ist konservativ über die UV-Rechtecke berechnet; keine
GPU-Filterung, Mipmaps, Beleuchtung oder tatsächlichen Bildfragmente simuliert.
Gemeinsam benutzte Texel können absichtlich sein und sind kein generischer Fehler.

Aktuelles Ergebnis:

| Bone | Abgedeckte Texel | Blau-dominant | Gold-Heuristik | Transparent |
| --- | ---: | ---: | ---: | ---: |
| body | 2490 | 2490 | 0 | 0 |
| crown | 16 | 12 | 0 | 0 |

12 gemeinsam verwendete Texel. `visual_approval=false`.

Neun neue Prüffälle wurden zuerst mit nicht implementierter Prüfung als Fehler
beobachtet und bestehen nach Implementierung. Zusammen mit sechs bestehenden
Slime-Texturtests: **15 bestanden**, zwei bestehende Pillow-Abkündigungswarnungen.
Die Runtime-Dateien blieben beim Integrationstest bytegleich.

## Nächste Reparatur / Grenzen

Die Krone benötigt einen eigenen, nicht vom Körper verwendeten Texturbereich
oder eine korrekt integrierte separate Materialschicht. Dabei Originalgrafik
bewahren, Body-UVs vor/nach vergleichen und Krone im tatsächlichen Renderer
kontrollieren. Ein Gold-Farbtest allein reicht für die visuelle Abnahme nicht.
Keine neue Textur generiert, kein Client gestartet, kein Upload, kein Release.

Die Bezeichnung «Crush Spear» konnte in der gezielten Suche nach
`crush.?spear|spear|speer|crush` in Java-/JSON-Ressourcen, Dokumentation und
Item-Art-Quellen keinem Item zugeordnet werden. Kein anderes Item auf Verdacht
ersetzt. Zur eindeutigen Zuordnung fehlt weiterhin die tatsächliche Item-ID
oder eine lesbare Inventaraufnahme.
