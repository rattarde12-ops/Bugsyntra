
import json
from collections import Counter
from contextlib import closing
from pathlib import Path
from typing import Any

from backend.core.database import (
    DATABASE_PATH,
    get_connection,
    initialize_database,
)


def _classify_issue(issue: str) -> str:
    """Map individual findings into dashboard categories."""

    normalized = issue.strip().lower()

    if "division by zero" in normalized:
        return "Division by zero"

    if normalized.startswith("undefined variable"):
        return "Undefined variable"

    if normalized.startswith("unused variable"):
        return "Unused variable"

    return "Other"


def get_failure_intelligence(
    db_path: str | Path | None = None,
) -> dict[str, Any]:
    """
    Aggregate actual saved repair evaluations into dashboard statistics.

    Findings are counted from stored evaluation evidence.
    Missing historical evidence is explicitly reported.
    Submitted code is never executed.
    """

    database_path = Path(db_path) if db_path is not None else DATABASE_PATH

    initialize_database(database_path)

    with closing(get_connection(database_path)) as connection:
        rows = connection.execute(
            """
            SELECT id, created_at, evaluation_result
            FROM repair_history
            ORDER BY created_at DESC, id DESC
            """
        ).fetchall()

    outcome_counts = Counter()
    category_counts = Counter()
    severity_counts = Counter()
    daily_activity = Counter()

    total_original_findings = 0
    total_repaired_findings = 0
    total_resolved_findings = 0
    total_remaining_findings = 0
    total_new_findings = 0
    total_improvement_percentage = 0.0
    total_evidenced_findings = 0

    recent_evaluations = []

    for row in rows:
        result = json.loads(row["evaluation_result"])

        evaluation = result.get("evaluation", "unknown")
        outcome_counts[evaluation] += 1

        original_count = result.get("original_findings_count", 0)
        repaired_count = result.get("repaired_findings_count", 0)
        resolved_count = result.get("resolved_findings_count", 0)
        remaining_count = result.get("remaining_findings_count", 0)
        new_count = result.get("new_findings_count", 0)
        improvement = result.get("improvement_percentage", 0.0)

        total_original_findings += original_count
        total_repaired_findings += repaired_count
        total_resolved_findings += resolved_count
        total_remaining_findings += remaining_count
        total_new_findings += new_count
        total_improvement_percentage += improvement

        resolved_findings = result.get("resolved_findings", [])
        remaining_findings = result.get("remaining_findings", [])
        new_findings = result.get("new_findings", [])

        # Original findings with available evidence.
        observed_findings = resolved_findings + remaining_findings

        total_evidenced_findings += len(observed_findings)

        for finding in observed_findings:
            issue = finding.get("issue", "Unknown")
            severity = finding.get("severity", "unknown")

            category_counts[_classify_issue(issue)] += 1
            severity_counts[str(severity).lower()] += 1

        # Track newly introduced findings separately.
        for finding in new_findings:
            issue = finding.get("issue", "Unknown")
            severity = finding.get("severity", "unknown")

            category_counts[_classify_issue(issue)] += 1
            severity_counts[str(severity).lower()] += 1

        created_at = row["created_at"]
        activity_date = created_at[:10] if created_at else "unknown"
        daily_activity[activity_date] += 1

        if len(recent_evaluations) < 5:
            recent_evaluations.append({
                "id": row["id"],
                "created_at": created_at,
                "evaluation": evaluation,
                "original_findings_count": original_count,
                "repaired_findings_count": repaired_count,
                "improvement_percentage": improvement,
            })

    total_evaluations = len(rows)

    average_improvement = (
        round(total_improvement_percentage / total_evaluations, 2)
        if total_evaluations
        else 0.0
    )

    overall_reduction = (
        round(
            (
                (total_original_findings - total_repaired_findings)
                / total_original_findings
            ) * 100,
            2,
        )
        if total_original_findings
        else 0.0
    )

    evidence_coverage = (
        round(
            total_evidenced_findings / total_original_findings * 100,
            2,
        )
        if total_original_findings
        else 0.0
    )

    return {
        "total_evaluations": total_evaluations,

        "repair_outcomes": {
            "improved": outcome_counts["improved"],
            "worsened": outcome_counts["worsened"],
            "changed": outcome_counts["changed"],
            "unchanged": outcome_counts["unchanged"],
            "other": sum(
                count
                for outcome, count in outcome_counts.items()
                if outcome not in {
                    "improved",
                    "worsened",
                    "changed",
                    "unchanged",
                }
            ),
        },

        "finding_summary": {
            "original": total_original_findings,
            "repaired": total_repaired_findings,
            "resolved": total_resolved_findings,
            "remaining": total_remaining_findings,
            "new": total_new_findings,
        },

        "finding_evidence_coverage": {
            "recorded_original_findings": total_original_findings,
            "findings_with_evidence": total_evidenced_findings,
            "findings_without_evidence": max(
                0,
                total_original_findings - total_evidenced_findings,
            ),
            "coverage_percentage": evidence_coverage,
        },

        "average_improvement_percentage": average_improvement,
        "overall_finding_reduction_percentage": overall_reduction,

        "failure_categories": [
            {"category": name, "count": count}
            for name, count in category_counts.most_common()
        ],

        "severity_breakdown": [
            {"severity": name, "count": count}
            for name, count in severity_counts.most_common()
        ],

        "daily_activity": [
            {"date": date, "evaluations": count}
            for date, count in sorted(daily_activity.items())
        ],

        "recent_evaluations": recent_evaluations,

        "data_scope": (
            "Statistics are calculated from saved repair evaluations. "
            "Failure categories and severity counts use recorded finding "
            "evidence. Historical evaluations with missing finding details "
            "are excluded from category and severity counts. Standalone "
            "error analysis requests are not included."
        ),
    }
