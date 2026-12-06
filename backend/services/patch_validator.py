
import ast


def validate_patch(source_code, patch, expected_text=None):
    """
    Validate a proposed line-based patch without modifying source files.

    Line numbers are 1-based and end_line is inclusive.
    """

    if not isinstance(source_code, str) or not isinstance(patch, dict):
        return {
            "status": "invalid_input",
            "valid": False,
            "message": "Source code and patch must be valid inputs."
        }

    if not source_code.strip():
        return {
            "status": "invalid_input",
            "valid": False,
            "message": "Source code cannot be empty."
        }

    start_line = patch.get("start_line")
    end_line = patch.get("end_line")
    replacement = patch.get("replacement")

    if (
        not isinstance(start_line, int)
        or isinstance(start_line, bool)
        or not isinstance(end_line, int)
        or isinstance(end_line, bool)
        or not isinstance(replacement, str)
    ):
        return {
            "status": "invalid_patch",
            "valid": False,
            "message": "Patch must contain valid line numbers and replacement text."
        }

    lines = source_code.splitlines()

    if (
        start_line < 1
        or end_line < start_line
        or end_line > len(lines)
    ):
        return {
            "status": "invalid_patch",
            "valid": False,
            "message": "Patch line range is outside the source code."
        }

    selected_lines = lines[start_line - 1:end_line]
    actual_text = "\n".join(selected_lines)

    # Detect stale patches before changing anything.
    if expected_text is not None:
        if not isinstance(expected_text, str):
            return {
                "status": "invalid_input",
                "valid": False,
                "message": "Expected text must be a string."
            }

        if actual_text != expected_text:
            return {
                "status": "stale_patch",
                "valid": False,
                "message": "The source code no longer matches the expected patch context."
            }

    replacement_lines = replacement.splitlines()

    updated_lines = (
        lines[:start_line - 1]
        + replacement_lines
        + lines[end_line:]
    )

    proposed_code = "\n".join(updated_lines)

    if source_code.endswith("\n"):
        proposed_code += "\n"

    try:
        ast.parse(proposed_code)
    except SyntaxError as error:
        return {
            "status": "invalid_syntax",
            "valid": False,
            "message": str(error)
        }

    return {
        "status": "validated",
        "valid": True,
        "message": "Patch passed source-context and Python syntax validation.",
        "start_line": start_line,
        "end_line": end_line,
        "proposed_source_code": proposed_code,
        "approval_required": True
    }
