# UMR Modellierungs-Methodenmatrix – Addendum 2026-09-25

Diese Ergänzung gehört zur Matrix `UMR_MODELING_METHOD_MATRIX_20260923.md`.
Alle Kandidaten sind lokale, isolierte Offline-Prüfungen; die kanonische
Runtime blieb unverändert. Tripo, TripoSR, GLB-Import, Cloud- und Paid-Generatoren
wurden nicht verwendet.

| Kandidat | Geometrie-Methode | Rig-/Oberflächenbefund | Entscheidung |
|---|---|---|---|
| v152 Depth-Separated Sockets | v151 mit lokaler Z-Rezession des Rumpfs und vorgelagerten Front-Root-Flächen | 26 Bones, 3.768 Vertices/1.256 Dreiecke, one-hot; 636 geänderte Vertices, aber Front/Side ohne sichtbaren Socket-Gewinn | Negativmethode archiviert |
| v153 Socket-Notched Torso | v152 mit owner-lokaler, weich auslaufender Seitenkerbe im unteren Rumpf | 26 Bones, 3.768 Vertices/1.256 Dreiecke, one-hot; 191 geänderte Vertices, sechsseitige Clay-Silhouette nicht materiell besser | Verworfen |
| v154 Reference-Fit Axis-Aligned | Lokaler v54-Referenzfit, Y gespiegelt sowie X/Z kalibriert; aktuelles Rig wieder eingesetzt | 26 Bones, 4.356 Vertices/1.452 Dreiecke; hohe/gerakelte Gliedmassen, aber unvollständige Pelvis-/Root-Owner-Abdeckung | Nur Geometrieprobe |
| v155 Hybrid Axis Limbs | Organischer v149-Rumpf plus zwölf v54-Profilgruppen für vier Bein-Ketten; aktuelle 26 Bone/Pivots autoritativ | 4.008 Vertices/1.336 Dreiecke, one-hot; isolierte 20°-Bein-Sweeps bewegen keine fremden Vertices. Hohe, separat lesbare Wurzeln in Front/Side; Surface-Markings noch offen | Bester isolierter Form-/Surface-Kandidat, `form_review=pending` |
| v156 Hybrid Spatial Vertex Atlas | v155-Geometrie; nearest-vertex-UV pro Owner auf frischem Atlas | Geometrie sauber, Gesicht/Kopf-Markings sichtbar zerfallen | Surface-Methode verworfen |
| v157 Hybrid Closest-Triangle UV | v155-Geometrie; closest-point/baryzentrischer nearest-triangle-UV pro Owner | Side lesbar, Front verschiebt Gesicht/Markings | Surface-Methode verworfen |
| v158 Hybrid Normalized Owner Atlas | v155-Geometrie; nearest same-owner triangle in normalisierten Owner-XYZ-Koordinaten | Statischer Rig/Form-Stand identisch; ruhigere Front-/Side-Markings als v157 | Surface-A/B, nicht promotiert |
| v159 Hybrid Owner Atlas Composite | v155-Geometrie/UV; v155-Atlas für Körper/Kopf/Schwanz, v158-Atlas für zwölf Bein-Owner | 4.008 Vertices/1.336 Dreiecke, one-hot; kombinierte Textur derzeit am stabilsten | Bester isolierter Review-Kandidat, `form_review=pending` |

## Arbeitsentscheidung

v159 ist aktuell die beste isolierte Kombination aus geschlossener authored
Körperform, hohen gerakelten Gliedmassen, getrennten Bone-Ketten und der
stabilsten getesteten Oberfläche. v137 bleibt
die konservative Surface-/Rig-Baseline. Eine menschliche sechsseitige
1:1-Formprüfung sowie ein echter Forge-Client- und Performance-Lauf fehlen
noch; deshalb erfolgt keine Runtime-Promotion.

## 2026-09-29 — v160/v161 Form-only A/B continuation

| Kandidat | Geometrie-Methode | Oberfläche | Befund |
|---|---|---|---|
| v160 `native-v160-high-root-thin-limbs-20260929` | v159-Topologie mit gleichmässiger Verlängerung der oberen Beinsegmente und separater Verjüngung aller Bein-/Pfoten-Owner | v159-Composite unverändert kopiert | Wurzeln reichen bis in den Körper, aber die gleichmässige Streckung erzeugt breite Schulter-/Hüftkeile; nicht bevorzugt |
| v161 `native-v161-high-root-tapered-muzzle-20260929` | v159-Topologie mit moderatem Root-Lift, entlang des Segments tapernden Querschnitten, dünnen Untersegmenten/Pfoten und kontrolliert verkürztem Kopf-/Muzzle-Tiefenprofil | v159-Composite unverändert kopiert | Bester aktueller isolierter Form-A/B für hohe, schlankere, einzeln bewegliche Beine; menschliche Formentscheidung noch offen |
| v162 `native-v162-cuboid-high-root-20260929` | unabhängige native v2-Cuboid-Familie mit flachen Flächen; zwölf Bein-Owner hochgezogen und verjüngt | geprüfte native 64×64-Cuboid-Oberfläche unverändert kopiert | Klare flache Planes und gute starre Beweglichkeitsbasis, aber Seitenprofil zu säulenförmig und Oberflächenkontrast nicht nah genug an der Referenz |
| v163 `native-v163-cuboid-high-raked-20260929` | v162 plus kleiner sagittaler Rake: Vorderbeine nach hinten, Hinterbeine nach vorne, distale Gelenke stabil | v162-Oberfläche unverändert kopiert | Rake verbessert die Gelenkrichtung, die Cuboid-Familie bleibt insgesamt zu blockig; als Methodenvergleich verworfen |
| v164 `native-v164-high-root-owner-smooth-20260929` | v161 mit owner-lokalem, randfixiertem Laplacian-Smoothing; gleiche Dreiecks-/UV-Dichte | v161-Composite unverändert kopiert | 712 innere Punkte geglättet, 32 Boundary-Punkte fixiert; sechsseitige Silhouette praktisch unverändert, daher als Smoothness-Methode archiviert |
| v165 `native-v165-high-root-balanced-limbs-20260929` | v159 mit moderaterem High-Root-Extension, sanfterem Taper, volleren Untersegmenten/Pfoten und v161-Muzzle-Kürzung | v159-Composite unverändert kopiert | Weniger stickartig als v161 und näher an der Referenzbeinfülle, ohne v160-Keile; aktuelle isolierte Formbasis, menschliche Entscheidung offen |
| v166 `native-v166-flat-paw-balanced-20260929` | v165 unverändert, nur vier Pfoten-Owner mit kontrolliert vollerem X-Querschnitt und längerem Z-Fussabdruck | v165-Composite unverändert kopiert | Flachere Bodenauflage und klarere Pfoten im Front-/Side-A/B; aktuell stärkster isolierter Formkandidat, menschliche Entscheidung offen |

v164, v165 und v166 ändern nur die Kandidatengeometrie: jeweils 4.008 Vertices,
1.336 Dreiecke, 26 Bones, one-hot Ownership und unveränderte Runtime-Dateien.
Die statischen Owner-Sweeps und Blender-Sechsansichten bestehen. Für v166
bestehen zusätzlich der lokale Forge-Clientlauf mit 42 framegebundenen
Pose-Snapshots sowie die Performance-Reihe mit 1/16/64 Instanzen
(243,410/156,684/86,363 FPS; p95 7,050/10,212/14,887 ms). Der Kandidat wurde
danach hash-verifiziert aus der Runtime entfernt. Die menschliche
Sechsansicht-/1:1-Formentscheidung und die Bewegungsbild-Freigabe bleiben offen;
deshalb gibt es weiterhin keine Runtime-Promotion.

## 2026-09-29 — v167/v168 alternative geometry methods

| Kandidat | Neue Methode gegenüber v166 | Befund |
|---|---|---|
| v167 `native-v167-station-bevel-body-20260929` | Boundary-safe station/bevel pass auf Pelvis, Spine, Chest, Neck, Head und Jaw; Gelenk-/Owner-Grenzringe fixiert, flacher Bauchprofil-Impuls | Ecken im Rumpf und Hals werden messbar beruhigt, die Gesamtseitenkontur ändert sich nur subtil; 4.008 Vertices/1.336 Dreiecke, Runtime unverändert. Als echte Methodenprobe archiviert, nicht als eindeutiger Sieger. |
| v168 `native-v168-limb-cross-section-bevel-20260929` | Lokales X/Z-Querschnitts-Bevel auf acht Ober-/Unterbein-Ownern; Y-Gelenkringe und vier flache Pfoten unverändert | Beinflächen lesen sich etwas weniger kantig, hohe Roots und einzelne Bone-Ketten bleiben erhalten. 42 Client-Pose-Snapshots bestehen (`max_matrix_error=2.446e-7`, `max_tick_gap=0`); Performance ist unter der aktuellen Umgebung mit v166 vergleichbar (Repeat: 164,522/100,051/57,450 FPS v166 gegenüber 158,715/112,628/59,030 FPS v168 bei 1/16/64). Menschliche 1:1-Freigabe bleibt offen. |
| v169 `native-v169-chain-rake-20260929` | Matched smoothstep-Z-Offsets auf Vorder-/Hinter-Oberschenkel und -Unterschenkel; Offset null an Körper-/Pfotenende, gemeinsam am Knie | Deutlich referenznähere Gegenknickung im Profil bei gleicher Bodenhöhe und Einzelbeweglichkeit. 42 Client-Pose-Snapshots bestehen (`max_matrix_error=2.113e-7`, `max_tick_gap=0`); 150,188/96,348/58,166 FPS bei 1/16/64 in derselben Umgebungsstreuung. Aktuell stärkster isolierter Formkandidat, menschliche Freigabe offen. |
| v170 `native-v170-raked-beveled-synthesis-20260929` | v169-Ketten-Rake plus boundary-safe Rumpf-/Kopf-Bevel und gelenksicheres Bein-Querschnitts-Bevel | Kombiniert die beste Profilknickung mit ruhigerer Kantenlesbarkeit; 42 Client-Pose-Snapshots bestehen (`max_matrix_error=2.445e-7`, `max_tick_gap=0`), Performance 184,969/126,530/69,502 FPS bei 1/16/64. Aktuelle isolierte Synthese-Basis, menschliche Freigabe offen. |
| v171 `native-v171-closed-muzzle-bridge-20260929` | v170 als Basis; nur vordere Kopfzone owner-lokal verjüngt, Unterkiefer vorne um 0,42 verlängert und um 0,20 abgesenkt, hintere Anschlussringe fixiert | Seitliche Schnauze ist geschlossener und weniger wie ein getrenntes Rechteck; 4.008 Vertices/1.336 Dreiecke, 26 Bones, one-hot. 42 Client-Pose-Snapshots (`max_matrix_error=2.501e-7`, `max_tick_gap=0`); Wiederholungs-Performance 192,537/130,810/68,093 FPS bei 1/16/64. Menschliche 1:1-Freigabe offen, Runtime unverändert. |
| v172 `native-v172-planar-body-chamfer-20260929` | v171 mit kleinem, randfixiertem planar-chamfer nur an Pelvis/Spine/Chest/Neck; breite Flächen bleiben flach | Ecken werden ruhiger, der A/B-Gewinn bleibt subtil; 4.008/1.336, 26 Bones, one-hot. Als Offline-Methodenprobe archiviert, kein teurer Clientlauf, Runtime unverändert. |
| v173 `native-v173-faceted-torso-20260929` | v171 mit stärkerer, weiterhin planarer Rumpffase und flacher Bauchstation; Kopf, Beine, Pfoten und Anschlussringe unverändert | Sichtbar klarere Brust-/Beckenflächen ohne runde Überglättung; 42 Client-Pose-Snapshots (`max_matrix_error=2.180e-7`, `max_tick_gap=0`), Performance 230,685/133,998/68,283 FPS bei 1/16/64. Menschliche 1:1-Freigabe offen, Runtime unverändert. |
| v174 `native-v174-high-root-blend-20260929` | v173 plus smoothstep-Lift der vier proximalen Oberbein-Owner; 0,58 Einheiten am Körperende, null am Knie, kleine Gegenrichtung in Z | Schulter-/Hüftwurzeln reichen sichtbar höher in den Körper, ohne Knie/Pfoten/Boden zu verschieben; 4.008/1.336, 26 Bones, one-hot. 42 Client-Pose-Snapshots (`max_matrix_error=2.041e-7`, `max_tick_gap=0`), Performance 337,851/192,598/82,532 FPS bei 1/16/64. Menschliche 1:1-Freigabe offen, Runtime unverändert. |
| v175 `native-v175-root-envelope-20260929` | v174 plus stationstreue X/Z-Kontraktion der vier proximalen Oberbein-Hüllen; die Kontraktion ist am Körperende maximal und am Knie null, die Root-Höhe bleibt unverändert | Schulter-/Hüftkeile werden im A/B schmaler, ohne die hohe Einbindung, Gegenknickung, Pfoten oder Bodenlage zu verlieren. 4.008/1.336, 26 Bones, one-hot; statischer Owner-Sweep mit 0 Fremd-Vertices. 42 echte Client-Pose-Snapshots (`max_matrix_error=2.191e-7`, `max_tick_gap=0`), Performance 288,722/180,675/78,455 FPS bei 1/16/64 und echter Kampflauf mit 5 Bissen, 8 Kratz-Paaren und 21 Schadensereignissen. Menschliche 1:1-Freigabe bleibt offen, Runtime unverändert. |
| v176 `native-v176-flat-fullness-20260929` | v175 plus 6–10% owner-lokale X-Skalierung der flachen Körper-, Kopf-, Bein- und Pfotenhüllen um ihre Zentren; Y/Z, Root-Höhe, Knie, UVs und Pivots bleiben fix | Front-/Draufsicht werden messbar voller (Front-Aspekt 0,401→0,409), ohne neue Rundung; 4.008/1.336, 26 Bones, one-hot, 0 Fremd-Vertices. 42 Client-Pose-Snapshots (`max_matrix_error=1.958e-7`, `max_tick_gap=0`), Performance 251,593/146,926/78,003 FPS bei 1/16/64 und Kampflauf mit 9 Bissen, 6 Kratz-Paaren und 21 Schadensereignissen. Menschliche 1:1-Freigabe offen, Runtime unverändert. |
| v177 `native-v177-top-envelope-20260929` | v175 plus stärkere, aber weiterhin owner-lokale X-Hülle (12–20%) als gezielte Top-View-Korrektur; Y/Z, Root-Höhe, Knie, UVs und Pivots bleiben fix | Stärkster Offline-A/B: Front-Aspekt 0,416, Front-IoU 0,7500, Top-Aspekt 0,161, Top-IoU 0,7530. 4.008/1.336, 26 Bones, one-hot, statischer Sweep mit 0 Fremd-Vertices. 42 echte Client-Pose-Snapshots (`max_matrix_error=2.274e-7`, `max_tick_gap=0`), Performance 335,578/199,430/83,183 FPS bei 1/16/64 und Kampflauf mit 10 Bissen, 5 Kratz-Paaren und 20 Schadensereignissen. Menschliche Formfreigabe bleibt offen, Runtime unverändert. |
| v178 `native-v178-measured-width-20260929` | Stärkere globale 1,20–1,34-X-Hülle auf Körper, Kopf und Beinen | Top-Aspekt steigt auf 0,173, aber Front-Aspekt überschiesst mit 0,444; Front-/Top-IoU sinkt gegenüber v177. Als überbreiter Front-Probe archiviert, kein Clientlauf, Runtime unverändert. |
| v179 `native-v179-torso-only-top-fit-20260929` | Starke X-Hülle nur am Rumpf, moderate Breite an Kopf/Beinen, um v178s Frontüberschuss zu trennen | Front bleibt bei 0,444 und IoU sinkt auf 0,7232; Top-Aspekt 0,173. Als Negativ-A/B archiviert, kein Clientlauf, Runtime unverändert. |
| v180 `native-v180-longitudinal-fit-20260929` | v177 mit kohärenter Z-Kompression auf 90%; alle Bone-Pivots werden identisch mitgeführt, X/Y/UV/Texture bleiben sonst unverändert | Render-Alpha-Top-Aspekt steigt auf 0,177 (nahe 0,180), die Front bleibt 0,412; das Seitenprofil wird mit 2,33 aber sichtbar zu kurz. Als Längsachsen-Negativprobe archiviert, kein Clientlauf, Runtime unverändert. |
| v181 `native-v181-cross-view-envelope-20260929` | v179-Torsohülle plus bodenverankerte Y-Streckung um 3,5%, inklusive mitgeführter Bone-Pivots | Render-Alpha-Front-Aspekt trifft 0,424 (Ziel 0,425), Top bleibt 0,170 und die Seitenratio fällt auf 2,49; der Torso liest sichtbar zu massiv. Als Cross-View-Negativprobe archiviert, kein Clientlauf, Runtime unverändert. |
| v182 `native-v182-muzzle-depth-20260929` | v177 plus owner-lokale Z-Taperung von Kopf/Kiefer (0,82/0,78) mit fixierter Halskante; X/Y, UVs, Pivots und Rig-Hierarchie bleiben unverändert | Kopf-/Muzzle-Block wird im Seitenprofil kürzer und geschlossener; Render-Alpha-Top-Aspekt 0,162 statt 0,158, Front 0,4125 unverändert. Registrierte Seiten-IoU steigt knapp 0,5321→0,5340, Top-IoU sinkt leicht. Als head-fokussierte Alternative dokumentiert, menschliche Formfreigabe offen, Runtime unverändert. |
| v183 `native-v183-body-station-depth-20260929` | v177 plus begrenzte Y-Expansion von Pelvis/Spine/Chest aus der fixierten oberen Station um 8%; X/Z, hohe Beinwurzeln, Knie, Pfoten, UVs, Pivots und Topologie bleiben unverändert | Registrierte IoU verbessert sich in allen drei geprüften Hauptansichten: Front 0,6899→0,7018, Seite 0,5321→0,5456, Top 0,7302→0,7311. 42 echte Client-Pose-Snapshots (`max_matrix_error=2.614e-7`, `max_tick_gap=0`), Performance 285,254/177,687/82,665 FPS bei 1/16/64 und Kampflauf mit 3 Bissen, 9 Kratz-Paaren und 21 Schadensereignissen. Menschliche Formfreigabe offen, Runtime unverändert. |
| v184 `native-v184-station-muzzle-synthesis-20260929` | Isolierte Synthese aus v183s 8%-Y-Expansion von Pelvis/Spine/Chest und v182s owner-lokaler Kopf-/Kiefer-Z-Taperung (0,82/0,78); X/Z-Rumpfbreite, hohe Beinwurzeln, Knie, Pfoten, UVs, Pivots und Topologie bleiben unverändert | Seiten-IoU steigt gegenüber v183 auf 0,5476 und die Schnauze schliesst im Side-A/B besser; Top-IoU fällt auf 0,7267, weil die Kopftiefe kürzer wird, Front bleibt 0,7018. 4.008/1.336, 26 Bones, one-hot; statischer Sweep bestanden. v183 bleibt Gesamtfavorit, v184 ist Kopf-/Seiten-Alternative; menschliche Formfreigabe offen, Runtime unverändert. |
| v185 `native-v185-moderate-muzzle-synthesis-20260929` | v183-Rumpfstation plus moderate owner-lokale Kopf-/Kiefer-Z-Taperung (0,90/0,88), also bewusst zwischen v183 und v184; alle anderen Achsen, Roots, Gelenke, Pfoten, UVs, Pivots und Topologie bleiben unverändert | Alpha-Bounds: Front 0,4129, Seite 2,5652, Top 0,1605. Die Seitenkontur rückt gegenüber v183 in Richtung Referenz, während die Top-Hülle näher an v183 bleibt als bei v184. 4.008/1.336, 26 Bones, one-hot; statischer Sweep bestanden. Moderate Kompromiss-Alternative für menschliche Formprüfung, Runtime unverändert. |
| v186 `native-v186-lower-station-profile-20260929` | v185 mit einer einzigen smoothstep-Lower-Station-Korrektur an Pelvis/Spine/Chest; obere Station, Kopf, Beine, Pfoten, UVs, Pivots und Topologie bleiben fix | Alpha-Bounds bleiben Front 0,4129, Seite 2,5652, Top 0,1605. Die innere Profiländerung erzeugt keinen messbaren Silhouettengewinn; 4.008/1.336, 26 Bones, one-hot. Kontrollierte Negativprobe, Runtime unverändert. |
| v187 `native-v187-torso-length-compromise-20260929` | v185 mit isolierter 6%-Z-Kompression nur von Pelvis/Spine/Chest um den gemeinsamen Torso-Mittelpunkt; Kopf, Beine, Pfoten, UVs, Pivots und Topologie bleiben fix | Alpha-Bounds bleiben unverändert; die Top-Ansicht wird lokal voller, der Seitenrumpf aber sichtbar kürzer. 4.008/1.336, 26 Bones, one-hot. Cross-View-Negativprobe, Runtime unverändert. |
| v188 `native-v188-root-bridge-20260929` | v185 mit kleiner smoothstep-Bridge der vier oberen Beinwurzeln nach oben/aussen; Knie, Unterschenkel, Pfoten und Pivots bleiben fix | Front-Aspekt 0,4207 und Top-Aspekt 0,1644 verbessern sich messbar, aber die isolierte Root-Bridge erzeugt harte Schulterspitzen. Als Root-Sichtbarkeitsprobe archiviert, Runtime unverändert. |
| v189 `native-v189-seam-safe-root-lift-20260929` | v185 mit stärkerem vertikalem, lateral innerhalb der Torsohülle geklemmtem Root-Lift | Alpha-Bounds bleiben bei Front 0,4129, Seite 2,5652, Top 0,1605; der Root-Gewinn bleibt optisch verdeckt. Seam-sichere Negativprobe, Runtime unverändert. |
| v191 `native-v191-root-torso-blend-20260929` | v188 plus 4% flache, stationstreue Schulter-/Hüft-Rumpfhülle als Übergang zur Root-Bridge | Front/Top behalten 0,4207/0,1644, aber die Root-Kontur liest weiterhin kantig. Kontrollierte Übergangs-Alternative, nicht promotiert, Runtime unverändert. |
| v192 `native-v192-sagittal-root-reveal-20260929` | v185 mit sagittaler Root-Reveal nach Kopf/Tail, kleiner Y/X-Brücke und exakt fixiertem Knieende | Alpha-Bounds bleiben unverändert; die Seitenstation verschiebt sich intern, ohne belastbaren Gesamtgewinn. Sagittale Negativprobe, Runtime unverändert. |
| v193 `native-v193-authored-loft-chain-rake-20260929` | v105s unabhängige, flache/chamferte authored-loft-Profile als andere Repräsentation; zusätzlich gekoppelte smoothstep-Z-Versätze von 0,46 an acht Ober-/Unterbein-Ownern, null an Körper-/Pfotenende | 3.768 Vertices/1.256 Dreiecke, 26 Bones, one-hot, unveränderte UVs/Pivots/Bodenhöhe. Die Sechsansicht behält die organischeren hohen Wurzeln und zeigt die Gegenknickung ohne harte Root-Spitzen; der Alpha-Rahmen bleibt wie v105 (Front 0,3867, Seite 2,6483, Top 0,1467), weil die Änderung die Innenkontur betrifft. Statischer Owner-Audit und 18 fokussierte Tests bestehen; menschliche Formentscheidung und echter Client-/Performance-Gate fehlen, Runtime unverändert. |
| v194 `native-v194-authored-loft-flat-fullness-20260929` | v193 plus owner-zentrierte, flache X-Hülle: Torso 1,09, Kopf/Nacken/Kiefer/Ohren 1,06, Gliedmassen 1,08; Y/Z, v193-Knie-Rake und alle Gelenk-/Pfotenenden fix | Front-Aspekt 0,4102 und Top-Aspekt 0,1544 gegenüber v193 0,3867/0,1467; Seite bleibt 2,6483. 3.768/1.256, 26 Bones, one-hot; keine Rundglättung, UVs/Pivots/Bodenhöhe unverändert. Der Front-/Top-Gewinn ist sichtbar, aber noch nicht automatisch 1:1; statischer Owner-Audit und 18 fokussierte Tests bestehen, Runtime unverändert. |

v167 und v168 zeigen damit zwei kontrollierte lokale Alternativen zur bisherigen
Skalierungsfamilie: stationäre Rumpfkontur beziehungsweise gelenksichere
Gliedmassen-Querschnitte. Beide bleiben isoliert; keine Runtime-Datei wurde
geändert oder promotet.

v169 ergänzt diese Matrix um eine dritte, anatomisch wirksame Methode: Die
Neutralpose wird über gekoppelte Kettenprofile korrigiert, nicht durch einen
globalen Körper- oder Bone-Scale. Dadurch bleibt die Runtime-Geometrie-
Pipeline kompatibel, während die sichtbare Profilabweichung messbar sinkt.

v170 ist nur eine isolierte Synthese der bereits einzeln auditierten Methoden;
die zusätzliche Bevelung ändert weder Vertex-/Triangle-Anzahl noch den
26-Bone-Rig. Sie ist deshalb der sinnvollste technische Kandidat für eine
menschliche Referenzentscheidung, aber noch keine automatische Freigabe.

v171 prüft danach bewusst eine andere, kleine Kopf-/Schnauzenmethode statt
erneut den ganzen Körper zu skalieren: Eine monotone Front-Taperung und eine
separate Kinnlandung schliessen nur den sichtbaren Muzzle-Übergang. Die
Neutralkontur ist im A/B ruhiger, während UVs, Knochen, Pfoten und Runtime
unverändert bleiben. Der Kandidat ist technisch belegt, aber weiterhin nur
isolierte Evidenz bis zur menschlichen sechsseitigen Formentscheidung.

v172 und v173 führen den Körpervergleich getrennt weiter: v172 ist die
konservative kleine Fase, v173 die sichtbarere facettierte Variante. Beide
bewahren flache Ebenen statt globaler Glättung; nur v173 rechtfertigt nach dem
A/B einen echten Client-/Performance-Gate. v173 ist damit die aktuelle
isolierte Sichtbasis, nicht automatisch freigegeben.

v174 setzt danach den expliziten Bein-Hinweis um: Die Oberbeinwurzeln werden
über eine gekoppelte Root-Lift-Kurve höher in den Rumpf gezogen, während die
Knieenden und die flachen Pfoten exakt bleiben. Der A/B-Gewinn ist sichtbar
und der echte Clientlauf bleibt technisch sauber; v174 ist deshalb die neue
isolierte Sichtbasis, aber noch keine menschliche 1:1-Freigabe.

v175 prüft anschliessend eine andere lokale Methode gegen den v174-Keil: Die
proximale X/Z-Hülle wird um eine interpolierte Owner-Mittellinie kontrahiert,
ohne Root-Höhe, Knie, UVs oder Pivots zu verschieben. Der A/B-Gewinn ist
klein, aber gezielt; v175 bleibt deshalb ein isolierter Formkandidat, bis die
sechsseitige menschliche Entscheidung und der echte Client-Gate vorliegen.

v193 wechselt danach bewusst zurück auf die überprüfte authored-loft-
Repräsentation von v105, statt die 4.008-Vertex-Hüllenfamilie weiter mit
Root-Offsets zu stapeln. Ein kleiner, an den Gelenkenden ausblendender
Ketten-Rake verbessert die sichtbare Gegenknickung, ohne die flachen
Körperflächen, hohen Wurzeln, Pfoten, UVs oder den 26-Bone-Rig zu ersetzen.
Das ist eine echte Methodenprobe, keine automatische Auswahl: v193 bleibt bis
zur menschlichen sechsseitigen 1:1-Entscheidung und dem echten Client-/
Performance-Gate isoliert.

## Technische Schlussfolgerung aus den Primärdokumenten

- Blockbench beschreibt Bones als hierarchische, beliebig tief verschachtelbare
  Animationsstruktur. Das bestätigt die gewählte Trennung: Form aus expliziten
  Körper-/Gliedmassenflächen, Bewegung über eigene Bone-Ketten – nicht ein
  nachträgliches „Gliedmassen hineinstecken“ in eine unkontrollierte Gesamtform.
  Quelle: <https://blockbench.net/wiki/guides/bedrock-modeling/>.
- GeckoLib 4 behandelt Animation und Rendering getrennt: jeder
  `AnimationController` spielt eine Animation, mehrere Controller können
  parallel laufen; zusätzliche Inhalte gehören in Render-Layer. GeckoLib ist
  damit sinnvoll für Animation/Layer, aber kein Ersatz für eine schlechte
  Neutralform oder für die lokale Geometrieprüfung. Quellen:
  <https://github.com/bernie-g/geckolib/wiki/The-Animation-Controller-%28Geckolib4%29>
  und <https://github.com/bernie-g/geckolib/wiki/Render-Layers-%28Geckolib4%29>.
- Forge dokumentiert, dass Modelle beim Laden in eine gerenderte
  `BakedModel`-/Vertex-Repräsentation überführt werden. Ein Loader oder
  Renderer kann daher Format und Laufzeit optimieren, aber keine fehlende
  anatomische Referenztreue automatisch herstellen. Quelle:
  <https://docs.minecraftforge.net/en/1.20.x/rendering/modelloaders/>.

Für UMR bleibt daher die lokale native Pipeline die kontrollierbare Basis:
Referenzmessung → isolierte Geometrie-A/Bs → UV-/Oberflächenprüfung → Bone- und
Pose-Audit → echter Client-/Performance-Gate. GeckoLib wird nur dort ergänzt,
wo Animationen oder Render-Layer einen nachgewiesenen Mehrwert liefern; es
ersetzt weder die Formprüfung noch wird ein Tripo-/Cloud-Generator als
Zwischenschritt eingeführt.
