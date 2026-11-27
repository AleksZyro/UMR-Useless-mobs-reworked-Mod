"""Build a native-only ocelot profile candidate with controlled rest rotations.

This is deliberately a local Blockbench/UMSKIN1 construction path.  It starts
from the reviewed Minecraft cuboid source, applies a small, documented set of
profile and joint-angle edits, and never reads a GLB, Tripo/TripoSR output or
any network asset.  Rotations are authored in Blockbench's free-format Y-up
frame and are validated by ``rigid_cuboid_runtime._cube_transform``.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

if __package__ in (None, ""):
    import sys

    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from tools.mob_tripo import minecraft_native_ocelot as native
from tools.mob_tripo.rigid_cuboid_runtime import (
    build_grouped_bbmodel,
    embedded_texture,
    load_rigid_cuboid_bbmodel,
)
from tools.mob_tripo.weighted_runtime import encode_umskin1


# Small rotations make the silhouette feline without turning the model into a
# thin shell.  Applying a rotation to every cuboid owned by a limb bone keeps
# the colour/marking tiles attached to that rigid link.
BONE_ROTATIONS: dict[str, tuple[tuple[float, float, float], tuple[float, float, float]]] = {
    # Rotate each link around its distal joint so that the child pivot remains
    # seated in the parent overlap after the profile adjustment.
    "front_upper_left": ((8.0, 0.0, 0.0), (-2.9, 5.8, -5.7)),
    "front_upper_right": ((8.0, 0.0, 0.0), (2.9, 5.8, -5.7)),
    "front_lower_left": ((6.0, 0.0, 0.0), (-2.9, 2.65, -6.25)),
    "front_lower_right": ((6.0, 0.0, 0.0), (2.9, 2.65, -6.25)),
    "front_paw_left": ((2.0, 0.0, 0.0), (-2.9, 2.65, -6.25)),
    "front_paw_right": ((2.0, 0.0, 0.0), (2.9, 2.65, -6.25)),
    # A positive thigh angle moves the knee forward; the negative shin angle
    # brings the hock back towards the rump, giving a readable feline Z-curve.
    "hind_thigh_left": ((10.0, 0.0, 0.0), (-2.9, 5.7, 5.0)),
    "hind_thigh_right": ((10.0, 0.0, 0.0), (2.9, 5.7, 5.0)),
    # Keep the shin bone pivot fixed; the smaller angle stays inside the broad
    # overlap at the paw joint while retaining the rear-leg bend.
    "hind_shin_left": ((-6.0, 0.0, 0.0), (-2.9, 5.7, 5.0)),
    "hind_shin_right": ((-6.0, 0.0, 0.0), (2.9, 5.7, 5.0)),
    "hind_paw_left": ((-3.0, 0.0, 0.0), (-2.9, 2.65, 4.2)),
    "hind_paw_right": ((-3.0, 0.0, 0.0), (2.9, 2.65, 4.2)),
}


# Surface-mass edits are intentionally limited to the top profile and throat.
# They create a shoulder-to-back and rump transition while retaining the thick
# overlapping volume of the native v9 candidate.
ELEMENT_ROTATIONS: dict[str, tuple[tuple[float, float, float], tuple[float, float, float]]] = {
    "back_chest": ((4.0, 0.0, 0.0), (0.0, 14.5, -4.7)),
    "back_ribcage": ((2.0, 0.0, 0.0), (0.0, 14.8, 0.8)),
    "back_waist": ((-2.0, 0.0, 0.0), (0.0, 14.8, 0.8)),
    "back_pelvis": ((-5.0, 0.0, 0.0), (0.0, 14.4, 5.7)),
    "neck": ((-7.0, 0.0, 0.0), (0.0, 13.7, -8.4)),
    "neck_top": ((-7.0, 0.0, 0.0), (0.0, 13.7, -8.4)),
    "belly_front": ((-5.0, 0.0, 0.0), (0.0, 10.0, -5.5)),
}


def _set_rotation(element: dict, rotation: tuple[float, float, float], origin: tuple[float, float, float]) -> None:
    element["rotation"] = list(rotation)
    element["origin"] = list(origin)


def _apply_reviewed_profile(document: dict) -> None:
    elements = [element for element in document.get("elements", []) if element.get("type") == "cube"]
    names = {element.get("name") for element in elements}

    for bone, (rotation, origin) in BONE_ROTATIONS.items():
        owned = [element for element in elements if element.get("rig_bone") == bone]
        if not owned:
            raise ValueError(f"Native source changed; missing rigid bone owner {bone}")
        for element in owned:
            _set_rotation(element, rotation, origin)

    for name, (rotation, origin) in ELEMENT_ROTATIONS.items():
        if name not in names:
            raise ValueError(f"Native source changed; missing profile element {name}")
        element = next(element for element in elements if element.get("name") == name)
        _set_rotation(element, rotation, origin)

    document["name"] = "ocelot Minecraft Native Profile-Angled Cuboid Candidate"
    document["native_only_method"] = {
        "source": "tools/mob_tripo/minecraft_native_ocelot.py",
        "inputs": ["native Minecraft cuboids", "manual profile landmarks", "Blockbench free-format rotations"],
        "forbidden_inputs": ["Tripo", "TripoSR", "GLB", "cloud generator"],
        "changes": {
            "limb_links": sorted(BONE_ROTATIONS),
            "surface_masses": sorted(ELEMENT_ROTATIONS),
            "max_rotation_degrees": 12.0,
        },
    }


def build_candidate(output_dir: Path) -> None:
    if output_dir.exists():
        existing = {path.name for path in output_dir.iterdir()}
        if existing - {"manifest.json"}:
            raise SystemExit(f"Choose a new directory; existing candidate is never overwritten: {output_dir}")
    else:
        output_dir.mkdir(parents=True, exist_ok=False)
    source = output_dir / "ocelot Minecraft Native Profile-Angled Cuboid Source.bbmodel"
    qa = output_dir / "ocelot Minecraft Native Profile-Angled Rigid Rig QA.bbmodel"
    mesh = output_dir / "ocelot.skinmesh"
    texture = output_dir / "ocelot.png"

    native.build_source(source)
    document = json.loads(source.read_text(encoding="utf-8"))
    _apply_reviewed_profile(document)
    source.write_text(json.dumps(document, separators=(",", ":")), encoding="utf-8")

    rig = load_rigid_cuboid_bbmodel(source, "ocelot", native.OCELOT_BONES, native.classify_from_metadata)
    mesh.write_bytes(encode_umskin1(rig))
    texture.write_bytes(embedded_texture(source))
    build_grouped_bbmodel(
        source,
        qa,
        native.OCELOT_BONES,
        native.classify_from_metadata,
        project_name="ocelot Minecraft Native Profile-Angled Rigid Rig QA",
    )
    # Keep the review-friendly root files and the UMR candidate layout in sync.
    # The diagnostic renderer consumes the canonical rig/surface locations.
    (output_dir / "model").mkdir(exist_ok=True)
    (output_dir / "rig").mkdir(exist_ok=True)
    (output_dir / "surface").mkdir(exist_ok=True)
    (output_dir / "model" / "ocelot-native-profile-angled-source.bbmodel").write_bytes(source.read_bytes())
    (output_dir / "rig" / "ocelot-native-profile-angled-rig-qa.bbmodel").write_bytes(qa.read_bytes())
    (output_dir / "rig" / "ocelot.skinmesh").write_bytes(mesh.read_bytes())
    (output_dir / "surface" / "ocelot.png").write_bytes(texture.read_bytes())
    print(
        f"NATIVE_PROFILE_CANDIDATE cubes={len(document['elements'])} "
        f"bones={len(rig.bone_names)} vertices={len(rig.positions)} "
        f"triangles={len(rig.triangles)} no_tripo_source=True"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output_dir", type=Path)
    args = parser.parse_args()
    build_candidate(args.output_dir)


if __name__ == "__main__":
    main()
