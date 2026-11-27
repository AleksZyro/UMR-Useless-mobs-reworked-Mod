# UMR Modellierungs- und Renderer-Entscheidung 2026-09-23

Dieses Dokument ist die Arbeitsgrundlage für referenztreue UMR-Kreaturen. Es
trennt Form, Gelenke, Oberfläche, Animation und Laufzeit-Renderer. Keine
Methode wird promoted, bevor die sechs Referenzansichten, die Rig-Prüfung und
ein echter Minecraft-Client bestanden sind.

## Aktueller Befund

Der bisherige v45-Kandidat war kein separat modelliertes Set aus Armen und
Beinen. Die Silhouetten wurden aus Referenzmasken als zusammenhängender
Voxel-Visual-Hull rekonstruiert, danach in Blender remeshed und geglättet. Die
Bone-Owner wurden nachträglich auf die Rig-Hierarchie zurückgeführt. Das erklärt
den Fehler: ein globaler Remesh/Glättungsschritt kennt keine anatomische
Gelenkgrenze. Er macht Flächen runder, kann aber weder ein korrektes Knie noch
einen höheren Schulteransatz erfinden. Die 26 Bones des Zielrigs waren zwar
vorhanden, aber die Geometrie selbst trug die Gelenkabsicht zu schwach.

Die Benutzerkritik ist damit konkret und reproduzierbar:

* zu eckig oder unförmig durch falsch gewählte Querschnitte;
* zu flache beziehungsweise zu harte Übergänge an Brust, Kopf und Pfoten;
* Beine beginnen optisch zu tief und wirken dadurch kurz;
* bewegliche Gliedmassen brauchen getrennte Gelenkabschnitte und echte
  Drehpunkte, nicht nur nachträglich markierte Vertexgruppen;
* die dunkle Stelle unter dem vorderen Kopf ist im Preview auffällig. Der
  v53-Validator meldet dort keinen offenen Rand; die Stelle bleibt trotzdem ein
  Form-/Beleuchtungs-Reviewpunkt und ist nicht als "perfekt" abzuhaken.

## Methodenvergleich

| Methode | Formkontrolle | Beweglichkeit | Oberfläche/UV | Laufzeit | Entscheidung |
|---|---|---|---|---|---|
| Native Cuboids, v2 (261 Cubes) | Sehr direkt, aber blockig; gute Referenz für Masse und Pivot | Sehr gut, jedes Glied separat | Blockbench-UV einfach, aber viele Nähte | Sehr leicht | Als Kontroll- und Pivot-Referenz behalten, nicht als Endform |
| v45 Visual-Hull + Blender Remesh/Smooth | Gute grobe Silhouette, schlechte Gelenk- und Planarkontrolle; globale Glättung verwischt Ebenen | Nach Owner-Restaurierung formal riggbar, visuell aber steif/falsch | UV muss nach dem Remesh neu geprüft werden | 56.258 Vertices/111.428 Dreiecke, für Minecraft unnötig schwer | Abgelehnt als Endmethode; als Fehlerbeispiel archiviert |
| v52 Anatomical-Part-Hybrid | Separate Ellipsoide und Taper-Tubes geben Anatomie und einzelne Ketten; zu rund, erste Pfotenlücke | Sehr gut: Ober-/Unterbein/Pfote haben eigene Bones | One-hot UV/Owner klar, sichtbare Fugen möglich | 1.151 Vertices/2.202 Dreiecke | Nützlicher Gegenkandidat, aber wegen Rundung/Fuge nicht gewählt |
| v53 Profile-Lifted-Bevelled | Verbundene Körperprofile mit planaren, abgeschrägten Querschnitten; Beine reichen in Brust/Haunch hinein | Sehr gut: 26 exakte Bones, getrennte Ketten, überlappende Anschlüsse | One-hot, geschlossene Oberfläche; Textur noch nicht freigegeben | 786 Vertices/1.468 Dreiecke; deutlich kleiner als v45 | Aktuell stärkster isolierter Kandidat, Formreview noch offen |
| v54 Reference-Fitted Limb-Rake | v53-Profile mit engeren Körperstationen, höherem Schulter-/Haunch-Ansatz, geschlossenem Face-Bridge und sichtbarer Bein-Rake | Sehr gut: Oberbein, Unterbein und Pfote bleiben einzeln; Knie-/Schulterrichtung ist sichtbar | One-hot, watertight, Preview-Atlas getrennt | 778 Vertices/1.452 Dreiecke; keine Runtime-Messung | Aktuell bester Formkandidat; sechs Ansichten und Reviewer noch offen |
| v55 Semantic Chest/Muzzle Profiles | Eigene Brust- und Beckenprofilzonen statt einer einzigen Torso-Platte; Schnauze als kontrollierter Loft | Sehr gut; Brust, Hals, Kiefer und jede Bein-Kette besitzen semantische Owner | One-hot und watertight; Preview-Atlas getrennt | 840 Vertices/1.568 Dreiecke; keine Runtime-Messung | Besserer anatomischer Übergang, aber neutrale Ansicht zeigt noch eine Face-Lücke |
| v56 Solid Face/Contour | v55 plus jaw-owned Cheek-Bridge und neck-owned Throat-Transition; gezielter als globales Smoothing | Sehr gut; Cheek/Throat bewegen mit Jaw/Neck, Beine bleiben einzeln | One-hot und watertight; Preview-Atlas getrennt | 908 Vertices/1.696 Dreiecke; keine Runtime-Messung | Aktuell stärkster struktureller Kandidat, optische Reviewer-Freigabe noch offen |
| v57 Rig-Aware Proportion Pass | v56-Topologie bleibt erhalten; Kopf/Jaw werden um Pivots verkleinert, Brust/Hüfte und Beinsegmente kontrolliert verbreitert | Sehr gut: Pivots und Owner bleiben exakt, jede Kette bleibt einzeln beweglich | One-hot und watertight; Runtime-Atlas nur als UV-Probe | 908 Vertices/1.696 Dreiecke; keine Runtime-Messung | Aktuell bester Proportionskandidat; Formreview und echte Clientpose noch offen |
| v58 Smoothed-Hull + Limb-Owner | v40-Kontur bleibt deutlich organischer als v57; Beine werden räumlich hoch in Brust/Hüfte zugeordnet | Neutral vier eigene Leg-Owner; Offline-FK öffnet jedoch Schulter-/Hüftnähte | One-hot und watertight; Atlas-UV sichtbar falsch gestreift | 52.368 Vertices/101.316 Dreiecke; für Runtime zu schwer | Als Form-/Owner-Probe behalten, riggbar nur mit Deformationsfeld oder Überlapp-Cuffs |
| v59 Subdivision nach Owner-Split | Testet Catmull-Clark auf v58 | Verworfen: 5.906 Rand-/Nichtmannigfaltigkeitskanten nach Owner-/UV-Seams | Fail-closed | 307.364 Vertices/607.896 Dreiecke | Abgelehnt als Topologie-Methode; Fehlerursache dokumentiert |
| v60 Subdivision vor Owner-Split, Vertex-Owner | Glättet die verbundene v39-Hülle, danach räumliche Owners | Verworfen: einzelne Dreiecke kreuzen starre Owner | One-hot-Gate blockiert | 303.950 Vertices/607.896 Dreiecke | Abgelehnt; Owner muss pro Dreieck und nicht pro Vertex gesetzt werden |
| v61 Subdivision vor Owner-Split, Triangle-Owner | Gleiche verbundene Hülle, Owner-Grenzen erst nach Subdivision; visuell praktisch wie v58 | One-hot, watertight, vier Leg-Owner; kein seam-sicherer FK-Nachweis | UV/Material weiter offen | 307.176 Vertices/607.896 Dreiecke; rund 6x v58 | Technisch gültige Gegenprobe, aber kein Formgewinn pro Polygon; nicht als Basis wählen |
| v62 Seam-safe Continuous Position Field | v40 verbundene Hülle bleibt geschlossen; Bein-/Schwanzbewegung wird als kontinuierliches Positionsfeld berechnet | Keine harte Owner-Rotation; vier unabhängige Phasen ohne gemessene Grenzabweichung (`0.0`) | UV/Material und Face-Contour weiter offen | 51.075 Vertices/101.316 Dreiecke; reale Clientmessung offen | Beste Bewegungsrichtung für eine verbundene Fläche; nur Renderer-/Deformationsprobe, nicht Formfreigabe |
| v63 Sectioned Shell + High Cuffs | Mehrere gemessene Körperstationen, 16-Punkt-Flachbevels und separate Schulter-/Hüft-Cuffs; kein globales Remesh | 26 Bones, Ober-/Unterbein/Pfote separat; harte Extrempose öffnet weiterhin, Positionsfeld bleibt nötig | UV/Material und Gesichtskontur offen | 2.236 Vertices/4.352 Dreiecke; watertight und one-hot | Bisher beste kleine Form-/Beinansatz-Gegenprobe; noch keine Reviewer- oder Clientfreigabe |
| v64 Component-local Bevel | v63-Komponenten einzeln angle-limited gebevelt und trianguliert; keine globale Subdivision und keine Owner-Neuzuordnung | Alle 26 Owner bleiben getrennt; Positionsfeld misst weiterhin `boundary_invariance_max_delta=0.0`, harte FK bleibt Diagnose | UV/Material offen; Bevel verbessert Kanten, darf aber keine Gelenkfuge verdecken | 8.086 Vertices/16.052 Dreiecke; watertight und one-hot | Beste glatte Gegenprobe bisher; Formreview und Performance müssen entscheiden, ob der Polygonpreis gerechtfertigt ist |
| v65 Anatomical Mantle + Bevel | v63 plus semantische Brust-, Kehl- und Hinterhand-Mantles an den flachen Übergängen; danach derselbe lokale Bevel | 26 Bones, separate Bein-Ketten; Feld bleibt seam-sicher (`0.0`), harte FK ist weiterhin nur Diagnose | UV/Material offen | 8.976 Vertices/17.820 Dreiecke; watertight und one-hot | Beste Übergangs-Gegenprobe; muss gegen v64 in der Referenzreview gewinnen, bevor sie weitergeht |
| v66 V13 Pivot-Remap | Stärkere feline v13-Silhouette, aber jede Owner-Partie separat auf aktuelle Pivots verschoben | Formal one-hot/watertight, Sichtprüfung zeigt jedoch grosse Körper-/Bein-/Schwanzspalten | UV nur übernommen, Oberfläche offen | 4.794 Vertices/1.598 Dreiecke; validator pass, Form fail | Abgelehnt: per-Owner-Pivot-Translation verletzt die zusammenhängende Quell-Silhouette |
| v67 V13 Global-Frame | v13 wird als zusammenhängende Positionen einmal global in den aktuellen Runtime-Rahmen gespiegelt/skaliert | Neutral zusammenhängend, Beine reichen bis zum Boden; Torso bleibt überwiegend auf `spine_mid` | UV diagnostisch, Oberfläche offen | 4.794 Vertices/1.598 Dreiecke; watertight und one-hot | Gültige Silhouetten-Gegenprobe; als Rig-Basis noch unvollständig segmentiert |
| v68 v67 Component-Bevel | v67 plus lokale angle-limited Bevel-Operation pro Owner | Keine neue Geometrie erzeugt; Rig unverändert | UV diagnostisch, Oberfläche offen | 4.794 Vertices/1.598 Dreiecke; watertight und one-hot | Kein messbarer Formgewinn; Bevel war auf dieser triangulierten Quelle ein No-op |
| v69 Global-Hybrid-Overlay | v67-Silhouette plus v65-Pelvis/Chest/Neck als zusätzliche Mantle-Flächen | 26 Owner belegt, aber sichtbare Doppel-/Overlay-Platten an Schulter und Hüfte | UV diagnostisch, Oberfläche offen | 6.754 Vertices/5.666 Dreiecke; watertight und one-hot | Abgelehnt: Overlay statt echter Rumpf-Komponentenauswahl verschlechtert die Form |
| v70 Segmented-Torso/Feline-Limbs | v65-Rumpf vollständig ausgewählt, v67 liefert nur Gesicht, vier hohe Bein-Ketten und Schwanz; keine doppelte Rumpfschale | Alle 26 Bones mit sinnvollen Flächen; neutraler FK formal möglich, harte FK bleibt wegen starrer Überlappungen Diagnose | UV diagnostisch, Oberfläche offen | 6.980 Vertices/6.574 Dreiecke; watertight und one-hot | Aktuell beste isolierte Form-/Rig-Basis; noch nicht freigegeben |
| v71 Component-Subdivision | v70 mit Catmull-Clark Level 1 je geschlossener Komponente | Fail-closed: 8.820 Rand-/Nichtmannigfaltigkeitskanten nach Export | UV neu diagnostisch projiziert; Oberfläche gesperrt | 25.620 Vertices/39.444 Dreiecke; watertight-Gate fail | Abgelehnt: lokale Glättung darf keine offenen Kanten erzeugen |
| v72 Runtime-Axis-Correction | v70 bleibt die Formbasis; Kopf/Jaw/Ohren und vier komplette Bein-Ketten werden nur im Minecraft-Y-Rahmen gespiegelt, Torso und Schwanz bleiben unverändert | Alle 26 Bones bleiben one-hot; die gespiegelten Pivots liegen im selben Frame; echter 1.20.1-Client zeigt aufrechte Kette und Bodenlage | Exact-Atlas unverändert kopiert; Oberfläche und Markings noch offen | 6.980 Vertices/6.574 Dreiecke; watertight, one-hot; 42 Client-Captures | Technischer Fortschritt und aktuelle Review-Basis; noch keine 1:1-Formfreigabe |
| v73 v57 Runtime-Axis-Correction | Unabhängige v57-Profilfamilie mit flacherem, kleinerem Rumpf; nur Kopf, Jaw, Ohren und vier Bein-Ketten werden in den Runtime-Y-Rahmen gespiegelt | 26 Bones, one-hot und getrennte Ketten; neutraler Blender-Sixview ist aufrecht | Exact-Atlas kopiert, aber die alte Profil-UV-Projektion zeigt sichtbare Atlas-Verzerrung | 908 Vertices/1.696 Dreiecke; watertight, one-hot; Clientlauf noch nicht als Basis gewählt | Als Silhouetten-/Kostenvergleich behalten; Surface-Gate blockiert Endfreigabe |
| v74 Flacher Torso + v72 Gelenke | v73-Rumpf/Schwanz wird komponentenweise mit v72-Kopf, Jaw, Ohren und den vier korrigierten Drei-Glied-Ketten kombiniert; keine globale Glättung | 26 Bones, one-hot; echter 1.20.1-Client liefert 42 Captures, Bodenlage und sichtbare Ketten | Exact-Atlas kopiert; v73-Torso-UVs zeigen noch sichtbare Verzerrung, Surface-Gate offen | 4.510 Vertices/1.990 Dreiecke; statisch validiert, Client-Gate bestanden | Bester flacher/artikulierter Vergleichskandidat; noch nicht promoten, UV/Formreview/Performance offen |
| v75 Flacher Torso + lange Face-Kontur | v73-Rumpf/Schwanz, v56-Kopf/Jaw/Ohren mit gemeinsamer Y-Spiegelung und v72-Beine; bewusst anderer Owner-Hybrid | 26 Bones, one-hot; echter 1.20.1-Client: 42 Posen/Captures, aufrecht und Ground-Settle | Exact-Atlas kopiert; Kopf verbessert die Kontur, UV-Verzerrung bleibt sichtbar | 2.484 Vertices/1.696 Dreiecke; Client-Gate bestanden | Lange geschlossene Schnauze als Formgewinn bestätigt; Oberfläche und Formreview offen |
| v76 Chamfered Flat Torso | v75-Kopf/Schwanz/Beine bleiben; Brust, Rücken, Becken und Hals werden als vier flache, kontrolliert abgeschrägte Prismen neu erzeugt | 26 Bones, one-hot; echter 1.20.1-Client: 42 Posen/Captures, aufrecht und Ground-Settle | Deterministische Diagnose-UV; Exact-Atlas weiterhin sichtbar verzerrt, daher kein Surface-Pass | 2.434 Vertices/1.600 Dreiecke; statisch validiert, Client-Gate bestanden | Beste aktuelle Geometrie-Gegenprobe gegen Profil-Eckigkeit; vorläufige Review-Basis, nicht promoten |
| v77 Vanilla-UV-Oberflächenprobe | v76-Positionen bleiben; jedes Dreieck wird an UV-Nähten gesplittet und in die lokal vorhandenen Vanilla-64×32-Ocelot-Rechtecke projiziert | 26 Bones, one-hot; echter 1.20.1-Client: 42 Posen/Captures, aufrecht und Ground-Settle | Historische Exact-Atlas-Streifen verschwinden; native Vanilla-Textur ist sichtbar, aber Projektion ist noch grob und braucht menschliche Freigabe | 4.800 Vertices/1.600 Dreiecke; statisch validiert, Client-Gate bestanden | Beste aktuelle Surface-Gegenprobe; noch kein finaler 1:1- oder Releaseentscheid |
| v78 Dichteres Beveled-Face | v65-Anatomical-Mantle liefert Kopf/Jaw/Ohren; v76 liefert Chamfer-Rumpf, Schwanz und Bein-Ketten; v77-UV wird wiederholt | 26 Bones, one-hot; echter 1.20.1-Client: 42 Posen/Captures, aufrecht und Ground-Settle | Vanilla-UV-Streifen bleiben reduziert; Face ist dichter, aber der grössere Kopf ist im Referenzvergleich noch nicht klar besser | 14.484 Vertices/4.828 Dreiecke; statisch validiert, Client-Gate bestanden | Als dichter Kopf-Gegenkandidat behalten; v77 bleibt wegen Proportion/Kosten vorläufige Review-Basis |
| v79 Longitudinal kalibriert | v77 bleibt geometrisch/texturell identisch; Positionen und alle Bone-Pivots werden nur auf Runtime-Z um 1,25 skaliert | 26 Bones, one-hot; echter 1.20.1-Client: 42 Posen/Captures, aufrecht und Ground-Settle | Vanilla-UV bleibt erhalten; Side-Ratio verbessert sich messbar von ca. 2,11 auf 2,62 gegenüber Referenz ca. 2,67 | 4.800 Vertices/1.600 Dreiecke; keine zusätzliche Geometriekosten | Beste aktuelle Proportionsbasis; endgültige Form-/Surface-Freigabe und FPS-Gate bleiben offen |
| v80 Face-aware Vanilla-UV | v79-Positionen, Pivots und Dreiecke bleiben unverändert; nur die UV-Fläche wird je dominantem Dreiecksface (north/south/east/west/up/down) aus dem lokalen Vanilla-Atlas gewählt | 26 Bones und one-hot unverändert; Clientlauf für die Surface-Änderung noch ausstehend | Kopf nutzt die echte 5×4-Frontfläche, sodass die Augen horizontal getrennt erscheinen; Körper-/Limb-Seams bleiben Review-Gate | 4.800 Vertices/1.600 Dreiecke; keine Form- oder Polygonkosten | Beste isolierte Surface-Korrektur; nicht als Form- oder Runtime-Freigabe werten |
| v81 Flattened Profile + v80-UV | Torso/Hals Y=0,80 und Kopf/Jaw/Ohren Y=0,85 um anatomische Mittelpunkte; Schwanz erhält eine begrenzte Y/Z-Levelkorrektur; Pfoten und getrennte Leg-Chains bleiben erhalten | 26 Bones, one-hot; Pivots erhalten die gleiche Owner-Korrektur, echter Clientlauf noch ausstehend | v80-Face-UV bleibt unverändert; Form- und Surface-Gates bleiben getrennt | 4.800 Vertices/1.600 Dreiecke; keine zusätzlichen Dreiecke | Aktuelle Reviewer-Basis; noch blockiert durch Formentscheidung, Client-/Animations- und 1/16/64-Performance-Gates |
| v82 Profil kalibriert | v81-Form mit schwächerer Y-Abflachung (Torso 0,90, Kopf 0,92) und begrenzterer Schwanz-Levelkorrektur; sechs-Face-UV aus v80 | 26 Bones, one-hot; Pivot-Korrektur bleibt owner-konsistent | Side-Ratio 2,677 und Front-Ratio 0,502 in der neutralen Maske; horizontale Augen bleiben sichtbar, Körper-Seams noch offen | 4.800 Vertices/1.600 Dreiecke | Beste reine Form-/UV-Basis vor dem Frontbreiten-Test; Client-/Surface-/Performance-Gates offen |
| v83 Kontinuierliche Familien-UV | v82-Geometrie bleibt unverändert; Body-, Vorderbein-, Hinterbein- und Schwanzfamilien teilen sich UV-Bounds | Rig unverändert | Grossflächige horizontale Atlasbänder; sichtbarer Surface-Rückschritt | 4.800 Vertices/1.600 Dreiecke | Abgelehnt: gemeinsame Familien-Bounds verschlechtern Markings |
| v84 Vollständiger X-Seiten-Tausch | v83-Geometrie; alle X-facing Flächen werden auf die gegenüberliegende Atlas-Seite getauscht | Rig unverändert | Spots verschwinden in der Seitenansicht; keine Referenztreue | 4.800 Vertices/1.600 Dreiecke | Abgelehnt: globaler Seiten-Tausch ist zu grob |
| v85 Lokaler X-Seiten-Tausch | v82-Geometrie; nur X-facing Dreiecke wechseln lokal die Vanilla-Face-Region, Owner-Bounds bleiben erhalten | 26 Bones, one-hot; unverändert | Mehr dunkle/braune Markings als v82, aber weiterhin einzelne Streifen; isolierte Surface-A/B-Gegenprobe | 4.800 Vertices/1.600 Dreiecke | Als Surface-Basis für v87 behalten; noch keine Freigabe |
| v86 Frontbreite kalibriert | v82-Geometrie; jede Vertexposition und jeder Bone-Pivot wird nur auf Runtime-X mit 0,85 skaliert | 26 Bones, one-hot; Side-Rig und UV bleiben unverändert | Front-Ratio 0,428 statt v82 0,502; Side-Ratio bleibt 2,677 | 4.800 Vertices/1.600 Dreiecke; keine Zusatzkosten | Beste isolierte Breitenkorrektur; Surface-Variante v85 separat zu bewerten |
| v87 Frontbreite + lokale Surface-A/B | v85s lokale X-facing-UV-Auswahl wird mit v86s X=0,85-Kalibrierung kombiniert; keine neue Geometriequelle | 26 Bones, one-hot; echter Forge-Clientlauf: 42 Captures/42 Pose-Dateien, aufrecht, Ground-Settle und Cleanup | Side 2,677, Front 0,428; Augen horizontal, mehr lokale Spots als v82, Streifen/Rear-Ratio bleiben Review-Punkte | 4.800 Vertices/1.600 Dreiecke; keine Zusatzkosten | Aktuelle isolierte Reviewer-Basis; Promotion bleibt bis Form-, UV- und 1/16/64-Gates blockiert |
| v88 Kontinuierliches Profil + Kalibrierung | v75s zusammenhängender Profil-Rumpf und lange Schnauze; zusätzlich Z=1,25, Y-Profilkorrektur, X=0,85 und v85 lokale Face-UV | 26 Bones, one-hot; echter Forge-Clientlauf `native-v88-zcalibrated-client-20260924`: 42 Captures/42 Pose-Dateien, Ground-Settle und Cleanup | Aussenratio unverändert 2,677/0,428; neutrale Kontur wirkt im Rumpf kontinuierlicher, Surface zeigt aber stärker wiederholte Streifen; 1.696 Dreiecke statt 1.600 | 5.088 Vertices/1.696 Dreiecke; +96 Vertices/+96 Dreiecke gegenüber v87, ohne Subdivision | Als Form-Gegenkandidat behalten; v87 bleibt wegen günstigerer Kosten und erkennbarerer Markings aktuelle Surface-Basis |
| v89 Rotierte Vanilla-Body-UV | v87-Geometrie und Rig bleiben byteweise unverändert; nur die vier um X gedrehten Körper-Owner `chest`, `spine_mid`, `pelvis`, `neck` erhalten eine achsenbewusste Y/Z→Atlas-U/V-Projektion | 26 Bones, one-hot; echter Forge-Clientlauf `native-v89-client-20260924`: 42 Captures/42 Pose-Dateien, Ground-Settle, Gegen-/Rückansicht und Cleanup | Side 2,677, Front 0,428; die Körperseite verliert durchgehende horizontale Atlasbänder und liest mehr lokale Spots, während die horizontale Augenabbildung bleibt; 432 UV-Loops geändert | 4.800 Vertices/1.600 Dreiecke; positions-/riggleich zu v87, keine Zusatzkosten | Aktuelle Surface-Reviewer-Basis; v87 bleibt Geometrie-Kontrolle, v88 Form-Gegenkandidat; Promotion bleibt bis Sechsansicht, Form, Deformation und 1/16/64-Gates blockiert |
| v90 Kontinuierliches Profil + rotierte Body-UV | v88s zusammenhängender Profil-Rumpf, lange Schnauze, Z=1,25, Y-Profil- und X=0,85-Kalibrierung; zusätzlich v89s Y/Z→U/V für die um X gedrehten Body-Owner | 26 Bones, one-hot; echter Forge-Clientlauf `native-v90-client-20260924`: 42 Captures/42 Pose-Dateien, Ground-Settle, Gegen-/Rückansicht und Cleanup | Side 2,677, Front 0,428; der Mittelrumpf bleibt kontinuierlicher, die v88-Streifen werden durch lokale Body-Spots ersetzt; 588 UV-Loops geändert | 5.088 Vertices/1.696 Dreiecke; +96 Vertices/+96 Dreiecke gegenüber v87/v89, ohne Subdivision | Aktueller Form-/Surface-Gegenkandidat; v89 bleibt der günstigere Surface-Kontrollkandidat, Promotion bleibt bis menschlichem Sechsansicht-/Deformations-/1/16/64-Gate blockiert |
| v91 High-Limb-Span | v90-Geometrie; nur die vier proximalen Leg-Owner werden um ihr unteres Hinge-Y 1,10× nach oben gestreckt; unteres Ende, Pivots und Pfoten bleiben | 26 Bones, one-hot; keine Pivotänderung; nur Sixview-A/B, kein Clientlauf, weil der Formeffekt seitlich weitgehend verdeckt bleibt | UV über der veränderten Leg-Fläche neu projiziert; Side-Ratio bleibt 2,677, Front-Ratio 0,428 | 5.088 Vertices/1.696 Dreiecke; keine Zusatzkosten | Als verworfene reine Vertikalvariante dokumentiert: kein ausreichender sichtbarer Gewinn gegenüber v90 |
| v92 High-Cuff-Flare | v90 plus 1,10× proximale Streckung und seitliches Ausfächern des oberen Cuff-Endes um 0,35; das untere Gelenkende bleibt auf v90 | 26 Bones, one-hot; echter Forge-Clientlauf `native-v92-client-20260924`: 42 Captures/42 Pose-Dateien, Ground-Settle, Gegen-/Rückansicht und Cleanup | Aussenratio bleibt 2,677/0,428; in der Gegen-Seitenansicht wird der Schulter-/Hüftansatz sichtbar höher/breiter, ohne Pfotenverschiebung; Cuff-Naht bleibt Review-Punkt | 5.088 Vertices/1.696 Dreiecke; keine Zusatzkosten | Aktueller Limb-/Form-Gegenkandidat; v90 bleibt der sauberere Kontur-/Surface-Vergleich, bis Cuff-Deformation und menschlicher Sechsansicht-Review entscheiden |
| v93 Beveled-Torso-Hybrid | Nur Brust, Mittelrücken, Becken und Hals aus der lokalen v64-Bevel-Schale, auf v92-Owner-Bounds normalisiert; Kopf, Schwanz und High-Cuff-Beine unverändert | 26 Bones/Pivots und one-hot unverändert; keine Clientfreigabe, weil die neutrale A/B-Silhouette keinen materialen Konturgewinn zeigt | UV neu über v92-Bounds projiziert; keine Surface-Freigabe | 14.040 Vertices/4.680 Dreiecke; deutlich teurer als v92 | Verworfen: zusätzliche Körperdichte verändert die sichtbare Aussenkontur praktisch nicht; nicht promoten |
| v94 Faceted-Face-Hybrid | Nur Kopf, Jaw und Ohren aus der lokalen v13-Gesichtsrepräsentation, in die v92-Owner-Bounds remappt; Körper, Schwanz und High-Cuff-Beine unverändert | 26 Bones/Pivots und one-hot unverändert; der neutrale Clay-Render zeigt eine abgetrennte Muzzle-/Gesichtsinsel | UV neu projiziert; Surface-/Client-Gate nicht eröffnet | 5.970 Vertices/1.990 Dreiecke | Verworfen: Owner-Remapping ohne gemeinsame Anschlussflächen erzeugt sichtbare Disconnected Geometry; keine Runtime-Änderung |
| v95 Faceted-Head-Taper | v92-Topologie; nur Kopf/Jaw werden innerhalb der bestehenden Owner-Querschnitte analytisch zur Krone/Wange verjüngt, Anschlussflächen bleiben fix | 26 Bones/Pivots, one-hot, Bein-Cuffs und Bodenlage unverändert; statischer UMSKIN1-Check bestanden | Neu projizierte Face-UV; die sechs Ansichten zeigen keinen materialen Seiten-/Frontgewinn | 5.088 Vertices/1.696 Dreiecke; keine Zusatzkosten | Nicht bevorzugt: zu kleine Projektionänderung; v92 bleibt der Form-/Limb-Gegenkandidat |
| v96 Profil-Shell-Body-Hybrid | Die frühere lokale v63-Multi-Station-Flat-Bevel-Schale ersetzt nur Brust, Mittelrücken, Becken und Hals, normiert auf v92-Owner-Bounds; Kopf, Schwanz und High-Cuff-Beine bleiben v92 | 26 Bones/Pivots und one-hot unverändert; echter Forge-Lauf `native-v96-client-20260924-retry` besteht mit 44 PNGs/42 Pose-Dateien, Ground-Settle, Walk-/Attack-/Scratch- und Cleanup-Nachweis | Sixview zeigt eine sichtbar kontinuierlichere, flachere Rumpfober-/Unterkontur; UV bleibt offen, weil der Client die Surface nicht freigibt | 7.104 Vertices/2.368 Dreiecke; +40% Geometrie gegenüber v92 | Aktueller Form-Nachfolger für Reviewer- und Performance-Gate; noch nicht promotet |
| v97 Profil-Shell-Lowpoly | Gleiche lokale v63-Profilidee wie v96, aber auf acht flache Ringpunkte für Mittelrücken und Hals reduziert; Brust, Becken, Kopf, Schwanz und High-Cuff-Beine bleiben die geschlossene v92-Basis | 26 Bones/Pivots, one-hot und Bodenlage unverändert; echter Forge-Lauf `native-v97-client-20260924` besteht mit 44 PNGs/42 Pose-Dateien, Ground-Settle, Walk-/Attack-/Scratch-/Death- und Cleanup-Nachweis | Sixview ist seitlich näher an v96 und sichtbar kontinuierlicher als v92; Front/Rückseite bleiben byteweise v92; Textur-/Nahtprüfung und menschliche Formfreigabe offen | 5.184 Vertices/1.728 Dreiecke; nur +32 Vertices/+32 Dreiecke gegenüber v92 | Schlanker Form-/Performance-Gegenkandidat; v97 bleibt bis Form-, Surface- und Reviewer-Gate isoliert |
| v98 Profil-Shell-Lowpoly-Fullbody | Acht-Punkt-Schale auf Brust, Mittelrücken, Becken und Hals ausgedehnt; v92 liefert Kopf, Schwanz und High-Cuff-Beine | 26 Bones/Pivots und one-hot unverändert; nur Offline-/Blender-Sechsview, kein Clientlauf nötig, weil die neutrale Front-/Rückansicht harte Platten statt anatomischer Übergänge zeigt | Front/Rückseite werden zwar flacher, aber die Body-Owner-Nähte und grossen Platten verschlechtern die Formlesbarkeit | 5.376 Vertices/1.792 Dreiecke | Verworfen: die Vollkörper-Schale ist keine Verbesserung; keine Runtime-Änderung |
| v99 Seam-Safe-Cuff-Hybrid | v97s flacher Spine-/Neck-Rumpf mit nativen v63-Schulter-/Hüft-Cuffs; v92-Kopf, Schwanz und Unterbein-Ketten bleiben unverändert | 26 Bones/Pivots und one-hot unverändert; die getrennten Cuffs bleiben beweglich, aber die Offline-Ansicht zeigt noch zu grosse seitliche Platten | Hoher Ansatz ist sichtbar, die Cuff-Kontur bleibt jedoch als harte Fremdplatte lesbar; Surface/Client-Gate nicht eröffnet | 6.336 Vertices/2.112 Dreiecke | Verworfen als Formlösung; v99 bleibt nur als Methodenvergleich archiviert |
| v100 Tapered-Cuff-Hybrid | v97s acht-Punkt-Schale plus v63-Cuffs mit lokaler x-Skalierung 0,80 und longitudinaler Taperung 0,52→0,82 vom Gelenk zum proximalen Ansatz | 26 Bones/Pivots, one-hot und Bodenlage unverändert; echter Forge-Lauf `native-v100-client-20260924-retry` mit 42 PNGs/42 Pose-Dateien, Ground-Settle, Walk/Attack/Scratch/Death, Cleanup und Hash-Restore | Cuffs sind sichtbar schmaler als v99 und die Beine reichen hoch; sechs Ansichten, Naht-/Surface-Review und menschliche 1:1-Entscheidung bleiben offen | 6.336 Vertices/2.112 Dreiecke; sichtbare Messung 172.590/74.307/47.680 FPS bei 1/16/64 | Aktueller schlanker Form-/Performance-Gegenkandidat; noch nicht promotet |
| v101 Front-Tapered-Shell | v100 mit vertikalem x-Taper nur in Mittelrücken/Hals; Anschlussflächen, Cuffs und übrige Besitzer unverändert | 26 Bones/Pivots und one-hot unverändert; nur Offline-Sechsview, weil die Frontsilhouette praktisch unverändert blieb | Keine sichtbare Verbesserung gegenüber v100; keine neue Surface-/Clientfreigabe | 6.336 Vertices/2.112 Dreiecke | Als negative A/B-Probe archiviert; nicht bevorzugt |
| v102 Front-Cuff-Taper | v101 plus zusätzlicher 0,64→1,0-x-Taper von Cuff-Gelenk zu proximalem Ansatz | 26 Bones/Pivots und one-hot unverändert; nur Offline-Sechsview, da die Front weiterhin vom breiten Kopf-/Kieferblock dominiert wird | Cuff-Wurzel wird lokal dünner, die Gesamtfront gewinnt aber nicht messbar | 6.336 Vertices/2.112 Dreiecke | Als negative A/B-Probe archiviert; keine Runtime- oder Clientfreigabe |
| v103 Head-Jaw-Front-Taper | v102 mit 0,72→1,0 (Kopf) und 0,68→1,0 (Kiefer) bottom-to-top x-Taper | 26 Bones/Pivots und one-hot unverändert; nur Offline-Sechsview, Frontgewinn klein und Rumpfblock bleibt offen | Schnauze/Kiefer vorne etwas sauberer, aber kein ausreichender Gesamtgewinn | 6.336 Vertices/2.112 Dreiecke | Nicht bevorzugt; diente als kontrollierte Brücke zur neuen Loft-Methode |
| v104 Authored-Loft-Hybrid | Lokale section/loft/profile-Konstruktion aus dem alten nativen Formstudium, in den aktuellen UMSKIN1-Rahmen transformiert; Rumpf aus verbundenen Querschnitten, jede Gliedmasse als eigenes Profil, fünf Tail-Owner | 26 Bones/Pivots unverändert, one-hot; echter Forge-Lauf `native-v104-client-20260924-retry` mit 42 Pose-Dateien/44 PNGs, Ground-Settle, Gegen-/Rückansicht, Walk/Pounce/Scratch/Attack/Hurt/Death, Cleanup und Hash-Restore | Rumpf-, Schulter- und Hüftkontur sind sichtbar zusammenhängender; Beine reichen höher und bleiben einzeln beweglich. Textur-/Naht- und menschliche Formfreigabe bleiben offen | 3.768 Vertices/1.256 Dreiecke; 171.677/83.318/58.417 FPS bei 1/16/64 | Aktueller nativer Form-/Performance-Kandidat; Promotion fail-closed bis Reviewer-Entscheid |
| v105 Authored-Loft + Rotated-Body-UV | v104-Geometrie, Positionen, Owner und Pivots unverändert; nur X-facing Loops der vier Rumpf-Owner über Y/Z→Atlas projiziert | 26 Bones, one-hot und unabhängige Ketten unverändert; echter Forge-Lauf `native-v105-client-20260924-retry` mit 42 Pose-Dateien/44 PNGs, Ground-Settle, Walk/Pounce/Scratch/Attack/Hurt/Death, Cleanup und Hash-Restore | Horizontale Rumpfbänder werden in lokale Flecken zerlegt; A/B-Gewinn ist im Offline- und Clientbild sichtbar. Naht-/Marking- und menschliche Formfreigabe bleiben offen | 3.768 Vertices/1.256 Dreiecke; Bestätigungsbenchmark 206.165/125.592/65.143 FPS bei 1/16/64 (erster Lauf als Umwelt-Ausreisser archiviert) | Aktueller Form+Surface-Kandidat; noch nicht promotet |
| v106 Balanced-Torso-Owner + v105-UV | v104/v105-Positionen und Topologie unverändert; 85 Körperdreiecke werden longitudinal auf 54 Pelvis/32 Spine-Mid/54 Chest verteilt, statt Spine-Mid mit nur 4 Dreiecken zu belassen | 26 Bones/Pivots und one-hot; echter Forge-Lauf mit 42 framegebundenen Posen, max. Matrixfehler 2.615e-7; sichtbare Neutralform bleibt v105-identisch | v105-UVs byteweise beibehalten, damit die Oberflächen-A/B nicht durch die Rig-Korrektur zurückfällt | 3.768 Vertices/1.256 Dreiecke; Bestätigung 194.987/92.520/69.450 FPS bei 1/16/64, erster Lauf 112.182/84.256/34.986 als Umwelt-Ausreisser archiviert | Aktueller Rig-/Surface-Kandidat; Formreview und Promotion weiterhin blockiert |
| v107 Front-Width-Loft | v106 mit lateraler Skalierung 0,88 für Rumpf/Hals, 0,90 für Kopf/Ohren und 0,94 für obere Gliedmassen; Seite und Bodenlage bleiben gleich | Nur Offline-Sechsview; keine neue Clientprüfung, weil die Frontmaske zu schmal wird | Objektive Gesamtmaskenratio ca. 0,366 gegenüber Referenz ca. 0,426 und v106 ca. 0,389; nähert sich der früher verworfenen „zu dünn“-Form | 3.768 Vertices/1.256 Dreiecke; kein Performance-Gate eröffnet | Als negative Frontbreiten-A/B verworfen; Runtime und v106 unverändert |
| v108 Articulated-Rest-Profile | v106-Rumpf ab flacher Rückenstation um 1,12 tiefer; Vorder-/Hinterbein-Ober- und Untersegmente erhalten entgegengesetzte longitudinale Restwinkel, Pfoten bleiben auf der Bodenhöhe | 26 Bones/Pivots und one-hot unverändert; echter Forge-Lauf `native-v108-client-20260925` mit 42 Pose-/Visual-Samples, max. Matrixfehler 2,673e-7; Cleanup/Hash-Restore bestätigt | Seitenprofil näher an Referenz: tieferer flacher Rumpf und sichtbare Rück-/Vorwärts-Knickung; Schulter-/Frontbreite bleibt zu schmal für Freigabe | 3.768 Vertices/1.256 Dreiecke; Bestätigung 147.273/69.578/40.478 FPS bei 1/16/64, erster 64er-Lauf als Ausreisser archiviert | Bester aktueller Form-/Rig-Gegenkandidat, aber `form_review=pending`, nicht promotet |
| v109 Articulated-Rest + v106-UV-Retention | v108-Positionen und Topologie byteweise beibehalten; nur 2.577 UV-Loops aus v106 wiederhergestellt, um die v108-Atlasstreifen zu entfernen | 26 Bones/Pivots und one-hot unverändert; echter Forge-Lauf `native-v109-client-20260925` mit 42 Pose-/Visual-Samples, max. Matrixfehler 2,318e-7; Cleanup/Hash-Restore bestätigt | Gleiche verbesserte Rumpf-/Bein-Silhouette wie v108, aber wieder fleckige statt vertikal gebänderter Körperoberfläche; Front-/Schulterbreite bleibt offen | 3.768 Vertices/1.256 Dreiecke; 258.608/136.454/67.764 FPS bei 1/16/64 | Aktueller bester Surface-/Form-Gegenkandidat; `form_review=pending`, Runtime unverändert |
| v110 Global-Front-Width-Rest | v109 mit gleichmässiger lateraler Skalierung der Rumpf-/Kopf-/Gliedmassenfamilien (1,10/1,08/1,06/1,04); Seite, UVs und Bodenlage unverändert | Nur Offline-Sechsview; keine Clientprüfung, da die Brust-/Rumpfbreite als gleichmässiger Block liest | Frontmaskenratio 0,4241 nähert sich Referenz 0,4262, aber ohne anatomische Stationsdifferenzierung | 3.768 Vertices/1.256 Dreiecke; kein Performance-Gate | Zwischenprobe archiviert; v111 ersetzt sie methodisch |
| v111 Shoulder-Waist-Width-Rest | v109 mit stationsbezogener lateraler Skalierung: Chest 1,12, Pelvis 1,08, Spine-Mid 1,05, Neck/Head 1,08, Limbs 1,04–1,06; Seitenprofil/UVs unverändert | 26 Bones/Pivots und one-hot; echter Forge-Lauf `native-v111-client-20260925` mit 42 Samples, max. Matrixfehler 2,133e-7; Cleanup/Hash-Restore bestätigt | Frontmaskenratio 0,4280 gegenüber Referenz 0,4262; Schulter/Hüfte breiter, Mittelrücken weniger slab-artig; menschliche 1:1-Freigabe bleibt offen | 3.768 Vertices/1.256 Dreiecke; 240.866/156.486/73.610 FPS bei 1/16/64 | Bester aktueller Form-/Surface-Gegenkandidat; `form_review=pending`, nicht promotet |
| v112 Profiled-Head/Muzzle-Rest | v111 bleibt vollständig erhalten; nur die vorhandenen `head`-/`jaw`-Vertices erhalten eine depth-weighted x/y-Taperung, die halsseitige Anschlussfläche bleibt fixiert | 26 Bones/Pivots, one-hot und unabhängige Beine unverändert; UMSKIN1-Inspector besteht mit 3.768 Vertices/1.256 Dreiecken; echter Forge-Lauf liefert 42 Captures/42 Posen, max. Matrixfehler 2,383e-7 | Frontmaskenratio bleibt absichtlich 0,4280; Seiten-A/B zeigt eine kleine lokale Verjüngung der vorderen Schädel-/Muzzle-Kontur, ohne neue Gesichtsinsel; die Client-Seitenaufnahme bleibt geschlossen | 3.768 Vertices/1.256 Dreiecke; 250,638/139,537/72,035 FPS bei 1/16/64 | Isolierter nächster Review-Kandidat; `form_review=pending`, Runtime unverändert |
| v113 High-Leg-Root-Rest | v112 bleibt vollständig erhalten; nur proximale Punkte der vier `front_upper`-/`hind_thigh`-Owner werden bis 0,75–0,85 Pixel höher in die bestehende Schulter-/Hüftüberlappung gezogen, distal/Pfoten bleiben fixiert | 26 Bones/Pivots, one-hot und 1.256 Dreiecke unverändert; echter Forge-Lauf liefert 42 Captures/42 Posen, max. Matrixfehler 2,260e-7, keine Tick-Lücke | Seiten-A/B zeigt höhere sichtbare Beinwurzeln ohne neue Knochen oder Körperplatte; Frontbreite bleibt unverändert; menschliche Prüfung der Schulter-/Haunch-Naht bleibt offen | 3.768 Vertices/1.256 Dreiecke; 243,264/147,748/72,552 FPS bei 1/16/64 | Aktueller isolierter Form-/Rig-Kandidat; `form_review=pending`, Runtime unverändert |
| v114 Root-Reveal-Rest (Negativ-A/B) | v113 mit kleiner symmetrischer X-Auswärtsverschiebung nur an den proximalen Oberbeinflächen; distale Ketten, Pfoten und Pivots fixiert | Statischer UMSKIN1-Inspector besteht (26 Bones, 3.768 Vertices, 1.256 Dreiecke, one-hot); kein Clientlauf, da die Seitenkontur kaum reagiert | Die neue Outboard-Methode zeigt im Frontbild minimale Breitenänderung, aber keinen materialen Seitengewinn; deshalb verworfen | 3.768 Vertices/1.256 Dreiecke; kein Performance-Gate | Als Negativmethode archiviert; Runtime unverändert |
| v115 Sagittal-Root-Fit | v113 bleibt erhalten; eine kubische Stationskurve rakt nur die proximalen vier Oberbein-Owner seitlich: Vorderwurzeln z=-1,15 Richtung Kopf, Hinterwurzeln z=+0,95 Richtung Schwanz; distale Pfoten fixiert | 26 Bones/Pivots, one-hot und 1.256 Dreiecke unverändert; echter Forge-Lauf liefert 42 Captures/42 Posen, max. Matrixfehler 1,892e-7, 0 Tick-Lücke | Seiten-A/B zeigt einen klareren Rückwärts-/Vorwärtswinkel der hohen Wurzeln ohne sichtbaren Spalt; menschliche 1:1-Formfreigabe bleibt offen | 3.768 Vertices/1.256 Dreiecke; 216,648/135,708/73,237 FPS bei 1/16/64 | Aktueller isolierter Form-/Rig-Gegenkandidat; `form_review=pending`, Runtime unverändert |
| v116 Paired-Chain-Knee-Fit | v113 mit gemeinsamer Kniekurve für vier Oberbein- und vier Unterschenkel-Owner: Front root/knee -1,35/-0,45, Hind root/knee +1,10/+0,50; obere/distale und untere/proximale Station bewegen sich gemeinsam, Pfoten bleiben fix | 26 Bones/Pivots, one-hot und 1.256 Dreiecke unverändert; echter Forge-Lauf liefert 42 Captures/42 Posen, max. Matrixfehler 2,203e-7, 0 Tick-Lücke | Seiten-A/B zeigt einen klareren geknickten Hinterbein-/Knieübergang und geschlossene Station ohne Spalt; menschliche 1:1-Formfreigabe bleibt offen | 3.768 Vertices/1.256 Dreiecke; 235,050/145,573/69,926 FPS bei 1/16/64 | Aktueller isolierter Form-/Rig-Gegenkandidat; `form_review=pending`, Runtime unverändert |
| v117 Torso-Waist-Station | v116 mit gemeinsamer vertikaler 95%-X-Station nur an Pelvis/Spine-Mid/Chest/Neck; Rumpfränder, Kniekette, Pfoten und UVs bleiben fix | 26 Bones/Pivots, one-hot und 1.256 Dreiecke; nur Offline-Clay/Textur, weil der Frontgewinn zu klein für ein neues Client-Gate bleibt | Reproduzierbare, aber zu subtile Verengung; als Diagnoseprobe archiviert | 3.768 Vertices/1.256 Dreiecke; kein Performance-Gate | Nicht bevorzugt; Runtime unverändert |
| v118 Torso-Chamfer-Station | v116 mit stärkerer stationärer Querschnittsform: Mitte 84% lateral und 96% longitudinal, Schulter-/Hüftränder fix | 26 Bones/Pivots, one-hot und 1.256 Dreiecke; Inspector besteht, nur Offline-Render | Frontstation ist messbar ruhiger, Side bleibt stabil; sichtbarer Beinansatz bleibt aber vom Rumpf verdeckt | 3.768 Vertices/1.256 Dreiecke; kein Performance-Gate | Isolierte Formprobe; v119 ersetzt die fehlende Root-Sichtbarkeit |
| v119 High-Root-Fan | v118 plus proximale `smoothstep`-Fächerung der vier oberen Bein-Owner: 0,65 nach aussen und 0,45 nach oben, Knie/Pfoten distal fix | 26 Bones/Pivots, one-hot und 1.256 Dreiecke; echter Forge-Lauf mit 42 Captures, max. Matrixfehler 2,261e-7, 0 Tick-Lücke; Cleanup/Hitbox-Restore bestätigt | Frontansicht zeigt die hohen Schulter-/Hüftwurzeln sichtbar, ohne zusätzliche Körperplatte; menschliche 1:1-Formfreigabe bleibt offen | 3.768 Vertices/1.256 Dreiecke; 243,799/150,732/71,299 FPS bei 1/16/64 | Aktueller isolierter Form-/Rig-Gegenkandidat; `form_review=pending`, Runtime unverändert |
| v120 Sagittal-Root-Reveal | v119 mit proximaler z-Verschiebung Front=-0,80/Hind=+0,80 und y=-0,20; Knie/Pfoten fix | 26 Bones/Pivots, one-hot und 1.256 Dreiecke; nur Offline-A/B | Side-Profil zeigt einen übergrossen Schulterkeil; mehr sichtbare Wurzel ist hier eine Formverschlechterung | 3.768 Vertices/1.256 Dreiecke; kein Performance-Gate | Als Negativ-A/B archiviert; Runtime unverändert |
| v121 Chamfered-Section-Torso | Neue explizite 8-seitige Längsquerschnitte für Chest/Spine/Pelvis/Neck; Kopf, Schwanz und vier Bein-Ketten aus v119 getrennt erhalten | 26 Bones/Pivots, 3.352 Vertices/1.328 Dreiecke; Inspector besteht, nur Offline-Clay | Flache Flächen werden erreicht, aber harte Owner-Kerben und zu rechteckiger Bauch; Repräsentation nicht bevorzugt | Kein Client-/Performance-Gate | Isolierter Methodenvergleich; Runtime unverändert |
| v122 Boundary-Weighted-Transition | v119-Neutralmesh bytegleich; nur 72 Torso-Records an Schulter/Hüfte mit 0,80 Torso + 0,20 passendem Oberbein gewichtet | 26 Bones/Pivots, 3.768 Vertices/1.256 Dreiecke, normalisierte Zwei-Bone-Gewichte; echter Forge-Lauf mit 42 Captures, max. Matrixfehler 2,397e-7, Pivotfehler 4,768e-8, 0 Tick-Lücke | Bewegungs-/Seam-Methode ist technisch lauffähig, ändert aber die Neutralform nicht; menschliche Formfreigabe bleibt offen | 240,515/141,892/70,602 FPS bei 1/16/64; leicht unter v119, daher kein kostenloser Übergang behauptet | Technischer Rig-Kandidat, `form_review=pending`, Promotion blockiert, Runtime unverändert |
| v123 Continuous-Chamfered-Loft | 13 gemeinsame 12-Punkt-Ringe für Chest/Spine/Pelvis mit flachen Top-/Belly-Flächen und angehobener Taille; Kopf/Hals/Gliedmassen/Schwanz aus v119 | 26 Bones/Pivots, 4.284 Vertices/1.428 Dreiecke; one-hot, Inspector besteht, nur Offline-Clay/Textur | Clay-Seitenkontur ruhiger, aber die neue UV-Projektion erzeugt sichtbare Torso-Streifen | Kein Client-/Performance-Gate | Formmethodenprobe; Surface negativ, Runtime unverändert |
| v124 Continuous-Loft + Rotated UV | v123-Positionen/Topologie bytegleich; 936 Torso-UV-Loops über lokale v90-Y/Z-Projektion neu geschrieben | 26 Bones/Pivots und one-hot unverändert; nur Offline-Textur-Sechsview | Streifen bleiben sichtbar; UV-Methode nicht bevorzugt | Kein Client-/Performance-Gate | Negativer Surface-A/B, Runtime unverändert |
| v125 Continuous-Loft + Spatial UV | v123-Positionen/Topologie bytegleich; 936 UV-Loops baryzentrisch vom nächstgelegenen v119-Torso-Dreieck übertragen | 26 Bones/Pivots und one-hot unverändert; max. Quellabstand 0,707, Ø 0,169 Modellpixel | Spot-Atlas bleibt lokal fleckig, aber Patch-/Streifenartefakte an neuen Ringen; nicht bevorzugt | Kein Client-/Performance-Gate | Negativer Surface-A/B, Runtime unverändert |
| v126 Topology-Safe Belly Contour | v119-Topologie/UVs; per-Owner Smoothstep hebt 377 Torso-Records bis 0,637 Modellpixel und chamfert Seiten leicht | 26 Bones/Pivots, 3.768 Vertices/1.256 Dreiecke, one-hot; nur Offline-Clientform | Spots bleiben korrekt, aber ein Owner-Reset erzeugt eine sichtbare Bauch-Knicklinie | Kein Client-/Performance-Gate | Als Zwischenprobe archiviert; v127 ersetzt die Kurvenmethode |
| v127 Global Contour | v119-Topologie/UVs; eine globale Sinus-/Smoothstep-Kurve hebt 410 Records maximal 0,467 Modellpixel ohne Owner-Reset | 26 Bones/Pivots, one-hot und 1.256 Dreiecke; echter Forge-Lauf mit 42 Captures, max. Matrixfehler 2,041e-7, Pivotfehler 4,768e-8, 0 Tick-Lücke | Seiten-A/B ist ruhiger, Spots bleiben erhalten; menschliche 1:1-Formfreigabe bleibt offen | 261,721/154,252/73,926 FPS bei 1/16/64 | Bester aktueller topology-/surface-sicherer Form-/Rig-Kandidat; `form_review=pending`, Promotion blockiert, Runtime unverändert |
| v128 Articulated-Leg-Sweep | v127 mit einer neuen gepaarten kubischen Kniekurve; gleiche Station wird in Oberbein distal und Unterschenkel proximal gespiegelt, Wurzel/Pfote fix | 26 Bones/Pivots, 3.768 Vertices/1.256 Dreiecke, one-hot; statischer Inspector pass, kein Client-Gate | Kniewinkel wird sichtbar stärker, bleibt aber gegenüber der Referenz moderat; UVs bytegleich, menschliche Formfreigabe offen | Kein Client-/Performance-Gate | Isolierter Methodenvergleich; Runtime unverändert |
| v129 Rigid-Joint-Segment-Fit | v127 mit affine Y/Z-Segmentabbildung: gemessene Ober-/Unterschenkel-Endpunkte werden auf einen gemeinsamen Knievektor gedreht, Längsachse separat skaliert, Querschnitt erhalten | 26 Bones/Pivots, 3.768 Vertices/1.256 Dreiecke, one-hot; 42 reale Captures, max. Matrixfehler 2,372e-7, Pivotfehler 4,768e-8, 0 Tick-Lücke | Side-A/B zeigt den lesbarsten gekoppelten Vorder-/Hinterbeinwinkel der aktuellen v127-Abstammung; Texture/1:1-Form bleibt menschlich offen | 220,979/148,788/72,088 FPS bei 1/16/64 | Aktueller technischer Form-/Rig-Kandidat; `form_review=pending`, Promotion blockiert, Runtime unverändert |
| v130 Lateral-Root-Exposure (Negativ) | v129 plus kubischer X-Auswärtsfächer nur an proximalen Oberbeinflächen, Knie/Pfoten fix | 26 Bones/Pivots, 3.768 Vertices/1.256 Dreiecke, one-hot; nur Offline-Inspector/Clay | Frontansicht erzeugt harte Schulterspitzen statt einer flachen Referenzkante; Methode verworfen | Kein Client-/Performance-Gate | Negativvergleich archiviert; Runtime unverändert |
| v131 Boundary-Weighted-Segment-Fit | v129-Neutralform bytegleich; 84 Schulter-/Hüft-Records erhalten zusätzlich 15% passenden Oberbein-Einfluss bei 85% Torso | 26 Bones/Pivots, 3.768 Vertices/1.256 Dreiecke, normalisierte Zwei-Bone-Gewichte; 42 reale Captures, max. Matrixfehler 1,981e-7, Pivotfehler 4,768e-8, 0 Tick-Lücke | Neutral-Silhouette identisch zu v129; Übergang ist für Bewegung technisch glatter, nicht als Formgewinn behauptet | 255,127/151,452/74,561 FPS bei 1/16/64 | Technischer Beweglichkeitskandidat; `form_review=pending`, Promotion blockiert, Runtime unverändert |
| v132 Spline-Swept-Tapered-Limbs (Negativ) | Pro Owner kubische Bezier-Mittellinie mit per-y-Mittelresiduen und distal verjüngtem Querschnitt | 26 Bones/Pivots, 3.768 Vertices/1.256 Dreiecke, one-hot; Inspector pass, nur Offline-Clientform | Noisy Stationsmittelung kollabiert die Seiten-Querschnitte zu fast haarfeinen Beinen; Methode verworfen | Kein Client-/Performance-Gate | Negativvergleich archiviert; Runtime unverändert |
| v133 Residual-Preserving-Parallel-Sweep | Endpoint-verankerter Y/Z-Rahmen, parabolische Sagittalkrümmung und skalierte Originalresiduen; Topologie/UVs bleiben stabil | 26 Bones/Pivots, 3.768 Vertices/1.256 Dreiecke, one-hot; Inspector pass, nur Offline-Clientform | Querschnitt von v132 repariert, Neutral-Silhouette aber nur gering besser als v129 | Kein Client-/Performance-Gate | Technischer Zwischenkandidat; v134 baut gezielt die Wurzeln weiter um |
| v134 Root-Blended-Upper-Limbs | v133 plus Smoothstep-Blend der oberen 24–27% von Vorderoberbein/Hinteroberschenkel zur Körperoberkante; Unterbein/Pfote unverändert | 26 Bones/Pivots, 3.768 Vertices/1.256 Dreiecke, one-hot; 42 Captures, max. Matrixfehler 2,050e-7, Pivotfehler 4,768e-8, 0 Tick-Lücke | Side-Clay entfernt den harten Hüft-/Schulter-Spike bei erhaltener Beinbreite; menschliche sechsseitige Formfreigabe bleibt offen | 245,149/135,098/67,600 FPS bei 1/16/64 | Vielversprechender isolierter Form-/Rig-Kandidat; `form_review=pending`, Promotion blockiert, Runtime unverändert |
| v135 Path-Normal-Foreleg-Sweep | Endpoint-verankerte Path-Normal-Rahmen für vier Vorderbein-Owner, X-Restwerte und Y-Stationen erhalten | 26 Bones/Pivots, 3.768 Vertices/1.256 Dreiecke, one-hot; Inspector pass, nur Offline-Form | Querschnitt bleibt technisch stabil, aber der gepaarte A/B zeigt keine materiale Silhouettenverbesserung gegenüber v134 | Kein Client-/Performance-Gate | Superseded; als Methodenvergleich archiviert, Runtime unverändert |
| v136 Foreleg-Section-Radii | Explizite Root/Mid/Distal-X- und Normalradienprofile für vier Vorderbein-Owner, Y fixiert | 26 Bones/Pivots, 3.768 Vertices/1.256 Dreiecke, one-hot; Inspector pass, nur Offline-Form | Sichtbare Neutralform bleibt praktisch v134; keine ausreichende Verbesserung | Kein Client-/Performance-Gate | Superseded; als Methodenvergleich archiviert, Runtime unverändert |
| v137 Authored-Limb-Sections | Repräsentationswechsel: zwölf Limb-Owner werden aus der eingecheckten lokalen authored `profile`/`loft`-Geometrie gebaut; v134-Torso, Kopf, Schwanz, UVs und Rig bleiben Basis | 26 Bones/Pivots, 3.768 Vertices/1.256 Dreiecke, one-hot; 42 reale Captures, max. Matrixfehler 2,156e-7, Pivotfehler 4,768e-8, 0 Tick-Lücke | Clay-/Textur-Sechsview entfernt den v134-Schulterkeil und hält flache, hoch angesetzte, getrennt lesbare Gliedmassen; menschliche 1:1-Formfreigabe bleibt offen | 231,514/138,708/71,509 FPS bei 1/16/64 | Aktueller vielversprechender Form-/Rig-Kandidat; `form_review=pending`, Promotion blockiert, Runtime unverändert |
| v138 Surface-Aware-Socket-Roots (Negativ) | Vier obere Beinwurzeln werden nur lateral bis zur lokal gemessenen Rumpf-Aussenfläche geführt; Y/Z, Querschnitt und UVs bleiben v137 | 26 Bones/Pivots, 3.768 Vertices/1.256 Dreiecke, one-hot; nur Offline-Inspector/Sechsview | Frontwurzeln werden sichtbar, lesen sich aber als rechteckige Schulterkappen; Side-A/B ohne materialen Gewinn | Kein Client-/Performance-Gate | Verworfen; Methodenvergleich archiviert, Runtime unverändert |
| v139 Reference-Joint-Vector-Fit (Negativ) | Ober-/Unterschenkel-Paare teilen einen 1,12-fach recalibrierten Knievektor; Wurzeln/Pfoten fix, Querschnittsresiduen erhalten | 26 Bones/Pivots, 3.768 Vertices/1.256 Dreiecke, one-hot; Inspector pass, nur Offline-Sechsview | Raster-Side-A/B ist praktisch v137-identisch; kleine Gelenkänderung rechtfertigt keinen Clientlauf | Kein Client-/Performance-Gate | Superseded; v137 bleibt aktueller Formkandidat, Runtime unverändert |
| v140 Cranio-Cervical-Overlap (Negativ) | Hinteres Kopfband wird auf eine leicht überlappende vordere Hals-Ebene geführt; Jaw/Muzzle/UV/Rig bleiben fix | 26 Bones/Pivots, 3.768 Vertices/1.256 Dreiecke, one-hot; messbarer Hals-/Kopf-Abstand 0,696397 → 0,463084 | Nahtabstand verbessert sich numerisch, die sechsseitige Kontur aber nicht material | Kein Client-/Performance-Gate | Isolierte Nahtdiagnose, superseded; Runtime unverändert |
| v141 Local-Neck-Socket-Fit (Negativ) | Hinteres Kopfband folgt je Punkt der nächsten lokalen Halsstelle in X/Z; Y und alle übrigen Owner bleiben fix | 26 Bones/Pivots, 3.768 Vertices/1.256 Dreiecke, one-hot; Inspector pass, nur Offline-Sechsview | Grössere lokale Verschiebung ohne sichtbaren A/B-Gewinn; nicht als 1:1-Fortschritt gewertet | Kein Client-/Performance-Gate | Superseded; v137 bleibt Formbasis, Runtime unverändert |
| v142 Section-Preserving-Root-Translation (Negativ) | Ganze proximale Oberbein-Querschnitte werden zur lokalen Körperhülle verschoben; Breite/Bevel bleiben erhalten, Y/Z fix | 26 Bones/Pivots, 3.768 Vertices/1.256 Dreiecke, one-hot; Inspector pass, nur Offline-Sechsview | Frontbild zeigt trotz Profilhalt rechteckige Schulter-/Hüftkappen; Side-A/B ohne Gewinn | Kein Client-/Performance-Gate | Verworfen; Methodenvergleich archiviert, Runtime unverändert |
| v143 Laplacian-Subdivision (Negativ) | Owner-lokales randfixiertes Laplacian-Smoothing plus 4-way Triangle-Subdivision mit interpolierten UVs | 26 Bones/Pivots, 15.072 Vertices/5.024 Dreiecke, one-hot; Inspector pass, nur Offline-Clay | Etwas rundere Körperflächen, aber dunkle Tail-Facetten und kein klarer Limb-/Socket-Gewinn; Kosten ×4 | Kein Client-/Performance-Gate | Surface-A/B verworfen; Runtime unverändert |
| Kalibriertes Multi-View-Profil-Fitting | Beste Kontrolle über Front/Back/Left/Right/Top/Bottom, wenn Querschnitte und Messpunkte zuerst feststehen | Kombiniert mit v53-Komponenten; Gelenke bleiben explizit | UV erst nach Formfreigabe | Kosten hängt von Segmentzahl ab, messbar | Nächster Refinement-Schritt für v53 |
| Lokales Image-to-3D | Kann Startmesh liefern, erfindet aber verdeckte Seiten und Gelenke; keine verlässliche 1:1-Garantie | Muss fast immer neu getrennt und geriggt werden | Topologie/UV oft unbrauchbar | Unvorhersehbare Dichte | Für UMR nicht als Wahrheitsquelle einsetzen; Tripo/TripoSR/GLB/Cloud/Paid bleiben ausgeschlossen |
| Blockbench + GeckoLib 4 | Sehr gut für authoring, Benennung, Pivot- und Clip-Kontrolle | GeckoLib-Controller spielt Animationen, ersetzt aber keine saubere Form | Geo-/Animations-/Texturpfade sind klar getrennt | Gut, wenn Mesh und Controller klein bleiben | Für Clips und Export nutzen, nicht als automatische Formgenerierung |
| v144 Full-Authored-Body + v137 Surface | Vollständige v104-Section/Loft-Positionen für alle Owner, v137 UV/Owner/Atlas separat festgehalten | 26 Bones, 3.768 Vertices/1.256 Dreiecke, one-hot; Inspector pass, nur Offline-Clay/Textur | Körper organischer, direkte v137-UVs streifen bei der geänderten Hülle | Kein Client-/Performance-Gate | Geometrie-A/B isoliert; Runtime unverändert |
| v145 Full-Authored Spatial UV (Negativ) | Baryzentrische nächstes-Dreieck-UV-Übertragung von v137 auf v144 | 26 Bones, 3.768 Vertices/1.256 Dreiecke, one-hot; Inspector pass | Textur zeigt Streifen und gebrochene Markings trotz kleiner Quellabstände | Kein Client-/Performance-Gate | Surface-Methode verworfen; Runtime unverändert |
| v146 Outboard Smooth Sockets (Negativ) | Vier obere Beinwurzeln nur lateral per Smoothstep ausfächern, distal fixiert | 26 Bones, 3.768 Vertices/1.256 Dreiecke, one-hot; Inspector pass | Frontbreite ändert sich, Side-Silhouette bleibt praktisch v137; Wurzeln bleiben verdeckt | Kein Client-/Performance-Gate | Negative Socket-Probe archiviert; Runtime unverändert |
| v148 Full-Authored Blender Bake (Negativ) | V144-Geometrie mit frischer Smart-Project-UV; lokaler EMIT-High-to-Low-Bake von v137 | 26 Bones, 3.768 Vertices/1.256 Dreiecke, one-hot; Bake technisch beendet | Disconnected UMSKIN1-Flächen erzeugen fast transparenten Atlas/Schwarzbild | Kein Client-/Performance-Gate | Bake-Topologie als Limit dokumentiert; Runtime unverändert |
| v149 Full-Authored Semantic Atlas | V144-Form; jedes Ziel-Dreieck erhält eine neue Atlas-Insel und baryzentrisch die Farbe des korrespondierenden v137-Dreiecks | 26 Bones, 3.768 Vertices/1.256 Dreiecke, one-hot; Inspector pass, Offline-Textur | Flecken bleiben stabil, v144-Körper wirkt organischer; hohe Wurzel bleibt offen | Kein Client-/Performance-Gate | Vielversprechender Surface-/Form-Kandidat, Review pending |
| v150 Curved High-Root Sections | V149 plus dreiachsige Smoothstep-Wurzelkurve (X lateral, Y hoch, Z sagittal) für vier Oberbein-Owner | 26 Bones, 3.768 Vertices/1.256 Dreiecke, one-hot; Inspector pass, Offline-Clay/Textur | Front zeigt höhere Schulter-/Hüftflächen; Side trennt die Wurzel noch nicht sauber | Noch kein Client-/Performance-Gate | Aktueller kombinierter Kandidat, menschliche Formprüfung pending |
| v151 Tapered Torso + Curved Roots (superseded) | V150 plus stationäre X-Faktoren Pelvis/Spine/Chest/Neck | 26 Bones, 3.768 Vertices/1.256 Dreiecke, one-hot; Inspector pass | Clay-Silhouette nicht materiell besser als v150; veränderte Markings kein Ausgleich | Kein Client-/Performance-Gate | Superseded; Runtime unverändert |
| UMSKIN1 + ExactWeightedRig | Direkte Kontrolle über lokale Vertexdaten und Bone-Owner; kein Geo-Importer nötig | CPU-Skinning und Pose über vorhandene exakte Rig-Hierarchie | Eigene UMSKIN1-UV/Materialschicht | Tatsächliche FPS/CPU noch zu messen | Für den Ozelot als schlanker Custom-Renderer beibehalten |

## Warum v53 die richtige Richtung ist

v53 und v54 mischen nicht einfach fertige Gliedmassen in einen Körper. Die Bauteile sind
anatomisch getrennt, werden aber absichtlich überlappt und an klaren
Pivots angesetzt. Der Torso wird als verbundener Z-Profil-Loft mit
abgeschrägten rechteckigen Querschnitten gebaut. Hals und Kopf erhalten eigene
Profile; Oberbein, Unterbein, Pfote und Schwanz bestehen aus abgeschrägten,
verjüngten Segmenten. Die oberen Beinsegmente beginnen innerhalb von Brust und
Hinterhand. Dadurch ist der hohe Ansatz im Stand sichtbar, während jede Kette
weiterhin separat rotieren kann.

Das ist ein bewusster Hybrid:

1. Verbundene Flächen dort, wo der Körper eine zusammenhängende Silhouette
   braucht.
2. Getrennte Komponenten dort, wo ein Gelenk bewegt werden soll.
3. Kleine Überlappungen an Schulter, Hüfte, Knie und Pfote statt sichtbarer
   Spalten.
4. Bevel/Chamfer nur an kontrollierten Querschnitten, kein globales Remesh.
5. One-hot Owner pro Vertex im Diagnosemesh; weichere Gewichte erst nach einem
   separaten Deformations-Test.

v54 geht zusätzlich von gemessenen Körperstationen und gerakelten
Gliedmassen-Mittellinien aus. Dadurch wird die Referenzpose nicht nur durch
Masse, sondern auch durch die Richtung von Schulter, Knie und Pfote angenähert.

Die Vorschau ist ein Material-/Clay-Diagnostic, keine Texturfreigabe. Die
aktuelle dunkle Gesichtsvertiefung wird beim nächsten Formreview mit neutraler
Beleuchtung und einer vergrösserten Face-Bridge geprüft. Ein watertight-Status
allein beweist keine optisch richtige Kopfform.

## Generischer Workflow für Vierbeiner, Menschen und Insekten

### 1. Referenzvertrag

Referenzbild, Hash, Auflösung, Kamera und sichtbare Kontur werden unverändert
gesichert. Ein Difference Ledger erfasst pro Ansicht nur überprüfbare Punkte:
Länge, Höhe, Brusttiefe, Kopfneigung, Beinansatz, Pfotenkontakt,
Schwanzkurve und negative Räume zwischen Gliedmassen.

### 2. Profil statt blindem Mesh

Aus den sechs Ansichten werden Messpunkte und Querschnitte an Körperstationen
abgeleitet. Erst danach entstehen Körperprofile. Die Methode passt sich an:

* Vierbeiner: Torso, Schulter-/Hüftblock, Ober-/Unterbein/Pfote, Hals/Kopf,
  Schwanzsegmente.
* Mensch: Becken/Brust getrennt, lange Gliedmassen mit Schulter-, Ellbogen-,
  Hand-, Hüft-, Knie- und Fuss-Pivots; für sichtbare Biegung nur geprüfte
  gewichtete Übergänge.
* Insekt: Thorax, Abdomen und Kopf als Segmente; sechs Beine mit Coxa/Femur/
  Tibia/Tarsus. Alternierende Tripod-Gänge werden als eigener Animationsvertrag
  modelliert.
* Corrupted Silverfish: viele kurze, leicht überlappende Abdominalsegmente,
  kontrollierte Fühler-/Bein-Ketten und eine eigene Silhouette. Das ist keine
  Ozelot-Vorlage und wird später separat beurteilt.

### 3. Rig vor Export prüfen

Pivots werden in Ruhepose und in einer Extrempose geprüft. Ein disconnected
Segment ist nur dann erlaubt, wenn es ein bewusst bewegliches Teil ist. Eine
zusammenhängende Körperhülle bleibt auf einem Owner, solange keine geprüfte
Gewichtsdeformation existiert. Jeder Bone braucht mindestens eine sinnvolle
Fläche; kein "Rig zuerst, Form später".

Der v56/v57-Kandidat besitzt zusätzlich einen lokalen Offline-FK-Render, der
dieselbe Parent/Pivot-Reihenfolge wie `ExactWeightedRigPose` abbildet. Das
beweist die isolierte Gelenkbewegung und liefert eine Extrempose, ersetzt aber
keinen echten Minecraft-Clientlauf.

### 4. Oberfläche danach

UV, Materialseams und Textur gehören erst nach der Formfreigabe in den
Pipeline-Gate. Der Runtime-Master wird nie durch einen Preview-Export ersetzt.
Für UMR bleiben Referenztextur, Kandidatentextur und Runtime-Textur getrennt.

### 5. Animation und echter Client

Idle, Walk, Attack und eine Gelenk-Extrempose werden im echten 1.20.1-
Forge-Client aufgenommen. Nur ein Screenshot oder ein Blender-Playback zählt
nicht als Runtime-Beweis. Danach folgen FPS-, CPU- und Speicher-Messungen in
einer repräsentativen Szene.

## GeckoLib, Custom Renderer und Performance

Das Projekt ist aktuell auf Minecraft 1.20.1, Forge 47.4.16, GeckoLib 4.8.4,
Curios 5.10.0+1.20.1 und JEI 15.20.0.112 gepinnt. GeckoLib 4 ist im
`mods.toml` verpflichtend und eignet sich für Animation-Controller,
Transitions, Keyframe-Sounds/-Particles und Geo-Model-Assets. Es ist eine
Animations- und Ressourcen-Schicht, keine automatische 1:1-Modellierung.

Der Ozelot nutzt derzeit bewusst `ExactWeightedRig` und die UMSKIN1-Schicht.
Das vermeidet für diesen Mesh-Typ den unnötigen Geo-Importer und hält die
Vertex-/Owner-Daten unter eigener Kontrolle. GeckoLib kann weiterhin für
Animation Authoring oder andere Mobs eingesetzt werden; eine GeckoLib-5-
Migration ist kein Teil dieses Ziels.

Für Performance ist der Vergleich belastbar zu messen, nicht zu behaupten:

* v53: 786 Vertices und 1.468 Dreiecke;
* v45: 56.258 Vertices und 111.428 Dreiecke;
* Zielmessung: Renderzeit, CPU-Skinning, Speicher und FPS mit 1, 16 und 64
  sichtbaren Mobs, jeweils Idle und Walk, auf derselben Hardware. Der erste
  sichtbare v92-Idle-Lauf ist in `native-v92-high-cuff-flare-20260924/evidence/performance-client-v92.md`
  belegt: 204.597 / 106.245 / 50.467 Mittelwert-FPS aus je 240 Render-Frames;
  das ist lokale Evidenz, keine Gerätegarantie.

Die kleinere Geometrie ist ein gutes Signal, aber kein Beweis für "1.5x" oder
"auf jedem Gerät". Erst die Clientmessung entscheidet über LOD, Update-Rate
oder weitere Vereinfachung.
Der sichtbare A/B-Lauf v92 gegen die aktuelle 101.723-Dreiecks-Baseline
zeigt bei 16 Instanzen 106.245 statt 90.360 und bei 64 Instanzen 50.467
statt 39.002 Mittelwert-FPS; die Evidenz bleibt auf diese lokale
Fenster-/Hardwarekonfiguration begrenzt.

## Curios, Rezepte, JEI und CurseForge

Curios bleibt eine optionale Kompatibilität. Die API wird als `compileOnly`
verwendet, der vollständige Mod nur für Laufzeit-Tests. Codepfade prüfen zuerst
`ModList.get().isLoaded("curios")`; ohne Curios werden Slot-/Attachable-
Funktionen deaktiviert und eine klare Logmeldung ausgegeben. Keine optionale
Klasse darf beim Laden des Basismoduls referenziert werden.

Vanilla-/Forge-Rezepte sind Daten des Spiels und funktionieren ohne JEI. JEI
zeigt diese Rezepte nur komfortabel an; seine Client-Kompatibilität bleibt
optional. CurseForge-Projektbeziehungen werden als optional markiert, wenn der
Ozelot ohne Curios/JEI starten soll. Damit entsteht ein echtes No-Follow-
Verhalten: kein erzwungener Download, kein Startcrash, aber eine sichtbare
Fallback-/Hinweismeldung. Eine als `required` deklarierte Beziehung würde die
Installation dagegen absichtlich erzwingen und ist hier nicht das gewünschte
Verhalten.

## Arbeitsentscheid und Gates

* Gewählt: v89 ist die aktuelle isolierte Surface-Reviewer-Basis auf v87s
  Geometrie. Sie nimmt v82s gemessene Seitenkalibrierung, v85s lokale
  Surface-A/B-Variante und v86s gemessene Frontbreitenkorrektur zusammen und
  korrigiert zusätzlich die Achsen der gedrehten Vanilla-Körperflächen. Die
  432 geänderten UV-Loops kosten keine Vertices oder Dreiecke. Der echte
  v89-Clientlauf belegt 42 Captures, 42 Pose-Dateien, Bodenlage,
  Gegen-/Rückansicht und Cleanup. v87 bleibt als bytegleiche
  Geometrie-Kontrolle, v88 als kontinuierlicher Form-Gegenkandidat; v89 ist
  trotzdem noch nicht als Form oder Runtime freigegeben.
  v90 ist der kombinierte Form-/Surface-Gegenkandidat: v88s zusammenhängender
  Rumpf mit v89s Body-UV-Achse. Er ist visuell vielversprechender für die
  Rumpfkontinuität, kostet aber 96 zusätzliche Dreiecke; v89 bleibt der
  günstigere Kontrollkandidat, bis der menschliche Vergleich entscheidet.
  v91s reine Vertikalverlängerung wird verworfen, weil die Seitenansicht den
  Ansatz weiterhin verdeckt. v92 ergänzt deshalb ein proximales, seitlich
  auslaufendes Cuff-Ende. Der echte v92-Clientlauf bestätigt Laden,
  Ground-Settle und getrennte Posen; die sichtbare Cuff-Naht und die
  Extremdeformation sind noch nicht freigegeben.
  v81 bleibt der zu stark abgeflachte Vergleich; v80 die reine Face-UV-
  Gegenprobe; v79 die Längenkontrolle; v78 der dichte Face-Gegenkandidat,
  v77 die erste Vanilla-UV-Gegenprobe, v76 die Geometrie-Gegenprobe, v75 die
  Face-/Hybrid-Gegenprobe, v74 der Profil-/Gelenkvergleich und v72 die
  technische Runtime-Achsenbasis.
  v79 behält v77s chamferierten Rumpf und korrigiert die Seitenproportion über
  eine gleichmässige Runtime-Z-Kalibrierung. v78 ist wegen Kopfgrösse und
  höherer Kosten nicht bevorzugt;
  v70 bleibt der reproduzierte Fehlernachweis;
  v63 bleibt die kleine Profil-/Beinansatz-Kontrolle und v65 die glatte
  Übergangs-Gegenprobe;
  v57 bleibt als flache Proportionskontrolle, v56 bleibt der solide
  Face-/Contour-Gegenkandidat, v55 der Semantic-Profile-Gegenkandidat, v54 der
  Limb-Rake-Gegenkandidat, v53 der kontrollierte Profile-Lift-Gegenkandidat,
  v52 der anatomische Part-Gegenkandidat und v45 der dokumentierte
  Glättungs-Fehlerfall. v58/v61 liefern eine bessere grosse Silhouettenprobe,
  sind aber wegen Rig-/Polygonkosten nicht als Runtime-Basis gewählt.
* Bewegungsentscheid: Für eine zusammenhängende, glatte Fläche wird kein
  nachträglich hart rotierter Leg-Owner als Endlösung verwendet. Der v58-
  FK-Nachweis öffnet die Nähte; v62 zeigt deshalb die bevorzugte Richtung:
  ein seam-sicheres Positions-/Gewichtsfeld mit unabhängig steuerbaren
  Beinphasen. Bewusst überlappende Gelenkcuffs bleiben die Alternative für
  später getrennt authorierte Komponenten. v62 ist noch kein Clientbeweis.
* Noch offen: menschliche Form-/Surface-Freigabe für v92/v90/v89/v87, Konturvergleich
  aller sechs Ansichten und echte Animations-/Deformationsprüfung. Die erste
  reproduzierbare 1/16/64-Performance-Messung ist vorhanden, aber nur als
  lokaler v92-Idle-Nachweis; Walk-/Hardware-Matrix und die Formentscheidung
  bleiben offen. v72s und v74s 42-Capture-Clientläufe sind technische
  Form-/Axis-Nachweise, keine automatische 1:1-Freigabe.
* Nicht erlaubt: Tripo, TripoSR, GLB als Arbeitsformat, Cloud-/Paid-
  Generatoren, Runtime-Änderung vor vollständiger QA.
* Erst bei `form_review=approved`, bestandener Rig-/Texture-/Visual-QA und
  echtem Clientbeweis darf ein Kandidat für Runtime vorgeschlagen werden.

## Primärquellen

* [Forge `mods.toml` dependency fields](https://docs.minecraftforge.net/en/1.20.x/gettingstarted/modfiles/)
* [Curios setup: compile-only API and runtime dependency](https://docs.illusivesoulworks.com/curios/getting-started)
* [GeckoLib wiki](https://github.com/bernie-g/geckolib/wiki)
* [GeckoLib 4 animation controller](https://github.com/bernie-g/geckolib/wiki/The-Animation-Controller-%28Geckolib4%29)
* [GeckoLib 4 Geo Models and resource layout](https://github.com/bernie-g/geckolib/wiki/Geo-Models-%28Geckolib4%29)
* [JEI project and API scope](https://github.com/mezz/JustEnoughItems)
* [CurseForge project relations](https://support.curseforge.com/support/solutions/articles/9000197242)
