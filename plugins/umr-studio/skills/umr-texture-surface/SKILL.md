---
name: umr-texture-surface
description: Validate UMR UVs, texture ownership, material seams and runtime texture paths for a model candidate; use after form work and before rig or release approval.
---

# UMR texture and surface

Treat surface work as a separate stage. A larger or prettier texture cannot repair wrong geometry, camera mismatch or a missing face.

## Workflow

1. Run the UMR truth check and load the candidate manifest.
2. Confirm the model source, UV layout, texture dimensions, colour space, alpha policy and material-to-region mapping.
3. Inspect eyes, muzzle, fur boundaries, joints and back-facing surfaces in the same views used by the reference review.
4. Test for stretched markings, mirrored eyes, UV bleeding, missing alpha, seams at animated joints and pink/black runtime fallbacks.
5. Keep 4K masters separate from the actual Minecraft runtime texture size. Record any deliberate downscale and verify the runtime file hash.
6. Use Blockbench's texture tools or deterministic local scripts only. Do not invoke an online retexture service without a separate licence and upload approval.

## Evidence gate

Store before/after renders, texture hashes and an ownership/UV report in the candidate directory. Mark the stage only after all changed regions have been viewed, including a counter-view. Diagnostic flat colours are evidence for ownership, not a final skin.

```powershell
python plugins/umr-studio/scripts/umr_studio.py stage `
  --candidate Modelle/Exports/umr-studio/ocelot/reference-review-v1 `
  --stage texture_surface --status passed `
  --evidence Modelle/Exports/umr-studio/ocelot/reference-review-v1/texture-qa.json
```

Do not edit `src/main/.../resources` from this skill unless the user has explicitly approved a runtime asset change and the release plan names the exact file.

## Handoff

Report unresolved surface ambiguity, exact paths and hashes, and the next rig/animation check. Keep texture approval distinct from form, rig and runtime approval.
