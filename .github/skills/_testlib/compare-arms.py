#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Copyright 2026 Canonical Ltd.
"""Set two eval arms' slim summaries side by side, case by case.

Two uses today:

  agentic   A = the skill arm (results/<date>-agentic-<model>.json),
            B = the docs-only control arm (...-agentic-docs-only-<model>.json).
  routing   A = the realistic-loading lane (...-routing-realistic-claude-cli-<model>.json),
            B = the bundle gate (...-routing-claude-cli-<model>.json).

Cases are matched by description, with any bracketed arm suffix such as
" [docs-only]" or " [realistic]" stripped. Each case gets a verdict:

  A loses       A failed a case B passed. Exit 1: for agentic, a skill that
                loses to the docs is a bug; for routing, the skill's content
                works when always-on but not when the agent loads it itself
                (wrong skill or none loaded, or the needed file never read).
  B suffices    both passed and B cost no more AND took no more wall time.
  A earns       B failed where A passed.
  A cheaper     both passed and A cost no more AND took no more wall time.
  mixed         both passed; each arm won on one of cost and time.
  both fail     neither arm passed.

Cost, not tokens, drives the verdicts. The CLI's nominal total_cost_usd
(nothing is billed on the subscription lane) covers every model a run used,
including subagents and WebFetch's page summarizer; the token column covers
the main thread only. Wall time is the agent's own duration where recorded,
else promptfoo's latency. When arm A recorded which skills it loaded, the
table adds a Loaded column (`!` marks a case where none of the expected
skills was invoked; `/skill` marks a case the user invoked explicitly, which
says nothing about triggering) and a count of files read.

Usage:
  compare-arms.py --a A.json --b B.json [--label-a skill --label-b docs-only]
  compare-arms.py --results-dir DIR --pattern-a GLOB --pattern-b GLOB [...]
      (picks the newest file matching each glob)
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys

ARM_SUFFIX = re.compile(r" \[[a-z-]+\]$")


def load(path: str) -> dict:
    with open(path) as fh:
        return json.load(fh)


def newest(results_dir: str, pattern: str) -> str | None:
    names = sorted(glob.glob(os.path.join(results_dir, pattern)))
    names = [n for n in names if re.match(r"\d{4}-\d{2}-\d{2}-", os.path.basename(n))]
    return names[-1] if names else None


def tokens(case: dict | None) -> tuple[int | None, bool]:
    """Main-thread tokens and whether cache writes were missing."""
    t = (((case or {}).get("agent") or {}).get("tokens")) or None
    if not t:
        return None, False
    parts = sum(int(t.get(k) or 0) for k in ("prompt", "completion", "cached", "cache_write"))
    return parts, "cache_write" not in t


def wall(case: dict | None) -> int | None:
    if case is None:
        return None
    return (case.get("agent") or {}).get("duration_ms") or case.get("latency_ms")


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


def verdict(a: dict | None, b: dict | None, la: str, lb: str) -> str:
    if a is None or b is None:
        return "unmatched"
    ap, bp = a.get("passed"), b.get("passed")
    if not ap and bp:
        return f"**{la} loses**"
    if ap and not bp:
        return f"{la} earns"
    if not ap and not bp:
        return "both fail"
    ac, bc, aw, bw = a.get("cost"), b.get("cost"), wall(a), wall(b)
    if None in (ac, bc, aw, bw):
        return "both pass"
    if bc <= ac and bw <= aw:
        return f"{lb} suffices"
    if ac <= bc and aw <= bw:
        return f"{la} cheaper"
    return "mixed"


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--a", help="arm A summary JSON")
    p.add_argument("--b", help="arm B summary JSON")
    p.add_argument("--results-dir", help="pick the newest summary of each arm here")
    p.add_argument("--pattern-a", help="glob for arm A under --results-dir")
    p.add_argument("--pattern-b", help="glob for arm B under --results-dir")
    p.add_argument("--label-a", default="A")
    p.add_argument("--label-b", default="B")
    args = p.parse_args()
    la, lb = args.label_a, args.label_b

    a_path, b_path = args.a, args.b
    if args.results_dir:
        if not a_path and args.pattern_a:
            a_path = newest(args.results_dir, args.pattern_a)
        if not b_path and args.pattern_b:
            b_path = newest(args.results_dir, args.pattern_b)
    if not a_path or not b_path:
        print(
            f"error: need both arms' summaries ({la}: {a_path or 'none found'}, "
            f"{lb}: {b_path or 'none found'}); run both arms first",
            file=sys.stderr,
        )
        return 2

    arm_a, arm_b = load(a_path), load(b_path)
    a_cases = {ARM_SUFFIX.sub("", c["description"]): c for c in arm_a.get("cases") or []}
    b_cases = {ARM_SUFFIX.sub("", c["description"]): c for c in arm_b.get("cases") or []}
    names = list(a_cases) + [n for n in b_cases if n not in a_cases]
    show_loaded = any("skills_invoked" in (c.get("agent") or {}) for c in a_cases.values())

    def head(meta: dict) -> str:
        return f"{meta.get('passed')}/{meta.get('total_cases')}"

    print(f"{la}: `{os.path.basename(a_path)}` ({head(arm_a['meta'])})")
    print(f"{lb}: `{os.path.basename(b_path)}` ({head(arm_b['meta'])})")
    for meta in (arm_a["meta"], arm_b["meta"]):
        full = (meta.get("docs_snapshot") or {}).get("llms-full.txt") or {}
        if full:
            print(f"Docs snapshot: llms-full.txt {full.get('bytes')} B, "
                  f"sha256 {str(full.get('sha256'))[:12]}")
    print()
    cols = ["Case", la, lb, f"Turns ({la} → {lb})", f"Cost ({la} → {lb})",
            f"Wall ({la} → {lb})", f"Main-thread tokens ({la} → {lb})"]
    if show_loaded:
        cols += [f"Loaded ({la})", "Files read"]
    cols.append("Verdict")
    print("| " + " | ".join(cols) + " |")
    print("|" + "---|" * len(cols))

    losses = 0
    marked = False
    untriggered = 0
    tot = {"at": 0, "bt": 0, "aw": 0, "bw": 0, "ac": 0.0, "bc": 0.0}

    def cell(c: dict | None) -> str:
        if c is None:
            return "–"
        return ("pass" if c.get("passed") else "FAIL") + f" {c.get('score') or 0:.2f}"

    for name in names:
        a, b = a_cases.get(name), b_cases.get(name)
        v = verdict(a, b, la, lb)
        losses += v == f"**{la} loses**"
        sa, sb = (a or {}).get("agent") or {}, (b or {}).get("agent") or {}
        at, a_old = tokens(a)
        bt, b_old = tokens(b)
        marked |= a_old or b_old
        aw, bw = wall(a), wall(b)
        ac, bc = (a or {}).get("cost"), (b or {}).get("cost")
        for k, val in (("at", at), ("bt", bt), ("aw", aw), ("bw", bw), ("ac", ac), ("bc", bc)):
            tot[k] += val or 0
        row = [
            name.split(" — ")[0],
            cell(a),
            cell(b),
            f"{sa.get('num_turns', '–')} → {sb.get('num_turns', '–')}",
            f"{fmt_c(ac)} → {fmt_c(bc)}{pct(ac, bc)}",
            f"{fmt_s(aw)} → {fmt_s(bw)}{pct(aw, bw)}",
            f"{fmt_n(at)}{'*' if a_old else ''} → {fmt_n(bt)}{'*' if b_old else ''}{pct(at, bt)}",
        ]
        if show_loaded:
            loaded = ", ".join(sa.get("skills_invoked") or []) or "none"
            if sa.get("invoked_by_user"):
                loaded = f"/{sa['invoked_by_user']}" + ("" if loaded == "none" else f" + {loaded}")
            if sa.get("triggered") is False:
                loaded = "! " + loaded
                untriggered += 1
            row += [loaded, str(len(sa.get("files_read") or []))]
        row.append(v)
        print("| " + " | ".join(row) + " |")

    total = [
        "**total**", head(arm_a["meta"]), head(arm_b["meta"]), "",
        f"{fmt_c(tot['ac'])} → {fmt_c(tot['bc'])}{pct(tot['ac'], tot['bc'])}",
        f"{fmt_s(tot['aw'])} → {fmt_s(tot['bw'])}{pct(tot['aw'], tot['bw'])}",
        f"{fmt_n(tot['at'])} → {fmt_n(tot['bt'])}{pct(tot['at'], tot['bt'])}",
    ]
    if show_loaded:
        total += [f"{untriggered} untriggered", ""]
    total.append("")
    print("| " + " | ".join(total) + " |")
    if marked:
        print("\n`*` summary predates cache-write recording; its token total is low by that term.")
    if losses:
        print(f"\n{losses} case(s) where {la} loses to {lb}: read both transcripts.")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
