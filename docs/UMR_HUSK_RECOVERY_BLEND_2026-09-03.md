# Husk: Angriffsabbruch ohne sprunghaften Oberarm

## Nachgewiesener Fehler

Der native Prüfcontroller wechselte mit Übergangslänge null von der Axtattacke
zum Idle-Clip. Dieser animiert Brust, Hals, Kopf und Oberarme, aber nicht die
Unterarme/Hand. Dadurch wurden die ersten Teile sofort auf Idle gesetzt,
während die übrigen Knochen über GeckoLibs Rückstellung folgten.

Im echten unsichtbaren Vorher-Lauf `rooted-husk-recovery-before-20260903`
wurde ein zweiter Angriff bei Serverfortschritt 0,5 durch tatsächlichen
Zielverlust abgebrochen. 468 protokollierte Renderposen umfassen normale
Rückkehr und Abbruch. Am Client-Zustandswechsel sprang der rechte Oberarm
zwischen benachbarten Renderframes um **79,355°**. Der abgebrochene Angriff
verursachte keinen Schaden; nur der erste vollständige Schlag traf.

## Korrektur

Nur im nativen Zustandsprüfmodus setzt der Controller die Rückblendung zu
Idle auf fünf Ticks (250 ms). Die Attacke selbst behält Übergangslänge null
und ihren synchronisierten Serverfortschritt. Kein Retiming des Treffers,
keine Vertexverformung, kein Umbau der Geometrie oder Textur.

Verwendet wird die vorhandene GeckoLib-4.8.3-Methode `transitionLength`,
nicht eine eigene Bone-Interpolation. Die eingesetzten Originalquellen
wurden lokal geprüft; Context7 konnte wegen abgelaufener Anmeldung keine
Dokumentation liefern.

## Nachher-Nachweis

`rooted-husk-recovery-smooth-20260903`: erfolgreicher unsichtbarer Client,
zwölf frisch gesicherte Screenshots plus 370 tatsächliche Renderposen in
den begrenzten Übergangsfenstern. Eingaben vorab gesichert und gegen die
gebauten Ressourcen geprüft.

- Winkeländerung am Abbruch-Zustandswechsel: **0°** statt 79,355°.
- Grösster späterer Schritt zwischen aufgezeichneten Frames: 11,117°;
  Bildrate/Abtastabstand sind nicht identisch zum Vorher-Lauf.
- Idle läuft nach 5,02 Ticks wieder vollständig.
- Unterarme und rechte Hand kehren auf ihre neutralen Winkel zurück.
- Laufende Attacke bleibt an den Entity-Fortschritt gekoppelt.
- Erster vollständiger Schlag: ein Treffer; abgebrochener zweiter Schlag:
  kein weiterer Schaden. Zielgesundheit am Ende 989,176.
- Handanker zeichnet weiterhin je Renderframe genau eine Axt.

Nachher-Bilder 168/171/175 tatsächlich angesehen: vom erhobenen Arm über
die abgesenkte Zwischenpose in die Ruhehaltung, kein abgetrenntes Teil in
diesen Bildern. Bilder 74/80 bestätigen die Rückkehr nach dem normalen
Schlag. Das Overlay bleibt in dieser Diagnose absichtlich sichtbar.

## Reproduktion

```powershell
& tools/visual_qa/run-gecko-idle-review.ps1 -ReviewName unique-husk-recovery -Mob rooted_husk -HeadStudy -BodyStudy -LimbStudy -AttackStudy axe_recovery
python -m tools.visual_qa.audit_husk_recovery Modelle/Exports/model_qa/unique-husk-recovery
```

Der Modus löst zwei normale Angriffe aus und entfernt beim zweiten lediglich
das Ziel des Husk; er schreibt keine synchronisierten Angriffsdaten.
Zusätzliche Renderprotokollierung ist auf diesen ausdrücklichen
Entwicklungsmodus und kurze Zeitfenster begrenzt, nicht im normalen Spiel.

## Grenzen

176 fokussierte Python-Tests bestehen, einschliesslich der beiden realen
Vorher-/Nachher-Aufnahmen und aller bisherigen Husk-/Ozelot-Verträge in
dieser Auswahl. Die blockierten Materialpaketierungstests sind nicht enthalten.

Dies ist eine Korrektur des Husk-Prüfmodells, keine Produktionsübernahme.
Keine komplette Freigabe aller Bewegungen: schnelle Neuangriffe während der
Rückblendung, selbständige Navigation, bewegliche Ziele, Lauf/Hurt/Death und
ästhetische Modell-/Texturqualität bleiben offen. Kein erneuter Server-
GameTestlauf nötig für diese rein clientseitige Änderung; die neun Tests
aus dem vorangegangenen Arbeitsschritt sind kein neuer Testnachweis.

Keine Blockbench-UI-Freigabe, kein Commit/Push/Release. Materialpaketierung
und schreibender Zugriff auf die separate Konten-App bleiben ohne die
ausstehende Freigabe unangetastet.
