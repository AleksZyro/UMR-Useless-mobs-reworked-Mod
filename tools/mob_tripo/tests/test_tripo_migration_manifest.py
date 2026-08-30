import hashlib
import json
from pathlib import Path

import pytest

from tools.mob_tripo.tripo_migration_manifest import (
    ManifestError,
    load_manifest,
    validate_manifest,
)


def _write(path: Path, payload: bytes = b"candidate") -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(payload)
    return hashlib.sha256(payload).hexdigest()


def _entry(root: Path, mob_id: str = "rooted_husk", status: str = "exported") -> dict:
    reference = root / "references" / f"{mob_id}_front.png"
    export = root / "exports" / f"{mob_id}.glb"
    reference_hash = _write(reference, b"reference")
    export_hash = _write(export)
    return {
        "mob_id": mob_id,
        "model_class": "humanoid",
        "status": status,
        "reference_images": [
            {"path": reference.relative_to(root).as_posix(), "sha256": reference_hash}
        ],
        "tripo_task_id": "task-123",
        "export": {
            "path": export.relative_to(root).as_posix(),
            "sha256": export_hash,
        },
        "active_targets": ["assets/useless_mobs/models/rooted_husk.umskin"],
    }


def test_loads_valid_manifest_and_preserves_unknown_metadata(tmp_path: Path):
    entry = _entry(tmp_path)
    entry["notes"] = "kept for provenance"
    manifest_path = tmp_path / "manifest.json"
    manifest_path.write_text(
        json.dumps({"schema_version": 1, "mobs": [entry], "generator": "Tripo"}),
        encoding="utf-8",
    )

    manifest = load_manifest(manifest_path, project_root=tmp_path)

    assert manifest["mobs"][0]["notes"] == "kept for provenance"
    assert manifest["generator"] == "Tripo"


@pytest.mark.parametrize(
    "missing",
    [
        "mob_id",
        "model_class",
        "status",
        "reference_images",
        "tripo_task_id",
        "export",
        "active_targets",
    ],
)
def test_rejects_missing_required_mob_fields(tmp_path: Path, missing: str):
    entry = _entry(tmp_path)
    del entry[missing]

    with pytest.raises(ManifestError, match=missing):
        validate_manifest({"schema_version": 1, "mobs": [entry]}, tmp_path)


def test_rejects_duplicate_ids_invalid_status_and_wrong_hash(tmp_path: Path):
    first = _entry(tmp_path)
    duplicate = dict(first)
    with pytest.raises(ManifestError, match="duplicate mob_id"):
        validate_manifest({"schema_version": 1, "mobs": [first, duplicate]}, tmp_path)

    first["status"] = "magically_done"
    with pytest.raises(ManifestError, match="status"):
        validate_manifest({"schema_version": 1, "mobs": [first]}, tmp_path)

    first["status"] = "exported"
    first["export"]["sha256"] = "0" * 64
    with pytest.raises(ManifestError, match="SHA-256"):
        validate_manifest({"schema_version": 1, "mobs": [first]}, tmp_path)


def test_not_started_entry_uses_explicit_null_export_fields(tmp_path: Path):
    entry = _entry(tmp_path, mob_id="frost_stray", status="not_started")
    entry["tripo_task_id"] = None
    entry["export"] = {"path": None, "sha256": None}

    validate_manifest({"schema_version": 1, "mobs": [entry]}, tmp_path)


def test_rejects_missing_reference_file(tmp_path: Path):
    entry = _entry(tmp_path)
    Path(tmp_path, entry["reference_images"][0]["path"]).unlink()

    with pytest.raises(ManifestError, match="does not exist"):
        validate_manifest({"schema_version": 1, "mobs": [entry]}, tmp_path)
