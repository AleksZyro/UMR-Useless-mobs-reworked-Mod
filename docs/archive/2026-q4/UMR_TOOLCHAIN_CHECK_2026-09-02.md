# Lokale UMR-Werkzeugkette – 2. September 2026

Nur lesende Bestandsprüfung; keine Installation, Deinstallation oder Profiländerung.

## Nachgewiesener Bestand

Blockbench: `C:/Users/Andrin/AppData/Local/Programs/Blockbench/Blockbench.exe`, Dateiversion **5.1.6**, Produktversion **5.1.6.0**. Zum Prüfzeitpunkt lief kein Blockbench-Prozess. In dieser Sitzung ist kein Blockbench-MCP-Werkzeug verfügbar. Vorhandene Plugin-Dateien beweisen nicht, dass die Plugins aktiv geladen wurden.

Plugin-Verzeichnis: `C:/Users/Andrin/AppData/Roaming/Blockbench/plugins`.

| Plugin | Lokale Version | Einsatz |
| --- | --- | --- |
| GeckoLib Models & Animations | 4.2.5 | Editorformat und Animationsexport |
| Reference Models | 1.1.0 | Referenzdarstellung |
| Plaster | 1.1.0 | Gezielte UV-Randkorrektur, keine pauschale Texturänderung |
| Optimize | 1.2.8 | Verdeckte Flächen erst nach Sichtprüfung behandeln |
| Duplicate Bone Renamer | 1.0.0 | Namensprüfung; keine automatische Umbenennung aktiver Bone-Verträge |
| Animation Sliders | 0.5.0 | Keyframe-Bearbeitung |
| Bakery | 1.1.1 | Vorhandene Animationen in lineare Keyframes umwandeln |

Ausgelesen aus den lokalen `Plugin.register`-Metadaten beziehungsweise dem eingebetteten GeckoLib-`package.json`. Dort ist für GeckoLib **MIT** und als Repository `https://github.com/JannisX11/blockbench-plugins/tree/master/plugins/geckolib` angegeben. Lizenz und Herkunft der übrigen lokalen Dateien wurden hier nicht unabhängig gegen einen Release geprüft; keine neue Installationsfreigabe ableiten. Ausserdem vorhanden: `gltf_importer.js` und `mcp.js`, nicht ausgeführt oder verändert.

Das Projekt verwendet **Minecraft 1.20.1**, **Forge 47.4.16**, **GeckoLib-Runtime 4.8.3** und **Curios 5.10.0+1.20.1**. Editorplugin und Modbibliothek sind unterschiedliche Pakete; ihre Versionsnummern müssen nicht gleich sein. Keine Migration auf 1.21 oder GeckoLib 5.

## Aufgedeckte Lücke im Animations-Gate

Die aktuellen Kandidatdateien sind:

- `Modelle/Exports/rooted_husk_v1/pivot_frame_candidate/rooted_husk Rigid Rig QA.bbmodel`: Format `free`, 645 Cuboids, eine Textur, **0 Animationen**.
- `Modelle/Exports/ocelot_v2/body_frame_candidate/ocelot Minecraft Native Rigid Rig QA Refined.bbmodel`: Format `free`, 261 Cuboids, eine Textur, **0 Animationen**.

`build_grouped_bbmodel` setzt `animations` ausdrücklich auf eine leere Liste. Die tatsächlich geprüften Bewegungen stammen aus `ExactWeightedRigPose.java`; `ExactWeightedRig` speist die synchronisierten Entity-Phasen ein. Das ist eine funktionierende Zwischen-Runtime, aber **noch nicht** die spezifizierte editorbasierte GeckoLib-Produktionspipeline. Eine statische Blockbench-Datei kann deshalb weder die Java-Kampfkurve noch deren Extremframes freigeben. Bakery kann fehlende Clips nicht aus beliebigem Java-Code rekonstruieren.

## Nächster verbindlicher Integrationsschritt

1. Eine gemeinsame, explizite Animationsquelle für Editor und Spiel herstellen; keine separat nachgezeichneten Vorschaukurven als Laufzeitbeweis verwenden.
2. Die gerade geprüften Timingwerte erhalten: Husk-Kontakt bei 8/12, Ozelot-Kratzkontakte bei 7/24 und 17/24; Waffenanker, Vorderachsen und korrigierte Pivot-/Körperrahmen nicht verlieren.
3. Die Format-/Koordinatentransformation gegen die tatsächlichen Bone-Matrizen prüfen. Allgemeine Euler-Winkel oder ein blosses Kopieren der Y-Werte sind kein ausreichender Nachweis.
4. GeckoLib-Editorformat mit echten Idle-/Walk-/Attack-/Hurt-/Death-Clips im laufenden Blockbench prüfen und denselben Stand im Client testen. Bis dahin Gate 1/3/6 offen lassen und die bisherigen Kandidaten nicht automatisch promoten.

Blockbench wird nicht ungefragt in den Vordergrund geholt. Ein fehlender Editorzugang darf nicht durch weitere statische Screenshots als erledigt markiert werden.
