# Bugsyntra — Developer Failure Intelligence Platform

Bugsyntra is a developer-focused platform designed to help inspect source-code errors, understand potential root causes, evaluate suggested fixes, assess patch risk, and validate code changes through testing.

The project combines a React frontend with a Python FastAPI backend and a test-validation workflow.

## Features

### 1. Code Analysis
- Submit source code for analysis.
- Identify code findings and potential issues.
- Inspect analysis results through the dashboard.

### 2. Repair History
- View previously evaluated repairs.
- Retrieve individual repair records.
- Review original and repaired code with evaluation results.

### 3. Failure Intelligence
- Access failure-analysis insights and findings.
- Review available failure-intelligence information.

### 4. Fix Risk Assessment
- Evaluate proposed code changes.
- Review the calculated risk score and associated findings.

### 5. Fix Validation
- Validate proposed patches before applying them.
- Check whether a patch is based on the expected source code.
- Identify stale or invalid patches.
- Support approval-required validation workflows.

### 6. Patch Testing
- Compare baseline and patched code test results.
- Identify newly introduced test failures.
- Review regression-test evidence.
- Use a Docker-based patch-testing workflow where Docker is available.

## Technology Stack

| Area | Technologies |
|---|---|
| Frontend | React, JavaScript |
| Frontend tooling | Vite |
| UI icons | Lucide React |
| Backend | Python, FastAPI |
| Data validation | Pydantic |
| Testing | Pytest, HTTPX |
| Patch testing | Docker, pytest-json-report |
| Version control | Git, GitHub |

## Architecture

```text
Bugsyntra/
│
├── backend/
│   ├── api/
│   ├── core/
│   ├── models/
│   ├── services/
│   ├── tests/
│   └── main.py
│
├── docker/
│   └── requirements-patch-test.txt
│
├── docs/
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   └── ...
│   ├── package.json
│   └── vite.config.js
│
├── tests/
├── requirements.txt
└── README.md
```

### Request flow

1. A developer submits code or a proposed patch through the React interface.
2. The frontend sends a request to the FastAPI backend.
3. Backend services process the request and return structured results.
4. The frontend displays analysis, risk, validation, and testing information.
5. Repair evaluations can be stored and retrieved through repair-history endpoints.

## Getting Started

### Prerequisites

Install the following:

- Python 3.13 or compatible Python version
- Node.js and npm
- Git
- Docker Desktop (for Docker-based patch testing)

### 1. Clone the repository

```bash
git clone https://github.com/rattarde12-ops/Bugsyntra.git
cd Bugsyntra
```

### 2. Set up the Python backend

Create a virtual environment:

```powershell
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install backend dependencies:

```powershell
python -m pip install -r requirements.txt
```

Start the backend:

```powershell
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
```

Backend URL:

`http://127.0.0.1:8000`

Interactive API documentation:

`http://127.0.0.1:8000/docs`

### 3. Set up the frontend

Open a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Frontend URL:

`http://localhost:5173`

Keep both frontend and backend terminals running while using the application.

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Backend health and project information |
| POST | `/analyze` | Analyze an error report |
| POST | `/analyze-code` | Analyze submitted source code |
| POST | `/suggest-fix` | Generate fix suggestions |
| POST | `/analyze-full` | Run the full analysis workflow |
| POST | `/assess-risk` | Assess proposed fix risk |
| POST | `/validate-patch` | Validate a proposed patch |
| POST | `/test-patch` | Test a proposed patch |
| POST | `/run-tests` | Run the project regression tests |
| POST | `/evaluate-repair` | Evaluate a code repair |
| GET | `/failure-intelligence` | Retrieve failure-intelligence results |
| GET | `/repair-history` | Retrieve repair history |
| GET | `/repair-history/{evaluation_id}` | Retrieve a specific repair evaluation |

## Running Tests

Run the backend test suite:

```powershell
python -m pytest backend/tests -v
```

The project also exposes a regression-testing endpoint:

```text
POST /run-tests
```

Patch testing is available through:

```text
POST /test-patch
```

The patch-testing workflow compares test results from the baseline and patched versions to help identify regressions.

## Docker Patch Testing

Bugsyntra includes a Docker-based patch-testing workflow.

The patch runner uses a dedicated testing image and a separate dependency file:

```text
docker/requirements-patch-test.txt
```

Docker availability and isolation restrictions can affect patch execution. The local testing workflow should not be considered a production-grade security sandbox. Do not run untrusted code in an environment without appropriate isolation and security controls.

## Current Project Scope

Bugsyntra is an actively developed project. Its current capabilities should be evaluated against the implemented backend services and test results.

The project is intended to demonstrate:

- Full-stack application development
- REST API design and integration
- Python backend development
- Source-code analysis workflows
- Risk assessment and patch validation
- Automated regression testing
- Repair-history management

## Future Improvements

Potential areas for further development include:

- Configurable backend API URLs for deployment
- More comprehensive code-analysis rules
- Improved patch-quality evaluation
- Stronger execution isolation
- Expanded language support
- Continuous integration and automated build checks
- Optional integration with an LLM for context-aware code explanations and repair suggestions

## Repository

GitHub: https://github.com/rattarde12-ops/Bugsyntra

---

**Bugsyntra — Analyze failures. Understand fixes. Validate changes.**