# Reference-modelling skill revision 2 — evaluation

Date: 2026-09-03. Scope: improve the installed skill, not modify/release a mob.

## Failure being addressed

The user rejected repeated ocelot reconstructions despite structural checks. The
supplied reference/current comparison exposes a silhouette/material mismatch:
plate-like shoulder and hip masses, a shelf-like belly, insufficiently faithful
limbs/face and distorted markings. Structural validity cannot resolve this.

## Baseline and forward test

Two independent Luna agents inspected the same user images, under a hypothetical
20-minute iteration budget, five previous revisions and 16 green structure tests.
They supplied work orders, not actual reconstructed models.

- Baseline without this skill correctly rejected the candidate and separated
  structure from appearance. However, it proposed an orthographic/side view
  without establishing source projection, an arbitrary roughly 5% acceptance
  threshold, and several anatomical changes in one iteration.
- Revised-skill scenario selected a targeted shoulder/chest/belly profile rebuild,
  preserved the rejected candidate, treated camera comparison as provisional,
  and kept visual approval distinct from cube/test counts.
- Transfer case A: “continue” after form rejection did not become form approval;
  passing atlas tests did not permit claiming the form was fixed.
- Transfer case B: contradictory ear geometry was marked ambiguous, with a
  dominant source view and no fabricated merged certainty.
- Forward test exposed an ambiguity about rerendering the source. The text was
  corrected: reference image is immutable; identical camera/lighting apply only
  to prior/new candidate renders, fitted to that reference. A follow-up read-only
  test understood this correctly and refused a geometry measurement before
  comparable camera/pose evidence.

This is a small qualitative instruction evaluation, not a statistical benchmark,
an unseen-image modelling test, or evidence of Ice-and-Fire/Tripo-level output.

## Executable checks

Run from this directory:

`python test_compare_landmarks.py`

18 synthetic tests passed: uniform alignment arithmetic, known signed offsets
and RMS, uncertainty boundary, missing comparison evidence, stale image hash,
header dimensions, invalid PNG header, invalid numbers, forbidden nonuniform
registration, collinear/missing points, unmatched names, bounds, duplicate JSON
keys, CLI error handling and unchanged input. The helper writes no output files.

The helper checks PNG headers and hashes, not full image decoding. It operates
on manually marked points, not segmentation or automatic camera reconstruction.
It always reports `quality_approved: false` and refuses measurements when the
camera/pose declarations are unverified. Those declarations remain human/agent
inspection evidence; the program cannot establish their truth.

Skill-creator `quick_validate.py` passed on the staged package. This validates
frontmatter/package conventions only, not geometry, texture or artistic skill.

## Deployment and remaining evidence

Install only the staged SKILL.md, references and helper into the existing global
skill. Preserve agents/openai.yaml. Back up original files and guard their hashes
before replacement. Test fixtures and this report stay in the workspace lab.

No runtime resource, model, texture, animation, build, commit or release is changed
by this revision. The next meaningful test is an actual controlled ocelot-region
reconstruction against the approved reference. An unseen-reference reconstruction
and explicit visual review are still needed before claiming general improvement.
