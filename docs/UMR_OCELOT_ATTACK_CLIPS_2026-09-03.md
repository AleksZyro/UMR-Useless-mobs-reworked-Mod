# Ozelot: eigenständige Biss- und Kratzclips

## Tatsächlich erstellt

Separater Kandidat `Modelle/Exports/geckolib_attack_candidate/ocelot`, erzeugt
durch `tools/visual_qa/author_ocelot_attacks.py`. Geometrie, 26 Bones, Pivots,
PNG und vier bisherige Clips byteinhaltlich erhalten; zwei zusätzliche
einmalige Clips im editierbaren Blockbench-Projekt:

- `animation.ocelot.pounce_bite`: 10 Ticks, Kieferöffnung, Vorverlagerung,
  Kieferschluss bei Tick 5, Rückkehr zur Ruhepose. Kein tatsächlicher Sprung.
- `animation.ocelot.rear_scratch`: 24 Ticks, Aufrichten um das Becken,
  getrennte Vorderbeinbewegungen mit Schlagposen bei Tick 7 und 17.
  Hinterpfoten werden durch offline berechnete starre Gelenkwinkel gehalten.

Kein Mesh-Stretching, keine Laufzeit-IK und keine Skalierung von Gliedmassen.
Alle animierten Kanäle beginnen/enden bei null; vorhandener Idle-Blend ist
damit noch nicht getestet. Schadenszeitpunkte stammen aus der bestehenden
`LivingOcelotEntity`-Logik. Ein passender Zeitpunkt im Autorenclip allein
beweist keine tatsächliche Server-/Render-Synchronisation.

## Export und realer Client

Installierte originale Blockbench-/GeckoLib-Exportfunktionen: 138 Cuboids,
26 Bones und sechs Clips. Echter GeckoLib-4.8.3-Parser samt Halb-Tick-Easing
erfolgreich in 21s. Tests vergleichen alle Attack-Werte mit der Autorenquelle.

Unsichtbare Clientläufe mit neuen Weltkopien:

- `ocelot-gecko-scratch-20260903`: erfolgreich in 1m 19s.
- `ocelot-gecko-bite-20260903`: erfolgreich in 1m 9s.

Je zwölf frische Bilder, gesicherte Vorab-Eingaben und nachträglicher
Buildvergleich; 24 bewegte Tracks auf 26 Bones. Rekonstruktion der 48
Hinterpfotenpositionen aus tatsächlichen lokalen Bone-Werten bleibt innerhalb
von 0,045 Modellpixeln zur Ruheposition. Kein Nachweis vollständiger
Weltmatrizen, Pixelkontakt oder autonomer KI.

Die Vorschau wiederholt die einmaligen Clips ausdrücklich nur im versteckten
QA-Renderer (`attack_preview_loop_not_gameplay`). Sie verursacht keine neuen
Gameplay-Treffer. Aufnahmeabstand sieben statt zehn Ticks verhindert beim
zehntickigen Biss, dass nur dieselbe Phase aufgenommen wird. Der Auditor
verlangt Vorschaukennzeichnung und vollständige Positionskanäle; manipulierte
Belege werden abgewiesen. Normale Renderer bleiben unangetastet.

## Sichtbefund und offene Arbeit

Betrachtet: Kratzen Tick 74 und Frontansicht; Biss Tick 74. Das Aufrichten
und Vorstrecken der Pfoten sind sichtbar, der Biss öffnet den Kiefer.
Keine getrennten Gliedmassen in diesen Bildern. Beim Aufrichten überschreitet
der Kopf die bisherige statische Hitbox; Kampfreichweite, Treffbarkeit und
Culling benötigen eine gemeinsame Prüfung vor Integration. Einzelbilder sind
keine Freigabe der gesamten Bewegung. Kopf, Fell und Körperkonturen bleiben
zu schematisch für die gewünschte Qualität.

116 fokussierte Tests bestanden. Keine Gesamtfreigabe, kein Blockbench-UI-Test,
kein Produktionsmodell ersetzt, kein Commit/Push/Release. Als Nächstes:
zustandsabhängige Wiedergabe mit tatsächlichem Ziel und Trefferprotokoll,
Unterbrechungen/Übergänge, dann Hitbox- und sichtbare Kontaktprüfung. Ein
Loop-Prüfmodus darf nicht als fertige Kampfintegration übernommen werden.
