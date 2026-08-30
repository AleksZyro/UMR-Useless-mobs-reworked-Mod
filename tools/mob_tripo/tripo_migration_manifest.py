"""Validate provenance and promotion state for Tripo mob candidates."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Mapping


PROJECT_ROOT = Path(__file__).resolve().parents[2]
ALLOWED_STATUSES = {
    "not_started",
    "references_ready",
    "generated",
    "exported",
    "preflight_passed",
    "blockbench_passed",
    "client_passed",
    "active",
    "rejected",
}
REQUIRED_MOB_FIELDS = {
    "mob_id",
    "model_class",
    "status",
    "reference_images",
    "tripo_task_id",
    "export",
    "active_targets",
}


class ManifestError(ValueError):
    """Raised when a migration manifest cannot prove candidate provenance."""


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _validate_file(record: Mapping[str, Any], root: Path, label: str) -> None:
    relative = record.get("path")
    expected = record.get("sha256")
    if not isinstance(relative, str) or not relative:
        raise ManifestError(f"{label}.path must be a non-empty string")
    if not isinstance(expected, str) or len(expected) != 64:
        raise ManifestError(f"{label}.sha256 must be a SHA-256 digest")
    path = root / relative
    if not path.is_file():
        raise ManifestError(f"{label} does not exist: {relative}")
    if _sha256(path) != expected.lower():
        raise ManifestError(f"{label} SHA-256 does not match: {relative}")


def validate_manifest(document: Mapping[str, Any], project_root: Path = PROJECT_ROOT) -> None:
    if document.get("schema_version") != 1:
        raise ManifestError("schema_version must be 1")
    mobs = document.get("mobs")
    if not isinstance(mobs, list):
        raise ManifestError("mobs must be a list")

    root = Path(project_root)
    seen: set[str] = set()
    for index, entry in enumerate(mobs):
        if not isinstance(entry, Mapping):
            raise ManifestError(f"mobs[{index}] must be an object")
        missing = sorted(REQUIRED_MOB_FIELDS - entry.keys())
        if missing:
            raise ManifestError(f"mobs[{index}] missing required field: {missing[0]}")

        mob_id = entry["mob_id"]
        if not isinstance(mob_id, str) or not mob_id:
            raise ManifestError(f"mobs[{index}].mob_id must be a non-empty string")
        if mob_id in seen:
            raise ManifestError(f"duplicate mob_id: {mob_id}")
        seen.add(mob_id)

        if entry["status"] not in ALLOWED_STATUSES:
            raise ManifestError(f"{mob_id}.status is invalid: {entry['status']!r}")
        if not isinstance(entry["model_class"], str) or not entry["model_class"]:
            raise ManifestError(f"{mob_id}.model_class must be a non-empty string")
        if not isinstance(entry["active_targets"], list):
            raise ManifestError(f"{mob_id}.active_targets must be a list")

        references = entry["reference_images"]
        if not isinstance(references, list):
            raise ManifestError(f"{mob_id}.reference_images must be a list")
        for ref_index, reference in enumerate(references):
            if not isinstance(reference, Mapping):
                raise ManifestError(f"{mob_id}.reference_images[{ref_index}] must be an object")
            _validate_file(reference, root, f"{mob_id}.reference_images[{ref_index}]")

        export = entry["export"]
        if not isinstance(export, Mapping) or "path" not in export or "sha256" not in export:
            raise ManifestError(f"{mob_id}.export must contain path and sha256")
        has_export = export["path"] is not None or export["sha256"] is not None
        if has_export:
            _validate_file(export, root, f"{mob_id}.export")
        elif export["path"] is not None or export["sha256"] is not None:
            raise ManifestError(f"{mob_id}.export path and sha256 must both be null")

        needs_task = entry["status"] not in {"not_started", "references_ready"}
        if needs_task and (not isinstance(entry["tripo_task_id"], str) or not entry["tripo_task_id"]):
            raise ManifestError(f"{mob_id}.tripo_task_id is required for {entry['status']}")


def load_manifest(path: Path, project_root: Path = PROJECT_ROOT) -> dict:
    document = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(document, dict):
        raise ManifestError("manifest root must be an object")
    validate_manifest(document, project_root)
    return document


def load_upload_manifest(path: Path, project_root: Path = PROJECT_ROOT) -> dict:
    """Validate one immutable four-view generator upload package."""

    document = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(document, dict) or document.get("schema_version") != 1:
        raise ManifestError("upload schema_version must be 1")
    if not isinstance(document.get("mob_id"), str) or not document["mob_id"]:
        raise ManifestError("upload mob_id must be a non-empty string")
    root = Path(project_root)
    inputs = document.get("input_views")
    if not isinstance(inputs, list) or [entry.get("view") for entry in inputs if isinstance(entry, Mapping)] != [
        "front",
        "back",
        "left",
        "right",
    ]:
        raise ManifestError("upload input_views must be exactly front, back, left, right")
    for index, entry in enumerate(inputs):
        _validate_file(entry, root, f"input_views[{index}]")
    qa_views = document.get("qa_views")
    if not isinstance(qa_views, list) or len(qa_views) != 10:
        raise ManifestError("upload qa_views must contain exactly ten images")
    for index, entry in enumerate(qa_views):
        if not isinstance(entry, Mapping) or not isinstance(entry.get("view"), str):
            raise ManifestError(f"qa_views[{index}] must contain a view")
        _validate_file(entry, root, f"qa_views[{index}]")
    generation = document.get("generation")
    if not isinstance(generation, Mapping):
        raise ManifestError("upload generation must be an object")
    if not isinstance(generation.get("prompt"), str) or not generation["prompt"]:
        raise ManifestError("upload generation.prompt must be non-empty")
    target_quads = generation.get("target_quads")
    if not isinstance(target_quads, int) or not 1_000 <= target_quads <= 50_000:
        raise ManifestError("upload target_quads must be between 1000 and 50000")
    export = document.get("export")
    if not isinstance(export, Mapping):
        raise ManifestError("upload export must be an object")
    if export.get("primary_format") != "glb":
        raise ManifestError("upload primary export must be glb")
    if export.get("pivot") != "bottom_center":
        raise ManifestError("upload pivot must be bottom_center")
    if export.get("forward_axis") not in {"+Z", "-Z", "+X", "-X"}:
        raise ManifestError("upload forward_axis is invalid")
    if export.get("in_place_animations") is not True:
        raise ManifestError("upload animations must be in-place")
    return document
