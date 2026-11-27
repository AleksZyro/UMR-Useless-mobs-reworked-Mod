# Ozelot: unabhängiger Form-Neuaufbau

## Ziel und Grenzen

Unveränderte Referenz: `codex-clipboard-884b85e6-5c9c-484d-ab50-9d4206924145.png`,
830 × 358; SHA-256 `A41CA1BEB0F77D705B14FC0E9336A8267E2EEA13A48A7F30F653D9CA613F8712`.
Die v22-Form wurde vom Nutzer abgelehnt. Sie ist keine freigegebene Basis.

Neue Quelle: `tools/free_mesh/ocelot_rebuild.py`. Sie übernimmt keine
Geometrie aus `ocelot_reference_geometry.build_parts()` oder dessen Vorgängern.
Die gemeinsamen mathematischen Flächenhelfer bleiben erhalten.
Bearbeitung ausschliesslich in der echten Desktop-Kopie. Keine Runtime-Ersetzung,
kein Release, kein Commit/Push, keine Änderung am Referenz-Skill.

## Tatsächlich durchgeführte Formarbeit

| Kandidat | Beobachtung / Eingriff | Ergebnis / Grenze |
| --- | --- | --- |
| rebuild v1 | Neue vollständige Konturvolumen statt v22-Transformationen; graue Ansicht | Ganzes Modell im Bild; ferne Oberschenkel hoben beim Posieren den ganzen Hüftblock |
| v2 | Körperfeste Schulter-/Hüftansätze vom beweglichen oberen Bein getrennt | Schwarze koplanare Überlappungen sichtbar, verworfen |
| v3 | Aussenkonturen an gemeinsamen Übergängen bereinigt; 8° statt 12° Kamerahöhe | Schwarze Streifen in der Dreiviertelansicht weg; Kamera weiterhin erschlossen |
| v4 | Augen/Schnauze abgesenkt, vollständige starre Zehenvolumen | Seitenansicht findet abgetrennten Schwanzansatz; keine Freigabe |
| v5 | Schwanzwurzel innerhalb des Rumpfs, Ohrhöhe korrigiert | Seitenansicht zeigt Anschluss; eigener zuvor scheiternder Regressionstest besteht |
| v6 | 32° statt 25° Seitenwinkel, breitere Augen | Mehr sichtbare Stirn-/Gesichtsfront; kein kontrollierter Formvergleich mit früherer Kamera |
| v7 | Schnauzenspitze und Pfoten verkürzt, um projizierte Tiefe nicht doppelt zu zählen | Neuer Prüfkandidat, weiterhin keine 1:1-Freigabe |

Jeder Kandidat bleibt separat unter `Modelle/Exports/ocelot_reference_rebuild_20260903_vN/`.
Jeder Ordner enthält Quellkopien, Ruhemodell/GLB, separat posierte Szene und
Hintergrund-Renderings. Keine Ansicht ist ein nachträglich verzogenes Modellbild.

## Prüfungsumfang

Die neuen Tests prüfen geschlossene Flächenkanten, vorhandene Eltern, endliche
Koordinaten, Rückprojektion explizit markierter Konturpunkte, vollständige
Referenzrahmen-Abdeckung in der Ruhegeometrie und den Schwanzwurzel-Bounding-Bereich.
Die Rückprojektion prüft die Konstruktion gegen ihre deklarierten Punkte, **nicht**
eine unabhängige Bildähnlichkeit. Der Wurzeltest allein beweist keine exakte
Oberflächenüberschneidung; die Seitenansicht ist zusätzlich erforderlich.

Der Blender→GLB→Blender-Test prüft Weltpunkte, UV-Eckpunkte, Eltern und Dreiecke.
Alle Formberichte bleiben `form_approved=false` / `runtime_tested=false`.

Abschlussprüfung dieses Arbeitsstands: 26 fokussierte Tests bestanden,
Projekt-Wahrheitsprüfer bestanden. v7 exportiert 38 Meshobjekte mit 1328
Dreiecken; GLB-Rückimport besteht mit Weltpunktfehler 0.0. Fünf Ansichten
gerendert; Dreiviertel-/Front-/Rückansicht v7 betrachtet. Frontansicht zeigt
weiterhin einen zu einfach kastenförmigen Kopf; die posierten Knieübergänge
bleiben mechanisch. Keine Formfreigabe aus diesen technischen Resultaten.

## Offen, bevor der Skill fertig sein darf

- Form weiterhin `needs-change`: insbesondere feline Wangen/Stirn,
  Schulter-/Hüftübergänge, natürlicher Verlauf der hinteren Beine.
- Kamera und verdeckte Tiefen sind aus einem einzelnen Bild erschlossen.
  Keine globale Ähnlichkeitszahl und kein Versprechen mathematischer 1:1-Rekonstruktion.
- Statische IK-Vergleichspose ist **keine** geprüfte natürliche Animation.
- Keine fertige Felltextur/UV-Gestaltung. Die graue Formstudie überspringt den
  Form-Gate nicht durch attraktivere Farben.
- Kein aktueller Blockbench-UI-, Minecraft-, Hitbox- oder FPS-Nachweis.
- Bestehende Laufzeitressourcen unverändert; dieser Kandidat ist nicht im Spiel.

Nächster sinnvoller Schritt: Front-/Seiten-/Kopfansichten der aktuellen Form
gegen dieselben sichtbaren Referenzmerkmale prüfen und Wangen sowie die
Beinmassen weiter modellieren. Erst nach Formfreigabe individuelle Fellflächen,
danach echte animierte Gelenkprüfung und Runtime-Integration.
