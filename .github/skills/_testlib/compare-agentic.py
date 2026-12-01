#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Copyright 2026 Canonical Ltd.
"""Set the agentic skill arm beside the docs-only control arm, task by task.

Reads two slim summaries written by run-agentic.sh (the skill arm's
results/<date>-agentic-<model>.json and the control arm's
results/<date>-agentic-docs-only-<model>.json) and prints a Markdown table
of pass/score, turns, tokens and wall time per task, with a verdict:

  skill loses    the skill arm failed a task the docs-only arm passed.
                 Treated as a bug (exit 1): read both transcripts.
  docs suffice   both passed and docs-only cost no more AND took no more
                 wall time: the skill content for this task is a candidate
                 to trim, or the gap is already closed upstream.
  skill earns    docs-only failed where the skill passed.
  skill cheaper  both passed and the skill cost no more AND took no more
                 wall time.
  mixed          both passed; each arm won on one of cost and time.
  both fail      neither arm passed.

Cost, not tokens, drives the verdicts. The CLI's nominal total_cost_usd
(nothing is billed on the subscription lane) covers every model the run
used, including subagents and WebFetch's page summarizer. The token column
covers the main thread only (uncached input, output, cache reads and cache
writes), and the docs-only agent hands much of its reading to subagents
and WebFetch, so tokens understate that arm. Summaries written before cache
writes were recorded under-count by that term; the table marks them `*`.

Usage:
  compare-agentic.py --skill S.json --docs D.json
  compare-agentic.py --results-dir <suite>/tests/results [--model M]
      (picks the newest canonical summary of each arm for the model)
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys

SUFFIX = " [docs-only]"


def load(path: str) -> dict:
    with open(path) as fh:
        return json.load(fh)


def newest(results_dir: str, arm: str, model: str) -> str | None:
    pattern = os.path.join(results_dir, f"*-{arm}-{model}.json")
    names = sorted(glob.glob(pattern))
    if arm == "agentic":
        # "*-agentic-<model>" also matches nothing of the docs-only arm,
        # whose files read "-agentic-docs-only-"; guard anyway.
        names = [n for n in names if "-agentic-docs-only-" not in n]
    names = [n for n in names if re.match(r"\d{4}-\d{2}-\d{2}-", os.path.basename(n))]
    return names[-1] if names else None


def tokens(case: dict) -> tuple[int | None, bool]:
    """Total tokens and whether cache writes were missing from the record."""
    t = ((case.get("agent") or {}).get("tokens")) or None
    if not t:
        return None, False
    parts = sum(int(t.get(k) or 0) for k in ("prompt", "completion", "cached", "cache_write"))
    return parts, "cache_write" not in t


def fmt_n(n: int | None) -> str:
    if n is None:
        return "–"
    if n >= 1_000_000:
        return f"{n / 1_000_000:.2f}M"
    if n >= 1_000:
        return f"{n / 1_000:.0f}k"
    return str(n)


def fmt_c(usd: float | None) -> str:
    return "–" if usd is None else f"${usd:.2f}"


def fmt_s(ms: int | None) -> str:
    return "–" if ms is None else f"{ms / 1000:.0f}s"


def pct(a: float | None, b: float | None) -> str:
    if not a or b is None:
        return ""
    return f" ({(b - a) / a * 100:+.0f}%)"


def verdict(s: dict | None, d: dict | None) -> str:
    if s is None or d is None:
        return "unmatched"
    sp, dp = s.get("passed"), d.get("passed")
    if not sp and dp:
        return "**skill loses**"
    if sp and not dp:
        return "skill earns"
    if not sp and not dp:
        return "both fail"
    sc, dc = s.get("cost"), d.get("cost")
    sw = (s.get("agent") or {}).get("duration_ms")
    dw = (d.get("agent") or {}).get("duration_ms")
    if None in (sc, dc, sw, dw):
        return "both pass"
    if dc <= sc and dw <= sw:
        return "docs suffice"
    if sc <= dc and sw <= dw:
        return "skill cheaper"
    return "mixed"


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--skill", help="skill-arm summary JSON")
    p.add_argument("--docs", help="docs-only-arm summary JSON")
    p.add_argument("--results-dir", help="pick the newest summary of each arm here")
    p.add_argument("--model", default="claude-sonnet-4-6")
    args = p.parse_args()

    skill_path, docs_path = args.skill, args.docs
    if args.results_dir:
        skill_path = skill_path or newest(args.results_dir, "agentic", args.model)
        docs_path = docs_path or newest(args.results_dir, "agentic-docs-only", args.model)
    if not skill_path or not docs_path:
        print(
            "error: need both arms' summaries "
            f"(skill: {skill_path or 'none found'}, docs-only: {docs_path or 'none found'}); "
            "run `make eval-agentic` and `make eval-agentic-docs-only` first",
            file=sys.stderr,
        )
        return 2

    skill, docs = load(skill_path), load(docs_path)
    s_cases = {c["description"]: c for c in skill.get("cases") or []}
    d_cases = {c["description"].removesuffix(SUFFIX): c for c in docs.get("cases") or []}
    names = list(s_cases) + [n for n in d_cases if n not in s_cases]

    print(f"Skill arm: `{os.path.basename(skill_path)}` "
          f"({skill['meta'].get('passed')}/{skill['meta'].get('total_cases')})")
    print(f"Docs-only arm: `{os.path.basename(docs_path)}` "
          f"({docs['meta'].get('passed')}/{docs['meta'].get('total_cases')})")
    snap = docs["meta"].get("docs_snapshot") or {}
    if snap:
        full = snap.get("llms-full.txt") or {}
        print(f"Docs snapshot: llms-full.txt {full.get('bytes')} B, "
              f"sha256 {str(full.get('sha256'))[:12]}")
    print()
    print("| Task | Skill | Docs-only | Turns (S → D) | Cost (S → D) | Wall (S → D) "
          "| Main-thread tokens (S → D) | Verdict |")
    print("|---|---|---|---|---|---|---|---|")

    losses = 0
    marked = False
    tot = {"st": 0, "dt": 0, "sw": 0, "dw": 0, "sc": 0.0, "dc": 0.0}
    for name in names:
        s, d = s_cases.get(name), d_cases.get(name)
        v = verdict(s, d)
        losses += v == "**skill loses**"
        task = name.split(" — ")[0]

        def cell(c: dict | None) -> str:
            if c is None:
                return "–"
            return ("pass" if c.get("passed") else "FAIL") + f" {c.get('score') or 0:.2f}"

        sa, da = (s or {}).get("agent") or {}, (d or {}).get("agent") or {}
        st, s_old = tokens(s) if s else (None, False)
        dt, d_old = tokens(d) if d else (None, False)
        star_s = "*" if s_old else ""
        star_d = "*" if d_old else ""
        marked |= s_old or d_old
        sw, dw = sa.get("duration_ms"), da.get("duration_ms")
        sc, dc = (s or {}).get("cost"), (d or {}).get("cost")
        for k, val in (("st", st), ("dt", dt), ("sw", sw), ("dw", dw), ("sc", sc), ("dc", dc)):
            tot[k] += val or 0
        print(
            f"| {task} | {cell(s)} | {cell(d)} "
            f"| {sa.get('num_turns', '–')} → {da.get('num_turns', '–')} "
            f"| {fmt_c(sc)} → {fmt_c(dc)}{pct(sc, dc)} "
            f"| {fmt_s(sw)} → {fmt_s(dw)}{pct(sw, dw)} "
            f"| {fmt_n(st)}{star_s} → {fmt_n(dt)}{star_d}{pct(st, dt)} | {v} |"
        )
    print(
        f"| **total** | {skill['meta'].get('passed')}/{skill['meta'].get('total_cases')} "
        f"| {docs['meta'].get('passed')}/{docs['meta'].get('total_cases')} | "
        f"| {fmt_c(tot['sc'])} → {fmt_c(tot['dc'])}{pct(tot['sc'], tot['dc'])} "
        f"| {fmt_s(tot['sw'])} → {fmt_s(tot['dw'])}{pct(tot['sw'], tot['dw'])} "
        f"| {fmt_n(tot['st'])} → {fmt_n(tot['dt'])}{pct(tot['st'], tot['dt'])} | |"
    )
    if marked:
        print("\n`*` summary predates cache-write recording; its token total is low by that term.")
    if losses:
        print(f"\n{losses} task(s) where the skill loses to the docs: treat as bugs and read both transcripts.")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
