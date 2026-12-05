# Ozelot: aufgerichtete Trefferbox und Deckenprüfung

Nachtrag: Die hier dokumentierte offene Bissbreite wurde inzwischen separat korrigiert und im Server/Client geprüft. Aktueller Stand: `UMR_OCELOT_BITE_HITBOX_2026-09-03.md`. Die folgenden Angaben beschreiben den ursprünglichen Kratz-Prüfschritt.

## Messung

`native_pose_bounds.py` berechnet die starre Hierarchie der nativen
Cuboids im Autorenraum. Keine Render-/Weltmatrizen und kein kontinuierlicher
Extremwertbeweis: jeweils 241 Zeitpunkte pro Clip.

- Kratzen ohne Schwanz: maximale Höhe 1,507054 Blöcke; erforderliche
  drehungsunabhängige quadratische Breite 1,818678 Blöcke.
- Kratzen inklusive Schwanz: Breite 3,122985 Blöcke.
- Idle inklusive Schwanz: Breite 3,068638 Blöcke.
- Biss ohne Schwanz: Höhe 1,103125, Breite 1,727993 Blöcke.

Gemessen werden komplette Cuboid-Ecken inklusive lokaler Cube-Drehung und
Bone-Hierarchie. Die Tests prüfen auch einen unabhängigen Elternrotation-/
Kindtranslation-Fall und weisen nicht unterstützte Skalierung ab.

## Änderung nur im expliziten nativen Prüfpfad

Für `entity_state`-QA erhält `LivingOcelotEntity` beim Kratzen eine
1,85 × 1,60 grosse Box (Breite × Höhe). `onSyncedDataUpdated` aktualisiert
die Abmessungen bei Statuswechseln, auch auf der Clientseite. Idle/Biss und
gewöhnliche Spielmodelle behalten 1,70 × 1,15. Sichtbarkeitsgrenzen sind
zusätzlich horizontal um 0,75 und vertikal um 0,05 erweitert, ohne die
physische Trefferbox um den Schwanz zu vergrössern.

Vor dem Aufrichten wird die vergrösserte Box gegen echte Blockkollisionen
geprüft. Bei fehlendem Raum startet der bestehende Biss statt des Kratzens.
Keine künstliche Positionierung oder ausgeschaltete Kollision beim Wachstum.
Die verwendeten APIs wurden in den lokalen Minecraft-1.20.1-/Forge-47.4.16-
Originalquellen geprüft.

## Tatsächliche Prüfungen

Neue Server-GameTests prüfen Wachstum/Rückkehr, unveränderten Bodenanker
und den Biss unter einer 1,5 Blöcke hohen Testdecke. Mit nativer Prüfoption
alle neun Tests erfolgreich (1m 5s), ohne sie ebenfalls alle neun (52s).
Die sieben vorhandenen Husk-Prüfungen bleiben damit in beiden Läufen grün.
Belege: `Modelle/Exports/model_qa/ocelot-native-dimensions-20260903/`.

Unsichtbarer Client `ocelot-gecko-dimensions-20260903` erfolgreich (1m 12s),
zwölf frische Aufnahmen und gesicherte Eingaben. Fünf Kratzframes melden
1,85 × 1,60, übrige Frames 1,70 × 1,15. Synchronisierte Angriffszeiten
bleiben korrekt; vier tatsächliche Treffer, weiterhin 15,5 Schaden.
Kratzframe 127 angesehen: die weisse Box umfasst den aufgerichteten Körper.
132 fokussierte Python-Tests bestehen. Keine Gesamtfreigabe aus Einzelbildern.

## Noch offen

Der Biss benötigt in der konservativen All-Richtungs-Messung noch etwa
0,028 Blöcke mehr Gesamtbreite als die aktuelle Box. Nicht als vollständig
behobene Hitbox melden. Schwanz-Culling ist geometrisch abgeschätzt, noch
nicht durch einen gezielten Frustum-Randtest nachgewiesen. Nur erwachsener
Pilot getestet, keine Freigabe für Babys, Reiten, Unterbrechungen, Randfälle
an der Weltgrenze oder autonome Kämpfe. Die normale Spielintegration und
Modellästhetik bleiben offen. Kein Blockbench-UI-Test, keine Promotion,
kein Commit/Push/Release und keine fremden Dateien gelöscht.
