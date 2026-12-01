#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-only
# Copyright 2026 Canonical Ltd.
#
# Shared driver for the agentic E2E suites. Invoked via each suite's
# scripts/run-agentic.sh wrapper, which exports EVAL_TESTS_DIR.
#
# Each task spawns `claude -p` in an isolated sandbox (see
# provider-agentic.js), drives a real workshop with LXD, and asserts on
# transcript + captured state. Tasks are slow (3-15 min each) and
# side-effectful (they create and tear down LXD containers).
#
# Usage (via wrapper):
#   scripts/run-agentic.sh                    # all tasks, default model
#   scripts/run-agentic.sh --filter-pattern bootstrap   # one task
#   scripts/run-agentic.sh --model claude-opus-4-7      # model override
#   scripts/run-agentic.sh --docs-only        # control arm: no skill, docs only
#
# --docs-only runs agentic/promptfooconfig-docs-only.yaml: the same tasks
# with no skill installed and WebFetch on the published docs. Its summary is
# results/<date>-agentic-docs-only-<model>.json and records a sha256 of the
# docs' llms.txt and llms-full.txt at run time, since the live site is the
# instrument that can drift. Compare the two arms with compare-agentic.py.
#
# Auth: runs on the local claude CLI subscription login by default ($0 API
# spend; verify apiKeySource=none on the transcript's [SYSTEM init] line).
# EVAL_AUTH=api opts into the legacy --bare + ANTHROPIC_API_KEY path.

set -euo pipefail

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
tests_dir="$(cd "${EVAL_TESTS_DIR:?wrapper must export EVAL_TESTS_DIR}" && pwd)"
agentic_dir="${tests_dir}/agentic"
repo_root="$(cd "${tests_dir}/../../../.." && pwd)"

if [[ "${EVAL_AUTH:-subscription}" == "api" ]]; then
  # Bridge token names. claude --bare reads ANTHROPIC_API_KEY only.
  if [[ -z "${ANTHROPIC_API_KEY:-}" && -n "${ANTHROPIC_API_TOKEN:-}" ]]; then
    export ANTHROPIC_API_KEY="${ANTHROPIC_API_TOKEN}"
  fi
  if [[ -z "${ANTHROPIC_API_KEY:-}" ]]; then
    echo "error: EVAL_AUTH=api but ANTHROPIC_API_KEY (or ANTHROPIC_API_TOKEN) not set" >&2
    exit 1
  fi
fi

# Sanity-check the host has what the harness expects.
for bin in claude workshop lxc node; do
  if ! command -v "${bin}" >/dev/null; then
    echo "error: required binary '${bin}' not found on PATH" >&2
    exit 1
  fi
done

# Parse our own --model override; everything else forwards to promptfoo.
model_override=""
docs_only=0
forwarded=()
while (( $# > 0 )); do
  case "$1" in
    --docs-only)
      docs_only=1
      shift
      ;;
    --model)
      model_override="$2"
      shift 2
      ;;
    --model=*)
      model_override="${1#--model=}"
      shift
      ;;
    *)
      forwarded+=("$1")
      shift
      ;;
  esac
done

# Pass the absolute repo root (fixture resolution) and (optional) model
# override to the JS provider via env. Relative paths inside
# agentic/promptfooconfig.yaml are unreliable because promptfoo's
# cwd-resolution differs across versions.
export AGENTIC_REPO_ROOT="${repo_root}"
export AGENTIC_SUITE_DIR="${agentic_dir}"

arm="agentic"
config_args=()
extra_meta='{"arm": "skill"}'
if (( docs_only )); then
  docs_config="${agentic_dir}/promptfooconfig-docs-only.yaml"
  if [[ ! -f "${docs_config}" ]]; then
    echo "error: --docs-only needs ${docs_config}" >&2
    exit 1
  fi
  arm="agentic-docs-only"
  config_args=(-c "${docs_config}")
  # Fail before any LXD work if the task list cannot be derived.
  (cd "${agentic_dir}" && python3 -I "${script_dir}/docs_only_tests.py" >/dev/null)
  # Snapshot the docs this run reads. An unreachable site is a run-level
  # error, not a set of failed tasks.
  docs_base="https://ubuntu.com/workshop/docs"
  snap_json=""
  snap_file="$(mktemp)"
  for f in llms.txt llms-full.txt; do
    if ! curl -sfL --max-time 60 -o "${snap_file}" "${docs_base}/${f}"; then
      echo "error: cannot fetch ${docs_base}/${f}; the docs-only arm needs the live docs" >&2
      rm -f "${snap_file}"
      exit 2
    fi
    sum="$(sha256sum < "${snap_file}" | cut -d' ' -f1)"
    bytes="$(wc -c < "${snap_file}")"
    snap_json+="$(printf ', "%s": {"sha256": "%s", "bytes": %d}' "${f}" "${sum}" "${bytes}")"
  done
  rm -f "${snap_file}"
  extra_meta="$(printf '{"arm": "docs-only", "docs_snapshot": {"base": "%s"%s}}' "${docs_base}" "${snap_json}")"
fi

if [[ -n "${model_override}" ]]; then
  model="${model_override}"
  export AGENTIC_MODEL_OVERRIDE="${model}"
else
  model="claude-sonnet-4-6"
fi

# Default to concurrency 2 — each task creates a real LXD container, and
# 4-way snap install / lxc launch hammering the daemon and disk has been
# observed to thrash. User-supplied -j / --max-concurrency overrides win.
user_set_concurrency=0
for arg in "${forwarded[@]}"; do
  case "${arg}" in
    -j|--max-concurrency|-j=*|--max-concurrency=*)
      user_set_concurrency=1
      ;;
  esac
done
if (( ! user_set_concurrency )); then
  forwarded=("-j" "2" "${forwarded[@]}")
fi

# When any filter / partial-run flag is present, treat the run as a partial:
# raw + summary go under results/raw/ (gitignored) so the canonical baseline
# at results/<date>-agentic-<model>.json is never silently overwritten by a
# subset run.
partial=0
for arg in "${forwarded[@]}"; do
  case "${arg}" in
    --filter-pattern|--filter-pattern=*|--filter|-n|--repeat|--vars)
      partial=1
      ;;
  esac
done

date_tag="$(date -u +%Y-%m-%d)"
time_tag="$(date -u +%H%M%S)"
mkdir -p "${tests_dir}/results/raw"
if (( partial )); then
  raw_json="${tests_dir}/results/raw/${date_tag}-${time_tag}-${arm}-${model}.partial.full.json"
  summary_json="${tests_dir}/results/raw/${date_tag}-${time_tag}-${arm}-${model}.partial.json"
  echo "(partial run detected — summary will go to results/raw/, not the canonical baseline)"
else
  raw_json="${tests_dir}/results/raw/${date_tag}-${arm}-${model}.full.json"
  summary_json="${tests_dir}/results/${date_tag}-${arm}-${model}.json"
fi

echo "Running ${arm} eval against ${model} (auth: ${EVAL_AUTH:-subscription})"
echo "Repo root: ${repo_root}"

cd "${agentic_dir}"
set +e
promptfoo eval "${config_args[@]}" --output "${raw_json}" "${forwarded[@]}"
eval_rc=$?
set -e

# Build a slim summary that's safe to commit.
python3 "${script_dir}/_summarize.py" \
  --raw "${raw_json}" \
  --model "${model}" \
  --extra-meta "${extra_meta}" \
  --out "${summary_json}"

echo
echo "Raw:     ${raw_json}"
echo "Summary: ${summary_json}"
exit "${eval_rc}"
