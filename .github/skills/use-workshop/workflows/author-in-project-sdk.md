<!-- SPDX-License-Identifier: GPL-3.0-only -->
<!-- Copyright 2026 Canonical Ltd. -->

<objective>
Author or update an in-project SDK at `.workshop/<NAME>/` with one or more hooks, then verify it installs cleanly into the workshop. Covers writing a fresh SDK, adding a hook to an existing one, and diagnosing a hook failure.
</objective>

<required_reading>
1. `references/in-project-sdk.md` — `sdk.yaml` schema, hook taxonomy, filesystem layout, execution context
2. `references/sdk-types.md` — when an in-project SDK is the right choice vs Store / system / try
3. `references/command-cheatsheet.md` — `workshop refresh`, `workshop tasks`, `workshop info`, `workshop exec`; `sdk` vs `workshop.sdk` invocation
4. `references/async-and-recovery.md` — `--wait-on-error` recovery loop for diagnosing hook failures
</required_reading>

<process>

**Step 1. Confirm in-project is the right kind of SDK.**

If the user wants a *published* tool that already exists in the Store (e.g., `uv`, `ollama`), a Store SDK entry is shorter and correct. Unless the user already asked for an in-project SDK, check with `sdk find <keyword>` (or `workshop.sdk find` if `sdk` isn't on PATH — see `command-cheatsheet.md`). Fall through to in-project authoring when:
- the tool isn't in the Store, OR
- the user wants a project-specific install recipe (e.g., `uv tool install <pkg>` against this project's `/project/`).

**Step 2. Pick the minimum hook set.**

Walk down the hook taxonomy from `references/in-project-sdk.md`. For a tool-wrapper SDK, `setup-project` alone is usually enough.

| Need | Hook |
|------|------|
| Install a CLI/tool against `/project/` (most common) | `setup-project` |
| OS package installs / system-wide config that persists into every workshop on a given base | `setup-base` |
| Report whether the SDK can operate (gate `Ready`) via `workshopctl set-health okay\|waiting\|error` | `check-health` |
| Carry mutable state across a refresh that rebuilds the SDK | `save-state` + `restore-state` |
| The tool needs a credential (API key, token) at runtime (0.9.8+) | **No hook.** Declare a `secret` plug in `sdk.yaml`; have the user's command read it through a wrapper with `workshopctl get-secret <NAME>.<PLUG>` (bare name). `setup-base` may install that wrapper and put it on `PATH` — never fetch or store the value in a hook. See `references/in-project-sdk.md` and `references/secrets.md` |

There are exactly five hooks (`setup-base`, `setup-project`, `check-health`, `save-state`, `restore-state`) — there is no `setup-sdk`. `save-state`/`restore-state` fire during an *applied* `workshop refresh` (and during `workshop restore`, which runs the same machinery), not on stop/start; `check-health`/`save-state`/`restore-state` run as `root`. See `references/in-project-sdk.md` for the full contract.

**Step 3. Write `sdk.yaml`.**

```yaml
# .workshop/<NAME>/sdk.yaml
name: <NAME>           # matches the directory; the ONLY required key
# plugs: {}            # optional; interface plugs the SDK requests
# slots: {}            # optional; mount/tunnel slots the SDK provides
```

Only `name` is required. Do NOT add a `hooks:` key — hooks are the script files you write in Step 4, discovered automatically by filename; validation rejects it as `SDK definition YAML: only the "sketch" SDK supports inline hooks` (0.9.9; `unknown SDK YAML fields: hooks (line N, column M)` before). (Inline `hooks:` maps exist only in sketch SDKs.)

**Step 4. Write each hook script under `.workshop/<NAME>/hooks/<HOOK>`.**

```bash
#!/bin/bash
set -euo pipefail
# … hook body …
```

Then mark it executable — house style, not a requirement:

```
chmod +x .workshop/<NAME>/hooks/<HOOK>
```

Workshop runs every hook as a **bash** script (non-interactive bash login session,
`errexit` and `pipefail` set), so bash is the interpreter regardless of the shebang and
an in-project hook without `+x` still runs — real in-project SDKs ship hooks at `0644`.
The bit becomes a requirement only if the SDK is later packed for the Store (out of
scope here). Set it, but never tell the user their hook is broken without it.

**Step 5. Reference the SDK from the workshop definition.**

Add to `workshop.yaml` (or each `.workshop/<workshop-name>.yaml` in multi-workshop projects):

```yaml
sdks:
  - name: project-<NAME>     # mandatory project- prefix
```

The prefix appears only in this `sdks:` entry. A `connections:` or `bind:` reference to the SDK, or a `workshop connect` argument, uses the bare `<NAME>` (`<NAME>:<plug>`); `project-<NAME>:<plug>` fails as a reserved SDK name.

**Step 6. Apply: refresh.**

```
workshop refresh --wait-on-error
```

Use `--wait-on-error` on the FIRST install of an in-project SDK — hook bugs are common on the first iteration and pausing in `Waiting` saves a remove+launch cycle. If the workshop has not been launched yet for this project, run `workshop launch --wait-on-error` instead.

**Step 7. Verify.**

```
workshop info                  # the SDK appears under its bare <NAME>;
                               # status: Ready
workshop exec -- <a check>     # e.g., the tool the hook installed is on PATH
```

When the check fails or the status isn't `Ready`, read the hook's own output: `workshop changes` for the change ID, then `workshop tasks <ID>` (the SDK install task's log carries the hook's stdout/stderr).

For an SDK with `check-health`, `workshop info` reflects whatever the hook's last `workshopctl set-health` call set.

**Step 8. Iterating on a hook (existing in-project SDK).**

Edit the hook script in place, then re-run:

```
workshop refresh --wait-on-error
```

Refresh re-runs `setup-project` and `check-health`. Keep `--wait-on-error` while iterating: if the edited hook fails, the workshop pauses in `Waiting` instead of reverting, so you can inspect the hook's stdout/stderr with `workshop changes` (find the change ID) then `workshop tasks <ID>` (the failing task's log tail), fix the script, and `workshop refresh --continue`. To force an edited `setup-base` to take effect, the workshop must be recreated — `workshop remove && workshop launch`. State this when the user reports a `setup-base` change isn't taking effect.

**Step 9. Diagnose a failed hook.**

If the refresh ran without `--wait-on-error` and errored, the change auto-reverts and the workshop returns to its previous state. Inspect what happened:

```
workshop changes               # find the Errored change ID
workshop tasks <ID>            # the failing task's log tail is at the bottom;
                               # hook stdout/stderr is captured here
```

To pause inside the failed hook for live investigation, re-run with `--wait-on-error` and use `workshop shell` to enter the container; fix the cause and `workshop refresh --continue`, or give up with `workshop refresh --abort`.

</process>

<verification>
After every refresh:

```
workshop changes
workshop tasks <ID>
workshop info
```

Plus a project-specific check (the hook's promised effect: e.g., `workshop exec -- <tool> --version`, or a smoke test).

Report back as: **"Change <ID>: <status>. Workshop status: <Ready|...>. SDK <NAME> hooks ran: <list>. Verified: <smoke test result>."**
</verification>

<anti_patterns>
- Writing a hook for an interpreter other than bash and relying on the shebang to select it — Workshop runs every hook with bash whatever the shebang says. (The missing `+x` bit is NOT this failure: Workshop invokes bash rather than exec'ing the file, so an in-project hook at `0644` still runs.)
- Naming the SDK directory and the `name:` field differently — the SDK fails to load.
- Omitting the `project-` prefix in `workshop.yaml`'s `sdks:` entry — Workshop won't find the SDK.
- Writing hook logic in `sdk.yaml` itself — an in-project `sdk.yaml` has no `hooks:` key at all; adding one fails validation (`only the "sketch" SDK supports inline hooks` since 0.9.9, `unknown SDK YAML fields: hooks` before). Logic lives in `hooks/<HOOK-NAME>` scripts, discovered by filename. (Inline `hooks:` maps exist only in sketch SDKs.)
- Calling `workshopctl set-health` from anywhere other than a `check-health` hook — it is intended for in-hook execution context.
- Fetching a secret in a hook and writing it to a file, `/etc/profile.d`, or `~/.profile` (or running such a hook with `--verbose`, which turns on `xtrace` and prints it) — the value must stay out of the workshop's filesystem and logs; read it per command with `workshopctl get-secret`.
- Reaching for the build-time `schema-sdk.json` to validate `sdk.yaml` — that schema describes the post-`sdkcraft` form; in-project hooks aren't a YAML field there.
- Editing `setup-base` and expecting `workshop refresh` to re-run it — `setup-base` only runs on workshop creation. `remove` + `launch` is required.
</anti_patterns>

<success_criteria>
- `workshop info` lists the SDK (under its bare `<NAME>`) as installed.
- The hook's promised effect is verifiable via `workshop exec` (e.g., the installed tool resolves on `$PATH`).
- `.workshop/<NAME>/` is committable: `sdk.yaml` plus `hooks/` scripts (executable bits set by convention).
- For a `check-health`-using SDK, the workshop status reflects the hook's `set-health` call.
</success_criteria>

<source_docs>
- `explanation/sdks/runtime-hooks.md` (the five hooks, their privileges/working dirs, ordering, `set-health` contract)
- `how-to/develop-sdks/write-runtime-hooks.md` (one worked example per hook)
- `tutorial/part-3-sketch-sdks.md` (eject layout + minimal working hook)
- `explanation/sdks/concepts.md` (SDK concepts)
- `reference/definition-files/sdk-definition.md`
- `reference/cli/workshop.md` (refresh, tasks, info sections)
- `reference/cli/workshopctl.md` (`set-health`, in-hook only; `get-secret`)
- `how-to/develop-sdks/use-secrets.md` (a `secret` plug in an SDK, and the wrapper pattern)
</source_docs>
