# Ozelot: vier neue Kopffassungen und Kamera-Abgleich

## Ergebnis

**Noch keine 1:1-Rekonstruktion.** Der Kopf ist erneut tatsächlich gebaut und
gerendert worden. Eingeknickte untere Gesichtsflächen sind korrigiert, der lange
schräge Nasenrücken ist abgeflacht, der Kieferansatz liegt innen und die Ohren
weiter hinten. Die vierte Fassung ergänzt die zusammenhängende obere Schnauze.
Stirn-/Wangenform, genaue Schnauzenkontur und Fell sind weiterhin nicht fertig.

- [Original, neuer Kopf und unverzerrte Überlagerung](../Modelle/Exports/ocelot_anatomical_planes_20260904_v4/vergleich.html)
- [Editierbarer Kopf](../Modelle/Exports/ocelot_anatomical_planes_20260904_v4/head-candidate.blend)
- [GLB](../Modelle/Exports/ocelot_anatomical_planes_20260904_v4/head-candidate.glb)
- [Kamera und konkrete Kontrollpunkte](../Modelle/Exports/ocelot_anatomical_planes_20260904_v4/camera-fit.json)
- [Offene Formprüfung](../Modelle/Exports/ocelot_anatomical_planes_20260904_v4/review-result.json)

Die grauen Bilder zeigen echte Geometrie. Flächige Farben sind eine getrennte
Diagnose ohne Felltextur. Kein Referenzbild wurde auf das Modell geklebt oder
nachträglich verzerrt. Der Kopfbereich der Originalansicht wird in der HTML-Seite
nur einheitlich vergrössert; das Originalbild selbst bleibt unverändert.

![Tatsächlicher neuer Kopf aus der angepassten Kamera](../Modelle/Exports/ocelot_anatomical_planes_20260904_v4/fitted-after.png)

## Beobachtete Iterationen, keine pauschale Erfolgsbewertung

| Fassung | Tatsächliche Änderung | Sichtbares Ergebnis / Grenze |
| --- | --- | --- |
| v1 | Neue Gesichtsflächen, Augenvertiefungen, eingezogener Kieferanschluss | Nasenrücken noch schräg; untere äussere Spalten kehren ihre Reihenfolge um und falten Flächen |
| v2 | Monotone Spalten beim Verjüngen; flacherer Nasenrücken | Faltung korrigiert; Stirn/Schädel weiterhin zu pauschal |
| v3 | Ohren um 0.17 Modell-Einheiten nach hinten, Formen/Pivots gemeinsam verschoben | Näher am hinteren Ohransatz der Seitenvorlage; keine gesicherte Mehransichten-Kalibrierung |
| v4 | Obere Schnauze als vollständiges verbindendes Volumen ergänzt | Übergang zwischen Nase und Lippen geschlossen; genaue Kontur bleibt offen |

Alle Fassungen liegen getrennt unter `Modelle/Exports/ocelot_anatomical_planes_20260904_v1` bis `_v4`.
Die vierte Fassung vergleicht unmittelbar gegen v3. Alte Originaldateien, ältere
Experimente und Minecraft-Ressourcen wurden nicht ersetzt. Körper, andere Mobs,
Animationen und finale Texturen wurden in diesem Durchgang nicht bearbeitet.

Der Faltungsfehler ist ein konkreter blinder Fleck bisheriger Tests: Das Mesh
war geschlossen und endlich, aber eine äussere Spalte lag nach der Verjüngung
innerhalb der benachbarten inneren Spalte. Neuer zunächst scheiternder Test
prüft jetzt die Reihenfolge. Ein geschlossener Export alleine hätte das nicht
gefunden. Der Test beweist keine globale Freiheit von Selbstüberschneidungen.

## Recherche und tatsächlich verwendete Methode

Context7 war wegen abgelaufener Anmeldung nicht verfügbar. Darum wurden die
Primärquellen direkt geöffnet, ohne neue Dienste oder Pakete zu installieren.

- [SMPLify / Keep it SMPL](https://arxiv.org/abs/1607.08128) beschreibt das
  Anpassen eines parametrischen menschlichen Modells an projizierte Landmarken.
  Übernommen wurde die Idee expliziter Korrespondenzen, nicht dessen menschliches
  Modell oder eine Behauptung, es sei ein Ozelot-Generator.
- [fSpy](https://github.com/stuffmatic/fSpy) ist ein Werkzeug zum Abgleich einer
  Kamera mit einem Standbild. Es rekonstruiert nicht selbst sechs generierte
  Kreaturenansichten; keine Installation oder erfolgreiche Ozelot-Anwendung
  behauptet.
- [SciPy: least_squares](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.least_squares.html)
  erklärt Residuen-basierte Optimierung. Der neu entwickelte kleine Helfer
  benötigt nur vorhandenes NumPy, verwendet affine Initialisierung und eine
  gedämpfte numerische Optimierung. Keine SciPy-Installation erforderlich.

`tools/free_mesh/orthographic_landmark_fit.py` passt Rotation, **eine** uniforme
Skalierung und Translation einer Kamera an feste 3D-Punkte an. Keine Geometrie
wird durch diesen Helfer gestreckt. Fünf Fit-Anker und fünf nicht für den Kamera-
Fit benutzte Kontrollpunkte wurden am aktuellen Kopf verglichen. Die im ersten
Versuch fälschlich als Ohrkantenmitte benutzte innere Ecke wurde korrigiert;
dieser alte Fehlversuch bleibt in v2 erhalten und gilt nicht als Messbeweis.

Aktuell: Fit-Punkt-RMS rund **3.18 Pixel**, Kontrollpunkt-RMS rund **6.99 Pixel**
in der ursprünglichen schrägen Referenz. Kontrollpunkte weichen um etwa
4.58 bis 9.44 Pixel ab. Manuelle Markierungen haben deklarierte Unsicherheiten
von 2–4 Pixeln; diese Unsicherheiten gewichten den aktuellen Solver nicht.
Die Fehler erlauben weiterhin **keine Form- oder Kamerafreigabe**.

Die genaue Kamera des Originalbildes ist unbekannt. Es handelt sich um einen
einzelnen orthografischen Fit mit vorläufigen Korrespondenzen, nicht um eine
vollständige Mehrbild-Rekonstruktion. Geometrie-, Pose-, Kamera- und Markierungs-
fehler sind damit nicht eindeutig getrennt. Die wiederholt zur Entwicklung
verwendete Vorlage ist auch keine unabhängige Prüfung der Modellierungsfähigkeit.

## Skill Revision 5

Installiert unter `C:/Users/Andrin/.codex/skills/minecraft-reference-modeling`.
Revision 4 vorher vollständig unter
`Modelle/Exports/reference_skill_training_20260904_v5/baseline-skill` gesichert.

Neu sind ein tatsächlich ausführbarer Kamera-Fit mit neun Regressionstests,
eine kurze Anleitung zu unverbrauchten Kontrollpunkten und die Prüfung gegen
umkehrende Profilspalten. Ein frischer Luna-Review der Fassung v3 verweigert die
Formfreigabe ebenfalls. Seine zusätzliche pauschale Empfehlung, die Augen schmaler zu machen,
war jedoch nicht durch passende Endpunktmessungen belegt und wurde nicht
übernommen. Der Review beweist deshalb keine verlässliche Anatomie-Erkennung.

**41 Skill-Skripttests bestanden**, offizieller Strukturprüfer gültig. Das ist
kein Training von Modellgewichten, keine geprüfte Generalisierung auf andere
Mobs und keine Garantie für stets korrekte oder pixelidentische Rekonstruktion.
Der erste Strukturprüfer-Lauf war am Cachezugriff gesperrt; nach genehmigtem
lokalem Zugriff lief er offline durch, ohne Download.

## Verifikation und offen gebliebene Prüfungen

- Fünf neue Geometrie-/Regressionsprüfungen sowie neun Kamera-Tests bestanden;
  mit den bestehenden fokussierten Tests insgesamt 38 bestanden.
- Blender 4.5.9 LTS im Hintergrund: echte Front-, Seiten-, Dach- und
  Dreiviertel-Render sowie identische Vorher-/Nachher-Kamera.
- v4-GLB tatsächlich wiederimportiert: **22 Teile**, Eltern und Dreiecke erhalten,
  Weltpunktfehler 0.0, UV-Fehler ca. 2.98e-8. Keine Animation daraus abgeleitet.
- Originalhashes erhalten; neue Exporte ausschliesslich im Desktop-Worktree.
- Zwölf PNGs vollständig decodiert, 17 lokale HTML-Ziele vorhanden, installierter
  Kamera-Helfer identisch zur getesteten Fassung. Renderer-/Helferprojektion
  weichen höchstens etwa 0.000067 Pixel voneinander ab, nicht vom Originalbild.
- Rechte Seite, Rückseite und Unterseite sind für diese Formfassung noch keine
  eigenständig geprüften Referenzvergleiche; im Review deshalb als fehlend
  geführt. Keine versteckte Weiterstufung zur Textur oder Animation.
- HTML ist eine statische lokale Evidenzseite. Einzelrender wurden direkt
  angesehen; keine erfolgreiche Browser-UI-Prüfung behauptet.

Der Nutzerwunsch nach vollständiger 1:1-Übereinstimmung ist weiterhin nicht
erfüllt. Der nächste notwendige Schritt ist eine belastbare Zuordnung der
Stirn-/Augen-/Wangenkonturen über die Originalansichten, nicht eine Freigabe
aufgrund der bestandenen technischen Tests.
