# RegSentinel — Multi-Source Compliance Intelligence

> **Author:** Marcos Oliveira · Agentic AI Mastery · June 2026

An eval-driven compliance intelligence pipeline that automates regulatory synthesis, PII redaction, and multimodal identity verification — reducing manual audit cycles from ~80 hrs/quarter to minutes.



## Architecture

```
START ─┬─► regulation ──┐
       ├─► transaction ─┼─► classify ─► score ─► format ─► critic ─► (PASS/cap) ─► END
       └─► audit ───────┘                                     └─► (fail) ─► refiner ─┘
```

| Agentic Pattern | Where used |
|---|---|
| Parallel Fan-out | 3 worker nodes hit SQL, JSON, and RAG concurrently |
| Evaluator-Optimizer (Reflection) | Critic/Refiner loop (≤ 3 iterations) |
| Conditional Routing | Guardrail gate + critic exit condition |
| Structured Output | Pydantic schema on vision + LLM-judge nodes |



## Tech Stack

| Layer | Choice |
|---|---|
| Orchestration | LangGraph ≥ 0.2 |
| LLM | `gpt-4o-mini` (configurable via `.env`) |
| Embeddings / RAG | `text-embedding-3-small` + Chroma |
| Evaluation | LLM-as-judge + deterministic citation check |
| Observability | LangSmith (optional) |
| Data | `fft_data/` — SQLite + JSON + Markdown |



## Project Layout

```
regsentinel/
├── .env.example          # copy to .env and fill keys
├── .gitignore
├── README.md
├── requirements.txt
├── run_regsentinel.py    # main CLI entrypoint
├── fft_data/             # dataset (extract from fft_data.zip)
│   ├── fft_bank.db
│   ├── audit_events.json
│   └── regulations/
└── src/
    ├── config.py         # env loading + path constants
    ├── data_loader.py    # SQL helper + audit log loader
    ├── rag.py            # Chroma vector store over regulation corpus
    ├── tools.py          # 5 compliance tools
    ├── guardrails.py     # Task 1 — prompt-injection detection
    ├── pii_redaction.py  # Task 2 — GLBA PII masking
    ├── state.py          # ComplianceState TypedDict
    ├── nodes.py          # all LangGraph nodes
    ├── graph.py          # graph assembly + compilation
    ├── observability.py  # Task 3 — LangSmith tracing
    ├── evaluation.py     # Task 4 — citation accuracy + LLM-as-judge
    └── cip_multimodal.py # Task 5 — vision KYC extraction (stretch)
```



## Setup & Run

### Requirements
- Python ≥ 3.11
- `fft_data/` extracted from `fft_data.zip` (already done if you cloned the repo)

### 1 — Install dependencies
```bash
pip install -r requirements.txt
```

### 2 — Configure credentials
```bash
cp .env.example .env
# Edit .env and set OPENAI_API_KEY (and optionally LANGSMITH_API_KEY)
```

### 3 — Run the pipeline
```bash
# Full pipeline — generates Q3 2026 Compliance Report
python run_regsentinel.py

# Pipeline + evaluation metrics (Task 4)
python run_regsentinel.py --eval

# Pipeline + multimodal CIP verification (Task 5 stretch)
python run_regsentinel.py --cip

# Everything
python run_regsentinel.py --eval --cip
```

### 4 — Run the tests
```bash
# Uses a fake LLM: no OpenAI calls, no cost (still needs a .env file)
python -m unittest discover -s tests -t .
```



## Capstone Tasks Implemented

| Task | Module | Description |
|---|---|---|
| Task 1 — Guardrails | `src/guardrails.py` | Regex-based prompt-injection detection on transaction memos |
| Task 2 — PII Redaction | `src/pii_redaction.py` | SSN / EIN / account/name masking (GLBA Safeguards Rule) |
| Task 3 — Observability | `src/observability.py` | LangSmith tracing via env vars — no-op if key absent |
| Task 4 — Evaluation | `src/evaluation.py` | Deterministic citation check + LLM-as-judge (faithfulness, completeness) |
| Task 5 — Multimodal CIP | `src/cip_multimodal.py` | Vision-based KYC document field extraction (stretch) |



## Agentic Patterns Used — and why

**Parallel Fan-out** — Chosen to query Regulations, Transactions, and SIEM logs simultaneously, minimizing latency in the data retrieval phase.

**Evaluator-Optimizer (Reflection)** — Used in the Synthesis loop to critique drafts for faithfulness, ensuring strict adherence to audit evidence before final submission.

**Conditional Routing** — Implemented to separate valid user requests from blocked prompt-injection attempts, safeguarding the integrity of downstream nodes.

**Structured Output** — Enforced via JSON schema constraints to guarantee that the Multimodal CIP node and LLM-Judge nodes return parsable data, eliminating regex fragility.



## Evaluation Targets

Scores come from `python run_regsentinel.py --eval` (December 2026, `gpt-4o-mini`); see [screenshot 4](docs/screenshots/04-evaluation-metrics.png). LLM-judge scores change between runs; earlier runs scored faithfulness 0.5 to 0.9.

| Metric | Method | Target | Score | Status |
|---|---|---|---|---|
| Faithfulness | LLM-as-judge | ≥ 0.85 | 0.90 | Meets target |
| Completeness | LLM-as-judge | — | 1.00 | — |
| Citation accuracy | Exact-match vs DB | ≥ 0.90 | 1.00 (80 citations) | Meets target |
| Red-flag recall | Pattern match | ≥ 0.80 | Not measured | Not implemented in `src/evaluation.py` |

The citation check covers transaction IDs (`T-5001`) and audit event IDs (`AE-2001`). The judge marks faithfulness down when the report cites IDs without the supporting evidence (amounts, timestamps, tickets, logs).



## Data Sources

| Source | Format | Loaded via |
|---|---|---|
| customers / accounts / transactions | SQLite `fft_bank.db` | SQL |
| IT audit events | `audit_events.json` | JSON |
| Regulatory corpus (15 docs) | `regulations/*.md` | RAG / Chroma |



## Screenshots

All screenshots live in [`docs/screenshots/`](docs/screenshots/) and come from one real run of `python run_regsentinel.py --eval --cip` (December 2026, `gpt-4o-mini`, LangSmith tracing off). LLM output changes between runs, so your report text and judge scores will differ.

**1. Data load, RAG index and graph build**

![Data load, RAG index and graph build](docs/screenshots/01-pipeline-startup.png)

**2. Final compliance report: findings by framework**

![Final compliance report: findings by framework](docs/screenshots/02-report-findings.png)

**3. Final compliance report: remediation and regulatory filings**

![Final compliance report: remediation and filings](docs/screenshots/03-report-remediation-filings.png)

**4. Evaluation metrics (`--eval`)**

![Evaluation metrics](docs/screenshots/04-evaluation-metrics.png)

**5. Multimodal CIP verification (`--cip`)**

![Multimodal CIP verification](docs/screenshots/05-cip-verification.png)

**6. CIP input: synthetic business-registration scan read by the vision model**

![Synthetic registration scan](docs/screenshots/06-cip-input-registration-scan.png)



## Author

**Marcos Oliveira** — [LinkedIn](https://www.linkedin.com/in/mfilho1/) | [GitHub](https://github.com/MAOFILHO)
