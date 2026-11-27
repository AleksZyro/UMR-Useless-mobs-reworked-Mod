"""Build two new cuboid head constructions and test the installed GeckoLib codec."""

import base64
import copy
import json
import os
from pathlib import Path
import subprocess
import sys
import uuid

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import anatomy_rebuild as anatomy
import refine_surface as surface
import rework as R


ROOT = R.ROOT
OUTPUT = ROOT / "Modelle/Exports/umr-studio/ocelot/cuboid-head-rebuild-20261113"
PREVIOUS = anatomy.OUTPUT / "refined-v04"
ARCHIVE = "C:/Users/Andrin/AppData/Local/Programs/Blockbench/resources/app.asar"
PLUGIN = "C:/Users/Andrin/AppData/Roaming/Blockbench/plugins/geckolib.js"


def run(command, log_path):
    original = log_path
    attempt = 2
    while log_path.exists():
        log_path = original.with_stem(original.stem + "-" + str(attempt))
        attempt += 1
    environment = os.environ.copy()
    if Path(command[0]).name.lower() == "gradlew.bat":
        java_home = Path("C:/Program Files/Eclipse Adoptium/jdk-17.0.20.101-hotspot")
        if not (java_home / "bin/java.exe").is_file():
            raise RuntimeError("The verified project Java 17 installation is unavailable")
        environment["JAVA_HOME"] = str(java_home)
        command = [command[0], "-Dorg.gradle.java.home=" + str(java_home), *command[1:]]
    result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True,
                            encoding="utf-8", errors="replace", env=environment)
    log_path.write_text(result.stdout + result.stderr, encoding="utf-8")
    if result.returncode:
        raise RuntimeError(f"{log_path.name}: {result.stdout[-1500:]} {result.stderr[-1000:]}")
    return result.stdout


def save_json(path, value):
    if path.exists():
        if R.read(path) != value:
            raise RuntimeError(f"Existing candidate differs: {path}")
    else:
        R.save(path, value)


def diagnostic_paint(name, point, normal):
    colour = (155, 161, 164, 255)
    if name == "nose":
        return (55, 60, 64, 255)
    if name == "cranium" and normal[2] < -.9:
        x, y, z = point
        if .55 < abs(x) < 1.6 and 12.65 < y < 13.35:
            return (45, 51, 55, 255)
    return colour


def material_blockout(name, point, normal):
    head_parts = ("cranium", "rear_cranium", "forehead", "temple_left", "temple_right", "lower_cheeks", "muzzle", "muzzle_left", "muzzle_right", "chin", "nose")
    if name not in head_parts and not name.startswith("ear_"):
        return (155, 161, 164, 255)
    x, y, z = point
    ax = abs(x)
    role = "fur_light" if normal[1] > .5 else "fur"
    if normal[1] < -.4:
        role = "fur_shadow"
    if name.startswith("muzzle") or name == "chin" or y < 12.0:
        role = "cream"
    if name == "nose":
        role = "nose" if y > 12 else "nose_shadow"
    elif name.startswith("ear_"):
        if normal[2] < -.5 and y > 14.15:
            role = "ear_shadow"
        elif normal[2] > .5:
            role = "cream" if 14.4 < y < 14.7 else "ink"
    elif name.startswith("muzzle"):
        if normal[2] < -.5 and ((ax < .09 and y < 11.65) or (11.28 < y < 11.37 and ax < .85)):
            role = "ink_soft"
    elif name in ("cranium", "rear_cranium", "forehead", "temple_left", "temple_right", "lower_cheeks"):
        if normal[2] < -.5 and .55 < ax < 1.6 and 12.25 < y < 13.05:
            chart = ["..ccc..", ".dAAAd.", "dAPPGAd", "dAPPPAd", ".dPPPd.", "..ccc.."]
            column = min(6, int((ax - .55) / 1.05 * 7))
            row = min(5, int((13.05 - y) / .8 * 6))
            role = {"c": "cream_light", "d": "ink", "A": "amber", "P": "pupil", "G": "glint"}.get(chart[row][column], role)
        if normal[2] < -.3 and 13.15 < y < 14.15 and abs(ax - (1.25 - .45 * (y - 13.15))) < .09:
            role = "ink_soft"
        if abs(normal[0]) > .4 and -9.8 < z < -7.0:
            if abs(y - (12.05 + .08 * (z + 9))) < .065 or abs(y - (11.62 + .08 * (z + 9))) < .065:
                role = "ink"
        if normal[1] > .5 and 7.0 < -z < 9.5 and any(abs(ax - offset) < .06 for offset in (.3, .9, 1.4)):
            role = "ink_soft"
    return R.PALETTE[role]


def add_cube(document, template, name, bone, lower, upper):
    element = copy.deepcopy(template)
    element.update(name=name, uuid=str(uuid.uuid5(uuid.NAMESPACE_URL, "umr/ocelot/cuboid-head/" + name)),
                   rig_bone=bone, surface_region=name, rotation=[0, 0, 0],
                   origin=((np.asarray(lower) + upper) / 2).tolist(), box_uv=False, autouv=0)
    element["from"], element["to"] = list(lower), list(upper)
    document["elements"].append(element)
    R.groups(document)[bone]["children"].append(element["uuid"])


def build_document(variant):
    document = R.read(PREVIOUS / "ocelot.bbmodel")
    removed = {element["uuid"] for element in document["elements"] if element["type"] == "mesh"}
    document["elements"] = [element for element in document["elements"] if element["uuid"] not in removed]
    groups = R.groups(document)
    for group in groups.values():
        group["children"] = [child for child in group["children"]
                             if isinstance(child, dict) or child not in removed]
    template = document["elements"][0]
    if variant == "a":
        parts = [
            ("cranium", "head", [-2.45, 11.7, -9.9], [2.45, 13.7, -6.6]),
            ("crown", "head", [-2.1, 13.4, -9.65], [2.1, 14.4, -6.75]),
            ("lower_cheeks", "head", [-2.15, 11.05, -10.2], [2.15, 12.25, -7.3]),
            ("muzzle", "head", [-1.25, 11.05, -11.05], [1.25, 12.15, -9.7]),
            ("chin", "jaw", [-1.3, 10.9, -11.0], [1.3, 11.35, -8.7]),
            ("nose", "head", [-.38, 11.9, -11.2], [.38, 12.12, -10.97]),
        ]
        ear_base, ear_top = ([1.5, 14.15, -8.9], [2.65, 14.95, -8.25]), ([1.65, 14.85, -8.85], [2.5, 15.3, -8.3])
    elif variant == "b":
        parts = [
            ("cranium", "head", [-2.55, 11.8, -9.95], [2.55, 13.85, -6.35]),
            ("crown", "head", [-2.25, 13.6, -9.7], [2.25, 14.35, -6.5]),
            ("lower_cheeks", "head", [-2.05, 10.95, -10.1], [2.05, 12.3, -7.25]),
            ("muzzle", "head", [-1.35, 11.0, -10.85], [1.35, 12.05, -9.7]),
            ("chin", "jaw", [-1.35, 10.85, -10.8], [1.35, 11.3, -8.7]),
            ("nose", "head", [-.43, 11.85, -11], [.43, 12.08, -10.75]),
        ]
        ear_base, ear_top = ([1.55, 14.1, -9.05], [2.75, 14.75, -8.35]), ([1.7, 14.65, -9], [2.6, 15.1, -8.4])
    else:
        parts = [
            ("cranium", "head", [-2.15, 11.8, -9.9], [2.15, 14.1, -6.7]),
            ("temple_left", "head", [1.4, 11.4, -9.8], [2.4, 13.1, -6.85]),
            ("temple_right", "head", [-2.4, 11.4, -9.8], [-1.4, 13.1, -6.85]),
            ("lower_cheeks", "head", [-1.65, 11.05, -10.15], [1.65, 12.3, -7.3]),
            ("muzzle", "head", [-1.2, 11.05, -10.95], [1.2, 12.15, -9.7]),
            ("chin", "jaw", [-1.2, 10.95, -10.9], [1.2, 11.35, -8.7]),
            ("nose", "head", [-.4, 11.9, -11.1], [.4, 12.12, -10.85]),
        ]
        ear_base, ear_top = ([1.5, 13.9, -8.9], [2.5, 14.85, -8.25]), ([1.6, 14.75, -8.85], [2.4, 15.05, -8.3])
    for part in parts:
        add_cube(document, template, *part)
    if variant in ("d", "e", "f"):
        replacements = {
            "cranium": ([-2.1, 11.8, -9.9], [2.1, 13.1, -7.3]),
            "temple_left": ([1.4, 11.4, -9.8], [2.05, 13.1, -6.85]),
            "temple_right": ([-2.05, 11.4, -9.8], [-1.4, 13.1, -6.85]),
            "muzzle": ([-1.0, 11.3, -10.75], [1.0, 11.95, -9.8]),
            "chin": ([-.9, 11.05, -10.85], [.9, 11.5, -8.7]),
        }
        for element in document["elements"]:
            if element["name"] in replacements:
                element["from"], element["to"] = replacements[element["name"]]
        add_cube(document, template, "rear_cranium", "head", [-2.1, 11.8, -9.05], [2.1, 13.9, -6.7])
        add_cube(document, template, "forehead", "head", [-2.1, 12.3, -9.7], [2.1, 13.7, -7.3])
        for side, sign in (("left", 1), ("right", -1)):
            lower, upper = [sign * .06, 11.25, -11.0], [sign * 1.25, 12.05, -9.9]
            if sign < 0:
                lower[0], upper[0] = upper[0], lower[0]
            add_cube(document, template, "muzzle_" + side, "head", lower, upper)
        ear_base, ear_top = ([1.5, 13.75, -8.65], [2.5, 14.7, -8.0]), ([1.6, 14.6, -8.6], [2.4, 14.9, -8.05])
        if variant in ("e", "f"):
            for element in document["elements"]:
                if element["name"] == "rear_cranium":
                    element["from"] = [-2.08, 11.78, -9.05]
                    element["to"] = [2.08, 13.9, -6.7]
                elif element["name"] == "forehead":
                    element["from"][0], element["to"][0] = -2.12, 2.12
                elif element["name"] == "lower_cheeks":
                    element["from"][1] = 11.1
                elif element["name"] in ("muzzle_left", "muzzle_right"):
                    element["to"][2] = -9.75
                if variant == "f" and element["name"] == "lower_cheeks":
                    element["to"][2] = -7.25
    for side, sign in (("left", 1), ("right", -1)):
        for index, (lower, upper) in enumerate((ear_base, ear_top)):
            if sign < 0:
                lower, upper = [-upper[0], *lower[1:]], [-lower[0], *upper[1:]]
            add_cube(document, template, f"ear_{side}_{index}", "ear_" + side, lower, upper)
        ear_y = {"c": 14.0, "d": 13.8, "e": 13.8, "f": 13.8}.get(variant, 14.25)
        groups["ear_" + side]["origin"] = [sign * 2.0, ear_y, -8.6]
    if variant in ("c", "d", "e", "f"):
        for element in document["elements"]:
            if element["name"].startswith("temple_"):
                sign = 1 if element["name"].endswith("left") else -1
                element.update(rotation=[0, 0, -12 * sign], origin=[(1.65 if variant == "c" else 1.55) * sign, 12.5, -8.3])
            if variant in ("d", "e", "f") and element["name"] == "forehead":
                element.update(rotation=[30, 0, 0], origin=[0, 13, -8.5])
    groups["head"]["origin"] = [0, 11.8, -7.5]
    groups["jaw"]["origin"] = [0, 11.2, -8.9]
    document["name"] = "UMR Ozelot – Quader-Kopf " + variant.upper()
    document["meta"]["model_format"] = "geckolib_model"
    document["meta"]["box_uv"] = False
    document["animations"] = []
    return document


def bake_preview(document, baked, folder, records):
    rows, faces = [], []
    groups = R.groups(document)
    for bone in baked["bones"]:
        group = groups[bone["name"]]
        np.testing.assert_allclose(bone["pivot"], group["origin"], atol=2e-6)
        owned = [element for element in document["elements"] if element["uuid"] in group["children"]]
        assert len(owned) == len(bone["cubes"])
        for source, cube in zip(owned, bone["cubes"]):
            vertices = np.array([vertex for quad in cube["quads"] for vertex in quad["vertices"]])
            np.testing.assert_allclose(vertices[:, :3].min(0) * 16, source["from"], atol=2e-5)
            np.testing.assert_allclose(vertices[:, :3].max(0) * 16, source["to"], atol=2e-5)
            np.testing.assert_allclose(cube["rotation"], np.deg2rad(source["rotation"]), atol=1e-7)
            matrix = R.cube_rotation(source["rotation"])
            origin = np.array(source["origin"])
            for quad in cube["quads"]:
                values = np.array(quad["vertices"])
                u0, v0, u1, v1 = source["faces"][quad["direction"]]["uv"]
                expected = {(u0, v0), (u1, v0), (u1, v1), (u0, v1)}
                observed = values[:, 3:] * R.SIZE
                observed = observed[np.lexsort((observed[:, 1], observed[:, 0]))]
                # Gson writes float32 UVs as short decimal strings in the probe JSON.
                np.testing.assert_allclose(observed, np.asarray(sorted(expected)), rtol=0,
                                           atol=np.finfo(np.float32).eps * R.SIZE)
                values[:, :3] = (values[:, :3] * 16 - origin) @ matrix.T + origin
                authored = next(record for record in records if record["element"] is source
                                and record["face"] is source["faces"][quad["direction"]])
                distances = np.linalg.norm(values[:, None, :3] - authored["points"][None], axis=2)
                nearest = distances.argmin(axis=1)
                assert distances.min(axis=1).max() < 2e-5
                np.testing.assert_allclose(values[:, 3:], authored["render_uv"][nearest], rtol=0,
                                           atol=np.finfo(np.float32).eps)
                start = len(rows)
                rows.extend(values.tolist())
                faces.append(list(range(start, len(rows))))
    assert len(rows) == len(document["elements"]) * 24
    return {"rows": rows, "faces": faces, "atlas": str(folder / "ocelot.png"),
            "source_path": str(folder / "ocelot.bbmodel")}


def main():
    resume = "--resume" in sys.argv
    if OUTPUT.exists() and not resume:
        raise RuntimeError("The candidate directory already exists")
    cli = ROOT / "plugins/umr-studio/scripts/umr_studio.py"
    references = ROOT / "Modelle/References/ocelot-real-head-v01-20261023"
    if OUTPUT.exists():
        assert R.read(OUTPUT / "manifest.json")["candidate_id"] == "ocelot/" + OUTPUT.name
    else:
        subprocess.run([sys.executable, "-X", "utf8", "-B", str(cli), "init-candidate", "--mob", "ocelot",
                        "--name", OUTPUT.name, "--reference", str(references / "fws-real-head-browser.png"),
                        "--reference", str(references / "sandiego-real-head-browser.png")], cwd=ROOT, check=True,
                       capture_output=True)
    old = R.read(PREVIOUS / "render-data.json")["after"]
    old["source_path"] = str(PREVIOUS / "ocelot.bbmodel")
    comparison = {"before": old}
    variants = ("a", "b")
    for variant in ("c", "d", "e", "f"):
        if "--variant-" + variant in sys.argv:
            variants = (variant,)
    detailed = variants in (("c",), ("d",), ("e",), ("f",))
    R.DENSITY, R.SIZE, R.paint = (8, 512, material_blockout) if detailed else (4, 512, diagnostic_paint)
    for variant in variants:
        folder = OUTPUT / variant
        folder.mkdir(exist_ok=resume)
        document = build_document(variant)
        records = anatomy.preview_records(document)
        atlas, data = R.atlas_and_render_data(records)
        atlas_path = folder / "ocelot.png"
        if atlas_path.exists():
            with Image.open(atlas_path) as saved:
                assert saved.convert("RGBA").tobytes() == atlas.tobytes()
        else:
            atlas.save(atlas_path)
        document["textures"][0].update(path=str(folder / "ocelot.png"),
            source="data:image/png;base64," + base64.b64encode((folder / "ocelot.png").read_bytes()).decode("ascii"))
        save_json(folder / "ocelot.bbmodel", document)
        checks = surface.verify_source(document, records, data)
        checks["surface_role"] = "Diagnostic material blockout, form pending" if detailed else "Neutral diagnostic with eye and nose placement markers"
        save_json(folder / "checks.json", checks)
        if not (folder / "ocelot.geo.json").exists():
            result = run(["node", str(ROOT / "tools/visual_qa/blockbench_geckolib_export.mjs"),
                          str(folder / "ocelot.bbmodel"), str(folder / "ocelot.geo.json"), ARCHIVE, PLUGIN], folder / "export.log")
            save_json(folder / "export-checks.json", json.loads(result))
        assert R.read(folder / "export-checks.json")["source_sha256"] == R.digest(folder / "ocelot.bbmodel")
        print("NATIVE_CUBOID_EXPORT_PASS", variant, flush=True)
        save_json(folder / "bake-input.json", {"geo_sha256": R.digest(folder / "ocelot.geo.json")})
        if not (folder / "ocelot.baked.json").exists():
            run([str(ROOT / "gradlew.bat"), "--offline", "-I", "tools/visual_qa/geckolib-export-probe.gradle",
                 "runUmrGeckoExportProbe", "-PqaGeometry=" + str(folder / "ocelot.geo.json"),
                 "-PqaBakeOutput=" + str(folder / "ocelot.baked.json"), "--console=plain"], folder / "bake.log")
        baked = R.read(folder / "ocelot.baked.json")
        comparison[variant] = bake_preview(document, baked, folder, records)
        print("ACTUAL_GECKOLIB_BAKE_AND_UV_CHECK_PASS", variant, flush=True)
    render_folder = OUTPUT / variants[0] if detailed else OUTPUT
    save_json(render_folder / "render-data.json", comparison)
    renderer = Path(__file__).with_name("render.py")
    command = ["C:/Program Files/Blender Foundation/Blender 5.2/blender.exe", "-b", "-t", "4",
               "--python-exit-code", "1", "--python", str(renderer), "--", str(render_folder), "--head-study"]
    run(command + ["--clay"], render_folder / "clay-render.log")
    run(command, render_folder / "diagnostic-render.log")
    font = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 19)
    for prefix in ("clay-", ""):
        ordered = ("before", *variants)
        sheet = Image.new("RGB", (400 * len(ordered), 848), (25, 31, 33))
        for row, view in enumerate(("head-front", "head-oblique")):
            for column, variant in enumerate(ordered):
                with Image.open(render_folder / (prefix + variant + "-" + view + ".png")) as image:
                    sheet.paste(image.convert("RGB").resize((400, 400), Image.Resampling.LANCZOS), (column * 400, row * 424))
                label = {"before": "Bisherige Form", "a": "A · abgestufte Stirn", "b": "B · breiter, kürzere Schnauze", "c": "Neu · flache Stirn, schräge Wangen", "d": "Neue Kopfkonstruktion", "e": "Neue Kopfkonstruktion", "f": "Neue Kopfkonstruktion"}[variant]
                ImageDraw.Draw(sheet).text((column * 400 + 10, row * 424 + 400), label, font=font, fill="white")
        sheet.save(render_folder / (prefix + "head-forms.png"))
    print("CUBOID_HEAD_STUDY_RENDERED", OUTPUT, flush=True)


if __name__ == "__main__":
    main()
