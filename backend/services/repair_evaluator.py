
import re

from backend.services.root_cause_engine import analyze_code

def normalize_text(value):
    """Normalize finding text for consistent comparison."""
    if not isinstance(value, str):
        return ""

    return re.sub(r"\s+", " ", value.strip().lower())

def finding_signature(finding):
    """Identify a finding without depending on its line number."""
    return (
        normalize_text(finding.get("issue")),
        normalize_text(finding.get("evidence"))
    )

def evaluate_repair(original_code, repaired_code):
    """
    Compare static-analysis findings before and after a repair.
    Neither code sample is executed.
    """

    if not isinstance(original_code, str) or not isinstance(repaired_code, str):
        return {
            "status": "invalid_input",
            "message": "Both original_code and repaired_code must be strings."
        }

    if not original_code.strip() or not repaired_code.strip():
        return {
            "status": "invalid_input",
            "message": "Both code samples must contain non-empty Python code."
        }

    before = analyze_code(original_code)
    after = analyze_code(repaired_code)

    if before.get("status") != "analyzed":
        return {
            "status": "original_analysis_failed",
            "message": "Could not analyze the original code.",
            "original_analysis": before
        }

    if after.get("status") != "analyzed":
        return {
            "status": "repaired_analysis_failed",
            "message": "Could not analyze the repaired code.",
            "repaired_analysis": after
        }

    original_findings = before.get("findings", [])
    repaired_findings = after.get("findings", [])

    original_by_signature = {}
    repaired_by_signature = {}

    for finding in original_findings:
        signature = finding_signature(finding)
        original_by_signature.setdefault(signature, []).append(finding)

    for finding in repaired_findings:
        signature = finding_signature(finding)
        repaired_by_signature.setdefault(signature, []).append(finding)

    original_signatures = set(original_by_signature)
    repaired_signatures = set(repaired_by_signature)

    resolved_signatures = original_signatures - repaired_signatures
    new_signatures = repaired_signatures - original_signatures
    common_signatures = original_signatures & repaired_signatures

    resolved_findings = [
        finding
        for signature in resolved_signatures
        for finding in original_by_signature[signature]
    ]

    new_findings = [
        finding
        for signature in new_signatures
        for finding in repaired_by_signature[signature]
    ]

    remaining_findings = [
        finding
        for signature in common_signatures
        for finding in repaired_by_signature[signature]
    ]

    before_count = len(original_findings)
    after_count = len(repaired_findings)

    if after_count < before_count:
        evaluation_status = "improved"
    elif after_count > before_count:
        evaluation_status = "worsened"
    elif resolved_findings or new_findings:
        evaluation_status = "changed"
    else:
        evaluation_status = "unchanged"

    improvement_percentage = (
        round(((before_count - after_count) / before_count) * 100, 2)
        if before_count > 0
        else 0.0
    )

    return {
        "status": "evaluated",
        "evaluation": evaluation_status,
        "original_findings_count": before_count,
        "repaired_findings_count": after_count,
        "resolved_findings_count": len(resolved_findings),
        "remaining_findings_count": len(remaining_findings),
        "new_findings_count": len(new_findings),
        "improvement_percentage": improvement_percentage,
        "resolved_findings": resolved_findings,
        "remaining_findings": remaining_findings,
        "new_findings": new_findings,
        "note": (
            "Static-analysis comparison only. This does not establish "
            "runtime correctness or semantic equivalence."
        )
    }