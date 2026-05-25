# Agentic AI Intelligent Loan Approval System

A multi-agent AI system that analyzes loan applications and classifies them as **Approved**, **Rejected**, or **Requires Manual Review** using LangGraph orchestration, FastMCP servers, and Anthropic Claude Sonnet 4.6.

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                  Presentation Layer                         │
│              Streamlit Chatbot UI (:8501)                   │
└────────────────────────┬────────────────────────────────────┘
                         │ HTTP
┌────────────────────────▼────────────────────────────────────┐
│                  Microservice Layer                         │
│              FastAPI REST API (:8000)                       │
└────────────────────────┬────────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────────┐
│               Orchestration Layer (LangGraph)               │
│   applicant_profile → financial_risk → loan_decision →      │
│                         compliance_action                   │
└──┬──────────────┬──────────────┬───────────────┬────────────┘
   │              │              │               │
   ▼              ▼              ▼               ▼
ApplicantDB  RiskRulesDB  DecisionSynthesis  NotificationSystem
 (FastMCP)    (FastMCP)      (FastMCP)          (FastMCP)
```

### Agent Pipeline

| Step | Agent | MCP Server | Output |
|------|-------|------------|--------|
| 1 | Applicant Profile Agent | ApplicantDB | Income stability, employment risk, credit history, completeness flags |
| 2 | Financial Risk Agent | RiskRulesDB | DTI ratio, credit risk level, loan amount risk, anomalies, reasoning |
| 3 | Loan Decision Agent | DecisionSynthesis | Classification, risk score, confidence, key factors, explanation |
| 4 | Compliance & Action Agent | NotificationSystem | Action taken, case ID, notification status, summary |

---

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Chatbot UI | Streamlit |
| REST API | FastAPI |
| Orchestration | LangGraph + LangChain |
| MCP Framework | FastMCP |
| LLM | Anthropic Claude Sonnet 4.6 |
| Language | Python 3.12+ |

---

## Project Structure

```
Loan System/
├── config/
│   └── settings.py               # Centralised pydantic-settings config
├── models/
│   ├── loan_application.py       # LoanApplication input schema
│   ├── agent_outputs.py          # Output schemas for all 4 agents
│   └── api_schemas.py            # FastAPI request/response schemas
├── mcp_servers/
│   ├── applicant_db_server.py    # 4 tools: income, employment, credit, completeness
│   ├── risk_rules_server.py      # 5 tools: DTI, credit risk, loan risk, anomalies, reasoning
│   ├── decision_synthesis_server.py  # 4 tools: risk score, confidence, classify, factors
│   └── notification_server.py   # 4 tools: approve, reject, review alerts, case summary
├── agents/
│   ├── base_agent.py             # Shared LLM + MCP client factory
│   ├── applicant_profile_agent.py
│   ├── financial_risk_agent.py
│   ├── loan_decision_agent.py
│   └── compliance_action_agent.py
├── orchestration/
│   ├── graph_state.py            # LoanWorkflowState TypedDict
│   ├── workflow.py               # LangGraph StateGraph definition
│   └── runner.py                 # run_loan_workflow() entrypoint
├── api/
│   ├── main.py                   # FastAPI app with lifespan
│   └── routes/
│       ├── loan.py               # POST /loan/apply
│       └── health.py             # GET /health
├── ui/
│   ├── app.py                    # Streamlit entry point
│   ├── api_client.py             # httpx wrapper
│   └── components/
│       ├── application_form.py   # Sidebar input form
│       ├── chat_interface.py     # Chat message rendering
│       └── result_display.py    # Colour-coded decision card
├── data/
│   ├── sample_applications.json  # 5 test cases covering all outcomes
│   └── rules/risk_thresholds.json
├── tests/
│   ├── conftest.py
│   ├── test_models.py
│   └── test_mcp_servers.py
├── scripts/
│   └── run_all.sh                # Start all services
├── .env.example
└── requirements.txt
```

---

## Input Parameters

| Field | Type | Constraints |
|-------|------|-------------|
| `applicant_id` | string | Format: `APP-XXXXXX` |
| `age` | integer | 18 – 90 |
| `annual_income` | float | > 0 |
| `employment_type` | enum | salaried, self_employed, contract, unemployed, retired |
| `credit_score` | integer | 300 – 850 |
| `loan_amount` | float | > 0, ≤ $10,000,000 |
| `loan_tenure_months` | integer | 6 – 360 |
| `existing_liabilities` | float | Monthly debt obligations ≥ 0 |
| `location` | string | 2 – 100 characters |
| `application_timestamp` | datetime | Auto-filled if omitted |

---

## Setup & Installation

### 1. Clone / enter the project directory

```bash
cd "/home/ubuntu/Documents/Loan System"
```

### 2. Create and activate a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate      # Linux / macOS
# .venv\Scripts\activate       # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

```bash
cp .env.example .env
```

Open `.env` and set your Anthropic API key:

```
ANTHROPIC_API_KEY=sk-ant-your-key-here
```

---

## Running the Application

### Option A — All-in-one script

```bash
bash scripts/run_all.sh
```

### Option B — Manual (two terminals)

**Terminal 1 — FastAPI backend:**

```bash
source .venv/bin/activate
uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload
```

**Terminal 2 — Streamlit UI:**

```bash
source .venv/bin/activate
streamlit run ui/app.py --server.port 8501
```

### Access

| Service | URL |
|---------|-----|
| Streamlit UI | http://localhost:8501 |
| FastAPI docs | http://localhost:8000/docs |
| Health check | http://localhost:8000/health |

---

## API Reference

### POST `/loan/apply`

Submit a loan application for AI analysis.

**Request body:**
```json
{
  "application": {
    "applicant_id": "APP-000001",
    "age": 35,
    "annual_income": 85000,
    "employment_type": "salaried",
    "credit_score": 720,
    "loan_amount": 200000,
    "loan_tenure_months": 120,
    "existing_liabilities": 500,
    "location": "Austin, TX"
  }
}
```

**Response:**
```json
{
  "case_id": "CASE-A1B2C3D4",
  "classification": "Approved",
  "overall_risk_score": 28.5,
  "confidence_level": 0.92,
  "key_decision_factors": ["Good credit score (720)", "Low DTI ratio (23.5%)"],
  "explanation": "Application classified as 'Approved'. ...",
  "profile_output": { ... },
  "risk_output": { ... },
  "decision_output": { ... },
  "compliance_output": { ... }
}
```

### GET `/health`

```json
{ "status": "ok", "version": "1.0.0" }
```

---

## Running Tests

```bash
source .venv/bin/activate
pytest tests/ -v
```

Expected output: **18 tests passing** across model validation and MCP server logic.

---

## Decision Logic

| Risk Score | Confidence | Classification |
|------------|-----------|----------------|
| ≤ 35 | ≥ 0.75 | **Approved** |
| ≥ 70 | ≥ 0.75 | **Rejected** |
| anything else | any | **Requires Manual Review** |

Risk score is a composite of:
- Credit score component (40%)
- Debt-to-income ratio (30%)
- Income stability (20%)
- Anomaly count (10%)

---

## Sample Test Cases

See `data/sample_applications.json` for 5 pre-built test cases covering all three decision outcomes.

| ID | Profile | Expected |
|----|---------|----------|
| APP-000001 | Salaried, credit 760, income $95K | Approved |
| APP-000002 | Contract, credit 575, income $30K | Rejected |
| APP-000003 | Self-employed, credit 670, income $65K | Requires Manual Review |
| APP-000004 | Salaried, credit 810, income $120K | Approved |
| APP-000005 | Unemployed, credit 440, income $22K | Rejected |
