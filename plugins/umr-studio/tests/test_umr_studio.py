from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch


SCRIPT_ROOT = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPT_ROOT))

import umr_mcp_server  # noqa: E402
import umr_studio  # noqa: E402


class UmrStudioTests(unittest.TestCase):
    def test_invalid_explicit_root_does_not_fall_back_to_project(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            with self.assertRaises(umr_studio.WorkflowError):
                umr_studio.find_project_root(str(Path(temporary)))

    def test_cli_lifecycle_is_reproducible_and_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "tools").mkdir()
            (root / "docs").mkdir()
            (root / "AGENTS.md").write_text("test root\n", encoding="utf-8")
            (root / "tools" / "verify_umr_project_truth.py").write_text("raise SystemExit(0)\n", encoding="utf-8")
            (root / "docs" / "UMR_ACTIVE_PROJECT_STATE.md").write_text("test state\n", encoding="utf-8")
            reference = root / "reference.png"
            evidence = root / "evidence.json"
            reference.write_bytes(b"reference")
            evidence.write_text("{}\n", encoding="utf-8")
            script = SCRIPT_ROOT / "umr_studio.py"

            def run(*arguments: str) -> dict:
                result = subprocess.run(
                    [sys.executable, str(script), "--root", str(root), *arguments],
                    cwd=root,
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                return json.loads(result.stdout)

            initialized = run(
                "init-candidate",
                "--mob",
                "ocelot",
                "--name",
                "cli-v1",
                "--reference",
                str(reference),
            )
            candidate = initialized["manifest"]
            form_evidence = (root / candidate).parent / "form-comparison.png"
            form_evidence.write_bytes(b"comparison")
            for stage in umr_studio.STAGES:
                status = "in_progress" if stage == "model_build" else "passed"
                run(
                    "stage",
                    "--candidate",
                    candidate,
                    "--stage",
                    stage,
                    "--status",
                    status,
                    "--evidence",
                    str(evidence),
                )
            run(
                "form-review",
                "--candidate",
                candidate,
                "--decision",
                "approve",
                "--reviewer",
                "cli-test",
                "--rationale",
                "The CLI lifecycle stores explicit evidence.",
                "--evidence",
                str(form_evidence),
            )
            run(
                "stage",
                "--candidate",
                candidate,
                "--stage",
                "model_build",
                "--status",
                "passed",
                "--evidence",
                str(evidence),
            )
            report = run("qa", "--candidate", candidate, "--skip-truth")
            self.assertTrue(report["passed"])
            self.assertEqual(report["promotion"], "eligible_for_manual_review")
            self.assertEqual(report["next_actions"][0]["id"], "manual_promotion")
            self.assertFalse(report["runtime_promotion_performed"])

    def test_cli_json_transport_is_utf8_for_german_gate_messages(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "tools").mkdir()
            (root / "docs").mkdir()
            (root / "AGENTS.md").write_text("test root\n", encoding="utf-8")
            (root / "tools" / "verify_umr_project_truth.py").write_text("raise SystemExit(0)\n", encoding="utf-8")
            (root / "docs" / "UMR_ACTIVE_PROJECT_STATE.md").write_text("test state\n", encoding="utf-8")
            reference = root / "reference.png"
            reference.write_bytes(b"reference")
            script = SCRIPT_ROOT / "umr_studio.py"
            initialized = umr_studio.init_candidate(
                root,
                mob="ocelot",
                name="utf8-v1",
                references=[str(reference)],
                generator="manual",
                max_attempts=1,
            )
            result = subprocess.run(
                [sys.executable, str(script), "--root", str(root), "qa", "--candidate", initialized["manifest"], "--skip-truth"],
                cwd=root,
                capture_output=True,
                encoding="utf-8",
                check=False,
            )
            self.assertEqual(result.returncode, 1)
            self.assertIn("Begründung", result.stdout)
            self.assertNotIn("�", result.stdout)

    def test_cli_reject_path_is_fail_closed_and_preserves_runtime(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "tools").mkdir()
            (root / "docs").mkdir()
            (root / "AGENTS.md").write_text("test root\n", encoding="utf-8")
            (root / "tools" / "verify_umr_project_truth.py").write_text("raise SystemExit(0)\n", encoding="utf-8")
            (root / "docs" / "UMR_ACTIVE_PROJECT_STATE.md").write_text("test state\n", encoding="utf-8")
            reference = root / "reference.png"
            evidence = root / "form-comparison.png"
            reference.write_bytes(b"reference")
            evidence.write_bytes(b"comparison")
            script = SCRIPT_ROOT / "umr_studio.py"

            def run(*arguments: str, expected: int = 0) -> dict:
                result = subprocess.run(
                    [sys.executable, str(script), "--root", str(root), *arguments],
                    cwd=root,
                    capture_output=True,
                    encoding="utf-8",
                    check=False,
                )
                self.assertEqual(result.returncode, expected, result.stderr)
                return json.loads(result.stdout)

            initialized = run(
                "init-candidate",
                "--mob",
                "ocelot",
                "--name",
                "reject-v1",
                "--reference",
                str(reference),
            )
            candidate = initialized["manifest"]
            form_evidence = (root / candidate).parent / "form-comparison.png"
            form_evidence.write_bytes(evidence.read_bytes())
            rejected = run(
                "form-review",
                "--candidate",
                candidate,
                "--decision",
                "reject",
                "--reviewer",
                "cli-reject",
                "--rationale",
                "The form needs an isolated native-v3 revision.",
                "--evidence",
                str(form_evidence),
            )
            self.assertEqual(rejected["form_review"]["status"], "rejected")
            self.assertFalse(rejected["runtime_assets_changed"])
            report = run("qa", "--candidate", candidate, "--skip-truth", expected=1)
            self.assertFalse(report["passed"])
            self.assertEqual(report["promotion"], "blocked")
            form_check = next(item for item in report["checks"] if item["name"] == "form_review")
            self.assertIn("decision=reject; status=rejected; evidence=ok", form_check["detail"])
            self.assertEqual(report["next_actions"][0]["id"], "form_review")
            self.assertIn("native-v3-form-*", report["next_actions"][0]["action"])
            self.assertFalse(report["runtime_promotion_performed"])

    def test_toolchain_snapshot_reports_optional_python_modules(self) -> None:
        snapshot = umr_studio.toolchain_snapshot()
        self.assertEqual(set(snapshot["python_modules"]), {"numpy", "PIL", "nbtlib", "pytest"})
        for record in snapshot["python_modules"].values():
            self.assertIn("available", record)
            self.assertIn("source", record)

    def test_toolchain_probe_handles_inaccessible_installation_path(self) -> None:
        blocked = Mock(spec=Path)
        blocked.is_file.side_effect = PermissionError
        with patch.object(umr_studio.shutil, "which", return_value=None):
            record = umr_studio.locate_command("blockbench", paths=(blocked,))
            self.assertEqual(record, {"available": False, "path": None, "source": "access-denied"})
            fallback = SCRIPT_ROOT / "umr_studio.py"
            record = umr_studio.locate_command("blockbench", paths=(blocked, fallback))
            self.assertEqual(record, {"available": True, "path": str(fallback), "source": "known-path"})

    def test_png_dimensions_and_hash_are_recorded_without_copying(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            reference = root / "reference.png"
            reference.write_bytes(
                b"\x89PNG\r\n\x1a\n"
                + b"\x00\x00\x00\rIHDR"
                + (64).to_bytes(4, "big")
                + (32).to_bytes(4, "big")
                + b"\x08\x06\x00\x00\x00"
            )
            result = umr_studio.init_candidate(
                root,
                mob="ocelot",
                name="candidate-v1",
                references=["reference.png"],
                generator="manual",
                max_attempts=2,
            )
            self.assertEqual(result["candidate"]["form_review"]["status"], "pending")
            record = result["candidate"]["references"][0]
            self.assertEqual(record["dimensions"], {"width": 64, "height": 32})
            self.assertEqual(record["path"], "reference.png")
            self.assertFalse((root / "Modelle" / "Exports" / "umr-studio" / "ocelot" / "candidate-v1" / "reference.png").exists())

    def test_init_refuses_paid_generator_and_existing_candidate(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            reference = root / "reference.dat"
            reference.write_bytes(b"reference")
            with self.assertRaises(umr_studio.WorkflowError):
                umr_studio.init_candidate(
                    root,
                    mob="ocelot",
                    name="candidate-v1",
                    references=[str(reference)],
                    generator="meshy",
                    max_attempts=1,
                )
            umr_studio.init_candidate(
                root,
                mob="ocelot",
                name="candidate-v1",
                references=[str(reference)],
                generator="manual",
                max_attempts=1,
            )
            with self.assertRaises(umr_studio.WorkflowError):
                umr_studio.init_candidate(
                    root,
                    mob="ocelot",
                    name="candidate-v1",
                    references=[str(reference)],
                    generator="manual",
                    max_attempts=1,
                )

    def test_all_stages_with_evidence_pass_without_runtime_promotion(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            reference = root / "reference.dat"
            evidence = root / "evidence.json"
            reference.write_bytes(b"reference")
            evidence.write_text("{}\n", encoding="utf-8")
            result = umr_studio.init_candidate(
                root,
                mob="ocelot",
                name="candidate-v1",
                references=[str(reference)],
                generator="manual",
                max_attempts=1,
            )
            candidate = result["manifest"]
            candidate_evidence = (root / candidate).parent / "evidence.json"
            candidate_evidence.write_text("{}\n", encoding="utf-8")
            with self.assertRaises(umr_studio.WorkflowError) as premature_model:
                umr_studio.update_stage(
                    root,
                    candidate=candidate,
                    stage="model_build",
                    status="passed",
                    evidence=[str(evidence)],
                    note="must remain blocked before form review",
                )
            self.assertIn("genehmigten Form-Entscheidung", str(premature_model.exception))
            for stage in umr_studio.STAGES:
                status = "in_progress" if stage == "model_build" else "passed"
                umr_studio.update_stage(
                    root,
                    candidate=candidate,
                    stage=stage,
                    status=status,
                    evidence=[str(evidence)],
                    note="verified in unit test",
                )
            report = umr_studio.validate_candidate(root, candidate, run_truth_check=False)
            self.assertFalse(report["passed"])
            form_check = next(item for item in report["checks"] if item["name"] == "form_review")
            self.assertFalse(form_check["passed"])
            self.assertIn("status=pending; evidence=not_reviewed", form_check["detail"])
            self.assertEqual(report["next_actions"][0]["id"], "form_review")
            review = umr_studio.review_form(
                root,
                candidate=candidate,
                decision="approve",
                reviewer="unit-test",
                rationale="The comparison evidence is explicit and reproducible.",
                evidence=[str(candidate_evidence)],
            )
            self.assertEqual(review["form_review"]["status"], "approved")
            umr_studio.update_stage(
                root,
                candidate=candidate,
                stage="model_build",
                status="passed",
                evidence=[str(evidence)],
                note="form approved in unit test",
            )
            report = umr_studio.validate_candidate(root, candidate, run_truth_check=False)
            self.assertTrue(report["passed"])
            self.assertEqual(report["promotion"], "eligible_for_manual_review")
            self.assertFalse(report["runtime_promotion_performed"])
            self.assertEqual(report["next_actions"][0]["id"], "manual_promotion")
            self.assertTrue((root / "Modelle" / "Exports" / "umr-studio" / "ocelot" / "candidate-v1" / "qa-report.json").is_file())

    def test_form_review_requires_evidence_and_preserves_history(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            reference = root / "reference.dat"
            evidence = root / "comparison.png"
            reference.write_bytes(b"reference")
            evidence.write_bytes(b"evidence")
            result = umr_studio.init_candidate(
                root,
                mob="ocelot",
                name="candidate-v1",
                references=[str(reference)],
                generator="manual",
                max_attempts=1,
            )
            candidate = result["manifest"]
            candidate_evidence = (root / candidate).parent / "comparison.png"
            candidate_evidence.write_bytes(evidence.read_bytes())
            with self.assertRaises(umr_studio.WorkflowError):
                umr_studio.review_form(
                    root,
                    candidate=candidate,
                    decision="approve",
                    reviewer="unit-test",
                    rationale="missing evidence should fail",
                    evidence=[],
                )
            with self.assertRaises(umr_studio.WorkflowError) as outside:
                umr_studio.review_form(
                    root,
                    candidate=candidate,
                    decision="reject",
                    reviewer="unit-test",
                    rationale="external evidence must fail",
                    evidence=[str(evidence)],
                )
            self.assertIn("Form-Evidenz liegt ausserhalb", str(outside.exception))
            rejected = umr_studio.review_form(
                root,
                candidate=candidate,
                decision="reject",
                reviewer="unit-test",
                rationale="The native silhouette still needs a form revision.",
                evidence=[str(candidate_evidence)],
            )
            self.assertEqual(rejected["form_review"]["status"], "rejected")
            rejected_report = umr_studio.validate_candidate(root, candidate, run_truth_check=False)
            rejected_check = next(item for item in rejected_report["checks"] if item["name"] == "form_review")
            self.assertIn("decision=reject; status=rejected; evidence=ok", rejected_check["detail"])
            approved = umr_studio.review_form(
                root,
                candidate=candidate,
                decision="approve",
                reviewer="unit-test",
                rationale="A later review approved the explicitly supplied comparison.",
                evidence=[str(candidate_evidence)],
            )
            self.assertEqual(len(approved["form_review"]["history"]), 2)
            self.assertFalse(approved["runtime_assets_changed"])
            manifest_path = root / candidate
            original_manifest = manifest_path.read_text(encoding="utf-8")
            tampered_manifest = json.loads(original_manifest)
            tampered_manifest["form_review"]["evidence"][0]["path"] = "comparison.png"
            tampered_manifest["form_review"]["evidence"][0]["sha256"] = umr_studio.sha256_file(evidence)
            umr_studio.atomic_write_json(manifest_path, tampered_manifest)
            external_report = umr_studio.validate_candidate(root, candidate, run_truth_check=False)
            external_form_check = next(item for item in external_report["checks"] if item["name"] == "form_review")
            self.assertFalse(external_form_check["passed"])
            self.assertIn("evidence=missing/changed", external_form_check["detail"])
            manifest_path.write_text(original_manifest, encoding="utf-8")
            candidate_evidence.write_bytes(b"tampered")
            report = umr_studio.validate_candidate(root, candidate, run_truth_check=False)
            form_check = next(item for item in report["checks"] if item["name"] == "form_review")
            self.assertFalse(form_check["passed"])
            self.assertFalse(report["passed"])
            self.assertEqual(report["next_actions"][0]["id"], "form_review")

    def test_mcp_dispatch_exposes_only_local_tools(self) -> None:
        initialized = umr_mcp_server.dispatch(
            {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "test", "version": "0"}},
            }
        )
        self.assertEqual(initialized["result"]["protocolVersion"], "2025-06-18")
        self.assertEqual(initialized["result"]["serverInfo"]["name"], "umr-studio-local")
        discovered = umr_mcp_server.dispatch({"jsonrpc": "2.0", "id": 5, "method": "server/discover", "params": {"_meta": {}}})
        self.assertEqual(discovered["result"]["resultType"], "complete")
        self.assertIn("2026-07-28", discovered["result"]["supportedVersions"])
        listed = umr_mcp_server.dispatch({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        self.assertEqual(listed["result"]["resultType"], "complete")
        names = {tool["name"] for tool in listed["result"]["tools"]}
        self.assertEqual(
            names,
            {
                "umr_project_inspect",
                "umr_toolchain_doctor",
                "umr_candidate_init",
                "umr_candidate_stage",
                "umr_candidate_form_review",
                "umr_candidate_qa",
            },
        )
        for tool in listed["result"]["tools"]:
            self.assertEqual(tool["outputSchema"]["type"], "object")
            self.assertIn("readOnlyHint", tool["annotations"])
        qa_tool = next(tool for tool in listed["result"]["tools"] if tool["name"] == "umr_candidate_qa")
        self.assertIn("confirm_write", qa_tool["inputSchema"]["required"])
        form_tool = next(tool for tool in listed["result"]["tools"] if tool["name"] == "umr_candidate_form_review")
        self.assertEqual(
            set(form_tool["inputSchema"]["required"]),
            {"candidate", "decision", "reviewer", "rationale", "evidence", "confirm_write"},
        )

    def test_mcp_form_review_lifecycle_preserves_candidate_boundary(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "tools").mkdir()
            (root / "docs").mkdir()
            (root / "AGENTS.md").write_text("test root\n", encoding="utf-8")
            (root / "tools" / "verify_umr_project_truth.py").write_text("raise SystemExit(0)\n", encoding="utf-8")
            (root / "docs" / "UMR_ACTIVE_PROJECT_STATE.md").write_text("test state\n", encoding="utf-8")
            reference = root / "reference.dat"
            reference.write_bytes(b"reference")

            initialized = umr_mcp_server.dispatch(
                {
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "tools/call",
                    "params": {
                        "name": "umr_candidate_init",
                        "arguments": {
                            "root": str(root),
                            "mob": "ocelot",
                            "name": "mcp-v1",
                            "references": [str(reference)],
                            "generator": "manual",
                            "max_attempts": 1,
                            "confirm_write": True,
                        },
                    },
                }
            )
            self.assertFalse(initialized["result"]["isError"])
            candidate = initialized["result"]["structuredContent"]["manifest"]
            candidate_evidence = (root / candidate).parent / "form-comparison.png"
            candidate_evidence.write_bytes(b"comparison")

            approved = umr_mcp_server.dispatch(
                {
                    "jsonrpc": "2.0",
                    "id": 2,
                    "method": "tools/call",
                    "params": {
                        "name": "umr_candidate_form_review",
                        "arguments": {
                            "root": str(root),
                            "candidate": candidate,
                            "decision": "approve",
                            "reviewer": "mcp-test",
                            "rationale": "MCP lifecycle evidence is inside the candidate.",
                            "evidence": [str(candidate_evidence)],
                            "confirm_write": True,
                        },
                    },
                }
            )
            self.assertFalse(approved["result"]["isError"])
            self.assertEqual(approved["result"]["structuredContent"]["form_review"]["status"], "approved")

            outside = root / "outside.png"
            outside.write_bytes(b"outside")
            refused = umr_mcp_server.dispatch(
                {
                    "jsonrpc": "2.0",
                    "id": 3,
                    "method": "tools/call",
                    "params": {
                        "name": "umr_candidate_form_review",
                        "arguments": {
                            "root": str(root),
                            "candidate": candidate,
                            "decision": "reject",
                            "reviewer": "mcp-test",
                            "rationale": "External evidence must remain rejected.",
                            "evidence": [str(outside)],
                            "confirm_write": True,
                        },
                    },
                }
            )
            self.assertTrue(refused["result"]["isError"])
            self.assertIn("Form-Evidenz liegt ausserhalb", refused["result"]["structuredContent"]["error"])
            _, manifest = umr_studio.load_candidate(root, candidate)
            self.assertEqual(manifest["form_review"]["status"], "approved")
            self.assertEqual(len(manifest["form_review"]["history"]), 1)

    def test_mcp_write_guard_and_unknown_tool_are_explicit(self) -> None:
        refused = umr_mcp_server.dispatch(
            {
                "jsonrpc": "2.0",
                "id": 3,
                "method": "tools/call",
                "params": {"name": "umr_candidate_init", "arguments": {"confirm_write": False}},
            }
        )
        self.assertTrue(refused["result"]["isError"])
        self.assertIn("confirm_write=true", refused["result"]["structuredContent"]["error"])

        form_refused = umr_mcp_server.dispatch(
            {
                "jsonrpc": "2.0",
                "id": 6,
                "method": "tools/call",
                "params": {"name": "umr_candidate_form_review", "arguments": {"confirm_write": False}},
            }
        )
        self.assertTrue(form_refused["result"]["isError"])
        self.assertIn("confirm_write=true", form_refused["result"]["structuredContent"]["error"])

        unknown = umr_mcp_server.dispatch(
            {
                "jsonrpc": "2.0",
                "id": 4,
                "method": "tools/call",
                "params": {"name": "umr_not_a_tool", "arguments": {}},
            }
        )
        self.assertEqual(unknown["error"]["code"], -32602)

    def test_mcp_stdio_transport_roundtrip(self) -> None:
        server = SCRIPT_ROOT / "umr_mcp_server.py"
        requests = [
            {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {
                    "protocolVersion": "2025-06-18",
                    "capabilities": {},
                    "clientInfo": {"name": "stdio-test", "version": "0"},
                },
            },
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
            {
                "jsonrpc": "2.0",
                "id": 3,
                "method": "tools/call",
                "params": {"name": "umr_candidate_form_review", "arguments": {"confirm_write": False}},
            },
        ]
        result = subprocess.run(
            [sys.executable, str(server)],
            input="\n".join(json.dumps(request) for request in requests) + "\n",
            capture_output=True,
            encoding="utf-8",
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        responses = [json.loads(line) for line in result.stdout.splitlines() if line.strip()]
        self.assertEqual([response["id"] for response in responses], [1, 2, 3])
        self.assertEqual(responses[0]["result"]["serverInfo"]["name"], "umr-studio-local")
        self.assertIn("umr_candidate_form_review", {tool["name"] for tool in responses[1]["result"]["tools"]})
        self.assertIn("prüfen", result.stdout)
        self.assertNotIn("�", result.stdout)
        self.assertTrue(responses[2]["result"]["isError"])


if __name__ == "__main__":
    unittest.main()
