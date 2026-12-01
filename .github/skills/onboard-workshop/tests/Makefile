# SPDX-License-Identifier: GPL-3.0-only
# Copyright 2026 Canonical Ltd.

# Convenience targets for the onboard-workshop eval suite.
#
# Mirrors the use-workshop tests/Makefile contract: `make check` is the free
# CI entry point; eval-* targets cost API spend and are manual. Two shared
# artifacts are read from the SIBLING suite (one regeneration keeps both
# skills honest): ../use-workshop/tests/docs-manifest.txt and
# allowed-keys.json. There is no check-doc-paths here — the shared manifest
# only contains the four combined CLI pages, so check-source-docs already
# rejects per-subcommand CLI paths.

SHELL := /usr/bin/env bash

TESTLIB           := ../../_testlib
REPO_ROOT         := ../../../..
ROUTING_SH        := scripts/run-routing.sh
BUNDLE_SH         := scripts/regenerate-bundle.sh
SOURCE_DOCS_SH    := $(TESTLIB)/check-source-docs.sh
YAML_KEYS_PY      := $(TESTLIB)/check-yaml-keys.py
SCENARIOS_PY      := $(TESTLIB)/check-scenarios.py
CONTRACTS_PY      := $(TESTLIB)/check-contracts.py
VERDICT_SCHEMA    := ../references/onboarding-verdict.schema.json
CATALOG_SH        := scripts/update-sdk-catalog.sh
RECONSTRUCTION_SH := reconstruction/run-reconstruction.sh
SIBLING_TESTS     := ../../use-workshop/tests

.PHONY: eval-routing-realistic eval-routing-compare check-realistic help check check-yaml check-yaml-keys check-scenarios check-contracts check-shell check-source-docs \
        check-catalog-stamp check-hooks-exec eval-deps eval-bundle eval-routing eval-routing-copilot \
        eval-agentic eval-reconstruction eval-reconstruction-full \
        update-sdk-catalog eval-clean eval-clean-all

help:
	@echo "onboard-workshop eval targets:"
	@echo "  check                     all free static checks (CI entry point)"
	@echo "  check-source-docs         cited doc paths exist in the SHARED docs-manifest.txt (offline)"
	@echo "  check-scenarios          assert every scenarios/*.yaml is registered in every promptfooconfig*.yaml (offline)"
	@echo "  check-contracts           verdict JSON schema: self-test on contracts/ + the skill's own examples (offline)"
	@echo "  check-yaml-keys           YAML snippets/templates against the SHARED schema allowlists (offline)"
	@echo "  check-catalog-stamp       sdk-catalog.md markers + generation stamp intact (offline)"
	@echo "  check-hooks-exec          advisory: warn if template hook stubs lack the executable bit (offline)"
	@echo "  eval-deps                 install the Copilot lane's npm dependency (repo-root package.json; once per checkout)"
	@echo "  eval-bundle               regenerate skill-bundle.md + skill-selection-context.md"
	@echo "  eval-routing              routing eval vs Sonnet 4.6 via the local claude CLI login + local judge (\$$0, no keys; slow)"
	@echo "  eval-routing-copilot      cross-vendor routing run: gpt-6.1-sol via the local Copilot login + local claude judge (premium allowance)"
	@echo "  eval-routing-realistic   realistic-loading lane: skills loaded by the agent itself, graded on the final reply (diagnostic, \$$0, slow)"
	@echo "  eval-routing-compare     per-case table of the newest realistic vs bundle-gate routing summaries (exit 1 if realistic loses a case)"
	@echo "  check-realistic          derive the realistic lane's cases offline"
	@echo "  eval-agentic              agentic E2E tasks (slow, real LXD; \$$0 on the claude CLI subscription login)"
	@echo "  eval-reconstruction       guinea-pig reconstruction, offline tier (\$$0 on the subscription login; 4 pinned public repos)"
	@echo "  eval-reconstruction-full  reconstruction incl. LXD launch + action proof (slow, manual)"
	@echo "  update-sdk-catalog        maintainer-only: refresh references/sdk-catalog.md stamp + show sources"
	@echo "  eval-clean                remove generated bundles and raw outputs"
	@echo "  eval-clean-all            eval-clean + reconstruction .cache/ and .work/ (~150 MB+; re-clones on next run)"

# All free static checks in one entry point, shared by CI and local runs.
check: check-source-docs eval-bundle check-yaml check-yaml-keys check-scenarios check-contracts check-shell check-realistic \
       check-catalog-stamp check-hooks-exec
	@test -s skill-bundle.md || { echo "error: skill-bundle.md is empty" >&2; exit 1; }
	@echo "ok: all static checks passed"

check-yaml:
	@python3 -c "import glob, yaml; \
files = sorted(glob.glob('scenarios/*.yaml') + glob.glob('../templates/**/*.yaml', recursive=True) + glob.glob('agentic/tasks/*.yaml')); \
[yaml.safe_load(open(f)) for f in files]; \
print('ok: %d YAML file(s) parsed' % len(files))"

check-scenarios:
	python3 $(SCENARIOS_PY) --tests-dir $(CURDIR)

# Contract gate for the onboarding-verdict hand-off block: the schema's
# good/invalid fixtures behave as labelled, and every example block the skill
# itself prints (verdict format, final report) conforms. No LXD, no claude.
check-contracts:
	python3 $(CONTRACTS_PY) --schema $(VERDICT_SCHEMA) --self-test --examples contracts
	@for f in ../references/capability-envelope.md ../workflows/launch-and-verify.md; do \
	  python3 $(CONTRACTS_PY) --schema $(VERDICT_SCHEMA) --transcript "$$f" --fence onboarding-verdict >/dev/null \
	    || { echo "error: $$f: its onboarding-verdict example does not match the schema" >&2; \
	         python3 $(CONTRACTS_PY) --schema $(VERDICT_SCHEMA) --transcript "$$f" --fence onboarding-verdict >&2; exit 1; }; \
	done
	@echo "ok: skill-text onboarding-verdict examples conform"

check-yaml-keys:
	python3 $(YAML_KEYS_PY) --skill-root $(CURDIR)/.. --allowed-keys $(CURDIR)/$(SIBLING_TESTS)/allowed-keys.json --templates-recursive --classify-sdk-template

check-shell:
	shellcheck scripts/*.sh reconstruction/*.sh $(TESTLIB)/*.sh

check-source-docs:
	bash $(SOURCE_DOCS_SH) --skill-root $(CURDIR)/.. --manifest $(CURDIR)/$(SIBLING_TESTS)/docs-manifest.txt

# The catalog table is curated; this guards its machine-readable envelope.
check-catalog-stamp:
	@grep -q '<!-- catalog:start -->' ../references/sdk-catalog.md && \
	 grep -q '<!-- catalog:end -->' ../references/sdk-catalog.md && \
	 grep -q '^Generated from canonical/reference-sdks @ ' ../references/sdk-catalog.md \
	 || { echo "error: sdk-catalog.md markers or stamp line missing" >&2; exit 1; }
	@echo "ok: sdk-catalog.md markers and stamp intact"

# ADVISORY since 2026-08-20: the exec bit is house style, not a runtime
# requirement — Workshop invokes hooks with bash, so a 0644 hook still runs
# (verified in the 2026-08-13 gap-fix round; 3 of 4 upstream guinea-pig repos
# ship hooks at 0644). This warns so a dropped bit is noticed, but cannot
# fail `check`.
check-hooks-exec:
	@for f in ../templates/in-project-sdk/hooks/*; do \
	  [ -x "$$f" ] || echo "warning: $$f is not executable (house style is +x; Workshop runs it either way)" >&2; \
	done
	@echo "ok: template hook exec bits inspected (advisory)"

# The Copilot lane's SDK, pinned in the repo-root package.json/package-lock.json.
eval-deps:
	npm ci --prefix $(REPO_ROOT) --no-audit --no-fund

eval-bundle:
	bash $(BUNDLE_SH)

eval-routing:
	bash $(ROUTING_SH)

# Cross-vendor run: a GPT model via the local Copilot login, graded by the
# same local claude judge. Draws on the account's premium allowance.
eval-routing-copilot:
	bash $(ROUTING_SH) --copilot

# Realistic-loading routing lane (diagnostic, not a gate): the gate's
# scenarios answered by an agent that loads the skills itself (Skill, Read,
# Glob, Grep), graded on the final reply by the same local judge. Run it
# after eval-routing, then compare the two.
eval-routing-realistic:
	bash $(ROUTING_SH) --realistic

eval-routing-compare:
	python3 $(TESTLIB)/compare-arms.py --results-dir $(CURDIR)/results \
	  --pattern-a '*-routing-realistic-claude-cli-claude-sonnet-4-6.json' \
	  --pattern-b '*-routing-claude-cli-claude-sonnet-4-6.json' \
	  --label-a realistic --label-b bundle

check-realistic:
	REALISTIC_SUITE_DIR=$(CURDIR) python3 -I $(TESTLIB)/realistic_tests.py

eval-agentic:
	bash scripts/run-agentic.sh

eval-reconstruction:
	bash $(RECONSTRUCTION_SH)

eval-reconstruction-full:
	bash $(RECONSTRUCTION_SH) --tier full

# Maintainer-only; not part of `check`.
update-sdk-catalog:
	bash $(CATALOG_SH)

eval-clean:
	rm -f skill-bundle.md skill-selection-context.md
	rm -rf results/raw

# Full scratch reclaim: also drops the reconstruction repo clone cache and
# work dirs (the biggest disk consumers; safe — everything regenerates).
eval-clean-all: eval-clean
	rm -rf reconstruction/.cache reconstruction/.work
