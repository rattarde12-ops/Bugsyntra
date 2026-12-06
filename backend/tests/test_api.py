
import pytest

from fastapi.testclient import TestClient

from backend.main import app
from backend.services import repair_history_service

client = TestClient(app)
@pytest.fixture(autouse=True)
def isolate_repair_history_database(tmp_path, monkeypatch):
    test_db = tmp_path / "api_repair_history.db"

    monkeypatch.setattr(
        repair_history_service,
        "DATABASE_PATH",
        test_db,
    )
def test_home_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["project"] == "Bugsyntra"

def test_analyze_full_endpoint():
    response = client.post(
        "/analyze-full",
        json={
            "source_code": (
                "def calculate(a, b):\n"
                "    result = a / 0\n"
                "    return result"
            )
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["analysis_status"] == "completed"
    assert data["root_cause_analysis"]["total_findings"] == 1
    assert data["fix_intelligence"]["total_suggestions"] == 1

def test_analyze_code_endpoint():
    response = client.post(
        "/analyze-code",
        json={"source_code": "result = 10 / 0"}
    )

    assert response.status_code == 200
    assert response.json()["total_findings"] == 1

def test_suggest_fix_endpoint():
    response = client.post(
        "/suggest-fix",
        json={"source_code": "result = 10 / 0"}
    )

    assert response.status_code == 200
    assert response.json()["total_suggestions"] == 1

def test_assess_risk_endpoint():
    response = client.post(
        "/assess-risk",
        json={
            "original_code": "x = 10",
            "proposed_code": "x = 20"
        }
    )

    assert response.status_code == 200
    assert response.json()["status"] == "assessed"
    assert response.json()["risk_score"] == 5

def test_validate_patch_endpoint():
    response = client.post(
        "/validate-patch",
        json={
            "source_code": (
                "try:\n"
                "    risky_operation()\n"
                "except Exception:\n"
                "    pass"
            ),
            "patch": {
                "start_line": 4,
                "end_line": 4,
                "replacement": "    raise"
            },
            "expected_text": "    pass"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "validated"
    assert data["valid"] is True
    assert "    raise" in data["proposed_source_code"]
    assert data["approval_required"] is True

def test_validate_patch_rejects_stale_source():
    response = client.post(
        "/validate-patch",
        json={
            "source_code": "x = 20",
            "patch": {
                "start_line": 1,
                "end_line": 1,
                "replacement": "x = 30"
            },
            "expected_text": "x = 10"
        }
    )

    assert response.status_code == 200
    assert response.json()["status"] == "stale_patch"
    assert response.json()["valid"] is False

# Repair evaluation API integration tests

def test_evaluate_repair_endpoint_detects_improvement():
    response = client.post(
        "/evaluate-repair",
        json={
            "original_code": (
                "def calculate(x):\n"
                "    return x / 0"
            ),
            "repaired_code": (
                "def calculate(x):\n"
                "    return x / 1"
            )
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "evaluated"
    assert data["evaluation"] == "improved"
    assert data["resolved_findings_count"] == 1
    assert data["new_findings_count"] == 0

def test_evaluate_repair_endpoint_detects_unchanged_code():
    code = (
        "def calculate(x):\n"
        "    return x / 0"
    )

    response = client.post(
        "/evaluate-repair",
        json={
            "original_code": code,
            "repaired_code": code
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "evaluated"
    assert data["evaluation"] == "unchanged"
    assert data["remaining_findings_count"] == 1

def test_evaluate_repair_endpoint_handles_invalid_repaired_code():
    response = client.post(
        "/evaluate-repair",
        json={
            "original_code": "x = 10",
            "repaired_code": "def calculate(:"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "repaired_analysis_failed"

def test_evaluate_repair_endpoint_rejects_missing_fields():
    response = client.post(
        "/evaluate-repair",
        json={
            "original_code": "x = 10"
        }
    )

    assert response.status_code == 422

def test_evaluate_repair_creates_history_record():
    response = client.post(
        "/evaluate-repair",
        json={
            "original_code": "def add():\n    return x",
            "repaired_code": "def add():\n    return 10",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "evaluated"
    assert data["evaluation_id"]
    assert data["created_at"]

def test_repair_history_lists_saved_evaluations():
    evaluation = client.post(
        "/evaluate-repair",
        json={
            "original_code": "def add():\n    return x",
            "repaired_code": "def add():\n    return 10",
        },
    )

    evaluation_id = evaluation.json()["evaluation_id"]

    response = client.get("/repair-history")

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 1
    assert len(data["items"]) == 1
    assert data["items"][0]["id"] == evaluation_id
    assert data["items"][0]["evaluation"] == "improved"

def test_repair_history_retrieves_individual_record():
    evaluation = client.post(
        "/evaluate-repair",
        json={
            "original_code": "def add():\n    return x",
            "repaired_code": "def add():\n    return 10",
        },
    )

    evaluation_id = evaluation.json()["evaluation_id"]

    response = client.get(
        f"/repair-history/{evaluation_id}"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == evaluation_id
    assert data["original_code"] == "def add():\n    return x"
    assert data["repaired_code"] == "def add():\n    return 10"
    assert data["evaluation_result"]["evaluation"] == "improved"

def test_repair_history_returns_404_for_unknown_id():
    response = client.get(
        "/repair-history/unknown-evaluation-id"
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Repair evaluation not found"