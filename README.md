# FinCouncil 🏛️

**An AI-Powered Corporate Investment & Compliance Committee using LangGraph Supervisor Orchestration and Deterministic Business Rules.**

FinCouncil is a multi-agent decision-support system designed to evaluate corporate proposals. It coordinates three specialist worker agents under a central Supervisor ("Council Chair") to assess regulatory compliance, quantitative financial metrics, and external market context—combining LLM reasoning with deterministic Python guardrails to prevent hallucinations.

---

## ✨ Features

- **Multi-Agent Orchestration:** Built with `langgraph-supervisor` and `langchain`, coordinating three specialist agents:
  - 🛡️ **Compliance Auditor:** Checks internal Delegation of Authority (DoA) and regulatory policies against `data/policies.json`.
  - 📊 **Quantitative Analyst:** Calculates NPV, ROI %, payback months, and exact DoA approval tiers using pure Python.
  - 🌐 **Market Researcher:** Searches the web via DuckDuckGo (`ddgs`) to verify vendor reputation, SaaS compliance, and market pricing.
- **Deterministic Corporate Rules (`core/rules.py`):** Business logic and financial formulas are isolated in pure Python so they are deterministic, hallucination-free, and testable in milliseconds.
- **Structured Decision Memos:** Converts committee discussions into a typed Pydantic `DecisionMemo` with fallback handling.
- **Observability:** Built-in LangSmith tracing support for every agent step and tool call.
- **Docker Ready:** Fully containerized with `Dockerfile` and `docker-compose.yml`.

---

## 📁 Project Structure

```text
fincouncil/
├── agents/
│   ├── __init__.py
│   ├── supervisor.py        # LangGraph supervisor workflow & run_council() entrypoint
│   ├── tools.py             # Deterministic & external @tool functions (policy, finance, web)
│   └── workers.py           # Factory for the 3 specialist worker agents
├── core/
│   ├── __init__.py
│   ├── models.py            # Pydantic schemas (ProposalInput, DecisionMemo, etc.)
│   └── rules.py             # Deterministic DoA thresholds, NPV/ROI formulas, signoff rules
├── infra/
│   ├── __init__.py
│   ├── config.py            # Pydantic Settings loaded from .env
│   └── llm.py               # Groq Cloud LLM factory & LangSmith wiring
├── data/
│   ├── policies.json        # Corporate DoA & regulatory policy clauses
│   └── sample_cases.json    # Sample proposals for demo/testing
├── main.py                  # CLI entrypoint
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml
├── .env                     # Local secrets (not committed)
├── .env.example             # Environment template
├── .gitignore
└── .dockerignore
```

---

## 🚀 Quick Start

### 1. Prerequisites

- Python 3.11+
- A Groq Cloud API key
- *(Optional)* A LangSmith API key for tracing

### 2. Environment Setup

Clone the repository and create your `.env` file:

```bash
cp .env.example .env
```

Update `.env` with your credentials:

```env
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=openai/gpt-oss-120b
GROQ_TEMPERATURE=0.0

LANGSMITH_TRACING=true
LANGSMITH_ENDPOINT=https://api.smith.langchain.com
LANGSMITH_API_KEY=your_langsmith_api_key_here
LANGSMITH_PROJECT=fincouncil-milestone2

MAX_AGENT_STEPS=10
APP_ENV=local
```

### 3. Local Installation & Run

```bash
python -m venv .venv
source .venv/bin/activate          # macOS/Linux
# .venv\Scripts\activate           # Windows
pip install --upgrade pip
pip install .
```

Run the demo on a sample proposal:

```bash
python main.py --case 0
```

Available sample cases in `data/sample_cases.json`:

| Case | Proposal | Amount | Approval Tier |
| --- | --- | ---: | --- |
| 0 | CSRD & IFRS S2 Compliance Automation Platform | $120,000 | Tier 3 |
| 1 | Team BI & Variance Dashboard Add-on | $18,000 | Tier 1 |
| 2 | Unverified AI Trading Signal Vendor | $65,000 | Tier 2 |

### 4. Run with Docker

```bash
docker compose up --build
```

Or build and run manually:

```bash
docker build -t fincouncil-app .
docker run --env-file .env fincouncil-app --case 0
```

## ⚙️ Deterministic Rules & Thresholds

Defined in `core/rules.py`:

| Rule / Threshold | Value |
| --- | --- |
| Tier 1 (Department Manager) | ≤ $25,000 |
| Tier 2 (Chief Financial Officer) | ≤ $100,000 |
| Tier 3 (CEO / Investment Committee) | > $100,000 |
| Default Discount Rate | 10% (0.10) |
| Max Payback Period | 24 months |
| Min ROI Target | 20% |

### Signoff Escalation Triggers

A proposal requires human signoff (`needs_human_review = True`) if any of the following apply:

- `amount > $100,000` (exceeds the CFO threshold)
- `risk_level == "high"`
- `decision` is `"REJECT"` or `"ESCALATE"`

## 🧠 How It Works

1. **Input:** `main.py` loads a proposal from `data/sample_cases.json` into a `ProposalInput` model.
2. **Supervision:** `run_council()` formats the proposal and invokes the compiled LangGraph supervisor graph.
3. **Delegation:** The `council_chair` delegates to:
   - `compliance_auditor` → calls the `check_policy` tool.
   - `quant_analyst` → calls the `calculate_financials` tool (pure Python).
   - `market_researcher` → calls the `search_web` tool.
4. **Synthesis:** Once all three report back, `_synthesize_memo()` extracts a structured `DecisionMemo` and applies deterministic signoff rules from `core/rules.py`.
5. **Output:** Prints the full agent trace and final decision memo in JSON format, along with the LangSmith Run ID.

## 🛡️ Guardrails & Reliability

- **Zero Hallucination on Math:** Financial metrics and DoA tiers are computed in pure Python, never generated by the LLM.
- **Schema Validation:** Structured outputs are validated with Pydantic (`_MemoDraft` → `DecisionMemo`).
- **Graceful Fallbacks:** If a minimal/fake LLM is used in testing without structured-output support, `_synthesize_memo()` falls back to `APPROVE_WITH_CONDITIONS` / `MEDIUM` risk and prompts for trace review.
- **Dependency Injection:** `build_council_graph(llm)` accepts any `BaseChatModel`, allowing easy substitution of a fake LLM in unit tests.