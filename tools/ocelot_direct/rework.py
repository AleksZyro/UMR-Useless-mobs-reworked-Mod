"""Direct local ocelot geometry and pixel painting from saved model data."""

from __future__ import annotations

import base64
import argparse
import copy
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys
import uuid

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "Modelle/Exports/umr-studio/ocelot/skill085-angular-head-v20-20261113"
OUTPUT = ROOT / "Modelle/Exports/umr-studio/ocelot/direct-rework-20261113"
REFINE_PROPORTIONS = False
HEAD_ANCHOR = np.array([0.0,12.0,-8.0])
HEAD_SCALE = 1.15
SIZE = 512
DENSITY = 8
FRONTAL_Z = -10.3
PALETTE = {
    "fur": (180, 137, 80, 255), "fur_light": (201, 158, 97, 255),
    "fur_mid": (190, 145, 87, 255), "fur_shadow": (152, 111, 65, 255),
    "ink": (51, 37, 26, 255), "ink_soft": (79, 53, 31, 255),
    "spot_inside": (157, 108, 58, 255), "cream": (226, 216, 191, 255),
    "cream_light": (241, 232, 210, 255), "cream_shadow": (198, 186, 159, 255),
    "amber": (154, 119, 59, 255), "amber_light": (196, 160, 86, 255),
    "pupil": (25, 23, 19, 255), "glint": (239, 228, 199, 255),
    "ear": (156, 116, 96, 255), "ear_shadow": (130, 92, 74, 255),
    "nose": (179, 119, 105, 255), "nose_shadow": (141, 86, 75, 255),
}
ROSETTES = [(-5.6, 10.4, .42, .68), (-4.1, 8.9, .36, .56), (-3.0, 11.1, .5, .83),
            (-1.7, 9.4, .48, .68), (-.2, 11.0, .42, .72), (.9, 8.2, .36, .57),
            (2.2, 10.0, .49, .81), (3.5, 11.3, .4, .68), (4.8, 8.8, .44, .67),
            (6.2, 10.6, .46, .69), (7.4, 8.2, .38, .5), (7.8, 11.5, .35, .51)]
EYE = [".ddddd.", "dAAHAAd", "dAAPGAd", ".dPPAd.", "..ccc.."]


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def groups(document):
    result = {}
    def visit(nodes):
        for node in nodes:
            if isinstance(node, dict):
                result[node["name"]] = node
                visit(node.get("children", []))
    visit(document["outliner"])
    return result


def cube_rotation(rotation):
    x, y, z = np.deg2rad(rotation)
    sx, sy, sz = math.sin(x), math.sin(y), math.sin(z)
    cx, cy, cz = math.cos(x), math.cos(y), math.cos(z)
    around_x = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    around_y = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    around_z = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return around_z @ around_y @ around_x


def prism(name, outline, back_z, front_z):
    vertices, faces = {}, {}
    count = len(outline)
    for layer, z in enumerate((back_z, front_z)):
        for index, (x, y) in enumerate(outline):
            vertices[f"p{layer}_{index}"] = [x, y, z]
        vertices[f"c{layer}"] = [sum(p[0] for p in outline) / count, sum(p[1] for p in outline) / count, z]
    for index in range(count):
        following = (index + 1) % count
        faces[f"side{index}"] = {"vertices": [f"p0_{index}", f"p1_{index}", f"p1_{following}", f"p0_{following}"]}
        faces[f"back{index}"] = {"vertices": ["c0", f"p0_{index}", f"p0_{following}"]}
        faces[f"front{index}"] = {"vertices": ["c1", f"p1_{following}", f"p1_{index}"]}
    return {"name": name, "uuid": str(uuid.uuid5(uuid.NAMESPACE_URL, "umr/direct-ocelot/" + name)),
            "type": "mesh", "vertices": vertices, "faces": faces, "origin": [0, 0, 0],
            "rotation": [0, 0, 0], "visibility": True, "rig_bone": "head"}


def close_shell(mesh):
    edges = {}
    volume = 0.0
    for face in mesh["faces"].values():
        keys = face["vertices"]
        points = np.asarray([mesh["vertices"][key] for key in keys])
        assert np.linalg.norm(np.cross(points[1] - points[0], points[2] - points[0])) > 1e-7
        for index, key in enumerate(keys):
            following = keys[(index + 1) % len(keys)]
            edges.setdefault(tuple(sorted((key, following))), []).append((key, following))
        for index in range(1, len(points) - 1):
            volume += np.dot(points[0], np.cross(points[index], points[index + 1])) / 6
    assert all(len(owners) == 2 and owners[0] == owners[1][::-1] for owners in edges.values())
    if volume < 0:
        for face in mesh["faces"].values():
            face["vertices"].reverse()
    return {"name": mesh["name"], "closed_edges": len(edges), "volume": abs(float(volume)),
            "triangles": sum(len(face["vertices"]) - 2 for face in mesh["faces"].values())}


def paint(name, point, normal):
    if REFINE_PROPORTIONS and name in ("cranial_shell","mandible","ear_left","ear_right","nose_tip","whisker_pad_left","whisker_pad_right"):
        point = (point-HEAD_ANCHOR)/HEAD_SCALE+HEAD_ANCHOR
    x, y, z = point
    ax = abs(x)
    role = "fur_light" if normal[1] > .5 else "fur_shadow" if normal[1] < -.6 else "fur"
    if name.startswith("ear_"):
        if normal[2] < -.3:
            if 1.00 < ax < 1.62 and 13.76 < y < 14.43:
                role = "ear" if y > 13.96 else "cream"
            if 1.12 < ax < 1.5 and 14.08 < y < 14.34:
                role = "ear_shadow"
        if normal[2] > .3:
            role = "ink"
            if 1.13 < ax < 1.51 and 13.99 < y < 14.33:
                role = "cream"
        return PALETTE[role]
    if name == "nose_tip":
        role = "nose" if y > 12.27 else "nose_shadow"
        if ax > .2 and 12.3 < y < 12.4:
            role = "ink_soft"
        return PALETTE[role]
    if name.startswith("whisker_pad"):
        role = "cream_light" if normal[1] > -.3 else "cream"
        if normal[2] < -.2:
            for cx, cy in ((.29, 12.22), (.5, 12.17), (.65, 12.04), (.35, 11.97)):
                if abs(ax - cx) < .045 and abs(y - cy) < .045:
                    role = "ink_soft"
            if y < 11.88 and ax < .55:
                role = "ink_soft"
        return PALETTE[role]
    if name == "mandible":
        return PALETTE["cream_shadow" if normal[1] > .4 else "cream"]
    if name == "cranial_shell":
        if y < 12.48:
            role = "cream"
        if z < -11.45 and y < 12.3:
            role = "cream_light"
        for cx, cy, cz, rx, ry, rz in ((.5, 13.91, -9.5, .22, .13, .35),
                                     (1.5, 12.96, -9.5, .13, .18, .34),
                                     (.35, 13.3, -10.6, .12, .2, .25),
                                     (1.3, 13.4, -10.0, .2, .13, .3)):
            if ((ax-cx)/rx)**2 + ((y-cy)/ry)**2 + ((z-cz)/rz)**2 < 1:
                role = "fur_mid"
        if ax > .78 and -11.3 < z < -9.3:
            for height in (12.06, 12.61):
                if abs(y - (height + .16 * (z + 10.5))) < .07:
                    role = "ink"
        if y > 13.18:
            for offset, width, start, end in ((.20,.055,-10.7,-9.35),(.60,.065,-10.1,-9.05),(.97,.07,-9.6,-9.15)):
                if start < z < end and abs(ax - (offset + .06*(z+10))) < width:
                    role = "ink_soft"
        if z < -10.5 and .43 <= ax < 1.27 and 12.70 < y <= 13.29:
            column = min(len(EYE[0])-1, int((ax-.43)/.84*len(EYE[0])))
            row = min(len(EYE)-1, int((13.29-y)/.59*len(EYE)))
            eye = {"d":"ink", "A":"amber", "H":"amber_light", "P":"pupil", "G":"glint", "c":"cream"}.get(EYE[row][column])
            if eye:
                role = eye
        if z < -12.0 and ax < .055 and 11.9 < y < 12.18:
            role = "ink_soft"
        return PALETTE[role]
    if name.startswith("tail"):
        if name == "tail_terminal" or int((z-9.0)/.9) % 3 == 2:
            role = "ink"
        elif normal[1] < -.3:
            role = "cream"
        return PALETTE[role]
    if "paw" in name:
        role = "cream" if y < 1.1 else "fur"
        if normal[1] < -.5:
            role = "ink_soft"
        if abs((ax*4)%1-.5) < .13 and y < .6 and abs(normal[2]) > .4:
            role = "ink_soft"
        return PALETTE[role]
    if name in ("ribcage", "abdomen", "pelvis_mass", "neck_mass"):
        if normal[1] < -.4 or y < 7.5 or (name == "neck_mass" and z < -8.0 and y < 11.6):
            role = "cream"
        if abs(normal[0]) > .35:
            for center_z, center_y, radius_y, radius_z in ROSETTES:
                distance = ((y-center_y)/radius_y)**2 + ((z-center_z)/radius_z)**2
                if .55 < distance < 1.05:
                    role = "ink"
                elif distance <= .55:
                    role = "spot_inside"
        if normal[1] > .4:
            for center_z in (-5.1,-2.7,.3,3.8,6.7):
                distance = ((ax-1.1)/.42)**2 + ((z-center_z)/.83)**2
                if .55 < distance < 1.08:
                    role = "ink"
                elif distance <= .55:
                    role = "spot_inside"
        if role.startswith("cream") and int((z+9)*2.1)%5 == 1 and int(y*2)%4 == 0:
            role = "ink_soft"
        return PALETTE[role]
    if normal[1] < -.4:
        role = "cream"
    if ((y*1.1)%2-.9)**2 + ((z*1.3)%2-.9)**2 < .15:
        role = "ink"
    return PALETTE[role]


def face_records(document, raw):
    records = []
    rows = np.asarray(raw["vertices_xyz_uv"], float)
    spans = {span["name"]: span for span in raw["cube_spans"]}
    for element in document["elements"]:
        if element["type"] == "cube":
            span = spans[element["name"]]
            for start in range(span["start"], span["end"], 4):
                corners = rows[start:start+4]
                low, high = (corners[:,3:5]*256).min(0), (corners[:,3:5]*256).max(0)
                matching = [key for key, face in element["faces"].items() if np.allclose(face["uv"], [*low,*high], atol=1e-4)]
                assert len(matching) == 1
                positions = corners[:,:3]*16
                if REFINE_PROPORTIONS:
                    positions[:,0] *= .6 if element["name"] == "neck_mass" else .8
                    if element["name"] in ("ribcage","abdomen","pelvis_mass"):
                        center = element["origin"][1]
                        positions[:,1] = center+(positions[:,1]-center)*.72
                records.append({"element":element, "face":element["faces"][matching[0]], "points":positions, "source_uv":corners[:,3:5]*256})
        else:
            for face in element["faces"].values():
                points = np.asarray([element["vertices"][key] for key in face["vertices"]],float)
                records.append({"element":element, "face":face, "points":points})
    return records


def atlas_and_render_data(records):
    for record in records:
        points = record["points"]
        normal = np.cross(points[1]-points[0],points[2]-points[0])
        normal /= np.linalg.norm(normal)
        if "source_uv" in record:
            old_uv = record["source_uv"]
            extent = old_uv.max(0)-old_uv.min(0)
            projected = (old_uv-old_uv.min(0))/extent
            physical = np.linalg.lstsq(np.c_[projected,np.ones(len(points))],points,rcond=None)[0]
            dimensions = np.linalg.norm(physical[:2],axis=1)
        else:
            frontal = normal[2] < -.25 and points[:,2].mean() < FRONTAL_Z
            if frontal:
                projected = points[:,:2].copy()
            else:
                axis_u = points[1]-points[0]
                axis_u /= np.linalg.norm(axis_u)
                axis_v = np.cross(normal,axis_u)
                projected = np.c_[points@axis_u, points@axis_v]
            dimensions = projected.max(0)-projected.min(0)
        dimensions = np.maximum(dimensions,.05)
        record.update(normal=normal, projected=projected, width=max(1,math.ceil(dimensions[0]*DENSITY)),height=max(1,math.ceil(dimensions[1]*DENSITY)))
    atlas = Image.new("RGBA",(SIZE,SIZE),(0,0,0,0))
    x,y,shelf = 0,0,0
    for record in sorted(records,key=lambda item:(-item["height"],-item["width"])):
        width,height = record["width"],record["height"]
        if x+width+4 > SIZE:
            x,y,shelf = 0,y+shelf,0
        assert y+height+4 <= SIZE
        u,v = x+2,y+2
        projected = record["projected"]
        minimum = projected.min(0)
        extent = np.maximum(projected.max(0)-minimum,.0001)
        uv = (projected-minimum)/extent*[width,height]+[u,v]
        points = record["points"]
        coefficients = np.linalg.lstsq(np.c_[uv,np.ones(len(uv))],points,rcond=None)[0]
        for py in range(-2,height+2):
            for px in range(-2,width+2):
                point = np.array([u+min(width-.5,max(.5,px+.5)),v+min(height-.5,max(.5,py+.5)),1])@coefficients
                atlas.putpixel((u+px,v+py),paint(record["element"]["name"],point,record["normal"]))
        face = record["face"]
        face["texture"] = 0
        if record["element"]["type"] == "cube":
            face["uv"] = [u,v,u+width,v+height]
        else:
            face["uv"] = {key:point.tolist() for key,point in zip(face["vertices"],uv)}
        record["render_uv"] = uv/SIZE
        x += width+4
        shelf = max(shelf,height+4)
    rows,faces = [],[]
    for record in records:
        start = len(rows)
        rows.extend(np.c_[record["points"],record["render_uv"]].tolist())
        faces.append(list(range(start,len(rows))))
    return atlas, {"rows":rows,"faces":faces}


def main():
    assert not OUTPUT.exists()
    OUTPUT.mkdir(parents=True)
    source_path = SOURCE/"surface-v03/ocelot.bbmodel"
    document = copy.deepcopy(read(source_path))
    raw = read(SOURCE/"review-surface-v03/actual-variants.json")["after"]
    additional = []
    for side, sign in (("left",1),("right",-1)):
        outline = [(sign*x,y) for x,y in ((.08,11.83),(.60,11.78),(.85,11.96),(.82,12.23),(.57,12.37),(.13,12.31))]
        additional.append(prism("whisker_pad_"+side,outline,-11.91,-12.42))
    additional.append(prism("nose_tip",[(-.29,12.45),(.29,12.45),(.34,12.34),(.16,12.14),(-.16,12.14),(-.34,12.34)],-12.12,-12.53))
    hierarchy = groups(document)
    for element in additional:
        document["elements"].append(element)
        hierarchy["head"]["children"].append(element["uuid"])
    if REFINE_PROPORTIONS:
        for element in document["elements"]:
            if element["type"] == "cube":
                scale = .6 if element["name"] == "neck_mass" else .8
                for field in ("from","to","origin"):
                    element[field][0] *= scale
                if element["name"] in ("ribcage","abdomen","pelvis_mass"):
                    center = element["origin"][1]
                    for field in ("from","to"):
                        element[field][1] = center+(element[field][1]-center)*.72
            else:
                for key,position in element["vertices"].items():
                    element["vertices"][key] = ((np.asarray(position)-HEAD_ANCHOR)*HEAD_SCALE+HEAD_ANCHOR).tolist()
        for name,bone in hierarchy.items():
            if name in ("head","jaw","ear_left","ear_right"):
                bone["origin"] = ((np.asarray(bone["origin"])-HEAD_ANCHOR)*HEAD_SCALE+HEAD_ANCHOR).tolist()
            else:
                bone["origin"][0] *= .8
    checks = [close_shell(element) for element in document["elements"] if element["type"] == "mesh"]
    records = face_records(document,raw)
    atlas,after = atlas_and_render_data(records)
    atlas.save(OUTPUT/"ocelot.png")
    document["resolution"] = {"width":SIZE,"height":SIZE}
    document["textures"][0].update(name="ocelot.png",path=str(OUTPUT/"ocelot.png"),width=SIZE,height=SIZE,uv_width=SIZE,uv_height=SIZE,
        source="data:image/png;base64,"+base64.b64encode((OUTPUT/"ocelot.png").read_bytes()).decode("ascii"))
    document["name"] = "UMR Ozelot – direkte Überarbeitung"
    save(OUTPUT/"ocelot.bbmodel",document)
    before_rows = np.asarray(raw["vertices_xyz_uv"],float)
    before_rows[:,:3] *= 16
    before = {"rows":before_rows.tolist(),"faces":raw["faces"],"atlas":raw["atlas"]}
    after["atlas"] = str(OUTPUT/"ocelot.png")
    save(OUTPUT/"render-data.json",{"before":before,"after":after})
    save(OUTPUT/"checks.json",{"source_sha256":digest(source_path),"shells":checks,"body_geometry_retained":not REFINE_PROPORTIONS,
        "proportion_changes": {"body_width_factor":.8,"neck_width_factor":.6,"torso_depth_factor":.72,"head_scale_factor":HEAD_SCALE} if REFINE_PROPORTIONS else {},
        "texture_size":[SIZE,SIZE],"pixels_per_model_unit":DENSITY,"authored_clips":0,"runtime_written":False})
    result = subprocess.run(["C:/Program Files/Blender Foundation/Blender 5.2/blender.exe","-b","-t","4","--python-exit-code","1","--python",str(Path(__file__).with_name("render.py")),"--",str(OUTPUT)],capture_output=True,text=True,encoding="utf-8",errors="replace")
    (OUTPUT/"render.log").write_text(result.stdout+result.stderr,encoding="utf-8")
    assert result.returncode == 0, result.stderr[-1500:]
    pictures = []
    for view in ("head-front","head-oblique","whole-oblique"):
        for variant in ("before","after"):
            image = Image.open(OUTPUT/(variant+"-"+view+".png")).convert("RGB").resize((420,420),Image.Resampling.LANCZOS)
            tile = Image.new("RGB",(420,447),(24,31,33));tile.paste(image,(0,0))
            ImageDraw.Draw(tile).text((10,428),"Bisher" if variant=="before" else "Überarbeiteter Ozelot",fill=(225,231,230))
            pictures.append(tile)
    comparison = Image.new("RGB",(840,447*3))
    for index,tile in enumerate(pictures):comparison.paste(tile,((index%2)*420,(index//2)*447))
    comparison.save(OUTPUT/"comparison.png")
    print("DIRECT_OCELOT_RENDERED",OUTPUT,flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refine-proportions",action="store_true")
    arguments = parser.parse_args()
    REFINE_PROPORTIONS = arguments.refine_proportions
    if REFINE_PROPORTIONS:
        OUTPUT = ROOT / "Modelle/Exports/umr-studio/ocelot/direct-rework-20261113-proportions"
    main()
