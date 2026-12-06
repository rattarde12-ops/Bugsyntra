
from backend.services.repair_evaluator import evaluate_repair

def test_repair_evaluator_detects_improvement():
    original = "def calculate(x):\n    return x / 0"
    repaired = "def calculate(x):\n    return x / 1"

    result = evaluate_repair(original, repaired)

    assert result["status"] == "evaluated"
    assert result["evaluation"] == "improved"
    assert result["resolved_findings_count"] == 1

def test_repair_evaluator_detects_worsening():
    original = "def calculate(x):\n    return x + 1"
    repaired = "def calculate(x):\n    return x / 0"

    result = evaluate_repair(original, repaired)

    assert result["status"] == "evaluated"
    assert result["evaluation"] == "worsened"
    assert result["new_findings_count"] == 1

def test_repair_evaluator_detects_unchanged_code():
    code = "def calculate(x):\n    return x / 0"

    result = evaluate_repair(code, code)

    assert result["status"] == "evaluated"
    assert result["evaluation"] == "unchanged"

def test_repair_evaluator_rejects_empty_input():
    result = evaluate_repair("", "x = 10")

    assert result["status"] == "invalid_input"

def test_repair_evaluator_rejects_non_string_input():
    result = evaluate_repair(None, "x = 10")

    assert result["status"] == "invalid_input"

def test_same_finding_moved_to_another_line():
    original = "def calculate(x):\n    return x / 0"
    repaired = (
        "def calculate(x):\n"
        "    x = x + 1\n"
        "    return x / 0"
    )

    result = evaluate_repair(original, repaired)

    assert result["status"] == "evaluated"
    assert result["evaluation"] == "unchanged"
    assert result["resolved_findings_count"] == 0
    assert result["new_findings_count"] == 0

def test_multiple_findings_are_detected():
    original = (
        "def calculate(x):\n"
        "    first = x / 0\n"
        "    second = x // 0\n"
        "    return first + second"
    )

    result = evaluate_repair(original, original)

    assert result["status"] == "evaluated"
    assert result["original_findings_count"] == 2
    assert result["repaired_findings_count"] == 2

def test_one_finding_fixed_and_another_introduced():
    original = (
        "def calculate(x):\n"
        "    first = x / 0\n"
        "    return first + 10"
    )

    repaired = (
        "def calculate(x):\n"
        "    return missing_value"
    )

    result = evaluate_repair(original, repaired)

    assert result["status"] == "evaluated"
    assert result["resolved_findings_count"] == 1
    assert result["new_findings_count"] == 1