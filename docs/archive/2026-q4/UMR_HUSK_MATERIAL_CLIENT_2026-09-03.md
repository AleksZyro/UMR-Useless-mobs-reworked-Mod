# Husk: generierte Rindenmaterialien im echten Client

## Ausführung und Schutz

Nach ausdrücklicher Nutzerfreigabe wurde `pack-husk-materials.ps1` genau einmal mit `powershell -NoProfile -NonInteractive -ExecutionPolicy RemoteSigned -File ...` ausgeführt. Diese Richtlinie galt nur für den gestarteten Prozess. Eine anschliessende neue Windows-PowerShell-Sitzung meldete unverändert `Restricted`; keine dauerhafte Richtlinie oder Dateifreigabe geändert.

Der Atlas kopiert Pixel der bereits mit ChatGPT generierten sechs Materialfelder, ohne Nachmalen. 128 × 128 Pixel, gepolsterte 28 × 28 Materialfelder und geschützte 16 × 16 Originalpalette bei Y=96. Die Prüfungen vergleichen alle 6144 Material-/Randpixel mit der Quelle sowie die vollständige Originalpalette. Für Testwiederholungen kann `UMR_HUSK_PACKED_ATLAS` auf den einmal autorisiert erzeugten Atlas zeigen; dieser Pfad erteilt keine neue Skriptausführungsfreigabe und startet den Packer nicht erneut.

Kandidat: `Modelle/Exports/geckolib_husk_material_candidate/rooted_husk/` mit `.bbmodel`, PNG, offiziell exportierter Geometrie und Idle-Animation. Geometrie, 126 Cuboids, 19 Bones, Pivots und bestehender Idle-Clip unverändert. Nur UVs und Textur geändert; Augen/Mundpalette bytegenau erhalten. Alte Kandidaten und normale Produktionsressourcen nicht ersetzt.

## Echte Nachprüfung

Installierte Originalexporter aus Blockbench 5.1.6 und GeckoLib-Editorplugin verwendet, keine neue Editor-UI-Prüfung. `rooted-husk-material-20260903` startete erfolgreich im nachgewiesen unsichtbaren Minecraft-Client; zwölf frische Aufnahmen mit zugehörigen Same-Frame-Bone-Daten und gesicherten Eingaben. Gebaute Ressourcen wurden dagegen verglichen. Axt wird einmal pro Frame an ihrem Handanker gerendert.

Front, Seite 60 und Rücken tatsächlich angesehen: Rindenstruktur sichtbar, keine abgelösten Teile in diesen Ruheansichten. **Ästhetisch noch nicht freigegeben:** Oberfläche ist deutlich strukturierter, aber dunkel und kleinteilig; Gesicht/Silhouette benötigen weiterhin Qualitätsarbeit.

Dieser Materialkandidat enthält derzeit nur den unveränderten Idle-Clip der Gliedmassenstudie. Bereits separat geprüfte Lauf-/Angriffsclips wurden nicht stillschweigend durch diesen Kandidaten ersetzt. Material und vollständigen Bewegungskandidaten als nächsten Schritt ausdrücklich zusammenführen und im Spiel erneut prüfen. Keine Release-/Serienfreigabe oder Produktionsübernahme.

## Reproduzierbare Tests ohne weitere Ausführungsfreigabe

Abschliessende fokussierte Suite einschliesslich der nun ausführbaren Materialprüfungen: **232 Tests bestanden** (35,09 s). Der Projekt-Wahrheitscheck bleibt grün.

`UMR_HUSK_PACKED_ATLAS` auf `Modelle/Exports/geckolib_husk_material_candidate/rooted_husk/rooted_husk.png` setzen und `python -m pytest tools/tests/test_husk_materials.py -q` ausführen (lokale Python-Abhängigkeiten wie bisher über `.codex-tmp/pydeps`). Vier Materialtests bestanden: exakte Pixel, UV-/Geometrieschutz, explizite Moduswahl und tatsächlicher Clientbeleg.
