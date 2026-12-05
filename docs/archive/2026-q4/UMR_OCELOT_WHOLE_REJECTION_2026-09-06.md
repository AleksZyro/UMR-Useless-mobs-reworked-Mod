# Ozelot: abgelehnte Gesamtform

Status: **needs-change, vom Nutzer abgelehnt**. Kein neuer Formkandidat in dieser Prüfung. Keine vorhandene Datei gelöscht oder Laufzeitressource ersetzt.

## Warum die bisherigen Teilkorrekturen nicht genügten

Der Nutzer beanstandet Schwanz, Pfoten/Füsse, Nacken/Hals und den gesamten Kopf. Die aktuelle Datei `Modelle/Exports/ocelot_nasal_transition_20260906_v1/after-parts.json` wurde mit `before-parts.json` vollständig nach Besitzern verglichen: Nur `head` unterscheidet sich; 26 andere Besitzer sind exakt unverändert. Das erklärt, warum eine weitere Änderung am Nasenansatz die weiterhin bestehenden Ganzkörperfehler nicht beheben konnte. Die früheren Struktur- und Exporttests belegen keine Formfreigabe.

## Angesehene Quellen und tatsächlicher Kandidat

Alle folgenden relativen Pfade beziehen sich auf diesen kanonischen Worktree.

- Dominante Originalvorlage: `Modelle/Exports/ocelot_nasal_transition_20260906_v1/reference-original.png`, 830 × 358, SHA-256 `a41ca1beb0f77d705b14fc0e9336a8267e2eea13a48a7f30f653d9ca613f8712`.
- Ergänzendes generiertes Ansichtenblatt: `Modelle/Exports/ocelot_nasal_transition_20260906_v1/reference-sixview.png`, 1536 × 1024, SHA-256 `f9671b5ead5066cee9560f3e0f651a74afc79dbe14b448c249785f8c42b7d120`. Keine nachgewiesen konsistente orthografische Vermessung.
- Abgelehnter Display-Snapshot: `Modelle/Exports/ocelot_nasal_transition_20260906_v1/after-parts.json`, SHA-256 `27baf79c8988a339b23328b0edb06ce78b3176fd02d034af0bfb79b97744102a`.
- Zuvor gezeigtes Ganzkörperbild: `Modelle/Exports/ocelot_nasal_transition_20260906_v1/checks/right.png`. Diagnosekamera, nicht die Hauptreferenzkamera.
- Frischer Ganzkörperbeleg: `Modelle/Exports/ocelot_whole_rejection_20260906_v1/rejected-whole-unclipped.png`, 1916 × 844, SHA-256 `2ca4b1887fbdb0f65d3b5e31702b5147e48d74fa3fcf729b552abaa38c05aaac`. Tatsächliche unveränderte Geometrie, keine projizierte Referenztextur oder Bildretusche.

Der neue Render verwendet `scene_for` und `framed` aus `tools/free_mesh/blender_connected_head_review.py`, Blender 4.5.9 im Hintergrund, Eevee, die Displaypose und die gespeicherte Hauptkamera. Quelle der Kamera: `ocelot_nasal_transition_20260906_v1/camera-fit.json`, SHA-256 `f888be116e83884a70ae3002b73691f0cd8219eb2f5c0b9dc86a9a4ecde23f47`. Ausschnitt in Quellkoordinaten `[-64, -32, 958, 422]`, einheitlicher Renderfaktor 2. Alle 27 Modellbesitzer sichtbar geschaltet; Boden verborgen, transparente Umgebung, flache Diagnosematerialien. Kein finales Fell.

Die Kamera und Referenzpose bleiben **vorläufig**, nicht als vollständig quellkalibriert bestätigt. Die Ansichten dienen deshalb einer qualitativen Fehlersichtung, nicht einem globalen Ähnlichkeitswert. Ein erster engerer Render `rejected-whole-source-camera.png` schnitt die Schwanzspitze ab und ist kein vollständiger Formbeleg. Der zweite Render erweitert nur den Bildausschnitt, nicht die Form oder das Seitenverhältnis. Der versehentliche absolute Blender-Ausgabepfad der ersten PNG wurde durch Verschieben dieser einzelnen neu erzeugten Datei in den Diagnoseordner korrigiert.

## Offene Formabweichungen

| Region | Beobachtung im Vergleich | Herkunft / nächste notwendige Änderung | Status |
| --- | --- | --- | --- |
| Schwanz | Die grobe Segmentkette trifft die fein gegliederte, gebogene Referenzform nicht. Fellringe fehlen zusätzlich als Materialmerkmal; sie dürfen nicht mit Gelenken verwechselt werden. | `ocelot_geometry.py` baut sechs Segmente aus sieben Mittelpunkten. Bei einem Neuaufbau tatsächliche obere/untere Kontur und Querschnitte heranziehen, statt bloss diese Kette weiterzuverwenden. Keine aus diesem vorläufigen Vergleich behauptete exakte Breitenkorrektur. | Abgelehnt, unverändert. |
| Alle vier Pfoten | Breite keilartige Endstücke statt der kompakten, klar gegliederten Pfotenansicht der Vorlage. Zehenlinien können teils Textur sein; nicht jedes dunkle Pixel als Einschnitt extrudieren. | `ocelot_contour_volumes.paw_volume` verwendet vier Querschnitte. Ganze Pfote mit Ferse, Ballen, Zehenfront und passendem Anschluss anhand der sichtbaren Grenzen neu konstruieren. Ruhepose, Referenzstellung und Sohlenkontakt getrennt beurteilen. | Abgelehnt, unverändert. |
| Nacken/Hals | Sichtbarer langer keilartiger Übergang zwischen Schulter und Kopf; das zusammenhängende Hals-/Brustprofil der Vorlage wird nicht getroffen. | `ocelot_neck_transition.build` verwendet fünf Loft-Ringe mit ausdrücklich inferierter Tiefe. Hals, Schädelansatz und Brust zusammen prüfen; keine zusätzliche Anschlussplatte auf den unveränderten Keil setzen. Verdeckte Tiefe ist keine Messung. | Abgelehnt, unverändert. |
| Gesamter Kopf | Grosse flache Schädelseite, aufgesetzt wirkende Gesichtselemente und nicht passender Wangen-/Kieferabschluss. Eine korrigierte Nasenwurzel löst diese Gesamtform nicht. | `blender_ocelot_muzzle_review` ersetzt in der letzten Iteration nur die Kopfgeometrie lokal am Nasenansatz. Schädel, Ohrenansätze, Gesichtsflächen, Schnauze und Kieferanschluss müssen als zusammenhängender Entwurf neu bewertet werden; kein weiteres isoliertes Lippen-/Nasendetail als Ganzkopffix ausgeben. | Vom Nutzer insgesamt abgelehnt. |

Die Tabelle ist eine qualitative Diagnose, keine abgeschlossene Rekonstruktion oder numerische Breitenmessung. Die Originalvorlage ist der Zielentwurf; frühere Kandidaten sind keine neuen Referenzen. Widersprüche zwischen generierten Ansichten dürfen nicht durch unsichtbar verzogene Geometrie kaschiert werden.

## Konsequenz für die weitere Arbeit

Die bisherige Folge kleiner lokaler Korrekturen wird nicht als erfolgreiche Rekonstruktion fortgeführt. Ein weiterer Kandidat benötigt einen materiell anderen, zusammenhängenden Profilaufbau der beanstandeten Regionen und einen vollständigen Vergleich vor Detailarbeit. Die bisherigen Formkonstanten sind Annahmen, keine geschützte richtige Anatomie. Vollständige Bauteil-/Bone-Zuordnung muss erhalten bleiben, aber abgelehnte Form und falsche Annahmen nicht.

Mit der bisherigen Methode wurde die geforderte 1:1-Qualität nicht erreicht. Mehr Skill-Regeln oder technische Tests garantieren sie nicht. Wenn kein belastbarer Neuaufbau gelingt, muss diese Fähigkeitsgrenze ausdrücklich genannt werden, statt wieder eine Nase zu verändern und die übrigen Fehler mitzuschleppen. Unbekannte Flächen können aus einzelnen Bildern nicht eindeutig wiedergewonnen werden; das rechtfertigt die sichtbaren Fehler jedoch nicht.

In dieser Prüfung: Originale und tatsächliche Geometrie angesehen, Erzeugung und unveränderte Besitzer geprüft, Ganzkörper neu gerendert, Ablehnung festgehalten. **Noch nicht behoben:** alle vom Nutzer beanstandeten Regionen. Keine Animation, kein Blockbench- oder Minecraft-Test und kein Skill-Training durchgeführt.
