---
name: umr-reference-review
description: Review UMR reference images, views and candidate evidence before modelling; use for reference-led Minecraft creature work, silhouette disputes, camera ambiguity or any request to approve a model form.
---

# UMR reference review

Use this skill before editing geometry, textures or rigs. It creates a factual difference ledger and keeps reference, candidate and runtime assets separate. It is an evidence workflow, not a trained image-to-3D capability.

## Required first checks

- Work in the canonical worktree `slime/.worktrees/corrupted-silverfish-v3`.
- Run `python tools/verify_umr_project_truth.py` and read `docs/UMR_ACTIVE_PROJECT_STATE.md` completely before making model claims.
- Run `python plugins/umr-studio/scripts/umr_studio.py inspect --json` and retain its output with the iteration evidence.
- Record each source path, SHA-256, dimensions, view direction and known uncertainty. Do not copy or modify source images.

## Review loop

1. Identify the approved reference set and the last rejected candidate.
2. Separate camera, pose, geometry, UV, lighting and occlusion errors. Treat generated concept sheets as potentially inconsistent between views.
3. For every affected anatomical region, write observed evidence, proposed change, verification views and status (`open`, `needs-change`, `passed`).
4. Mark missing or clipped views as unknown. Never invent the underside, rear surface or depth from a single projection.
5. Require actual before/after renders of the changed region under the same camera and pose. A valid mesh, a larger texture, triangle counts or test counts do not prove visual fidelity.
6. If the same major defect survives two revisions, stop repeating the same construction recipe and document the representation or camera limitation.

## Candidate bookkeeping

Create a new candidate without overwriting prior work:

```powershell
python plugins/umr-studio/scripts/umr_studio.py init-candidate `
  --mob ocelot --name reference-review-v1 `
  --reference Modelle/References/ocelot-native-v3/ocelot-anatomy-concept-v1.png
```

Use `stage --stage reference_review --status passed --evidence <ledger-or-render>` only when the evidence file exists and the review is genuinely complete. A passed review does not approve geometry, textures, animation or runtime.

## Handoff

Hand off the ledger, source hashes, unresolved regions and exact next verification view. Keep a diagnostic colour study separate from a final texture and never promote a candidate from this skill.
