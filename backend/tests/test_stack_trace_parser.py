from backend.services.stack_trace_parser import parse_stack_trace


def test_parse_stack_trace_extracts_location():
    traceback_text = '''Traceback (most recent call last):
  File "app.py", line 10, in calculate
    result = 10 / 0
ZeroDivisionError: division by zero'''

    result = parse_stack_trace(traceback_text)

    assert result["error_type"] == "ZeroDivisionError"
    assert result["error_message"] == "ZeroDivisionError: division by zero"
    assert result["locations"] == [
        {
            "file": "app.py",
            "line": 10,
            "function": "calculate"
        }
    ]


def test_parse_empty_traceback():
    result = parse_stack_trace("")

    assert result["locations"] == []
    assert result["error_type"] == "Unknown"