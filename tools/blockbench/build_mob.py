"""Build a UMR Blockbench mob from tools/blockbench/mobs/<id>.py.

Writes Modelle/Blockbench/<id>/<id>.geo.json, .animation.json, .png, _glowmask.png and
.meta.json (name, abilities, clips, sounds for the showcase site), runs the styleguide
gate, and with --install copies the runtime files into the mod resources.

Usage: python tools/blockbench/build_mob.py <id>|all [--install]
"""
from __future__ import annotations

import argparse
import importlib
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import asset_gate  # noqa: E402
import umr_mob  # noqa: E402

ROOT = HERE.parents[1]
OUT = ROOT / "Modelle" / "Blockbench"
ASSETS = ROOT / "src" / "main" / "resources" / "assets" / "usless_mobs"


def mob_ids() -> list[str]:
    return sorted(p.stem for p in (HERE / "mobs").glob("*.py") if not p.stem.startswith("_"))


def build(mob_id: str, install: bool) -> bool:
    spec = importlib.import_module(f"mobs.{mob_id}").SPEC
    bones = spec["bones"]()
    if spec.get("density", 1) > 1:
        geo = umr_mob.to_geo_hd(bones, f"geometry.{mob_id}", spec["density"], bounds=spec.get("bounds", (3, 2)),
                                face_density=spec.get("face_density"))
    else:
        geo = umr_mob.to_geo(bones, f"geometry.{mob_id}", bounds=spec.get("bounds", (3, 2)))
    if "post_geo" in spec:  # e.g. bones with per-face UVs that must stay byte-identical
        spec["post_geo"](geo)
    painter = umr_mob.paint(geo, spec["materials"], skip=tuple(spec.get("verbatim_bones", ())))
    if "details" in spec:
        spec["details"](painter, geo)
    clips = spec["clips"]()
    if spec.get("clips_absolute"):  # clips state full poses; GeckoLib adds them to the rest rotation
        rest = {b.name: b.rotation for b in bones if any(b.rotation)}
        for clip in clips.values():
            for bone, ch in clip.get("bones", {}).items():
                if bone in rest and isinstance(ch.get("rotation"), dict):
                    ch["rotation"] = {t: [round(v - r, 3) for v, r in zip(val, rest[bone])]
                                      for t, val in ch["rotation"].items()}
    umr_mob.normalize_clip_timing(clips)
    anim = umr_mob.animation_file(mob_id, clips)
    names = {b["name"] for b in geo["minecraft:geometry"][0]["bones"]}
    tex_name = spec.get("texture_name", mob_id)
    for clip_name, clip in anim["animations"].items():
        unknown = set(clip["bones"]) - names
        if unknown:
            raise ValueError(f"{clip_name} animates unknown bones {sorted(unknown)}")

    folder = OUT / mob_id
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{mob_id}.geo.json").write_text(json.dumps(geo, indent=2) + "\n", encoding="utf-8")
    (folder / f"{mob_id}.animation.json").write_text(json.dumps(anim, indent=2) + "\n", encoding="utf-8")
    painter.img.save(folder / f"{tex_name}.png")
    has_glow = painter.glow.getbbox() is not None
    stale_glow = folder / f"{tex_name}_glowmask.png"
    if has_glow:
        painter.glow.save(stale_glow)
    elif stale_glow.exists():
        stale_glow.unlink()  # an old glowmask of another size would crash the renderer
    # Texture variants share the UV layout (e.g. octopus "_camo", giant squid "_glow"). When the base
    # texture glows, every variant needs a glowmask too: GeckoLib's glow layer asks for
    # <variant>_glowmask.png and would fail on a missing file.
    variant_files = []
    for suffix, mats in spec.get("texture_variants", {}).items():
        vp = umr_mob.paint(geo, mats, skip=tuple(spec.get("verbatim_bones", ())))
        vname = f"{tex_name}{suffix}"
        vp.img.save(folder / f"{vname}.png")
        variant_files.append(f"{vname}.png")
        vglow = folder / f"{vname}_glowmask.png"
        if has_glow or vp.glow.getbbox() is not None:
            vp.glow.save(vglow)
            variant_files.append(vglow.name)
        elif vglow.exists():
            vglow.unlink()
    meta = {k: spec[k] for k in ("name", "name_de", "faction", "summary", "abilities", "sounds") if k in spec}
    meta.update({"id": mob_id, "scale": spec.get("scale", 1.0), "glow": has_glow,
                 "clips": sorted(c.rsplit(".", 1)[1] for c in anim["animations"]),
                 "triggers": spec.get("triggers", [])})
    (folder / f"{mob_id}.meta.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    gate_args = [str(folder / f"{mob_id}.geo.json"), "--texture", str(folder / f"{tex_name}.png")]
    if spec.get("boss"):
        gate_args.append("--boss")
    if spec.get("density", 1) > 1:  # HD per-face textures: resolution follows the texel density
        gate_args += ["--max-size", "1024"]
    if "min_contrast" in spec:  # (value, reason): a documented, per-mob exception
        gate_args += ["--min-contrast", str(spec["min_contrast"][0])]
    ok = asset_gate.main(gate_args) == 0
    if install and ok and spec.get("locked"):
        if spec.get("install_animation_when_locked"):  # approved art stays; the clips are authored for it
            shutil.copyfile(folder / f"{mob_id}.animation.json", ASSETS / "animations" / f"{mob_id}.animation.json")
            print(f"  locked: {spec['locked']} -> only {mob_id}.animation.json installed")
        else:
            print(f"  locked: {spec['locked']} -> not installed")
        install = False
    if install and ok:
        for sub, name in (("geo", f"{mob_id}.geo.json"), ("animations", f"{mob_id}.animation.json"),
                          ("textures/entity", f"{tex_name}.png")):
            (ASSETS / sub).mkdir(parents=True, exist_ok=True)
            shutil.copyfile(folder / name, ASSETS / sub / name)
        glow_target = ASSETS / "textures" / "entity" / f"{tex_name}_glowmask.png"
        for name in variant_files:
            shutil.copyfile(folder / name, ASSETS / "textures" / "entity" / name)
        if has_glow:
            shutil.copyfile(folder / f"{tex_name}_glowmask.png", glow_target)
        elif glow_target.exists():
            glow_target.unlink()  # GeckoLib refuses a glowmask whose size differs from the texture
    return ok


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("mob")
    parser.add_argument("--install", action="store_true")
    args = parser.parse_args(argv)
    ids = mob_ids() if args.mob == "all" else [args.mob]
    failed = [m for m in ids if not build(m, args.install)]
    if failed:
        print("FAILED:", ", ".join(failed))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
