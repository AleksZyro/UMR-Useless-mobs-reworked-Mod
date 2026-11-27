# Ozelot: Maulpolster, Mittelnaht und Kieferprofil

## Stand und Grenzen

Neuer isolierter Kandidat: `Modelle/Exports/ocelot_muzzle_surface_20260905_v2/`.
**Form weiterhin needs-change; nicht 1:1, keine Nutzerfreigabe.** Keine finale
Felltextur, Animation oder Minecraft-Integration. Keine Laufzeitressource ersetzt.
Alte Varianten und Referenzen unverändert erhalten. Kein sichtbares Browserfenster
oder Minecraft gestartet.

Ausgang: `ocelot_head_shell_20260905_v3`. Die Hashes der beiden Quellgeometrien,
der Kamera und der drei unveränderten Referenzbilder stehen in `camera-fit.json`.
Hauptreferenz ist das 830 × 358 grosse Original
(`a41ca1beb0f77d705b14fc0e9336a8267e2eea13a48a7f30f653d9ca613f8712`).
Frontquelle: 182 × 174; Sechsansichtenquelle: 1536 × 1024.
Alle Vergleichskameras bleiben vorläufig, nicht als quellkalibriert bestätigt.
Ein Sechsansichten-Konzept und eine andere Displaypose sind keine widerspruchsfreien
Messzeichnungen. Restpose und Displaypose bleiben getrennt.

## Drei getrennt geprüfte Änderungen

| Bereich | Beobachtung / Evidenz | Änderung | Ergebnis / Grenze |
| --- | --- | --- | --- |
| Maulpolsterfarbe | Frontquelle: obere Bereiche bei (92,125)/(124,125) goldfarben, untere bei (92,130)/(124,130) cremefarben. Die alte Vorschau färbte fast das ganze Polster weiss. | Nur diagnostische Farbzuordnung nach Flächenteilung an Z=1.70. | Materialkontrolle `ocelot_muzzle_material_20260905_v1`: Fläche/Volumen/Bounds erhalten, binäre Render-Silhouette in Haupt-/Frontansicht unverändert. Weniger zahnartig ist ein Materialbefund, kein Formbeweis. |
| Mittelnaht unter der Nase | Dunkler Strich in Frontquelle (108,136..144), Unsicherheit ca. 2 px. Er beweist keine tiefe Öffnung. Alte reale Modelloberfläche lag mittig X=2.115 statt seitlich X=2.255. | Zusammenhängender Mittelbereich in demselben vollständigen Kopfbesitzer; schmaler dunkler Oberflächenstreifen. | Gemessene Modellvertiefung an vier Höhen 0.140 → 0.008 Einheiten. Tatsächliche Referenztiefe unbekannt. Keine getrennten schwebenden Polster. |
| Unterkiefer vorne | Vier sichtbare rechte Kieferkonturpunkte der Hauptquelle bei y=150,154,158,162. Alte echte Renderkontur deutlich rechts davon. | Die letzten beiden vollständigen Kieferquerschnitte in X um 0.065 zurückversetzt. Y/Z, Scharnier und hintere Querschnitte erhalten. | Lokale gemessene Konturabweichung geringer; kein globaler Formfit. Profil wirkt weiterhin haken-/stufenartig. |

Zwischenstand `ocelot_muzzle_surface_20260905_v1` enthält die verbundene Mitte,
aber noch nicht die Kieferverkürzung. v2 enthält alle drei Änderungen. Der alte
Kandidat wird für den geometrischen Vergleich ebenfalls materialkorrigiert;
beide Seiten bleiben echte 3D-Renderings, ohne projizierte Referenzfarben.

## Reproduzierbare Messung, nicht nur vorhergesagte Punkte

`tools/free_mesh/verify_ocelot_muzzle_review.py` prüft tatsächliche Bild- und
Meshhashes, die Vorher-/Nachher-Kamera, Ausschnitt, Sichtbarkeit und Pose. Es liest
RGBA-Renderkonturen und die lokale RGB-Vordergrundgrenze der Originalquelle.
Kein Bild wird verändert. Gleichartige Pixelzentren statt gemischter Pixelindizes;
die hochauflösende Zeile wird am Zentrum der jeweiligen Quellzeile abgelesen.

| Quellzeile | Quellen-X | Render vorher-X | Render nachher-X | Fehler vorher | Fehler nachher |
| --- | --- | --- | --- | --- | --- |
| 150 | 770.500 | 777.625 | 772.125 | +7.125 | +1.625 |
| 154 | 770.500 | 777.625 | 771.125 | +7.125 | +0.625 |
| 158 | 769.500 | 777.875 | 770.875 | +8.375 | +1.375 |
| 162 | 769.500 | 776.125 | 769.375 | +6.625 | −0.125 |

Lokaler mittlerer Absolutfehler: **7.3125 → 0.9375 Quellpixel**. Diese vier
vor der Änderung ausgewählten Entwicklungszeilen sind kein unabhängiger Holdout
und keine vollständige Silhouette. Grenzwerte für RGB-Chroma 12/20/30/40 verändern
die Quellgrenze an diesen Stellen höchstens um 1 px; angesetzte Ableseunsicherheit
1.125 px. Die neuen Unterschiede sind teilweise darunter und nicht als exakte
Übereinstimmung zu interpretieren. Rohdaten: `muzzle-evidence.json`.

Frühere schnelle Handmesswerte verwendeten Pixelindizes und den oberen statt den
mittleren Teil einer Quellzeile. Sie bleiben in `chin_profile` als dokumentierter
Entwicklungsanlass erhalten; für aktuelle Messzahlen gilt der reproduzierte
Pixelzentren-Bericht, nicht diese Näherung.

## Tatsächliche Ansichten und Restfehler

- `after-head.png`: Hauptkamera/Displaypose, Ausschnitt [620,20,190,160], Faktor 4.
- `after-rest-front.png` und `after-rest-side.png`: vollständiger Kopf in Ruhepose,
  separate Referenzregistrierungen; nicht dieselbe Pose wie die Hauptansicht.
- `after-registered-{FRONT,LEFT,RIGHT,REAR,TOP,BOTTOM}.png`: derselbe vollständige
  Ruhe-Meshstand aus sechs Registrierungen. Alle sechs Bilder tatsächlich angesehen.
- Jeweils passende Vorherbilder; 18 Bindungen geprüft. Zusätzliche sechs
  Display-Kontrollbilder unter `checks/`, keine vorlagenkalibrierten Ansichten.

Verbundene Maulmitte und kürzerer Kiefer sind sichtbar; die harte Verbindung
Stirn/Nasenrücken, grosse Wangenflächen und der seitlich hakenartig wirkende
Kinnabschluss bleiben offen. Körper, Schulter/Hüfte, Beine/Pfoten und Schwanz
wurden in diesem Durchgang nicht umgebaut und sind weiterhin nicht freigegeben.
Die ruhenden oberen Gelenke stehen in der Draufsicht deutlich hervor. Die
Beinpose stimmt nicht durchgehend mit dem generierten Sechsansichtenblatt überein.
Diese Posenabweichung nicht durch weitere Geometrieverzerrung kaschieren.

Unabhängiger Luna-Bildreview bestätigte die entfernte Mittelkerbe und nannte die
Stirn-/Kinnübergänge als Restbefunde. Sein pauschaler Befund einer falschen vorderen
Kronen-Silhouette wird nicht als nachgewiesen übernommen: zusätzliche tatsächliche
Konturablesung an x=738,742,...,770 ergibt unter 1 px Differenz zur Hauptquelle.
Diese Schräge ist also im Kandidaten vorhanden. Weiter hinten bei x=686/690/696
liegen ca. 3 px Differenz vor; Ohrverdeckung/Zuordnung sind dort noch zu prüfen.
Texturlose Schattierung, Farbgrenzen und wirkliche Aussenkontur separat beurteilen.

## Technische Prüfungen

- 100 fokussierte Unit-Tests: Modellkonstruktion, Quellschutz, starre Posen,
  Farbübergang, Maxillarverbindung, Kieferquerschnitte und Konturkoordinaten.
- Neue Tests vor Implementierung fehlgeschlagen, anschliessend bestanden.
- Neuer Kopf: 741 Vertices, 1478 Dreiecke, geschlossen und zusammenhängend.
  Kiefer: 48 Vertices, 92 Dreiecke, geschlossen und zusammenhängend.
- 14 Pivot-in-eigenem/Elternvolumen-Prüfungen in Ruhe-/Displaypose bestanden.
- 25 übrige Besitzer in beiden Posen unverändert; Eltern und Pivots erhalten.
- Tatsächlicher GLB-Wiederimport: 27 Teile / 3170 Dreiecke, gleiche Namen,
  Hierarchie und Dreieckzahlen, maximaler Weltpunktfehler ca. 4.16e−18.
- `after-parts.json`: SHA-256
  `a6bd58bc6c20553eff0e8155f5d98c7f57081e9af8a1728186d5e0ffc6abfeee`.
- Nicht geprüft: bewegtes Rig, natürliche Animation, Ziel-Exporter nach Minecraft,
  Blockbench-Editor, Ingame-Maßstab, Hitbox, Performance oder fertige Textur.

## Nächster sinnvoller Formschritt

Stirn–Nasenrücken und Wange–Kinn als zusammenhängende Flächen untersuchen. Vor
einer weiteren Änderung echte Kontur-/Flächenbruchpunkte in den jeweils passenden
Quellen ablesen; keinen dunklen Farbfleck als Auskerbung und keinen breiten
hellen Bereich als vorstehenden Zahn konstruieren. Den nun nahen vorderen
Kronenumriss erhalten, bis konkrete andere Evidenz eine Änderung verlangt.
Die ganze Kopfreparatur ist durch die lokale Kieferverbesserung nicht erledigt.
