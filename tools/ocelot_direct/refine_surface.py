"""Refine the saved anatomy study and verify its source-to-preview mapping."""

import base64
import copy
import itertools
from pathlib import Path
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

import anatomy_rebuild as anatomy
import rework as R


OUTPUT = anatomy.OUTPUT / "refined-v04"
EYE = ["..ddd..", ".dAAAd.", "dAPPGAd", "dAPPPAd", ".dPPPd.", "..ccc.."]
SPOT_PATTERNS = [
    ["..####...", ".##oo##..", "##oooo##.", "#oooooo#.", ".#oooo##.", "..####..."],
    ["...####..", "..##oo##.", ".##oooo#.", "##ooooo#.", "#ooooo##.", ".######.."],
    [".#####...", "##ooo##..", "#ooooo##.", "#oooooo#.", "##oooo##.", ".######.."],
    [".####....", "##oo##...", "#oooo####", "#oooo#oo#", ".##oo#oo#", "..######."],
    ["..##..##.", ".#oo##oo#", "#ooooooo#", ".#oo##oo#", "..##..##.", "........."],
]
SPOTS = [
    (-5.5, 10.7, 1.1, .65), (-2.9, 10.6, 1.2, .62),
    (-.15, 10.8, 1.2, .65), (2.6, 10.6, 1.2, .7), (5.4, 10.6, 1.1, .66),
    (7.5, 10.4, .8, .65), (-4.5, 8.9, 1.15, .7), (-1.6, 8.8, 1.2, .65),
    (1.4, 8.9, 1.2, .7), (4.4, 8.7, 1.15, .65), (6.9, 8.7, 1.05, .65),
    (-5.5, 7.3, .8, .48), (-3, 7.2, .9, .48), (-.4, 7.4, .9, .48),
    (2.1, 7.3, .9, .48), (4.6, 7.2, .9, .48), (7, 7.2, .8, .48),
]


def paint(name, point, normal):
    colour = anatomy.paint(name, point, normal)
    if name == "cranial_shell":
        x, y, z = point
        if normal[1] < -.3 and y < 11.65:
            return R.PALETTE["cream_shadow"]
        if normal[2] < -.2 and 13.2 < y < 14 and z < -8.7:
            stripe_x = 1.65 - .6 * (y - 13.2)
            if abs(abs(x) - stripe_x) < .12:
                colour = R.PALETTE["ink"]
        return colour
    if "paw" in name:
        x, y, z = point
        center = 1.95 if name.startswith("front") else 1.85
        role = "fur_light" if normal[1] > .5 else "fur"
        if normal[1] < -.5:
            role = "ink_soft"
        elif normal[2] < -.5 and y < .5 and abs(abs(abs(x) - center) - .28) < .07:
            role = "fur_shadow"
        return R.PALETTE[role]
    if name not in ("ribcage", "abdomen", "pelvis_mass", "neck_mass"):
        return colour
    x, y, z = point
    if abs(normal[0]) < .7 or name == "neck_mass":
        return colour
    role = "cream" if y < 7 else "fur"
    for index, (center_z, center_y, radius_z, radius_y) in enumerate(SPOTS):
        offset = .13 if x < 0 and index % 2 else 0
        horizontal = (z - center_z + offset) / radius_z
        vertical = (y - center_y) / radius_y
        if abs(horizontal) > 1 or abs(vertical) > 1:
            continue
        pattern = SPOT_PATTERNS[(index + (1 if x < 0 else 0)) % len(SPOT_PATTERNS)]
        column = min(8, int((horizontal + 1) * 4.5))
        row = min(5, int((1 - vertical) * 3))
        mark = pattern[row][column]
        if mark == "#":
            role = "ink"
        elif mark == "o":
            role = "spot_inside"
    return R.PALETTE[role]


def refine_chin(document):
    """Keep the closed chin within the cheek and muzzle overlap."""
    for element in document["elements"]:
        if element["name"] == "mandible":
            for point in element["vertices"].values():
                point[1] = 11.65 + (point[1] - 11.292) * .55
        elif element["name"] == "cranial_shell":
            for key, point in element["vertices"].items():
                if "v" in key:
                    ring, vertex = map(int, key[1:].split("v"))
                    if vertex in (5, 6):
                        point[1] = max(point[1], 11.15 if ring < 4 else 11.38)
                    elif vertex in (4, 7):
                        point[1] = max(point[1], 11.65 if ring < 4 else 11.52)
    hierarchy = R.groups(document)
    hierarchy["jaw"]["origin"][1] = 11.55
    neck = next(element for element in document["elements"] if element["name"] == "neck_mass")
    neck.update(origin=[0, 10.6, -6.45], rotation=[-20, 0, 0],
                **{"from": [-1.7, 9.2, -7.95], "to": [1.7, 12.3, -5.0]})


def copy_reflected_uv(source, target):
    """Match reflected vertices and faces rather than relying on face labels."""
    lookup = {tuple(np.round(point, 5)): key for key, point in target["vertices"].items()}
    reflected = {}
    for key, point in source["vertices"].items():
        position = np.array(point, float)
        position[0] *= -1
        reflected[key] = lookup[tuple(np.round(position, 5))]
    face_lookup = {frozenset(face["vertices"]): face for face in target["faces"].values()}
    copied = 0
    for face in source["faces"].values():
        points = np.asarray([source["vertices"][key] for key in face["vertices"]])
        if source is target and points[:, 0].mean() <= 0:
            continue
        other = face_lookup[frozenset(reflected[key] for key in face["vertices"])]
        other["uv"] = {reflected[key]: copy.deepcopy(uv) for key, uv in face["uv"].items()}
        copied += 1
    return copied


def preview_from_records(records):
    rows, faces = [], []
    for record in records:
        face = record["face"]
        uv = record["render_uv"]
        if record["element"]["type"] == "mesh":
            uv = np.asarray([face["uv"][key] for key in face["vertices"]]) / R.SIZE
        start = len(rows)
        rows.extend(np.c_[record["points"], uv].tolist())
        faces.append(list(range(start, len(rows))))
    return {"rows": rows, "faces": faces, "atlas": str(OUTPUT / "ocelot.png")}


def contains_point(element, point):
    point = np.asarray(point, float)
    if element["type"] == "cube":
        matrix = R.cube_rotation(element["rotation"])
        origin = np.asarray(element["origin"])
        local = (point - origin) @ matrix + origin
        return bool(np.all(local >= np.asarray(element["from"]) - 1e-6)
                    and np.all(local <= np.asarray(element["to"]) + 1e-6))
    direction = np.array([.754, .357, .551])
    direction /= np.linalg.norm(direction)
    distances = []
    for face in element["faces"].values():
        vertices = np.asarray([element["vertices"][key] for key in face["vertices"]])
        for index in range(1, len(vertices) - 1):
            a, b, c = vertices[[0, index, index + 1]]
            edge_ab, edge_ac = b - a, c - a
            cross = np.cross(direction, edge_ac)
            determinant = np.dot(edge_ab, cross)
            if abs(determinant) < 1e-9:
                continue
            offset = point - a
            u = np.dot(offset, cross) / determinant
            q = np.cross(offset, edge_ab)
            v = np.dot(direction, q) / determinant
            distance = np.dot(edge_ac, q) / determinant
            if u >= -1e-7 and v >= -1e-7 and u + v <= 1 + 1e-7 and distance > 1e-7:
                distances.append(float(distance))
    distinct = []
    for distance in sorted(distances):
        if not distinct or abs(distance - distinct[-1]) > 1e-6:
            distinct.append(distance)
    return len(distinct) % 2 == 1


def rest_joint_checks(document):
    groups = R.groups(document)
    elements = {element["uuid"]: element for element in document["elements"]}
    parents = {}
    for group in groups.values():
        for child in group["children"]:
            if isinstance(child, dict):
                parents[child["name"]] = group["name"]
    results = []
    for name, parent_name in parents.items():
        child = groups[name]
        parent = groups[parent_name]
        child_parts = [elements[key] for key in child["children"] if isinstance(key, str)]
        parent_parts = [elements[key] for key in parent["children"] if isinstance(key, str)]
        if not child_parts or not parent_parts:
            continue
        point = child["origin"]
        child_inside = any(contains_point(part, point) for part in child_parts)
        parent_inside = any(contains_point(part, point) for part in parent_parts)
        results.append({"bone": name, "parent": parent_name,
                        "pivot_in_child": child_inside, "pivot_in_parent": parent_inside})
    assert all(result["pivot_in_child"] and result["pivot_in_parent"] for result in results), results
    return results


def verify_source(document, records, after):
    shells = [R.close_shell(copy.deepcopy(element)) for element in document["elements"]
              if element["type"] == "mesh"]
    owners = []
    for group in R.groups(document).values():
        owners.extend(child for child in group["children"] if isinstance(child, str))
        assert np.allclose(group.get("rotation", [0, 0, 0]), 0)
    ids = [element["uuid"] for element in document["elements"]]
    assert len(ids) == len(set(ids))
    assert sorted(owners) == sorted(ids)
    maximum_corner_error = 0.0
    for element in document["elements"]:
        if element["type"] != "cube":
            continue
        corners = np.asarray(list(itertools.product(*zip(element["from"], element["to"]))))
        matrix = R.cube_rotation(element["rotation"])
        origin = np.asarray(element["origin"])
        corners = (corners - origin) @ matrix.T + origin
        observed = np.concatenate([record["points"] for record in records
                                   if record["element"] is element])
        error = np.linalg.norm(observed[:, None] - corners[None], axis=2).min(axis=1).max()
        maximum_corner_error = max(maximum_corner_error, float(error))
    assert maximum_corner_error < 2e-5
    rows = np.asarray(after["rows"])
    assert np.isfinite(rows).all()
    assert rows[:, 3:].min() >= 0 and rows[:, 3:].max() <= 1
    assert rows[:, 1].min() >= -1e-5
    return {
        "elements": len(ids),
        "cuboids": sum(element["type"] == "cube" for element in document["elements"]),
        "meshes": len(shells),
        "quads": sum(len(face) == 4 for face in after["faces"]),
        "triangles": sum(len(face) == 3 for face in after["faces"]),
        "triangulated_triangles": sum(len(face) - 2 for face in after["faces"]),
        "closed_meshes": shells,
        "max_native_cube_corner_error": maximum_corner_error,
        "unique_hierarchy_ownership": True,
        "rest_joint_overlaps": rest_joint_checks(document),
        "finite_uvs_in_atlas": True,
        "authored_clips": len(document.get("animations", [])),
        "human_form_approved": False,
        "editor_import_verified": False,
        "runtime_written": False,
    }


def montage(filename, views, prefix=""):
    sheet = Image.new("RGB", (1000, 526 * len(views)), (25, 31, 33))
    for row, view in enumerate(views):
        for column, variant in enumerate(("before", "after")):
            path = OUTPUT / (prefix + variant + "-" + view + ".png")
            with Image.open(path) as image:
                image = image.convert("RGB").resize((500, 500), Image.Resampling.LANCZOS)
                sheet.paste(image, (column * 500, row * 526))
            ImageDraw.Draw(sheet).text((column * 500 + 12, row * 526 + 507),
                                      "Bisher" if column == 0 else "Überarbeiteter Ozelot", fill="white")
    sheet.save(OUTPUT / filename)


def main():
    OUTPUT.mkdir(exist_ok=False)
    document = R.read(anatomy.OUTPUT / "ocelot.bbmodel")
    refine_chin(document)
    R.FRONTAL_Z = -9.2
    R.EYE = EYE
    R.paint = paint
    records = anatomy.preview_records(document)
    atlas, _ = R.atlas_and_render_data(records)
    elements = {element["name"]: element for element in document["elements"]}
    mirrored_faces = 0
    for name in ("cranial_shell", "mandible", "nose_tip"):
        mirrored_faces += copy_reflected_uv(elements[name], elements[name])
    for name in ("ear", "whisker_pad"):
        mirrored_faces += copy_reflected_uv(elements[name + "_left"], elements[name + "_right"])
    atlas.save(OUTPUT / "ocelot.png")
    document["textures"][0].update(
        path=str(OUTPUT / "ocelot.png"),
        source="data:image/png;base64," + base64.b64encode((OUTPUT / "ocelot.png").read_bytes()).decode("ascii"),
    )
    document["name"] = "UMR Ozelot – Katzenanatomie und korrigiertes Gesicht"
    R.save(OUTPUT / "ocelot.bbmodel", document)
    assert R.read(OUTPUT / "ocelot.bbmodel") == document
    embedded_atlas = base64.b64decode(document["textures"][0]["source"].split(",", 1)[1])
    assert embedded_atlas == (OUTPUT / "ocelot.png").read_bytes()
    after = preview_from_records(records)
    before = R.read(R.ROOT / "Modelle/Exports/umr-studio/ocelot/direct-rework-20261113-proportions/render-data.json")["after"]
    R.save(OUTPUT / "render-data.json", {"before": before, "after": after})
    checks = verify_source(document, records, after)
    checks["reflected_head_faces"] = mirrored_faces
    checks["source_json_readback_verified"] = True
    checks["embedded_atlas_matches_png"] = True
    R.save(OUTPUT / "checks.json", checks)
    renderer = Path(__file__).with_name("render.py")
    command = ["C:/Program Files/Blender Foundation/Blender 5.2/blender.exe", "-b", "-t", "4",
               "--python-exit-code", "1", "--python", str(renderer), "--", str(OUTPUT)]
    for suffix in ([], ["--clay"]):
        result = subprocess.run(command + suffix, capture_output=True, text=True,
                                encoding="utf-8", errors="replace")
        log = "clay-render.log" if suffix else "render.log"
        (OUTPUT / log).write_text(result.stdout + result.stderr, encoding="utf-8")
        assert result.returncode == 0, result.stderr[-1000:]
    montage("comparison.png", ["head-front", "head-oblique", "whole-oblique"])
    montage("head-comparison.png", ["head-oblique"])
    montage("clay-comparison.png", ["whole-oblique", "whole-profile"], "clay-")
    sheet = Image.new("RGB", (1200, 800), (25, 31, 33))
    for index, view in enumerate(("whole-front", "whole-rear", "whole-left", "whole-profile", "whole-top", "whole-underside")):
        with Image.open(OUTPUT / ("clay-after-" + view + ".png")) as image:
            image = image.convert("RGB").resize((400, 400), Image.Resampling.LANCZOS)
            sheet.paste(image, ((index % 3) * 400, (index // 3) * 400))
    sheet.save(OUTPUT / "clay-inspection.png")
    print("OCELOT_SOURCE_AND_RENDER_VERIFIED", OUTPUT, flush=True)


if __name__ == "__main__":
    main()
