# Ozelot: Kopfquerschnitte und Skill-Revision 7

Status: **needs-change, nicht 1:1, keine Formfreigabe**.

## Quelle und tatsächlich geänderte Form

Unveränderter Ausgangspunkt: `Modelle/Exports/ocelot_lower_face_fit_20260905_v4/`.
Der neue Builder prüft dessen genaue Eingabe-Hashes. Hauptvorlage ist weiterhin
die originale Schrägansicht (830 × 358); Face-Crop und generierte Sechsansichten
sind ergänzende Quellen, keine automatisch konsistenten Messkameras.

Neuer isolierter Kandidat: `Modelle/Exports/ocelot_head_shell_20260905_v3/`.

- Schädelquerschnitte, untere Gesichtsfläche und Nasenrücken tatsächlich neu
  konstruiert. Nicht nur die alte Lippe verschoben.
- Vollständiger Unterkiefer mit rückwärtigem Anschluss, eigener geschlossener
  Besitzer `jaw` unter `head`. 25 andere Besitzer, deren Posen sowie die
  Vergleichskamera exakt erhalten; Augen/Ohren nicht nochmals verschoben.
- v1: vollständige konvexe Kieferhülle, jedoch sichtbare untere Ablage.
- v2: zusammenpassende seitliche Schädel-/Kieferquerschnitte; die konvexe Hülle
  füllte den eingezogenen Oberrand unter der Wange weiterhin als Leiste auf.
- v3: geschlossener nicht-konvexer Querschnitts-Loft erhält diesen Einzug. Die
  breite Leiste ist reduziert, der Kinnabschluss wirkt weiterhin aufgesetzt.
  Schädel-/Wangenform, Nasenübergang, Hals und das übrige Modell bleiben offen.

## Tatsächliche Bildprüfung

18 Aufnahmen im Hauptbericht: Schrägansicht gesamt/Kopf/isolierter Kopf jeweils
vor/nach in Displaypose; sechs Richtungen jeweils vor/nach in Ruhepose. Jeder
Aufruf zeichnet Eingabedatei/Hash, Pose, Kamera, Ausschnitt, sichtbare Besitzer
und Ausgabehash auf. Alle 18 Bindungen frisch mechanisch geprüft, keine Fehler.
Die Ruhepose wird nicht als dieselbe Pose wie die Hauptreferenz ausgegeben.

Schräg-Kopf, Front, links, oben, hinten, rechts und unten vom Hauptagenten
tatsächlich gesehen. Zusätzliche sechs Display-Kontrollbilder unter `checks/`.
Die Unterseite ist in der Hauptbeleuchtung dunkel; die zusätzlichen Kontrollbilder
besitzen eine separat dokumentierte Unterseiten-Aufhellung. Kein Beleg für gleiche
Beleuchtung wie die Originalvorlage. Keine Referenzfarben projiziert, nur
diagnostische Flächenfarben. Keine finale Felltextur.

Ein enger numerischer Befund betrifft die **tatsächliche Alpha-Aussenkante des
isoliert gerenderten Kopfes**, nicht die gesamte Szenenverdeckung. Manuell
markierte untere Referenzkontur, Unsicherheit je etwa 4 Quellpixel:

| Quellpunkt | Abstand zur vorherigen Renderkante | Abstand zu v3 |
| --- | ---: | ---: |
| 652, 143 | 4,531 px | 2,404 px |
| 683, 151 | 2,878 px | 3,127 px |
| 716, 154 | 7,126 px | 4,127 px |
| 738, 160 | 0,177 px | 1,075 px |
| 754, 164 | 0,395 px | 0,395 px |
| 770, 161 | 2,129 px | 2,129 px |

Nächste Alpha-Randpixel nach festem Ausschnitt [620,20,190,160], Faktor 4,
Schwelle 127. Keine neue Kamerafit-Optimierung, kein Bild-Warp, keine globale
Ähnlichkeit. Fast alle Differenzen liegen innerhalb der Markierungsunsicherheit.
Eine reine vertikale Messung bei x=652 traf zuerst die falsche Kante und ergab
scheinbar -34,625 px: verworfen. Bei Kontur-Endpunkten ist dieselbe Bildspalte
nicht zwingend dieselbe Anatomie. Auch der nächste Randpunkt bleibt nur ein
lokaler Distanztest, keine vollständige anatomische Zuordnung.

Luna-Audit bestätigt die verbleibende plattenartige Maul-/Kinnwirkung und den
harten Nasenknick. Aussagen zu einer angeblich zu breiten/tiefen Schädelform
wurden dort nicht mit passenden Endpunkten belegt: nicht als Masse übernehmen.

## Technische Prüfung und Grenzen

- 88 fokussierte Modelltests bestanden; neue Konstruktionstests zuerst rot.
- Beide neuen Besitzer geschlossen, zusammenhängend, positive Volumina;
  14 Pivotprüfungen in Ruhe-/Displaypose bestanden.
- Statischer GLB-Wiederimport: 27 Teile, 2304 Dreiecke, gleiche Namen, Eltern und
  Dreieckzahlen; maximaler Weltpunktfehler `4.1633365077804595e-18`.
- Keine Animation, kein Minecraft, keine Hitbox-/Performanceprüfung daraus
  ableiten. Keine Runtime-Ressource verändert, kein Fensterfokus übernommen.
- `after-parts.json`: `f27692d31e07f3498e29f9a2389c5a421c2c7184adefb4a24d35550f10c79734`.
- GLB: `4416fa9fb6e12d741176203ffdcc9af1cae2a6ab66ad3b3ce742b68fab6641ce`.

## Skill: konkret gelernt, nicht trainiert

`minecraft-reference-modeling` Revision 7 ergänzt verbindliche Capture-/Posen-
Zuordnung, Eingabe-/Ausgabe-Hashrollen und die Unterscheidung zwischen vorher-
gesagten 3D-Witness-Residuals und echten Renderkonturen. Neuer Nur-Lese-Helfer
`compare_mesh_snapshots.py` mit fünf Regressionstests; insgesamt 46 Skilltests
bestanden. Echte v4-Ruhe-/Displaydaten: 27 starre Posenänderungen, keine Formänderung.

Die unabhängige Skill-Prüfung war **nur teilweise erfolgreich**: Eine falsche
Hash-Sperre musste korrigiert werden. Der Fall ist in
`references/evaluation-20260905.md` erhalten. System-Quick-Validator in beiden
geprüften Python-Umgebungen wegen fehlendem PyYAML nicht ausgeführt. Nicht als
bestanden melden. Kein Nachweis für Verallgemeinerung oder stets richtige Modelle.

Nächster Formschritt: passende Wangen-/Maulprofilpunkte in der dominanten Vorlage
und in tatsächlichen Kopfansichten markieren, den Kieferabschluss gemeinsam mit
den Maulpolstern beurteilen. Nicht erneut nur eine Kinnhöhe optimieren, nicht aus
einem beliebigen konvexen Primitive-Test visuelle Korrektheit ableiten.
