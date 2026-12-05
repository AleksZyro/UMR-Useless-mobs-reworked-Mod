# Articulated feature clearance

Use this when a jaw, brow, limb or another moving neighbour physically hides an important marking. It is a tested Silverfish example, not a general quality guarantee.

## Make a constrained anatomical change

Locate the marking on its original face/texels and identify the actual first occluder with unchanged exported XYZUV and fixed cameras. Preserve an isolated projection and an occluder-removal diagnostic. Do not enlarge or duplicate the marking merely to hide a physical-clearance defect.

Evaluate the whole part, its own pivot, the parent volume, floor and expected motion together. A box that still overlaps its parent can nevertheless leave its pivot outside its own shortened volume. Where the intended anatomy permits relocation, moving the whole component and its pivot together can preserve face dimensions and UV density. This is an option, not a rule that every occluder must move.

Inspect the rotation axis, cube rest rotation, parent space, animation channels and scale before assuming the same movement still works. A translation along the invariant axis of a pure rotation is a special case, not permission to ignore parent motion. With other rotation components, position/scale tracks or children, recompute the actual trajectory and affected hierarchy. Calibrate unsupported transform channels before using them.

After the edit, separately bind and test:

- Parent-side and child-side point reserves in transformed adjacent solids, including sampled extremes and neutral reset. A protected hinge point is not a complete overlap, collision or seam proof.
- Actual motion floor/support/reset measurements, with clock, units, sample interval and declared model/world floor. A finite body-space sweep is not continuous collision, controller blending or world foot locking.
- Marking projection, full opaque occlusion and diagnostic removal under identical cameras. Compare RGB×alpha rasters, not just threshold counts; transparent black can have different alpha without a visible colour difference. Raster equality proves only that camera/pose/control case, and finite centre rays do not measure continuous area.
- Shape/readability at the intended view and distance. A completely exposed eye can still be too small or visually weak.

## Demonstrated case, not a preset

V09 had improved resting eye visibility by lowering only each mandible top from3.1 to2.7 author units. Its child pivot stayed at2.8, outside its own box by0.1. That failed joint must not be relabelled as a successful clearance recipe.

V15 instead translates both whole boxes (`from`, `to`, cube origin) and their two bone pivots byY−0.4. Each box remains1.6 high;52 other whole cubes, all face UVs, original two cyan texels and five clips are unchanged. The relevant cube rest rotations and jaw tracks are pureY; that precondition was checked explicitly. The moving head still requires actual evaluation. These values belong to this anatomy; choose a displacement from the intended target, not from this record.

The actual GeckoLib4.8.4 export has54 cuboids/324 quads/23 bones and an owned256² atlas. Eleven full diagnostic states preserve13728 protected XYZUV rows and14256 UV rows exactly. A201-state attack sweep over0..0.5sec at0.0025sec steps captures all three joint cuboids and measures floor minima for all54. There are848 point-side witnesses across those212 states. Rest reserves are approximately0.75079 in the head and0.15 in each jaw; minimum attacking jawY is+0.3365024, whole-modelY+0.0331736 and resetXYZUV residual0 relative to declared modelY0.

At two unchanged orthographic rest cameras, all100 finite eye rays first hit the original head face. Full eye RGB×alpha products exactly equal isolated and no-mandible controls, as do V14/V15 isolated projections. At threshold0.5 the full mask counts rise81→205 frontally and48→117 obliquely. Antialiasing counts are not physical visible-area percentages. This did not test moving-eye visibility or arbitrary cameras.

Root personally inspected16 original control images plus15 V15 model images, two V14 colour comparisons and two own references. Head, block-tier crystals and material structure remain visually rejected. Hurt/Death minima remain−1.1230199337/−8.3885831833. This is Root-guided evidence gathered under frozen0.11, not an independent0.12 forward-generation or an Ice-and-Fire-quality match. No foreign pixels, existing runtime assets, renderer or loader were replaced.

## Pinned research evidence

In the UMR worktree:

- `Modelle/Exports/umr-studio/corrupted-silverfish/icefire-v15-eye-joint-20261012/evidence/eye-joint-actual-audit-v01.json`, SHA256 `98754a44b5d458f778ea0e85ee3bc82246359a4a54f81deb11c471a5e30a5b44`.
- The adjacent `eye-attack-actual-201-v01.json`, SHA256 `8ca6c6644149ed5dd378bab2ad1f18857b8adc400ea9db229c19154492b95272`.
- `docs/research/iceandfire-corpus-20261011/silverfish-eye-joint-v15-20261012/{baseline,candidate}/eye-control.json`, SHA256 `ce9928ba576baa1af5cfcd08bc46091e3872e27aca94d173fdb885e426e365c5` and `a158fac9834adccc23e0338b2e66d25b324308ea7c113cbf95bc7edc35c3782c`.

The standalone skill does not ship these candidate assets. Keep the scope and provenance distinction even when the research folder is unavailable.
