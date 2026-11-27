# Constrained reference fitting — implementation plan

> For agentic workers: execute in this existing canonical worktree. The user explicitly requested immediate implementation. Preserve all previous candidates and runtime resources; no commit, push, upload or foreground operation.

**Goal:** Replace another hand-adjusted head patch with a reproducible, uncertainty-aware fitting experiment on the actual Ocelot references.

**Architecture:** A NumPy-only bounded robust linear solver receives independently labelled 2D observations. A sparse, shared monotonic coordinate cage changes complete connected head pieces together; reference cameras and display pose remain separately recorded hypotheses. Unchanged copies, before/after residuals and actual Blender captures make failure visible.

**Tech stack:** Existing Python/NumPy, background Blender 4.5.9, JSON, unittest. No new runtime, paid service or uploaded model.

## 1. Solver (Luna, isolated two-file scope)

- [ ] Red-phase requirement was not fully met: initial solver-test invocation failed on missing pytest before reaching the missing solver. Recorded honestly; tests then converted to unittest.
- [x] Create `tools/free_mesh/constrained_reference_fit.py` with `solve(A, b, sigma, lower, upper, prior=None, prior_strength=0.02, huber_delta=2.0)`.
- [x] Recover a known full-rank fit; enforce bounds; resist an outlier; report data nullity despite priors; reject invalid inputs.
- [x] Run `python -B -m unittest tools.free_mesh.test_constrained_reference_fit -v`.

## 2. Actual reference experiment (main)

- [x] Create `tools/free_mesh/test_ocelot_constrained_fit.py`: identity cage, positive monotonic mapping, symmetry, shared attachment motion, invalid ownership and source-integrity rejection. Missing-module red phase observed, then green.
- [x] Create `tools/free_mesh/ocelot_constrained_fit.py`: frozen v6 source hashes; visible semantic observations; source pixel uncertainty; a bounded X/Z-only cage (no unverified width edit); fixed camera and pose metadata; separate prior and data diagnostics.
- [x] Use original oblique illustration and frontal sheet as development evidence. The two raster windows received equal weights in this experiment; not evidence of equivalent reference authority. Cameras remain uncalibrated; no holdouts.
- [x] Add true reference foreground analysis and full projected-triangle-union pattern search in `reference_mask_fit.py` and `ocelot_mask_constraints.py`.
- [x] Emit `Modelle/Exports/ocelot_constrained_reference_20260906_v1/` with rest/display geometry and before/after reports. All local face orientations and closed-owner checks pass; no form approval.

## 3. Real verification and handoff

- [x] Render unchanged-before and fitted-after using identical cameras. Render orthogonal rest views; verify static GLB reimport separately from appearance.
- [x] Inspect actual head/whole captures against untouched references. Show unresolved discrepancies; fitted landmark errors are not a percentage of visual fidelity.
- [x] Compare CPU-fitting masks against real Blender alpha: 2–6 pixels difference per head capture. Bind actual mesh witnesses and 12 captures.
- [x] Correct registration-sensitivity stage mismatch and add red/green regression test. Final focused suite: 17 tests pass.
- [x] Document research, hardware limits, test outputs and remaining limitations in `docs/UMR_OCELOT_CONSTRAINED_METHOD_2026-09-06.md`. Active-state history retained.

**Outcome:** Method experiment implemented and tested. Requested 1:1 model quality NOT achieved. No final textures, animation or runtime promotion. A full anatomy-capable reconstruction remains required; do not continue indefinitely by remapping the same rejected head.

## Acceptance boundary

This experiment is not neural-model training, not a finished texture or animation, and not a promise of exact recovery from generated illustrations. A fit must not use camera changes to hide shape changes, assign an iris point to an eye socket, project the illustration as final material, or claim success from synthetic tests alone. If the representation still cannot express the reference, retain that failure and change representation rather than repeating parameter patches.
