---
name: umr-rig-animation
description: Design and audit UMR bones, pivots, orientation and animation clips for Blockbench, GeckoLib and the custom runtime; use when a model must move, attack or hold an item without seams.
---

# UMR rig and animation

Read and pin the active Minecraft, Forge and GeckoLib versions from `gradle.properties` on every run. The current UMR baseline is Minecraft 1.20.1, Forge 47.4.16 and GeckoLib 4.8.4. This is the resolved project baseline, not a promise that it is the newest version. Do not import Minecraft 1.21 or GeckoLib 5 patterns into this 1.20.1 project.

## Version and editor boundary

- Keep the runtime GeckoLib dependency and the Blockbench editor plugin separate. The runtime version comes from `gradle.properties`; the editor/plugin version is discovered from the installed Blockbench setup and must not be inferred from the runtime jar.
- When `geckolib_version` changes, rerun the narrow compile and client animation checks before changing any model or renderer code. Update probes and compatibility metadata from the project property instead of copying an old patch number.
- GeckoLib 5 is a separate migration target for newer Minecraft versions. It is not a drop-in update for this GeckoLib 4 / Minecraft 1.20.1 project.

## Rig choice

- Preserve connected shells on one body bone unless the runtime has verified weighted deformation.
- Use rigid bones for disconnected components and intentional hinges. Do not split a connected surface by face centroid or coordinate plane.
- For weighted meshes, run `python tools/skills/minecraft-tripo-rigging/scripts/audit_mesh_rig.py <file>` and treat unapproved cross-bone seams as failures.
- Keep pivots at measured anatomical joints; never repair a camera or pose mismatch by distorting the rest mesh.

## Animation workflow

1. Verify the rest pose and forward axis in front, side and rear views.
2. Define named idle, walk, attack, hurt and death clips from one explicit source. Java timing and a static Blockbench file are not automatically the same animation source.
3. Check each joint at neutral, mid-stride, contact and recovery frames. Reject gaps, collapsed triangles, double rotations, foot sliding and detached held items.
4. In the real client, move the entity forward and confirm the head leads displacement. Correct one renderer-level orientation only after measuring the source axis.
5. Store the animation files, pivot report, pose screenshots and exact source hashes under the candidate directory.

## Editor boundary

Use Blockbench MCP only if Blockbench Desktop and the plugin are visibly running. A `.bbmodel` containing zero animations cannot pass the animation gate, even if Java runtime curves work. If the editor is unavailable, record the gap instead of creating a second unverified curve.

## Handoff

Mark `rig_animation` passed only with a real export/import check, a closed animation loop where applicable, a moving-client capture and a no-seam audit. Keep runtime assets untouched until release QA explicitly approves them.
