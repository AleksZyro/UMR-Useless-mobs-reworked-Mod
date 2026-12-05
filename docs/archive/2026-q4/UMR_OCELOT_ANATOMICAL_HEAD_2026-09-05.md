# Ozelot: Kopf tatsächlich neu konstruiert – weiterhin needs-change

## Fortsetzung: Kinn-/Maulübergang und unveränderte Sechsansichten-Kameras

Neuester isolierter Zwischenstand: `Modelle/Exports/ocelot_lower_face_fit_20260905_v4/`. Nicht 1:1, keine Formfreigabe. Vier Kandidaten in diesem Durchlauf erzeugt und tatsächlich visuell geprüft; die ersten Fassungen erzeugten zu grosse Maulpolster oder eine rückwärtige Kieferablage. v4 kürzt den vorderen Überstand und versenkt den hinteren Gelenkast wieder im Schädel. Ein separat wirkendes Kinn, vereinfachter Schädel/Nasenrücken und Körper-/Beinform bleiben offen.

- Unveränderter Ausgang: `ocelot_cervical_rebuild_20260905_v1`; vorher/nachher verwenden dieselbe globale Kamera und dieselbe starre Pose. Ganze Kopfeinheit und Augen werden nicht nochmals verschoben. Geometrieänderung an Kopf/Maulpolstern und Unterkiefer; Ohren erhalten lediglich koplanare Materialunterteilungen. 23 weitere Besitzer werden vor Ausgabe in Ruhe-/Vergleichspose auf Objektgleichheit geprüft.
- Beobachtungen der Kinnunterkante: Hauptvorlage ungefähr `[761,163]`, Frontcrop `[109,164]`, linkes Blattprofil `[423,227]`, rechtes `[1049,672]`, mit 2.5/3/4/4 Pixel manueller Unsicherheit und Priorität 4 für die Hauptvorlage. Gewichtet geschätzte Höhe `1.4247564243`, keine zurückgewonnene exakte Anatomie. Die Tiefenlage der Messfläche bleibt eine Annahme. Vorhergesagter vertikaler Hauptbildfehler etwa 11 Pixel vorher, unter 1 Pixel nachher; **keine gemessene Renderkontur, kein globaler Genauigkeitswert**. Linke Profilabweichung bleibt ungefähr 4.5 Pixel.
- Vollständige registrierte Vorher-/Nachher-Bilder `*-FRONT/LEFT/TOP/REAR/RIGHT/BOTTOM.png`, jeweils doppelte Crop-Auflösung. Alle verwenden echte Geometrie, keine projizierten Bildfarben und keine Referenzverformung. `ocelot_sixview_registration.py` enthält eine feste, getestete Zuordnung für alle sechs Kameras. Dies ist keine Kamerakalibrierung und kein gemeinsamer Sechsansichten-Formfit. Für die Kinnhöhe ist hinten nichts beobachtbar, oben/unten fehlen grundsätzlich vertikale Informationen.
- Luna prüfte v3 numerisch: vorläufige Ganzkörper-Maskenverluste vorher/nachher FRONT 12.46/12.46%, LEFT 29.72/29.33%, TOP 25.43/25.60%, REAR 17.13/17.13%, RIGHT 29.23/28.85%, BOTTOM 27.09/27.27%. Keine Freigabe daraus ableiten. Kameras und Hintergrundmasken unbestätigt; v3-Zahlen nicht als v4-Messung ausgeben. Erneute Untersuchung nötig: Ruhepfoten haben unterschiedliche Bodenabstände, Registrierungen nehmen z=0 an.
- Ohr-Farbartefakt reproduziert: je Ohr 13 Dreiecke überquerten die Farbgrenze z=2.372 und wurden pauschal nach Dreiecksmitte eingefärbt. Jetzt Materialgrenze koplanar unterteilt, null überquerende Dreiecke; geschlossene Ohrbesitzer, Volumen und Bounds erhalten. Keine Felltexturfreigabe. Rückwärtiger Kiefer nicht anhand eines Bounding-Box-Überlapps als sichtbar behaupten; tatsächliche Renderings sind massgebend.
- Neue Werkzeuge: `ocelot_lower_face_fit.py`, `blender_ocelot_lower_face_fit.py`, `test_ocelot_lower_face_fit.py`, `ocelot_sixview_registration.py`, `test_ocelot_sixview_registration.py`, `blender_ocelot_ear_rims.py`, `verify_ocelot_ear_rims.py`. Fitter-/Regressionsprüfungen zuerst rot, danach grün. Frischer Gesamtlauf: 85 Tests bestanden.
- Statischer v4-Wiederimport bestanden: 27 Besitzer / 2308 Dreiecke; Namen, Eltern, Dreieckszahlen erhalten; Weltpunktfehler `4.1633365077804595e-18`. Er beweist nicht Pivots, Animation, Silhouettentreue oder Laufzeit. Keine Minecraft-/Hitbox-/Performanceprüfung, kein Runtime-Tausch, kein Commit/Push, keine neue Browser-Vorschau oder Minecraft-Fokussierung.
- v4-SHA: `after-parts.json` = `ce9e41f01f41f4490591099c55066897e7804bb4ba020ef3668005a109a59048`; GLB = `fc84d06551e0f251d65bde45e7bfe9afc750ee7a7888d009a2eed9937dd2072b`.

### Nachkontrolle der Ruhe-/Standpose

Alle sechs v4-Ansichten visuell geprüft. Die separate ursprüngliche Schräg-Standpose hat vier bodenplanare Sohlen, der Ruhe-Snapshot dagegen vorne z=`0.05462248`, hinten z=`0.11833860`. Je Pfote zwei horizontale Sohlendreiecke. Die Ruhepose wurde historisch aus der Vergleichspose invers zurückgerechnet; sie ist keine explizit dokumentierte Bind-Pose mit Bind-Matrizen. `after-FRONT.png` usw. zeigen deshalb den neuen **Ruhe**-Snapshot, nicht die Stellung aus `after-parts.json`; die Dateinamen allein dürfen nicht als Posenidentität interpretiert werden.

Lesender Versuch mit ungefähren Blatt-Sohlencentern x=1.10 vorne / -1.23 hinten: Bei unveränderter Rumpfhöhe liegen die Bodenziele ausserhalb der Zweiketten-Reichweite (vorne Distanz1.8033 bei Summenlänge1.7588; hinten1.6703 bei1.5860). Ab etwa0.10 Rumpfabsenkung lösbar, dann aber andere Haltung. Keine Gliedmasse gestreckt und keine neue Standpose als Referenztreffer gespeichert. Ein zusätzlicher rein numerischer Versuch mit 10–30% längeren Unterarmen verschob den nahen Ellbogen von `[543,220]` nach `[529,211]` bis `[512,197]` und verbesserte nicht zugleich beide Bildkoordinaten; **nicht umgesetzt**. Weitere Beinänderungen brauchen passende Gelenkbeobachtungen und eine getrennte Posenanpassung, keine blinde Verlängerung anhand der Gesamtmaske.

## Fortsetzung: gesamter Kopf und Nacken, nach erneuter Ablehnung

Neuer separater Kandidat: `Modelle/Exports/ocelot_cervical_rebuild_20260905_v1/`. V4 unten bleibt historischer Vergleich. Der Nutzer lehnte den kompletten Kopf-/Nackenbereich ab, nicht nur einen einzelnen Maulwinkel.

- Der Hals ist jetzt ein verbundener Zwölfseiten-Loft mit fünf anatomischen Querschnitten statt eines rechteckig abgefasten Halsprismas. Keine globale konvexe Hülle, die konkave Übergänge auffüllt. Die hintere Anschlussfläche liegt im Körper; beim isolierten Rückbild ist sie absichtlich sichtbar, im Gesamtmodell nicht als separates Teil zu interpretieren.
- Schädelquerschnitte neu gefast; aufgesetzte Wangenmassen durch eine zusammenhängende untere Gesichtsfläche ersetzt. Oberer Nasenrücken flacher, Brauen flacher, Kinn niedriger, ganze Ohrmuscheln mit stärker gefasten oberen Ecken. Die zuvor gemessene Padbreite unverändert. Dies sind offengelegte Formhypothesen, keine aus den Bildern exakt zurückgewonnenen Tiefen.
- Die vorhandenen ganzen v4-Augen werden direkt kopiert. Der historische X-Versatz aus dem alten Bauhelfer wird **nicht nochmals** angewendet. Alle Kopfteile behalten dieselbe bisherige starre Pose; der Hals behält seine eigene bisherige Körperpose. Kein Kamerafit zur Kaschierung der Änderungen.
- Tatsächliche Bilder: `before-head-neck.png`/`after-head-neck.png`, Kopf- und Ganzkörpervergleich sowie Front/Seite/Hinten/Oben mit gemeinsamem Framing. Hauptagent hat Schrägansicht, Front, Seite und Rückansicht geprüft. Hals weniger plattenartig, Kinn flacher; **Schädel, Nasenbereich, Ohransätze und Schulterübergang weiterhin zu vereinfacht. Kein vollständiger Fix, nicht 1:1.** Schulter-/Vorderbeingrundgeometrie blieb erhalten; eine Prüfung ist keine Änderung dieser Teile.
- Luna lieferte fehlerhaft zugeordnete Schulterpunkte als vermeintliche Nackenkontur. Diese wurden vom Hauptagenten verworfen und **nicht** als Messwerte verwendet. Keine neue gemessene Genauigkeitsquote. Späterer technischer Review fand stattdessen zwei echte Quellschutzlücken; der Generator bindet jetzt Vergleichspose, Ruhepose, Kamera und Referenz per expliziter SHA-Prüfung, auch unter Python `-O`. Der Quellschutz wurde nach dem Render ergänzt; die Originalquellkopien beim Kandidaten bleiben unverändert und zeigen den tatsächlichen damaligen Stand. Alle vier aktuellen v4-Dateihashes nachträglich erfolgreich verifiziert.
- Anfangs schlug die tatsächliche Pivotprüfung der Nase fehl: der neue innere Nasenansatz war zu knapp. Der innere Anschluss wurde vor dem erfolgreichen Export geschlossen. Acht geprüfte Kopf-/Halsbesitzer geschlossen und zusammenhängend; 16 Pivotprüfungen in Ruhe-/Vergleichspose bestanden. Technische Kriterien sind keine Formfreigabe.
- Statischer GLB-Wiederimport: 27 Teile, 2274 Dreiecke, Namen/Eltern/Dreiecke erhalten, maximaler Weltpunktfehler `4.1633365077804595e-18`. Direkter Datenvergleich: 19 übrige Teile in Ruhe und Pose identisch, Augen keine zweite Verschiebung, Kamera/Referenz unverändert, maximale starre Rekonstruktionsabweichung `8.881784197001252e-16`.
- Neue Konstruktion/Quellschutz: fünf Tests zunächst mit fehlender Implementierung rot, danach grün; Quellschutz zusätzlich unter `-O` geprüft. Keine Mod-, Textur-, Animations-, Hitbox- oder Performanceänderung. Noch kein 1:1-Skilltraining.
- Kandidaten-SHA: `after-parts.json` = `2f4802a61d27d05ef7251572361b279e55708a61c7f28f0fcc60ae45963c7b74`; GLB = `85d4d92b335f89313af759b8bfb47083e5a0c2ad5865dfe7d3f14fdbf8f44784`.

## Ergebnis und Grenze

Aktueller separater Kandidat: `Modelle/Exports/ocelot_anatomical_rebuild_20260905_v4/`. Der gesamte Kopf wurde geometrisch ersetzt, nicht bloss gedreht oder anders beleuchtet. Noch keine Formfreigabe und kein 1:1-Ergebnis. Die Modressourcen bleiben unverändert. Keine neue sichtbare Browser-Vorschau geöffnet, kein Minecraft-Fokus, keine bezahlten Dienste oder Installationen.

Die Maulpolster sind in der direkten Frontprüfung erkennbar näher an der Vorlage. Der bisherige durchgehende Schnauzenbalken ist durch zwei im Schädel verbundene Volumen ersetzt. Der Unterkiefer hat nun einen im Schädel liegenden hinteren Anschluss und eine kurze flache Kinnunterseite statt einer spitzen Profilkontur. Er wirkt schräg weiterhin zu separat. Die Nasenbrücke bleibt zu keilförmig, die Ohren zu rechteckig und der Schädel zu vereinfacht. Fehlende Felltextur ist ein separater Mangel, kein Beleg falscher Geometrie.

## Tatsächlicher Aufbau

- `tools/free_mesh/ocelot_anatomical_head.py`: geschlossene anatomische Volumen aus Querschnitten. Schädel, Brücke, Brauen, Wangen und paarige Maulpolster werden zu einem Kopf verbunden. Sie sind keine eigenen Fellflecken-Bones.
- `tools/free_mesh/blender_build_anatomical_head.py`: lokale Blender-4.5.9-Konstruktion mit konvexen Teilvolumen und angewandten exakten Boolean-Vereinigungen/Aussparungen. Beide Augen behalten ihre vollständige Geometrie und Farbunterteilung, liegen aber flacher in den Augenhöhlen. Ohrmuscheln bleiben ganze geschlossene Teile mit echter innerer Vertiefung.
- Sieben Kopfbesitzer: Kopf, Kiefer, Nase, zwei ganze Augen und zwei ganze Ohren. Alle sieben erhalten dieselbe unveränderte Rest-zu-Vergleichspose-Transformation des Ausgangsmodells. Zwanzig Körper-/Bein-/Schwanzteile unverändert.
- Materialfarben sind ausschliesslich diagnostisch. Keine Referenzfarben auf das Modell projiziert, keine generierte oder nachbearbeitete Modellansicht als Renderbeweis verwendet.

## Iterationen und gemessene Korrektur

Ausgangspunkt: `ocelot_connected_head_20260905_v3`, nicht die später verworfene zusätzliche Drehdiagnose.

1. Anatomical v1: vollständiger anderer Aufbau; Maulpolster zu breit. Gleiche semantische frontale Padkontur bei Referenz-y=140 näherungsweise von x=83 bis 134; registrierter v1-Render von x=74 bis 143. Unsicherheit 3 Quellpixel pro Endpunkt. Breiten 51 bzw. 69 Pixel, Differenz 18 Pixel gegen 12 Pixel konservative Endpunktunsicherheit. Vorschlag und Bindung in `v1/pad-width-proposal.json` und `v1/pad-width-evidence.json`.
2. v2: nur Pad-Y-Breite mit 51/69 korrigiert, nicht der ganze Kopf skaliert. Die `camera_verified`/`pose_verified`-Felder des lokalen Breitenvorschlags gelten nur für die angenäherte frontale 2D-Registrierung. Sie sind **keine** Verifikation der ursprünglichen 3D-Kamera oder aller Ansichten.
3. v3: erkannt, dass eine einzige globale konvexe Kieferhülle den vorgesehenen nach innen gebogenen Anschluss wieder mit einem sichtbaren Keil füllt. Methode geändert: zwei überlappende konvexe Teilvolumen, vereinigt zu einem geschlossenen Kiefer.
4. v4: v3 hatte vorne weiterhin nur einen niedrigen Querschnitt und damit eine spitze Profilunterkante. Zusätzlicher vorderer Querschnitt erzeugt eine kurze flache Unterseite; eigener Regressionstest zunächst rot, danach grün.

Luna prüfte v1 und v3 unabhängig anhand tatsächlicher Dateien: Pad-Verengung sichtbar näher an der Frontreferenz; keine kalibrierte 3D-Breite und keine Gesamtfreigabe. V4 wurde lokal in Schräg- und Profilansicht betrachtet. Die Frontkoordinaten des sichtbaren Kinnabschlusses wurden in v4 nicht verändert; die Tiefenunterseite schon. Verbleibende Formfehler nicht durch weitere isolierte Breitenfaktoren oder Drehungen als gelöst darstellen.

## Vergleichsdisziplin

- Obliquer Vorher-/Nachhervergleich: identische übernommene Kamera, Beleuchtung und starre Kopfpose. Keine neue Kameraanpassung zugunsten des Kandidaten. `source_camera_verified: false` bleibt ausdrücklich bestehen.
- Front-Ruheansicht: identische Kamera und fester Bildausschnitt beider Modelle. Praktische Näherungsregistrierung, kein Beweis perfekter Referenzpose.
- Seiten-Ruheansichten: v1 wurde versehentlich pro Kopf eingerahmt; deshalb nicht für kontrollierte Tiefenmessung verwenden. Seit v2 gemeinsame alte+neue Begrenzung für identisches Framing beider Renderings.
- V4 enthält echtes `before-head.png`/`after-head.png`, Ganzkörper vorher/nachher, Front und Profil sowie sechs zusätzliche Kontrollansichten unter `checks/`. Front/Profil/Schrägbilder betrachtet; nicht alle sechs Ganzkörper-Kontrollbilder einzeln visuell abgenommen.

## Frische Prüfungen

- 68 fokussierte Unit-/Integrationstests bestanden, davon 7 neue anatomische Konstruktionsprüfungen. Das sind keine Bildähnlichkeitstests.
- Alle 7 Kopfbesitzer geschlossen, zusammenhängend und mit positivem Volumen. Alle 14 Pivotprüfungen in Ruhe- und Vergleichspose liegen jeweils in Besitzer und Elternteil. Keine getrennten Fur-Patch-Splitter.
- Direkter Datenvergleich: 20 Nicht-Kopf-Teile in Ruhe und Vergleichspose identisch; Kamera und Originalreferenz identisch. Gemeinsame starre Transformation aller Kopfvertices, maximale Rekonstruktionsabweichung `8.881784197001252e-16`.
- Echter statischer Blender→GLB→Blender-Wiederimport: 27 Teile, 2252 Dreiecke, Namen/Eltern/Dreiecksanzahl erhalten, maximaler Weltpunktfehler 0.0. `checks/static-export.json`.
- Projekt-Wahrheitsprüfung erneut bestanden. Deren 8 Bones / 101723 Dreiecke / 4096²-Textur gehören zu den geprüften aktiven Laufzeitressourcen, **nicht** zu diesem Kopfkandidaten.
- Keine Animations-, Minecraft-, Hitbox- oder Performanceprüfung. Export hat bewusst keine Animation. Geschlossene Geometrie und eingebettete Pivots beweisen keine guten Bewegungen.

## Datenbindung

- Unveränderte Schrägreferenz SHA-256: `a41ca1beb0f77d705b14fc0e9336a8267e2eea13a48a7f30f653d9ca613f8712`.
- V4 `after-parts.json`: `40755420e80497cfb78be1615cfd745c5319a2cdb7c11707af02039c261bb37f`.
- V4 `reference-display-pose.glb`: `184c1ee203e1bea5ca632dd21e373ed3f0f33bcfd234cb017a66ea0e93326e57`.
- Quellkopien `anatomy-source.py` und `build-source.py` liegen bei jeder Version. V1–v3 und frühere Kandidaten erhalten. Keine handgemachte Textur ersetzt, kein Commit/Push/Release.

Der Referenzmodellierungs-Skill führte zum Vergleich unveränderter Kameras und vollständiger anatomischer Volumen. Kein Skilltraining und keine zuverlässige automatische 1:1-Rekonstruktion wurden in diesem Durchgang erreicht oder behauptet.
