# Ocelot connected-head implementation plan

> Execution stays in this task, without review interruptions at the user's request. No commit, runtime replacement, reference edit, or visible preview opening is authorised by this plan.

**Goal:** Replace the rejected guessed-depth face with independently testable, connected anatomical solids and assess actual renders against the untouched reference.

**Architecture:** A coordinate-plane solid union/difference builds exact boundary meshes from authored boxes. The head, recessed eyes and integrated upper muzzle are one closed object. Ears and lower jaw remain complete rigid children. Existing body and camera remain frozen for a controlled head comparison. Semantic flat materials distinguish cream fur from geometric protrusions; they are not final texture.

**Tech Stack:** Local NumPy, unittest, Blender 4.5 background renderer, GLB export, unchanged original reference.

## Execution

- [ ] Write `test_orthogonal_solid.py`; run `python -B -m unittest tools.free_mesh.test_orthogonal_solid` before implementation. Cover exact volume, positive winding, manifold edges, overlap, recess, input validation and grid guard.
- [ ] Implement `solid_mesh(boxes, cuts=())` in `orthogonal_solid.py`, using all boundary coordinate planes rather than sampled voxels. Emit only occupied-to-empty boundary quads with shared vertex indices. Run the same tests.
- [ ] Write `test_ocelot_connected_head.py` before `ocelot_connected_head.py`. Verify connected closed geometry, planar faces, whole-part ownership, anatomical hinge embedding, symmetry, unchanged non-head geometry and rigid rest-to-display transforms.
- [ ] Build the new head from a skull, forehead, cheek and upper-muzzle union. Cut shallow eye recesses and a short muzzle cleft. Use an independently attached nose, a solid lower jaw and recessed ear cups, not colour-plane mesh scraps.
- [ ] Render actual before/after head and full-body views with one camera and identical lights. Inspect muzzle attachment, eye recess, brow, cheek outline, ear bases and jaw. Revise the actual geometry if those fail; do not compensate with per-feature warping or screenshot edits.
- [ ] Test static GLB roundtrip and six actual directions. Record failures as failures: neither structural tests nor camera equations imply source agreement, animation readiness or Minecraft readiness.
- [ ] Record the actual outcome, source hashes, files, tests and remaining visual differences. No claim of 1:1 without supporting visual evidence and user acceptance.

## Observed rejection, not a new design

The old oblique render has a broad continuous forehead bar, faceted triangular cheeks, a bracket-like lower jaw and separately stuck-on muzzle. The reference instead has a connected lower face with cream regions on the same skull surface, a compact rectangular nose, short integrated muzzle and thin ear rims. Colour boundaries must not all become geometric depth changes.

## Execution outcome

The bounded implementation and verification work was executed in three private studies, including a subsequent planar crown cut. The requested visual result was **not achieved**. Do not interpret completed construction work as plan-goal completion: the exact reconstruction remains needs-change. See `docs/UMR_OCELOT_CONNECTED_HEAD_2026-09-05.md` for the actual differences, 46-test result and static 27-part GLB roundtrip. No final texture/animation/runtime promotion occurred, and no further visible candidate was opened for the user.
