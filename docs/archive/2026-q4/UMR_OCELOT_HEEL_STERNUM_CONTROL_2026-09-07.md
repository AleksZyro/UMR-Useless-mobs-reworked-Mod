# Ozelot: Gelenkverbindung, Brusttiefe und falsche Konturbesitzer

## Ergebnis

**Needs-change, nicht 1:1. Gesamtgoal weiter aktiv.** Keine Runtime-, Textur-, Animations- oder Release-Promotion. Die neuen Fassungen sind isolierte Diagnostik, nicht pauschal bessere Nachfolger. Alle Originale und früheren Entwürfe erhalten.

- `Modelle/Exports/ocelot_joint_heel_20260907_v1`: ganze Fersenverbindung zusammen mit Unterlaufabschluss aufgebaut. Kein herausstehender Endring mehr, Ferse aber zu lang/blockig.
- `ocelot_joint_heel_20260907_v2`: kürzere Fersenhypothese; nahe Verbindung lokal besser, ferne Hinterkante deutlich schlechter. Alle sechs Ruheansichten angesehen.
- `ocelot_sternum_depth_20260907_v1`: nur vollständigen unteren Brustkörper in Längsrichtung zurückgeführt. Schräge Platte weniger auffällig, dafür neuer seitlicher Überstand hinter dem Vorderbein. Kein Beleg einer Gesamtverbesserung. Alle sechs Ruheansichten sowie Original-Ganzkörper angesehen.

Kopf/Gesichtsflächen, Halsanschluss, Körper, alle Gliedmassen/Pfoten und Schwanz bleiben weiterhin ohne Formfreigabe. Keine unbelegte Prozentzahl aus Tests oder Teilkonturen.

## Ganze Ferse statt weiterer Kappenverkleinerung

Ausgangspunkt beider Fersenkandidaten ist `ocelot_paired_forearm_20260907_v1`, nicht dessen V3. Nur vier vollständige Besitzer geändert: beide Vorder-Unterläufe und Vorderpfoten. Die übrigen 28 Besitzer, Eltern, Pivots und bisherigen starren Displayhaltungen erhalten. Erster Fersenring des fünfteiligen Pfotenlofts angepasst, Ballen-/Zehenringe erhalten. Der ferne Pfotenloft hat eine andere Vertexreihenfolge: geometrische Spiegelkorrespondenz muss vor dem Kopieren eindeutig sein; die ursprüngliche Topologie bleibt erhalten.

V1 nutzt volle terminale Stützhülle, V2 den Hypothesenfaktor 0.81. Das ist kein Bildbreiten-Fit. Die tatsächliche Endkappenskalierung nach Einbettung beträgt V1 1.0, V2 0.9; sie darf nicht mit 0.81 gleichgesetzt werden. Je Seite/Pose 120 endliche Kappenproben innen; kein Beweis sämtlicher Seitenflächen oder bewegter Gelenke.

| Konstruktion | V1 | V2 |
| --- | ---: | ---: |
| Fersen-X vorher | 0.884594 | 0.884594 |
| Fersen-X nachher | 0.748046 | 0.785804 |
| Halbe Fersenbreite vorher → nachher | 0.1458 → 0.2025 | 0.1458 → 0.2025 |
| Fersenoberkante nachher | 0.287822 | 0.286354 |

Die globale maximale Pfotenbreite und Sohle bleiben konstruktiv erhalten. Das allein macht den Fersenübergang noch nicht vorlagengetreu.

## Tatsächlicher Messfehler: gemischte Renderfarben

Im diagnostischen Farbrender vermischten sich Rot und Blau an einer antialiasierten Nahbein-/Pfoten-Grenze zu ungefähr `(187,0,187)`. Eine zu lockere Farbabfrage hielt dies für den magentafarbenen fernen Pfotenbesitzer. Dadurch entstanden falsche ferne Grenzen. Angrenzende opake Pixel machten die Messung ungültig; diese Werte wurden nicht als Verbesserung übernommen.

Korrektur: vier getrennte, echte binäre Besitzer-Renderings für Near/Far × Vorher/Nachher; alle übrigen Teile bleiben schwarze opake Tiefen-Verdecker. Kein nachträgliches Umfärben oder Vergrössern eines PNGs. `heel-binary-captures.json` bindet Bild, tatsächliches Mesh, Kamera, Crop und Faktor; `heel-binary-review.json` enthält alle 36 Threshold-/Zeilenfälle. Bericht aus gebundenen PNGs erneut vollständig nachgerechnet.

Gemessen wird die komplette sichtbare Unterlauf-/Pfoten-Aussenhülle, nicht eine erfundene innere Fell-/Gelenkgrenze. Vorläufige Vergleichskamera, Entwicklungsdaten, Quellenunsicherheit ±2 Pixel. Bei Threshold 128:

| Besitzergruppe / Quellenzeile | Vorher Δ links/rechts | V2 Δ links/rechts |
| --- | --- | --- |
| Near / 290.5 | −0.875 / +1.125 | −3.125 / +1.125 |
| Near / 298.5 | −0.875 / +1.125 | −3.875 / +1.125 |
| Near / 306.5 | +9.625 / +1.125 | −3.875 / +1.125 |
| Far / 290.5 | −4.125 / −3.625 | −4.125 / −3.625 |
| Far / 298.5 | −2.625 / −3.625 | −5.625 / −3.625 |
| Far / 306.5 | −1.125 / −3.875 | −8.625 / −3.875 |

Alle zwölf gezeigten Endpunktpaare liegen an echten sichtbaren Aussenrändern. Die Verschlechterungen bleiben erhalten, statt sie wegzumitteln.

## Ganze Brusttiefe als getrennte Hypothese

Die bereits lokal geprüfte Fronthöhe rechtfertigt keine pauschale Brustverkürzung. Ein neues kohärentes Tiefenexperiment verwendet den vollständigen geordneten Brustoperand und den ursprünglichen Torso-Kern. Eine invertierbare affine Scherung bewegt seine unterste Station um X=−0.30; sämtliche Y/Z-Werte, Topologie und Volumen des Operanden bleiben erhalten. Der endgültige Körper entsteht wieder durch eine echte Mesh-Union. Keine Rastertiefen pro Punkt, keine zusätzliche äussere Abdeckplatte.

Nur `body` wurde ersetzt. 31 andere Besitzer sind in beiden Zuständen byteinhaltlich identisch; alle Pivots/Eltern und die bestehende Starrtransformation geprüft. Kamera unverändert. Die Längsplatzierung ist eine bewusst bezeichnete Hypothese, keine gemessene verborgene Anatomie.

Der Original-Display-Sternumpunkt `(621.96,240.42)` war **keine nachgewiesene Objekt-/Hintergrundkante**: In der Quelle steht dort anderes Tierfell. Die Tiefenprobe ist deshalb ein Überdeckungs-/Volumenkontrollfall und darf nicht als numerischer Silhouettenfix ausgegeben werden.

Tatsächlicher Front-Alpha-Vergleich ist trotz exakt unverändertem operandseitigem Y/Z-Profil nicht bytegleich: 30 Pixel mit Alphaunterschieden, maximal 59; nur im Quellenfenster x194…218.5/y304.5…307.0. Bei Threshold 96 keine, bei 128 vier, bei 192 zwei binäre Pixelabweichungen. Nicht als völlig unveränderten Render verkaufen. Shading/innere Verdeckung verändern sich ebenfalls. Die Seiten zeigen einen neuen hinteren Überstand; Form bleibt abgelehnt.

## Wichtig: Frontbreite stammt aus Hinterbeinen

Der unabhängige Luna-Vergleich fand plausible globale Front-Aussenkanten, ordnete sie jedoch fälschlich der Schulter-/Brusthülle zu. Diese Empfehlung wurde **nicht umgesetzt**. Eine mechanische Schnittkontrolle durch die tatsächlichen vollständigen Meshes in der unveränderten Frontkamera identifiziert:

| Quellen-y | Äusseres x links/rechts | Tatsächliche Besitzer |
| --- | --- | --- |
| 200.5 | 134.853 / 278.147 | `hind_near_upper`, `hind_far_upper` |
| 240.5 | 135.239 / 277.761 | hintere Oberläufe |
| 280.5 | 137.209 / 275.791 | hintere Oberläufe |
| 320.5 | 140.547 / 272.453 | hintere Unterläufe |
| 360.5 | 143.121 / 269.879 | hintere Unterläufe |

Diese geometrischen Endpunkte stimmen mit den tatsächlich beobachteten gerasterten Aussenkanten auf ungefähr einen Abtastpixel überein. Es sind keine handgemalten Besitzer-IDs. Die zu breite Front darf somit nicht automatisch durch Verengen der vorderen Schulter repariert werden. Quellenbesitzer/Haltung und seitliches Hervortreten der Hinterbeine gemeinsam prüfen.

## Prüfungen

- 21 Tests der Fersen-/Unterlauf-/Kontur-/Swivel-Module frisch mit `unittest` bestanden. Der zunächst versuchte `pytest`-Aufruf hatte kein installiertes Modul und wurde nicht als Testlauf gezählt; keine Installation nötig.
- Sieben zusätzliche Tests Brustprofil/Tiefenkontrolle bestanden; drei neue Tiefentests zuvor gezielt rot wegen fehlender Implementierung. Operandprofil, invertierbare Affintransformation, unveränderte Eingaben/Kern, Nullkontrolle und ungültige Werte abgedeckt.
- Beide Fersenkandidaten aus den aktuellen Bauquellen erneut in Memory reproduziert und mit den gespeicherten Ruhe-/Displaymodellen identisch verglichen.
- 42 gebundene semantische Rendercaptures (28 Ferse + 14 Brusttiefe) rehashgeprüft; vier binäre Fersencaptures im neu berechneten Konturbericht mitgeprüft.
- Je letzter Fassung 64 geschlossene/verbundene Meshprüfungen und 62 statische Pivot-/Elternprüfungen. Keine Animationsfreigabe daraus ableiten.
- Ferse V2: realer GLB-Wiederimport 32 Besitzer / 2782 Dreiecke / Weltpunktfehler 0.0.
- Brusttiefe V1: realer GLB-Wiederimport 32 Besitzer / 2794 Dreiecke / Weltpunktfehler 0.0. Aktuelle BLEND-/GLB-/Meshhashes frisch gegengeprüft.
- `verify_umr_project_truth.py` frisch PASS. Die dortigen 8 Bones / 101723 Dreiecke betreffen den aktiven Silverfish und sind keine Ozelot-Qualitätswerte.

Brusttiefe V1 `rest-parts.json`: `976934d7e2c180f86c13744b8c9d13eeba1c134db883d95da668bd5439fc557e`.

Brusttiefe V1 `after-parts.json`: `d8ee978b77616fcbdc0a6609638d233f394826af6b8dbb85d43a3f4ef7483665`.

GLB: `f8a4aed146973abf7b2a0f30b7a9adcbb3959c75fb51474dea3ca559b23d88ce`.

## Referenzskill Revision 11

Vor Änderung beide betroffenen Dateien unter `ocelot_joint_heel_20260907_v2/skill-before/` gesichert. Diff geprüft: nur Revision 10→11 und ein begrenzter Absatz in `comparison-provenance.md`. Renderfarben sind bei Antialiasing keine sicheren diskreten Besitzer-IDs; echte binäre Tiefenmasken/Object-IDs prüfen und Messungen frisch an Bild/Mesh/Kamera binden. Keine Akzeptanzschwelle gelockert.

Strukturvalidator bestand. Luna-Gegenfälle erkennen gemischtes Rot/Grün nicht als sicheren gelben dritten Besitzer und unterscheiden Kiefer-/Hals-Überdeckung von einer globalen Aussenkontur. Die im Agentenvorschlag zusätzliche feste 3×3-Pixelregel wurde nicht übernommen. Der spätere falsche Schulterbesitzer zeigt ausdrücklich die verbleibende Grenze solcher Befolgungstests. **Keine Modellgewichte trainiert, keine 100-%- oder Generalisierungsgarantie.**

## Nächste Arbeit

Keine weitere isolierte Kappenschrumpfung und keine Schulterverengung anhand einer Hinterbein-Kontur. Fersen-V2 und Brusttiefe-V1 bleiben diagnostische Alternativen. Die vollständige Hals-/Brust-/Bein-Überdeckung inklusive tatsächlicher Pose auflösen, danach grosse Kopf- und übrige Formunterschiede weiter bearbeiten. Nicht die zentrale Fronthöhe nochmals blind verstellen. Gesamtgoal nicht abschliessen.
