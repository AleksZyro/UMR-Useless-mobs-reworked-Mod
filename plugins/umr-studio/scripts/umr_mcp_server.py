#!/usr/bin/env python3
"""Small dependency-free MCP bridge for the local UMR Studio runner.

The bridge intentionally exposes only local inspection and evidence bookkeeping.
It never exposes a cloud generator, filesystem deletion, runtime promotion, or
an upload operation.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

SCRIPT_ROOT = Path(__file__).resolve().parent
if str(SCRIPT_ROOT) not in sys.path:
    sys.path.insert(0, str(SCRIPT_ROOT))

import umr_studio  # noqa: E402


SUPPORTED_PROTOCOL_VERSIONS = ("2026-07-28", "2025-06-18", "2024-11-05")
SERVER_NAME = "umr-studio-local"
SERVER_TITLE = "UMR Studio (lokal)"
SERVER_VERSION = "0.1.1"
SERVER_INSTRUCTIONS = (
    "Nur lokale UMR-Inspektion und Evidenzverwaltung. Keine Cloud-Aufrufe oder Runtime-Promotion. "
    "Wenn Codex den Server aus dem Plugin-Cache startet, verwende den überprüften absoluten "
    "Pfad zum UMR-Worktree als Argument root."
)
OUTPUT_SCHEMA = {
    "type": "object",
    "additionalProperties": True,
}


TOOLS = [
    {
        "name": "umr_project_inspect",
        "title": "UMR-Projekt prüfen",
        "description": "Read the canonical UMR project truth, runtime signature, versions and local tool availability.",
        "inputSchema": {"type": "object", "properties": {"root": {"type": "string"}}},
        "outputSchema": OUTPUT_SCHEMA,
        "annotations": {
            "title": "UMR-Projekt prüfen",
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": False,
        },
    },
    {
        "name": "umr_toolchain_doctor",
        "title": "UMR-Toolchain prüfen",
        "description": "Check Blender, Blockbench, uv, optional local generators and the project-local MCP configuration.",
        "inputSchema": {"type": "object", "properties": {"root": {"type": "string"}}},
        "outputSchema": OUTPUT_SCHEMA,
        "annotations": {
            "title": "UMR-Toolchain prüfen",
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": False,
        },
    },
    {
        "name": "umr_candidate_init",
        "title": "UMR-Kandidatenmanifest anlegen",
        "description": "Create a new evidence manifest without copying references or changing runtime assets. Requires confirm_write=true.",
        "inputSchema": {
            "type": "object",
            "required": ["mob", "name", "references", "confirm_write"],
            "properties": {
                "root": {"type": "string"},
                "mob": {"type": "string"},
                "name": {"type": "string"},
                "references": {"type": "array", "items": {"type": "string"}},
                "generator": {"type": "string", "enum": ["manual", "triposr", "huggingface-zerogpu"]},
                "max_attempts": {"type": "integer", "minimum": 1, "maximum": 8},
                "confirm_write": {"type": "boolean"},
            },
        },
        "outputSchema": OUTPUT_SCHEMA,
        "annotations": {
            "title": "UMR-Kandidatenmanifest anlegen",
            "readOnlyHint": False,
            "destructiveHint": False,
            "idempotentHint": False,
            "openWorldHint": False,
        },
    },
    {
        "name": "umr_candidate_stage",
        "title": "UMR-Stufen-Evidenz erfassen",
        "description": "Record one workflow stage and its existing evidence files. Requires confirm_write=true.",
        "inputSchema": {
            "type": "object",
            "required": ["candidate", "stage", "status", "confirm_write"],
            "properties": {
                "root": {"type": "string"},
                "candidate": {"type": "string"},
                "stage": {"type": "string", "enum": list(umr_studio.STAGES)},
                "status": {"type": "string", "enum": sorted(umr_studio.STAGE_STATUSES)},
                "evidence": {"type": "array", "items": {"type": "string"}},
                "note": {"type": "string"},
                "confirm_write": {"type": "boolean"},
            },
        },
        "outputSchema": OUTPUT_SCHEMA,
        "annotations": {
            "title": "UMR-Stufen-Evidenz erfassen",
            "readOnlyHint": False,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": False,
        },
    },
    {
        "name": "umr_candidate_form_review",
        "title": "UMR-Form-Entscheidung erfassen",
        "description": "Record an explicit human approve/reject decision for the candidate form with rationale and hashed evidence. Requires confirm_write=true; never changes runtime assets.",
        "inputSchema": {
            "type": "object",
            "required": ["candidate", "decision", "reviewer", "rationale", "evidence", "confirm_write"],
            "properties": {
                "root": {"type": "string"},
                "candidate": {"type": "string"},
                "decision": {"type": "string", "enum": sorted(umr_studio.FORM_DECISIONS)},
                "reviewer": {"type": "string"},
                "rationale": {"type": "string"},
                "evidence": {"type": "array", "items": {"type": "string"}, "minItems": 1},
                "confirm_write": {"type": "boolean"},
            },
        },
        "outputSchema": OUTPUT_SCHEMA,
        "annotations": {
            "title": "UMR-Form-Entscheidung erfassen",
            "readOnlyHint": False,
            "destructiveHint": False,
            "idempotentHint": False,
            "openWorldHint": False,
        },
    },
    {
        "name": "umr_candidate_qa",
        "title": "UMR-Kandidaten-QA ausführen",
        "description": "Run the fail-closed candidate gate and write a QA report; never promotes runtime files.",
        "inputSchema": {
            "type": "object",
            "required": ["candidate", "confirm_write"],
            "properties": {
                "root": {"type": "string"},
                "candidate": {"type": "string"},
                "skip_truth": {"type": "boolean"},
                "confirm_write": {"type": "boolean", "description": "Required because qa-report.json is written."},
            },
        },
        "outputSchema": OUTPUT_SCHEMA,
        "annotations": {
            "title": "UMR-Kandidaten-QA ausführen",
            "readOnlyHint": False,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": False,
        },
    },
]

TOOL_NAMES = {tool["name"] for tool in TOOLS}


def result_text(value: Any, *, error: bool = False) -> dict[str, Any]:
    serialized = json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True)
    result: dict[str, Any] = {
        "resultType": "complete",
        "content": [{"type": "text", "text": serialized}],
        "isError": error,
    }
    if isinstance(value, dict):
        result["structuredContent"] = value
    return result


def call_tool(name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    root = umr_studio.find_project_root(arguments.get("root"))
    if name == "umr_project_inspect":
        return result_text(umr_studio.project_inspect(root))
    if name == "umr_toolchain_doctor":
        return result_text(umr_studio.doctor(root))
    if name == "umr_candidate_init":
        if arguments.get("confirm_write") is not True:
            raise umr_studio.WorkflowError("Schreibvorgang verweigert: confirm_write=true ist erforderlich.")
        return result_text(
            umr_studio.init_candidate(
                root,
                mob=str(arguments.get("mob", "")),
                name=str(arguments.get("name", "")),
                references=[str(item) for item in arguments.get("references", [])],
                generator=str(arguments.get("generator", "manual")),
                max_attempts=int(arguments.get("max_attempts", 2)),
            )
        )
    if name == "umr_candidate_stage":
        if arguments.get("confirm_write") is not True:
            raise umr_studio.WorkflowError("Schreibvorgang verweigert: confirm_write=true ist erforderlich.")
        return result_text(
            umr_studio.update_stage(
                root,
                candidate=str(arguments.get("candidate", "")),
                stage=str(arguments.get("stage", "")),
                status=str(arguments.get("status", "")),
                evidence=[str(item) for item in (arguments.get("evidence") or [])],
                note=str(arguments["note"]) if arguments.get("note") is not None else None,
            )
        )
    if name == "umr_candidate_form_review":
        if arguments.get("confirm_write") is not True:
            raise umr_studio.WorkflowError("Schreibvorgang verweigert: confirm_write=true ist erforderlich.")
        return result_text(
            umr_studio.review_form(
                root,
                candidate=str(arguments.get("candidate") or ""),
                decision=str(arguments.get("decision") or ""),
                reviewer=str(arguments.get("reviewer") or ""),
                rationale=str(arguments.get("rationale") or ""),
                evidence=[str(item) for item in arguments.get("evidence", [])],
            )
        )
    if name == "umr_candidate_qa":
        if arguments.get("confirm_write") is not True:
            raise umr_studio.WorkflowError("Schreibvorgang verweigert: confirm_write=true ist erforderlich, weil ein QA-Report geschrieben wird.")
        return result_text(
            umr_studio.validate_candidate(
                root,
                str(arguments.get("candidate", "")),
                run_truth_check=not bool(arguments.get("skip_truth", False)),
            )
        )
    raise umr_studio.WorkflowError(f"Unbekanntes MCP-Werkzeug: {name}")


def rpc_response(request_id: Any, result: Any = None, error: dict[str, Any] | None = None) -> dict[str, Any]:
    response: dict[str, Any] = {"jsonrpc": "2.0", "id": request_id}
    if error is not None:
        response["error"] = error
    else:
        response["result"] = result
    return response


def dispatch(request: dict[str, Any]) -> dict[str, Any] | None:
    method = request.get("method")
    request_id = request.get("id")
    if "id" not in request:
        return None
    if method == "initialize":
        params = request.get("params") or {}
        requested_version = params.get("protocolVersion") if isinstance(params, dict) else None
        protocol_version = requested_version if requested_version in SUPPORTED_PROTOCOL_VERSIONS else SUPPORTED_PROTOCOL_VERSIONS[0]
        return rpc_response(
            request_id,
            {
                "protocolVersion": protocol_version,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": SERVER_NAME, "title": SERVER_TITLE, "version": SERVER_VERSION},
                "instructions": SERVER_INSTRUCTIONS,
            },
        )
    if method in {"notifications/initialized", "notifications/cancelled"}:
        return None
    if method == "ping":
        return rpc_response(request_id, {})
    if method == "server/discover":
        return rpc_response(
            request_id,
            {
                "resultType": "complete",
                "supportedVersions": list(SUPPORTED_PROTOCOL_VERSIONS),
                "capabilities": {"tools": {"listChanged": False}},
                "_meta": {"io.modelcontextprotocol/serverInfo": {"name": SERVER_NAME, "title": SERVER_TITLE, "version": SERVER_VERSION}},
                "instructions": SERVER_INSTRUCTIONS,
                "ttlMs": 300000,
                "cacheScope": "public",
            },
        )
    if method == "tools/list":
        return rpc_response(request_id, {"resultType": "complete", "tools": TOOLS, "ttlMs": 300000, "cacheScope": "public"})
    if method == "tools/call":
        params = request.get("params") or {}
        name = params.get("name")
        arguments = params.get("arguments") or {}
        if not isinstance(name, str) or not isinstance(arguments, dict):
            return rpc_response(request_id, error={"code": -32602, "message": "Ungültige tools/call-Parameter."})
        if name not in TOOL_NAMES:
            return rpc_response(request_id, error={"code": -32602, "message": f"Unbekanntes MCP-Werkzeug: {name}"})
        try:
            return rpc_response(request_id, call_tool(name, arguments))
        except (umr_studio.WorkflowError, OSError, ValueError, TypeError) as exc:
            return rpc_response(request_id, result_text({"error": str(exc)}, error=True))
    return rpc_response(request_id, error={"code": -32601, "message": f"Methode nicht unterstützt: {method}"})


def main() -> int:
    umr_studio.configure_utf8_stdio()
    for raw in sys.stdin:
        line = raw.strip()
        if not line:
            continue
        try:
            request = json.loads(line)
        except json.JSONDecodeError as exc:
            response = rpc_response(None, error={"code": -32700, "message": f"Ungültiges JSON: {exc}"})
        else:
            if not isinstance(request, dict):
                response = rpc_response(None, error={"code": -32600, "message": "JSON-RPC-Nachricht muss ein Objekt sein."})
            else:
                response = dispatch(request)
        if response is not None:
            sys.stdout.write(json.dumps(response, ensure_ascii=False, separators=(",", ":")) + "\n")
            sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
