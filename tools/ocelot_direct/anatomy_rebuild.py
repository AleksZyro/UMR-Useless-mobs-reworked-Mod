"""Rebuild the feline masses, their pivots and an original coat drawing."""

import copy
import math
from pathlib import Path
import subprocess
import sys
import uuid

import numpy as np
from PIL import Image, ImageDraw

import rework as R

ROOT = R.ROOT
OUTPUT = ROOT / "Modelle/Exports/umr-studio/ocelot/anatomy-rebuild-20261113"
HEAD_OLD = np.array([0.0,12.0,-8.0])
HEAD_NEW = np.array([0.0,11.5,-6.9])
HEAD_SCALE = np.array([1.4,1.3,1.0])
OLD_PAINT = R.paint
PATTERNS = [
    ["..##...", ".#oo##.", "#ooooo#", ".#ooo#.", "..###.."],
    [".###...", "#ooo#..", "#oooo#.", ".#oo#..", "..##..."],
    ["..###..", "##ooo#.", "#oooo.#", "#ooo##.", ".###..."],
]


def paint(name, point, normal):
    if name in ("cranial_shell","mandible","ear_left","ear_right","nose_tip","whisker_pad_left","whisker_pad_right"):
        local = (point-HEAD_NEW)/HEAD_SCALE+HEAD_OLD
        local_normal = normal*HEAD_SCALE
        local_normal /= np.linalg.norm(local_normal)
        return OLD_PAINT(name,local,local_normal)
    if name not in ("ribcage","abdomen","pelvis_mass","neck_mass"):
        return OLD_PAINT(name,point,normal)
    x,y,z = point
    role = "fur_light" if normal[1]>.45 else "fur_shadow" if normal[1]<-.5 else "fur"
    if normal[1]<-.4 or y<7.0 or (name=="neck_mass" and z<-7.0 and y<11.3):
        role = "cream"
    if abs(normal[0])>.35:
        for index,(cz,cy,ry,rz) in enumerate(R.ROSETTES):
            if x<0:
                cy += .15 if index%2 else -.12
            horizontal = (z-cz)/rz
            vertical = (y-cy)/ry
            if abs(horizontal)<=1 and abs(vertical)<=1:
                pattern = PATTERNS[(index+(1 if x<0 else 0))%len(PATTERNS)]
                column = min(6,int((horizontal+1)*3.5))
                row = min(4,int((1-vertical)*2.5))
                mark = pattern[row][column]
                if mark=="#":role="ink"
                elif mark=="o":role="spot_inside"
    if normal[1]>.4:
        for index,cz in enumerate((-5.1,-2.4,.5,3.4,6.4)):
            horizontal = (abs(x)-1.15)/.48
            vertical = (z-cz)/.88
            if abs(horizontal)<=1 and abs(vertical)<=1:
                pattern=PATTERNS[index%3]
                mark=pattern[min(4,int((vertical+1)*2.5))][min(6,int((horizontal+1)*3.5))]
                if mark=="#":role="ink"
                elif mark=="o":role="spot_inside"
    return R.PALETTE[role]


def preview_records(document):
    """Apply the captured native cube corner order to each authored cuboid."""
    raw = R.read(R.SOURCE/"review-surface-v03/actual-variants.json")["after"]
    original = R.read(R.SOURCE/"surface-v03/ocelot.bbmodel")
    calibration_cube = original["elements"][0]
    span = next(span for span in raw["cube_spans"] if span["name"] == calibration_cube["name"])
    rows = np.asarray(raw["vertices_xyz_uv"], float)
    calibration = {}
    for start in range(span["start"], span["end"], 4):
        part = rows[start:start+4]
        uv = part[:,3:5]*256
        low, high = uv.min(0), uv.max(0)
        face = next(key for key,value in calibration_cube["faces"].items()
                    if np.allclose(value["uv"], [*low,*high], atol=1e-4))
        normalized = ((part[:,:3]*16-calibration_cube["from"])
                      /(np.asarray(calibration_cube["to"])-calibration_cube["from"]))
        calibration[face] = normalized, uv
    records = []
    for element in document["elements"]:
        if element["type"] == "cube":
            rotation = R.cube_rotation(element["rotation"])
            origin = np.asarray(element["origin"])
            for name,(normalized,uv) in calibration.items():
                points = (np.asarray(element["from"])
                          +normalized*(np.asarray(element["to"])-element["from"]))
                points = (points-origin)@rotation.T+origin
                records.append({"element":element, "face":element["faces"][name],
                                "points":points, "source_uv":uv})
        else:
            for face in element["faces"].values():
                points = np.asarray([element["vertices"][key] for key in face["vertices"]])
                records.append({"element":element, "face":face, "points":points})
    return records


def main():
    assert not OUTPUT.exists()
    refs = [ROOT/"Modelle/References/ocelot-real-head-v01-20261023/fws-real-head-browser.png",
            ROOT/"Modelle/References/ocelot-real-head-v01-20261023/sandiego-real-head-browser.png"]
    cli = ROOT/"plugins/umr-studio/scripts/umr_studio.py"
    command=[sys.executable,"-B",str(cli),"init-candidate","--mob","ocelot","--name",OUTPUT.name]
    for path in refs:command.extend(["--reference",str(path)])
    subprocess.run(command,cwd=ROOT,capture_output=True,check=True)
    inspection=subprocess.run([sys.executable,"-B",str(cli),"inspect","--json"],cwd=ROOT,capture_output=True,check=True)
    (OUTPUT/"project-inspection.json").write_bytes(inspection.stdout)
    old=R.read(ROOT/"Modelle/Exports/umr-studio/ocelot/direct-rework-20261113/ocelot.bbmodel")
    document=copy.deepcopy(old)
    hierarchy=R.groups(document)
    for bone in hierarchy.values():bone["children"]=[child for child in bone["children"] if isinstance(child,dict)]
    document["elements"]=[]
    template=old["elements"][0]
    def cube(name,bone,lower,upper,origin=None,rotation=(0,0,0)):
        element=copy.deepcopy(template)
        element.update(name=name,uuid=str(uuid.uuid5(uuid.NAMESPACE_URL,"umr/ocelot/anatomy/"+name)),rig_bone=bone,
                       surface_region=name,rotation=list(rotation),origin=list(origin) if origin is not None else ((np.asarray(lower)+upper)/2).tolist())
        element["from"],element["to"]=list(lower),list(upper)
        document["elements"].append(element);hierarchy[bone]["children"].append(element["uuid"])
    def segment(name,bone,start,end,width,depth):
        start,end=np.asarray(start,float),np.asarray(end,float)
        center=(start+end)/2;length=float(np.linalg.norm(end-start));dy,dz=(end-start)[1:]
        cube(name,bone,center-[(width/2),(length/2+.22),(depth/2)],center+[(width/2),(length/2+.22),(depth/2)],center,
             [math.degrees(math.atan2(dz,dy)),0,0])
    cube("ribcage","chest",[-2.5,6.1,-6.4],[2.5,11.7,-.2])
    cube("abdomen","spine_mid",[-2.1,6.7,-.8],[2.1,11.5,5.4])
    cube("pelvis_mass","pelvis",[-2.35,6.3,4.7],[2.35,11.5,8.0])
    cube("neck_mass","neck",[-1.7,9.0,-8.1],[1.7,12.0,-4.8])
    pivots={"pelvis":[0,9,6.4],"spine_mid":[0,9.2,4.8],"chest":[0,9.0,-.6],"neck":[0,10.0,-5.7],"head":HEAD_NEW.tolist()}
    for side,sign in (("left",1),("right",-1)):
        shoulder=[sign*1.95,8.1,-4.7];elbow=[sign*1.95,3.7,-4.65];wrist=[sign*1.95,1.1,-5.2]
        segment("front_upper_mass_"+side,"front_upper_"+side,shoulder,elbow,1.45,1.8)
        segment("front_lower_mass_"+side,"front_lower_"+side,elbow,wrist,1.12,1.22)
        cube("front_paw_mass_"+side,"front_paw_"+side,[sign*1.95-.86,0,-6.4],[sign*1.95+.86,1.3,-4.35])
        hip=[sign*1.85,8.2,6.4];knee=[sign*1.85,4.3,5.05];hock=[sign*1.85,1.1,6.3]
        segment("haunch_"+side,"hind_thigh_"+side,hip,knee,1.95,2.3)
        segment("hind_shin_mass_"+side,"hind_shin_"+side,knee,hock,1.15,1.3)
        cube("hind_paw_mass_"+side,"hind_paw_"+side,[sign*1.85-.88,0,5.0],[sign*1.85+.88,1.3,7.12])
        for bone,point in (("front_upper_",shoulder),("front_lower_",elbow),("front_paw_",wrist),("hind_thigh_",hip),("hind_shin_",knee),("hind_paw_",hock)):
            pivots[bone+side]=point
    tail=[[0,9.0,7.8],[0,8.45,9.7],[0,7.3,11.0],[0,6.1,12.15],[0,5.4,13.15],[0,5.1,13.9],[0,5.35,14.45]]
    bones=["tail_base","tail_mid","tail_curve","tail_tip","tail_tip_end","tail_tip_end"]
    for index,bone in enumerate(bones):
        segment("tail_segment_"+str(index) if index<5 else "tail_terminal",bone,tail[index],tail[index+1],1.1-index*.12,1.1-index*.12)
        if index<5:pivots[bone]=tail[index]
    for mesh in old["elements"]:
        if mesh["type"]!="mesh":continue
        mesh=copy.deepcopy(mesh)
        for key,point in mesh["vertices"].items():mesh["vertices"][key]=((np.asarray(point)-HEAD_OLD)*HEAD_SCALE+HEAD_NEW).tolist()
        if mesh["name"].startswith("ear_"):
            sign=1 if mesh["name"].endswith("left") else -1
            for point in mesh["vertices"].values():point[0]=sign*1.7+(point[0]-sign*1.85)*.8
        document["elements"].append(mesh);hierarchy[mesh["rig_bone"]]["children"].append(mesh["uuid"])
    for name in ("jaw","ear_left","ear_right"):
        pivots[name]=((np.asarray(hierarchy[name]["origin"])-HEAD_OLD)*HEAD_SCALE+HEAD_NEW).tolist()
    for name,point in pivots.items():hierarchy[name]["origin"]=point
    assert len(document["elements"])==29
    records = preview_records(document)
    R.paint=paint
    atlas,after=R.atlas_and_render_data(records)
    atlas.save(OUTPUT/"ocelot.png")
    import base64
    document["textures"][0].update(name="ocelot.png",path=str(OUTPUT/"ocelot.png"),width=512,height=512,uv_width=512,uv_height=512,
                                  source="data:image/png;base64,"+base64.b64encode((OUTPUT/"ocelot.png").read_bytes()).decode("ascii"))
    document["resolution"]={"width":512,"height":512};document["name"]="UMR Ozelot – neue Katzenanatomie"
    R.save(OUTPUT/"ocelot.bbmodel",document)
    old_preview=R.read(ROOT/"Modelle/Exports/umr-studio/ocelot/direct-rework-20261113-proportions/render-data.json")["after"]
    after["atlas"]=str(OUTPUT/"ocelot.png")
    R.save(OUTPUT/"render-data.json",{"before":old_preview,"after":after})
    R.save(OUTPUT/"reference-ledger.json",{"references":[{"path":str(path),"sha256":R.digest(path)} for path in refs],
        "style_source":"https://github.com/AlexModGuy/AlexsMobs/blob/09755dade2cfbdf14839e026d3af446f9d3ff843/src/main/java/com/github/alexthe666/alexsmobs/client/model/ModelSnowLeopard.java",
        "source_study":"Broad simple body, large compact head, covered limb attachments and short muzzle. Species proportions are authored for this ocelot.",
        "observed_previous_defects":["Upper limbs read as external rectangular panels","Torso has a wide belly shelf","Head is small relative to body","Tail is long for the requested compact feline"],
        "unverified_reference":"The additional USFWS standing photo returned HTTP403. No profile measurement was inferred from that unavailable image.",
        "body_depth_and_profile":"Authored interpretation with real head-photo and primary species-description context.","human_form_approved":False,"runtime_written":False})
    result=subprocess.run(["C:/Program Files/Blender Foundation/Blender 5.2/blender.exe","-b","-t","4","--python-exit-code","1","--python",str(Path(__file__).with_name("render.py")),"--",str(OUTPUT)],capture_output=True,text=True,encoding="utf-8",errors="replace")
    (OUTPUT/"render.log").write_text(result.stdout+result.stderr,encoding="utf-8");assert result.returncode==0,result.stderr[-1000:]
    tiles=[]
    for name in ("whole-oblique","head-oblique","head-profile"):
        for variant in ("before","after"):
            image=Image.open(OUTPUT/(variant+"-"+name+".png")).convert("RGB").resize((420,420),Image.Resampling.LANCZOS)
            tile=Image.new("RGB",(420,446),(25,31,33));tile.paste(image,(0,0));ImageDraw.Draw(tile).text((10,428),"Bisher" if variant=="before" else "Neue Katzenanatomie",fill="white");tiles.append(tile)
    comparison=Image.new("RGB",(840,446*3))
    for index,tile in enumerate(tiles):comparison.paste(tile,((index%2)*420,(index//2)*446))
    comparison.save(OUTPUT/"anatomy-comparison.png")
    print("OCELOT_ANATOMY_REBUILD_RENDERED",OUTPUT,flush=True)


if __name__=="__main__":main()
