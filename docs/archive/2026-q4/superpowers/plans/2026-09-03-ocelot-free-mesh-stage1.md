# Ocelot Free-Mesh Stage 1 Implementation Plan

> **For agentic workers:** Use executing-plans inline, no subagents. Steps use
> checkbox syntax. Preserve the canonical linked worktree and all staged work.

**Goal:** Prove a free local Blender-to-GLB animated rigid-mesh roundtrip before
building the reference Ocelot with this representation.

**Architecture:** Separate local tooling and generated review output from the
mod. Blender's own exporter/importer transfers polygon meshes, PNG material and
rigid node animation. Compare real evaluated world-space vertices across sampled
times, topology, UVs and decoded texture pixels. A pure report validator fails
closed; a technical pass never means visual Ocelot approval.

**Tech Stack:** Portable Blender 4.5.9 LTS, bundled bpy/glTF exporter, Python
standard-library unittest; existing Python/Pillow only for preview packaging.

---

## Task 1: Local toolchain

- [x] Verify canonical worktree, project truth, approved spec and installed-tool search.
- [x] Download official Windows ZIP and SHA-256 file into `UmR/.tools/blender/`.
- [x] Compare checksum; extract into a new directory, inspect bundled GPL licence.
- [x] Run executable `--background --factory-startup --disable-autoexec --version`.
- [x] Inspect installed glTF export/import operator options before authoring API calls.

Portable executable: `UmR/.tools/b459/blender.exe`. The longer original extraction
path exceeded Windows' legacy module path length; only our new portable folder
was moved. No system settings or existing installations were changed.

## Task 2: Test-first evidence contract

Created `tools/free_mesh/test_probe_contract.py` and then
`tools/free_mesh/probe_contract.py`. Public function `validate_probe(report)`
raises ValueError for the tested missing/invalid evidence and returns
`{'technical_pass': True, 'visual_approval': False}` only for a passing report.

- [x] Tests: valid report accepted; missing field, modified texture, topology loss,
  >1e-5 world-coordinate error, nonfinite error, static animation and empty
  sample list rejected. Run `python -m unittest tools.free_mesh.test_probe_contract -v`.
- [x] Confirm missing validator causes the expected initial failure.
- [x] Implement the explicit checks and rerun the same tests.

## Task 3: Real animated export/reimport

Create `tools/free_mesh/blender_probe.py`, executable only in Blender:

```text
blender.exe --background --factory-startup --disable-autoexec
  --python-exit-code 1 --python tools/free_mesh/blender_probe.py -- OUTPUT_DIRECTORY
```

- [x] Create a non-box tapered closed polygon body and an independently rotating
  child mesh. Add a small asymmetric forward marker and generated checker PNG.
  None is presented as an Ocelot or final art.
- [x] Sample original world-space geometry, triangles, per-loop UVs and decoded
  texture; export `probe.glb` with node animation. Save `probe.blend`.
- [x] Clear only this background process's fixture scene; import GLB and sample
  the same timestamps. Compare mesh names, geometry, UV triangle signatures,
  texture and rigid motion; write `probe-report.json` and run report validator.
- [x] Render original/reimported start and midpoint images with the same camera,
  produce an animated preview from the actual timeline. Inspected start/mid/end
  frames and source/import midpoint; continuous GIF playback not independently reviewed.
- [x] Add missing/failed export cases without weakening numeric tolerances.
  Fractional frame 13.5 exposed Bezier/baked interpolation mismatch in v2.
  Explicit baked linear quaternion samples pass in v3 at unchanged 1e-5 tolerance.

## Stage 2 status

- [x] Separate free-polygon grey candidate with 30 whole rigid parts.
- [x] Five real Blender views, source snapshot, GLB and editable review scene.
- [x] Actual candidate export/reimport: names, parents, per-part triangle counts
  and world vertices match (max observed point-set error 0.0).
- [ ] Reference camera and landmark fitting. Current camera is approximate.
- [ ] Resolve remaining broad muzzle, blocky paws and pointed joint transitions.
- [ ] Obtain form review before final fur and animal animation.

Evidence and limitations: `docs/UMR_OCELOT_FREE_MESH_PILOT_2026-09-03.md`.

## Stage boundary and remaining approved work

This plan is the independently testable toolchain slice, not the whole Ocelot.
Next slice is the reference camera/landmark sheet and new shaped grey Ocelot
meshes with complete `.blend`/GLB and front/side/rear/three-quarter renders.
The form gate requires user review before final material/animal animation.
The approved spec then requires idle, start/walk/stop, bite, scratch, hurt,
death, a Forge-only opt-in runtime path, axis/contact/hitbox/reload tests and
measured performance. These are not marked completed by this probe.

No broad commits, no staged-user-change commits, no runtime resource overwrite,
no push/release. Report source paths and actual evidence at each gate.
