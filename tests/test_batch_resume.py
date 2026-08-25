from __future__ import annotations

import json
import sys
from pathlib import Path

import main as app


def test_batch_failure_isolation_and_resume(monkeypatch, tmp_path: Path) -> None:
    config_path = tmp_path / "config.json"
    config_path.write_text(
        json.dumps(
            {
                "run": {"scope": "batch", "max_cases": 0},
                "batch_case_ids": ["CASE-0001", "CASE-0002", "CASE-0003"],
            }
        ),
        encoding="utf-8",
    )
    attempts: list[str] = []

    def first_run(args, llm, case_id="", config=None, run_dir=None, attempt=1):
        attempts.append(case_id)
        if case_id == "CASE-0002":
            raise RuntimeError("intentional failure")
        return run_dir

    monkeypatch.setattr(app, "_build_llm_client", lambda: object())
    monkeypatch.setattr(app, "_run_once", first_run)
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "main.py",
            "--mode",
            "case",
            "--run-scope",
            "batch",
            "--config",
            str(config_path),
            "--output-dir",
            str(tmp_path),
        ],
    )

    assert app.main() == 1
    batch_dir = next(tmp_path.glob("batch_*"))
    manifest = json.loads((batch_dir / "batch_manifest.json").read_text(encoding="utf-8"))
    assert attempts == ["CASE-0001", "CASE-0002", "CASE-0003"]
    assert manifest["cases"]["CASE-0001"]["status"] == "succeeded"
    assert manifest["cases"]["CASE-0002"]["status"] == "failed"
    assert manifest["cases"]["CASE-0003"]["status"] == "succeeded"

    resumed_attempts: list[str] = []
    monkeypatch.setattr(
        app,
        "_run_once",
        lambda args, llm, case_id="", config=None, run_dir=None, attempt=1: resumed_attempts.append(case_id),
    )
    monkeypatch.setattr(sys, "argv", ["main.py", "--resume-batch", str(batch_dir)])

    assert app.main() == 0
    manifest = json.loads((batch_dir / "batch_manifest.json").read_text(encoding="utf-8"))
    assert resumed_attempts == ["CASE-0002"]
    assert manifest["status"] == "completed"
    assert manifest["counts"] == {"succeeded": 3}
    assert manifest["cases"]["CASE-0001"]["attempts"] == 1
    assert manifest["cases"]["CASE-0002"]["attempts"] == 2
    assert manifest["cases"]["CASE-0003"]["attempts"] == 1


def test_degraded_case_is_terminal_and_not_replayed(tmp_path: Path) -> None:
    config_path = tmp_path / "config.json"
    config_path.write_text("{}", encoding="utf-8")
    tracker = app.BatchRunTracker.create(
        tmp_path,
        ["CASE-0001", "CASE-0002"],
        mode="case",
        profile="smoke",
        config_path=config_path,
    )
    tracker.start_case("CASE-0001")
    tracker.complete_case("CASE-0001", "degraded")
    tracker.start_case("CASE-0002")
    tracker.complete_case("CASE-0002", "succeeded")
    tracker.finalize()

    assert tracker.remaining_case_ids() == []
    assert tracker.manifest["status"] == "completed_with_degraded"
    assert tracker.manifest["counts"] == {"degraded": 1, "succeeded": 1}


def test_single_case_resume_reuses_directory_attempt_and_original_config(monkeypatch, tmp_path: Path) -> None:
    config_path = tmp_path / "original_config.json"
    config_path.write_text("{}", encoding="utf-8")
    run_dir = tmp_path / "case-0005"
    run_dir.mkdir()
    (run_dir / "case_status.json").write_text(
        json.dumps(
            {
                "status": "failed",
                "case_id": "CASE-0005",
                "mode": "case",
                "profile": "smoke",
                "attempt": 2,
                "config_path": str(config_path),
            }
        ),
        encoding="utf-8",
    )
    captured: dict = {}

    def resumed_run(args, llm, case_id="", config=None, run_dir=None, attempt=1):
        captured.update(
            case_id=case_id,
            config=config,
            run_dir=run_dir,
            attempt=attempt,
            profile=args.profile,
            config_path=args.config,
        )

    monkeypatch.setattr(app, "_build_llm_client", lambda: object())
    monkeypatch.setattr(app, "_run_once", resumed_run)
    monkeypatch.setattr(sys, "argv", ["main.py", "--resume-run", str(run_dir)])

    assert app.main() == 0
    assert captured == {
        "case_id": "CASE-0005",
        "config": {},
        "run_dir": run_dir.resolve(),
        "attempt": 3,
        "profile": "smoke",
        "config_path": config_path,
    }
