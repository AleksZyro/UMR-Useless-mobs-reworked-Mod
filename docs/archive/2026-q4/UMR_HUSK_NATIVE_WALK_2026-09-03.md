# Husk: starrer Laufzyklus und streckengebundene Standfüsse

## Neue Autorenanimation

`Modelle/Exports/geckolib_husk_walk_candidate/rooted_husk` ergänzt den
vollständigen 126-Cuboid-/19-Bone-Kandidaten um Start, Loop und Stop.
Geometrie, Pivots, PNG sowie Idle und Axtattacke bleiben unverändert.

- Ein Sekundenzyklus mit versetzten linken/rechten Beinen und 62,5 Prozent
  Standphase. Knie beugen in menschlicher Richtung, nicht als Tier-Sprunggelenk.
- Starre Ober-/Unterschenkel aus den vorhandenen Pivotabständen; keine
  Längenänderung, Vertexverformung oder Laufzeit-IK.
- Fusswinkel kompensiert die beiden Beinwinkel, sodass die Sohle flach bleibt.
- Leichte Rumpf-/Kopfgegenbewegung, gegenläufiger Armschwung; Waffenarm weniger
  weit als die freie Seite. Handanker und Axt bleiben an der rechten Hand.
- Offline-Berechnung mit Halbtick-Keyframes, 15 bewegte Tracks. Die
  Start-/Stop-Brücken sind vorhanden, aber im Client noch nicht geschaltet.

Der ursprüngliche Prüfexporter lehnte Halbticks ab. Seine numerische
Zulässigkeitsprüfung erlaubt jetzt explizit 20 oder 40 Rasterpunkte pro
Sekunde; unpassende Zeitpunkte bleiben verboten. Originale installierte
Blockbench-/GeckoLib-Exportfunktionen erhalten die 0,025-s-Zeitpunkte.
Kein Editor-UI-Test und keine eigene Nachbildung des Exportformats.
Der erste Clientversuch brach mangels Animationsdatei vor Minecraft ab;
danach wurden Export und Eingabesicherung erfolgreich geprüft.

## Laufzeitfehler gefunden und korrigiert

Erster erfolgreicher Client `rooted-husk-gecko-walk-v2-20260903`:
zwölf Bilder, 449 ausgewertete Renderposen. Füsse flach, aber bis
0,034483 Blöcke Drift innerhalb einer Standphase. Die frei laufende
Animationsuhr und ihre Schleifenrücksetzung passten nicht exakt zur
tatsächlich dargestellten Körperstrecke.

Der Husk-Prüfcontroller berechnet die Laufphase nun aus der interpolierten
Vorwärtsbewegung im selben Bezugsrahmen wie die Darstellung. Bei einem
Teleport wird die Positionsbasis neu gesetzt statt künstliche Schritte
aufzuholen. Die registrierte Bewegungsgeschwindigkeit oder normale KI wird
nicht verändert. Der kontrollierte Prüflauf bewegt sich mit 0,03432 Blöcken
pro Tick, passend zu Fussbahn und einheitlicher Modellskalierung 1,32.

## Tatsächlicher Nachher-Lauf

`rooted-husk-gecko-walk-planted-20260903`: erfolgreicher unsichtbarer Client
(1m 13s), zwölf gesicherte aktuelle Aufnahmen, 491 protokollierte Renderposen
im begrenzten Messfenster. Eingaben vorab archiviert und gegen gebaute
Ressourcen abgeglichen.

- Drei erfasste Standphasen: maximal 0,0000703 Blöcke rekonstruierte
  horizontale Fussdrift statt zuvor 0,034483.
- Sohlenunterkante minimal 0,000283 Blöcke unter der rechnerischen Auflage:
  kleine lineare Keyframe-Approximationsabweichung, keine perfekte Null.
- Fussneigung unter 0,000007 Grad; keine Streckung der Gliedmassen.
- 180 tatsächlich ausgeführte Vorwärtsschritte, jeweils Bodenkontakt.
- Zwölf Frames mit 19 Bones/15 bewegten Tracks, jeweils eine Axt am Handanker.
- Seitenbilder 60/70 und saubere Front tatsächlich angesehen. Keine
  abgetrennten Füsse in diesen Bildern; sichtbare Modellvorderseite passt
  zur kontrollierten Bewegungsrichtung.

Die Fussmessung rekonstruiert die Knochenkette aus echten Renderwinkeln und
interpolierter Entity-Position; sie ist keine Messung einzelner GPU-Pixel.
Der anfängliche Prüferfehler bei Yaw -180 statt +180 wurde als äquivalente
Winkelrepräsentation korrigiert, nicht durch Drehen des Modells.

## Reproduktion und Grenzen

Abschluss: 194 fokussierte Tests bestanden, darunter Standfuss-Interpolation,
Halbtick-Export, die Vorher-/Nachher-Echtläufe sowie bisherige Husk-/Ozelot-
Prüfungen. Projekt-Wahrheitscheck und Diff-Whitespace-Prüfung bestehen.
Die beiden gesperrten Materialpaketierungstests sind nicht Teil der Auswahl.
PNG des Lauf- und Angriffskandidaten hashgleich:
`BBE4A7858100958DEB217EB56D56B6A7A1D24095A67920F203A279D25FF60FCA`.

```powershell
& tools/visual_qa/run-gecko-idle-review.ps1 -ReviewName unique-husk-walk -Mob rooted_husk -HeadStudy -BodyStudy -LimbStudy -Walk
python -m tools.visual_qa.audit_husk_walk Modelle/Exports/model_qa/unique-husk-walk
```

MaterialStudy und AttackStudy sind mit diesem Laufprüfmodus ausgeschlossen.
Der Loop ist noch keine autonome Navigation und keine fertige
Geschwindigkeits-/Start-/Stop-/Kampfumschaltung. Beim Stillstand bleibt
der explizite Loop-Prüfmodus in seiner aktuellen Gangphase; das ist noch
kein fertig integrierter Idle-Wechsel. Kurven, Gefälle, Hindernisse und
Rückwärtsbewegung sind nicht freigegeben.

Modell-/Texturästhetik, Hurt/Death, schnelle Wiederangriffe und
Produktionsübernahme bleiben offen. Keine FPS-Aussage, kein Commit/Push/
Release, keine Umgehung der ausstehenden Material-/Konten-App-Freigaben.
