# Ozelot: starrer Laufzyklus im offiziellen GeckoLib-Prüfclient

## Umsetzung aus dem bestehenden Pilotplan

Die vier Beine bekommen getrennte Ober-/Unterbein- und Pfotenrotationen.
Die Winkel werden beim Erstellen aus Pfotenbahnen und den vorhandenen echten
Gelenkpivots berechnet. Eine Zwei-Segment-Lösung verändert keine Beinlängen.
Unerreichbare Ziele werden abgewiesen, nicht durch Streckung kaschiert.
Im Spiel wird kein IK-Solver und kein Vertex-Weighting für diesen Kandidaten benötigt.

Die Standphase umfasst 65 Prozent eines 24-Tick-Zyklus. Die Pfote bewegt sich
relativ zum Körper gleichmässig zurück; die kontrollierte Vorwärtsgeschwindigkeit
von 0,011217948717948718 Blöcken/Tick gleicht das aus. Die Schwingphase hebt
die Pfote um höchstens 0,9 Modellpixel an. Die Bahn hat an Abheben, Aufsetzen
und Zyklusgrenze stetige Geschwindigkeit. Alle vier Gliedmassen besitzen
versetzte Phasen. Die Pfotenrotation gleicht die Summe der beiden proximalen
Gelenke aus, sodass die Pfote flach bleibt. Eine kleine Körperabsenkung schafft
Gelenkspielraum; der Schwanz erhält fünf leicht gekrümmte, seitlich bewegte Glieder.

Neue Autorenwerkzeuge:

- `tools/visual_qa/ocelot_walk_kinematics.py`: starre Gelenklösung/Pfotenbahn.
- `tools/visual_qa/author_ocelot_walk.py`: editierbare numerische Keyframes.
- `tools/tests/test_ocelot_walk_authoring.py`: unabhängige Vorwärtskinematik,
  Export-, Runtime- und Schutzfälle.

Der separate Kandidat liegt unter `Modelle/Exports/geckolib_walk_candidate/ocelot`.
Die 113 Cuboids, 26 Bones, Pivots, UVs und Textur sind unverändert. Enthalten sind
`idle`, `walk_start`, `walk`, `walk_stop`. Der vorhandene Idle-Clip bleibt exakt
erhalten. Ein zyklischer Gang beginnt nicht in der statischen Standpose; die
expliziten Ein-/Auslaufclips verbinden Standpose und Loop-Endpunkte ohne
Wertesprung. **Ihre Pfotenstandfestigkeit ist noch nicht freigegeben.**

## Offizieller Export und echte Laufzeit

Die installierten originalen Blockbench-/GeckoLib-Exportfunktionen erzeugen
Geo- und Animationsdateien. GeckoLib 4.8.3 liest alle vier Clips; der CPU-Prüflauf
endet erfolgreich in 20 Sekunden. Schlüssel- und Halb-Tickwerte für Rotation
und Position stimmen mit der Autorenquelle überein.

Der neue `-Walk`-Schalter des bestehenden unsichtbaren Review-Runners lädt
genau diesen separaten Kandidaten und archiviert dessen Eingaben vor dem Start.
Im QA-Renderer läuft **nur der Walk-Loop**; Start-/Stop- und KI-Zustandsübergänge
sind noch nicht angeschlossen. Die Entity wird in der Probe über den vorhandenen
kollisionsgeprüften Bewegungsweg vorwärts bewegt. Keine eigenständige Jagd-KI
und keine serverseitigen Angriffe werden damit als geprüft ausgegeben.

Tatsächlicher Lauf: `Modelle/Exports/model_qa/ocelot-gecko-walk-20260903`.

- `BUILD SUCCESSFUL in 1m 18s`, zwölf aktuelle Bilder und framegebundene Snapshots.
- 26 tatsächliche GeoBones erfasst, 18 Tracks bewegen sich: zwölf Beinteile,
  fünf Schwanzglieder und Root-Position. Winkel/Positionen innerhalb der
  Autorenwerte; die übrigen Kanäle bleiben in Ruhe.
- 180 protokollierte kollisionsgeprüfte Vorwärtsschritte mit passender Distanz,
  alle `onGround=true`. Das ist Entity-Bodenkontakt, kein Pixelbeweis für jede Pfote.
- Rekonstruktion der 48 Pfotenpositionen aus diesen lokalen Snapshotwinkeln
  bleibt innerhalb der festgelegten Boden-/Hubtoleranz; Pfoten bleiben rechnerisch
  flach. Keine vollständigen Weltmatrizen oder exakte Controllerphase erfasst.
- Cleanup bestätigt, keine ERROR-/FATAL-Zeile im gespeicherten Clientlog.
- Vorab-Dateien und gebaute QA-Ressourcen hashgleich.

Visuell betrachtet: Seitenframes 60 und 70 sowie die Gegenansicht. Unterschiedliche
Beinphasen und leicht gekrümmter Schwanz sind sichtbar; in diesen Bildern keine
abgetrennten Füsse. Der Rumpf ist weiterhin zu kastenförmig, die Pose wirkt noch
stark gebeugt und Gesicht/Fell benötigen weitere Arbeit. Kein vollständiger
Bewegungsfilm, keine Blockbench-UI-Prüfung und **keine ästhetische Gesamtfreigabe**.

## Verifikation und offene Arbeit

72 fokussierte Tests bestehen. Sie enthalten unveränderte Idle-Tests sowie
negative Fälle für eingefrorene Root-Bewegung, fehlende Positionskanäle und
falsche Pfotenwinkel. Die unabhängige Keyframe-Vorwärtskinematik prüft 241
Zeitpunkte pro Bein, einschliesslich Zwischenframes; maximal erlaubte
Abweichung von der Sollbahn 0,08 Modellpixel, Bodentoleranz 0,04 Modellpixel.

Projekt-Wahrheitscheck besteht. Die bisherigen Produktionsdateien bleiben
unverändert: Ozelot-Skinmesh SHA-256 `BC946ED1F4DE541C9071D0F77E7026F8E082A1E9E79B9F85793FC25D25A270B7`,
PNG `4491EE68D09D5D9942F50699058C36F8CCD42780223AB7FFEF63AB14E27E8B69`.
Kein neuer Release, Commit oder Push.

Als Nächstes: Körper-/Beinpose visuell verfeinern, Anlaufen/Anhalten und variable
Geschwindigkeit wirklich koppeln, danach Biss/Kratzen mit synchronen Treffern.
Husk-Integration, Waffenlayer, übrige Qualitäts-Gates und Gesamtziel bleiben offen.
