# Fit the design, not a generic animal

## 1. Reference contract and camera

Choose one dominant reference view. For each other view distinguish corroborating
geometry from contradictory generated details. Record front/up axes, floor, units
and scale; do not infer centimetres from a picture without a scale reference.

Mark visible landmarks in original image pixels, independently of the candidate:
nose, skull/ear tops, shoulder, hip, visible limb bends, paw contacts, tail root/tip.
For an item use equivalent silhouette corners, grip, guard, blade and tip. Label
each point observed / occluded / ambiguous and record a plausible marking error.
Do not invent coordinates or count occluded points as passed.

First match facing direction, projection, yaw/elevation and displayed pose. Then
use ONE uniform scale and translation to frame the object. Record the camera and
transform. Do not stretch X and Y separately, deform the render, crop away a fault
or fit each body region independently to manufacture agreement. A match of two
anchors alone does not establish the correct camera. Check foreshortening and at
least one held-out landmark away from the anchor axis. Unresolved camera or pose
means quantitative comparison is provisional, not a modelling measurement.

For before/after renders preserve camera, pose, scale, lighting and visibility;
choose framing that contains BOTH candidates. Also retain an unposed rest model.
Different cameras can help diagnosis but are not a controlled improvement test.
The reference is an immutable source image: do not claim to rerender it under
identical lighting. Fit the candidate camera to the source first; equal lighting
and camera refer to the candidate's before/after renders. If matching cannot be
established, label the comparison provisional and do not use it as a shape score.

## 2. Proportions and profiles before construction

Measure ratios supported by the dominant view, not fixed species percentages:
torso length/height, head height/shoulder height, muzzle depth/head depth, visible
leg length/body height, paw length/lower-leg width, tail length/torso length.
Perspective measurements remain view-specific. Do not resize all dimensions when
the user asks only for a longer torso.

Trace major visible contours with sparse meaningful points: back arch, belly
tuck, chest descent, shoulder slope, thigh outline, limb bend and muzzle curve.
Include negative spaces between legs and beneath neck/belly. For each mass choose
a few cross-sections (for example near the joint, fullest mass and taper) with
width/depth/height constraints from the available views. Hidden sections are
explicit inferences, not recovered geometry.

Construct each mass from that profile:

- Use the fewest oriented cuboids that preserve the intended surface; add a
  chamfer only where the reference changes direction. Internal overlap should
  hide a connection, not appear as a rim, belt, armour panel or belly shelf.
- When a profile remains wrong, replace that region's construction. Do not keep
  adding small cubes to a wrong parent volume. More pieces can worsen the shape.
- For cuboid-only exporters, approximate slopes with deliberate angles and
  covered internal intersections. Do not introduce free meshes without a real
  target export proof. If the approximation is visibly inadequate, say so before
  building more detail; offer an explicitly scoped alternative when needed.
- Keep anatomical masses distinct from skeleton segments. A quadruped's visible
  shoulder/haunch is not just a long rectangular upper limb. Identify which bend
  is visible (elbow, wrist, knee or hock) instead of forcing the same leg chain
  shape onto front and rear legs. Follow the reference stylisation.

## 3. Stable segmentation

Each closed cuboid/component has exactly one owner. Place the joint pivot within
the actual connection; retain an internal overlapping envelope on both sides.
Model ear cups, paws/hands, jaw and weapon grip as distinct parts where required,
not as separated patches of a combined surface. Do not transfer shoulder vertices
into the head bone simply because their coordinates overlap.

Verify rest, moderate and expected extreme joint poses from multiple directions.
Check uncovered gaps, collisions, planted feet, sole orientation and whether a
head turn drags the body. Edge-length invariance proves rigidity only; it does not
prove clean joints, useful pivots or natural motion. A pose preview is not a clip.

## 4. Surface matching after the form gate

Plan UV islands by region and face orientation, with a declared texel density.
Mark placement/size/direction of distinguishing features (eye shape, muzzle mask,
belly boundary, rosette layout and tail bands). Colour resemblance alone is not
texture fidelity. A reused atlas needs a new suitability check.

Use a temporary checker or axis pattern to detect stretched/mirrored/swapped UVs,
then inspect actual markings in the same cameras. Avoid modulo-wrapped crops of
unrelated swatches across adjacent surfaces: they create cut rosettes and seams.
Do not project the complete lit concept onto a model as a finished material.
Keep texture-generation source, atlas packing and final UV mapping distinct.

For single-texture formats, use one atlas with distinct UV regions. A successful
per-part material API call may actually affect the whole model; inspect output.
Compare decoded pixels when an editor re-encodes PNG bytes. Image generation,
paid services and production replacement still require their normal authority.

## 5. Diagnose and change one cause at a time

| Symptom | Check before changing geometry |
| --- | --- |
| Head seems narrow or torso short | Camera foreshortening and ratio in matched pose |
| Legs appear backwards/bent wrong | Forward axis, visible joint identity and rest vs display pose |
| Shoulder/hip looks plated | External overlapping caps and the whole mass profile |
| Pale belly floats like a plank | Cross-section continuity; not merely its paint colour |
| Rosettes stretch or break | UV axes, texel density, seam ownership and crop boundaries |
| Foot disappears in a screenshot | Framing, alpha/UV range, pose and visibility before deleting parts |

Keep a rejection ledger. If a change fixes one view but breaks another, retain the
evidence and resolve the contradiction before treating it as an improvement.
