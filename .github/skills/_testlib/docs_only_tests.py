# SPDX-License-Identifier: GPL-3.0-only
# Copyright 2026 Canonical Ltd.
"""promptfoo test generator for the agentic docs-only control arm.

The docs-only arm runs the SAME tasks as the skill arm, with no skill
installed, so its pass rate, tokens, turns and wall time can be set beside
the skill's (Wix's "a skill that loses to the docs is a bug"). To stay in
sync it never keeps its own task list: it reads the `tests:` list of the
skill arm's `promptfooconfig.yaml` in the current directory (run-agentic.sh
runs promptfoo from the suite's agentic/ dir) and loads those task files.

Only wording that names the skill is rewritten, through REWRITES below.
Assertions are otherwise unchanged, including ones that encode the skill's
preferred procedure: a docs-only miss on such an assertion is a finding to
read, not something to relax here.

Any task prompt or llm-rubric that still mentions a skill after the
rewrites is a hard error, so a new task that names the skill fails loudly
instead of quietly handing the docs-only agent a dangling pointer.

Referenced from promptfooconfig-docs-only.yaml as
`file://../../../_testlib/docs_only_tests.py:generate_tests`.
"""

from __future__ import annotations

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from suite_tests import base_dir, load_cases  # noqa: E402

SKILL_CONFIG = "promptfooconfig.yaml"

# (pattern, replacement). Applied in order to every task prompt and every
# llm-rubric value.
REWRITES: list[tuple[re.Pattern[str], str]] = [
    # Task prompts: "Use the use-workshop skill's guidance for X" -> docs.
    (re.compile(r"Use the [\w-]+ skill's guidance for"),
     "Use the Workshop documentation for"),
]

LEFTOVER = re.compile(r"\bskills?\b", re.IGNORECASE)


def _rewrite(text: str) -> str:
    for pattern, repl in REWRITES:
        text = pattern.sub(repl, text)
    return text


def generate_tests(config=None):  # noqa: ARG001 (promptfoo passes config)
    base = base_dir("AGENTIC_SUITE_DIR")
    tests = []
    problems = []
    for path, case in load_cases(base / SKILL_CONFIG):
        desc = case.get("description", path.name)
        vars_ = dict(case.get("vars") or {})
        if "task" in vars_:
            vars_["task"] = _rewrite(str(vars_["task"]))
            if LEFTOVER.search(vars_["task"]):
                problems.append(f"{desc}: task prompt still mentions a skill")
        # promptfoo resolves a relative `fixture` against the repo root
        # via AGENTIC_REPO_ROOT, so fixtures need no rewriting.
        asserts = []
        for a in case.get("assert") or []:
            a = dict(a)
            if a.get("type") == "llm-rubric" and isinstance(a.get("value"), str):
                a["value"] = _rewrite(a["value"])
                if LEFTOVER.search(a["value"]):
                    problems.append(f"{desc}: llm-rubric still mentions a skill")
            asserts.append(a)
        out = dict(case)
        out["description"] = f"{desc} [docs-only]"
        out["vars"] = vars_
        out["assert"] = asserts
        tests.append(out)
    if problems:
        raise ValueError(
            "docs-only arm: add a REWRITES rule in _testlib/docs_only_tests.py for:\n  "
            + "\n  ".join(problems)
        )
    return tests


if __name__ == "__main__":
    # Offline self-check (run from a suite's agentic/ dir): print what the
    # generator would hand promptfoo, and fail on leftover skill mentions.
    import json

    cases = generate_tests()
    for c in cases:
        print(f"- {c['description']}")
    if "--dump" in sys.argv:
        print(json.dumps(cases, indent=2))
    print(f"ok: {len(cases)} docs-only task(s), no skill mentions left")
