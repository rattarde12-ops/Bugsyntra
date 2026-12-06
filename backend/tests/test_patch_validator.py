
from backend.services.patch_validator import validate_patch

def test_valid_patch():
    source = (
        "try:\n"
        "    risky_operation()\n"
        "except Exception:\n"
        "    pass"
    )

    patch = {
        "start_line": 4,
        "end_line": 4,
        "replacement": "    raise"
    }

    result = validate_patch(
        source,
        patch,
        expected_text="    pass"
    )

    assert result["status"] == "validated"
    assert result["valid"] is True
    assert "    raise" in result["proposed_source_code"]

def test_patch_rejects_wrong_line_number():
    source = "x = 10"

    patch = {
        "start_line": 5,
        "end_line": 5,
        "replacement": "x = 20"
    }

    result = validate_patch(source, patch)

    assert result["status"] == "invalid_patch"
    assert result["valid"] is False

def test_patch_detects_stale_source():
    source = "x = 20"

    patch = {
        "start_line": 1,
        "end_line": 1,
        "replacement": "x = 30"
    }

    result = validate_patch(
        source,
        patch,
        expected_text="x = 10"
    )

    assert result["status"] == "stale_patch"
    assert result["valid"] is False

def test_patch_rejects_invalid_syntax():
    source = "x = 10"

    patch = {
        "start_line": 1,
        "end_line": 1,
        "replacement": "def calculate("
    }

    result = validate_patch(source, patch)

    assert result["status"] == "invalid_syntax"
    assert result["valid"] is False

def test_patch_does_not_modify_original_source():
    source = "x = 10"

    patch = {
        "start_line": 1,
        "end_line": 1,
        "replacement": "x = 20"
    }

    validate_patch(source, patch)

    assert source == "x = 10"