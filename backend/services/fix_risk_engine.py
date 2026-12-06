
import ast
import difflib


def count_nodes(tree, node_type):
    return sum(
        isinstance(node, node_type)
        for node in ast.walk(tree)
    )


def assess_fix_risk(original_code, proposed_code):
    if not isinstance(original_code, str) or not isinstance(proposed_code, str):
        return {
            "status": "invalid_input",
            "risk_level": "unknown",
            "risk_score": None,
            "reasons": ["Both original and proposed code must be strings."]
        }

    if not original_code.strip() or not proposed_code.strip():
        return {
            "status": "invalid_input",
            "risk_level": "unknown",
            "risk_score": None,
            "reasons": ["Original and proposed code cannot be empty."]
        }

    try:
        original_tree = ast.parse(original_code)
        proposed_tree = ast.parse(proposed_code)
    except SyntaxError as error:
        return {
            "status": "invalid_syntax",
            "risk_level": "unknown",
            "risk_score": None,
            "reasons": [str(error)]
        }

    if ast.dump(original_tree) == ast.dump(proposed_tree):
        return {
            "status": "assessed",
            "risk_level": "low",
            "risk_score": 0,
            "reasons": ["No meaningful Python syntax changes were detected."],
            "human_review_recommended": False,
            "changed_lines": 0
        }

    original_lines = original_code.splitlines()
    proposed_lines = proposed_code.splitlines()

    matcher = difflib.SequenceMatcher(
        None,
        original_lines,
        proposed_lines
    )

    changed_lines = sum(
        max(i2 - i1, j2 - j1)
        for tag, i1, i2, j1, j2 in matcher.get_opcodes()
        if tag != "equal"
    )

    score = 0
    reasons = []

    # Source change size.
    if changed_lines >= 10:
        score += 25
        reasons.append("The proposed fix changes many source lines.")
    elif changed_lines >= 4:
        score += 15
        reasons.append("The proposed fix changes several source lines.")
    elif changed_lines > 0:
        score += 5
        reasons.append("The proposed fix changes source lines.")

    # Overall AST structure.
    original_nodes = len(list(ast.walk(original_tree)))
    proposed_nodes = len(list(ast.walk(proposed_tree)))

    node_difference = abs(original_nodes - proposed_nodes)

    if node_difference >= 10:
        score += 25
        reasons.append("The syntax tree has changed significantly.")
    elif node_difference >= 3:
        score += 15
        reasons.append("The syntax tree structure has changed.")
    elif node_difference > 0:
        score += 5
        reasons.append("The syntax tree contains a structural change.")

    # Control-flow and program structure.
    structural_checks = [
        (
            (ast.For, ast.AsyncFor, ast.While),
            "Loop structure has changed.",
            20
        ),
        (
            (ast.ExceptHandler, ast.Try, ast.TryStar),
            "Exception handling structure has changed.",
            15
        ),
        (
            (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef),
            "Function or class definitions have changed.",
            15
        ),
        (
            (ast.Import, ast.ImportFrom),
            "Import statements have changed.",
            10
        )
    ]

    for node_types, reason, weight in structural_checks:
        original_count = sum(
            count_nodes(original_tree, node_type)
            for node_type in node_types
        )

        proposed_count = sum(
            count_nodes(proposed_tree, node_type)
            for node_type in node_types
        )

        if original_count != proposed_count:
            score += weight
            reasons.append(reason)

    score = min(score, 100)

    if score <= 20:
        risk_level = "low"
    elif score <= 50:
        risk_level = "medium"
    else:
        risk_level = "high"

    if not reasons:
        reasons.append(
            "The source changed, but no major structural indicators were detected."
        )

    return {
        "status": "assessed",
        "risk_level": risk_level,
        "risk_score": score,
        "reasons": reasons,
        "human_review_recommended": score > 50,
        "changed_lines": changed_lines
    }
