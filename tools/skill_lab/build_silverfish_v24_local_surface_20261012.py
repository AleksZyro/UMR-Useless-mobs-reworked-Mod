"""Independent warm skill0.14 test: locally authored V22 ventral surface.

Only the bounded lower fields of ten explicit body UUIDs may change pixels.
The frozen V22 elements, face UVs, outliner and all clips remain exact.
No source-anchor pixels, V23 painter, exporter, editor or renderer is used.
"""
from __future__ import annotations

import sys
sys.dont_write_bytecode = True

import base64
import copy
import hashlib
import importlib.util
import io
import itertools
import json
import math
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
CANDIDATE = ROOT / "Modelle/Exports/umr-studio/corrupted-silverfish/icefire-v24-local-surface-20261012"
FREEZE = CANDIDATE / "evidence/input-freeze-v01"
V22 = ROOT / "Modelle/Exports/umr-studio/corrupted-silverfish/icefire-v22-spike-completeness-20261012"
FACES = ("north", "east", "south", "west", "up", "down")

# Each row is an anatomical unit. UUID membership is deliberate and exhaustive;
# the first UUID supplies the author-rest frame, not a cube-name heuristic.
UNITS = [
    dict(unit="shoulder-ventral", members=["24dc4fa8-5936-5376-bcb4-afc29c116015"], crease=.72, sweep=.13, flank=.52),
    dict(unit="anterior-main-ventral", members=["c5dfe897-0e0a-5c7e-aeba-bfb238e2b919", "6e86d9a4-221c-5a34-aa1f-69697c7c9f73"], crease=.66, sweep=.18, flank=.58),
    dict(unit="posterior-main-ventral", members=["82e13de7-89b0-5864-97dc-8a9efd8e12f6", "36bd435a-87f2-51c3-af57-ff10a1f286df"], crease=.79, sweep=.10, flank=.46),
    dict(unit="rear-abdomen-ventral", members=["ba02e300-e4ba-50d9-a3e1-eda4c2c0bbee"], crease=.62, sweep=.20, flank=.50),
    dict(unit="rear-narrow-ventral", members=["602f3964-db7a-5e70-8a6c-fc944ee8e0ef"], crease=.70, sweep=.09, flank=.42),
    dict(unit="terminal-ventral", members=["a68df6e1-b405-55f1-a6c1-5545838234bc"], crease=.65, sweep=.10, flank=.52),
    dict(unit="tail-root-ventral", members=["d4eae493-28c8-5246-b484-5723c4aec1b2"], crease=None, sweep=0, flank=None),
    dict(unit="tail-distal-ventral", members=["c38e382c-9aca-596f-a6f5-8061cb9e6174"], crease=None, sweep=0, flank=None),
]
PALETTE = [(38, 27, 47), (47, 31, 58), (60, 39, 73), (74, 48, 85), (87, 58, 98)]
CORRUPTION = [(87, 27, 67), (113, 33, 80), (139, 39, 92)]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def png(image):
    stream = io.BytesIO()
    image.save(stream, format="PNG", optimize=False)
    return stream.getvalue()


def write_new(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as handle:
        handle.write(data)


def json_new(path, document):
    write_new(path, (json.dumps(document, indent=2, ensure_ascii=False) + "\n").encode("utf-8"))


def load_frozen_api(relative, module_name):
    path = FREEZE / relative
    spec = importlib.util.spec_from_file_location(module_name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def inverse_frame(point, frame):
    x, y, z = [point[i] - frame["origin"][i] for i in range(3)]
    rx, ry, rz = [math.radians(v) for v in frame["rotation"]]
    x, y = math.cos(rz) * x + math.sin(rz) * y, -math.sin(rz) * x + math.cos(rz) * y
    x, z = math.cos(ry) * x - math.sin(ry) * z, math.sin(ry) * x + math.cos(ry) * z
    y, z = math.cos(rx) * y + math.sin(rx) * z, -math.sin(rx) * y + math.cos(rx) * z
    return [x + frame["origin"][0], y + frame["origin"][1], z + frame["origin"][2]]


def make_context(document, api):
    by_uuid = {e["uuid"]: e for e in document["elements"]}
    contexts = {}
    unit_rows = []
    for definition in UNITS:
        cubes = [by_uuid[u] for u in definition["members"]]
        assert all(c["surface_region"] == "body" and c["material_role"] == "chitin" for c in cubes)
        assert len({c["rig_bone"] for c in cubes}) == 1
        frame_cube = cubes[0]
        frame = dict(origin=frame_cube["origin"], rotation=frame_cube["rotation"])
        lower, upper = frame_cube["from"], frame_cube["to"]
        depth, width, height = upper[2] - lower[2], upper[0] - lower[0], upper[1] - lower[1]
        band_height = min(1.65, height * .52)
        row = dict(definition, frame=frame, half_width=width / 2, center_x=(lower[0] + upper[0]) / 2,
                   front_z=lower[2], axial_length=depth, floor_y=lower[1], band_height=band_height,
                   coordinate_contract="inverse Rz*Ry*Rx author-rest frame; lateral X, ventral Y, posterior +Z; physical model units",
                   bounded_edit="lower slab only: floorY-.22 <= frameY <= floorY+bandHeight; within anchor longitudinal extent + .40 reserve",
                   mandatory_features=["quiet-ventral-field", "paired-ventral-lobes"] + (["anatomical-posterior-crease"] if definition["crease"] is not None else []),
                   optional_features=["flank-fold", "limited-corruption"] if definition["flank"] is not None else [],
                   deferred_features=["tail medium-scale crease: tiny current islands; preserve simple low-contrast taper"] if definition["crease"] is None else [])
        unit_rows.append(row)
        for cube in cubes:
            assert cube["uuid"] not in contexts
            contexts[cube["uuid"]] = row
    assert set(contexts) == {e["uuid"] for e in document["elements"] if e.get("surface_region") == "body"}
    return contexts, unit_rows


def paint_lower_field(point, context):
    """Whole anatomical surface field, never an independent UV-face frame."""
    x, y, z = inverse_frame(point, context["frame"])
    floor, band = context["floor_y"], context["band_height"]
    if y < floor - .22 or y > floor + band or not context["front_z"] - .40 <= z <= context["front_z"] + context["axial_length"] + .40:
        return None, "retained-upper-body"
    lateral = min(1.35, abs(x - context["center_x"]) / context["half_width"])
    t = (z - context["front_z"]) / context["axial_length"]
    h = (y - floor) / band
    # A restrained broad axial centre field with softer bilateral outer lobes.
    # The centre is quieter; its two sides receive one anatomical boundary,
    # not a repeated decorative frame on every face or every small cuboid.
    quiet_width = max(.24, min(.60, .30 / context["half_width"]))
    index = 2 if lateral < quiet_width else 3 if lateral < .70 else 1
    if .20 < t < .58 and lateral < .62:
        index = min(3, index + 1)
    if h > .65 and lateral > .70:
        index = 2
    feature = "quiet-ventral-field" if lateral < quiet_width else "paired-ventral-lobes"
    crease = context["crease"]
    if crease is not None:
        centre = crease + context["sweep"] * max(0, lateral - .18)
        physical_distance = (t - centre) * context["axial_length"]
        if abs(physical_distance) < .30:
            index, feature = 0, "anatomical-posterior-crease"
        elif -.62 < physical_distance <= -.30 and lateral < .82:
            index, feature = 4, "crease-leading-ridge"
    if context["flank"] is not None and lateral > .83 and h > .15:
        fold = context["flank"] + .22 * (t - .5)
        if abs(h - fold) * band < .23 and .10 < t < .84:
            index, feature = 0, "flank-fold"
        elif .10 < t < .68 and h > fold:
            index, feature = 3, "flank-lobe"
    # Two intentionally bounded lower lateral corruption fields on the two
    # major body masses. No repeated hot-pink belly stripe and no crystal code.
    sign = 1 if x >= context["center_x"] else -1
    if context["unit"] in ("anterior-main-ventral", "posterior-main-ventral") and lateral > .78:
        tc = .31 if context["unit"] == "anterior-main-ventral" else .55
        tc += .09 if sign < 0 else 0
        field = ((lateral - 1.0) / .32) ** 2 + ((h - .52) / .27) ** 2 + ((t - tc) / .18) ** 2
        if field < 1:
            return CORRUPTION[0 if field > .62 else 1 if field > .24 else 2], "limited-corruption"
    return PALETTE[index], feature


def pixel_counts(image, bounds):
    x0, y0, x1, y1 = bounds
    return Counter(image.getpixel((x, y)) for y in range(y0, y1) for x in range(x0, x1))


def main():
    started = datetime.now(timezone.utc).isoformat()
    assert not (CANDIDATE / "model/silverfish-study.bbmodel").exists(), "Never overwrite a candidate"
    freeze_manifest_path = CANDIDATE / "evidence/before-painter-input-freeze-v01.json"
    freeze_manifest = json.loads(freeze_manifest_path.read_text(encoding="utf-8"))
    assert freeze_manifest["painter_authored_or_executed"] is False
    for row in freeze_manifest["files"]:
        assert sha((CANDIDATE / row["frozen_path"]).read_bytes()) == row["sha256"]
    guarded = {str(p): sha(p.read_bytes()) for p in V22.rglob("*") if p.is_file()}
    for row in freeze_manifest["files"]:
        guarded[row["source"]] = sha(Path(row["source"]).read_bytes())
    inspect = json.loads((CANDIDATE / "evidence/project-inspect-v01.json").read_text(encoding="utf-8"))
    for row in inspect["runtime"]["files"].values():
        p = ROOT / row["path"]
        guarded[str(p)] = sha(p.read_bytes())
    api = load_frozen_api("icefire/scripts/paint_semantic_atlas.py", "v24_frozen_atlas_api")
    audit_api = load_frozen_api("icefire/scripts/audit_bbmodel.py", "v24_frozen_audit_api")
    raw_source = (FREEZE / "input-v22/silverfish-study.bbmodel").read_bytes()
    source = json.loads(raw_source)
    for cube in source["elements"]:
        api.validate_cube(cube)
    api.verify_owners(source)
    source_atlas = Image.open(FREEZE / "input-v22/silverfish-study.png").convert("RGBA")
    assert source_atlas.size == (256, 256)
    embedded = Image.open(io.BytesIO(base64.b64decode(source["textures"][0]["source"].split(",", 1)[1]))).convert("RGBA")
    assert embedded.tobytes() == source_atlas.tobytes()
    contexts, unit_rows = make_context(source, api)
    image = source_atlas.copy()
    checker = Image.new("RGBA", image.size, (0, 0, 0, 0))
    occupied, allowed, feature_ledger, rows = set(), set(), [], []
    total_feature = Counter()
    unit_counts = {row["unit"]: Counter() for row in unit_rows}
    dense_unit_counts = {row["unit"]: Counter() for row in unit_rows}
    for ci, cube in enumerate(source["elements"]):
        for fi, face in enumerate(FACES):
            uv = cube["faces"][face]["uv"]
            assert all(type(v) is int for v in uv)
            x0, y0, x1, y1 = uv
            w, h = x1 - x0, y1 - y0
            assert w > 0 and h > 0
            before_colors = pixel_counts(source_atlas, uv)
            counts, touched = Counter(), 0
            corners = [api.author_point(cube, api.face_local(cube, face, u, v)) for u, v in ((0, 0), (1, 0), (0, 1), (1, 1))]
            for py in range(h):
                for px in range(w):
                    xy = (x0 + px, y0 + py)
                    if cube["uuid"] in contexts:
                        point = api.author_point(cube, api.face_local(cube, face, (px + .5) / w, (py + .5) / h))
                        rgb, feature = paint_lower_field(point, contexts[cube["uuid"]])
                        counts[feature] += 1
                        if rgb is not None:
                            allowed.add(xy)
                            image.putpixel(xy, (*rgb, 255))
                            touched += 1
                            total_feature[feature] += 1
                            unit_counts[contexts[cube["uuid"]]["unit"]][feature] += 1
                            feature_ledger.append(dict(cube_uuid=cube["uuid"], unit=contexts[cube["uuid"]]["unit"], face=face, atlas_xy=list(xy), author_rest_xyz=point, feature=feature, rgba=[*rgb, 255]))
                    index = ci * 6 + fi
                    base = (64 + index % 168, 48 + index * 37 % 184, 56 + index * 101 % 176)
                    rgb_checker = base if (px // 2 + py // 2) % 2 == 0 else tuple(v // 2 for v in base)
                    if px == py == 0:
                        rgb_checker = (255, 255, 255)
                    elif py == 0:
                        rgb_checker = (245, 142, 35)
                    elif px == 0:
                        rgb_checker = (32, 202, 232)
                    checker.putpixel(xy, (*rgb_checker, 255))
            gutter_points = []
            for py in range(-2, h + 2):
                for px in range(-2, w + 2):
                    xy = (x0 + px, y0 + py)
                    assert 0 <= xy[0] < 256 and 0 <= xy[1] < 256
                    assert xy not in occupied, "Existing face/gutter overlap must be resolved, not repacked silently"
                    occupied.add(xy)
                    if not 0 <= px < w or not 0 <= py < h:
                        nearest = (x0 + max(0, min(w - 1, px)), y0 + max(0, min(h - 1, py)))
                        checker.putpixel(xy, checker.getpixel(nearest))
                        if cube["uuid"] in contexts and touched:
                            image.putpixel(xy, image.getpixel(nearest))
                            allowed.add(xy)
                            gutter_points.append(list(xy))
                    assert image.getpixel(xy)[3] == 255
            row = dict(cube_index=ci, cube_uuid=cube["uuid"], cube_name=cube["name"], bone=cube["rig_bone"], face=face, uv=uv, material_role=cube["material_role"], explicit_region=cube.get("surface_region"), author_rest_UV_corners=corners,
                       author_U_vector=[corners[1][i] - corners[0][i] for i in range(3)], author_V_vector=[corners[2][i] - corners[0][i] for i in range(3)], pixel_size=[w, h], gutter_pixels=2,
                       edited_anatomical_unit=contexts.get(cube["uuid"], {}).get("unit"), assigned_lower_texels=touched, sampled_features=dict(counts), unique_before_colors=len(before_colors), unique_after_colors=len(pixel_counts(image, uv)),
                       whole_face_pixels_preserved=image.crop(tuple(uv)).tobytes() == source_atlas.crop(tuple(uv)).tobytes(), UV_unchanged=True, physical_mapping_unchanged=True,
                       gutter_edit_count=len(gutter_points), intentional_sharing=[], mirror_u=False, mirror_v=False)
            rows.append(row)
            if cube["uuid"] in contexts:
                # Finite potential-surface sampling; this deliberately does NOT
                # claim exterior union, opaque-neighbour visibility or raster area.
                for v in range(32):
                    for u in range(32):
                        point = api.author_point(cube, api.face_local(cube, face, (u + .5) / 32, (v + .5) / 32))
                        rgb, feature = paint_lower_field(point, contexts[cube["uuid"]])
                        if rgb is not None:
                            dense_unit_counts[contexts[cube["uuid"]]["unit"]][feature] += 1
    changed = {(x, y) for y in range(256) for x in range(256) if image.getpixel((x, y)) != source_atlas.getpixel((x, y))}
    assert changed <= allowed
    assert all(row["whole_face_pixels_preserved"] for row in rows if row["edited_anatomical_unit"] is None)
    # All complete records survive, including old crystal axes. Their historical
    # labels are not reapproved; this local painter does not evaluate/use them.
    result = copy.deepcopy(source)
    result["name"] = "Corrupted Silverfish V24 local ventral material diagnostic"
    color_data, checker_data = png(image), png(checker)
    result["textures"][0].update(name="silverfish-v24-owned-local-atlas.png", source="data:image/png;base64," + base64.b64encode(color_data).decode("ascii"))
    result["umr_v24_local_surface"] = dict(skill_revision="0.14 experimental", independent_warm=True, blind=False, held_out=False, new_family=False, root_painter_recipe_given=False,
        frozen_input_manifest_sha256=sha(freeze_manifest_path.read_bytes()), painter_source_sha256=sha(Path(__file__).read_bytes()), inherited_metadata_is_historical=True,
        complete_elements_UV_outliner_clips_preserved=True, protected_material_pixels_exact=True, edited_body_UUIDs=sorted(contexts), geometry_approved=False, surface_approved=False,
        editor_import_verified=False, runtime_verified=False, performance_measured=False, runtime_written=False)
    checker_source = copy.deepcopy(result)
    checker_source["name"] += " Checker"
    checker_source["textures"][0].update(name="silverfish-v24-orientation-checker.png", source="data:image/png;base64," + base64.b64encode(checker_data).decode("ascii"))
    checker_source["umr_v24_local_surface"]["checker"] = True
    assert result["elements"] == source["elements"] and result["outliner"] == source["outliner"] and result["animations"] == source["animations"]
    inventory = audit_api.audit(result)
    assert inventory["solid_cuboids"] == 73 and inventory["authored_face_quads"] == 438 and inventory["bones"] == 23 and len(inventory["clips"]) == 5
    for row in unit_rows:
        row["assigned_feature_texel_counts"] = dict(unit_counts[row["unit"]])
        row["finite_potential_surface_counts_32x32_per_face"] = dict(dense_unit_counts[row["unit"]])
        row["mandatory_sampling_results"] = {feature: unit_counts[row["unit"]][feature] > 0 for feature in row["mandatory_features"]}
        row["optional_sampling_results"] = {feature: dict(assigned=unit_counts[row["unit"]][feature], realised_at_current_atlas=unit_counts[row["unit"]][feature] > 0) for feature in row["optional_features"]}
        row["assembled_exterior"] = "unverified; potential and assigned centres are not assembled surface visibility"
        row["mapped_camera_readability"] = "pending actual exported XYZUV colour/checker lit/unlit renders"
        assert all(row["mandatory_sampling_results"].values()), (row["unit"], row["mandatory_sampling_results"])
    source_data = (json.dumps(result, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    checker_source_data = (json.dumps(checker_source, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    write_new(CANDIDATE / "model/silverfish-study.bbmodel", source_data)
    write_new(CANDIDATE / "model/silverfish-study-checker.bbmodel", checker_source_data)
    write_new(CANDIDATE / "surface/silverfish-study.png", color_data)
    write_new(CANDIDATE / "surface/silverfish-study-checker.png", checker_data)
    write_new(CANDIDATE / "evidence/painter-source-v01.py", Path(__file__).read_bytes())
    json_new(CANDIDATE / "evidence/feature-texel-ledger-v01.json", dict(schema="umr.v24.feature-texel-ledger.v1", source_sha256=sha(source_data), atlas_sha256=sha(color_data), declared_model_units=True,
        sample_count=len(feature_ledger), samples=feature_ledger, units=unit_rows, finite_sampling_only=True, assembled_exterior_visibility=False, raster_readability_approved=False))
    json_new(CANDIDATE / "evidence/UV-ownership-ledger-v01.json", dict(schema="umr.v24.UV-ownership.v1", source_sha256=sha(source_data), atlas_sha256=sha(color_data), faces=rows, face_count=len(rows),
        alpha_policy="opaque sampled interiors and 2px nearest extrusion; untouched V22 alpha elsewhere", atlas_size=[256, 256], all_UV_records_exact=True, checker_source_sha256=sha(checker_source_data)))
    # The mask is evidence-only; no render or body shape is painted on it.
    mask = Image.new("RGBA", image.size, (0, 0, 0, 0))
    for xy in changed:
        mask.putpixel(xy, (255, 170, 32, 255))
    write_new(CANDIDATE / "evidence/changed-pixel-mask-v01.png", png(mask))
    protected_checks = dict(complete73_elements_equal=source["elements"] == result["elements"], face438_UV_equal=True, outliner23_bones_equal=True, all5_clips_equal=True,
        unchanged_face_interiors=sum(row["whole_face_pixels_preserved"] for row in rows), protected_nonbody_faces=378,
        nonbody_faces_pixel_exact=all(row["whole_face_pixels_preserved"] for row in rows if row["edited_anatomical_unit"] is None), total_actual_changed_atlas_pixels=len(changed),
        edit_field_allowed_pixels=len(allowed), all_pixels_outside_allowed_identical=all(source_atlas.getpixel((x, y)) == image.getpixel((x, y)) for y in range(256) for x in range(256) if (x, y) not in allowed),
        alpha_unchanged=source_atlas.getchannel("A").tobytes() == image.getchannel("A").tobytes(), face_gutter_overlap_texels=0,
        referenced_crystal_axes_preserved_without_reapproval=True, old_runtime_files_unchanged=True)
    guard_results = [dict(path=path, sha256_before=digest, sha256_after=sha(Path(path).read_bytes()), unchanged=sha(Path(path).read_bytes()) == digest) for path, digest in guarded.items()]
    assert all(row["unchanged"] for row in guard_results)
    report = dict(schema="umr.v24.local-surface-source-build.v1", started_at_utc=started, completed_at_utc=datetime.now(timezone.utc).isoformat(), frozen_at_utc=freeze_manifest["frozen_at_utc"],
        author="independent_surface_v24_skill014", independent_warm=True, blind=False, held_out=False, new_family=False, known_historical_feedback=True,
        script_sha256=sha(Path(__file__).read_bytes()), input_source_sha256=sha(raw_source), input_owned_atlas_sha256=sha((FREEZE / "input-v22/silverfish-study.png").read_bytes()),
        source_sha256=sha(source_data), atlas_sha256=sha(color_data), checker_source_sha256=sha(checker_source_data), checker_atlas_sha256=sha(checker_data), inputfreeze_sha256=sha(freeze_manifest_path.read_bytes()),
        inventory=inventory, protected_checks=protected_checks, units=unit_rows, assigned_feature_texel_counts=dict(total_feature), guarded_files=guard_results,
        finite_potential_surface_sampling_contract="32x32 texel-centre fractions per changed potential cuboid face; not union exterior, not actual exported coordinates, not camera/raster visibility",
        source_anchor_interpretation="Worker native underside: quieter broad centre and limited transverse anatomy; flanks have stronger broken structure; native source DOWN/UP labels are not copied to own Y-up model",
        reference_pixels_copied_to_output=False, own_V22_atlas_reused=True, v23_painter_read_or_used=False, skill_default_painter_used=False,
        API_usage="frozen validate_cube, verify_owners, face_local and author_point only; no build_surface/repacking/default painter",
        unavailable_or_unperformed=["Blockbench UI import", "Blender render in this author process", "official export and actual CPU XYZUV capture pending Root", "assembled exterior/opaque-neighbour visibility", "lit/unlit mapped counterviews", "moving seam/support/controller", "Forge client", "FPS", "human approval"],
        retained_failures="V22 form and motion remain unapproved; broad walls, stepped crystals and inherited action/support limitations are unchanged", surface_approved=False, form_approved=False, runtime_verified=False, performance_measured=False)
    json_new(CANDIDATE / "evidence/local-surface-source-build-v01.json", report)
    manifest = dict(schema=1, candidate_id="corrupted-silverfish/icefire-v24-local-surface-20261012", mob="corrupted-silverfish", name=CANDIDATE.name, project_root=str(ROOT), created_at=started, updated_at=report["completed_at_utc"],
        generator=dict(mode="manual", executed=True, network=False, paid=False, max_attempts=1), promotion="blocked", guardrails=dict(runtime_assets_untouched=True, reference_pixels_transferred=False, raw_reference_evidence_frozen=True, paid_calls_allowed=False, automatic_uploads_allowed=False),
        references=[dict(path=str(Path(row["source"]).relative_to(ROOT)).replace("\\", "/"), sha256=row["sha256"], bytes=row["bytes"], dimensions=dict(width=row["image_size"][0], height=row["image_size"][1])) for row in freeze_manifest["files"] if Path(row["source"]).name in ("corrupted_silverfish_concept_v2.png", "right.png")],
        artifacts=[], form_review=dict(status="pending", decision=None, evidence=[], history=[], rationale=None, reviewed_at=None, reviewer=None),
        stages={name: dict(status="in_progress" if name in ("reference_review", "model_build", "texture_surface") else "pending", evidence=[], notes=[]) for name in ("reference_review", "model_build", "texture_surface", "rig_animation", "gameplay_effects", "visual_release_qa")})
    json_new(CANDIDATE / "manifest.json", manifest)
    print(json.dumps(dict(candidate=str(CANDIDATE), source_sha256=report["source_sha256"], atlas_sha256=report["atlas_sha256"], checker_source_sha256=report["checker_source_sha256"], source_checks=protected_checks, assigned_features=dict(total_feature), visual_status="pending actual mapped images"), indent=2))


if __name__ == "__main__":
    main()
