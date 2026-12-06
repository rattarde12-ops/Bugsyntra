
from typing import Any

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from backend.services.failure_dna import analyze_failure
from backend.services.stack_trace_parser import parse_stack_trace
from backend.services.root_cause_engine import analyze_code
from backend.services.fix_suggestion_engine import generate_fix_suggestions
from backend.services.fix_risk_engine import assess_fix_risk
from backend.services.patch_validator import validate_patch
from backend.services.patch_test_runner import run_patch_tests
from backend.services.regression_guardian import run_regression_tests
from backend.services.repair_evaluator import evaluate_repair
from backend.services.repair_history_service import (
    save_repair_evaluation,
    get_repair_evaluation,
    list_repair_evaluations,
)
from backend.services.failure_intelligence_service import (
    get_failure_intelligence,
)


app = FastAPI(
    title="Bugsyntra",
    description="Failure Intelligence and Evidence-Based Code Repair Platform",
    version="0.6.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------- REQUEST MODELS ----------------

class ErrorRequest(BaseModel):
    message: str
    traceback: str | None = None


class CodeAnalysisRequest(BaseModel):
    source_code: str


class FixRiskRequest(BaseModel):
    original_code: str
    proposed_code: str


class PatchValidationRequest(BaseModel):
    source_code: str
    patch: dict[str, Any]
    expected_text: str | None = None


class PatchTestRequest(BaseModel):
    target_file: str
    patch: dict[str, Any]
    expected_text: str | None = None
    test_path: str = "backend/tests"


class RepairEvaluationRequest(BaseModel):
    original_code: str
    repaired_code: str


# ---------------- GENERAL & ANALYSIS APIs ----------------

@app.get("/")
def home():
    return {
        "project": "Bugsyntra",
        "message": "Failure Intelligence Engine is running!",
        "status": "running",
        "version": "0.6.0"
    }


@app.post("/analyze")
def analyze_error(request: ErrorRequest):
    diagnosis = analyze_failure(request.message)

    if request.traceback:
        diagnosis["stack_trace"] = parse_stack_trace(request.traceback)

    return diagnosis


@app.post("/analyze-code")
def analyze_source_code(request: CodeAnalysisRequest):
    return analyze_code(request.source_code)


@app.post("/suggest-fix")
def suggest_fix(request: CodeAnalysisRequest):
    return generate_fix_suggestions(request.source_code)


@app.post("/analyze-full")
def analyze_full(request: CodeAnalysisRequest):
    root_cause = analyze_code(request.source_code)
    fix_suggestions = generate_fix_suggestions(request.source_code)

    return {
        "project": "Bugsyntra",
        "analysis_status": "completed",
        "root_cause_analysis": root_cause,
        "fix_intelligence": fix_suggestions
    }


# ---------------- FIX RISK & VALIDATION APIs ----------------

@app.post("/assess-risk")
def assess_risk(request: FixRiskRequest):
    return assess_fix_risk(
        request.original_code,
        request.proposed_code
    )


@app.post("/validate-patch")
def validate_proposed_patch(request: PatchValidationRequest):
    return validate_patch(
        request.source_code,
        request.patch,
        request.expected_text
    )


@app.post("/test-patch")
def test_proposed_patch(request: PatchTestRequest):
    return run_patch_tests(
        target_file=request.target_file,
        patch=request.patch,
        expected_text=request.expected_text,
        test_path=request.test_path,
    )


# ---------------- REGRESSION TESTING API ----------------

@app.post("/run-tests")
def run_tests():
    return run_regression_tests()


# ---------------- REPAIR EVALUATION API ----------------

@app.post("/evaluate-repair")
def evaluate_code_repair(request: RepairEvaluationRequest):
    evaluation_result = evaluate_repair(
        request.original_code,
        request.repaired_code
    )

    if evaluation_result.get("status") != "evaluated":
        return evaluation_result

    saved_record = save_repair_evaluation(
        original_code=request.original_code,
        repaired_code=request.repaired_code,
        evaluation_result=evaluation_result,
    )

    return {
        **evaluation_result,
        "evaluation_id": saved_record["id"],
        "created_at": saved_record["created_at"],
    }


# ---------------- FAILURE INTELLIGENCE API ----------------

@app.get("/failure-intelligence")
def failure_intelligence():
    return get_failure_intelligence()


# ---------------- REPAIR HISTORY APIs ----------------

@app.get("/repair-history")
def get_repair_history(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    return list_repair_evaluations(
        limit=limit,
        offset=offset,
    )


@app.get("/repair-history/{evaluation_id}")
def get_repair_history_record(evaluation_id: str):
    record = get_repair_evaluation(evaluation_id)

    if record is None:
        raise HTTPException(
            status_code=404,
            detail="Repair evaluation not found",
        )

    return record
