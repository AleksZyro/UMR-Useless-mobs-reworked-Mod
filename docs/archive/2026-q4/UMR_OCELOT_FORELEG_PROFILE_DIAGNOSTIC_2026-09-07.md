# Ozelot: Vorderbeinprofile – lokale Verbesserung, Gegenansicht weiterhin falsch

## Entscheidung

**Keine Formfreigabe und keine Runtime-Promotion.** `ocelot_forearm_profiles_20260907_v3` ist ein diagnostischer Kandidat, kein insgesamt besserer Ersatz. Die vorherige Grundlage `ocelot_breast_profile_20260907_v1` bleibt erhalten. Das gesamte Ozelot-Ziel bleibt aktiv; Kopf, Hals/Brust, Hinterbeine, Pfoten und Schwanz sind damit nicht erledigt.

Alle Pfade unter `Modelle/Exports/` beziehen sich auf den aktiven Desktop-Worktree `slime/.worktrees/corrupted-silverfish-v3`. Keine OneDrive-Kopie bearbeiten.

## Was tatsächlich geprüft wurde

1. `ocelot_foreleg_swivel_20260907_v1`: sechs echte Haltungsproben −60/−30/0/+30/+60/+90 Grad um die feste Schulter–Pfoten-Achse. Ober-/Unterlauf jeweils vollständig starr bewegt, Pfote und Schulterpunkt erhalten. Keine dieser Haltungen übernommen: grössere Winkel schliessen teilweise den negativen Raum, verschlechtern aber Schulter und Beinverlauf. Alle zwölf Bild-/Meshbindungen erneut nachgerechnet.
2. `ocelot_forearm_profiles_20260907_v1`: vollständige geschlossene Unterläufe nach vier Querschnitten, unveränderte Kamera/Pivots/Haltung. Tatsächliche Render zeigten herausstehende Anschlüsse an Ellbogen und Pfote. Nicht freigegeben.
3. V2: ganze distale Oberlaufprofile und Pfotenfersen ergänzt. Weiterhin vorstehende Endflächen, obwohl alle statischen Pivotprüfungen bestanden.
4. V3: Fersenoberseite angehoben; interne Unterlauf-Endringe um ihre Gelenkpunkte so verkleinert, dass Vertices, Kantenmitten und Mittelpunkt in beiden Ruhe-/Displayhaltungen in den Nachbarvolumen liegen. Sichtbare mittlere Profilringe bleiben erhalten. Root-Ring-Faktor 0.64, Endring 0.8. Trotzdem bleiben äussere Übergänge zu hart. **Enthaltene Endflächen beweisen keine schöne Gelenkform.**

Die sechs Vorderbeinbesitzer wurden geändert; alle 26 übrigen Besitzer, alle Pivots, Eltern und ursprünglichen Starrtransformationen erhalten. Keine der Swivel-Haltungen steckt in V1–V3. Near/Far sind im Ruhezustand gespiegelt. Die sichtbaren Querschnitte sind eine Hypothese bei festgehaltener Vergleichskamera; keine physisch kalibrierte Tiefenrekonstruktion.

## Tatsächliche Konturen statt nur Konstruktionspunkte

Quelle unverändert: `reference-original.png`, 830×358, SHA-256 `a41ca1beb0f77d705b14fc0e9336a8267e2eea13a48a7f30f653d9ca613f8712`.

Die Quellenkonturen wurden separat annotiert, konservativ etwa ±2 Quellpixel pro Endpunkt. Unterläufe bei y230–280 sichtbar; verdeckter Ellbogen/Root ist **kein** aus Fellflecken abgeleiteter Knochenpunkt. Die Quelle zeigt für die nahe Pfotenferse x511.5, durchgehend bis mindestens y312, nicht x521. Die Sohlenunterkante unterhalb ungefähr y313 bleibt unsicher.

Tatsächliche 4×-Owner-Render mit allen Tiefenverdeckern, Alphathreshold 128; Werte in Quellpixeln. Die gerenderte Abtastzeile liegt jeweils 0.125 Pixel unter der annotierten Quellzeile:

| Bereich / Quellzeile | Quelle links–rechts | Vorher | V3 |
| --- | --- | --- | --- |
| Naher Vorderlauf y240.5 | 511.5–569.5 | 519.625–562.375 | 511.625–569.625 |
| Naher Vorderlauf y260.5 | 511.5–564.5 | 520.375–561.375 | 511.625–564.625 |
| Ferner Vorderlauf y250.5 | 589.5–650.5 | 587.125–638.125 | 574.375–648.125 |
| Ferner Vorderlauf y260.5 | 594.5–653.5 | 594.375–643.625 | 574.375–651.375 |
| Nahe Pfote y298.5 | 511.5–579.5 | 521.375–580.625 | 511.625–580.625 |

Die nahe Kontur wurde lokal besser, die ferne insbesondere links deutlich schlechter. Bei y230 berühren sich die gerenderten Vorderbeine inzwischen teilweise, während die Quelle dort einen Zwischenraum zeigt. Solche an andere opaque Besitzer stossenden Endpunkte sind als äussere Konturpaare ungültig, nicht als perfekte Messungen ausgewählt.

`foreleg-contour-review.json`: 72 Zeilen bei drei Alphathresholds erhalten, davon 57 gültige äussere Paare und 15 verdeckte/berührende Paare. Keine Gesamtähnlichkeitszahl. PNG-/Meshbindung in `foreleg-captures.json`; alle Quellen-/Capture-Hashes bei der Messung geprüft.

Zusätzliche reine Meshprojektion trennt die Ursache: Der ferne Oberlauf endet vor y234. Die Verschlechterung bei y250–270 stammt vom **fernen Unterlauf**, nicht von der vergrösserten Schulter. Bei y260.5 projiziert dessen linkes Extrem geometrisch auf x574.143; der echte sichtbare Owner-Render liegt bei x574.375. Ein Projektionsplanen-Profil aus nur der nahen Ansicht lässt sich also nicht ungeprüft als anatomisch passende gespiegelte Form übernehmen.

## Nächster Formschritt

Dieses Rezept nicht mit weiteren einseitigen Pixelkorrekturen wiederholen. Stattdessen kohärente Querschnitte im anatomischen Beinraum verwenden und ihre vollständigen Nah-/Fernprojektionen **gemeinsam** unter den erhaltenen Starrtransformationen prüfen. Path-normal-Querschnitte und wenige Radius-/Mittellinienparameter sind ein möglicher nächster Kontrollversuch; nicht nochmals viele Bildzeilen mit erfundener Tiefe erzeugen. Die negative Raumform zwischen den Vorderbeinen und die äusseren Gelenkflächen bleiben eigene Akzeptanzkriterien.

Der bestehende Referenzskill fordert bereits Gegenansichten und unterscheidet Pivot-/Rigiditätstests von Formqualität. Die neue Endflächenprüfung wurde als mechanische Projektregression implementiert. Keine globale Skillrevision oder trainierte 1:1-Fähigkeit behaupten, solange daraus kein weiter geprüfter übertragbarer Workflow geworden ist.

## Prüfung und Artefakte

- Frische fokussierte Suite: **11 Tests bestanden** (7 Vorderbeinprofile, 4 starre Haltungssteuerung). Neue Tests wurden zunächst mit fehlender Umsetzung beziehungsweise sichtbarer Cap-Verletzung rot ausgeführt.
- Abschliessend alle 58 Capture-/Meshbindungen der Haltungsstudie und V1–V3 erneut nachgerechnet; gespeicherte 72 Konturmesszeilen aus den gebundenen PNGs vollständig identisch neu berechnet. Projekt-Wahrheitsprüfer erneut bestanden.
- Unabhängige Luna-Code-/Datenprüfung bestätigt geänderte Besitzer, Starrabbildungen und reproduzierbare Geometrie. Zu starke Metadatenaussage korrigiert: erhalten bleiben das maximale Zehen-X, laterales Y und Boden-Z, nicht sämtliche Zehenvertices. Historischer `construction-source.py`-Snapshot bleibt unverändert; aktueller Konstruktor und V3-Berichte benennen die engere Eigenschaft korrekt. Der Querschnitt-Projektionstest allein prüft den Grundkonstruktor, die Anschlussvariante hat eigene statische Endflächen-/Owner-/Reproduktionstests und echte Render, keine Formfreigabe.
- Native Blender-Prüfung: 14 Vergleichs-/Ruheaufnahmen, 64 ganze Meshprüfungen, 62 statische Gelenkprüfungen. Alle sechs Ruheansichten persönlich angesehen; Unterseite in der Referenzbeleuchtung dunkel, keine Unterseitentexturfreigabe.
- Statischer GLB-Wiederimport: 32 Besitzer, 2750 Dreiecke, gleiche Eltern-/Dreieckszahlen, Weltpunktfehler 0.0. Sechs zusätzliche frei gerahmte Kontrollbilder sind keine Referenzkamera-Abgleiche.
- V3 `after-parts.json`: `f4ca6105c92ea1b823068bda7f640c540a196c9da6b69e18e61b56ab9f723c7a`.
- V3 GLB: `2675203cab505dafb752df715d93dbf8d916b438775c4634d8fde7ca895d48e8`.
- Tatsächliches Gesamtbild: `ocelot_forearm_profiles_20260907_v3/after-whole.png`; Quelle daneben: `reference-original.png`; verdeckte Besitzer: `after-forelegs.png`.

Keine neue Textur, Animation, Blockbench- oder Minecraft-Prüfung behaupten. Keine Fenster fokussiert, keine Zwischenablage benutzt, keine Originale oder Runtime-Dateien ersetzt, nichts veröffentlicht.
