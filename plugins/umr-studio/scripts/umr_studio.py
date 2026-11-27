#!/usr/bin/env python3
"""Local, fail-closed orchestration for the UMR model workflow.

The runner deliberately does not generate images, upload references, call paid
services, or promote runtime assets.  It records evidence and makes the
existing UMR truth checks available to repeatable local workflows.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable


PLUGIN_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_WORKTREE = Path(__file__).resolve().parents[3]
STAGES = (
    "reference_review",
    "model_build",
    "texture_surface",
    "rig_animation",
    "gameplay_effects",
    "visual_release_qa",
)
STAGE_STATUSES = {"pending", "in_progress", "passed", "failed"}
FORM_DECISIONS = {"approve", "reject"}
GENERATOR_MODES = {"manual", "triposr", "huggingface-zerogpu"}
SAFE_NAME = re.compile(r"^[a-z0-9][a-z0-9_-]{0,63}$")
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


class WorkflowError(RuntimeError):
    """An expected, user-actionable workflow failure."""


def configure_utf8_stdio() -> None:
    """Keep CLI and MCP text transports UTF-8 on Windows and Unix."""
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is None:
            continue
        try:
            reconfigure(encoding="utf-8", errors="strict")
        except (OSError, ValueError):
            # Test doubles and unusual host streams may not permit reconfiguration.
            continue


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def json_dump(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def png_dimensions(path: Path) -> tuple[int, int] | None:
    try:
        payload = path.read_bytes()
    except OSError:
        return None
    if len(payload) < 24 or payload[:8] != PNG_SIGNATURE:
        return None
    return int.from_bytes(payload[16:20], "big"), int.from_bytes(payload[20:24], "big")


def parse_properties(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if not path.is_file():
        return values
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip()
    return values


def find_project_root(raw: str | None = None) -> Path:
    if raw:
        candidates = [Path(raw).expanduser()]
    else:
        env_root = os.environ.get("UMR_ROOT")
        candidates = [Path(env_root).expanduser()] if env_root else []
        candidates.extend((DEFAULT_WORKTREE, Path.cwd(), *Path.cwd().parents))
    seen: set[Path] = set()
    for candidate in candidates:
        try:
            resolved = candidate.resolve()
        except OSError:
            continue
        if resolved in seen:
            continue
        seen.add(resolved)
        if (
            (resolved / "AGENTS.md").is_file()
            and (resolved / "tools" / "verify_umr_project_truth.py").is_file()
            and (resolved / "docs" / "UMR_ACTIVE_PROJECT_STATE.md").is_file()
        ):
            return resolved
    raise WorkflowError(
        "Kanonischer UMR-Worktree nicht gefunden. Gib den überprüften absoluten Pfad "
        "zu slime/.worktrees/corrupted-silverfish-v3 als root (MCP) oder --root (CLI) an."
    )


def ensure_inside(path: Path, root: Path, label: str) -> Path:
    resolved = path.expanduser().resolve()
    try:
        resolved.relative_to(root.resolve())
    except ValueError as exc:
        raise WorkflowError(f"{label} liegt ausserhalb des UMR-Worktrees: {resolved}") from exc
    return resolved


def display_path(path: Path, root: Path) -> str:
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return str(path.resolve())


def run_truth(root: Path) -> dict[str, Any]:
    command = [sys.executable, str(root / "tools" / "verify_umr_project_truth.py")]
    result = subprocess.run(
        command,
        cwd=root,
        text=True,
        capture_output=True,
        check=False,
    )
    return {
        "passed": result.returncode == 0 and "UMR_PROJECT_TRUTH_PASS" in result.stdout,
        "returncode": result.returncode,
        "stdout": result.stdout.strip(),
        "stderr": result.stderr.strip(),
        "command": command,
    }


def git_snapshot(root: Path) -> dict[str, Any]:
    command = ["git", "-c", f"safe.directory={root}", "-C", str(root)]
    branch = subprocess.run(
        [*command, "branch", "--show-current"],
        text=True,
        capture_output=True,
        check=False,
    )
    status = subprocess.run(
        [*command, "status", "--short"],
        text=True,
        capture_output=True,
        check=False,
    )
    return {
        "available": branch.returncode == 0 and status.returncode == 0,
        "branch": branch.stdout.strip() or "unknown",
        "dirty": bool(status.stdout.strip()),
        "status": status.stdout.splitlines(),
        "stderr": " ".join(part for part in (branch.stderr.strip(), status.stderr.strip()) if part),
    }


def locate_command(*names: str, paths: Iterable[Path] = ()) -> dict[str, Any]:
    for name in names:
        found = shutil.which(name)
        if found:
            return {"available": True, "path": str(Path(found).resolve()), "source": "PATH"}
    inaccessible = False
    for path in paths:
        try:
            if path.is_file():
                return {"available": True, "path": str(path), "source": "known-path"}
        except PermissionError:
            inaccessible = True
    return {
        "available": False,
        "path": None,
        "source": "access-denied" if inaccessible else None,
    }


def toolchain_snapshot() -> dict[str, Any]:
    blender_paths = (
        Path(r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"),
        Path(r"C:\Program Files\Blender Foundation\Blender 4.5\blender.exe"),
    )
    blockbench_paths = (
        Path(r"C:\Users\Andrin\AppData\Local\Programs\Blockbench\Blockbench.exe"),
    )
    tools = {
        "python": locate_command("python", "python3"),
        "blender": locate_command("blender", "blender.exe", paths=blender_paths),
        "blockbench": locate_command("blockbench", "Blockbench.exe", paths=blockbench_paths),
        "uv": locate_command("uv", "uv.exe"),
        "uvx": locate_command("uvx", "uvx.exe"),
        "nvidia_smi": locate_command("nvidia-smi", "nvidia-smi.exe"),
    }
    tools["triposr_local"] = {
        "available": bool(importlib_spec("tsr")),
        "path": None,
        "source": "python-import" if importlib_spec("tsr") else None,
    }
    python_modules = {}
    for module_name in ("numpy", "PIL", "nbtlib", "pytest"):
        available = importlib_spec(module_name)
        python_modules[module_name] = {
            "available": available,
            "source": "python-import" if available else None,
        }
    return {
        "tools": tools,
        "python_modules": python_modules,
        "cloud_or_paid_generators_enabled": False,
        "hf_token_present": bool(os.environ.get("HF_TOKEN") or os.environ.get("HUGGINGFACE_TOKEN")),
        "blockbench_mcp_process_checked": False,
        "notes": [
            "Ein vorhandenes Programm beweist keine laufende MCP-Verbindung.",
            "GPU-Generierung bleibt optional und wird von diesem Runner nicht gestartet.",
        ],
    }


def importlib_spec(name: str) -> bool:
    try:
        import importlib.util

        return importlib.util.find_spec(name) is not None
    except (ImportError, ModuleNotFoundError, ValueError):
        return False


def runtime_snapshot(root: Path) -> dict[str, Any]:
    resource_root = root / "src" / "main" / "mobs" / "endermite" / "resources" / "assets" / "usless_mobs"
    paths = {
        "geometry": resource_root / "geo" / "corrupted_silverfish.geo.json",
        "mesh": resource_root / "meshes" / "entity" / "corrupted_silverfish.mesh",
        "animation": resource_root / "animations" / "corrupted_silverfish.animation.json",
        "texture": resource_root / "textures" / "entity" / "corrupted_silverfish.png",
    }
    return {
        "resource_root": display_path(resource_root, root),
        "files": {
            key: {
                "path": display_path(path, root),
                "exists": path.is_file(),
                "sha256": sha256_file(path) if path.is_file() else None,
                "size": path.stat().st_size if path.is_file() else None,
            }
            for key, path in paths.items()
        },
    }


def project_inspect(root: Path) -> dict[str, Any]:
    props = parse_properties(root / "gradle.properties")
    truth = run_truth(root)
    return {
        "schema": 1,
        "checked_at": utc_now(),
        "project_root": str(root),
        "truth": truth,
        "git": git_snapshot(root),
        "mod": {
            "id": props.get("mod_id"),
            "name": props.get("mod_name"),
            "version": props.get("mod_version"),
            "minecraft": props.get("minecraft_version"),
            "forge": props.get("forge_version"),
            "geckolib": props.get("geckolib_version"),
            "curios": props.get("curios_version"),
            "license": props.get("mod_license"),
        },
        "runtime": runtime_snapshot(root),
        "toolchain": toolchain_snapshot(),
        "promotion": "blocked_until_explicit_user_review",
    }


def candidate_root(root: Path, mob: str, name: str) -> Path:
    if not SAFE_NAME.fullmatch(mob):
        raise WorkflowError(f"Ungültiger Mob-Name: {mob!r}")
    if not SAFE_NAME.fullmatch(name):
        raise WorkflowError(f"Ungültiger Kandidatenname: {name!r}")
    return root / "Modelle" / "Exports" / "umr-studio" / mob / name


def reference_record(path: Path, root: Path) -> dict[str, Any]:
    if not path.is_file():
        raise WorkflowError(f"Referenzdatei fehlt: {path}")
    record: dict[str, Any] = {
        "path": display_path(path, root),
        "sha256": sha256_file(path),
        "bytes": path.stat().st_size,
    }
    dimensions = png_dimensions(path)
    if dimensions:
        record["dimensions"] = {"width": dimensions[0], "height": dimensions[1]}
    return record


def atomic_write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=path.parent, prefix=f".{path.name}.", suffix=".tmp", delete=False
    ) as handle:
        temporary = Path(handle.name)
        handle.write(json_dump(payload))
    try:
        temporary.replace(path)
    finally:
        if temporary.exists():
            temporary.unlink()


def init_candidate(
    root: Path,
    *,
    mob: str,
    name: str,
    references: list[str],
    generator: str,
    max_attempts: int,
) -> dict[str, Any]:
    if generator not in GENERATOR_MODES:
        raise WorkflowError(f"Generator nicht freigegeben: {generator}")
    if not references:
        raise WorkflowError("Mindestens eine vorhandene Referenzdatei ist erforderlich.")
    if max_attempts < 1 or max_attempts > 8:
        raise WorkflowError("max_attempts muss zwischen 1 und 8 liegen.")
    destination = candidate_root(root, mob, name)
    manifest_path = destination / "manifest.json"
    if destination.exists():
        raise WorkflowError(f"Kandidatenordner existiert bereits; kein Überschreiben: {destination}")
    records = []
    for raw in references:
        reference = Path(raw)
        if not reference.is_absolute():
            reference = root / reference
        records.append(reference_record(reference.resolve(), root))
    manifest = {
        "schema": 1,
        "candidate_id": f"{mob}/{name}",
        "mob": mob,
        "name": name,
        "created_at": utc_now(),
        "project_root": str(root),
        "references": records,
        "generator": {
            "mode": generator,
            "paid": False,
            "network": generator == "huggingface-zerogpu",
            "max_attempts": max_attempts,
            "executed": False,
        },
        "stages": {stage: {"status": "pending", "evidence": [], "notes": []} for stage in STAGES},
        "form_review": {
            "status": "pending",
            "decision": None,
            "reviewer": None,
            "rationale": None,
            "evidence": [],
            "reviewed_at": None,
            "history": [],
        },
        "artifacts": [],
        "promotion": "blocked",
        "guardrails": {
            "runtime_assets_untouched": True,
            "references_copied": False,
            "paid_calls_allowed": False,
            "automatic_uploads_allowed": False,
        },
    }
    atomic_write_json(manifest_path, manifest)
    return {"manifest": display_path(manifest_path, root), "candidate": manifest}


def load_candidate(root: Path, raw_path: str) -> tuple[Path, dict[str, Any]]:
    candidate_path = Path(raw_path)
    if not candidate_path.is_absolute():
        candidate_path = root / candidate_path
    candidate_path = ensure_inside(candidate_path, root, "Kandidat")
    if candidate_path.is_dir():
        candidate_path = candidate_path / "manifest.json"
    if not candidate_path.is_file():
        raise WorkflowError(f"Kandidatenmanifest fehlt: {candidate_path}")
    try:
        payload = json.loads(candidate_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise WorkflowError(f"Kandidatenmanifest ist ungültig: {exc}") from exc
    if not isinstance(payload, dict) or payload.get("schema") != 1:
        raise WorkflowError("Kandidatenmanifest verwendet nicht schema=1.")
    return candidate_path, payload


def update_stage(
    root: Path,
    *,
    candidate: str,
    stage: str,
    status: str,
    evidence: list[str],
    note: str | None,
) -> dict[str, Any]:
    if stage not in STAGES:
        raise WorkflowError(f"Unbekannte Stufe: {stage}")
    if status not in STAGE_STATUSES:
        raise WorkflowError(f"Unbekannter Status: {status}")
    manifest_path, manifest = load_candidate(root, candidate)
    if stage == "model_build" and status == "passed":
        form_review = manifest.get("form_review")
        if (
            not isinstance(form_review, dict)
            or form_review.get("status") != "approved"
            or form_review.get("decision") != "approve"
            or not form_review.get("evidence")
        ):
            raise WorkflowError(
                "Die Modellstufe darf erst nach einer genehmigten Form-Entscheidung "
                "mit Evidenz auf passed gesetzt werden."
            )
    stages = manifest.setdefault("stages", {})
    if not isinstance(stages, dict):
        raise WorkflowError("stages im Kandidatenmanifest muss ein Objekt sein.")
    stage_record = stages.setdefault(stage, {"status": "pending", "evidence": [], "notes": []})
    if not isinstance(stage_record, dict):
        raise WorkflowError(f"Stufe {stage} im Kandidatenmanifest ist ungültig.")
    resolved_evidence = []
    for raw in evidence:
        path = Path(raw)
        if not path.is_absolute():
            path = root / path
        path = ensure_inside(path, root, "Evidenz")
        if not path.is_file():
            raise WorkflowError(f"Evidenzdatei fehlt: {path}")
        resolved_evidence.append({
            "path": display_path(path, root),
            "sha256": sha256_file(path),
            "bytes": path.stat().st_size,
        })
    if status == "passed" and not resolved_evidence and not stage_record.get("evidence"):
        raise WorkflowError("Eine bestandene Stufe braucht mindestens eine gespeicherte Evidenzdatei.")
    stage_record["status"] = status
    if resolved_evidence:
        stage_record["evidence"] = resolved_evidence
    notes = stage_record.setdefault("notes", [])
    if note:
        notes.append({"at": utc_now(), "text": note})
    manifest["updated_at"] = utc_now()
    manifest["promotion"] = "blocked"
    atomic_write_json(manifest_path, manifest)
    return {"manifest": display_path(manifest_path, root), "stage": stage, "status": status, "promotion": "blocked"}


def review_form(
    root: Path,
    *,
    candidate: str,
    decision: str,
    reviewer: str,
    rationale: str,
    evidence: list[str],
) -> dict[str, Any]:
    """Record the explicit human form decision without changing runtime assets."""
    if decision not in FORM_DECISIONS:
        raise WorkflowError(f"Unbekannte Form-Entscheidung: {decision}")
    reviewer = reviewer.strip()
    rationale = rationale.strip()
    if not reviewer:
        raise WorkflowError("Eine Form-Entscheidung braucht einen nicht-leeren reviewer.")
    if not rationale:
        raise WorkflowError("Eine Form-Entscheidung braucht eine begründete rationale.")
    if not evidence:
        raise WorkflowError("Eine Form-Entscheidung braucht mindestens eine Evidenzdatei.")
    manifest_path, manifest = load_candidate(root, candidate)
    candidate_directory = manifest_path.parent.resolve()
    resolved_evidence = []
    for raw in evidence:
        path = Path(raw)
        if not path.is_absolute():
            path = root / path
        path = ensure_inside(path, candidate_directory, "Form-Evidenz")
        if not path.is_file():
            raise WorkflowError(f"Form-Evidenzdatei fehlt: {path}")
        resolved_evidence.append(
            {
                "path": display_path(path, root),
                "sha256": sha256_file(path),
                "bytes": path.stat().st_size,
            }
        )
    current = manifest.get("form_review")
    if not isinstance(current, dict):
        current = {
            "status": "pending",
            "decision": None,
            "reviewer": None,
            "rationale": None,
            "evidence": [],
            "reviewed_at": None,
            "history": [],
        }
    history = current.setdefault("history", [])
    if not isinstance(history, list):
        raise WorkflowError("form_review.history im Kandidatenmanifest ist ungültig.")
    reviewed_at = utc_now()
    history.append(
        {
            "at": reviewed_at,
            "decision": decision,
            "reviewer": reviewer,
            "rationale": rationale,
            "evidence": resolved_evidence,
        }
    )
    manifest["form_review"] = {
        "status": "approved" if decision == "approve" else "rejected",
        "decision": decision,
        "reviewer": reviewer,
        "rationale": rationale,
        "evidence": resolved_evidence,
        "reviewed_at": reviewed_at,
        "history": history,
    }
    manifest["updated_at"] = reviewed_at
    manifest["promotion"] = "blocked"
    atomic_write_json(manifest_path, manifest)
    return {
        "manifest": display_path(manifest_path, root),
        "candidate": manifest.get("candidate_id"),
        "form_review": manifest["form_review"],
        "promotion": "blocked",
        "runtime_assets_changed": False,
    }


def derive_next_actions(
    root: Path,
    manifest_path: Path,
    manifest: dict[str, Any],
    checks: list[dict[str, Any]],
) -> list[dict[str, str]]:
    """Turn failed checks into explicit, non-mutating handoff actions."""
    failed = {item["name"] for item in checks if not item["passed"]}
    actions: list[dict[str, str]] = []
    form_review = manifest.get("form_review")
    form_decision = form_review.get("decision") if isinstance(form_review, dict) else None
    candidate_path = display_path(manifest_path.parent, root)

    if "project_truth" in failed:
        actions.append({
            "id": "project_truth",
            "status": "blocked",
            "action": "Projektwahrheit erneut prüfen und die tatsächliche kanonische Runtime-Quelle klären.",
        })
    if "form_review" in failed:
        if form_decision == "reject":
            detail = "Die Form wurde abgelehnt; einen neuen isolierten native-v3-form-* Kandidaten bauen."
        elif form_decision == "approve":
            detail = "Die freigegebene Form-Evidenz ist ungültig oder verändert; Formprüfung mit aktueller Evidenz wiederholen."
        else:
            detail = "Menschliche Formentscheidung (approve/reject) mit Reviewer, Begründung und gehashter Evidenz erfassen."
        actions.append({
            "id": "form_review",
            "status": "required",
            "action": detail,
            "candidate": candidate_path,
        })
    if "stage_model_build" in failed:
        actions.append({
            "id": "model_build",
            "status": "blocked",
            "action": "Modellstufe erst nach einer belastbaren Formentscheidung als passed markieren; keine Runtime-Datei ändern.",
        })
    if "stage_visual_release_qa" in failed:
        actions.append({
            "id": "visual_release_qa",
            "status": "blocked",
            "action": "Release-QA nach Form-/Modellentscheidung mit aktuellem Build, GameTest und echtem Clientlauf erneut ausführen.",
        })
    if not actions and all(item["passed"] for item in checks):
        actions.append({
            "id": "manual_promotion",
            "status": "required",
            "action": "QA ist technisch eligible; Runtime-Promotion bleibt ein separater manueller Schritt.",
        })
    return actions


def validate_candidate(root: Path, candidate: str, *, run_truth_check: bool = True) -> dict[str, Any]:
    manifest_path, manifest = load_candidate(root, candidate)
    checks: list[dict[str, Any]] = []

    def check(name: str, passed: bool, detail: str) -> None:
        checks.append({"name": name, "passed": bool(passed), "detail": detail})

    manifest_root = manifest.get("project_root")
    check(
        "manifest_project_root",
        isinstance(manifest_root, str) and Path(manifest_root).resolve() == root.resolve(),
        "Projektpfad stimmt mit --root überein.",
    )
    references = manifest.get("references")
    if not isinstance(references, list) or not references:
        check("references_present", False, "Keine Referenzen im Manifest.")
    else:
        for index, record in enumerate(references):
            if not isinstance(record, dict) or not isinstance(record.get("path"), str):
                check(f"reference_{index}", False, "Referenzrecord ist ungültig.")
                continue
            path = Path(record["path"])
            if not path.is_absolute():
                path = root / path
            path = path.resolve()
            exists = path.is_file()
            same_hash = exists and sha256_file(path) == record.get("sha256")
            check(f"reference_{index}", exists and same_hash, display_path(path, root) if exists else f"Fehlt: {path}")
    stages = manifest.get("stages")
    for stage in STAGES:
        record = stages.get(stage) if isinstance(stages, dict) else None
        passed = isinstance(record, dict) and record.get("status") == "passed"
        evidence = record.get("evidence", []) if isinstance(record, dict) else []
        evidence_ok = bool(evidence)
        if evidence_ok:
            for item in evidence:
                if not isinstance(item, dict) or not isinstance(item.get("path"), str):
                    evidence_ok = False
                    break
                path = Path(item["path"])
                if not path.is_absolute():
                    path = root / path
                path = path.resolve()
                try:
                    path.relative_to(root.resolve())
                except ValueError:
                    evidence_ok = False
                    break
                evidence_ok = path.is_file() and sha256_file(path) == item.get("sha256")
                if not evidence_ok:
                    break
        check(f"stage_{stage}", passed and evidence_ok, f"status={record.get('status') if isinstance(record, dict) else 'missing'}; evidence={'ok' if evidence_ok else 'missing/changed'}")
    form_review = manifest.get("form_review")
    form_evidence_ok = False
    form_evidence_root = manifest_path.parent.resolve()
    form_evidence = form_review.get("evidence", []) if isinstance(form_review, dict) else []
    if isinstance(form_review, dict) and isinstance(form_evidence, list) and form_evidence:
        form_evidence_ok = True
        for item in form_evidence:
            if not isinstance(item, dict) or not isinstance(item.get("path"), str):
                form_evidence_ok = False
                break
            path = Path(item["path"])
            if not path.is_absolute():
                path = root / path
            path = path.resolve()
            try:
                path.relative_to(form_evidence_root)
            except ValueError:
                form_evidence_ok = False
                break
            form_evidence_ok = path.is_file() and sha256_file(path) == item.get("sha256")
            if not form_evidence_ok:
                break
    form_decision = form_review.get("decision") if isinstance(form_review, dict) else None
    form_status = form_review.get("status") if isinstance(form_review, dict) else "missing"
    if not isinstance(form_review, dict) or (not form_evidence and form_status == "pending"):
        form_evidence_detail = "not_reviewed"
    else:
        form_evidence_detail = "ok" if form_evidence_ok else "missing/changed"
    check(
        "form_review",
        form_evidence_ok
        and isinstance(form_review, dict)
        and form_decision == "approve"
        and form_status == "approved"
        and bool(str(form_review.get("reviewer", "")).strip())
        and bool(str(form_review.get("rationale", "")).strip()),
        (
            f"decision={form_decision if isinstance(form_review, dict) else 'missing'}; "
            f"status={form_status}; evidence={form_evidence_detail}"
        ),
    )
    artifacts = manifest.get("artifacts", [])
    if not isinstance(artifacts, list):
        check("artifacts", False, "artifacts muss eine Liste sein.")
    else:
        for index, item in enumerate(artifacts):
            if not isinstance(item, dict) or not isinstance(item.get("path"), str):
                check(f"artifact_{index}", False, "Artifact-Record ist ungültig.")
                continue
            path = Path(item["path"])
            if not path.is_absolute():
                path = root / path
            path = path.resolve()
            try:
                path.relative_to(root.resolve())
            except ValueError:
                ok = False
            else:
                ok = path.is_file() and sha256_file(path) == item.get("sha256")
            check(f"artifact_{index}", ok, display_path(path, root) if ok else f"Fehlt oder verändert: {path}")
    if run_truth_check:
        truth = run_truth(root)
        check("project_truth", truth["passed"], truth["stdout"] or truth["stderr"] or "Truth-Prüfer fehlgeschlagen.")
    passed = all(item["passed"] for item in checks)
    next_actions = derive_next_actions(root, manifest_path, manifest, checks)
    report = {
        "schema": 1,
        "checked_at": utc_now(),
        "candidate": manifest.get("candidate_id"),
        "manifest": display_path(manifest_path, root),
        "passed": passed,
        "checks": checks,
        "next_actions": next_actions,
        "promotion": "eligible_for_manual_review" if passed else "blocked",
        "runtime_promotion_performed": False,
    }
    report_path = manifest_path.parent / "qa-report.json"
    atomic_write_json(report_path, report)
    return {**report, "report": display_path(report_path, root)}


def doctor(root: Path) -> dict[str, Any]:
    snapshot = toolchain_snapshot()
    config_path: Path | None = None
    config_format: str | None = None
    config_ok = False
    server_names: list[str] = []
    for candidate_path, candidate_format in (
        (PLUGIN_ROOT / "mcp.json", "portable"),
        (PLUGIN_ROOT / ".mcp.json", "compatibility"),
    ):
        if not candidate_path.is_file():
            continue
        if config_path is None:
            config_path = candidate_path
            config_format = candidate_format
        try:
            payload = json.loads(candidate_path.read_text(encoding="utf-8"))
            servers = payload.get("mcpServers", {})
            if isinstance(servers, dict):
                config_path = candidate_path
                config_format = candidate_format
                config_ok = True
                server_names = sorted(servers)
                break
        except (OSError, json.JSONDecodeError):
            continue
    checks = {
        name: value.get("available", False) for name, value in snapshot["tools"].items()
    }
    module_checks = {
        name: value.get("available", False)
        for name, value in snapshot["python_modules"].items()
    }
    missing_modules = [name for name, available in module_checks.items() if not available]
    if missing_modules:
        next_action = (
            "Fehlende lokale Python-Module dokumentiert: "
            + ", ".join(missing_modules)
            + "; nur nach ausdrücklicher Freigabe installieren."
        )
    elif not checks.get("blockbench", False):
        next_action = "Blockbench öffnen und MCP-Plugin nur nach ausdrücklicher Prüfung starten."
    else:
        next_action = "Blockbench-MCP-Prozess separat prüfen; Programmfund ist kein Verbindungsnachweis."
    return {
        "schema": 1,
        "checked_at": utc_now(),
        "project_root": str(root),
        "truth": run_truth(root),
        "toolchain": snapshot,
        "mcp_config": {
            "path": str(config_path) if config_path else None,
            "format": config_format,
            "valid_shape": config_ok,
            "servers": server_names,
            "external_servers_enabled": any(name not in {"umr-studio-local"} for name in server_names),
        },
        "checks": checks,
        "module_checks": module_checks,
        "next_action": next_action,
    }


def parser() -> argparse.ArgumentParser:
    root_parent = argparse.ArgumentParser(add_help=False)
    # The parent parser is attached both before and after the subcommand. Do
    # not let a subparser's omitted option overwrite a value supplied before
    # the subcommand (argparse otherwise falls back to None silently).
    root_parent.add_argument("--root", default=argparse.SUPPRESS, help="Kanonischer UMR-Worktree")
    command = argparse.ArgumentParser(description=__doc__, parents=[root_parent])
    sub = command.add_subparsers(dest="command", required=True)
    inspect = sub.add_parser("inspect", parents=[root_parent], help="Projekt-, Runtime- und Toolchain-Fakten ausgeben")
    inspect.add_argument("--json", action="store_true")
    doc = sub.add_parser("doctor", parents=[root_parent], help="Lokale Werkzeuge und MCP-Konfiguration prüfen")
    doc.add_argument("--json", action="store_true")
    init = sub.add_parser("init-candidate", parents=[root_parent], help="Neues Kandidatenmanifest anlegen")
    init.add_argument("--mob", required=True)
    init.add_argument("--name", required=True)
    init.add_argument("--reference", action="append", required=True)
    init.add_argument("--generator", choices=sorted(GENERATOR_MODES), default="manual")
    init.add_argument("--max-attempts", type=int, default=2)
    stage = sub.add_parser("stage", parents=[root_parent], help="Eine Stufe mit Evidenz aktualisieren")
    stage.add_argument("--candidate", required=True)
    stage.add_argument("--stage", choices=STAGES, required=True)
    stage.add_argument("--status", choices=sorted(STAGE_STATUSES), required=True)
    stage.add_argument("--evidence", action="append", default=[])
    stage.add_argument("--note")
    form = sub.add_parser("form-review", parents=[root_parent], help="Explizite menschliche Form-Entscheidung erfassen")
    form.add_argument("--candidate", required=True)
    form.add_argument("--decision", choices=sorted(FORM_DECISIONS), required=True)
    form.add_argument("--reviewer", required=True)
    form.add_argument("--rationale", required=True)
    form.add_argument("--evidence", action="append", required=True)
    qa = sub.add_parser("qa", parents=[root_parent], help="Kandidaten-Gate prüfen")
    qa.add_argument("--candidate", required=True)
    qa.add_argument("--skip-truth", action="store_true")
    qa.add_argument("--json", action="store_true")
    return command


def execute(args: argparse.Namespace) -> tuple[dict[str, Any], int]:
    root = find_project_root(getattr(args, "root", None))
    if args.command == "inspect":
        result = project_inspect(root)
        return result, 0 if result["truth"]["passed"] else 1
    if args.command == "doctor":
        result = doctor(root)
        return result, 0 if result["truth"]["passed"] else 1
    if args.command == "init-candidate":
        return init_candidate(root, mob=args.mob, name=args.name, references=args.reference, generator=args.generator, max_attempts=args.max_attempts), 0
    if args.command == "stage":
        return update_stage(root, candidate=args.candidate, stage=args.stage, status=args.status, evidence=args.evidence, note=args.note), 0
    if args.command == "form-review":
        return review_form(
            root,
            candidate=args.candidate,
            decision=args.decision,
            reviewer=args.reviewer,
            rationale=args.rationale,
            evidence=args.evidence,
        ), 0
    if args.command == "qa":
        result = validate_candidate(root, args.candidate, run_truth_check=not args.skip_truth)
        return result, 0 if result["passed"] else 1
    raise WorkflowError(f"Unbekannter Befehl: {args.command}")


def main(argv: list[str] | None = None) -> int:
    try:
        configure_utf8_stdio()
        args = parser().parse_args(argv)
        result, code = execute(args)
        if getattr(args, "json", False) or args.command in {"init-candidate", "stage"}:
            print(json_dump(result), end="")
        else:
            print(json_dump(result), end="")
        return code
    except WorkflowError as exc:
        print(f"UMR_STUDIO_FAIL: {exc}", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        print("UMR_STUDIO_FAIL: abgebrochen", file=sys.stderr)
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
