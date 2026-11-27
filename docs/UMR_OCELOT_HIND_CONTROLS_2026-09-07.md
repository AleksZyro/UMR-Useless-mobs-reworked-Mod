# Ozelot: Hinterbein-Haltung gegen laterales Ganzteilprofil

## Stand

**Gesamtmodell needs-change, nicht 1:1, Goal aktiv.** Keine Runtime-, Material-, Animations- oder Release-Promotion. Beide Versuche gehen von `Modelle/Exports/ocelot_joint_heel_20260907_v2` aus. Weder der verworfene Brusttiefenversuch noch die neue Hüftstellung wurden stillschweigend zur Basis gemacht.

- `ocelot_hind_stance_20260907_v1`: statische Einwärtsstellung der Hüften, **verworfen**. Die Beinlücke wird enger, ohne das Gesamtmodell zu verbessern.
- `ocelot_hind_profile_20260907_v1`: vollständige hintere Ober-/Unterläufe lateral schmaler, unveränderte Haltung und Pfoten. Lokale Frontverbesserung, aber Widerspruch an Hüfte/Rumpf in der Draufsicht. **Nicht global freigegeben.**

Alle sechs Ruheansichten beider Versuche, Original-Ganzkörper und der aktuelle Kopf wurden tatsächlich angesehen. Fehlende Flecken/Textur sind nicht als Formreparatur ausgegeben. Kopf, Hals, Rumpf, alle Beine/Pfoten und Schwanz bleiben Gegenstand des Gesamtgoals.

## Warum zwei getrennte Versuche?

Die äusseren Konturen der Frontalansicht gehörten zuvor mechanisch den Hinterbeinen, nicht den Schultern. Deshalb wurde nicht erneut die Brust anhand einer falsch zugeordneten Kante verengt.

Der erste Versuch verschiebt jeden Hüftansatz um 0.07 Modelleinhheiten zur Mittellinie und löst zwei räumliche Glieder mit festen Längen. Die ganzen Ober-/Unterläufe werden starr gedreht; Knöchelziel und komplette Pfote bleiben stehen. Erreichbarkeit, Polrichtung und eigentliche Starrrotation werden geprüft. Das ist eine statische Haltungsprobe, keine Animation. Nur vier Besitzer ändern sich, 28 andere bleiben erhalten.

Der zweite Versuch hält alle Pivots, Eltern, X/Z-Querschnitte und die alten Starrtransformationen fest. Nur der Abstand der Vertices von der jeweiligen Pivot-Y-Ebene wird mit 0.75 multipliziert. Er verändert bewusst das laterale anatomische Profil der vier **vollständigen** Hinterbeinbesitzer. Es gibt keine Vertexstreckung zwischen Bones, keine Bildverformung und keine abgeschnittenen Enden. Alle vier Pfoten und 28 übrigen Besitzer bleiben exakt erhalten.

## Evidenz und Grenzen der Breitenhypothese

`ocelot_hind_stance_20260907_v1/front-envelope-width-proposal.json` beschreibt die komplette sichtbare Fronthülle bei Quellen-y=240.5, nicht eine vorgetäuschte einzelne Schulterbreite:

- Quelle: x=143.5 bis 268.5, Breite 125 Pixel.
- Tatsächlicher Baseline-Render, zurückgerechnet: x=135.25 bis 277.75, Breite 142.5 Pixel; abgetastete Quellenzeile 240.25.
- Differenz 17.5 Pixel, konservative Differenzunsicherheit 16 Pixel aus vier Endpunkten zu je 4 Pixel.
- `width_change_gate.py` meldete konsistente deklarierte Vorschlagsevidenz. Die lokal unterstützte Frontalregistrierung ist **keine** wiederhergestellte physische Quellkamera und keine Kalibrierung aller anderen Ansichten. Es sind Entwicklungsdaten, keine unabhängigen Holdouts.

Der Faktor 0.75 ist ein überprüfter Formversuch, kein eindeutig aus den Bildern rekonstruierter Tiefenwert.

## Tatsächliche Aussenkonturen und Zwischenräume

`hind-contour-review.json` liegt separat in beiden Versuchsordnern. Gemessen wurden tatsächlich gerenderte PNGs; kein vorhergesagter Witness-Punkt wird als sichtbare Kante gezählt. Referenzkontrast R−B bei 8/12/20 und Render-Alpha bei 96/128/192; alle Fälle inklusive Fehler bleiben im Bericht. Pixelzentren, Abtastzeile, Fenster, Crop, Faktor, Mesh- und Bildhash sind gebunden.

Die folgende Tabelle zeigt signierte Aussenkanten-Differenzen des Profilversuchs in **Quellpixeln**, Kandidat minus Quelle. Intervalle behalten die Threshold-Abweichungen bei.

| Frontalzeile | Baseline links / rechts | Profil links / rechts |
| --- | --- | --- |
| 200.5 | −9.25 / +9.25 | −7.75 / +7.75 |
| 240.5 | −8.25…−7.75 / +8.75…+9.25 | −4.75 / +5.75 |
| 280.5 | −9.25…−7.75 / +8.75…+9.25 | −5.25…−3.75 / +4.75…+5.25 |
| 320.5 | −5.75 / +5.75 | −0.75…−0.25 / +0.25…+0.75 |
| 350.5 | −4.25…−3.75 / +4.75…+5.25 | −0.25 / +1.25 |
| 360.5 | −4.25…−3.25 / +4.25 | −2.75…−1.75 / +2.75 |

Die zentrale Hintergrundlücke bei y=320.5 bleibt im Profilversuch bei x=192.75…220.25. Der Einwärts-Haltungsversuch verengt sie auf 200.25…212.75; deshalb ist dieser Ansatz verworfen. In der Quelle sind die Hintergrund-Pixelzentren 193.5…217.5. Diese Hintergrundzentren nicht mit dem Abstand zwischen angrenzenden Vordergrundzentren verwechseln.

Weitere Ansichten verhindern eine pauschale Erfolgsmeldung:

- Original-Schrägansicht, hinteres Beinpaar y=280.5/290.5: linke Aussenkante durch Profiländerung etwa 0.5 Pixel schlechter; bei y=300.5 unverändert. Das ist kleiner als die Quellenunsicherheit von ungefähr 1–2 Pixeln, aber kein Beleg einer Verbesserung. Die linke Baselineabweichung von ungefähr 9–10 Pixeln bleibt.
- Rückansicht an den hinteren Pfoten y=820.5/830.5/840.5: unverändert. Linke Aussenkante etwa −0.75, rechte +3.75 bis +4.75 Pixel.
- Draufsicht y=280.5: Profilversuch verschiebt die äussere Hülle auf beiden Seiten um weitere 2.5 Pixel nach innen; die Abweichung wächst dort.
- Draufsicht y=290.5: ungefähr 26 Pixel pro Seite verbleiben. **Dort schneidet die Quellenzeile noch Körper/Hüfte, der Kandidat bereits einen anderen Rumpf-/Schwanzübergang.** Das ist ein Ganzkörper-/Registrierungswiderspruch, keine gültige Messung derselben individuellen Hinterbeinbreite. Nicht durch blindes Beinverbreitern kompensieren.

Die Seitenkameras und die erzeugten Quellhaltungen sind weiterhin vorläufig. Kopf-/Hüft-/Rumpflandmarks zuerst gemeinsam klären, bevor aus einer gleichen Bildzeile ein identischer anatomischer Querschnitt angenommen wird.

## Frische Prüfungen

- 10 gezielte Tests für räumliche Haltungsprobe, Ganzteilprofil und Kontur-/Lückenmessung bestanden. Neue Implementierungen zuvor mit fehlender Funktion rot geprüft; Antiparallel-Rotationsfall zusätzlich abgedeckt.
- 29 bestehende Tests für Ferse, Unterlaufprofile, gekoppelte Vorderbeine, Swivel, Brustprofil und Kontaktkamera bestanden.
- Profil-Ruhe- und Displaygeometrie aus aktuellen Bauquellen in Memory erneut erzeugt: exakt identisch mit gespeicherten Meshes. Pivots, X/Z-Profil, vier geänderte und 28 erhaltene Besitzer geprüft; neue Ruhe→Display-Abbildung bleibt starr.
- 28 semantische Bild-/Meshbindungen beider Versuche frisch gehasht; beide Konturberichte aus den PNGs vollständig neu berechnet und identisch, je 28 gültige Zeilenfälle und acht verwendete Capturebindungen.
- Pro Versuch 64 Mesh-/62 statische Pivotprüfungen in den nativen Renderberichten. Das prüft weder sämtliche bewegten Gelenkflächen noch natürliche Animation.
- Nur für den Profilversuch separat durchgeführter tatsächlicher GLB-Wiederimport: 32 Besitzer, 2782 Dreiecke, Namen/Eltern/Topologie erhalten, Weltpunktfehler 0.0. Aktuelle BLEND-/GLB-/Meshhashes erneut gegengeprüft. Kein separater Wiederimport-Nachweis für den verworfenen Haltungsversuch.
- Projekttruth erneut PASS. Keine Minecraft-, Blockbench- oder Animationsfreigabe; kein Commit/Push und keine Runtime-Datei ersetzt.

Profil-Ruhemesh SHA-256: `1fcc0c4b690da2f35504dbe7cf2b7e7940cfe1aa4ab1e316fcd03734e9e93261`.

Profil-Displaymesh SHA-256: `57a8e3b649c3e250ca460393f53fb023e316bbbef1a4512dc5d4802e5e706f51`.

Profil-GLB SHA-256: `0e41386de2a9663464cc3d5750fc2acb7b9063a730186879c6562ac4f5774e9c`.

## Workflow-Erkenntnis und Fortsetzung

Die bereits in Referenzskill Revision 11 verlangten Negativräume und Vergleichsbesitzer haben hier einen realen Regressionsfall erkannt. Dafür wurde keine zusätzliche nahezu identische Skillregel angehängt und kein Training von Modellgewichten behauptet. Die Einwärtsstellung ist trotz technisch starrer Geometrie sichtbar schlechter. Der Profilversuch bleibt eine lokale Alternative, nicht die globale Lösung.

Weiter geht es mit den grossen Kopf-/Halsflächen und der zuverlässigen Registrierung der Hüft-/Rumpflänge. Keine weitere Subpixeloptimierung bereits unsicherer Pfotenränder. Ein Kandidatenrand ist kein neuer Zielrand; allein massgebend bleiben die genehmigten Referenzen.

## Anschliessende Kopf-/Halsdiagnose, noch keine neue Verformung

Luna fand im linken Quellpanel zwei stabile untere Objekt-/Hintergrundkanten. Main hat diese Zeilen auf den tatsächlichen PNGs nachgemessen und die Besitzer zusätzlich mit Schnitten durch sämtliche Dreiecke des vollständigen Ruhemeshes bestimmt. In der unveränderten LEFT-Kamera gilt `X=(648-u)/100`, `v=365-100*Z`; das tiefste Dreieck an dieser X-Ebene bestimmt die äussere Profilkante. Vorläufige Registrierung bleibt ausdrücklich bestehen.

| Quellen-u | Quelle unten | Tatsächliches Render unten | Exaktes geometrisches Profil / Besitzer |
| --- | --- | --- | --- |
| 480.5 | 221.5 | 205.75 | 206.0 / `head`, Weltpunkt ungefähr (1.675, 0.3915, 1.5900) |
| 490.5 | 226.5 | 211.75 | 211.98 / `neck`, Weltpunkt ungefähr (1.575, −0.03546, 1.53020) |

Damit sind die Kandidatenbesitzer an diesen **äusseren** Kanten geklärt, ohne eine vermischte ID-Farbe zu interpretieren. Die lokale Quellenunsicherheit beträgt ungefähr ±3 Pixel. Die innere Wangen-/Kieferkante der Frontvorlage ist dagegen durch Hals/Überdeckung keine sicher vermessene Hintergrundkontur.

Die obere LEFT-Hülle unterscheidet sich ebenfalls stark, z.B. bei u=430.5 (Quelle oben 141.5, Kandidat 183.75). Auf derselben Bildspalte ist das jedoch nicht automatisch derselbe anatomische Punkt. Die zusätzliche Original-Gegenprüfung liefert keine belastbare Bestätigung für eine grosse Kronenverformung; Ohr-/Kronenpunkte allein messen keine Stirnfläche. Deshalb weder Schädel pauschal verlängert noch Kiefer anhand einer Halskontur abgesenkt. Als Nächstes Kopf-/Halsprofil und Kopfpose gegenüber dem dominanten Original und beiden Seiten gemeinsam prüfen. Das ist weiterführende Diagnostik, keine behobene Kopfform und kein Beweis inkonsistenter Quellbilder.
