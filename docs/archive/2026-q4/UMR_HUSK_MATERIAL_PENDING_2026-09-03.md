# Husk-Material: generierte Vorlage, Paketierung noch blockiert

**Nachtrag:** Die einmalige prozesslokale Ausführung wurde vom Nutzer freigegeben und ist inzwischen erfolgreich abgeschlossen. Der Materialkandidat wurde erstellt und im unsichtbaren Client geprüft; die dauerhafte Windows-PowerShell-Richtlinie blieb `Restricted`. Aktueller Stand: `UMR_HUSK_MATERIAL_CLIENT_2026-09-03.md`. Der folgende Text dokumentiert den früheren Blocker.

Der eingebaute ChatGPT-Bildgenerator hat eine neue Materialvorlage erzeugt:
`Modelle/References/husk-native-materials/husk-material-swatches-v1.png`.
Vollständiger Prompt und Herkunft stehen in der benachbarten Markdown-Datei.
Die sechs Felder enthalten Rinde, freiliegendes Holz, verwitterte Rinde,
dunkle Vertiefungen, Moos und Hirnholz. Das Bild wurde betrachtet und in
den Worktree kopiert. Die bestehenden handgemachten PNGs bleiben unverändert.

Vorbereitete lokale Paketierung: `tools/visual_qa/pack-husk-materials.ps1`
kopiert nur generierte Bildpixel mit Nearest-Neighbour in sechs gepolsterte
Atlasfelder und bewahrt die ursprüngliche 16×16-Palette. Geplanter Atlas:
128×128. `author_husk_materials.py` ordnet nur UVs neu zu, bewahrt Augen-
und Mundfarbe sowie sämtliche Geometrie, Bones, Pivots und Animationen.
Ein ausdrücklicher `MaterialStudy`-QA-Schalter ist vorbereitet.

**Noch nicht generierter Runtime-Kandidat:**
`Modelle/Exports/geckolib_husk_material_candidate/rooted_husk`.
Nicht starten, solange Atlas/Export fehlen. Normale Modi bleiben unverändert.

Die zunächst drei roten Tests erreichten nach Implementierung einen grünen
Parameter-Test. Zwei Tests scheitern aktuell an `UnauthorizedAccess`:
Windows PowerShell verweigert lokale `.ps1`-Ausführung durch Execution Policy.
Keine Richtlinie geändert oder über einen anderen Ausführungspfad umgangen.
Vor einer ausschliesslich prozesslokalen Freigabe wird Zustimmung erbeten.

Keine Materialintegration, kein Clientbild mit neuer Textur, keine
Qualitätsfreigabe oder Veröffentlichung behaupten. Vollständiges Ziel bleibt
offen; der separate Materialschritt wartet auf die genannte Erlaubnis.
