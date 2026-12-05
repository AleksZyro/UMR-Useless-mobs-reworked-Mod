# Verbindliche Mehransichten-Referenzen

Nutzeranforderung vom 3. September 2026: Beim Ozelot alle drei vorhandenen
Originalansichten verwenden; für spätere Mobs alle Seiten vor dem Nachbau
vorbereiten. Keine Modellvorschau als angebliche Originalreferenz behandeln.

## Ozelot: tatsächlich vorhandenes Original

`Modelle/References/ocelot-native-v3/ocelot-anatomy-concept-v1.png`

SHA-256: `7577F7007E8195E0F4F9B6E5C9E56C94ECF75EB1E0793A93207CD88E31FE7D74`

- Oben: seitliche Dreiviertelansicht; Silhouette, Beinknicke, Schwanz.
- Unten links: Front; Kopf-/Brust-/Beinbreiten, Ohrinnenseiten nach vorne,
  beide Ohren auf gleicher Höhe, Pfotenaufteilung.
- Unten rechts: rückwärtige Dreiviertelansicht; Hüfttiefe, Hinterbeinkette,
  Fugen, Schwanzwurzel und Ohrrückseiten.

Das generierte Blatt ist zwischen Ansichten nicht vollkommen konsistent.
Widersprüche benennen, nicht jede Ansicht durch eine eigene Geometrie erfüllen.
Die bisherige 830×358-Einzelansicht bleibt ein ergänzender Ausschnitt,
aber reicht allein nicht zur Bestimmung der seitlichen Tiefe.

## Festgestellte Korrekturen

- Ohrinnenseiten standen bei v7 seitlich (-Y). v8 dreht ganze Ohren samt
  Innenfläche 90° um Z nach vorne (+X); keine getrennt verschobenen Patches.
- Die frühere Höhenkorrektur des fernen Ohrs widersprach der Frontansicht
  und wurde entfernt. Beide Ohren haben gleiche physische Höhe.
- V7-Beinspanne betrug 1,61 Kopfbreiten. Die Frontreferenz zeigt ungefähr
  185/178 = 1,04 (manuell geschätzte Bildgrenzen, keine exakte Kamera-Kalibrierung).
  V9 korrigiert die erschlossene seitliche Beintiefe und Rumpfbreite.
- «Risse» ist noch zu präzisieren: schmale Gelenkfugen oder tatsächliche
  Luftspalten. Keine pauschalen Meshschnitte oder offenen Flächen eingeführt.

## Künftige Mobs

Vor dem Bau einen zusammenhängenden Referenzsatz bereitstellen:

1. Front
2. Linke Seite
3. Rechte Seite
4. Rückseite
5. Oben
6. Unten
7. Ergänzende Dreiviertelansicht zur Formkontrolle

Gleicher Entwurf, gleiche Proportionen und neutrale Pose; bei Vierbeinern
natürlicher symmetrischer Stand, bei Humanoiden geeignete Rig-Pose.
Alle Gliedmassen vollständig sichtbar, keine Perspektivwechsel innerhalb
eines Massvergleichs. Asymmetrien ausdrücklich markieren. Ohren, Gelenke,
Pfoten und Waffenanker bei Bedarf separat vergrössert darstellen.

Generierte Ansichten vor Modellierung auf gegenseitige Widersprüche prüfen.
Nicht vorhandene Unter-/Rückseiten bleiben als Entwurf zu kennzeichnen.
Für jede freigegebene Ansicht Pfad, Hash, Blickrichtung und Unklarheiten
festhalten; dieselben Ansichten am echten Modell prüfen.

Dies dokumentiert den künftigen Ablauf. Es ist keine Behauptung, dass die
Referenzbilder aller Mobs bereits erstellt oder der Modellierungs-Skill
bereits abschliessend validiert wurden.
