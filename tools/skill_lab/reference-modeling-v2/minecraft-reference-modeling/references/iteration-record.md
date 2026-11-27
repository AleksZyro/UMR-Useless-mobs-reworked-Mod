# Reconstruction worksheet

Copy this structure into the task's working artifacts. Keep entries short and
evidence-linked. Unknown is a valid answer; a target value is not an observation.

## Source and scope

- Approved reference: path, SHA-256, pixel dimensions, dominant view.
- Last rejected candidate: editable path, render path/hash, rejection summary.
- Active runtime resource (if relevant): separately verified path/version.
- Export format and verified capability: geometry, rotations, bones, textures.
- Preserve: originals/handmade atlas; no production replacement in this iteration.

## Observation sheet

| Region | Observed contour/landmarks in source pixels | Ambiguous/occluded | Candidate mismatch | View-specific ratio or profile |
| --- | --- | --- | --- | --- |
| Torso/chest | | | | |
| Head/muzzle/ears | | | | |
| Limbs/paws | | | | |
| Tail/other features | | | | |

Adapt rows for items. State point-marking uncertainty. Measurements support a
visual assessment; never label a small selected-point error as global fidelity.

## Camera and pose

- Facing/up axes, projection evidence, yaw/elevation, floor plane.
- Rest pose vs reference display pose; joints needing pose matching.
- Candidate-to-reference uniform scale/translation; anchors and held-out check.
- Camera/pose verified or provisional, with evidence; no nonuniform warp.
- Fixed before/after renderer settings and complete framing.

## One targeted construction change

- Largest unresolved form mismatch and why it outranks other changes.
- Source outline and cross-sections that constrain the replacement volume.
- Existing failed recipe; number of attempts with this same defect.
- Proposed geometry, visible surface transitions and internal overlap.
- Bone ownership, pivot location and exporter constraints.
- What must remain unchanged to isolate the effect.
- Expected visual result (hypothesis, not completed result).

## Actual result

- Original reference / before / after / close-ups: usable file paths.
- Improved, worsened, unchanged or uncertain for each affected region.
- Any new silhouette, UV or joint defects; no hiding by crop/pose/lighting.
- Stage status separately: form, material, rig, animation, runtime, performance.
- User approval and its scope, or not yet approved.
- Next action: advance with evidence, targeted correction, change failed method,
  or explain the concrete capability/format limitation.

For animation work after form review add named clip/time samples, contact and
overlap observations, forward movement and weapon-grip checks. A static render
cannot fill those entries.
