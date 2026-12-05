# Ozelot: tatsächlicher Gelenk- und Animationsexporttest

## Auftrag und Abgrenzung

Andrin hat ausdrücklich einen Animationstest verlangt, obwohl die Form noch
nicht freigegeben ist. Deshalb nur ein diagnostischer Bewegungstest des
gespeicherten Kandidaten `ocelot_fine_form_20260903_v5/ocelot-rest.blend`.
Kein weiterer Modellumbau, kein Fell-Finish, keine Produktionsübernahme.
Der Referenzmodell-Skill trennt Formabnahme, Gelenkprüfung und Spielnachweis.

Quelle: `Modelle/Exports/ocelot_fine_form_20260903_v5/ocelot-rest.blend`.
SHA-256: `a82e32497abcd675703420361157e947614268776bb8e69f2ab4d5c3e67c6115`.
Ausgabe: `Modelle/Exports/ocelot_rig_test_20260903_v1/`.

## Gemessene technische Ergebnisse

- 30 vollständige Meshobjekte, 720 Dreiecke, 23 direkt animierte Transformknoten.
  Hierarchische starre Objektanimation, **keine Armature/Skinning-Verformung**.
- Ein wirklicher GLB-Clip `ocelot_joint_diagnostic_not_walk`, 97 Frames bei
  24 FPS: Kopf/Hals/Kiefer/Ohren, Vorderbeine/Pfoten, Hinterbeine/Pfoten,
  danach sechs Schwanzsegmente. Kein biologisch abgestimmter Laufzyklus.
- Tatsächlicher GLB-Export und Wiederimport in Blender 4.5.9 LTS: Namen,
  Eltern, Dreieckszahlen und alle 23 Rotationstracks erhalten.
- 65 Zeitproben einschliesslich Zwischenbildern: maximale Abweichung der
  Weltkoordinaten `7.633118912497578e-07` Modelleinh., Toleranz `1e-5`.
- Grössere/Kleinere Abstände innerhalb der ganzen Teile: maximale Änderung
  `3.771607772623531e-07` Modelleinh. Keine gemessene Dehnung über der Toleranz.
- Unbewegter Rumpf und Rückkehr zur Ruhepose: jeweils Fehler `0.0`.
- Zusätzliche 46 isolierte Fälle: jeden der 23 Knoten einzeln um ±20° gedreht.
  Nur der Knoten und seine echten Nachfahren bewegen sich; lokale Meshvertices
  bleiben unverändert. Insbesondere kann der Kopf ohne Hals-/Rumpfbewegung drehen.
- Quelle per Hash unverändert. 28 bestehende enge Struktur-/Probe-Tests grün;
  alle drei neuen Test-/Verpackungsskripte mit `py_compile` geprüft.

## Sichtprüfung und Grenzen

Die Gesamtansichten zeigen tatsächliche Bewegung aus der **erneut importierten
GLB**, nicht aus einer separat nachgestellten Vorschau. Nahaufnahmen und
animiertes GIF werden aus dieser Szene erzeugt.

Der isolierte Beintest enthält bewusst keine Boden- oder Gang-Constraints.
Minimale Höhe während des Tests: `-0.08734213560819626` Modelleinh.; die Pfoten
dringen teilweise in den Boden ein. Deshalb **keine Freigabe als Laufanimation**.
Der Test zeigt die technische Animierbarkeit, nicht natürliches Tierverhalten.

Die neun Gelenk-Nahaufnahmen wurden tatsächlich angesehen:

| Bereich | Beobachtung | Bewertung |
| --- | --- | --- |
| Kopf/Hals/Ohren | Kopf dreht; Halsanschluss bleibt in den beiden geprüften Extremstellungen verbunden. Ohren bewegen sich mit eigener Rotation. | Technisch beweglich; keine endgültige Form-/Anatomiefreigabe. |
| Kiefer | Öffnet als ganzes Teil; kantiger, mechanischer Übergang, kein fertig ausgearbeiteter Mundraum. | Diagnose funktioniert, noch keine Bissanimation. |
| Vorder-/Hinterbeine | Ganze Ober-/Unterbeine und Pfoten, keine gestreckten oder zerteilten Flächen. Ausgeprägte überstehende Kanten/Kerben an den Gelenken; teilweise Bodeneindringen. | Übergänge und spätere Stütz-/Schwungphasen brauchen Arbeit. |
| Schwanz | Sechs Teile schwenken. In `tail-negative.png` öffnen sich keilförmige dunkle Spalten an Segmentübergängen, besonders nahe dem Ansatz. | **Gelenkqualität nicht bestanden**; Überlappungen/Pivots müssen vor finalen Clips überarbeitet werden. |

Der vollständige Renderlauf endete mit Exit 0. `ocelot-rig-test.gif` enthält
33 tatsächlich gerenderte/dekodierte Bilder, 640×360, 6.6 Sekunden verlangsamte
Wiedergabe. Einzelbilder/Extremstellungen geprüft; kontinuierliche Wiedergabe
nicht separat beobachtet. Die GIF-Datei ist eine Vorschau, kein Spielvideo.

Ergebnis: **technisch animierbar, aber noch kein visuell fertiges Rig**.
Form, Textur, finale Angriffe, Bodenkontakt, Minecraft-Renderer, Vorwärtsachse
im Spiel, Hitbox und Leistung sind durch diesen Test **nicht** freigegeben.

## Reproduktion ohne Fensterfokus

Aus dem kanonischen Worktree, mit einem neuen Ausgabeordner:

```powershell
& '../../../.tools/b459/blender.exe' --background --factory-startup --disable-autoexec --python-exit-code 1 --python tools/free_mesh/blender_ocelot_rig_probe.py -- Modelle/Exports/ocelot_fine_form_20260903_v5 Modelle/Exports/NEUER_TESTORDNER
& '../../../.tools/b459/blender.exe' --background --factory-startup --disable-autoexec --python-exit-code 1 --python tools/free_mesh/verify_ocelot_joint_isolation.py -- Modelle/Exports/NEUER_TESTORDNER
& 'C:/Users/Andrin/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe' tools/free_mesh/package_ocelot_rig_probe.py Modelle/Exports/NEUER_TESTORDNER
```

Blender-Datei und GLB werden vor dem Hinzufügen der Vorschau-Lichter/Bodenfläche
gespeichert. Die zusätzliche Review-Datei enthält Kamera/Boden. Der GIF-Export
wird als verlangsamte Diagnose gekennzeichnet und nach Erstellung dekodiert.
Alle Erzeuger verweigern das Überschreiben bestehender Testausgaben.
