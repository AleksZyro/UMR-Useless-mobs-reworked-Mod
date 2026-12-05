"""Original author-space painted atlas v03, experimental and never approval.

Pure API: build_surface(document, atlas_size=256, checker=False) returns
(deep-copied document, PIL RGBA atlas, exhaustive face/ownership report).
No I/O, implicit ownership, name seeds, geometry changes or runtime writes.
Explicit-UV closed cubes, zero inflation/rescale and zero rest bone rotations
are supported. Cube rotations use the verified author-space Rz*Ry*Rx contract.
chitin requires surface_region=body|limb; crystal requires [lo,hi] and may
declare surface_crystal_axis={root:[x,y,z],tip:[x,y,z]} in author-rest space.
head optionally declares one surface_eye_face; no eyes are inferred by name.
The finite palettes are original swatches authored in the preserved v01/v02
helpers. Default painting is an explicitly Silverfish-specific study, not a
universal creature-quality algorithm. Generic coordinate/packing/gutter code
can take a different owned painter/context/palette through keyword arguments.
"""
from __future__ import annotations

import base64
import copy
import hashlib
import io
import itertools
import json
import math
from PIL import Image

FACES = ("north", "east", "south", "west", "up", "down")
AXES = dict(north=(0, 1), south=(0, 1), east=(2, 1), west=(2, 1), up=(0, 2), down=(0, 2))
PALETTES = {
    "chitin": [(40, 25, 47), (52, 31, 61), (67, 39, 77), (83, 49, 94), (105, 62, 113)],
    "corruption": [(85, 25, 66), (119, 29, 82), (151, 36, 101), (180, 47, 116), (204, 65, 137)],
    "armor": [(80, 85, 86), (103, 109, 110), (127, 134, 134), (150, 157, 156), (177, 183, 181), (202, 207, 204)],
    "mineral": [(42, 20, 43), (63, 25, 61), (86, 29, 78), (121, 32, 95), (157, 40, 111), (193, 50, 126), (222, 70, 145), (242, 121, 169)],
    "eye": [(13, 32, 51), (36, 139, 192), (103, 205, 232)],
}
SILVERFISH_CORRUPTION_FIELDS = [
    ((0, .58, .08), (.38, .52, .16)),
    ((.79, .38, .35), (.48, .43, .19)),
    ((-.74, .40, .57), (.50, .46, .21)),
    ((.40, .39, .77), (.57, .46, .17)),
    ((.05, .08, .53), (.49, .28, .37)),
]


def digest(value):
    if not isinstance(value, bytes):
        value = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(value).hexdigest()


def png_bytes(image):
    stream = io.BytesIO()
    image.save(stream, format="PNG", optimize=False)
    return stream.getvalue()


def vector(value, label):
    if not isinstance(value, list) or len(value) != 3 or any(type(n) not in (int, float) or not math.isfinite(n) for n in value):
        raise ValueError(f"{label} must be three finite non-bool numbers")
    return value


def validate_cube(cube):
    if not isinstance(cube, dict) or cube.get("type") != "cube":
        raise ValueError("Explicit closed cube required")
    for key in ("from", "to", "origin", "rotation"):
        vector(cube.get(key), key)
    if any(cube["to"][i] <= cube["from"][i] for i in range(3)):
        raise ValueError("Six nondegenerate faces required")
    if (cube.get("inflate", 0) != 0 or cube.get("box_uv", False) or cube.get("rescale", False)
        or cube.get("mirror_uv", False) or cube.get("mirror", False)
        or vector(cube.get("stretch", [1, 1, 1]), "cube stretch") != [1, 1, 1]):
        raise ValueError("Inflation, box UV, rescale, mirrors and stretch unsupported")
    if set(cube.get("faces", {})) != set(FACES) or any(not isinstance(f, dict) or f.get("rotation", 0) != 0 for f in cube["faces"].values()):
        raise ValueError("Six explicit unrotated face UVs required")
    role = cube.get("material_role")
    if role not in {"chitin", "head", "armor", "crystal"}:
        raise ValueError("Explicit material_role required")
    if role == "chitin" and cube.get("surface_region") not in {"body", "limb"}:
        raise ValueError("Chitin requires explicit body/limb surface_region")
    if "surface_region" in cube and cube["surface_region"] not in {"body", "limb", "head", "armor", "crystal"}:
        raise ValueError("Unsupported explicit region")
    if role != "chitin" and "surface_region" in cube and cube["surface_region"] != role:
        raise ValueError("Nonchitin region must match material_role")
    if role == "crystal":
        r = cube.get("surface_crystal_range")
        if not isinstance(r, list) or len(r) != 2 or any(type(v) is not int for v in r) or not 0 <= r[0] <= r[1] <= 7:
            raise ValueError("Crystal requires explicit non-bool integer range 0<=lo<=hi<=7")
    elif any(k in cube for k in ("surface_crystal_range", "surface_crystal_axis")):
        raise ValueError("Crystal metadata belongs only to crystals")
    if "surface_crystal_axis" in cube:
        axis = cube["surface_crystal_axis"]
        if not isinstance(axis, dict) or set(axis) != {"root", "tip"}:
            raise ValueError("Crystal axis requires exactly root and tip")
        root, tip = vector(axis["root"], "axis root"), vector(axis["tip"], "axis tip")
        if sum((tip[i] - root[i]) ** 2 for i in range(3)) <= 1e-12:
            raise ValueError("Crystal axis must have positive length")
    if "surface_eye_face" in cube and (role != "head" or cube["surface_eye_face"] not in FACES):
        raise ValueError("A head may explicitly own exactly one eye face")


def face_local(cube, face, u, v):
    """Point corresponding to positive explicit UV fractions, not camera axes."""
    a, b = cube["from"], cube["to"]
    x = a[0] + u * (b[0] - a[0])
    xr = b[0] - u * (b[0] - a[0])
    y = b[1] - v * (b[1] - a[1])
    z = a[2] + u * (b[2] - a[2])
    zr = b[2] - u * (b[2] - a[2])
    return {
        "north": [xr, y, a[2]], "south": [x, y, b[2]],
        "east": [b[0], y, zr], "west": [a[0], y, z],
        "up": [x, b[1], a[2] + v * (b[2] - a[2])],
        "down": [x, a[1], b[2] - v * (b[2] - a[2])],
    }[face]


def author_point(cube, point):
    """Positive author rotations: X then Y then Z, around cube origin."""
    x, y, z = [point[i] - cube["origin"][i] for i in range(3)]
    rx, ry, rz = [math.radians(r) for r in cube["rotation"]]
    y, z = math.cos(rx) * y - math.sin(rx) * z, math.sin(rx) * y + math.cos(rx) * z
    x, z = math.cos(ry) * x + math.sin(ry) * z, -math.sin(ry) * x + math.cos(ry) * z
    x, y = math.cos(rz) * x - math.sin(rz) * y, math.sin(rz) * x + math.cos(rz) * y
    return [x + cube["origin"][0], y + cube["origin"][1], z + cube["origin"][2]]


def verify_owners(document):
    owners = {}
    def walk(nodes, owner=None):
        for node in nodes:
            if isinstance(node, str):
                if node in owners or owner is None:
                    raise ValueError("A cube needs exactly one explicit bone owner")
                owners[node] = owner
            elif isinstance(node, dict):
                if any(vector(node.get("rotation", [0, 0, 0]), "rest bone rotation")):
                    raise ValueError("Nonzero rest bone rotations are not calibrated for this helper")
                if any(vector(node.get("position", [0, 0, 0]), "rest bone position")) or vector(node.get("scale", [1, 1, 1]), "rest bone scale") != [1, 1, 1]:
                    raise ValueError("Nonzero rest group position and nonunit scale unsupported")
                walk(node.get("children", []), node.get("name"))
            else:
                raise ValueError("Unsupported outliner entry")
    walk(document["outliner"])
    for cube in document["elements"]:
        if owners.get(cube["uuid"]) != cube.get("rig_bone"):
            raise ValueError("Explicit rig_bone does not match actual outliner owner")


def field_context(document):
    cubes = [c for c in document["elements"] if c["material_role"] == "head" or c["material_role"] == "chitin" and c["surface_region"] == "body"]
    if not cubes:
        cubes = document["elements"]
    points = [author_point(c, list(p)) for c in cubes for p in itertools.product(*zip(c["from"], c["to"]))]
    lo = [min(p[i] for p in points) for i in range(3)]
    hi = [max(p[i] for p in points) for i in range(3)]
    return dict(origin=lo, extent=[max(1e-6, hi[i] - lo[i]) for i in range(3)], grid_model_units=.5)


def silverfish_study_paint(cube, local_point, context):
    """Mob-specific ORIGINAL diagnostic design, not a generic aesthetic rule.

    Same material/region + same author point => same paint, across faces.

    No UV-local border, name seed, face lighting bias or per-cube phase.
    Spatial fields are deliberately broad, stepped finite-palette clusters.
   """
    point = author_point(cube, local_point)
    x, y, z = [math.floor(p * 2 + 1e-8) * .5 for p in point]
    nx, ny, nz = [(point[i] - context["origin"][i]) / context["extent"][i] for i in range(3)]
    nx = nx * 2 - 1
    role = cube["material_role"]
    if role == "crystal":
        lo, hi = cube["surface_crystal_range"]
        axis = cube.get("surface_crystal_axis")
        if axis:
            d = [axis["tip"][i] - axis["root"][i] for i in range(3)]
            t = sum((point[i] - axis["root"][i]) * d[i] for i in range(3)) / sum(v * v for v in d)
            value = 7 * max(0, min(1, t))
            # A single author-space cutting plane is shared by all tiers/faces.
            value += .7 if point[0] + .33 * point[2] < axis["root"][0] + .33 * axis["root"][2] else -.2
        else:
            t = (local_point[1] - cube["from"][1]) / (cube["to"][1] - cube["from"][1])
            value = lo + (hi - lo) * t
            value += .7 if point[0] + .33 * point[2] < cube["origin"][0] + .33 * cube["origin"][2] else -.2
        return PALETTES["mineral"][max(lo, min(hi, math.floor(value + .15)))], "mineral"
    broad = math.sin(.34 * z + .29 * x) + .48 * math.sin(.53 * x - .18 * y) + .25 * math.cos(.37 * z + .61 * y)
    if role == "armor":
        index = 2 if broad < -.65 else 3 if broad < .70 else 4
        # Sparse long regional worn planes, not a framed border on each face.
        wear = abs(.23 * x + .31 * z - 1.2) < .21 and y > context["origin"][1] + .70 * context["extent"][1]
        if wear:
            index = 5
        return PALETTES["armor"][index], "armor"
    cluster = math.sin(.54 * x + .32 * z) + .4 * math.sin(.46 * y - .37 * z)
    index = 1 if cluster < -.6 else 2 if cluster < .35 else 3 if cluster < 1.0 else 4
    if cube.get("surface_region") == "limb":
        return PALETTES["chitin"][min(3, index)], "chitin"
    patch = any(sum(((p - c) / r) ** 2 for p, c, r in zip((nx, ny, nz), centre, radius)) < 1 + .13 * broad
                for centre, radius in SILVERFISH_CORRUPTION_FIELDS)
    if patch:
        return PALETTES["corruption"][max(1, min(4, index))], "corruption"
    return PALETTES["chitin"][index], "chitin"


def immutable_geometry(document):
    return dict(elements=[{k: v for k, v in c.items() if k != "faces"} for c in document["elements"]],
                outliner=document["outliner"], animations=document["animations"])


def verify_surface(original, result, image, report):
    assert immutable_geometry(original) == immutable_geometry(result), "Input geometry/metadata/rig/clips changed"
    colors = {(*c, 255) for palette in report["palettes"].values() for c in palette}
    occupied = set()
    for row in report["faces"]:
        x0, y0, x1, y1 = row["uv"]
        for y in range(y0 - 2, y1 + 2):
            for x in range(x0 - 2, x1 + 2):
                assert (x, y) not in occupied, "Overlapping island/gutter"
                occupied.add((x, y))
                p = image.getpixel((x, y))
                assert p[3] == 255, "Face/gutter alpha hole"
                if not report["checker"]:
                    assert p in colors, "Non-owned pixel"
        assert result["elements"][row["cube_index"]]["faces"][row["face"]]["uv"] == row["uv"]
    report["mechanical_checks"] = dict(immutable_geometry_rig_animations=True, face_and_gutter_alpha_holes=0,
        unintentional_uv_overlap_texels=0, allocated_opaque_texels=len(occupied),
        actual_used_surface_texels=sum(math.prod(r["pixel_size"]) for r in report["faces"]),
        owned_rgba_colors_only=not report["checker"])


def build_surface(document, atlas_size=256, checker=False, *, paint_function=None, paint_context=None, owned_palettes=None):
    """Generic mapping/layout plus an explicit replaceable owned painter.

    Optional painter(cube, local_point, context)->(RGB tuple, category string).
    Caller declares finite owned_palettes if different, including eye swatches
    when using eyes. Default Silverfish fields are only a diagnostic example.
    """
    if type(atlas_size) is not int or atlas_size not in (128, 256, 512) or type(checker) is not bool:
        raise ValueError("Declare explicit 128/256/512 square atlas and bool checker")
    for cube in document["elements"]:
        validate_cube(cube)
    verify_owners(document)
    result = copy.deepcopy(document)
    context = copy.deepcopy(paint_context) if paint_context is not None else field_context(document)
    paint = silverfish_study_paint if paint_function is None else paint_function
    if not callable(paint):
        raise ValueError("Explicit paint_function must be callable")
    palettes = copy.deepcopy(PALETTES if owned_palettes is None else owned_palettes)
    if not isinstance(palettes, dict) or not palettes or any(not isinstance(colors, (list, tuple)) or not colors or
        any(not isinstance(c, (list, tuple)) or len(c) != 3 or any(type(v) is not int or not 0 <= v <= 255 for v in c) for c in colors)
        for colors in palettes.values()):
        raise ValueError("Declare nonempty finite original integer RGB palettes")
    if any("surface_eye_face" in c for c in document["elements"]) and ("eye" not in palettes or len(palettes["eye"]) < 3):
        raise ValueError("Explicit eye ownership requires three owned eye swatches")
    image = Image.new("RGBA", (atlas_size, atlas_size), (0, 0, 0, 0))
    rows = []
    for ci, cube in enumerate(result["elements"]):
        dims = [cube["to"][i] - cube["from"][i] for i in range(3)]
        for face in FACES:
            a, b = AXES[face]
            w, h = max(2, math.ceil(dims[a] * 2)), max(2, math.ceil(dims[b] * 2))
            if cube.get("surface_eye_face") == face and (w < 5 or h < 3):
                raise ValueError("Explicit eye island too small for two distinct eye/recess texels")
            corners = [author_point(cube, face_local(cube, face, u, v)) for u, v in ((0, 0), (1, 0), (0, 1), (1, 1))]
            rows.append(dict(cube_index=ci, cube_name=cube["name"], cube_uuid=cube["uuid"], bone=cube["rig_bone"],
                material_role=cube["material_role"], explicit_region=cube.get("surface_region", cube["material_role"]),
                explicit_crystal_range=cube.get("surface_crystal_range"), explicit_crystal_axis=cube.get("surface_crystal_axis"),
                explicit_eye_face=cube.get("surface_eye_face"), face=face, pixel_size=[w, h],
                physical_size=[dims[a], dims[b]], texels_per_model_unit=[w / dims[a], h / dims[b]],
                author_rest_UV_corners=corners, author_U_vector=[corners[1][i] - corners[0][i] for i in range(3)],
                author_V_vector=[corners[2][i] - corners[0][i] for i in range(3)],
                uv_mirrored_u=False, uv_mirrored_v=False, intentional_sharing=[], eye_pixels=[]))
    x = y = 2
    shelf = 0
    for index, row in enumerate(sorted(rows, key=lambda r: (-r["pixel_size"][1], -r["pixel_size"][0], r["cube_index"], FACES.index(r["face"])))):
        w, h = row["pixel_size"]
        if x + w + 2 > atlas_size:
            x, y, shelf = 2, y + shelf + 4, 0
        if y + h + 2 > atlas_size:
            raise ValueError("Declared atlas does not fit unique islands; no implicit rescale")
        row.update(island_id=index, uv=[x, y, x + w, y + h], gutter_pixels=2)
        cube = result["elements"][row["cube_index"]]
        cube["faces"][row["face"]].update(uv=row["uv"], texture=0)
        counts = {}
        for py in range(h):
            for px in range(w):
                if checker:
                    base = (45 + index % 175, 45 + (index // 175) % 3 * 80, 45 + index * 131 % 175)
                    rgb = base if (px // 2 + py // 2) % 2 == 0 else tuple(c // 2 for c in base)
                    if px == py == 0:
                        rgb = (255, 255, 255)
                    elif py == 0:
                        rgb = (246, 146, 40)
                    elif px == 0:
                        rgb = (40, 204, 230)
                    category = "checker"
                else:
                    rgb, category = paint(cube, face_local(cube, row["face"], (px + .5) / w, (py + .5) / h), context)
                image.putpixel((x + px, y + py), (*rgb, 255))
                counts[category] = counts.get(category, 0) + 1
        row["category_texels_before_eye_overlay"] = counts
        if not checker and cube.get("surface_eye_face") == row["face"]:
            if w < 5 or h < 3:
                raise ValueError("Explicit eye island too small for two distinct eye/recess texels")
            for ratio in (.23, .77):
                ex, ey = max(1, min(w - 2, int(w * ratio))), max(1, min(h - 2, int(h * .62)))
                image.putpixel((x + ex - 1, y + ey), (*palettes["eye"][0], 255))
                image.putpixel((x + ex, y + ey), (*palettes["eye"][2], 255))
                row["eye_pixels"].append([x + ex, y + ey])
        if checker:
            marker = (32 + index % 224, 32 + (index // 224) % 224, 32 + (index // 50176) % 224, 255)
            image.putpixel((x + w - 1, y + h - 1), marker)
            row.update(checker_index_marker_rgba=list(marker), checker_index_marker_atlas_xy=[x + w - 1, y + h - 1])
        for py in range(-2, h + 2):
            for px in range(-2, w + 2):
                if not 0 <= px < w or not 0 <= py < h:
                    image.putpixel((x + px, y + py), image.getpixel((x + max(0, min(w - 1, px)), y + max(0, min(h - 1, py)))))
        x, shelf = x + w + 4, max(shelf, h)
    result["resolution"] = dict(width=atlas_size, height=atlas_size)
    result["textures"][0].update(name="original-author-checker.png" if checker else "original-author-atlas.png",
        width=atlas_size, height=atlas_size, source="data:image/png;base64," + base64.b64encode(png_bytes(image)).decode("ascii"))
    result["name"] = "Original Author-space Surface Diagnostic v03" + (" Checker" if checker else "")
    result.setdefault("umr_study", {})["surface_diagnostic"] = dict(original_pixels=True, foreign_pixels_copied=False,
        checker=checker, input_geometry_unchanged=True, input_form_acceptance="not inferred",
        material_approved=False, runtime_written=False, implementation="semantic_atlas_v03")
    report = dict(schema=1, generator="semantic-author-field-v03", atlas_size=[atlas_size, atlas_size],
        checker=checker, face_count=len(rows), unique_islands=len(rows), faces=rows, palettes=palettes,
        painter="silverfish-specific original spatial-field study" if paint_function is None else "caller-declared owned painter",
        default_study_corruption_fields=copy.deepcopy(SILVERFISH_CORRUPTION_FIELDS) if paint_function is None else None,
        spatial_field_context=context, intentional_uv_sharing_count=0, mirrored_face_count=0,
        alpha_policy="255 on sampled faces and 2px extruded gutters; 0 only unused atlas",
        field_contract="Same declared material/region and same author point share paint; not a guarantee at separated or animated joins",
        crystal_axis_contract="Explicit shared author-rest axis recommended across tiers; local Y range otherwise, not globally seam-proven",
        supported_rest_bone_rotation="zero only; unsupported nonzero rejected, not silently ignored",
        material_approved=False, mapped_visual_inspection="pending actual compiler/CPU mapped lit/unlit/checker views",
        form_status="not evaluated by helper; caller carries real input form status")
    verify_surface(document, result, image, report)
    return result, image, report
