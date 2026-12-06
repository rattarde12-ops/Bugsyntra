
from backend.services.root_cause_engine import analyze_code
from backend.services.fix_suggestion_engine import generate_fix_suggestions
from backend.services.fix_risk_engine import assess_fix_risk
from backend.services.failure_dna import analyze_failure

# ROOT CAUSE ENGINE TESTS

def test_root_cause_detects_division_by_zero():
    result = analyze_code("result = 10 / 0")
    assert result["total_findings"] == 1
    assert result["findings"][0]["issue"] == "Division by zero"

def test_root_cause_detects_invalid_syntax():
    result = analyze_code("def calculate(")
    assert result["status"] == "invalid_syntax"

def test_root_cause_detects_undefined_variable():
    code = "def calculate():\n    return total + 10"
    result = analyze_code(code)

    assert any(
        finding["issue"] == "Undefined variable: total"
        for finding in result["findings"]
    )

def test_root_cause_detects_unused_variable():
    code = "def calculate():\n    temporary = 100\n    return 20"
    result = analyze_code(code)

    assert any(
        finding["issue"] == "Unused variable: temporary"
        for finding in result["findings"]
    )

def test_root_cause_does_not_flag_function_parameter():
    code = "def calculate(total):\n    return total + 10"
    result = analyze_code(code)

    assert not any(
        finding["issue"] == "Undefined variable: total"
        for finding in result["findings"]
    )

def test_root_cause_does_not_flag_builtin():
    code = "def calculate():\n    return len([1, 2, 3])"
    result = analyze_code(code)

    assert not any(
        "Undefined variable" in finding["issue"]
        for finding in result["findings"]
    )

def test_root_cause_detects_floor_division_by_zero():
    result = analyze_code("result = 10 // 0")

    assert any(
        finding["issue"] == "Division by zero"
        for finding in result["findings"]
    )

def test_root_cause_detects_modulo_by_zero():
    result = analyze_code("result = 10 % 0")

    assert any(
        finding["issue"] == "Division by zero"
        for finding in result["findings"]
    )

def test_root_cause_handles_empty_input():
    result = analyze_code("")

    assert result["status"] == "invalid_input"
    assert result["total_findings"] == 0

def test_root_cause_preserves_module_level_variable():
    code = "total = 100\ndef calculate():\n    return total"
    result = analyze_code(code)

    assert not any(
        finding["issue"] == "Undefined variable: total"
        for finding in result["findings"]
    )

# FIX SUGGESTION ENGINE TESTS

def test_fix_suggestion_detects_division_by_zero():
    result = generate_fix_suggestions("result = 10 / 0")
    assert result["total_suggestions"] == 1

def test_fix_suggestion_detects_empty_exception_handler():
    code = "try:\n    risky_operation()\nexcept Exception:\n    pass"
    result = generate_fix_suggestions(code)
    assert result["total_suggestions"] == 1

# FIX RISK ENGINE TESTS

def test_fix_risk_accepts_valid_code():
    code = "def add(a, b):\n    return a + b"
    result = assess_fix_risk(code, code)

    assert result["status"] == "assessed"
    assert result["risk_score"] == 0

# FAILURE DNA TESTS

def test_failure_dna_identifies_zero_division():
    result = analyze_failure("ZeroDivisionError: division by zero")

    assert result["error_type"] == "ZeroDivisionError"
    assert result["severity"] == "high"