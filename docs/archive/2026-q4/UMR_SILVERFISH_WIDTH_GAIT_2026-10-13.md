# Silberfisch V07: Breite, Rückenplatten und Beingang

## Auftrag und Umsetzung

Andrin bestätigt ausdrücklich, dass der Spalt **zwischen den Rückenplatten** gemeint ist.
Das freigegebene V06-Original bleibt erhalten. Kandidat:
`Modelle/Exports/umr-studio/corrupted-silverfish/mc-backplate-v07-20261013`.

- Vier vorhandene Platten verlängert: hinteres Ende beider Segment-1-Platten +1,1 Modell-Einheiten,
  vorderes Ende beider Segment-2-Platten −0,4. Die gemeinsame Quernaht überlappt jetzt.
  Beide Besitzer haben in sämtlichen vorhandenen Clips keine relative Bewegung.
- Keine zusätzlichen Quads: weiterhin 69 Cuboids, 414 Quads, 828 Dreiecke, 23 Bones.
  Alle Kristalle und die übrigen 65 Cuboids unverändert.
- Originalatlas 256×128, UVs, Rig und fünf Animationsdateien unverändert. Die vier
  längeren Platten strecken ihre bisherigen bemalten Flächen längs geringfügig;
  es wurden keine neuen oder fremden Texturpixel erzeugt.
- Renderer skaliert gleichmässig auf 90 %. Normaler Beingang umfasst rund 0,987 Blöcke
  Breite. Körper-Hitbox: 0,99 breit, 0,81 hoch, 1,12 lang; Kopf/Schwanz je
  0,52×0,44 bei ±0,585 Längsabstand. Die 0,01-Block-Breitenreserve verhindert,
  dass Vanilla den Navigationsknoten auf zwei Blöcke aufrundet.
  Diagonale AABBs sind absichtlich breiter; Trefferposen können mit Extremitäten leicht überstehen.
- Laufclip fest 3× so schnell: 0,8 Sekunden Quellclip werden in ca. 0,267 Sekunden abgespielt.
  Ruhe, Angriff, Treffer und Tod bleiben 1×. Kein dynamischer Speed-Multiplikator,
  der in GeckoLib 4.8.4 beim Umschalten mitten im Clip die Phase verschiebt.
  Dies ist keine vollständige geschwindigkeitsabhängige Welt-Fussverriegelung.

## Prüfungen

- 16 echte Blender-Vorher-/Nachher-Ansichten, inklusive oben, unten, Front, Rückseite,
  beiden Seiten und Perspektive; persönlich betrachtet. Rückenlücke sichtbar geschlossen.
  Offizieller installierter Blockbench-/GeckoLib-Geometriecodec verwendet;
  kein Blockbench-Editor-Import behauptet.
- 21 Python-Tests bestanden: Original-/UV-/Clip-Erhalt, vier isolierte Änderungen,
  echte inverse Strahl-/Cuboid-Prüfung über der früheren Öffnung sowie geänderte
  Platten in sämtlichen Clip-Samples innerhalb der skalierten Körperhülle.
- Abschliessend 36 echte Servertests bestanden, inklusive ein Block breiter gerader Gasse,
  Wandkollision, Teil-Hitboxen und unabhängigem Gang-/Aktionstempo.
  Erster Versuch scheiterte am generischen Typ im neuen Test; korrigiert,
  ursprüngliches Fehlerlog erhalten. Zusätzlicher echter Navigationstest bewegt den Mob
  über eine ebene Fläche und besteht ebenfalls (`gametest-v07-navigation.log`).
  Die fehlende Client-Laufaufnahme ist damit kein Beleg für allgemein defekte Navigation;
  die konkrete stillstehende Teststeuerung bleibt separat ungeklärt.
- V07-Build und separater QA-SourceSet erfolgreich; JAR-Prüfung mit 53 erforderlichen
  Einträgen bestanden, kein QA- oder GameTest-Code im normalen Mod-JAR.
- Echter Forge-Client gestartet. Front/F3+B, geschlossener Rücken von oben, Seite
  und tatsächliches Modell nach Ressourcen-Reload aufgenommen und geprüft.
  Anders als die alte V06-Aufnahme wartet der Reload-Test auf das Ende des Lade-Overlays.
- **Laufaufnahme nicht bestanden:** In der automatischen Client-Laufprobe blieb die
  Testfigur bei (0,81,5), Controller folgerichtig bei Idle/1×. Die 31 als `walk-*`
  benannten Diagnosebilder sind deshalb kein Nachweis für natürlichen Beingang.
  Dieser Fehler wird nicht durch Umbenennen oder eine beschleunigte Bildfolge verdeckt.
  Natürlicher Gesamteindruck, Start/Stopp, Bodenkontakt beim tatsächlichen Laufen,
  Hörtest, Mehrspieler und FPS-Benchmark bleiben offen.

## Schutz und Belege

Neue separate Welt: `output/silverfish-width-gait-20261013/client/saves/silverfish-width-gait-test`.
Die zuvor vom Nutzer weitergespielte `silverfish-hitbox-test-v2` blieb unangetastet.
Der Client bleibt für den Nutzer offen, die abschliessend frisch erzeugte Figur hat normale KI.
Die Testplattform/Objektsteuerung läuft nur im opt-in QA-SourceSet und ausschliesslich
im exakt erlaubten neuen Testpfad. Kein externer Launcher und keine andere Spielerwelt verändert.

`output/silverfish-width-gait-20261013/before/` enthält betroffene Ausgangsdateien.
V06-Modell und alte Laufzeitressourcen blieben erhalten. UMR-Modell-/QA-Skills führten
zur separaten Kandidatenkopie und zur ausdrücklichen Trennung von Messung und Sichtfreigabe.
V07-Pipeline bleibt `in_progress`, umfassende Promotion bleibt blockiert.

| Artefakt | SHA-256 |
| --- | --- |
| V06-Original-BBMODEL | `67d4c24a8edb36c5311e288b73b43e4d52c37523a8d318a86d23954914dadf2e` |
| V07-BBMODEL | `7244489ac26e4b04e363dd259a1656703696a1f751c662eb25ab75c70d957a9d` |
| Neue `silverfish_v07.geo.json` | `4308ee11b2e25b899f83dbf11108322d98d95dcb15b4194df9ad18c59d9416bc` |
| V06-Textur, weiter aktiv | `49cb47e45cd747b4c76e45135db24a116dd7f31ce13096a889d64fa0fe3ea487` |
| V06-Animation, weiter aktiv | `7b88c2d52c8dac69ee2c53f759ebd3cbdc61fbcd2568be73734a10eb8cbf1116` |
| V07-JAR | `fcb48c9ae9dc0cf3c8c142c4178ac9210c6230bacc58beb17e7e752c20cfe1eb` |

Reproduzierbare Befehle mit lokalem Temurin 17.0.20 und WrapperMain:

```text
--offline --no-daemon -I tools/visual_qa/silverfish-width-gait-test.gradle build runGameTestServer
--offline --no-daemon -I tools/visual_qa/silverfish-width-gait-test.gradle -PsilverfishClientQa=true runClient --args="--quickPlaySingleplayer silverfish-width-gait-test --width 1280 --height 720"
python -m pytest tools/tests/test_silverfish_v07.py tools/tests/test_umr_project_truth.py tools/tests/test_verify_release_jar.py tools/corrupted_silverfish_v5/tests/test_multipart_hitbox.py tools/corrupted_silverfish_v5/tests/test_clearance_escape.py -q
python tools/verify_release_jar.py build/libs/usless_mobs-1.0.0-alpha.3.jar
```

QA-Treiber nicht erneut über einen zwischenzeitlich weitergespielten Stand laufen lassen.
