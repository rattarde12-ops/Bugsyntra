
import ast
import builtins
import symtable


class DivisionAnalyzer(ast.NodeVisitor):
    """Find operations that use an explicitly zero divisor."""

    def __init__(self):
        self.findings = []

    def visit_BinOp(self, node):
        division_operations = (ast.Div, ast.FloorDiv, ast.Mod)

        if isinstance(node.op, division_operations):
            try:
                value = ast.literal_eval(node.right)

                if (
                    isinstance(value, (int, float, complex))
                    and not isinstance(value, bool)
                    and value == 0
                ):
                    self.findings.append({
                        "issue": "Division by zero",
                        "line": node.lineno,
                        "evidence": (
                            "The divisor is explicitly zero. "
                            "This operation can raise ZeroDivisionError."
                        ),
                        "severity": "high"
                    })

            except (ValueError, TypeError, SyntaxError):
                pass

        self.generic_visit(node)


def get_source_lines(tree):
    """Collect source lines where variables are read or assigned."""

    load_lines = {}
    store_lines = {}

    for node in ast.walk(tree):
        if isinstance(node, ast.Name):
            if isinstance(node.ctx, ast.Load):
                load_lines.setdefault(node.id, []).append(node.lineno)

            elif isinstance(node.ctx, (ast.Store, ast.Del)):
                store_lines.setdefault(node.id, []).append(node.lineno)

    return load_lines, store_lines


def walk_symbol_tables(table):
    """Visit a symbol table and all its nested scopes."""

    yield table

    for child in table.get_children():
        yield from walk_symbol_tables(child)


def analyze_symbols(source_code, tree):
    """Analyze undefined global names and unused local variables."""

    findings = []

    try:
        root_table = symtable.symtable(
            source_code,
            "<submitted_code>",
            "exec"
        )
    except SyntaxError:
        return findings

    load_lines, store_lines = get_source_lines(tree)

    builtin_names = set(dir(builtins))

    # Names available in the module's global namespace.
    module_defined_names = {
        symbol.get_name()
        for symbol in root_table.get_symbols()
        if (
            symbol.is_assigned()
            or symbol.is_imported()
            or symbol.is_namespace()
        )
    }

    all_tables = list(walk_symbol_tables(root_table))

    for table in all_tables:
        for symbol in table.get_symbols():
            name = symbol.get_name()

            # Ignore Python built-ins and special placeholder names.
            if name in builtin_names or name == "_":
                continue

            # Detect unresolved global references.
            if (
                symbol.is_referenced()
                and symbol.is_global()
                and name not in module_defined_names
            ):
                lines = load_lines.get(name, [1])

                findings.append({
                    "issue": f"Undefined variable: {name}",
                    "line": min(lines),
                    "evidence": (
                        f"The name '{name}' is referenced, "
                        "but no matching module-level definition "
                        "or Python built-in was found."
                    ),
                    "severity": "medium"
                })

            # Detect unused variables in function scopes.
            if (
                table.get_type() == "function"
                and symbol.is_local()
                and symbol.is_assigned()
                and not symbol.is_referenced()
                and not symbol.is_parameter()
                and not symbol.is_imported()
                and not symbol.is_namespace()
            ):
                lines = store_lines.get(name, [1])

                findings.append({
                    "issue": f"Unused variable: {name}",
                    "line": min(lines),
                    "evidence": (
                        f"The local variable '{name}' is assigned "
                        "but its value is never referenced "
                        "within this scope."
                    ),
                    "severity": "low"
                })

    return findings


def analyze_code(source_code):
    """Run static analysis on submitted Python source code."""

    if not isinstance(source_code, str) or not source_code.strip():
        return {
            "status": "invalid_input",
            "findings": [],
            "total_findings": 0,
            "message": "Please provide Python source code."
        }

    try:
        tree = ast.parse(source_code)

    except SyntaxError as error:
        return {
            "status": "invalid_syntax",
            "findings": [],
            "total_findings": 0,
            "message": str(error),
            "line": error.lineno
        }

    # Run independent analysis engines.
    division_analyzer = DivisionAnalyzer()
    division_analyzer.visit(tree)

    symbol_findings = analyze_symbols(source_code, tree)

    findings = division_analyzer.findings + symbol_findings

    # Keep findings in source-code order.
    findings.sort(
        key=lambda finding: (
            finding["line"],
            finding["issue"]
        )
    )

    return {
        "status": "analyzed",
        "findings": findings,
        "total_findings": len(findings)
    }
