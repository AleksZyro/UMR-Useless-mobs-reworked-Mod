# Ozelot: geschlossene Gesichtsvolumen, Form weiterhin nicht freigegeben

6. September 2026. Aktives Gesamtziel bleibt offen. Isolierter Kandidat:
`Modelle/Exports/ocelot_solid_face_20260906_v1/`.

## Tatsächlich geändert

Der verworfene semantische v3-Tiefenrasterkopf wurde nicht weiter zeilenweise
verzogen. Schädel, Wangen, paarige Schnauzenpolster und Nasenbrücke wurden aus
wenigen geschlossenen Volumen vereinigt; Augenhöhlen sind echte Aussparungen.
Unterkiefer, Nase, beide vertieften Ohrmuscheln und die vollständige Halsform
wurden ebenfalls neu gebaut. CSG wurde im Projekt bereits früher eingesetzt:
Dies ist eine andere Konstruktion gegenüber dem zuletzt abgelehnten Flächennetz,
kein neu erfundener Generator und kein Beleg für automatisch korrekte Anatomie.

Sechs vollständige Besitzer geändert: `head`, `neck`, `jaw`, `nose`, `ear_near`,
`ear_far`. Die zwei ganzen Augenkörper bleiben an den bisherigen beobachteten
Öffnungen. Die übrigen 24 Besitzer für Körper, Gliedmassen und Schwanz bleiben
unverändert **und weiterhin abgelehnt**. Weder Moddateien noch Referenzbilder
oder frühere Modellversuche wurden ersetzt. Kein Spiel-/Browser-Fokuswechsel.

## Quellen und Vergleichsvertrag

Basis: `Modelle/Exports/ocelot_semantic_surface_20260906_v3/`.

- Dominante schräge Originalvorlage, 830×358:
  `a41ca1beb0f77d705b14fc0e9336a8267e2eea13a48a7f30f653d9ca613f8712`.
- Generiertes Sechsansichtenblatt, 1536×1024:
  `f9671b5ead5066cee9560f3e0f651a74afc79dbe14b448c249785f8c42b7d120`.
- Frontdetail, 182×174:
  `cf97d6bd7c1a388b7484748213827d95b83f6fec216920b37b0a41cef0588797`.
- Neue Display-Geometrie `after-parts.json`:
  `e8ac810bd7975b3c4ea356fefeb82ab04666d5f873f145acc09b38d9e0a30bbb`.

X ist die Modell-Vorwärtsachse, Z oben; das ist keine bestätigte Minecraft-
Laufzeitkonvention. Vorher/Nachher verwenden identische Kamera, Ausschnitt,
Beleuchtung und starre Referenzpose. Die sechs `rest-*`-Bilder zeigen gesondert
die Ruhepose. Kameras und KI-Ansichten sind nicht als kalibriertes Stereo-Setup
bestätigt; keine Gesamtähnlichkeitszahl oder frei erfundene Tiefengenauigkeit.
Die Schnauzen-/Augenbreiten orientieren sich an den bisherigen Frontbeobachtungen;
Schädeltiefe, Schädelrückseite, Augenhöhlentiefe und Halsquerschnitte bleiben
ausdrücklich Konstruktionshypothesen. Es wurde kein neuer quantitativer
Vorlagenfit behauptet. Keine Projektionsfarbe und keine finale Felltextur.

## Visueller Befund

Die Originalbilder sowie echte Vorher-/Nachher-Kopf- und Frontbilder, das ganze
neue Modell und alle sechs Ruheansichten wurden angesehen. Eine unabhängige
Luna-Prüfung ist ergänzende Kritik, keine Quelle für neue Geometriemasse.

| Region | Nachweisbarer lokaler Gewinn | Offen / nicht bestätigt |
| --- | --- | --- |
| Wangen/Gesicht | Gerippte Dreiecksflächen des letzten Tiefennetzes beseitigt | Seitliche Wangen wirken weiterhin blockartig; feinere Quellkontur noch nicht getroffen |
| Schnauze | Zwei zusammenhängende helle Polster mit Mittelnaht statt eines einzelnen tiefen Unterblocks | Gesamte Maul-/Kinnsilhouette und Tiefe nicht 1:1 |
| Ohren | Geschlossene Ohrrahmen mit realer Vertiefung und Innenfläche | Exakte Ohrform/Materialverteilung und verdeckte Tiefe nicht freigegeben |
| Schädel/Stirn | Durchgehende ebene Flächen statt lokaler Wellen | Grosse Seitenfläche und gerader Stirnrand weiterhin zu prüfen; ohne vergleichbare Quellkante keine neue freie Tiefenänderung |
| Hals/Kieferanschluss | Neue ganze Halsform, statische Verbindungspivots im Gewebe | Noch keine geprüfte natürliche Bewegung oder vorlagengetreue Halsform |
| Körper/Beine/Pfoten/Schwanz | In diesem Versuch nicht geändert | Die bisherigen Nutzerbeanstandungen bleiben vollständig offen |

Die zuerst als möglicher dunkler U-Spalt kritisierte Stelle unter dem Kinn wurde
**nicht** durch zusätzliche Geometrie geschlossen. Zwei echte Flächenbesitzer-
Renders (`joint-control/front.png`, `display.png`) zeigen dort orange codierten
Hals, keinen freiliegenden Hintergrund. Kopf = grau, Kiefer = türkis, Hals =
orange. Das widerlegt den konkreten Luftloch-Verdacht, nicht andere Formfehler.
Der Beleuchtungs-/Materialeindruck dieses Bereichs bleibt gesondert zu prüfen.

## Technische Nachweise

- Vier neue Konstruktionstests rot/grün ausgeführt, frisch bestanden.
- Tatsächlicher Blender-CSG-Bau: sechs neue geschlossene, zusammenhängende
  Volumen mit endlichen Koordinaten und positivem orientiertem Volumen.
- 32 gesamte Besitzer; 62 statische Besitzer-/Eltern-Pivotprüfungen bestehen.
- Nachweislich 26 unveränderte Besitzer; keine versteckte Korrektur von Pose,
  Kamera oder restlichen Körperteilen. Abweichung von der übernommenen starren
  Display-Transformation maximal ca. `8.88e-16` Modelleinheiten.
- 14 Haupt-Captures und zwei Flächenbesitzer-Captures mechanisch an ihre Mesh-
  und Bildhashes gebunden; Originalhashes, Dimensionen und identische gepaarte
  Kameras/Ausschnitte kontrolliert.
- Statischer GLB-Wiederimport: 32 Teile, gleiche Hierarchie, 2486 tatsächliche
  Dreiecke, maximaler gemessener Weltpunktfehler 0.0. `checks/static-export.json`.
  Die Summe der JSON-Polygone ist nicht der Dreieckzähler, da alte unveränderte
  Besitzer teilweise noch Mehr-Eck-Flächen enthalten.
- Projekt-Wahrheitsprüfer erneut bestanden. Dieser prüft nicht die optische
  Qualität dieses Ozelots und ersetzt keine Ozelot-Laufzeitprüfung.

Form `needs-change`, Material nur diagnostisch, Rig nur statische Verbindung,
Animation/Laufzeit/Performance ungetestet, keine Nutzerfreigabe, kein Release.

## Nächster sinnvoller Schritt

Die zusammenhängende paarige Schnauze und echten Ohrmuscheln als überprüfbaren
lokalen Fortschritt erhalten. Die Kopf-/Halskonturen samt inneren sichtbaren
Grenzen nun mit korrekter Besitzerzuordnung messen. Keine pauschale Verbreiterung,
kein Füllen von Schattenflächen und keine weitere Pixel-Tiefenrasterserie.
Anschliessend die weiterhin beanstandeten vollständigen Pfoten-/Bein-, Rumpf-
und Schwanzformen bearbeiten; das Gesamtziel nicht auf den Kopf reduzieren.

Der Referenz-Skill bleibt Revision 10. Seine vorhandene Material-/Besitzer-
Kontrolle wurde hier konkret angewendet und verhinderte einen unbegründeten
Geometriefix am vermeintlichen U-Spalt. Kein neuer Trainings-/Generalisierungs-
oder 1:1-Nachweis aus dieser Anwendung.
