# Ozelot – Schnauzenstudie nach Skill-Prüfung

Stand: 4. September 2026. Separater Kopfkandidat, **nicht 1:1, nicht für die Spielversion freigegeben**. Der installierte Referenzmodellierungs-Skill bleibt Revision 3; hier wurde sein Vorgehen an einem echten Modellfehler angewendet, kein KI-Modell trainiert.

## Tatsächliche Änderung

Nur `cheek_near` und `cheek_far` wurden als vollständige, geschlossene Teile neu aufgebaut. Ihre oberen inneren Konturen folgen versuchsweise dem Übergang unter der Nase, statt zwei gleichförmige Rechtecke zu bilden. Die übrigen 18 Teile, Eltern und Gelenkpunkte bleiben gegenüber dem eingefrorenen Kopfstand `ocelot_profile_head_20260904_v4` unverändert. Insbesondere keine unbelegte Augenverengung. Die bisherige Tiefenausdehnung X=2.15 bis 2.354 bleibt erhalten; sie ist dadurch nicht als referenzgetreu bestätigt.

Der erste Versuch `ocelot_muzzle_contour_20260904_v1` wurde wegen einer zusätzlichen Lücke über der Mundlinie verworfen. Die helle Fellgrenze nahe Bildzeile 146 war als Ende des Körpers übernommen worden. Die Sichtprüfung im Front- und Dreiviertelrender zeigte den Fehler. Ein neuer Test scheiterte mit einer Höhendifferenz von 0.024193548 Modell-Einheiten.

Im Kandidaten `ocelot_muzzle_contour_20260904_v2` reicht die untere Schnauzenfläche wieder bis zur vorhandenen Mundlinie bei Bildzeile 149. Der Anschluss-Test besteht. Die obere Kontur bleibt eine manuell erstellte Hypothese mit ungefähr ±2 Pixel Markierungsunsicherheit, keine automatisch gewonnene 3D-Wahrheit. Version v1 und das frühere Modell bleiben erhalten.

## Bilder

Unveränderte Vorlage, 182 × 174 Pixel:

![Originalreferenz](C:/Users/Andrin/AppData/Local/Temp/codex-clipboard-7e164648-3e07-40fa-ae57-1ca96f86d826.png)

Vorher – graue Formfassung:

![Vorherige Schnauze](C:/Users/Andrin/Desktop/Projekte/UMR/slime/.worktrees/corrupted-silverfish-v3/Modelle/Exports/ocelot_muzzle_contour_20260904_v2/before-front.png)

Neue Kontur mit wiederhergestelltem unteren Anschluss – gleiche Kamera und Beleuchtung:

![Neue Schnauzenform](C:/Users/Andrin/Desktop/Projekte/UMR/slime/.worktrees/corrupted-silverfish-v3/Modelle/Exports/ocelot_muzzle_contour_20260904_v2/after-front.png)

Referenzfarben auf der tatsächlichen neuen 3D-Geometrie; **nur eine Diagnose**, mit eingebrannten Bildschatten, vorläufiger Projektion und sichtbaren Übergängen:

![Dreiviertelansicht mit vorläufigen Referenzfarben](C:/Users/Andrin/Desktop/Projekte/UMR/slime/.worktrees/corrupted-silverfish-v3/Modelle/Exports/ocelot_muzzle_contour_20260904_v2/registered-head.png)

## Geprüft und offen

- 18 fokussierte Tests bestanden: sechs für den neuen Kandidaten, acht für den bisherigen Profil-Generator und vier für die Referenzregistrierung. Geschlossene Kanten, nicht degenerierte Flächen, überlappungsfreie Kappenprojektion, unveränderte übrige Teile, Eltern/Gelenkpunkte und unterer Anschluss geprüft. Diese Tests bewerten keine ästhetische Übereinstimmung.
- Echter Blender-GLB-Wiederimport von v2: 20 Teile, gleiche Eltern und Dreieckszahlen, Weltpunktfehler 0.0, UV-Fehler 2.98e-8. Technischer Durchlauf bestanden.
- Zusätzlich alle 12 PNGs decodiert und zehn Dokumentziele geprüft. Diagnose-GLB binär gelesen: genau die erwarteten 20 Mesh-Namen, keine Animationen, beide eingebetteten Quellbilder pixelidentisch mit den Originalen. Kein Browser-UI-Test.
- Neue Front-, Seiten- und Dreiviertelbilder direkt angesehen. Eine unabhängige Luna-Sichtprüfung von v1 bestätigte den fraglichen Ausschnitt; v2 wurde anschliessend lokal korrigiert und erneut gerendert.
- Projekt-Wahrheitsprüfer bestanden. Dessen Silverfish-Zahlen sind kein Ozelot-Modelltest.
- Kopf-/Wangenform und abgesetztes Kinn bleiben gegenüber der Vorlage unzureichend angenähert. Die Nase wirkt im grauen Render weiterhin keilartig. Die Tiefen aus der kleinen Frontquelle sind nicht eindeutig bestimmbar; Referenzkamera nicht kalibriert. Keine Aussage, dass alle sechs Ansichten übereinstimmen.
- Keine finale Felltextur, keine Animations-, Blockbench-UI- oder Minecraft-Prüfung in diesem Durchgang. Körper, Spielressourcen und bestehende Animationen wurden nicht ersetzt.

## Reproduzierbare Dateien

- [Generator](C:/Users/Andrin/Desktop/Projekte/UMR/slime/.worktrees/corrupted-silverfish-v3/tools/free_mesh/ocelot_muzzle_contour.py)
- [Tests](C:/Users/Andrin/Desktop/Projekte/UMR/slime/.worktrees/corrupted-silverfish-v3/tools/free_mesh/test_ocelot_muzzle_contour.py)
- [Editierbare Kopfform](C:/Users/Andrin/Desktop/Projekte/UMR/slime/.worktrees/corrupted-silverfish-v3/Modelle/Exports/ocelot_muzzle_contour_20260904_v2/head-candidate.blend)
- [Form-GLB ohne Animation](C:/Users/Andrin/Desktop/Projekte/UMR/slime/.worktrees/corrupted-silverfish-v3/Modelle/Exports/ocelot_muzzle_contour_20260904_v2/head-candidate.glb)
- [Kopf mit vorläufigen Referenzfarben](C:/Users/Andrin/Desktop/Projekte/UMR/slime/.worktrees/corrupted-silverfish-v3/Modelle/Exports/ocelot_muzzle_contour_20260904_v2/reference-registration.blend)
- [Wiederimport-Prüfbericht](C:/Users/Andrin/Desktop/Projekte/UMR/slime/.worktrees/corrupted-silverfish-v3/Modelle/Exports/ocelot_muzzle_contour_20260904_v2/head-roundtrip.json)

Original-Frontcrop SHA256: `cf97d6bd7c1a388b7484748213827d95b83f6fec216920b37b0a41cef0588797`.
Unveränderte Sechsansichten-Quelle SHA256: `f9671b5ead5066cee9560f3e0f651a74afc79dbe14b448c249785f8c42b7d120`.
Eingefrorene Basisgeometrie SHA256: `5f65286bcd492602ba6d0134793d477ec140b921bcaed2f223cf294aa49f4133`.

Lerneffekt für weitere Durchgänge: Farbgrenzen nicht als Löcher modellieren. Bei zusammenhängenden Körperteilen Anschlussbedingungen vor und nach einer lokalen Konturänderung testen. Nach diesen beiden Versuchen nicht ungeprüft weiter verformen: als Nächstes Kinn-/Wangenanschlüsse mit mehreren tatsächlichen Quellansichten und klar getrennten Farb-/Formmarkierungen beurteilen.
