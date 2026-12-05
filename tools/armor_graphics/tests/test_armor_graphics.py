import hashlib
import importlib.util
import json
import math
import re
import sys
import struct
import tempfile
import unittest
from pathlib import Path

from PIL import Image


REPO_ROOT = Path(__file__).resolve().parents[3]
NAMESPACE = "usless_mobs"
RESOURCE_ROOTS = (
    REPO_ROOT / "src/main/resources",
    REPO_ROOT / "src/main/mobs/endermite/resources",
)
SETS = ("true_void", "true_celestial", "true_living", "armor_of_balance")
SLOTS = ("helmet", "chestplate", "leggings", "boots")
ITEMS = tuple(f"{set_name}_{slot}" for set_name in SETS for slot in SLOTS) + (
    "corrupted_crystal_leggings",
)
# Every armor piece shares the flat vanilla-style icon contract (items pass 30.11.2026).
ICON_TEXTURES = {
    **{item_id: item_id for item_id in ITEMS},
    "living_crystal_helmet": "living/living_crystal_helmet",
    "void_crystal_helmet": "void_crystal_helmet",
    "living_root_boots": "living/living_root_boots",
    "schleimreaktor_brustpanzer": "schleimreaktor_brustpanzer",
}
ICON_TEMPLATE = f"{NAMESPACE}:item/template/armor_icon"
# Pieces worn on the vanilla humanoid armor model use the vanilla 64x32 armor layout.
VANILLA_LAYOUT_LAYERS = (
    "living_crystal_layer_1",
    "void_crystal_layer_1",
    "living_root_layer_1",
    "schleimreaktor_layer_1",
    "corrupted_crystal_layer_2",
)
DISPLAY_CONTEXTS = {
    "gui",
    "ground",
    "fixed",
    "head",
    "thirdperson_righthand",
    "thirdperson_lefthand",
    "firstperson_righthand",
    "firstperson_lefthand",
}
BASELINES = (
    "inventory_before.png",
    "void_before.png",
    "celestial_before.png",
    "living_before.png",
    "balance_before.png",
    "corrupted_leggings_before.png",
)


def resource_path(location: str, kind: str, suffix: str) -> Path:
    namespace, relative = (location.split(":", 1) if ":" in location else ("minecraft", location))
    if namespace != NAMESPACE:
        raise AssertionError(f"unsupported external resource {location!r}")
    candidates = [root / "assets" / namespace / kind / f"{relative}{suffix}" for root in RESOURCE_ROOTS]
    matches = [candidate for candidate in candidates if candidate.is_file()]
    if len(matches) != 1:
        raise AssertionError(f"expected one resource for {location!r}, found {matches}")
    return matches[0]


def merge_model(parent: dict, child: dict) -> dict:
    merged = dict(parent)
    for key, value in child.items():
        if key == "textures":
            merged[key] = {**parent.get(key, {}), **value}
        elif key == "display":
            merged[key] = {**parent.get(key, {}), **value}
        else:
            merged[key] = value
    return merged


def resolve_model(item_id: str) -> dict:
    location = f"{NAMESPACE}:item/{item_id}"
    seen = []
    resolved = {}
    while location:
        if location in seen:
            raise AssertionError(f"model parent cycle: {' -> '.join(seen + [location])}")
        seen.append(location)
        path = resource_path(location, "models", ".json")
        with path.open(encoding="utf-8") as stream:
            model = json.load(stream)
        resolved = merge_model(model, resolved)
        location = model.get("parent")
        if location and ":" not in location:
            raise AssertionError(f"{path}: parent must use an explicit namespace: {location!r}")
    return resolved


def resolve_texture_binding(textures: dict, binding: str) -> str:
    seen = []
    current = binding
    while True:
        if current in seen:
            raise AssertionError(f"texture binding cycle: {' -> '.join(seen + [current])}")
        seen.append(current)
        if current not in textures:
            raise AssertionError(f"missing texture binding #{current}")
        value = textures[current]
        if not isinstance(value, str) or not value:
            raise AssertionError(f"invalid texture binding #{current}: {value!r}")
        if not value.startswith("#"):
            return value
        current = value[1:]
        if not current:
            raise AssertionError(f"missing texture binding name referenced by #{seen[-1]}")


def assert_raw_item_model_contract(item_id: str, model: dict) -> None:
    expected = {
        "parent": ICON_TEMPLATE,
        "textures": {"layer0": f"{NAMESPACE}:item/{ICON_TEXTURES[item_id]}"},
    }
    if model != expected:
        raise AssertionError(f"{item_id} must be an exact parent-only model: expected {expected!r}, found {model!r}")


def assert_finite_vector(test: unittest.TestCase, vector, length: int, label: str) -> None:
    test.assertIsInstance(vector, list, label)
    test.assertEqual(length, len(vector), label)
    test.assertTrue(
        all(not isinstance(value, bool) and isinstance(value, (int, float)) and math.isfinite(value) for value in vector),
        label,
    )


def rotate_point(point: tuple[float, float, float], rotation: list[float]) -> tuple[float, float, float]:
    x, y, z = point
    for axis in (2, 1, 0):
        degrees = rotation[axis]
        angle = math.radians(degrees)
        cosine = math.cos(angle)
        sine = math.sin(angle)
        if axis == 0:
            y, z = y * cosine - z * sine, y * sine + z * cosine
        elif axis == 1:
            x, z = x * cosine + z * sine, -x * sine + z * cosine
        else:
            x, y = x * cosine - y * sine, x * sine + y * cosine
    return x, y, z


def gui_projected_bounds(model: dict) -> tuple[float, float, float, float]:
    gui = model["display"]["gui"]
    rotation = gui.get("rotation", [0.0, 0.0, 0.0])
    translation = gui.get("translation", [0.0, 0.0, 0.0])
    scale = gui.get("scale", [1.0, 1.0, 1.0])
    projected = []
    for element in model["elements"]:
        for x in (element["from"][0], element["to"][0]):
            for y in (element["from"][1], element["to"][1]):
                for z in (element["from"][2], element["to"][2]):
                    rotated = rotate_point((x - 8.0, y - 8.0, z - 8.0), rotation)
                    projected.append(
                        (
                            rotated[0] * scale[0] + translation[0],
                            rotated[1] * scale[1] + translation[1],
                        )
                    )
    xs = [point[0] for point in projected]
    ys = [point[1] for point in projected]
    return min(xs), max(xs), min(ys), max(ys)


def png_dimensions(path: Path) -> tuple[int, int]:
    try:
        with Image.open(path) as image:
            if image.format != "PNG":
                raise AssertionError(f"not a PNG: {path}")
            dimensions = image.size
            image.verify()
            return dimensions
    except (OSError, SyntaxError, ValueError) as error:
        raise AssertionError(f"invalid PNG: {path}: {error}") from error


def mask_java_non_code(source: str, *, comments: bool = True, literals: bool = True) -> str:
    masked = list(source)
    index = 0
    state = "code"

    def blank(position: int, length: int = 1) -> None:
        for offset in range(length):
            current = position + offset
            masked[current] = "\n" if source[current] == "\n" else " "

    while index < len(source):
        char = source[index]
        following = source[index + 1] if index + 1 < len(source) else ""
        if state == "code":
            if char == "/" and following == "/":
                if comments:
                    blank(index, 2)
                index += 2
                state = "line_comment"
                continue
            if char == "/" and following == "*":
                if comments:
                    blank(index, 2)
                index += 2
                state = "block_comment"
                continue
            if source.startswith('"""', index):
                index += 3
                state = "text_block"
                continue
            if char == '"':
                state = "string"
            elif char == "'":
                state = "character"
        elif state == "line_comment":
            if comments:
                blank(index)
            if char == "\n":
                state = "code"
        elif state == "block_comment":
            if char == "*" and following == "/":
                if comments:
                    blank(index, 2)
                index += 2
                state = "code"
                continue
            if comments:
                blank(index)
        elif state == "text_block":
            if char == "\\" and following:
                if literals:
                    blank(index, 2)
                index += 2
                continue
            if source.startswith('"""', index):
                index += 3
                state = "code"
                continue
            if literals:
                blank(index)
        else:
            if char == "\\" and following:
                if literals:
                    blank(index, 2)
                index += 2
                continue
            if (state == "string" and char == '"') or (state == "character" and char == "'"):
                state = "code"
            elif literals:
                blank(index)
        index += 1
    if state == "block_comment":
        raise AssertionError("unterminated Java block comment")
    if state in {"string", "character", "text_block"}:
        raise AssertionError("unterminated Java string, character, or text block literal")
    return "".join(masked)


def strip_java_comments(source: str) -> str:
    return mask_java_non_code(source, comments=True, literals=False)


def matching_java_delimiter(source: str, start: int, opening: str, closing: str) -> int:
    depth = 0
    quote = None
    index = start
    while index < len(source):
        char = source[index]
        if quote:
            if char == "\\":
                index += 2
                continue
            if char == quote:
                quote = None
        elif char in ('"', "'"):
            quote = char
        elif char == opening:
            depth += 1
        elif char == closing:
            depth -= 1
            if depth == 0:
                return index
        index += 1
    raise AssertionError(f"unbalanced Java delimiter {opening}{closing}")


def java_method_body(source: str, method_name: str) -> str:
    source_without_comments = strip_java_comments(source)
    bodies = []
    for match in re.finditer(rf"\b{re.escape(method_name)}\s*\(", source_without_comments):
        opening_parenthesis = source_without_comments.find("(", match.start())
        closing_parenthesis = matching_java_delimiter(source_without_comments, opening_parenthesis, "(", ")")
        opening_brace = closing_parenthesis + 1
        while opening_brace < len(source_without_comments) and source_without_comments[opening_brace].isspace():
            opening_brace += 1
        if source_without_comments.startswith("throws", opening_brace):
            opening_brace = source_without_comments.find("{", opening_brace)
        if opening_brace < 0 or opening_brace >= len(source_without_comments) or source_without_comments[opening_brace] != "{":
            continue
        closing_brace = matching_java_delimiter(source_without_comments, opening_brace, "{", "}")
        bodies.append(source_without_comments[opening_brace + 1 : closing_brace])
    if len(bodies) != 1:
        raise AssertionError(f"expected one brace-balanced {method_name} method, found {len(bodies)}")
    return bodies[0]


def normalize_java(source: str) -> str:
    return " ".join(source.split())


def assert_java_method_contains(source: str, method_name: str, *fragments: str) -> None:
    body = normalize_java(java_method_body(source, method_name))
    for fragment in fragments:
        normalized_fragment = normalize_java(fragment)
        if normalized_fragment not in body:
            raise AssertionError(f"{method_name} is missing {normalized_fragment!r}")


def split_java_arguments(arguments: str) -> list[str]:
    parts = []
    start = 0
    stack = []
    quote = None
    index = 0
    pairs = {"(": ")", "[": "]", "{": "}"}
    while index < len(arguments):
        char = arguments[index]
        if quote:
            if char == "\\":
                index += 2
                continue
            if char == quote:
                quote = None
        elif char in ('"', "'"):
            quote = char
        elif char in pairs:
            stack.append(pairs[char])
        elif stack and char == stack[-1]:
            stack.pop()
        elif char == "," and not stack:
            parts.append(arguments[start:index].strip())
            start = index + 1
        index += 1
    if quote or stack:
        raise AssertionError("unbalanced Java argument list")
    parts.append(arguments[start:].strip())
    return parts


def mask_java_literal_contents(source: str) -> str:
    return mask_java_non_code(source, comments=False, literals=True)


def java_top_level_units(source: str) -> list[str]:
    units = []
    start = None
    stack = []
    quote = None
    index = 0
    pairs = {"(": ")", "[": "]", "{": "}"}
    while index < len(source):
        char = source[index]
        if start is None:
            if char.isspace():
                index += 1
                continue
            start = index
        if quote:
            if char == "\\":
                index += 2
                continue
            if char == quote:
                quote = None
        elif char in ('"', "'"):
            quote = char
        elif char in pairs:
            stack.append(pairs[char])
        elif char in ")]}":
            if not stack or char != stack[-1]:
                raise AssertionError("unbalanced Java top-level flow")
            stack.pop()
            if char == "}" and not stack:
                units.append(source[start : index + 1])
                start = None
        elif char == ";" and not stack:
            units.append(source[start : index + 1])
            start = None
        index += 1
    if quote or stack or (start is not None and source[start:].strip()):
        raise AssertionError("incomplete Java top-level flow")
    return units


JAVA_NUMBER = re.compile(r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?[fFdD]?")


def java_number(value: str, label: str) -> float:
    value = value.strip()
    if not JAVA_NUMBER.fullmatch(value):
        raise AssertionError(f"{label} must be a finite numeric literal, found {value!r}")
    number = float(value.rstrip("fFdD"))
    if not math.isfinite(number):
        raise AssertionError(f"{label} must be finite, found {value!r}")
    return number


def worn_model_cuboids(source: str) -> list[tuple[str, float, float, tuple[float, float, float]]]:
    source = strip_java_comments(source)
    searchable_source = mask_java_literal_contents(source)
    cuboids = []
    paired_tex_offs = 0
    paired_add_boxes = 0
    for match in re.finditer(r"\.addOrReplaceChild\s*\(", searchable_source):
        opening = searchable_source.find("(", match.start())
        closing = matching_java_delimiter(searchable_source, opening, "(", ")")
        arguments = split_java_arguments(source[opening + 1 : closing])
        if len(arguments) < 2:
            continue
        part_match = re.fullmatch(r'"([^"\\]+)"', arguments[0])
        if not part_match:
            continue
        part = part_match.group(1)
        builder = arguments[1]
        searchable_builder = mask_java_literal_contents(builder)
        calls = []
        for call in re.finditer(r"\b(texOffs|addBox)\s*\(", searchable_builder):
            call_opening = searchable_builder.find("(", call.start())
            call_closing = matching_java_delimiter(searchable_builder, call_opening, "(", ")")
            calls.append((call.group(1), split_java_arguments(builder[call_opening + 1 : call_closing])))
        if not calls:
            continue
        if len(calls) % 2 or any(
            calls[index][0] != ("texOffs" if index % 2 == 0 else "addBox")
            for index in range(len(calls))
        ):
            raise AssertionError(f"{part}: every texOffs must be followed by its corresponding addBox")
        for index in range(0, len(calls), 2):
            tex_args = calls[index][1]
            box_args = calls[index + 1][1]
            if len(tex_args) != 2 or len(box_args) < 6:
                raise AssertionError(f"{part}: malformed texOffs/addBox cuboid")
            u = java_number(tex_args[0], f"{part} texture U")
            v = java_number(tex_args[1], f"{part} texture V")
            dimensions = tuple(java_number(box_args[axis], f"{part} dimension {axis - 2}") for axis in range(3, 6))
            cuboids.append((part, u, v, dimensions))
            paired_tex_offs += 1
            paired_add_boxes += 1
    total_tex_offs = len(re.findall(r"\btexOffs\s*\(", searchable_source))
    total_add_boxes = len(re.findall(r"\baddBox\s*\(", searchable_source))
    if paired_tex_offs != total_tex_offs or paired_add_boxes != total_add_boxes:
        raise AssertionError(
            f"parsed {paired_tex_offs}/{total_tex_offs} texOffs and {paired_add_boxes}/{total_add_boxes} addBox calls"
        )
    return cuboids


def worn_model_child_owners(source: str) -> dict[str, str]:
    source = strip_java_comments(source)
    searchable = mask_java_literal_contents(source)
    owners = {}
    for match in re.finditer(r"\broot\.getChild\s*\(", searchable):
        bone_opening = searchable.find("(", match.start())
        bone_closing = matching_java_delimiter(searchable, bone_opening, "(", ")")
        bone_arguments = split_java_arguments(source[bone_opening + 1 : bone_closing])
        if len(bone_arguments) != 1:
            raise AssertionError("root.getChild must receive exactly one bone name")
        bone_match = re.fullmatch(r'"([^"\\]+)"', bone_arguments[0])
        if not bone_match:
            continue
        child_call = re.match(r"\s*\.addOrReplaceChild\s*\(", searchable[bone_closing + 1 :])
        if not child_call:
            continue
        child_opening = bone_closing + 1 + child_call.end() - 1
        child_closing = matching_java_delimiter(searchable, child_opening, "(", ")")
        child_arguments = split_java_arguments(source[child_opening + 1 : child_closing])
        if not child_arguments:
            raise AssertionError(f"{bone_match.group(1)} addOrReplaceChild requires a child name")
        child_match = re.fullmatch(r'"([^"\\]+)"', child_arguments[0])
        if not child_match:
            continue
        child = child_match.group(1)
        if child in owners:
            raise AssertionError(f"duplicate worn child {child}")
        owners[child] = bone_match.group(1)
    return owners


def worn_method_geometry(source: str, method_name: str) -> dict[str, tuple]:
    searchable_source = mask_java_non_code(source)
    declaration = re.compile(
        rf"\bprivate\s+static\s+void\s+{re.escape(method_name)}\s*\(\s*PartDefinition\s+root"
        rf"(?:\s*,\s*(?:TruePathArmorItem\.Path\s+path|ArmorItem\.Type\s+type))?\s*\)\s*\{{"
    )
    declarations = list(declaration.finditer(searchable_source))
    if len(declarations) != 1:
        raise AssertionError(f"expected one executable {method_name} geometry method, found {len(declarations)}")
    opening = searchable_source.find("{", declarations[0].start())
    closing = matching_java_delimiter(searchable_source, opening, "{", "}")
    executable_body = searchable_source[opening + 1 : closing]
    source_body = strip_java_comments(source)[opening + 1 : closing]

    geometry = {}
    child_calls = list(re.finditer(r"\.addOrReplaceChild\s*\(", executable_body))
    root_calls = list(re.finditer(r"\broot\.getChild\s*\(", executable_body))
    if len(child_calls) != len(root_calls):
        raise AssertionError(f"{method_name} geometry must attach every child through a literal root bone")

    for root_call in root_calls:
        bone_opening = executable_body.find("(", root_call.start())
        bone_closing = matching_java_delimiter(executable_body, bone_opening, "(", ")")
        bone_arguments = split_java_arguments(source_body[bone_opening + 1 : bone_closing])
        if len(bone_arguments) != 1:
            raise AssertionError(f"{method_name} root.getChild must receive one bone")
        bone = re.fullmatch(r'"([^"\\]+)"', bone_arguments[0])
        if not bone:
            raise AssertionError(f"{method_name} geometry bone must be a string literal")

        child_call = re.match(r"\s*\.addOrReplaceChild\s*\(", executable_body[bone_closing + 1 :])
        if not child_call:
            raise AssertionError(f"{method_name} root.getChild must immediately attach its child")
        child_opening = bone_closing + 1 + child_call.end() - 1
        child_closing = matching_java_delimiter(executable_body, child_opening, "(", ")")
        child_arguments = split_java_arguments(source_body[child_opening + 1 : child_closing])
        if len(child_arguments) != 3:
            raise AssertionError(f"{method_name} addOrReplaceChild must have name, cube, and pose")
        child = re.fullmatch(r'"([^"\\]+)"', child_arguments[0])
        if not child:
            raise AssertionError(f"{method_name} geometry child must be a string literal")
        part = child.group(1)
        if part in geometry:
            raise AssertionError(f"duplicate {method_name} geometry child {part}")

        builder = child_arguments[1]
        searchable_builder = mask_java_non_code(builder)
        calls = []
        for call in re.finditer(r"\b(texOffs|addBox)\s*\(", searchable_builder):
            call_opening = searchable_builder.find("(", call.start())
            call_closing = matching_java_delimiter(searchable_builder, call_opening, "(", ")")
            calls.append((call.group(1), call.start(), call_opening, call_closing))
        if [call[0] for call in calls] != ["texOffs", "addBox"]:
            raise AssertionError(f"{part} must contain exactly one texOffs/addBox pair")
        tex_call, box_call = calls
        if normalize_java(builder[: tex_call[1]]) != "CubeListBuilder.create().":
            raise AssertionError(f"{part} must start with CubeListBuilder.create().texOffs")
        if normalize_java(builder[tex_call[3] + 1 : box_call[1]]) != ".":
            raise AssertionError(f"{part} texOffs must directly precede addBox")
        if normalize_java(builder[box_call[3] + 1 :]):
            raise AssertionError(f"{part} must end after its addBox")
        tex_args = split_java_arguments(builder[tex_call[2] + 1 : tex_call[3]])
        box_args = split_java_arguments(builder[box_call[2] + 1 : box_call[3]])
        if len(tex_args) != 2 or len(box_args) != 7:
            raise AssertionError(f"{part} has malformed texture or box arguments")
        uv = tuple(java_number(value, f"{part} texture coordinate") for value in tex_args)
        origin = tuple(java_number(value, f"{part} box origin") for value in box_args[:3])
        dimensions = tuple(java_number(value, f"{part} box dimension") for value in box_args[3:6])
        deformation_match = re.fullmatch(r"new\s+CubeDeformation\s*\((.*)\)", box_args[6], re.DOTALL)
        if not deformation_match:
            raise AssertionError(f"{part} must use one literal CubeDeformation")
        deformation_args = split_java_arguments(deformation_match.group(1))
        if len(deformation_args) != 1:
            raise AssertionError(f"{part} CubeDeformation must have one argument")
        deformation = java_number(deformation_args[0], f"{part} deformation")

        pose = normalize_java(child_arguments[2])
        if pose == "PartPose.ZERO":
            pose_type = "ZERO"
            offset = (0.0, 0.0, 0.0)
            rotation = (0.0, 0.0, 0.0)
        else:
            pose_match = re.fullmatch(r"PartPose\.(offset|rotation|offsetAndRotation)\s*\((.*)\)", child_arguments[2], re.DOTALL)
            if not pose_match:
                raise AssertionError(f"{part} has unsupported pose {pose!r}")
            pose_values = tuple(
                java_number(value, f"{part} pose value")
                for value in split_java_arguments(pose_match.group(2))
            )
            pose_type = pose_match.group(1)
            if pose_type == "offset" and len(pose_values) == 3:
                offset = pose_values
                rotation = (0.0, 0.0, 0.0)
            elif pose_type == "rotation" and len(pose_values) == 3:
                offset = (0.0, 0.0, 0.0)
                rotation = pose_values
            elif pose_type == "offsetAndRotation" and len(pose_values) == 6:
                offset = pose_values[:3]
                rotation = pose_values[3:]
            else:
                raise AssertionError(f"{part} has malformed {pose_type} pose")

        geometry[part] = (bone.group(1), uv, origin, dimensions, deformation, pose_type, offset, rotation)
    return geometry


def worn_box_uv_face_rectangles(uv: tuple[float, float], dimensions: tuple[float, float, float]) -> dict[str, tuple]:
    u, v = uv
    width, height, depth = dimensions
    return {
        "down": (u + depth, v, u + depth + width, v + depth),
        "up": (u + depth + width, v, u + depth + 2.0 * width, v + depth),
        "west": (u, v + depth, u + depth, v + depth + height),
        "north": (u + depth, v + depth, u + depth + width, v + depth + height),
        "east": (u + depth + width, v + depth, u + 2.0 * depth + width, v + depth + height),
        "south": (
            u + 2.0 * depth + width,
            v + depth,
            u + 2.0 * (depth + width),
            v + depth + height,
        ),
    }


def worn_uv_rectangle_sampled_pixels(rectangle: tuple[float, float, float, float]) -> set[tuple[int, int]]:
    x0, y0, x1, y1 = rectangle
    return {
        (x, y)
        for y in range(math.floor(y0), math.ceil(y1))
        for x in range(math.floor(x0), math.ceil(x1))
        if x0 <= x + 0.5 < x1 and y0 <= y + 0.5 < y1
    }


def worn_box_uv_sampled_pixels(uv: tuple[float, float], dimensions: tuple[float, float, float]) -> set[tuple[int, int]]:
    sampled = set()
    for rectangle in worn_box_uv_face_rectangles(uv, dimensions).values():
        sampled.update(worn_uv_rectangle_sampled_pixels(rectangle))
    return sampled


def assert_torso_pairs_form_v_in_y_down_space(geometry: dict[str, tuple]) -> None:
    pairs = (
        ("true_void_front_upper_left", "true_void_front_upper_right"),
        ("true_void_front_middle_left", "true_void_front_middle_right"),
        ("true_void_front_lower_left", "true_void_front_lower_right"),
        ("true_void_back_left", "true_void_back_right"),
        ("true_void_back_middle_left", "true_void_back_middle_right"),
        ("true_void_back_lower_left", "true_void_back_lower_right"),
    )
    for left_name, right_name in pairs:
        for name, inner_direction in ((left_name, 1.0), (right_name, -1.0)):
            part = geometry[name]
            origin, dimensions, offset, rotation = part[2], part[3], part[6], part[7]
            center_y = origin[1] + dimensions[1] / 2.0
            half_width = dimensions[0] / 2.0
            center_x = origin[0] + half_width
            inner_x = center_x + inner_direction * half_width
            outer_x = center_x - inner_direction * half_width
            angle = rotation[2]

            def transformed_y(local_x: float) -> float:
                return offset[1] + local_x * math.sin(angle) + center_y * math.cos(angle)

            inner_y = transformed_y(inner_x)
            outer_y = transformed_y(outer_x)
            if inner_y <= outer_y:
                raise AssertionError(
                    f"{name} must slope down toward the centre in Minecraft y-down space: "
                    f"innerY={inner_y}, outerY={outer_y}"
                )


def worn_box_uv_palette_counts(image: Image.Image, uv, dimensions, colours) -> dict[tuple, int]:
    sampled = worn_box_uv_sampled_pixels(uv, dimensions)
    return {colour: sum(image.getpixel(point) == colour for point in sampled) for colour in colours}


def assert_worn_box_crystal_palette(image: Image.Image, uv, dimensions, glow, core) -> dict[tuple, int]:
    counts = worn_box_uv_palette_counts(image, uv, dimensions, {glow, core})
    if counts[core] <= 0:
        raise AssertionError("crystal face island must sample VOID_CORE")
    if counts[glow] <= 0:
        raise AssertionError("crystal face island must sample VOID_GLOW")
    return counts


def assert_show_for_type_contract(source: str) -> None:
    body = java_method_body(source, "showForType")
    switch_match = re.search(r"\bswitch\s*\(\s*type\s*\)\s*\{", body)
    if not switch_match:
        raise AssertionError("showForType must switch on type")
    switch_opening = body.find("{", switch_match.start())
    switch_closing = matching_java_delimiter(body, switch_opening, "{", "}")
    prefix = normalize_java(body[: switch_match.start()])
    if prefix != "model.setAllVisible(false);":
        raise AssertionError("showForType must first hide every base model part")
    if normalize_java(body[switch_closing + 1 :]):
        raise AssertionError("showForType must not execute anything after its slot switch")
    if len(re.findall(r"\bmodel\.setAllVisible\s*\(", body)) != 1:
        raise AssertionError("showForType must call setAllVisible exactly once")
    expected = {
        "HELMET": {"head", "hat"},
        "CHESTPLATE": {"body", "rightArm", "leftArm"},
        "LEGGINGS": {"body", "rightLeg", "leftLeg"},
        "BOOTS": {"rightLeg", "leftLeg"},
    }
    actual = {}
    switch_body = body[switch_opening + 1 : switch_closing]
    for case in re.finditer(r"\bcase\s+(HELMET|CHESTPLATE|LEGGINGS|BOOTS)\s*->\s*\{", switch_body):
        opening = switch_body.find("{", case.start())
        closing = matching_java_delimiter(switch_body, opening, "{", "}")
        case_body = switch_body[opening + 1 : closing]
        visibility_assignment = r"\bmodel\.(\w+)\.visible\s*=\s*(true|false)\s*;"
        assignments = re.findall(visibility_assignment, case_body)
        if normalize_java(re.sub(visibility_assignment, "", case_body)):
            raise AssertionError(f"showForType {case.group(1)} may contain only visibility assignments")
        if any(value != "true" for _, value in assignments):
            raise AssertionError(f"showForType {case.group(1)} may only reveal its required parts")
        parts = [part for part, _ in assignments]
        if len(parts) != len(set(parts)):
            raise AssertionError(f"showForType {case.group(1)} contains duplicate visibility assignments")
        actual[case.group(1)] = set(parts)
    if actual != expected:
        raise AssertionError(f"showForType visibility mapping must be {expected!r}, found {actual!r}")
    if len(re.findall(r"\.visible\s*=", body)) != sum(len(parts) for parts in expected.values()):
        raise AssertionError("showForType contains visibility assignments outside its four slot cases")


def assert_custom_armor_model_contract(source: str, factory_call: str) -> None:
    body = java_method_body(source, "getHumanoidArmorModel")
    guard = normalize_java("if (slot != getType().getSlot()) { return original; }")
    copy_pose = normalize_java("((HumanoidModel) original).copyPropertiesTo((HumanoidModel) model);")
    show_slot = normalize_java("WornTruePathArmorModel.showForType(model, getType());")
    factory_call = normalize_java(factory_call)
    factory_block = normalize_java(f"if (model == null) {{ {factory_call} }}")
    expected_flow = [guard, factory_block, copy_pose, show_slot, "return model;"]
    actual_flow = [normalize_java(unit) for unit in java_top_level_units(body)]
    if actual_flow != expected_flow:
        raise AssertionError(
            "getHumanoidArmorModel must create, pose, select, then return the custom model in the exact top-level flow"
        )


def assert_true_path_texture_contract(source: str) -> None:
    body = java_method_body(source, "getArmorTexture")
    expected_flow = [
        normalize_java('String layer = getType() == Type.LEGGINGS ? "_layer_2.png" : "_layer_1.png";'),
        normalize_java('''if (path == Path.VOID && getType() == Type.CHESTPLATE) {
            return Usless_mobs.MODID + ":textures/models/armor/true_void_chestplate_layer_1.png";
        }'''),
        normalize_java('return Usless_mobs.MODID + ":textures/models/armor/" + path.key + layer;'),
    ]
    actual_flow = [normalize_java(unit) for unit in java_top_level_units(body)]
    if actual_flow != expected_flow:
        raise AssertionError("getArmorTexture must isolate the dedicated atlas to the True-Void chestplate")


def assert_void_crystal_knight_routing_contract(source: str) -> None:
    searchable = mask_java_non_code(source)
    method_name = "addVoidCrystalKnightDetails"
    declaration_pattern = rf"\bprivate\s+static\s+void\s+{method_name}\s*\("
    if len(re.findall(declaration_pattern, searchable)) != 1:
        raise AssertionError(f"expected exactly one executable {method_name} declaration")

    create_declaration_pattern = r"\bpublic\s+static\s+[\w.<>?]+\s+create\s*\("
    if len(re.findall(create_declaration_pattern, searchable)) != 1:
        raise AssertionError("expected exactly one public static create method")
    create_body = java_method_body(searchable, "create")

    def unique_if_body(container: str, condition: str, label: str) -> str:
        matches = list(re.finditer(rf"\bif\s*\(\s*{condition}\s*\)\s*\{{", container))
        if len(matches) != 1:
            raise AssertionError(f"expected one {label} branch in public static create")
        opening = container.find("{", matches[0].start())
        closing = matching_java_delimiter(container, opening, "{", "}")
        return container[opening + 1 : closing]

    chestplate_body = unique_if_body(
        create_body,
        r"type\s*==\s*ArmorItem\.Type\.CHESTPLATE",
        "CHESTPLATE",
    )
    void_body = unique_if_body(
        chestplate_body,
        r"path\s*==\s*TruePathArmorItem\.Path\.VOID",
        "Path.VOID chestplate",
    )
    direct_call = f"{method_name}(root);"
    chestplate_units = [normalize_java(unit) for unit in java_top_level_units(chestplate_body)]
    expected_chestplate_units = [
        normalize_java(
            f"if (path == TruePathArmorItem.Path.VOID) {{ {direct_call} }}"
        ),
        normalize_java(
            "else if (path == TruePathArmorItem.Path.CELESTIAL) { addCelestialChestDetails(root); }"
        ),
        normalize_java("else { addLivingChestDetails(root); }"),
    ]
    if chestplate_units != expected_chestplate_units:
        raise AssertionError(
            f"{method_name} must be the direct Path.VOID chestplate branch before the explicit family branches"
        )
    if [normalize_java(unit) for unit in java_top_level_units(void_body)] != [direct_call]:
        raise AssertionError(f"{method_name} must be a direct top-level Path.VOID call")

    invocation_pattern = rf"\b{method_name}\s*\("
    if len(re.findall(invocation_pattern, searchable)) != 2:
        raise AssertionError(f"expected exactly one executable {method_name} declaration and call")
    call_pattern = rf"(?<![\w.$]){method_name}\s*\(\s*root\s*\)\s*;"
    if len(re.findall(call_pattern, searchable)) != 1:
        raise AssertionError(f"expected exactly one executable {method_name} call")


class ContractHelperTests(unittest.TestCase):
    def test_worn_box_crystal_palette_rejects_all_core_island(self):
        # Fixed geometry of the former True-Void crystals: these tests only exercise the UV helpers.
        geometry = {
            "true_void_chest_crystal": (None, (82.0, 0.0), None, (2.30, 2.30, 0.82)),
            "true_void_back_crystal": (None, (116.0, 0.0), None, (1.80, 1.80, 0.72)),
            "true_void_right_shoulder_crystal": (None, (16.0, 16.0), None, (1.25, 1.60, 1.25)),
            "true_void_left_shoulder_crystal": (None, (40.0, 16.0), None, (1.25, 1.60, 1.25)),
        }
        generator_path = REPO_ROOT / "tools/armor_graphics/build_true_void_chestplate_assets.py"
        spec = importlib.util.spec_from_file_location("true_void_chestplate_assets_for_core_only_test", generator_path)
        self.assertIsNotNone(spec)
        self.assertIsNotNone(spec.loader)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        uv, dimensions = geometry["true_void_chest_crystal"][1], geometry["true_void_chest_crystal"][3]
        image = Image.new("RGBA", (128, 64), module.VOID_BLACK)
        for point in worn_box_uv_sampled_pixels(uv, dimensions):
            image.putpixel(point, module.VOID_CORE)
        with self.assertRaisesRegex(AssertionError, "VOID_GLOW"):
            assert_worn_box_crystal_palette(
                image, uv, dimensions, module.VOID_GLOW, module.VOID_CORE
            )

    def test_worn_box_uv_palette_counts_ignore_off_island_decoys(self):
        # Fixed geometry of the former True-Void crystals: these tests only exercise the UV helpers.
        geometry = {
            "true_void_chest_crystal": (None, (82.0, 0.0), None, (2.30, 2.30, 0.82)),
            "true_void_back_crystal": (None, (116.0, 0.0), None, (1.80, 1.80, 0.72)),
            "true_void_right_shoulder_crystal": (None, (16.0, 16.0), None, (1.25, 1.60, 1.25)),
            "true_void_left_shoulder_crystal": (None, (40.0, 16.0), None, (1.25, 1.60, 1.25)),
        }
        generator_path = REPO_ROOT / "tools/armor_graphics/build_true_void_chestplate_assets.py"
        spec = importlib.util.spec_from_file_location("true_void_chestplate_assets_for_uv_test", generator_path)
        self.assertIsNotNone(spec)
        self.assertIsNotNone(spec.loader)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        decoys = {
            "true_void_chest_crystal": (87, 4),
            "true_void_back_crystal": (121, 4),
            "true_void_right_shoulder_crystal": (18, 19),
            "true_void_left_shoulder_crystal": (42, 19),
        }
        for name, decoy in decoys.items():
            with self.subTest(part=name, decoy=decoy):
                uv, dimensions = geometry[name][1], geometry[name][3]
                self.assertNotIn(decoy, worn_box_uv_sampled_pixels(uv, dimensions))
                image = Image.new("RGBA", (128, 64), module.VOID_BLACK)
                image.putpixel(decoy, module.VOID_CORE)
                counts = worn_box_uv_palette_counts(
                    image, uv, dimensions, {module.VOID_GLOW, module.VOID_CORE}
                )
                self.assertEqual({module.VOID_GLOW: 0, module.VOID_CORE: 0}, counts)

    def test_display_rotation_matches_forge_z_then_y_then_x_point_order(self):
        rotated = rotate_point((1.0, 0.0, 0.0), [90.0, 90.0, 0.0])
        for actual, expected in zip(rotated, (0.0, 1.0, 0.0)):
            self.assertAlmostEqual(expected, actual, places=7)

    def test_raw_item_model_contract_rejects_identity_and_inheritance_mutations(self):
        valid = {
            "parent": "usless_mobs:item/template/armor_icon",
            "textures": {"layer0": "usless_mobs:item/true_void_chestplate"},
        }
        assert_raw_item_model_contract("true_void_chestplate", valid)
        mutations = (
            {**valid, "textures": {"layer0": "usless_mobs:item/common_armor"}},
            {**valid, "parent": "usless_mobs:item/template/armor_chestplate_3d"},
            {**valid, "elements": [{"from": [0, 0, 0], "to": [16, 16, 16]}]},
        )
        for model in mutations:
            with self.subTest(model=model), self.assertRaises(AssertionError):
                assert_raw_item_model_contract("true_void_chestplate", model)

    def test_texture_aliases_resolve_to_the_final_resource_location(self):
        textures = {"main": "#material", "material": "usless_mobs:item/armor/example"}
        self.assertEqual("usless_mobs:item/armor/example", resolve_texture_binding(textures, "main"))

    def test_texture_alias_cycles_are_rejected(self):
        with self.assertRaisesRegex(AssertionError, "cycle"):
            resolve_texture_binding({"main": "#material", "material": "#main"}, "main")

    def test_missing_texture_aliases_are_rejected(self):
        with self.assertRaisesRegex(AssertionError, "missing"):
            resolve_texture_binding({"main": "#material"}, "main")

    def test_corrupt_or_truncated_png_is_rejected(self):
        fixtures = {
            "corrupt": b"not a png",
            "truncated": b"\x89PNG\r\n\x1a\n" + b"\x00\x00\x00\rIHDR" + struct.pack(">II", 128, 64),
        }
        with tempfile.TemporaryDirectory() as directory:
            for name, contents in fixtures.items():
                with self.subTest(name=name):
                    path = Path(directory) / f"{name}.png"
                    path.write_bytes(contents)
                    with self.assertRaisesRegex(AssertionError, "invalid PNG"):
                        png_dimensions(path)

    def test_java_wiring_fragments_in_comments_or_other_methods_are_rejected(self):
        expected = 'return "usless_mobs:textures/models/armor/example.png";'
        for decoy in (
            f"// String getArmorTexture() {{ {expected} }}",
            f"/* String getArmorTexture() {{ {expected} }} */",
            f"String unrelated() {{ {expected} }}",
        ):
            with self.subTest(decoy=decoy):
                source = f'''class Example {{
                    {decoy}
                    String getArmorTexture() {{ return "wrong"; }}
                }}'''
                with self.assertRaisesRegex(AssertionError, "getArmorTexture"):
                    assert_java_method_contains(source, "getArmorTexture", expected)

    def test_worn_cuboid_parser_names_parts_and_rejects_invalid_or_unpaired_geometry(self):
        valid = '''class Example {
            void build(PartDefinition root) {
                root.addOrReplaceChild("named_part",
                    CubeListBuilder.create().texOffs(1, 2)
                        .addBox(0.0F, 0.0F, 0.0F, 3.0F, 4.0F, 5.0F, new CubeDeformation(0.0F)),
                    PartPose.ZERO);
            }
        }'''
        expected = [("named_part", 1.0, 2.0, (3.0, 4.0, 5.0))]
        self.assertEqual(expected, worn_model_cuboids(valid))
        diagnostic = valid.replace(
            "void build(PartDefinition root)",
            'String diagnostic = "texOffs(99, 99).addBox(0, 0, 0, 1, 1, 1)";\n            void build(PartDefinition root)',
        )
        self.assertEqual(expected, worn_model_cuboids(diagnostic))
        mutations = (
            valid.replace("3.0F", "true", 1),
            valid.replace(".addBox", ".mirror()"),
            valid.replace("texOffs(1, 2)", "texOffs(1, Float.NaN)"),
        )
        for mutation in mutations:
            with self.subTest(mutation=mutation), self.assertRaisesRegex(AssertionError, "named_part|parsed"):
                worn_model_cuboids(mutation)

    def test_worn_child_owner_parser_ignores_decoys_and_rejects_duplicates(self):
        valid = '''class Example {
            void build(PartDefinition root) {
                // root.getChild("wrong").addOrReplaceChild("comment", factory(), PartPose.ZERO);
                String decoy = "root.getChild(\\\"wrong\\\").addOrReplaceChild(\\\"literal\\\", x, y)";
                root.getChild("body").addOrReplaceChild("plate", factory(), PartPose.ZERO);
            }
        }'''
        self.assertEqual({"plate": "body"}, worn_model_child_owners(valid))
        duplicate = valid.replace(
            "root.getChild(\"body\").addOrReplaceChild(\"plate\", factory(), PartPose.ZERO);",
            '''root.getChild("body").addOrReplaceChild("plate", factory(), PartPose.ZERO);
                root.getChild("left_arm").addOrReplaceChild("plate", factory(), PartPose.ZERO);''',
        )
        with self.assertRaisesRegex(AssertionError, "duplicate worn child plate"):
            worn_model_child_owners(duplicate)

    def test_worn_method_geometry_parser_is_method_scoped_and_ignores_non_code_decoys(self):
        valid = '''class Example {
            // private static void build(PartDefinition root) { root.getChild("wrong").addOrReplaceChild("comment", x, y); }
            String decoy = "private static void build(PartDefinition root) { root.getChild(\\\"wrong\\\").addOrReplaceChild(\\\"literal\\\", x, y); }";
            private static void unrelated(PartDefinition root) {
                root.getChild("wrong").addOrReplaceChild("legacy",
                    CubeListBuilder.create().texOffs(99, 99)
                        .addBox(9, 9, 9, 9, 9, 9, new CubeDeformation(9)),
                    PartPose.ZERO);
            }
            private static void build(PartDefinition root) {
                // root.getChild("wrong").addOrReplaceChild("comment_inside", x, y);
                String inside = "root.getChild(\\\"wrong\\\").addOrReplaceChild(\\\"literal_inside\\\", x, y)";
                root.getChild("body").addOrReplaceChild("plate",
                    CubeListBuilder.create().texOffs(1, 2)
                        .addBox(-1.0F, -2.0F, -3.0F, 4.0F, 5.0F, 6.0F, new CubeDeformation(0.04F)),
                    PartPose.offsetAndRotation(7.0F, 8.0F, 9.0F, 0.1F, 0.2F, 0.3F));
            }
        }'''
        expected = {
            "plate": (
                "body",
                (1.0, 2.0),
                (-1.0, -2.0, -3.0),
                (4.0, 5.0, 6.0),
                0.04,
                "offsetAndRotation",
                (7.0, 8.0, 9.0),
                (0.1, 0.2, 0.3),
            )
        }
        self.assertEqual(expected, worn_method_geometry(valid, "build"))

        mutations = (
            valid.replace('root.getChild("body")', 'body'),
            valid.replace("PartPose.offsetAndRotation", "PartPose.offset"),
            valid.replace("new CubeDeformation(0.04F)", "CubeDeformation.NONE"),
        )
        for mutation in mutations:
            with self.subTest(mutation=mutation), self.assertRaises(AssertionError):
                worn_method_geometry(mutation, "build")

    def test_balance_crown_points_sit_on_the_band(self):
        source = (REPO_ROOT / "src/main/java/com/Momik/usless_mobs/client/WornTruePathArmorModel.java").read_text(
            encoding="utf-8"
        )
        geometry = worn_method_geometry(source, "addBalancedCrown")
        band = geometry["crown_band"]
        band_top = band[2][1] - band[4]
        for name, part in geometry.items():
            with self.subTest(part=name):
                self.assertEqual("head", part[0])
                self.assertEqual("ZERO", part[5])
                if name.startswith("crown_point") and not name.endswith("_tip"):
                    bottom = part[2][1] + part[3][1]
                    self.assertGreater(bottom, band_top, f"{name} must overlap the band, not float above it")

    def test_void_crystal_knight_routing_rejects_comment_literal_and_unrelated_decoys(self):
        valid = '''class Example {
            public static Example create(Path path, ArmorItem.Type type) {
                PartDefinition root = mesh.getRoot();
                if (type == ArmorItem.Type.CHESTPLATE) {
                    if (path == TruePathArmorItem.Path.VOID) {
                        addVoidCrystalKnightDetails(root);
                    } else if (path == TruePathArmorItem.Path.CELESTIAL) {
                        addCelestialChestDetails(root);
                    } else {
                        addLivingChestDetails(root);
                    }
                }
                return new Example();
            }

            private static void addVoidCrystalKnightDetails(PartDefinition root) {}
        }'''
        assert_void_crystal_knight_routing_contract(valid)
        text_block_decoy = valid.replace(
            "PartDefinition root = mesh.getRoot();",
            'String decoy = """\n'
            "                    // addVoidCrystalKnightDetails(root);\n"
            "                    /* private static void addVoidCrystalKnightDetails(PartDefinition root) {} */\n"
            "                    builder.addVoidCrystalKnightDetails(root);\n"
            '                    """;\n'
            "                PartDefinition root = mesh.getRoot();",
        )
        assert_void_crystal_knight_routing_contract(text_block_decoy)
        mutations = (
            valid.replace(
                "private static void addVoidCrystalKnightDetails(PartDefinition root) {}",
                "// private static void addVoidCrystalKnightDetails(PartDefinition root) {}",
            ),
            valid.replace(
                "addVoidCrystalKnightDetails(root);",
                "// addVoidCrystalKnightDetails(root);",
                1,
            ),
            valid.replace(
                "private static void addVoidCrystalKnightDetails(PartDefinition root) {}",
                'String declarationDecoy = "private static void addVoidCrystalKnightDetails(PartDefinition root) {}";',
            ),
            valid.replace(
                "addVoidCrystalKnightDetails(root);",
                'String callDecoy = "addVoidCrystalKnightDetails(root);";',
                1,
            ),
            valid.replace(
                "addVoidCrystalKnightDetails(root);",
                "helper.addVoidCrystalKnightDetails(root);",
                1,
            ),
            valid.replace(
                "addVoidCrystalKnightDetails(root);",
                "new Helper().addVoidCrystalKnightDetails(root);",
                1,
            ),
            valid.replace(
                "addVoidCrystalKnightDetails(root);",
                "if (false) { addVoidCrystalKnightDetails(root); }",
                1,
            ),
            valid.replace(
                "addVoidCrystalKnightDetails(root);",
                "if (enabled) { addVoidCrystalKnightDetails(root); }",
                1,
            ),
            valid.replace("addVoidCrystalKnightDetails(root);", "", 1).replace(
                "private static void addVoidCrystalKnightDetails(PartDefinition root) {}",
                "void unrelated(PartDefinition root) { addVoidCrystalKnightDetails(root); }\n"
                "            private static void addVoidCrystalKnightDetails(PartDefinition root) {}",
            ),
            valid.replace("addVoidCrystalKnightDetails(root);", "", 1).replace(
                "private static void addVoidCrystalKnightDetails(PartDefinition root) {}",
                'String textBlockDecoy = """\n'
                "                // addVoidCrystalKnightDetails(root);\n"
                "                /* private static void addVoidCrystalKnightDetails(PartDefinition root) {} */\n"
                '                builder.addVoidCrystalKnightDetails(root);\n'
                '                """;',
            ),
        )
        for mutation in mutations:
            with self.subTest(mutation=mutation), self.assertRaisesRegex(
                AssertionError, "addVoidCrystalKnightDetails"
            ):
                assert_void_crystal_knight_routing_contract(mutation)

    def test_show_for_type_contract_ignores_comments_and_dead_methods(self):
        valid_method = '''static void showForType(HumanoidModel<?> model, ArmorItem.Type type) {
            model.setAllVisible(false);
            switch (type) {
                case HELMET -> { model.head.visible = true; model.hat.visible = true; }
                case CHESTPLATE -> { model.body.visible = true; model.rightArm.visible = true; model.leftArm.visible = true; }
                case LEGGINGS -> { model.body.visible = true; model.rightLeg.visible = true; model.leftLeg.visible = true; }
                case BOOTS -> { model.rightLeg.visible = true; model.leftLeg.visible = true; }
            }
        }'''
        assert_show_for_type_contract(f"class Example {{ {valid_method} }}")
        bad_method = valid_method.replace("model.leftLeg.visible = true;", "", 1)
        dead_method = valid_method.replace("showForType", "deadMethod", 1)
        for decoy in (
            f"// {valid_method}",
            f"/* {valid_method} */",
            dead_method,
        ):
            with self.subTest(decoy=decoy), self.assertRaisesRegex(AssertionError, "showForType"):
                assert_show_for_type_contract(f"class Example {{ {decoy} {bad_method} }}")
        mutations = (
            valid_method.replace(
                "            }\n        }",
                "            }\n            model.setAllVisible(true);\n        }",
            ),
            valid_method.replace(
                "case HELMET -> { model.head.visible = true;",
                "case HELMET -> { model.setAllVisible(true); model.head.visible = true;",
            ),
        )
        for mutation in mutations:
            with self.subTest(mutation=mutation), self.assertRaisesRegex(AssertionError, "showForType"):
                assert_show_for_type_contract(f"class Example {{ {mutation} }}")

    def test_custom_armor_model_contract_rejects_comment_dead_method_and_order_mutations(self):
        factory = "model = WornTruePathArmorModel.create(path, getType());"
        valid_method = f'''HumanoidModel<?> getHumanoidArmorModel(LivingEntity entity, ItemStack stack,
                EquipmentSlot slot, HumanoidModel<?> original) {{
            if (slot != getType().getSlot()) {{ return original; }}
            if (model == null) {{ {factory} }}
            ((HumanoidModel) original).copyPropertiesTo((HumanoidModel) model);
            WornTruePathArmorModel.showForType(model, getType());
            return model;
        }}'''
        assert_custom_armor_model_contract(f"class Example {{ {valid_method} }}", factory)
        bad_method = valid_method.replace("if (slot != getType().getSlot()) { return original; }", "")
        dead_method = valid_method.replace("getHumanoidArmorModel", "deadMethod", 1)
        for decoy in (
            f"// {valid_method}",
            f"/* {valid_method} */",
            dead_method,
        ):
            with self.subTest(decoy=decoy), self.assertRaisesRegex(AssertionError, "getHumanoidArmorModel"):
                assert_custom_armor_model_contract(f"class Example {{ {decoy} {bad_method} }}", factory)
        reversed_pose = valid_method.replace(
            "((HumanoidModel) original).copyPropertiesTo((HumanoidModel) model);\n            WornTruePathArmorModel.showForType(model, getType());",
            "WornTruePathArmorModel.showForType(model, getType());\n            ((HumanoidModel) original).copyPropertiesTo((HumanoidModel) model);",
        )
        with self.assertRaisesRegex(AssertionError, "create, pose, select"):
            assert_custom_armor_model_contract(f"class Example {{ {reversed_pose} }}", factory)
        reassigned_model = valid_method.replace(
            "if (slot != getType().getSlot()) { return original; }",
            "if (slot != getType().getSlot()) { return original; } model = (HumanoidModel) original;",
        )
        with self.assertRaisesRegex(AssertionError, "getHumanoidArmorModel"):
            assert_custom_armor_model_contract(f"class Example {{ {reassigned_model} }}", factory)
        unreachable_pose = valid_method.replace(
            "((HumanoidModel) original).copyPropertiesTo((HumanoidModel) model);\n            WornTruePathArmorModel.showForType(model, getType());",
            "if (false) { ((HumanoidModel) original).copyPropertiesTo((HumanoidModel) model);\n"
            "                WornTruePathArmorModel.showForType(model, getType()); }",
        )
        with self.assertRaisesRegex(AssertionError, "getHumanoidArmorModel"):
            assert_custom_armor_model_contract(f"class Example {{ {unreachable_pose} }}", factory)

    def test_true_path_texture_contract_rejects_overbroad_routing(self):
        valid_method = '''String getArmorTexture() {
            String layer = getType() == Type.LEGGINGS ? "_layer_2.png" : "_layer_1.png";
            if (path == Path.VOID && getType() == Type.CHESTPLATE) {
                return Usless_mobs.MODID + ":textures/models/armor/true_void_chestplate_layer_1.png";
            }
            return Usless_mobs.MODID + ":textures/models/armor/" + path.key + layer;
        }'''
        assert_true_path_texture_contract(f"class Example {{ {valid_method} }}")
        for mutation in (
            valid_method.replace("path == Path.VOID && getType() == Type.CHESTPLATE", "path == Path.VOID"),
            valid_method.replace("true_void_chestplate_layer_1.png", "true_void_layer_1.png"),
            valid_method.replace("path.key + layer", '"true_void_chestplate_layer_1.png"'),
        ):
            with self.subTest(mutation=mutation), self.assertRaisesRegex(AssertionError, "dedicated atlas"):
                assert_true_path_texture_contract(f"class Example {{ {mutation} }}")


def icon_image(item_id: str) -> Image.Image:
    path = resource_path(f"{NAMESPACE}:item/{ICON_TEXTURES[item_id]}", "textures", ".png")
    with Image.open(path) as image:
        image.load()
        return image.convert("RGBA")


class ArmorItemModelContract(unittest.TestCase):
    """Armor icons are flat vanilla-style item/generated sprites (items pass 30.11.2026)."""

    def test_all_expected_item_models_resolve(self):
        self.assertEqual(21, len(ICON_TEXTURES))
        template = resource_path(ICON_TEMPLATE, "models", ".json")
        with template.open(encoding="utf-8") as stream:
            self.assertEqual({"parent": "minecraft:item/generated"}, json.load(stream))
        for item_id in ICON_TEXTURES:
            with self.subTest(item=item_id):
                path = resource_path(f"{NAMESPACE}:item/{item_id}", "models", ".json")
                with path.open(encoding="utf-8") as stream:
                    assert_raw_item_model_contract(item_id, json.load(stream))

    def test_icons_are_vanilla_sized_binary_alpha_pixel_art(self):
        for item_id in ICON_TEXTURES:
            with self.subTest(item=item_id):
                image = icon_image(item_id)
                self.assertEqual((16, 16), image.size)
                pixels = list(image.getdata())
                self.assertTrue(all(pixel[3] in (0, 255) for pixel in pixels), "no soft alpha")
                opaque = {pixel for pixel in pixels if pixel[3]}
                self.assertGreaterEqual(len(opaque), 5, "needs a shaded material")
                self.assertLessEqual(len(opaque), 24, "limited per-set palette")
                self.assertGreater(sum(1 for pixel in pixels if pixel[3]), 40)

    def test_leggings_and_boots_show_two_separated_legs(self):
        for item_id in [i for i in ICON_TEXTURES if i.endswith(("_leggings", "_boots"))]:
            with self.subTest(item=item_id):
                image = icon_image(item_id)
                for x in (7, 8):
                    self.assertTrue(
                        all(image.getpixel((x, y))[3] == 0 for y in range(9, 12)),
                        f"{item_id} needs a visible gap between the legs",
                    )


class WornArmorContract(unittest.TestCase):
    LAYERS = tuple(
        f"{set_name}_layer_{layer}"
        for set_name in ("true_void", "true_celestial", "true_living", "true_balance")
        for layer in (1, 2)
    ) + ("true_void_chestplate_layer_1",)

    def test_worn_textures_are_png_256_by_128(self):
        for layer in self.LAYERS:
            with self.subTest(layer=layer):
                path = resource_path(f"{NAMESPACE}:models/armor/{layer}", "textures", ".png")
                # Alpha 1: painted at density 2 (512 x 256) on the 256 x 128 UV atlas, like the boss textures
                w, h = png_dimensions(path)
                self.assertIn((w, h), ((256, 128), (512, 256)), f"{path} must be the 256x128 worn atlas or its HD x2")

    def test_vanilla_layout_layers_are_64_by_32_binary_alpha(self):
        for layer in VANILLA_LAYOUT_LAYERS:
            with self.subTest(layer=layer):
                path = resource_path(f"{NAMESPACE}:models/armor/{layer}", "textures", ".png")
                with Image.open(path) as image:
                    image.load()
                    self.assertEqual("RGBA", image.mode)
                    self.assertIn(image.size, ((64, 32), (128, 64)))   # vanilla layout, HD x2 since Alpha 1
                    pixels = list(image.getdata())
                self.assertTrue(all(pixel[3] in (0, 255) for pixel in pixels))
                self.assertLessEqual(len({pixel for pixel in pixels if pixel[3]}), 24 if image.size == (64, 32) else 128)
                self.assertGreater(sum(1 for pixel in pixels if pixel[3]), 60)
        item_dir = REPO_ROOT / "src/main/java/com/Momik/usless_mobs/item"
        for filename, layer in (
            ("LivingCrystalHelmetItem.java", "living_crystal_layer_1"),
            ("VoidCrystalHelmetItem.java", "void_crystal_layer_1"),
            ("LivingRootBootsItem.java", "living_root_layer_1"),
            ("SlimeReactorChestplateItem.java", "schleimreaktor_layer_1"),
        ):
            with self.subTest(java=filename):
                assert_java_method_contains(
                    (item_dir / filename).read_text(encoding="utf-8"),
                    "getArmorTexture",
                    f'return Usless_mobs.MODID + ":textures/models/armor/{layer}.png";',
                )

    def test_authored_armor_pixel_art_matches_generator(self):
        generator_path = REPO_ROOT / "tools/armor_graphics/build_armor_pixel_art.py"
        spec = importlib.util.spec_from_file_location("build_armor_pixel_art", generator_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        hd_spec = importlib.util.spec_from_file_location("build_hd_extras", REPO_ROOT / "tools/armor_graphics/build_hd_extras.py")
        hd = importlib.util.module_from_spec(hd_spec)
        hd_spec.loader.exec_module(hd)
        hd_layers = hd.build()   # Alpha 1: the worn layers are installed at density 2 from the 1x authored art
        for relative_path, expected in module.build_all().items():
            if "/models/armor/" in relative_path:
                expected = hd_layers["textures/models/armor/" + relative_path.rsplit("/", 1)[1]]
            with self.subTest(path=relative_path), Image.open(REPO_ROOT / relative_path) as committed:
                committed.load()
                self.assertEqual(expected.convert("RGBA").tobytes(), committed.convert("RGBA").tobytes())

    def test_worn_java_cuboids_fit_the_declared_256_by_128_atlas(self):
        # 01.12.2026: the redesigned sets (seraph wings, tree canopy, bat wings, scales) need a 256 x 128 atlas.
        path = REPO_ROOT / "src/main/java/com/Momik/usless_mobs/client/WornTruePathArmorModel.java"
        source = path.read_text(encoding="utf-8")
        sizes = set(re.findall(r"LayerDefinition\.create\(mesh, (\d+), (\d+)\)", source))
        self.assertEqual({("256", "128")}, sizes, "every worn model must declare the same 256 x 128 atlas")
        cuboids = worn_model_cuboids(source)
        self.assertGreaterEqual(len(cuboids), 100, "worn model parsing must be non-vacuous")
        names = {part for part, _, _, _ in cuboids}
        self.assertTrue({"void_helm", "balance_breastplate", "crown_band", "living_sabaton_left"} <= names)
        for part, u, v, dimensions in cuboids:
            with self.subTest(part=part, u=u, v=v, dimensions=dimensions):
                width, height, depth = dimensions
                self.assertTrue(all(dimension > 0.0 for dimension in dimensions), f"{part} must have positive finite dimensions")
                self.assertTrue(all(float(dimension).is_integer() for dimension in dimensions), f"{part} whole-texel faces")
                self.assertGreaterEqual(u, 0.0, f"{part} texture U")
                self.assertGreaterEqual(v, 0.0, f"{part} texture V")
                self.assertLessEqual(u + 2.0 * (width + depth), 256.0, f"{part} cuboid UV width exceeds the atlas")
                self.assertLessEqual(v + depth + height, 128.0, f"{part} cuboid UV height exceeds the atlas")

    def test_generated_worn_model_and_atlases_are_current_and_consistent(self):
        """Java cubes and painted atlas areas come from one spec (build_true_path_worn.py)."""
        generator_path = REPO_ROOT / "tools/armor_graphics/build_true_path_worn.py"
        spec = importlib.util.spec_from_file_location("true_path_worn", generator_path)
        module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = module  # dataclasses resolve their module while the file executes
        spec.loader.exec_module(module)
        build = module.build()
        java = (REPO_ROOT / "src/main/java/com/Momik/usless_mobs/client/WornTruePathArmorModel.java").read_text(
            encoding="utf-8"
        )
        self.assertEqual(module.java_source(build), java, "rerun tools/armor_graphics/build_true_path_worn.py")
        for name, expected in build.textures.items():
            with self.subTest(texture=name):
                with Image.open(module.ARMOR_DIR / name) as committed:
                    actual = committed.convert("RGBA")
                self.assertEqual(expected.tobytes(), actual.tobytes(), f"{name} is stale")
                pixels = list(actual.getdata())
                self.assertTrue(all(pixel[3] in (0, 255) for pixel in pixels), "no soft alpha")
                self.assertLessEqual(len({pixel for pixel in pixels if pixel[3]}), module.MAX_COLOURS, "limited palette")
                # The uninflated vanilla humanoid cubes sample the 64 x 32 corner: it must stay empty.
                k = actual.width // 256
                self.assertFalse(any(actual.getpixel((x, y))[3] for y in range(32 * k) for x in range(64 * k)))
        owners = {"HELMET": {"head"}, "CROWN": {"head"}, "CHESTPLATE": {"body", "right_arm", "left_arm"},
                  "LEGGINGS": {"body", "right_leg", "left_leg"}, "BOOTS": {"right_leg", "left_leg"}}
        for set_name, slots in build.slots.items():
            for layer in (1, 2):
                cubes = [c for slot, cs in slots.items() if module.LAYER_OF_SLOT[slot] == layer for c in cs]
                with Image.open(module.ARMOR_DIR / f"true_{set_name}_layer_{layer}.png") as source:
                    atlas = source.convert("RGBA")
                if atlas.width != 256:   # HD (density 2): check coverage on the 256 x 128 UV grid
                    atlas = atlas.resize((256, 128), Image.NEAREST)
                claimed = {}
                for cube in cubes:
                    with self.subTest(set=set_name, part=cube.name):
                        for face, (x, y, w, h) in module.face_rects(*cube.tex, *cube.dims).items():
                            texels = [atlas.getpixel((x + i, y + j))[3] for j in range(h) for i in range(w)]
                            if face not in ("up", "down"):
                                self.assertGreaterEqual(sum(1 for a in texels if a) * 2, len(texels),
                                                        f"{cube.name} {face} points at an empty atlas area")
                            for j in range(h):
                                for i in range(w):
                                    owner = claimed.setdefault((x + i, y + j), cube.key)
                                    self.assertEqual(cube.key, owner, f"{cube.name} overlaps {owner} in the atlas")
            for slot, cubes in slots.items():
                with self.subTest(set=set_name, slot=slot):
                    self.assertTrue({cube.bone for cube in cubes} <= owners[slot])

    def test_true_void_chestplate_worn_atlas_matches_the_true_void_set(self):
        directory = REPO_ROOT / "src/main/resources/assets/usless_mobs/textures/models/armor"
        with Image.open(directory / "true_void_chestplate_layer_1.png") as chest, \
                Image.open(directory / "true_void_layer_1.png") as layer:
            self.assertEqual(layer.convert("RGBA").tobytes(), chest.convert("RGBA").tobytes())

    def test_worn_java_slot_visibility_mapping_is_exact(self):
        path = REPO_ROOT / "src/main/java/com/Momik/usless_mobs/client/WornTruePathArmorModel.java"
        assert_show_for_type_contract(path.read_text(encoding="utf-8"))

    def test_custom_worn_models_are_slot_guarded_and_copy_the_original_pose(self):
        contracts = {
            "TruePathArmorItem.java": "model = WornTruePathArmorModel.create(path, getType());",
            "ArmorOfBalanceItem.java": "model = WornTruePathArmorModel.createBalanced(getType());",
        }
        for filename, factory_call in contracts.items():
            with self.subTest(item=filename):
                path = REPO_ROOT / "src/main/java/com/Momik/usless_mobs/item" / filename
                assert_custom_armor_model_contract(path.read_text(encoding="utf-8"), factory_call)

    def test_java_items_select_the_correct_worn_layer(self):
        true_path = (REPO_ROOT / "src/main/java/com/Momik/usless_mobs/item/TruePathArmorItem.java").read_text(encoding="utf-8")
        balance = (REPO_ROOT / "src/main/java/com/Momik/usless_mobs/item/ArmorOfBalanceItem.java").read_text(encoding="utf-8")
        corrupted = (REPO_ROOT / "src/main/mobs/endermite/java/net/mysith/silverfish/CorruptedCrystalLeggingsItem.java").read_text(encoding="utf-8")
        leggings_only = 'getType() == Type.LEGGINGS ? "_layer_2.png" : "_layer_1.png"'
        assert_true_path_texture_contract(true_path)
        assert_java_method_contains(
            balance,
            "getArmorTexture",
            leggings_only,
            'return Usless_mobs.MODID + ":textures/models/armor/true_balance" + layer;',
        )
        assert_java_method_contains(
            corrupted,
            "getArmorTexture",
            'return "usless_mobs:textures/models/armor/corrupted_crystal_layer_2.png";',
        )


class VisualBaselineContract(unittest.TestCase):
    @unittest.skip("captured in dedicated UI task")
    def test_before_images_exist_and_are_real_window_captures(self):
        review = REPO_ROOT / "Modelle/Exports/armor_graphics_review"
        dimensions = []
        for filename in BASELINES:
            with self.subTest(filename=filename):
                path = review / filename
                self.assertTrue(path.is_file(), f"missing deterministic baseline {path}")
                width, height = png_dimensions(path)
                self.assertGreaterEqual(width, 800)
                self.assertGreaterEqual(height, 480)
                dimensions.append((width, height))
        self.assertEqual(1, len(set(dimensions)), "all baseline captures must use one window size")


class TripoWornArmorContract(unittest.TestCase):
    DETAIL_METHODS = {
        "addVoidHelmetDetails": ("head", 6),
        "addCelestialHelmetDetails": ("head", 6),
        "addLivingHelmetDetails": ("head", 6),
        "addVoidLegDetails": ("right_leg", 6),
        "addCelestialLegDetails": ("right_leg", 6),
        "addLivingLegDetails": ("right_leg", 6),
        "addVoidBootDetails": ("right_leg", 6),
        "addCelestialBootDetails": ("right_leg", 6),
        "addLivingBootDetails": ("right_leg", 6),
        "addCelestialChestDetails": ("body", 8),
        "addLivingChestDetails": ("body", 8),
    }

    def test_every_path_slot_has_nontrivial_bone_owned_detail_geometry(self):
        source_path = REPO_ROOT / "src/main/java/com/Momik/usless_mobs/client/WornTruePathArmorModel.java"
        source = source_path.read_text(encoding="utf-8")
        for method, (primary_owner, minimum) in self.DETAIL_METHODS.items():
            with self.subTest(method=method):
                geometry = worn_method_geometry(source, method)
                self.assertGreaterEqual(len(geometry), minimum, f"{method} needs Tripo-level detail")
                owners = {entry[0] for entry in geometry.values()}
                if "Chest" in method:
                    self.assertTrue(owners <= {"body", "right_arm", "left_arm"})
                    self.assertIn(primary_owner, owners)
                    self.assertTrue({"right_arm", "left_arm"} <= owners)
                elif "Helmet" in method:
                    self.assertEqual({"head"}, owners)
                elif "Leg" in method:  # leggings also own the belt on the body bone
                    self.assertTrue({"right_leg", "left_leg"} <= owners <= {"body", "right_leg", "left_leg"})
                else:
                    self.assertEqual({"right_leg", "left_leg"}, owners)

    def test_runtime_routes_each_family_and_slot_to_its_detail_method(self):
        source = (REPO_ROOT / "src/main/java/com/Momik/usless_mobs/client/WornTruePathArmorModel.java").read_text(
            encoding="utf-8"
        )
        required_calls = (
            "addVoidHelmetDetails(root);",
            "addCelestialHelmetDetails(root);",
            "addLivingHelmetDetails(root);",
            "addVoidCrystalKnightDetails(root);",
            "addCelestialChestDetails(root);",
            "addLivingChestDetails(root);",
            "addVoidLegDetails(root);",
            "addCelestialLegDetails(root);",
            "addLivingLegDetails(root);",
            "addVoidBootDetails(root);",
            "addCelestialBootDetails(root);",
            "addLivingBootDetails(root);",
        )
        for call in required_calls:
            self.assertEqual(1, mask_java_non_code(source).count(call), f"missing or duplicate route {call}")


if __name__ == "__main__":
    unittest.main()
