
import subprocess
from types import SimpleNamespace

from backend.services import regression_guardian

def test_parse_test_summary():
    output = "5 passed, 2 failed, 1 skipped, 1 warning"

    result = regression_guardian.parse_test_summary(output)

    assert result["passed"] == 5
    assert result["failed"] == 2
    assert result["skipped"] == 1
    assert result["warnings"] == 1

def test_rejects_absolute_test_path():
    result = regression_guardian.run_regression_tests(
        "C:/Windows"
    )

    assert result["status"] == "invalid_path"

def test_rejects_path_outside_project():
    result = regression_guardian.run_regression_tests(
        "../../Windows"
    )

    assert result["status"] == "invalid_path"

def test_rejects_missing_test_path():
    result = regression_guardian.run_regression_tests(
        "backend/nonexistent_tests"
    )

    assert result["status"] == "invalid_path"

def test_successful_regression_run(monkeypatch):
    fake_result = SimpleNamespace(
        returncode=0,
        stdout="5 passed, 1 skipped",
        stderr=""
    )

    monkeypatch.setattr(
        regression_guardian.subprocess,
        "run",
        lambda *args, **kwargs: fake_result
    )

    result = regression_guardian.run_regression_tests()

    assert result["status"] == "passed"
    assert result["test_counts"]["passed"] == 5
    assert result["test_counts"]["skipped"] == 1
    assert result["exit_code"] == 0

def test_failed_regression_run(monkeypatch):
    fake_result = SimpleNamespace(
        returncode=1,
        stdout="2 passed, 1 failed",
        stderr=""
    )

    monkeypatch.setattr(
        regression_guardian.subprocess,
        "run",
        lambda *args, **kwargs: fake_result
    )

    result = regression_guardian.run_regression_tests()

    assert result["status"] == "failed"
    assert result["test_counts"]["failed"] == 1

def test_regression_timeout(monkeypatch):
    def raise_timeout(*args, **kwargs):
        raise subprocess.TimeoutExpired(
            cmd="pytest",
            timeout=60
        )

    monkeypatch.setattr(
        regression_guardian.subprocess,
        "run",
        raise_timeout
    )

    result = regression_guardian.run_regression_tests()

    assert result["status"] == "timeout"
    assert result["timeout_seconds"] == 60