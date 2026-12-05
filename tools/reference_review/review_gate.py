"""Small, read-only evidence gate for reference-model review manifests."""

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path


_SHA256 = re.compile(r"^[0-9a-fA-F]{64}$")
_STATUSES = {"reviewed", "needs-change", "uncertain"}


def _required(mapping, key, context):
    if key not in mapping:
        raise ValueError(f"missing {context}.{key}")
    return mapping[key]


def _nonempty_string(value, context):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{context} must be a non-empty string")
    return value


def _unique_strings(value, context):
    if not isinstance(value, list) or not value or any(not isinstance(item, str) or not item.strip() for item in value):
        raise ValueError(f"{context} must be a non-empty list of strings")
    if len(set(value)) != len(value):
        raise ValueError(f"{context} contains duplicate IDs")
    return value


def _file_reference(value, manifest_dir, context):
    if not isinstance(value, dict):
        raise ValueError(f"{context} must be an object")
    path_value = _nonempty_string(_required(value, "path", context), f"{context}.path")
    digest = _nonempty_string(_required(value, "sha256", context), f"{context}.sha256")
    if not _SHA256.fullmatch(digest):
        raise ValueError(f"{context}.sha256 must be a SHA-256 hex digest")
    target = (manifest_dir / Path(path_value)).resolve()
    if not target.is_file():
        raise ValueError(f"{context}.path does not identify a file: {path_value}")
    actual = hashlib.sha256(target.read_bytes()).hexdigest()
    if actual.lower() != digest.lower():
        raise ValueError(f"{context}.sha256 does not match {path_value}")
    return target


def review_manifest(manifest, manifest_dir):
    """Validate a manifest and return an honest advance decision.

    ValueError means the input is invalid. A valid but incomplete review returns
    ``can_advance=False`` with concrete blockers.
    """
    if not isinstance(manifest, dict):
        raise ValueError("manifest must be an object")
    manifest_dir = Path(manifest_dir).resolve()
    _file_reference(_required(manifest, "asset", "manifest"), manifest_dir, "asset")

    required_views = _unique_strings(_required(manifest, "required_views", "manifest"), "required_views")
    views = _required(manifest, "views", "manifest")
    if not isinstance(views, list):
        raise ValueError("views must be a list")
    normalized_views = {}
    captures = {}
    repeated_captures = []
    for index, view in enumerate(views):
        context = f"views[{index}]"
        if not isinstance(view, dict):
            raise ValueError(f"{context} must be an object")
        view_id = _nonempty_string(_required(view, "id", context), f"{context}.id")
        if view_id in normalized_views:
            raise ValueError(f"views contains duplicate ID: {view_id}")
        _file_reference(_required(view, "reference", context), manifest_dir, f"{context}.reference")
        capture = _file_reference(_required(view, "candidate", context), manifest_dir, f"{context}.candidate")
        binding = _required(view, 'asset_sha256', context)
        if not isinstance(binding, str) or binding.lower() != manifest['asset']['sha256'].lower():
            raise ValueError(f'{context}.asset_sha256 does not identify the current asset')
        if capture in captures:
            repeated_captures.append(f"views '{captures[capture]}' and '{view_id}' reuse the same capture")
        captures[capture] = view_id
        for flag in ("camera_verified", "pose_verified"):
            value = _required(view, flag, context)
            if type(value) is not bool:
                raise ValueError(f"{context}.{flag} must be a boolean")
        normalized_views[view_id] = view

    required_regions = _unique_strings(_required(manifest, "required_regions", "manifest"), "required_regions")
    regions = _required(manifest, "regions", "manifest")
    if not isinstance(regions, list):
        raise ValueError("regions must be a list")
    normalized_regions = {}
    for index, region in enumerate(regions):
        context = f"regions[{index}]"
        if not isinstance(region, dict):
            raise ValueError(f"{context} must be an object")
        region_id = _nonempty_string(_required(region, "id", context), f"{context}.id")
        if region_id in normalized_regions:
            raise ValueError(f"regions contains duplicate ID: {region_id}")
        status = _required(region, "status", context)
        if not isinstance(status, str) or status not in _STATUSES:
            raise ValueError(f"{context}.status must be one of: {', '.join(sorted(_STATUSES))}")
        _nonempty_string(_required(region, "evidence", context), f"{context}.evidence")
        normalized_regions[region_id] = region

    objections = _required(manifest, "unresolved_user_objections", "manifest")
    if not isinstance(objections, list) or any(not isinstance(item, str) for item in objections):
        raise ValueError("unresolved_user_objections must be a list of strings")
    approved = _required(manifest, "user_form_approved", "manifest")
    if type(approved) is not bool:
        raise ValueError("user_form_approved must be a boolean")

    blockers = repeated_captures[:]
    for view_id in required_views:
        if view_id not in normalized_views:
            blockers.append(f"missing required view '{view_id}'")
    for view_id, view in normalized_views.items():
        if not view["camera_verified"]:
            blockers.append(f"view '{view_id}' camera is not verified")
        if not view["pose_verified"]:
            blockers.append(f"view '{view_id}' pose is not verified")
    for region_id in required_regions:
        if region_id not in normalized_regions:
            blockers.append(f"missing required region '{region_id}'")
    for region_id, region in normalized_regions.items():
        if region["status"] != "reviewed":
            blockers.append(f"region '{region_id}' status is {region['status']}")
    if objections:
        blockers.append("unresolved user objections remain")
    if not approved:
        blockers.append("explicit user form approval is missing")
    return {"can_advance": not blockers, "blockers": blockers, "guarantees_visual_correctness": False}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args(argv)
    try:
        manifest_path = args.manifest.resolve()
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        result = review_manifest(manifest, manifest_path.parent)
    except (OSError, json.JSONDecodeError, ValueError) as error:
        result = {"can_advance": False, "blockers": [str(error)], "guarantees_visual_correctness": False, "valid": False}
        print(json.dumps(result, ensure_ascii=False))
        return 2
    print(json.dumps(result, ensure_ascii=False))
    return 0 if result["can_advance"] else 3


if __name__ == "__main__":
    sys.exit(main())
