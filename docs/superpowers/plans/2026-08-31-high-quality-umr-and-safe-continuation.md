# Umsetzungsplan: hochwertige UMR-Pipeline und sichere Aufgabenfortsetzung

## Architekturentscheidungen

- Minecraft-native Blockbench-Geometrie ersetzt fehlerhafte Auto-Rigs schrittweise, nicht per Big Bang.
- Bestehende uncommittete Arbeit wird nicht zurückgesetzt oder überschrieben.
- AgentLoop besitzt Taskzustand und Fortsetzung; Codex-Konten besitzt Konten, Limits und Benachrichtigungen.
- Nutzungs- und Kontolimits werden nicht umgangen. Ein Task pausiert bis zu einem offiziellen Reset oder einer ausdrücklichen Freigabe.
- Cleanup beginnt als Hash-Inventar. Löschung erfolgt nur nach Zielprüfung und ausdrücklicher Freigabe.

## Phase 1: Grundlage

### Task 1: Toolbestand härten

**Akzeptanzkriterien:**

- Blockbench-Version und vorhandene Plugins sind inventarisiert.
- Nur die freigegebenen offiziellen Plugins werden ergänzt.
- Jede Installation besitzt Quelle, Version, Lizenz und Rückrollweg.

**Verifikation:** Blockbench startet; GeckoLib-Projekt und Reference Model laden ohne Fehler.

### Task 2: Visuelle Regressionstests ergänzen

Prüfstand 2. September: Die echten Client-Kampfproben sind vorhanden und haben
Trefferfehler aufgedeckt und abgesichert. Die beiden `.bbmodel`-Prüfkandidaten
sind jedoch `free`-Projekte mit **0 Animationsclips**. Task 2/Checkpoint 2 ist
damit nicht erfüllt. Vor Promotion braucht es eine gemeinsame editor- und
runtimefähige Animationsquelle und eine geprüfte Transformation zwischen den
Blockbench- und Runtime-Bone-Rahmen. Details und lokaler Pluginbestand:
`docs/UMR_TOOLCHAIN_CHECK_2026-09-02.md`.

Zwischenschritt umgesetzt: echte Java-Bone-Matrizen werden zusammen mit den
QA-Aufnahmen exportiert. `pose-export-fixed-20260902` liefert 178 geprüfte
Snapshots, passende Kandidatenpivots und starre Transformationen; 34 fokussierte
Tests bestehen. Die Metadaten zeigen einen Tick Abstand zwischen Render- und
Aufnahmeaufruf. Exakte Frame-Bindung, Entity-/Layertransformationen und
Blockbench-Clips bleiben offen. Dieser Export ist die Grundlage für den
Koordinatenvergleich, kein Ersatz für Checkpoint 2 oder eine visuelle Freigabe.

Weitere Umsetzung: Separate Free-Model-Replays enthalten nun je 89 echte
Kampfsamples. Vollständiger Vertex-/Bone-Rückvergleich und unabhängige Berechnung
mit den installierten Blockbench-Animator-Methoden bestehen. Details:
`docs/UMR_EDITOR_POSE_REPLAY_2026-09-02.md`. Echte Editor-Wiedergabe, getrennte
GeckoLib-Clips und gemeinsame Produktionsquelle bleiben vor Checkpoint 2 nötig.

Zusätzlich bestanden sieben echte Husk-Server-GameTests für verzögerten Kontakt
und Abbruch durch Zielwechsel, NoAI, Reichweite, Sichtbarriere, Entfernung oder
Tod. Sie liegen ausserhalb des Release-Source-Sets; ein JAR-Inhaltscheck bestätigt
die Trennung. Details: `docs/UMR_HUSK_CONTACT_GAMETEST_2026-09-02.md`. Kein Ersatz
für visuelle Waffen-/Bewegungsfreigabe oder natürliche KI-Zielauswahl.

**Akzeptanzkriterien:**

- Kontaktbogen erzeugt Front, Rückseite, beide Seiten und Extremframes.
- Vorderachse und Waffenanker sind als explizite Verträge erfasst.
- Tests können nicht allein wegen normalisierter Gewichte bestehen.

**Verifikation:** Die bisher sichtbaren Husk-/Ozelot-Fehler würden das neue Gate nicht bestehen.

### Checkpoint 1

- Toolchain startet reproduzierbar.
- Bestehende Suite bleibt grün.
- Keine Produktionsressource wurde ersetzt.

## Phase 2: Zwei Produktionspiloten

### Task 3: Rooted Husk neu bauen

**Akzeptanzkriterien:**

- Minecraft-native Geometrie mit getrenntem Kopf/Hals, Händen, Armen, Beinen und Füssen.
- Korrekte lokale Vorderachse und Axt in der tatsächlichen Hand.
- Idle, Walk, Attack, Hurt und Death bestehen das Qualitäts-Gate.

**Verifikation:** Blockbench-Vierseitenprüfung, fokussierte Tests und echter Forge-Client mit `F3+B`.

### Task 4: Living Ocelot neu bauen

**Akzeptanzkriterien:**

- Vier unabhängige Beine, getrennte Ohren, Kiefer und Schwanzsegmente.
- Kein Rückwärtslaufen; natürliche Gangart.
- Sprungbiss und Aufrichten/Kratzen besitzen sichtbare, synchronisierte Trefferframes.

**Verifikation:** Blockbench-Extremframes, Achsentest und echter KI-Kampf gegen ein Ziel.

### Checkpoint 2

- Beide Piloten bestehen alle sechs Gate-Stufen.
- Vorher-/Nachher-Aufnahmen liegen vor.
- Serienmigration ist ausdrücklich freigegeben.

## Phase 3: Nachgewiesene Texturfehler

### Task 5: Slime-Texturen reparieren

**Akzeptanzkriterien:**

- Blauer Slime enthält keine vier eingeführten weissen Artefaktpixel.
- Ender Slime verwendet keine 1024×512-Kontaktbogenquelle mit 173 isolierten weissen Pixeln.
- Golden Slime besitzt eine zur Vanilla-Slime-UV passende Runtime-Textur.
- King-Slime-Texturauflösung und `64×64`-UV-Vertrag stimmen überein.

**Verifikation:** Pixel-/Alpha-Test, Dimensionsvertrag und echte Clientansicht.

### Task 6: Fehlendes Crush-Spear-Asset klären

**Akzeptanzkriterien:**

- Registry-ID und gewünschter Name sind aus einer belastbaren Quelle bestimmt.
- Falls das Item nicht existiert, wird kein fremdes Asset unter geratenem Namen ersetzt.

**Verifikation:** Registry-, Modell- und Texturpfad bilden eine vollständige Kette.

## Phase 4: AgentLoop-Fortsetzung

### Task 7: Persistenten Pausenzustand implementieren

**Akzeptanzkriterien:**

- Lauf speichert Task-ID, letzte erfolgreiche Runde, Plan, Checkpoint und Fortsetzungsgrund.
- Limit/Neustart setzt `paused` statt `failed`.
- Nutzer kann stoppen; ein gestoppter Task startet nicht selbstständig neu.

### Task 8: Erlaubte Wiederaufnahme implementieren

Prüfstand 2. September 2026: Im vorhandenen `AgentLoop/AgentLoop-self-dev-20260708-160953`
bestehen die neun Tests aus `test/continuation-state.test.js` und
`test/server-continuation.test.js`. Ein zusätzlicher rein simulierter Aufruf von
`createLoopRunner` mit `startRound: 2`, `resumeManagerSessionId: "test-only-session"`
und einem Agentenergebnis `{exitCode: 1, text: "usageLimitExceeded"}` zeigt jedoch
zwei Manageraufrufe: zuerst Resume, dann frischer Start. Der allgemeine
Resume-Fallback in `src/orchestrator.js` unterscheidet noch keine Limitpausen von
ungültigen Sitzungen. Limit-/Timeoutmeldungen müssen ohne diesen Zusatzversuch
zur Pausenbehandlung gelangen. Keine echten Agentenaufrufe ausgeführt, keine
Konten oder Zugangsdaten verwendet. Die Schreibfreigabe für diesen ausserhalb
des UMR-Arbeitsordners liegenden Quellordner wurde angefragt und steht aus;
es wurde dort nichts verändert. Der tatsächlich installierte Appstand und die
Codex-Konten-Anbindung sind damit noch nicht verifiziert.

**Akzeptanzkriterien:**

- Wiederaufnahme erfolgt nur nach offiziellem Reset/verfügbarem Kontingent oder ausdrücklicher Freigabe.
- Kein automatisches Kontowechseln zur Umgehung eines Limits.
- AgentLoop setzt dieselbe Task-ID fort und erzeugt keine endlose „mache weiter“-Schleife.

### Task 9: Codex-Konten integrieren

**Akzeptanzkriterien:**

- Codex-Konten zeigt „Task wartet“ und den Grund.
- Es besitzt keine Chat- oder Promptlogik.
- Ein Fehler in AgentLoop beeinträchtigt Kontowechsel und Codex-Desktopstart nicht.

**Verifikation:** Unit-/Integrationstests, App-Neustart und manueller Pausen-/Fortsetzungsdurchlauf.

## Phase 5: Sicherer Cleanup

### Task 10: Duplikate klassifizieren

Prüfstand 2. September: Vollvergleich ausgeführt, aber durch 214 Lesefehler
unvollständig. 46’783 Paare sind gleich, elf verschieden, 118 Pfade nur im
Original enumeriert. Bei einer Fehlerdatei meldet Windows einen nicht laufenden
Clouddateianbieter. Alle Zahlen, Abweichungen und die Einordnung der neun
Git-Editor-Metadaten stehen in `docs/AGENTLOOP_DUPLICATE_INVENTORY_2026-09-01.md`
und im zugehörigen JSON-Bericht. Keine Löschung; keine Komplettwiederholung vor
regulärer Verfügbarkeit der OneDrive-Dateien.

**Akzeptanzkriterien:**

- Build-Ausgaben, Quellen, Archive und echte Kopien sind getrennt gelistet.
- Der vollständige AgentLoop-Transferordner `- Kopie` ist byteweise gegen das Original geprüft.
- Kein Pfad wird aufgrund gleichen Dateinamens allein gelöscht.

### Task 11: Freigegebene Kandidaten entfernen

**Akzeptanzkriterien:**

- Exakte absolute Ziele wurden vorab gezeigt und freigegeben.
- Material wird wenn möglich zuerst in den Papierkorb verschoben.
- Projekte bauen und starten danach weiterhin.

## Phase 6: Serienmigration

Weitere Mobs werden nach Spielerrelevanz und sichtbarem Defekt migriert. Jeder Mob ist ein eigener kleiner Slice mit eigenem Qualitäts-Gate. Further Endgame bleibt bis zum Abschluss der Basis-Mobs pausiert.

## Hauptrisiken

| Risiko | Gegenmassnahme |
|---|---|
| Uncommittete Modellarbeit wird überschrieben | Neue Dateinamen, vorheriger Git-/Hash-Vergleich |
| Gute Tests, aber schlechte Optik | Pflichtaufnahmen und echte Clientfreigabe |
| Tool-Sprawl | Nur Werkzeuge mit konkreter Aufgabe und Rückrollweg |
| Endlosschleife bei Fortsetzung | Zustandsautomat, Rundengrenze, Stop-Schalter |
| Limitumgehung | Pausieren bis offizieller Reset/Freigabe |
| Cleanup löscht Quellen | Hash-Inventar und separate Löschfreigabe |
