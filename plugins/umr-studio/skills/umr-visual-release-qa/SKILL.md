---
name: umr-visual-release-qa
description: Run fail-closed UMR visual, runtime, performance and release checks before promoting a model or gameplay change; use for final candidate review, builds, client captures or release preparation.
---

# UMR visual release QA

This is the final gate for a candidate. It combines deterministic checks with explicit manual evidence and never performs runtime promotion itself.

## Gate order

1. Run `python tools/verify_umr_project_truth.py` and `python plugins/umr-studio/scripts/umr_studio.py qa --candidate <path>`.
2. Verify reference, model, surface, rig/animation and gameplay stages each have current evidence hashes, and require an explicit form decision. Record it with `form-review` (or MCP `umr_candidate_form_review`) using a reviewer, rationale and hashed comparison evidence; `approve` is not a runtime promotion.
3. Run focused Python tests for changed tools, then the applicable Gradle task (`compileJava`, `runData`, `runGameTestServer` or `clean build`).
4. Inspect the actual Forge client: load a world, view idle and movement, trigger attacks, check held items, F3+B hitboxes, reload and save/quit. A log without a visual capture is not a visual pass.
5. Check dedicated-server loading and client-only class boundaries when Java or renderer code changed.
6. Run `tools/verify_release_jar.py` for release artefacts. Preserve the current production resource until a separate explicit promotion decision.

## Required evidence

Keep a report with command lines, pass/fail/skipped output, model and texture hashes, front/side/movement captures, attack timing, hitbox notes, performance observations and known skipped checks. Mark a check as skipped rather than passing it when a client, editor or GPU is unavailable.

The local runner writes `qa-report.json` only inside the candidate directory. The report includes structured `next_actions` for every failed gate. Its successful result is `eligible_for_manual_review`, never `promoted`.

## Failure policy

Any changed reference hash, missing evidence, truth-check failure, failed build, missing runtime file, seam, wrong forward axis, client crash or unverified manual gate blocks promotion. Do not hide failures by regenerating variants or lowering the acceptance criteria.

An absent, pending or rejected form decision is an unverified manual gate. The
runner must report `form_review` as failed until an explicit, evidence-backed
approval exists; the decision history remains in the candidate manifest.

## Handoff

Give the user the report path, exact passed/failed/skipped checks and the smallest next action. Never describe an unrun client check as completed.
