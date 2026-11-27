# Ozelot-Gesamtprofil – Umsetzungsplan

> **For agentic workers:** Umsetzung hier im bestehenden Worktree, nur abgegrenzte Luna-Teilaufgaben. Keine Commits oder Laufzeitänderungen. Alte Kandidaten bleiben erhalten.

**Goal:** Einen tatsächlich neu aufgebauten Formkandidaten für alle aktuell abgelehnten Regionen erstellen und an der unveränderten Vorlage prüfen; 1:1 bleibt das Ziel, keine zugesicherte Eigenschaft.

**Architecture:** Kopf mit zusammenhängendem, anatomisch gegliedertem Flächennetz statt einer weiteren lokalen CSG-Nasenkorrektur. Hals als zugehöriges vollständiges Anschlussvolumen. Schwanz aus neu abgelesenem Verlauf und vollständigen kurzen Segmenten; alle vier Pfoten als zusammenhängende Fersen-/Ballen-/Zehenvolumen. Vorläufige Kamera unverändert, Ruhe- und Displaypose getrennt, echte Blender-Renders und statischer GLB-Wiederimport.

**Tech Stack:** Vorhandenes lokales Python/NumPy, Blender 4.5.9 im Hintergrund, bestehende Mesh- und Renderhelfer. Kein Download, keine Bildretusche oder Texturprojektion.

## Aufgaben und Zuständigkeit

- [x] Hauptaufgabe: `tools/free_mesh/ocelot_whole_head_rebuild.py` mit `build_head_neck(previous_rest_parts)`; neue Kopf-/Hals-/Kiefergeometrie und vollständige Augen/Ohren/Nase liefern. Sparse semantische Flächen, keine Pixelraster mit erfundenen Einzeltiefen.
- [x] Luna Schwanz: `ocelot_tail_profile_rebuild.py`, `build_tail(camera, previous_display_parts) -> (parts, evidence)`; separate geschlossene kurze Segmente mit Kettenhierarchie. Kamera und irreführende Residualbezeichnung nach Hauptprüfung korrigiert.
- [x] Luna Pfoten: `ocelot_paw_profile_rebuild.py`, `build_paws(camera, previous_display_parts) -> (parts, evidence)`; vier vollständige Pfoten, keine aufgespaltenen Zehenplatten.
- [x] Tests zuerst in jeweils `test_*.py`: fehlender Builder, geschlossene/zusammenhängende Flächen, endliche Punkte, nicht entartete Dreiecke, korrekte Eigentümer und Gelenkanschlüsse. 15 fokussierte Tests bestehen; diese messen keine Referenzähnlichkeit. Nicht jede spätere visuelle Profiländerung wurde durch einen neuen roten Test eingeführt.
- [x] Hauptaufgabe: `blender_ocelot_whole_rebuild.py` integriert getrennte Ausgaben in einen neuen exklusiven Exportordner; vorhandene starre Ruhe-/Displayabbildungen werden erhalten, neue Schwanzsegmente verwenden die Körperabbildung.
- [x] Original, alter und neuer Ganzkörper: identische gespeicherte Hauptkamera, vollständiger gemeinsamer Ausschnitt. Zusätzlich Kopf/Nacken, Pfoten und Seiten-/Frontkontrollen; sechs Ansichten der Ruhepose getrennt beschriften.
- [x] Tatsächliche Bilder geprüft, Folgefassungen gebaut; keine Gesamtfreigabe. Wiederkehrende Kopffehler bleiben trotz geändertem Flächenaufbau, weitere gleichartige lokale Patches pausiert.
- [x] GLB-Wiederimport, Quellen-/Capture-Hashes und Anschlussprüfung bestanden; keine Modressource ersetzt.
- [ ] Visuelle 1:1-Anforderung / Nutzerfreigabe: **nicht erreicht**. Details in `docs/UMR_OCELOT_WHOLE_PROFILE_2026-09-06.md`.

## Evidenz und offene Annahmen

Dominante Vorlage: `ocelot_nasal_transition_20260906_v1/reference-original.png`, SHA-256 `a41ca1beb0f77d705b14fc0e9336a8267e2eea13a48a7f30f653d9ca613f8712`.

Vorher: `ocelot_nasal_transition_20260906_v1/after-parts.json`, SHA-256 `27baf79c8988a339b23328b0edb06ce78b3176fd02d034af0bfb79b97744102a`.

Die Sechsansichten sind ergänzende generierte Referenzen, keine garantiert konsistente Vermessung. Verdeckte Tiefe, Kamerakalibrierung und einige Farb-/Geometriegrenzen bleiben unsicher. Neue Flächen sind überprüfbare Konstruktionshypothesen, keine aus Tests wiedergewonnene Anatomie.
