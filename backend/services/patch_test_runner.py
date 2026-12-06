
import json
import re
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

from backend.services.patch_validator import validate_patch


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DOCKER_IMAGE = "bugsyntra-patch-runner:0.1"

TEST_TIMEOUT_SECONDS = 120
MAX_OUTPUT_LENGTH = 10000
MAX_FAILURES = 30
MAX_FAILURE_DETAILS = 3000
REPORT_FILENAME = ".bugsyntra-pytest-report.json"

IGNORED_FILES = shutil.ignore_patterns(
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    "node_modules",
    "dist",
    ".env",
    ".env.*",
    "*.pyc",
)


def _parse_test_summary(output):
    counts = {
        "passed": 0,
        "failed": 0,
        "skipped": 0,
        "errors": 0,
        "warnings": 0,
    }

    patterns = {
        "passed": r"(\d+) passed",
        "failed": r"(\d+) failed",
        "skipped": r"(\d+) skipped",
        "errors": r"(\d+) error",
        "warnings": r"(\d+) warning",
    }

    for key, pattern in patterns.items():
        match = re.search(pattern, output)
        if match:
            counts[key] = int(match.group(1))

    return counts


def _parse_json_summary(report, output):
    summary = report.get("summary", {})

    if not isinstance(summary, dict):
        return _parse_test_summary(output)

    return {
        "passed": int(summary.get("passed", 0)),
        "failed": int(summary.get("failed", 0)),
        "skipped": int(summary.get("skipped", 0)),
        "errors": int(summary.get("error", summary.get("errors", 0))),
        "warnings": len(report.get("warnings", [])),
    }


def _extract_failure_details(test):
    details = {}

    for phase_name in ("setup", "call", "teardown"):
        phase = test.get(phase_name)

        if not isinstance(phase, dict):
            continue

        phase_details = {}

        for key in (
            "outcome",
            "crash",
            "traceback",
            "longrepr",
            "reprcrash",
            "reprtraceback",
            "stdout",
            "stderr",
        ):
            value = phase.get(key)

            if value not in (None, "", [], {}):
                phase_details[key] = value

        if phase_details:
            details[phase_name] = phase_details

    if not details:
        details = {
            "outcome": test.get("outcome", "unknown"),
            "message": "Pytest reported a failure without additional details.",
        }

    return json.dumps(
        details,
        ensure_ascii=False,
        indent=2,
        default=str,
    )[:MAX_FAILURE_DETAILS]


def _parse_failed_tests(report):
    failures = []

    for test in report.get("tests", []):
        if not isinstance(test, dict):
            continue

        outcome = str(test.get("outcome", "")).lower()

        if outcome not in ("failed", "error"):
            continue

        failures.append({
            "test": test.get("nodeid", "Unknown test"),
            "outcome": outcome,
            "details": _extract_failure_details(test),
        })

        if len(failures) >= MAX_FAILURES:
            break

    return failures


def _validate_project_path(value, must_be_python_file=False):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("A project-relative path is required.")

    relative_path = Path(value)

    if relative_path.is_absolute():
        raise ValueError("Absolute paths are not permitted.")

    target = (PROJECT_ROOT / relative_path).resolve()

    if not target.is_relative_to(PROJECT_ROOT):
        raise ValueError("Path must remain inside the project.")

    if not target.exists():
        raise ValueError(f"Path does not exist: {value}")

    if must_be_python_file:
        if not target.is_file() or target.suffix != ".py":
            raise ValueError("Target file must be an existing Python file.")

    elif not (target.is_file() or target.is_dir()):
        raise ValueError("Test path must identify a file or directory.")

    return target, target.relative_to(PROJECT_ROOT).as_posix()


def _copy_project(destination):
    shutil.copytree(
        PROJECT_ROOT,
        destination,
        ignore=IGNORED_FILES,
    )


def _run_tests_in_docker(workspace, test_path):
    workspace = Path(workspace)
    report_path = workspace / REPORT_FILENAME

    command = [
        "docker",
        "run",
        "--rm",
        "--pull=never",
        "--network=none",
        "--read-only",
        "--memory=512m",
        "--cpus=1",
        "--pids-limit=128",
        "--security-opt=no-new-privileges",
        "--cap-drop=ALL",
        "--user=10001:10001",
        "--tmpfs=/tmp:rw,noexec,nosuid,size=64m",
        "--mount",
        f"type=bind,source={workspace},target=/workspace",
        "--workdir=/workspace",
        "--entrypoint",
        "python",
        DOCKER_IMAGE,
        "-m",
        "pytest",
        test_path,
        "-q",
        "-ra",
        "--tb=short",
        "--json-report",
        f"--json-report-file=/workspace/{REPORT_FILENAME}",
        "-p",
        "no:cacheprovider",
    ]

    started = time.perf_counter()

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=TEST_TIMEOUT_SECONDS,
        )

        elapsed = round(time.perf_counter() - started, 2)
        output = (result.stdout or "") + (result.stderr or "")

        if not report_path.is_file():
            return {
                "status": "error",
                "exit_code": result.returncode,
                "execution_time_seconds": elapsed,
                "message": (
                    "Pytest JSON report was not generated. "
                    "The test run may have failed before pytest started."
                ),
                "output": output[-MAX_OUTPUT_LENGTH:],
            }

        try:
            report = json.loads(
                report_path.read_text(encoding="utf-8")
            )
        except (OSError, json.JSONDecodeError) as error:
            return {
                "status": "error",
                "exit_code": result.returncode,
                "execution_time_seconds": elapsed,
                "message": f"Could not read pytest JSON report: {error}",
                "output": output[-MAX_OUTPUT_LENGTH:],
            }

        counts = _parse_json_summary(report, output)
        failures = _parse_failed_tests(report)

        return {
            "status": "passed" if result.returncode == 0 else "failed",
            "exit_code": result.returncode,
            "execution_time_seconds": elapsed,
            "test_counts": counts,
            "total_reported": sum(
                counts[key]
                for key in ("passed", "failed", "skipped", "errors")
            ),
            "failed_tests": failures,
            "json_report_available": True,
            "output": output[-MAX_OUTPUT_LENGTH:],
        }

    except subprocess.TimeoutExpired:
        return {
            "status": "timeout",
            "execution_time_seconds": round(
                time.perf_counter() - started, 2
            ),
            "timeout_seconds": TEST_TIMEOUT_SECONDS,
            "message": "Container test execution exceeded the time limit.",
        }

    except Exception as error:
        return {
            "status": "error",
            "message": str(error),
        }

    finally:
        try:
            report_path.unlink(missing_ok=True)
        except OSError:
            pass


def run_patch_tests(
    target_file,
    patch,
    expected_text=None,
    test_path="backend/tests",
):
    try:
        original_file, relative_file = _validate_project_path(
            target_file,
            must_be_python_file=True,
        )

        _, relative_test_path = _validate_project_path(test_path)

        original_code = original_file.read_text(encoding="utf-8")

    except (ValueError, OSError) as error:
        return {
            "status": "invalid_input",
            "message": str(error),
        }

    validation = validate_patch(
        original_code,
        patch,
        expected_text,
    )

    if not validation.get("valid"):
        return {
            "status": "patch_rejected",
            "validation": validation,
        }

    proposed_code = validation["proposed_source_code"]

    try:
        with tempfile.TemporaryDirectory(
            prefix="bugsyntra_patch_"
        ) as temporary_directory:

            temporary_root = Path(temporary_directory)

            baseline_workspace = temporary_root / "baseline"
            patched_workspace = temporary_root / "patched"

            _copy_project(baseline_workspace)
            _copy_project(patched_workspace)

            patched_file = patched_workspace / relative_file
            patched_file.write_text(
                proposed_code,
                encoding="utf-8",
            )

            baseline_result = _run_tests_in_docker(
                baseline_workspace,
                relative_test_path,
            )

            if baseline_result["status"] != "passed":
                return {
                    "status": "baseline_failed",
                    "message": (
                        "Original project tests did not pass. "
                        "Regression comparison is inconclusive."
                    ),
                    "baseline": baseline_result,
                }

            patched_result = _run_tests_in_docker(
                patched_workspace,
                relative_test_path,
            )

            if patched_result["status"] == "error":
                overall_status = "execution_error"
            elif patched_result["status"] == "timeout":
                overall_status = "execution_timeout"
            elif patched_result["status"] == "passed":
                overall_status = "no_regressions_detected"
            else:
                overall_status = "regression_detected"

            return {
                "status": overall_status,
                "target_file": relative_file,
                "test_path": relative_test_path,
                "baseline": baseline_result,
                "patched": patched_result,
                "comparison": {
                    "baseline_passed": (
                        baseline_result["test_counts"]["passed"]
                    ),
                    "patched_passed": (
                        patched_result.get(
                            "test_counts", {}
                        ).get("passed", 0)
                    ),
                    "baseline_failed": (
                        baseline_result["test_counts"]["failed"]
                    ),
                    "patched_failed": (
                        patched_result.get(
                            "test_counts", {}
                        ).get("failed", 0)
                    ),
                    "regression_detected": (
                        overall_status == "regression_detected"
                    ),
                    "new_failures": (
                        patched_result.get("failed_tests", [])
                    ),
                },
                "original_project_modified": False,
                "execution_isolated": True,
            }

    except Exception as error:
        return {
            "status": "error",
            "message": str(error),
        }
