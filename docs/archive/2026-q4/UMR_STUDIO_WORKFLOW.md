# UMR Studio – kostenloser lokaler Workflow

`plugins/umr-studio` bündelt den kostenlosen UMR-Ablauf für Referenzen, Modellkandidaten, Oberflächen, Rigs, Gameplay und Release-QA. Der Baustein arbeitet im kanonischen Worktree `slime/.worktrees/corrupted-silverfish-v3` und lässt die vorhandenen Runtime-Dateien unverändert.

## Die Pläne A–F als lokale Entscheidungslogik

| Plan | Weg | Status im aktuellen Rechner | Verwendung im Workflow |
| --- | --- | --- | --- |
| A | Manuelles Modellieren und Korrigieren in Blender/Blockbench | verfügbar | Standard `manual` für reproduzierbare Kandidaten |
| B | TripoSR lokal | nicht installiert; kein automatischer Start | optionaler `triposr`-Kandidat, nur nach eigener Umgebungsprüfung |
| C | TRELLIS | blockiert: keine erkannte NVIDIA-GPU | kein Versuch und keine Hardware-Annahme |
| D | TRELLIS.2 | blockiert: keine erkannte NVIDIA-GPU | kein Versuch und keine Hardware-Annahme |
| E | Hugging-Face-ZeroGPU | nicht automatisch verbunden | optionaler `huggingface-zerogpu`-Eintrag; Upload, Token und Kontingent bleiben eine separate Freigabe |
| F | Eigener UMR-Workflow aus Skills, Skripten, MCP und QA | umgesetzt | `umr-studio` mit sechs Stufen und fail-closed Kandidaten-Gate |

Damit wird kein Generator stillschweigend bevorzugt: A ist der sichere Standard, B/E sind begrenzte Experimente, C/D bleiben ehrlich blockiert und F hält die Nachweise zusammen.

## Sicherheitsmodell

- Vor jeder Modell- oder Runtime-Aussage läuft `python tools/verify_umr_project_truth.py`.
- Referenzbilder werden nur gelesen, gehasht und im Manifest vermerkt. Sie werden nicht kopiert oder hochgeladen.
- Der Runner erzeugt keine Bilder und startet keinen Generator automatisch.
- Freigegebene Generator-Modi sind `manual`, `triposr` und `huggingface-zerogpu`; der Runner startet davon keinen Generator automatisch.
- Bezahlte oder lizenzunklare Anbieter wie Meshy, Rodin oder Hunyuan3D sind im lokalen Runner nicht zugelassen.
- `qa` kann höchstens `eligible_for_manual_review` melden. Eine Runtime-Promotion ist nicht implementiert.
- Bestehende Kandidatenmanifeste werden bei `init-candidate` nicht überschrieben.

## CLI

Alle Befehle werden aus dem Worktree ausgeführt:

```powershell
python plugins/umr-studio/scripts/umr_studio.py inspect --json
python plugins/umr-studio/scripts/umr_studio.py doctor --json
```

Einen neuen Kandidaten mit einer vorhandenen Referenz anlegen:

```powershell
python plugins/umr-studio/scripts/umr_studio.py init-candidate `
  --mob ocelot `
  --name reference-review-v1 `
  --reference Modelle/References/ocelot-native-v3/ocelot-anatomy-concept-v1.png `
  --generator manual
```

Die sechs Stufen sind `reference_review`, `model_build`, `texture_surface`, `rig_animation`, `gameplay_effects` und `visual_release_qa`. Eine Stufe darf nur mit vorhandenen Evidenzdateien als bestanden markiert werden:

```powershell
python plugins/umr-studio/scripts/umr_studio.py stage `
  --candidate Modelle/Exports/umr-studio/ocelot/reference-review-v1 `
  --stage reference_review `
  --status passed `
  --evidence Modelle/Exports/umr-studio/ocelot/reference-review-v1/reference-ledger.json
```

Das finale Gate schreibt den Bericht neben das Manifest:

```powershell
python plugins/umr-studio/scripts/umr_studio.py qa `
  --candidate Modelle/Exports/umr-studio/ocelot/reference-review-v1 `
  --json
```

Der Bericht blockiert bei fehlenden oder geänderten Referenzen, fehlender Evidenz, einem fehlgeschlagenen Wahrheitscheck oder einem unvollständigen Stufenstand.

## Lokaler MCP

`mcp.json` ist die portable Konfiguration und enthält nur `umr-studio-local`; `.mcp.json` bleibt als Codex-Kompatibilitätsfallback erhalten. Beide verweisen auf `scripts/umr_mcp_server.py`. Der Server benötigt keine zusätzliche Python-Abhängigkeit und spricht lokales stdio mit zeilengetrennten JSON-RPC-Nachrichten. Er unterstützt die aktuelle MCP-Version `2026-07-28` sowie `2025-06-18` und `2024-11-05`, bietet `server/discover` und liefert strukturierte Tool-Ergebnisse samt Schreibschutz-Metadaten. Die grundlegenden MCP-Verträge stehen in der [Tools-Spezifikation](https://modelcontextprotocol.io/specification/2026-07-28/server/tools) und der [stdio-Transportspezifikation](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports). Er stellt diese Werkzeuge bereit:

- `umr_project_inspect` und `umr_toolchain_doctor` lesen Projekt- und Werkzeugfakten.
- `umr_candidate_init` erstellt ein neues Manifest, aber nur mit `confirm_write=true`.
- `umr_candidate_stage` speichert Stufenstatus und Evidenzhashes, ebenfalls nur mit `confirm_write=true`.
- `umr_candidate_qa` schreibt einen QA-Bericht und verlangt deshalb ebenfalls `confirm_write=true`.

Wenn Codex den relativen MCP-Skriptpfad nach einer Plugin-Installation nicht auflösen kann, muss die lokale Konfiguration auf den absoluten Pfad dieses Worktrees angepasst werden. Das ist eine Konfigurationskorrektur, kein Hinweis auf eine aktive externe Verbindung.

Das Plugin liegt projektlokal unter `plugins/umr-studio`. Der Repo-Marketplace unter `.agents/plugins/marketplace.json` macht es für diesen Worktree installierbar; eine globale Codex-Installation wird dadurch nicht automatisch aktiviert. Damit bleibt die Aktivierung eine bewusste lokale Projektentscheidung.

## Aktuelle Projektgrenzen

Der aktive Mod läuft mit Minecraft 1.20.1, Forge 47.4.16, der in `gradle.properties` festgelegten GeckoLib-Version 4.8.4 und Curios 5.10.0+1.20.1. Die GeckoLib-Version ist eine projektgebundene Baseline und keine automatische Aussage über die neueste verfügbare Patch-Version. Die bestehende Projekt-Dokumentation meldet für die aktuellen Kandidaten weiterhin offene Animations-/Editor-Gates. Ein statisches `.bbmodel`, ein erfolgreicher Build oder ein vorhandener Blender-/Blockbench-Prozess ersetzt keinen echten Client-Nachweis.

Vor jedem GeckoLib-Upgrade müssen `gradle.properties`, `META-INF/mods.toml`, die QA-Probes und die aktive Client-/Animationsprüfung gemeinsam aktualisiert und geprüft werden. Die Blockbench-Version und das installierte GeckoLib-Editorplugin werden getrennt vom Runtime-JAR behandelt.
