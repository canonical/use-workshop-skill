---
name: use-workshop
description: Operate the Workshop CLI fluently — launch and refresh workshops, run commands inside them, manage interfaces, debug failed changes, and orchestrate parallel environments via git worktrees. Use when the user mentions workshop, .workshop.yaml, an LXD-backed dev environment, or wants to plan/edit a workshop definition.
argument-hint: "[init|run|actions|sdk|connect|worktrees|ide|multi|debug|purge] [details]"
---

<!-- SPDX-License-Identifier: GPL-3.0-only -->
<!-- Copyright 2026 Canonical Ltd. -->

<essential_principles>
Five rules that always apply to operating Workshop. These come first; every workflow assumes them.

1. **The workshop is an isolation boundary.** Processes running inside a workshop cannot reach host resources except through declared interface connections. State this when relevant; do not assume any specific workload runs inside. The boundary is an LXD container by default; `runtime: lxd-vm` (experimental; `confinement: virtual-machine` before 0.9.8) makes it a full VM with different rules — see `references/runtime.md` before answering anything about VM workshops.

2. **State changes are async.** Every mutating command produces a numbered `change` composed of `tasks`. Diagnose from evidence, never guess: when a command prints its own error (a bad SDK name fails right at `workshop launch`), that output is the evidence; when it doesn't (`--no-wait`, a hang, a `Waiting`/`Error` status with no cause shown), use `workshop changes` then `workshop tasks <ID>`.

3. **Refresh is non-destructive; prefer it to remove+launch.** If `workshop refresh` errors, rerun with `--wait-on-error` to pause in `Waiting`, investigate via `workshop shell`, then `--continue` (after fixing) or `--abort` (to revert). Constraint: `--wait-on-error` is single-workshop only.

4. **Auto-connect vs manual-connect differs by interface.** Mount and GPU auto-connect. Camera, desktop, ssh-agent, custom-device, `secret` (0.9.8+), and most tunnel cases require an explicit `workshop connect <plug-ref> [<slot-ref>]` after launch — a `connections:` entry does not do it for them. If the user wants those, schedule the `connect` step — once, not per refresh: manual connections persist across `workshop refresh` (0.9.5+) and are re-wired only after `workshop restore` or remove+launch, or (0.9.8+) when a refresh changes the definition the connection depends on (a tunnel endpoint, a custom-device filter, a secret slot's lookup) — then `workshop warnings` names the dropped connection and it needs one reconnect. Exception: a VM workshop (`runtime: lxd-vm`) supports only `mount` and `secret` (0.9.9) — every other interface is skipped with a warning and cannot be connected at all; through 0.9.8 a VM also skipped auto-connect and lost every connection on refresh (`references/runtime.md`).

5. **The project directory is mounted at `/project/`.** Any path that needs to be visible to the workshop must be reachable under `/project/`. Working directories passed via `workshop exec --cwd` or `workshop run --cwd` use workshop paths.
</essential_principles>

<docs>
Authoritative readable docs:
- Base URL: `https://ubuntu.com/workshop/docs/`
  Per-file `<source_docs>` blocks list paths RELATIVE to this base, with `.md` suffixes (e.g. `reference/cli/workshop.md`). Fetch by concatenating `<base>` + relative path → `https://ubuntu.com/workshop/docs/reference/cli/workshop.md`. The CLI reference is four combined pages — `workshop.md`, `sdk.md`, `sdkcraft.md`, `workshopctl.md` — each holding every subcommand of that tool as a section; there are no per-subcommand pages.
- Whole-tree fallback: `<base>/llms.txt` (index) and `<base>/llms-full.txt` (the full docs tree concatenated). Load one when a specific relative page isn't enough (e.g., the user asks something the skill doesn't directly cover and you want to scan the full docs tree). The docs are also served through the Context7 MCP server for agents that have it.

The base URL may change. It is recorded HERE only — every other file lists relative paths so a single edit re-points the whole skill. Do not embed local `docs/` paths in any file under this skill; the docs site is the source of truth.
</docs>

<sibling_skill>
Check this BEFORE the routing table. Two sibling skills ship in the same
plugin. When the request is a sibling's job and that sibling is installed,
load it with the Skill tool now and follow it instead of answering from
this skill (where you cannot load skills, name the sibling and stop):

- `onboard-workshop` — an existing repo with NO workshop definition yet,
  and the user wants one derived from how it builds and tests: "set up a
  workshop for this repo", "onboard this project", "workshop-ify this",
  "can this repo run in Workshop?", "which SDKs does my repo need?". This
  skill takes over once a definition exists, and keeps `workshop init` for
  a greenfield project or a definition the user dictates.
- `design-sdk` — the publisher side: designing, building, testing, and
  publishing Store SDKs with `sdkcraft` (sdkcraft.yaml, `sdkcraft
  try`/`pack`, spread tests, SDK-repo CI/renovate, version tracks and
  branches). This includes the SDK test loop even when the message only
  says "workshop": a "try SDK" or try area, `sdkcraft try` then `workshop
  refresh`, a test workshop that consumes the SDK being built, a refresh
  that fails while applying it, and "what's next" after the SDK reports
  healthy. In-project SDKs (`.workshop/<name>/sdk.yaml` in an application
  repo) stay HERE.

If a sibling is not installed (single-skill vendoring), fetch the equivalent
docs pages via `<docs>` instead and tell the user the plugin is meant to be
installed whole.
</sibling_skill>

<intake>
Pick the matching workflow based on what the user wants to do:

1. `init` — Bootstrap a new project / scaffold a definition (`workshop init`) / launch a workshop for the first time
2. `run` — Day-to-day ops (run a command, refresh, restart)
3. `actions` — Customize the workshop (add or edit `actions:`)
4. `sdk` — Author an in-project SDK with hooks (`.workshop/<name>/`)
5. `connect` — Wire interfaces (mount, GPU, tunnel, ssh-agent, secrets from the host keyring, etc.)
6. `worktrees` — Run parallel environments (git worktrees per task)
7. `ide` — Connect an IDE or remote tool via SSH/tunnel
8. `multi` — Manage multiple workshops in one project
9. `debug` — Troubleshoot a failed change
10. `purge` — Purge or recover a stuck/orphaned workshop

Then read the matching workflow under `workflows/` and follow it.

**If invoked with $ARGUMENTS, route directly without asking.** The leading
token is matched against the subcommands above; the rest is the request
detail. Arguments with no recognized leading verb are a plain request —
route them via the paraphrase table below.
</intake>

<routing>
| Subcommand | User intent (paraphrases) | Workflow |
|------------|---------------------------|----------|
| `init` | "first time", "bootstrap", "init", "scaffold a definition", "create a workshop definition", "workshop init", "I just cloned", "what do I do" | `workflows/bootstrap-project.md` |
| `run` | "run a command", "execute", "shell in", "build inside", "lint", "test" | `workflows/daily-ops.md` |
| `actions` | "add an action", "reusable script", "actions: block" | `workflows/customize-actions.md` |
| `sdk` | "in-project SDK", "add a hook", "iterate on a hook", "iterate on the SDK", "setup-project", "setup-base", "check-health", "save-state", "restore-state", "set-health", "package-specific SDK", "tool wrapper", "install ruff in the workshop" | `workflows/author-in-project-sdk.md` |
| `connect` | "connect", "disconnect", "remount", "expose port", "forward port", "GPU", "ssh-agent", "tunnel", "mount", "plugs and slots", "mount ownership", "uid", "gid", "read-only mount", "serial device", "USB device", "/dev/", "custom-device", "API key", "token", "credential", "secret", "keyring", "secret-tool", "get-secret", "pass a key to the SDK" | `workflows/manage-interfaces.md` (+ `references/secrets.md`) |
| `worktrees` | "two parallel runs", "compare side by side", "worktrees", "isolated copies", "agents in parallel" | `workflows/parallel-environments.md` |
| `ide` | "VS Code", "JetBrains", "remote IDE", "SSH into the workshop", "ssh the workshop", "remote-SSH", "browser-accessible", "expose to my browser" | `workflows/ide-integration.md` |
| `multi` | "multiple workshops", "frontend and backend", "two environments in one project", "cross-workshop", "reach another workshop by name", "workshop hostname", ".wp", "workshop DNS" | `workflows/multi-workshop-projects.md` |
| — | "VM workshop", "virtual machine", "runtime", "lxd-vm", "`--runtime`", "confinement", "`--vm`", "experimental-vms", "harder isolation than a container", "VM memory", "VM disk full", "VM stopped after reboot", "VM didn't come back after a reboot" |
| — | "cpus", "memory", "disk", "limit CPUs", "limit RAM", "more memory", "bigger disk", "resource limits", "cap the workshop" | `references/definition-file.md` (`cpus`/`memory`/`disk`, 0.9.10+; apply with `workshop refresh`) + `references/runtime.md` for VM defaults | `references/runtime.md` (read it directly; no dedicated workflow) |
| `debug` | "failed", "error", "broken", "won't refresh", "stuck", "what went wrong", "unknown SDK YAML fields", "unknown field", "contains unknown fields", "workshop definition YAML", "SDK definition YAML", "supports inline hooks", "SDK requires Workshop version", "unsupported SDK assumption", "assumes", "no refresh in progress", "change is in progress", "no space left on device", "disk full", "out of space", "storage pool full", "resize storage", "storage quota", "quota", "other changes in progress", "stuck in Doing", "daemon", "after updating workshop", "cannot restore", "refused after update", "workshop too old", "runtime changed", "runtime is experimental", "invalid runtime", "unknown flag: --vm", "SDKs are currently unavailable for virtual machines", "virtual machines are unavailable", "incompatible plugs", "only available to containers", "No unused PCIe ports", "PCI devices limit reached", "Cannot allocate more CPUs", "secret provider is locked", "no secret found", "multiple secrets match", "secret plug is not connected", "because its definition changed", "connection gone after refresh" | `workflows/troubleshoot.md` |
| `purge` | "remove all", "purge", "orphaned", "project deleted", "missing-project", "deleted the project folder", "clean up", "lxc", "rm", "copy files out", "recover files from a broken workshop", "before removing", "workshop won't start, need my files" | `workflows/purge-and-recover.md` |
| — | "set up a workshop for this repo", "onboard this repo", "workshop-ify", "can this repo run in Workshop", "derive a definition from how the repo builds" (repo has no definition yet) | `onboard-workshop` skill — load it, see `<sibling_skill>` |
| — | "build an SDK", "package X as an SDK", "sdkcraft", "sdkcraft.yaml", "publish to the SDK Store", "SDK repo CI/renovate" | `design-sdk` skill — load it, see `<sibling_skill>`; do not improvise `sdkcraft` here |
</routing>

<reference_index>
Domain knowledge files in `references/`. Each workflow declares which to load via `<required_reading>`.

| File | Use for |
|------|---------|
| `command-cheatsheet.md` | Verbatim signatures and key flags for every `workshop`/`sdk` subcommand |
| `concepts.md` | Vocabulary: workshop, project, SDK, plug/slot, change/task, action, hook |
| `states-and-transitions.md` | Status diagram (Off, Ready, Stopped, Pending, Waiting, Error) and which commands work in each |
| `definition-file.md` | Workshop YAML anatomy: keys, SDK entries, plug/slot definitions, action format |
| `interfaces.md` | Eight interface types, auto-connect vs manual table, connection maintenance on refresh (0.9.8+), wiring decision tree |
| `secrets.md` | Giving an SDK a credential (0.9.8+): keyring → `secret` slot → manual connect → `workshopctl get-secret`; the single-command `--env NAME` route; errors, exit codes, exposure |
| `runtime.md` | `lxd-container` vs `lxd-vm` runtime (VMs generally available since 0.9.10; the retired opt-in and LXD `6/candidate` mean an old host): the 0.9.7→0.9.8 `confinement:` rename (rejected since 0.9.9), `--runtime lxd-vm`, the VM limitations (only `mount` and `secret`, the PCIe port budget, `cpus`/`memory`/`disk` and their VM defaults, removing a stopped VM, host suspend ending shells), and what a VM does not protect |
| `sdk-types.md` | System / Store / in-project / sketch / try SDKs and when to reach for each |
| `in-project-sdk.md` | `sdk.yaml` schema, hook taxonomy, filesystem layout, execution context for in-project SDKs |
| `async-and-recovery.md` | Change/task model, `--wait-on-error`/`--continue`/`--abort` recovery, `--no-wait` |
| `anti-patterns.md` | Common operating mistakes to avoid (and the right alternative) |
</reference_index>

<workflows_index>
| Workflow | Subcommand | Purpose |
|----------|------------|---------|
| `bootstrap-project.md` | `init` | First-time setup: scaffold a definition (via `workshop init` or a template) + launch + verify |
| `daily-ops.md` | `run` | Run commands, edit, refresh, start/stop |
| `customize-actions.md` | `actions` | Add reusable shell commands via `actions:` |
| `author-in-project-sdk.md` | `sdk` | Write or update an in-project SDK at `.workshop/<name>/` with hooks |
| `manage-interfaces.md` | `connect` | `connect`/`disconnect`/`remount`, plug binding, port forwarding, secrets from the host keyring |
| `parallel-environments.md` | `worktrees` | Git worktrees + per-worktree workshops for any parallel workload |
| `ide-integration.md` | `ide` | Remote IDE access patterns + browser-accessible services via tunnels |
| `multi-workshop-projects.md` | `multi` | `.workshop/` layout, in-project SDKs, cross-workshop tunnels |
| `troubleshoot.md` | `debug` | Diagnose with `changes`/`tasks`; recover via `--wait-on-error` |
| `purge-and-recover.md` | `purge` | `remove`/`restore`; orphans removed by their former project path; LXD cleanup as fallback |
</workflows_index>

<verification_loop>
After any mutating action, confirm the end state and report it:

```
workshop info [<workshop>]    # final status (Ready / Stopped / Waiting / Error)
```

When the command's own output doesn't show what happened (it ran with `--no-wait`, hung, or left the workshop `Waiting`/`Error` without a printed cause), inspect the change before reporting:

```
workshop changes              # find the change ID
workshop tasks <ID>           # Status: Done, or the failed task with its log tail
```

The user reads CLI output less carefully than a CLI tool does; you are responsible for confirming the state actually changed and reporting it back.

Report back as: **"Workshop status: <Ready|...>. Change <ID>: <status> (when inspected). Notes: <...>."**
</verification_loop>

<success_criteria>
A run of this skill is complete when:
- [ ] The request was routed to exactly one workflow (or stopped at `<out_of_scope>` with a docs pointer).
- [ ] That workflow's `<required_reading>` references were loaded before acting.
- [ ] Every mutating action was followed by `workshop info`, and by `changes` → `tasks <ID>` whenever the command's own output didn't show what happened.
- [ ] The outcome was surfaced to the user in the report-back format above.
</success_criteria>

<out_of_scope>
This skill DOES cover authoring in-project SDKs (under `.workshop/<name>/sdk.yaml` plus `hooks/` scripts). For that, use `workflows/author-in-project-sdk.md` together with `references/in-project-sdk.md`.

It does NOT cover:
- `sdkcraft *` (build-time packaging/publishing of Store SDKs) → the sibling `design-sdk` skill. Designing `sdkcraft.yaml`, authoring packed-SDK hooks and spread tests, publishing to the SDK Store, and SDK-repo automation (version branches, CI, renovate) all live there — do not improvise `sdkcraft` invocations here.
- `workshopctl` beyond its two documented uses. IN scope: `workshopctl get-secret <SDK>.<PLUG>` (0.9.8+) to check or reproduce a secret lookup — run via `workshop exec`, output discarded or counted, never printed (`references/secrets.md`) — and emitting `workshopctl set-health <okay|waiting|error> [<message>]` *inside* a `check-health` hook script you are authoring (`references/in-project-sdk.md`, `workflows/author-in-project-sdk.md`). `get-secret --systemd` belongs to systemd, not to the user. Anything else about `workshopctl` is a docs pointer.
- Interactive `workshop sketch-sdk` / `workshop sketches` flows. They require an `$EDITOR` session and cannot be driven by an agent. If a user asks for a sketch walkthrough, do NOT enumerate `workshop sketch-sdk` invocations or describe the editor-save-refresh loop step by step. Acknowledge the command as vocabulary, name the constraint (interactive `$EDITOR`), and route them to `workflows/author-in-project-sdk.md` (write `.workshop/<name>/` directly — that's the agent-drivable path to ship a custom SDK).

For the non-sdkcraft items, point the user at the docs (resolve via `<base>` from `<docs>` above):
- `<base>/reference/cli/workshopctl.md` for `workshopctl` beyond `get-secret` and `set-health`
- `<base>/tutorial/part-3-sketch-sdks.md` for hands-on sketch-SDK development
- `<base>/reference/cli/workshop.md` (the `workshop sketch-sdk` section) — for the user's own reading, NOT to be summarized step-by-step in the skill's response

Then stop. Do not improvise other `workshopctl` invocations or step-by-step sketch sessions.
</out_of_scope>

<self_healing>
After completing a run, check whether any issue you hit came from a gap in this skill's instructions, references, or workflows.

What qualifies for a skill update:
- Tooling drift (a `workshop`/`sdk` subcommand or flag changed, was added, or was removed)
- Structural problems (a referenced file is missing, a routing row points at the wrong workflow, a dangling cross-reference)
- A missing edge case or failure mode that caused a wrong or incomplete recovery
- An incorrect assumption about the environment (snap layout, LXD behavior, docs URLs)

Off-limits for self-edits: `<essential_principles>`, the semantics of the `<routing>` table, `<out_of_scope>` fencing, and anything under `tests/` — skill changes are eval-gated and belong in a reviewed PR.

How to update:
1. Report the gap: which file, what is wrong, and the proposed change quoted in full.
2. If running from a writable checkout of the skill repo, apply the change with Edit/Write after the user confirms. Otherwise (normal case — the skill is installed read-only via the plugin marketplace and also consumed by GitHub Copilot), propose the change as a PR against `canonical/use-workshop-skill`.
3. Preserve conventions: section order, XML tagging, the `<UPPERCASE-NAME>` placeholder style, and relative docs paths resolved via `<docs>`.
</self_healing>

<style>
- Check workshop status before acting on a workshop whose state you don't already know (one the user didn't just create or report on). Use `workshop list` or `workshop info`.
- Prefer omitting workshop names when the project has only one workshop.
- When emitting YAML, copy from a template under `templates/` — do not synthesize from memory.
- Surface `workshop warnings` if the user is about to operate on a workshop that has unacknowledged warnings.
- Ground every command in the cheatsheet — if a flag isn't listed there, it doesn't exist.
</style>
