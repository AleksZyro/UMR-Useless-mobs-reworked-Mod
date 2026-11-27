---
name: minecraft-tripo-rigging
description: "Convert imported creature meshes into usable Blockbench/GeckoLib models and rigs. Inspect topology, bone structure, export compatibility and animation quality."
---

# Minecraft Tripo Rigging

## Core principle

Preserve the approved source before adding motion. A voxel-looking triangle mesh is not automatically a cube model. Keep the mesh when exact source fidelity matters; rebuild with cuboids only after a voxel-occupancy and UV comparison proves the approximation acceptable.

**REQUIRED BACKGROUND:** Use `minecraft-geckolib-curios-blockbench`, `debugging-and-error-recovery`, and `incremental-implementation`. Verify the exported model with the mandatory checks in this skill before reporting completion.

## Safe workflow

1. Freeze source bytes, licence, texture hash, triangle count, bounds, forward axis, and front/right/back/top reference views.
2. Inspect connected components, coincident positions, UV seams, normals, scale, and runtime support before choosing mesh or cuboids.
3. Keep each connected visible shell on one bone unless weighted skinning exists. For rigid appendages, assign a complete triangle or cuboid only when all its corners lie inside one anatomical joint envelope. Put bridge and ambiguous geometry on the body bone.
4. Build a seam graph from coincident positions after segmentation. No edge may connect two independently animated appendage bones. Allow only deliberate body-to-appendage joints; otherwise regroup geometry or use weighted skinning. Never fix this by increasing tolerances or allowlisting torso or appendage-to-appendage cuts.
5. Place each appendage pivot at its covered attachment inside the body silhouette. Hidden overlap must remain inside the torso through the full motion range.
6. For insect walking, use alternating tripods. Use a closed 32+1-frame cycle when strong motion needs smoothness: fore/aft swing, lift only during swing, restrained body bob, identical first and last poses, bounded adjacent angular steps, and verified ground clearance.
7. Test forward travel in the real client. If the head trails displacement, correct one renderer-level Y rotation; never rewrite mesh coordinates or UVs.
8. Export Blockbench, runtime geometry or custom mesh, animations, and texture from one approved source with deterministic ordering and atomic publication.
9. Show front, side, top, perspective, idle, two opposite stride frames, and an in-client moving entity before promotion.

## Mandatory checks

Run the seam audit before integration:

```powershell
python scripts/audit_mesh_rig.py MODEL.bbmodel `
  --allow-seam body:leg_front_left `
  --allow-seam body:leg_front_right
```

List every intentional joint explicitly. A nonzero exit blocks promotion.

The checker supports group-owned rigid meshes and native Blockbench armature weights. Weighted meshes are checked for normalized finite weights, matching weights at coincident positions and coherent absolute bone origins. Empty or mesh-free documents fail. This seam and weight audit covers its declared data checks. Inspect exported deformation, UVs and runtime support separately.

## Release gate

Do not call a model finished unless all are true:

| Check | Required evidence |
| --- | --- |
| Fidelity | Same source texture, complete face/UV preservation, matching silhouette |
| Cohesion | Zero appendage-to-appendage or torso-to-torso seam edges |
| Motion | Closed loop, visible alternating limbs, smooth adjacent steps, no ground clipping |
| Direction | Head points along measured displacement |
| Runtime | Build passes, client loads, moving screenshot/video inspected |
| Safety | Previous production assets preserved until user approval |

## Common mistakes

- Face-centroid or nearest-seed segmentation can slice one visible shell.
- More bones worsen cracks when the mesh has no weights.
- A static render does not prove gait, direction, or seam safety.
- A successful `.bbmodel` export does not prove GeckoLib runtime compatibility.
- Triangle-to-cube conversion cannot be called exact without measured silhouette, occupancy, and UV agreement.
- Never promote generated assets before the visual checkpoint is approved.
