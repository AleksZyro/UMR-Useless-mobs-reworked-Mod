# Ozelot – echte Kopfänderung nach sichtbaren Merkmalen

## Quelle, Ziel und Schutz

- Nutzerauftrag: den besprochenen Rekonstruktionsweg so gut wie möglich umsetzen.
- Unveränderter Frontcrop: `C:/Users/Andrin/AppData/Local/Temp/codex-clipboard-7e164648-3e07-40fa-ae57-1ca96f86d826.png`, 182×174 Pixel, SHA-256 `cf97d6bd7c1a388b7484748213827d95b83f6fec216920b37b0a41cef0588797`.
- Zusätzlich betrachtetes Sechsansichtenblatt: `codex-clipboard-059d1e06-46dc-400d-ae6c-e084a4dc6f5c.png`. Kameras dieser Ansichten weiterhin nicht gemeinsam kalibriert.
- Alter Kopf: `Modelle/Exports/ocelot_integrated_face_20260904_v1/`. Alter Dreiviertelrender SHA-256 `4ca981b5c7a085dbd806b65cbe98f9deac977865767581352a38f618359ce016`.
- Neuer isolierter Kopf: `Modelle/Exports/ocelot_feature_head_20260904_v3/`. v1/v2 des Versuchs erhalten, keine Produktionsressource, Textur oder Animation ersetzt.

## Tatsächliche Beobachtung statt pauschaler Formschätzung

Grüne Pixel aus zwei fest begrenzten Augenregionen des Originalcrops ausgewertet.
Kriterium G>1.25R, G>1.2B, G>42; dies erkennt eine Farbe, nicht automatisch Anatomie
oder Tiefe. Schatten, Pupille und Reflexion beeinflussen die Maske. Die durch den
Hash geschützte Quelle wird weder umgemalt noch geometrisch verzerrt.

| Iris | Originalgrenzen (x0,y0,x1,y1) | Alter sichtbarer Render | Neuer sichtbarer Render |
| --- | --- | --- | --- |
| Bildlinks | 71,94,94,112 | 58,90,85,109 | 71,94,94,111 |
| Bildrechts | 123,94,146,112 | 132,90,159,109 | 123,94,146,111 |

Der sichtbare Iris-Maskenfehler fällt in **einer vorläufigen Frontkamera** von
0.82155 auf 0.30513. Das ist kein Gesamtähnlichkeitswert. Der verbleibende Fehler
zeigt, dass sogar diese lokale Farbe noch nicht pixelidentisch ist. Die reale
Vorlage enthält 289 bzw. 301 erkannte grüne Pixel.

Die CPU-Sichtbarkeitsprüfung berücksichtigt den Schädel, Lider und Pupillen als
Verdecker. Dadurch wird kein unsichtbarer Iriswürfel als passend gezählt. Neues
Modul: `tools/free_mesh/ocelot_feature_head.py`; keine generische KI behauptet.

## Unterschiedsliste und tatsächliche Änderungen

| Bereich | Vorher beobachtet | Umsetzung | Weiter offen |
| --- | --- | --- | --- |
| Augen | Iris zu weit aussen und zu hoch | Lage und Grenzen aus Originalpixeln, helle Seitenflächen, feinere Pupille | Genaue Lidkante, Pixelverläufe und Beleuchtung |
| Nase/Schnauze | Breiter Nasenquader, tiefe und hohe Schnauzenblöcke | Schmalere nach unten zulaufende Nase, kürzere Schnauzenpolster, schmaleres Kinn | Tiefen sind erschlossen, nicht aus mehreren kalibrierten Bildern gelöst |
| Schädel | Starrer Dachbalken und kantige Wangenplatten-Anmutung | Zusammenhängende gestufte Frontschale, lokale Augenvertiefungen, schräger Nasenübergang | Genaue Stirn-/Wangenvolumina und Gesamtsilhouette noch nicht freigegeben |
| Ohren | Aufrechte Klötze ohne klare Innenfläche | Ganze geschlossene Ohrmuschel mit wirklicher Vertiefung; innen liegende farbige Fläche bleibt Kind des Ohres | Neigung und Kontur bleiben angenähert |
| Kopfseiten | Erste neue Version zeigte Streifen, zweite verdrehte Quads | Vorder-/Mittel-/Rückringe mit ebenen Seitenstreifen | Unabhängige Seiten-/Draufsichtkalibrierung fehlt |

Der Referenzmodellierungs-Skill führte zur getrennten Prüfung von Form und Farbe.
Die Farbstudie verwendet nur flächige Materialfarben, keine aufgeklebte Bildvorlage
und keine behauptete finale Felltextur. Alle anatomischen Komponenten bleiben
geschlossen; sichtbare Farbmarkierungen sind sehr dünne Diagnoseelemente mit
starrer Elternzuordnung, kein fertig optimiertes Spielmodell.

## Gefundene und korrigierte Fehler während der Prüfung

1. Ohrinnenflächen lagen zunächst hinter dem geschlossenen Muschelboden:
   Sichtbarkeitstest zeigte 0 Pixel. Position innerhalb der Vertiefung korrigiert;
   danach sichtbar. Nicht lediglich ein Renderproblem.
2. Blender behandelt den Orthomassstab bei diesem Bildformat horizontal. Der
   zunächst verwendete Wert 174/124 wich an drei Kontrollpunkten bis 2.572 Pixel
   von der CPU-Projektion ab. 182/124 und explizites horizontales Sensor-Fit
   reduzieren diesen technischen Unterschied auf ca. 0.000054 Pixel. Das prüft
   zwei eigene Renderer gegeneinander, **nicht die unbekannte Originalkamera**.
3. Nicht ebene Seitenquads erzeugten sichtbare Dreiecks-/Schattenstreifen. Neuer
   Regressionstest reproduzierte die Nichtplanarität; Seitenringe korrigiert.

## Verifikation und Grenzen

- Sechs neue Testfälle: Referenzmaske/Hash, geschlossene Geometrie/Eltern,
  sichtbare Irisgrenzen, Schnauzentaper/Ohrtiefe, sichtbarer Ohreinsatz und ebene
  Seitenstreifen. Tests für neue Funktionen bzw. die zwei gefundenen Fehler
  zunächst fehlgeschlagen, nach Änderung bestanden.
- `blender_feature_head_review.py` erstellt echte graue Vorher-/Nachher-Render
  mit gleichen Kameras/Lichtern, danach eine separate Farbstudie. Die Frontkamera
  enthält eine eigene Projektionsassertion. Seiten- und Dreiviertelkameras dienen
  der Formprüfung, nicht einem bereits bewiesenen Referenzmatch.
- `verify_head_roundtrip.py` prüft tatsächlichen Blender→GLB→Blender-Transfer.
  Das Ergebnis steht getrennt in `head-roundtrip.json` beim jeweiligen Kandidaten.
- Finaler v3-Prüflauf: 27 enge Tests bestanden. Export-Wiederimport bestätigt
  20 Teile, gleiche Hierarchie/Dreiecke, maximalen Weltpunktfehler 0.0 und
  UV-Eckpunktfehler 2.98e-8. Die v3-Front-, Seiten-, Drauf- und Dreiviertelbilder
  wurden direkt angesehen: Ohreinsatz sichtbar und verdrehte Seitenquads
  beseitigt, aber Schädel-/Wangenform und Fell noch nicht referenzgetreu.
- Vergleich ist eine statische lokale HTML-Datei ohne Skripte. Einzelbilder
  werden direkt geprüft; keine neue Browser-UI-Prüfung behauptet.
- Nicht fertig: vollständige Referenzform, sechs kalibrierte Ansichten, Fell/UV,
  riggierte Bewegungen, Minecraft-Laufzeit, Hitbox oder Performance. Der übrige
  Ozelot-Körper wurde in diesem Schritt nicht verändert. Kein Commit/Push/Release.

Reproduzierbarer enger Testlauf aus dem aktiven Worktree:

```powershell
& 'C:/Users/Andrin/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe' -B -m unittest tools.free_mesh.test_ocelot_feature_head -v
```
