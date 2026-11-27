"""Render Blockbench cuboid sources without opening a GUI or stealing focus."""

from __future__ import annotations

import argparse
import base64
import io
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


CANVAS_SIZE = (1600, 560)
VIEW_SIZE = 500
MARGIN = 34


def _texture(document: dict) -> Image.Image:
    source = document["textures"][0]["source"]
    payload = base64.b64decode(source.split(",", 1)[1])
    return Image.open(io.BytesIO(payload)).convert("RGBA")


def _face_colour(texture: Image.Image, element: dict, face_name: str) -> tuple[int, int, int, int]:
    face = element["faces"][face_name]
    u0, v0, u1, v1 = face["uv"]
    x = min(texture.width - 1, max(0, int((u0 + u1) * 0.5)))
    y = min(texture.height - 1, max(0, int((v0 + v1) * 0.5)))
    return texture.getpixel((x, y))


def _checkerboard(size: tuple[int, int]) -> Image.Image:
    image = Image.new("RGBA", size, (24, 27, 32, 255))
    draw = ImageDraw.Draw(image)
    tile = 20
    for y in range(0, size[1], tile):
        for x in range(0, size[0], tile):
            if (x // tile + y // tile) % 2:
                draw.rectangle((x, y, x + tile - 1, y + tile - 1), fill=(31, 35, 41, 255))
    return image


def _projected_bounds(elements: list[dict], axes: tuple[int, int]) -> tuple[float, float, float, float]:
    horizontal, vertical = axes
    lows_x = [element["from"][horizontal] for element in elements]
    highs_x = [element["to"][horizontal] for element in elements]
    lows_y = [element["from"][vertical] for element in elements]
    highs_y = [element["to"][vertical] for element in elements]
    return min(lows_x), max(highs_x), min(lows_y), max(highs_y)


def _render_view(document: dict, texture: Image.Image, *, face: str,
                 axes: tuple[int, int], depth_axis: int, far_first_reverse: bool,
                 flip_horizontal: bool = False) -> Image.Image:
    view = _checkerboard((VIEW_SIZE, VIEW_SIZE))
    draw = ImageDraw.Draw(view)
    elements = [element for element in document["elements"] if element.get("type") == "cube"]
    min_x, max_x, min_y, max_y = _projected_bounds(elements, axes)
    span_x, span_y = max_x - min_x, max_y - min_y
    scale = min((VIEW_SIZE - MARGIN * 2) / span_x, (VIEW_SIZE - MARGIN * 2) / span_y)
    origin_x = (VIEW_SIZE - span_x * scale) * 0.5
    origin_y = (VIEW_SIZE - span_y * scale) * 0.5
    elements.sort(key=lambda item: (item["from"][depth_axis] + item["to"][depth_axis]) * 0.5,
                  reverse=far_first_reverse)

    for element in elements:
        colour = _face_colour(texture, element, face)
        if colour[3] == 0:
            continue
        x0, x1 = element["from"][axes[0]], element["to"][axes[0]]
        y0, y1 = element["from"][axes[1]], element["to"][axes[1]]
        if flip_horizontal:
            x0, x1 = max_x - x1 + min_x, max_x - x0 + min_x
        left = origin_x + (x0 - min_x) * scale
        right = origin_x + (x1 - min_x) * scale
        top = VIEW_SIZE - origin_y - (y1 - min_y) * scale
        bottom = VIEW_SIZE - origin_y - (y0 - min_y) * scale
        outline = tuple(max(0, channel - 32) for channel in colour[:3]) + (colour[3],)
        draw.rectangle((left, top, right, bottom), fill=colour, outline=outline, width=1)
    return view


def render_contact_sheet(source: Path, output: Path, *, front_positive_z: bool = False) -> Path:
    document = json.loads(source.read_text(encoding="utf-8"))
    texture = _texture(document)
    front_face = "south" if front_positive_z else "north"
    views = (
        (("FRONT (+Z)" if front_positive_z else "FRONT (-Z)"),
         _render_view(document, texture, face=front_face, axes=(0, 1),
                      depth_axis=2, far_first_reverse=not front_positive_z,
                      flip_horizontal=front_positive_z)),
        ("LEFT PROFILE", _render_view(document, texture, face="west", axes=(2, 1),
                                      depth_axis=0, far_first_reverse=True, flip_horizontal=True)),
        ("TOP", _render_view(document, texture, face="up", axes=(0, 2),
                             depth_axis=1, far_first_reverse=False)),
    )
    canvas = Image.new("RGBA", CANVAS_SIZE, (15, 17, 21, 255))
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.load_default()
    for index, (label, view) in enumerate(views):
        left = 25 + index * 525
        canvas.alpha_composite(view, (left, 42))
        draw.text((left, 17), label, fill=(235, 239, 244, 255), font=font)
    output.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(output)
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--front-positive-z", action="store_true")
    args = parser.parse_args()
    print(render_contact_sheet(args.source, args.output,
                               front_positive_z=args.front_positive_z))


if __name__ == "__main__":
    main()
