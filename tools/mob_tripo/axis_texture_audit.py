"""Locate face-like high-contrast texture details on weighted runtime meshes."""

from __future__ import annotations

import argparse
import colorsys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from tools.mob_tripo.weighted_runtime import decode_umskin1


def _render_z_view(rig, texture: np.ndarray, camera_sign: int, size: int = 640) -> Image.Image:
    triangles = rig.triangles.astype(np.int64)
    positions = rig.positions.astype(np.float64)
    xy = positions[:, (0, 1)].copy()
    if camera_sign < 0:
        xy[:, 0] *= -1.0
    lower, upper = xy.min(axis=0), xy.max(axis=0)
    scale = (size - 48.0) / max(*(upper - lower), 1.0e-6)
    screen = np.empty_like(xy)
    screen[:, 0] = 24.0 + (xy[:, 0] - lower[0]) * scale
    screen[:, 1] = size - 24.0 - (xy[:, 1] - lower[1]) * scale
    uv = rig.uvs[triangles].mean(axis=1)
    px = np.clip(np.rint(uv[:, 0] * (texture.shape[1] - 1)), 0, texture.shape[1] - 1).astype(int)
    py = np.clip(np.rint((1.0 - uv[:, 1]) * (texture.shape[0] - 1)), 0, texture.shape[0] - 1).astype(int)
    colours = texture[py, px]
    depth = positions[triangles, 2].mean(axis=1) * camera_sign
    canvas = Image.new("RGB", (size, size), (35, 37, 41))
    draw = ImageDraw.Draw(canvas)
    for triangle_index in np.argsort(depth):
        points = [tuple(screen[vertex]) for vertex in triangles[triangle_index]]
        draw.polygon(points, fill=tuple(int(value) for value in colours[triangle_index]))
    return canvas


def _render_bone_view(rig, camera_axis: int, camera_sign: int, size: int = 640) -> Image.Image:
    triangles = rig.triangles.astype(np.int64)
    positions = rig.positions.astype(np.float64)
    horizontal_axis = 0 if camera_axis == 2 else 2
    xy = positions[:, (horizontal_axis, 1)].copy()
    if camera_sign < 0:
        xy[:, 0] *= -1.0
    lower, upper = xy.min(axis=0), xy.max(axis=0)
    scale = (size - 48.0) / max(*(upper - lower), 1.0e-6)
    screen = np.empty_like(xy)
    screen[:, 0] = 24.0 + (xy[:, 0] - lower[0]) * scale
    screen[:, 1] = size - 24.0 - (xy[:, 1] - lower[1]) * scale
    palette = []
    for index in range(len(rig.bone_names)):
        red, green, blue = colorsys.hsv_to_rgb((index * 0.61803398875) % 1.0, 0.72, 0.96)
        palette.append((int(red * 255), int(green * 255), int(blue * 255)))
    owners = rig.bone_indices[triangles[:, 0], 0]
    depth = positions[triangles, camera_axis].mean(axis=1) * camera_sign
    canvas = Image.new("RGB", (size, size), (35, 37, 41))
    draw = ImageDraw.Draw(canvas)
    for triangle_index in np.argsort(depth):
        points = [tuple(screen[vertex]) for vertex in triangles[triangle_index]]
        draw.polygon(points, fill=palette[int(owners[triangle_index])])
    return canvas


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("meshes", nargs="+", type=Path)
    parser.add_argument("--texture-root", type=Path, required=True)
    parser.add_argument("--render-dir", type=Path)
    parser.add_argument("--render-bones", action="store_true")
    args = parser.parse_args()
    for path in args.meshes:
        rig = decode_umskin1(path.read_bytes())
        image = np.asarray(
            Image.open(args.texture_root / f"{path.stem}.png").convert("RGB"),
            dtype=np.int16,
        )
        if args.render_dir is not None:
            args.render_dir.mkdir(parents=True, exist_ok=True)
            positive = _render_z_view(rig, image.astype(np.uint8), 1)
            negative = _render_z_view(rig, image.astype(np.uint8), -1)
            sheet = Image.new("RGB", (positive.width * 2, positive.height), (35, 37, 41))
            sheet.paste(positive, (0, 0))
            sheet.paste(negative, (positive.width, 0))
            sheet.save(args.render_dir / f"{path.stem}_positiveZ_negativeZ.png")
            if args.render_bones:
                views = (
                    _render_bone_view(rig, 2, 1),
                    _render_bone_view(rig, 2, -1),
                    _render_bone_view(rig, 0, 1),
                    _render_bone_view(rig, 0, -1),
                )
                bone_sheet = Image.new("RGB", (views[0].width * 2, views[0].height * 2 + 150), (35, 37, 41))
                for view_index, view in enumerate(views):
                    bone_sheet.paste(view, ((view_index % 2) * view.width, (view_index // 2) * view.height))
                draw = ImageDraw.Draw(bone_sheet)
                for index, name in enumerate(rig.bone_names):
                    red, green, blue = colorsys.hsv_to_rgb((index * 0.61803398875) % 1.0, 0.72, 0.96)
                    colour = (int(red * 255), int(green * 255), int(blue * 255))
                    x = 8 + (index % 4) * 315
                    y = views[0].height * 2 + 6 + (index // 4) * 20
                    draw.rectangle((x, y + 2, x + 12, y + 14), fill=colour)
                    draw.text((x + 17, y), name, fill=(235, 235, 235))
                bone_sheet.save(args.render_dir / f"{path.stem}_bone_ownership.png")
        px = np.clip(np.rint(rig.uvs[:, 0] * (image.shape[1] - 1)), 0, image.shape[1] - 1).astype(int)
        py = np.clip(np.rint((1.0 - rig.uvs[:, 1]) * (image.shape[0] - 1)), 0, image.shape[0] - 1).astype(int)
        colours = image[py, px]
        masks = {
            "cyan": (colours[:, 1] > 90) & (colours[:, 2] > 120) & (colours[:, 2] > colours[:, 0] * 1.25),
            "bright": colours.max(axis=1) > 215,
            "dark": colours.max(axis=1) < 35,
        }
        z_min, z_max = rig.positions[:, 2].min(), rig.positions[:, 2].max()
        print(f"[{path.stem}] z={z_min:.3f}..{z_max:.3f}")
        for label, mask in masks.items():
            if not mask.any():
                print(f"  {label}: none")
                continue
            selected = rig.positions[mask]
            print(
                f"  {label}: n={len(selected)} mean=({selected[:, 0].mean():.3f},"
                f" {selected[:, 1].mean():.3f}, {selected[:, 2].mean():.3f})"
                f" z10..90={np.quantile(selected[:, 2], 0.1):.3f}..{np.quantile(selected[:, 2], 0.9):.3f}"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
