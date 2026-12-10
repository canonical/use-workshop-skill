<!-- SPDX-License-Identifier: GPL-3.0-only -->
<!-- Copyright 2026 Canonical Ltd. -->

<overview>
Core conceptual model an agent must hold to operate Workshop fluently. These are the nouns the user will use; getting them right keeps your suggestions accurate.
</overview>

<core_terms>

<term name="workshop (lowercase)">
An isolated development environment defined by a single YAML blueprint. Hosted by LXD as an implementation detail (don't rely on it) — an LXD container by default, or a full virtual machine when the definition says `runtime: lxd-vm` (generally available since 0.9.10; spelled `confinement: virtual-machine` in 0.9.7). Capitalized "Workshop" is the tool itself; lowercase "workshop" is an instance of an environment.
</term>

<term name="project">
The directory on the host that contains workshop definition file(s). The project directory is mounted at `/project/` inside every workshop the project defines. A `.workshop.lock` file in the project directory binds the project to its launched workshop(s).
</term>

<term name="workshop definition">
A YAML file describing how a workshop should be assembled: `name`, `base` image, optional `runtime:`, `sdks:` list, optional `connections:`, optional `actions:`. Either `workshop.yaml` / `.workshop.yaml` at project root (single-workshop project), or `.workshop/<name>.yaml` files (multi-workshop project — names must match filenames). Cannot mix the two layouts.
</term>

<term name="base">
The underlying OS image of the workshop, declared as `base: ubuntu@<release>`. Supported as of 0.9.7 and 0.9.8: `22.04`, `24.04`, `26.04`. **`20.04` is deprecated, not removed** — the validator still accepts it and `workshop init --base ubuntu@20.04` still succeeds, but every launch and refresh raises the warning `workshops with "base: ubuntu@20.04" are no longer supported; refresh to 22.04+ before the next release of Workshop`, and it will stop working in a later release — the same warning shipped in 0.9.7 and 0.9.8, so upstream has not said which. Never propose `20.04` for a new definition; when a user already has one, tell them to move to `22.04`+ rather than claiming it is rejected today.
</term>

<term name="runtime">
How the workshop is sandboxed, declared as the top-level `runtime:` key (0.9.8+; `confinement:` in 0.9.7 — 0.9.8 silently ignored a leftover one, 0.9.9 rejects it as an unknown field): `lxd-container` (the default; omitting the key selects it) or `lxd-vm` (generally available since 0.9.10; through 0.9.9 it was experimental, needed a snap opt-in and, for SDKs, LXD `6/candidate`). The runtime is fixed at launch — changing it means remove + launch, not refresh. A VM drops every interface but `mount` and `secret` (0.9.9+; through 0.9.8 it also skipped auto-connect and `check-health`). Its CPUs, memory and disk come from the `cpus`/`memory`/`disk` keys (0.9.10+; default 2, `4GiB`, `10GiB`), and its boundary stops at the kernel. Full model and the exact errors: `references/runtime.md`.
</term>

<term name="workshop hostname (DNS)">
Each workshop has a friendly DNS name of the form `<WORKSHOP>.<PROJECT>.wp` (0.9.2+), shown in `workshop info` (the `hostname:` line) and in the in-workshop shell prompt (`workshop@<workshop>:/project$`). Workshops in the **same project** can reach each other by name — a short name (`backend`) where the base supports the DNS search domain, otherwise the full `backend.<project>.wp`. **The host resolves `*.wp` names too** (0.9.4+): `workshopd` registers its bridge with `systemd-resolved` as link-scoped DNS, so `ping dev.myproj.wp` and — with the automatic OpenSSH client config, 0.9.5+ — `ssh dev.myproj.wp` work from the host directly, no tunnel needed for name resolution or SSH. Host↔workshop *service* traffic (a dev server, a database port) still goes through tunnel interfaces. Existing workshops need one `workshop refresh` to activate hostnames. When the preferred hostname can't be assigned (e.g. the project directory name isn't a valid DNS label), `workshop info` shows a `hostname-fallback` note (0.9.3+) and a stable ID-based name is used instead — the `workshopd` log has the specific reason.
</term>

<term name="SDK">
A bundled, layered unit of code/data/configuration installed on top of the base. Several origins:
- **Regular SDK**: from the SDK Store, versioned with `channel:`. Default channel is `latest/stable`.
- **System SDK**: built into Workshop; named `system`; auto-installed first; provides default slots for camera, desktop, GPU, mount, ssh-agent. Cannot be removed.
- **In-project SDK**: defined under `.workshop/<NAME>/sdk.yaml` in the project directory; listed as `project-<NAME>` under the definition's `sdks:`; connections and CLI references use the bare `<NAME>`.
- **Try SDK**: locally available SDK produced by the SDK-authoring toolchain (out of scope here), listed as `try-<NAME>` under `sdks:` (no `channel`); connections and CLI references use the bare `<NAME>`.
- **Sketch SDK**: a transient, per-workshop, single-instance SDK opened in `$EDITOR` via `workshop sketch-sdk`. Stored under `$XDG_DATA_HOME/workshop/`. Can be ejected as an in-project SDK.
</term>

<term name="interface, plug, slot, connection">
The mechanism for controlled communication and resource sharing.
- **Interface**: a predefined resource type (camera, custom-device, desktop, GPU, mount, ssh-agent, tunnel). Cannot create custom types (`custom-device` is itself predefined — it exposes host devices by kernel subsystem, optionally narrowed by vendor/product ID (0.9.3+), not a way to define new interfaces).
- **Plug**: the consumer side, declared in the SDK that wants to use the resource.
- **Slot**: the provider side; for host resources, declared on the system SDK; for workshop-internal resources, on a regular SDK.
- **Connection**: a plug bound to a slot. Auto-connected for some interfaces (mount auto-connects to **system-SDK slots only** — a regular-SDK mount slot needs an explicit `connections:` entry; GPU auto-connects; tunnel auto-connects only host→workshop under certain conditions); manual via `workshop connect` for camera, desktop, ssh-agent, custom-device, `secret` (0.9.8+), and the remaining tunnel cases. Persistence (0.9.5+): manual connects *and* manual disconnects survive `workshop refresh`; `workshop restore` resets everything to the definition's auto-connect defaults. Connection maintenance (0.9.8+): a refresh that changes what a manual connection depends on — a tunnel endpoint, a custom-device filter, a secret slot's lookup — drops it and raises a warning.
</term>

<term name="plug binding">
A workaround for plug conflicts: when two SDKs both declare a plug for the same target, bind one plug to the other via `bind: <SDK>:<PLUG>` so they share a single underlying connection. Both bound plugs share the same `bind.N` note in `workshop connections`.
</term>

<term name="action">
A named bash script in the workshop's `actions:` section. Invoked via `workshop run <WORKSHOP> -- <ACTION> [args]`. Forwards trailing arguments as positional parameters (`"$@"`, `"$1"`, ...). Action edits do NOT require `workshop refresh` — actions are parsed at run time.
</term>

<term name="change and task">
Every mutating workshop operation produces a **change** with a numeric ID, composed of multiple **tasks** (atomic, individually reversible steps). Inspect with `workshop changes` and `workshop tasks [<ID>]`. On task failure the change auto-rolls back unless `--wait-on-error` was used at launch/refresh time.
</term>

<term name="hook">
A lifecycle script in an SDK. Exactly five: `setup-base` (root, runs at install/revision-change before the project mounts, becomes part of the base snapshot), `setup-project` (workshop user, per project after auto-connect), `save-state`/`restore-state` (root, bracket an *applied* refresh — not stop/start), `check-health` (root, post-launch/refresh; reports SDK health via `workshopctl set-health okay|waiting|error` and drives the workshop toward `Ready` or `Error`). There is no `setup-sdk` hook. Hooks are SDK-internal — operating an existing workshop, you usually only encounter them via task names in error logs. Full contract: `references/in-project-sdk.md`.
</term>

</core_terms>

<gotchas>
- A workshop on `base: ubuntu@20.04` still launches (0.9.8 included) but warns on every launch and refresh; removal is announced but not dated. Treat the warning as a migration deadline, not noise.
- Two projects with the same workshop `name:` are independent workshops, not a shared one. `workshop list --global` shows the project path.
- `cp -r` of a project directory does not duplicate the workshop. The copy is silent until you launch in the new directory; then you have two independent workshops with the same name.
- Deleting a project directory without `workshop remove` first orphans the workshop — `workshop list --global` shows `Error` with a `missing-project` note. Remove it with `workshop remove --project <FORMER-PATH> <NAME>` (0.9.11+; the directory doesn't need to exist), or restore the project's content at the same absolute path to keep it. See `workflows/purge-and-recover.md`.
- `latest/stable` channel is not necessarily either "latest" or "stable" — the SDK publisher chooses what each track means. Don't assume.
- SDKs are mounted read-only inside the workshop. Updates flow only through `workshop refresh` re-fetching the channel. (0.9.4+: SDK volumes are ID-mapped mounts, so one SDK install is shareable across users and between container and VM workshops.)
- Workshop's data lives in an LXD storage pool named `workshop` (ZFS on Linux, Btrfs on WSL). Workshop enforces only a 5 GiB *minimum* at creation; otherwise LXD's ~20%-of-free-disk default applies, and the pool is **never auto-grown**. A workshop can hit `No space left on device` while the host disk still has plenty free — the limit is the pool, not the host. Grow it with `sudo lxc storage set workshop size=…` (grow only; ZFS can't shrink). See `workflows/troubleshoot.md`.
</gotchas>

<source_docs>
- `explanation/workshops/concepts.md`
- `explanation/workshops/projects.md`
- `explanation/workshops/changes-tasks.md`
- `explanation/sdks/concepts.md`
- `explanation/sdks/lifecycle.md` (SDK lifecycle: sketch → in-project → build → publish → consume)
- `explanation/interfaces/concepts.md`
- `explanation/interfaces/plugs-and-slots.md` (the plug/slot/connection model and auto-connection policy)
- `reference/definition-files/workshop-definition.md`
- `reference/workshops.md` (Storage pools and drivers — the LXD pool backing a workshop)
</source_docs>
