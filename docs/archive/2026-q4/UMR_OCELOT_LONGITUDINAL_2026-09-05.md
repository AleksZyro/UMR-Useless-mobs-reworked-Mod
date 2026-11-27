# Ozelot v17 – Konstruktionswechsel, weiterhin keine Formfreigabe

## Quelle und Begrenzung

Referenzbilder unverändert: `ocelot_integrated_head_20260905_v15/reference-original.png`
(830×358, SHA-256 `a41ca1beb0f77d705b14fc0e9336a8267e2eea13a48a7f30f653d9ca613f8712`),
frontaler Crop `reference-face.png` und Sechsansichten `reference-sixview.png`.
Letzter abgelehnter Kandidat v15. Runtime unverändert, keine Veröffentlichung.

`minecraft-reference-modeling` führte zum Wechsel von seitlicher Profilextrusion
auf geordnete Längsquerschnitte. Dies ist eine lokale Konstruktion, kein trainierter
Rekonstruktionsgenerator und keine garantierte 1:1-Methode.

- Quelle: `tools/free_mesh/ocelot_longitudinal_limbs.py`.
- Neue Geometrie: `Modelle/Exports/ocelot_longitudinal_limbs_20260905_v3/after-parts.json`.
- SHA-256: `ea5c5e711d1c65df408364eb77b17866678ac0e6ac24bf920ece7ba88576878f`.
- Aktueller Render: `Modelle/Exports/ocelot_integrated_head_20260905_v17/`.
- Kontrolle: `Modelle/Exports/ocelot_v15_plain_control_20260905_v1/`.
- HTML-Vergleich: im v17-Ordner `formvergleich.html`.

## Durchgänge und tatsächliche Beobachtungen

1. Tests forderten erstmals Querschnitte entlang der Anatomie und scheiterten vor
   Implementierung. Horizontal gestufte Pfoten zeigten danach einen Intervallfehler:
   der zweite Schnittpunkt war nicht immer der rechte Aussenrand. Regressionstest
   fand den Fehler; korrigiert auf den letzten Schnittpunkt eines zusammenhängenden
   Intervalls. Der ungerenderte Snapshot `ocelot_longitudinal_limbs_20260905_v1`
   ist deshalb verworfen und bleibt nur erhalten.
2. Snapshot v2 / Render v16: alle zwölf Gliedmassenteile als vertikale
   Querschnitte. Konturen ungefähr erhalten, aber zu viele kleine Übergänge und
   helle Dreiecksstreifen an den Pfoten. Letztere stammen von der bisherigen
   Materialzuweisung nach Polygonmittelpunkt, nicht von Fell oder Schlitzen.
3. Snapshot v3 / Render v17: Ober-/Unterbeine aus wenigen anatomischen Abschnitten;
   Pfoten separat längs von Ferse zu Zehe aufgebaut. Renderer erhält optional
   `--plain-paws`. Sowohl v17 als auch die v15-Kontrolle damit neu gerendert.
   Kein Überschreiben der bisherigen Bilder.

Die Gelenkverjüngung ist deutlicher, obere Beinmassen und Zehen bleiben grob.
Seitliche Schlüsselpunkte sind an die Quelle gebunden, Zwischenkonturen und
Querschnittstiefen teilweise konstruiert. Nicht als exakt erhaltene Silhouette
ausgeben. Kopf, Hals, Rumpf und Schwanz gegenüber v15 geometrisch unverändert.

## Gemischte Konturergebnisse

| Ansicht | v15 | v17 |
| --- | ---: | ---: |
| Vorne | 0.06673 | 0.05697 |
| Links | 0.09605 | 0.10150 |
| Oben | 0.18277 | 0.19022 |
| Hinten | 0.12250 | 0.11473 |
| Rechts | 0.09372 | 0.10040 |
| Unten | 0.21832 | 0.22677 |
| Mittel | 0.13002 | 0.13177 |

IoU-Verlust mit vorläufigen Kameras/Segmentierung. Keine Ähnlichkeitsquote.
Front/Hinten besser, andere Ansichten etwas schlechter. Keine globale
Verbesserung daraus behaupten. Die Form bleibt `needs-change`.

## Kopf und ungeklärte Priorität der Referenzen

Eine rein lesende Kamera-Hypothese nutzt unveränderte v17-Geometrie mit fünf
manuellen Originalbild-Korrespondenzen: vordere Kronenecken (713.4,75.8) und
(771.4,73.8), obere Ohrrandmitten (673,42)/(725,40), unterer naher Wangenrand
(711,154). Passende Geometrie: Kopfvertices 0/6/49, vordere obere Ohrränder.
Diese Zuordnungen bleiben unsicher (etwa 2–3 px).

Ausführung mit bestehendem `orthographic_landmark_fit`: Rotation (Bild-rechts,
Bild-oben, zum Betrachter) und uniforme Skalierung:

```
R = [[ 0.8265151003,  0.5536302414, 0.1018152482],
     [-0.1406108738,  0.0279128039, 0.9896713887],
     [ 0.5450700608, -0.8322946781, 0.1009167859]]
scale = 117.1374610269
translation = [514.3647210341, -300.7672557403]
```

Fünf Fitpunktfehler: 6.15, 7.37, 7.02, 3.81, 6.69 px. Nicht mitgefittete
Iriszentren am Original (724,104)/(756.6,101.4): 15.68/13.90 px; Kinnpunkt
(756,163): 11.63 px. Das ist **keine Kamerakalibrierung oder ein Beweis**, dass
alle Fehler durch widersprüchliche Vorlagen entstehen; falsche Zuordnung,
Geometrie oder Projektion können beitragen. Keine Kopfgeometrie anhand dieser
Residualwerte verschoben. Nutzer nach verbindlicher Hauptvorlage gefragt:
ursprüngliches Schrägbild oder spätere Sechsansichten. Antwort ausstehend.

Luna-Bildreview meldete seitliche helle Wangenflächen. Da deren Grenzen primär
Fellfarben sind, wurden daraus ausdrücklich keine zusätzlichen Platten erzeugt.

## Technische Prüfung

- 14 fokussierte Python-Tests bestanden: geschlossene gerichtete Kanten, nicht
  degenerierte Dreiecke, positives Volumen, geordnete Querschnitte, Bodenlage,
  identische Eltern/Pivots und geschützte Nicht-Bein-Geometrie sowie Konturmetrik.
- Statischer v17-GLB-Wiederimport: 41 Teile, Weltpunktfehler 0.0, gleiche
  Hierarchie/Dreiecke, keine Prüf-Bodenfläche.
- `ocelot_integrated_rig_probe_20260905_v5`: 23 bewegte Nodes, starrer Transport
  mit maximal 9.70e-7 Wiederimportfehler und 4.61e-7 interner Distanzänderung.
- Kein natürlicher Clip-/Gelenkkontakt-/Hitbox-/Minecraft-/FPS-Test. Kein
  Runtime-Wechsel, Commit, Push, Release oder weitere Toolinstallation.

Nächste Kopfänderung muss die Referenzpriorität und tatsächliche Korrespondenzen
klären. Den gemischten v17-Versuch nicht stillschweigend als besseren Endstand
oder als fertig texturiert übernehmen.
