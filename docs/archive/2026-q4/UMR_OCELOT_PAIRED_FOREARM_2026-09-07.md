# Ozelot: gekoppelte anatomische Vorderbeinprofile

Status: **needs-change; kein 1:1, keine Form-, Animations- oder Runtime-Freigabe.**
Arbeitsort ist der aktive Desktop-Worktree. Minecraft wurde nicht fokussiert und
keine Spielressource ersetzt. Das Gesamtziel für alle Körperregionen bleibt aktiv.

## Ausgangspunkt und Methodenwechsel

Die vorherigen `ocelot_forearm_profiles_20260907_v3` passten vor allem das nahe
Bein an Bildzeilen an. Dessen gespiegelte Geometrie war in der gegenüberliegenden
Starrhaltung deutlich falsch. Deshalb nicht weiter dieses Profil verfeinert,
sondern vom erhaltenen `ocelot_breast_profile_20260907_v1` neu ausgegangen.

`ocelot_paired_forearm.py` erhält die vier originalen anatomischen Ringebenen,
Stationen, Starrhaltungen, Spiegelung, Eltern und Pivots. Dreizehn begrenzte
Parameter steuern Querschnittsradien und Mittellinien. Die Optimierung betrachtet
beide sichtbaren Vorderbeine der Originalansicht und die Breiten der FRONT-Vorlage
gemeinsam. Alle verwendeten Punkte sind Entwicklungsdaten, keine Holdouts.
Regularisierung und Parametergrenzen sind Konstruktionsannahmen, keine gemessene
Anatomie. Vergleichskameras sind unverändert und nicht physisch kalibriert.

## Varianten und tatsächlicher Befund

Alle Ordner liegen unter `Modelle/Exports/` und bleiben erhalten:

- `ocelot_paired_forearm_20260907_v1`: gemeinsamer Fit nur der beiden vollständigen
  Unterläufe. Die gegenüberliegende Form ist weniger verzogen als beim vorherigen
  Bildzeilenverfahren. Abschlussflächen stehen hinter den unveränderten Pfoten
  heraus. Nicht als saubere Gesamtverbesserung freigegeben.
- `ocelot_paired_forearm_20260907_v2`: terminalen Ring um sein vorhandenes Zentrum
  in seiner ursprünglichen Ebene verkleinert, bis 120 Kappenproben pro Seite/Pose
  innerhalb der tatsächlichen Pfoten liegen. Gemeinsamer Faktor 0.43046721.
  Der tatsächliche Render zeigt eine zu lange, trichterartige Verjüngung.
- `ocelot_paired_forearm_20260907_v3`: eine zusätzliche kohärente Station bei 0.75
  zwischen den letzten ursprünglichen Stationen erhält mehr vom ursprünglichen
  Schaftprofil; die kleine innere Kappe bleibt erhalten. Keine neuen externen
  Gelenkabdeckungen, keine Pfotenänderung. Der Trichter ist kürzer, der Übergang
  zur Ferse bleibt in den Seitenansichten jedoch hart/sleeve-artig. **Offen.**

V2/V3-`before-*` zeigen V1, nicht die Brust-Baseline. V1-`before-*` zeigen die
Brust-Baseline. `fit-report-before-terminal.json` beschreibt ausdrücklich den Fit
vor dem Kappeneingriff, nicht die abschliessend gerenderte Geometrie.

## Reale Konturen statt Optimiererwert als Qualitätsnachweis

Die Optimierung V1 meldete acht Funktionsauswertungen und Konvergenz. Ihre
projizierten, unverdeckten Endpunkt-RMS-Werte sanken in den Display-Entwicklungsdaten
von 7.85 auf 4.62 px, in FRONT von 3.87 auf 1.36 px. Das sind **keine gemessenen
sichtbaren Konturen** und kein Gesamtähnlichkeitswert.

Die folgenden Werte stammen dagegen aus nativen Blender-Besitzerrendern bei
Faktor 4, mit allen anderen Besitzern als undurchsichtigen Verdeckern. Angegeben
ist Render minus Referenz in Quellpixeln, linke/rechte Kante, Alpha-Schwelle 128:

| Profilzeile | Brust-Baseline | V3 tatsächlich |
| --- | --- | --- |
| Near y240.5 | +8.125 / −7.125 | +5.375 / +1.875 |
| Near y260.5 | +8.875 / −3.125 | +2.375 / +4.375 |
| Near y280.5 | +10.375 / +0.375 | +0.125 / +6.125 |
| Far y240.5 | −4.625 / −16.375 | −1.375 / −8.625 |
| Far y250.5 | −2.375 / −12.375 | −5.125 / −5.625 |
| Far y260.5 | −0.125 / −9.875 | −5.625 / −4.125 |
| Far y270.5 | +3.375 / −7.625 | −4.875 / −2.875 |

Verbesserte und verschlechterte Kanten sind beide enthalten. Quellmarkierung ca.
±2 px; gemeinsame Registrierung bleibt eine Vergleichshypothese. Je Variante
bleiben 72 Zeilen/Schwellenmessungen erhalten. V1: 63 gültige Kandidaten-Aussenpaare;
V3: 66. Far y280.5 ist weiterhin durch den Pfotennachbarn kein gültiges Aussenpaar.
Ein sichtbarer Kandidatenrand allein bestätigt keine korrespondierende Quellkante.
Es wurde keine neue numerische FRONT-Rastermessung durchgeführt.

## Technische Prüfungen

- 17 fokussierte Tests bestanden; neue Kappen-/Zwischenstationstests zuerst rot,
  danach grün. Ringebenen, erste drei Ringe, Pivots, Eltern, Spiegelung und alle
  nicht betroffenen Besitzer erhalten. Unzulässige Zwischenstationen abgelehnt.
- Je Kandidat 64 geschlossene/verbundene Meshprüfungen und 62 statische
  Pivotprüfungen bestanden. Ganze innere Abschlussfläche dichter abgetastet;
  das ist kein Beweis für eine ganze Animationshülle oder unsichtbare Seitenflächen.
- Alle sechs Ruheansichten von V1 und V3 persönlich angesehen; zusätzliche
  Nah-/Gesamtbilder von V2 zeigen den verworfenen langen Trichter.
- 46 Bild-/Mesh-Hashbindungen über V1/V2/V3 erneut geprüft. Beide gespeicherten
  Konturberichte aus tatsächlichen PNGs erneut identisch berechnet.
- V3-GLB wieder importiert: 32 Besitzer, gleiche Eltern, 2782 Dreiecke,
  Weltpunkt-Hausdorfffehler 0.0. Sechs zusätzliche Display-Diagnoseansichten
  erzeugt; deren Kameras sind nicht die Referenzkameras.
- Keine Animation, Blockbench-Integration, Minecraft-, Textur- oder
  Leistungsfreigabe daraus ableiten.

V3-Hashes:

```text
rest-parts.json 1420649d3d7519d6af5d091263f703782ea3cfaf96c507008690d6f546b5f494
after-parts.json 64d9b4c9577f4468598d2ea69d6d2dd951dea2e448363a303b3c86ad57863c1d
reference-display-pose.blend 5620945266ab49f04820d6d9ae30b5ffe0c2fd19d067deba05e56b472a48bcd2
reference-display-pose.glb 6c1895056d525d1b8cdcfa36b8d075cd3d7830a8863ea7eb3bf9025a824178f8
```

## Offene Formfehler und nächste Entscheidung

1. Ganze Vorderbein-/Pfoten-Verbindung als zusammengehörige anatomische Masse
   prüfen. Nicht weiter nur Endkappen verkleinern: der Rest-Schaft und die bisherige
   Pfotenferse sind nicht gut aufeinander abgestimmt. Vor einer quellbegründeten
   Pfotenverbreiterung Kamera-/Posevergleich und vollständige Fersen-/Zehen-Endpunkte
   klären; keine unbestätigte Kalibrierung nur für einen grünen Breitentest deklarieren.
2. Schulter und Hals/Brust erscheinen weiterhin plattenartig. Deren grosse Volumen
   und Verbindungen bleiben nach dem lokalen Beinversuch priorisiert.
3. Gesamter Kopf, Ohren, Schnauze, Pfoten/Zehen und Schwanz sind weiterhin nicht
   vorlagengetreu freigegeben; Textur fehlt in dieser Formstudie absichtlich.

Skill 10 bleibt unverändert. Die neue Mechanik ist im Projekt getestet, aber noch
keine bewiesene allgemeine Rekonstruktionsmethode. Gelernte Unterscheidung:
Pivot-in-Volumen, Kappen-in-Volumen und ein sauberer sichtbarer Gelenkübergang sind
drei verschiedene Prüfungen. Die letzten beiden Varianten zeigen den Unterschied
am tatsächlichen Modell, nicht nur als zusätzliche Regel im Skill.
