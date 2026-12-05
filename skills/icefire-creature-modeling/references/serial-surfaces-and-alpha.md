# Serial anatomy and alpha-dependent form

Read this when deciding whether a repeated surface motif is appropriate, sharing an atlas across palettes, or reviewing a cuboid whose visible form depends on transparent texels or inner parts. These are conditional decisions, not a requirement to imitate Deathworm.

## Repetition needs an anatomical reason

Identify the intended repeated unit and its axial direction: successive body segments, joint rings, feather ranks or another explicit anatomical sequence. Reuse can reinforce that sequence. A rectangle repeated because unrelated faces happen to have the same UV size has no such rationale.

Choose which boundaries belong to actual segment ends and which markings cross a whole surface. Keep their orientation and physical scale tied to the anatomical frame when repacking UVs. Palette variants may share the same geometry, UVs and ownership while changing colours; compare the mapped results, not only standalone PNGs. Do not force random variation, a light quiet belly or a ban on bands onto every family. Unique eyes, important markings and nonrepeating major masses still need their own treatment.

The assembled official Deathworm provides a concrete counterexample to a blanket anti-repetition rule: five large body boxes share one UV arrangement and four narrower connectors share another. All three native128×64 palettes preserve the same alpha map. The inspected body is visibly striped in upper, side and underside views. Its straight serial anatomy is not a profile template for an irregular crystal-bearing arthropod.

## Full solid boxes and visible alpha surfaces are different controls

When meaningful parts of a mapped face are transparent, retain a full-solid neutral view to inspect the actual cuboid envelope, but do not use that view alone to judge the final visible opening or outline. Inspect the native/unlit surface and, where ambiguity remains, an alpha-aware neutral control with the same geometry, camera and pose. Record whether inner surfaces, a second layer or a neighbour supply the visible region. Use controlled alpha sampling; a transparent texel is not an empty volume or proof of a safe view from behind.

Declare the target alpha contract and whether the editor diagnostic approximates it. A blended Blender mask is not an actual Minecraft cutout/glow shader test. Do not change alpha merely to conceal a bad joint or replace the intended body mass. Check motion before removing surfaces or inner parts hidden only in rest.

In the inspected source, `Head/north` assigns64 opaque and36 transparent texels in every Deathworm palette. The native mouth, inner boxes and teeth cannot be inferred from a fully opaque clay render alone. The bite code also translates two inner jaw extenders; no actual source animation or client shader was executed in this anchor.

## Evidence boundary

The new source anchor comprises38 literal closed boxes/228 quads, three native atlases and28 matched seven-view renders, all31 originals personally inspected by Root. All228 UV rectangles and twelve constructor-rest body-chain hinge points were checked. Actual Blender XYZ/UV readback error0 confirms scene construction only. It does not prove Java/Citadel/JOML parity, moving seams, real entity scale, camera-visible area, FPS or original-model quality equality.

The DreadScuttler anchor likewise uses33/198 and21 render originals plus two native atlases, not an own-model generation. Its18 `HeadBase/down` eye texels become frontal through the source rotations; eight others belong to the east/west faces. Source face names are not final world-facing directions.

Both anchors are development evidence. No original pixels or geometry belong in a new own creature. Independent instruction use and a creature family not used to derive the rule are still required before claiming generalisation. UMR pinned source data, original review ledgers and actual render hashes are in `docs/research/iceandfire-corpus-20261011/`; standalone skill use does not require that repository to exist.
