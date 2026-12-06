
import re
import subprocess
import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_TEST_PATH = "backend/tests"
TEST_TIMEOUT_SECONDS = 60
MAX_OUTPUT_LENGTH = 10000

def parse_test_summary(output):
    counts = {
        "passed": 0,
        "failed": 0,
        "skipped": 0,
        "errors": 0,
        "warnings": 0
    }

    patterns = {
        "passed": r"(\d+) passed",
        "failed": r"(\d+) failed",
        "skipped": r"(\d+) skipped",
        "errors": r"(\d+) error",
        "warnings": r"(\d+) warning"
    }

    for key, pattern in patterns.items():
        match = re.search(pattern, output)
        if match:
            counts[key] = int(match.group(1))

    return counts

def run_regression_tests(test_path=DEFAULT_TEST_PATH):
    if not isinstance(test_path, str) or not test_path.strip():
        return {
            "status": "invalid_path",
            "message": "A valid project-relative test path is required."
        }

    relative_path = Path(test_path)

    if relative_path.is_absolute():
        return {
            "status": "invalid_path",
            "message": "Absolute test paths are not permitted."
        }

    target_path = (PROJECT_ROOT / relative_path).resolve()

    if not target_path.is_relative_to(PROJECT_ROOT):
        return {
            "status": "invalid_path",
            "message": "Test path must remain inside the project directory."
        }

    if not target_path.exists():
        return {
            "status": "invalid_path",
            "message": f"Test path not found: {test_path}"
        }

    if not (target_path.is_dir() or target_path.is_file()):
        return {
            "status": "invalid_path",
            "message": "Test path must identify a file or directory."
        }

    start_time = time.perf_counter()

    try:
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "pytest",
                str(target_path),
                "-q",
                "--tb=short"
            ],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            timeout=TEST_TIMEOUT_SECONDS
        )

        execution_time = round(time.perf_counter() - start_time, 2)
        output = result.stdout + result.stderr
        counts = parse_test_summary(output)
        status = "passed" if result.returncode == 0 else "failed"

        return {
            "status": status,
            "exit_code": result.returncode,
            "execution_time_seconds": execution_time,
            "test_counts": counts,
            "total_reported": (
                counts["passed"]
                + counts["failed"]
                + counts["skipped"]
                + counts["errors"]
            ),
            "test_path": str(relative_path),
            "output": output[-MAX_OUTPUT_LENGTH:]
        }

    except subprocess.TimeoutExpired:
        execution_time = round(time.perf_counter() - start_time, 2)
        return {
            "status": "timeout",
            "execution_time_seconds": execution_time,
            "timeout_seconds": TEST_TIMEOUT_SECONDS,
            "message": "Regression tests exceeded the time limit."
        }

    except Exception as error:
        return {
            "status": "error",
            "message": str(error)
        }