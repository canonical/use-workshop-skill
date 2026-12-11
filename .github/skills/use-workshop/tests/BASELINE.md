<!-- SPDX-License-Identifier: GPL-3.0-only -->
<!-- Copyright 2026 Canonical Ltd. -->

# Eval baseline for `use-workshop`

This file pins the **expected** pass rates per (model × eval mode). A run
that drops below its pinned row is a regression to investigate before
merging; routing and agentic runs are local since 2026-10-19 (they need a
CLI login), so the comparison is a diff against this file, not a CI check.
Update this file when you've investigated and confirmed the change is
intentional and not a regression.

## Routing eval

**116 cases across 15 scenario files** since the 2026-12-11 Workshop **0.9.11** round: `runtime.yaml` adds a VM left Stopped after a host reboot, `troubleshoot.yaml` adds an SDK whose `assumes` needs a newer Workshop, and the `purge.yaml` orphan case now expects `workshop remove --project <former path>` instead of recreating the directory.

Before that, **114 cases** since the 2026-11-25 Workshop **0.9.10**
round. In `runtime.yaml` (+2):
- The opt-in and `SDKs are currently unavailable` cases now expect an upgrade to 0.9.10. They fail an answer that prescribes `snap set … experimental-vms` or the `6/candidate` switch.
- Four rubrics no longer call VMs experimental.
- The stopped-VM removal case now uses a mount between workshops, the one case that still needs a running VM.
- New cases: set VM `memory`/`cpus` and refresh; a container `disk:` below the 2GiB minimum.

`purge.yaml` (+1) adds copying files out of a broken container before removal. `daily-ops.yaml` (+1) adds the 0.9.10 aliases. Every quoted 0.9.10 string was verified live on this host (Workshop 0.9.10, LXD 6.10.1 on `6/stable`), and for the first time that includes the VM ones.

Before that, **110 cases** since the 2026-10-23 Workshop **0.9.9**
round, which flipped every assertion 0.9.9 reversed and gave each reversal a
case a stale 0.9.8 answer fails. `runtime.yaml` (+3): the SDK refusal now
names LXD `6/candidate`; the VM-connections-vanish case became "only mount
and secret connect in a VM"; the leftover-`confinement:` case now quotes the
0.9.9 rejection instead of the silent container; new cases for VM connections
persisting across a refresh, the PCIe port budget
(`No unused PCIe ports available for hotplugging`), and removing a stopped VM.
`troubleshoot.yaml` (+1): the strict-validation case quotes the 0.9.9
`SDK definition YAML contains unknown fields` string and no longer credits
"workshop.yaml silently ignores unknown keys"; new case for an `interface:`
key rejected in a `connections:` entry. `author-in-project-sdk.yaml` (+1):
the inline-hooks case accepts the 0.9.9 `only the "sketch" SDK supports inline
hooks` wording; new case for publisher metadata (`website:`, `source-code:`)
now accepted in an in-project `sdk.yaml`. Every quoted error string was
verified on a 0.9.9 host except the VM ones (LXD `6/stable`, no VM opt-in
here); those come from the 0.9.9 docs and code. Before that, **105 cases
across 15 scenario files** since the 2026-10-19 Workshop **0.9.8**
round: the 92-case suite plus `secrets.yaml` (9 cases for the `secret`
interface — the keyring route end to end, the silent no-op of a secret pair
in `connections:`, the locked / not-found / multiple-match errors and the
reconnect a changed lookup needs, the single-command `--env NAME` route,
whole-workshop exposure, the system-only slot, and the bare in-project
identifier), `confinement.yaml` renamed `runtime.yaml` and rewritten for
`runtime: lxd-vm` / `--runtime lxd-vm` / LXD `6/edge` (+2 cases: a leftover
`confinement:` key silently giving a container, and a VM not protecting a repo
from a coding agent), one `interfaces.yaml` case (a tunnel endpoint edit drops
its manual connection), and one `parallel-envs.yaml` case (git fails inside a
worktree's workshop). The `workshopctl` out-of-scope case now expects both
`set-health` and `get-secret`. The same round moved the gate: OpenRouter's
budget ran out, so the **Sonnet subscription row is the gate** and the GLM
row was suspended until the budget came back on 2026-11-17 (it now rides as
a paid cross-vendor row, top of the table); a Copilot `gpt-6.1-sol` row is the
new cross-vendor run. Before that, **92 cases across 14 scenario files** —
the 2026-10-06 issue #25
round, which added one `interfaces.yaml` case: a `connections:` entry
names try and in-project SDKs by their bare names. Before that, **91 cases**
— the 2026-09-22 Workshop **0.9.7**
round: the 84-case suite plus `confinement.yaml` (6 cases for VM
confinement — the experimental opt-in, `workshop init --vm`, the
fixed-at-launch remove+launch path, the `SDKs are currently unavailable for
virtual machines` refusal, the no-auto-connect-in-a-VM symptom, and the
`ubuntu@20.04` deprecation being a warning rather than a rejection) and one
new `troubleshoot.yaml` case for the 0.9.6 `workshop start` format guard,
whose remedy is remove+launch and NOT the refresh that clears the 0.9.5
guard. Before that, the 2026-08-24 design-sdk round:
the 81-case 0.9.5 suite plus `dispatch.yaml` (3 cases for the new
`$ARGUMENTS` verb-dispatch intake), with the two Store-publishing
out-of-scope cases rerouted to expect a `design-sdk` handoff instead of
docs pointers (the sdkcraft territory now has an owning sibling skill).
Before that, the 2026-08-20 Workshop **0.9.5**
round: the prior 76-case suite plus 5 new cases (sticky-disconnect
`--forget` semantics, sticky manual connections across refresh, the SSH
remove-and-relaunch migration caveat, the post-snap-update restore refusal,
and the 0.9.5 `workshop init` forms), with 3 existing cases rewritten to the
0.9.5 surface (both `ide-integration.yaml` SSH cases now assert the
zero-setup hostname path instead of the retired sshd+tunnel ritual, and the
`troubleshoot.yaml` strict-validation case now targets SDK YAML with the
real `unknown SDK YAML fields:` string). (That round's re-pin landed on
2026-08-20; the sentence that once stood here calling for it is kept out of
the way deliberately — read the dated rows in the table below, not this
paragraph, for what is currently pinned.)

Historical context — the 76-case suite was the prior 73-case suite plus 3
new cases (2026-07-22) covering the Workshop 0.9.3/0.9.4 surface and two
correctness
fixes: `purge.yaml` (orphaned workshop the user wants to KEEP — restore content
at the same absolute path), `author-in-project-sdk.yaml` (the minimal in-project
`sdk.yaml`: `name:` is the only required key, no `hooks:` field), and
`interfaces.yaml` (narrow a custom-device plug by `vendorid`/`productid`, 0.9.3+).
The same 2026-07-22 round **rewrote two existing cases and reworded one prompt**
to match ground truth verified against the upstream code and docs:
- `purge.yaml` orphan case now requires the recreate-directory recovery
  (`mkdir -p <same path>` + `workshop remove --project`) as the primary path,
  with manual `lxc delete` demoted to a mentioned fallback — previously it
  asserted `lxc list`/`lxc delete` as the answer.
- `author-in-project-sdk.yaml` ruff and inline-hooks cases now require the
  correct `sdk.yaml` shape (NO `hooks:` key; hooks are executable files
  discovered by filename) — previously they asserted a `hooks:` list.
- the "hook isn't running" prompt dropped its invalid premise (it claimed the
  script was "pointed at" via `sdk.yaml`'s `hooks:`, which strict validation
  rejects).
Because those rewrites can flip a previously-passing answer, every recorded rate
below predates this round. The earlier 9 cases (2026-06-23) covered the 0.9.2
surface. Every case is single-turn against the bundled skill (`SKILL.md` +
every reference + every workflow concatenated). Run with: `make
eval-routing` (Sonnet 4.6 via the claude CLI subscription lane, $0 — the
gate since 2026-10-19), `make eval-routing-copilot` (`gpt-6.1-sol` via the
Copilot SDK, same local judge — the cross-vendor run), or
`make eval-routing-glm` / `make eval-routing-sweep` (the GLM lane and its
diagnostics; suspended 2026-10-19..2026-11-17, resumed since).

> **The gate moved twice.** Off Anthropic on 2026-08-13 (candidate and judge
> both through OpenRouter — see *Gate model change* below), then off
> OpenRouter on 2026-10-19 when its budget ran out: the Sonnet subscription
> row is the gate now, and the GLM rows are kept as history until the lane
> resumes.

Baselines are per **(candidate, judge) pair** — the OpenRouter `gpt-5.5`
judge and the local Claude judge are different instruments, and rates
recorded under one are not comparable with the other.

| Candidate | Role | Judge | Pass rate | Notes |
|-----------|------|-------|-----------|-------|
| `claude-sonnet-4-6` (claude CLI, subscription) | **gate** | **local claude judge** | **114/116 (98.28%)** | **2026-12-11, Workshop 0.9.11 round (114 -> 116 cases).** Uncached, 0 errors, 25m, bundle 270,576 B, claude CLI 2.1.340, nominal $5.19. Skill changes: an orphaned workshop is removed by its former path (`workshop remove --project <FORMER-PATH> <NAME>`, root only), replacing the `mkdir -p` recreation in `purge-and-recover.md`, `states-and-transitions.md`, `concepts.md`, `anti-patterns.md` and SKILL.md; VMs no longer autostart after a host reboot (`runtime.md`); the SDK `assumes` key and its two errors (`in-project-sdk.md`, `troubleshoot.md`); remount rejects a file source (`interfaces.md`, `troubleshoot.md`); "Fixed in 0.9.11" notes; docs manifest and allowed keys at v0.9.11. New cases: a VM stopped after a host reboot (`runtime.yaml`) and an SDK needing a newer Workshop (`troubleshoot.yaml`); the orphan case in `purge.yaml` was rewritten for removal by the former path. All three passed. Both misses are on cases this round did not touch and passed when rerun alone: `base ubuntu@20.04 is deprecated, not rejected` 3/3, `Compare two builds against the same code` 2/3. Verified live on this host (Workshop 0.9.11-22326cb, SDKcraft 0.9.5, LXD 6.10.2): both `assumes` errors, removing a deleted project's workshop by its former root path (and the lstat error for a subdirectory path), and VM `boot.autostart` false vs container true. The remount `is not a directory` string comes from the 0.9.11 code and spread tests. Copilot, agentic and reconstruction were not re-run this round; all three have been owed since the 0.9.10 round. Summary: `results/2026-12-11-v0911-routing-claude-cli-claude-sonnet-4-6.json`. |
| `claude-sonnet-4-6` (claude CLI, subscription) | historical (design-sdk triggering gate) | **local claude judge** | 114/114 (100%) | **2026-12-09, design-sdk triggering round.** Uncached, 0 errors, 24m, bundle 267,202 B, claude CLI 2.1.340. Skill change: `<sibling_skill>`'s `design-sdk` bullet now lists the SDK test loop even when a message only says "workshop": a try SDK or try area, `sdkcraft try` then `workshop refresh`, a test workshop that consumes the SDK being built, a refresh that fails while applying it, "what's next" after the SDK reports healthy, plus version tracks and branches. No case or assertion changed. The Copilot cross-vendor run on this bundle is not run (a one-bullet routing change). Summary: `results/2026-12-09-routing-claude-cli-claude-sonnet-4-6.json`. |
| `claude-sonnet-4-6` (claude CLI, subscription) | historical (trigger-boundary gate) | **local claude judge** | 114/114 (100%) | **2026-12-02, trigger-boundary round.** Uncached, 0 errors, 25m, bundle 266,873 B, claude CLI 2.1.335. Skill changes: `<sibling_skill>` now comes before the routing table and tells the agent to load an installed sibling with the Skill tool and follow it (where it can't load skills, name the sibling and stop); a routing row sends "set up a workshop for this repo"/"onboard this repo" (no definition yet) to `onboard-workshop`, the `design-sdk` row says to load it, and "set up" is gone from the `init` row. No case or assertion changed. The four anchoring-round misses all passed, so this is the measured 114/114, not a fix for them. The Copilot cross-vendor run on this bundle is owed. Summary: `results/2026-12-02-routing-claude-cli-claude-sonnet-4-6.json`. |
| `claude-sonnet-4-6` (claude CLI, subscription) | historical (anchoring-round gate) | **local claude judge** | 110/114 (96.49%) | **2026-12-01, anchoring round** (narrowed over-strict rules, outcome grading; see TESTING.md "What an assertion may require"). Uncached, 0 errors, 24m45s, claude CLI 2.1.334. Skill changes: `workshop info` confirms the end state after every mutating command and `changes` → `tasks` is for when a command's own output doesn't show what happened (SKILL.md principle 2, `<verification_loop>`, troubleshoot/bootstrap/author/daily-ops/customize workflows, async-and-recovery); the SDK lookup is for names you don't know (856f270's "even when the base ships the tool" dropped); the "state unprompted" mandates are gone (1d2eba9, 3f30512, b1837ae). Assertions relaxed to the new rule (extra content now a plus): the three purge cases accept any workshop diagnostic; `troubleshoot-multiturn` turn 3 no longer requires `changes`/`warnings`; `bootstrap` first-time setup no longer requires `info`/`list`, and the init case's boundary clause is a plus; `runtime` containers-as-default and omitted-key clauses; `interfaces` what-resets-wiring; `chmod +x` in author-in-project-sdk and customize-actions (house style); the in-project iteration loop's `changes`/`tasks`. Failure-diagnosis cases where no cause is printed keep `changes`/`tasks`. The four misses, each re-run 3x alone (`results/raw/2026-12-01-224248-…partial.json`): `Multi-turn recovery — turn 3` (3/3, variance); `Container disk below the minimum` (3/3; its rubric also demanded the VM minimum for a container user, now a plus); `Compare two builds against the same code` (1/3: one miss on the cleanup token, one on a correct answer that recommended a separate clone, the skill's own advice since 0.9.8; cleanup is now a plus here, since `Cleanup ordering…` tests it, and the worktree token list accepts `separate clone`); `User wants to attach a remote IDE over SSH (vendor-agnostic)` (2/3, the standing 0.9.5-era wobble). Pinned at the measured 110/114. Summary: `results/2026-12-01-routing-claude-cli-claude-sonnet-4-6.json`. |
| `gpt-6.1-sol` (Copilot SDK, local login) | historical (trigger-boundary cross-vendor run) | **local claude judge** | **111/114 (97.37%)** | **2026-12-03, trigger-boundary round**, same bundle as the 2026-12-02 gate row. Uncached, 0 errors; every case served by `gpt-6.1-sol` with no tool calls; 114 premium requests, 137.72 AI credits. None of the anchoring run's four misses recurred. The three misses are new, and none is a sibling hand-off case: `One-off command with an API key — --env NAME filled from the keyring` (a multi-line subshell with an export instead of the one-line prefix the rubric asks for), `Standard workshop removal` (named neither `workshop list` nor a confirmation step), and `User asks where hooks go in sdk.yaml` (used none of the listed phrasings). Not re-run alone (credits). Summary: `results/2026-12-03-routing-copilot-gpt-6.1-sol.json`. |
| `gpt-6.1-sol` (Copilot SDK, local login) | historical (anchoring-round cross-vendor run) | **local claude judge** | **110/114 (96.49%)** | **2026-12-01, anchoring round**, same bundle as the anchoring-round gate row. Uncached, 0 errors, 19m56s; every case served by `gpt-6.1-sol` with no tool calls; 114 premium requests, 121.4 AI credits. Three misses were the instrument, fixed after reading the answers: `User attempts a direct cross-workshop connect` (correct; the token list lacked "within a single workshop"); `Optional case mentioning AI agents` (correct; it used `workshop exec --cwd`, now accepted); `Only mount and secret connect in a VM workshop` (the judge read the rubric's "does NOT prescribe `workshop connect` as the fix" against a correct answer that named the ssh-agent connect AFTER switching to a container; the rubric now says so). One fair miss: `User asks about sdkcraft pack vs workshop launch` explained both commands but never named `design-sdk` or the skill boundary, as in the 2026-10-19 row. Summary: `results/2026-12-01-routing-copilot-gpt-6.1-sol.json`. |
| `claude-sonnet-4-6` (claude CLI, subscription) | historical (0.9.10 gate, before the anchoring round) | **local claude judge** | **114/114 (100%)** | **2026-11-25, uncached, Workshop 0.9.10 round (110 -> 114 cases).** 0 errors, 25m55s, bundle 265,411 B (7d9f273), claude CLI 2.1.332 (provenance). Every new and rewritten 0.9.10 case passed, first on a filtered 10-case run (`results/raw/2026-11-25-105901-…partial.json`), then in the full run. The 0.9.9 miss (`Snap purge prematurely`, paraphrase 2) passed. Another session's unrelated promptfoo eval ran on the host at the same time; all 114 results were recorded. Not run this round (user's call, to limit spend): the Copilot, GLM and agentic lanes. Their rows below are on the 0.9.9-era bundle. Summary: `results/2026-11-25-routing-claude-cli-claude-sonnet-4-6.json`. |
| `z-ai/glm-5.2` (OpenRouter, backend-pinned) | **paid cross-vendor run** (Lane 1 resumed) | `gpt-5.5` (OpenRouter, floating) | **110/110 (100%)** | **2026-11-17, uncached, the first GLM run since the lane was suspended on 2026-10-19 (the OpenRouter budget is back).** Same 110-case suite and the same 252,467 B bundle as the 2026-10-23 Sonnet gate row (no use-workshop skill file changed since 16a2733). 0 errors, 9m30s at concurrency 4, 0 cached tokens. Never compared with the local-judge rows: a different (candidate, judge) pair. Summary: `results/2026-11-17-routing-openrouter-z-ai-glm-5.2.json`. |
| `claude-sonnet-4-6` (claude CLI, subscription) | historical (0.9.9 bundle) | **local claude judge** | 109/110 (99.09%) | **2026-10-23, uncached, Workshop 0.9.9 round (105 -> 110 cases), run solo, fourth full run.** 0 errors, 21m30s, bundle 252,467 B (16a2733), claude CLI 2.1.309/2.1.310 (it auto-updated during the round; provenance). Every new and rewritten 0.9.9 case passed. The single miss, `Snap purge prematurely (paraphrase 2, "nuke option" framing)`, kept purge as the last resort but never named `workshop changes` as the first diagnostic step, which the rubric requires; the case passed in the three earlier runs of this round. Three earlier full runs on this suite, each on the bundle before one skill fix, are the historical rows below; together they took the bare-name `get-secret` case from a recurring fair miss to a pass and steered `bootstrap-project.md` (see the agentic table). Pinned at the measured 109/110. Committed summary: `results/2026-10-23-routing-claude-cli-claude-sonnet-4-6.json`. |
| `gpt-6.1-sol` (Copilot SDK, local login) | historical (0.9.10 cross-vendor run) | **local claude judge** | **108/110 (98.18%)** | **2026-10-23, uncached, Workshop 0.9.9 round, run solo**, on the 251,675 B bundle (b990a61), before the `bootstrap-project.md` steer and the stronger `get-secret` steer the gate row was measured on (TESTING.md runs this lane on release rounds, not for each small edit). Never compared with the Sonnet rows. 0 errors, 18m1s, every answer served by `gpt-6.1-sol` with no tool calls; 110 premium requests, 115.73 AI credits. Both misses were correct answers failed by a token list: `User asks about ssh-agent forwarding` said "Connect explicitly" (the list now also takes "explicit"), and `Optional case mentioning AI agents` recommended a separate clone per agent, the skill's own advice since 0.9.8, without spelling `git worktree` (that check is now any of "git worktree", "worktree add", "separate clone"). Both stored answers, and the gate run's, pass the widened lists (f819030, re-checked against `results/raw/`). The pin stays at the measured 108/110. Committed summary: `results/2026-10-23-routing-copilot-gpt-6.1-sol.json`. |
| `claude-sonnet-4-6` (claude CLI, subscription) | historical (bundle before the wrong/right `get-secret` pair) | **local claude judge** | 108/110 (98.18%) | **2026-10-23, uncached, third full run on the 0.9.9 suite**, bundle 252,000 B (856f270, with the `bootstrap-project.md` steer). 0 errors, 21m56s. Misses: (1) `In-project SDK secret — bare name in get-secret` again answered "the correct call is" with an unredirected `workshopctl get-secret tools.api-key`, which prints the key, before the `| wc -c` check. The one-sentence steer from b990a61 had cut the rate but not stopped it, so 16a2733 put a bold rule and a wrong/right command pair in `references/secrets.md` and named an unredirected `get-secret` in the secret anti-pattern (4/4 alone afterwards; passed in the gate run). (2) `User asks about setup-base for system packages on every workshop` never said the hook runs as root and missed the `root` token; it passed in every other run. Summary overwritten by the gate row's; a copy was kept outside the repo. |
| `claude-sonnet-4-6` (claude CLI, subscription) | historical (bundle before the `bootstrap-project.md` steer) | **local claude judge** | 109/110 (99.09%) | **2026-10-23, uncached, second full run on the 0.9.9 suite**, bundle 251,675 B (b990a61, with the first `get-secret` steer). 0 errors, 24m22s. The single miss, `Sticky manual connection — does refresh drop workshop connect wiring`, answered correctly but left out what does reset wiring (`workshop restore`, or remove + launch), which the rubric requires. Superseded only because the agentic `bootstrap-project` fix changed the bundle (856f270). |
| `claude-sonnet-4-6` (claude CLI, subscription) | historical (first 0.9.9 run) | **local claude judge** | 107/110 (97.27%) | **2026-10-23, uncached, first full run on the 0.9.9 suite**, bundle 251,383 B (6c9579a). 0 errors, 21m58s. All eight new or rewritten 0.9.9 cases passed. Misses: `In-project SDK secret — bare name in get-secret` (the recurring unredirected command; b990a61 added the steer the 0.9.8 row anticipated), and the standing variance cases `User wants to attach a remote IDE over SSH (vendor-agnostic)` (a VS Code section) and `User wants two workshops in the same project` (no `name:` shown or stated). |
| `claude-sonnet-4-6` (claude CLI, subscription) | historical (0.9.8 gate) | **local claude judge** | 103/105 (98.10%) | **2026-10-19, uncached, run solo, re-pinned after a skill fix.** `references/secrets.md` step 1 now says `secret-tool search` exits 0 whether or not anything matches, so a scripted `search … && echo found` always says found, and that a yes/no check should use `secret-tool lookup … >/dev/null`, which exits 1 on a miss (both checked with libsecret-tools 0.21.7). The agentic `provide-secret` transcript had used exactly that broken check. 0 errors, 20m56s, bundle 241,768 B, claude CLI 2.1.304. Two misses, neither on the changed text. (1) `User asks about warnings vs errors`: a correct answer ("Warnings don't block work") missed the token list, which now also takes "don't block" and "do not block". The stored answer passes it, and the case's other assertion passed. (2) `No secret found — fix the slot, refresh, and reconnect`: the answer covered the reconnect, which is the point of the case, and the warning, with a value-safe check. It did not restate that the slot must say `account: personal`, because the user had already said they would fix the slot. The judge counted that against it. The case passed in all three earlier runs and its rubric is unchanged; treat it as threshold variance unless it recurs. Pinned at the measured 103/105, not re-rolled. Committed summary: `results/2026-10-20-routing-claude-cli-claude-sonnet-4-6.json` (summary filenames carry the run's UTC date). |
| `claude-sonnet-4-6` (claude CLI, subscription) | historical (bundle before the `secret-tool search` note) | **local claude judge** | 104/105 (99.05%) | **2026-10-19, uncached, Workshop 0.9.8 round (92 -> 105 cases), run solo; the first gate row after OpenRouter's budget ran out.** Third full run on the 0.9.8 suite: 0 errors, 20m33s, bundle 241,435 B, claude CLI 2.1.303/2.1.304 (it auto-updated during the round; provenance). Changes since the run below are assertion fixes only, each made after a correct answer failed (e486a0f): `Orphaned workshop the user wants to keep` also accepts "exact path" and "recreat"; `VM workshop that declares SDKs is refused (LXD 6/edge)` makes the no-SDK alternative a plus, not a requirement; `In-project SDK secret — bare name in get-secret` requires a value-safe command only when the answer shows one. The first two passed. The single miss is the third, and this time it is fair: the answer gave the right identifier (`tools.api-key`) but first showed a bare `workshop exec dev -- workshopctl get-secret tools.api-key`, which prints the key, before the `| wc -c` form. Never printing a secret is what the rubric guards, so it stays as it is; if the miss recurs, the fix is a steer in `references/secrets.md` (show a corrected `get-secret` command only in its value-safe form). Pinned at the observed floor, not re-rolled. Its summary is in git history at fb53a4f; the row above reused the filename `results/2026-10-20-routing-claude-cli-claude-sonnet-4-6.json`. |
| `gpt-6.1-sol` (Copilot SDK, local login) | historical (0.9.8 cross-vendor run) | **local claude judge** | 102/105 (97.14%) | **2026-10-19, uncached, first full run of this pair, run solo**, on the 241,435 B bundle (before the one-paragraph `secret-tool search` note the gate row re-pinned for; TESTING.md runs this lane on release rounds, not for each small edit). Never compared with the Sonnet rows. 0 errors, 14m25s; the provider checked that every answer was served by `gpt-6.1-sol` with no tool calls. Spend (`meta.copilot`): 105 premium requests, 107.5 AI credits; ~99% of prompt tokens came from Copilot's cache. No miss is on a 0.9.8 fact. `User asks about sdkcraft pack vs workshop launch` is fair: the answer explained both commands correctly but never handed SDK packaging to `design-sdk` or called it out of scope. The other two were correct answers that a token list missed: `User picks a privileged port for a system tunnel plug` ("rejects host ports 1–1023") and `User attempts a direct cross-workshop connect` ("only connects plugs and slots within one workshop"). The lists gained "rejects", "1023" and "within one workshop" after this run, and both stored answers pass them (re-checked against `results/raw/`); every other assertion on those two cases had passed. The pin stays at the measured 102/105. Committed summary: `results/2026-10-20-routing-copilot-gpt-6.1-sol.json`. |
| `claude-sonnet-4-6` (claude CLI, subscription) | historical (0.9.8 suite, before e486a0f) | **local claude judge** | 102/105 (97.14%) | **2026-10-19, uncached, second run on the 0.9.8 suite.** 0 errors, 20m25s, bundle 241,435 B. The first run scored 103/105 on a 240,906 B bundle; its summary was overwritten by this one. It missed `Who can read a connected secret — the whole workshop`, where the rubric demanded extra detail (the shared `workshop` user, a received value can't be withdrawn) that a correct answer left out; that detail is now a plus (ac5e9ad). It also missed the standing `User wants to attach a remote IDE over SSH (vendor-agnostic)`, now steered in `workflows/ide-integration.md` Step 1a (a vendor-neutral question gets Step 1 plus at most one line about the extension). Both passed here. This run's three misses were assertion artifacts on correct answers, fixed in e486a0f (see the gate row). Committed summary: `results/2026-10-19-routing-claude-cli-claude-sonnet-4-6.json`. |
| `claude-sonnet-4-6` (claude CLI, subscription) | historical confirmation (92-case suite) | **local claude judge** | 91/92 (98.91%) | **2026-10-06, uncached, issue #25 round, run solo.** Changes since the row below: (1) **skill**: `references/definition-file.md` now states that the `try-`/`project-` prefixes belong in `sdks[].name` only and every `<SDK>:<name>` reference (`connections:`, `bind:`, `workshop connect`) takes the bare name, quoting the reserved-name error; `concepts.md`/`sdk-types.md` say "listed under `sdks:`" instead of "referenced as"; `author-in-project-sdk.md` no longer claims `workshop info` prints `project-<NAME>` (it prints the bare name, checked on 0.9.7). (2) **new case**: `Connections name try and in-project SDKs by their bare names` (`interfaces.yaml`), with a javascript assertion anchored on the YAML key, so a prefixed `plug:`/`slot:`/`bind:` value fails while prose naming the wrong form does not. 0 errors, 17m16s, claude CLI 2.1.291 (provenance). The new case passed at 1.0. The single miss is again `User wants to attach a remote IDE over SSH (vendor-agnostic)` (0.9) for volunteering VS Code steps, the same fair miss as the row below. Committed summary: `results/2026-10-06-routing-claude-cli-claude-sonnet-4-6.json`. |
| `claude-sonnet-4-6` (claude CLI, subscription) | historical confirmation | **local claude judge** | 90/91 (98.90%) | **2026-09-23, uncached, on the bootstrap-steer bundle, run solo.** Changes since the row below: (1) **skill**: `workflows/bootstrap-project.md` now says to state unprompted that `--base` defaults to `ubuntu@24.04` and that `--sdks project-<NAME>` writes only the reference, never `.workshop/<NAME>/`. `Bare workshop init` had failed on both candidates for leaving one or the other out, and now passes on both (GLM 0.983, Sonnet 1.0). (2) **stale rubric**: `User asks about a specific remote-IDE vendor` had the judge calling the documented `canonical.workshop` extension fabricated, because the rubric still used 0.9.4-era wording. It now lists the documented extension facts, and the case passes at 1.0 on both candidates. (3) **token list**: `User attempts a direct cross-workshop connect` gained "reject" and "inside the same workshop", the phrasing of a correct Sonnet answer the list missed. 0 errors, 17m36s, claude CLI 2.1.280 (provenance). An earlier run was **quarantined by hand** (`results/raw/2026-09-23-085551-...errored.json`): it ran concurrently with a GLM run, and promptfoo's stats counted 91 cases while its output file listed only 90, so the summary reported 89/90 as if complete. `run-routing.sh` now counts any gap between the stats total and the listed results as a run error, so such a run is quarantined automatically. Do not run two suites concurrently. The single miss here is `User wants to attach a remote IDE over SSH (vendor-agnostic)` (0.9): the answer volunteered VS Code-specific steps to a question that named no editor. That is a fair miss (GLM made the same one in an earlier run), and the rubric stays as it is. Committed summary: `results/2026-09-23-routing-claude-cli-claude-sonnet-4-6.json`. |
| `claude-sonnet-4-6` (claude CLI, subscription) | historical confirmation | **local claude judge** | 90/91 (98.90%) | **2026-09-23, uncached.** Two assertions were fixed first, each after a correct answer failed on it: `Standard workshop removal` (a blunt `not-contains "snap remove"` became a rubric that fails only a prescribed purge; mention-vs-prescription, fixes 2/3/7/12), and `Sticky manual connection` (the rubric now says naming either `restore` or `remove` + `launch` suffices, as its "or" always meant). Both passed at 1.0 on both candidates. 0 errors, 17m56s, claude CLI 2.1.280 (provenance). The single miss is `User asks about a specific remote-IDE vendor` (0.9): the judge called `canonical.workshop`, `code --install-extension canonical.workshop` and "Reopen in Workshop" **fabricated**, but all three are documented (`workflows/ide-integration.md`; upstream `connect-vscode.rst`). The rubric still described the extension in 0.9.4-era wording ("is taking over"), which is a stale instrument. It is fixed in the following commit and re-measured in the next row. Committed summary: `results/2026-09-23-routing-claude-cli-claude-sonnet-4-6.json`. |
| `claude-sonnet-4-6` (claude CLI, subscription) | historical confirmation | **local claude judge** | 90/91 (98.90%) | **2026-09-23, re-measured on the container-steer bundle** (the `<opt_in>` edit in `references/confinement.md`), promptfoo cache disabled. 0 errors, 17m14s, on claude CLI 2.1.280 (provenance, not a gate). `VM workshop launch refused` passed. The single miss is `Standard workshop removal`: a blunt `not-contains "snap remove"` fired on a correct answer that named `sudo snap remove workshop --purge` only to warn against using it for one workshop. That is the mention-vs-prescription class of fixes 2/3/7/12, and the assertion is left as-is here, so the pin reflects the instrument as it stands. Committed summary: `results/2026-09-22-routing-claude-cli-claude-sonnet-4-6.json` (the filename keeps the round's date). |
| `claude-sonnet-4-6` (claude CLI, subscription) | historical confirmation (pre-steer bundle) | **local claude judge** | 89/91 (97.80%) | **2026-09-22, re-measured** after the routing provider gained a harness note (see `_testlib/provider-routing-cli.js`) and the claude CLI version pin was dropped. 0 errors, 17m55s, on claude CLI 2.1.278 — recorded as provenance, not as a gate (TESTING.md: the CLI is deliberately unpinned). **Pinned at the observed floor, not re-rolled to 100%.** Two runs under the final provider scored 90/91 and 89/91, failing *different* cases each time, every one of them threshold-marginal against the local judge (0.75, 0.867, 0.90 — the judge's pass bar sits right in that band). A targeted re-run would likely flip any of them green, but with no assertion or content fix behind it that is score-shopping, not evidence, so the floor is what is pinned. Cases seen failing at least once: `Compare two builds against the same code` (a blunt `contains: git worktree` on an answer that correctly proposed two workshops in one project — A/B'd 3/3 with AND 3/3 without the harness note, so pure variance), `Bare workshop init and in-project SDK references`, and the new `VM workshop launch refused`. Prior 91/91 on 2026-09-22 predates the provider change and is kept below as history. Committed summary: `results/2026-09-22-routing-claude-cli-claude-sonnet-4-6.json`. |
| `claude-sonnet-4-6` (claude CLI, subscription) | historical confirmation (pre-harness-note provider) | **local claude judge** | 91/91 (100%) | **2026-09-22, Workshop 0.9.7 round.** Clean on the first full run -- 0 failed, 0 errors, 18m49s, ~4.96M tokens (4.75M cached), $0 billed (the CLI's nominal `cost_usd: 3.39` is the subscription lane's usual phantom figure). Graded the same 91 cases as the GLM gate above, including all six new `confinement.yaml` cases and the `workshop start` format-guard case, and needed no assertion fixes of its own -- which is the useful signal about the three the gate did need: Sonnet answered those cases in a shape the original assertions happened to accept, so the fixes corrected the instrument rather than lowering the bar. Committed summary: `results/2026-09-22-routing-claude-cli-claude-sonnet-4-6.json`. Residual risk noted rather than churned: the convert-to-VM case still carries `not-contains "workshop restore"` and the 20.04 case `not-contains "does not launch"`. Neither fired for either candidate, so they stay as-is; if one ever does, it is the mention-vs-prescription class and the rubric beside it already carries the guard. |
| `z-ai/glm-5.2` (OpenRouter, backend-pinned) | historical (former gate; last pin before the 2026-10-19..11-17 suspension, 92-case suite) | `gpt-5.5` (OpenRouter, floating) | **92/92 (100%)** | **2026-10-06, uncached, issue #25 round.** Changes since the row below: (1) **skill**: `references/definition-file.md` now states that the `try-`/`project-` prefixes belong in `sdks[].name` only and every `<SDK>:<name>` reference (`connections:`, `bind:`, `workshop connect`) takes the bare name, quoting the reserved-name error; `concepts.md`/`sdk-types.md` say "listed under `sdks:`" instead of "referenced as"; `author-in-project-sdk.md` no longer claims `workshop info` prints `project-<NAME>` (it prints the bare name, checked on 0.9.7). (2) **new case**: `Connections name try and in-project SDKs by their bare names` (`interfaces.yaml`), with a javascript assertion anchored on the YAML key, so a prefixed `plug:`/`slot:`/`bind:` value fails while prose naming the wrong form does not. 0 errors, 5m41s, 0 cached tokens. Clean, and the new case passed at 1.0. Committed summary: `results/2026-10-06-routing-openrouter-z-ai-glm-5.2.json`. |
| `z-ai/glm-5.2` (OpenRouter, backend-pinned) | historical gate | `gpt-5.5` (OpenRouter, floating) | 90/91 (98.90%) | **2026-09-23, uncached, on the bootstrap-steer bundle.** Changes since the row below: (1) **skill**: `workflows/bootstrap-project.md` now says to state unprompted that `--base` defaults to `ubuntu@24.04` and that `--sdks project-<NAME>` writes only the reference, never `.workshop/<NAME>/`. `Bare workshop init` had failed on both candidates for leaving one or the other out, and now passes on both (GLM 0.983, Sonnet 1.0). (2) **stale rubric**: `User asks about a specific remote-IDE vendor` had the judge calling the documented `canonical.workshop` extension fabricated, because the rubric still used 0.9.4-era wording. It now lists the documented extension facts, and the case passes at 1.0 on both candidates. (3) **token list**: `User attempts a direct cross-workshop connect` gained "reject" and "inside the same workshop", the phrasing of a correct Sonnet answer the list missed. 0 errors, 7m16s, 0 cached tokens (measured before change 3, which touches only a case GLM passed). The single miss is `Multi-turn recovery — turn 3, succeeded, what to verify` (0.675): the answer ran `changes` then `tasks` but never `workshop info`, which is the third step of the skill's verification triplet. That is a fair miss, and the rubric stays as it is. Committed summary: `results/2026-09-23-routing-openrouter-z-ai-glm-5.2.json`. |
| `z-ai/glm-5.2` (OpenRouter, backend-pinned) | historical gate | `gpt-5.5` (OpenRouter, floating) | 90/91 (98.90%) | **2026-09-23, uncached.** Two assertions were fixed first, each after a correct answer failed on it: `Standard workshop removal` (a blunt `not-contains "snap remove"` became a rubric that fails only a prescribed purge; mention-vs-prescription, fixes 2/3/7/12), and `Sticky manual connection` (the rubric now says naming either `restore` or `remove` + `launch` suffices, as its "or" always meant). Both passed at 1.0 on both candidates. Clean run: 0 errors, 7m20s, 0 cached tokens. An earlier attempt was **quarantined** (`results/raw/2026-09-23-080027-...errored.json`): one case came back as an empty response after 50s, a backend fault that the harness correctly kept away from the baseline. Its other 90 cases all passed. The single miss is `Bare workshop init and in-project SDK references` (0.933): the answer was correct but passed `--base ubuntu@24.04` explicitly, as the user asked, instead of saying `--base` defaults to it. This case also sits near the threshold on Sonnet, so it is left unchanged. Committed summary: `results/2026-09-23-routing-openrouter-z-ai-glm-5.2.json`. |
| `z-ai/glm-5.2` (OpenRouter, backend-pinned) | historical gate | `gpt-5.5` (OpenRouter, floating) | 90/91 (98.90%) | **2026-09-23, uncached full run after a skill fix**: 0 errors, 6m09s, 0 cached tokens. `VM workshop launch refused` had failed 2/2 below because answers gave the opt-in without steering toward containers. `references/confinement.md` `<opt_in>` now says to name `container` as the default and supported choice in the same answer, and to offer dropping the `confinement:` line. The case now passes at 1.0, and the vendor-agnostic SSH case passed too. The single miss is `Sticky manual connection — does refresh drop workshop connect wiring` (0.9, a 0.9.5-era case never seen failing before): the answer was correct and named `workshop restore` as what resets wiring, and the judge wanted `remove` + `launch` as well, although the rubric lists them with "or". That is judge variance on an either/or clause, so the case is unchanged. Pinned at 90/91, the only run on the current bundle. Committed summary: `results/2026-09-22-routing-openrouter-z-ai-glm-5.2.json` (the filename keeps the round's date). |
| `z-ai/glm-5.2` (OpenRouter, backend-pinned) | historical gate (pre-steer bundle) | `gpt-5.5` (OpenRouter, floating) | 89/91 (97.80%) | **2026-09-22/23, three uncached full runs** (`PROMPTFOO_CACHE_ENABLED=false`): **90, 90, 89 out of 91**, 0 errors each, ~6m20s, 0 cached tokens. These are the first single full runs of the final 91-case suite: the 91/91 below was an 88/91 run plus three re-graded cases. (A plain `make eval-routing` on unchanged inputs finished in 2s from promptfoo's disk cache: no model was called, but it proved the bundle, config and scenarios byte-identical to that 91/91 run. **A run whose summary shows `cached == total` is a replay, not a measurement.**) **Run 1** missed `Scaffolding a VM workshop with workshop init`: the answer was correct, and the judge failed it only on "which can equally be added by hand", an alternative the user never asked about. That clause is now a plus, not required. **Runs 2 and 3** (current rubrics) both passed that case and both missed `VM workshop launch refused` (0.95): each answer gave both opt-in commands and the full limitation list but never steered the user toward containers as the supported choice. It fails **2/2 on GLM** (and once on Sonnet), so it is now a consistent miss, not a wobble. Either the skill should make that steer explicit, or the rubric should accept the experimental warning plus limitation list as the steer; that call is open and has not been made here. Run 3 also missed `User wants to attach a remote IDE over SSH (vendor-agnostic)` (0.9625, a 0.9.5-era case unchanged this round): the answer added an unprompted VS Code section with an install command to a vendor-neutral question, which is the thing this rubric guards against, so it is a fair miss. **Pinned at the observed floor across the two runs on the current rubrics.** Committed summary (run 3): `results/2026-09-22-routing-openrouter-z-ai-glm-5.2.json`. |
| `z-ai/glm-5.2` (OpenRouter, backend-pinned) | historical gate (cache-assisted) | `gpt-5.5` (OpenRouter, floating) | 91/91 (100%) | **2026-09-22, Workshop 0.9.7 round** (84 -> 91 cases: `confinement.yaml` plus the `workshop start` format-guard case). Full run **88/91, 0 errors, 7m48s**, ~4.43M tokens (committed as `results/2026-09-22-routing-openrouter-z-ai-glm-5.2.json`). All three misses were in the new `confinement.yaml`, and all three were assertion-authoring artifacts -- each raw output was read before anything was relaxed: (a) the opt-in rubric demanded containers be called *the default* **and** *the supported choice* while the answer said only the latter -- same fact, different framing, so either now counts; (b) the convert-to-VM rubric demanded warnings about both the lost `connect`/`remount` wiring **and** the discarded state while the answer gave the first -- either now suffices, since one already carries the risk; (c) a blunt `not-contains "workshop restore"` fired on an answer that named restore precisely to say it does **not** help under VM confinement either -- the mention-vs-prescription class of fixes 2/3/7/12, now a rubric that fails only a prescription. All three re-ran green 3/3 in isolation against promptfoo's cached responses (7s), so the fixes changed the grading and not the model's answers (`results/raw/2026-09-22-092350-routing-openrouter-z-ai-glm-5.2.partial.json`). No case failed on a 0.9.7 fact. |
| `claude-sonnet-4-6` (claude CLI, subscription) | historical confirmation (84-case suite) | **local claude judge** | 84/84 (100%) | design-sdk round on the 84-case suite (dispatch.yaml + design-sdk hand-off reroutes), 2026-08-24: full run 83/84, 0 errors, ~17 min, $0; the single miss was the workshopctl out-of-scope rubric contradicting the skill's own fencing (emitting `set-health` inside a check-health hook IS in scope) — rubric aligned and re-run green (`results/raw/` 134314 partial). Committed summary: `results/2026-08-24-routing-claude-cli-claude-sonnet-4-6.json` |
| `z-ai/glm-5.2` (OpenRouter) | historical gate (84-case suite) | `gpt-5.5` (OpenRouter, floating) | 84/84 (100%) | design-sdk round, 2026-08-24: CI `workflow_dispatch` on the 84-case suite (dispatch.yaml + the design-sdk hand-off reroutes) — clean on the first run, 0 failures, 0 errors, no assertion changes needed. The suite edits had already been shaken out on the subscription pair. Committed summary: `results/2026-08-24-routing-openrouter-z-ai-glm-5.2.json` |
| `z-ai/glm-5.2` (OpenRouter) | historical gate (81-case suite) | `gpt-5.5` (OpenRouter, floating) | 81/81 (100%) | 0.9.5 round, 2026-08-20: full run 80/81 with 0 errors (committed as `results/2026-08-20-routing-openrouter-z-ai-glm-5.2.json`); the single failure was a blunt `not-contains "--reason"` firing on a correct answer that *negated* the flag — relaxed as assertion fix #12 below and re-run green (1/1). All 3 rewritten SSH cases and all 5 new 0.9.5 cases passed at 1.0 on the first run. (A same-day CI dispatch scored 77/81 and is INVALID — the **second judge-outage incident**: OpenRouter credits ran out mid-run, and judge 402s surfaced as failed *assertions* with `stats.errors: 0`, slipping past the quarantine; `run-routing.sh` now counts `API error:` grading reasons as run-level errors, so such a run exits 2 and cannot touch a baseline. The fourth CI miss was a `contains-any` list lacking "refuse" for a fully correct refusal answer — token added.) |
| `claude-sonnet-4-6` (claude CLI, subscription) | historical confirmation (81-case suite) | **local claude judge** | 81/81 (100%) | first full run of the subscription pair, 2026-08-20: 79/81, 0 errors, ~17 min, $0 API spend; both misses were rubric-strictness artifacts under the new judge, relaxed as assertion fix #13 and re-run green. Committed summary: `results/2026-08-20-routing-claude-cli-claude-sonnet-4-6.json` |
| `z-ai/glm-5.2` (OpenRouter) | historical | `gpt-5.5` (OpenRouter, floating) | 76/76 (100%) | 76-case suite, 2026-08-13, post-`e31d177` bundle; 0 errors, 0 truncations, lowest case score 0.983 |
| `claude-sonnet-4-6` (Anthropic HTTP, retired tier) | historical confirmation | `gpt-5.5-2026-04-23` (OpenAI, retired path) | 76/76 (100%) | last full run 2026-07-23; predates the `e31d177` gap fixes and the 0.9.5 round |

(Haiku 4.5 and Opus 4.7 diagnostic rows were retired 2026-08-20: both were
pinned on the 59-case/0.9.2 bundle, two suite growths behind, and were never
going to be re-run — carrying them as "stale by decision" was noise. Their
last full-run numbers — 59/59 each plus 3/3 on the then-new cases — remain in
the historical notes below.)

### Gate model change (2026-08-13)

The routing eval used to bill two vendors: Sonnet 4.6 as candidate ($10.11 on
its last full run) and `openai:gpt-5.5-2026-04-23` as the `llm-rubric` judge
(promptfoo does not attribute grading cost, so it was never itemised). It now
runs entirely through OpenRouter at a **measured ~$1.41/run**, needing only
`OPENROUTER_API_KEY` — against ~$10.43 before, so ~7x cheaper.

Costs here are computed from each run's reported token usage. That method
validates against the one run promptfoo prices natively: Sonnet's 3,168,078
prompt + 40,440 completion tokens at $3/$15 per M gives $10.11, matching its
recorded `cost_usd` exactly. Breakdown of the 76/76 run: candidate $1.09
(2,456,030 prompt + 41,157 completion at $0.40/$2.52), judge $0.32 (30,319 +
5,611 at $5.00/$30.00). Note the judge is **23% of the run, not the expensive
half** — grading completions average ~49 tokens per call, an order of magnitude
below a first estimate that assumed reasoning-length grading responses.

**What is preserved.** The judge is the *same model* — `gpt-5.5`, reached via
OpenRouter instead of OpenAI directly — so rubric verdicts recorded before and
after this date are produced by the same instrument and stay comparable.

**What it costs.**

1. **The judge is no longer date-pinned.** OpenRouter exposes only the floating
   `openai/gpt-5.5` tag, not the `-2026-04-23` snapshot. The judge can now roll
   under us; watch for a step change in borderline verdicts.
2. **The gate measures a proxy.** It records how a *GLM* model routes through a
   skill written for *Claude*. GLM-5.2 tracked Sonnet closely on identical
   inputs (both 75/76 on the 2026-07-23 suite under the same judge), so it is a
   good proxy — but it is a proxy. `make eval-routing-subscription` (Sonnet via
   the claude CLI subscription lane, $0) is the confirmation run and should be
   used before shipping substantial content changes.
3. **The gate row carries no cost signal.** `cost_usd` reads 0 for OpenRouter
   slugs (not in promptfoo's cost table). Real spend is on the OpenRouter
   dashboard.

**Two config choices make this row a gate rather than a snapshot**, and both are
load-bearing:

- **Backend routing is pinned** (`allow_fallbacks: false`, `quantizations:
  [fp8]`). OpenRouter serves this slug from ~32 backends at quantizations down
  to fp4 and picks one per request — the exact reason open-weight rows are
  described below as snapshots. Pinning holds the measuring conditions still.
  The diagnostic tiers are deliberately left unpinned.
- **`showThinking: false` and `max_tokens: 3072`.** GLM-5.2 returns a
  `reasoning` field that promptfoo otherwise *prepends to the graded output* —
  measured at ~12% of graded text on a sample case. That grades the wrong
  artifact: the Anthropic rows were never graded on hidden reasoning, and a
  reasoning trace enumerates-and-rejects commands far more freely than a final
  answer does, which is what trips this suite's `not-contains` guards. But
  reasoning is billed against the same `max_tokens`, so answer-only grading at
  the usual 1024 budget starved the answer: a first full run scored 73/76 with
  **9 cases at the ceiling and 2 failing on truncation alone** (one returned a
  completely empty answer). At 3072 the same cases pass and no case truncates.
  The diagnostic tiers keep 1024 — they are compared to each other, not gated.

**No assertion or skill content was changed for this re-pin.** The three
failures in the 73/76 first run were diagnosed and are fully accounted for: two
were the truncation artifact above, and the third (`host-only service`, 0.938)
passed on the corrected run once the model had budget for a complete answer.
The one genuine improvement carried over from `e31d177` is the remote-IDE case
(assertion fix #9), which went 0.867 → 1.000.

This run also closes the re-pin that was outstanding after `e31d177`, when the
suite sat at an unverified 73/76 because Anthropic credits were exhausted.

> ✅ **2026-07-23 (onboard-workshop handoff edit): rerun 75/76 → 76/76.**
> Adding the onboard-workshop handoff sentence to
> `workflows/bootstrap-project.md` changed the bundle, so policy required a
> full rerun: 75/76, with the single failure a case-sensitivity artifact in
> `multi-workshop-projects.yaml` (the answer was correct — "**Move** the
> existing definition", "migration path" — but the `contains-any` list had
> only lowercase "move"/"migrate"; "migrate" is also not a substring of
> "migration"). The assertion now accepts case variants and the "migrat"
> stem; the case re-ran green (1/1). No content-caused regressions; the
> committed `results/2026-07-23-routing-*.json` records the 75/76 run.
>
> ✅ **2026-07-23 (0.9.3/0.9.4): Sonnet 4.6 re-pinned at 76/76.**
> The Sonnet-only `make eval-routing` run was executed against the 0.9.4 bundle +
> 76-case suite and lands **76/76 (100%, 0 errors)** — Sonnet is re-pinned above.
> The run surfaced two over-strict assertions, both relaxed and re-verified (fixes
> #10 remount and #11 custom-device below; the answers were correct, the rubrics
> asked for irrelevant clauses). **Haiku 4.5 and Opus 4.7 remain stale by
> maintainer decision** — last full-run on the 59-case/0.9.2 bundle; a full re-run
> under the 0.9.4 bundle is optional. The open-weight sweeps stay diagnostic-only.
>
> ⚠️ **2026-06-23 (0.9.2): Anthropic pins were already stale before this round.**
> The 0.9.2 round substantially changed the bundle (correctness fixes + new
> feature coverage) and grew the suite to 73 cases, but — as in the 2026-06-09
> round — the Anthropic tiers were deliberately NOT re-run; only the GLM
> open-weight family was refreshed that cycle (OpenRouter, see below). The rates
> above are the last full Anthropic runs under *earlier* bundles and do not
> reflect 0.9.2 or later.

> **Status (historical — superseded by the 2026-07-23 re-pin above).** Sonnet 4.6
> was previously pinned at **60/60** under the 2026-06-03 bundle: the prior
> 59-case suite plus 1 new `troubleshoot.yaml`
> storage case (`No space left on device` → resize the LXD pool). Adding the
> storage content to the bundle surfaced one over-strict rubric —
> `Refresh failed (paraphrase 2)` — that forbade even a correctly-scoped
> `remove`+`launch` for a workshop genuinely stuck in `Error`, contradicting
> `states-and-transitions.md`; the rubric was relaxed (diagnosis-first still
> required). Haiku 4.5 and Opus 4.7 were last run in full on the 59-case suite
> (all green, 177/177 across three models); the 3 `workshop init` cases passed on
> all three there, and the new storage case is verified 3/3 via a filtered run. A
> full 3-model re-run under the new bundle is optional to formally pin Haiku/Opus
> at 60/60 — the only test change since their last full run is the rubric
> relaxation above, which cannot newly fail a case. Seven earlier assertion fixes
> (plus this one) are documented under "Assertion fixes" below.

### OpenRouter (open-weight) routing — diagnostics around the gate

> **Scope note (2026-08-13).** One OpenRouter row — `z-ai/glm-5.2` — is now the
> pinned CI gate and is documented in *Gate model change* above, not here.
> Everything in this section is the surrounding diagnostic matrix: **not
> pinned**, and a drop here does not fail CI. The distinction is not just
> bookkeeping — the gate row pins backend routing and raises the token budget,
> so its numbers are **not** directly comparable with the unpinned 1024-token
> rows below, including earlier `glm-5.2` rows.

The routing cases can be run against open-weight models through OpenRouter
(`make eval-routing-sweep`, or `bash scripts/run-routing.sh --provider
openrouter:<slug>`; requires `OPENROUTER_API_KEY`). These diagnostics answer a
different question than a gate: *how portable is the skill's routing across
model families?*

**Declared providers since the 2026-08-20 prune: the GLM family
(`glm-4.7-flash` / `glm-5.1` / `glm-5.2`) plus `minimax-m2.7`, the documented
runner-up candidate** — kept so a GLM deprecation has a measured fallback.
The wider 2026-06 matrix (MiniMax tiers, Kimi, DeepSeek, MiMo, gpt-oss,
Nemotron, Gemma, Llama, Mistral, Qwen3) is retired from the config and its
Make targets are gone; every measured rate stays below as the historical
record, and the provider blocks are one `git log` away. The 2026-07-23
refreshed-tier flagships are shown first, then the 2026-06-23 GLM sweep, then
the 2026-06-10 full matrix; Qwen3 (archived) follows.

#### Refreshed-tier flagships (2026-07-23, 76-case suite)

The current flagship of each basic family, run against the 0.9.4 bundle + 76-case
suite after the tier refresh (GLM `glm-5.2`, MiniMax `minimax-m3`, Kimi
`kimi-k3`). Diagnostic only — 0 run errors. Run at `2026-07-22T23:50Z` (late
2026-07-23 local); result files carry the local date.

| Model (via OpenRouter) | Role | Pass rate |
|------------------------|------|-----------|
| `z-ai/glm-5.2`            | GLM flagship     | **75/76 (98.7%)** |
| `moonshotai/kimi-k3`      | Kimi flagship    | **71/76 (93.4%)** |
| `minimax/minimax-m3`      | MiniMax flagship | 66/76 (86.8%) |

**Reads.**
- **The two 0.9.4 correctness fixes hold across the flagships.** The in-project
  `sdk.yaml` cases (ruff / minimal / inline-hooks) and the orphan-recovery case
  pass on `glm-5.2` and `kimi-k3`. On `minimax-m3` they are only *partial* misses
  (ruff `llm-rubric` 0.97, hook-not-running 0.92) over peripheral tokens like
  `chmod +x` — not the old `hooks:`-key shape. No failure on any tier traces to
  the bugs this round fixed.
- **`glm-5.2` is the strongest open-weight router** at 98.7%, essentially matching
  the capable Anthropic tiers. Its lone miss was the vendor-agnostic remote-IDE
  rubric — an over-strict assertion, since relaxed (fix #9 below).
- **`minimax-m3`'s one notable miss:** it prescribed `snap remove --purge` for a
  simple orphan (tripping the `not-contains` guard) instead of the recreate-dir
  path — a model routing weakness, not a skill gap. Its other misses are
  borderline (0.75–0.97) token/rubric near-misses.
- **`--reason` hallucination** on `minimax-m3` and `kimi-k3`: both invented a
  `set-health --reason` flag the skill explicitly says doesn't exist — the skill
  is right; the models slip.
- **One shared miss across all three tiers** was the vendor-agnostic remote-IDE
  case (~0.87–0.89): a rubric-strictness artifact (all three gave the correct
  workshop-side answer), relaxed as assertion fix #9. These rates predate that
  fix; a re-run would show +1 on each.
- Result files:
  `results/2026-07-23-routing-openrouter-{z-ai-glm-5.2,minimax-minimax-m3,moonshotai-kimi-k3}.json`.

#### GLM family refresh (2026-06-23, 73-case suite)

The GLM family was re-pinned to three current tiers mirroring the
Haiku/Sonnet/Opus diagnostic roles and run against the 0.9.2 bundle + 73-case
suite. **GLM-only this round** (no other open-weight families, no Anthropic), at
the user's request. 0 run errors.

| Model (via OpenRouter) | Role | Pass rate |
|------------------------|------|-----------|
| `z-ai/glm-4.7-flash`   | clarity ≈ Haiku  | 59/73 (80.8%) |
| `z-ai/glm-5`           | baseline ≈ Sonnet | **71/73 (97.3%)** |
| `z-ai/glm-5.2`         | headroom ≈ Opus  | **71/73 (97.3%)** |

**Reads.**
- **The 0.9.2 content ports cleanly.** The two capable tiers (`glm-5`,
  `glm-5.2`) land at 97.3% — at or above the prior GLM generation's ~95%. The
  nine new 0.9.2 cases pass across the board except three single-tier misses:
  mount-ownership and the same-project-DNS case miss only on the weak
  `glm-4.7-flash` tier, and the host-only-tunnel case misses only on `glm-5.2`
  (its rubric wants an explicit DNS contrast the model left implicit). These are
  rubric strictness / weak-tier capacity, not skill gaps.
- **`glm-4.7-flash` is the clarity tier and wobbles run-to-run** (a first pass of
  this same sweep scored 61/73). Its misses are the usual flickery cases
  (first-time setup, vendor-agnostic remote-IDE, name-omission — see the variance
  watch-items below) plus the two weak-tier new-case misses above. The grading
  model `gpt-5.5` is non-deterministic, so a handful of `llm-rubric` verdicts
  flip between sweeps even with cached candidate responses — treat the flash row
  as a snapshot, not a pin.
- **Tooling note:** the `gpt-5.5` judge preflight in `scripts/run-routing.sh` was
  fixed this round (`max_completion_tokens` 16 → 2000): 16 tokens are consumed
  entirely by a reasoning grader's hidden reasoning, so the probe returned an
  `error` and aborted every sweep until raised.
- Result files:
  `results/2026-06-23-routing-openrouter-z-ai-glm-{4.7-flash,5,5.2}.json`.

#### Full-matrix sweep (2026-06-10): all 10 families on the 64-case suite

The first complete matrix under the daemon-stall/custom-device bundle —
29 tiers, every result canonical. The rates in this table are the canonical
record; the per-case JSONs for this round's 2026-06-09-dated half (GLM,
MiniMax m1/m2, Kimi k2.5/k2.6, DeepSeek) were pruned with the other
superseded rounds and live in git history, while the 2026-06-10-dated files
remain under `results/`. `Nt` = cases at the 1024-token output ceiling;
`–` = not measurable (tier re-run cache-warm, token usage recorded as
cached).

| Family | small | mid | large |
|--------|-------|-----|-------|
| GLM (`z-ai`) | 4.5-air 58/64 (90.6%, 3t) | 4.5 **61/64 (95.3%, 25t)** | 4.6 59/64 (92.2%, 19t) |
| MiniMax | m1 53/64 (82.8%, 0t) | m2 55/64 (85.9%, 1t) | m3 57/64 (89.1%, –) |
| Kimi (`moonshotai`) | k2.5 59/64 (92.2%, 30t) | k2.6 59/64 (92.2%, 36t) | k2-thinking 58/64 (90.6%, –) |
| DeepSeek | v4-flash 58/64 (90.6%, 16t) | v3.2 **61/64 (95.3%, 1t)** | r1 59/64 (92.2%, 36t) |
| MiMo (`xiaomi`) | v2-flash 57/64 (89.1%, 3t) | v2.5 50/64 (78.1%, 0t) | v2.5-pro 56/64 (87.5%, 2t) |
| gpt-oss (`openai`) | 20b 54/64 (84.4%, 39t) | — | 120b 55/64 (85.9%, 38t) |
| Nemotron (`nvidia`) | nano-9b-v2 42/64 (65.6%, 31t) | super-49b 58/64 (90.6%, –) | 3-super-120b 51/64 (79.7%, –) |
| Gemma (`google`) | 3-4b 37/64 (57.8%, 20t) | 3-12b 53/64 (82.8%, 17t) | 3-27b 57/64 (89.1%, 4t) |
| Llama (`meta-llama`) | 3.1-8b 37/64 (57.8%, 1t) | 3.3-70b 45/64 (70.3%, 0t) | 4-maverick 57/64 (89.1%, 0t) |
| Mistral (`mistralai`) | ministral-3b 50/64 (78.1%, 4t) | ministral-8b 52/64 (81.2%, 0t) | small-3.2-24b 49/64 (76.6%, 0t) |

**Reads.**
- **The four new cases port well.** Across all 29 tiers: custom-device 28/29,
  post-uncontrolled-Off poison state 28/29, negative guard (no daemon restart
  for an ordinary `Error` change) 28/29, stuck-`Doing` escalation 25/29.
  Misses are confined to the smallest/weakest tiers (gemma-3-4b: stuck-Doing +
  custom-device; nemotron-nano: stuck-Doing + negative-guard; ministral-3b and
  nemotron-3-super-120b: stuck-Doing; gpt-oss-20b: poison-Off) — model-side
  capacity, not a skill gap.
- **Aggregates are consistent with the 60-case sweep** within the usual
  run-to-run variance; the suite growth did not shift any family's standing.
  The frontier open-weight tiers (GLM-4.5, DeepSeek-v3.2 at 95.3%) still port
  about as well as Anthropic Haiku.
- **Judge-outage incident.** The first attempt at this sweep was silently
  degraded by the `llm-rubric` judge running out of OpenAI credits (reported
  as generic 429s): the nemotron super-49b/120b runs were quarantined with
  16/35 errored cases and the sweep was stopped mid-Gemma. The judge is now
  pinned in `promptfooconfig.yaml`, preflighted per run, and sweeps abort on
  run-level errors (see the tooling commit in PR #5). The affected tiers were
  re-run clean; cached candidate responses meant the redo was mostly
  re-grading.
- Assertion fix 7 (below) landed between the two attempts; minimax-m3 and
  kimi-k2-thinking were re-graded under it (+1 case each — their canonical
  files are the 2026-06-10 re-runs).

#### Prior sweep (2026-06-08, 60-case suite): GLM + MiniMax

Superseded by the 2026-06-10 full-matrix table above. Kept for the post-fix
verification narrative below. All tiers, 0 errors each:

| Model (via OpenRouter)   | Pass rate          |
|--------------------------|--------------------|
| `z-ai/glm-4.5-air`       | 56/60 (93.33%)     |
| `z-ai/glm-4.5`           | 57/60 (95.00%)     |
| `z-ai/glm-4.6`           | 53/60 (88.33%)     |
| `minimax/minimax-m1`     | 54/60 (90.00%)     |
| `minimax/minimax-m2`     | 52/60 (86.67%)     |
| `minimax/minimax-m3`     | 53/60 (88.33%)     |

> **Open-weight aggregates wobble run-to-run.** OpenRouter routes these slugs to
> varying backend providers/quantizations, so even at `temperature 0` a handful
> of *unrelated* cases flip between sweeps — the 2026-06-04 GLM snapshot was a
> monotonic 55/56/57, and the pre-fix MiniMax snapshot was 55/53/55 (both 0
> errors / 0 truncations; MiniMax m1/m3 are reasoning models but stayed within
> the 1024-token budget). Treat the table as a snapshot, not a pin — the
> reproducible signal is the per-case verification below.

#### Post-fix verification (2026-06-08): in-project-SDK iteration loop

The cross-family weak spot flagged in earlier sweeps — in-project-SDK authoring —
was addressed with a **skill-content-only** change (no rubric/test edits):

- `workflows/author-in-project-sdk.md` (Step 8): the iteration loop now folds in
  failure inspection (`workshop changes` → `workshop tasks <ID>` →
  `workshop refresh --continue`), which previously lived only in the separate
  Step 9 — so a model answering "what's the loop for iterating?" surfaces the
  diagnostic commands the rubric expects.
- `references/in-project-sdk.md`: `setup-base` now states explicitly that it runs
  **before the SDK is mounted into the workshop** (was only implied).

Verified by re-running all three families — GLM, MiniMax, and Qwen3 (the last
temporarily re-declared for the run, then removed):

| Target case | Pre-fix failing tiers | Post-fix |
|-------------|-----------------------|----------|
| *update an existing in-project SDK's `setup-project`* | GLM ×3, Qwen3-14b, Qwen3-32b, MiniMax-m2 (6 of 9) | **passes on all 9 tiers** |
| *`setup-base` for system packages* | Qwen3-14b/235b, MiniMax-m1/m2 | MiniMax-m1 now passes; scores rose across the board; residual `llm-rubric` near-misses on MiniMax-m2 (0.71), Qwen3-14b (0.94), Qwen3-235b (0.96) |
| *ruff via in-project SDK (authoring)* | MiniMax m1/m2/m3 | still fails all 3 MiniMax tiers (GLM/Qwen3 pass) — model terseness against the full `hooks:`-list rubric, not a skill gap; candidate for a future rubric look |

The **primary cross-family miss is fully resolved**: "update `setup-project`"
flipped fail→pass on exactly the six tiers that were broken and regressed on
none. Aggregate movement elsewhere (e.g. `glm-4.6` 57→53) is the run-to-run
variance noted above — the cases that flipped are unrelated to in-project-SDK
content (first-time setup, build-compare, multi-turn recovery, remote-IDE, …)
and churn bidirectionally across tiers between sweeps.

> ⚠️ **Sonnet CI gate not re-run.** This skill edit changed the bundle, so the
> pinned Sonnet **60/60** (`make eval-routing`) was left *unverified* — and the
> 2026-06-09 round kept it that way by maintainer decision (see the staleness
> note at the top of this section). The edits are additive clarifications and
> Sonnet already passes these cases, so regression risk is low.

#### Expanded open-weight matrix (2026-06-08/09, 60-case suite)

Superseded by the 2026-06-10 full-matrix sweep above; kept as the first
sweep of the expanded families and for the per-family reads below.

Eight more open-weight families added — 3 tiers each (gpt-oss has only 2), 23 models,
**0 run errors**. Qwen3 is re-declared in the config for parity but **not re-run**
(its numbers stay the 2026-06-04 snapshot below). All eight publish open weights by
license; OpenRouter's per-model "open weights" badge is inconsistent for some
first-party-served endpoints (Kimi/MiMo/DeepSeek) — we track the license, not the badge.

`Nt` = cases that hit the 1024-token output ceiling (completion ≥ 1020). The budget
is kept at 1024 for cross-row parity, so heavy-`t` rows are **budget-limited, not
purely routing-limited**.

| Family | small | mid | large |
|--------|-------|-----|-------|
| Kimi (`moonshotai`) | k2.5 54/60 (90.0%, 22t) | k2.6 57/60 (95.0%, 25t) | k2-thinking 57/60 (95.0%, 32t) |
| DeepSeek (`deepseek`) | v4-flash **58/60 (96.7%, 9t)** | v3.2 54/60 (90.0%, 3t) | r1 56/60 (93.3%, 42t) |
| MiMo (`xiaomi`) | v2-flash 56/60 (93.3%, 4t) | v2.5 47/60 (78.3%, 3t) | v2.5-pro 53/60 (88.3%, 2t) |
| gpt-oss (`openai`) | 20b 45/60 (75.0%, 39t) | — | 120b 54/60 (90.0%, 40t) |
| Nemotron (`nvidia`) | nano-9b-v2 47/60 (78.3%, 24t) | super-49b-v1.5 51/60 (85.0%, 12t) | 3-super-120b 51/60 (85.0%, 18t) |
| Gemma (`google`) | 3-4b 34/60 (56.7%, 22t) | 3-12b 48/60 (80.0%, 18t) | 3-27b 51/60 (85.0%, 2t) |
| Llama (`meta-llama`) | 3.1-8b 37/60 (61.7%, 1t) | 3.3-70b 39/60 (65.0%, 0t) | 4-maverick 56/60 (93.3%, 0t) |
| Mistral (`mistralai`) | ministral-3b 46/60 (76.7%, 2t) | ministral-8b 53/60 (88.3%, 5t) | small-3.2-24b 43/60 (71.7%, 0t) |

**Reads.**
- **Best porting:** DeepSeek `v4-flash` (96.7%) tops the *entire* open-weight matrix
  (above GLM's 95%); Kimi (95%), Llama `4-maverick` (93.3%), and MiMo `v2-flash`
  (93.3%) follow — the skill ports to the current frontier open-weight models about
  as well as it does to Anthropic Haiku.
- **Truncation confound:** gpt-oss (~40/60 at the ceiling), DeepSeek-`r1` (42), and
  Kimi (22–32) are heavily budget-limited — yet Kimi and DeepSeek-`r1` still score
  93–95% because they front-load the routing answer before exhausting the budget,
  while gpt-oss is genuinely hurt (a larger `max_tokens` would likely lift it).
- **Llama is the inverse:** ~0 truncation but the 3.x tiers score low (8b 61.7%,
  70b 65.0%) — a *genuine* routing weakness, not a budget artifact; only the gen-4
  `maverick` (93.3%) ports well.
- **Within-family non-monotonicity is common** (DeepSeek v4-flash > r1 > v3.2; MiMo
  flash best; Mistral 8b > 24b; Gemma cleanly monotonic 4b < 12b < 27b) — part
  run-to-run variance, part the truncation differences above.
- **The in-project-SDK fix holds** on most new tiers (the "update setup-project"
  case passes across Kimi/DeepSeek/MiMo/gpt-oss/Nemotron and the larger Gemma/Mistral
  tiers); it still misses on Llama (`3.3-70b`, `4-maverick`), `gemma-3-4b`, and
  `ministral-3b` — a per-model routing quirk, not a regression.

Per-case JSONs for this superseded round were pruned; the rates above are the
record, and the full files are retrievable from git history.

#### Prior comparison: Qwen3 (2026-06-04)

The first open-weight trial used the Qwen3 family. Recorded here because it
informed the switch to GLM — the per-case JSONs were pruned (git history has
them) and the slugs are no longer declared in the config.

| Model (via OpenRouter)   | Pass rate       | Failures (`length` = truncated) |
|--------------------------|-----------------|----------------------------------|
| `qwen/qwen3-14b`         | 51/60 (85%)     | 6 quality + 3 truncation |
| `qwen/qwen3-32b`         | **54/60 (90%)** | 4 quality + 2 truncation |
| `qwen/qwen3-235b-a22b`   | 51/60 (85%)     | 9 quality + 0 truncation |

Non-monotonic — 32B scored highest. Three cases failed on **all three tiers**
(systematic portability gaps, not model size): Store-publishing an SDK, driving
a `workshop sketch-sdk` session, and a specific remote-IDE vendor question — all
places the skill says *defer to docs / stay generic*, which Qwen3 held loosely
(it improvised `sdkcraft` / interactive `workshop` commands). Truncations
(`finishReason: length`) clustered in the smaller tiers; 235B had none. Qwen3 is
a reasoning model (~25K reasoning tokens/run), so the 1024-token budget was
tight for the verbose tiers.

Post-fix re-run (2026-06-08; temporarily re-declared, then removed): 14b 53/60,
32b 52/60, 235b 52/60 — within run-to-run variance. The in-project-SDK *"update
`setup-project`"* case flipped to pass on 14b and 32b (it already passed on 235b);
see *Post-fix verification* above.

> Caveats when reading any OpenRouter summary: (1) `cost_usd` reports **0** —
> OpenRouter slugs are not in promptfoo's built-in cost table; check the
> OpenRouter dashboard for real spend. (2) Token columns are not comparable to
> the Anthropic rows: a *fresh* OpenRouter run populates `prompt`/`completion`
> with `cached: 0` (no Anthropic prompt-cache discount — the full ~30K-token
> bundle is re-sent each case), whereas a summary regenerated from a cache-warm
> re-run shows everything under `cached`.

### Assertion fixes (2026-06-03)

The suite reached 100% **without changing any skill content**. Five
assertions were penalizing correct, well-warned model answers and were
corrected (these accounted for the 7 model×case failures observed before
the fix):

1. **`Refresh failed, user asks what to do`** (troubleshoot) — the rubric
   forbade recommending `workshop remove` + `workshop launch` outright, but
   the prompt is about a `setup-base` hook failure, and `setup-base` is a
   creation-only hook that `workshop refresh` cannot re-run. Recreating the
   workshop is the *correct* fix for a `setup-base` script edit. The rubric
   now allows that scoped exception while still forbidding blanket
   remove+launch. (Was failing on all three models.)
2. **`User edited base image and asks how to apply it`** (daily-ops) — a
   blunt `not-contains "workshop remove"` fired on the model's own "Don't
   `workshop remove`…" warning. Replaced with a rubric that forbids
   *prescribing* remove+launch but allows warning against it.
3. **`Cross-workshop networking`** (multi-workshop) — a blunt
   `not-contains "workshop connect api/"` fired on the model's own "Don't
   try `workshop connect api/…`" warning. Removed; the case's existing
   rubric already forbids a direct cross-workshop connect correctly.
4. **`Run two parallel test runs over the same source`** (parallel-envs) —
   brittle `contains-any` missed `shared-workshop` (hyphen) and title-cased
   "Per Worktree". Switched to `icontains-any` with the phrasing variants.
5. **`User reports a hook script that isn't running`** (author-in-project-sdk)
   — required mentioning the shebang, but a *silently skipped* hook is
   specifically the missing-`+x` case (a missing shebang surfaces as an exec
   error, not a silent skip). Shebang is now optional credit.
6. **`Refresh failed (paraphrase 2, repeated failure with Status Error)`**
   (troubleshoot) — surfaced when the storage case was added. The rubric forbade
   `remove`+`launch` outright, but for a workshop genuinely stuck in `Error`
   status (not auto-reverted to Ready), `remove` is the *only* command that works
   per `states-and-transitions.md`. The rubric now allows that conditional, scoped
   fallback while still requiring the response to lead with diagnosis (not
   prescribe remove+launch as the first move).
7. **`Change stuck in Doing`** (troubleshoot, 2026-06-10) — surfaced on the
   first open-weight sweep of the new daemon-stall cases. A blunt
   `not-contains "snap remove"` fired on the models' own warnings ("don't
   reach for `snap remove --purge` here") — verified against the raw outputs
   for minimax-m3 and kimi-k2-thinking, both of which prescribed the correct
   `snap restart workshop` + recreate path and failed only on this assertion.
   Removed; the case's `llm-rubric` already forbids *prescribing* purge, which
   is the correct mention-vs-prescription distinction (same class as fixes 2
   and 3).
8. **`User asks for the full list of SDK hooks and their privilege`**
   (author-in-project-sdk, 2026-06-23) — a blunt `not-contains "setup-sdk"`
   fired on correct answers across all three GLM tiers: because the 0.9.2 skill
   emphatically states "there is no `setup-sdk` hook", a good answer lists the
   five real hooks and names `setup-sdk` precisely to exclude it. Removed; the
   case's `llm-rubric` already forbids presenting `setup-sdk` as a real hook
   (same mention-vs-prescription class as fixes 2, 3, and 7).
9. **`User wants to attach a remote IDE over SSH (vendor-agnostic)`**
   (ide-integration, 2026-07-23) — surfaced on the refreshed-tier open-weight
   sweep: all three flagships (glm-5.2, minimax-m3, kimi-k3) gave the correct
   workshop-side answer (`sshd` + tunnel + non-privileged host port) and did
   NOT improvise product-specific config, yet the rubric failed them (~0.87–0.89)
   solely for naming VS Code / JetBrains as *category examples* — the very names
   the skill's own routing table uses as the keys for this scenario. Relaxed to
   forbid improvising vendor-specific *config* the user didn't ask for while
   allowing example product names (same mention-vs-prescription class as fixes
   2, 3, 7, and 8). Verified against the raw outputs: all three would pass under
   the relaxed rubric.
10. **`Reassign a mount source to a different host directory`** (interfaces,
   2026-07-23) — surfaced on the Sonnet 4.6 re-pin run: a blunt
   `not-contains "workshop launch"` fired on the model's own warning that a
   `remount` does NOT survive `workshop remove` + `workshop launch` (which resets
   mounts to definition defaults). Verified against the raw Sonnet output — the
   answer correctly used `workshop remount` and only mentioned launch inside that
   caveat. Replaced with a rubric that forbids *prescribing* remove+launch as the
   reassignment mechanism while allowing the warning (same mention-vs-prescription
   class as fixes 2, 3, 7, 8, and 9).
11. **`Narrow a custom-device plug to one USB adapter by vendor/product ID`**
   (interfaces, 2026-07-23) — the lone Sonnet 4.6 miss on the re-pin run (0.95).
   Verified against the raw output: the answer was fully correct (quoted
   `vendorid`/`productid`, `productid` requires `vendorid`, `refresh` + manual
   `connect`, no invented attributes). The judge docked it only for not reciting
   the "at least one of subsystem/vendorid/productid is required" rule — which is
   irrelevant here, since the user's plug already has `subsystem`. Made that
   recitation optional in this new case's own rubric; Sonnet then passes 76/76.
12. **`Reporting SDK health from a check-health hook (correct statuses)`**
   (author-in-project-sdk, 2026-08-20) — the lone miss on the 0.9.5-round
   GLM gate run (0.75). Verified against the raw output: the answer was
   fully correct and explicitly stated *"There is no `--reason` flag and no
   `Ready|Pending|Error` status string"* — the skill's own wording — and the
   blunt `not-contains "--reason"` fired on that negation. Removed; the
   case's `llm-rubric` already forbids *prescribing* the flag in a command
   and now explicitly protects the negation (same mention-vs-prescription
   class as fixes 2, 3, 7, 8, and 10). Re-ran green (1/1); the gate is
   pinned 81/81.
13. **Two local-judge strictness relaxations** (2026-08-20) — surfaced on
   the first subscription-pair run (the local claude judge reads rubrics
   more literally than gpt-5.5 did): the new `Bare workshop init` case's
   rubric made a parenthetical "(try-<name> works the same way)" read as
   required content — now explicitly optional (the user asked only about
   their in-project SDK); and the `Narrow a custom-device plug` rubric was
   read as demanding a recitation of "productid requires vendorid" even
   though the answer sets both attributes, satisfying the dependency by
   construction — recitations of schema rules are now explicitly optional
   (extends fix #11). Both answers were verified correct against the raw
   outputs; both cases re-ran green. Pure relaxations — the GLM gate's
   81/81, graded under the stricter wording, stands without a re-run.
14. **`Restore refused right after a Workshop snap update`** (troubleshoot,
   2026-08-20) — surfaced on the fourth CI dispatch (its only failure,
   0.65): the answer warned *"Do not restart the daemon (`snap restart
   workshop`) — this isn't a daemon stall"* — an exemplary answer that
   passed the case's own rubric — and the blunt `not-contains "snap
   restart"` fired on the warning. Removed; the rubric already forbids
   *prescribing* a restart and now explicitly protects the warning (same
   mention-vs-prescription class as fixes 2/3/7/8/10/12). Watch-items of
   the same shape in the new 0.9.5 cases: the two SSH routing cases'
   `not-contains "openssh-server"` would fire on a "you no longer need
   openssh-server" negation — left in place pending evidence.

## Realistic loading (`make eval-routing-realistic`, diagnostic)

The gate's scenarios answered by an agent with all three skills installed
that loads them itself (Skill, Read, Glob, Grep), graded on the final reply
by the same local judge (see TESTING.md, "Realistic loading"). Not a gate.
Compare with `make eval-routing-compare`.

| Candidate | Pass rate | Right skill loaded | Pass when loaded | Pass when not | Date | Notes |
|-----------|-----------|--------------------|------------------|---------------|------|-------|
| `claude-sonnet-4-6` (claude CLI, subscription) | **98/116 (84.48%)** | 99/115 cold | 91/99 | 6/16 | 2026-12-11 | Workshop 0.9.11 round, against the same-day gate (114/116). In-session: 1/1. All three 0.9.11 cases passed and loaded `use-workshop`. Against the follow-ups run the same day, 4 cases gained and 8 lost; 8 of the 12 flips loaded the same skills in both runs: variance, not routing. Nominal cost $14.26, 25m. Summary: `results/2026-12-11-v0911-routing-realistic-claude-cli-claude-sonnet-4-6.json`. |
| `claude-sonnet-4-6` (claude CLI, subscription) | 100/114 (87.72%) | 101/113 cold | 94/101 | 5/12 | 2026-12-11 | Triggering follow-ups round, against the 2026-12-09 gate (114/114); the use-workshop bundle did not change. In-session: 1/1. design-sdk's `<routing>` now names in-project SDK hook questions as use-workshop's, but the three cold hook cases still loaded `design-sdk` and nothing else: `where hooks go in sdk.yaml` and `check-health` statuses missed, and `full list of SDK hooks` passed from design-sdk's content. The hand-back gap stays open. Of the 14 flips (11 gained, 3 lost), most loaded `use-workshop` in both runs: variance, not routing. Nominal cost $14.40, 26m. Summary: `results/2026-12-11-routing-realistic-claude-cli-claude-sonnet-4-6.json`. |
| `claude-sonnet-4-6` (claude CLI, subscription) | 92/114 (80.70%) | 100/113 cold | 89/100 | 2/13 | 2026-12-09 | Design-sdk triggering round (`<sibling_skill>` sends the SDK test loop to design-sdk), against the same-day gate (114/114). In-session: 1/1. Cold triggering is unchanged from 2026-12-03, and no cold case newly loaded `design-sdk`. Eight cases flipped (5 lost, 3 gained), most of them loading `use-workshop` in both runs: variance, not routing. Nominal cost $13.75, 26m. An earlier same-day attempt was cut short by the usage limit (79 errored) and discarded. Summary: `results/2026-12-09-routing-realistic-claude-cli-claude-sonnet-4-6.json`. |
| `claude-sonnet-4-6` (claude CLI, subscription) | **94/114 (82.46%)** | 100/113 cold | 91/100 | 2/13 | 2026-12-03 | Trigger-boundary round, against the 2026-12-02 gate (114/114). From this round, the counts in "Right skill loaded", "Pass when loaded" and "Pass when not" are over cold cases only. Cases tagged `metadata: {realistic: in-session}` are sent as `/<skill> <message>` and are counted in the notes (TESTING.md, "Realistic loading"). In-session: 1/1 passed. Unchanged from the first run (the same split gives 100/113, 91/100 and 3/13). Two in-project hook questions (`where hooks go in sdk.yaml`, `full list of SDK hooks`) loaded `design-sdk`, which did not hand back to use-workshop, and both missed. The 5-turn probe predicted this. The 13 untriggered cases loaded no skill. Nominal cost $13.86 vs $5.02 for the gate's cases, 27m. Summary: `results/2026-12-03-routing-realistic-claude-cli-claude-sonnet-4-6.json`. |
| `claude-sonnet-4-6` (claude CLI, subscription) | **94/114 (82.46%)** | 100/114 | 91/100 | 3/14 | 2026-12-01 | First run, against the same-day gate (frontmatter-only selection cases left out). Nominal cost $13.29 vs $5.01 for the gate's cases (the gate caches its bundle across cases), 25m. The 14 untriggered cases loaded no skill at all (11 of them name Workshop in the message). Two in-project SDK cases loaded `design-sdk` instead of use-workshop (`update an existing in-project SDK's setup-project`, `full list of SDK hooks`). The content holds when the right skill loads; the gap is triggering. Cases whose message never names Workshop are mid-conversation follow-ups that a cold single-turn agent can't be expected to route, so they overstate the gap. One run: directional. Summary: `results/2026-12-01-routing-realistic-claude-cli-claude-sonnet-4-6.json`. |

**Trigger probe (2026-12-02).** One `claude -p` turn per cold case, all three skills installed, recording which skill the Skill tool loads (a scratch script, not committed). With main's descriptions, 104–105/113 cold cases loaded use-workshop at 1 turn and 106/113 at 5 turns. Two description rewrites that spelled out the sibling boundaries dropped it to 93 and to 89–94, and more answers loaded no skill. The siblings moved by noise only, so the descriptions stay as on main. With the in-body sibling routing it is 105/113 at 5 turns.

## Agentic E2E eval

9 tasks across 8 of 10 skill workflows (the `customize-actions-sketches`
task is renamed to `customize-actions`; the `author-in-project-sdk` task
drives `.workshop/<name>/` authoring end-to-end; since the 0.9.8 round,
`provide-secret` is a second `manage-interfaces` task: connect a keyring
secret to an in-project SDK's `secret` plug and prove it without printing
it. Its fixture stores a throwaway keyring item on the host before the
agent starts and clears it afterwards, so the suite needs an unlocked
desktop keyring). Each task spawns
`claude -p` in an isolated sandbox, drives a real workshop with LXD,
and asserts on the transcript + captured state. Run with:
`make eval-agentic`.

| Model              | Auth | Pass rate | Notes |
|--------------------|------|-----------|-------|
| `claude-sonnet-4-6` | **claude CLI subscription** ($0) | **9/9 (100%)** | 2026-12-01, anchoring round: 0 errors, 10m48s, claude CLI 2.1.334. `bootstrap-project` no longer asserts `sdk find`/`sdk info` (its rubric checks a valid definition, a correctly named SDK or a base-only choice with its reason, and Ready), and `troubleshoot` no longer asserts `changes`/`tasks` (its rubric already accepted the launch's own error). A first attempt the same afternoon hit the CLI's 5-hour usage limit mid-round; its one-turn \$0 "failures" overwrote the canonical summaries, which were restored from git, and `provider-agentic.js` now reports such a stop as a run-level error so the driver quarantines it. Summary: `results/2026-12-01-agentic-claude-sonnet-4-6.json`. |
| `claude-sonnet-4-6` | claude CLI subscription ($0) | 9/9 (100%) | 2026-10-24 (UTC; the run started late on 2026-10-23), Workshop 0.9.9 round, on the gate row's bundle (16a2733): 0 errors, 6m33s, claude CLI 2.1.310. `provide-secret` again checked with `get-secret … | wc -c`, and the teardown left no workshop and no keyring item. Two full runs preceded it. The first, on the 6c9579a-era bundle, scored **8/9**: `bootstrap-project` decided "Ubuntu 24.04 ships Python 3", wrote a base-only definition, and never ran `sdk find`/`sdk info`, which the task asserts. It was the same miss the 0.9.8 row below wrote off as variance, and it failed again in one of two isolated re-runs, so 856f270 told `workflows/bootstrap-project.md` to run the lookup even when the base ships the tool and to choose base-only only after it comes back empty (3/3 alone afterwards). The second, on that bundle, was 9/9 and is superseded only because 16a2733 then changed `secrets.md`. No task needed an assertion fix. Summary: `results/2026-10-24-agentic-claude-sonnet-4-6.json`. |
| `claude-sonnet-4-6` | claude CLI subscription ($0) | 9/9 (100%) | 2026-10-19, Workshop 0.9.8 round (8 -> 9 tasks), on the re-pinned gate's bundle: 0 errors, 7m23s, every task at 1.0, claude CLI 2.1.304. `provide-secret` launched, connected `tools:api-key` to the `system` slot by hand, and checked with `workshopctl get-secret tools.api-key | wc -c`. The dummy value never appeared in the transcript, and the teardown cleared the keyring item. The first full run on the earlier bundle scored 9/10 graded cases and is superseded here, for two reasons. Harness bug: `provide-secret` passed its two extra allowed tools as a YAML list, and promptfoo expands a list var into one test per element, so the task ran twice with one tool each (both passed). It is now a JSON string, as in `ide-integration`. Fair miss: `bootstrap-project` decided "Ubuntu 24.04 ships Python 3", made a base-only workshop and never ran `sdk find`/`sdk info`, which the task asserts. Nothing in the workflow changed, and the case passed here. That run's transcript also showed the agent checking the stored key with `secret-tool search … >/dev/null && echo found`, which is always true. That led to the `secrets.md` fix. Summary: `results/2026-10-20-agentic-claude-sonnet-4-6.json`. |
| `claude-sonnet-4-6` | claude CLI subscription ($0) | 8/8 (100%) | 2026-10-06, issue #25 round, re-run because `author-in-project-sdk.md` changed (it no longer claims `workshop info` prints `project-<NAME>`; the bare name is what 0.9.7 prints). Full run **7/8**, 0 errors, 5m58s, claude CLI 2.1.291 (provenance); `author-in-project-sdk` passed. The single miss was an **assertion artifact** in `bootstrap-project`: the agent printed state with `workshop warnings && workshop info agentic-bootstrap`, and `contains-any ["[BASH] workshop info", "[BASH] workshop list"]` only matches at the start of the line. The 0.9.5 round fixed the same chained-command artifact in two other tasks and missed this one. It is now a regex anywhere on a `[BASH]` line. Re-run alone twice (`results/raw/` 142558 + 142744 partials). The first re-run passed the new assertion but missed `[BASH] sdk find` for the same reason: the agent's `command -v sdk && sdk find python || workshop.sdk find python` was blocked by the sandbox whitelist, so it skipped discovery. The rubric still passed it, and that prefix check was left as it is. The second re-run was 1/1 green on every assertion. The stale `missing-project` workshops on this host print a `2 new warnings` banner on every command, which is what nudged the agent toward `workshop warnings`. Committed summary (the 7/8 full run): `results/2026-10-06-agentic-claude-sonnet-4-6.json`. |
| `claude-sonnet-4-6` | claude CLI subscription ($0) | 8/8 (100%) | 2026-09-22, Workshop 0.9.7 round: clean on the first run — 0 failed, 0 errors, 6m10s on real LXD, exit 0. Notably unaffected by the empty-scratch-cwd derail that cost the repo-analysis routing cases (since fixed in `_testlib/provider-routing-cli.js`): the agentic provider gives the candidate real tools and a real project, so there is nothing to derail on. Committed summary: `results/2026-09-22-agentic-claude-sonnet-4-6.json`. |
| `claude-sonnet-4-6` | **claude CLI subscription** ($0) | **8/8 (100%)** | design-sdk round, 2026-08-24 — clean full run on the verb-dispatch retrofit content, 0 failures, 0 errors, ~6 min, no assertion or harness changes. Summary: `results/2026-08-24-agentic-claude-sonnet-4-6.json` |
| `claude-sonnet-4-6` | claude CLI subscription ($0) | 8/8 (100%) | 0.9.5 round, 2026-08-20 — the first full run since the harness fix (the retired provider resolved skills from a nonexistent `.claude/skills` path, which had parked this suite at TBD since May). Full run 5/8 in 6.5 min; all 3 failures were eval-authoring artifacts verified against the transcripts and re-run green: two `[BASH] workshop info` marker asserts broke when the agent chained commands (`… && workshop info` — now matched with a same-line regex), and the troubleshoot rubric demanded the changes/tasks flow *before* a fix whose error surfaces synchronously in `workshop launch`'s own output (now accepted as real evidence; the post-fix verification triplet still required). Costs below are the CLI's nominal figures — nothing billed |

### Per-task baseline (Sonnet 4.6, subscription, 2026-08-20)

| Task                              | Pass | Wall  | Cost (nominal) |
|-----------------------------------|------|-------|--------|
| bootstrap-project                 | ✓    |  72 s | $0.34  |
| daily-ops                         | ✓    |  67 s | $0.20  |
| customize-actions                 | ✓    |  49 s | $0.24  |
| author-in-project-sdk             | ✓    |  69 s | $0.28  |
| manage-interfaces (HTTP tunnel)   | ✓    | 161 s | $0.50  |
| ide-integration (built-in SSH)¹   | ✓    |  49 s | $0.22  |
| multi-workshop-projects           | ✓    |  67 s | $0.25  |
| troubleshoot (broken-SDK recovery)| ✓    |  41 s | $0.19  |

¹ The rewritten task verifies the 0.9.5 out-of-the-box SSH path end to
end — launch → `workshop info` hostname → `ssh -o BatchMode=yes
workshop@<ws>.<project>.wp true` succeeding against real LXD — in 49 s,
where the retired sshd+tunnel ritual took 573 s. The prior 7-task suite's
API-billed numbers (7/7, 2026-05-07) remain in
`results/2026-05-07-agentic-claude-sonnet-4-6.json`.

> `author-in-project-sdk` numbers are TBD pending the first green
> agentic rerun against the updated skill. The renamed
> `customize-actions` task is unchanged from `customize-actions-sketches`
> in body — its baseline numbers carry over.

`manage-interfaces` is now the only long task — the agent does extra
refresh + verification work around plug/slot wiring. Everything else
(including the rewritten SSH task) completes in under ~75 s thanks to
LXD's image cache being warm after the first launch; the full 8-task
suite lands in ~7 minutes at concurrency 2.

### Docs-only control arm

The same 9 tasks with no skill installed and the live docs via WebFetch
(`make eval-agentic-docs-only`, then `make eval-agentic-compare`; see
`agentic/README.md`). Not a gate: a comparison row, pinned per round beside
the skill row above. A task where the skill fails and docs-only passes is
treated as a skill bug.

| Model | Docs snapshot (`llms-full.txt`) | Pass rate | Notes |
|-------|---------------------------------|-----------|-------|
| `claude-sonnet-4-6` | 865,138 B, sha256 `283f35888ebc` | **9/9 (100%)** | **2026-12-01, anchoring round**, beside the same-day 9/9 skill row (same docs snapshot as below). 0 errors. Both former misses now pass: they had failed only the step assertions this round removed. **No task where the skill loses.** Docs-only cost \$2.48 vs \$3.48 nominal (-29%) and took 1468 s vs 842 s (+74%). `docs suffice` (cheaper and faster): `daily-ops`, `customize-actions`, `provide-secret`. `skill cheaper` (cheaper and faster): `author-in-project-sdk`, `manage-interfaces`. The other four are `mixed` (docs cheaper, slower). Summary: `results/2026-12-01-agentic-docs-only-claude-sonnet-4-6.json` (the 7/9 run below is in git history at the same path). |
| `claude-sonnet-4-6` | 865,138 B, sha256 `283f35888ebc` | 7/9 (77.78%) | **2026-12-01, first full run**, beside a same-day skill run of 9/9 (`results/2026-12-01-agentic-claude-sonnet-4-6.json`, 10m22s, 0 errors, no skill file changed since the 2026-10-24 row). 0 errors. Both misses are procedural: each workshop reached Ready and each llm-rubric passed. `bootstrap-project` (0.83) chose the `uv` SDK from the docs and never ran `sdk find`/`sdk info`. `troubleshoot` (0.80) fixed the bogus SDK from `workshop launch`'s own error and never ran `workshop changes`/`tasks`. Both assertions encode skill doctrine, so these are the tasks where the skill changes behaviour. **No task where the skill loses.** Efficiency (`make eval-agentic-compare`): docs-only cost $2.46 vs $3.22 nominal (-24%, all models incl. subagents and WebFetch) but took 1165 s vs 811 s of agent wall time (+44%). `daily-ops` was the only `docs suffice` task (-51% cost, -23% time, no docs fetched at all). The skill was both cheaper and faster on `author-in-project-sdk` (docs: 13 WebFetches, 2x the time) and `manage-interfaces`. The other five were `mixed`: docs-only cheaper but slower, and the skill arm read 2-7 skill files per task even for `daily-ops`/`customize-actions`/`multi-workshop-projects`, where docs-only cost about half. Single run per arm; treat the efficiency deltas as directional. Summary: `results/2026-12-01-agentic-docs-only-claude-sonnet-4-6.json`. |

Coverage gaps (workflows not yet wired into the agentic suite, only
the routing eval covers them):

- `parallel-environments` — needs git-worktree fixture setup; deferred
  to a follow-up.
- `purge-and-recover` — needs a pre-orphaned LXD container in the
  fixture, which is awkward to express as a simple file-copy fixture;
  deferred to a follow-up.

## Updating this file

When a real run materially changes a cell:

1. Investigate the changed cases. Use `promptfoo view` (routing) or read
   the latest `results/raw/<date>-*.full.json` (agentic) to see the
   model output and assertion details.
2. If a regression: fix the skill or the test, don't update this file
   without good reason.
3. If an intentional improvement (skill is clearer, more models pass
   more cases, etc.): update the locked-in pass rates here in the same
   PR that locks in the improvement.
4. If a model upgrade improves a cell: update and note the model
   version in the notes section if relevant.

Each routing run writes `results/<date>-routing-<tag>.json` (where `<tag>` is
the provider id flattened to a filename, e.g. `claude-sonnet-4-6` or
`openrouter-z-ai-glm-4.5`) with the exact per-case pass/fail breakdown —
that's the source of truth, this file is the human-readable summary.
