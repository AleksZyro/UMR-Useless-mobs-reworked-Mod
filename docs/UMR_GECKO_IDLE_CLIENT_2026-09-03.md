# Ozelot: offizieller GeckoLib-Renderpfad, noch keine Modellfreigabe

## Tatsächlich integriert

`GeckoIdlePilotRenderer` verwendet GeckoLib 4.8.3 `GeoReplacedEntityRenderer`
mit einem echten Idle-Controller. Das ist kein Wiederabspielen der alten
Java-Poseaufnahmen. Geometrie, Textur und Animation kommen aus dem separaten
`geckolib_idle_candidate/ocelot`-Export. Die normale Entity und ihr Gameplay
bleiben unverändert.

Nur die Kombination Entwicklungsumgebung, unsichtbare QA und Szene `ocelot`
aktiviert diesen Renderer. Ohne Opt-in bleibt `LivingOcelotRenderer` aktiv.
Die QA-Ressourcen werden nur beim expliziten Entwicklungsbuild kopiert;
sämtliche Jar-Aufgaben schliessen die drei `assets/usless_mobs/*/qa/`-Pfade aus.

Der Körperursprung wird um 4,105 Modellpixel auf Z korrigiert. Dieser Wert
stimmt mit dem körperzentrierten Kandidaten überein. Die vier Kameraansichten
zielen auf die Entity-Mitte statt auf die frühere Laufstrecke.

## Gespeicherte Clientbelege

- `Modelle/Exports/model_qa/ocelot-gecko-idle-20260903`: erster erfolgreicher
  Clientlauf, elf Bilder; Kamera schnitt Teile am Bildrand ab. Keine Freigabe.
- `Modelle/Exports/model_qa/ocelot-gecko-idle-centred-20260903`: erfolgreicher
  Clientlauf in 1m 54s, zwölf Bilder inklusive beider Seiten, Front und Rücken.
  Je Aufnahme 26 tatsächliche GeoBone-Winkel und gleiche Render-/Capture-ID.
  Alle zehn vorgesehenen Bone-Tracks bewegen sich innerhalb ihrer Autorenwerte.
  Die übrigen Bones bleiben in Ruhe. Dies beweist weder exakte Controllerphase
  noch Weltmatrizen, Pixelbindung oder natürliche Bewegung.

Visuell betrachtet wurden die Bilder `gecko_idle-60`, `gecko_idle-opposite`
und `gecko_idle-front` des zentrierten Laufs. Modell und Textur sind sichtbar,
die Figur passt vollständig ins Bild, keine klar abgetrennten Gliedmassen in
diesen Standansichten. Der Rumpf bleibt zu kastenförmig, der Schwanz sehr gerade,
Gesicht und Fell wirken noch schematisch. **Ästhetische Freigabe: nein.**
Die statische Front passt zum blauen Blickrichtungsvektor; das ersetzt keine
neue Lauf-/KI-Prüfung mit diesem Renderer.

## Prüfkette korrigiert

Ein nachfolgender normaler Build entfernt die temporären QA-Ressourcen aus
`build/resources/main`. Ein zunächst dort angesetzter Dauertest scheiterte
deshalb mit `FileNotFoundError` (57 bestanden, einer fehlgeschlagen).

`gecko_review_inputs.py` sichert jetzt vor einem neuen Clientlauf genau die vier
Autoren-/Runtime-Dateien samt SHA-256 in dessen eigenem `inputs`-Ordner. Nach
dem Clientende werden die drei gebauten Runtime-Dateien damit verglichen.
Vorhandene Archive werden nicht überschrieben. Ein späterer normaler Build
kann die gesicherten Prüfeingaben nicht mehr entfernen. Die Hashkontrolle ist
ein Dateinachweis, kein unabhängiger Beweis für vom Grafiktreiber geladene Bytes.
Alte Aufnahmen werden nicht nachträglich mit angeblichen Vorab-Manifesten versehen.

Der neue unsichtbare Echtlauf
`Modelle/Exports/model_qa/ocelot-gecko-idle-retained-20260903` ist erfolgreich
beendet (`BUILD SUCCESSFUL in 2m 42s`, zwölf Aufnahmen, Cleanup bestätigt).
Sein `inputs`-Ordner enthält die vier Vorab-Dateien, das Hashmanifest und den
erfolgreichen nachgelagerten Buildvergleich. Der separate Bone-Auditor besteht
gegen genau die dort gesicherte Autorenquelle: 26 Bones, zehn bewegte Tracks.
Das neue Seitenbild bei Tick 60 wurde betrachtet und zeigt weiterhin dieselben
offenen anatomischen Schwächen. Der Projekt-Wahrheitscheck bleibt grün.

59 fokussierte Tests bestehen nach dieser Reparatur. Negative Tests verwerfen
falsche Renderframes, eingefrorene Schwanzanimation, falschen Snapshottyp,
veränderte Builddateien und beschädigte Archive. Der Test simuliert zusätzlich
das Entfernen eines eigenen temporären Buildordners.

Das vorhandene lokale Alpha-3-JAR wurde separat gelesen: null QA-Asset-Einträge;
der bestehende JAR-Auditor bestätigt 14 Exact-Mobs, sieben Weighted-Mobs und
47 Pflichtdateien. Kein neu veröffentlichter oder vollständig spielgeprüfter
Release. Die QA-Klassen selbst liegen weiterhin im Haupt-Source-Set und sind
in Produktion abgeschaltet; nur die QA-Assets werden ausgeschlossen.

## Offene Gates

- Der neue offizielle Renderpfad läuft bislang nur mit dem Ozelot-Idle.
- Husk-Skalierung und Hand-/Axt-Layer sind dort noch nicht integriert.
- Gemeinsame Lauf-, Angriffs-, Verletzungs- und Todesclips fehlen weiterhin.
- Kein Blockbench-Editor-UI-Review, kein FPS-Benchmark, keine Nutzerfreigabe.
- Keine dauerhafte Modellübernahme, kein Commit, Push oder Release.

Der aktuelle nächste Modellschritt muss Bewegung/Anatomie verbessern; weitere
Parserprüfungen allein erfüllen den gewünschten Qualitätsanspruch nicht.
