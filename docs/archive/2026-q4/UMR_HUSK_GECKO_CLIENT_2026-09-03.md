# Husk: offizieller Renderpfad und Hand-Anker

## Implementierung

Der separate `GeckoHuskPilotRenderer` lädt den vorhandenen offiziellen
GeckoLib-Kandidaten mit 19 Bones, 645 Cuboids und einem viersekündigen
Idle-Clip. `BlockAndItemGeoLayer` hängt die echte Minecraft-Axt an
`axe_anchor`, ein Kind von `hand_right`. Körper und Item erben denselben
Root-Transform; kein zusätzlicher Schulterversatz. Der Clip bewegt Brust,
Hals, Kopf und beide Oberarme starr.

Aktivierung nur in der Entwicklungsumgebung mit unsichtbarer QA,
`geckoIdle` und Szene `rooted_husk`. Ohne diese Kombination bleibt der
normale Husk-Renderer erhalten. QA-Ressourcen bleiben aus Jars ausgeschlossen.
Der Runner sichert Eingaben und prüft die gebauten Ressourcen byteweise.
Ozelot-spezifische Lauf-/Angriffsoptionen werden beim Husk abgewiesen.

## Erste tatsächliche Prüfung

`Modelle/Exports/model_qa/rooted-husk-gecko-idle-20260903`:
erfolgreicher unsichtbarer Clientlauf in 1m 18s, zwölf Bilder samt gleichzeitigen
Bone-Snapshots, Cleanup und wiederhergestellter Hitbox-Anzeige. Alle 19 Bones
vorhanden, fünf erwartete Tracks bewegen sich; pro Frame ein Axt-Zeichenaufruf.
Front und Seite erneut angesehen: Axt reicht von der rechten Hand nach vorne,
Füsse nahe der Bodenfläche, Gesicht sehr schlecht lesbar. Kein Nachweis für
korrekte Griff-Weltmatrix oder alle Blickwinkel allein aus dem Zeichenaufruf.

Die erste Skalierung war 1,32 / 1,42 / 1,32: eine unbeabsichtigte vertikale
Streckung. Ein neuer Test schlägt dagegen nachweislich fehl. Korrektur auf
einheitlich 1,32 erhält die Autorenproportionen: statisch 1,98 Blöcke hoch
und 1,0725 breit. Die bestehende Hitbox wird nicht zum Erzwingen einer
bestimmten Körperform benutzt. Geometrie und PNG bleiben unverändert.

## Nachprüfung der einheitlichen Skalierung

`rooted-husk-gecko-uniform-20260903` scheiterte vor dem Clientstart an
Sandbox-Netzwerkrechten für den Gradle-Wrapper. Keine Spielprüfung in diesem
Verzeichnis. Der genehmigte Lauf `rooted-husk-gecko-uniform-v2-20260903`
mit dem Benutzer-Cache bestand in 1m 11s: zwölf vollständige Frames, erneut
19 Bones/fünf bewegte Tracks und genau ein Axt-Zeichenaufruf pro Bild.
Seitenframe 60 und Front betrachtet: keine getrennten Gliedmassen in diesen
Ruheaufnahmen, Füsse auf Bodenniveau; weiterhin schematisches Gesicht.
Das ursprüngliche Mesh und die ursprüngliche PNG behalten ihre SHA-256-Werte.
134 fokussierte Tests bestanden vor Ergänzung der zweiten Bildserie als
dauerhafter Regressionstest; anschliessend beide Serien separat geprüft.

## Grenzen und nächste Schritte

- Noch keine ästhetische Freigabe: Gesicht, Anatomie und Texturwirkung sind
  weiterhin unzureichend. Die Bezeichnung einer Kamera als Front allein
  beweist keine richtige Modellachse; vor einer Drehung eindeutige
  Gesichtsmerkmale gegen die Quelle prüfen.
- Nur Ruheclip integriert. Eigenständige Kopfbewegung, Lauf, Axtangriff,
  Trefferphase und Rückkehr müssen noch im offiziellen Pfad geprüft werden.
- Nur rechte Haupthand; Linkshänder und Nebenhand nicht unterstützt.
- Keine allgemeine Kollisions-/Culling-, Baby- oder Multiplayer-Freigabe.
- Kein neuer Blockbench-UI-Test, keine Produktionsübernahme, kein Release
  oder Push. Die ursprünglichen Modelldateien werden nicht ersetzt.

## Wiederholen

```powershell
& tools/visual_qa/run-gecko-idle-review.ps1 -ReviewName unique-husk-idle-review -Mob rooted_husk
python -m tools.visual_qa.audit_gecko_idle Modelle/Exports/model_qa/unique-husk-idle-review Modelle/Exports/model_qa/unique-husk-idle-review/inputs/rooted_husk.bbmodel --clip animation.rooted_husk.idle
```

Der Auditor weist fehlende/doppelte Axt-Zeichenaufrufe und falsche
Anker-/Szenenmetadaten ab; vier negative Testkopien belegen dies.
Das ist eine technische Prüfung, keine automatische Bildqualitätsbewertung.
