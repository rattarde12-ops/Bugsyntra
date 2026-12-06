import { useState } from "react";
import {
  Bug, Code2, ShieldCheck, Activity, Search,
  AlertTriangle, CheckCircle2, Terminal, Zap,
  FileCode2, ChevronRight, LoaderCircle,
  History, RefreshCw, ArrowLeft, Clock3,
  ShieldAlert, Gauge, GitCompareArrows
} from "lucide-react";
import "./index.css";

const API_URL = "http://127.0.0.1:8000";

function App() {
  // ---------- STATE ----------
  const [code, setCode] = useState(
`def calculate(a, b):
    result = a / 0
    return result`
  );

  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const [view, setView] = useState("analysis");

  // History
  const [history, setHistory] = useState([]);
  const [historyLoading, setHistoryLoading] = useState(false);
  const [historyError, setHistoryError] = useState("");
  const [selectedEvaluation, setSelectedEvaluation] = useState(null);
  const [detailLoading, setDetailLoading] = useState(false);

  // Failure intelligence
  const [intelligence, setIntelligence] = useState(null);
  const [intelligenceLoading, setIntelligenceLoading] = useState(false);
  const [intelligenceError, setIntelligenceError] = useState("");

  // Patch testing
  const [patchTarget, setPatchTarget] = useState("backend/services/patch_validator.py");
  const [patchStartLine, setPatchStartLine] = useState("2");
  const [patchEndLine, setPatchEndLine] = useState("2");
  const [patchReplacement, setPatchReplacement] = useState("import ast");
  const [patchExpectedText, setPatchExpectedText] = useState("import ast");
  const [patchTestResult, setPatchTestResult] = useState(null);
  const [patchTestLoading, setPatchTestLoading] = useState(false);
  const [patchTestError, setPatchTestError] = useState("");

  // Fix risk
  const [originalRiskCode, setOriginalRiskCode] = useState(
`def calculate(a, b):
    result = a / 0
    return result`
  );

  const [proposedRiskCode, setProposedRiskCode] = useState(
`def calculate(a, b):
    if b == 0:
        raise ValueError("Cannot divide by zero")
    result = a / b
    return result`
  );

  const [riskResult, setRiskResult] = useState(null);
  const [riskLoading, setRiskLoading] = useState(false);
  const [riskError, setRiskError] = useState("");

  // Fix validation
  const [validationResult, setValidationResult] = useState(null);
  const [validationLoading, setValidationLoading] = useState(false);
  const [validationError, setValidationError] = useState("");

  // ---------- CODE ANALYSIS ----------
  async function analyzeCode() {
    setLoading(true);
    setError("");
    setResult(null);

    try {
      const response = await fetch(`${API_URL}/analyze-full`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ source_code: code })
      });

      if (!response.ok) {
        throw new Error("Analysis request failed. Check your backend.");
      }

      const data = await response.json();
      setResult(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  // ---------- REPAIR HISTORY ----------
  async function loadHistory() {
    setHistoryLoading(true);
    setHistoryError("");
    setSelectedEvaluation(null);

    try {
      const response = await fetch(
        `${API_URL}/repair-history?limit=20&offset=0`
      );

      if (!response.ok) {
        throw new Error("Could not load repair history.");
      }

      const data = await response.json();
      setHistory(data.items || []);
    } catch (err) {
      setHistoryError(err.message);
    } finally {
      setHistoryLoading(false);
    }
  }

  async function openHistory() {
    setView("history");
    await loadHistory();
  }

  async function openEvaluation(evaluationId) {
    setDetailLoading(true);
    setHistoryError("");
    setSelectedEvaluation(null);

    try {
      const response = await fetch(
        `${API_URL}/repair-history/${evaluationId}`
      );

      if (!response.ok) {
        throw new Error("Could not load this evaluation.");
      }

      const data = await response.json();
      setSelectedEvaluation(data);
    } catch (err) {
      setHistoryError(err.message);
    } finally {
      setDetailLoading(false);
    }
  }

  // ---------- FAILURE INTELLIGENCE ----------
  async function openFailureIntelligence() {
    setView("intelligence");
    setIntelligenceLoading(true);
    setIntelligenceError("");

    try {
      const response = await fetch(`${API_URL}/failure-intelligence`);

      if (!response.ok) {
        throw new Error("Could not load Failure Intelligence data.");
      }

      const data = await response.json();
      setIntelligence(data);
    } catch (err) {
      setIntelligenceError(err.message);
    } finally {
      setIntelligenceLoading(false);
    }
  }

  // ---------- FIX RISK ----------
  async function assessRisk() {
    setRiskLoading(true);
    setRiskError("");
    setRiskResult(null);

    if (!originalRiskCode.trim() || !proposedRiskCode.trim()) {
      setRiskError("Please provide both original and proposed code.");
      setRiskLoading(false);
      return;
    }

    try {
      const response = await fetch(`${API_URL}/assess-risk`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          original_code: originalRiskCode,
          proposed_code: proposedRiskCode
        })
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Fix risk assessment request failed."
        );
      }

      setRiskResult(data);
    } catch (err) {
      setRiskError(err.message);
    } finally {
      setRiskLoading(false);
    }
  }

  function openFixRisk() {
    setView("risk");
    setRiskError("");
  }

  // ---------- FIX VALIDATION ----------
  async function runFixValidation() {
    setValidationLoading(true);
    setValidationError("");
    setValidationResult(null);

    try {
      const response = await fetch(`${API_URL}/run-tests`, {
        method: "POST"
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Regression test request failed."
        );
      }

      setValidationResult(data);
    } catch (err) {
      setValidationError(err.message);
    } finally {
      setValidationLoading(false);
    }
  }

  function openFixValidation() {
    setView("validation");
    setValidationError("");
  }

  // ---------- PATCH TESTING ----------
  async function runPatchTesting() {
    setPatchTestLoading(true);
    setPatchTestError("");
    setPatchTestResult(null);

    const startLine = Number(patchStartLine);
    const endLine = Number(patchEndLine);

    if (
      !patchTarget.trim() ||
      !Number.isInteger(startLine) ||
      !Number.isInteger(endLine) ||
      startLine < 1 ||
      endLine < startLine ||
      !patchReplacement.trim()
    ) {
      setPatchTestError(
        "Enter a valid target file, line range, and replacement."
      );
      setPatchTestLoading(false);
      return;
    }

    try {
      const response = await fetch(`${API_URL}/test-patch`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          target_file: patchTarget,
          patch: {
            start_line: startLine,
            end_line: endLine,
            replacement: patchReplacement
          },
          expected_text: patchExpectedText || null,
          test_path: "backend/tests"
        })
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Patch testing request failed."
        );
      }

      setPatchTestResult(data);

      if (
        data.status === "invalid_input" ||
        data.status === "patch_rejected"
      ) {
        setPatchTestError(
          data.message ||
          data.validation?.message ||
          "The patch was rejected."
        );
      }
    } catch (err) {
      setPatchTestError(err.message);
    } finally {
      setPatchTestLoading(false);
    }
  }

  // ---------- HELPERS ----------
  function formatDate(dateString) {
    if (!dateString) return "Date unavailable";

    const date = new Date(dateString);

    if (Number.isNaN(date.getTime())) {
      return "Date unavailable";
    }

    return date.toLocaleString();
  }

  const findings = result?.root_cause_analysis?.findings || [];
  const suggestions = result?.fix_intelligence?.suggestions || [];

  const evaluationResult = selectedEvaluation?.evaluation_result;
  const evaluationLabel = evaluationResult?.evaluation || "unknown";

  const outcomes = intelligence?.repair_outcomes || {};
  const findingSummary = intelligence?.finding_summary || {};
  const evidenceCoverage = intelligence?.finding_evidence_coverage || {};

  const riskLevel = riskResult?.risk_level || "unknown";
  const riskScore = Number(riskResult?.risk_score ?? 0);

  const riskReasons = Array.isArray(riskResult?.reasons)
    ? riskResult.reasons
    : [];

  const viewTitles = {
    analysis: "Code Analysis",
    history: "Repair History",
    intelligence: "Failure Intelligence",
    risk: "Fix Risk",
    validation: "Fix Validation",
    "patch-testing": "Patch Testing"
  };

  const viewHeadings = {
    analysis: "Code Analysis",
    history: "Repair History",
    intelligence: "Failure Intelligence",
    risk: "Fix Risk Assessment",
    validation: "Fix Validation",
    "patch-testing": "Patch Testing"
  };

  const viewDescriptions = {
    analysis: "Understand failures. Find root causes. Build reliable code.",
    history: "Review previous code repair evaluations and their evidence.",
    intelligence: "Explore repair patterns, failure trends and engineering quality.",
    risk: "Evaluate potential risks before accepting a proposed code change.",
    validation: "Run regression tests and inspect the results of your test suite.",
    "patch-testing": "Compare baseline and patched test runs in an isolated Docker workspace."
  };

  // ---------- RENDER ----------
  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">
            <Bug size={23} />
          </div>

          <div>
            <h2>bugsyntra</h2>
            <span>DEVELOPER INTELLIGENCE</span>
          </div>
        </div>

        <div className="nav-label">WORKSPACE</div>

        <button
          className={`nav-item ${view === "analysis" ? "active" : ""}`}
          onClick={() => setView("analysis")}
        >
          <Code2 size={18} />
          Code Analysis
        </button>

        <button
          className={`nav-item ${view === "history" ? "active" : ""}`}
          onClick={openHistory}
        >
          <History size={18} />
          Repair History
        </button>

        <button
          className={`nav-item ${view === "intelligence" ? "active" : ""}`}
          onClick={openFailureIntelligence}
        >
          <Activity size={18} />
          Failure Intelligence
        </button>

        <button
          className={`nav-item ${view === "risk" ? "active" : ""}`}
          onClick={openFixRisk}
        >
          <ShieldAlert size={18} />
          Fix Risk
        </button>

        <button
          className={`nav-item ${view === "validation" ? "active" : ""}`}
          onClick={openFixValidation}
        >
          <CheckCircle2 size={18} />
          Fix Validation
        </button>

        <button
          className={`nav-item ${view === "patch-testing" ? "active" : ""}`}
          onClick={() => {
            setView("patch-testing");
            setPatchTestError("");
          }}
        >
          <GitCompareArrows size={18} />
          Patch Testing
        </button>

        <div className="sidebar-bottom">
          <div className="status-dot" />
          <span>Backend connection</span>
          <strong>API</strong>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div>
            <div className="breadcrumb">
              Workspace <ChevronRight size={14} />
              {viewTitles[view] || "Code Analysis"}
            </div>

            <h1>{viewHeadings[view] || "Code Analysis"}</h1>

            <p>{viewDescriptions[view] || viewDescriptions.analysis}</p>
          </div>

          <div className="version">VERSION 0.5.0</div>
        </header>

        {/* CODE ANALYSIS */}

        {view === "analysis" && (
          <>
            <section className="metrics">
              <div className="metric-card">
                <div className="metric-icon purple">
                  <Code2 size={19} />
                </div>
                <span>Analysis engine</span>
                <strong>Ready</strong>
                <small>Static Python analysis</small>
              </div>

              <div className="metric-card">
                <div className="metric-icon orange">
                  <AlertTriangle size={19} />
                </div>
                <span>Issues detected</span>
                <strong>{result ? findings.length : "—"}</strong>
                <small>Current analysis</small>
              </div>

              <div className="metric-card">
                <div className="metric-icon green">
                  <Zap size={19} />
                </div>
                <span>Fix suggestions</span>
                <strong>{result ? suggestions.length : "—"}</strong>
                <small>Actionable guidance</small>
              </div>
            </section>

            <section className="workspace">
              <div className="section-heading">
                <div>
                  <h2>
                    <FileCode2 size={19} />
                    Source Code
                  </h2>
                  <p>
                    Paste your Python code to inspect potential failures.
                  </p>
                </div>
                <span className="language-tag">PYTHON</span>
              </div>

              <div className="editor">
                <div className="editor-top">
                  <div className="window-dots">
                    <i />
                    <i />
                    <i />
                  </div>
                  <span>main.py</span>
                  <span className="editor-mode">SOURCE EDITOR</span>
                </div>

                <textarea
                  value={code}
                  onChange={(e) => setCode(e.target.value)}
                  spellCheck="false"
                  aria-label="Python source code"
                />
              </div>

              <div className="editor-actions">
                <span>
                  <Terminal size={15} />
                  Python AST analysis
                </span>

                <button
                  onClick={analyzeCode}
                  disabled={loading || !code.trim()}
                >
                  {loading
                    ? <LoaderCircle className="spin" size={17} />
                    : <Search size={17} />}
                  {loading ? "Analyzing..." : "Analyze Code"}
                </button>
              </div>

              {error && (
                <div className="error-box">
                  <AlertTriangle size={18} />
                  {error}
                </div>
              )}

              {result && (
                <section className="results">
                  <div className="results-title">
                    <div>
                      <h2>
                        <Activity size={20} />
                        Analysis Results
                      </h2>
                      <p>Analysis completed successfully</p>
                    </div>

                    <span className="success-tag">
                      <CheckCircle2 size={15} />
                      COMPLETED
                    </span>
                  </div>

                  <h3 className="result-heading">
                    Root Cause Evidence
                  </h3>

                  {findings.length === 0 ? (
                    <div className="empty-result">
                      No supported issues detected by the current analysis rules.
                    </div>
                  ) : (
                    findings.map((item, index) => (
                      <div className="finding-card" key={index}>
                        <div className="finding-top">
                          <strong>
                            <AlertTriangle size={17} />
                            {item.issue}
                          </strong>
                          <span className="severity">
                            {item.severity}
                          </span>
                        </div>

                        <p>{item.evidence}</p>
                        <small>Detected at line {item.line}</small>
                      </div>
                    ))
                  )}

                  <h3 className="result-heading">Fix Intelligence</h3>

                  {suggestions.length === 0 ? (
                    <div className="empty-result">
                      No fix suggestions available for this input.
                    </div>
                  ) : (
                    suggestions.map((item, index) => (
                      <div className="suggestion-card" key={index}>
                        <strong>
                          <Zap size={17} />
                          {item.issue}
                        </strong>
                        <p>{item.suggestion}</p>
                        <pre>{item.example}</pre>
                        <small>Suggested for line {item.line}</small>
                      </div>
                    ))
                  )}
                </section>
              )}
            </section>
          </>
        )}

        {/* REPAIR HISTORY */}

        {view === "history" && (
          <section className="workspace history-workspace">
            <div className="history-heading">
              <div>
                <h2>
                  <History size={19} />
                  Saved Evaluations
                </h2>
                <p>Your previously evaluated code repairs.</p>
              </div>

              <button
                className="refresh-button"
                onClick={loadHistory}
                disabled={historyLoading}
              >
                {historyLoading
                  ? <LoaderCircle className="spin" size={16} />
                  : <RefreshCw size={16} />}
                Refresh
              </button>
            </div>

            {historyError && (
              <div className="error-box">
                <AlertTriangle size={18} />
                {historyError}
              </div>
            )}

            {historyLoading && (
              <div className="history-message">
                <LoaderCircle className="spin" size={22} />
                Loading repair history...
              </div>
            )}

            {!historyLoading && !historyError && history.length === 0 && (
              <div className="history-empty">
                <History size={32} />
                <h3>No repair evaluations yet</h3>
                <p>
                  Evaluate a code repair to start building your history.
                </p>
                <button onClick={() => setView("analysis")}>
                  <ArrowLeft size={16} />
                  Back to Code Analysis
                </button>
              </div>
            )}

            {!historyLoading && history.length > 0 && !selectedEvaluation && (
              <div className="history-list">
                <div className="history-count">
                  {history.length} recent evaluation(s)
                </div>

                {history.map((item) => (
                  <button
                    className="history-card"
                    key={item.id}
                    onClick={() => openEvaluation(item.id)}
                  >
                    <div className="history-card-main">
                      <div className="history-card-icon">
                        <FileCode2 size={19} />
                      </div>

                      <div className="history-card-info">
                        <strong>Repair evaluation</strong>
                        <span>
                          <Clock3 size={13} />
                          {formatDate(item.created_at)}
                        </span>
                        <small>
                          {item.original_findings_count ?? "—"} original findings
                          {" · "}
                          {item.repaired_findings_count ?? "—"} remaining findings
                        </small>
                      </div>
                    </div>

                    <div className="history-card-right">
                      <span
                        className={`evaluation-status ${item.evaluation || "unknown"}`}
                      >
                        {item.evaluation || "Unknown"}
                      </span>
                      <ChevronRight size={18} />
                    </div>
                  </button>
                ))}
              </div>
            )}

            {detailLoading && (
              <div className="history-message">
                <LoaderCircle className="spin" size={22} />
                Loading evaluation details...
              </div>
            )}

            {selectedEvaluation && (
              <div className="evaluation-detail">
                <button
                  className="back-button"
                  onClick={() => setSelectedEvaluation(null)}
                >
                  <ArrowLeft size={16} />
                  Back to history
                </button>

                <div className="detail-title">
                  <div>
                    <h2>Evaluation Details</h2>
                    <p>
                      <Clock3 size={13} />
                      {formatDate(selectedEvaluation.created_at)}
                    </p>
                  </div>

                  <span className={`evaluation-status ${evaluationLabel}`}>
                    {evaluationLabel}
                  </span>
                </div>

                <div className="detail-metrics">
                  <div>
                    <span>Original findings</span>
                    <strong>
                      {evaluationResult?.original_findings_count ?? "—"}
                    </strong>
                  </div>

                  <div>
                    <span>Remaining findings</span>
                    <strong>
                      {evaluationResult?.remaining_findings_count ?? "—"}
                    </strong>
                  </div>

                  <div>
                    <span>New findings</span>
                    <strong>
                      {evaluationResult?.new_findings_count ?? "—"}
                    </strong>
                  </div>

                  <div>
                    <span>Finding reduction</span>
                    <strong>
                      {evaluationResult?.improvement_percentage ?? "—"}%
                    </strong>
                  </div>
                </div>

                <h3 className="result-heading">Original Code</h3>
                <pre className="code-preview">
                  {selectedEvaluation.original_code}
                </pre>

                <h3 className="result-heading">Repaired Code</h3>
                <pre className="code-preview">
                  {selectedEvaluation.repaired_code}
                </pre>

                <h3 className="result-heading">Resolved Findings</h3>

                {(evaluationResult?.resolved_findings || []).length === 0 ? (
                  <div className="empty-result">
                    No resolved findings recorded.
                  </div>
                ) : (
                  evaluationResult.resolved_findings.map((item, index) => (
                    <div className="finding-card" key={index}>
                      <strong>{item.issue}</strong>
                      <p>{item.evidence}</p>
                      <small>
                        Line {item.line} · {item.severity}
                      </small>
                    </div>
                  ))
                )}

                <h3 className="result-heading">Remaining Findings</h3>

                {(evaluationResult?.remaining_findings || []).length === 0 ? (
                  <div className="empty-result">
                    No remaining findings recorded.
                  </div>
                ) : (
                  evaluationResult.remaining_findings.map((item, index) => (
                    <div className="finding-card" key={index}>
                      <strong>{item.issue}</strong>
                      <p>{item.evidence}</p>
                      <small>
                        Line {item.line} · {item.severity}
                      </small>
                    </div>
                  ))
                )}

                <div className="evaluation-note">
                  <ShieldCheck size={17} />
                  {evaluationResult?.note ||
                    "This evaluation compares static-analysis findings. It does not establish runtime correctness."}
                </div>
              </div>
            )}
          </section>
        )}

        {/* FAILURE INTELLIGENCE */}

        {view === "intelligence" && (
          <section className="intelligence-dashboard">
            <div className="intelligence-heading">
              <div>
                <h2>
                  <Activity size={20} />
                  Engineering Overview
                </h2>
                <p>Insights calculated from saved repair evaluations.</p>
              </div>

              <button
                className="refresh-button"
                onClick={openFailureIntelligence}
                disabled={intelligenceLoading}
              >
                {intelligenceLoading
                  ? <LoaderCircle className="spin" size={16} />
                  : <RefreshCw size={16} />}
                Refresh data
              </button>
            </div>

            {intelligenceLoading && (
              <div className="history-message">
                <LoaderCircle className="spin" size={24} />
                Loading Failure Intelligence...
              </div>
            )}

            {intelligenceError && (
              <div className="error-box">
                <AlertTriangle size={18} />
                {intelligenceError}
                <button onClick={openFailureIntelligence}>
                  Retry
                </button>
              </div>
            )}

            {!intelligenceLoading && intelligence && (
              <>
                <div className="intelligence-metrics">
                  <div className="intelligence-card">
                    <span>Total evaluations</span>
                    <strong>{intelligence.total_evaluations}</strong>
                    <small>Saved repair evaluations</small>
                  </div>

                  <div className="intelligence-card">
                    <span>Improved repairs</span>
                    <strong className="positive">
                      {outcomes.improved ?? 0}
                    </strong>
                    <small>{outcomes.worsened ?? 0} worsened</small>
                  </div>

                  <div className="intelligence-card">
                    <span>Finding reduction</span>
                    <strong>
                      {intelligence.overall_finding_reduction_percentage ?? 0}%
                    </strong>
                    <small>Overall reduction in findings</small>
                  </div>

                  <div className="intelligence-card">
                    <span>Evidence coverage</span>
                    <strong>
                      {evidenceCoverage.coverage_percentage ?? 0}%
                    </strong>
                    <small>Original findings with evidence</small>
                  </div>
                </div>

                <div className="intelligence-grid">
                  <div className="intelligence-panel">
                    <h3>Repair Outcomes</h3>
                    <p className="panel-description">
                      Distribution of evaluated code repairs.
                    </p>

                    {Object.entries(outcomes).map(([status, count]) => {
                      const total = Math.max(
                        intelligence.total_evaluations || 0,
                        1
                      );
                      const percentage = (count / total) * 100;

                      return (
                        <div className="bar-item" key={status}>
                          <div className="bar-label">
                            <span>{status}</span>
                            <strong>{count}</strong>
                          </div>

                          <div className="bar-track">
                            <div
                              className={`bar-fill outcome-${status}`}
                              style={{ width: `${percentage}%` }}
                            />
                          </div>
                        </div>
                      );
                    })}
                  </div>

                  <div className="intelligence-panel">
                    <h3>Finding Summary</h3>
                    <p className="panel-description">
                      Comparison of original and repaired findings.
                    </p>

                    {[
                      ["Original findings", findingSummary.original],
                      ["Repaired findings", findingSummary.repaired],
                      ["Resolved findings", findingSummary.resolved],
                      ["Remaining findings", findingSummary.remaining],
                      ["New findings", findingSummary.new]
                    ].map(([label, count]) => (
                      <div className="summary-row" key={label}>
                        <span>{label}</span>
                        <strong>{count ?? 0}</strong>
                      </div>
                    ))}
                  </div>

                  <div className="intelligence-panel">
                    <h3>Failure Categories</h3>
                    <p className="panel-description">
                      Categories found in recorded finding evidence.
                    </p>

                    {(intelligence.failure_categories || []).length === 0 ? (
                      <div className="empty-result">
                        No category evidence available.
                      </div>
                    ) : (
                      intelligence.failure_categories.map((item) => {
                        const maxCount = Math.max(
                          ...intelligence.failure_categories.map(
                            (entry) => entry.count
                          ),
                          1
                        );

                        return (
                          <div className="bar-item" key={item.category}>
                            <div className="bar-label">
                              <span>{item.category}</span>
                              <strong>{item.count}</strong>
                            </div>

                            <div className="bar-track">
                              <div
                                className="bar-fill category-fill"
                                style={{
                                  width: `${(item.count / maxCount) * 100}%`
                                }}
                              />
                            </div>
                          </div>
                        );
                      })
                    )}
                  </div>

                  <div className="intelligence-panel">
                    <h3>Severity Breakdown</h3>
                    <p className="panel-description">
                      Recorded finding severity levels.
                    </p>

                    {(intelligence.severity_breakdown || []).length === 0 ? (
                      <div className="empty-result">
                        No severity evidence available.
                      </div>
                    ) : (
                      intelligence.severity_breakdown.map((item) => (
                        <div className="summary-row" key={item.severity}>
                          <span className={`severity-label ${item.severity}`}>
                            {item.severity}
                          </span>
                          <strong>{item.count}</strong>
                        </div>
                      ))
                    )}
                  </div>

                  <div className="intelligence-panel">
                    <h3>Daily Activity</h3>
                    <p className="panel-description">
                      Saved evaluations by date.
                    </p>

                    {(intelligence.daily_activity || []).length === 0 ? (
                      <div className="empty-result">
                        No activity recorded yet.
                      </div>
                    ) : (
                      intelligence.daily_activity.map((item) => (
                        <div className="summary-row" key={item.date}>
                          <span>{item.date}</span>
                          <strong>{item.evaluations} evaluations</strong>
                        </div>
                      ))
                    )}
                  </div>

                  <div className="intelligence-panel">
                    <h3>Evidence Quality</h3>
                    <p className="panel-description">
                      Availability of historical finding evidence.
                    </p>

                    <div className="evidence-percentage">
                      {evidenceCoverage.coverage_percentage ?? 0}%
                    </div>

                    <div className="bar-track evidence-track">
                      <div
                        className="bar-fill evidence-fill"
                        style={{
                          width: `${Math.min(
                            evidenceCoverage.coverage_percentage ?? 0,
                            100
                          )}%`
                        }}
                      />
                    </div>

                    <div className="summary-row">
                      <span>Findings with evidence</span>
                      <strong>
                        {evidenceCoverage.findings_with_evidence ?? 0}
                      </strong>
                    </div>

                    <div className="summary-row">
                      <span>Findings without evidence</span>
                      <strong>
                        {evidenceCoverage.findings_without_evidence ?? 0}
                      </strong>
                    </div>
                  </div>
                </div>

                <div className="intelligence-panel recent-panel">
                  <h3>Recent Evaluations</h3>
                  <p className="panel-description">
                    Latest saved repair evaluations.
                  </p>

                  {(intelligence.recent_evaluations || []).length === 0 ? (
                    <div className="empty-result">
                      No saved evaluations available.
                    </div>
                  ) : (
                    intelligence.recent_evaluations.map((item) => (
                      <button
                        className="recent-evaluation"
                        key={item.id}
                        onClick={() => {
                          setView("history");
                          openEvaluation(item.id);
                        }}
                        type="button"
                      >
                        <div>
                          <strong>Repair evaluation</strong>
                          <small>{formatDate(item.created_at)}</small>
                          <small>
                            {item.original_findings_count} original findings
                            {" · "}
                            {item.repaired_findings_count} remaining findings
                          </small>
                        </div>

                        <div className="recent-evaluation-right">
                          <span
                            className={`evaluation-status ${item.evaluation}`}
                          >
                            {item.evaluation}
                          </span>
                          <strong>{item.improvement_percentage}%</strong>
                        </div>
                      </button>
                    ))
                  )}
                </div>

                <div className="data-scope-note">
                  <ShieldCheck size={18} />

                  <div>
                    <strong>Data scope and limitations</strong>
                    <p>{intelligence.data_scope}</p>
                    <p>
                      Average improvement across evaluations:{" "}
                      {intelligence.average_improvement_percentage ?? 0}%.
                      This measures static-analysis finding reduction, not
                      runtime correctness.
                    </p>
                  </div>
                </div>
              </>
            )}
          </section>
        )}

        {/* FIX RISK */}

        {view === "risk" && (
          <section className="workspace risk-workspace">
            <div className="risk-heading">
              <div>
                <h2>
                  <ShieldAlert size={20} />
                  Code Change Risk Assessment
                </h2>
                <p>
                  Compare original and proposed code to estimate structural
                  change risk.
                </p>
              </div>
              <span className="language-tag">PYTHON</span>
            </div>

            <div className="risk-editor-grid">
              <div className="risk-editor-column">
                <div className="risk-editor-title">
                  <span>
                    <FileCode2 size={17} />
                    Original Code
                  </span>
                  <small>BEFORE</small>
                </div>

                <div className="editor risk-editor">
                  <div className="editor-top">
                    <div className="window-dots">
                      <i />
                      <i />
                      <i />
                    </div>
                    <span>original.py</span>
                  </div>

                  <textarea
                    value={originalRiskCode}
                    onChange={(e) => setOriginalRiskCode(e.target.value)}
                    spellCheck="false"
                    aria-label="Original Python code"
                  />
                </div>
              </div>

              <div className="risk-editor-column">
                <div className="risk-editor-title">
                  <span>
                    <GitCompareArrows size={17} />
                    Proposed Code
                  </span>
                  <small>AFTER</small>
                </div>

                <div className="editor risk-editor">
                  <div className="editor-top">
                    <div className="window-dots">
                      <i />
                      <i />
                      <i />
                    </div>
                    <span>proposed.py</span>
                  </div>

                  <textarea
                    value={proposedRiskCode}
                    onChange={(e) => setProposedRiskCode(e.target.value)}
                    spellCheck="false"
                    aria-label="Proposed Python code"
                  />
                </div>
              </div>
            </div>

            <div className="editor-actions risk-actions">
              <span>
                <Gauge size={16} />
                Static change-risk analysis
              </span>

              <button
                onClick={assessRisk}
                disabled={
                  riskLoading ||
                  !originalRiskCode.trim() ||
                  !proposedRiskCode.trim()
                }
              >
                {riskLoading
                  ? <LoaderCircle className="spin" size={17} />
                  : <ShieldCheck size={17} />}
                {riskLoading ? "Assessing Risk..." : "Assess Fix Risk"}
              </button>
            </div>

            {riskError && (
              <div className="error-box">
                <AlertTriangle size={18} />
                {riskError}
              </div>
            )}

            {riskResult && riskResult.status === "assessed" && (
              <div className="risk-results">
                <div className="risk-results-heading">
                  <div>
                    <h3>
                      <Activity size={19} />
                      Risk Assessment Results
                    </h3>
                    <p>
                      Assessment based on static source and AST comparisons.
                    </p>
                  </div>

                  <span className={`risk-badge ${riskLevel}`}>
                    {riskLevel.toUpperCase()} RISK
                  </span>
                </div>

                <div className="risk-score-panel">
                  <div className="risk-score-main">
                    <span>Risk score</span>
                    <strong>{riskScore}<small>/100</small></strong>
                    <p>
                      {riskLevel === "low"
                        ? "The heuristic assessment detected relatively limited structural risk."
                        : riskLevel === "medium"
                        ? "The proposed change has moderate structural risk and should be reviewed."
                        : "The proposed change has substantial structural risk and requires careful review."}
                    </p>
                  </div>

                  <div className="risk-score-meter">
                    <div className="risk-meter-track">
                      <div
                        className={`risk-meter-fill ${riskLevel}`}
                        style={{
                          width: `${Math.min(Math.max(riskScore, 0), 100)}%`
                        }}
                      />
                    </div>

                    <div className="risk-meter-labels">
                      <span>Low</span>
                      <span>Medium</span>
                      <span>High</span>
                    </div>
                  </div>
                </div>

                <div className="risk-stats">
                  <div className="risk-stat-card">
                    <span>Risk classification</span>
                    <strong className={`risk-text ${riskLevel}`}>
                      {riskLevel.toUpperCase()}
                    </strong>
                  </div>

                  <div className="risk-stat-card">
                    <span>Changed lines</span>
                    <strong>{riskResult.changed_lines ?? 0}</strong>
                  </div>

                  <div className="risk-stat-card">
                    <span>Human review</span>
                    <strong>
                      {riskResult.human_review_recommended
                        ? "Recommended"
                        : "Not flagged"}
                    </strong>
                  </div>
                </div>

                <div className="risk-reasons-panel">
                  <h3>
                    <AlertTriangle size={18} />
                    Risk Factors
                  </h3>

                  {riskReasons.length === 0 ? (
                    <div className="empty-result">
                      No specific risk factors were returned by the assessment.
                    </div>
                  ) : (
                    <ul className="risk-reasons-list">
                      {riskReasons.map((reason, index) => (
                        <li key={index}>{reason}</li>
                      ))}
                    </ul>
                  )}
                </div>

                {riskResult.human_review_recommended && (
                  <div className="risk-review-warning">
                    <ShieldAlert size={19} />
                    <div>
                      <strong>Human review recommended</strong>
                      <p>
                        Review the proposed change carefully and run relevant
                        tests before accepting it.
                      </p>
                    </div>
                  </div>
                )}

                <div className="risk-disclaimer">
                  <ShieldCheck size={18} />
                  <div>
                    <strong>Assessment limitations</strong>
                    <p>
                      This score is a heuristic estimate based on source-line
                      changes, AST structure and selected code constructs.
                      It is not a security audit, runtime verification,
                      correctness proof or guarantee that a proposed fix is
                      safe. Always review changes and run tests.
                    </p>
                  </div>
                </div>
              </div>
            )}

            {riskResult && riskResult.status !== "assessed" && (
              <div className="risk-invalid-result">
                <AlertTriangle size={18} />
                The assessment could not evaluate the supplied code.
                Check both code samples for syntax errors and try again.
              </div>
            )}
          </section>
        )}

        {/* FIX VALIDATION */}

        {view === "validation" && (
          <section className="workspace validation-workspace">
            <div className="validation-heading">
              <div>
                <h2>
                  <CheckCircle2 size={20} />
                  Regression Test Validation
                </h2>
                <p>
                  Execute the existing project test suite and inspect
                  its results.
                </p>
              </div>

              <span className="language-tag">PYTEST</span>
            </div>

            <div className="validation-intro">
              <div className="validation-intro-icon">
                <ShieldCheck size={24} />
              </div>
              <div>
                <strong>Regression Guardian</strong>
                <p>
                  Run automated tests to identify failures and
                  potential regressions in the Bugsyntra project.
                </p>
              </div>
            </div>

            <div className="validation-actions">
              <span>
                <Terminal size={16} />
                Test path: backend/tests
              </span>

              <button
                onClick={runFixValidation}
                disabled={validationLoading}
              >
                {validationLoading
                  ? <LoaderCircle className="spin" size={17} />
                  : <Activity size={17} />}
                {validationLoading
                  ? "Running Tests..."
                  : "Run Regression Tests"}
              </button>
            </div>

            {validationError && (
              <div className="error-box">
                <AlertTriangle size={18} />
                {validationError}
              </div>
            )}

            {validationLoading && (
              <div className="validation-loading">
                <LoaderCircle className="spin" size={28} />
                <strong>Executing regression tests</strong>
                <p>
                  Please wait while the test suite completes.
                </p>
              </div>
            )}

            {validationResult && (
              <div className="validation-results">
                <div className="validation-result-heading">
                  <div>
                    <h3>
                      <Activity size={19} />
                      Validation Results
                    </h3>
                    <p>
                      Test execution report from the backend.
                    </p>
                  </div>

                  <span
                    className={`validation-status ${validationResult.status}`}
                  >
                    {validationResult.status === "passed"
                      ? "TESTS PASSED"
                      : (validationResult.status || "UNKNOWN").toUpperCase()}
                  </span>
                </div>

                {validationResult.test_counts && (
                  <div className="validation-metrics">
                    <div className="validation-metric">
                      <span>Passed</span>
                      <strong className="positive">
                        {validationResult.test_counts.passed}
                      </strong>
                    </div>

                    <div className="validation-metric">
                      <span>Failed</span>
                      <strong className="negative">
                        {validationResult.test_counts.failed}
                      </strong>
                    </div>

                    <div className="validation-metric">
                      <span>Skipped</span>
                      <strong>
                        {validationResult.test_counts.skipped}
                      </strong>
                    </div>

                    <div className="validation-metric">
                      <span>Errors</span>
                      <strong className="negative">
                        {validationResult.test_counts.errors}
                      </strong>
                    </div>
                  </div>
                )}

                <div className="validation-details">
                  <div>
                    <span>Execution time</span>
                    <strong>
                      {validationResult.execution_time_seconds ?? "—"} seconds
                    </strong>
                  </div>

                  <div>
                    <span>Total reported tests</span>
                    <strong>
                      {validationResult.total_reported ?? "—"}
                    </strong>
                  </div>

                  <div>
                    <span>Exit code</span>
                    <strong>
                      {validationResult.exit_code ?? "—"}
                    </strong>
                  </div>

                  <div>
                    <span>Test path</span>
                    <strong>
                      {validationResult.test_path || "Unavailable"}
                    </strong>
                  </div>
                </div>

                {validationResult.message && (
                  <div className="error-box">
                    <AlertTriangle size={18} />
                    {validationResult.message}
                  </div>
                )}

                {validationResult.output && (
                  <div className="validation-console">
                    <div className="validation-console-header">
                      <span>
                        <Terminal size={16} />
                        Test Execution Output
                      </span>
                      <span>CONSOLE</span>
                    </div>

                    <pre>{validationResult.output}</pre>
                  </div>
                )}

                {validationResult.status === "passed" && (
                  <div className="validation-success">
                    <CheckCircle2 size={19} />
                    <div>
                      <strong>Regression suite passed</strong>
                      <p>
                        No test failures were reported by this execution.
                        Continue with code review and relevant application
                        testing before accepting a proposed change.
                      </p>
                    </div>
                  </div>
                )}

                {validationResult.status !== "passed" && (
                  <div className="risk-review-warning">
                    <AlertTriangle size={19} />
                    <div>
                      <strong>Validation requires attention</strong>
                      <p>
                        The test suite did not complete successfully.
                        Inspect the execution output and investigate
                        the reported failures or errors.
                      </p>
                    </div>
                  </div>
                )}

                <div className="risk-disclaimer">
                  <ShieldCheck size={18} />
                  <div>
                    <strong>Validation scope</strong>
                    <p>
                      This module runs the configured Bugsyntra backend
                      test suite. It does not automatically execute
                      arbitrary proposed code changes or guarantee
                      that a repair is free from regressions.
                    </p>
                  </div>
                </div>
              </div>
            )}
          </section>
        )}

        {/* PATCH TESTING */}

        {view === "patch-testing" && (
          <section className="workspace validation-workspace">
            <div className="validation-heading">
              <div>
                <h2>
                  <GitCompareArrows size={20} />
                  Proposed Patch Regression Testing
                </h2>
                <p>
                  Test a proposed file change against the existing test suite
                  before applying it to your project.
                </p>
              </div>
              <span className="language-tag">DOCKER · PYTEST</span>
            </div>

            <div className="validation-intro">
              <div className="validation-intro-icon">
                <ShieldCheck size={24} />
              </div>
              <div>
                <strong>Isolated Patch Test Runner</strong>
                <p>
                  Bugsyntra creates temporary baseline and patched workspaces,
                  runs the same tests in Docker, and compares the results.
                  Your original project file is not modified.
                </p>
              </div>
            </div>

            <div className="patch-form">
              <label className="patch-field">
                <span>Target file (project-relative path)</span>
                <input
                  type="text"
                  value={patchTarget}
                  onChange={(e) => setPatchTarget(e.target.value)}
                  placeholder="backend/services/example.py"
                />
              </label>

              <div className="patch-line-grid">
                <label className="patch-field">
                  <span>Start line</span>
                  <input
                    type="number"
                    min="1"
                    value={patchStartLine}
                    onChange={(e) => setPatchStartLine(e.target.value)}
                  />
                </label>
                <label className="patch-field">
                  <span>End line</span>
                  <input
                    type="number"
                    min="1"
                    value={patchEndLine}
                    onChange={(e) => setPatchEndLine(e.target.value)}
                  />
                </label>
              </div>

              <label className="patch-field">
                <span>Expected existing text (optional stale-change check)</span>
                <textarea
                  rows={3}
                  value={patchExpectedText}
                  onChange={(e) => setPatchExpectedText(e.target.value)}
                  spellCheck="false"
                  placeholder="Text expected at the selected line range"
                />
              </label>

              <label className="patch-field">
                <span>Replacement code</span>
                <textarea
                  rows={6}
                  value={patchReplacement}
                  onChange={(e) => setPatchReplacement(e.target.value)}
                  spellCheck="false"
                  placeholder="Enter replacement code"
                />
              </label>
            </div>

            <div className="validation-actions">
              <span>
                <Terminal size={16} />
                Test path: backend/tests
              </span>
              <button
                onClick={runPatchTesting}
                disabled={
                  patchTestLoading ||
                  !patchTarget.trim() ||
                  !patchReplacement.trim()
                }
              >
                {patchTestLoading
                  ? <LoaderCircle className="spin" size={17} />
                  : <GitCompareArrows size={17} />}
                {patchTestLoading ? "Testing Patch..." : "Test Proposed Patch"}
              </button>
            </div>

            {patchTestError && (
              <div className="error-box">
                <AlertTriangle size={18} />
                {patchTestError}
              </div>
            )}

            {patchTestLoading && (
              <div className="validation-loading">
                <LoaderCircle className="spin" size={28} />
                <strong>Running baseline and patched test suites</strong>
                <p>
                  Docker is preparing temporary workspaces and executing pytest.
                  Please wait for both runs to finish.
                </p>
              </div>
            )}

            {patchTestResult && (
              <div className="validation-results">
                <div className="validation-result-heading">
                  <div>
                    <h3>
                      <Activity size={19} />
                      Patch Test Results
                    </h3>
                    <p>
                      Baseline and proposed patch execution comparison.
                    </p>
                  </div>
                  <span
                    className={`validation-status ${patchTestResult.status || "unknown"}`}
                  >
                    {patchTestResult.status === "no_regressions_detected"
                      ? "NO REGRESSIONS"
                      : patchTestResult.status === "regression_detected"
                      ? "REGRESSION DETECTED"
                      : (patchTestResult.status || "UNKNOWN").replaceAll("_", " ").toUpperCase()}
                  </span>
                </div>

                {patchTestResult.comparison && (
                  <div className="patch-comparison-grid">
                    <div className="patch-comparison-card">
                      <span>Baseline passed</span>
                      <strong className="positive">
                        {patchTestResult.comparison.baseline_passed ?? 0}
                      </strong>
                      <small>
                        Failed: {patchTestResult.comparison.baseline_failed ?? 0}
                      </small>
                    </div>
                    <div className="patch-comparison-card">
                      <span>Patched passed</span>
                      <strong className="positive">
                        {patchTestResult.comparison.patched_passed ?? 0}
                      </strong>
                      <small>
                        Failed: {patchTestResult.comparison.patched_failed ?? 0}
                      </small>
                    </div>
                    <div className="patch-comparison-card">
                      <span>New failures</span>
                      <strong
                        className={
                          (patchTestResult.comparison.new_failures || []).length > 0
                            ? "negative"
                            : "positive"
                        }
                      >
                        {(patchTestResult.comparison.new_failures || []).length}
                      </strong>
                      <small>Compared with baseline</small>
                    </div>
                  </div>
                )}

                {patchTestResult.message && (
                  <div className="error-box">
                    <AlertTriangle size={18} />
                    {patchTestResult.message}
                  </div>
                )}

                <div className="validation-details">
                  <div>
                    <span>Original project modified</span>
                    <strong>
                      {patchTestResult.original_project_modified === false
                        ? "No"
                        : patchTestResult.original_project_modified === true
                        ? "Yes"
                        : "Not reported"}
                    </strong>
                  </div>
                  <div>
                    <span>Execution isolation</span>
                    <strong>
                      {patchTestResult.execution_isolated === true
                        ? "Docker restricted"
                        : "Not confirmed"}
                    </strong>
                  </div>
                  <div>
                    <span>Test path</span>
                    <strong>{patchTestResult.test_path || "backend/tests"}</strong>
                  </div>
                  <div>
                    <span>Patch validation</span>
                    <strong>
                      {typeof patchTestResult.validation?.valid === "boolean"
                        ? patchTestResult.validation.valid
                          ? "Valid"
                          : "Invalid"
                        : patchTestResult.validation?.status || "Not reported"}
                    </strong>
                  </div>
                </div>

                {(patchTestResult.patched?.failed_tests || []).length > 0 && (
                  <div className="patch-failures">
                    <h3>Patched Run — Failed Tests</h3>
                    {patchTestResult.patched.failed_tests.map((test, index) => (
                      <div
                        className="finding-card"
                        key={`${test.nodeid || "failure"}-${index}`}
                      >
                        <strong>{test.nodeid || `Failed test ${index + 1}`}</strong>
                        {test.details && <pre>{test.details}</pre>}
                      </div>
                    ))}
                  </div>
                )}

                {patchTestResult.patched?.output && (
                  <div className="validation-console">
                    <div className="validation-console-header">
                      <span>
                        <Terminal size={16} />
                        Patched Test Execution Output
                      </span>
                      <span>CONSOLE</span>
                    </div>
                    <pre>{patchTestResult.patched.output}</pre>
                  </div>
                )}

                <div className="risk-disclaimer">
                  <ShieldCheck size={18} />
                  <div>
                    <strong>Testing scope and limitations</strong>
                    <p>
                      The proposed patch is tested in a temporary Docker
                      workspace with restricted container settings. This is
                      not a guarantee of complete isolation, security, or
                      correctness. Review the patch and test results before
                      accepting any code change.
                    </p>
                  </div>
                </div>
              </div>
            )}
          </section>
        )}

        <footer>
          <span>
            <ShieldCheck size={14} />
            Evidence-based analysis
          </span>
          <span>Bugsyntra · Failure Intelligence Platform</span>
        </footer>
      </main>
    </div>
  );
}

export default App;