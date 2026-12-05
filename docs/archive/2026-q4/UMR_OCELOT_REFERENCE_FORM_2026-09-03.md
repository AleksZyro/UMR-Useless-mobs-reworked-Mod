# Ozelot-Referenzform: Iteration v22

## Quelle und Arbeitsstand

- Freigegebene Designreferenz: `C:/Users/Andrin/AppData/Local/Temp/codex-clipboard-884b85e6-5c9c-484d-ab50-9d4206924145.png`
- Referenz: 830 × 358 Pixel, SHA-256 `A41CA1BEB0F77D705B14FC0E9336A8267E2EEA13A48A7F30F653D9CA613F8712`.
- Neuer isolierter Kandidat: `Modelle/Exports/ocelot_reference_form_20260903_v22/`.
- Editierbare Quellen: `ocelot-rest.blend`, `ocelot-reference-pose.blend` und die gesicherten Python-Geometriequellen im Kandidatenordner.
- Die aktive Minecraft-Ressource wurde nicht ersetzt. Frühere Kandidaten wurden nicht gelöscht.

## Beobachtungen und Änderungen

| Region | Referenzbeobachtung | Vorheriger Fehler | Änderung in dieser Serie | Status |
| --- | --- | --- | --- | --- |
| Rumpf | langer Rücken, deutlich tiefer Brustkorb, helle Bauchzone | dünne rechteckige Platte | ventrale Kontur vertieft, Rückenlinie und Länge erhalten | verbessert, nicht nutzerfreigegeben |
| Kopf | kompakter Katzenschädel, kurze Doppelpolster-Schnauze, grüne seitliche Augen | grosser Kasten; Augen auf falscher Vorwärtsachse; heller Schnabel-Eindruck | fünf Schädelquerschnitte, goldene Nasenbrücke, getrennte helle Wangenpolster, freie Kiefer-/Ohrteile, dunkle seitliche Augenrahmen mit kleiner grüner Iris | verbessert, nicht nutzerfreigegeben |
| Beine/Pfoten | kräftige Schulter/Keule, schmale Unterläufe, breite Dreizehenpfoten | gleichmässige Platten und kleine Füsse | verbreiterte verjüngte Oberglieder, vier kantige niedrige Pfoten mit drei vollständigen Quaderzehen | verbessert, Bewegung offen |
| Schwanz | hoher Ansatz und lange gleichmässig fallende Segmentkurve | zu kurz beziehungsweise überhöht | progressive Anhebung und gezielte Längenstreckung nur des Schwanzes | verbessert, Bewegungsübergänge offen |
| Material | goldene Grundfläche, dunkle Rosetten, helle Unterseite | Streusel, lange Netzmuster, Fleckenausfall und kollabierte Stirnprojektion | vorhandene Fell-Bildvorlage mit Flächen-UVs, Ausschnitt in UVs gebacken, eigenes starres Bauchsegment | technisch exportierbar, Verteilung weiterhin nicht referenzgetreu |

## Bewusst verworfene Zwischenstände

- v3: Schnauze verlängert; wirkte hunde-/bärenartig.
- v5: kompakter Kopf als Ganzes nach vorne versetzt; erzeugte einen langen sichtbaren Hals.
- v6/v7: zu grosse beziehungsweise zu dichte prozedurale Flecken.
- v10: Rumpfmuster zu gross und streifenartig.
- v12: Schwanzansatz über die Rückenlinie angehoben.
- v17: globale Stufenumwandlung erzeugte zackige Sägekanten an Schulter und Hüfte.
- v18: ungeeignete Ringdiagnose verschluckte alle Fellmarkierungen.
- v20: X/Z-Projektion kollabierte auf Stirn- und Oberseiten zu Streifen.
- v21: Blender-Knoten-Ausschnitte und Bauchmischung kamen nicht identisch in GLB an; v22 enthält deshalb echte UV-Ausschnitte und eine geometrische Bauchzone.

Diese Varianten bleiben als Beleg erhalten und werden nicht als Fortschritt ausgegeben.

## Technische Prüfung

- 22 fokussierte Geometrie-/Erhaltungstests bestanden.
- 35 vollständige starre Teile, 732 Dreiecke.
- Echter Blender-4.5.9-LTS-GLB-Export und Reimport bestanden.
- Namen, Eltern, Dreieckszahlen und Weltpunkte stimmen nach dem Roundtrip überein; maximaler Weltpunktfehler `0.0`.
- UV-Eckpunktfehler nach dem Roundtrip: `2.9802322387695312e-08`.
- GLB SHA-256: `E65C41E8FE8D1572FD8E9049326A01196E291108D07D77B076BD26EAA0E9FC09`.

## Offene Gates

- Keine 1:1- oder Nutzerfreigabe. Die Referenz ist eine perspektivische Einzelansicht; verdeckte Tiefen bleiben erschlossen.
- Die eingebettete vorhandene Fellvorlage ist eine UV-Diagnose und wird nicht als fertige individuelle Minecraft-Textur ausgegeben.
- Schulter-/Hüftkonturen, Gesichtsdetaillierung und genaue Rosettenverteilung sind weiterhin sichtbar abweichend. Keine Behauptung eines 1:1-Nachbaus.
- Noch kein neuer Gelenk-/Lauf-/Angriffs-, Blockbench-UI-, Minecraft-Runtime-, Hitbox- oder FPS-Test dieses Kandidaten.
- Der Skill wird erst nach sichtbarer Formfreigabe mit den bestätigten Lektionen finalisiert.
