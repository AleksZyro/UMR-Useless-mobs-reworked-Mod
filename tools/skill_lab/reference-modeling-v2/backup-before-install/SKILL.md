---
name: minecraft-reference-modeling
description: Reconstruct Minecraft creatures, items and props from approved reference images in Blockbench. Use for image-to-model requests, faithful concept copying, proportion repair and iterative visual matching. Covers reference locking, camera-matched comparisons, rigid bones, UV design and staged acceptance; does not promise exact hidden geometry or automatic Tripo-equivalent generation.
---

# Reference-faithful Minecraft modelling

Treat this as an experimental workflow, not a trained image-to-3D model.
Never describe a draft as high quality because tests pass.

## Reference contract

1. Verify the canonical project/worktree and read its instructions.
2. Locate and actually view the approved image; record absolute path and SHA-256.
   Show alternatives if the intended reference is ambiguous. Never replace or
   regenerate the reference silently.
3. Record the actual source model and runtime format/version separately. A review
   candidate is not automatically the active game model.
4. Read blockbench-use and the relevant modelling/texturing/animation skills.
   Inspect live tool schemas before using their examples.
5. Make a new project and unique output folder; preserve existing tabs and files.
6. Mark at least eight visible landmarks in image pixels: nose, crown, shoulder,
   hip, elbow, hock, sole, tail base/tip. Record bounding boxes and ratios.
7. Classify choices as observed, inferred or unresolved. Choose a dominant view;
   document contradictions between views instead of averaging incompatible shapes.
   Do not treat a perspective concept as a precise orthographic blueprint.
8. Fix front/up axes, ground plane, model units and intended scale before building.

## Shape-first reconstruction

- Capture the actual baseline. Match reference yaw, elevation, projection and
  framing before changing geometry to compensate for a camera mismatch.
- Use a visible neutral flat material. Missing-texture patterns are not clay;
  null cube-face textures hide faces in Blockbench.
- Build head, neck, chest, waist, haunches and limbs first. Adjust the largest
  projected differences before details. No invented armour, plates or micro-cubes.
- Keep the entire model in frame. Inspect captures for empty images, clipping,
  wrong project, wrong view and occlusion before presenting them.
- Present unchanged reference and actual editor render side by side, labelled.
  Never substitute AI-generated art for an editor/runtime screenshot.
- Compare landmarks and silhouette in the dominant view, then front, both sides,
  rear and three-quarter. Report concrete differences; do not invent similarity
  scores. Pixel metrics require aligned cameras and independent masks/landmarks.
- Seek visual feedback before final textures when major anatomy remains wrong.
  Respect previous explicit design approval; do not repeatedly reopen it.

## Rigid anatomical segmentation

- Assign each whole cuboid or intentional closed component to one bone. Never
  split vertices by coordinate thresholds or steal distant parts to fill a bone.
- Place pivots inside actual joint connections. Use covered internal overlap,
  not visible air gaps. Empty parent/weapon-anchor bones are legitimate.
- Quadrupeds need independent ears, head/jaw, neck/chest/pelvis, four upper/lower/
  paw chains and a segmented tail appropriate to the reference.
- Shoulder motion must not drag the ribcage. Hand anchors must inherit the hand.
- Test each joint and extreme pose. Stable edge lengths alone do not prove
  closed joints or natural motion.

## Surface, animation and runtime

- After shape approval, allocate UV regions and deliberate texel density for
  face, coat, ears and tail. Match reference markings; avoid random texture noise.
- Do not use a whole lit concept as a production UV atlas. Preserve handmade
  textures. Use the built-in image generator when requested for raster work.
- Prove a round trip through the actual target exporter before relying on a
  geometry type; free meshes may not survive cuboid GeckoLib exporters.
- Animate only after shape approval. Verify planted feet, forward motion, head
  independence, weapon grip and server contact timing.
- Verify identical exported model/UVs/bones/clips in the actual runtime, with
  hashes and real images. Keep visual, rig, gameplay, hitbox and performance gates
  separate. Never claim FPS gains from triangle counts alone.
- Do not publish or replace production resources until required gates pass.

## Deliver and improve

Deliver editable source, real captures, reference contract and remaining visible
differences. Label draft/verified/unverified states. Turn user corrections into
one targeted change and repeat the same-camera comparison.
Generalise a lesson only after testing it; never hardcode one ocelot as a universal
recipe. Read references/acceptance.md for the worksheet and known pilot limitations.
Never steal focus, paste game commands, use paid generation or bypass permissions.
