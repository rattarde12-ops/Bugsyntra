
import pytest

from backend.services.repair_history_service import (
    save_repair_evaluation,
    get_repair_evaluation,
    list_repair_evaluations,
)


@pytest.fixture
def test_database(tmp_path):
    return tmp_path / "test_repair_history.db"


@pytest.fixture
def sample_result():
    return {
        "status": "evaluated",
        "evaluation": "improved",
        "original_findings_count": 3,
        "repaired_findings_count": 1,
        "resolved_findings_count": 2,
        "improvement_percentage": 66.67,
    }


def test_save_repair_evaluation(test_database, sample_result):
    saved = save_repair_evaluation(
        "def add(): return x",
        "def add(): return 10",
        sample_result,
        db_path=test_database,
    )

    assert saved["id"]
    assert saved["created_at"]
    assert saved["evaluation_result"] == sample_result


def test_retrieve_saved_evaluation(test_database, sample_result):
    saved = save_repair_evaluation(
        "def add(): return x",
        "def add(): return 10",
        sample_result,
        db_path=test_database,
    )

    retrieved = get_repair_evaluation(
        saved["id"],
        db_path=test_database,
    )

    assert retrieved is not None
    assert retrieved["id"] == saved["id"]
    assert retrieved["original_code"] == "def add(): return x"
    assert retrieved["repaired_code"] == "def add(): return 10"
    assert retrieved["evaluation_result"]["evaluation"] == "improved"


def test_unknown_evaluation_returns_none(test_database):
    result = get_repair_evaluation(
        "unknown-id",
        db_path=test_database,
    )

    assert result is None


def test_list_repair_evaluations(test_database, sample_result):
    save_repair_evaluation(
        "original one",
        "repaired one",
        sample_result,
        db_path=test_database,
    )

    save_repair_evaluation(
        "original two",
        "repaired two",
        sample_result,
        db_path=test_database,
    )

    history = list_repair_evaluations(db_path=test_database)

    assert history["total"] == 2
    assert len(history["items"]) == 2
    assert history["items"][0]["evaluation"] == "improved"


def test_history_summary_does_not_expose_source_code(
    test_database,
    sample_result,
):
    save_repair_evaluation(
        "secret original source",
        "secret repaired source",
        sample_result,
        db_path=test_database,
    )

    history = list_repair_evaluations(db_path=test_database)

    item = history["items"][0]

    assert "original_code" not in item
    assert "repaired_code" not in item


def test_history_pagination(test_database, sample_result):
    for number in range(3):
        save_repair_evaluation(
            f"original {number}",
            f"repaired {number}",
            sample_result,
            db_path=test_database,
        )

    first_page = list_repair_evaluations(
        limit=2,
        offset=0,
        db_path=test_database,
    )

    second_page = list_repair_evaluations(
        limit=2,
        offset=2,
        db_path=test_database,
    )

    assert first_page["total"] == 3
    assert len(first_page["items"]) == 2
    assert len(second_page["items"]) == 1


def test_invalid_limit_is_rejected(test_database):
    with pytest.raises(ValueError):
        list_repair_evaluations(
            limit=101,
            db_path=test_database,
        )


def test_invalid_offset_is_rejected(test_database):
    with pytest.raises(ValueError):
        list_repair_evaluations(
            offset=-1,
            db_path=test_database,
        )


def test_empty_original_code_is_rejected(test_database, sample_result):
    with pytest.raises(ValueError):
        save_repair_evaluation(
            "",
            "def add(): return 10",
            sample_result,
            db_path=test_database,
        )
