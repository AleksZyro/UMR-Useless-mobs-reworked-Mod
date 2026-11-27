# Husk: Kopfrelief statt grober Voxel-Farbflächen

## Bezug und Umsetzung

Die vorhandene Frontreferenz unter
`Modelle/Exports/rooted_husk_v1/tripo_input/front.png` zeigt tiefe dunkle
Augenhöhlen, vorspringende Nase, Wurzelbrauen und gegliederte Kieferform.
Der alte native Kopf verliert diese Merkmale bereits im lokalen Kontaktbogen;
es ist nicht allein ein Fehler des Minecraft-Renderers.

`author_husk_head.py` ersetzt ausschliesslich die Geometrie im `head`-Bone.
Neuer separater Kandidat: `Modelle/Exports/geckolib_head_candidate/rooted_husk`.
30 zusammenhängende starre Kopf-Cuboids: Schädel, Hinterkopf, Stirn,
Augenhöhlen, Brauen, Nase, Wangen, Mundvertiefung, Kinn, Kiefer, Wurzelspitzen
und sparsame Rindenleisten. Sämtliche Teile bleiben an einem Kopf-Bone;
keine Vertex-Verformung oder an der Halsgrenze zerschnittenen Würfel.
Die Gesichtsmerkmale liegen ausdrücklich auf Autorenachse `-Z`.

Rumpf, Gliedmassen, Hals, Hierarchie, Pivots, Axtanker, Textur und Idle-Clip
bleiben unverändert. Die bestehende 16×16-Farbpalette wird wiederverwendet,
keine handgemachte PNG ersetzt. Gesamtmodell: 554 statt 645 Cuboids,
unverändert 19 Bones. Dies ist weniger Geometrie, noch kein FPS-Messwert.

## Export und Schutz

Installierte originale Blockbench-5.1.6-/GeckoLib-Exportfunktionen erzeugen
Geometrie und Animation. Keine neue Editor-UI-Prüfung behauptet.
Der Runner lädt diesen Kandidaten nur mit `-Mob rooted_husk -HeadStudy`.
Ohne diesen Schalter bleibt die vorherige Baseline reproduzierbar.

Tests prüfen Schutz aller anderen Teile/PNGs/Clips, eindeutige Eigentümer,
zusammenhängende Kopfgeometrie, vorliegende Nase/Brauen gegenüber vertieften
Augen sowie Abweisung unzulässiger QA-Optionen. Tests wurden zuerst rot
ausgeführt; anschliessend bestehen 140 fokussierte Tests.

## Tatsächlicher Clientlauf

`Modelle/Exports/model_qa/rooted-husk-gecko-head-20260903` bestand in
1m 17s mit zwölf framegebundenen Aufnahmen. Der Audit bestätigt 19 Bones,
fünf bewegte Idle-Tracks und einen Axt-Zeichenaufruf je Frame. Eingaben vor
dem Start gesichert, danach gegen die gebauten Ressourcen verglichen.

Front, Rücken und Seite 60 visuell betrachtet: Augenhöhlen/Nase/Brauen nur
an der Vorderseite; sichtbare Nase weist in der Seitenansicht in Richtung
der blauen Blicklinie. Keine abgetrennten Kopfstücke in diesen Bildern.
Kein Bewegungs-/KI-Nachweis allein durch eine übereinstimmende Blicklinie.
Die rote Hitbox-Augenhöhenlinie verdeckt einen Teil der Augenregion;
die endgültige Nahansicht benötigt zusätzlich eine Aufnahme ohne Overlay.
Rückseite und Schädelseiten bleiben farblich zu flächig, Rumpf weiterhin grob.
Das wurde nicht als hohe Gesamtqualität oder Release-fertig gewertet.

## Nicht abgeschlossen

Der Kopf-Neuaufbau allein ist keine Qualitätsfreigabe des gesamten Husks.
Rumpfanatomie und Texturdetails, unabhängige Kopfbewegung, offizielle Lauf-,
Angriffs-, Treffer- und Todesclips sowie Griff-/Kontakt-/Hitbox-Gates bleiben
offen. Keine Produktionsübernahme, kein Push oder Release.
