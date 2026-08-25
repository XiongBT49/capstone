from __future__ import annotations

from argparse import Namespace
from pathlib import Path

from main import _case_ids
from src.case_sources import load_case_config


def _args(**overrides) -> Namespace:
    defaults = {
        "project_idea": "",
        "case_id": "",
        "run_config": False,
        "run_scope": "manual",
        "batch": False,
        "config": Path("config/test_source_config.json"),
        "max_cases": 0,
        "mode": "case",
        "output_dir": Path("result"),
        "profile": "full",
    }
    defaults.update(overrides)
    return Namespace(**defaults)


def test_run_config_uses_single_case_from_config() -> None:
    config = load_case_config()

    assert _case_ids(_args(run_config=True), config) == ["CASE-0005"]


def test_run_scope_batch_uses_configured_batch_cases() -> None:
    config = load_case_config()

    assert _case_ids(_args(run_scope="batch", max_cases=2), config) == ["CASE-0001", "CASE-0002"]


def test_run_scope_all_reads_project_source_cases() -> None:
    config = load_case_config()
    case_ids = _case_ids(_args(run_scope="all", max_cases=3), config)

    assert case_ids == ["CASE-0001", "CASE-0002", "CASE-0003"]


def test_ai_mode_does_not_use_case_sources() -> None:
    config = load_case_config()

    assert _case_ids(_args(mode="ai"), config) == []
