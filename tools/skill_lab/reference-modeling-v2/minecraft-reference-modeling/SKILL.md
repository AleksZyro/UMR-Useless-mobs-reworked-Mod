---
name: minecraft-reference-modeling
description: Use when reconstructing Minecraft creatures, items or props from approved reference images in Blockbench, or when a reference-based model has wrong proportions, plate-like anatomy, distorted markings or repeated visual rejection.
metadata:
  revision: "2"
---

# Reference-faithful Minecraft modelling

An experimental reconstruction workflow, not a trained image-to-3D generator.
The output must resemble the approved design; a valid mesh is not a successful
reconstruction. Do not confuse a better-written skill with proven modelling skill.

## Start with evidence

- Verify the active project and identify reference, editable candidate and runtime
  resource separately. Preserve originals, existing tabs and handmade textures.
- Actually inspect the reference and last rejected render. Record their paths,
  hashes, image dimensions, dominant view and the user's unresolved objections.
- Before geometry work, read [reference fitting](references/reference-fitting.md).
  Before declaring a stage ready, read [acceptance](references/acceptance.md).
  Start an iteration record from [the worksheet](references/iteration-record.md);
  fill observed values, not invented measurements or pre-ticked checkboxes.
- Use the available Blockbench prerequisite/modelling skills for editor work;
  add texturing or animation only for that stage. Inspect live tool schemas.
  An unavailable editor/exporter is a stated limitation, not a passed gate.

## Reconstruction loop

1. **Establish the comparison.** Mark corresponding anatomical landmarks and
   silhouette profiles. Separate camera, pose, geometry, UV and lighting errors.
   Do not assume that an AI concept is orthographic or consistent across views.
2. **Write a compact difference ledger.** For each affected region: observed
   mismatch, reference evidence, proposed change, verification view, status.
   Rank by silhouette impact. Re-read the user's objections before each edit.
3. **Fit large masses.** Rebuild the worst region from its measured profile and
   cross-sections. Do not reuse one bevelled-box recipe for every body part.
   Chest, shoulder, belly and thigh must read as connected volumes, not attached
   armour panels. Details or extra cubes cannot compensate for a wrong profile.
4. **Inspect the actual edit.** Keep the original reference image untouched.
   Render prior/new candidates using the same fitted camera and pose; compare
   them beside the original reference and add close-ups of the changed
   region. Verify framing and material visibility. Record what improved, worsened
   or remains uncertain. A missing or clipped capture cannot pass.
5. **Advance only with evidence.** Keep form, UV/material, rig, animation, runtime
   and performance decisions separate. Final texture work does not start while
   major form objections remain. A diagnostic colour study is allowed, but is
   labelled and cannot count as resolving the shape objections.

## Hard boundaries

- Whole closed components belong to one bone. Fit visible surfaces first, then
  joint ownership/pivots inside overlapping connections. No threshold-sliced
  limbs, stretched vertices, external joint covers or distant face fragments.
- Rest pose, reference display pose and animation are different artifacts.
  Never repair pose/camera mismatch by distorting anatomy. Test moving joints
  after form approval; do not certify them from a single static stance.
- Validate the chosen geometry in the actual target exporter before a large
  rebuild. Do not silently swap to a custom renderer or paid service to escape
  format limits. Work in the background without stealing focus.
- No global similarity percentage from test counts, triangle counts or selected
  points. The supplied landmark helper measures only declared 2D point errors.
- If the same major visual defect survives two revisions, stop repeating that
  recipe. Recheck alignment, profiles and representation; choose a materially
  different local construction for the failed region, or report the specific
  capability/format limitation. Preserve previous candidates. Do not publish.

## Handoff

Show actual images and the unresolved difference ledger, not just a promise or
test count. Say which stage is verified. A user's rejection reopens that stage;
it is not a request to add arbitrary detail everywhere. Update this skill from
observed failures and evaluate it on an unseen reference before claiming it
generalises. More rules alone do not train a model.
