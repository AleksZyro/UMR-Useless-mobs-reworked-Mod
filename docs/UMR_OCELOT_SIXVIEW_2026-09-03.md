# Ozelot – gemeinsamer Sechsansichten-Kandidat

Die neu angehängte Datei `codex-clipboard-059d1e06-46dc-400d-ae6c-e084a4dc6f5c.png` ist auf Nutzerwunsch die Hauptvorlage. Quelle und SHA-256 stehen im `sixview-report.json` jeder Ausgabe. Frühere Dreiviertel-Kandidaten bleiben erhalten.

## Umsetzung

- Neue Quelle `tools/free_mesh/ocelot_sixview_geometry.py`: Seitenkonturen direkt aus der RECHTS-Ansicht, separate Breite aus VORNE. Keine geerbte Dreiviertel-Displaypose. 41 geschlossene, hierarchisch getrennte Teile.
- Quelle `tools/free_mesh/blender_ocelot_sixview.py` rendert dasselbe unveränderte Modell aus sechs Achsenrichtungen. Kein Sichtbarkeitswechsel einzelner Körperteile, keine bildabhängige Verformung. Ansichten haben jeweils einen einheitlichen Massstab und Verschiebung; Kalibrierung weiterhin vorläufig.
- v1-Kameravorzeichen für Front/Rückseite und Oben/Unten bei tatsächlicher Bildkontrolle als falsch erkannt, in v2 korrigiert. Koplanare Schulter-/Hüftflächen durch geringfügig unterschiedliche Tiefen bereinigt.
- v3: verjüngter Brustquerschnitt, getrennte geschlossene Schnauzenpolster, drei Zehen pro starrer Pfote. v4: identische Geometrie, zusätzliche Unterseitenbeleuchtung.
- Letzter Vergleich: `Modelle/Exports/ocelot_sixview_20260903_v4/vergleich.html`. Referenz unverändert eingebettet; CSS zeigt jeweils einen Ausschnitt. Transparente Renderbilder werden darübergelegt. 100 % Modell blendet die darunterliegende Referenz nicht aus und ist deshalb kein isoliertes Modellbild; die sechs einzelnen PNGs sind reine Modellrender.

## Sichtbarer Unterschiedsstand

| Region | Änderung | Weiter offen |
| --- | --- | --- |
| Körper/Beine | Gemeinsame symmetrische Ruhepose, Seitenprofil neu aufgebaut | Schulter-/Hüftmassen wirken weiterhin plattenartig; keine Formfreigabe |
| Brust | Querschnitte verjüngen sich nach unten | Untere Brust und Halsübergang noch nicht wie in der Vorlage |
| Gesicht | Zwei Schnauzenpolster, Brauen, vorwärts gerichtete Augen/Ohren | Wangen, Stirn und Ohrenproportionen noch vereinfacht |
| Pfoten | Drei getrennte Zehenvolumen je starrer Pfote | Sohlenballen und Formdetails fehlen |
| Rücken/Unterseite | Echte Drauf-/Untersicht desselben Modells | Breitenverlauf und Details nicht deckungsgleich |
| Fell | Keine neue finale Textur | Vollständige Flecken-/Maskenrekonstruktion fehlt |

Die gezeichneten Ansichten sind nicht vollständig konsistent: Frontalansichten zeigen grössere Kopf-/Körperhöhe gegenüber den Seitenansichten; Seiten zeigen nahezu deckungsgleiche Beine. Eine gemeinsame Form benötigt nachvollziehbare Kompromisse, keine sechs getrennten Schummelmodelle.

## Prüfung

- Zehn fokussierte Tests bestanden: geschlossene Flächen, endliche Koordinaten, Eltern, linke/rechte Beinprofile, Vorderseite, bisherige Rekonstruktion und HTML-Einbettung.
- v3 echter Blender→GLB→Blender-Roundtrip: 41 Teile, gleiche Hierarchie/Dreiecke, Weltpunktfehler 0.0, UV-Eckpunktfehler 2.98e-8. v4 verändert nur Review-Licht.
- Alle sechs v3-Renderbilder direkt angesehen. Automatische Browserprüfung der lokalen HTML-Datei durch Browser-Sicherheitsrichtlinie blockiert; keine Umgehung versucht.
- **Nicht 1:1, nicht formfreigegeben.** Kein Animations-, Minecraft-, Hitbox- oder FPS-Nachweis. Keine Produktionsressourcen ersetzt, kein Push/Release, Skill nicht finalisiert.
