# Husk: Anlaufen, Anhalten und erneutes Anlaufen

## Zustandsanbindung

Der bisherige ausdrückliche Husk-Laufprüfmodus spielte auch im Stillstand
eine eingefrorene Gangpose. Er wählt jetzt anhand der interpolierten
Vorwärtsbewegung zwischen Walk und Idle. 1,5 Ticks Toleranz verhindern
Wechsel wegen einzelner ausbleibender Positionsupdates. Zwei Bewegungsphasen
mit 50 und 65 kontrollierten Schritten werden getrennt getestet; keine
Tastatursteuerung, keine Änderung der normalen KI.

Die streckengebundene Gangphase bleibt erhalten. Neu: drei Ticks
Anlaufüberblendung und fünf Ticks zurück zur Ruhehaltung.

## Fehler des ersten Übergangsversuchs

Die originale feste GeckoLib-Überblendung zielte auf den ersten
Lauf-Keyframe, während die streckengebundene Laufphase fortschritt.
In `rooted-husk-locomotion-20260903` wurden 1336 Renderposen ausgewertet:
bis 25,339° Winkelschritt und 0,018830 Blöcke tiefes Einsinken einer Sohle.
Die Zustandswahl selbst funktionierte bereits zweimal in beide Richtungen.

## Korrektur

Der öffentliche Modell-Hook `setCustomAnimations` blendet die zuletzt
sichtbare gesamte Bone-Pose gegen die aktuell von GeckoLib ausgewertete
Gangpose. Gewichtung mit Smoothstep statt Wechsel auf einen veralteten
ersten Keyframe. Keine einzelnen Vertices, keine gestreckten Gliedmassen
und keine nachgebildete Animation-JSON-Auswertung.

Im Idle-Ziel werden nicht vom Idle-Clip animierte Glieder ausdrücklich
neutralisiert, damit sie nicht zusätzlich unterschiedlich lange auslaufen.
Eine vertikale Korrektur am gemeinsamen Root verhindert Bodenpenetration,
die durch Zwischenstellungen starrer Gelenke entstehen kann. Die
Auflageberechnung verwendet die bekannten Hüft-/Knie-/Knöchelpivots dieses
Kandidaten; ein eigener Vertrag prüft deren Bindekoordinaten. Das ist keine
allgemeine Lösung für beliebige Modelle oder unebenen Untergrund.

Die vorher exportierten festen Walk-Start-/Stop-Clips bleiben erhalten,
werden hier aber nicht abgespielt. Die tatsächlichen Übergänge sind
zustandsabhängige Überblendungen im Prüfrenderer.

## Tatsächlicher Nachher-Lauf

`rooted-husk-locomotion-supported-20260903`: erfolgreicher unsichtbarer
Client (1m 13s), zwölf frische Screenshots mit gespeicherten Bone-Pose-Daten,
1387 Übergangs- und 508 zusätzliche Lauf-Renderposen.

- Zwei Start- und zwei Stop-Zustandswechsel tatsächlich erfasst.
- Grösster benachbarter Winkelschritt 4,508° statt 25,339°.
  Unterschiedliche Abtastabstände erlauben daraus keinen allgemeinen
  Geschwindigkeits-/FPS-Vergleich.
- Minimale rekonstruierte Sohlenhöhe -0,000000047 Blöcke: nur noch numerische
  Restabweichung, nicht die vorherigen knapp zwei Zentimeter.
- Im gleichmässigen Lauf maximal 0,0000702 Blöcke Standfussdrift.
- Endzustand Idle/RUNNING, Bewegungsflag aus; Root und beide Beine vollständig
  in Ruheposition. Genau 115 kontrollierte Bewegungsschritte.
- Handanker zeichnet weiterhin genau eine Axt pro erfasstem Bild.

Nachher-Bilder 44, 99 und Front tatsächlich angesehen: Anlauf aus der
Ruhehaltung, abgesenkte Zwischenstellung und aufrechter ruhender Husk.
Keine abgelösten Füsse in diesen Aufnahmen.

## Wiederholen

```powershell
& tools/visual_qa/run-gecko-idle-review.ps1 -ReviewName unique-husk-locomotion -Mob rooted_husk -HeadStudy -BodyStudy -LimbStudy -Walk
python -m tools.visual_qa.audit_husk_locomotion Modelle/Exports/model_qa/unique-husk-locomotion
python -m tools.visual_qa.audit_husk_walk Modelle/Exports/model_qa/unique-husk-locomotion
```

Der Husk-Walk-Runner prüft jetzt Start/Stop statt durchgehend 180 Schritten.
Ältere Beweisserien bleiben unverändert und dokumentieren den früheren Loop.
Die Mathematik rekonstruiert Gelenk-/Sohlenpositionen aus tatsächlichen
Renderdaten, nicht aus einzelnen Bildpixeln.

## Weiter offen

199 fokussierte Tests bestanden, einschliesslich der aktuellen
Vorher-/Nachher-Beweise, Bindekoordinaten und bisherigen Husk-/Ozelot-
Prüfungen. Die blockierten Materialpaketierungstests sind nicht Teil
dieser Auswahl.

Kampf und Fortbewegung sind noch getrennte Prüfmodi. Autonome Navigation,
Kurven/Rückwärtslaufen, Gefälle/Stufen, Übergangs-Fussdrift, variable Tempi,
Hurt/Death und ästhetische Modell-/Texturfreigabe fehlen. Kein normaler
Spielrenderer ausgetauscht, keine Blockbench-UI-Freigabe, kein Push/Release.
Die ausstehenden Material-/Konten-App-Berechtigungen wurden nicht umgangen.
