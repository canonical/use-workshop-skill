# SPDX-License-Identifier: GPL-3.0-only
# Copyright 2026 Canonical Ltd.
"""Shared helpers for promptfoo test generators that derive a suite's cases.

The docs-only agentic arm (docs_only_tests.py) and the realistic-loading
routing lane (realistic_tests.py) never keep their own case lists: they read
the `tests:` list of the suite's gate config and load those files, so a case
added to the gate is picked up everywhere.
"""

from __future__ import annotations

import os
from pathlib import Path

import yaml


def gate_config(tests_dir: Path) -> Path:
    """The routing gate's config: the subscription config where one exists
    (use-workshop keeps its HTTP lane in promptfooconfig.yaml), else
    promptfooconfig.yaml. check-scenarios.py applies the same rule."""
    sub = tests_dir / "promptfooconfig-subscription.yaml"
    return sub if sub.is_file() else tests_dir / "promptfooconfig.yaml"


def test_files(config: Path) -> list[Path]:
    cfg = yaml.safe_load(config.read_text())
    files = []
    for entry in cfg.get("tests") or []:
        if not (isinstance(entry, str) and entry.startswith("file://")):
            raise ValueError(f"{config.name}: unsupported tests entry {entry!r}")
        files.append(config.parent / entry[len("file://"):])
    if not files:
        raise ValueError(f"{config.name}: no tests listed")
    return files


def load_cases(config: Path) -> list[tuple[Path, dict]]:
    """Every case of every test file the config lists, with its file."""
    out = []
    for path in test_files(config):
        for case in yaml.safe_load(path.read_text()) or []:
            out.append((path, case))
    return out


def base_dir(env_var: str) -> Path:
    return Path(os.environ.get(env_var) or os.getcwd())
