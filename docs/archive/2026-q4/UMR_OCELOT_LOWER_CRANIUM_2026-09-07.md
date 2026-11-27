# Ozelot: Unterkopf und Wangen gemeinsam rekonstruiert

Status: **needs-change, nicht 1:1, keine Runtime-Promotion.** Das vollständige
Referenzziel bleibt aktiv. Diese Iteration ist keine Form-, Textur- oder
Animationsfreigabe.

## Tatsächliche Entwürfe

Alle Pfade sind relativ zum kanonischen Desktop-Worktree. Alle drei Versuche
gehen unmittelbar von `Modelle/Exports/ocelot_hind_profile_20260907_v1` aus;
dieser ist ebenfalls nicht als ganze Form freigegeben.

| Ordner unter `Modelle/Exports/` | Änderung | Ergebnis |
| --- | --- | --- |
| `ocelot_caudal_cranium_20260907_v1` | Ein vollständiges zusätzliches Unterkopfvolumen, in den bestehenden Kopf vereinigt | Untere Seitenkante tiefer, aber sichtbarer zweiter Wangenabsatz. Verworfen. |
| `ocelot_caudal_cranium_20260907_v2` | Dasselbe Prinzip über die ganze seitliche Schädelwand | Hintere Seite zusammenhängender; vorne weiterhin gestufte Wangen. Nicht als Lösung übernehmen. |
| `ocelot_lower_cranial_profile_20260907_v1` | Ganzen Kopf aus Schädel-/Wangenvolumen erneut gebaut; keine Vereinigung mit dem verworfenen alten Kopfmesh | Absätze reduziert; untere Front jetzt zu kastenförmig, genaue Wangen-/Schnauzenform weiter offen. |

Der letzte Versuch ersetzt nur den kompletten Besitzer `head`. Alle **31 anderen
Besitzer** sind in Ruhe- und Displaydatei exakt gleich zur Baseline, einschliesslich
Hals, Kiefer, Nase, Augen, Ohren, Körper, Beine, Pfoten und Schwanz. Ihre Erhaltung
ist ausdrücklich **keine** Bestätigung ihrer Form. Keine Laufzeitdateien,
handgemachten Texturen, Referenzbilder oder bestehenden Entwürfe ersetzt.

Die Schädelunterkante fällt im neuen Volumen von Z=1.59 bei X=1.49 über Z=1.53
bei X=1.76 nach vorne ab. Die beiden vollständigen Wangen wurden in diesen Verlauf
integriert. Diese Tiefen sind eine Konstruktionshypothese unter einer provisorischen
Kamera und angenommener Seitenbreite, keine eindeutig rekonstruierte Anatomie.

## Sichtprüfung und verbleibende Fehler

Main hat beim letzten Versuch das Original-Ganzkörperrender, den Kopf, die
Frontalvergrösserung und alle sechs Ruheansichten tatsächlich angesehen.
Dasselbe gilt für V2 der vorherigen Anbau-Methode. V1 wurde nur in Kopf-, Frontkopf-
und LEFT-Ausschnitten geprüft, nicht als vollständige Sechsansichten-Abnahme.

- Die übereinanderstehenden unteren Wangenabsätze sind im letzten Kopf reduziert.
  Stattdessen entsteht eine breite, sehr ebene untere Front. Sie ist nicht die
  fein gegliederte Wangen-/Schnauzenform der Vorlage.
- Kopf-/Augenausdruck, Stirn und Ohren bleiben abweichend. Der Erhalt bisheriger
  Augenpositionen beweist weder Öffnungsform noch Mimik.
- Hals-/Brustübergang bleibt keil- beziehungsweise plattenartig. Ober-/Unterläufe,
  Pfoten und Schwanz sind weiterhin offene Teile des Gesamtziels.
- Die dunkle Ruhe-Unterseite ist nur eingeschränkt lesbar. Die zusätzlichen
  Export-Kontrollbilder haben eigene Kameras und Aufhellung, keine Quellkalibrierung.
- Die flächigen Farben sind Diagnosematerialien, keine finale Felltextur.

## Vergleichsdaten und korrigierte Korrespondenz

Die ältere interne Punktfolge `(652,143), (683,151), (716,154)` darf nicht als
gesamte Kopf-Aussenkontur behandelt werden. Bei X=652 läuft das Tier bis unter
das alte Messfenster weiter; Kopf, Hals und innere Farb-/Überdeckungsgrenzen sind
dort zu trennen. Die Folge bleibt im neuen Bericht als **ungeprüfte interne
Witness-Folge** erhalten. Sie wurde nicht rückwirkend als bestätigte Kontur markiert.

Eine erneute read-only Pixelprüfung bestätigt die folgende äussere Grenze im
Original. Sie beschreibt die sichtbare gemeinsame Kopf-/Kiefer-/Schnauzenhülle,
nicht den alleinigen 3D-Besitzer `head`. Gold/Creme gegen grauen Hintergrund:
R−B >12, Fenster Y=100…179, Pixelzentren, zusätzlich Pixel unmittelbar darunter
angesehen. Markierungsunsicherheit etwa 2 px; Kamera-/Haltungsunsicherheit separat.

| Original X | Original unten Y | Baseline unten Y | Caudal V2 unten Y | Neuer Profilkopf unten Y |
| --- | ---: | ---: | ---: | ---: |
| 690.5 | 155.5 | 150.75 | 154.25 | 151.25 |
| 708.5 | 159.5 | 144.75 | 154.75 | 152.75 |
| 730.5 | 163.5 | 158.25 | 158.25 | 158.25 |
| 744.5 | 165.5 | 158.75 | 158.75 | 158.75 |

Kandidaten: tatsächliches `after-whole.png`, Crop `[-8,-8,846,374]`, Faktor 2,
Alpha ≥128, vollständiges lokales Fenster Y=110…189. Kontrollschwellen 96/192
verschieben einzelne Werte maximal um 0.5 Quellpixel. Diese Tabelle ist eine
lokale Gesamtalpha-Beobachtung, **kein Kopfbesitzer- oder Ähnlichkeitsnachweis**.
Bei X=680.5 ist beispielsweise auch der Hals als Kandidatenbesitzer relevant;
diesen Punkt nicht als isolierten Kopfparameter verwenden. Die neue zusammenhängende
Form ist nicht in allen Konturspalten näher als der verworfene V2-Ansatz.

Die generierte LEFT-Ansicht verlangt teilweise mehr Tiefe als das Original. Bei
X=480.5 liegt die Quelle unten bei 221.5, Baseline bei 205.75, beide Caudalversuche
bei 213.75. Daraus folgt keine globale Formverbesserung; die Wangenabsätze blieben
im Original/FRONT falsch. In FRONT ist die alleinige untere Kopf-Aussenkontur vor
Hals/Brust nicht sicher trennbar. Die von einem Reviewer genannten Y=235…275 sind
kein verifizierter Muzzle-Rand und wurden nicht als Bauziel verwendet.

## Nachgewiesener Cleanup-Fehler und enge Korrektur

Die ursprüngliche neue Caudal-Union lieferte zwei nahezu kollineare Dreiecke;
der unveränderte Validator lehnte sie mit `degenerate face head` ab. Eine zuerst
eingeführte globale Bereinigung mit Distanz 5e-5 entfernte die numerischen Sliver,
veränderte aber auch drei gültige ältere Dreiecke ausserhalb des Operanden
(alte Indizes 43, 319, 726 bei X>2.06).

Ein neuer echter Blender-Regressionstest schlug für beide Caudalmodi genau daran
fehl. Die Bereinigung ist jetzt bei einer erhaltenen Basismesh auf die tatsächlichen
Boolean-Operanden-AABBs plus numerische Distanz beschränkt. Dies ist keine
anatomische Bone-Zuweisung. Alle **578** geschützten Kronen-/Gesichtsdreiecke
einschliesslich Farbzuteilung bleiben nun exakt erhalten; Closure/positive
Verbindung bestehen. Der Defaultpfad ohne Cleanup bleibt unverändert.

V1/V2-Artefakte bleiben historisch mit der früheren globalen Bereinigung erhalten;
der neue Code hat sie nicht rückwirkend verändert. Der neue vollständige Profilkopf
benötigt **keinen** solchen Cleanup und validiert im normalen Builderpfad.

Ein BVH-Nächster-Punkt-Test meldete zunächst 0.0001253136 Abstand. Derselbe Fehler
tritt bereits beim Vergleichen des alten Mesh mit sich selbst auf, an einem
unveränderten schmalen Dreieck. Dieser Messfehler ist **kein** nachgewiesener
Geometrieversatz. Deshalb wurde der geschützte Bereich zusätzlich über exakte
Dreiecks-/Farbsignaturen geprüft, nicht durch Lockerung einer Formtoleranz.

## Verifikation

- Projekt-Wahrheitscheck bestanden. Seine Silverfish-Zahlen sind keine Ozelotdaten.
- 15 fokussierte Python-Tests bestanden: 5 Caudal-, 2 Provenienz-, 3 neue Profil-
  und bestehende Nasen-/Schädeltests. Neue Konstruktionstests zuerst gegen die
  fehlende Implementierung fehlgeschlagen, danach bestanden.
- Drei echte Blender-Cleanup-Regressionstests bestanden. Der Default-Sliverfehler
  bleibt reproduzierbar; die Schutzprüfung schlug vor der Scope-Korrektur fehl.
- Letzter Kandidat: 32 komplette Besitzer, 688 Kopfdreiecke, **2656 Gesamtdreiecke**;
  62 statische Pivots in Kind und Elternmesh eingebettet.
- Reale GLB-Datei erneut importiert: Namen, Eltern und Dreieckszahlen gleich,
  Weltpunktfehler **0.0** gegenüber gespeicherter Blender-Datei.
- Kopf-Ruhe→Display-Starrtransform: maximaler Vertexresidual
  `2.6645352591003757e-15`. Das beweist keine natürliche Bewegung.
- 14 aktuelle Capture-/Meshbindungen frisch gehasht; 28 ältere Bindungen der
  Caudalversuche ebenfalls geprüft. Quellbilder und Kamera unverändert.
- Builder pinnt nun beide Geometriedateien, Kamera und beide Referenz-PNGs.
  Im Depth=0-Pfad weist der Caudalbericht keinen tatsächlich ausgeführten Cleanup
  mehr vor. Vorhandene ältere Berichte wurden nicht umgeschrieben.
- **Nicht geprüft/freigegeben:** Animation, bewegte/extreme Gelenke, Blockbench,
  Minecraft, Hitbox, Performance, finale UV-/Felltextur oder volle Referenztreue.

```text
rest-parts.json a28c0e00fe9b0aaf076ef14eb6ca51f930de6a457796fb2bb7212d791654adef
after-parts.json c08043d92afe0259b36117c2f3d182ae325559d1c2f32a96c1d56d400defbab1
reference-display-pose.blend 8e6b0f03bcc8620d42ef571066c36407bcecb6baddafdded2f007fc1194c7f0f
reference-display-pose.glb bc44837653c873cd67c7cbdf64c330b5f0118985a3119d70c4cdd8ab3c14ee3e
```

## Nächster Formschritt

Die Wangen-/Schnauzenflächen als zusammenhängendes Profil weiter differenzieren,
ohne erneut unter den Kopf einen Anbau zu setzen. Zuerst den tatsächlichen
vorderen/seitlichen sichtbaren Besitzer und die innere Formkante kontrollieren;
keine Frontbreite aus Halsalpha oder Cremefarbe ableiten. Danach die übrigen
weiterhin abgelehnten Hauptregionen im Gesamtziel weiterbearbeiten.

Referenzskill Revision 11 praktisch angewendet: nach zwei misslungenen
Anbauvarianten den Aufbau gewechselt, falsche Korrespondenzen beibehalten und
als ungeprüft gekennzeichnet. Skilldateien in dieser Iteration nicht verändert;
die neue technische Rückfallprüfung liegt im Projekt. Keine trainierte oder
garantiert richtige Rekonstruktionsfähigkeit behauptet.
