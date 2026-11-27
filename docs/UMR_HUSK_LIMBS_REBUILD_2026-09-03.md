# Husk: einzelne starre Gliedmassen statt 418 Voxel-Cuboids

## Umsetzung

`author_husk_limbs.py` baut ausschliesslich die zwölf bestehenden
Arm-/Bein-Bones neu: Ober-/Unterarme, Hände, Oberschenkel, Unterschenkel
und Füsse jeweils links/rechts. 54 neue vollständige Cuboids ersetzen
418 alte Gliedmassen-Cuboids. Der gesamte Kandidat besitzt damit
126 Cuboids und unverändert 19 Bones.

Geneigte Oberarme, Schulterkappen, Ellenbogen, Knie und Schienbeine machen
die Gelenkfolge deutlicher. Hände erhalten Daumen und drei Fingerformen,
Füsse flache Sohlen und drei Zehenformen. Finger/Zehen bleiben feste Teile
ihres Hand-/Fuss-Bones, keine eigenständige Fingeranimation behauptet.
Alle Teile bleiben starr, ohne Vertex-Deformation oder geometrisches
Zerschneiden beim Animieren.

Kopf, Rumpf, Hierarchie, Pivots und Axt-Anker, PNG und Idle-Clip bleiben
erhalten. Der Kandidat liegt getrennt unter
`Modelle/Exports/geckolib_husk_limb_candidate/rooted_husk`.
Offizieller installierter Geometrie-/Animationsexport erfolgreich.

## Prüfungen

- Jeder Gliedmassen-Bone besitzt eine zusammenhängende Cuboid-Komponente.
- Eltern- und Kindgeometrie enthalten den jeweiligen Gelenkdrehpunkt mit
  mindestens 0,2 Modellpixel Innenabstand. Das ist ein Anschlussnachweis,
  keine vollständige Extremposen-/Durchdringungsprüfung.
- Alle nicht betroffenen Elemente, Pivots, Texturen und Clips bleiben gleich.
- Vorhandene Kandidatenverzeichnisse werden nicht überschrieben.
- Expliziter QA-Modus benötigt Husk, `HeadStudy`, `BodyStudy` und `LimbStudy`.

Vor Implementierung 14 erwartete Testfehler, danach 16 gezielte Tests grün.
Die Verringerung der Geometrie ist messbar, aber noch keine FPS-Messung oder
Begründung für eine visuelle Freigabe.

## Offen

Echter unsichtbarer Clientlauf `rooted-husk-gecko-limbs-20260903` erfolgreich
in 1m 16s, zwölf aktuelle Bilder und framegebundene Bone-Snapshots.
19 Bones, fünf vorgesehene bewegte Idle-Tracks, ein Axt-Zeichenaufruf je
Bild bestätigt. Front ohne Overlay und Seite 60 angesehen: schlankere,
sichtbar gegliederte Gliedmassen, keine abgelösten Teile in diesen Ruheposen;
Axtgriff an der Hand sichtbar. Keine pixelgenaue Griff-/Angriffsfreigabe.
Körper wirkt noch glatt/holzpuppenartig; Materialqualität bleibt unzureichend.
169 fokussierte Tests bestanden vor zusätzlicher Archivserie als Regression.

Material-/Rindendetails, vollständige native Lauf-/Kampf-/Treffer-/Todesclips,
exakter Griff beim Angriff, alle Extremposen und allgemeine Hitbox-Gates.
Keine neue Blockbench-UI-Prüfung oder dauerhafte Produktionsübernahme.
Kein Commit, Push oder Release.
