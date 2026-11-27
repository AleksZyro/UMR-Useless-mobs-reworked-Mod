# Ozelot: getrennte Form- und Kopfhaltungstests

Status: **needs-change, nicht 1:1, keine Runtime-Promotion.** Das aktive Gesamtziel
bleibt offen. Die folgenden Tests sind echte Änderungen und Messungen, aber keine
Freigabe des Kopfes oder des übrigen Ozelots.

## Isolierte Kandidaten und tatsächliche Änderungen

Alle Ordner liegen unter `Modelle/Exports/` im kanonischen Desktop-Worktree.

| Ordner | Änderung | Unverändert |
| --- | --- | --- |
| `ocelot_faceted_head_20260906_v1` | Drei vollständige Ruhebesitzer `head`, `jaw`, `neck`: geneigte Stirn, konvergierende Backen, kompakterer Kiefer/Hals | Kamera und zuvor bestehende Starrtransformationen; alle anderen Besitzer |
| `ocelot_head_stance_20260907_v1` | Starre Hals-/Kopf-/Ohrrotationen mit mitbewegten Pivots | Ganze Ruhegeometrie, Kamera, Körper, acht Beinsegmente, vier Pfoten, elf Schwanzsegmente |
| `ocelot_cranial_planes_20260907_v1` | Nur Schädeloperand des ganzen `head`-Besitzers: unterer Hinterkopf voller, kohärentere Längsseite | 31 andere Besitzer, Augen-/Ohren-/Nasenpositionen, Kamera und Starrpose |

Kein Originalbild, keine handgemachte Textur, keine Laufzeitressource, kein
Minecraft-Prozess, keine Zwischenablage und kein sichtbarer Browsertab verändert.
Die flächigen Farben sind Diagnosematerialien, **keine finale Felltextur**.

## Sichtbarer Befund

Der erste Formtest erzeugte einen zu stark eingeschnürten, keilförmigen Unterkopf
und einen auffälligen radialen Dreiecksfächer an der Schädelseite. Der letzte
Formtest füllt den hinteren Unterkopf auf und reduziert den Fächer deutlich.
Das ist in den tatsächlichen Vorher/Nachher-Bildern sichtbar, keine Pixelmetrik.

Neue und verbleibende Fehler:

- Der vordere untere Schädel ist nach dem Auffüllen teilweise wieder zu
  rechteckig. Die Korrektur ist dort überzogen; nicht als perfekte Form behalten.
- Unterkopf–Hals endet weiterhin in einer harten unteren Kante. Hals/Nacken
  erscheinen zu lang und keilförmig, die Überlappung bleibt unpassend.
- Wangen–Schnauzenpolster–Kiefer lesen noch als gestufte Blöcke. Der richtige
  Übergang muss als zusammenhängende Form korrigiert werden, nicht mit weiteren
  einzelnen aufgesetzten Platten.
- Stirn-/Brauenrelief, Augenöffnungen und Ohrform entsprechen noch nicht der
  Vorlage. Gute Irispositionen sind keine passende Augenform oder Mimik.
- Körper, Beine, Pfoten und Schwanz bleiben ausdrücklich **nicht freigegeben**.
  Diese Iteration hat ihre zuletzt beanstandete Form nicht repariert.

Main hat `after-head.png`, `after-front-head.png`, `after-whole.png` und alle sechs
`rest-*.png` des letzten Kandidaten persönlich angesehen. Die dunkle Ruhe-Unterseite
ist nur eingeschränkt lesbar; zusätzlich wurde die Unterseite der Displaypose mit
Aufhelllicht in `checks/bottom.png` angesehen. Das ist keine kalibrierte
Referenzansicht. Luna bestätigte die zwei lokalen Verbesserungen und benannte
die Überkorrektur der unteren Front.

## Starre Haltung: Vorhersage und echte Messung getrennt

Der Kopfhaltungstest verwendet fünf begrenzte globale Drehkontrollen, jeweils
maximal ±18°. Die finale Einstellung in Grad:

| Kontrolle | Wert |
| --- | ---: |
| Hals Y | 4.736008738 |
| Hals Z | 1.256381267 |
| Kopf Y | −3.668136943 |
| Kopf Z | −11.402542385 |
| Beide Ohren, jeweils um eigenen mitbewegten Pivot, Y | −4.414951479 |

Die Kamera wurde dabei nicht verändert. Zwei grüne Iris-Flächenmittelpunkte und
zwei manuell markierte Ohrkantenmittelpunkte dienen als Entwicklungsbeobachtungen.
Ohrpunkte haben 4 px Unsicherheit; Kameragültigkeit ist nicht bestätigt. Keine
unabhängigen Holdouts. Der Optimizer endet nach 300 Schritten mit `iteration_limit`,
**nicht konvergiert**. Der projizierte Witness-RMS von 2.3804 px ist kein
Formnachweis.

Anschliessend wurden die grünen Pixel der tatsächlichen Blender-Bilder gemessen,
mit Pixelzentren, deklariertem Ausschnitt und Skalierung. Weiss/Pupille zählen
nicht als grüne Iris. Drei Rot-Grün-Schwellen 16/20/24, Blau-Grün-Abstand >15 und
Alpha >128; leere oder randberührende Fenster werden verworfen. 18 Messzeilen
vorhanden und gültig, keine Fehlstellen unterdrückt.

Signierter Versatz bei Schwelle 20 in Quellenpixeln, X rechts/Y unten:

| Sichtbare grüne Iris | Vor Haltungstest | Nach starrer Haltung | Nach zusätzlichem Schädeltest |
| --- | --- | --- | --- |
| Nahe | (+10.362, −9.751) | (+1.120, −2.169) | (+1.123, −2.169) |
| Ferne | (+4.487, −8.048) | (+2.749, +0.544) | (+2.753, +0.543) |

Die Augenposition wird besser. Öffnungsbreite/-höhe, Lidkanten, Ausdruck und
ganzer Kopf bleiben ungeprüft beziehungsweise abweichend. An der fernen Iris
weicht der tatsächliche sichtbare Mittelpunkt deutlich vom vorhergesagten
Flächenmittelpunkt ab. Teilverdeckung und Materialdarstellung dürfen nicht durch
nachträgliches Umdeuten des Witness-Punkts verborgen werden.

Messbericht: `ocelot_cranial_planes_20260907_v1/visible-iris-review.json`.
Er enthält Quellen-/Bild-/Mesh-Hashes, Ausschnitt/Skalierung, alle Schwellen,
signierte Versätze und Vorhersage–Render-Unterschiede.

## Verifiziert / nicht verifiziert

- 13 aktuelle Konstruktion-/Mess-/Starrtransformations-Tests bestanden.
- Starrheit: paarweise Vertexabstände aller Besitzer unverändert im Haltungstest;
  analytischer Mehrgelenktest prüft mitbewegte Kopf- und Ohrpivots unabhängig.
- Je Kandidat 62 statische Pivotprüfungen bestanden, in Kind und Elternmesh.
- 42 Capture-/Meshbindungen über alle drei Kandidaten frisch nachgeprüft.
- Letzter statischer GLB-Wiederimport: 32 Besitzer, 2456 tatsächliche Dreiecke,
  Elternhierarchie gleich, Weltpunktfehler 0.0.
- **Nicht geprüft/freigegeben:** natürliche Animation, bewegte extreme Gelenke,
  Blockbench-Import, Minecraft, Hitboxen, Performance, finale UV-/Felltextur,
  volle Referenztreue oder Konsistenz der generierten Mehransichten.

Letzte Artefakthashes:

```text
after-parts.json 6ab680468d95505f5e844f9702eb41ca3e0539a07558b1c25be6de6303fcd071
reference-display-pose.blend e390f06ff70ae4f8ad81f9db1e75e98f1a15a31d954ad97d1193864e3e454875
reference-display-pose.glb 1aff02efb88decbdba03ccc846c254b8dea5e75433894f1ac2a88d52d43ef74a
```

## Skill und nächste Entscheidung

Revision 10 bleibt experimentell. `comparison-provenance.md` präzisiert jetzt
Flächenmittelpunkt versus sichtbare Farbpixel sowie starre Haltungskontrolle,
mitbewegte Pivots und ehrliche Behandlung des Iterationslimits. Vorherige Dateien
liegen in `ocelot_cranial_planes_20260907_v1/skill-before-stance-rule/`.

Strukturvalidator bestanden mit bestehender TripoSR-Python-Umgebung. Die primäre
Python-Umgebung konnte ihn zunächst wegen fehlendem `yaml` nicht ausführen; keine
Installation nötig. Luna beantwortete einen neuen Gegenfall (0.2 px Witness,
5 px sichtbare Iris, Iterationslimit) korrekt: weder Augenform noch Konvergenz
bestanden. Das ist nur ein Szenariotest, kein trainierter Modellierungs-Skill.

Nächster Schwerpunkt ist die zusammenhängende Front-/Wangen-/Schnauzenform mit
sauberem Halsanschluss, nicht weiteres Angleichen einzelner Iriszentren unter
unsicherer Kamera. Die volle untere Hinterkopfform und die überbreite untere
Front müssen getrennte Querschnitte erhalten. Keine neue lokale Geometrie ohne
entsprechende Referenzkante oder explizit markierte Tiefenhypothese.

**Aktives Gesamtziel offen lassen. Keine Release-/Fertigmeldung.**
