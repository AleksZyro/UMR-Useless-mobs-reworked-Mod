# Acceptance and measurement

## Stage gates

Use `unverified`, `needs-change`, or `reviewed` with evidence, never a single green
status for the whole asset. User approval is recorded separately with its scope.

| Stage | Evidence needed | Cannot substitute |
| --- | --- | --- |
| Reference/camera | Source hash, observed landmarks, explicit pose/projection, complete comparable views | Guessing orthographic from a concept sheet |
| Form | Profiles/ratios plus full silhouette, front/side/rear and region close-ups; user's major objections resolved | Bone count, more cubes, prettier colour |
| UV/material | Actual mapped atlas, orientation/density/seams and distinguishing markings inspected | PNG loads, palette looks similar |
| Rig/animation | Whole-part ownership and actual time samples including extreme joints, starts/stops, attacks/grip | Static pose or one midpoint |
| Runtime | Target exporter and real loaded resources, scale/axes/hitbox/contact verified | Editor project export alone |
| Performance | Measured representative scene and stated hardware/settings | Fewer polygons alone |

Do not advance to final textures/animation with a known major form rejection.
If the user explicitly asks for a material experiment anyway, preserve the form
gate as failed and label the experiment. Do not imply the user approved a stage
because they said "continue".

## Difference ledger for each iteration

Record: region; visible mismatch; source observation (including uncertainty);
construction change; verification view; before/after paths; remaining issue;
disposition. Select the largest unresolved silhouette defect, not the easiest
detail. After two revisions with the same defect, reassess the construction and
camera before another patch. A method change must be concrete, not a new filename.

## Landmark helper

`python scripts/compare_landmarks.py annotations.json`

This read-only Python 3.11+ standard-library tool checks PNG paths/hashes/header dimensions and
reports reference-space errors after a declared **uniform scale + translation**.
It does not detect landmarks, fit a camera, trace silhouettes, align poses or
judge beauty; its header check is not a full PNG decode. It cannot certify model quality. Exit 2 = unusable input, exit 3 =
comparison alignment not verified, exit 0 = measurement calculated, NOT approval.

Input is JSON with `reference` and `candidate` objects, each containing `path`,
`sha256`, `size: [width,height]`, and a `points` map of point name to `[x,y]`.
Paths resolve relative to the JSON file. Only mutually visible points go in the
maps; list exclusions separately in the report you write. At least three shared,
non-collinear reference points are needed; choose landmarks across the object,
including every region being judged. Do not cherry-pick the points that improved.

Other fields:

- `registration: {scale: positive_number, translation: [tx,ty]}` maps candidate
  pixels to reference pixels. No nonuniform scale or image warp is supported.
- `alignment: {camera_verified: true, pose_verified: true, evidence: "..."}`.
  Both booleans must reflect actual inspection. The helper validates declarations,
  not the truth of that inspection. Never set them just to obtain exit 0.
- `reference_height_px`: observed reference subject height (not canvas height),
  positive and no larger than the image height.
- `marking_uncertainty_px`: nonnegative combined point-marking error bound in
  reference pixels. Report errors below this as inconclusive, not improvement.

Outputs include each signed offset, Euclidean error and error relative to subject
height, RMS point error, unmatched point names and `quality_approved: false`.
Do not turn these into "95% faithful". Any tolerances must come from the task,
image resolution and marking uncertainty, not an arbitrary universal 5% rule.

## Known negative case

An ocelot can have 259 valid cuboids, intact bones and 16 green tests while still
showing plate-like shoulders, a shelf-like belly and distorted rosettes. Such a
candidate fails form/material review. The correct outcome is a targeted profile
rebuild and controlled re-review, not more texture noise or a release.

Skill validation and scenario tests verify instruction/tool behaviour only.
Successful reconstruction of an unseen reference and user approval are still
needed before claiming this workflow produces the requested model quality.
