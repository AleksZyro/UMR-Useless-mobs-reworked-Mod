---
name: umr-model-build
description: Build and compare local UMR creature model candidates from approved references using Blender, Blockbench or an explicitly selected free generator; use before any model promotion.
---

# UMR model build

Build only isolated candidates under `Modelle/Exports/umr-studio/<mob>/<name>/`. Runtime resources remain untouched until a human-approved release step.

## Generator policy

- Default to manual Blender/Blockbench work (`manual`).
- `triposr` is an optional local experiment only when its Python environment is actually available and the user selected it. Treat CPU output as a rough starting mesh, not as a final asset.
- `huggingface-zerogpu` records an intended free cloud experiment but does not call the network from this skill. Any token, upload, Space selection or quota use requires an explicit user action.
- Meshy, Rodin, Hunyuan3D and other paid, credentialed or license-unclear generators are rejected by the local runner.
- Never generate an image as a substitute for inspecting the supplied reference.

## Build loop

1. Run the truth check and inspect the reference ledger.
2. Build the largest connected masses first. Chest, shoulder, belly and thigh must read as connected volumes; added cubes do not repair a wrong silhouette.
3. Keep original references, source meshes and every rejected candidate. Do not overwrite a manifest or production asset.
4. Inspect front, left/right side, rear, top, underside and perspective views. Compare neutral geometry before adding markings.
5. Save the exact source format, hash, triangle/vertex counts, bounds, material names and exporter used in the candidate directory.
6. Record what improved, worsened and remains uncertain. A static render proves only that pose, camera and material were rendered; it does not prove animation or Minecraft quality.

## Stage gate

```powershell
python plugins/umr-studio/scripts/umr_studio.py stage `
  --candidate Modelle/Exports/umr-studio/ocelot/reference-review-v1 `
  --stage model_build --status in_progress
```

Mark `passed` only with actual model files and comparison evidence. Use `qa` after all six stages; it remains blocked until every stage has evidence.

## Tool boundaries

Use Blender MCP only when Blender is open, the add-on is visibly connected and the exact local tool schema is available. Use Blockbench MCP only while Blockbench and its plugin are running. If either is unavailable, report the limitation and use deterministic scripts rather than pretending a connection exists.
