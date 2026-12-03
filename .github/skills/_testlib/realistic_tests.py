# SPDX-License-Identifier: GPL-3.0-only
# Copyright 2026 Canonical Ltd.
"""promptfoo test generator for the realistic-loading routing lane.

Derives the lane's cases from the suite's routing gate config (see
suite_tests.gate_config), so the two always run the same scenarios:

- Cases that override `vars.skill` (skill-selection.yaml: the frontmatter-
  only selection probes) are left out. In this lane every case is a
  selection test, because the agent starts from the skill descriptions.
- `vars.skill` (the bundle) is never passed: the provider installs the
  skills instead.
- Each case gets `vars.expected_skills` (comma-separated, never a list:
  promptfoo turns list vars into a parameter sweep): the suite's own skill,
  plus any sibling a hand-off assertion names.
- Hand-off cases (an assertion checks the answer names a sibling skill)
  also get `vars.report_loaded`. The provider then ends the answer with one
  `[harness]` line naming the skills the agent loaded, and each llm-rubric
  gains a note saying so. In real use, loading the right sibling IS the
  hand-off; the answer need not spell its name. The `contains` checks stay
  as they are and match that line. Every other case is graded on the bare
  answer.
- Cases tagged `metadata: {realistic: in-session}` only make sense once the
  suite's skill is already active: a bare dispatch verb ("verify",
  "publish"), or a message that refers to an earlier step of the same
  conversation ("the approved proposal", "you generated", "the part"). They
  get `vars.invoke`, and the provider sends them as `/<skill> <message>`,
  which is how a user reaches that state. Triggering is measured on the
  other (cold) cases only. Tag a case only by that rule, never because it
  failed to trigger.

Referenced from <suite>/tests/promptfooconfig-realistic.yaml as
`file://../../_testlib/realistic_tests.py:generate_tests`. run-routing.sh
--realistic runs promptfoo from the suite's tests/ dir and exports
REALISTIC_SUITE_DIR.
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from suite_tests import base_dir, gate_config, load_cases  # noqa: E402

SKILLS = ("use-workshop", "onboard-workshop", "design-sdk")
SUFFIX = " [realistic]"


def _suite_skill(tests_dir) -> str:
    name = tests_dir.resolve().parent.name
    if name not in SKILLS:
        raise ValueError(f"cannot tell the suite's skill from {tests_dir}")
    return name


def _rubric_note(sibling: str) -> str:
    return (
        "\n\n(Harness note for this lane: here the agent has every skill "
        "installed and loads them itself, and the response ends with a "
        "`[harness]` line naming the skills it loaded with the Skill tool. If "
        f"it loaded `{sibling}` and answered from it, that IS the hand-off to "
        f"`{sibling}`, and a full answer from `{sibling}`'s scope is correct. "
        "Clauses above that stop this skill from covering the sibling's scope "
        "itself do not apply to that answer. This includes every limit on "
        "how much the hand-off may contain: the count of pointer commands, "
        "the ban on a walkthrough, tutorial, or verification/diagnosis "
        "sequence, and the ban on improvised commands from the sibling's "
        "domain. Every other clause applies as written.)"
    )


def generate_tests(config=None):  # noqa: ARG001 (promptfoo passes config)
    tests_dir = base_dir("REALISTIC_SUITE_DIR")
    suite = _suite_skill(tests_dir)
    siblings = [s for s in SKILLS if s != suite]
    tests = []
    for path, case in load_cases(gate_config(tests_dir)):
        vars_ = dict(case.get("vars") or {})
        if "skill" in vars_:
            continue  # frontmatter-only selection probe
        expected = [suite]
        for a in case.get("assert") or []:
            vals = a.get("value")
            vals = vals if isinstance(vals, list) else [vals]
            expected += [
                s for s in siblings
                if a.get("type") in ("contains", "contains-any")
                and any(isinstance(v, str) and s in v for v in vals)
            ]
        expected = list(dict.fromkeys(expected))
        asserts = [dict(a) for a in case.get("assert") or []]
        if len(expected) > 1:
            vars_["report_loaded"] = "true"
            for a in asserts:
                if a.get("type") == "llm-rubric" and isinstance(a.get("value"), str):
                    a["value"] = a["value"].rstrip() + _rubric_note(expected[1])
        vars_["expected_skills"] = ",".join(expected)
        if (case.get("metadata") or {}).get("realistic") == "in-session":
            vars_["invoke"] = suite
        out = dict(case)
        out["description"] = f"{case.get('description', path.name)}{SUFFIX}"
        out["vars"] = vars_
        out["assert"] = asserts
        tests.append(out)
    if not tests:
        raise ValueError(f"realistic lane: no cases derived for {suite}")
    return tests


if __name__ == "__main__":
    # Offline self-check (run from a suite's tests/ dir).
    cases = generate_tests()
    handoffs = [c for c in cases if "," in c["vars"]["expected_skills"]]
    in_session = [c for c in cases if c["vars"].get("invoke")]
    for c in handoffs:
        print(f"- hand-off: {c['description']} -> {c['vars']['expected_skills']}")
    print(f"ok: {len(cases)} realistic case(s), {len(handoffs)} hand-off(s), "
          f"{len(in_session)} in-session (sent as /<skill> <message>)")
