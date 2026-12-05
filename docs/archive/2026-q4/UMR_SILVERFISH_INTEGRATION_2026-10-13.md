# Silberfisch V06: Hitbox und lokale Minecraft-Integration

Stand: 13. Oktober 2026. Menschlicher Auftrag: Hitbox korrigieren, implementieren, Minecraft starten.

## Ergebnis

Der freigegebene V06-Silberfisch läuft im echten Forge-1.20.1-Client mit GeckoLib 4.8.4.
Die Renderer-Factory verwendet `CorruptedSilverfishCuboidRenderer`; die alten Tripo-Dateien
bleiben unverändert vorhanden und werden von diesem Renderer nicht geladen.
Geometrie, Textur und fünf Clips wurden nicht neu gestaltet. Der Export erfolgte mit dem
installierten Blockbench-5.1.6-Codec und GeckoLib-Plugin, nicht durch handgeschriebene Geometrie.

- 23 Bones, 69 Cuboids, 414 Quads, 828 Dreiecke; eingebettete 256×128-PNG unverändert extrahiert.
- Körper: 1,16 breit × 0,92 hoch × 1,24 lang. Seine AABB umschliesst das gedrehte Rechteck;
  sie bleibt bewusst eine Minecraft-AABB, keine präzise Mesh-Kollision.
- Kopf/Schwanz: je 0,58 breit × 0,48 hoch bei ±0,65 Längsabstand; Schwanzunterkante +0,04.
  Der Hauptkörper regelt Bewegung, beide Endteile leiten Schaden an denselben Mob weiter.
- Teil-IDs werden wie beim Forge-EnderDragon reserviert und beim Spawn-Paket remapped.
  Positionsupdates nach Spawn/Teleport und die vorherigen Tickpositionen sind synchronisiert.
  Gleichartige Teiltreffer im selben Tick verursachen keinen doppelten Schaden.
- Vanilla-Rotüberlagerung für Treffer/Tod bleibt aktiv. Die unveränderte 1,2-Sekunden-Todesanimation
  wird gehalten; serverseitige Entfernung nach 26 Ticks ohne zusätzliche 90°-Todesdrehung.
- Vorhandene Kristall-Sprungbiss-/Nova-Attacken, Sounds und Partikel bleiben integriert.

## Verifikation

| Prüfung | Ergebnis |
| --- | --- |
| Aktive Ressourcen-/Rendererbindung und erhaltene Legacy-Ressourcen | `UMR_PROJECT_TRUTH_PASS`, active=V06 |
| Lokale Python-Prüfungen | 17 bestanden |
| Finaler Build + echter Forge-GameTestServer | Exit 0, 33 erforderliche Tests bestanden |
| Neue GameTests | ID-Reservierung/Serverlookup/Remapping, Drehung/Spawnposition/Überlappung, echte Kopf-/Schwanztreffer/Deduplizierung, Todesdauer/Part-Cleanup, F3+B-Interpolationspositionen |
| JAR-Vertrag | 52 obligatorische Einträge vorhanden; keine QA-/GameTest-Klassen enthalten |
| Echter Client | Welt geladen, Modell/Textur sichtbar, Front/Seite/diagonale F3+B-Aufnahmen visuell geprüft |
| Echter Netzwerk-Treffer | Client greift Kopf-Part-ID an; Servergesundheit 14 → 13 bestätigt |
| Sichtbarer Schaden/Kampf | Rotes Aufblinken, Kristallpartikel, Sprung und Nova aufgenommen; Nova-Zielgesundheit nach Kampf 87/100 |
| Ressourcen-Neuladen | Abschluss im Log bestätigt; geplante Aufnahme 13 zeigt noch den Mojang-Ladebildschirm und belegt daher keine Sichtprüfung nach dem Reload |
| Speichern | In beiden Läufen erfolgreich; erster Client vom Nutzer geschlossen, zweiter offen gelassen |

Der erste Clientlauf deckte eine echte Debug-Darstellungslücke auf: Forge interpoliert Parts
mit `xOld/yOld/zOld`, nicht allein mit `xo/yo/zo`. Korrigiert, durch fünften Hitbox-Test abgesichert
und im zweiten Client visuell bestätigt: grüne Kopf-/Schwanzboxen und weisse Körperbox passen.

Grenzen: Kein Mehrspieler-/Latenztest mit zwei getrennten Clients, kein subjektiver Hörtest,
kein FPS-/Lastbenchmark, keine vollständige framegenaue Controller-/Bisskontaktprüfung und
kein verwendbarer visueller Nachweis nach dem Ressourcen-Reload. Aufnahme 13 ist ausdrücklich kein visueller Pass.
Die Kandidatenpipeline bleibt deshalb `in_progress`/`promotion=blocked`; lokale Einbindung
auf ausdrücklichen Auftrag ist keine umfassende Release- oder Qualitätsfreigabe.
Die UMR-QA-Regeln führten zur getrennten Testwelt und zur unveränderten Aufbewahrung der alten Assets.

## Belege und Schutz bestehender Arbeit

Alles unter `output/silverfish-integration-20261013/`:

- `before/`: unveränderte betroffene Ausgangsdateien.
- `author-bounds.json`: FK-Vermessung aller fünf Clips in 0,025-Sekunden-Schritten.
- `build-and-gametest-2.log`: finaler Serverlauf, SHA-256 `4aface509ce11b28b1a13e0747217b57d47f5bb1d48f1c9b0342c9e124ba622b`.
- `client-r2-evidence.log`: abgeschlossene QA-Logkopie; das aktive Clientlog kann danach weiterwachsen.
- `client/screenshots/silverfish-v06-r2-*.png`: 13 echte Framebuffer-Aufnahmen.
- `client/saves/silverfish-hitbox-test-v2`: zweite separate Testwelt. Die erste Testwelt blieb erhalten.

Keine bestehenden Spielerwelten, Launcher-Modordner oder anderen Mob-Modelle verändert.
Der QA-Treiber liegt in `tools/visual_qa/silverfish_client/java` und wird nur durch das opt-in
Init-Skript als separate SourceSet geladen; im normalen Mod-JAR ist er nicht enthalten.
Nach der Prüfung wird der Silberfisch in der Testwelt wieder mit normaler KI freigegeben.

## Feste Ressourcen und Build

| Datei | SHA-256 |
| --- | --- |
| V06 BBMODEL (freigegebene Quelle) | `67d4c24a8edb36c5311e288b73b43e4d52c37523a8d318a86d23954914dadf2e` |
| `geo/silverfish_v06.geo.json` | `eae8c73c35c82a2f2d46efa680ff711af0e2e654f83349e8cc79c8c7b72945b3` |
| `textures/entity/silverfish_v06.png` | `49cb47e45cd747b4c76e45135db24a116dd7f31ce13096a889d64fa0fe3ea487` |
| `animations/silverfish_v06.animation.json` | `7b88c2d52c8dac69ee2c53f759ebd3cbdc61fbcd2568be73734a10eb8cbf1116` |
| Finale `CorruptedSilverfishEntity.java` | `3039671c34649af759f86444bd029a3da4709b8a2ed38842e225cc3d2b33e156` |
| `build/libs/usless_mobs-1.0.0-alpha.3.jar` (116036607 Bytes) | `ffa5856688e3d5e2db25b92a3da4826ccc2bfddfc82a983ba26c49f31b35708b` |

Java: lokal installiertes Temurin 17.0.20. Kein Wechsel von Loader, Mappings oder Abhängigkeiten.
Gradle-Aufruf (durch explizites Java mit `-Dorg.gradle.java.home` und WrapperMain):

```text
--offline --no-daemon -I tools/visual_qa/silverfish-integration-test.gradle build runGameTestServer
--offline --no-daemon -I tools/visual_qa/silverfish-integration-test.gradle -PsilverfishClientQa=true runClient --args="--quickPlaySingleplayer silverfish-hitbox-test-v2 --width 1280 --height 720"
python -m pytest tools/tests/test_umr_project_truth.py tools/tests/test_verify_release_jar.py tools/corrupted_silverfish_v5/tests/test_multipart_hitbox.py tools/corrupted_silverfish_v5/tests/test_clearance_escape.py -q
python tools/verify_release_jar.py build/libs/usless_mobs-1.0.0-alpha.3.jar
```

QA-Aufruf nicht in einer Spielerwelt oder wiederholt über den vom Nutzer weitergespielten Teststand
laufen lassen: Er baut einmalig eine kleine Testplattform und setzt Testobjekte/Kamera.
Für normales Spielen genügt `runClient` ohne QA-Init-Skript.
