#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Copyright 2026 Canonical Ltd.
"""Reduce a promptfoo eval output JSON to a slim, commit-safe summary.

Drops full model outputs and prompts (multi-MB). Keeps:
  - meta: model, date, provider, totals, tokens, cost
  - cases: per-case description, pass/fail, failed-assertion details only,
    plus (agentic runs only) turns, tokens, wall time and tool counts from
    the provider's metadata, which compare-arms.py sets side by side
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path


def slim_assertion(component: dict) -> dict:
    """Reduce one assertion result to its essentials."""
    a = component.get("assertion") or {}
    return {
        "type": a.get("type"),
        "value": a.get("value"),
        "passed": bool(component.get("pass", False)),
        "reason": (component.get("reason") or "")[:500],
    }


def slim_case(result: dict) -> dict:
    tc = result.get("testCase") or {}
    grading = result.get("gradingResult") or {}
    components = grading.get("componentResults") or []
    passed = bool(result.get("success", False))

    out: dict = {
        "description": tc.get("description"),
        "passed": passed,
        "score": result.get("score"),
        "latency_ms": result.get("latencyMs"),
        "cost": round(result.get("cost") or 0, 6),
    }
    if not passed:
        # Only record assertion details when the case failed; reduces noise.
        out["failed_assertions"] = [
            slim_assertion(c) for c in components if not c.get("pass", True)
        ]
        out["failure_reason"] = (grading.get("reason") or "")[:500]
    # promptfoo's per-case `error` field doubles as the assertion-failure reason,
    # so it is only a *true* infra error (auth/network/rate-limit) when the case
    # never reached grading (no component results). Capture it only then —
    # otherwise `failure_reason` above already covers it.
    if result.get("error") and not components:
        out["error"] = (result.get("error") or "")[:500]
    # Agentic provider metadata: the efficiency side of a skill-vs-docs
    # comparison (completion alone hides a skill that costs more than it saves).
    meta = (result.get("response") or {}).get("metadata") or {}
    digest = meta.get("digest")
    if isinstance(digest, dict):
        tools: dict[str, int] = {}
        for name in digest.get("tools_used") or []:
            tools[name] = tools.get(name, 0) + 1
        out["agent"] = {
            "duration_ms": meta.get("duration_ms"),
            "timed_out": meta.get("timed_out"),
            "num_turns": digest.get("num_turns"),
            "tokens": digest.get("tokens"),
            "tool_calls": dict(sorted(tools.items())),
            "skills": meta.get("skills"),
            "skills_invoked": digest.get("skills_invoked"),
            "files_read": [
                # Keep the path from the skill root on: the sandbox prefix
                # differs per run and only adds noise.
                f.split("/.claude/skills/", 1)[-1] for f in (digest.get("files_read") or [])
            ],
        }
        vars_ = result.get("vars") or tc.get("vars") or {}
        expected = vars_.get("expected_skills") or ""
        if expected:
            want = {s for s in expected.split(",") if s}
            got = {str(s).split(":")[-1] for s in (digest.get("skills_invoked") or [])}
            out["agent"]["expected_skills"] = sorted(want)
            if meta.get("invoked_by_user") or vars_.get("invoke"):
                # Sent as `/<skill> <message>`: the user loaded the skill,
                # so this case says nothing about triggering.
                out["agent"]["invoked_by_user"] = meta.get("invoked_by_user") or vars_.get("invoke")
                out["agent"]["triggered"] = None
            else:
                out["agent"]["triggered"] = bool(want & got)
    return out


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--raw", required=True, help="Raw promptfoo JSON output path")
    p.add_argument("--model", required=True, help="Model id (for meta block)")
    p.add_argument(
        "--provider",
        default="anthropic:messages",
        help="Provider namespace for the meta block (e.g. openrouter)",
    )
    p.add_argument("--out", required=True, help="Slim summary output path")
    p.add_argument(
        "--extra-meta",
        default="{}",
        help="JSON object merged into the meta block (e.g. the agentic arm)",
    )
    args = p.parse_args()

    raw = json.loads(Path(args.raw).read_text())
    results_block = raw.get("results") or {}
    cases = results_block.get("results") or []

    stats = results_block.get("stats") or {}
    token_usage = stats.get("tokenUsage") or {}

    passed = sum(1 for c in cases if c.get("success"))
    failed = len(cases) - passed
    # `errors` is a subset of `failed`: cases that didn't produce a gradeable
    # response at all (API/auth/network). Prefer promptfoo's own count; fall
    # back to cases that errored *without* reaching grading (a bare per-case
    # `error` also fires on ordinary assertion failures, so it can't be counted
    # directly).
    errors = stats.get("errors")
    if errors is None:
        errors = sum(
            1
            for c in cases
            if c.get("error")
            and not ((c.get("gradingResult") or {}).get("componentResults"))
        )

    # Copilot-lane cases carry their real spend in response metadata (premium
    # allowance, not USD); total it so a row can quote what the run cost.
    copilot_meta = [
        (c.get("response") or {}).get("metadata") or {}
        for c in cases
        if ((c.get("response") or {}).get("metadata") or {}).get("auth") == "copilot"
    ]

    summary = {
        "meta": {
            "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "model": args.model,
            "provider": args.provider,
            "total_cases": len(cases),
            "passed": passed,
            "failed": failed,
            "errors": errors,
            "pass_rate": round(passed / len(cases), 4) if cases else 0,
            "tokens": {
                "total": token_usage.get("total"),
                "prompt": token_usage.get("prompt"),
                "completion": token_usage.get("completion"),
                "cached": token_usage.get("cached"),
            },
            "cost_usd": round(sum((c.get("cost") or 0) for c in cases), 4),
        },
        "cases": [slim_case(c) for c in cases],
    }
    trig = [((c.get("agent") or {}).get("triggered"), c.get("passed")) for c in summary["cases"]
            if "triggered" in (c.get("agent") or {})]
    if trig:
        cold = [(t, ok) for t, ok in trig if t is not None]
        summary["meta"]["triggering"] = {
            "cold_cases": len(cold),
            "triggered": sum(1 for t, _ in cold if t),
            "passed_when_triggered": sum(1 for t, ok in cold if t and ok),
            "passed_when_not": sum(1 for t, ok in cold if not t and ok),
            "in_session_cases": len(trig) - len(cold),
            "in_session_passed": sum(1 for t, ok in trig if t is None and ok),
        }
    summary["meta"].update(json.loads(args.extra_meta))
    if copilot_meta:
        summary["meta"]["copilot"] = {
            "served_models": sorted(
                {m.get("served_model") for m in copilot_meta if m.get("served_model")}
            ),
            "premium_requests": sum(m.get("premium_requests") or 0 for m in copilot_meta),
            "ai_credits": round(sum(m.get("ai_credits") or 0 for m in copilot_meta), 2),
        }

    Path(args.out).write_text(json.dumps(summary, indent=2) + "\n")
    err_note = f", {errors} errored" if errors else ""
    print(
        f"Summary: {passed}/{len(cases)} passed "
        f"({summary['meta']['pass_rate'] * 100:.2f}%){err_note} "
        f"-> {args.out}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
