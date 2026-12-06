
import json
import uuid

from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from backend.core.database import DATABASE_PATH, get_connection, initialize_database


def _get_database_path(db_path: str | Path | None = None) -> Path:
    """Return the configured database path."""
    return Path(db_path) if db_path is not None else DATABASE_PATH


def save_repair_evaluation(
    original_code: str,
    repaired_code: str,
    evaluation_result: dict[str, Any],
    db_path: str | Path | None = None,
) -> dict[str, Any]:
    """Save a repair evaluation and return its history record."""

    if not isinstance(original_code, str) or not original_code.strip():
        raise ValueError("Original code must be a non-empty string.")

    if not isinstance(repaired_code, str) or not repaired_code.strip():
        raise ValueError("Repaired code must be a non-empty string.")

    if not isinstance(evaluation_result, dict):
        raise ValueError("Evaluation result must be a dictionary.")

    database_path = _get_database_path(db_path)
    initialize_database(database_path)

    record_id = str(uuid.uuid4())
    created_at = datetime.now(timezone.utc).isoformat()
    result_json = json.dumps(evaluation_result, ensure_ascii=False)

    with closing(get_connection(database_path)) as connection:
        with connection:
            connection.execute(
                """
                INSERT INTO repair_history (
                    id,
                    created_at,
                    original_code,
                    repaired_code,
                    evaluation_result
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    record_id,
                    created_at,
                    original_code,
                    repaired_code,
                    result_json,
                ),
            )

    return {
        "id": record_id,
        "created_at": created_at,
        "original_code": original_code,
        "repaired_code": repaired_code,
        "evaluation_result": evaluation_result,
    }


def get_repair_evaluation(
    evaluation_id: str,
    db_path: str | Path | None = None,
) -> dict[str, Any] | None:
    """Retrieve one repair evaluation by its unique ID."""

    database_path = _get_database_path(db_path)
    initialize_database(database_path)

    with closing(get_connection(database_path)) as connection:
        row = connection.execute(
            """
            SELECT id, created_at, original_code,
                   repaired_code, evaluation_result
            FROM repair_history
            WHERE id = ?
            """,
            (evaluation_id,),
        ).fetchone()

    if row is None:
        return None

    return {
        "id": row["id"],
        "created_at": row["created_at"],
        "original_code": row["original_code"],
        "repaired_code": row["repaired_code"],
        "evaluation_result": json.loads(row["evaluation_result"]),
    }


def list_repair_evaluations(
    limit: int = 20,
    offset: int = 0,
    db_path: str | Path | None = None,
) -> dict[str, Any]:
    """List repair evaluations, newest first, without returning source code."""

    if not isinstance(limit, int) or isinstance(limit, bool) or not 1 <= limit <= 100:
        raise ValueError("Limit must be an integer between 1 and 100.")

    if not isinstance(offset, int) or isinstance(offset, bool) or offset < 0:
        raise ValueError("Offset must be a non-negative integer.")

    database_path = _get_database_path(db_path)
    initialize_database(database_path)

    with closing(get_connection(database_path)) as connection:
        total = connection.execute(
            "SELECT COUNT(*) FROM repair_history"
        ).fetchone()[0]

        rows = connection.execute(
            """
            SELECT id, created_at, evaluation_result
            FROM repair_history
            ORDER BY created_at DESC, id DESC
            LIMIT ? OFFSET ?
            """,
            (limit, offset),
        ).fetchall()

    items = []

    for row in rows:
        result = json.loads(row["evaluation_result"])

        items.append(
            {
                "id": row["id"],
                "created_at": row["created_at"],
                "evaluation": result.get("evaluation"),
                "original_findings_count": result.get(
                    "original_findings_count"
                ),
                "repaired_findings_count": result.get(
                    "repaired_findings_count"
                ),
                "improvement_percentage": result.get(
                    "improvement_percentage"
                ),
            }
        )

    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "items": items,
    }
