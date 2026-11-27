# Ozelot: Biss-Hitbox und Platzprüfung

## Befund und Änderung

Erneute Berechnung aus dem aktuellen nativen Autorenmodell über 241 Bisszeitpunkte: notwendige drehungsunabhängige Körperbreite 1,7279924 Blöcke, maximale Höhe 1,103125. Die bisherige Box mit 1,70 Breite war zu schmal. Schwanz weiterhin bewusst aus der physischen Körperbox ausgeschlossen.

Nur im ausdrücklichen nativen `entity_state`-Prüfmodus:

| Zustand | Breite | Höhe |
| --- | ---: | ---: |
| Ruhe | 1,70 | 1,15 |
| Biss | 1,75 | 1,15 |
| Aufgerichtetes Kratzen | 1,85 | 1,60 |

Vor einem neuen Biss werden echte Blockkollisionen der vergrösserten Box geprüft. Fehlt Platz, startet der Biss nicht; das Tier wird weder versetzt noch in die Wand gedrückt. Ein laufender Angriff wird durch diese Eintrittsprüfung nicht neu gestartet. Bei niedriger Decke bleibt der bestehende Kratzen-zu-Biss-Fallback erhalten, sofern der Biss Platz hat. Synchronisierte Zustandswechsel aktualisieren und restaurieren die Box auch im Client.

## Verifikation

- Neuer Regressionstest zunächst rot: native Bissbox fehlt. Im echten Vorher-Serverlauf drei erwartete Fehler: direkte Bissbreite, Biss unter niedriger Decke, fehlende Wachstumsverweigerung an einer Seitenwand.
- Nach Korrektur alle elf Server-GameTests mit nativen Optionen bestanden; dieselben elf ohne Optionen ebenfalls bestanden. Neue Fälle prüfen unveränderte Position, Blockfreiheit, Ablehnung ohne Schaden an enger Wand, normalen 5-Punkte-Biss bei Platz sowie Rückkehr auf 1,70 Breite. Sieben bestehende Husk-Kontakttests bleiben grün.
- `ocelot-bite-dimensions-20260903`: erfolgreicher unsichtbarer Client, zwölf frische Bilder mit Same-Frame-Bone-Daten und gesicherten Eingaberessourcen. Fünf Bissframes melden 1,75 × 1,15, sechs Kratzframes 1,85 × 1,60, Ruheframe 1,70 × 1,15. Bilder 65, 127 und 145 tatsächlich angesehen.
- Für alle zwölf tatsächlichen Renderposen Cuboid-Ecken durch die starre Autorenhierarchie mit den aufgezeichneten Rotationen/Translationen transformiert: Körper passt in die jeweilige Box auch unter konservativer Drehung. Das ist keine GPU-Weltmatrix- oder kontinuierliche Extremwertprüfung.
- Weiterhin vier Treffer und 15,5 Gesamtschaden im kontrollierten Clientkampf. 219 bestehende fokussierte Tests sowie neun Bounds-/Hitbox-/Belegtests bestanden. Projekt-Wahrheitscheck und gezielter Diff-Check grün.

Serverprotokolle (Vorher, nativ, Standard) und getestete Entity-/GameTest-Quellen liegen unter `Modelle/Exports/model_qa/ocelot-bite-dimensions-20260903/server-evidence/`.

## Grenzen

Nur erwachsener nativer Prüfkandidat. Baby-Skalierung, dynamische Blockänderungen während eines Angriffs, enge Navigation und Frustum-Randfälle weiterhin offen. Geometrie/Materialien nicht verbessert oder ästhetisch freigegeben. Normale Produktionsabmessungen bleiben unverändert. Kein Release, Push, neuer Blockbench-UI-Nachweis oder allgemeine Freigabe aller Mobs.
