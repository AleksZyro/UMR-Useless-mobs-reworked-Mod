# UMR Studio

UMR Studio ist ein lokaler, kostenloser und fail-closed Workflow für einen
UMR-Mob. Er verbindet Referenzprüfung, isolierte Modellkandidaten,
Oberflächen-/UV-Prüfungen, Rig/Animation, Gameplay-Evidenz und echte
Forge-Client-QA. Runtime-Dateien werden nicht automatisch ersetzt.

## Grenzen

- Keine kostenpflichtigen oder lizenzunklaren Generatoren.
- Keine Cloud-Aufrufe oder Bildgenerierung als Ersatz für Referenzprüfung.
- Keine automatische Runtime-Promotion.
- Das Zielprojekt bleibt Minecraft `1.20.1` mit GeckoLib `4.8.4`; keine
  GeckoLib-5-Migration.
- Blender oder Blockbench gelten nur als verbunden, wenn die Anwendung und das
  jeweilige Plugin tatsächlich laufen. Eine installierte EXE reicht nicht.

## Schnellstart im kanonischen Worktree

```powershell
python tools/verify_umr_project_truth.py
python plugins/umr-studio/scripts/umr_studio.py inspect --json
python plugins/umr-studio/scripts/umr_studio.py doctor --json
```

Einen Kandidaten anlegen, ohne die Referenz zu kopieren:

```powershell
python plugins/umr-studio/scripts/umr_studio.py init-candidate `
  --mob ocelot `
  --name native-v3-form-20260920 `
  --reference Modelle/References/ocelot-native-v3/ocelot-anatomy-concept-v1.png
```

Jede Etappe erhält nur vorhandene, gehashte Evidenz:

```powershell
python plugins/umr-studio/scripts/umr_studio.py stage `
  --candidate Modelle/Exports/umr-studio/ocelot/<name> `
  --stage model_build `
  --status in_progress `
  --evidence <evidence-file>
```

Das Form-Gate braucht eine ausdrückliche Person, Begründung und Evidenz:

```powershell
python plugins/umr-studio/scripts/umr_studio.py form-review `
  --candidate Modelle/Exports/umr-studio/ocelot/<name> `
  --decision approve `
  --reviewer <name> `
  --rationale "<Begründung>" `
  --evidence Modelle/Exports/umr-studio/ocelot/<name>/evidence/form-comparison.png `
  --evidence Modelle/Exports/umr-studio/ocelot/<name>/evidence/form-review-ledger.md
```

Form-Evidenz muss innerhalb des jeweiligen Kandidatenordners liegen. Relative
Pfade werden vom Worktree aus aufgelöst und danach ebenfalls auf diesen Ordner
begrenzt; externe oder veränderte Dateien werden fail-closed abgewiesen.
Die Modellstufe darf ausserdem erst nach einer genehmigten Form-Entscheidung
als `passed` gespeichert werden.
Auch der spätere QA-Leser prüft diese Kandidatengrenze erneut, falls ein
Manifest ausserhalb des normalen CLI-Pfads manipuliert wurde.

Danach prüft das fail-closed Gate alle Hashes und die Projektwahrheit:

```powershell
python plugins/umr-studio/scripts/umr_studio.py qa `
  --candidate Modelle/Exports/umr-studio/ocelot/<name>
```

Ein erfolgreiches Ergebnis lautet höchstens
`eligible_for_manual_review`. `promotion=blocked` ist korrekt, solange eine
Etappe, die Formentscheidung oder die echte Client-QA fehlt.

## Lokales MCP

Der MCP-Server verwendet zeilengetrennte JSON-RPC-Nachrichten über `stdio` und
erzwingt UTF‑8 für Eingabe und Ausgabe. Die sechs lokalen Werkzeuge sind:

- `umr_project_inspect` und `umr_toolchain_doctor` (nur lesen)
- `umr_candidate_init`, `umr_candidate_stage`, `umr_candidate_form_review` und
  `umr_candidate_qa` (schreiben nur mit `confirm_write=true`)

Der Server führt keine Uploads, Löschungen, Cloud-Generatoren oder
Runtime-Promotion aus.

Ist der Plugin-Server aus dem Desktop-Cache gestartet, gib den geprüften
absoluten Worktree-Pfad als MCP-Argument `root` an. Der projektlokale
Eintrag `umr-studio-worktree` in `.codex/config.toml` startet auf diesem
Windows-PC direkt aus dem kanonischen Worktree. Codex lädt den Eintrag
in einem neuen lokalen Chat mit diesem vertrauenswürdigen Projektordner.

## Verifikation

```powershell
python -m pytest plugins/umr-studio/tests -q
```

Der Doctor meldet optionale Module wie `numpy` und `nbtlib` für den
jeweils verwendeten Python-Interpreter. Die beiden lesenden MCP-Aufrufe
benötigen nur die Python-Standardbibliothek.

Der komplette lokale Smoke-Lauf (inklusive projektweiter Fokusgruppe und dem
aktuellen QA-Gate-Ergebnis) ist reproduzierbar mit. Er prüft dabei zusätzlich
die SHA-256-Bindung von Kandidaten-Rig, aktiver Runtime, Textur und echtem
Clientlog sowie Minecraft `1.20.1`, GeckoLib `4.8.4`, keine Cloud-/Paid-
Generatoren und keine externen MCP-Server:

```powershell
pwsh -NoProfile -File plugins/umr-studio/scripts/verify_workflow.ps1
```

## Aktueller Ozelot-Nachweis

Der technische E2E-Kandidat liegt unter
`Modelle/Exports/umr-studio/ocelot/native-v2-e2e-20260920/`. Der echte Forge-
Clientlauf `native-ocelot-client-20260920h` ist mit 89 Captures, 10 Bissen,
5 Scratch-Paaren und 20 Damage-Events belegt. Die Formfreigabe bleibt absichtlich
offen; siehe `evidence/completion-audit-20260920.md`.
