
import ast

def generate_fix_suggestions(source_code):
    if not isinstance(source_code, str) or not source_code.strip():
        return {
            "status": "invalid_input",
            "suggestions": [],
            "total_suggestions": 0,
            "message": "Please provide Python source code."
        }

    try:
        tree = ast.parse(source_code)
    except SyntaxError as error:
        return {
            "status": "invalid_syntax",
            "suggestions": [],
            "total_suggestions": 0,
            "message": str(error)
        }

    lines = source_code.splitlines()
    suggestions = []

    for node in ast.walk(tree):

        # 1. Detect division by an explicit zero.
        if isinstance(node, ast.BinOp):
            if isinstance(node.op, (ast.Div, ast.FloorDiv, ast.Mod)):
                try:
                    divisor = ast.literal_eval(node.right)
                except (ValueError, TypeError, SyntaxError):
                    divisor = None

                if (
                    isinstance(divisor, (int, float, complex))
                    and not isinstance(divisor, bool)
                    and divisor == 0
                ):
                    original_line = lines[node.lineno - 1]

                    suggestions.append({
                        "issue": "Division by zero",
                        "line": node.lineno,
                        "suggestion": (
                            "Validate the divisor before performing "
                            "the division. A zero divisor must be "
                            "handled explicitly."
                        ),
                        "example": (
                            "if divisor != 0:\n"
                            "    result = numerator / divisor\n"
                            "else:\n"
                            "    raise ValueError('Divisor cannot be zero')"
                        ),
                        "code_before": original_line,
                        "code_after": (
                            "if divisor != 0:\n"
                            "    result = numerator / divisor\n"
                            "else:\n"
                            "    raise ValueError('Divisor cannot be zero')"
                        ),
                        "patch_available": False,
                        "approval_required": True,
                        "severity": "high"
                    })

        # 2. Detect exception handlers that silently ignore errors.
        if isinstance(node, ast.ExceptHandler):
            if (
                len(node.body) == 1
                and isinstance(node.body[0], ast.Pass)
            ):
                pass_node = node.body[0]
                original_line = lines[pass_node.lineno - 1]

                indentation = original_line[
                    :len(original_line) - len(original_line.lstrip())
                ]

                replacement = indentation + "raise"

                suggestions.append({
                    "issue": "Empty exception handler",
                    "line": pass_node.lineno,
                    "suggestion": (
                        "Avoid silently swallowing exceptions. "
                        "Re-raise the exception or handle and log it."
                    ),
                    "example": (
                        "except Exception:\n"
                        "    raise"
                    ),
                    "code_before": original_line,
                    "code_after": replacement,
                    "patch_available": True,
                    "approval_required": True,
                    "patch": {
                        "start_line": pass_node.lineno,
                        "end_line": pass_node.end_lineno,
                        "replacement": replacement
                    },
                    "severity": "medium"
                })

    suggestions.sort(key=lambda item: item["line"])

    return {
        "status": "suggestions_generated",
        "suggestions": suggestions,
        "total_suggestions": len(suggestions)
    }